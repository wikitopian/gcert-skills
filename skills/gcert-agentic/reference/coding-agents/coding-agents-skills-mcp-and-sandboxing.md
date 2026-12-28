# Coding Agents, Progressive Skills, Scoped MCP & Sandboxed Execution

![Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution — Labels: Coding Agent Control Plane (CLI / SDK / IDE), Hermetic Execution & Scoped Tool Perimeter, Planner / Executor Loop, Agent Skills & Rules, Parallel Subagent Fan-Out, GKE Sandbox (gVisor) / Job, Scoped MCP Servers, Workload Identity + WIF, Artifact Registry + Tests, Orchestrator, Context, Workers, Sandbox, MCP, Zero Keys, Gate, Disclose, Delegate](../../images/coding-agent-sandbox-mcp.webp "Using Coding Agents for Application Development: Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution")
<!-- image-meta: {"file":"../../images/coding-agent-sandbox-mcp.webp","skill":"gcert-agentic","section":"Using Coding Agents for Application Development","width":1920,"height":1120,"caption":"Secure developer coding-agent architecture combining progressive-disclosure skills, scoped MCP servers, and ephemeral GKE Sandbox or Cloud Run execution","labels":["Coding Agent Control Plane (CLI / SDK / IDE)","Hermetic Execution & Scoped Tool Perimeter","Planner / Executor Loop","Agent Skills & Rules","Parallel Subagent Fan-Out","GKE Sandbox (gVisor) / Job","Scoped MCP Servers","Workload Identity + WIF","Artifact Registry + Tests","Orchestrator","Context","Workers","Sandbox","MCP","Zero Keys","Gate","Disclose","Delegate","Run Code","JSON-RPC","Attenuate","Verify"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

## 1. Enterprise Coding Agent Architecture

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

---

## Attribution & Provenance

- **Origin**: First-party clean-room authorship (`clean-room`)
- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)
- **Notes**: First-party clean-room architectural synthesis and study guide authored for gcert-skills.
