#!/usr/bin/env python3
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""
Deterministic generator for all 14 clean-room EXIF-tagged WebP architecture
diagrams in `skills/gcert-agentic/images/` plus `cache/agentic-figures-manifest.json`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tools.diagram_svg import (
    ArchitectureDiagram,
    DiagramEdge,
    DiagramNode,
    DiagramZone,
    render_architecture_svg,
)
from tools.exif_webp import render_svg_to_exif_webp

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "gcert-agentic"
IMAGES_DIR = REPO_ROOT / "skills" / SKILL_NAME / "images"
MANIFEST_PATH = REPO_ROOT / "cache" / "agentic-figures-manifest.json"


def agentic_diagram_specs() -> list[dict[str, Any]]:
    return [
        {
            "slug": "agentic-platform-spectrum",
            "section": "Agentic Platform Selection Spectrum",
            "caption": "Architectural decision spectrum comparing Gemini Enterprise Workflow Builder, CX Agent Studio, Developer Coding Agents, and Custom ADK Agents",
            "diagram": ArchitectureDiagram(
                title="Google Cloud Agentic Platform Decision Spectrum",
                subtitle="Select managed low-code studios vs. sandboxed coding agents vs. custom programmatic ADK topologies",
                zones=[
                    DiagramZone("lowcode", "1. Low-Code Managed Studios (~13%)", 25, 100, 290, 405, "teal"),
                    DiagramZone("coding", "2. Coding Agents (~17%)", 335, 100, 285, 405, "purple"),
                    DiagramZone("custom", "3. Custom Programmatic Agents (~33%)", 640, 100, 295, 405, "blue"),
                ],
                nodes=[
                    DiagramNode("gem_ent", "Gemini Enterprise", "Employee workspace assistant,\nWorkflow Builder & Connectors", "Workforce", 45, 145, 250, 105, "teal"),
                    DiagramNode("cx_studio", "CX Agent Studio", "Customer-facing omnichannel:\nPages, Routes + Playbooks", "Contact Ctr", 45, 275, 250, 105, "emerald"),
                    DiagramNode("asearch", "Agent Search Grounding", "Managed chunking, ACL-aware\nenterprise data connectors", "Managed RAG", 45, 400, 250, 85, "slate"),
                    DiagramNode("cli_ide", "Coding Agents (CLI / SDK)", "Repo-aware planning, skills,\nrules & multi-file edits", "Dev Velocity", 355, 145, 245, 105, "purple"),
                    DiagramNode("mcp_dev", "Scoped MCP Tooling", "Read/write boundaries over\nforge, DB & test runners", "MCP Tools", 355, 275, 245, 105, "amber"),
                    DiagramNode("sbox", "GKE gVisor / Cloud Run Job", "Ephemeral container sandbox\nfor untrusted code exec", "Isolation", 355, 400, 245, 85, "rose"),
                    DiagramNode("adk_core", "Agent Development Kit (ADK)", "Python/Java code-first loops,\ncallbacks, state & HITL", "Code-First", 660, 145, 255, 105, "blue"),
                    DiagramNode("proto", "MCP + A2A Interoperability", "McpToolset + cross-vendor\nAgent2Agent task delegation", "Open Specs", 660, 275, 255, 105, "teal"),
                    DiagramNode("runtime", "Agent Engine / Cloud Run / GKE", "Managed session runtime or\ncustom container hosting", "Production", 660, 400, 255, 85, "emerald"),
                ],
                edges=[
                    DiagramEdge("gem_ent", "asearch", "Grounds"),
                    DiagramEdge("cx_studio", "asearch", "Grounds"),
                    DiagramEdge("cli_ide", "mcp_dev", "Invokes"),
                    DiagramEdge("mcp_dev", "sbox", "Executes"),
                    DiagramEdge("adk_core", "proto", "Binds"),
                    DiagramEdge("proto", "runtime", "Deploys"),
                ],
            ),
        },
        {
            "slug": "cx-agent-studio-hybrid-flow",
            "section": "Building Agents Using Low-Code Tools",
            "caption": "CX Agent Studio hybrid state machine combining deterministic Pages and Transition Routes with generative Playbooks and Agent Search data stores",
            "diagram": ArchitectureDiagram(
                title="CX Agent Studio — Hybrid Deterministic Flow + Generative Playbook",
                subtitle="Enforce compliance gates with deterministic Pages/Routes while delegating open-ended reasoning to Playbooks",
                zones=[
                    DiagramZone("det", "Deterministic State Machine (Compliance & Transactions)", 30, 100, 445, 405, "blue"),
                    DiagramZone("gen", "Generative Playbooks & Multimodal Grounding", 500, 100, 430, 405, "purple"),
                ],
                nodes=[
                    DiagramNode("ingress", "Voice / Web / Multimodal", "Audio, image & text turns\nSTT/TTS + event handlers", "Ingress", 55, 150, 185, 100, "slate"),
                    DiagramNode("page_auth", "Page: Verify Identity", "Form parameters, webhook\nOTP check, transition route", "State Page", 265, 150, 185, 100, "blue"),
                    DiagramNode("page_pay", "Page: Refund Policy Gate", "Deterministic condition:\namount <= $250 threshold", "Guardrail", 265, 285, 185, 100, "rose"),
                    DiagramNode("hitl_esc", "Live Human Agent Handoff", "Escalation event handler\nwith full structured context", "HITL", 55, 285, 185, 100, "amber"),
                    DiagramNode("playbook", "Generative Playbook", "Goal + natural-language steps,\nfew-shot tool examples", "LLM Loop", 525, 150, 190, 105, "purple"),
                    DiagramNode("datastore", "Agent Search Data Store", "Unstructured PDFs, HTML,\nBigQuery & ACL grounding", "Grounding", 735, 150, 175, 105, "emerald"),
                    DiagramNode("openapi", "OpenAPI / Webhook Tools", "Authenticated REST actions\nfor CRM & order lookups", "Tools", 525, 290, 190, 100, "teal"),
                    DiagramNode("safety", "In-Console Guardrails", "Banned phrases, grounding\nthresholds & fallback routes", "Safety", 735, 290, 175, 100, "rose"),
                ],
                edges=[
                    DiagramEdge("ingress", "page_auth", "Start"),
                    DiagramEdge("page_auth", "playbook", "Verified"),
                    DiagramEdge("playbook", "datastore", "Retrieve"),
                    DiagramEdge("playbook", "openapi", "Call API"),
                    DiagramEdge("playbook", "page_pay", "Refund Req"),
                    DiagramEdge("page_pay", "hitl_esc", ">$250"),
                    DiagramEdge("safety", "playbook", "Constrain"),
                ],
            ),
        },
        {
            "slug": "coding-agent-sandbox-mcp",
            "section": "Using Coding Agents for Application Development",
            "caption": "Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution",
            "diagram": ArchitectureDiagram(
                title="Coding Agent Architecture — Skills, MCP Boundaries & Sandboxing",
                subtitle="Separate reasoning control plane from hermetic, least-privilege code execution and tool gateways",
                zones=[
                    DiagramZone("ctrl", "Coding Agent Control Plane (CLI / SDK / IDE)", 25, 100, 415, 405, "purple"),
                    DiagramZone("exec", "Hermetic Execution & Scoped Tool Perimeter", 465, 100, 465, 405, "teal"),
                ],
                nodes=[
                    DiagramNode("planner", "Planner / Executor Loop", "Frontier planner model +\nhigh-throughput executor", "Orchestrator", 45, 150, 180, 105, "purple"),
                    DiagramNode("skills", "Agent Skills & Rules", "Progressive SKILL.md specs,\nAGENTS.md workspace policy", "Context", 240, 150, 180, 105, "blue"),
                    DiagramNode("subag", "Parallel Subagent Fan-Out", "Isolated branch/worktree\nverification & code review", "Workers", 45, 295, 375, 90, "slate"),
                    DiagramNode("gvisor", "GKE Sandbox (gVisor) / Job", "User-space kernel isolation,\nno host socket, egress deny", "Sandbox", 490, 145, 205, 105, "rose"),
                    DiagramNode("mcp_srv", "Scoped MCP Servers", "Read-only docs/schema vs.\nattenuated issue/CI tools", "MCP", 715, 145, 195, 105, "amber"),
                    DiagramNode("wif_ci", "Workload Identity + WIF", "Short-lived OIDC tokens;\nzero static credentials in env", "Zero Keys", 490, 285, 205, 100, "emerald"),
                    DiagramNode("ar_scan", "Artifact Registry + Tests", "Deterministic lint/test gate &\nSLSA provenance check", "Gate", 715, 285, 195, 100, "blue"),
                ],
                edges=[
                    DiagramEdge("skills", "planner", "Disclose"),
                    DiagramEdge("planner", "subag", "Delegate"),
                    DiagramEdge("subag", "gvisor", "Run Code"),
                    DiagramEdge("planner", "mcp_srv", "JSON-RPC"),
                    DiagramEdge("wif_ci", "gvisor", "Attenuate"),
                    DiagramEdge("gvisor", "ar_scan", "Verify"),
                ],
            ),
        },
        {
            "slug": "adk-agent-hierarchy",
            "section": "Developing Custom Agents with ADK",
            "caption": "ADK multi-agent composition combining LlmAgent dynamic delegation with deterministic SequentialAgent, ParallelAgent, and LoopAgent workflow controllers",
            "diagram": ArchitectureDiagram(
                title="ADK Multi-Agent Composition & Workflow Topologies",
                subtitle="Combine deterministic Workflow Agents (Sequential, Parallel, Loop) with dynamic LlmAgent sub-agent transfers",
                zones=[
                    DiagramZone("rootz", "Root Coordinator & Deterministic Workflow Controllers", 30, 100, 900, 405, "blue"),
                ],
                nodes=[
                    DiagramNode("root", "Root LlmAgent Router", "Dynamic transfer_to_agent\nvia sub_agents descriptions", "Coordinator", 55, 235, 195, 105, "purple"),
                    DiagramNode("seq", "SequentialAgent", "Deterministic stage 1 -> 2 -> 3\nshared session.state keys", "Pipeline", 285, 135, 205, 95, "blue"),
                    DiagramNode("par", "ParallelAgent", "Concurrent specialist fan-out;\nisolated output_key slots", "Fan-Out", 285, 250, 205, 95, "teal"),
                    DiagramNode("loop", "LoopAgent", "Iterative critic/refiner until\nescalate=True or max_iterations", "Refinement", 285, 365, 205, 95, "amber"),
                    DiagramNode("ret", "Retriever Specialist", "output_key='evidence'\nRAG Engine + MCP tools", "LlmAgent", 530, 135, 180, 95, "emerald"),
                    DiagramNode("syn", "Synthesizer Specialist", "Reads {evidence} template\nfrom session.state", "LlmAgent", 730, 135, 175, 95, "emerald"),
                    DiagramNode("sec_ag", "Risk & Policy Auditor", "Concurrent compliance &\ncost evaluation branch", "LlmAgent", 530, 250, 375, 95, "slate"),
                    DiagramNode("critic", "Rubric Critic Agent", "Emits EventActions(escalate=True)\nwhen quality >= threshold", "Exit Gate", 530, 365, 375, 95, "rose"),
                ],
                edges=[
                    DiagramEdge("root", "seq", "Route"),
                    DiagramEdge("root", "par", "Route"),
                    DiagramEdge("root", "loop", "Route"),
                    DiagramEdge("seq", "ret", "Step 1"),
                    DiagramEdge("ret", "syn", "Step 2"),
                    DiagramEdge("par", "sec_ag", "Concurrent"),
                    DiagramEdge("loop", "critic", "Iterate"),
                ],
            ),
        },
        {
            "slug": "adk-callbacks-state-memory",
            "section": "ADK Callbacks, State & Memory Lifecycle",
            "caption": "ADK turn execution lifecycle showing before/after Agent, Model, and Tool callback interception hooks plus SessionService, MemoryService, and ArtifactService persistence",
            "diagram": ArchitectureDiagram(
                title="ADK Execution Lifecycle — Callbacks, State & Memory Tiers",
                subtitle="Short-circuit or sanitize execution deterministically in Python hooks; separate session state from long-term memory",
                zones=[
                    DiagramZone("hooks", "Deterministic Interception Hooks (Return Override to Short-Circuit)", 25, 100, 565, 405, "amber"),
                    DiagramZone("store", "Persistence & Context Services", 615, 100, 315, 405, "emerald"),
                ],
                nodes=[
                    DiagramNode("ba", "before_agent_callback", "Auth check, quota gate, or\ncached turn short-circuit", "Hook 1", 45, 145, 245, 90, "amber"),
                    DiagramNode("bm", "before_model_callback", "System prompt injection, PII\nscrub, prompt cache guardrail", "Hook 2", 320, 145, 245, 90, "amber"),
                    DiagramNode("llm", "Gemini Model + after_model", "Inspect LlmResponse; rewrite\nor block unsafe candidates", "Hook 3", 320, 265, 245, 95, "purple"),
                    DiagramNode("bt", "before_tool_callback", "Validate args, enforce HITL\nrequire_confirmation / policy", "Hook 4", 45, 265, 245, 95, "rose"),
                    DiagramNode("at", "Tool Exec + after_tool / agent", "Normalize tool output, emit\ntelemetry & state deltas", "Hook 5-6", 180, 385, 255, 90, "blue"),
                    DiagramNode("sess", "SessionService (State)", "Prefixes: none (turn/session),\nuser:*, app:*, temp:*", "Short-Term", 635, 145, 275, 100, "blue"),
                    DiagramNode("mem", "MemoryService (MemoryBank)", "Cross-session semantic recall\nvia Vertex AI Memory Bank", "Long-Term", 635, 265, 275, 100, "emerald"),
                    DiagramNode("art", "ArtifactService (GCS)", "Versioned binary/PDF/CSV blobs\nkept out of LLM token prompt", "Blobs", 635, 385, 275, 95, "slate"),
                ],
                edges=[
                    DiagramEdge("ba", "bm", "Continue"),
                    DiagramEdge("bm", "llm", "LlmRequest"),
                    DiagramEdge("llm", "bt", "ToolCall"),
                    DiagramEdge("bt", "at", "Approved"),
                    DiagramEdge("at", "sess", "state_delta"),
                    DiagramEdge("sess", "mem", "Ingest"),
                    DiagramEdge("at", "art", "save_artifact"),
                ],
            ),
        },
        {
            "slug": "mcp-streamable-http-oauth",
            "section": "Model Context Protocol (MCP) Integration",
            "caption": "Production MCP topology connecting ADK McpToolset over Streamable HTTP with OAuth 2.1 token exchange, Agent Gateway inspection, and stateless Cloud Run servers",
            "diagram": ArchitectureDiagram(
                title="Enterprise Model Context Protocol (MCP) Architecture",
                subtitle="Use stdio strictly for local co-located subprocesses; deploy remote tools over Streamable HTTP + OAuth 2.1",
                zones=[
                    DiagramZone("hostz", "Agent Runtime Host (MCP Client)", 25, 105, 380, 395, "blue"),
                    DiagramZone("remz", "Remote Tool Perimeter (Streamable HTTP)", 430, 105, 500, 395, "teal"),
                ],
                nodes=[
                    DiagramNode("adk_mcp", "ADK Agent + McpToolset", "tool_filter allowlist,\nconnection lifecycle pooling", "MCP Client", 45, 155, 335, 105, "blue"),
                    DiagramNode("stdio", "Local Subprocess (stdio)", "Hermetic co-located CLI tool;\nnever exposed over network", "Local Only", 45, 315, 335, 105, "slate"),
                    DiagramNode("agw", "Agent Gateway + Registry", "Blocks unvetted shadow MCP;\ninspects JSON-RPC tool calls", "Governance", 455, 155, 215, 105, "amber"),
                    DiagramNode("oauth", "OAuth 2.1 + Agent Identity", "Audience-scoped bearer token\n& user consent delegation", "AuthZ", 455, 315, 215, 105, "rose"),
                    DiagramNode("crun_mcp", "Cloud Run MCP Server", "Stateless /mcp POST + SSE;\nexposes Tools & Resources", "MCP Server", 700, 155, 205, 105, "teal"),
                    DiagramNode("backend", "Cloud SQL / Enterprise API", "Least-privilege IAM / PAB\ndownstream data access", "Backend", 700, 315, 205, 105, "emerald"),
                ],
                edges=[
                    DiagramEdge("adk_mcp", "stdio", "stdin/stdout"),
                    DiagramEdge("adk_mcp", "agw", "HTTPS /mcp"),
                    DiagramEdge("oauth", "agw", "Verify JWT"),
                    DiagramEdge("agw", "crun_mcp", "JSON-RPC 2.0"),
                    DiagramEdge("crun_mcp", "backend", "Scoped Call"),
                ],
            ),
        },
        {
            "slug": "a2a-protocol-interoperability",
            "section": "Agent2Agent (A2A) Cross-Agent Interoperability",
            "caption": "Agent2Agent (A2A) protocol peer collaboration across heterogeneous agent runtimes via Agent Cards, stateful Tasks, streaming SSE/gRPC updates, and opaque encapsulates",
            "diagram": ArchitectureDiagram(
                title="Agent2Agent (A2A) Protocol — Cross-Domain Agent Collaboration",
                subtitle="MCP connects an agent to dumb tools/resources; A2A delegates stateful goals to autonomous peer agents",
                zones=[
                    DiagramZone("clienta", "Client Agent Domain (ADK on Agent Engine)", 25, 105, 390, 395, "blue"),
                    DiagramZone("remotea", "Remote Peer Agent Domain (GKE / Cross-Org)", 445, 105, 485, 395, "purple"),
                ],
                nodes=[
                    DiagramNode("disc", "1. Agent Card Discovery", "GET /.well-known/agent.json\nskills, authSchemes, capabilities", "Discovery", 45, 155, 345, 100, "teal"),
                    DiagramNode("deleg", "2. Client Orchestrator", "Delegates high-level Task;\nnever sees peer internal tools", "A2A Client", 45, 305, 345, 110, "blue"),
                    DiagramNode("ep", "A2A Server Endpoint", "JSON-RPC, gRPC, or HTTP+JSON\n+ SSE streaming / webhooks", "Transport", 470, 155, 210, 100, "purple"),
                    DiagramNode("task", "Task State Machine", "submitted -> working ->\ninput-required -> completed", "Lifecycle", 700, 155, 205, 100, "amber"),
                    DiagramNode("parts", "Messages, Parts & Artifacts", "TextPart, FilePart, DataPart\nstructured deliverable blobs", "Payloads", 470, 305, 210, 110, "emerald"),
                    DiagramNode("opaque", "Opaque Internal Execution", "Private memory, proprietary\nRAG & internal MCP tools", "Encapsulated", 700, 305, 205, 110, "slate"),
                ],
                edges=[
                    DiagramEdge("disc", "ep", "Fetch Card"),
                    DiagramEdge("deleg", "ep", "SendMessage"),
                    DiagramEdge("ep", "task", "Transition"),
                    DiagramEdge("task", "opaque", "Execute"),
                    DiagramEdge("opaque", "parts", "Emit Artifact"),
                    DiagramEdge("parts", "deleg", "SSE / Push"),
                ],
            ),
        },
        {
            "slug": "enterprise-rag-grounding",
            "section": "Enterprise RAG, Vector Search & Grounding",
            "caption": "Production RAG decision architecture contrasting turnkey Agent Search ACL grounding against custom Vertex AI RAG Engine, Vector Search hybrid retrieval, and Ranking APIs",
            "diagram": ArchitectureDiagram(
                title="Enterprise RAG & Multimodal Grounding Architecture",
                subtitle="Choose turnkey Agent Search for out-of-the-box connectors/ACLs vs. RAG Engine & Vector Search for custom pipelines",
                zones=[
                    DiagramZone("ing", "Ingestion & Chunking", 25, 105, 270, 395, "slate"),
                    DiagramZone("ret", "Hybrid Retrieval & Reranking", 315, 105, 330, 395, "blue"),
                    DiagramZone("genz", "Grounded Generation", 665, 105, 265, 395, "emerald"),
                ],
                nodes=[
                    DiagramNode("docs", "Enterprise Corpus + ACLs", "SharePoint, Drive, GCS PDFs,\nBigQuery & Jira tickets", "Sources", 45, 155, 230, 100, "slate"),
                    DiagramNode("layout", "Document AI Layout Parser", "Table/heading-aware semantic\nchunking + multimodal embeds", "Chunking", 45, 305, 230, 110, "purple"),
                    DiagramNode("turnkey", "Option A: Agent Search", "Managed connectors, identity\nACL enforcement & citations", "Turnkey", 335, 145, 290, 100, "teal"),
                    DiagramNode("custom_rag", "Option B: RAG Engine + Vector", "Dense + sparse BM25 hybrid\nScaNN index (<10ms ANN)", "Custom", 335, 270, 290, 100, "blue"),
                    DiagramNode("rerank", "Vertex AI Ranking API", "Cross-encoder precision Pass 2\ntop-K compression", "Reranker", 335, 390, 290, 90, "amber"),
                    DiagramNode("gem_rag", "Gemini Grounded Synthesis", "Inline citations, grounding\nscore & hallucination check", "Answer", 685, 215, 225, 135, "emerald"),
                ],
                edges=[
                    DiagramEdge("docs", "turnkey", "ACL Sync"),
                    DiagramEdge("docs", "layout", "Parse"),
                    DiagramEdge("layout", "custom_rag", "Embed"),
                    DiagramEdge("custom_rag", "rerank", "Top-50"),
                    DiagramEdge("turnkey", "gem_rag", "Grounded"),
                    DiagramEdge("rerank", "gem_rag", "Top-5"),
                ],
            ),
        },
        {
            "slug": "trajectory-evaluation-pipeline",
            "section": "Evaluating Agentic Workflows",
            "caption": "Vertex AI Gen AI Evaluation Service pipeline measuring both tool-call trajectory accuracy and final response rubrics via golden datasets and autoraters",
            "diagram": ArchitectureDiagram(
                title="Vertex AI Gen AI Evaluation — Trajectory & Response Pipeline",
                subtitle="Evaluate HOW the agent reasoned (tool trajectory metrics) alongside WHAT it answered (rubric autoraters)",
                zones=[
                    DiagramZone("ds", "1. Golden Eval Dataset", 25, 105, 250, 395, "slate"),
                    DiagramZone("metrics", "2. Dual-Axis Evaluation Engine", 295, 105, 375, 395, "purple"),
                    DiagramZone("gate", "3. CI/CD & Drift Gate", 690, 105, 240, 395, "emerald"),
                ],
                nodes=[
                    DiagramNode("gold", "Curated Golden Prompts", "Edge cases, adversarial traps,\nexpected reference_trajectory", "Benchmark", 45, 165, 210, 110, "slate"),
                    DiagramNode("sim", "User Simulator / Replay", "Multi-turn synthetic persona\nconversations against ADK", "Multi-Turn", 45, 315, 210, 105, "blue"),
                    DiagramNode("traj", "Trajectory Evaluators", "exact_match, in_order_match,\nany_order, precision & recall", "Tool Path", 315, 150, 335, 105, "amber"),
                    DiagramNode("auto", "Adaptive Rubric Autoraters", "Groundedness, safety, latency\n& pairwise baseline wins", "LLM Judge", 315, 280, 335, 105, "purple"),
                    DiagramNode("cost_lat", "Systemic Cost & Latency", "Token fan-out, p95 turn time,\nloop step count ceilings", "Efficiency", 315, 400, 335, 85, "teal"),
                    DiagramNode("ci_gate", "Cloud Build Release Gate", "Blocks deploy if trajectory\nrecall or groundedness drops", "CI Block", 710, 165, 200, 110, "rose"),
                    DiagramNode("prod_samp", "Production Trace Sampling", "Continuous online eval on\nlive sampled Cloud Traces", "Live Drift", 710, 315, 200, 110, "emerald"),
                ],
                edges=[
                    DiagramEdge("gold", "traj", "Compare"),
                    DiagramEdge("sim", "traj", "Actual Trace"),
                    DiagramEdge("sim", "auto", "Final Reply"),
                    DiagramEdge("traj", "ci_gate", "Score"),
                    DiagramEdge("auto", "ci_gate", "Score"),
                    DiagramEdge("cost_lat", "ci_gate", "Budget"),
                    DiagramEdge("prod_samp", "gold", "Harvest Failures", dashed=True),
                ],
            ),
        },
        {
            "slug": "agent-observability-trace",
            "section": "Observability & Production Troubleshooting",
            "caption": "OpenTelemetry distributed tracing hierarchy in Cloud Trace and Cloud Logging for diagnosing infinite reasoning loops, tool latency spikes, and context drift",
            "diagram": ArchitectureDiagram(
                title="Agent Observability — OpenTelemetry Spans & Failure Triage",
                subtitle="Correlate root invocation_id across nested LLM turns, sub-agent delegations, and remote MCP/A2A spans",
                zones=[
                    DiagramZone("spans", "OpenTelemetry Span Waterfall (Cloud Trace)", 25, 105, 535, 395, "blue"),
                    DiagramZone("triage", "Production Failure Triage Loop", 585, 105, 345, 395, "rose"),
                ],
                nodes=[
                    DiagramNode("root_sp", "Root Span: agent.run", "invocation_id, session_id,\nactor_id, total_tokens", "Parent", 45, 145, 490, 75, "blue"),
                    DiagramNode("llm_sp", "Child Span: gen_ai.chat", "model_version, prompt_tokens,\nfinish_reason, TTFT latency", "LLM Call", 75, 240, 220, 95, "purple"),
                    DiagramNode("tool_sp", "Child Span: tool / mcp.call", "tool_name, status_code,\nretry_count, downstream RTT", "Tool/MCP", 315, 240, 220, 95, "teal"),
                    DiagramNode("logs", "Structured Cloud Logging", "trace_id correlation; PII-\nredacted prompt/tool payloads", "Audit Logs", 75, 365, 460, 100, "slate"),
                    DiagramNode("loops", "Reasoning Loop Detector", "Repeated identical tool args\n-> max_iterations + fallback", "Loop Fix", 605, 145, 305, 100, "rose"),
                    DiagramNode("lat", "Tail-Latency & Bottlenecks", "ParallelAgent fan-out, prompt\ncaching & smaller router LLM", "Latency Fix", 605, 265, 305, 100, "amber"),
                    DiagramNode("drift", "Hallucination & Retrieval Fix", "Inspect RAG chunk scores;\ntighten grounding threshold", "Drift Fix", 605, 385, 305, 95, "emerald"),
                ],
                edges=[
                    DiagramEdge("root_sp", "llm_sp", "Turn 1..N"),
                    DiagramEdge("root_sp", "tool_sp", "Invoke"),
                    DiagramEdge("tool_sp", "logs", "trace_id"),
                    DiagramEdge("llm_sp", "loops", "Cycle Alert"),
                    DiagramEdge("tool_sp", "lat", "p99 Alert"),
                    DiagramEdge("logs", "drift", "Eval Sample"),
                ],
            ),
        },
        {
            "slug": "agent-runtime-deployment",
            "section": "Deploying Agentic Workloads",
            "caption": "Deployment architecture comparing managed Vertex AI Agent Engine against Cloud Run and GKE with externalized session, memory, and vector state",
            "diagram": ArchitectureDiagram(
                title="Agent Deployment Targets & Externalized State Backends",
                subtitle="Match operational control against managed session/memory plumbing across Agent Engine, Cloud Run, and GKE",
                zones=[
                    DiagramZone("compute", "Stateless / Autoscaled Agent Compute Tiers", 25, 105, 555, 395, "blue"),
                    DiagramZone("state", "Durable State & Memory Backends", 605, 105, 325, 395, "emerald"),
                ],
                nodes=[
                    DiagramNode("ae", "Vertex AI Agent Engine", "Turnkey ADK hosting, built-in\nSessions, Memory Bank & Eval", "Managed Default", 45, 150, 515, 100, "teal"),
                    DiagramNode("crun_ag", "Cloud Run (Services / Jobs)", "Custom containers, MCP/A2A\nendpoints, scale-to-zero, L4 GPU", "Serverless Container", 45, 270, 250, 105, "blue"),
                    DiagramNode("gke_ag", "GKE Autopilot / Standard", "Custom GPU/TPU inference,\ngVisor sandboxes, L7 mesh", "K8s Control", 310, 270, 250, 105, "purple"),
                    DiagramNode("rev", "Traffic Splitting & Rollback", "Canary revisions validated by\nonline trajectory metrics", "Progressive", 45, 395, 515, 85, "amber"),
                    DiagramNode("fstore", "Firestore / Cloud SQL / AlloyDB", "Durable transactional ADK\nSessionService event logs", "Session State", 625, 150, 285, 100, "emerald"),
                    DiagramNode("redis", "Memorystore (Redis / Valkey)", "Sub-ms hot working context,\nrate limits & idempotency", "Hot Cache", 625, 270, 285, 100, "rose"),
                    DiagramNode("membank", "Vertex AI Memory Bank + GCS", "Cross-session user facts &\nArtifactService large blobs", "Memory & Blobs", 625, 390, 285, 90, "slate"),
                ],
                edges=[
                    DiagramEdge("ae", "membank", "Native"),
                    DiagramEdge("crun_ag", "fstore", "Persist"),
                    DiagramEdge("gke_ag", "fstore", "Persist"),
                    DiagramEdge("crun_ag", "redis", "Cache"),
                    DiagramEdge("rev", "crun_ag", "10%->100%"),
                ],
            ),
        },
        {
            "slug": "agent-gateway-model-armor",
            "section": "Securing Agentic Ingress, Egress & Prompts",
            "caption": "Inline defense-in-depth screening user prompts, retrieved RAG/MCP payloads, and model outputs through Agent Gateway, Model Armor, and Sensitive Data Protection",
            "diagram": ArchitectureDiagram(
                title="Agent Gateway + Model Armor + Sensitive Data Protection",
                subtitle="Screen BOTH direct user prompts AND untrusted tool/RAG responses to defeat indirect prompt injection",
                zones=[
                    DiagramZone("fw", "Inline AI Security Perimeter (Ingress + Tool Return + Egress)", 220, 100, 710, 405, "rose"),
                ],
                nodes=[
                    DiagramNode("u_in", "User Prompt & Uploads", "Text, PDFs, URLs &\nmultimodal attachments", "Untrusted In", 25, 180, 170, 105, "slate"),
                    DiagramNode("ext_doc", "External Web / Ticket / PDF", "Hidden indirect prompt-\ninjection payload in data", "Poisoned Data", 25, 340, 170, 105, "rose"),
                    DiagramNode("agw2", "Agent Gateway", "Agent- & tool-aware L7 proxy\nfor HTTP, MCP & A2A traffic", "L7 Proxy", 245, 180, 210, 105, "amber"),
                    DiagramNode("marmor", "Model Armor Templates", "Jailbreak, indirect injection,\nmalicious URL & CSAM/RAI scan", "AI Firewall", 480, 180, 215, 105, "rose"),
                    DiagramNode("sdp2", "Sensitive Data Protection", "Redact/tokenize PII, secrets\n& PCI before LLM & on egress", "DLP Redact", 480, 335, 215, 110, "purple"),
                    DiagramNode("agent_box", "Protected ADK Agent", "Receives only sanitized\nprompts & clean tool results", "Agent", 720, 255, 185, 115, "emerald"),
                ],
                edges=[
                    DiagramEdge("u_in", "agw2", "Ingress"),
                    DiagramEdge("agw2", "marmor", "Inspect"),
                    DiagramEdge("marmor", "sdp2", "Sanitize"),
                    DiagramEdge("sdp2", "agent_box", "Clean Turn"),
                    DiagramEdge("ext_doc", "marmor", "Scan Tool Output"),
                    DiagramEdge("agent_box", "marmor", "Screen Egress"),
                ],
            ),
        },
        {
            "slug": "agent-identity-pab-registry",
            "section": "Agent Identity, Principal Access Boundaries & Registry",
            "caption": "Zero-trust identity and catalog governance preventing confused-deputy privilege escalation and shadow MCP bindings via Agent Identity, PAB, OAuth 2.0, and Agent Registry",
            "diagram": ArchitectureDiagram(
                title="Agent Identity, Principal Access Boundary (PAB) & Agent Registry",
                subtitle="Eliminate shared over-privileged service accounts, confused-deputy bugs, and unvetted shadow MCP servers",
                zones=[
                    DiagramZone("id_zone", "1. Cryptographic Identity & Access Ceiling", 25, 105, 450, 395, "blue"),
                    DiagramZone("reg_zone", "2. Governed Discovery & Backend Enforcement", 500, 105, 430, 395, "teal"),
                ],
                nodes=[
                    DiagramNode("aid", "Agent Identity", "Unique cryptographic principal\nper agent (zero JSON keys)", "Principal", 45, 155, 200, 105, "blue"),
                    DiagramNode("pab", "Principal Access Boundary", "Hard ceiling on resources an\nagent identity can ever touch", "PAB Ceiling", 260, 155, 195, 105, "rose"),
                    DiagramNode("obo", "OAuth 2.0 User Delegation", "Scoped on-behalf-of token;\nnever exceeds user OR agent", "Confused-Deputy Fix", 45, 315, 410, 105, "purple"),
                    DiagramNode("areg", "Agent Registry", "Central catalog of vetted\nagents, tools & MCP servers", "Vetted Catalog", 525, 155, 190, 105, "teal"),
                    DiagramNode("shadow", "Unregistered Shadow MCP", "Blocked at discovery & by\nAgent Gateway egress policy", "Denied!", 730, 155, 180, 105, "rose"),
                    DiagramNode("api_enf", "Enterprise API + VPC-SC", "Verifies Agent Identity + PAB\n+ user OAuth scope + perimeter", "Zero Trust", 525, 315, 385, 105, "emerald"),
                ],
                edges=[
                    DiagramEdge("aid", "pab", "Bound By"),
                    DiagramEdge("aid", "areg", "Discover"),
                    DiagramEdge("areg", "shadow", "Reject", dashed=True, color="#be123c"),
                    DiagramEdge("obo", "api_enf", "Dual AuthZ"),
                    DiagramEdge("pab", "api_enf", "Enforce Ceiling"),
                ],
            ),
        },
        {
            "slug": "hitl-governance-control-loop",
            "section": "Human-in-the-Loop & Enterprise Agent Governance",
            "caption": "Risk-tiered action governance pairing autonomous read-only execution with ADK tool confirmations, human approval queues, immutable audit logs, and kill-switch circuit breakers",
            "diagram": ArchitectureDiagram(
                title="Risk-Tiered Human-in-the-Loop (HITL) & Governance Control Loop",
                subtitle="Gate destructive, financial, or external-comms mutations behind deterministic tool confirmations",
                zones=[
                    DiagramZone("agent_loop", "Autonomous Reasoning & Risk Classifier", 25, 105, 435, 395, "blue"),
                    DiagramZone("gov_loop", "Deterministic Approval, Audit & Kill-Switch", 485, 105, 445, 395, "amber"),
                ],
                nodes=[
                    DiagramNode("prop", "Agent Proposes Tool Call", "e.g. issue_refund($5,000) or\nterraform_destroy(prod)", "Proposal", 45, 155, 190, 105, "blue"),
                    DiagramNode("tier", "Deterministic Risk Policy", "Low risk: auto-approve reads\nHigh risk: require_confirmation", "Policy Hook", 250, 155, 190, 105, "purple"),
                    DiagramNode("pause", "Suspended Session State", "ADK checkpoints invocation;\nawaits signed human decision", "Paused", 145, 320, 210, 105, "slate"),
                    DiagramNode("approver", "Authorized Human Reviewer", "Inspects diff/arguments;\nApproves, Edits, or Rejects", "HITL Gate", 510, 155, 200, 105, "amber"),
                    DiagramNode("kill", "Circuit Breaker / Kill Switch", "Agent Gateway instant revoke\non anomalous spend or drift", "Emergency Stop", 725, 155, 185, 105, "rose"),
                    DiagramNode("exec_mut", "Idempotent Mutation + Audit", "Cloud Audit Logs records\nagent_id + human_approver_id", "Settled", 510, 320, 400, 105, "emerald"),
                ],
                edges=[
                    DiagramEdge("prop", "tier", "Classify"),
                    DiagramEdge("tier", "pause", "High Risk"),
                    DiagramEdge("pause", "approver", "Notify"),
                    DiagramEdge("approver", "exec_mut", "Signed OK"),
                    DiagramEdge("kill", "exec_mut", "Halt", dashed=True, color="#be123c"),
                ],
            ),
        },
    ]


def main() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, Any] = {}
    for entry in agentic_diagram_specs():
        slug = entry["slug"]
        diagram: ArchitectureDiagram = entry["diagram"]
        svg = render_architecture_svg(diagram)
        labels = diagram.collect_labels()
        out_path = IMAGES_DIR / f"{slug}.webp"

        meta_depth2, md_depth2 = render_svg_to_exif_webp(
            svg_source=svg,
            out_path=out_path,
            skill=SKILL_NAME,
            rel_href=f"../../images/{slug}.webp",
            section=entry["section"],
            caption=entry["caption"],
            labels=labels,
        )
        meta_depth1 = {**meta_depth2, "file": f"images/{slug}.webp"}
        alt_part = md_depth2.split("\n", 1)[0].replace(f"../../images/{slug}.webp", f"images/{slug}.webp")
        md_depth1 = f"{alt_part}\n<!-- image-meta: {json.dumps(meta_depth1, separators=(',', ':'), ensure_ascii=False)} -->"

        manifest[slug] = {
            "slug": slug,
            "path": f"images/{slug}.webp",
            "section": entry["section"],
            "caption": entry["caption"],
            "labels": labels,
            "width": meta_depth2["width"],
            "height": meta_depth2["height"],
            "mdDepth2": md_depth2,
            "mdDepth1": md_depth1,
            "deckUri": f"skill://{SKILL_NAME}/images/{slug}.webp",
        }

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(manifest)} EXIF-tagged WebP figures in {IMAGES_DIR}")


if __name__ == "__main__":
    main()
