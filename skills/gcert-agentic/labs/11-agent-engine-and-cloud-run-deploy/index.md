# Lab 11: Deploying & Canary-Routing Agents Across Vertex AI Agent Engine and Cloud Run

**Navigation**: [Agentic Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Trailhead Diagnostic (`agentic-trailhead-diagnostic.md`)](../../decks/diagnostic/agentic-trailhead-diagnostic.md)

---

## 1. Exam Alignment & Architectural Objectives

| Metadata | Specification |
| :--- | :--- |
| **Exam Blueprint Section** | **Section 4: Evaluating and Deploying Agentic Workflows (`~22%`)** |
| **Primary Services & Tooling** | **Vertex AI Agent Engine** (`AdkApp`), **Cloud Run** (Revision Traffic Splitting), **Agent Starter Pack**, **Terraform** |
| **Control Pattern** | Turnkey Managed Runtime vs. Containerized Canary (`10% -> 50% -> 100%`) + Automated SLI/Eval Rollback |
| **Estimated Effort** | `70 minutes` (Part 2 Hands-On Packaging, IaC Deployment & Progressive Rollout) |

### Architectural Objectives

1. **Choose Deterministically Between Agent Engine, Cloud Run, and GKE**: Match **Vertex AI Agent Engine** to Python ADK/LangGraph workloads wanting zero-ops managed `Sessions`, `Memory Bank`, and built-in tracing; match **Cloud Run** to polyglot containerized agents/MCP/A2A endpoints needing scale-to-zero and native HTTP revision traffic splitting; match **GKE** to custom GPU/vLLM serving, `gVisor` kernel sandboxes, or Istio service-mesh topologies.
2. **Deploy an ADK App to Vertex AI Agent Engine**: Wrap an ADK `root_agent` in `AdkApp(agent=..., enable_tracing=True)` and deploy cleanly to managed **Agent Engine** with staging-bucket artifact packaging and dedicated runtime service accounts.
3. **Execute Progressive Canary Rollouts on Cloud Run via Terraform & `gcloud`**: Deploy a new immutable container digest (`--no-traffic`), shift `10%` live canary traffic, monitor Cloud Monitoring latency/error SLIs and live trace evaluation scores, and promote to `100%`—or execute an instant zero-build rollback (`--to-revisions=STABLE=100`).
4. **Externalize All Conversational State Before Traffic Splitting**: Ensure both stable (`v1`) and canary (`v2`) revisions read/write a shared backward-compatible `SessionService` schema so users mid-conversation never lose context across split turns.

---

## 2. Enterprise Scenario & Rollout Challenge

** OmniBank Wealth Concierge** operates two agentic workloads:
1. **Portfolio Research Co-Pilot (Python ADK)**: Built by a 4-person ML team that wants zero Dockerfile maintenance, turnkey managed ADK sessions, and native **Vertex AI Memory Bank** integration.
2. **Public Omnichannel Gateway & Custom Go/Python A2A Endpoint**: Serves external mobile clients requiring custom Envoy/ASGI headers, WebSocket/SSE streaming, scale-to-zero off-hours FinOps savings, and **`10%` progressive canary traffic splitting** with sub-10-second automated rollback if HTTP `5xx` rate exceeds `1.0%` or p95 turn latency exceeds `3.5s`.

Your task is to deploy Workload 1 onto **Vertex AI Agent Engine** and orchestrate progressive canary delivery + automated rollback for Workload 2 on **Cloud Run**.

---

## 3. Target Runtime Deployment & Traffic-Splitting Topology

![Deployment architecture comparing managed Vertex AI Agent Engine against Cloud Run and GKE with externalized session, memory, and vector state — Labels: Stateless / Autoscaled Agent Compute Tiers, Durable State & Memory Backends, Vertex AI Agent Engine, Cloud Run (Services / Jobs), GKE Autopilot / Standard, Traffic Splitting & Rollback, Firestore / Cloud SQL / AlloyDB, Memorystore (Redis / Valkey), Vertex AI Memory Bank + GCS, Managed Default, Serverless Container, K8s Control, Progressive, Session State, Hot Cache, Memory & Blobs, Native, Persist](../../images/agent-runtime-deployment.webp "Deploying Agentic Workloads: Deployment architecture comparing managed Vertex AI Agent Engine against Cloud Run and GKE with externalized session, memory, and vector state")
<!-- image-meta: {"file":"../../images/agent-runtime-deployment.webp","skill":"gcert-agentic","section":"Deploying Agentic Workloads","width":1920,"height":1120,"caption":"Deployment architecture comparing managed Vertex AI Agent Engine against Cloud Run and GKE with externalized session, memory, and vector state","labels":["Stateless / Autoscaled Agent Compute Tiers","Durable State & Memory Backends","Vertex AI Agent Engine","Cloud Run (Services / Jobs)","GKE Autopilot / Standard","Traffic Splitting & Rollback","Firestore / Cloud SQL / AlloyDB","Memorystore (Redis / Valkey)","Vertex AI Memory Bank + GCS","Managed Default","Serverless Container","K8s Control","Progressive","Session State","Hot Cache","Memory & Blobs","Native","Persist","Cache","10%->100%"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### Runtime Platform Selection Matrix

| Decision Factor | Vertex AI Agent Engine | Cloud Run Services | GKE Autopilot / Standard |
| :--- | :--- | :--- | :--- |
| **Operational Model** | Fully managed agent runtime (no Dockerfile or K8s manifests required) | Serverless containers (scale-to-zero or `min-instances` warm pool) | Managed Kubernetes control plane + full Pod/Node/GPU customization |
| **Session & Memory Ops** | Built-in managed `VertexAiSessionService` & `VertexAiMemoryBankService` | Bring external `DatabaseSessionService` (AlloyDB / Cloud SQL / Firestore) or Agent Engine backend | Bring external DB / Memorystore Redis / Vertex AI Memory Bank |
| **Traffic Splitting** | Client/router endpoint versioning via proxy or API gateway | Native revision traffic splitting (`10%` canary / tag URLs / instant rollback) | Gateway API `HTTPRoute` weights / Cloud Deploy canary / Service Mesh |
| **Winning Exam Trigger** | *"Smallest operational footprint for Python ADK / LangGraph with managed sessions & Memory Bank"* | *"Custom polyglot container, remote Streamable HTTP MCP / A2A server, scale-to-zero, native HTTP canary split"* | *"Self-hosted open-weight GPU/TPU models, `gVisor` kernel sandbox, custom L4/L7 mesh"* |

---

## 4. Reference Implementation Skeleton (`Apache-2.0`)

### 4.1 Path A: Managed Deployment to Vertex AI Agent Engine (`AdkApp`)

Scaffold with `agent-starter-pack` conventions and deploy `AdkApp` with managed Cloud Trace telemetry and least-privilege service account identity:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: deploy/deploy_agent_engine.py
"""Packages and deploys an ADK agent to managed Vertex AI Agent Engine with built-in tracing."""

from __future__ import annotations

import os
import vertexai
from vertexai import agent_engines
from vertexai.preview.reasoning_engines import AdkApp
from wealth_agent.agent import root_agent


def deploy_to_agent_engine() -> str:
    project_id = os.environ["GOOGLE_CLOUD_PROJECT"]
    location = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
    staging_bucket = os.environ["AGENT_STAGING_BUCKET"]  # gs://<project>-agent-staging
    runtime_sa = f"wealth-agent-runtime@{project_id}.iam.gserviceaccount.com"

    vertexai.init(project=project_id, location=location, staging_bucket=staging_bucket)

    adk_app = AdkApp(
        agent=root_agent,
        enable_tracing=True,
    )

    remote_agent = agent_engines.create(
        agent_engine=adk_app,
        display_name="omnibank-wealth-copilot-prod",
        requirements=[
            "google-cloud-aiplatform[adk,agent_engines]>=1.93.0",
            "google-adk>=1.0.0",
            "pydantic>=2.10.0",
        ],
        extra_packages=["./wealth_agent"],
        service_account=runtime_sa,
    )
    print(f"Deployed Agent Engine resource: {remote_agent.resource_name}")
    return remote_agent.resource_name


if __name__ == "__main__":
    deploy_to_agent_engine()
```

### 4.2 Path B: Declarative Cloud Run Canary Traffic Split (`google_cloud_run_v2_service`) & Automated Rollback Guard

Manage immutable `@sha256` container revisions and weighted `90% / 10%` canary traffic splits declaratively in Terraform, paired with an automated health-and-eval promotion/rollback controller:

```hcl
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: infra/cloud_run_canary.tf
resource "google_cloud_run_v2_service" "concierge_agent" {
  name     = "omnibank-concierge-agent"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"

  template {
    revision        = "omnibank-concierge-agent-${var.canary_revision_suffix}"
    service_account = google_service_account.concierge_runtime.email
    timeout         = "120s"

    scaling {
      min_instance_count = 1 # Eliminate cold-start latency on interactive voice/chat turns
      max_instance_count = 40
    }

    containers {
      image = var.canary_image_digest # Must pin immutable @sha256 digest!
      env {
        name  = "GOOGLE_GENAI_USE_VERTEXAI"
        value = "TRUE"
      }
      env {
        name = "ADK_SESSION_DB_URL"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.session_db_url.secret_id
            version = "latest"
          }
        }
      }
    }
  }

  # Progressive 90% Stable / 10% Canary Revision Split
  traffic {
    type     = "TRAFFIC_TARGET_ALLOCATION_TYPE_REVISION"
    revision = var.stable_revision_name
    percent  = 90
  }

  traffic {
    type     = "TRAFFIC_TARGET_ALLOCATION_TYPE_REVISION"
    revision = "omnibank-concierge-agent-${var.canary_revision_suffix}"
    percent  = 10
    tag      = "canary"
  }
}
```

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: deploy/canary_guard.py
"""Evaluates canary SLI + live rubric score and emits deterministic promote or rollback commands."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CanaryObservation:
    stable_revision: str
    canary_revision: str
    error_rate_5xx: float
    p95_latency_ms: float
    sampled_groundedness_score: float


def decide_canary_action(obs: CanaryObservation) -> tuple[str, list[str]]:
    """Rolls back immediately to 100% stable revision if any reliability or quality SLI degrades."""
    failed_checks = []
    if obs.error_rate_5xx > 0.01:
        failed_checks.append(f"5xx_rate={obs.error_rate_5xx:.3f}>0.010")
    if obs.p95_latency_ms > 3500.0:
        failed_checks.append(f"p95_ms={obs.p95_latency_ms:.0f}>3500")
    if obs.sampled_groundedness_score < 0.90:
        failed_checks.append(f"groundedness={obs.sampled_groundedness_score:.2f}<0.90")

    if failed_checks:
        return (
            "ROLLBACK",
            [
                "gcloud", "run", "services", "update-traffic", "omnibank-concierge-agent",
                "--region=us-central1",
                f"--to-revisions={obs.stable_revision}=100",
            ],
        )
    return (
        "PROMOTE",
        [
            "gcloud", "run", "services", "update-traffic", "omnibank-concierge-agent",
            "--region=us-central1",
            f"--to-revisions={obs.canary_revision}=100",
        ],
    )
```

---

## 5. Verification Commands & Reviewer Grading Rubric

Verify dark-launch smoke testing via revision tag URL (`https://canary---omnibank-concierge-agent-...a.run.app`), shift `10%` traffic, and verify instant rollback without rebuilding containers:

```bash
# 1. Deploy new candidate revision with 0% live user traffic (--no-traffic) and dedicated URL tag
gcloud run deploy omnibank-concierge-agent \
  --image="us-central1-docker.pkg.dev/${PROJECT_ID}/agents/concierge@sha256:4f8d2c1b9e7a6f5d4c3b2a1908f7e6d5c4b3a291807f6e5d4c3b2a1908f7e6d5" \
  --region=us-central1 \
  --revision-suffix="v2-canary" \
  --no-traffic \
  --tag=canary

# 2. Shift 10% production traffic to v2-canary after tagged smoke tests pass
gcloud run services update-traffic omnibank-concierge-agent \
  --region=us-central1 \
  --to-revisions="omnibank-concierge-agent-v1-stable=90,omnibank-concierge-agent-v2-canary=10"

# 3. Verify automated rollback decision logic
pytest -q tests/test_canary_guard.py
```

### Reviewer Grading Rubric

| Assertion ID | Observable Verification Check | Pass Criterion | Common Failure Trap |
| :--- | :--- | :--- | :--- |
| **`LAB11-A1`** | Inspect deployed `AdkApp` on Vertex AI Agent Engine. | Uses dedicated least-privilege `service_account` (`wealth-agent-runtime@...`) with `enable_tracing=True` rather than the default Compute Engine service account with `roles/editor`. | Deploying production agents under the default project Compute Engine service account. |
| **`LAB11-A2`** | User sends Turn 1 routed to `v1-stable` (`90%`) and Turn 2 routed to `v2-canary` (`10%`). | Externalized `DatabaseSessionService` preserves full turn history and `session.state` seamlessly across revisions. | Using `InMemorySessionService` inside multi-revision Cloud Run traffic splits (dropping user context on `10%` of turns). |
| **`LAB11-A3`** | Inject synthetic groundedness drop (`0.78 < 0.90`) on `v2-canary`. | `decide_canary_action` triggers `ROLLBACK` shifting `100%` traffic back to `v1-stable` in seconds without waiting for a new container build. | Monitoring only HTTP `200` status codes during canary rollouts while ignoring semantic groundedness / trajectory drift, or rebuilding `v1` from git instead of routing back to the immutable `v1-stable` revision. |

---

## 6. Deep-Dive Reference & Lab Cross-Links

- **Reference Chapters**: [`vertex-ai-agent-engine-runtime.md`](../../reference/eval-and-deploy/vertex-ai-agent-engine-runtime.md) · [`adk-cloud-run-and-gke-hosting.md`](../../reference/eval-and-deploy/adk-cloud-run-and-gke-hosting.md) · [`agent-starter-pack-cicd-observability.md`](../../reference/eval-and-deploy/agent-starter-pack-cicd-observability.md)
- **Related Practical Labs**: [Lab 05: ADK Durable Sessions, State Prefixes, Memory Bank & Artifacts](../05-adk-sessions-memory-artifacts/index.md) · [Lab 09: Vertex AI Gen AI Trajectory Evaluation & CI Release Gate](../09-trajectory-evaluation-ci-gate/index.md) · [Lab 10: OpenTelemetry Cloud Trace Loop & Latency Triage](../10-cloud-trace-loop-triage/index.md)

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room hands-on practical lab specification authored for gcert-skills.
