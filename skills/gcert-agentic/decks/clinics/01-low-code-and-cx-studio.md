## Section 1 Clinic Primer: Low-Code Agent Studios, Hybrid Flows & ACL Grounding

> [!IMPORTANT]
> Keep this split-screen reference visible across Cards 2–8. Section 1 scenarios test two critical architectural boundaries: (1) matching the **builder persona and channel surface** across **Gemini Enterprise / Workflow Builder**, **CX Agent Studio**, and **ADK**, and (2) isolating **hard regulatory or financial rules** inside deterministic **Pages & Transition Routes** while delegating open-ended grounded reasoning to **Generative Playbooks** and **Agent Search**.

![CX Agent Studio hybrid state machine combining deterministic Pages and Transition Routes with generative Playbooks and Agent Search data stores](skill://gcert-agentic/images/cx-agent-studio-hybrid-flow.webp)

### Rapid Tie-Breaker Matrix

| Binding Constraint in Scenario Stem | Winning Architecture | Classic Exam Trap to Reject |
| :--- | :--- | :--- |
| Non-developer HR/IT/Ops analysts automating Workspace, Jira, or ServiceNow tasks with user permissions | **Gemini Enterprise + Workflow Builder** + **Agent Search** connectors | Custom Python **ADK** microservices maintained by platform engineers for standard SaaS workflows |
| Omnichannel PSTN voice + web chat with mandatory OTP verification and hard `$250` refund cap + manual Q&A | **CX Agent Studio Hybrid**: deterministic **Pages / Transition Routes** + **Generative Playbooks** + **Agent Search** | **Pure Generative Playbook** enforcing compliance caps only in natural-language prompt text |
| Playbook invokes OpenAPI tools in suboptimal order on multi-step troubleshooting conversations | Structured **Playbook Examples** (few-shot trajectories showing tool inputs, outputs & state transitions) | Weekly **supervised fine-tuning** of Gemini foundation model weights |
| Enterprise RAG across SharePoint, Drive, and Confluence where Group A must never infer facts from Group B docs | **Agent Search** identity-aware data stores enforcing **retrieval-time source ACLs** | Shared unrestricted vector index with **post-generation regex/keyword redaction** |
| Custom Python AST checks in `before_tool_callback`, cross-org A2A peer tasks, or custom two-stage vector reranking | **Cut over to Agent Development Kit (ADK)** on Agent Engine / Cloud Run | Forcing complex programmatic orchestration into brittle low-code webhook workarounds |

Review the full domain index in [Section 1: Building Agents Using Low-Code Tools](../../sections/01-low-code-agents/index.md).

---

## Card 2: Enforcing Regulated Financial Thresholds in Omnichannel Contact Centers

A retail bank is launching an omnichannel customer support agent across telephony voice (SIP/PSTN) and mobile web chat with minimal custom application code. Audit compliance mandates two zero-exception rules: callers must complete two-factor OTP verification before any account details are retrieved, and disputed fee refunds above `$250` must never be executed autonomously—they must transfer immediately with full transcript context to a licensed human dispute specialist. Once verified, customers also ask open-ended troubleshooting questions across 8,000 mobile-banking PDF guides. Which architecture satisfies both compliance determinism and conversational flexibility?

- [x] Build a CX Agent Studio hybrid agent using deterministic Flows, Pages, Form Parameters, and boolean Transition Routes to enforce OTP verification and route `$session.params.refund_amount > 250` to Live Agent Handoff, transitioning to a Generative Playbook grounded on an Agent Search data store for eligible troubleshooting and sub-`$250` fee reversals.
  > Correct. CX Agent Studio Pages and boolean Transition Routes evaluate `$session.params` deterministically outside LLM discretion—guaranteeing unverified callers and `>$250` refunds cannot reach the refund tool—while Generative Playbooks + Agent Search handle open-ended grounded Q&A natively across voice and chat.
- [ ] Configure a single pure Generative Playbook in CX Agent Studio with OpenAPI tools for OTP lookup and unlimited fee refunds, adding an uppercase instruction block stating `NEVER CALL issue_refund ABOVE $250 OR BEFORE OTP VERIFICATION`.
  > Fails on deterministic compliance: prompt instructions are probabilistic and susceptible to adversarial persuasion or jailbreaks whenever the high-privilege refund tool remains bound directly to an unconstrained playbook loop.
- [ ] Deploy Gemini Enterprise Workflow Builder directly onto the public PSTN telephony trunk and use Google Workspace connectors to validate retail banking customer OTP codes.
  > Fails on audience and channel surface: Gemini Enterprise and Workflow Builder target internal workforce productivity over enterprise SaaS apps, not external customer PSTN voice IVR state machines with DTMF/barge-in telephony controls.
- [ ] Build a custom multi-agent state machine from scratch in C++ on GKE Standard nodes with self-managed Whisper ASR and custom PDF chunking scripts to avoid managed studio limits.
  > Fails on the minimal-custom-code and least-toil constraint: CX Agent Studio + Agent Search natively provide omnichannel STT/TTS telephony, deterministic state routing, and managed PDF grounding without bespoke infrastructure debt.

---

## Card 3: Workforce Self-Service Automation Without Software Engineering Toil

A global pharmaceutical company wants non-developer operations analysts in HR, Legal, and IT to compose internal assistants that summarize project status across Google Docs, Confluence pages, Jira epics, and ServiceNow tickets, and trigger multi-step onboarding approvals when a new hire row appears. Every response must strictly respect the querying employee's existing corporate identity and document-level access permissions, and the central AI platform team has zero headcount to write or maintain custom Python containers for departmental workflows. Which platform should you standardize on?

- [x] Roll out Gemini Enterprise with Workflow Builder and identity-aware Agent Search enterprise connectors mapped via Workforce Identity Federation.
  > Correct. Gemini Enterprise + Workflow Builder empowers non-developer business teams to compose no-code multi-step workflows across Workspace, Jira, Confluence, and ServiceNow while Agent Search enforces per-employee source-system ACLs automatically at retrieval time.
- [ ] Require HR, Legal, and IT analysts to author Python `SequentialAgent` pipelines in ADK and deploy individual Cloud Run services via Terraform for each departmental workflow.
  > Fails on builder persona and operational toil: non-developer business analysts cannot author/maintain Python ADK codebases and Terraform pipelines, and platform engineering explicitly lacks headcount for bespoke departmental microservices.
- [ ] Ingest all Google Docs, Confluence spaces, and Legal M&A folders into a single public-read Cloud Storage bucket indexed by an unauthenticated RAG endpoint, relying on system prompts to hide confidential executive documents.
  > Fails catastrophically on access control: collapsing source ACLs into a shared unauthenticated corpus allows any employee to extract confidential Legal/HR facts through prompt queries.
- [ ] Fine-tune a dedicated Gemini model checkpoint every night on exported Jira, ServiceNow, and Google Docs snapshots for each internal department.
  > Fails on data mutability, ACLs, and MLOps cost: model weights cannot enforce per-user document permissions, go stale between nightly runs, cannot trigger live ServiceNow workflow mutations, and waste massive training compute.

---

## Card 4: ACL-Safe Enterprise Grounding & Playbook Trajectory Tuning (Choose Two)

An industrial equipment manufacturer operates a CX Agent Studio assistant used by both internal field engineers and external regional dealers. Two defects appear during UAT:
1. External dealers asking troubleshooting questions occasionally receive answers synthesizing proprietary margin tables stored inside internal-only SharePoint folders.
2. On warranty replacement requests, the Generative Playbook frequently calls the `create_rma_shipment` OpenAPI tool *before* calling `check_serial_entitlement`, causing downstream HTTP `422` rejections.

Which **two** actions resolve these defects following Google-recommended low-code best practices? *(Choose two.)*

- [x] Enable identity-aware source ACL synchronization on the Agent Search SharePoint data store and pass the authenticated user's federated identity token at query time so unauthorized chunks are excluded prior to generation.
  > Correct. Enforcing document-level ACLs inside Agent Search during retrieval ensures external dealers only retrieve dealer-entitled documents, preventing proprietary margin data from ever entering the Gemini context window.
- [x] Add curated multi-turn Examples to the CX Agent Studio Generative Playbook demonstrating `check_serial_entitlement` executing first, inspecting its output, and invoking `create_rma_shipment` only when entitlement succeeds, alongside explicit parameter prerequisites in the OpenAPI tool descriptions.
  > Correct. Structured Playbook Examples (few-shot tool trajectories) paired with clear OpenAPI operation descriptions steer multi-tool ordering deterministically without training custom model weights.
- [ ] Keep a single unrestricted SharePoint index for all users and attach a post-generation webhook regex filter that deletes sentences containing dollar signs (`$`) or the word `"margin"`.
  > Fails on security completeness: post-generation string filters easily miss paraphrased percentages, relative rankings, or indirect disclosures synthesized from restricted chunks already loaded into the LLM prompt.
- [ ] Export 200 chat logs and run a weekly Vertex AI supervised fine-tuning job on Gemini to hardcode the RMA API call sequence into custom model weights.
  > Fails on managed studio maintainability and toil: fine-tuning foundation models to fix tool-call ordering is unnecessary, costly, and brittle when CX Agent Studio Playbook Examples and deterministic Flow/tool schemas solve trajectory steering directly.
- [ ] Disable Agent Search grounding and paste all 12,000 SharePoint troubleshooting manuals directly into the Playbook Instructions field.
  > Fails on context limits, latency, and security: 12,000 manuals cannot fit in Playbook Instructions and still offer zero per-user ACL isolation between internal engineers and external dealers.

---

## Card 5: Voice Telephony Resilience & Multimodal Claims Intake

An auto insurer uses CX Agent Studio across both its mobile web portal (where policyholders upload crash photos alongside chat messages) and its 24/7 emergency roadside PSTN voice line. Roadside callers frequently phone from noisy highways where speech recognition encounters background wind silence or unintelligible utterances, and the legacy roadside-dispatch REST webhook occasionally stalls with a `504 Gateway Timeout`. Leadership requires that neither silence storms nor dispatch API outages trap stressed drivers in dead-end bot loops. How should you architect the CX Agent Studio flow?

- [x] Configure deterministic Flow/Page Event Handlers for `sys.no-input-default`, `sys.no-match-default` (with progressive reprompt thresholds), and `webhook.error` that transition immediately to a Live Human Agent Handoff fulfillment passing collected `$session.params` slots and multimodal claim context.
  > Correct. CX Agent Studio Event Handlers deterministically count consecutive `no-input`/`no-match` voice turns and trap webhook transport timeouts, escalating cleanly to a live human dispatcher with preserved session parameters rather than looping endlessly.
- [ ] Instruct the Generative Playbook in plain English to listen carefully to highway wind noise and politely retry the dispatch OpenAPI webhook up to 20 times whenever an HTTP `504` occurs.
  > Fails on voice/transport architecture: infrastructure webhook timeouts and ASR silence timers occur below the LLM layer, and retrying a timed-out dispatch API 20 times synchronously freezes a live roadside voice call.
- [ ] Force roadside voice callers to hang up and submit base64-encoded crash photos via a REST curl command because CX Agent Studio cannot combine telephony voice flows with multimodal chat channels.
  > Fails on platform capability and UX: CX Agent Studio natively supports omnichannel deployments pairing STT/TTS/DTMF voice channels (with barge-in) and multimodal image/PDF ingestion on web/mobile channels within a unified agent design.
- [ ] Remove all deterministic Event Handlers and set speech recognition confidence thresholds to `0.01` so every burst of highway static is interpreted as a valid dispatch confirmation.
  > Fails on reliability and safety: accepting random noise tokens as confirmed addresses or dispatch approvals triggers false roadside dispatches to hallucinated locations.

---

## Card 6: Identifying Architectural Cutover Triggers From Low-Code to ADK (Choose Two)

Your enterprise architecture review board maintains a `"Low-Code First, Code When Required"` governance policy. Four business units submit new agent proposals. Which **two** proposals hit genuine architectural ceilings of Gemini Enterprise / CX Agent Studio and justify cutting over to custom programmatic development with the **Agent Development Kit (ADK)**? *(Choose two.)*

- [x] A quantitative cloud-finops agent that must parse proposed BigQuery SQL ASTs using a custom Python `sqlglot` validator inside `before_tool_callback` to reject full-table scans above `50 GB` dry-run bytes, fan out three concurrent sub-agents via `ParallelAgent`, and store versioned Parquet extracts via `GcsArtifactService`.
  > Correct. In-process Python AST inspection inside lifecycle callbacks (`before_tool_callback`), fine-grained `ParallelAgent` state orchestration, and programmatic `ArtifactService` versioning are core code-first ADK capabilities beyond declarative studio builders.
- [x] A cross-enterprise supply-chain orchestrator that discovers external freight carriers dynamically via `/.well-known/agent-card.json`, negotiates multi-hour asynchronous `Task` state transitions (`input-required` -> `completed`) over the A2A protocol, and queries a custom two-stage sparse+dense Vertex AI Vector Search + Ranking API pipeline.
  > Correct. Cross-organization A2A peer Task lifecycle orchestration and bespoke two-stage hybrid dense/sparse Vector Search + cross-encoder reranking pipelines require custom programmatic ADK control.
- [ ] An internal HR benefits assistant allowing employees to query 400 Google Drive PDF handbooks according to their existing Google Workspace group permissions and open a standard ServiceNow HR ticket.
  > Does not require ADK: Gemini Enterprise + Workflow Builder with Agent Search Workspace/ServiceNow connectors delivers ACL-enforced Q&A and ticket creation out of the box with zero custom code.
- [ ] A retail order-status voice and web-chat assistant that checks a caller's 6-digit order number and ZIP code before invoking a single REST OpenAPI endpoint to read shipment tracking status.
  > Does not require ADK: deterministic slot collection + OpenAPI fulfillment across voice and chat is the textbook sweet spot for CX Agent Studio.
- [ ] An internal sales-enablement search assistant over Confluence product battlecards with mandatory source citations and zero custom UI requirements.
  > Does not require ADK: Gemini Enterprise / Agent Search provides turnkey Confluence ingestion, ACL sync, and grounded citations without custom engineering.

---

## Card 7: CX Agent Studio Deterministic Session Parameter Namespace

In CX Agent Studio, deterministic **Transition Routes** on a Page evaluate boolean conditions over collected form/session parameters (for example, checking `<namespace>.otp_verified = true AND <namespace>.refund_amount <= 250`) before allowing control to enter a Generative Playbook or trigger a webhook. What exact built-in CX Agent Studio parameter reference prefix (`$<object>.<collection>`) addresses active session parameters inside Transition Route conditions?

<input value="$session.params|session.params" placeholder="e.g., $page.slots">

---

## Card 8: Principal-Architect Defense — Hybrid CX Agent Studio vs. Pure Prompting vs. Premature ADK

A healthcare payer's VP of Digital Experience asks your team to review two competing proposals for a new member-services voice + mobile-chat assistant (`40,000 calls/day`):
- **Team Alpha ("Pure Prompt Velocity")** wants a single unconstrained Generative Playbook given direct access to all claims-mutation webhooks, arguing that a detailed 3,000-word system prompt is enough to enforce HIPAA identity verification and a `$500` out-of-pocket reimbursement ceiling.
- **Team Beta ("Code Everything")** wants six months to build a bespoke Python ADK state machine, custom telephony WebRTC/SIP media servers, and a self-managed vector database on GKE for 15,000 PDF plan brochures.

Write a concise Principal-Architect architectural ruling recommending a **hybrid CX Agent Studio + Agent Search** design. Address:
1. Why Team Alpha's prompt-only enforcement fails HIPAA/financial audit invariants under adversarial or ambiguous inputs, and how deterministic **Pages, Form Parameters, Transition Routes, and Event Handlers** close that gap.
2. Why Team Beta's custom GKE telephony + custom RAG rebuild violates Google Cloud's least-toil principle when **CX Agent Studio + Agent Search** handles omnichannel voice/multimodal ingestion and ACL-enforced PDF citations natively.
3. What specific future requirement *would* legitimately justify delegating a backend specialist capability from CX Agent Studio to a custom **ADK** service.

<textarea placeholder="Contrast deterministic CX Agent Studio Pages/Transition Routes against prompt-only guardrails, justify managed STT/TTS + Agent Search over bespoke GKE telephony/RAG, and define the exact programmatic callback/A2A/custom-RAG cutover boundary for ADK..."></textarea>
