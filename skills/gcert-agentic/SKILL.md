---
name: gcert-agentic
description: Zero-RAG Google Cloud Professional Agentic Architect Deep Skill covering all 5 GA exam sections (Low-Code Studios, Coding Agents, ADK/MCP/A2A/RAG Custom Agents, Trajectory Evaluation & Deployment, and Model Armor / Agent Gateway / Identity Governance), 12 hands-on lab challenges, EXIF-tagged WebP topologies, and calibrated benchmark decks.
---

# Google Cloud Professional Agentic Architect Skill (`skill://gcert-agentic/`)

> [!NOTE]
> Independent open-source Agent Skill for preparing for the **Google Cloud Professional Agentic Architect** certification. Not affiliated with, endorsed by, or sponsored by Google LLC. Google Cloud, Vertex AI, Gemini, Agent Development Kit, Model Armor, and related marks are trademarks of Google LLC.

This Deep Skill provides a self-contained, zero-RAG architectural corpus, framework decision matrices, 12 clean-room `Apache-2.0` hands-on lab challenges, EXIF-indexed topology diagrams, and portable assessment decks covering **Part 1 (Proctored Scenario Exam)** and **Part 2 (Hands-On Practical Execution)** of the **Google Cloud Professional Agentic Architect** certification (`1-year` validity).

---

## 1. Progressive Disclosure Navigation Spine

Traverse the four-tier spine deterministically rather than loading bulk chapters blindly:

| Tier | Path | Role & When to Read |
| :--- | :--- | :--- |
| **1. Playbook** | `SKILL.md` | 5-section blueprint weights, query recipes, and agentic scenario/lab authoring rubric |
| **2. Catalog & Decision Graphs** | [`catalog.json`](catalog.json) · [`taxonomy.md`](taxonomy.md) | JSONPath-queryable manifest and Mermaid orchestration, protocol, RAG, and security decision trees |
| **3. Domain & Lab Indices** | `sections/<nn-slug>/index.md` · `labs/<nn-slug>/index.md` | Objective breakdowns, managed-vs-custom matrices, distractor traps, and hands-on lab specifications |
| **4. Reference, Figures & Decks** | `reference/<domain>/<topic>.md` · `images/*.webp` · `decks/**/*.md` | Pinned `Apache-2.0` / `CC-BY-4.0` / clean-room reference chapters, EXIF-tagged WebP figures, and diagnostic/clinic/mock decks |

---

## 2. Exam Blueprint Sections & Domain Indices

| Section | Approx. Weight | Domain Index | Core Technologies & Architectural Trade-Offs |
| :--- | :--- | :--- | :--- |
| **Section 1** | `~13%` | [Building Agents Using Low-Code Tools](sections/01-low-code-agents/index.md) | Gemini Enterprise, Workflow Builder, Customer Experience Agent Studio (Pages, Transition Routes, Event Handlers, Playbooks), Agent Search multimodal/ACL grounding |
| **Section 2** | `~17%` | [Using Coding Agents for Application Development](sections/02-coding-agents/index.md) | Developer coding agents (CLI/SDK/IDE orchestrators), progressive skills & workspace rules, scoped MCP server boundaries, hermetic Cloud Run Jobs & GKE Sandbox (`gVisor`) |
| **Section 3** | `~33%` | [Developing Custom Agents](sections/03-developing-custom-agents/index.md) | **Agent Development Kit (ADK)** (`LlmAgent`, `SequentialAgent`, `ParallelAgent`, `LoopAgent`, callbacks, confirmations, `SessionService`, `MemoryService`, `ArtifactService`), **MCP**, **A2A**, Vertex AI RAG Engine & Vector Search |
| **Section 4** | `~22%` | [Evaluating and Deploying Agentic Workflows](sections/04-evaluating-and-deploying/index.md) | **Vertex AI Gen AI Evaluation Service** (golden datasets, trajectory metrics, adaptive rubric autoraters), OpenTelemetry Cloud Trace loop/latency debugging, **Agent Engine** vs. **Cloud Run** vs. **GKE** |
| **Section 5** | `~15%` | [Securing and Governing Agentic Workflows](sections/05-security-and-governance/index.md) | **Model Armor** (direct & indirect prompt-injection defense), **Agent Gateway** (L7 MCP/A2A proxy), **Agent Identity** + **Principal Access Boundary (PAB)** + OAuth 2.0 delegation, **Agent Registry**, **Sensitive Data Protection (SDP)**, HITL gates |

---

## 3. Hands-On Practical Lab Challenges (`labs/` — Part 2 Preparation)

Passing Part 1 unlocks mandatory hands-on build and troubleshooting labs. The 12 clean-room `Apache-2.0` lab specifications under `labs/` rehearse every practical competency:

1. [Lab 01: CX Agent Studio Hybrid Deterministic Flow + Generative Playbook](labs/01-cx-agent-studio-hybrid-flow/index.md)
2. [Lab 02: Coding Agent Configuration with Scoped MCP & GKE Sandbox (`gVisor`)](labs/02-coding-agent-mcp-sandbox/index.md)
3. [Lab 03: ADK Multi-Agent Orchestration (`SequentialAgent`, `ParallelAgent`, `LoopAgent`)](labs/03-adk-multi-agent-topologies/index.md)
4. [Lab 04: ADK Deterministic Callbacks, Guardrails & HITL Tool Confirmations](labs/04-adk-callbacks-and-hitl/index.md)
5. [Lab 05: ADK Durable Sessions, State Prefixes, Memory Bank & ArtifactService](labs/05-adk-sessions-memory-artifacts/index.md)
6. [Lab 06: Remote Streamable HTTP MCP Server on Cloud Run with `McpToolset`](labs/06-streamable-http-mcp-cloud-run/index.md)
7. [Lab 07: Cross-Runtime Agent2Agent (A2A) Agent Card, Task Lifecycle & TCK Conformance](labs/07-a2a-interoperability-and-tck/index.md)
8. [Lab 08: Hybrid Enterprise RAG with Document AI Layout Chunking, Vector Search & Ranking API](labs/08-enterprise-rag-vector-reranking/index.md)
9. [Lab 09: Vertex AI Gen AI Trajectory Evaluation & CI/CD Release Gating](labs/09-trajectory-evaluation-ci-gate/index.md)
10. [Lab 10: Production Troubleshooting with OpenTelemetry Cloud Trace (Loops & Tail Latency)](labs/10-cloud-trace-loop-triage/index.md)
11. [Lab 11: Deploying & Canary-Routing Agents Across Vertex AI Agent Engine and Cloud Run](labs/11-agent-engine-and-cloud-run-deploy/index.md)
12. [Lab 12: Zero-Trust Agent Governance with Agent Gateway, Agent Identity (PAB), Registry & Model Armor](labs/12-agent-gateway-identity-model-armor/index.md)

---

## 4. Query Recipes

1. **JSONPath over `catalog.json`**:
   - Filter Section 3 ADK/protocol references: `$.references[?(@.section=='03-developing-custom-agents')]`
   - List all 12 hands-on lab specifications: `$.labs[*]`
   - Inspect figure callout labels without pixel scans: `$.figures[*]`
2. **Zero-Scan Visual Fluency**:
   - Every `.webp` figure in `images/` embeds `ImageDescription`, `Artist`, `Copyright`, and `UserComment` UTF-8 JSON in its RIFF `EXIF` chunk and pairs 1:1 with `<!-- image-meta: {...} -->` in reference/section/lab Markdown.
   - Inside `decks/**/*.md`, embed diagrams via canonical `skill://gcert-agentic/images/<slug>.webp` URIs.

---

## 5. Agentic Scenario Drill & Lab Review Rubric

When authoring new assessment cards or reviewing hands-on lab submissions:

1. **Test Architectural Boundaries, Not Marketing Taglines**:
   - Probe *Low-Code vs. ADK* cutovers, *MCP (agent-to-tool) vs. A2A (agent-to-peer-agent)* protocol boundaries, *`trajectory_in_order_match` vs. `trajectory_any_order_match` vs. `trajectory_precision`* metric selection, *indirect prompt injection via poisoned tool outputs* (requiring inline Model Armor on tool responses, not just user ingress!), and *confused-deputy prevention* (Agent Identity + PAB + OAuth 2.0 user delegation vs. shared service accounts).
2. **Homogeneous Plausible Distractors + Mandatory `> ...` Rationales**:
   - Every `- [x]` and `- [ ]` choice must carry an indented `  > ...` rationale blockquote pinpointing the exact operational, security, protocol, or latency constraint that decides the answer.
