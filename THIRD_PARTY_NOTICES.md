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

*Individual `docs.cloud.google.com` page entries are appended here and in per-chapter `## Attribution & Provenance` footers as skill corpora are built.*

---

## 3. Excluded & Clean-Room Boundaries

The build pipeline mechanically blocks non-CC certification landing pages (`cloud.google.com/learn/**`), standalone non-CC PDFs (`services.google.com/**`), non-CC product docs (`antigravity.google/**`), gated lab instructions (`skills.google`, `cloudskillsboost.google`, `qwiklabs.com`), and all exam-dump sites. Enterprise case-study clinics, Section 2 coding-agent guides, architecture decision matrices, SVG-derived diagrams, hands-on lab challenges, and benchmark assessment decks are authored clean-room under `CC-BY-4.0` and `Apache-2.0`.
