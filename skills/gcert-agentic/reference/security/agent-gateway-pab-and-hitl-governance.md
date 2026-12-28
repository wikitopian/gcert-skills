# Agent Gateway, Principal Access Boundaries (PAB) & HITL Governance

![Risk-tiered action governance pairing autonomous read-only execution with ADK tool confirmations, human approval queues, immutable audit logs, and kill-switch circuit breakers — Labels: Autonomous Reasoning & Risk Classifier, Deterministic Approval, Audit & Kill-Switch, Agent Proposes Tool Call, Deterministic Risk Policy, Suspended Session State, Authorized Human Reviewer, Circuit Breaker / Kill Switch, Idempotent Mutation + Audit, Proposal, Policy Hook, Paused, HITL Gate, Emergency Stop, Settled, Classify, High Risk, Notify, Signed OK](../../images/hitl-governance-control-loop.webp "Human-in-the-Loop & Enterprise Agent Governance: Risk-tiered action governance pairing autonomous read-only execution with ADK tool confirmations, human approval queues, immutable audit logs, and kill-switch circuit breakers")
<!-- image-meta: {"file":"../../images/hitl-governance-control-loop.webp","skill":"gcert-agentic","section":"Human-in-the-Loop & Enterprise Agent Governance","width":1920,"height":1120,"caption":"Risk-tiered action governance pairing autonomous read-only execution with ADK tool confirmations, human approval queues, immutable audit logs, and kill-switch circuit breakers","labels":["Autonomous Reasoning & Risk Classifier","Deterministic Approval, Audit & Kill-Switch","Agent Proposes Tool Call","Deterministic Risk Policy","Suspended Session State","Authorized Human Reviewer","Circuit Breaker / Kill Switch","Idempotent Mutation + Audit","Proposal","Policy Hook","Paused","HITL Gate","Emergency Stop","Settled","Classify","High Risk","Notify","Signed OK","Halt"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

## 1. Why Traditional L3/L4 Firewalls and Shared Service Accounts Fail Agentic Workloads

Traditional microservice security assumes deterministic call graphs: Service A calls `GET /v1/orders` on Service B using Service A's IAM service account. Autonomous agents break both assumptions simultaneously:

1. **Dynamic JSON-RPC Tool Multiplexing**: Over **MCP** (`POST /mcp` carrying `tools/call`) and **A2A** (`SendMessage`), every tool invocation shares the same HTTP path while the target capability and arguments live inside dynamic JSON-RPC payloads chosen at runtime by an LLM.
2. **The Confused-Deputy Threat**: If an enterprise agent runs under a single shared IAM service account holding access to all HR, Finance, and Engineering tables, a low-privilege user (or an indirect prompt injection inside an external document) can trick the agent into querying executive payroll data that the *agent* can read even though the *requesting user* cannot.

---

## 2. Four-Pillar Zero-Trust Agent Governance Stack

| Control Component | Role in Enterprise Agent Security | Threat Defeated |
| :--- | :--- | :--- |
| **Agent Identity + Principal Access Boundary (PAB)** | Assigns each agent a distinct cryptographic identity constrained by an IAM **Principal Access Boundary** policy defining the maximum set of resources the agent principal is ever eligible to access, paired with **OAuth 2.0 user delegation** for user-scoped data | Confused-deputy privilege escalation, lateral movement, and over-privileged shared service accounts |
| **Agent Registry** | Organization-curated catalog of approved agents, OpenAPI tools, and vetted MCP servers (`google.adk.integrations.agent_registry`) | "Shadow MCP servers," unvetted third-party tool bindings, and tool-poisoning supply-chain attacks |
| **Agent Gateway** | Identity- and payload-aware L7 proxy for Cloud Run / GKE governing ingress (client $\to$ agent) and east-west/egress (agent $\to$ MCP tool / A2A peer) by **agent name** and **tool name** rather than ephemeral Pod IPs | Uninspected JSON-RPC tool calls, unauthorized east-west agent chaining, and missing emergency kill switches |
| **Model Armor + Sensitive Data Protection (SDP)** | Inline inspection screening **user prompts**, **retrieved RAG/MCP tool outputs**, and **final LLM responses** against prompt-injection, jailbreak, malicious URL, and PII/secret de-identification templates | Direct jailbreaks, **indirect prompt injection** embedded in PDFs/tickets/web pages, and PII/credential leakage |

---

## 3. Risk-Tiered Human-in-the-Loop (HITL) Escalation

Not every tool call warrants human friction, and no destructive mutation should execute purely on probabilistic model confidence:

- **Tier 0 (Autonomous Read-Only)**: Search, RAG retrieval, and read-only telemetry tools execute immediately under PAB + OAuth 2.0 scopes.
- **Tier 1 (Bounded Reversible Mutations)**: Drafting tickets or staging branches executes autonomously with structured Cloud Audit Logs recording `agent_identity` and `causal_user`.
- **Tier 2 (High-Impact / Financial / Production Mutations)**: Enforced deterministically via ADK `require_confirmation=True` on `FunctionTool` / `McpToolset` or `before_tool_callback` policy checks—checkpointing the session state until an authorized human reviewer cryptographically approves, edits, or rejects the exact proposed tool arguments.

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room architectural synthesis and study guide authored for gcert-skills.
