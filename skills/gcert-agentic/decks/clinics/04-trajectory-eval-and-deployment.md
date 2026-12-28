## Section 4 Clinic Primer: Trajectory Evaluation, Cloud Trace Triage & Runtime Hosting

> [!IMPORTANT]
> Keep this split-screen reference visible across Cards 2–8. Section 4 (`~22%` weight) tests how you prove an agent is safe and efficient **before** deployment (**dual-axis trajectory + adaptive rubric evaluation**), how you diagnose **live reasoning loops and p99 tail latency** via **OpenTelemetry Cloud Trace**, and how you choose the lowest-toil hosting tier among **Vertex AI Agent Engine**, **Cloud Run**, and **GKE**.

![Vertex AI Gen AI Evaluation Service pipeline measuring both tool-call trajectory accuracy and final response rubrics via golden datasets and autoraters](skill://gcert-agentic/images/trajectory-evaluation-pipeline.webp)

### Rapid Tie-Breaker Matrix

| Binding Constraint in Scenario Stem | Winning Metric / Architecture | Classic Exam Trap to Reject |
| :--- | :--- | :--- |
| Mandatory step sequence $A \to B \to C$ where optional read-only helper lookups in between are valid | **`trajectory_in_order_match`** (`IN_ORDER`) + **`trajectory_precision`** | **`trajectory_exact_match`** (false-negative CI failures on harmless helper calls) or **`trajectory_any_order_match`** (allows $C \to A$!) |
| Independent parallel info-gathering tools ($A, B, C$ in any permutation) | **`trajectory_any_order_match`** (`ANY_ORDER`) + **Adaptive Rubric Autorater** | **`trajectory_in_order_match`** (flaky failures whenever valid call order permutes) |
| Model migration A/B (`gemini-2.5-pro` $\to$ `gemini-2.5-flash`) over open-ended prompts | **Pairwise Autorater** (position-swapped) + **Adaptive Rubrics** in Gen AI Eval Service | Lexical `BLEU` / `ROUGE-L` n-gram string matching against one static sentence |
| Intermittent 40s timeouts on 2% of turns while mean latency is 1.8s | **OpenTelemetry distributed tracing** (`agent.run` $\to$ `gen_ai.chat` / `mcp.call`) in **Cloud Trace** | Uncorrelated plaintext `print()` logs dumping raw PII prompts to stdout |
| Python ADK multi-agent deployment with durable sessions, Memory Bank & minimal ops toil | **Vertex AI Agent Engine** (managed runtime; escalate to **Cloud Run** for custom polyglot containers/scale-to-zero MCP, or **GKE** for GPU `vLLM` / `gVisor`) | Self-managing Kubernetes clusters and stateful DB pods when Agent Engine satisfies every constraint |

Review the full domain index in [Section 4: Evaluating and Deploying Agentic Workflows](../../sections/04-evaluating-and-deploying/index.md).

---

## Card 2: Selecting Trajectory Metrics for Ordered Milestones & Tool-Thrashing Detection

A wealth-management ADK agent executes account rebalancing requests. Regulatory rules require the agent to invoke three milestone tools in strict chronological sequence: `verify_suitability_profile` $\to$ `preview_tax_impact` $\to$ `submit_rebalance_order`. Depending on portfolio holdings, the agent may legitimately call optional read-only `fetch_etf_expense_ratio` or `lookup_fx_quote` tools between those milestones. However, after a recent prompt change, the agent began firing 9 redundant `fetch_market_news` calls on every turn—quadrupling latency while still completing the three milestones in order. Which evaluation metric combination catches **both** out-of-order compliance violations and redundant tool-thrashing regressions in Cloud Build CI?

- [x] Enforce `trajectory_in_order_match = 1.0` (`match_type: "IN_ORDER"`) on the three required compliance milestones paired with a minimum `trajectory_precision` threshold (and step-count/latency budget gate).
  > Correct. `trajectory_in_order_match` verifies that `verify_suitability_profile -> preview_tax_impact -> submit_rebalance_order` never execute out of order while allowing legitimate helper lookups, and `trajectory_precision` drops sharply whenever the agent thrashes redundant `fetch_market_news` calls.
- [ ] Enforce `trajectory_exact_match = 1.0` (`match_type: "EXACT"`) against the 3-step reference list across all test cases.
  > Fails on valid adaptive behavior: `trajectory_exact_match` rejects any trace containing an extra tool call—causing false-negative CI failures whenever the agent legitimately invokes `lookup_fx_quote` for an international portfolio.
- [ ] Enforce `trajectory_any_order_match = 1.0` (`match_type: "ANY_ORDER"`) combined with `trajectory_recall = 1.0`.
  > Fails on both compliance ordering and thrashing: `ANY_ORDER` + `recall` awards a perfect `1.0` even if the agent executes `submit_rebalance_order` *before* `verify_suitability_profile` and fires 15 irrelevant news lookups!
- [ ] Remove trajectory evaluation completely and gate CI exclusively on a `ROUGE-L` lexical score over the final confirmation paragraph.
  > Fails on agentic safety and efficiency: `ROUGE-L` inspects only final surface wording and is completely blind to skipped suitability checks, inverted tool ordering, or 4x tool-thrashing cost spikes.

---

## Card 3: Evaluating Model Migrations & Multi-Turn Parallel Research Agents (Choose Two)

An enterprise retail travel assistant currently runs on `gemini-2.5-pro`. Leadership wants to evaluate migrating the executor tier to `gemini-2.5-flash` with refined instructions to cut inference spend by 60%, provided quality does not regress. During a trip-planning conversation, the agent gathers independent facts from `search_flights`, `search_hotels`, and `check_visa_rules` in whichever order fits the user's follow-up turns, and no single static "correct wording" exists for the final personalized itinerary. Which **two** evaluation practices in Vertex AI Gen AI Evaluation Service / ADK give a statistically sound release signal? *(Choose two.)*

- [x] Score tool usage with `trajectory_any_order_match` (paired with `trajectory_precision`) and drive multi-turn conversational variations using ADK's persona-based `UserSimulator` (`rubric_based_multi_turn_trajectory_quality_v1`).
  > Correct. Because flight, hotel, and visa lookups have no causal ordering dependency, `trajectory_any_order_match` avoids flaky permutation failures while `UserSimulator` tests realistic multi-turn branching when turn-1 phrasing changes under `gemini-2.5-flash`.
- [x] Evaluate response quality using Vertex AI Gen AI Evaluation Service Adaptive Rubrics (prompt-specific binary `Pass`/`Fail` assertions) alongside a Pairwise Autorater comparing `gemini-2.5-flash` vs. `gemini-2.5-pro` with randomized A/B position swapping.
  > Correct. Adaptive Rubrics verify prompt-specific factual constraints without requiring static reference prose, and position-swapped Pairwise Autoraters measure true head-to-head win/tie/loss rates without LLM-judge order bias.
- [ ] Require `BLEU >= 0.90` exact n-gram overlap between `gemini-2.5-flash` outputs and archived `gemini-2.5-pro` transcripts.
  > Fails on generative variance: concise or differently structured valid itineraries score poorly on `BLEU`, while subtle factual errors (wrong terminal or negated visa rule) still achieve high n-gram overlap.
- [ ] Hardcode `trajectory_exact_match` expecting `[search_flights, search_hotels, check_visa_rules]` in fixed index order across every test case.
  > Fails on permutation invariance: calling `check_visa_rules` before `search_flights` is equally valid—penalizing it creates brittle false-negative evaluation noise.
- [ ] Run the 500-case evaluation job directly against live airline GDS booking endpoints using a corporate credit card to test production side effects.
  > Fails on hermetic CI testing: offline benchmark suites must run against deterministic sandbox/mock tool fixtures so evaluations are repeatable and never execute real financial bookings.

---

## Card 4: Diagnosing Tail-Latency Spikes & Reasoning Loops in Cloud Trace

An IT helpdesk ADK agent deployed in production maintains a healthy median latency of `2.1 seconds`, yet `p99` latency suddenly degrades to `48 seconds` (`HTTP 504` timeout) accompanied by a 5x surge in Gemini input-token consumption on affected sessions. You open **Cloud Trace** and inspect the OpenTelemetry waterfall for several 48-second `agent.run` root spans. Each failing trace displays 14 alternating `gen_ai.chat` (`~800 ms`) and `mcp.call: update_ticket_priority` (`~150 ms`) child spans where the MCP tool returns raw payload `"400 Bad Request"` without details, causing the model to guess slightly different priority strings repeatedly until gateway timeout. What is the clean-room root-cause fix?

- [x] Update the MCP tool / ADK `on_tool_error_callback` to return structured, schema-guided validation feedback (e.g., `"Invalid priority 'P0'; allowed enum values: ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']"`), tighten the tool's JSON Schema `enum` declaration, and enforce a deterministic per-turn retry/iteration ceiling (`max_iterations` / `before_tool_callback` repeat-failure circuit breaker).
  > Correct. Cloud Trace proves neither Gemini (`800 ms`) nor the MCP server (`150 ms`) is slow individually—the 48-second tail comes from a 14-turn blind retry loop triggered by an opaque `"400"` error and missing enum constraint, compounded by unbounded retries.
- [ ] Upgrade the MCP server's Cloud Run CPU allocation from `2 vCPU` to `8 vCPU` and add a Memorystore Redis cache in front of `update_ticket_priority`.
  > Fails on root-cause diagnosis: the trace waterfall shows each `mcp.call` takes only `150 ms` and is a failing write mutation—adding CPU or caching `400` errors does nothing to stop the 14-turn LLM retry loop.
- [ ] Increase the external Application Load Balancer timeout from `48 seconds` to `600 seconds` so the agent can guess up to 180 priority strings per user request.
  > Fails on reliability and FinOps: masking a reasoning loop by extending timeouts multiplies runaway token burn and leaves users staring at a 10-minute spinner.
- [ ] Disable OpenTelemetry Cloud Trace instrumentation in production because span export overhead caused the 48-second delay.
  > Fails on evidence: asynchronous OpenTelemetry batch span export adds negligible microseconds, whereas the waterfall explicitly shows 14 sequential `800 ms + 150 ms` LLM/tool round-trips.

---

## Card 5: Matching Agentic Workloads to Vertex AI Agent Engine vs. Cloud Run vs. GKE

A healthcare technology conglomerate is standardizing hosting guidelines for three newly approved agentic workloads:
- **Workload 1**: A Python ADK multi-agent care-navigation assistant needing turnkey managed deployment, native durable sessions, long-term semantic user memory, and built-in trace observability with **minimum infrastructure operations**.
- **Workload 2**: A stateless Go Streamable HTTP MCP server wrapping internal FHIR lookup APIs that experiences spiky daytime bursts, must **scale to zero** overnight to save cost, and requires built-in HTTP revision canary traffic splitting.
- **Workload 3**: A regulated clinical-coding agent co-located in the same cluster with a self-hosted open-weight `vLLM` model running on **NVIDIA L4 GPUs** plus a persistent **`gVisor` GKE Sandbox** pool for untrusted Python validation scripts.

Which runtime mapping aligns each workload with Google Cloud's managed-first decision hierarchy?

- [x] Host Workload 1 on **Vertex AI Agent Engine** (with `VertexAiSessionService` & `VertexAiMemoryBankService`), Workload 2 on **Cloud Run Services**, and Workload 3 on **GKE Autopilot/Standard** (with GPU node pools and `runtimeClassName: gvisor`).
  > Correct. Vertex AI Agent Engine provides the lowest-toil turnkey runtime for Python ADK agents with native sessions/Memory Bank; Cloud Run delivers polyglot scale-to-zero HTTP MCP hosting and revision traffic splits; GKE provides custom GPU `vLLM` serving and `gVisor` pod pools.
- [ ] Host all three workloads on self-managed **GKE Standard** clusters with manually operated PostgreSQL StatefulSets so every team uses identical Kubernetes manifests.
  > Fails on operational excellence: forcing Workloads 1 and 2 onto GKE Standard imposes unnecessary cluster, node-pool, and stateful database maintenance toil and eliminates Cloud Run's effortless scale-to-zero economics.
- [ ] Host all three workloads inside **Vertex AI Agent Engine**, including the custom Go binary MCP server, NVIDIA L4 `vLLM` GPU containers, and `gVisor` multi-tenant execution pods.
  > Fails on runtime boundaries: Agent Engine is optimized for managed Python agent orchestration (`ADK` / LangGraph), not arbitrary scale-to-zero Go HTTP servers or custom `vLLM` GPU + `gVisor` Kubernetes topologies.
- [ ] Host Workload 1 on a single zonal **Compute Engine** VM using `InMemorySessionService` behind an unmanaged `systemd` script.
  > Fails on availability and scalability: single-zone VM + in-memory state loses all active patient sessions on VM restart or maintenance and lacks managed autoscaling.

---

## Card 6: Progressive Canary Rollouts & Production Drift-to-Eval Harvesting (Choose Two)

An e-commerce platform uses the **Google Cloud Agent Starter Pack** with Cloud Build and Cloud Run (backed by `DatabaseSessionService` on AlloyDB and `GcsArtifactService`) to ship weekly updates to its customer-returns agent. Last month, an unreviewed prompt tweak passed a 15-case unit test but triggered a subtle policy regression on international customs returns in production, affecting 100% of users for 4 hours while engineers rebuilt an older container image. Which **two** engineering practices prevent repeat blasts and continuously harden the evaluation suite? *(Choose two.)*

- [x] Deploy new immutable container/prompt revisions at `0%` live traffic, execute automated Cloud Build trajectory + adaptive-rubric gates in staging, shift traffic progressively (`5% -> 25% -> 100%`) via revision traffic splitting, and wire Cloud Monitoring alerts on Model Armor blocks, tool-error rates, and latency SLOs to trigger instant traffic rollback to the pinned prior revision.
  > Correct. Immutable revisions + progressive canary traffic splitting limit blast radius to `5%` of traffic and allow sub-second `100%` rollback without rebuilding containers, provided session and artifact state live externally in AlloyDB and GCS.
- [x] Asynchronously sample anonymized/SDP-redacted production Cloud Trace spans (especially thumbs-down turns, high-step-count loops, and fallback escalations), curate verified reference trajectories and rubrics, and promote them into the Cloud Build `.test.json` golden `EvalSet` so past production failure modes never recur.
  > Correct. Continuous trace-to-eval harvesting closes the loop between live production drift and offline CI release gates while SDP redaction protects customer PII inside test fixtures.
- [ ] Enable session affinity on Cloud Run while switching back to `InMemorySessionService` and local `/tmp` storage so canary rollouts don't require external database connections.
  > Fails on reliability: Cloud Run session affinity is best-effort and breaks whenever instances autoscale or traffic splits rebalance during a rollback, dropping active customer sessions.
- [ ] Overwrite a single mutable `:latest` container tag in Artifact Registry and restart all production instances simultaneously at midnight.
  > Fails on progressive delivery and rollback safety: mutable `:latest` restarts expose 100% of live traffic at once and destroy instant deterministic revision rollback.
- [ ] Allow developers to edit the live production system prompt directly in an unversioned Firestore document bypassing Cloud Build and evaluation gates.
  > Fails on change governance: in-Agentic systems, **prompts and tool schemas are executable code**—mutating them directly in production without Git versioning or trajectory evaluation gates reintroduces unverified 100%-blast regressions.

---

## Card 7: Exact Trajectory Metric for Ordered Steps With Permitted Helper Calls

In **Vertex AI Gen AI Evaluation Service**, which exact built-in trajectory metric name verifies that an agent invoked every expected reference tool in the **exact required relative sequence**, while still passing runs that included additional exploratory or helper tool calls in between?

<input value="trajectory_in_order_match|IN_ORDER" placeholder="e.g., trajectory_exact_match">

---

## Card 8: Principal-Architect Defense — Dual-Axis Release Gate & Observability Blueprint

Your VP of Engineering challenges your team's proposed 2-week sprint investment in Vertex AI Gen AI Evaluation Service and OpenTelemetry Cloud Trace before launching a customer-facing ADK billing agent: *"We already have 95% pytest code coverage on our Python helper functions, and a spot-check of 10 chat answers looked polite and accurate. Just deploy the FastAPI container with default in-memory sessions to Cloud Run and ship tomorrow."*

Write a concise Principal-Architect rebuttal explaining:
1. Why `95%` Python unit-test coverage + spot-checking final replies fails to catch **dangerous or wasteful tool trajectories**, and how pairing **trajectory metrics** (`in_order` / `any_order` + `precision`) with **Adaptive Rubric Autoraters** in Cloud Build prevents silent regressions.
2. Why **OpenTelemetry Cloud Trace** span hierarchies (`agent.run` $\to$ `gen_ai.chat` $\to$ `tool/mcp.call`) are indispensable for triaging production reasoning loops and p99 tail latency.
3. Why deploying `InMemorySessionService` onto horizontally autoscaled Cloud Run breaks on Day 1—and when to choose **Vertex AI Agent Engine** vs. **Cloud Run + externalized state** with progressive canary traffic splitting.

<textarea placeholder="Explain why deterministic pytest misses probabilistic tool trajectories, specify the dual-axis trajectory + adaptive rubric CI gate, show how Cloud Trace waterfalls isolate loops vs. slow tools, and contrast Agent Engine vs. stateless Cloud Run with externalized sessions/artifacts and canary splits..."></textarea>
