# Lab 07: Cross-Runtime Agent2Agent (A2A) Agent Card, Task Lifecycle & TCK Conformance

**Navigation**: [Agentic Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Trailhead Diagnostic (`agentic-trailhead-diagnostic.md`)](../../decks/diagnostic/agentic-trailhead-diagnostic.md)

---

## 1. Exam Alignment & Architectural Objectives

| Metadata | Specification |
| :--- | :--- |
| **Exam Blueprint Section** | **Section 3: Developing Custom Agents (`~33%`)** |
| **Primary Protocol & SDK** | **Agent2Agent (A2A) Protocol**, ADK `to_a2a` / `RemoteA2aAgent`, Open-Source **A2A Technology Compatibility Kit (TCK)** |
| **Control Pattern** | `/.well-known/agent.json` Discovery + Opaque Stateful `Task` State Machine (`submitted` $\to$ `working` $\to$ `input-required` $\to$ `completed`) + `Artifact` Emission |
| **Estimated Effort** | `75 minutes` (Part 2 Hands-On Interoperability & TCK Conformance) |

### Architectural Objectives

1. **Draw the Exact MCP vs. A2A Boundary**: Use **MCP** when an agent calls deterministic tools/schemas; use **A2A** when delegating multi-turn, asynchronous goals to an **opaque autonomous peer agent** running on a different framework (LangGraph, CrewAI, Java/Go ADK) or organizational boundary without exposing internal prompts, memory, or private DB tools.
2. **Publish a Spec-Compliant Agent Card**: Serve discovery metadata at `/.well-known/agent.json` (and protocol-aligned well-known discovery endpoints) declaring skills, input/output MIME modes, streaming capabilities, and OAuth 2.0 / OIDC `securitySchemes`.
3. **Implement the Full Stateful `Task` Lifecycle**: Drive deterministic task transitions across `submitted`, `working`, `input-required` (multi-turn clarification using the same `taskId` / `contextId`), and terminal `completed` while emitting structured `Artifact` parts.
4. **Verify Wire Conformance with the A2A TCK**: Run the open-source **A2A Technology Compatibility Kit (TCK)** across JSON-RPC 2.0 and HTTP+JSON bindings to catch subtle protocol drift before cross-team integration.

---

## 2. Enterprise Scenario & Architectural Boundary

**GlobalFreight Customs Consortium** connects two independently operated engineering organizations:
- **Carrier Orchestrator Team (Google Cloud Vertex AI Agent Engine, Python ADK)**: Coordinates international container bookings.
- **Customs Brokerage Partner (GKE Standard, external Java/LangGraph stack)**: Performs multi-step harmonized tariff classification (`HS-Code`) requiring proprietary regulatory memory, multi-turn commercial invoice clarification, and signed customs declaration artifacts.

The Customs Partner refuses to expose its internal tariff database or proprietary reasoning prompts as raw MCP tools. Instead, both organizations agree to interoperate as **opaque peers over the Agent2Agent (A2A) protocol**.

---

## 3. Target A2A Peer Collaboration Topology

![Agent2Agent (A2A) protocol peer collaboration across heterogeneous agent runtimes via Agent Cards, stateful Tasks, streaming SSE/gRPC updates, and opaque encapsulates — Labels: Client Agent Domain (ADK on Agent Engine), Remote Peer Agent Domain (GKE / Cross-Org), 1. Agent Card Discovery, 2. Client Orchestrator, A2A Server Endpoint, Task State Machine, Messages, Parts & Artifacts, Opaque Internal Execution, Discovery, A2A Client, Transport, Lifecycle, Payloads, Encapsulated, Fetch Card, SendMessage, Transition, Execute](../../images/a2a-protocol-interoperability.webp "Agent2Agent (A2A) Cross-Agent Interoperability: Agent2Agent (A2A) protocol peer collaboration across heterogeneous agent runtimes via Agent Cards, stateful Tasks, streaming SSE/gRPC updates, and opaque encapsulates")
<!-- image-meta: {"file":"../../images/a2a-protocol-interoperability.webp","skill":"gcert-agentic","section":"Agent2Agent (A2A) Cross-Agent Interoperability","width":1920,"height":1120,"caption":"Agent2Agent (A2A) protocol peer collaboration across heterogeneous agent runtimes via Agent Cards, stateful Tasks, streaming SSE/gRPC updates, and opaque encapsulates","labels":["Client Agent Domain (ADK on Agent Engine)","Remote Peer Agent Domain (GKE / Cross-Org)","1. Agent Card Discovery","2. Client Orchestrator","A2A Server Endpoint","Task State Machine","Messages, Parts & Artifacts","Opaque Internal Execution","Discovery","A2A Client","Transport","Lifecycle","Payloads","Encapsulated","Fetch Card","SendMessage","Transition","Execute","Emit Artifact","SSE / Push"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### A2A Stateful `Task` State Machine

```mermaid
stateDiagram-v2
    [*] --> submitted: SendMessage (new task)
    submitted --> working: Peer begins tariff classification
    working --> input_required: Missing country_of_origin / material composition
    input_required --> working: Client replies with same taskId + contextId
    working --> completed: Emit signed CustomsDeclaration Artifact
    working --> failed: Unrecoverable upstream error
    working --> canceled: CancelTask request
    completed --> [*]
    failed --> [*]
    canceled --> [*]
```

> [!NOTE]
> In A2A JSON wire payloads, the hyphenated state literal is **`"input-required"`** (and `"auth-required"` when delegated user credentials must be supplied out-of-band). Once a `Task` enters a terminal state (`"completed"`, `"failed"`, `"canceled"`, `"rejected"`), it cannot transition back to `"working"`—follow-up work opens a new `Task` sharing the same `contextId`.

---

## 4. Reference Implementation Skeleton (`Apache-2.0`)

### 4.1 Discovery Agent Card (`/.well-known/agent.json`)

Publish the remote Customs Brokerage peer's capability contract, supported MIME modalities, and OAuth 2.0 security requirements:

```json
{
  "name": "customs_tariff_specialist",
  "description": "Autonomous customs brokerage peer classifying HS tariff codes and emitting customs clearance artifacts.",
  "url": "https://customs-a2a.partner.example/a2a",
  "version": "1.0.0",
  "capabilities": {
    "streaming": true,
    "pushNotifications": false,
    "stateTransitionHistory": true
  },
  "defaultInputModes": ["text/plain", "application/json"],
  "defaultOutputModes": ["text/plain", "application/json"],
  "securitySchemes": {
    "partner_oidc": {
      "type": "openIdConnect",
      "openIdConnectUrl": "https://accounts.google.com/.well-known/openid-configuration"
    }
  },
  "security": [{ "partner_oidc": [] }],
  "skills": [
    {
      "id": "classify_hs_tariff",
      "name": "Harmonized Tariff Classification & Clearance",
      "description": "Classifies commercial freight items into 10-digit HS codes; transitions to input-required when origin or composition is missing.",
      "tags": ["customs", "tariff", "hs-code", "freight"],
      "examples": [
        "Classify 400 cartons of lithium-iron-phosphate battery cells shipping from Busan to Los Angeles."
      ]
    }
  ]
}
```

### 4.2 A2A Server Endpoint Driving `submitted -> working -> input-required -> completed`

Implement an A2A-compliant peer endpoint supporting both JSON-RPC 2.0 (`message/send`, `tasks/get`, `tasks/cancel`) and RESTful HTTP+JSON bindings while encapsulating internal classification logic:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: customs_peer/a2a_server.py
"""Clean-room A2A peer server implementing Agent Card discovery, Task transitions, and Artifacts."""

from __future__ import annotations

import uuid
from typing import Any
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Customs Brokerage A2A Peer")

AGENT_CARD: dict[str, Any] = {
    "name": "customs_tariff_specialist",
    "description": "Autonomous customs brokerage peer classifying HS tariff codes.",
    "url": "http://127.0.0.1:8080/a2a",
    "version": "1.0.0",
    "capabilities": {"streaming": False, "pushNotifications": False, "stateTransitionHistory": True},
    "defaultInputModes": ["text/plain", "application/json"],
    "defaultOutputModes": ["text/plain", "application/json"],
    "skills": [
        {
            "id": "classify_hs_tariff",
            "name": "Harmonized Tariff Classification",
            "description": "Determines 10-digit HS tariff codes and duty rates.",
            "tags": ["customs", "hs-code"],
        }
    ],
}

TASKS: dict[str, dict[str, Any]] = {}
TERMINAL_STATES = frozenset({"completed", "failed", "canceled", "rejected"})


@app.get("/.well-known/agent.json")
@app.get("/.well-known/agent-card.json")
async def get_agent_card() -> dict[str, Any]:
    return AGENT_CARD


def _extract_text(message: dict[str, Any]) -> str:
    chunks = []
    for part in message.get("parts", []):
        if part.get("kind") == "text" or "text" in part:
            chunks.append(str(part.get("text", "")))
    return " ".join(chunks).strip()


def _advance_task(message: dict[str, Any]) -> dict[str, Any]:
    task_id = message.get("taskId") or f"task-{uuid.uuid4().hex[:12]}"
    context_id = message.get("contextId") or f"ctx-{uuid.uuid4().hex[:12]}"
    user_text = _extract_text(message).lower()

    if task_id in TASKS and TASKS[task_id]["status"]["state"] in TERMINAL_STATES:
        raise ValueError(f"Task {task_id} is already in terminal state '{TASKS[task_id]['status']['state']}'")

    task = TASKS.setdefault(
        task_id,
        {
            "kind": "task",
            "id": task_id,
            "contextId": context_id,
            "status": {"state": "submitted"},
            "history": [],
            "artifacts": [],
            "transitions": ["submitted"],
        },
    )
    task["history"].append(message)
    task["status"] = {"state": "working"}
    task["transitions"].append("working")

    # Require multi-turn clarification if country of origin is missing across task history
    combined_context = " ".join(_extract_text(m).lower() for m in task["history"])
    if "origin:" not in combined_context and "from " not in combined_context:
        prompt_msg = {
            "kind": "message",
            "role": "agent",
            "messageId": f"msg-{uuid.uuid4().hex[:10]}",
            "taskId": task_id,
            "contextId": context_id,
            "parts": [
                {
                    "kind": "text",
                    "text": "Clarification required: please specify country of origin (e.g., 'origin: KR') to finalize HS tariff duty rate.",
                }
            ],
        }
        task["status"] = {"state": "input-required", "message": prompt_msg}
        task["transitions"].append("input-required")
        return task

    # All required facts present -> emit structured CustomsDeclaration Artifact and complete
    declaration_artifact = {
        "artifactId": f"art-{uuid.uuid4().hex[:10]}",
        "name": "customs_hs_declaration.json",
        "parts": [
            {
                "kind": "data",
                "data": {
                    "hs_code": "8507.60.0020",
                    "description": "Lithium-ion / LFP storage cells",
                    "duty_rate_pct": 3.4,
                    "verified_origin_context": user_text,
                },
            }
        ],
    }
    task["artifacts"] = [declaration_artifact]
    task["status"] = {"state": "completed"}
    task["transitions"].append("completed")
    return task


@app.post("/a2a")
async def handle_a2a_jsonrpc(rpc: dict[str, Any]) -> dict[str, Any]:
    rpc_id = rpc.get("id")
    method = rpc.get("method")
    params = rpc.get("params") or {}

    try:
        if method in ("message/send", "SendMessage"):
            result = _advance_task(params["message"])
            return {"jsonrpc": "2.0", "id": rpc_id, "result": result}
        if method in ("tasks/get", "GetTask"):
            tid = params.get("id")
            if tid not in TASKS:
                return {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32001, "message": "Task not found"}}
            return {"jsonrpc": "2.0", "id": rpc_id, "result": TASKS[tid]}
        if method in ("tasks/cancel", "CancelTask"):
            tid = params.get("id")
            if tid not in TASKS:
                return {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32001, "message": "Task not found"}}
            TASKS[tid]["status"] = {"state": "canceled"}
            TASKS[tid]["transitions"].append("canceled")
            return {"jsonrpc": "2.0", "id": rpc_id, "result": TASKS[tid]}
        return {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    except ValueError as exc:
        return {"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32602, "message": str(exc)}}


@app.get("/a2a/v1/tasks/{task_id}")
async def get_task_http_json(task_id: str) -> dict[str, Any]:
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail="Task not found")
    return TASKS[task_id]
```

### 4.3 Consuming the Remote Peer from ADK via `RemoteA2aAgent`

On the Google Cloud Carrier Orchestrator side, consume the partner's `/.well-known/agent.json` card as a first-class sub-agent without coupling to its internal implementation:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: carrier_orchestrator/agent.py
"""ADK root orchestrator delegating customs clearance to a remote A2A peer agent."""

from google.adk.agents import LlmAgent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

customs_peer = RemoteA2aAgent(
    name="customs_tariff_specialist",
    description="Remote A2A customs peer classifying HS tariff codes and duty rates.",
    agent_card="https://customs-a2a.partner.example/.well-known/agent.json",
)

root_agent = LlmAgent(
    name="freight_booking_orchestrator",
    model="gemini-2.5-pro",
    instruction=(
        "Coordinate container bookings. Delegate all HS tariff classification and duty "
        "clearance tasks to `customs_tariff_specialist` and relay any `input-required` "
        "clarification prompts back to the shipper."
    ),
    sub_agents=[customs_peer],
)
```

---

## 5. Verification Commands & Reviewer Grading Rubric

Start the A2A peer server, verify multi-turn `submitted -> working -> input-required -> completed` transitions, and execute the open-source **A2A Technology Compatibility Kit (TCK)** suite:

```bash
# 1. Start the A2A peer endpoint locally
uvicorn customs_peer.a2a_server:app --host 127.0.0.1 --port 8080 &

# 2. Verify discovery card at /.well-known/agent.json
curl -fsS http://127.0.0.1:8080/.well-known/agent.json | jq '.skills[0].id'

# 3. Run the open-source A2A TCK mandatory conformance checks against the peer URL
a2a-tck --server-url http://127.0.0.1:8080/a2a --category mandatory

# 4. Run local lifecycle unit assertions (input-required resumption + terminal immutability)
pytest -q tests/test_a2a_lifecycle.py
```

### Reviewer Grading Rubric

| Assertion ID | Observable Verification Check | Pass Criterion | Common Failure Trap |
| :--- | :--- | :--- | :--- |
| **`LAB07-A1`** | `GET /.well-known/agent.json` discovery check. | Returns HTTP `200` JSON containing `name`, `url`, `version`, `capabilities`, `skills`, and `securitySchemes` with zero leaked internal system prompts or DB credentials. | Exposing internal SQL schemas or proprietary chain-of-thought system prompts inside the public Agent Card. |
| **`LAB07-A2`** | Send ambiguous freight request lacking origin, then reply with `origin: KR` referencing the returned `taskId` and `contextId`. | Turn 1 transitions `submitted -> working -> input-required`; Turn 2 resumes the **same** `taskId`, transitions `working -> completed`, and emits `customs_hs_declaration.json` in `artifacts`. | Minting an unrelated new `taskId` on Turn 2 and losing Turn 1's item description context. |
| **`LAB07-A3`** | Attempt `message/send` referencing a `taskId` already in `completed` or `canceled` state. | Server rejects mutation of terminal `Task` with JSON-RPC error `-32602` (invalid params/terminal task) per A2A specification. | Re-opening a terminal `completed` task instead of starting a new `Task` within the existing `contextId`. |

---

## 6. Deep-Dive Reference & Lab Cross-Links

- **Reference Chapters**: [`a2a-protocol-discovery-and-lifecycle.md`](../../reference/adk-and-protocols/a2a-protocol-discovery-and-lifecycle.md) · [`mcp-protocol-transports-and-auth.md`](../../reference/adk-and-protocols/mcp-protocol-transports-and-auth.md)
- **Related Practical Labs**: [Lab 06: Remote Streamable HTTP MCP Server on Cloud Run](../06-streamable-http-mcp-cloud-run/index.md) · [Lab 12: Zero-Trust Agent Gateway, Agent Identity (PAB), Registry & Model Armor](../12-agent-gateway-identity-model-armor/index.md)

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room hands-on practical lab specification authored for gcert-skills.
