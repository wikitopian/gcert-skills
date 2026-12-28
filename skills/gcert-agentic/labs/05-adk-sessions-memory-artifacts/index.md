# Lab 05: ADK Durable Sessions, State Prefixes, Memory Bank & ArtifactService

**Navigation**: [Agentic Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Trailhead Diagnostic (`agentic-trailhead-diagnostic.md`)](../../decks/diagnostic/agentic-trailhead-diagnostic.md)

---

## 1. Exam Alignment & Architectural Objectives

| Metadata | Specification |
| :--- | :--- |
| **Exam Blueprint Section** | **Section 3: Developing Custom Agents (`~33%`)** |
| **Primary Framework** | Google **Agent Development Kit (ADK)** (`SessionService`, `MemoryService`, `ArtifactService`) |
| **Persistence Backends** | `DatabaseSessionService` / `VertexAiSessionService` (AlloyDB / Cloud SQL / Firestore), **Vertex AI Memory Bank** (`VertexAiMemoryBankService`), **Cloud Storage** (`GcsArtifactService`) |
| **Estimated Effort** | `65 minutes` (Part 2 Hands-On Persistence & State Tiering) |

### Architectural Objectives

1. **Master the Four ADK `session.state` Prefix Scopes**: Partition conversational variables across `temp:` (single-invocation scratchpad), unprefixed keys (current session thread), `user:` (cross-session per-user preferences), and `app:` (global application configuration).
2. **Replace Ephemeral `InMemorySessionService` with Durable Storage**: Configure a persistent `DatabaseSessionService` (or managed `VertexAiSessionService`) so multi-instance Cloud Run / GKE autoscaling never drops active conversations on container restarts.
3. **Synthesize Long-Term Episodic Knowledge via `MemoryService`**: Ingest completed sessions into **Vertex AI Memory Bank** (`VertexAiMemoryBankService`) via `after_agent_callback` and retrieve personalized facts across separate sessions weeks later.
4. **Offload Binary Blobs from Context Windows via `ArtifactService`**: Persist generated PDFs, charts, and CSV exports as versioned `types.Part` blobs in Cloud Storage (`GcsArtifactService`) via `tool_context.save_artifact` / `load_artifact` without base64-bloating prompt history or `session.state`.

---

## 2. Enterprise Scenario & Failure Mode

**MedScribe Clinical Analytics** deployed an ADK research assistant on Cloud Run (`min-instances=0`, `max-instances=20`) enabling clinical biostatisticians to upload 15 MB cohort CSV extracts, generate survival-curve PNG plots, and maintain personal statistical significance defaults (`alpha = 0.01`, Bonferroni correction) across weekly study sessions. In production, three storage anti-patterns crippled the deployment:

- **Lost State Across Cloud Run Replicas**: Using `InMemorySessionService` meant every HTTP request routed to a different Cloud Run container instance started with an empty conversation history.
- **Token-Limit Crashes from Base64 Blobs**: Storing 15 MB CSV files and generated PNG bytes as base64 strings inside `session.state["latest_chart_b64"]` caused `400 INVALID_ARGUMENT` context-window overflows on Turn 2.
- **Leaked Scratchpad Flags Across Turns**: Intermediate SQL retry counters written to `session.state["sql_attempts"]` lingered across unrelated user questions instead of resetting at the end of each turn.

Your task is to refactor the agent around ADK's four state prefix scopes and three orthogonal persistence services.

---

## 3. Target ADK Persistence & State-Scope Architecture

```mermaid
flowchart TB
    RUN["ADK Runner (Stateless Cloud Run / Agent Engine Replica)"]

    subgraph STATE["1. SessionService (Structured Key-Value State + Event Log)"]
        TEMP["temp:* — Invocation-only scratchpad (never persisted past turn)"]
        SESS["<unprefixed> — Current session_id thread state"]
        USER["user:* — Shared across all sessions for user_id"]
        APP["app:* — Global configuration across all users in app_name"]
    end

    subgraph MEM["2. MemoryService (VertexAiMemoryBankService)"]
        ING["add_session_to_memory(session) -> LLM fact extraction & consolidation"]
        REC["load_memory / PreloadMemoryTool -> Semantic cross-session recall"]
    end

    subgraph ART["3. ArtifactService (GcsArtifactService -> Cloud Storage)"]
        SART["save_artifact('cohort_plot.png', Part.from_bytes) -> Version 0, 1, 2..."]
        UARTS["save_artifact('user:template.csv', ...) -> Cross-session user blob"]
    end

    RUN --> STATE
    RUN --> MEM
    RUN --> ART
```

### ADK State Scope & Persistence Reference Matrix

| State Key Syntax | Lifetime & Visibility | Persisted by Durable `SessionService`? | Canonical Exam Use Case |
| :--- | :--- | :--- | :--- |
| **`temp:<key>`** | Current turn (`InvocationContext`) **only** | **No** (discarded automatically when turn ends) | Passing intermediate SQL validation flags or token timers from `Stage 1` to `Stage 2` of a `SequentialAgent` |
| **`<key>`** (no prefix) | Single `session_id` for one `user_id` | **Yes** | Active shopping cart ID, current clinical trial cohort filter, multi-turn slot values |
| **`user:<key>`** | All `session_id`s belonging to the same `(app_name, user_id)` | **Yes** | Biostatistician's preferred confidence interval (`0.99`), locale, or authorized `cost_center` list |
| **`app:<key>`** | All users and sessions within `app_name` | **Yes** | Global feature flags, maintenance banners, active rubric schema version, or emergency kill-switch boolean |

---

## 4. Reference Implementation Skeleton (`Apache-2.0`)

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: medscribe_agent/persistence.py
"""Production ADK SessionService, MemoryService, ArtifactService, and state-prefix implementation."""

from __future__ import annotations

import os
from typing import Any, Optional

from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.artifacts import GcsArtifactService
from google.adk.memory import VertexAiMemoryBankService
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.adk.tools import load_memory
from google.adk.tools.tool_context import ToolContext
from google.genai import types


# --- 1. Tool Setting Scoped State & Saving Binary Artifacts Outside Context Window ---
async def configure_user_alpha_preference(alpha: float, tool_context: ToolContext) -> dict[str, Any]:
    """Persists the biostatistician's default p-value threshold across all future sessions."""
    if not (0.0001 <= alpha <= 0.10):
        return {"status": "error", "message": "alpha must be between 0.0001 and 0.10"}
    # `user:` prefix automatically scopes persistence across every session for this user_id
    tool_context.state["user:default_alpha"] = round(alpha, 4)
    # `temp:` prefix tracks per-turn mutation count and vanishes automatically after this turn
    tool_context.state["temp:prefs_updated_this_turn"] = True
    return {"status": "saved", "user_default_alpha": tool_context.state["user:default_alpha"]}


async def render_kaplan_meier_chart(
    cohort_id: str,
    svg_payload: str,
    tool_context: ToolContext,
) -> dict[str, Any]:
    """Stores a rendered chart in ArtifactService (GCS) and records only lightweight metadata in state."""
    chart_part = types.Part.from_bytes(
        data=svg_payload.encode("utf-8"),
        mime_type="image/svg+xml",
    )
    filename = f"kaplan_meier_{cohort_id}.svg"
    version = await tool_context.save_artifact(filename=filename, artifact=chart_part)

    # Store ONLY tiny pointer metadata in unprefixed session state — NEVER raw binary/base64!
    tool_context.state["latest_chart_ref"] = {"filename": filename, "version": version}
    return {
        "status": "artifact_saved",
        "filename": filename,
        "version": version,
        "byte_length": len(svg_payload.encode("utf-8")),
    }


async def inspect_saved_chart_header(filename: str, tool_context: ToolContext) -> dict[str, Any]:
    """Loads the latest version of an artifact on demand without polluting prior LLM turns."""
    artifact = await tool_context.load_artifact(filename=filename)
    if artifact is None or artifact.inline_data is None:
        return {"status": "not_found", "filename": filename}
    raw_bytes = artifact.inline_data.data
    return {
        "status": "loaded",
        "filename": filename,
        "mime_type": artifact.inline_data.mime_type,
        "byte_length": len(raw_bytes),
    }


# --- 2. Post-Turn Callback: Consolidate Session into Long-Term Memory Bank ---
async def archive_turn_to_memory_bank(callback_context: CallbackContext) -> Optional[types.Content]:
    """Asynchronously indexes session facts into Vertex AI Memory Bank when requested."""
    inv_ctx = callback_context._invocation_context
    if inv_ctx.memory_service and callback_context.state.get("archive_to_memory", True):
        await inv_ctx.memory_service.add_session_to_memory(inv_ctx.session)
    return None


medscribe_agent = LlmAgent(
    name="medscribe_analytics_agent",
    model="gemini-2.5-pro",
    description="Clinical biostatistics assistant with durable sessions, Memory Bank, and GCS artifacts.",
    instruction=(
        "Use `{user:default_alpha?}` (fallback `0.05`) for hypothesis tests and check `{app:compliance_banner?}`. "
        "Query `load_memory` when recalling prior clinical trials discussed in earlier sessions. "
        "Always persist binary plots or large CSV outputs via `render_kaplan_meier_chart` rather than inline text."
    ),
    tools=[
        configure_user_alpha_preference,
        render_kaplan_meier_chart,
        inspect_saved_chart_header,
        load_memory,
    ],
    after_agent_callback=archive_turn_to_memory_bank,
)


def build_production_runner() -> Runner:
    """Wires durable Cloud SQL/AlloyDB SessionService, Vertex AI Memory Bank, and GCS ArtifactService."""
    db_url = os.environ["ADK_SESSION_DB_URL"]  # e.g., postgresql+asyncpg://... (AlloyDB / Cloud SQL)
    gcs_bucket = os.environ["ADK_ARTIFACT_GCS_BUCKET"]
    project_id = os.environ["GOOGLE_CLOUD_PROJECT"]
    location = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
    agent_engine_id = os.environ["AGENT_ENGINE_ID"]

    return Runner(
        app_name="medscribe_clinical",
        agent=medscribe_agent,
        session_service=DatabaseSessionService(db_url=db_url),
        memory_service=VertexAiMemoryBankService(
            project=project_id,
            location=location,
            agent_engine_id=agent_engine_id,
        ),
        artifact_service=GcsArtifactService(bucket_name=gcs_bucket),
    )
```

---

## 5. Verification Commands & Reviewer Grading Rubric

Run the persistence verification suite using local SQLite `DatabaseSessionService` + `InMemoryArtifactService` + `InMemoryMemoryService` doubles to assert prefix scoping, cross-session `user:` survival, `temp:` eviction, and versioned binary artifact storage:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: tests/test_sessions_memory_artifacts.py
"""Deterministic tests for ADK state prefixes (temp:, user:, app:) and ArtifactService versioning."""

import pytest
from google.adk.artifacts import InMemoryArtifactService
from google.adk.events import Event, EventActions
from google.adk.sessions import DatabaseSessionService
from google.genai import types


@pytest.mark.asyncio
async def test_state_prefixes_scope_and_evict_correctly(tmp_path) -> None:
    db_file = tmp_path / "adk_sessions.sqlite"
    svc = DatabaseSessionService(db_url=f"sqlite:///{db_file}")

    s1 = await svc.create_session(
        app_name="medscribe",
        user_id="dr-chen",
        state={"app:compliance_banner": "HIPAA-STRICT", "cohort": "ONCO-01"},
    )
    delta_event = Event(
        author="medscribe_analytics_agent",
        actions=EventActions(
            state_delta={
                "user:default_alpha": 0.01,
                "temp:scratch_counter": 7,
                "cohort": "ONCO-02",
            }
        ),
    )
    await svc.append_event(session=s1, event=delta_event)

    # Open a brand-new session s2 for the SAME user ("dr-chen") and a different user ("dr-patel")
    s2_same_user = await svc.create_session(app_name="medscribe", user_id="dr-chen")
    s3_other_user = await svc.create_session(app_name="medscribe", user_id="dr-patel")

    assert "temp:scratch_counter" not in s2_same_user.state
    assert s2_same_user.state.get("user:default_alpha") == 0.01
    assert s2_same_user.state.get("cohort") is None  # Unprefixed key stays isolated to s1
    assert s3_other_user.state.get("user:default_alpha") is None  # Isolated per user_id
    assert s3_other_user.state.get("app:compliance_banner") == "HIPAA-STRICT"


@pytest.mark.asyncio
async def test_artifact_service_increments_versions_cleanly() -> None:
    art_svc = InMemoryArtifactService()
    p0 = types.Part.from_bytes(data=b"<svg>v0</svg>", mime_type="image/svg+xml")
    p1 = types.Part.from_bytes(data=b"<svg>v1-updated</svg>", mime_type="image/svg+xml")

    v0 = await art_svc.save_artifact(app_name="medscribe", user_id="dr-chen", session_id="s1", filename="plot.svg", artifact=p0)
    v1 = await art_svc.save_artifact(app_name="medscribe", user_id="dr-chen", session_id="s1", filename="plot.svg", artifact=p1)

    assert (v0, v1) == (0, 1)
    latest = await art_svc.load_artifact(app_name="medscribe", user_id="dr-chen", session_id="s1", filename="plot.svg")
    old = await art_svc.load_artifact(app_name="medscribe", user_id="dr-chen", session_id="s1", filename="plot.svg", version=0)
    assert latest.inline_data.data == b"<svg>v1-updated</svg>"
    assert old.inline_data.data == b"<svg>v0</svg>"
```

```bash
pytest -q tests/test_sessions_memory_artifacts.py
```

### Reviewer Grading Rubric

| Assertion ID | Observable Verification Check | Pass Criterion | Common Failure Trap |
| :--- | :--- | :--- | :--- |
| **`LAB05-A1`** | Mutate `temp:*`, unprefixed, `user:*`, and `app:*` state keys via `EventActions(state_delta=...)` or `tool_context.state`. | `temp:*` never leaks into subsequent turns; unprefixed stays in `s1`; `user:*` persists into `s2` for the same `user_id`; `app:*` is visible to all users. | Mutating `session.state` directly on a detached `Session` copy outside `CallbackContext` / `ToolContext` / `append_event` (bypassing `state_delta` persistence!). |
| **`LAB05-A2`** | Upload or render a 10 MB binary file across a 6-turn conversation. | Payload is stored in `GcsArtifactService` as a versioned `types.Part`; prompt token count remains flat across turns. | Base64-encoding PDFs/images into `session.state` or tool JSON return strings. |
| **`LAB05-A3`** | User closes Session 1 after discussing unstructured study notes, then asks an open-ended recall question in Session 2. | `VertexAiMemoryBankService` consolidates extracted facts from Session 1 and surfaces them via `load_memory` in Session 2. | Using `user:*` rigid key-value slots for open-ended semantic recall across hundreds of past conversations instead of `MemoryService`. |

---

## 6. Deep-Dive Reference & Lab Cross-Links

- **Reference Chapters**: [`adk-sessions-memory-and-artifacts.md`](../../reference/adk-and-protocols/adk-sessions-memory-and-artifacts.md) · [`adk-callbacks-and-context-management.md`](../../reference/adk-and-protocols/adk-callbacks-and-context-management.md)
- **Related Practical Labs**: [Lab 03: ADK Multi-Agent Topologies](../03-adk-multi-agent-topologies/index.md) · [Lab 04: ADK Callbacks, Guardrails & HITL Confirmations](../04-adk-callbacks-and-hitl/index.md) · [Lab 11: Deploying & Canary-Routing on Agent Engine vs. Cloud Run](../11-agent-engine-and-cloud-run-deploy/index.md)

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room hands-on practical lab specification authored for gcert-skills.
