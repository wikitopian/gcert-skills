## Section 4 Clinic Primer: FinOps Unit Economics & DR `RPO`/`RTO` Matrix

> [!IMPORTANT]
> Keep this split-screen reference visible across Cards 2–8. Section 4 tests whether you match **exact `RPO` and `RTO` budgets** without paying for unnecessary multi-region active-active compute, and whether you select the right FinOps discount/pricing lever (**Spend-Based Flexible CUDs vs. Resource CUDs**, **Spot VMs**, **Autoclass**, **BigQuery Partitioning/Clustering & Editions**, and **Pub/Sub programmatic budget caps**).

```mermaid
flowchart LR
    START["Business RPO & RTO Target"] --> Q1{"Tolerate Hours of RPO/RTO?"}
    Q1 -->|"Yes: RPO 1-24h / RTO 2-12h ($)"| COLD["Cold: Backup & DR Vault / GCS Snapshots + Terraform Re-Deploy"]
    Q1 -->|"No"| Q2{"RTO 15-60m, Minimize Idle Compute?"}
    Q2 -->|"Yes: RPO <15m / RTO <60m ($$)"| PILOT["Pilot Light: Live Cross-Region DB Replica + Dual-Region Turbo GCS + Compute at 0"]
    Q2 -->|"No"| Q3{"RPO <1m / RTO <10m vs. Zero Data Loss?"}
    Q3 -->|"Sub-minute RPO, 5m RTO ($$$)"| WARM["Warm Standby: Scaled-Down Live DR Compute + Cross-Region DB Promotion"]
    Q3 -->|"RPO = 0 & RTO ~ 0 ($$$$)"| HOT["Hot Active-Active: Global App LB + Multi-Region Compute + Multi-Region Cloud Spanner"]
```

### Rapid FinOps & DR Reference Matrix

| Archetype / Lever | Target Constraints | Fatal Exam Trap |
| :--- | :--- | :--- |
| **Spend-Based Flexible CUDs** | Predictable `1–3 yr` spend across **GCE -> GKE Autopilot -> Cloud Run** modernization | Buying 3-year hardware-pinned GCE Resource CUDs right before migrating off VMs |
| **Spot VMs / Cloud Batch Spot** | Stateless, checkpointed, fault-tolerant batch / CI / Dataproc **secondary** workers (`60–91%` off) | Running Dataproc HDFS **primary** workers or single-node stateful DBs on Spot |
| **Cloud Storage Autoclass** | Unpredictable object read patterns where Finance forbids `Archive` retrieval fee surprises | Static `30-day -> Archive` OLM rule on frequently re-read historical objects |
| **Dual-Region GCS Turbo Replication** | Contractual **`RPO <= 15 minutes`** across two regions for unstructured objects | Default asynchronous replication (no `15-min` RPO SLA) |

Review the full domain index in [Section 4: Analyzing and Optimizing Technical and Business Processes](../../sections/04-analyzing-and-optimizing-processes/index.md).

---

## Card 2: Calibrating Minimum-Cost Disaster Recovery to `RPO <= 10 min` and `RTO <= 45 min`

A B2B supply-chain SaaS provider runs its production application in `us-central1` using Cloud Run microservices, a 4 TB AlloyDB for PostgreSQL primary cluster, and a Cloud Storage bucket storing signed customs manifests. Newly signed enterprise contracts require surviving a complete `us-central1` regional outage with **`RPO <= 10 minutes`** for both relational transactions and customs PDFs and **`RTO <= 45 minutes`**, while the CFO insists on minimizing steady-state standby compute charges in the recovery region (`us-east1`). Which DR topology satisfies every technical and financial constraint?

- [x] Configure a Pilot Light topology: stream continuous WAL replication to an AlloyDB cross-region secondary cluster in `us-east1`, store customs PDFs in a Dual-Region (`us-central1` + `us-east1`) Cloud Storage bucket with Turbo Replication enabled, and pre-deploy Cloud Run services in `us-east1` with `min-instances = 0` behind a Global External Application Load Balancer ready to promote on failover.
  > Correct. AlloyDB cross-region continuous replication (`sub-minute` typical lag) and Dual-Region GCS Turbo Replication (`15-min` SLA, `<10-min` typical RPO) keep data warm, while Cloud Run at `min-instances = 0` incurs `$0` idle standby compute cost and scales up well inside the `45-minute` RTO once the secondary DB cluster is promoted.
- [ ] Re-architect the PostgreSQL schema onto a multi-region Cloud Spanner `nam11` instance and run 50 always-on `min-instances` of Cloud Run in both `us-central1` and `us-east1` active-active 24/7.
  > Fails on the CFO cost-minimization constraint and unnecessary refactoring: paying 24/7 for multi-region Cloud Spanner and 50 warm standby instances solves `RPO = 0 / RTO = 0`, over-spending dramatically when the contract allows a `45-minute` RTO.
- [ ] Schedule hourly `pg_dump` exports from AlloyDB to a regional `us-central1` Archive bucket and run Terraform from scratch in `us-east1` during a regional disaster.
  > Fails on both RPO and survivability: hourly dumps yield `RPO = 60 minutes` (violating `<= 10 min`), and a single-region `us-central1` backup bucket becomes completely unreachable during a `us-central1` regional outage!
- [ ] Take automated daily Backup and DR snapshots copied once every night at 02:00 UTC to `us-east1` Coldline storage and restore AlloyDB on demand.
  > Fails on RPO and RTO: 24-hour snapshot intervals expose up to `24 hours` of data loss (`RPO >> 10 min`), and restoring a 4 TB database cold from snapshots risks exceeding the `45-minute` RTO.

---

## Card 3: FinOps Commitment Strategy During Active Serverless Modernization

An enterprise currently spends `$180,000/month` running 420 `n2-standard-16` Compute Engine VMs in `us-central1` at a rock-steady 24/7 baseline floor (plus seasonal bursts up to `$260,000/month`). Architecture leadership has approved a 10-month strangler-fig roadmap migrating 65% of those VM workloads onto **GKE Autopilot** and **Cloud Run** across `us-central1` and `us-east4`. The CFO wants to lock in multi-year Google Cloud compute discounts immediately without risking stranded commitment waste as VMs are decommissioned. Which commitment strategy should you recommend?

- [x] Purchase a 3-year Spend-Based Flexible Committed Use Discount (CUD) sized to the steady-state hourly compute spend floor across Compute Engine, GKE Autopilot, and Cloud Run, leaving seasonal bursts on on-demand/Spot capacity.
  > Correct. Flexible CUDs apply an hourly dollar commitment dynamically across Compute Engine, GKE Autopilot, and Cloud Run across regions—capturing immediate multi-year savings today while seamlessly following workloads as VMs modernize into serverless containers, without committing seasonal peaks.
- [ ] Purchase a 3-year Resource-Based Committed Use Discount for `420 × n2-standard-16` vCPUs and RAM pinned to `us-central1`, plus an additional 1-year Resource CUD covering the `$260,000/month` seasonal peak.
  > Fails on two counts: hardware-pinned `N2` Resource CUDs in `us-central1` cannot apply to Cloud Run or GKE Autopilot (stranding 65% of the commitment mid-year), and committing 100% of seasonal peak capacity pays for idle unused commitments 10 months a year.
- [ ] Delay all Committed Use Discounts for 12 months and rely exclusively on Cloud Run and GKE Autopilot Sustained Use Discounts (SUDs) during migration.
  > Fails on pricing mechanics and opportunity cost: Sustained Use Discounts apply only to eligible Compute Engine / GKE Standard VM families (neither Cloud Run nor GKE Autopilot offers SUDs, and modern `C3`/`C4`/`N4` families don't use SUDs either), forfeiting hundreds of thousands of dollars in Year-1 savings.
- [ ] Migrate all 420 stateful production VMs onto Spot VMs immediately instead of purchasing any Committed Use Discounts.
  > Fails on reliability: stateful 24/7 production VMs cannot tolerate random 30-second Spot preemptions without causing customer-facing outages.

---

## Card 4: Modernizing an Idle 24/7 On-Premises Hadoop/Spark Cluster (Choose Two)

A media measurement company runs an aging 120-node on-premises Hadoop/Spark cluster storing `350 TB` of raw clickstream Parquet files on local HDFS disks. Actual PySpark aggregation jobs run only `3 hours per night` (`01:00–04:00 UTC`); for the remaining `21 hours`, the 120 nodes sit at `< 4%` CPU solely to keep HDFS data blocks alive. Moving to Google Cloud, the VP of Data wants to cut compute spend by `> 75%`, preserve existing PySpark code with minimal rewrites, and accelerate transient shuffle-heavy worker capacity cheaply without risking HDFS corruption on node preemption. Which **two** changes should you pair together? *(Choose two.)*

- [x] Decouple storage from compute by migrating the `350 TB` HDFS Parquet lake into regional Cloud Storage buckets (`gs://`) accessed via the Cloud Storage connector so zero VMs run during the 21 idle hours.
  > Correct. Storing persistent Parquet files in Cloud Storage eliminates the need for 24/7 HDFS DataNode VMs, dropping idle 21-hour cluster compute spend to `$0`.
- [x] Execute nightly PySpark jobs on Serverless for Apache Spark (or ephemeral per-job Dataproc clusters orchestrated by Cloud Composer that attach Spot VMs exclusively as non-HDFS secondary workers and auto-delete upon job completion).
  > Correct. Ephemeral Dataproc with Spot secondary workers (or Serverless Spark) bills compute strictly during the 3-hour nightly window while safely leveraging `60–91%` discounted Spot VMs for stateless task execution without losing HDFS blocks.
- [ ] Lift-and-shift all 120 Hadoop nodes onto persistent 24/7 Compute Engine `n2-highmem-16` VMs with `pd-ssd` HDFS disks and attach a 3-year Resource CUD.
  > Fails on root-cause waste: even with a 57% CUD, paying 24 hours/day for 120 VMs that work only 3 hours/day (`87.5%` idle time) wastes far more money than shutting compute off completely for 21 hours.
- [ ] Provision ephemeral Dataproc clusters where 100% of the primary master nodes and primary HDFS worker nodes run on Spot VMs.
  > Fails on job stability: preempting a Dataproc master or primary HDFS worker mid-shuffle corrupts local HDFS scratch/YARN state and aborts the entire 3-hour nightly run.
- [ ] Rewrite all PySpark transformations into stored procedures running on a regional Cloud SQL for MySQL instance with 64 TB storage.
  > Fails on capacity and engine fit: `350 TB` exceeds Cloud SQL's `64–128 TB` storage ceiling by ~3–5x, and a single-node OLTP engine cannot execute distributed petabyte-scale Spark shuffles.

---

## Card 5: Taming Runaway BigQuery Scan Costs & Enforcing Hard Sandbox Ceilings (Choose Two)

An enterprise's monthly cloud invoice jumped `$95,000` due to two governance gaps:
1. Business analysts running ad-hoc Looker Studio and Console SQL queries against an unpartitioned `180 TB` `app_events` BigQuery table on on-demand pricing routinely execute `SELECT *` without date filters.
2. Experimental developer sandbox projects frequently leave forgotten `a2-highgpu-8g` GPU instances running over weekends, ignoring advisory Cloud Billing Budget emails.

Which **two** engineering controls directly stop both cost leaks? *(Choose two.)*

- [x] Recreate `app_events` partitioned by `event_timestamp` (day) with `--require_partition_filter=true`, clustered by `tenant_id` and `event_name`, and transition heavy analytical teams to capped BigQuery Editions autoscaling slot reservations (or `--maximum_bytes_billed` per query).
  > Correct. Partitioning + mandatory partition filters prevent accidental `180 TB` full-table scans, clustering prunes blocks within dates, and capped BigQuery Editions slot reservations (or byte caps) establish predictable hard spend ceilings.
- [x] Connect each developer sandbox project's Cloud Billing Budget threshold notifications to a Pub/Sub topic triggering a Cloud Run function that stops non-exempt GPU VMs (or disables billing on disposable sandbox projects) when 100% of budget is reached.
  > Correct. Because Cloud Billing Budgets never halt resources natively, wiring Budget Pub/Sub notifications to an automated Cloud Run remediation function enforces a programmatic hard stop on runaway sandbox GPUs.
- [ ] Keep `app_events` unpartitioned, add a `LIMIT 100` clause to every analyst's `SELECT *` query, and enable BigQuery Data Access audit logs.
  > Fails on BigQuery columnar scan mechanics: adding `LIMIT 100` to an unpartitioned, unclustered table scan **still scans and bills 100% of the `180 TB` columns** on on-demand pricing!
- [ ] Enable Cloud Storage Object Lifecycle Management on the developer sandbox projects and check the *"Enforce hard spending cap"* checkbox inside the Cloud Billing Budget UI.
  > Fails on a non-existent feature: Google Cloud Billing Budgets have **no** native *"Enforce hard spending cap"* checkbox—programmatic enforcement always requires Pub/Sub + automated action (or quota caps).
- [ ] Export the `180 TB` `app_events` table into Memorystore for Redis Cluster so analysts can run free unlimited SQL queries in memory.
  > Fails on cost and data model: keeping `180 TB` in DRAM would cost hundreds of thousands of dollars per month and Redis does not execute analytical SQL joins/aggregations.

---

## Card 6: Eliminating Surprise Archive Retrieval Fees on Shifting Media Access

A medical education platform stores `2.4 PB` of surgical training videos in Cloud Storage. Most videos are watched heavily during the first 14 days after upload and then go untouched for 8–18 months—except whenever an accreditation board announces surprise curriculum topics, causing thousands of 10-month-old videos to be streamed tens of thousands of times in a single week. Last quarter, a static Object Lifecycle Management rule (`Age > 30 days -> SetStorageClass Archive`) triggered `$48,000` in unexpected `Archive` per-GB data retrieval and early-deletion penalties. Which storage configuration eliminates surprise retrieval fees while preserving cold storage savings on untouched videos?

- [x] Enable Cloud Storage Autoclass on the bucket and remove manual storage-class transition lifecycle rules.
  > Correct. Autoclass automatically transitions untouched objects progressively from `Standard` down to `Nearline`, `Coldline`, and `Archive` based on actual last-access timestamps, promotes re-accessed videos back to `Standard` automatically, and charges **$0 retrieval fees and $0 early-deletion fees**.
- [ ] Shorten the Object Lifecycle Management rule to `Age > 7 days -> SetStorageClass Archive` and enable Dual-Region Turbo Replication.
  > Fails by worsening penalties: moving objects to `Archive` (`365-day` minimum duration, highest per-GB retrieval fee) at day 7 guarantees massive early-deletion and retrieval charges during the initial 14-day viewing window and every surprise board review.
- [ ] Keep 100% of the `2.4 PB` video library permanently in Multi-Region `Standard` storage indefinitely.
  > Fails on cold storage cost optimization: paying `Standard` rates forever on `2+ PB` of untouched 18-month-old videos wastes tens of thousands of dollars monthly compared to Autoclass cold tiering.
- [ ] Migrate the `2.4 PB` video library onto Zonal Filestore Enterprise NFS shares mounted across Cloud Run containers.
  > Fails on unit cost and scale: Filestore Enterprise costs an order of magnitude more per GB than object storage and isn't designed as a multi-petabyte CDN video origin.

---

## Card 7: Cloud Storage Dual-Region Turbo Replication Guaranteed `RPO`

When an architect enables **Turbo Replication** on a Dual-Region Cloud Storage bucket to satisfy strict disaster-recovery compliance for newly written unstructured objects, what maximum Recovery Point Objective (`RPO`) **in minutes** does Google Cloud guarantee for 100% of objects (enter the integer number of minutes)?

<input value="15|15 minutes|15 min|15m" placeholder="Enter integer minutes...">

---

## Card 8: Principal-Architect Defense — Reversing "Friday-Night Change-Freeze" Theatre With DORA & Chaos Engineering

Following two high-profile outages, a bank's VP of Operations proposes a new policy: *"Starting next month, all microservice deployments are restricted to a single bi-monthly Saturday 02:00 AM maintenance window approved by a 14-person manual Change Advisory Board (CAB), and all production fault-injection tests are permanently banned as too risky."*

Write a Principal-Architect counter-proposal grounded in **DORA research**, **Google SRE**, and **Well-Architected Operational Excellence / Reliability**. Address:
1. Why batching 2 weeks (or 2 months) of commits into massive manual Saturday releases **increases** Change Failure Rate and MTTR (blast radius, blame ambiguity, fatigued 2 AM responders) compared to small, frequent trunk-based releases via **Cloud Deploy progressive canaries (`10% -> 50% -> 100%`)** with automated SLO rollback.
2. Why replacing manual 14-person CAB meetings with **automated CI/policy-as-code gates** (`Cloud Build`, `terraform vet`, `Binary Authorization`) improves *both* governance auditability and Lead Time.
3. Why banning controlled **Game Days / Chaos fault injection** guarantees unverified DR assumptions fail during real Black Swan outages—and how bounding chaos experiments inside remaining **SLO error budget** keeps risk strictly controlled.

<textarea placeholder="Construct an executive-ready defense contrasting big-batch CAB theatre against small-batch Cloud Deploy progressive delivery, automated policy-as-code gates, and error-budget-bounded chaos game days..."></textarea>
