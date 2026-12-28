#!/usr/bin/env python3
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""
Fail-closed Apache-2.0 / CC-BY-4.0 / Clean-Room reference corpus compiler for
`skills/gcert-agentic/reference/`.

Combines:
1. Verified `docs.cloud.google.com` CC-BY-4.0 pages (cached in `cache/html/gcert-agentic/`).
2. Pinned open-source Git repositories (`cache/git/<id>` at exact 40-char commit SHAs
   from `sources.lock.json`), normalizing Markdown/MDX links and stripping external images.
3. Clean-room first-party architectural synthesis guides (`CC-BY-4.0` / `Apache-2.0`).
"""

from __future__ import annotations

import json
import posixpath
import re
from pathlib import Path
from typing import Any

from tools.html_to_gfm import convert_cc_by_4_html_to_gfm, normalize_gfm_whitespace
from tools.license_gate import (
    DEFAULT_LOCK_PATH,
    DEFAULT_NOTICES_PATH,
    build_clean_room_footer,
    build_oss_git_attribution_footer,
    fetch_verified_cc_by_4_html,
    render_third_party_notices,
    verify_cc_by_4_html,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "gcert-agentic"
REF_ROOT = REPO_ROOT / "skills" / SKILL_NAME / "reference"
HTML_CACHE_DIR = REPO_ROOT / "cache" / "html" / SKILL_NAME
GIT_CACHE_DIR = REPO_ROOT / "cache" / "git"
FIGURES_MANIFEST_PATH = REPO_ROOT / "cache" / "agentic-figures-manifest.json"


def fetch_or_load_cc_html(source_id: str, url: str) -> tuple[str, dict[str, str]]:
    HTML_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = HTML_CACHE_DIR / f"{source_id}.json"
    if cache_file.exists():
        cached = json.loads(cache_file.read_text(encoding="utf-8"))
        prov = verify_cc_by_4_html(cached["finalUrl"], cached["html"])
        return cached["html"], prov
    html, prov = fetch_verified_cc_by_4_html(url, timeout=20.0)
    cache_file.write_text(
        json.dumps({"finalUrl": prov["canonicalUrl"], "html": html}),
        encoding="utf-8",
    )
    return html, prov


def inject_figures_after_h1(markdown: str, figure_blocks: list[str]) -> str:
    if not figure_blocks:
        return normalize_gfm_whitespace(markdown)
    joined_figs = "\n\n".join(figure_blocks)
    lines = markdown.split("\n")
    if lines and lines[0].startswith("# "):
        rebuilt = "\n".join([lines[0], "", joined_figs, *lines[1:]])
        return normalize_gfm_whitespace(rebuilt)
    return normalize_gfm_whitespace(f"{joined_figs}\n\n{markdown}")


def normalize_upstream_git_markdown(
    raw_text: str,
    *,
    repo_url: str,
    commit: str,
    rel_source_path: str,
) -> str:
    """
    Clean upstream Git Markdown / MDX so zero broken relative links, hotlinked images,
    raw HTML comments, or MDX imports remain outside fenced code blocks.
    """
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    # Strip YAML frontmatter at top of file
    text = re.sub(r"\A---\n[\s\S]*?\n---\n+", "", text)

    repo_clean = repo_url.rstrip("/").removesuffix(".git")
    source_dir = posixpath.dirname(rel_source_path.lstrip("/"))
    docs_prefix = "docs/" if rel_source_path.lstrip("/").startswith("docs/") else ""

    def _rewrite_link(match: re.Match[str]) -> str:
        prefix, raw_target, suffix = match.group(1), match.group(2).strip(), match.group(3)
        target_only = raw_target.split()[0] if raw_target else ""
        if (
            not target_only
            or target_only.startswith(("http://", "https://", "mailto:", "#", "skill://"))
        ):
            return match.group(0)
        if target_only.lower().startswith(("javascript:", "data:", "vbscript:", "tel:")):
            return prefix[1:-2]
        path_part, _, frag = target_only.partition("#")
        path_part = path_part.split("?", 1)[0]
        if path_part.startswith("/"):
            stripped_root = path_part.lstrip("/")
            joined = (
                f"{docs_prefix}{stripped_root}"
                if docs_prefix and not stripped_root.startswith("docs/")
                else stripped_root
            )
        else:
            joined = posixpath.normpath(posixpath.join(source_dir, path_part))
        joined = re.sub(r"^(\.\./)+", "", joined)
        frag_str = f"#{frag}" if frag else ""
        return f"{prefix}{repo_clean}/blob/{commit}/{joined}{frag_str}{suffix}"

    def _clean_unfenced_chunk(chunk_lines: list[str]) -> str:
        filtered: list[str] = []
        for line in chunk_lines:
            if re.match(r"^\s*(?:import|export)\s+.+from\s+['\"].+['\"];?\s*$", line):
                continue
            if "{%" in line or "--8<--" in line:
                continue
            adm = re.match(r'^\s*(?:!!!|\?\?\?\+?)\s+([a-zA-Z_-]+)(?:\s+"([^"]*)")?\s*$', line)
            if adm:
                kind_raw = adm.group(1).lower()
                kind = (
                    "WARNING"
                    if kind_raw in ("warning", "attention")
                    else "CAUTION"
                    if kind_raw in ("danger", "caution", "error")
                    else "IMPORTANT"
                    if kind_raw in ("important",)
                    else "TIP"
                    if kind_raw in ("tip", "hint", "success")
                    else "NOTE"
                )
                title_suffix = f" — **{adm.group(2)}**" if adm.group(2) else ""
                filtered.append(f"> [!{kind}]{title_suffix}")
                continue
            filtered.append(line)

        block = "\n".join(filtered)
        block = re.sub(r"<!--[\s\S]*?-->", "", block)
        block = re.sub(r"<img\b[^>]*>", "", block, flags=re.IGNORECASE)
        block = re.sub(
            r"</?(?:Note|Tip|Warning|Info|Caution|Card|CardGroup|Tabs|Tab|Steps|Step|Accordion|AccordionGroup|Frame)\b[^>]*>",
            "",
            block,
        )
        block = re.sub(
            r"!\[([^\]]*)\]\(([^)\n]+)\)",
            lambda m: f"*[Upstream diagram reference: {' '.join(m.group(1).split()) or 'Figure'}]*",
            block,
        )
        block = re.sub(r"(\[[^\]]+\]\()([^)\s]+(?:\s+\"[^\"]*\")?)(\))", _rewrite_link, block)
        return block

    segments_out: list[str] = []
    unfenced_buf: list[str] = []
    fence_buf: list[str] = []
    in_fence = False
    fence_marker = ""

    for line in text.split("\n"):
        stripped = line.lstrip()
        fm = re.match(r"^(`{3,}|~{3,})", stripped)
        if fm:
            marker = fm.group(1)
            if not in_fence:
                if unfenced_buf:
                    segments_out.append(_clean_unfenced_chunk(unfenced_buf))
                    unfenced_buf = []
                in_fence = True
                fence_marker = marker
                fence_buf = [line]
            elif marker[0] == fence_marker[0] and len(marker) >= len(fence_marker):
                fence_buf.append(line)
                segments_out.append("\n".join(fence_buf))
                fence_buf = []
                in_fence = False
                fence_marker = ""
            else:
                fence_buf.append(line)
            continue

        if in_fence:
            fence_buf.append(line)
        else:
            unfenced_buf.append(line)

    if unfenced_buf:
        segments_out.append(_clean_unfenced_chunk(unfenced_buf))
    if fence_buf:
        fence_buf.append(fence_marker)
        segments_out.append("\n".join(fence_buf))

    return normalize_gfm_whitespace("\n".join(segments_out))


CLEAN_ROOM_CHAPTERS: tuple[dict[str, Any], ...] = (
    {
        "domain": "low-code",
        "slug": "gemini-enterprise-and-cx-agent-studio",
        "section": "01-low-code-agents",
        "title": "Gemini Enterprise, Workflow Builder & CX Agent Studio Architecture",
        "figures": ["agentic-platform-spectrum", "cx-agent-studio-hybrid-flow"],
        "body": """## 1. Platform Positioning: Managed Low-Code vs. Custom ADK

Google Cloud separates rapid business/contact-center agent delivery from code-first orchestration along clear operational boundaries:

| Capability Dimension | Gemini Enterprise & Workflow Builder | Customer Experience Agent Studio (CX Agent Studio) | Agent Development Kit (ADK) |
| :--- | :--- | :--- | :--- |
| **Target Builder & Surface** | Workforce employees, internal business operations, no-code workflow automation | External omnichannel customer service (telephony voice, web chat, mobile, SMS) | Software & AI engineers authoring custom Python/Java/Go/TS codebases |
| **State & Control Model** | Connector-triggered multi-step tasks and enterprise assistant prompts | **Hybrid**: Deterministic state machine (**Pages**, **Transition Routes**, **Event Handlers**) + **Generative Playbooks** | Code-defined `LlmAgent`, `SequentialAgent`, `ParallelAgent`, `LoopAgent` & lifecycle callbacks |
| **Enterprise Grounding** | Out-of-the-box **Agent Search** connectors enforcing source-system user ACLs | **Agent Search** data stores (unstructured PDFs/HTML, structured FAQ/BigQuery) + OpenAPI webhooks | `AgentSearch`, `VertexAiRagRetrieval`, Vector Search, custom `McpToolset`, and A2A peers |
| **When It Wins on the Exam** | *"Enable non-developer business teams to automate internal Workspace/Jira/ServiceNow workflows while respecting user document ACLs"* | *"Build an omnichannel voice + chat support agent with strict deterministic identity/refund compliance gates alongside natural troubleshooting"* | *"Implement custom Python `before_tool_callback` validation, custom memory tiers, A2A delegation, or complex graph orchestration"* |

---

## 2. CX Agent Studio Hybrid State Architecture

Pure generative agents fail regulated contact-center workflows whenever business policy forbids discretionary overrides (for example, verifying caller OTP before disclosing PHI/PII or rejecting autonomous refunds above `$250`). CX Agent Studio solves this through **hybrid orchestration**:

1. **Flows, Pages, and Form Parameters (Deterministic State Machine)**:
   - Each **Page** models an explicit conversational state with typed **Form Parameters** (slots), entry fulfillments, and ordered **Transition Routes**.
   - Transition routes evaluate deterministic boolean expressions (`$session.params.authenticated = true AND $session.params.refund_amount <= 250`) **before** invoking generative fallback—guaranteeing policy invariants cannot be bypassed by prompt persuasion.
   - **Event Handlers** catch lifecycle and failure signals (`sys.no-match-default`, `sys.no-input-default`, webhook timeout errors, sentiment/escalation triggers) and route cleanly to live human-agent handoff with structured session transcripts.
2. **Generative Playbooks (Autonomous Goal Decomposition)**:
   - Once deterministic preconditions are satisfied, control transitions to a **Playbook** defined by a high-level **Goal**, natural-language **Instructions**, **Tool bindings** (OpenAPI specs, Agent Search data stores, or sub-playbooks), and **Few-Shot Examples** (demonstrating multi-tool reasoning trajectories and edge-case refusals).
3. **Multimodal & Omnichannel Ingestion**:
   - Voice channels stream real-time audio through Speech-to-Text / Text-to-Speech (barge-in, SSML prosody, DTMF dual-mode capture), while chat/mobile channels ingest user-uploaded images, receipts, and audio clips into multimodal Gemini playbook turns.

> [!IMPORTANT]
> **Exam Tie-Breaker**: Whenever a scenario requires **strict deterministic state transitions for regulatory or financial thresholds** *combined* with **conversational troubleshooting over unstructured manuals** and **minimal custom application code**, choose **CX Agent Studio hybrid Flows (Pages/Transition Routes) + Generative Playbooks + Agent Search** over building a custom ADK state machine from scratch.
""",
    },
    {
        "domain": "coding-agents",
        "slug": "coding-agents-skills-mcp-and-sandboxing",
        "section": "02-coding-agents",
        "title": "Coding Agents, Progressive Skills, Scoped MCP & Sandboxed Execution",
        "figures": ["coding-agent-sandbox-mcp"],
        "body": """## 1. Enterprise Coding Agent Architecture

Modern AI software-engineering platforms (including Google Antigravity CLI/SDK/IDE workflows and headless coding agents such as Claude Code on Vertex AI) separate the **reasoning & planning control plane** from **workspace policy**, **tool boundaries**, and **hermetic code execution**:

| Architectural Layer | Mechanism | Security & Performance Purpose |
| :--- | :--- | :--- |
| **1. Planner / Executor Routing** | Pair a deep-reasoning frontier planner model with high-throughput executor subagents on isolated worktrees/branches | Prevents context-window pollution during multi-file migrations, test triage, and parallel code review |
| **2. Workspace Policy & Progressive Skills** | Root/subtree policy files (`AGENTS.md`, rules) + on-demand `SKILL.md` directories (`name` + `description` frontmatter only at Turn 0) | Keeps Turn-0 context lean (~25 tokens/skill) while giving agents exact domain runbooks, schemas, and verification scripts on demand |
| **3. Attenuated MCP Tool Gateways** | Project-scoped `mcp.json` binding least-privilege **Model Context Protocol (MCP)** servers (`readOnlyHint`, OAuth 2.1 / Workload Identity) | Exposes structured issue trackers, schema catalogs, and CI status without handing the coding agent broad admin tokens or raw prod DB sockets |
| **4. Hermetic Execution Sandbox** | Ephemeral **GKE Sandbox (`gVisor`)** Pods or **Cloud Run Jobs** with VPC egress controls and zero host-daemon mounts | Isolates untrusted LLM-generated code, dependency `postinstall` scripts, and test suites from the host kernel and sibling tenants |

---

## 2. Hardening Coding Agents in CI/CD and Cloud Environments

1. **Zero Static Credentials (`Workload Identity Federation`)**:
   - Never inject long-lived service-account JSON keys or static PATs into a coding agent's environment variables (where prompt injection in a PR comment or dependency README could exfiltrate `process.env`).
   - Bind CI/CD and GKE/Cloud Run sandboxes via **Workload Identity** / **Workload Identity Federation** with narrow attribute conditions (`repository`, `ref`) and short-lived OIDC tokens.
2. **Defeating Indirect Prompt Injection in Repositories**:
   - Untrusted PR descriptions, issue bodies, and third-party source files can embed hidden instructions attempting to hijack a coding agent into modifying `.github/workflows`, exfiltrating secrets over `curl`, or approving its own PR.
   - Mitigate with **network egress allowlists** (Cloud NAT / VPC firewall / Service Mesh blocking arbitrary outbound internet hosts), **Model Armor** screening on untrusted issue/PR text, **read-only vs. write-scoped subagent separation**, and **mandatory human PR review + Binary Authorization** before production deployment.
3. **Choosing GKE Sandbox (`gVisor`) vs. Cloud Run Jobs for Code Execution**:
   - **Cloud Run Jobs**: Best for serverless, stateless batch verification or ephemeral repo tasks (`< 24h`) where zero cluster management is desired.
   - **GKE Autopilot/Standard with GKE Sandbox (`runtimeClassName: gvisor`)**: Best when running persistent multi-tenant coding-agent workspaces, custom warm container pools, Kubernetes `NetworkPolicy` east-west micro-segmentation, and user-space kernel syscall interception (`Sentry`).
""",
    },
    {
        "domain": "security",
        "slug": "agent-gateway-pab-and-hitl-governance",
        "section": "05-security-and-governance",
        "title": "Agent Gateway, Principal Access Boundaries (PAB) & HITL Governance",
        "figures": ["hitl-governance-control-loop"],
        "body": """## 1. Why Traditional L3/L4 Firewalls and Shared Service Accounts Fail Agentic Workloads

Traditional microservice security assumes deterministic call graphs: Service A calls `GET /v1/orders` on Service B using Service A's IAM service account. Autonomous agents break both assumptions simultaneously:

1. **Dynamic JSON-RPC Tool Multiplexing**: Over **MCP** (`POST /mcp` carrying `tools/call`) and **A2A** (`SendMessage`), every tool invocation shares the same HTTP path while the target capability and arguments live inside dynamic JSON-RPC payloads chosen at runtime by an LLM.
2. **The Confused-Deputy Threat**: If an enterprise agent runs under a single shared IAM service account holding access to all HR, Finance, and Engineering tables, a low-privilege user (or an indirect prompt injection inside an external document) can trick the agent into querying executive payroll data that the *agent* can read even though the *requesting user* cannot.

---

## 2. Four-Pillar Zero-Trust Agent Governance Stack

| Control Component | Role in Enterprise Agent Security | Threat Defeated |
| :--- | :--- | :--- |
| **Agent Identity + Principal Access Boundary (PAB)** | Assigns each agent a distinct cryptographic identity constrained by an IAM **Principal Access Boundary** policy defining the maximum set of resources the agent principal is ever eligible to access, paired with **OAuth 2.0 user delegation** for user-scoped data | Confused-deputy privilege escalation, lateral movement, and over-privileged shared service accounts |
| **Agent Registry** | Organization-curated catalog of approved agents, OpenAPI tools, and vetted MCP servers (`google.adk.integrations.agent_registry`) | "Shadow MCP servers," unvetted third-party tool bindings, and tool-poisoning supply-chain attacks |
| **Agent Gateway** | Identity- and payload-aware L7 proxy for Cloud Run / GKE governing ingress (client $\\to$ agent) and east-west/egress (agent $\\to$ MCP tool / A2A peer) by **agent name** and **tool name** rather than ephemeral Pod IPs | Uninspected JSON-RPC tool calls, unauthorized east-west agent chaining, and missing emergency kill switches |
| **Model Armor + Sensitive Data Protection (SDP)** | Inline inspection screening **user prompts**, **retrieved RAG/MCP tool outputs**, and **final LLM responses** against prompt-injection, jailbreak, malicious URL, and PII/secret de-identification templates | Direct jailbreaks, **indirect prompt injection** embedded in PDFs/tickets/web pages, and PII/credential leakage |

---

## 3. Risk-Tiered Human-in-the-Loop (HITL) Escalation

Not every tool call warrants human friction, and no destructive mutation should execute purely on probabilistic model confidence:

- **Tier 0 (Autonomous Read-Only)**: Search, RAG retrieval, and read-only telemetry tools execute immediately under PAB + OAuth 2.0 scopes.
- **Tier 1 (Bounded Reversible Mutations)**: Drafting tickets or staging branches executes autonomously with structured Cloud Audit Logs recording `agent_identity` and `causal_user`.
- **Tier 2 (High-Impact / Financial / Production Mutations)**: Enforced deterministically via ADK `require_confirmation=True` on `FunctionTool` / `McpToolset` or `before_tool_callback` policy checks—checkpointing the session state until an authorized human reviewer cryptographically approves, edits, or rejects the exact proposed tool arguments.
""",
    },
)


CC_DOC_SPECS: tuple[dict[str, Any], ...] = (
    {
        "id": "agentic-vertex-search-docs",
        "domain": "low-code",
        "slug": "agent-search-and-app-builder",
        "section": "01-low-code-agents",
        "title": "Vertex AI Search & Agent Builder Enterprise Grounding",
        "url": "https://docs.cloud.google.com/generative-ai-app-builder/docs",
        "figures": [],
    },
    {
        "id": "agentic-gke-sandbox-pods",
        "domain": "coding-agents",
        "slug": "gke-sandbox-gvisor-pods",
        "section": "02-coding-agents",
        "title": "GKE Sandbox (gVisor) Workload Isolation for Untrusted Code",
        "url": "https://docs.cloud.google.com/kubernetes-engine/docs/concepts/sandbox-pods",
        "figures": [],
    },
    {
        "id": "agentic-cloud-run-jobs",
        "domain": "coding-agents",
        "slug": "cloud-run-jobs-execution",
        "section": "02-coding-agents",
        "title": "Cloud Run Jobs for Ephemeral Containerized Task Execution",
        "url": "https://docs.cloud.google.com/run/docs/create-jobs",
        "figures": [],
    },
    {
        "id": "agentic-rag-engine-overview",
        "domain": "adk-and-protocols",
        "slug": "vertex-ai-rag-engine",
        "section": "03-developing-custom-agents",
        "title": "Vertex AI RAG Engine Architecture & Corpus Orchestration",
        "url": "https://docs.cloud.google.com/gemini/platform/build/rag-engine/rag-overview",
        "figures": ["enterprise-rag-grounding"],
    },
    {
        "id": "agentic-vector-search-overview",
        "domain": "adk-and-protocols",
        "slug": "vertex-ai-vector-search",
        "section": "03-developing-custom-agents",
        "title": "Vertex AI Vector Search Hybrid Dense & Sparse Retrieval",
        "url": "https://docs.cloud.google.com/gemini-enterprise-agent-platform/build/vector-search/overview",
        "figures": [],
    },
    {
        "id": "agentic-genai-evaluation",
        "domain": "eval-and-deploy",
        "slug": "vertex-ai-genai-evaluation",
        "section": "04-evaluating-and-deploying",
        "title": "Vertex AI Gen AI Evaluation Service & Adaptive Rubric Autoraters",
        "url": "https://docs.cloud.google.com/gemini/platform/models/evaluation",
        "figures": ["trajectory-evaluation-pipeline"],
    },
    {
        "id": "agentic-agent-engine-scale",
        "domain": "eval-and-deploy",
        "slug": "vertex-ai-agent-engine-runtime",
        "section": "04-evaluating-and-deploying",
        "title": "Scaling & Operating Agents on Vertex AI Agent Runtime",
        "url": "https://docs.cloud.google.com/gemini/platform/scale",
        "figures": ["agent-runtime-deployment"],
    },
    {
        "id": "agentic-cloud-trace-overview",
        "domain": "eval-and-deploy",
        "slug": "cloud-trace-agent-observability",
        "section": "04-evaluating-and-deploying",
        "title": "Cloud Trace Distributed Tracing for Latency & Loop Triage",
        "url": "https://docs.cloud.google.com/trace/docs/overview",
        "figures": ["agent-observability-trace"],
    },
    {
        "id": "agentic-model-armor-overview",
        "domain": "security",
        "slug": "model-armor-inline-protection",
        "section": "05-security-and-governance",
        "title": "Model Armor Prompt-Injection, Jailbreak & Output Screening",
        "url": "https://docs.cloud.google.com/model-armor/overview",
        "figures": ["agent-gateway-model-armor"],
    },
    {
        "id": "agentic-sensitive-data-protection",
        "domain": "security",
        "slug": "sensitive-data-protection-sdp",
        "section": "05-security-and-governance",
        "title": "Sensitive Data Protection (SDP) Discovery, Redaction & Tokenization",
        "url": "https://docs.cloud.google.com/sensitive-data-protection/docs",
        "figures": [],
    },
)


OSS_GIT_SPECS: tuple[dict[str, Any], ...] = (
    {
        "domain": "coding-agents",
        "slug": "adk-skills-and-cli-workflows",
        "section": "02-coding-agents",
        "title": "ADK Agent Skills Progressive Disclosure & CLI Workflows",
        "gitSourceId": "google-adk-docs",
        "paths": ["docs/skills/index.md", "docs/get-started/agents-cli.md"],
        "figures": [],
    },
    {
        "domain": "adk-and-protocols",
        "slug": "adk-llm-and-workflow-agents",
        "section": "03-developing-custom-agents",
        "title": "ADK LlmAgent, Workflow Agents (Sequential, Parallel, Loop) & Routing",
        "gitSourceId": "google-adk-docs",
        "paths": [
            "docs/agents/llm-agents.md",
            "docs/workflows/patterns.md",
            "docs/agents/custom-agents.md",
            "docs/agents/routing.md",
        ],
        "figures": ["adk-agent-hierarchy"],
    },
    {
        "domain": "adk-and-protocols",
        "slug": "adk-tools-confirmations-and-auth",
        "section": "03-developing-custom-agents",
        "title": "ADK Function Tools, OpenAPI Tools, HITL Confirmations & Auth",
        "gitSourceId": "google-adk-docs",
        "paths": [
            "docs/tools-custom/function-tools.md",
            "docs/tools-custom/openapi-tools.md",
            "docs/tools-custom/confirmation.md",
            "docs/tools-custom/authentication.md",
        ],
        "figures": [],
    },
    {
        "domain": "adk-and-protocols",
        "slug": "adk-callbacks-and-context-management",
        "section": "03-developing-custom-agents",
        "title": "ADK Lifecycle Callbacks, Context Compaction & Prompt Caching",
        "gitSourceId": "google-adk-docs",
        "paths": [
            "docs/callbacks/types-of-callbacks.md",
            "docs/callbacks/design-patterns-and-best-practices.md",
            "docs/context/caching.md",
            "docs/context/compaction.md",
        ],
        "figures": ["adk-callbacks-state-memory"],
    },
    {
        "domain": "adk-and-protocols",
        "slug": "adk-sessions-memory-and-artifacts",
        "section": "03-developing-custom-agents",
        "title": "ADK SessionService, State Scopes, MemoryService & ArtifactService",
        "gitSourceId": "google-adk-docs",
        "paths": [
            "docs/sessions/memory.md",
            "docs/artifacts/index.md",
            "docs/integrations/firestore-session-service.md",
            "docs/integrations/database-memory.md",
        ],
        "figures": [],
    },
    {
        "domain": "adk-and-protocols",
        "slug": "mcp-protocol-transports-and-auth",
        "section": "03-developing-custom-agents",
        "title": "Model Context Protocol (MCP) Architecture, Streamable HTTP & OAuth 2.1",
        "gitSourceId": "model-context-protocol",
        "paths": [
            "docs/specification/2026-07-28/architecture/index.mdx",
            "docs/specification/2025-11-25/basic/transports.mdx",
            "docs/specification/2025-11-25/basic/authorization.mdx",
            "docs/specification/2026-07-28/server/tools.mdx",
        ],
        "figures": ["mcp-streamable-http-oauth"],
    },
    {
        "domain": "adk-and-protocols",
        "slug": "a2a-protocol-discovery-and-lifecycle",
        "section": "03-developing-custom-agents",
        "title": "Agent2Agent (A2A) Protocol Specification: Agent Cards, Tasks & Streaming",
        "gitSourceId": "a2a-protocol",
        "paths": [
            "docs/topics/what-is-a2a.md",
            "docs/topics/a2a-and-mcp.md",
            "docs/topics/agent-discovery.md",
            "docs/topics/life-of-a-task.md",
            "docs/topics/streaming-and-async.md",
        ],
        "figures": ["a2a-protocol-interoperability"],
    },
    {
        "domain": "eval-and-deploy",
        "slug": "adk-trajectory-evaluation-and-simulation",
        "section": "04-evaluating-and-deploying",
        "title": "ADK Trajectory Evaluation Criteria, Custom Metrics & User Simulation",
        "gitSourceId": "google-adk-docs",
        "paths": [
            "docs/evaluate/index.md",
            "docs/evaluate/criteria.md",
            "docs/evaluate/user-sim.md",
        ],
        "figures": [],
    },
    {
        "domain": "eval-and-deploy",
        "slug": "adk-cloud-run-and-gke-hosting",
        "section": "04-evaluating-and-deploying",
        "title": "Deploying ADK Agents to Cloud Run, GKE & Agent Runtime Environments",
        "gitSourceId": "google-adk-docs",
        "paths": [
            "docs/deploy/cloud-run.md",
            "docs/deploy/gke.md",
            "docs/integrations/agent-runtime-environment.md",
        ],
        "figures": [],
    },
    {
        "domain": "eval-and-deploy",
        "slug": "agent-starter-pack-cicd-observability",
        "section": "04-evaluating-and-deploying",
        "title": "Agent Starter Pack Production CI/CD, Terraform & Telemetry",
        "gitSourceId": "gcp-agent-starter-pack",
        "paths": [
            "docs/guide/deployment.md",
            "docs/cli/setup_cicd.md",
            "docs/guide/observability/cloud-trace.md",
            "docs/guide/observability/bq-agent-analytics.md",
        ],
        "figures": [],
    },
    {
        "domain": "security",
        "slug": "adk-agent-identity-registry-and-armor",
        "section": "05-security-and-governance",
        "title": "ADK Integrations: Agent Identity, Agent Registry & Model Armor",
        "gitSourceId": "google-adk-docs",
        "paths": [
            "docs/integrations/agent-identity.md",
            "docs/integrations/agent-registry.md",
            "docs/integrations/model-armor.md",
        ],
        "figures": ["agent-identity-pab-registry"],
    },
)


def main() -> None:
    figures = json.loads(FIGURES_MANIFEST_PATH.read_text(encoding="utf-8"))
    lock_data = json.loads(DEFAULT_LOCK_PATH.read_text(encoding="utf-8"))
    git_by_id = {g["id"]: g for g in lock_data["gitSources"]}

    other_docs = [
        d for d in lock_data.get("docSources", []) if d.get("skill") != SKILL_NAME
    ]
    agentic_doc_entries: list[dict[str, Any]] = []
    chapter_manifest: list[dict[str, Any]] = []

    # 1. Clean-room chapters
    for spec in CLEAN_ROOM_CHAPTERS:
        fig_blocks = [figures[f]["mdDepth2"] for f in spec["figures"]]
        md = f"# {spec['title']}\n\n{spec['body'].strip()}\n\n{build_clean_room_footer()}"
        md = inject_figures_after_h1(md, fig_blocks)
        out_file = REF_ROOT / spec["domain"] / f"{spec['slug']}.md"
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(md, encoding="utf-8")
        chapter_manifest.append(
            {
                "slug": spec["slug"],
                "title": spec["title"],
                "domain": spec["domain"],
                "section": spec["section"],
                "path": f"reference/{spec['domain']}/{spec['slug']}.md",
                "provenanceClass": "clean-room",
                "sourceUrl": "",
                "license": "CC-BY-4.0",
            }
        )
        print(f"Clean-room {spec['slug']} -> {len(md)} chars")

    # 2. Fail-closed CC-BY-4.0 docs.cloud.google.com chapters
    for spec in CC_DOC_SPECS:
        html, prov = fetch_or_load_cc_html(spec["id"], spec["url"])
        md = convert_cc_by_4_html_to_gfm(
            final_url=prov["canonicalUrl"],
            html=html,
            title_override=spec["title"],
        )
        fig_blocks = [figures[f]["mdDepth2"] for f in spec["figures"]]
        md = inject_figures_after_h1(md, fig_blocks)
        out_file = REF_ROOT / spec["domain"] / f"{spec['slug']}.md"
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(md, encoding="utf-8")

        agentic_doc_entries.append(
            {
                "id": spec["id"],
                "skill": SKILL_NAME,
                "title": spec["title"],
                "url": prov["canonicalUrl"],
                "proseLicense": prov["proseLicense"],
                "codeLicense": prov["codeLicense"],
                "copyrightHolder": prov["copyrightHolder"],
            }
        )
        chapter_manifest.append(
            {
                "slug": spec["slug"],
                "title": spec["title"],
                "domain": spec["domain"],
                "section": spec["section"],
                "path": f"reference/{spec['domain']}/{spec['slug']}.md",
                "provenanceClass": "cc-by-4.0-docs",
                "sourceUrl": prov["canonicalUrl"],
                "license": prov["proseLicense"],
            }
        )
        print(f"CC-BY-4.0 {spec['slug']} -> {len(md)} chars")

    # 3. Pinned Apache-2.0 / MIT / CC-BY-4.0 OSS Git chapters
    for spec in OSS_GIT_SPECS:
        git_meta = git_by_id[spec["gitSourceId"]]
        repo_dir = GIT_CACHE_DIR / spec["gitSourceId"]
        segments: list[str] = []
        for rel_p in spec["paths"]:
            src_file = repo_dir / rel_p
            if not src_file.is_file():
                raise FileNotFoundError(f"Missing pinned upstream file: {src_file}")
            cleaned = normalize_upstream_git_markdown(
                src_file.read_text(encoding="utf-8"),
                repo_url=git_meta["repository"],
                commit=git_meta["commit"],
                rel_source_path=rel_p,
            )
            # Demote top-level `# ` inside merged segments to `## ` so chapter has single clean H1
            cleaned_lines = [
                f"#{ln}" if ln.startswith("# ") else ln for ln in cleaned.splitlines()
            ]
            segments.append("\n".join(cleaned_lines).strip())

        footer = build_oss_git_attribution_footer(
            repo_name=git_meta["repository"].removeprefix("https://github.com/"),
            repo_url=git_meta["repository"],
            commit=git_meta["commit"],
            source_path=spec["paths"][0],
            license_spdx=git_meta["license"],
            license_url=git_meta["licenseUrl"],
            copyright_holder=git_meta["copyrightHolder"],
            modifications=f"Compiled and normalized from {', '.join(spec['paths'])} into a self-contained Deep Skill reference chapter.",
        )
        fig_blocks = [figures[f]["mdDepth2"] for f in spec["figures"]]
        joined_body = "\n\n---\n\n".join(segments)
        md = f"# {spec['title']}\n\n{joined_body}\n\n{footer}"
        md = inject_figures_after_h1(md, fig_blocks)
        out_file = REF_ROOT / spec["domain"] / f"{spec['slug']}.md"
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(md, encoding="utf-8")

        repo_clean = git_meta["repository"].rstrip("/").removesuffix(".git")
        chapter_manifest.append(
            {
                "slug": spec["slug"],
                "title": spec["title"],
                "domain": spec["domain"],
                "section": spec["section"],
                "path": f"reference/{spec['domain']}/{spec['slug']}.md",
                "provenanceClass": "oss-git",
                "sourceUrl": f"{repo_clean}/blob/{git_meta['commit']}/{spec['paths'][0]}",
                "license": git_meta["license"],
            }
        )
        print(f"OSS-Git {spec['slug']} -> {len(md)} chars")

    lock_data["docSources"] = other_docs + agentic_doc_entries
    DEFAULT_LOCK_PATH.write_text(json.dumps(lock_data, indent=2) + "\n", encoding="utf-8")
    DEFAULT_NOTICES_PATH.write_text(render_third_party_notices(lock_data), encoding="utf-8")

    ref_manifest_path = REPO_ROOT / "cache" / "agentic-references-manifest.json"
    ref_manifest_path.write_text(json.dumps(chapter_manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Compiled {len(chapter_manifest)} total reference chapters for {SKILL_NAME}.")


if __name__ == "__main__":
    main()
