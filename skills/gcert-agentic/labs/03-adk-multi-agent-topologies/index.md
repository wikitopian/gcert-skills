# Lab 03: ADK Multi-Agent Orchestration (`SequentialAgent`, `ParallelAgent`, `LoopAgent`)

**Navigation**: [Agentic Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Trailhead Diagnostic (`agentic-trailhead-diagnostic.md`)](../../decks/diagnostic/agentic-trailhead-diagnostic.md)

---

## 1. Exam Alignment & Architectural Objectives

| Metadata | Specification |
| :--- | :--- |
| **Exam Blueprint Section** | **Section 3: Developing Custom Agents (`~33%`)** |
| **Primary Framework** | Google **Agent Development Kit (ADK)** (`google-adk` Python SDK) on Vertex AI Gemini |
| **Control Pattern** | Root `LlmAgent` Router + `SequentialAgent` + `ParallelAgent` (isolated `output_key`s) + `LoopAgent` (`EventActions(escalate=True)` & `max_iterations`) |
| **Estimated Effort** | `75 minutes` (Part 2 Hands-On Python Build & Verification) |

### Architectural Objectives

1. **Separate Dynamic Intent Routing from Deterministic Control Flow**: Use a root `LlmAgent` coordinator (`sub_agents=[...]`) *only* where open-ended user intent classification is needed, delegating predictable multi-stage execution to deterministic ADK workflow controllers (`SequentialAgent`, `ParallelAgent`, `LoopAgent`).
2. **Prevent Parallel State Race Conditions**: Fan out three independent compliance/risk audits concurrently using `ParallelAgent`, assigning **distinct `output_key` slots** per branch before aggregating in a downstream synthesizer.
3. **Wire Zero-Prompt-Bloat State Templating**: Pass structured Pydantic outputs across pipeline stages via `output_key` and `{state_var}` / `{state_var?}` instruction templating inside shared `session.state`.
4. **Bound Iterative Critique Deterministically**: Implement a generator-critic `LoopAgent` guarded by **both** a custom `BaseAgent` emitting `EventActions(escalate=True)` upon passing rubric checks **and** a hard `max_iterations=3` token-budget ceiling.

---

## 2. Enterprise Scenario & Failure Mode

**Aegis Commercial Underwriting** is replacing a monolithic 12-tool single-agent prompt that drafts commercial cyber-insurance quotes. In production benchmarks, the monolithic single `LlmAgent` exhibited three classic failure modes:

- **Skipped Mandatory Audits**: In `14%` of runs, the LLM generated a binding quote summary without invoking all three required checks (Sanctions Screening, CVE Attack-Surface Score, and Loss-History Actuarial Check).
- **Sequential Latency Penalty**: Even when all three checks ran, the single agent invoked them serially (`3 x 1.8s = 5.4s`), breaching the `3.0s` underwriting desk SLA.
- **Unbounded Self-Critique Loops**: An ad-hoc retry loop occasionally burned 18 consecutive LLM turns debating wording tweaks without terminating.

Your task is to compose an idiomatic **ADK multi-agent hierarchy** combining `LlmAgent`, `SequentialAgent`, `ParallelAgent`, and `LoopAgent` with deterministic termination guarantees.

---

## 3. Target Multi-Agent Hierarchy

![ADK multi-agent composition combining LlmAgent dynamic delegation with deterministic SequentialAgent, ParallelAgent, and LoopAgent workflow controllers — Labels: Root Coordinator & Deterministic Workflow Controllers, Root LlmAgent Router, SequentialAgent, ParallelAgent, LoopAgent, Retriever Specialist, Synthesizer Specialist, Risk & Policy Auditor, Rubric Critic Agent, Coordinator, Pipeline, Fan-Out, Refinement, LlmAgent, Exit Gate, Route, Step 1, Step 2](../../images/adk-agent-hierarchy.webp "Developing Custom Agents with ADK: ADK multi-agent composition combining LlmAgent dynamic delegation with deterministic SequentialAgent, ParallelAgent, and LoopAgent workflow controllers")
<!-- image-meta: {"file":"../../images/adk-agent-hierarchy.webp","skill":"gcert-agentic","section":"Developing Custom Agents with ADK","width":1920,"height":1120,"caption":"ADK multi-agent composition combining LlmAgent dynamic delegation with deterministic SequentialAgent, ParallelAgent, and LoopAgent workflow controllers","labels":["Root Coordinator & Deterministic Workflow Controllers","Root LlmAgent Router","SequentialAgent","ParallelAgent","LoopAgent","Retriever Specialist","Synthesizer Specialist","Risk & Policy Auditor","Rubric Critic Agent","Coordinator","Pipeline","Fan-Out","Refinement","LlmAgent","Exit Gate","Route","Step 1","Step 2","Concurrent","Iterate"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### Execution Graph & Shared `session.state` Dataflow

```mermaid
flowchart TD
    ROOT["Root LlmAgent: underwriting_router"] -->|"FAQ / Policy Lookup"| FAQ["LlmAgent: policy_faq_specialist"]
    ROOT -->|"New Submission Quote"| PIPE["SequentialAgent: quote_underwriting_pipeline"]

    PIPE --> S1["Stage 1 — ParallelAgent: concurrent_risk_audit"]
    S1 --> B1["LlmAgent: sanctions_auditor -> state['sanctions_report']"]
    S1 --> B2["LlmAgent: cyber_cve_auditor -> state['cve_report']"]
    S1 --> B3["LlmAgent: actuarial_loss_auditor -> state['loss_report']"]

    PIPE --> S2["Stage 2 — LoopAgent: memo_refinement_loop (max_iterations=3)"]
    S2 --> L1["LlmAgent: memo_drafter -> state['draft_memo']"]
    L1 --> L2["LlmAgent: compliance_critic -> state['critique_verdict']"]
    L2 --> L3["BaseAgent: EscalateOnPassGate (EventActions(escalate=True))"]
```

---

## 4. Reference Implementation Skeleton (`Apache-2.0`)

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: underwriting_agent/agent.py
"""ADK multi-agent hierarchy composing LlmAgent, SequentialAgent, ParallelAgent, and LoopAgent."""

from __future__ import annotations

from typing import AsyncGenerator, Literal
from pydantic import BaseModel, Field

from google.adk.agents import BaseAgent, LlmAgent, LoopAgent, ParallelAgent, SequentialAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event, EventActions


class CritiqueVerdict(BaseModel):
    status: Literal["pass", "revise"] = Field(
        description="Set 'pass' only when all 3 risk reports and exclusions are cited accurately."
    )
    missing_requirements: list[str] = Field(default_factory=list)


# --- Stage 1: Concurrent Risk Fan-Out (distinct output_key per branch!) ---
sanctions_auditor = LlmAgent(
    name="sanctions_auditor",
    model="gemini-2.5-flash",
    include_contents="none",
    instruction="Screen applicant entity against OFAC/EU watchlists and summarize findings concisely.",
    output_key="sanctions_report",
)

cyber_cve_auditor = LlmAgent(
    name="cyber_cve_auditor",
    model="gemini-2.5-flash",
    include_contents="none",
    instruction="Assess applicant external attack surface, unpatched critical CVEs, and MFA posture.",
    output_key="cve_report",
)

actuarial_loss_auditor = LlmAgent(
    name="actuarial_loss_auditor",
    model="gemini-2.5-flash",
    include_contents="none",
    instruction="Compute 5-year loss-ratio band and recommended deductible tier for the submission.",
    output_key="loss_report",
)

concurrent_risk_audit = ParallelAgent(
    name="concurrent_risk_audit",
    description="Executes sanctions, cyber CVE, and actuarial loss audits concurrently.",
    sub_agents=[sanctions_auditor, cyber_cve_auditor, actuarial_loss_auditor],
)


# --- Stage 2: Bounded Generator-Critic Loop (escalate=True + max_iterations=3) ---
memo_drafter = LlmAgent(
    name="memo_drafter",
    model="gemini-2.5-pro",
    instruction=(
        "Draft or revise an executive cyber-underwriting bind memo integrating:\n"
        "- Sanctions Screening: {sanctions_report}\n"
        "- Cyber CVE Posture: {cve_report}\n"
        "- Actuarial Loss Analysis: {loss_report}\n"
        "- Prior Compliance Critique (if any): {critique_verdict?}\n"
        "Include explicit ransomware sub-limit exclusions and required MFA warranties."
    ),
    output_key="draft_memo",
)

compliance_critic = LlmAgent(
    name="compliance_critic",
    model="gemini-2.5-flash",
    include_contents="none",
    instruction=(
        "Audit `{draft_memo}` against `{sanctions_report}`, `{cve_report}`, and `{loss_report}`.\n"
        "Verify that every risk signal, deductible figure, and ransomware exclusion is present."
    ),
    output_schema=CritiqueVerdict,
    output_key="critique_verdict",
)


class EscalateOnPassGate(BaseAgent):
    """Deterministic exit gate terminating LoopAgent immediately once compliance_critic passes."""

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        verdict = ctx.session.state.get("critique_verdict") or {}
        passed = isinstance(verdict, dict) and verdict.get("status") == "pass"
        yield Event(
            author=self.name,
            actions=EventActions(escalate=passed),
        )


memo_refinement_loop = LoopAgent(
    name="memo_refinement_loop",
    max_iterations=3,
    sub_agents=[
        memo_drafter,
        compliance_critic,
        EscalateOnPassGate(name="escalate_on_pass_gate"),
    ],
)


# --- Deterministic Pipeline & Root Dynamic Coordinator ---
quote_underwriting_pipeline = SequentialAgent(
    name="quote_underwriting_pipeline",
    description=(
        "Handles all new commercial cyber-insurance quote submissions by running concurrent "
        "risk audits followed by compliance-verified bind memo generation."
    ),
    sub_agents=[concurrent_risk_audit, memo_refinement_loop],
)

policy_faq_specialist = LlmAgent(
    name="policy_faq_specialist",
    model="gemini-2.5-flash",
    description="Answers general broker questions about standard policy definitions and endorsements.",
    instruction="Answer general policy terminology questions concisely without generating bind quotes.",
)

root_agent = LlmAgent(
    name="underwriting_router",
    model="gemini-2.5-flash",
    description="Routes broker requests between general FAQ lookup and full quote underwriting.",
    instruction=(
        "Delegate general coverage definition questions to `policy_faq_specialist`. "
        "Delegate any applicant submission or quote request to `quote_underwriting_pipeline`."
    ),
    sub_agents=[policy_faq_specialist, quote_underwriting_pipeline],
)
```

> [!TIP]
> **Why `SequentialAgent`, `ParallelAgent`, and `LoopAgent` Take Zero `model=` Parameter**: ADK workflow agents do not call an LLM to decide their next step—their control flow is 100% deterministic Python orchestration over `sub_agents`, eliminating orchestration latency and non-deterministic skipped steps.

---

## 5. Verification Commands & Reviewer Grading Rubric

Execute the ADK `InMemoryRunner` verification harness asserting concurrent execution, collision-free `session.state` keys, and loop termination behavior:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: tests/test_underwriting_topology.py
"""Deterministic structural and runtime assertions for Lab 03 multi-agent topology."""

import pytest
from google.adk.runners import InMemoryRunner
from google.genai import types
from underwriting_agent.agent import (
    concurrent_risk_audit,
    memo_refinement_loop,
    quote_underwriting_pipeline,
    root_agent,
)


def test_parallel_branches_use_disjoint_output_keys() -> None:
    keys = [ag.output_key for ag in concurrent_risk_audit.sub_agents]
    assert len(keys) == 3
    assert len(set(keys)) == 3, f"ParallelAgent output_key collision detected: {keys}"


def test_loop_agent_enforces_hard_iteration_ceiling() -> None:
    assert memo_refinement_loop.max_iterations is not None
    assert 1 <= memo_refinement_loop.max_iterations <= 5


@pytest.mark.asyncio
async def test_end_to_end_pipeline_populates_all_state_slots() -> None:
    runner = InMemoryRunner(agent=root_agent, app_name="underwriting_test")
    session = await runner.session_service.create_session(
        app_name="underwriting_test", user_id="broker-42"
    )
    msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text="Underwrite a $5M cyber quote for Acme Logistics Inc.")],
    )
    events = [ev async for ev in runner.run_async(user_id="broker-42", session_id=session.id, new_message=msg)]
    updated = await runner.session_service.get_session(
        app_name="underwriting_test", user_id="broker-42", session_id=session.id
    )
    assert events, "Expected non-empty event stream"
    for required_key in ("sanctions_report", "cve_report", "loss_report", "draft_memo", "critique_verdict"):
        assert required_key in updated.state, f"Missing expected state key: {required_key}"
```

```bash
pytest -q tests/test_underwriting_topology.py
```

### Reviewer Grading Rubric

| Assertion ID | Observable Verification Check | Pass Criterion | Common Failure Trap |
| :--- | :--- | :--- | :--- |
| **`LAB03-A1`** | Inspect `output_key` across all `ParallelAgent.sub_agents`. | Three unique keys (`sanctions_report`, `cve_report`, `loss_report`) with zero shared-key overwrite races. | Assigning `output_key="audit_result"` to multiple `ParallelAgent` branches (last writer silently overwrites peers). |
| **`LAB03-A2`** | Inspect `memo_drafter` first-iteration prompt rendering when `critique_verdict` is not yet set. | Optional `{critique_verdict?}` placeholder renders cleanly on Iteration 1 without raising `KeyError`. | Writing `{critique_verdict}` without the trailing `?` optional marker for state variables populated later in the loop. |
| **`LAB03-A3`** | Force `compliance_critic` to return `{"status": "pass"}` on Iteration 1 vs. `"revise"` indefinitely. | Pass case halts after Iteration 1 via `EventActions(escalate=True)`; infinite `"revise"` halts strictly at `max_iterations=3`. | Omitting `max_iterations` or relying on an LLM text string `"STOP"` without emitting `EventActions(escalate=True)`. |
| **`LAB03-A4`** | Verify agent hierarchy ownership invariant. | Each sub-agent instance belongs to at most one parent `sub_agents` list across the tree. | Reusing the exact same `LlmAgent` Python object instance inside two different parent agents (ADK raises a parent-conflict `ValueError`). |

---

## 6. Deep-Dive Reference & Lab Cross-Links

- **Reference Chapters**: [`adk-llm-and-workflow-agents.md`](../../reference/adk-and-protocols/adk-llm-and-workflow-agents.md) · [`adk-sessions-memory-and-artifacts.md`](../../reference/adk-and-protocols/adk-sessions-memory-and-artifacts.md)
- **Related Practical Labs**: [Lab 04: ADK Callbacks, Guardrails & HITL Confirmations](../04-adk-callbacks-and-hitl/index.md) · [Lab 05: ADK Durable Sessions, State Prefixes, Memory Bank & Artifacts](../05-adk-sessions-memory-artifacts/index.md) · [Lab 10: OpenTelemetry Cloud Trace Loop & Latency Triage](../10-cloud-trace-loop-triage/index.md)

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room hands-on practical lab specification authored for gcert-skills.
