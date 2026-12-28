---
name: gcert-pca
description: Zero-RAG Google Cloud Professional Cloud Architect (PCA) Deep Skill covering all 6 GA exam sections, 4 enterprise case-study teardowns, CC-BY-4.0 reference architectures with EXIF-tagged WebP topologies, service decision matrices, distractor trap clinics, and calibrated benchmark assessment decks.
---

# Google Cloud Professional Cloud Architect Skill (`skill://gcert-pca/`)

> [!NOTE]
> Independent open-source Agent Skill for preparing for the **Google Cloud Professional Cloud Architect** certification. Not affiliated with, endorsed by, or sponsored by Google LLC. Google Cloud, Vertex AI, Gemini, BigQuery, Cloud Spanner, Kubernetes, and related marks are trademarks of Google LLC.

This Deep Skill provides a self-contained, zero-RAG architectural corpus, service-selection decision matrices, clean-room enterprise case-study teardowns, EXIF-indexed topology diagrams, and portable assessment decks covering the six domains of the **Google Cloud Professional Cloud Architect** exam.

---

## 1. Progressive Disclosure Navigation Spine

Never load the entire corpus into working memory at once. Traverse the four-tier spine deterministically:

| Tier | Path | Role & When to Read |
| :--- | :--- | :--- |
| **1. Playbook** | `SKILL.md` | Blueprint weights, query recipes, and scenario drill authoring rubric |
| **2. Catalog & Decision Graphs** | [`catalog.json`](catalog.json) · [`taxonomy.md`](taxonomy.md) | JSONPath-queryable manifest and Mermaid service-selection decision trees |
| **3. Domain & Case Indices** | `sections/<nn-slug>/index.md` · `case-studies/<slug>/index.md` | Objective breakdowns, constraint-keyword triggers, distractor traps, and case-study constraint tables |
| **4. Reference, Figures & Decks** | `reference/<domain>/<topic>.md` · `images/*.webp` · `decks/**/*.md` | Verified `CC-BY-4.0` reference chapters, EXIF-tagged WebP diagrams, and calibrated diagnostic/clinic/mock decks |

---

## 2. Exam Blueprint Sections & Domain Indices

| Section | Approx. Weight | Domain Index | Core Architectural Decisions |
| :--- | :--- | :--- | :--- |
| **Section 1** | `~25%` | [Designing and Planning a Cloud Solution Architecture](sections/01-designing-and-planning/index.md) | Well-Architected pillars, KPI/SLO/RPO/RTO translation, compute & database trade-offs, Migration Center, and Vertex AI / Gemini integration |
| **Section 2** | `~17.5%` | [Managing and Provisioning a Cloud Solution Infrastructure](sections/02-managing-and-provisioning/index.md) | VPC/Shared VPC, Private Service Connect (PSC), Dedicated/Partner Interconnect vs. HA VPN, Load Balancers, GKE Autopilot/Standard, Cloud Run, storage lifecycles |
| **Section 3** | `~17.5%` | [Designing for Security and Compliance](sections/03-security-and-compliance/index.md) | Resource hierarchy, IAM Allow/Deny/Conditions/PAM, Workload Identity Federation, Org Policies, VPC Service Controls, Cloud KMS (CMEK/HSM/EKM), Cloud Armor, SCC |
| **Section 4** | `~15%` | [Analyzing and Optimizing Technical and Business Processes](sections/04-analyzing-and-optimizing-processes/index.md) | FinOps (CUDs, Spot, Autoclass), DR topologies (cold/warm/hot), software release velocity, chaos/resilience testing, stakeholder risk/ROI alignment |
| **Section 5** | `~12.5%` | [Managing Implementation](sections/05-managing-implementation/index.md) | Infrastructure Manager / Terraform IaC, Cloud Build, Artifact Registry, Binary Authorization, Cloud Deploy progressive delivery, Apigee vs. API Gateway, `gcloud` |
| **Section 6** | `~12.5%` | [Ensuring Solution and Operations Excellence](sections/06-operations-excellence/index.md) | Cloud Monitoring/Logging/Trace/Profiler, SLI/SLO/error-budget alerting, log sinks & retention locks, incident response, reliability governance |

---

## 3. Clean-Room Enterprise Case-Study Clinics (`20–30%` of Exam Score)

Approximately 20–30% of PCA exam questions display a split-screen enterprise dossier on the left and multi-constraint architectural questions on the right. Practice rapid constraint parsing across all four clean-room enterprise archetypes:

| Case Study Dossier | Split-Screen Clinic Deck | Primary Architectural Tension |
| :--- | :--- | :--- |
| [Meridian EHR Health](case-studies/meridian-ehr-health/index.md) | [`meridian-ehr-clinic.md`](decks/clinics/meridian-ehr-clinic.md) | HIPAA colocation evacuation, 99.99% hybrid interconnect, Cloud Healthcare API, zero-downtime relational CDC, PHI de-identification |
| [Vanguard Stream Media](case-studies/vanguard-stream-media/index.md) | [`vanguard-media-clinic.md`](decks/clinics/vanguard-media-clinic.md) | Elastic Spot GPU 4K transcoding, Cloud HSM DRM licensing, Media CDN global offload, Vertex AI Gemini multimodal cataloging |
| [HarborLine Omnichannel Retail](case-studies/harborline-omnichannel-retail/index.md) | [`harborline-retail-clinic.md`](decks/clinics/harborline-retail-clinic.md) | Global ACID inventory ledger (Cloud Spanner), store-edge WAN outage autonomy, PCI-DSS scope isolation, BFCM 10x traffic bursts |
| [ApexDrive Connected Mobility](case-studies/apexdrive-connected-mobility/index.md) | [`apexdrive-iot-clinic.md`](decks/clinics/apexdrive-iot-clinic.md) | 1M+ msg/sec mTLS vehicle telemetry, Pub/Sub -> Dataflow -> Bigtable hot twin + BigQuery/GCS cold lake, signed OTA firmware, MLOps |

---

## 4. Query Recipes

1. **Filter `catalog.json` by domain, section, or deck category via JSONPath**:
   - List all Section 3 security reference chapters: `$.references[?(@.section=='03-security-and-compliance')]`
   - List all figure slugs and callout labels: `$.figures[*]`
   - List all benchmark decks: `$.decks[*]`
2. **Zero-scan diagram lookup**:
   - Every `.webp` figure under `images/` carries embedded TIFF/EXIF metadata (`ImageDescription`, `Artist`, `Copyright`, and `UserComment` UTF-8 JSON) and is paired in `reference/`, `sections/`, and `case-studies/` with `<!-- image-meta: {...} -->` comments so full-text searches match diagram node labels without decoding pixels.
   - Inside portable assessment decks, reference figures via canonical `skill://gcert-pca/images/<slug>.webp` URIs.

---

## 5. Principal-Architect Scenario Drill Authoring Rubric

When synthesizing fresh assessment cards or coaching drills from `sections/` and `reference/`, **never ask definition trivia**. Every Google Cloud Professional Cloud Architect question is a multi-constraint engineering trade-off puzzle:

1. **Four-Sentence Enterprise Stem**:
   - *Context*: Industry, current hybrid/cloud footprint, and workload pattern.
   - *Target*: Migration, modernization, compliance, or reliability objective.
   - *Binding Qualifier*: Include the exact tie-breaking constraint (*"while minimizing operational overhead"*, *"preventing data exfiltration even if credentials are compromised"*, *"preserving client source IPs at L4"*, *"without refactoring vSphere workloads before lease expiration"*, *"meeting a 99.99% hybrid availability SLA"*).
2. **Plausible Homogeneous Distractors**:
   - Every distractor (`- [ ]`) must name real Google Cloud services arranged into a superficially reasonable architecture that fails on **one specific constraint** (cost, regional vs. global scope, overlapping CIDRs, operational toil, RPO/RTO, or compliance boundary).
3. **Mandatory Per-Choice Rationales (`> ...`)**:
   - Follow every `- [x]` and `- [ ]` option with a concise `> ...` blockquote explaining why the winning architecture satisfies every qualifier and which exact constraint each distractor violates.
4. **Mix Question Modalities**:
   - Combine single-select (`1` `[x]`), *"Choose two"* multi-select (`2` `[x]` + `3` `[ ]`), split-screen `reading` dossiers paired with `skill://gcert-pca/images/*.webp` diagrams, deterministic `<input value="...">` checks (IAM roles, `gcloud` commands, SLA/CIDR values), and `<textarea>` Principal-Consultant trade-off defenses.
