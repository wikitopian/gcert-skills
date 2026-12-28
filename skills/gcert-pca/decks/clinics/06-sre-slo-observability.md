## Section 6 Clinic Primer: SRE Error-Budget Math, Observability & Audit Sinks

> [!IMPORTANT]
> Keep these SRE equations and audit-routing invariants visible across Cards 2–8. Section 6 rewards **user-centric SLIs over noisy VM CPU alerts**, **internal `SLO` stricter than external `SLA`**, **multi-window error-budget burn-rate math**, **immediate rollback mitigation during live incidents**, and **Organization-level aggregated WORM / Log Analytics sinks**.

### Core SRE Error-Budget & Burn-Rate Equations

For an internal Service Level Objective $\text{SLO} \in (0, 1)$ evaluated over a rolling window $W$ (for example, $W = 30\text{ days} = 43{,}200\text{ minutes}$):

$$\text{SLI} = \frac{N_{\text{good}}}{N_{\text{valid}}}, \qquad \text{Error Budget} = 1 - \text{SLO}$$

$$\text{Allowed Downtime Minutes} = (1 - \text{SLO}) \times 43{,}200\text{ min}, \qquad \text{Allowed Bad Requests} = (1 - \text{SLO}) \times N_{\text{valid}}$$

$$\text{Burn Rate } B = \frac{\text{Observed Error Rate}}{1 - \text{SLO}}, \qquad \text{Time to Exhaust } 100\%\text{ Budget} = \frac{W}{B}$$

| Monthly `SLO` | Error Budget (`1 - SLO`) | 30-Day Budget (`Minutes`) | Fast-Burn Page (`B = 14.4`, `2%` budget in `1h`) | Slow-Burn Ticket (`B = 1.0`) |
| :--- | :--- | :--- | :--- | :--- |
| **`99.9%`** | `0.1%` (`0.001`) | `43.2 min` | Observed error rate `= 1.44%` (`50h` to zero) | Observed error rate `= 0.10%` |
| **`99.95%`** | `0.05%` (`0.0005`) | `21.6 min` | Observed error rate `= 0.72%` (`50h` to zero) | Observed error rate `= 0.05%` |
| **`99.99%`** | `0.01%` (`0.0001`) | `4.32 min` | Observed error rate `= 0.144%` (`50h` to zero) | Observed error rate `= 0.01%` |

Review the full domain index in [Section 6: Ensuring Solution and Operations Excellence](../../sections/06-operations-excellence/index.md).

---

## Card 2: Eliminating Alert Fatigue With Multi-Window Error-Budget Burn-Rate Alerts

An e-commerce API running on autoscaled GKE Autopilot pods holds a contractual external `99.9%` monthly availability SLA. Currently, the on-call SRE rotation gets woken up 18 times a week by `Pod CPU > 75% for 3 minutes` alerts during harmless background cache warmups where customer HTTP error rates stay `0.00%` and `p99` latency stays `65 ms`—yet last Tuesday, a misconfigured database connection pool returned `0%` CPU while dropping `4%` of checkout calls with HTTP `503` for 40 minutes completely undetected! How should you redesign monitoring and alerting?

- [x] Set an internal Service Monitoring request-based availability and latency SLO at `99.95%` (stricter than the `99.9%` external SLA) measured at the Global External Application Load Balancer, replace paging CPU alerts with a fast-burn (`1h`/`5m` multi-window, `14.4x` burn rate) pager alert and a slow-burn ticket alert, and demote CPU utilization to non-paging capacity dashboards.
  > Correct. Measuring Golden Signal SLIs at the load balancer directly reflects user experience, setting `SLO = 99.95% > SLA = 99.9%` gives a safety buffer before contractual breach, and multi-window burn-rate alerts page immediately on the `4%` `503` outage (`80x` burn rate!) while ignoring harmless `75%` CPU spikes.
- [ ] Set the internal Service Monitoring SLO to `99.5%` so alerts fire less often, and raise the paging GKE Pod CPU threshold from `75%` to `92%` over a 15-minute window.
  > Fails on SLA protection and symptom blind spot: an internal `99.5%` SLO breaches the `99.9%` customer contract long before alerting, and a `92%` CPU threshold still misses `0%`-CPU connection-pool starvation (`503`) outages completely.
- [ ] Configure an uptime check polling `/healthz` (which returns static `200 OK` without checking database connectivity) once every 15 minutes from a single region.
  > Fails on shallow health check and detection latency: a shallow `/healthz` endpoint returns `200 OK` even while `/checkout` throws `503` DB errors, and 15-minute polling burns almost the entire `21.6-minute` monthly `99.95%` budget before firing a single alert.
- [ ] Route all raw GKE container stdout logs to a Pub/Sub pager webhook that pages on-call whenever the word `WARN` appears more than 10 times per minute.
  > Fails on signal-to-noise ratio: paging on `WARN` log volume rather than customer-facing SLI error-budget consumption amplifies alert fatigue during benign retries.

---

## Card 3: Cloud Trace vs. Cloud Profiler for Latency & Compute Cost Regressions (Choose Two)

Following a major quarterly release across a 22-service polyglot microservice mesh on Cloud Run and GKE, two distinct production degradations emerge:
1. End-to-end `p99` latency on `GET /portfolio-summary` jumped from `110 ms` to `1,650 ms`, and teams disagree on which downstream RPC hop, serialization step, or Spanner query introduced the `1.5-second` stall.
2. The `risk-monte-carlo` Go service maintains normal `45 ms` request latency, but its steady-state GKE Autopilot vCPU and RAM bill surged `240%` under identical request volume due to suspected memory allocation churn inside one of 300 internal Go functions.

Which **two** observability tools pinpoint each root cause directly in production with minimal overhead? *(Choose two.)*

- [x] Instrument W3C TraceContext propagation across the microservices and inspect **Cloud Trace** latency waterfall distributions and latency-shift comparison reports for `GET /portfolio-summary` before vs. after the release.
  > Correct. Cloud Trace visualizes the exact multi-service RPC span waterfall and compares pre-release vs. post-release latency histograms to isolate which specific downstream call or database span added `1,540 ms`.
- [x] Enable the **Cloud Profiler** Go agent inside `risk-monte-carlo` to capture continuous low-overhead (`< 5%`) production CPU time and heap-allocation flamegraphs by package and function.
  > Correct. Cloud Profiler samples call stacks statistically in live production, rendering exact flamegraphs of which Go functions consume excess CPU cycles and allocate garbage-collected heap memory without traffic changes.
- [ ] Use **Cloud Profiler** to generate a cross-service distributed RPC network waterfall across all 22 microservices for `GET /portfolio-summary`.
  > Fails on tool capability: Cloud Profiler profiles intra-process CPU/heap usage inside individual service binaries—it does not trace single end-to-end HTTP/gRPC requests hopping across 22 network services.
- [ ] Enable synchronous line-by-line `DEBUG` payload logging across all 300 functions in `risk-monte-carlo` and export 100% of logs to BigQuery to diagnose the CPU/memory spike.
  > Fails on observer effect and cost: verbose per-function debug logging in a tight Monte Carlo loop injects severe I/O serialization overhead, distorts CPU measurements, and explodes Cloud Logging ingestion bills.
- [ ] Attach interactive `gdb` / `delve` breakpoints pausing live customer-serving production pods during peak market hours.
  > Fails on production reliability: halting live multi-threaded pods at interactive debugger breakpoints times out real customer traffic and burns the service's error budget.

---

## Card 4: Organization-Wide WORM Audit Compliance & Zero-Duplicate SQL Analytics (Choose Two)

A publicly traded brokerage firm subject to SEC Rule 17a-4 and SOX operates 65 Google Cloud projects across four business-unit Folders, with new projects created weekly via Terraform. Regulators require two guarantees:
1. All `Admin Activity`, `Policy Denied`, and enabled `Data Access` Cloud Audit Logs across **every existing and future project** must be retained unaltered for **7 years** in tamper-proof Write-Once-Read-Many (`WORM`) storage that **even an Organization Admin cannot prematurely delete or shorten**.
2. Security analysts must run ad-hoc BigQuery SQL joins across the latest 90 days of centralized operational and audit logs **without paying double ingestion/storage fees** across both Cloud Logging and separate BigQuery streaming exports.

Which **two** architectural configurations satisfy both mandates? *(Choose two.)*

- [x] Create an Organization-level Aggregated Log Sink (`--include-children`) routing audit logs into a dedicated Security Project's Cloud Storage `Archive` bucket configured with a 7-year Retention Policy permanently sealed via **Bucket Lock**, plus an IAM Deny policy guarding sink tampering.
  > Correct. An aggregated sink with `--include-children` at the Organization root automatically captures logs from all current and future child projects, while Cloud Storage `Archive` + **locked Bucket Retention Policy (`Bucket Lock`)** enforces SEC 17a-4 WORM immutability even against `Organization Admins`.
- [x] Route 90-day operational/security logs into a centralized Cloud Logging bucket upgraded to **Log Analytics** with a **Linked BigQuery Dataset**.
  > Correct. Upgrading a Cloud Logging bucket to Log Analytics and exposing a Linked BigQuery Dataset allows full BigQuery SQL joins in place with **zero duplicate BigQuery storage or streaming-ingestion charges**.
- [ ] Rely on the default `_Required` Cloud Logging bucket alone to satisfy the 7-year SEC 17a-4 audit retention requirement for `Admin Activity` and `Data Access` logs.
  > Fails on both retention duration and log scope: `_Required` retains `Admin Activity` and `System Event` logs for a fixed, non-configurable **`400 days`** (not 7 years), and `Data Access` logs never land in `_Required` (`_Default` defaults to 30 days, max 3,650 days without GCS WORM Bucket Lock certification).
- [ ] Deploy a per-project Terraform module creating local Cloud Storage buckets in each of the 65 application projects where project `Owners` manage unlocked retention policies.
  > Fails on separation of duties and WORM compliance: an application Project `Owner` can delete local sinks or remove an unlocked retention policy to cover tracks after a compromise.
- [ ] Keep 100% of logs in `_Default` **and** configure a second Organization sink streaming 100% of raw container logs via legacy `tabledata.insertAll` into standalone BigQuery tables while shortening `_Default` retention from 30 days to 1 day to save 97% of Logging costs.
  > Fails on billing mechanics: Cloud Logging charges at **ingestion** (the first 30 days of storage are free, so shortening retention to 1 day saves `$0`!), while duplicating 100% of logs into standalone BigQuery tables bills full BigQuery ingestion and storage a second time.

---

## Card 5: Cutting Cloud Logging Ingestion Costs Without Blind Spots

A media platform's Cloud Logging bill hit `$42,000/month` because GKE Ingress load-balancer health probes hit `/healthz` across 2,500 pods every 2 seconds, writing `1.2 billion` HTTP `200 OK` JSON lines per day (`28 TB/month`) to `stdout`. The SRE director refuses to edit code across 110 microservice repositories, insists that any non-`200` (`/healthz` `500`/`503`) failure logs **must still be ingested immediately** into Cloud Logging, and wants `0%` ingestion cost for healthy `200 OK` `/healthz` probes. What should you configure?

- [x] Add a Log Router Exclusion Filter on the `_Default` log sink matching `httpRequest.requestUrl="/healthz" AND httpRequest.status=200` (at `100%` exclusion).
  > Correct. Log Router Exclusion Filters drop matching `200 OK` health-check entries **before** bucket ingestion—eliminating 100% of per-GiB ingestion fees without touching application code while letting `status >= 400` `/healthz` failures flow straight into Cloud Logging unhindered.
- [ ] Schedule a Cloud Run job every 5 minutes executing `gcloud logging logs delete` on `/healthz` logs inside the `_Default` log bucket.
  > Fails on Cloud Logging billing model: ingestion charges accrue the instant a log entry passes the Log Router into a log bucket—deleting logs 5 minutes later saves `$0.00`.
- [ ] Disable the `logging.googleapis.com` API completely across the GKE service projects.
  > Fails catastrophically on observability and compliance: disabling Cloud Logging blinds SREs to real `500` errors, breaks Error Reporting, and blocks workload security troubleshooting.
- [ ] Reduce `_Default` log bucket retention from `30 days` to `1 day` in Log Storage settings.
  > Fails on cost mechanics: Google Cloud includes 30-day retention in the base per-GiB ingestion price; reducing retention below 30 days produces zero cost reduction.

---

## Card 6: Live P1 Incident Response & Error-Budget Governance

Four minutes after your checkout squad promotes release `checkout-svc:v4.8.0` to 100% of production Cloud Run traffic, your fast-burn SLO alert fires: HTTP `500` error rates spiked from `0.01%` to `22%`, burning **85% of the entire 30-day `99.9%` error budget in 15 minutes** (and pushing cumulative monthly budget consumption to `112%` before mitigation completes). A senior developer on the bridge says: *"Give me 35 minutes to enable debug tracing on `v4.8.0` in prod—I think I see a null pointer in the new promo-code parser!"* Meanwhile, Product Management asks to launch three new non-critical A/B checkout experiments tomorrow morning. As Incident Commander / Principal Architect, what action sequence follows Google SRE best practices?

- [x] Immediately roll back production Cloud Run traffic (`100%`) to the known-good `v4.7.9` revision to stop customer bleed, capture `v4.8.0` logs/traces asynchronously for a **blameless postmortem** adding automated canary verification gates, and enforce the **error-budget freeze policy** halting tomorrow's non-critical feature launches until reliability work restores the 30-day SLO.
  > Correct. Google SRE incident response prioritizes **immediate customer impact mitigation (rollback)** over live root-cause debugging, follows up with a blameless systemic postmortem (why canary checks didn't catch the regression at `10%`), and honors exhausted error budgets (`112%` burned) by pausing non-urgent feature launches in favor of reliability hardening.
- [ ] Grant the developer 35 minutes to attach live debug flags to `v4.8.0` in production so valuable failure telemetry isn't lost by rolling back too early, then resume tomorrow's A/B launches on schedule.
  > Fails on customer mitigation and error-budget governance: leaving `22%` of customers failing for 35 extra minutes (`~7.7 additional full-outage minutes`) breaches external SLAs severely, and ignoring an exhausted error budget turns SLOs into meaningless vanity charts.
- [ ] Lower the internal Service Monitoring SLO from `99.9%` to `99.0%` retroactively for the current month so tomorrow's three A/B experiments remain green under governance rules.
  > Fails on SRE integrity and SLA safety: retroactively loosening an internal SLO below the contractual customer SLA to dodge a feature freeze defeats the entire feedback loop protecting customer reliability.
- [ ] Identify the developer who authored the null-pointer commit in the public incident summary, revoke their Git commit access punitively, and require VP sign-off on every line of code going forward.
  > Fails on blameless SRE culture and DORA stability: punitive blame incentivizes hiding future defects instead of fixing systemic CI/CD canary test gaps, and manual VP code reviews cripple lead time without catching runtime edge cases.

---

## Card 7: Deterministic 30-Day Error Budget Calculation (`Minutes`)

A payment authorization API commits to an internal rolling **30-day (`43,200-minute`) availability SLO of `99.95%`**. Assuming uniform constant traffic across the month, how many **minutes** of equivalent `100%` downtime constitute the entire 30-day error budget (`(1 - 0.9995) × 43,200`)? Enter the exact decimal number of minutes.

<input value="21.6|21.6 minutes|21.6 min|21.60" placeholder="e.g., 43.2">

---

## Card 8: Principal-Architect Defense — Auditing Cloud Storage PHI Reads & Designing an Enterprise Observability Strategy

During a tabletop HIPAA audit, an external assessor asks: *"Show me the Cloud Audit Log record proving which internal service accounts read (`storage.objects.get`) patient MRI files from `gs://prod-mri-vault/` two weeks ago."* Your engineering lead opens Cloud Logging and discovers **zero `storage.objects.get` entries exist anywhere**, because nobody modified the project's default audit log configuration!

Write a Principal-Architect remediation and observability governance memo explaining:
1. Why default Cloud Audit Logs recorded `Admin Activity` (`400 days`) but recorded **zero** Cloud Storage `DATA_READ` events—and how to enable **Data Access audit logs** selectively (including `exemptedMembers` or scoped projects so high-frequency trusted internal health checks don't explode logging costs).
2. How to route those PHI Data Access logs securely via an **Organization/Folder Aggregated Sink (`--include-children`)** into both a **Bucket-Locked WORM Archive** (`6+ year` HIPAA retention) and **Google SecOps (Chronicle) / Pub/Sub SIEM** for real-time anomalous-download detection.
3. Why pairing **Security Command Center (Event Threat Detection)** with **VPC Service Controls `Policy Denied` logs** completes the detective + preventive loop.

<textarea placeholder="Explain why GCS Data Access logs are off by default (unlike Admin Activity and BigQuery Data Access), how to enable DATA_READ/DATA_WRITE with cost guardrails, and how Org Aggregated Sinks + Bucket Lock + SIEM/SCC close the HIPAA audit gap..."></textarea>
