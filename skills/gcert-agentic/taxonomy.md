# Professional Agentic Architect Decision Taxonomy (`skill://gcert-agentic/taxonomy.md`)

Master visual decision trees and corpus map for the **Google Cloud Professional Agentic Architect** (`gcert-agentic`) Deep Skill. Return to [`SKILL.md`](SKILL.md) for query recipes or inspect [`catalog.json`](catalog.json) for machine-readable indexes.

---

## 1. Agent Construction & Runtime Selection Decision Tree

```mermaid
flowchart TD
    START["Agentic Workload Requirement"] --> WHO{"Builder Persona & Logic Complexity?"}

    WHO -->|"Business / workforce automation w/o custom code"| GEM["Gemini Enterprise + Workflow Builder"]
    WHO -->|"Omnichannel contact center (voice/chat + compliance gates)"| CX["CX Agent Studio (Deterministic Pages/Routes + Generative Playbooks)"]
    WHO -->|"Software engineering / repo automation"| CODE["Coding Agent (CLI/SDK + Skills + Scoped MCP + GKE gVisor / Cloud Run Job)"]
    WHO -->|"Custom programmatic control, callbacks & multi-agent graphs"| ADK["Agent Development Kit (ADK)"]

    ADK --> HOST{"Production Hosting Constraint?"}
    HOST -->|"Turnkey ADK session/memory ops, fastest time-to-prod"| AE["Vertex AI Agent Engine (Managed Agent Runtime)"]
    HOST -->|"Custom stateless container / MCP or A2A server / scale-to-zero"| CRUN["Cloud Run Services / Jobs"]
    HOST -->|"Custom GPU/TPU serving, gVisor kernel sandbox, service mesh"| GKE["GKE Autopilot / Standard"]
```

---

## 2. Multi-Agent Orchestration & Protocol Boundary Decision Tree

```mermaid
flowchart TD
    ORCH["Coordination & Integration Problem"] --> BOUND{"Same Codebase vs. Cross-Boundary?"}

    BOUND -->|"In-process ADK multi-agent orchestration"| FLOW{"Control Flow Determinism?"}
    FLOW -->|"Strict fixed pipeline Stage A -> B -> C"| SEQ["SequentialAgent (shared session.state output_key)"]
    FLOW -->|"Independent concurrent fan-out branches"| PAR["ParallelAgent (distinct output_key per branch)"]
    FLOW -->|"Iterative draft/critique until quality gate"| LOOP["LoopAgent (escalate=True + max_iterations ceiling)"]
    FLOW -->|"Dynamic intent-driven specialist routing"| LLM["LlmAgent Coordinator (sub_agents transfer_to_agent)"]

    BOUND -->|"External capability integration"| EXT{"Stateless Tool/Data vs. Autonomous Peer Agent?"}
    EXT -->|"Deterministic tool, DB query, or resource schema"| MCP["Model Context Protocol (MCP: stdio local ONLY; Streamable HTTP + OAuth 2.1 remote)"]
    EXT -->|"Opaque autonomous specialist w/ own memory & multi-turn tasks"| A2A["Agent2Agent Protocol (A2A: /.well-known/agent.json + Task lifecycle)"]
```

---

## 3. Enterprise RAG, State & Memory Tiering Decision Tree

```mermaid
flowchart TD
    STATE["Knowledge & State Persistence"] --> KIND{"Knowledge Corpus vs. Conversational State?"}

    KIND -->|"Enterprise knowledge grounding (RAG)"| RAGCTL{"Need custom chunking/embeddings/reranker?"}
    RAGCTL -->|"Turnkey SaaS connectors + source ACL enforcement"| ASEARCH["Agent Search (Vertex AI Search Data Stores)"]
    RAGCTL -->|"Managed custom RAG orchestration"| RAGE["Vertex AI RAG Engine + Document AI Layout Parser"]
    RAGCTL -->|"Sub-10ms custom hybrid dense+sparse ANN + cross-encoder"| VEC["Vertex AI Vector Search + Vertex AI Ranking API"]

    KIND -->|"Agent state & artifacts"| LIFE{"Lifetime & Payload Shape?"}
    LIFE -->|"Single turn scratchpad"| TEMP["ADK session.state['temp:*'] (discarded after turn)"]
    LIFE -->|"Active multi-turn conversation thread"| SESS["ADK SessionService (Agent Engine / Firestore / AlloyDB)"]
    LIFE -->|"Cross-session personalized long-term recall"| MEMB["ADK MemoryService (Vertex AI Memory Bank)"]
    LIFE -->|"Large binary/PDF/CSV/image payloads"| ART["ADK ArtifactService (GCS versioned blobs, zero prompt bloat)"]
```

---

## 4. Zero-Trust Agent Security & Evaluation Decision Tree

```mermaid
flowchart TD
    GOV["Security, Governance & Evaluation"] --> AXIS{"Control Plane vs. Quality Plane?"}

    AXIS -->|"Security & Policy Enforcement"| THREAT{"Primary Threat Vector?"}
    THREAT -->|"Direct jailbreak OR indirect prompt injection in tool/RAG data"| ARMOR["Model Armor (inline on ingress, tool outputs & egress)"]
    THREAT -->|"PII / credentials leaking into prompts or logs"| SDP["Sensitive Data Protection (de-identify / redact templates)"]
    THREAT -->|"Shadow MCP servers & dynamic JSON-RPC routing"| AGW["Agent Gateway + Agent Registry"]
    THREAT -->|"Confused-deputy & over-privileged shared service accounts"| AID["Agent Identity + Principal Access Boundary (PAB) + OAuth 2.0 OBO"]
    THREAT -->|"High-stakes destructive / financial tool mutations"| HITL["ADK before_tool_callback / require_confirmation HITL gate"]

    AXIS -->|"Evaluation & Observability"| EVAL{"Offline Gate vs. Live Production?"}
    EVAL -->|"Verify exact step-by-step tool sequence"| TEXACT["Gen AI Eval: trajectory_exact_match / trajectory_in_order_match"]
    EVAL -->|"Order-independent parallel tool gathering"| TANY["Gen AI Eval: trajectory_any_order_match / precision / recall"]
    EVAL -->|"Response groundedness & rubric quality"| AUTO["Gen AI Eval: Adaptive Rubric Autoraters (pointwise & pairwise)"]
    EVAL -->|"Live reasoning loops & p99 tool latency"| TRACE["OpenTelemetry -> Cloud Trace + Cloud Logging"]
```

---

## 5. Complete Skill Directory

### Exam Domain Sections (`sections/`)
1. [Section 1: Building Agents Using Low-Code Tools (~13%)](sections/01-low-code-agents/index.md)
2. [Section 2: Using Coding Agents for Application Development (~17%)](sections/02-coding-agents/index.md)
3. [Section 3: Developing Custom Agents (~33%)](sections/03-developing-custom-agents/index.md)
4. [Section 4: Evaluating and Deploying Agentic Workflows (~22%)](sections/04-evaluating-and-deploying/index.md)
5. [Section 5: Securing and Governing Agentic Workflows (~15%)](sections/05-security-and-governance/index.md)

### Hands-On Lab Specifications (`labs/`)
- [01: CX Agent Studio Hybrid Deterministic Flow + Playbook](labs/01-cx-agent-studio-hybrid-flow/index.md)
- [02: Coding Agent Scoped MCP & GKE Sandbox (`gVisor`)](labs/02-coding-agent-mcp-sandbox/index.md)
- [03: ADK Multi-Agent Topologies (`Sequential`, `Parallel`, `Loop`)](labs/03-adk-multi-agent-topologies/index.md)
- [04: ADK Callbacks, Guardrails & HITL Confirmations](labs/04-adk-callbacks-and-hitl/index.md)
- [05: ADK Durable Sessions, State Prefixes, Memory Bank & Artifacts](labs/05-adk-sessions-memory-artifacts/index.md)
- [06: Remote Streamable HTTP MCP Server on Cloud Run](labs/06-streamable-http-mcp-cloud-run/index.md)
- [07: Cross-Runtime A2A Agent Card, Tasks & TCK Verification](labs/07-a2a-interoperability-and-tck/index.md)
- [08: Enterprise RAG with Layout Chunking, Vector Search & Reranking](labs/08-enterprise-rag-vector-reranking/index.md)
- [09: Vertex AI Gen AI Trajectory Evaluation & CI Release Gate](labs/09-trajectory-evaluation-ci-gate/index.md)
- [10: OpenTelemetry Cloud Trace Loop & Latency Triage](labs/10-cloud-trace-loop-triage/index.md)
- [11: Deploying & Canary-Routing on Agent Engine vs. Cloud Run](labs/11-agent-engine-and-cloud-run-deploy/index.md)
- [12: Zero-Trust Agent Gateway, Agent Identity (PAB), Registry & Model Armor](labs/12-agent-gateway-identity-model-armor/index.md)

### Portable Assessment Decks (`decks/`)
- **Diagnostic**: [`agentic-trailhead-diagnostic.md`](decks/diagnostic/agentic-trailhead-diagnostic.md)
- **Domain Adversarial Clinics**:
  - [`01-low-code-and-cx-studio.md`](decks/clinics/01-low-code-and-cx-studio.md)
  - [`02-coding-agents-mcp-sandboxes.md`](decks/clinics/02-coding-agents-mcp-sandboxes.md)
  - [`03-adk-mcp-a2a-rag.md`](decks/clinics/03-adk-mcp-a2a-rag.md)
  - [`04-trajectory-eval-and-deployment.md`](decks/clinics/04-trajectory-eval-and-deployment.md)
  - [`05-model-armor-identity-governance.md`](decks/clinics/05-model-armor-identity-governance.md)
- **Full 50-Question Proctored-Scale Benchmark Mock**:
  - [`agentic-mock-01.md`](decks/mocks/agentic-mock-01.md)
