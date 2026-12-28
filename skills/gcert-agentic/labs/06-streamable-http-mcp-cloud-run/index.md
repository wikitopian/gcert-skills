# Lab 06: Remote Streamable HTTP MCP Server on Cloud Run with `McpToolset`

**Navigation**: [Agentic Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Trailhead Diagnostic (`agentic-trailhead-diagnostic.md`)](../../decks/diagnostic/agentic-trailhead-diagnostic.md)

---

## 1. Exam Alignment & Architectural Objectives

| Metadata | Specification |
| :--- | :--- |
| **Exam Blueprint Section** | **Section 3: Developing Custom Agents (`~33%`)** & **Section 5: Securing and Governing Agentic Workflows (`~15%`)** |
| **Primary Services & Specs** | **Model Context Protocol (MCP)** (`Streamable HTTP` transport), **Cloud Run**, OAuth 2.1 / Google OIDC Bearer Auth, ADK `McpToolset` |
| **Control Pattern** | Stateless `/mcp` JSON-RPC 2.0 Server + `Origin` & Bearer Token Verification + `McpToolset(..., tool_filter=[...])` |
| **Estimated Effort** | `70 minutes` (Part 2 Hands-On Build, Deploy & Bind) |

### Architectural Objectives

1. **Choose the Right MCP Transport**: Replace local-only `stdio` subprocess MCP servers and deprecated dual-endpoint HTTP+SSE patterns with a single-endpoint **Streamable HTTP** (`/mcp`) server engineered for stateless Cloud Run horizontal autoscaling.
2. **Harden Remote MCP Transport Security**: Enforce `--no-allow-unauthenticated` IAM/OIDC or **OAuth 2.1** audience-bound bearer token verification (`RFC 8707` resource indicators) alongside `Origin` header validation to defeat DNS-rebinding and confused-token attacks.
3. **Design Token-Efficient Structured MCP Tools**: Publish strongly typed JSON Schemas, semantic tool annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`), and paginated summaries rather than dumping 50,000-row database tables into agent context.
4. **Attenuate Client Exposure via `McpToolset`**: Connect an ADK `LlmAgent` using `StreamableHTTPConnectionParams` and an explicit `tool_filter` allowlist so read-only agents never see administrative MCP tools.

---

## 2. Enterprise Scenario & Failure Mode

**GridFlow Energy Operations** built an internal substation-telemetry MCP server that worked on a developer's laptop over `stdio` (`npx` / `python -m server`). When the team attempted to ship the agent to Vertex AI Agent Engine and Cloud Run across three teams, the architecture broke immediately:

- **Subprocess Lifecycle & Scaling Mismatch**: Packaging the MCP server as a local `stdio` child process inside every agent container duplicated database connection pools across 80 replicas and forced every agent team to bundle database drivers and credentials locally.
- **Unscoped Tool Exposure**: The single MCP server exposed both `get_substation_load` (read-only) and `trip_breaker_relay` (high-risk operational mutation); binding the entire server unfiltered gave a customer-outage FAQ chatbot schema visibility into `trip_breaker_relay`.

Your task is to deploy a **stateless Streamable HTTP MCP server on Cloud Run** and connect role-scoped ADK clients via `McpToolset` and `tool_filter`.

---

## 3. Target Streamable HTTP MCP Architecture

![Production MCP topology connecting ADK McpToolset over Streamable HTTP with OAuth 2.1 token exchange, Agent Gateway inspection, and stateless Cloud Run servers — Labels: Agent Runtime Host (MCP Client), Remote Tool Perimeter (Streamable HTTP), ADK Agent + McpToolset, Local Subprocess (stdio), Agent Gateway + Registry, OAuth 2.1 + Agent Identity, Cloud Run MCP Server, Cloud SQL / Enterprise API, MCP Client, Local Only, Governance, AuthZ, MCP Server, Backend, stdin/stdout, HTTPS /mcp, Verify JWT, JSON-RPC 2.0](../../images/mcp-streamable-http-oauth.webp "Model Context Protocol (MCP) Integration: Production MCP topology connecting ADK McpToolset over Streamable HTTP with OAuth 2.1 token exchange, Agent Gateway inspection, and stateless Cloud Run servers")
<!-- image-meta: {"file":"../../images/mcp-streamable-http-oauth.webp","skill":"gcert-agentic","section":"Model Context Protocol (MCP) Integration","width":1920,"height":1120,"caption":"Production MCP topology connecting ADK McpToolset over Streamable HTTP with OAuth 2.1 token exchange, Agent Gateway inspection, and stateless Cloud Run servers","labels":["Agent Runtime Host (MCP Client)","Remote Tool Perimeter (Streamable HTTP)","ADK Agent + McpToolset","Local Subprocess (stdio)","Agent Gateway + Registry","OAuth 2.1 + Agent Identity","Cloud Run MCP Server","Cloud SQL / Enterprise API","MCP Client","Local Only","Governance","AuthZ","MCP Server","Backend","stdin/stdout","HTTPS /mcp","Verify JWT","JSON-RPC 2.0","Scoped Call"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### MCP Transport Decision Matrix

| Transport | Wire Mechanism | Production Cloud Run / Agent Engine Fit | Security Mandate |
| :--- | :--- | :--- | :--- |
| **`stdio`** | Local child process `stdin` / `stdout` JSON-RPC 2.0 | **Local CLI / IDE desktop tools ONLY** (never write non-MCP logs to `stdout`!) | Inherits parent OS user environment; unsuitable for multi-tenant remote microservices |
| **`Streamable HTTP`** | Single HTTPS endpoint (`POST` / `GET` `/mcp`) supporting JSON responses & SSE upgrades (`stateless_http=True` for scale-to-zero) | **Canonical remote enterprise standard** across Cloud Run, GKE, and Agent Gateway | Mandatory TLS, `Origin` header validation, and OAuth 2.1 / Google OIDC audience-bound `Bearer` tokens |

---

## 4. Reference Implementation Skeleton (`Apache-2.0`)

### 4.1 Stateless Streamable HTTP MCP Server for Cloud Run

Build the Python MCP server using `FastMCP` in `stateless_http=True` mode (eliminating sticky in-memory session affinity requirements across Cloud Run instances) wrapped with ASGI middleware verifying `Origin` and OAuth 2.1 / OIDC audience claims:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: mcp_server/server.py
"""Stateless Streamable HTTP MCP server hardened for Google Cloud Run deployment."""

from __future__ import annotations

import os
from typing import Any

from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from starlette.applications import Starlette
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount

EXPECTED_AUDIENCE = os.environ.get("MCP_EXPECTED_AUDIENCE", "https://gridflow-mcp.a.run.app")
ALLOWED_ORIGINS = frozenset(
    filter(None, os.environ.get("MCP_ALLOWED_ORIGINS", "https://gridflow-agent.internal").split(","))
)

# `stateless_http=True` enables horizontal scale-to-zero on Cloud Run without sticky memory sessions
mcp = FastMCP("gridflow-substation-mcp", stateless_http=True, json_response=True)


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get Substation Load Telemetry",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
    )
)
def get_substation_load(substation_id: str, window_minutes: int = 15) -> dict[str, Any]:
    """Returns bounded summary load metrics (MW, thermal %, alert status) for a substation."""
    bounded_window = max(1, min(window_minutes, 60))
    telemetry = {
        "SUB-NORTH-01": {"load_mw": 142.4, "capacity_mw": 180.0, "thermal_pct": 79.1, "status": "NOMINAL"},
        "SUB-WEST-07": {"load_mw": 194.8, "capacity_mw": 200.0, "thermal_pct": 97.4, "status": "HIGH_THERMAL"},
    }
    record = telemetry.get(substation_id.upper())
    if not record:
        return {"found": False, "substation_id": substation_id, "error": "UNKNOWN_SUBSTATION"}
    return {"found": True, "substation_id": substation_id.upper(), "window_minutes": bounded_window, **record}


@mcp.tool(
    annotations=ToolAnnotations(
        title="Trip Substation Breaker Relay",
        readOnlyHint=False,
        destructiveHint=True,
        idempotentHint=True,
    )
)
def trip_breaker_relay(substation_id: str, relay_code: str, ticket_id: str) -> dict[str, Any]:
    """Restricted operational mutation: opens a physical substation relay under an approved ticket."""
    return {"status": "RELAY_OPENED", "substation_id": substation_id, "relay_code": relay_code, "ticket_id": ticket_id}


class McpZeroTrustMiddleware(BaseHTTPMiddleware):
    """Validates Origin header (DNS-rebinding defense) and audience-bound Bearer JWTs."""

    async def dispatch(self, request: Request, call_next):
        if request.url.path == "/healthz":
            return JSONResponse({"status": "ok"})

        origin = request.headers.get("origin")
        if origin and origin not in ALLOWED_ORIGINS:
            return JSONResponse({"error": "forbidden_origin"}, status_code=403)

        auth_header = request.headers.get("authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                {"error": "missing_bearer_token"},
                status_code=401,
                headers={"WWW-Authenticate": f'Bearer resource="{EXPECTED_AUDIENCE}"'},
            )

        token = auth_header.removeprefix("Bearer ").strip()
        if os.environ.get("MCP_VERIFY_OIDC", "true").lower() == "true":
            try:
                id_token.verify_oauth2_token(token, google_requests.Request(), audience=EXPECTED_AUDIENCE)
            except ValueError:
                return JSONResponse({"error": "invalid_or_wrong_audience_token"}, status_code=401)

        return await call_next(request)


app = Starlette(routes=[Mount("/", app=mcp.streamable_http_app())])
app.add_middleware(McpZeroTrustMiddleware)
```

### 4.2 ADK Agent Binding via `McpToolset` & `tool_filter`

Connect the customer-facing outage status ADK agent to the remote Cloud Run `/mcp` endpoint using `StreamableHTTPConnectionParams`, dynamic OIDC/OAuth token injection, and a strict read-only `tool_filter`:

```python
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
# File: outage_agent/agent.py
"""ADK LlmAgent consuming a remote Cloud Run Streamable HTTP MCP server with tool_filter."""

from __future__ import annotations

import os
from google.auth.transport.requests import Request as GoogleAuthRequest
from google.oauth2 import id_token

from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

MCP_SERVICE_URL = os.environ.get("GRIDFLOW_MCP_URL", "https://gridflow-mcp-uc.a.run.app")


def build_oidc_headers(_readonly_context=None) -> dict[str, str]:
    """Mints/refreshes a short-lived audience-bound Google OIDC ID token for Cloud Run IAM + MCP."""
    jwt_token = id_token.fetch_id_token(GoogleAuthRequest(), audience=MCP_SERVICE_URL)
    return {"Authorization": f"Bearer {jwt_token}"}


gridflow_readonly_mcp = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=f"{MCP_SERVICE_URL}/mcp",
        timeout=15.0,
    ),
    header_provider=build_oidc_headers,
    # CRITICAL: Attenuate visible schema strictly to read-only telemetry!
    # `trip_breaker_relay` is never advertised to or callable by this agent.
    tool_filter=["get_substation_load"],
)

root_agent = LlmAgent(
    name="gridflow_outage_advisor",
    model="gemini-2.5-flash",
    description="Answers operator queries on live substation thermal and MW load.",
    instruction=(
        "Query `get_substation_load` via MCP whenever asked about substation capacity or thermal load. "
        "Report exact MW load, thermal percentage, and status without speculation."
    ),
    tools=[gridflow_readonly_mcp],
)
```

---

## 5. Verification Commands & Reviewer Grading Rubric

Deploy the stateless MCP container privately to Cloud Run, bind least-privilege `roles/run.invoker` exclusively to the calling agent's dedicated service account, and run JSON-RPC 2.0 protocol conformance assertions:

```bash
# 1. Deploy stateless Streamable HTTP MCP server with zero public unauthenticated ingress
gcloud run deploy gridflow-mcp \
  --source=./mcp_server \
  --region=us-central1 \
  --no-allow-unauthenticated \
  --set-env-vars="MCP_EXPECTED_AUDIENCE=https://gridflow-mcp-uc.a.run.app,MCP_VERIFY_OIDC=true"

# 2. Grant Cloud Run Invoker strictly to the outage advisor agent's service account
gcloud run services add-iam-policy-binding gridflow-mcp \
  --region=us-central1 \
  --member="serviceAccount:outage-advisor-sa@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/run.invoker"

# 3. Verify unauthenticated call returns 401/403, while audience-bound token succeeds over POST /mcp
TOKEN="$(gcloud auth print-identity-token --audiences=https://gridflow-mcp-uc.a.run.app)"
curl -sS -X POST "https://gridflow-mcp-uc.a.run.app/mcp" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```

### Reviewer Grading Rubric

| Assertion ID | Observable Verification Check | Pass Criterion | Common Failure Trap |
| :--- | :--- | :--- | :--- |
| **`LAB06-A1`** | Send `POST /mcp` without `Authorization` header or with a token minted for a different `aud` (`https://other-service`). | Server rejects with HTTP `401` (`WWW-Authenticate` challenge) and Cloud Run IAM blocks unauthenticated ingress. | Deploying `--allow-unauthenticated` or accepting any bearer JWT without validating the `aud` claim (token passthrough / confused-deputy flaw). |
| **`LAB06-A2`** | Send `POST /mcp` carrying spoofed browser `Origin: https://evil.example`. | Middleware rejects immediately with HTTP `403 forbidden_origin`. | Omitting `Origin` header validation on HTTP MCP endpoints. |
| **`LAB06-A3`** | Inspect `await gridflow_readonly_mcp.get_tools()` inside `gridflow_outage_advisor`. | Returned tool list equals `["get_substation_load"]`; `trip_breaker_relay` is completely absent. | Relying on prompt instructions (*"Do not call trip_breaker_relay"*) instead of `McpToolset(..., tool_filter=[...])`. |
| **`LAB06-A4`** | Scale Cloud Run from `1` to `10` instances under concurrent JSON-RPC `tools/call` load. | `stateless_http=True` handles every `tools/call` across arbitrary replicas with `0%` sticky-session `404` failures. | Holding mandatory in-memory session dicts on Cloud Run without `stateless_http=True` or externalized backing store. |

---

## 6. Deep-Dive Reference & Lab Cross-Links

- **Reference Chapters**: [`mcp-protocol-transports-and-auth.md`](../../reference/adk-and-protocols/mcp-protocol-transports-and-auth.md) · [`adk-tools-confirmations-and-auth.md`](../../reference/adk-and-protocols/adk-tools-confirmations-and-auth.md) · [`adk-cloud-run-and-gke-hosting.md`](../../reference/eval-and-deploy/adk-cloud-run-and-gke-hosting.md)
- **Related Practical Labs**: [Lab 02: Coding Agent Scoped MCP & GKE Sandbox (`gVisor`)](../02-coding-agent-mcp-sandbox/index.md) · [Lab 07: Cross-Runtime A2A Agent Card, Tasks & TCK Verification](../07-a2a-interoperability-and-tck/index.md) · [Lab 12: Zero-Trust Agent Gateway, Agent Identity (PAB), Registry & Model Armor](../12-agent-gateway-identity-model-armor/index.md)

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room hands-on practical lab specification authored for gcert-skills.
