# Third-Party Notices and Upstream Attribution

This file is deterministically generated from [`sources.lock.json`](sources.lock.json) by `tools/license_gate.py`.
Do not edit manually; run `npm run notices` after updating `sources.lock.json`.

`gcert-skills` is an independent open-source project and is not affiliated with, endorsed by, or sponsored by Google LLC.
Google Cloud, Vertex AI, Gemini, BigQuery, Kubernetes, and related marks are trademarks of Google LLC.

---

## 1. Open-Source Git Repositories (`Apache-2.0` / `MIT` / `CC-BY-4.0`)

| Source ID | Repository | Pinned Commit | License | Copyright Holder | Scope in `gcert-skills` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `google-adk-docs` | [google/adk-docs](https://github.com/google/adk-docs) | [`3687c0400d06`](https://github.com/google/adk-docs/tree/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a) | [`Apache-2.0`](https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/LICENSE) | Google LLC | Agent Development Kit (ADK) architecture, multi-agent topologies, callbacks, sessions, memory, and Agent Registry integration |
| `google-adk-python` | [google/adk-python](https://github.com/google/adk-python) | [`580c24ee4a96`](https://github.com/google/adk-python/tree/580c24ee4a96436b039dbabd41f403f1719c791d) | [`Apache-2.0`](https://github.com/google/adk-python/blob/580c24ee4a96436b039dbabd41f403f1719c791d/LICENSE) | Google LLC | ADK Python runtime contracts, tool/callback signatures, and evaluation primitives for hands-on lab verification |
| `gcp-agent-starter-pack` | [GoogleCloudPlatform/agent-starter-pack](https://github.com/GoogleCloudPlatform/agent-starter-pack) | [`0db0669e17a6`](https://github.com/GoogleCloudPlatform/agent-starter-pack/tree/0db0669e17a61c4581075fd0a258b8b8153ac812) | [`Apache-2.0`](https://github.com/GoogleCloudPlatform/agent-starter-pack/blob/0db0669e17a61c4581075fd0a258b8b8153ac812/LICENSE) | Google LLC | Production deployment templates for Vertex AI Agent Engine, Cloud Run, GKE, Terraform IaC, and CI/CD evaluation pipelines |
| `gcp-generative-ai` | [GoogleCloudPlatform/generative-ai](https://github.com/GoogleCloudPlatform/generative-ai) | [`c59d1f3e8166`](https://github.com/GoogleCloudPlatform/generative-ai/tree/c59d1f3e816697cc441fa8b233a009dc27ece729) | [`Apache-2.0`](https://github.com/GoogleCloudPlatform/generative-ai/blob/c59d1f3e816697cc441fa8b233a009dc27ece729/LICENSE) | Google LLC | Vertex AI RAG Engine, Vector Search, grounding, and Gen AI Evaluation Service trajectory/autorater patterns |
| `a2a-protocol` | [a2aproject/A2A](https://github.com/a2aproject/A2A) | [`bdd9c9edfaeb`](https://github.com/a2aproject/A2A/tree/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9) | [`Apache-2.0`](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/LICENSE) | The A2A Project Authors | Agent2Agent (A2A) protocol specification, Agent Cards, Task lifecycles, streaming events, and transport bindings |
| `model-context-protocol` | [modelcontextprotocol/modelcontextprotocol](https://github.com/modelcontextprotocol/modelcontextprotocol) | [`450c57594cee`](https://github.com/modelcontextprotocol/modelcontextprotocol/tree/450c57594cee209b626f2fa339f621eeb5caec3e) | [`Apache-2.0 AND MIT AND CC-BY-4.0`](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/450c57594cee209b626f2fa339f621eeb5caec3e/LICENSE) | Anthropic, PBC and Model Context Protocol contributors | Model Context Protocol (MCP) specification, Streamable HTTP and stdio transports, capabilities, and OAuth 2.1 authorization |

---

## 2. Google Cloud Technical Documentation (`CC-BY-4.0` & `Apache-2.0`)

Where reference chapters adapt pages from `https://docs.cloud.google.com/**`, each source page is mechanically verified at ingestion time to carry Google's Creative Commons Attribution 4.0 grant:

> Except as otherwise noted, the content of this page is licensed under the [Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/), and code samples are licensed under the [Apache 2.0 License](https://www.apache.org/licenses/LICENSE-2.0).

| Source ID | Target Skill | Upstream Documentation Page | Prose License | Code License |
| :--- | :--- | :--- | :--- | :--- |
| `pca-well-architected-framework` | `gcert-pca` | [Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-disaster-recovery-planning` | `gcert-pca` | [Disaster Recovery Scenarios and Planning Guide](https://docs.cloud.google.com/architecture/dr-scenarios-planning-guide) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-migration-foundation` | `gcert-pca` | [Migrate to Google Cloud: Getting Started & Foundations](https://docs.cloud.google.com/architecture/migration-to-gcp-getting-started) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-compute-engine-instances` | `gcert-pca` | [Compute Engine Virtual Machines and Instance Groups](https://docs.cloud.google.com/compute/docs/instances) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-gke-cluster-architecture` | `gcert-pca` | [Google Kubernetes Engine (GKE) Cluster Architecture & Autopilot](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/cluster-architecture) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-cloud-run-architecture` | `gcert-pca` | [Cloud Run Serverless Containers & Jobs Overview](https://docs.cloud.google.com/run/docs/overview/what-is-cloud-run) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-shared-vpc` | `gcert-pca` | [Shared VPC Host and Service Project Architecture](https://docs.cloud.google.com/vpc/docs/shared-vpc) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-private-service-connect` | `gcert-pca` | [Private Service Connect (PSC) Endpoints, Backends & Service Attachments](https://docs.cloud.google.com/vpc/docs/private-service-connect) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-cloud-interconnect-hybrid` | `gcert-pca` | [Cloud Interconnect & Hybrid Network Connectivity](https://docs.cloud.google.com/network-connectivity/docs/interconnect/concepts/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-choosing-load-balancer` | `gcert-pca` | [Choosing a Cloud Load Balancer (Global vs. Regional, L7 vs. L4)](https://docs.cloud.google.com/load-balancing/docs/choosing-load-balancer) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-cloud-storage-classes` | `gcert-pca` | [Cloud Storage Classes, Autoclass & Object Lifecycle Management](https://docs.cloud.google.com/storage/docs/storage-classes) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-cloud-spanner-architecture` | `gcert-pca` | [Cloud Spanner Instances, Replication & External Consistency](https://docs.cloud.google.com/spanner/docs/instances) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-alloydb-overview` | `gcert-pca` | [AlloyDB for PostgreSQL Architecture & HTAP Performance](https://docs.cloud.google.com/alloydb/docs/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-bigtable-overview` | `gcert-pca` | [Cloud Bigtable Wide-Column Architecture & Schema Design](https://docs.cloud.google.com/bigtable/docs/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-bigquery-architecture` | `gcert-pca` | [BigQuery Enterprise Data Warehouse & Lakehouse Introduction](https://docs.cloud.google.com/bigquery/docs/introduction) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-pubsub-event-ingestion` | `gcert-pca` | [Pub/Sub Global Messaging & Event-Driven Ingestion](https://docs.cloud.google.com/pubsub/docs/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-resource-hierarchy` | `gcert-pca` | [Google Cloud Resource Hierarchy (Organizations, Folders & Projects)](https://docs.cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-iam-overview` | `gcert-pca` | [IAM Allow, Deny Policies & Principal Access Control](https://docs.cloud.google.com/iam/docs/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-vpc-service-controls` | `gcert-pca` | [VPC Service Controls Perimeters, Bridges & Ingress/Egress Rules](https://docs.cloud.google.com/vpc-service-controls/docs/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-cloud-kms-encryption` | `gcert-pca` | [Cloud Key Management Service (CMEK, Cloud HSM & Cloud EKM)](https://docs.cloud.google.com/kms/docs/resource-hierarchy) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-slo-monitoring` | `gcert-pca` | [Service Monitoring, SLIs, SLOs & Error Budget Alerting](https://docs.cloud.google.com/stackdriver/docs/solutions/slo-monitoring) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-cloud-deploy-progressive` | `gcert-pca` | [Cloud Deploy Managed Continuous Delivery Pipelines](https://docs.cloud.google.com/deploy/docs/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `pca-infrastructure-manager-iac` | `gcert-pca` | [Infrastructure Manager Managed Terraform Provisioning](https://docs.cloud.google.com/infrastructure-manager/docs/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-vertex-search-docs` | `gcert-agentic` | [Vertex AI Search & Agent Builder Enterprise Grounding](https://docs.cloud.google.com/generative-ai-app-builder/docs) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-gke-sandbox-pods` | `gcert-agentic` | [GKE Sandbox (gVisor) Workload Isolation for Untrusted Code](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/sandbox-pods) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-cloud-run-jobs` | `gcert-agentic` | [Cloud Run Jobs for Ephemeral Containerized Task Execution](https://docs.cloud.google.com/run/docs/create-jobs) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-rag-engine-overview` | `gcert-agentic` | [Vertex AI RAG Engine Architecture & Corpus Orchestration](https://docs.cloud.google.com/gemini/platform/build/rag-engine/rag-overview) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-vector-search-overview` | `gcert-agentic` | [Vertex AI Vector Search Hybrid Dense & Sparse Retrieval](https://docs.cloud.google.com/gemini-enterprise-agent-platform/build/vector-search/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-genai-evaluation` | `gcert-agentic` | [Vertex AI Gen AI Evaluation Service & Adaptive Rubric Autoraters](https://docs.cloud.google.com/gemini/platform/models/evaluation) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-agent-engine-scale` | `gcert-agentic` | [Scaling & Operating Agents on Vertex AI Agent Runtime](https://docs.cloud.google.com/gemini/platform/scale) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-cloud-trace-overview` | `gcert-agentic` | [Cloud Trace Distributed Tracing for Latency & Loop Triage](https://docs.cloud.google.com/trace/docs/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-model-armor-overview` | `gcert-agentic` | [Model Armor Prompt-Injection, Jailbreak & Output Screening](https://docs.cloud.google.com/model-armor/overview) | `CC-BY-4.0` | `Apache-2.0` |
| `agentic-sensitive-data-protection` | `gcert-agentic` | [Sensitive Data Protection (SDP) Discovery, Redaction & Tokenization](https://docs.cloud.google.com/sensitive-data-protection/docs) | `CC-BY-4.0` | `Apache-2.0` |

---

## 3. Excluded & Clean-Room Boundaries

The build pipeline mechanically blocks non-CC certification landing pages (`cloud.google.com/learn/**`), standalone non-CC PDFs (`services.google.com/**`), non-CC product docs (`antigravity.google/**`), gated lab instructions (`skills.google`, `cloudskillsboost.google`, `qwiklabs.com`), and all exam-dump sites. Enterprise case-study clinics, Section 2 coding-agent guides, architecture decision matrices, SVG-derived diagrams, hands-on lab challenges, and benchmark assessment decks are authored clean-room under `CC-BY-4.0` and `Apache-2.0`.
