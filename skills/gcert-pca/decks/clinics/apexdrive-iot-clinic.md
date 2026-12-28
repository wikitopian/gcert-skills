## Case-Study Clinic: ApexDrive Connected Mobility — Split-Screen Reference Dossier

> [!IMPORTANT]
> **Split-Screen Exam Mode**: Keep this enterprise dossier in mind (or expanded in your deck viewer) while answering Cards 2–8. Every distractor violates at least one explicit or implicit constraint below.

### Company Background
**ApexDrive Connected Mobility** manufactures software-defined electric vehicles (EVs) and commercial vans, operating an active global fleet of **5 million connected vehicles** across North America, Europe, and East Asia—scaling to **12 million vehicles within 24 months**. Vehicles stream CAN-bus battery cell voltages, inverter thermals, regenerative braking metrics, and GPS telemetry at **1.2 million messages/second** steady-state (**3.5 million msg/sec** commute peaks). Drivers also query live vehicle digital-twin status (`80,000 reads/sec`) via the **ApexDrive Driver Companion App**, and vehicles periodically download **4 GB Over-The-Air (OTA)** firmware bundles.

### Existing Technical Environment
- **Vehicle Auth & Brokers**: 60 self-managed Mosquitto MQTT VMs using static pre-shared keys (PSKs) shared across 50,000-vehicle manufacturing batches (extracting one ECU key compromises 50,000 cars).
- **Stream Ingestion**: Python Kafka consumers windowing metrics by server wall-clock arrival time (`processing_time`) without deduplication; vehicles emerging from **20–60 minute underground garages or mountain tunnels** flush delayed, out-of-order cellular bursts that trigger false thermal alerts.
- **Shared Database Bottleneck**: Sharded self-managed **Cassandra + PostgreSQL** clusters serving 1.2M writes/sec telemetry, driver mobile app digital-twin reads (**2.8-second p99 timeouts** whenever R&D runs fleet SQL queries), and active retention.
- **OTA Firmware & ML R&D**: Uncached **4 GB** firmware downloads directly from origin servers caused a **$1.9M quarterly egress overrun** and gateway brownout without cryptographic code-signing verification; battery thermal-runaway ML models take **6 weeks** to retrain manually via laptop CSV exports with zero lineage or drift detection.

### Business & Technical Requirements
1. **Hardware-Rooted Per-Vehicle mTLS**: Scale seamlessly from `5M -> 12M` vehicles (`8M+ msg/sec` future peak) with unique, rotatable X.509 mutual-TLS certificates per vehicle and zero broker administration toil.
2. **Out-of-Order Tunnel Burst Reconciliation**: Deduplicate cellular retries and aggregate telemetry strictly by **actual CAN-bus vehicle event timestamp** across 60-minute offline tunnel delays.
3. **`< 10 ms` Digital-Twin Reads vs. R&D SQL & 10-Year Archive**: Guarantee **`< 10 ms` p99** storage reads for the Driver Companion App completely isolated from petabyte-scale R&D fleet SQL scans, while retaining **10 years of raw safety telemetry** for NHTSA/UNECE homologation audits at minimal archival cost.
4. **Edge-Offloaded Cryptographically Signed 4 GB OTA**: Eliminate `$1.9M` origin egress spikes via global edge POP caching while cryptographically proving firmware authenticity prior to ECU installation.
5. **Automated Drift-Driven Battery MLOps**: Replace 6-week manual laptop ML training with an automated, reproducible MLOps pipeline featuring full artifact lineage and cell-chemistry drift-triggered retraining.

### Executive Statements
- **Dr. Kenji Takahashi (Chief Vehicle Architect & CTO)**: *"Every vehicle must authenticate via mutual TLS with its own rotatable X.509 certificate—no shared PSKs. And when half a million cars exit alpine tunnels after forty minutes offline, our stream processor must order events by vehicle CAN-bus timestamp, not cloud arrival time."*
- **Sonia Alvarez (VP of Connected Driver Experience)**: *"Drivers opening our mobile app expect sub-10-millisecond digital-twin database reads at five-million-vehicle scale, 100% isolated from R&D engineers running six-month fleet SQL aggregations."*
- **Liam O'Connor (VP of Autonomous & Battery Safety Compliance)**: *"Regulators mandate 10 years of raw safety telemetry at minimal archival cost, asymmetric cryptographic signatures on every edge-cached 4 GB OTA firmware bundle, and automated MLOps retraining whenever battery cell-chemistry drift appears."*

### Target Reference Topology

![ApexDrive Connected Mobility Target Architecture](skill://gcert-pca/images/case-connected-vehicle-iot.webp)

---

### Question 1 — Per-Vehicle X.509 mTLS Identity & Multi-Million-Msg/s Fleet Ingress

ApexDrive must eliminate batch-shared firmware PSKs across **5 million (growing to 12 million) vehicles** emitting **3.5M+ messages/sec** at peak, without relying on retired legacy IoT services or hitting Google Cloud IAM quotas. Every vehicle contains a hardware TPM chip capable of mutual TLS (`mTLS`) handshake and X.509 rotation. Which ingress architecture satisfies Dr. Takahashi's security and scale requirements?

- [x] Provision private PKI issuing hierarchies in **Certificate Authority Service (CAS)** to issue and rotate unique per-VIN X.509 certificates, terminate vehicle mTLS MQTT/gRPC sessions on an autoscaling **GKE** fleet ingress gateway validating client certificates against CAS/CRL, and publish validated protobuf events directly into **Pub/Sub**.
  > Correct: Certificate Authority Service scales to tens of millions of hardware-rooted X.509 device certificates with automated rotation and revocation (avoiding retired Cloud IoT Core and IAM service-account limits), while an autoscaling GKE mTLS gateway forwards seamlessly into Pub/Sub's multi-million-msg/sec global bus.
- [ ] Create one dedicated Google Cloud IAM Service Account per vehicle (`5,000,000` service accounts), flash exported JSON private keys onto each vehicle's infotainment flash drive at the factory, and call the Pub/Sub REST API directly.
  > Fails hard quota and security constraints: Google Cloud projects enforce strict service-account quotas orders of magnitude below 5–12 million accounts, and static exported IAM JSON keys violate credential-hygiene best practices without mTLS X.509 PKI revocation semantics.
- [ ] Migrate the 60 self-managed Mosquitto VMs onto a single **Compute Engine `c3-standard-176` VM** with a static public IP and keep the batch-shared PSKs rotated once every two years via physical dealership USB service recalls.
  > Fails SPOF, scale, and security constraints: A single vertical VM is a catastrophic single point of failure incapable of scaling elastically to 12M vehicles, and batch-shared PSKs retain the 50,000-car spoofing blast radius.
- [ ] Configure all 5 million vehicles to stream raw CAN-bus packets directly over public internet WebSockets into a **Cloud SQL for PostgreSQL** database authenticated with per-model database usernames and passwords.
  > Fails scale and security constraints: Relational OLTP databases collapse under 3.5M writes/sec and 5M concurrent TCP connections, and shared per-model passwords repeat the batch-credential vulnerability.

---

### Question 2 — Reconciling 40-Minute Delayed Out-of-Order Tunnel Telemetry Bursts

Vehicles commuting through underground garages or alpine tunnels lose 5G connectivity for **20–60 minutes**, buffering local CAN-bus frames and flushing compressed batches—often with at-least-once cellular retry duplicates—upon reconnect. Currently, arrival-time processing fires false battery thermal runaway alerts. How should you design the stream processing tier?

- [x] Ingest telemetry into **Pub/Sub** and process streams with **Dataflow (Apache Beam)** configured to assign timestamps from the vehicle's embedded CAN-bus `event_timestamp`, using **event-time windowing, watermarks, allowed lateness (`>= 60 min`)**, and stateful message-ID deduplication.
  > Correct: Dataflow's Apache Beam model natively separates payload event time from cloud processing time—holding/updating windows via watermarks and allowed lateness so 40-minute delayed tunnel bursts slot accurately into their true historical thermal sequence while stripping cellular retry duplicates.
- [ ] Configure a **Pub/Sub BigQuery subscription** writing directly to an ingestion-time partitioned BigQuery table (`_PARTITIONTIME`) and evaluate thermal rate-of-change alerts over the trailing 60 seconds of `_PARTITIONTIME`.
  > Fails functional constraint: `_PARTITIONTIME` reflects cloud server arrival time rather than vehicle CAN-bus event time, so a 40-minute buffered tunnel burst appears to compress 40 minutes of temperature delta into 1 second—triggering the exact false-positive thermal alerts ApexDrive needs to eliminate.
- [ ] Deploy stateless **Cloud Run** push subscribers on Pub/Sub that evaluate each individual message in isolation and immediately drop any message whose CAN-bus timestamp is more than 30 seconds behind `NOW()`.
  > Fails safety and regulatory constraints: Dropping delayed tunnel telemetry discards critical battery thermal anomalies occurring inside tunnels and violates NHTSA/UNECE complete safety telemetry retention rules.
- [ ] Buffer all vehicle messages in **Memorystore for Redis** sorted sets for 2 hours before running hourly Python cron scripts on a single Compute Engine VM.
  > Fails scale and resilience constraints: Buffering 2 hours of 3.5M msg/sec (`~25 billion messages`) inside in-memory Redis is prohibitively expensive and vulnerable to batch-VM bottlenecks compared to native Dataflow streaming watermarks.

---

### Question 3 — Cloud Bigtable Schema Design for `< 10 ms` Mobile Digital-Twin Reads

Sonia Alvarez requires the Driver Companion App (`80,000 reads/sec`) to retrieve any vehicle's latest digital-twin telemetry snapshot in **`< 10 ms` at p99** while **Cloud Bigtable** simultaneously absorbs **`1.2M–3.5M` writes/sec** across the global fleet. Which Cloud Bigtable row-key and table schema prevents tablet write hotspotting while guaranteeing single-digit-millisecond latest-state lookups?

- [x] Use a tall-and-narrow table with row key **`<shard_hash>#<VIN>#<reverse_epoch_timestamp>`** (where `reverse_epoch_timestamp = MAX_LONG - event_epoch_ms`) and apply column-family garbage-collection policies (`max_age` or `max_versions`) to retain only the active operational twin window in Bigtable.
  > Correct: Leading with a deterministic VIN hash/VIN prefix distributes 3.5M concurrent writes evenly across every Bigtable tablet node (zero hotspotting), appending `reverse_epoch_timestamp` sorts the newest reading lexicographically first so a `cells_per_row / row_limit = 1` prefix read returns the latest twin state in `< 10 ms`, and GC TTL keeps SSD footprint lean.
- [ ] Use **`<epoch_timestamp_ms>#<VIN>`** as the Bigtable row key so chronological fleet events write sequentially in time order.
  > Fails Bigtable core performance invariant: Monotonically increasing leading timestamps funnel all 3.5M writes/sec across the entire 5M-vehicle fleet onto the single lexicographically highest Bigtable tablet server—causing severe CPU/write hotspotting and multi-second latency spikes.
- [ ] Use a wide-row design where each row key is simply **`<VIN>`** and create a brand-new column qualifier (`metric_<epoch_second>`) inside the row every second for the 10-year life of the vehicle.
  > Fails Bigtable schema limits: Accumulating hundreds of millions of dynamic column qualifiers inside a single `<VIN>` row breaches Bigtable's recommended single-row size limits (`100 MB` recommended / `256 MB` hard ceiling) and degrades single-row read latency past `< 10 ms`.
- [ ] Store JSON telemetry blobs in Bigtable keyed by **`<vehicle_color>#<country>#<timestamp>`** and run full-table regular-expression value filters whenever a driver opens the mobile app.
  > Fails latency and cardinality constraints: Low-cardinality leading prefixes (`vehicle_color#country`) cause severe tablet hotspotting, and value-filter scans across billions of rows take minutes rather than `< 10 ms`.

---

### Question 4 — Cost-Optimized 10-Year Regulatory Archive & R&D Lakehouse Isolation (Choose two)

ApexDrive must isolate R&D engineers' multi-month battery SQL analyses from the `< 10 ms` mobile digital twin, cap BigQuery ad-hoc scan costs across trillions of sensor rows, and retain **10 years of raw telemetry** for NHTSA/UNECE regulatory audits at the lowest possible storage cost. Which **two** practices should you combine alongside Cloud Bigtable? *(Choose two.)*

- [x] Fan out the Dataflow stream into **BigQuery** tables time-partitioned by `event_date` and clustered by `vehicle_model, vin` with **`require_partition_filter = true`** enforced on the table schema.
  > Correct: Routing OLAP workloads to BigQuery completely insulates Cloud Bigtable's SSD nodes from R&D SQL scans, while partitioning + clustering + `require_partition_filter = true` prevents unpredicated multi-petabyte full-table queries from blowing up R&D budgets.
- [x] Write raw compressed Parquet/Avro telemetry batches from Dataflow to **Cloud Storage** configured with **Object Lifecycle Management** transitioning objects from Standard/Nearline to **Archive** storage class (plus a regulatory retention policy for the 10-year NHTSA/UNECE window).
  > Correct: Cloud Storage Archive delivers the lowest per-GB/month cost on Google Cloud for 10-year regulatory compliance data that is rarely read except during formal safety recalls/audits—saving tens of millions compared to SSD database storage.
- [ ] Increase the Cloud Bigtable SSD cluster from 30 nodes to 2,500 nodes to retain all 10 years of raw fleet telemetry inside Bigtable and let R&D data scientists run federated BigQuery SQL full-table scans directly over the production Bigtable cluster.
  > Fails two constraints: Storing 10 years of cold regulatory archives on premium Bigtable SSD nodes wastes millions annually, and running heavy federated OLAP scans over the live Bigtable cluster starves CPU from `< 10 ms` customer mobile app requests.
- [ ] Disable partitioning on BigQuery telemetry tables so every sensor second creates a separate table (`telemetry_2026_12_28_18_20_01`) queried via wildcard `SELECT * FROM telemetry_*`.
  > Fails best-practice and cost constraints: Sharding millions of per-second tables blows past metadata overhead and degrades query planning compared to native time-unit partitioning, while wildcard `SELECT *` scans unpruned columns at maximum cost.
- [ ] Export 10 years of raw telemetry into **Memorystore for Valkey** clusters across three regions for instant regulatory auditor inspection.
  > Fails technical and financial feasibility: Multi-petabyte 10-year archives cannot and should not reside in volatile, ultra-expensive DRAM cache clusters.

---

### Question 5 — Eliminating $1.9M OTA Firmware Egress Spikes with Cryptographic Integrity

Last quarter's **4 GB Over-The-Air (OTA)** firmware rollout to 3 million vehicles saturated origin servers and triggered a **$1.9M egress overrun**, while Liam O'Connor mandates cryptographic proof that every downloaded firmware bundle was authentically signed by ApexDrive before an ECU flashes it. Which OTA distribution architecture solves both problems?

- [x] Build firmware images in Cloud Build, generate an asymmetric cryptographic signature over the bundle digest using a private key stored in **Cloud KMS / Cloud HSM**, upload the signed bundle to a private **Cloud Storage** bucket, and distribute downloads globally via **Media CDN (or Cloud CDN) with short-lived Signed URLs**, having vehicle ECUs verify the KMS public-key signature locally before flashing.
  > Correct: Edge caching 4 GB firmware blobs across Google's global CDN POPs offloads 98%+ of origin traffic (slashing origin egress bills and eliminating gateway brownouts), Signed URLs authorize only entitled vehicles, and asymmetric Cloud KMS/HSM signature verification guarantees end-to-end supply-chain integrity on the vehicle ECU.
- [ ] Publish the 4 GB `.tar` firmware binary directly as a base64 payload inside a global **Pub/Sub** topic subscribed to by all 5 million vehicles over cellular pull subscriptions.
  > Fails hard service quota: Pub/Sub enforces a strict **10 MB maximum message size**—Pub/Sub can notify a vehicle *that* a new firmware version + Signed URL is ready, never carry a 4 GB binary payload.
- [ ] Make the **Cloud Storage** firmware bucket world-readable (`allUsers: roles/storage.objectViewer`) without a CDN and verify MD5 checksums transmitted in plaintext HTTP headers.
  > Fails FinOps and security constraints: Uncached direct Cloud Storage downloads across millions of vehicles reproduce the exact multi-petabyte origin egress spike, expose proprietary firmware binaries publicly to competitors/attackers, and MD5 headers without asymmetric cryptographic signing offer zero tamper protection against MITM/bucket substitution.
- [ ] Host firmware bundles on regional Compute Engine SFTP servers behind a Passthrough Network Load Balancer using a single shared SSH private key across the fleet.
  > Fails scale, cost, and security constraints: Origin SFTP VMs cannot cache at global edge POPs, require massive VM scaling during rollout waves, and re-introduce a fleet-wide shared credential vulnerability.

---

### Question 6 — Automated Drift-Driven Battery Thermal MLOps Pipeline (Choose two)

Liam O'Connor wants to replace ApexDrive's **6-week manual laptop ML workflow** with a governed, reproducible MLOps architecture that tracks dataset/artifact lineage for safety regulators and automatically retrains battery thermal-runaway models whenever new supplier cell batches exhibit feature drift. Which **two** Google Cloud capabilities should you combine? *(Choose two.)*

- [x] Orchestrate repeatable data extraction (from BigQuery), training, evaluation gating, and conditional model registration using **Vertex AI Pipelines**, recording full run parameters and dataset artifacts automatically in **Vertex ML Metadata** and **Vertex AI Model Registry**.
  > Correct: Managed serverless Vertex AI Pipelines eliminate ad-hoc laptop scripts, enforce evaluation quality gates before promotion, and automatically capture end-to-end regulatory lineage in Vertex ML Metadata.
- [x] Enable **Vertex AI Model Monitoring** on production prediction jobs/endpoints to detect training-serving skew and feature attribution drift, routing Cloud Monitoring/Logging alerts via Eventarc (or Pub/Sub) to trigger an automated retraining pipeline run.
  > Correct: Vertex AI Model Monitoring continuously compares live vehicle battery feature distributions against training baselines and fires deterministic alerts that close the automated drift-retraining loop without a 6-week manual lag.
- [ ] Provision larger `a3-highgpu-8g` persistent Compute Engine VMs for each data scientist to SCP CSV files faster and commit serialized `.pkl` binaries directly into a shared Google Drive folder.
  > Fails governance and automation constraints: Bigger unmanaged VMs and manual `.pkl` file sharing provide zero automated drift monitoring, zero artifact lineage, and costly idle GPU waste.
- [ ] Hardcode static `if cell_temp_celsius > 65` rules inside the GKE mTLS ingress gateway and disable machine-learning models to avoid retraining toil.
  > Fails business objective: Static threshold rules detect failure only *after* thermal runaway begins, sacrificing early subtle multi-sensor voltage/impedance degradation signatures required by safety engineering.
- [ ] Deploy a self-managed open-source Kubeflow cluster on bare-metal Compute Engine instances without persistent metadata storage so pipeline state resets cleanly on weekly node reboots.
  > Fails operational and regulatory constraints: Self-managed Kubeflow adds heavy Kubernetes control-plane toil, and wiping metadata weekly destroys the regulatory model-lineage audit trail.

---

### Question 7 — Principal-Architect Trade-Off Defense: Polyglot Persistence vs. Single-Engine Consolidation

ApexDrive's CFO challenges your target data diagram during budget sign-off:

*"Why am I paying for **three** separate storage technologies—**Cloud Bigtable**, **BigQuery**, and **Cloud Storage Archive**—fed by the same Dataflow telemetry pipeline? Couldn't we simplify vendor management and save engineering effort by putting all 10 years of vehicle telemetry into **one** database—either all in Cloud Bigtable, all in BigQuery, or all in Cloud Spanner?"*

Write a crisp Principal-Consultant defense quantifying why consolidating ApexDrive's `3.5M writes/sec` ingestion, `< 10 ms` p99 mobile app single-VIN reads (`80k reads/sec`), ad-hoc petabyte R&D SQL aggregations, and `10-year` regulatory archive into any single one of those three engines breaks either **latency SLAs** or **total cost of ownership (TCO)**.

<textarea placeholder="Contrast Bigtable (sub-10ms key/prefix I/O, no SQL joins, expensive for 10-yr cold SSD archive), BigQuery (columnar OLAP scan engine with >100ms+ query floor unsuitable for 80k/s <10ms mobile app point reads), Spanner (costly overkill for append-only sensor firehose), and GCS Archive (pennies/TB for 10-yr NHTSA retention)..."></textarea>
