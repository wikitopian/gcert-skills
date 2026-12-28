# Section 1: Designing and Planning a Cloud Solution Architecture (`~25%` Exam Weight)

**Navigation**: [Skill Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Adversarial Clinic (`01-architecture-tradeoffs.md`)](../../decks/clinics/01-architecture-tradeoffs.md) · [Next: Section 2 — Managing and Provisioning](../02-managing-and-provisioning/index.md)

Section 1 carries the largest scoring weight (`~25%`) on the **Google Cloud Professional Cloud Architect** exam. Questions in this domain test whether you can translate ambiguous executive goals, regulatory boundaries, and failure budgets into a concrete, managed-first Google Cloud topology—selecting the exact compute, database, messaging, migration, and AI/ML primitives without over-engineering or violating operational constraints.

![Google Cloud Well-Architected Framework six pillars feeding continuous architectural trade-off evaluation — Labels: Core Architectural Pillars, Architectural Decision Loop, Operational Excellence, Security, Privacy & Compliance, Reliability, Performance Optimization, Cost Optimization, Sustainability, Constraint Intake, Managed-First Trade-Off, SLO & Cost Telemetry, Pillar 1, Pillar 2, Pillar 3, Pillar 4, Pillar 5, Pillar 6, Guardrails](../../images/well-architected-pillars.webp "Well-Architected Framework: Google Cloud Well-Architected Framework six pillars feeding continuous architectural trade-off evaluation")
<!-- image-meta: {"file":"../../images/well-architected-pillars.webp","skill":"gcert-pca","section":"Well-Architected Framework","width":1920,"height":1120,"caption":"Google Cloud Well-Architected Framework six pillars feeding continuous architectural trade-off evaluation","labels":["Core Architectural Pillars","Architectural Decision Loop","Operational Excellence","Security, Privacy & Compliance","Reliability","Performance Optimization","Cost Optimization","Sustainability","Constraint Intake","Managed-First Trade-Off","SLO & Cost Telemetry","Pillar 1","Pillar 2","Pillar 3","Pillar 4","Pillar 5","Pillar 6","Guardrails","Sizing","Carbon/FinOps","Filter","Validate"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

---

## 1. Official Blueprint Objective Breakdown (`1.1` – `1.5`)

| Objective | Principal-Architect Engineering Scope | Google Cloud Control-Plane Anchors |
| :--- | :--- | :--- |
| **`1.1` Designing a solution infrastructure that meets business requirements** | Convert revenue growth, M&A agility, global market expansion, CapEx-to-OpEx shift, regulatory data residency, and time-to-market KPIs into cloud architecture patterns, build-vs-buy boundaries, and TCO models. | Organization/Folder hierarchy, Assured Workloads, managed serverless defaults (Cloud Run, BigQuery, Pub/Sub), Carbon Footprint low-CO₂ region selection. |
| **`1.2` Designing a solution infrastructure that meets technical requirements** | Compute composite availability SLAs across serial dependencies; design zonal vs. regional vs. multi-region failover; size decoupling buffers for bursty traffic; reconcile ACID vs. eventual consistency with latency targets. | Global External Application LB, Regional MIGs / GKE / Cloud Run, Cloud Spanner (`99.999%` multi-region), AlloyDB, Pub/Sub + Cloud Tasks backpressure. |
| **`1.3` Designing network, storage, and compute resources** | Select compute execution abstractions along the operational-toil spectrum; pair OLTP, NoSQL, caching, file, object, and OLAP engines with exact query patterns; integrate hybrid/private networking and Vertex AI / Gemini workloads. | Cloud Run vs. GKE Autopilot/Standard vs. GCE/GCVE; Cloud SQL vs. AlloyDB vs. Spanner vs. Firestore vs. Bigtable vs. BigQuery; Vertex AI Search & Vector Search. |
| **`1.4` Creating a migration plan** | Sequence multi-wave migrations (`Assess -> Plan -> Deploy -> Optimize`); choose among Rehost (lift-and-shift), Replatform, Refactor, and Retire; engineer zero- or near-zero-downtime database cutovers and petabyte data transfers. | Migration Center, Google Cloud VMware Engine (GCVE), Migrate to Virtual Machines, Database Migration Service (DMS), Datastream CDC, Storage Transfer Service vs. Transfer Appliance. |
| **`1.5` Envisioning future solution improvements** | Future-proof designs for event-driven microservice strangler-fig decomposition, dataplex-governed lakehouse analytics, enterprise-grounded generative AI (RAG/agents), and predictive MLOps automation. | Pub/Sub + Eventarc + Workflows, BigLake + Dataplex, Vertex AI Gemini models, Vertex AI Feature Store & Pipelines, BigQuery ML. |

---

## 2. Business-to-Technical Requirement Translation & Well-Architected Trade-Offs

Every PCA scenario pits at least two of the six [Well-Architected Framework](../../reference/architecture/well-architected-framework.md) pillars against each other (**Operational Excellence**, **Security, Privacy & Compliance**, **Reliability**, **Cost Optimization**, **Performance Optimization**, and **Sustainability**):

- **Composite Availability Math**: When architectural tiers sit in series (for example, `Load Balancer -> Compute Tier -> Database`), composite availability is multiplicative:
  $$\text{SLA}_{\text{composite}} = \text{SLA}_{\text{LB}} \times \text{SLA}_{\text{compute}} \times \text{SLA}_{\text{DB}}$$
  Three serial `99.9%` components yield only `99.7%` (`~26.3 hours/year` downtime). Achieving an end-to-end `99.99%` (`52.6 min/year`) target requires eliminating single-zone dependencies across **every** tier (Global External Application LB `99.99%` + multi-region compute + Cloud Spanner multi-region `99.999%` or Cloud SQL Enterprise Plus / AlloyDB HA).
- **Managed-First Tie-Breaker**: Whenever two designs satisfy functional requirements equally, Google's exam rewards the solution with **lower undifferentiated operational toil** (`Cloud Run > GKE Autopilot > GKE Standard > Compute Engine MIGs`; `BigQuery > Serverless Spark > Dataproc on GCE`; `DMS > self-managed Debezium/Kafka`).
- **CapEx-to-OpEx & Sustainability**: Prefer serverless scale-to-zero or autoscaled consumption pricing for spiky/unpredictable workloads, and select regions with a high Grid Carbon Free Energy (`CFE%`) score when latency and data-residency rules permit.

---

## 3. Storage & Database Architectural Decision Matrix

![Workload-to-database mapping across Cloud SQL, AlloyDB, Cloud Spanner, Firestore, Bigtable, Memorystore, BigQuery, and Cloud Storage — Labels: Relational OLTP (SQL / ACID), NoSQL & In-Memory State, Analytics & Unstructured Objects, Cloud SQL (PG / MySQL / SQL Server), AlloyDB for PostgreSQL, Cloud Spanner, Firestore, Cloud Bigtable, Memorystore (Redis / Valkey), BigQuery, Cloud Storage (GCS), Filestore / Parallelstore, Regional SQL, High-Perf PG, Global SQL, Doc/Mobile, Wide-Column, In-Memory](../../images/database-decision-topology.webp "Storage & Database Selection Matrix: Workload-to-database mapping across Cloud SQL, AlloyDB, Cloud Spanner, Firestore, Bigtable, Memorystore, BigQuery, and Cloud Storage")
<!-- image-meta: {"file":"../../images/database-decision-topology.webp","skill":"gcert-pca","section":"Storage & Database Selection Matrix","width":1920,"height":1120,"caption":"Workload-to-database mapping across Cloud SQL, AlloyDB, Cloud Spanner, Firestore, Bigtable, Memorystore, BigQuery, and Cloud Storage","labels":["Relational OLTP (SQL / ACID)","NoSQL & In-Memory State","Analytics & Unstructured Objects","Cloud SQL (PG / MySQL / SQL Server)","AlloyDB for PostgreSQL","Cloud Spanner","Firestore","Cloud Bigtable","Memorystore (Redis / Valkey)","BigQuery","Cloud Storage (GCS)","Filestore / Parallelstore","Regional SQL","High-Perf PG","Global SQL","Doc/Mobile","Wide-Column","In-Memory","OLAP / EDW","Object Store","POSIX/NFS","PG Scale/AI","Global Write","Federated OLAP","BigLake"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

| Service | Data Model & Scope | Target SLA | Sweet-Spot Workload | Hard Ceiling / Exam Disqualifier |
| :--- | :--- | :--- | :--- | :--- |
| **Cloud SQL** (Enterprise / Enterprise Plus) | Regional Relational (`MySQL`, `PostgreSQL`, `SQL Server`) | `99.95%` / `99.99%` | Lift-and-shift regional OLTP (`< 64–128 TB`), vertical scale + regional HA standby + read replicas. | Cannot horizontally shard writes across regions; cross-region replicas are asynchronous read/DR targets only. |
| **[AlloyDB for PostgreSQL](../../reference/data-and-storage/alloydb-for-postgresql.md)** | Regional PG-compatible OLTP + Columnar HTAP + `pgvector` | `99.99%` (inclusive of maintenance) | High-throughput enterprise PostgreSQL (`4x` transactional speed, `100x` analytical queries via columnar engine), Oracle-to-PG modernization, operational GenAI vector similarity. | PostgreSQL wire-protocol only; regional primary write model (not multi-region active-active global writes). |
| **[Cloud Spanner](../../reference/data-and-storage/cloud-spanner-global-relational.md)** | Global Distributed Relational SQL + TrueTime External Consistency | `99.999%` (multi-region) / `99.99%` (regional) | Global financial ledgers, omnichannel inventory, gaming state requiring horizontal write scaling + strict serializable ACID across continents with zero-downtime schema changes. | Overkill cost for small single-region CRUD apps; requires distributed primary keys (UUIDv4 / bit-reversed sequences—never monotonic auto-increment integers). |
| **Firestore** | Serverless Document NoSQL (Regional / Multi-Region) | `99.999%` (multi-region) | Mobile/web apps needing real-time client SDK listeners, offline sync, ACID multi-document transactions, hierarchical JSON catalogs. | Higher cost and higher latency at extreme `> 100k+ writes/sec` flat telemetry streams compared to Bigtable. |
| **[Cloud Bigtable](../../reference/data-and-storage/cloud-bigtable-wide-column.md)** | Wide-Column Key-Value (`HBase` compatible) | `99.999%` (multi-cluster routing) | Sub-`10 ms` p99 reads/writes at `10k–1M+ ops/sec`: IoT vehicle telemetry, AdTech bidding, financial ticks, ML real-time feature serving. | Single-row atomic mutations only (no multi-row SQL joins); bad row-key prefixes (starting with raw timestamp) cause single-tablet hotspotting. |
| **Memorystore** (`Redis` / `Valkey`) | Managed In-Memory Key-Value Cache | `99.9%` – `99.99%` (Cluster HA) | Sub-millisecond session stores, API rate-limit counters, leaderboards, hot look-aside database query caching. | Ephemeral cache layer—never the sole system of record for durable financial or compliance records. |
| **[BigQuery](../../reference/data-and-storage/bigquery-analytics-lakehouse.md)** | Serverless Columnar Enterprise Data Warehouse + Lakehouse (`BigLake`) | `99.99%` | Petabyte OLAP analytics, streaming ingest (`Storage Write API`), federated queries over GCS Iceberg/Parquet, in-warehouse ML (`BigQuery ML`). | High per-query latency (`hundreds of ms to seconds`) makes it unsuitable as an OLTP user-facing point-lookup database (`SELECT ... WHERE user_id = ?` at 5,000 QPS). |
| **[Cloud Storage](../../reference/data-and-storage/cloud-storage-classes-and-lifecycle.md)** | Immutable Object Store (Regional / Dual-Region / Multi-Region) | `99.95%` – `99.99%` | Unstructured blobs, raw data lake files, media masters, backups, static web origins, WORM retention archives. | Not a POSIX filesystem (no random byte-offset in-place block mutation); use **Filestore** or **Parallelstore** when legacy apps or GKE pods require `ReadWriteMany` NFS/POSIX mounts. |

---

## 4. Migration Architecture &Enterprise AI Selection

### 4.1 Four-Phase Migration Execution ([Migration Reference](../../reference/architecture/migration-to-google-cloud.md))

1. **Assess**: Deploy **Migration Center** discovery client / vSphere collector to inventory VM CPU/RAM utilization, network dependencies, licensing (BYOL vs. license-included), and TCO.
2. **Plan**: Establish identity (Cloud Identity / Workforce Identity), resource hierarchy, Shared VPC, and Dedicated/Partner Interconnect foundations; group apps by coupling and risk (start with low-risk, loosely coupled workloads—never cut over the core ERP monolith on Day 1).
3. **Deploy**:
   - **Urgent DC lease exit + VMware vSphere estate**: **Google Cloud VMware Engine (GCVE)** preserves vCenter, vSAN, NSX-T, L2 stretched subnets, and operational tooling with zero VM refactoring.
   - **General x86 VMs -> Compute Engine**: **Migrate to Virtual Machines** performs background block-level replication with brief cutover windows.
   - **Homogeneous relational DB zero-downtime migration**: **Database Migration Service (DMS)** runs initial snapshot + continuous CDC into Cloud SQL or AlloyDB (`MySQL -> Cloud SQL MySQL`, `PG -> Cloud SQL/AlloyDB PG`, `Oracle -> AlloyDB/Cloud SQL PG` with conversion workspaces).
   - **Heterogeneous CDC into Analytics/Lakehouse**: **Datastream** streams serverless CDC from Oracle, MySQL, PostgreSQL, or SQL Server directly into BigQuery or Cloud Storage.
   - **Bulk Unstructured Data Transfer**: Network bandwidth rule of thumb:
     $$T_{\text{transfer}} = \frac{\text{Dataset Size (bits)}}{\text{Available Usable Bandwidth (bps)}}$$
     At `100 TB` (`800 Terabits`) over a saturated `100 Mbps` link, network transfer takes `~92 days`. Whenever transfer duration exceeds the business deadline (or available bandwidth lacks headroom), ship encrypted **Transfer Appliances**; when high-speed Interconnect exists or data comes from AWS S3 / Azure Blob, run **Storage Transfer Service** (with agent pools for on-premises POSIX NAS).
4. **Optimize**: Refactor monoliths incrementally via the strangler-fig pattern behind an Application Load Balancer or Apigee, replacing stateful VMs with [Cloud Run](../../reference/compute/cloud-run-serverless.md), GKE Autopilot, [Pub/Sub](../../reference/data-and-storage/pubsub-event-streaming.md), and managed AI APIs.

### 4.2 Enterprise AI & Generative AI Spectrum (Least-Toil Rule)

| Team Skill & Data Constraint | Winning Google Cloud AI Choice | Why Alternatives Lose |
| :--- | :--- | :--- |
| Standard vision, translation, OCR, speech, or invoice/form parsing with **no custom training data** | **Pre-trained Cloud AI APIs** (`Document AI`, `Cloud Translation`, `Speech-to-Text`, `Cloud Vision`) or **Vertex AI Gemini API** zero/few-shot prompting | Training custom PyTorch models on Vertex AI wastes engineering weeks and GPU spend when pre-trained APIs solve standard extraction out of the box. |
| Enterprise Q&A / RAG grounded on private PDFs, intranet docs, BigQuery, or FHIR stores with **rapid delivery & citations** | **Vertex AI Search** (managed chunking, embeddings, hybrid search, grounding, ACL enforcement) | Hand-rolling custom chunkers, vector indexes, and retrieval pipelines adds heavy maintenance toil unless custom embedding geometry is strictly required. |
| Custom sub-10ms billion-scale vector similarity search over proprietary embeddings | **Vertex AI Vector Search** (or **AlloyDB `pgvector` + ScaNN** when transactional SQL filtering must stay ACID-consistent with vectors) | BigQuery vector search is optimized for batch/analytical vector joins rather than single-digit-millisecond online serving. |
| SQL data analysts building churn, forecasting, or anomaly models directly over warehouse tables | **BigQuery ML (`CREATE MODEL`)** | Exporting petabytes out of BigQuery to GCS just to train standard tabular XGBoost/ARIMA models violates data gravity and adds ETL pipeline debt. |
| Proprietary tabular/image dataset requiring custom model weights **without deep ML coding staff** | **Vertex AI AutoML** | Custom container training on GKE/Vertex AI requires dedicated ML engineers to manage PyTorch/JAX loops and hyperparameter sweeps. |
| Full custom architecture, distributed GPU/TPU training, reproducible MLOps lineage, and canary endpoint serving | **Vertex AI Custom Training + Vertex AI Pipelines + Model Registry** | Self-managed Kubeflow on raw GKE forces the team to patch cluster operators and GPU drivers manually. |

---

## 5. Constraint-Keyword -> Google-Recommended Architecture Trigger Table

| Exam Scenario Qualifier / Constraint Keyword | Winning Google Cloud Architecture | Plausible Runner-Up (Why It Loses) |
| :--- | :--- | :--- |
| *"Global relational database, strong external consistency, multi-region active writes, 99.999% availability"* | **Cloud Spanner (Multi-Region Configuration)** | **Cloud SQL Enterprise Plus with Cross-Region Replica** (Writes remain single-region; cross-region promotion is asynchronous failover, not active multi-region writes). |
| *"Migrate high-throughput Oracle / PostgreSQL workload needing 4x OLTP speed + real-time operational analytics without ETL"* | **AlloyDB for PostgreSQL** (built-in adaptive columnar engine + `pgvector`) | **Cloud SQL for PostgreSQL** (Lacks disaggregated storage layer and integrated in-memory columnar HTAP accelerator). |
| *"Ingest 500,000+ IoT time-series events/sec with sub-10ms p99 reads and writes"* | **Pub/Sub -> Dataflow -> Cloud Bigtable** (composite key `device_id#reverse_timestamp`) | **Firestore** or **BigQuery** (Firestore costs/latencies climb at extreme flat telemetry write rates; BigQuery cannot serve `<10 ms` point reads). |
| *"Data center lease expires in 60 days; 400 VMware vSphere VMs cannot be refactored or re-IP'd"* | **Google Cloud VMware Engine (GCVE)** with HCX live/bulk vMotion | **Refactor to GKE Autopilot** (Impossible to containerize and validate 400 legacy stateful VMs inside a 60-day evacuation window). |
| *"Decouple spiky global webhook traffic from a rate-limited legacy backend with strict per-target dispatch throttling"* | **Cloud Tasks** (explicit queue dispatch rate, max concurrency, HTTP target retries) | **Pub/Sub Pull Subscription** (Pub/Sub excels at multi-subscriber event fan-out, whereas Cloud Tasks provides direct producer-controlled rate throttling against fragile single targets). |
| *"Multi-consumer event bus where analytics, fraud detection, and archival pipelines independently consume the same stream"* | **Pub/Sub Topic with Multiple Independent Subscriptions** (including direct BigQuery / Cloud Storage export subscriptions) | **Cloud Tasks** (One-to-one task invocation queue; lacks multi-subscriber publish-subscribe fan-out and replay). |
| *"Query Apache Iceberg / Parquet files in Cloud Storage alongside native warehouse tables with fine-grained row/column security"* | **BigQuery + BigLake Tables** governed by **Dataplex** | **Standard External Tables on GCS** (Standard external tables require granting underlying GCS bucket read IAM to every analyst, bypassing column/row-level masking). |
| *"Shared POSIX NFS mount across hundreds of GKE pods or Compute Engine VMs"* | **Filestore Enterprise** (or **Parallelstore** for extreme HPC/AI training throughput) | **Cloud Storage FUSE** (Object-backed eventual semantics lack true POSIX byte-range locking and low-latency metadata operations). |
| *"Stateless containerized REST/gRPC API with erratic bursts and scale-to-zero cost target"* | **Cloud Run Services** | **GKE Standard** (Maintains always-on worker node baseline cost and node-pool upgrade toil). |
| *"Ground a customer-support generative AI assistant on 200,000 internal PDF manuals with minimal ML engineering overhead"* | **Vertex AI Search + Gemini on Vertex AI** (enterprise grounding & citations) | **Fine-tuning Gemini weights nightly on raw PDFs** (Fine-tuning teaches style/task format, hallucinates changing facts, cannot enforce document ACLs, and costs far more to update). |
| *"Zero-downtime homogeneous PostgreSQL migration from on-premises to Google Cloud"* | **Database Migration Service (DMS)** continuous CDC job + cutover promotion | **`pg_dump` / `pg_restore` to Cloud Storage** (Requires a multi-hour write outage proportional to database size). |
| *"Move 400 TB of seismic archives from a remote site with only a 50 Mbps WAN link inside 3 weeks"* | **Transfer Appliance** physical encrypted shipment to Cloud Storage | **Storage Transfer Service over VPN** (`400 TB` at `50 Mbps` takes `> 2 years` over the wire). |

---

## 6. Distractor Trap Clinic ("Why Plausible Option B Fails on Google's Exam")

1. **Trap: Using BigQuery as an Online Transactional Backend**
   - *Plausible Distractor*: *"Store shopping-cart state directly in BigQuery and run `UPDATE` queries from the checkout microservice for infinite serverless scale."*
   - *Why It Fails*: BigQuery is a columnar OLAP engine with ~second-scale query startup, DML concurrency quotas, and full-partition scan economics. Point OLTP mutations belong in **Cloud SQL**, **AlloyDB**, **Cloud Spanner**, or **Firestore**, streaming change events downstream to BigQuery via **Datastream** or **Spanner Change Streams**.
2. **Trap: Sequential / Timestamp-Prefixed Keys in Cloud Spanner or Cloud Bigtable**
   - *Plausible Distractor*: *"Use `YYYYMMDD_HHMMSS#sensor_id` as the Cloud Bigtable row key (or `AUTO_INCREMENT` integer PK in Cloud Spanner) so recent events sort together."*
   - *Why It Fails*: Both Bigtable tablets and Spanner splits partition lexicographically by key range. Monotonically increasing prefixes funnel 100% of current writes onto a **single hot node/split**, collapsing throughput. Always lead with a high-cardinality prefix (`sensor_id#reverse_timestamp` in Bigtable; UUIDv4 or bit-reversed sequence in Spanner).
3. **Trap: Fine-Tuning an LLM Instead of Grounding / RAG for Dynamic Enterprise Knowledge**
   - *Plausible Distractor*: *"Run weekly supervised fine-tuning jobs on Vertex AI whenever HR policy documents change."*
   - *Why It Fails*: Supervised fine-tuning adapts tone, output schema, or domain jargon—it is **not** a mutable knowledge database and cannot enforce per-user document ACLs or cite exact source paragraphs. Use **Vertex AI Search** / RAG grounding for mutable factual corpora.
4. **Trap: Forcing Kubernetes Refactoring During a Hard Data-Center Evacuation Deadline**
   - *Plausible Distractor*: *"Rewrite the legacy monolithic Java + vSphere estate into microservices on GKE before the colocation lease expires next quarter."*
   - *Why It Fails*: Violates risk and timeline constraints. Lift-and-shift first via **GCVE** or **Migrate to Virtual Machines** to exit the lease safely (`Rehost`), then modernize incrementally in the cloud (`Optimize`).
5. **Trap: Confusing Cloud SQL Cross-Region Read Replicas with Zero-RPO High Availability**
   - *Plausible Distractor*: *"Configure a Cloud SQL cross-region read replica to guarantee zero data loss (`RPO = 0`) if the primary region fails."*
   - *Why It Fails*: Cloud SQL regional HA uses synchronous zonal block replication (`RPO = 0` for single-zone failure), whereas cross-region replicas use **asynchronous** replication (`RPO > 0` seconds). True multi-region `RPO = 0` relational writes require **Cloud Spanner** multi-region configurations.

---

## 7. Tier-4 Reference Chapters & Clinic Drills

### Linked Reference Corpus (`reference/`)
- [Google Cloud Well-Architected Framework](../../reference/architecture/well-architected-framework.md)
- [Migrate to Google Cloud: Getting Started & Foundations](../../reference/architecture/migration-to-google-cloud.md)
- [Disaster Recovery Scenarios and Planning Guide](../../reference/architecture/disaster-recovery-planning.md)
- [Cloud Run Serverless Containers & Jobs Overview](../../reference/compute/cloud-run-serverless.md)
- [AlloyDB for PostgreSQL Architecture & HTAP Performance](../../reference/data-and-storage/alloydb-for-postgresql.md)
- [Cloud Spanner Instances, Replication & External Consistency](../../reference/data-and-storage/cloud-spanner-global-relational.md)
- [Cloud Bigtable Wide-Column Architecture & Schema Design](../../reference/data-and-storage/cloud-bigtable-wide-column.md)
- [BigQuery Enterprise Data Warehouse & Lakehouse Introduction](../../reference/data-and-storage/bigquery-analytics-lakehouse.md)
- [Cloud Storage Classes, Autoclass & Object Lifecycle Management](../../reference/data-and-storage/cloud-storage-classes-and-lifecycle.md)
- [Pub/Sub Global Messaging & Event-Driven Ingestion](../../reference/data-and-storage/pubsub-event-streaming.md)
- [Google Cloud Resource Hierarchy (Organizations, Folders & Projects)](../../reference/security/resource-hierarchy-and-org-policy.md)
- [Service Monitoring, SLIs, SLOs & Error Budget Alerting](../../reference/operations/slo-monitoring-and-error-budgets.md)

### Domain Adversarial Clinic
- Drill multi-constraint architecture trade-offs in [`01-architecture-tradeoffs.md`](../../decks/clinics/01-architecture-tradeoffs.md).
