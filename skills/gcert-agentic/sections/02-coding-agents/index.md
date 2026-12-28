# Section 2: Using Coding Agents for Application Development (`~17%` Exam Weight)

**Navigation**: [Skill Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Prev: Section 1 — Low-Code Agents](../01-low-code-agents/index.md) · [Adversarial Clinic (`02-coding-agents-mcp-sandboxes.md`)](../../decks/clinics/02-coding-agents-mcp-sandboxes.md) · [Next: Section 3 — Developing Custom Agents](../03-developing-custom-agents/index.md)

Section 2 carries `~17%` of the **Google Cloud Professional Agentic Architect** exam and tests how you architect, govern, and harden **AI software-engineering coding agents** across developer IDEs, CLI/SDK orchestrators, and automated CI/CD pipelines. Unlike conversational chatbots that only emit text, coding agents **edit source trees, resolve third-party packages, invoke external engineering tools via MCP, and execute arbitrary untrusted code and test suites**—making context hygiene, credential attenuation, and kernel-level sandbox isolation primary architectural concerns.

![Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution — Labels: Coding Agent Control Plane (CLI / SDK / IDE), Hermetic Execution & Scoped Tool Perimeter, Planner / Executor Loop, Agent Skills & Rules, Parallel Subagent Fan-Out, GKE Sandbox (gVisor) / Job, Scoped MCP Servers, Workload Identity + WIF, Artifact Registry + Tests, Orchestrator, Context, Workers, Sandbox, MCP, Zero Keys, Gate, Disclose, Delegate](../../images/coding-agent-sandbox-mcp.webp "Using Coding Agents for Application Development: Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution")
<!-- image-meta: {"file":"../../images/coding-agent-sandbox-mcp.webp","skill":"gcert-agentic","section":"Using Coding Agents for Application Development","width":1920,"height":1120,"caption":"Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution","labels":["Coding Agent Control Plane (CLI / SDK / IDE)","Hermetic Execution & Scoped Tool Perimeter","Planner / Executor Loop","Agent Skills & Rules","Parallel Subagent Fan-Out","GKE Sandbox (gVisor) / Job","Scoped MCP Servers","Workload Identity + WIF","Artifact Registry + Tests","Orchestrator","Context","Workers","Sandbox","MCP","Zero Keys","Gate","Disclose","Delegate","Run Code","JSON-RPC","Attenuate","Verify"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

---

## 1. Official Blueprint Objective Breakdown (`2.1` – `2.4`)

| Objective | Principal-Architect Engineering Scope | Google Cloud Control-Plane Anchors |
| :--- | :--- | :--- |
| **`2.1` Designing coding-agent orchestration topologies (CLI, SDK, IDE & CI/CD)** | Structure planner/executor model hierarchies; isolate subagent context windows across parallel git worktrees/branches; integrate headless coding agents into automated PR triage, migration, and test-repair pipelines. | Planner (`Pro`/deep-reasoning) + parallel Executor (`Flash`/fast) subagent fan-out, isolated git worktrees, Cloud Build / CI verification gates, mandatory human PR approval + Binary Authorization. |
| **`2.2` Governing context via progressive-disclosure Agent Skills and workspace rules** | Prevent Turn-0 token bloat and conflicting prompt drift by layering always-on repository invariants (`AGENTS.md` / workspace rules) with lazy-loaded `SKILL.md` capability bundles. | **[ADK Agent Skills (`SKILL.md`)](../../reference/coding-agents/adk-skills-and-cli-workflows.md)** (`name` + `description` frontmatter loaded at Turn 0; full Markdown instructions, scripts, and references loaded on demand). |
| **`2.3` Bounding external engineering tools with scoped MCP servers & keyless auth** | Expose issue trackers, schema catalogs, log queries, and artifact metadata through least-privilege MCP servers without leaking static keys or granting direct production write sockets. | Scoped `mcp.json` tool allowlists (`readOnlyHint`), **Workload Identity** & **Workload Identity Federation (WIF)** short-lived OIDC tokens, Secret Manager (never plaintext `ENV` JSON keys). |
| **`2.4` Isolating untrusted LLM-generated code execution in hermetic sandboxes** | Protect host kernels, sibling multi-tenant workloads, and internal VPC endpoints when executing agent-synthesized code, compiler toolchains, or untrusted `npm`/`pip` test suites. | **[GKE Sandbox (`gVisor`)](../../reference/coding-agents/gke-sandbox-gvisor-pods.md)** (`runtimeClassName: gvisor`), **[Cloud Run Jobs](../../reference/coding-agents/cloud-run-jobs-execution.md)**, VPC egress allowlists, private Artifact Registry virtual/remote repositories. |

---

## 2. Four-Layer Enterprise Coding-Agent Reference Architecture

### 2.1 Planner-Executor Topologies & Context Hygiene

1. **Planner / Executor Split**:
   - Large-scale codebase migrations (for example, upgrading 180 microservices from Java 11 to Java 21 or remediating deprecated SDK calls) overwhelm a single monolithic agent loop because raw compiler logs, grep dumps, and 50-file diffs saturate the context window and degrade reasoning accuracy.
   - **Recommended Pattern**: Run a frontier **Planner / Coordinator agent** that decomposes the repository graph into independent slices and spawns **scoped Executor subagents** (often on isolated git worktrees or ephemeral branches), each returning only a concise structured summary, unified diff, and test exit status to the coordinator.
2. **Workspace Policy vs. Progressive-Disclosure Agent Skills ([Skills Reference](../../reference/coding-agents/adk-skills-and-cli-workflows.md))**:
   - **Workspace Rules (`AGENTS.md` / subtree rules)**: Encode *always-on, repository-wide non-negotiables* (build commands, commit signing, forbidden directories, architectural invariants). Keep concise (`< 1–2 KB`) because every turn pays their token tax.
   - **Progressive-Disclosure `SKILL.md` Bundles**: Package specialized workflows (Terraform module scaffolding, database migration runbooks, security review checklists) as modular skill directories. At Turn 0, the agent loads **only YAML frontmatter (`name` + `description`, ~25 tokens/skill)**; the full `SKILL.md` body and supporting `references/` or helper scripts load **only when the active task matches**.

### 2.2 Hermetic Sandbox Selection: GKE Sandbox (`gVisor`) vs. Cloud Run Jobs

Executing code written or modified by an LLM—or running `pytest` / `npm test` on an untrusted pull request—must be treated identically to executing untrusted third-party binaries ([Coding Agents Reference](../../reference/coding-agents/coding-agents-skills-mcp-and-sandboxing.md)):

| Architectural Requirement | Cloud Run Jobs | GKE with GKE Sandbox (`gVisor`) | Why Host Docker Socket (`docker.sock`) Is Disqualified |
| :--- | :--- | :--- | :--- |
| **Isolation Boundary** | Managed Google serverless sandbox per task execution | User-space kernel (`Sentry` + `Gofer`, `runtimeClassName: gvisor`) intercepting guest syscalls before reaching host Linux kernel | Mounting `/var/run/docker.sock` grants trivial root container-escape equivalence on the underlying host VM |
| **Operational Model** | Zero cluster management; pay-per-second batch execution (`1..10,000` parallel tasks, up to `24h` timeout) | Persistent Kubernetes control plane (`Autopilot` or `Standard`) with warm pod pools, custom `NetworkPolicy`, and Stateful/PVC scratch volumes | Shared mutable developer VMs accumulate cross-run state, leaked credentials, and kernel exploit blast radius |
| **Network & Supply-Chain Perimeter** | Direct VPC egress + Cloud NAT / firewall egress rules + private Artifact Registry | Kubernetes `NetworkPolicy` (default-deny east-west + restricted DNS/egress) + GKE Workload Identity + Service Mesh | Unfiltered internet egress allows indirect prompt injection inside a README or test fixture to `curl` env vars to an attacker C2 host |
| **Winning Exam Trigger** | *"Serverless, zero-ops ephemeral verification container per PR or nightly repo migration batch"* | *"Multi-tenant persistent interactive coding-agent workspaces needing pre-warmed pods, syscall isolation, and strict K8s `NetworkPolicy`"* | **Never valid** on the exam for untrusted or agent-generated code execution |

### 2.3 Scoped MCP Tool Boundaries & Keyless Identity (`WIF`)

- **Attenuated MCP Servers over Raw CLI Credentials**: Instead of mounting a broad `roles/owner` gcloud profile or raw production PostgreSQL connection string into the coding agent's shell, expose **purpose-built, read-scoped MCP servers** (for example, an MCP server exposing `get_readonly_table_schema` and `query_sanitized_logs` with `readOnlyHint: true`, while omitting `DROP`/`ALTER` or IAM mutation methods entirely).
- **Workload Identity Federation (WIF)**: When headless coding agents run inside GitHub Actions, GitLab CI, or GKE Pods, authenticate to Vertex AI Gemini endpoints and Artifact Registry via **Workload Identity Federation** bound to strict OIDC claims (`attribute.repository`, `attribute.ref == "refs/heads/main"`)—**never** long-lived exported service-account JSON key files stored in CI secrets or container images.

---

## 3. Constraint-Keyword -> Google-Recommended Agentic Architecture Trigger Table

| Exam Scenario Qualifier / Constraint Keyword | Winning Google Cloud Architecture | Plausible Runner-Up (Why It Loses) |
| :--- | :--- | :--- |
| *"Equip a coding agent with 45 enterprise domain runbooks (Terraform, Spanner schema rules, SRE playbooks) without bloating Turn-0 prompt latency or token spend"* | Package each runbook as a **progressive-disclosure `SKILL.md` directory** (Turn-0 loads only `name` + `description`; full `SKILL.md` & references load on demand) | **Concatenating all 45 runbooks into root `AGENTS.md` / system prompt** (Burns tens of thousands of tokens on every turn and dilutes attention on active constraints). |
| *"Run untrusted LLM-generated Python/C++ patches and unit tests inside a multi-tenant Kubernetes platform with pre-warmed pods and strict east-west micro-segmentation"* | **GKE Autopilot/Standard with GKE Sandbox (`runtimeClassName: gvisor`)** + default-deny Kubernetes `NetworkPolicy` + ephemeral scratch volumes | **Standard privileged GKE Pods or Docker-in-Docker (`docker.sock`)** (Shares the host Linux kernel directly or grants trivial root escape across tenant workspaces). |
| *"Execute 400 independent repository lint/test verification shards overnight with zero Kubernetes cluster management and automatic scale-to-zero after completion"* | **[Cloud Run Jobs](../../reference/coding-agents/cloud-run-jobs-execution.md)** with task parallelism (`--tasks=400`) pulling dependencies solely from private **Artifact Registry** | **Long-running Compute Engine VM fleet** (Pays idle VM cost and requires manual OS patching and cleanup between untrusted runs). |
| *"Headless coding agent in GitHub Actions needs access to Vertex AI Gemini APIs and Artifact Registry without static service-account keys"* | **Workload Identity Federation (WIF)** mapping GitHub OIDC tokens with `attribute.repository` conditions to a least-privilege IAM service account | **Exported IAM Service Account JSON key stored in repository/CI environment variables** (Long-lived credential that can be exfiltrated if indirect prompt injection reads `os.environ`). |
| *"Allow an IDE/CLI coding agent to inspect production Cloud SQL table schemas and recent Cloud Logging error traces without risking accidental `DELETE` statements or data dumps"* | **Scoped read-only MCP server** exposing narrowly typed `describe_schema` and PII-redacted `list_error_traces` tools backed by a read-only DB role | **Giving the coding agent `psql` shell access with the application's primary read/write database credentials** (Violates least privilege; a single hallucinated migration command can drop or corrupt production tables). |
| *"Refactor 120 microservices concurrently without intermediate grep output and compiler stack traces polluting the lead agent's reasoning window"* | **Planner / Executor multi-agent topology**: root Planner dispatches isolated **Executor subagents** on separate branches/worktrees returning structured diff + test summaries | **Single monolithic coding-agent conversation loop editing all 120 services sequentially** (Context compaction drops early constraints, causing mid-run regression drift and runaway token latency). |
| *"Prevent an automated PR-triage coding agent from being hijacked by hidden prompt-injection instructions inside an external contributor's issue description"* | Screen untrusted issue/PR text with **Model Armor**, separate **read-only triage agents** from write credentials, block arbitrary internet egress, and require **human PR review** | **Auto-merging PRs generated by a single privileged agent with unrestricted internet egress and repo admin tokens** (Classic indirect prompt-injection kill chain leading to supply-chain compromise). |
| *"Protect sandboxed coding-agent builds against typosquatted or malicious public PyPI/npm packages during automated dependency resolution"* | Block direct public internet egress from the sandbox and route package installs through **Artifact Registry remote/virtual repositories** with Assured OSS / vulnerability scanning | **Allowing unrestricted `0.0.0.0/0` NAT egress from build containers to public package registries** (Permits arbitrary `postinstall` data exfiltration and unvetted transitive packages). |

---

## 4. Distractor Trap Clinic ("Why Plausible Option B Fails on the Exam")

1. **Trap: Mounting `/var/run/docker.sock` or `--privileged` Containers as a Code Sandbox**
   - *Plausible Distractor*: *"Isolate LLM-generated test executions by running a sibling Docker container via the host node's mounted `/var/run/docker.sock` inside GKE."*
   - *Why It Fails*: Access to the host Docker daemon allows spawning a container with `-v /:/host --privileged`, immediately compromising the GKE node kernel and every co-located pod's Workload Identity metadata server. Use **[GKE Sandbox (`gVisor`)](../../reference/coding-agents/gke-sandbox-gvisor-pods.md)** (`runtimeClassName: gvisor`) or **[Cloud Run Jobs](../../reference/coding-agents/cloud-run-jobs-execution.md)**.
2. **Trap: Dumping Entire Documentation Libraries into `AGENTS.md` Instead of Progressive `SKILL.md` Files**
   - *Plausible Distractor*: *"Paste all 60 pages of internal API specs, Terraform conventions, and UI style guides into the root `AGENTS.md` file so every coding-agent turn has complete context."*
   - *Why It Fails*: Root policy files load unconditionally on *every* invocation—even trivial one-line typo fixes—inflating cost, latency, and "lost-in-the-middle" instruction dilution. Keep root `AGENTS.md` limited to universal repo invariants and factor domain playbooks into progressive-disclosure **`SKILL.md`** packages.
3. **Trap: Injecting Static Service-Account JSON Keys or Broad PATs into Agent Environment Variables**
   - *Plausible Distractor*: *"Mount `GOOGLE_APPLICATION_CREDENTIALS=/secrets/admin-sa.json` and a full-org GitHub `PAT` into the coding agent's shell container so CLI tools work seamlessly."*
   - *Why It Fails*: Coding agents execute project test runners (`pytest`, `jest`, `make`, `build.rs`). Any indirect prompt injection or malicious dependency inside the workspace can read environment variables and mounted files. Use **Workload Identity / WIF**, short-lived scoped tokens, and externalized **MCP tool proxies** so raw credentials never enter the code-execution sandbox.
4. **Trap: Granting Autonomous Merge / Production Deploy Authority to Coding Agents Processing Untrusted Inputs**
   - *Plausible Distractor*: *"Configure the issue-resolver coding agent to read public GitHub issues, patch the code, approve its own PR, and trigger production Cloud Deploy automatically."*
   - *Why It Fails*: Public issues and PR comments are untrusted external inputs. Combining **untrusted input + privileged write/deploy action + no human/deterministic gate** violates the core agentic security triad ("lethal trifecta"). Enforce read/write agent separation, deterministic CI test + Binary Authorization gates, and mandatory human code review.
5. **Trap: Allowing Unrestricted Outbound Internet Access From Code-Execution Sandboxes**
   - *Plausible Distractor*: *"Attach a public IP or open Cloud NAT to the coding-agent execution pods so generated tests can download any needed packages or fixtures on the fly."*
   - *Why It Fails*: Open outbound internet (including DNS tunneling) is the primary exfiltration channel when untrusted code or prompt-injected commands run. Lock sandboxes down to **private VPC egress** targeting vetted internal **Artifact Registry** mirrors and explicitly allowlisted endpoints.

---

## 5. Tier-4 Reference Chapters, Practical Labs & Clinic Drills

### Linked Reference Corpus (`reference/coding-agents/`)
- [Coding Agents, Progressive Skills, Scoped MCP & Sandboxed Execution](../../reference/coding-agents/coding-agents-skills-mcp-and-sandboxing.md)
- [ADK Agent Skills Progressive Disclosure & CLI Workflows](../../reference/coding-agents/adk-skills-and-cli-workflows.md)
- [GKE Sandbox (gVisor) Workload Isolation for Untrusted Code](../../reference/coding-agents/gke-sandbox-gvisor-pods.md)
- [Cloud Run Jobs for Ephemeral Containerized Task Execution](../../reference/coding-agents/cloud-run-jobs-execution.md)

### Part 2 Hands-On Lab Alignment
- Rehearse progressive skill packaging, least-privilege MCP configuration, and `gVisor` / Cloud Run Jobs isolation in `labs/02-coding-agent-mcp-sandbox/index.md` (indexed in [`SKILL.md`](../../SKILL.md)).

### Domain Adversarial Clinic
- Drill planner-executor topologies, `SKILL.md` progressive disclosure, WIF, and `gVisor` vs. Cloud Run Jobs in [`02-coding-agents-mcp-sandboxes.md`](../../decks/clinics/02-coding-agents-mcp-sandboxes.md).
