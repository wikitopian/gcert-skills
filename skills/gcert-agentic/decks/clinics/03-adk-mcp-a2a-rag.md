## Section 3 Clinic Primer: ADK Orchestration, Callbacks, MCP, A2A & Enterprise RAG

> [!IMPORTANT]
> Keep this split-screen reference visible across Cards 2–10. At `~33%` exam weight, Section 3 rewards exact architectural precision across **ADK workflow controllers**, **short-circuit lifecycle callbacks**, **state/memory/artifact scoping**, **MCP vs. A2A protocol boundaries**, and **layout-aware hybrid RAG + cross-encoder reranking**.

![ADK multi-agent composition combining LlmAgent dynamic delegation with deterministic SequentialAgent, ParallelAgent, and LoopAgent workflow controllers](skill://gcert-agentic/images/adk-agent-hierarchy.webp)

### Rapid Tie-Breaker Matrix

| Binding Constraint in Scenario Stem | Winning Architecture | Classic Exam Trap to Reject |
| :--- | :--- | :--- |
| Concurrent independent specialist checks followed by final synthesis | `SequentialAgent` $\to$ [`ParallelAgent` (unique `output_key` per branch!), `LlmAgent` synthesizer] | Multiple `ParallelAgent` branches writing to the **same** `output_key` (race clobber) |
| Iterative generator + critic loop until quality gate passes | `LoopAgent(max_iterations=N)` + critic emitting `EventActions(escalate=True)` | Unbounded `LoopAgent` without `max_iterations` or cyclic `LlmAgent` prompt handoffs |
| Deterministic pre-execution tool argument validation or HITL pause | `before_tool_callback(tool, args, tool_context)` returning override `dict` + `require_confirmation=True` | Relying on `after_agent_callback` (fires *after* tools ran!) or renaming Python kwarg to `ctx` |
| Multi-MB uploaded PDFs/CSVs + cross-session semantic user recall on Cloud Run | `GcsArtifactService` (`LoadArtifactsTool`) + `VertexAiMemoryBankService` + durable `SessionService` (`user:`, `temp:`) | Base64-encoding blobs into `session.state` or running `InMemorySessionService` across Cloud Run instances |
| Connecting agents to stateless tools/DBs vs. cross-org autonomous peer agents | **MCP Streamable HTTP + OAuth 2.1** for tools/data (`McpToolset`); **A2A** (`/.well-known/agent-card.json` + `Task` states) for opaque peer agents | Running `stdio` MCP remotely in production, or wrapping a multi-turn autonomous partner agent as a flat MCP tool |
| Retrieving exact SKU/error codes + tabular specs from complex engineering PDFs | **Document AI Layout Parser** + **Vertex AI Vector Search (hybrid dense + sparse)** + **Vertex AI Ranking API** | Fixed-char sliding-window chunking + dense-only embeddings with `top_k = 100` raw prompt stuffing |

Review the full domain index in [Section 3: Developing Custom Agents](../../sections/03-developing-custom-agents/index.md).

---

## Card 2: Low-Latency Concurrent Fan-Out Without State Clobbering

A commercial loan-origination ADK application must execute three independent enrichment checks on every application—`CreditBureauAgent` (`1.4s`), `OfacSanctionsAgent` (`1.2s`), and `CollateralValuationAgent` (`1.6s`)—and then pass all three structured findings to a `DecisionSynthesizerAgent` (`0.9s`) to emit a final risk memo. Today, a single `LlmAgent` calls the three specialists sequentially (`~5.1s` total), violating a `< 3.0s` p95 SLA, and an earlier prototype that ran specialists concurrently intermittently lost two of the three reports. Which ADK agent hierarchy resolves both latency and state integrity?

- [x] Compose a root `SequentialAgent` whose first step is a `ParallelAgent` containing `CreditBureauAgent(output_key="credit_report")`, `OfacSanctionsAgent(output_key="sanctions_report")`, and `CollateralValuationAgent(output_key="collateral_report")`, followed by `DecisionSynthesizerAgent` referencing `{credit_report}`, `{sanctions_report}`, and `{collateral_report}` in its `instruction`.
  > Correct. `ParallelAgent` executes all three I/O-bound checks concurrently (`max(1.4, 1.2, 1.6) = 1.6s`), assigning distinct `output_key` names prevents shared `session.state` overwrite races, and the outer `SequentialAgent` guarantees `DecisionSynthesizerAgent` runs immediately afterward (`~2.5s` total `< 3.0s`).
- [ ] Configure a `ParallelAgent` containing all four agents (`CreditBureauAgent`, `OfacSanctionsAgent`, `CollateralValuationAgent`, and `DecisionSynthesizerAgent`) all sharing `output_key="loan_findings"`.
  > Fails on two bugs: `DecisionSynthesizerAgent` starts executing concurrently *before* the three enrichment checks finish, and sharing `output_key="loan_findings"` causes concurrent state assignments to overwrite each other non-deterministically.
- [ ] Keep all four specialists as `sub_agents` of a root `LlmAgent` router and add `"Please run sub-agents in parallel under 3 seconds"` to the root `instruction`.
  > Fails on control-flow determinism and latency: `LlmAgent` `transfer_to_agent` routing adds extra router LLM round-trips and delegates to one sub-agent turn at a time rather than deterministic concurrent `ParallelAgent` fan-out.
- [ ] Wrap all four agents inside a `LoopAgent(max_iterations=3)` so each iteration populates one enrichment check into `session.state["temp:result"]`.
  > Fails on latency: `LoopAgent` executes iterations sequentially (`> 5s+`), defeating concurrent latency reduction.

---

## Card 3: Bounded Iterative Draft-and-Critique Workflow in ADK

You are building an ADK data-analyst agent that translates natural-language executive questions into BigQuery SQL. Because complex multi-join queries occasionally contain column-alias errors on the first draft, you pair a `SqlGeneratorAgent` with a `BigQueryDryRunCriticAgent` that validates the SQL via a zero-byte dry-run job. The loop must stop immediately as soon as the dry-run passes—and must **never** burn more than 4 refinement passes if a user asks an unanswerable question against missing tables. Which ADK design implements this contract cleanly?

- [x] Wrap `sub_agents=[SqlGeneratorAgent, BigQueryDryRunCriticAgent]` inside a `LoopAgent(max_iterations=4)` where `SqlGeneratorAgent` writes to `output_key="candidate_sql"` and `BigQueryDryRunCriticAgent` yields an event with `EventActions(escalate=True)` as soon as the BigQuery dry-run validation succeeds.
  > Correct. `LoopAgent` deterministically alternates generator and critic up to the hard `max_iterations=4` safety ceiling and terminates early the instant a sub-agent emits `EventActions(escalate=True)`.
- [ ] Connect `SqlGeneratorAgent` and `BigQueryDryRunCriticAgent` as peer `sub_agents` transferring control back and forth via `transfer_to_agent` until `SqlGeneratorAgent` decides the SQL looks accurate.
  > Fails on bounded termination and separation of duties: lacks a deterministic `max_iterations` circuit breaker on impossible queries and lets the generator self-certify without mandatory dry-run gate enforcement.
- [ ] Use a `ParallelAgent` running four copies of `SqlGeneratorAgent` simultaneously and concatenate all four SQL queries with `UNION ALL`.
  > Fails on correctness: `UNION ALL` over four unvalidated, potentially broken SQL drafts throws immediate syntax errors or quadruples row counts rather than iteratively repairing schema defects.
- [ ] Place `SqlGeneratorAgent` inside a `LoopAgent` without setting `max_iterations` and raise an unhandled `SystemExit(1)` inside the Python container whenever a dry-run passes.
  > Fails on runtime availability: omitting `max_iterations` risks runaway loops on persistent errors, and `SystemExit(1)` crashes the serving worker process instead of returning the validated answer to the user.

---

## Card 4: Deterministic ADK Callback Short-Circuiting & HITL Confirmations (Choose Two)

A treasury operations `LlmAgent` exposes a Python `execute_ach_payout(vendor_id: str, amount_usd: float)` tool. Security requires two code-enforced controls:
1. Any tool call where `amount_usd` exceeds `session.state["user:authorized_ceiling"]` must be blocked deterministically **before** the banking SDK is invoked, returning a structured policy-violation dict to the model—with zero chance of Python keyword-dispatch `TypeError` failures.
2. Valid payouts between `$10,000` and the user's ceiling must pause execution and require explicit human approval in the UI before executing.

Which **two** ADK implementation details satisfy both requirements? *(Choose two.)*

- [x] Register a `before_tool_callback` on the `LlmAgent` using exact documented parameter names `def enforce_ceiling(tool, args, tool_context):`, returning `{"status": "rejected", "reason": "Exceeds authorized_ceiling"}` whenever `args["amount_usd"] > tool_context.state["user:authorized_ceiling"]` (and returning `None` otherwise).
  > Correct. ADK passes Python callback arguments by exact keyword (`tool`, `args`, `tool_context`); returning a truthy `dict` from `before_tool_callback` short-circuits tool execution and feeds the structured error back to the LLM, while `None` lets allowed calls proceed.
- [x] Wrap `execute_ach_payout` in `FunctionTool(execute_ach_payout, require_confirmation=...)` (with a predicate returning `True` when `amount_usd >= 10000`, or `require_confirmation=True`) so ADK suspends invocation until explicit confirmation is returned.
  > Correct. `FunctionTool` supports native `require_confirmation` (boolean or predicate callable), deterministically checkpointing and pausing high-value tool execution until human confirmation arrives.
- [ ] Define `def enforce_ceiling(ctx):` on `after_agent_callback` to inspect the completed turn and throw a `ValueError` if `execute_ach_payout` transferred too much money.
  > Fails on two counts: renaming `callback_context` to `ctx` triggers a runtime `TypeError` in Python ADK, and `after_agent_callback` runs *after* `execute_ach_payout` has already wired the money!
- [ ] Enforce both the authorized ceiling and the `$10,000` confirmation gate exclusively by writing `"Always ask the user to confirm transfers >= $10,000 and never exceed {user:authorized_ceiling}"` inside `LlmAgent.instruction`.
  > Fails on deterministic security: indirect prompt injection in an invoice memo can coerce the LLM into skipping chat confirmation and emitting the `execute_ach_payout` tool call directly.
- [ ] Attach `before_tool_callback` directly to the parent `SequentialAgent` class rather than `LlmAgent` so workflow controllers intercept tool calls globally without `LlmAgent` configuration.
  > Fails on ADK class contract: only `before_agent_callback` and `after_agent_callback` exist on every `BaseAgent`; model and tool callbacks (`before_tool_callback`, `before_model_callback`, etc.) are fields on `LlmAgent`.

---

## Card 5: State Scopes, Memory Bank & Binary Artifacts on Stateless Cloud Run (Choose Two)

An engineering consultancy deploys an ADK tax-advisory assistant across 15 horizontally autoscaled Cloud Run instances. Customers upload 30 MB multi-tab `.xlsx` trial-balance workbooks during a session, expect their preferred accounting standard (`IFRS` vs. `US-GAAP`) and nuanced multi-month tax-planning history to carry across future sessions weeks later, and require intermediate scratchpad tax calculations generated during a turn to be discarded immediately after the turn ends. Which **two** persistence configurations should you combine? *(Choose two.)*

- [x] Configure the `Runner` with a durable `SessionService` (such as `DatabaseSessionService` on AlloyDB/Cloud SQL or `VertexAiSessionService`) storing deterministic preferences under `"user:accounting_standard"` and single-turn scratchpad values under `"temp:calc_buffer"`, paired with `VertexAiMemoryBankService` (`add_session_to_memory` + `LoadMemoryTool`) for semantic cross-session recall.
  > Correct. Externalizing `SessionService` survives Cloud Run horizontal load-balancing; `"user:*"` persists structured keys across a user's sessions while `"temp:*"` is purged after the turn, and `VertexAiMemoryBankService` extracts and retrieves evolving long-term conversational memories semantically.
- [x] Configure `GcsArtifactService` on the `Runner` to persist uploaded 30 MB `.xlsx` files as versioned Cloud Storage blobs (`save_artifact`) and equip the agent with `LoadArtifactsTool(enable_spreadsheet_parsing=True)` for on-demand tabular inspection without bloating `session.state`.
  > Correct. `GcsArtifactService` keeps multi-megabyte binary payloads out of relational session rows and prompt histories while sharing versioned artifacts seamlessly across all 15 Cloud Run instances.
- [ ] Use `InMemorySessionService` and `InMemoryArtifactService` across the 15 Cloud Run instances with CPU-throttling enabled so data remains fast inside container RAM.
  > Fails on stateless horizontal scaling: Turn 2 routed to Cloud Run Instance #7 cannot see sessions or 30 MB artifacts stored inside Instance #2's process memory, and scale-in destroys all state permanently.
- [ ] Base64-encode the 30 MB `.xlsx` file directly into `session.state["app:latest_workbook"]` so every turn automatically injects the base64 string into the system instruction.
  > Fails on scope isolation and token limits: `"app:*"` is global across *all* customers (leaking Client A's tax workbook to Client B!), and 40 MB of base64 text shatters database row limits and LLM context budgets.
- [ ] Mutate `session.state["user:accounting_standard"]` directly on a stale `Session` copy returned by `get_session()` outside any tool, callback, or `EventActions(state_delta=...)`.
  > Fails on ADK state tracking: direct dict edits on detached `Session` snapshots bypass `state_delta` event persistence and are silently lost on subsequent turns.

---

## Card 6: Production Model Context Protocol (MCP) Transport & Authorization

An enterprise platform team wants six independent ADK agents running on Vertex AI Agent Engine and Cloud Run to query a shared AlloyDB order-fulfillment catalog and create warehouse pick tickets via the Model Context Protocol (MCP). Each agent only needs 2–3 specific operations out of 28 tools hosted by the fulfillment service, the MCP tier must autoscale independently from zero to 80 instances, and every call must enforce user-delegated OAuth 2.1 tokens audited at Layer 7. How should you architect the MCP integration?

- [x] Deploy a stateless Streamable HTTP MCP server on Cloud Run fronted by Agent Gateway, and configure each ADK agent's `McpToolset` with `StreamableHTTPConnectionParams`, `tool_filter` scoped to its 2–3 required tools, and `GcpAuthProviderScheme` (Agent Identity OAuth 2.1 token management).
  > Correct. Streamable HTTP (`POST /mcp`) enables stateless horizontal autoscaling on Cloud Run behind Agent Gateway L7 policies, `GcpAuthProviderScheme` handles governed OAuth 2.1 token exchange, and `tool_filter` enforces least-privilege tool visibility per agent.
- [ ] Package the AlloyDB MCP server as a Python script spawned inside every agent request via `StdioConnectionParams` (`stdin`/`stdout` subprocess) using a hardcoded shared database superuser password.
  > Fails on production transport, scaling, and security: `stdio` is strictly for local co-located CLI/IDE subprocesses—it couples scaling 1:1 with the host, prevents centralized Agent Gateway L7 auditing, and distributes static DB credentials into every agent runtime.
- [ ] Expose all 28 fulfillment tools unauthenticated over plain HTTP without `tool_filter`, relying on each `LlmAgent.instruction` to ignore the 25 warehouse-admin tools.
  > Fails on least privilege and accuracy: exposing 25 extraneous tools bloats prompt schemas, increases hallucinated tool calls, and leaves destructive admin endpoints callable upon prompt injection.
- [ ] Replace MCP with A2A Agent Cards for raw SQL `SELECT` row lookups so AlloyDB acts as an autonomous conversational peer agent.
  > Fails on protocol boundary: AlloyDB catalog queries and deterministic pick-ticket CRUD operations are stateless structured tools/resources (MCP's exact domain), not autonomous reasoning peer agents (A2A).

---

## Card 7: Cross-Organization Peer Delegation via Agent2Agent (A2A) Protocol

Your company's ADK global-relocation orchestrator on Vertex AI must collaborate with an external immigration law firm's autonomous specialist agent (built by the law firm in Java + LangGraph on their own cloud). A visa-assessment task takes 4 to 36 hours, may pause midway to request additional scanned passport pages from the employee, and the law firm refuses to expose its proprietary internal prompts, RAG stores, or internal tool schemas. Which integration protocol and lifecycle mechanics should you implement?

- [x] Integrate via the Agent2Agent (A2A) protocol: discover capabilities and `securitySchemes` from the partner's `/.well-known/agent-card.json`, initiate a stateful `Task` via `SendMessage` / `SendStreamingMessage` with signed webhook push notifications enabled, handle `input-required` transitions by forwarding requested multimodal `Part` uploads, and consume output `Artifact` payloads upon `completed`.
  > Correct. A2A is purpose-built for opaque cross-framework/cross-organization peer collaboration—supporting standardized Agent Card discovery, multi-hour asynchronous `Task` state machines (`submitted` -> `working` -> `input-required` -> `completed`), push notifications, and multimodal artifacts without exposing internal agent implementation.
- [ ] Demand that the external law firm package its Java LangGraph codebase as a Python ADK `sub_agent` library so you can import it directly inside an in-process `SequentialAgent`.
  > Fails on organizational encapsulation and language boundary: cross-company partners will not ship proprietary source code or internal credentials into your Python process.
- [ ] Wrap the 36-hour interactive immigration workflow inside a single synchronous HTTP `tools/call` MCP request with a 36-hour TCP socket timeout.
  > Fails on protocol semantics and network reality: load balancers and serverless runtimes drop multi-hour idle HTTP sockets, and synchronous tool calls lack A2A's native stateful peer negotiation, `Task` lifecycle, and async push notifications.
- [ ] Poll the law firm's agent over unauthenticated UDP broadcasts every 500 milliseconds without capability discovery.
  > Fails on enterprise interoperability and security: A2A operates over standard HTTPS/JSON-RPC/gRPC with TLS, Agent Card `securitySchemes`, and event-driven SSE or webhook push updates.

---

## Card 8: High-Precision Enterprise RAG Over Tabular Engineering Manuals

An aerospace MRO (maintenance, repair, and overhaul) team builds a custom ADK diagnostic agent grounded on 25,000 avionics PDF service bulletins containing complex multi-column torque tables, wiring pinout matrices, and exact alphanumeric fault codes (such as `FADEC-ERR-0x7B4A` and part `PN-88410-REV-C`). Their initial RAG prototype—using fixed 500-character plain-text slicing and dense-only semantic embeddings (`top_k = 5`)—frequently misses exact hex fault codes and scrambles torque values across adjacent table rows. Which architecture upgrades retrieval precision?

- [x] Parse PDFs with Document AI Layout Parser to preserve table and section hierarchy during chunking, index both dense semantic embeddings and sparse lexical vectors in Vertex AI Vector Search (`top_k = 50` hybrid recall), and pass candidates through the Vertex AI Ranking API cross-encoder to select the `top_n = 5` highest-precision chunks for Gemini.
  > Correct. Document AI Layout Parser keeps table rows structurally intact, hybrid dense + sparse Vector Search captures both semantic symptoms and exact alphanumeric codes (`FADEC-ERR-0x7B4A`), and the Vertex AI Ranking API cross-encoder eliminates noisy candidates before generation.
- [ ] Keep the 500-character plain-text chunks and dense-only index, but raise `top_k` from `5` to `250` so all 250 shredded table fragments are dumped into the Gemini prompt on every turn.
  > Fails on structural integrity and signal-to-noise: shredded table rows remain disconnected from their column headers regardless of `top_k`, while 250 noisy chunks spike latency, token cost, and "lost-in-the-middle" confusion.
- [ ] Replace dense embeddings completely with `grep` substring matching over raw unparsed PDF binary files in Cloud Storage.
  > Fails on binary PDF encoding and semantic recall: raw PDF byte streams compress/encode text streams and cannot match conceptual symptom queries that paraphrase manual terminology.
- [ ] Fine-tune an embedding model to output 2-dimensional `(x, y)` vectors so cosine similarity executes without an ANN index.
  > Fails on information capacity: collapsing technical manuals to 2 dimensions destroys semantic separability and causes catastrophic retrieval collisions.

---

## Card 9: ADK Deterministic Pre-Tool Interception Hook Name

In the Google Agent Development Kit (ADK), which exact `LlmAgent` callback field name intercepts a proposed tool invocation (`(tool, args, tool_context)`) *immediately before* the tool function or `McpToolset` executes—allowing your code to inspect arguments against `tool_context.state` and return an override `dict` to short-circuit execution?

<input value="before_tool_callback" placeholder="e.g., before_agent_callback">

---

## Card 10: Principal-Architect Defense — Unifying ADK, MCP, A2A & Tiered Persistence

You are designing a flagship enterprise travel-and-expense platform on Google Cloud. A senior backend engineer asks: *"Why do we need ADK workflow agents, MCP, AND A2A—aren't they all just ways for one piece of code to call another? And why can't we store everything—chat history, user travel preferences, and 15 MB PDF boarding-pass receipts—inside one JSON column in Cloud SQL `session.state`?"*

Write a concise Principal-Architect architectural explanation addressing:
1. **Control-Flow & Protocol Boundaries**: When to compose capabilities in-process with ADK (`LlmAgent`, `SequentialAgent`, `ParallelAgent`, `LoopAgent`), when to cross a boundary via **Streamable HTTP MCP**, and when to cross a boundary via **A2A** (`/.well-known/agent-card.json` + stateful `Tasks`).
2. **Persistence Tiering**: How `SessionService` (`temp:`, unprefixed, `user:`, `app:`), `VertexAiMemoryBankService`, and `GcsArtifactService` divide durability, token efficiency, and semantic recall so 15 MB PDF receipts never poison prompt latency.

<textarea placeholder="Distinguish in-process ADK workflow orchestration vs. remote MCP tool/resource servers vs. cross-runtime opaque A2A peer agents, and justify splitting SessionService state scopes, VertexAiMemoryBankService long-term semantic memory, and GcsArtifactService binary storage..."></textarea>
