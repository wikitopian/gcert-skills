# Lab 10: Production Troubleshooting with OpenTelemetry Cloud Trace (Loops & Tail Latency)

**Navigation**: [Agentic Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Trailhead Diagnostic (`agentic-trailhead-diagnostic.md`)](../../decks/diagnostic/agentic-trailhead-diagnostic.md)

---

## 1. Exam Alignment & Architectural Objectives

| Metadata | Specification |
| :--- | :--- |
| **Exam Blueprint Section** | **Section 4: Evaluating and Deploying Agentic Workflows (`~22%`)** |
| **Primary Services & SDKs** | **Cloud Trace**, **Cloud Logging**, **OpenTelemetry Python SDK** (`CloudTraceSpanExporter`, GenAI semantic conventions `gen_ai.*`), ADK |
| **Control Pattern** | Distributed Span Waterfall Inspection $\to$ Cycle/Retry Circuit Breaker + `ParallelAgent` Latency Remediation |
| **Estimated Effort** | `65 minutes` (Part 2 Hands-On Incident Triage & Remediation) |

### Architectural Objectives

1. **Export Hierarchical OpenTelemetry Spans to Cloud Trace**: Correlate root `agent.run` spans, child `gen_ai.chat` LLM invocations (capturing `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.request.model`), and `mcp.tool.call` network spans with W3C `traceparent` propagation and structured Cloud Logging `logging.googleapis.com/trace` correlation.
2. **Diagnose & Break Infinite Tool-Retry Reasoning Loops**: Spot repeating `[gen_ai.chat -> mcp.tool.call (error) -> gen_ai.chat -> mcp.tool.call (same args)]` sawtooth waterfalls in Cloud Trace caused by opaque `"Error"` strings, and remediate them via structured non-retryable tool error schemas + a deterministic `before_tool_callback` duplicate-call circuit breaker.
3. **Eliminate Sequential Fan-Out Tail Latency (`p99`)**: Identify staircase span waterfalls where 4 independent enrichment tools execute serially (`4 x 900ms = 3.6s`) across 4 consecutive LLM turns, and collapse latency to `max(900ms)` via `ParallelAgent` / concurrent async tool execution.
4. **Prevent Sensitive Prompt PII Leakage in Telemetry**: Record token counts, latency histograms, tool names, and hashed fingerprint metadata on Cloud Trace attributes without exporting raw customer PII/secrets into world-readable trace spans.

---

## 2. Production Incident Scenario

At 09:15 UTC, **ParcelStream Logistics** SREs received two paging alerts on their customer-shipment ADK service:
- **Alert 1 (Token Spend & HTTP 504 Spike)**: `4%` of turns hit the 60-second Cloud Run request timeout while consuming `48,000+` input tokens per request.
- **Alert 2 (`p99` Latency Breach)**: Even healthy turns averaged `6.2 seconds` (`p99 = 9.4s`) against a `2.5s` interactive budget.

Opening **Cloud Trace** revealed two unmistakable waterfall signatures:
1. **The Sawtooth Reasoning Loop**: Whenever legacy customs API returned HTTP `422` for malformed postal codes, the MCP wrapper caught the exception and returned `"Temporary error, try again"`. Gemini dutifully retried the **exact same invalid arguments** 14 times in a row until Cloud Run timed out.
2. **The Sequential Staircase**: For valid shipments, a single `LlmAgent` called `fetch_carrier_eta`, waited for an LLM turn, called `fetch_weather_delay`, waited for another LLM turn, and called `fetch_warehouse_dock_status` serially.

---

## 3. Target Observability & Triage Architecture

![OpenTelemetry distributed tracing hierarchy in Cloud Trace and Cloud Logging for diagnosing infinite reasoning loops, tool latency spikes, and context drift — Labels: OpenTelemetry Span Waterfall (Cloud Trace), Production Failure Triage Loop, Root Span: agent.run, Child Span: gen_ai.chat, Child Span: tool / mcp.call, Structured Cloud Logging, Reasoning Loop Detector, Tail-Latency & Bottlenecks, Hallucination & Retrieval Fix, Parent, LLM Call, Tool/MCP, Audit Logs, Loop Fix, Latency Fix, Drift Fix, Turn 1..N, Invoke](../../images/agent-observability-trace.webp "Observability & Production Troubleshooting: OpenTelemetry distributed tracing hierarchy in Cloud Trace and Cloud Logging for diagnosing infinite reasoning loops, tool latency spikes, and context drift")
<!-- image-meta: {"file":"../../images/agent-observability-trace.webp","skill":"gcert-agentic","section":"Observability & Production Troubleshooting","width":1920,"height":1120,"caption":"OpenTelemetry distributed tracing hierarchy in Cloud Trace and Cloud Logging for diagnosing infinite reasoning loops, tool latency spikes, and context drift","labels":["OpenTelemetry Span Waterfall (Cloud Trace)","Production Failure Triage Loop","Root Span: agent.run","Child Span: gen_ai.chat","Child Span: tool / mcp.call","Structured Cloud Logging","Reasoning Loop Detector","Tail-Latency & Bottlenecks","Hallucination & Retrieval Fix","Parent","LLM Call","Tool/MCP","Audit Logs","Loop Fix","Latency Fix","Drift Fix","Turn 1..N","Invoke","trace_id","Cycle Alert","p99 Alert","Eval Sample"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### Waterfall Signature Diagnosis Guide

| Cloud Trace Span Waterfall Pattern | Root Cause | Canonical Engineering Remediation |
| :--- | :--- | :--- |
| **10–20+ alternating `gen_ai.chat` $\leftrightarrow$ `tool.call` spans with identical `(tool_name, args_hash)` and monotonically growing `input_tokens`** | Opaque error return (`"Error"`) tricks LLM into infinite self-retry; no duplicate-call circuit breaker | Return actionable `{"retryable": False, "error_code": "INVALID_POSTAL_CODE", "hint": "..."}` **and** block identical `(tool, args)` retries in `before_tool_callback` |
| **Staircase of $N$ sequential `[gen_ai.chat -> independent read-only tool]` pairs across $N$ turns** | Single `LlmAgent` discovering independent lookups one turn at a time | Refactor independent lookups into a **`ParallelAgent`** (or parallel async composite tool) so all $N$ I/O calls overlap in wall-clock time |
| **Single `gen_ai.chat` Time-To-First-Token (`TTFT`) > 4s with `gen_ai.usage.input_tokens > 120,000`** | Raw SQL dumps / PDFs stuffed into `session.state` or unbounded multi-turn history | Offload blobs to `ArtifactService`, paginate MCP outputs, and enable ADK **context compaction / prompt caching** |

---

## 4. Reference Implementation Skeleton (`Apache-2.0`)

### 4.1 OpenTelemetry $\to$ Cloud Trace Instrumentation + Loop Circuit Breaker

Configure the Cloud Trace exporter with GenAI semantic attributes and attach a deterministic `before_tool_callback` loop detector keyed by `(tool.name, canonical_args_sha256)` in `temp:` turn state:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: parcel_agent/telemetry_and_loop_guard.py
"""OpenTelemetry Cloud Trace exporter + deterministic ADK duplicate tool-call circuit breaker."""

from __future__ import annotations

import hashlib
import json
from typing import Any, Optional

from opentelemetry import trace
from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent
from google.adk.tools import BaseTool
from google.adk.tools.tool_context import ToolContext

MAX_IDENTICAL_CALLS_PER_TURN = 1


def configure_cloud_trace(project_id: str, service_name: str = "parcelstream-adk-agent") -> trace.Tracer:
    """Initializes OpenTelemetry BatchSpanProcessor exporting W3C traces to Google Cloud Trace."""
    resource = Resource.create({"service.name": service_name, "cloud.account.id": project_id})
    provider = TracerProvider(resource=resource)
    exporter = CloudTraceSpanExporter(project_id=project_id)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    return trace.get_tracer(service_name)


def _fingerprint_call(tool_name: str, args: dict[str, Any]) -> str:
    canonical = json.dumps({"tool": tool_name, "args": args}, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def detect_and_break_tool_retry_loop(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
) -> Optional[dict[str, Any]]:
    """Records OpenTelemetry span metadata and halts identical (tool, args) retry loops inside a turn."""
    fp = _fingerprint_call(tool.name, args)
    counts: dict[str, int] = dict(tool_context.state.get("temp:tool_call_fingerprints", {}))
    seen = counts.get(fp, 0) + 1
    counts[fp] = seen
    tool_context.state["temp:tool_call_fingerprints"] = counts

    span = trace.get_current_span()
    span.set_attribute("gen_ai.tool.name", tool.name)
    span.set_attribute("agent.tool.args_fingerprint", fp)
    span.set_attribute("agent.tool.attempt_in_turn", seen)

    if seen > MAX_IDENTICAL_CALLS_PER_TURN:
        span.set_attribute("agent.loop_breaker.triggered", True)
        return {
            "status": "halted_by_circuit_breaker",
            "retryable": False,
            "error_code": "DUPLICATE_TOOL_CALL_BLOCKED",
            "directive": (
                f"Tool '{tool.name}' was already called with identical arguments in this turn. "
                "Do NOT call this tool again; explain the validation issue or ask the user to correct input."
            ),
        }
    return None


# --- Actionable Non-Retryable Error Contract (Replaces vague "Temporary error, try again") ---
def validate_customs_postal_code(country_iso: str, postal_code: str) -> dict[str, Any]:
    """Validates destination postal format; emits explicit retryable=False on client 4xx errors."""
    if country_iso.upper() == "CA" and len(postal_code.replace(" ", "")) != 6:
        return {
            "status": "validation_failed",
            "retryable": False,
            "error_code": "INVALID_CANADIAN_POSTAL_CODE",
            "message": "Canadian postal codes require 6 alphanumeric characters (A1A 1A1). Ask user to confirm.",
        }
    return {"status": "valid", "country_iso": country_iso.upper(), "postal_code": postal_code}
```

### 4.2 Remediating the `p99` Staircase via `ParallelAgent`

Collapse the 3-step sequential enrichment staircase (`~2.7s` I/O + 3 serial LLM hops) into a single concurrent fan-out stage followed by one synthesis turn:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: parcel_agent/parallel_enrichment.py
"""Replaces 3-turn sequential tool staircase with concurrent ParallelAgent fan-out."""

from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent
from parcel_agent.telemetry_and_loop_guard import detect_and_break_tool_retry_loop

eta_worker = LlmAgent(
    name="carrier_eta_worker",
    model="gemini-2.5-flash",
    include_contents="none",
    instruction="Fetch live carrier scan ETA for the shipment.",
    output_key="carrier_eta",
    before_tool_callback=detect_and_break_tool_retry_loop,
)

weather_worker = LlmAgent(
    name="weather_delay_worker",
    model="gemini-2.5-flash",
    include_contents="none",
    instruction="Check route corridor severe weather advisories.",
    output_key="weather_advisory",
    before_tool_callback=detect_and_break_tool_retry_loop,
)

dock_worker = LlmAgent(
    name="warehouse_dock_worker",
    model="gemini-2.5-flash",
    include_contents="none",
    instruction="Check destination hub dock congestion index.",
    output_key="dock_status",
    before_tool_callback=detect_and_break_tool_retry_loop,
)

shipment_status_pipeline = SequentialAgent(
    name="shipment_status_pipeline",
    sub_agents=[
        ParallelAgent(
            name="concurrent_shipment_enrichment",
            sub_agents=[eta_worker, weather_worker, dock_worker],
        ),
        LlmAgent(
            name="shipment_synthesizer",
            model="gemini-2.5-flash",
            instruction=(
                "Synthesize a concise delivery ETA combining `{carrier_eta}`, "
                "`{weather_advisory}`, and `{dock_status}`."
            ),
        ),
    ],
)
```

---

## 5. Verification Commands & Reviewer Grading Rubric

Query Cloud Trace / Cloud Logging for loop-breaker events and run the deterministic unit harness:

```bash
# 1. Query Cloud Logging correlated with trace spans where the circuit breaker fired
gcloud logging read \
  'resource.type="cloud_run_revision" AND jsonPayload.loop_breaker_triggered=true' \
  --limit=10 \
  --format="table(timestamp, trace, jsonPayload.tool_name, jsonPayload.args_fingerprint)"

# 2. Run local loop-breaker and parallel-waterfall span assertions
pytest -q tests/test_cloud_trace_loop_triage.py
```

### Reviewer Grading Rubric

| Assertion ID | Observable Verification Check | Pass Criterion | Common Failure Trap |
| :--- | :--- | :--- | :--- |
| **`LAB10-A1`** | Feed malformed Canadian postal code `1234` that previously triggered 14 consecutive retries. | First call returns `{"retryable": False, "error_code": "INVALID_CANADIAN_POSTAL_CODE"}`; if LLM attempts a duplicate second call, `detect_and_break_tool_retry_loop` short-circuits immediately (`attempt <= 2`, zero timeouts). | Merely increasing Cloud Run `--timeout=300s` (burning 5x more Gemini tokens without fixing the infinite loop!). |
| **`LAB10-A2`** | Inspect Cloud Trace span waterfall for `shipment_status_pipeline` when each enrichment source takes `800ms`. | `carrier_eta_worker`, `weather_delay_worker`, and `warehouse_dock_worker` child spans start concurrently with overlapping timestamps; total enrichment stage completes in `~900ms` instead of `>2,700ms`. | Keeping all 3 tools on one `LlmAgent` without parallel invocation or `ParallelAgent` decomposition. |
| **`LAB10-A3`** | Audit exported Cloud Trace span attributes for PII compliance. | Spans record `gen_ai.tool.name`, `agent.tool.args_fingerprint` (SHA-256 hash), and token counts—with zero raw customer street addresses or phone numbers in span tags. | Dumping raw `json.dumps(args)` or full user chat transcripts into unredacted OpenTelemetry span attributes. |

---

## 6. Deep-Dive Reference & Lab Cross-Links

- **Reference Chapters**: [`cloud-trace-agent-observability.md`](../../reference/eval-and-deploy/cloud-trace-agent-observability.md) · [`agent-starter-pack-cicd-observability.md`](../../reference/eval-and-deploy/agent-starter-pack-cicd-observability.md) · [`adk-llm-and-workflow-agents.md`](../../reference/adk-and-protocols/adk-llm-and-workflow-agents.md)
- **Related Practical Labs**: [Lab 03: ADK Multi-Agent Topologies](../03-adk-multi-agent-topologies/index.md) · [Lab 09: Vertex AI Gen AI Trajectory Evaluation & CI Release Gate](../09-trajectory-evaluation-ci-gate/index.md) · [Lab 11: Deploying & Canary-Routing on Agent Engine vs. Cloud Run](../11-agent-engine-and-cloud-run-deploy/index.md)

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room hands-on practical lab specification authored for gcert-skills.
