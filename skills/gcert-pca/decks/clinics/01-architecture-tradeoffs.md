## Section 1 Clinic Primer: Architecture, Database & Migration Trade-Offs

> [!IMPORTANT]
> Keep this split-screen reference visible across Cards 2–8. Every Section 1 question tests whether you match the **strictest binding qualifier** (consistency model, multi-region active writes, sub-10ms tail latency, hard evacuation deadline, or zero-ML-ops grounding) to the lowest-toil managed Google Cloud service.

![Workload-to-database mapping across Cloud SQL, AlloyDB, Cloud Spanner, Firestore, Bigtable, Memorystore, BigQuery, and Cloud Storage](skill://gcert-pca/images/database-decision-topology.webp)

### Rapid Tie-Breaker Matrix

| Binding Constraint in Scenario Stem | Winning Service | Classic Exam Trap to Reject |
| :--- | :--- | :--- |
| Global multi-region active SQL writes + external consistency + `99.999%` SLA | **Cloud Spanner (Multi-Region)** with UUIDv4 / bit-reversed keys | **Cloud SQL Cross-Region Replica** (asynchronous DR/read replica only; single-region writes) or sequential integer PKs in Spanner |
| Regional enterprise PostgreSQL + real-time HTAP analytics + `pgvector` (`99.99%` SLA) | **AlloyDB for PostgreSQL** | **Cloud SQL for PostgreSQL** (no built-in adaptive in-memory columnar engine) |
| `100k–1M+` flat IoT/time-series writes/sec at `< 10 ms` p99 | **Cloud Bigtable** (`entity_id#reverse_timestamp` row key) | **BigQuery** (`> 500 ms` OLAP scan engine) or raw timestamp-prefixed Bigtable row keys |
| Hard data-center lease exit (`< 90 days`) for hundreds of VMware vSphere VMs | **Google Cloud VMware Engine (GCVE)** with HCX live/bulk migration | Re-architecting monoliths onto **GKE** before evacuating the expiring colocation facility |
| Enterprise GenAI Q&A grounded on mutable internal PDFs with citations & ACLs | **Vertex AI Search + Gemini on Vertex AI** | Weekly **supervised fine-tuning** on mutable corporate documents |

Review the full domain index in [Section 1: Designing and Planning](../../sections/01-designing-and-planning/index.md).

---

## Card 2: Global Financial Ledger Consistency & Key Design

A multinational payments processor operates regional PostgreSQL shards in North America, Europe, and Asia-Pacific that suffer frequent cross-border reconciliation drift and 45-minute maintenance windows. Leadership mandates consolidating onto a single globally strongly consistent relational database supporting concurrent multi-region ACID writes, zero-downtime schema migrations, and a `99.999%` availability SLA. Your data architects must also select a primary-key generation strategy for 180,000 payment ledger inserts per second without write throttling. Which architecture should you recommend?

- [x] Deploy a multi-region Cloud Spanner instance and key ledger rows by a UUIDv4 (or bit-reversed sequence) primary key paired with interleaved child line-item tables.
  > Correct. Multi-region Cloud Spanner provides TrueTime-backed external consistency, active multi-region Paxos writes, online schema updates, and a `99.999%` SLA, while UUIDv4 or bit-reversed keys distribute inserts evenly across splits without hotspotting.
- [ ] Deploy a multi-region Cloud Spanner instance and prepend the UTC transaction timestamp (`YYYYMMDDHHMMSS_micros`) to an auto-incrementing integer primary key for chronological range scans.
  > Fails on write hotspotting: lexicographically monotonic timestamp/auto-increment prefixes route 100% of live inserts onto a single Spanner split leader, throttling 180,000 writes/sec.
- [ ] Deploy AlloyDB for PostgreSQL in `us-central1` with synchronous HA and cross-region secondary clusters in `europe-west1` and `asia-southeast1` accepting concurrent regional writes.
  > Fails on multi-region active writes and SLA: AlloyDB cross-region secondary clusters are asynchronous read/DR replicas (`99.99%` regional SLA) and cannot accept strongly consistent active writes across continents simultaneously.
- [ ] Stream payment mutations through Pub/Sub into multi-region BigQuery tables using the Storage Write API with primary-key constraints enforced at query time.
  > Fails on OLTP transactional semantics: BigQuery is an analytical columnar data warehouse whose unenforced primary-key metadata and multi-hundred-millisecond query latency cannot execute serializable ACID payment ledger transactions.

---

## Card 3: Hard-Deadline Colocation Evacuation Without Refactoring

A regional logistics enterprise runs 650 stateful VMware vSphere 7.0 virtual machines—including custom kernel drivers, clustered Windows file shares, and hardcoded Layer-2 IP dependencies—inside a colocation facility whose lease terminates in 75 days with severe holdover penalties. The infrastructure team has limited Kubernetes experience and cannot modify application source code or re-IP workloads prior to exiting the building, though leadership wants low-latency access to BigQuery and Cloud Storage immediately after cutover. Which migration strategy should you recommend?

- [x] Provision a Google Cloud VMware Engine (GCVE) private cloud connected to a Shared VPC and use VMware HCX over Dedicated/Partner Interconnect to live-migrate VMs while preserving existing IP addresses.
  > Correct. GCVE runs native vSphere, vSAN, and NSX-T on dedicated bare-metal nodes inside Google Cloud, allowing HCX Layer-2 stretched vMotion without refactoring, re-IPing, or retraining ops teams inside the 75-day deadline while unlocking private access to BigQuery and Cloud Storage.
- [ ] Containerize the 650 virtual machines using Migrate to Containers and deploy them onto GKE Autopilot clusters across two regions before the lease expires.
  > Fails on technical compatibility and timeline: Migrate to Containers cannot containerize custom Linux kernel drivers or clustered Windows file shares, and refactoring 650 hardcoded-IP workloads inside 75 days carries unacceptable cutover risk.
- [ ] Export all vSphere VMDK files to Cloud Storage via Transfer Appliance and recreate the VMs manually as Compute Engine instances behind Internal Passthrough Network Load Balancers.
  > Fails on downtime and re-IP constraints: offline VMDK export/import breaks Layer-2 hardcoded IP topologies, strips vSphere/NSX operational tooling, and incurs prolonged multi-day cutover outages per cluster.
- [ ] Deploy Google Distributed Cloud (GDC) air-gapped racks inside a new colocation facility and replicate data over public internet IPsec VPN tunnels.
  > Fails on business objective and timeline: procuring new physical colocation real estate and air-gapped hardware defeats evacuating data-center management onto Google Cloud inside 75 days and isolates workloads from native BigQuery integration.

---

## Card 4: High-Velocity Industrial Telemetry Hot State + Analytical Lakehouse (Choose Two)

A renewable-energy operator streams telemetry from 800,000 wind-turbine controllers generating 450,000 sensor events per second (`2 KB` payload each). The automated grid-balancing control loop requires sub-`8 ms` p99 read/write access to each turbine's latest 24 hours of readings, while data scientists need SQL and BigQuery ML forecasting over 5 years of historical telemetry at minimal storage cost. Which **two** architectural components should you combine to satisfy both workload paths? *(Choose two.)*

- [x] Ingest events via Pub/Sub and Dataflow into Cloud Bigtable using a `turbine_id#reverse_timestamp` row key with a 24-hour column-family garbage-collection policy for the grid control loop.
  > Correct. Leading with high-cardinality `turbine_id` followed by a reverse timestamp spreads 450,000 writes/sec evenly across Bigtable nodes while retrieving the newest readings first in `< 8 ms` p99, and column-family TTL expires stale hot rows automatically.
- [x] Configure a parallel Dataflow (or Pub/Sub BigQuery/Cloud Storage) sink writing historical telemetry into date-partitioned, `turbine_id`-clustered BigQuery tables backed by long-term storage pricing and BigLake archival tiers.
  > Correct. Partitioned and clustered BigQuery tables (paired with Cloud Storage / BigLake cold archives) deliver petabyte-scale SQL and native `BigQuery ML` time-series forecasting without burdening the sub-10ms operational Bigtable cluster.
- [ ] Write all 450,000 events/sec into a single Cloud SQL Enterprise Plus for PostgreSQL instance using partitioned `JSONB` tables and read replicas for BigQuery federated queries.
  > Fails on write scale: 450,000 sustained durable inserts/sec (`~900 MB/s` payload) exceeds single-primary Cloud SQL write capacity and induces replication lag under concurrent analytical scans.
- [ ] Key Cloud Bigtable rows by `epoch_millisecond#turbine_id` so the grid controller can scan all turbines for the current second sequentially from a single tablet.
  > Fails on tablet hotspotting: prefixing row keys with a monotonically advancing epoch timestamp concentrates every write across all 800,000 turbines onto a single Bigtable node.
- [ ] Serve the sub-`8 ms` turbine control loop directly from BigQuery using BI Engine cached SQL queries polled `50,000` times per second.
  > Fails on latency and concurrency: BigQuery has concurrent query slot limits and multi-hundred-millisecond query overhead unsuitable for high-QPS sub-`8 ms` operational control loops.

---

## Card 5: Enterprise Generative AI Grounding vs. Fine-Tuning

A regulated insurance carrier wants to deploy an internal claims-adjuster assistant powered by Gemini on Vertex AI across 140,000 policy wordings, underwriting bulletins, and state regulatory PDFs stored in Cloud Storage. Policy bulletins are revised daily, responses must cite the exact source document and page number for legal auditability, and adjusters may only retrieve answers from documents matching their regional Active Directory group ACLs. The team has two backend Python engineers and wants to minimize ongoing ML operations toil. Which architecture should you recommend?

- [x] Index the Cloud Storage corpus in Vertex AI Search with document-level ACLs synced from the enterprise identity provider, and ground Gemini on Vertex AI responses against Vertex AI Search with mandatory citations enabled.
  > Correct. Vertex AI Search handles managed PDF parsing, chunking, hybrid keyword/semantic indexing, continuous incremental syncs for daily revisions, per-user ACL enforcement at retrieval time, and verifiable grounding citations with minimal MLOps overhead.
- [ ] Run an automated nightly Vertex AI supervised fine-tuning pipeline over all 140,000 converted PDFs to produce a daily custom Gemini checkpoint deployed to dedicated GPU endpoints.
  > Fails on factual mutability, ACLs, and cost: fine-tuning bakes tokens probabilistically into model weights—it cannot enforce per-user document ACLs, cannot guarantee verbatim page citations, risks hallucinating superseded policy rules, and wastes massive daily GPU training spend.
- [ ] Concatenate all 140,000 PDFs into the Gemini system prompt on every adjuster request using Context Caching and filter answers client-side in Python.
  > Fails on scale and security: 140,000 policy PDFs vastly exceed model context token windows, and client-side filtering after feeding restricted documents into a shared prompt violates strict least-privilege data access boundaries.
- [ ] Build a custom Kubernetes-hosted Milvus vector cluster on GKE Standard nodes, train a domain-specific BERT embedding model from scratch, and write a custom ACL re-ranker.
  > Fails on the minimal-MLOps constraint: operating self-managed vector databases and training custom embedding models from scratch imposes heavy infrastructure and ML engineering toil for two backend developers when Vertex AI Search provides turnkey grounded RAG.

---

## Card 6: Decoupling Bursty Webhook Traffic From a Fragile Downstream ERP (Choose Two)

An e-commerce marketplace receives flash-sale order webhooks spiking from `200 req/sec` to `35,000 req/sec` within 10 seconds, while its legacy on-premises fulfillment ERP collapses if pushed beyond `150 concurrent HTTP requests` and requires exponential backoff retries on transient `503` responses. Simultaneously, three independent cloud teams—Fraud Scoring, Real-Time Inventory Analytics, and Compliance Archival—must each consume an unmodified copy of every raw order event at full `35,000 msg/sec` velocity without blocking one another. Which **two** design decisions together satisfy both requirements? *(Choose two.)*

- [x] Publish every incoming webhook from a stateless Cloud Run ingestion endpoint directly to a central Pub/Sub `orders-raw` topic with separate subscriptions for Fraud Scoring, Inventory Analytics, and Compliance Archival.
  > Correct. Cloud Run scales horizontally in seconds to absorb `35,000 req/sec` bursts, and a single Pub/Sub topic provides durable multi-consumer fan-out so Fraud, Analytics, and Archival process events independently at full speed.
- [x] Subscribe a lightweight dispatcher service that enqueues ERP fulfillment payloads into a Cloud Tasks queue configured with `max_concurrent_dispatches = 150` and exponential retry backoff targeting the on-premises ERP endpoint.
  > Correct. Cloud Tasks enforces strict target-side concurrency caps (`150` in-flight requests) and configurable retry backoff, protecting the fragile on-premises ERP from overload during flash-sale spikes.
- [ ] Point all four consumers (ERP, Fraud, Analytics, and Archival) at a single shared Pub/Sub pull subscription so messages are load-balanced evenly across all four systems.
  > Fails on pub/sub semantics: multiple consumers sharing *one* subscription compete for messages (each team receives only ~25% of orders instead of every team receiving 100% of events).
- [ ] Replace Pub/Sub with synchronous HTTP calls from the Global External Application Load Balancer straight to the on-premises ERP via Hybrid Connectivity NEGs with Cloud CDN enabled.
  > Fails on traffic characteristics: `POST` order creation mutations are uncacheable by Cloud CDN, and forwarding `35,000 req/sec` directly to a `150`-concurrency ERP causes immediate cascading `503` collapse.
- [ ] Buffer incoming order webhooks inside a single regional Cloud SQL MySQL table polled every `50 ms` via `SELECT ... FOR UPDATE SKIP LOCKED` by all downstream teams.
  > Fails on database contention and operational anti-pattern: using a single MySQL instance as a `35,000 msg/sec` multi-consumer message broker creates severe lock/IOPS contention compared to managed Pub/Sub + Cloud Tasks.

---

## Card 7: Deterministic Availability SLA Calculation

A healthcare appointment portal guarantees customers a monthly composite availability target. Every API call traverses two independent regional tiers in series without fallback caching: an API compute tier with a `99.9%` availability SLA and a regional database tier with a `99.9%` availability SLA (fronted by a `99.99%` global load balancer approximated as `100%` for two-decimal estimation, or calculate exact two-tier serial product `0.999 × 0.999`). Expressed as a percentage rounded to **two decimal places** (for example, `99.50%`), what is the composite availability of two serial `99.9%` dependencies (`99.9% × 99.9%`)?

<input value="99.80%|99.8%|99.80|0.998" placeholder="e.g., 99.50%">

---

## Card 8: Principal-Architect Defense — AlloyDB vs. Cloud Spanner vs. BigQuery Split

Your retail client's CTO proposes saving architectural complexity by moving **all** workloads—high-frequency customer checkout cart mutations (`25,000 TPS` concentrated 98% in North America, using complex PostgreSQL stored procedures and `pgvector` product-similarity joins) **and** 5-year historical clickstream BI dashboards (`400 TB`)—into a **single multi-region Cloud Spanner database**.

Write a concise Principal-Architect recommendation defending a purpose-built split architecture. Your response should address:
1. Why migrating PostgreSQL stored-procedure + `pgvector` regional OLTP to **AlloyDB for PostgreSQL** beats forcing multi-region Cloud Spanner when 98% of writes are regional.
2. Why `400 TB` of historical clickstream BI belongs in **BigQuery** (fed via **Datastream** CDC) rather than inside the operational OLTP engine.
3. Under what future business expansion trigger **Cloud Spanner** *would* become justified.

<textarea placeholder="Defend the AlloyDB + Datastream + BigQuery split against a single-database Cloud Spanner consolidation, citing stored-procedure portability, write locality latency, OLAP storage/scan economics, and the exact global active-write trigger for Spanner..."></textarea>
