## Case-Study Clinic: HarborLine Omnichannel Retail — Split-Screen Reference Dossier

> [!IMPORTANT]
> **Split-Screen Exam Mode**: Keep this enterprise dossier in mind (or expanded in your deck viewer) while answering Cards 2–8. Every distractor violates at least one explicit or implicit constraint below.

### Company Background
**HarborLine Omnichannel Retail** operates **2,000 physical retail stores** across North America, Europe, and APAC alongside global web and mobile commerce apps (`$11B+` annual GMV) supporting *"Buy Online, Pick Up In Store"* (BOPIS) and ship-from-store fulfillment. Black Friday / Cyber Monday (BFCM) and influencer push notifications trigger **10x checkout surges within 4 minutes**. In addition, HarborLine recently acquired a European boutique retailer whose cloud VPC uses an overlapping **`10.20.0.0/16`** IP range that cannot be renumbered for 18 months.

### Existing Technical Environment
- **Regional Inventory Databases**: Three separate regional **MySQL 8.0** clusters (`US`, `EU`, `APAC`) reconciled every 6 hours via Python CSV batch scripts—causing chronic flash-sale overselling and **$42M/year** in cancelled-order penalties.
- **2,000 Store POS Closets**: Aging Windows tower servers per store running thin-client POS registers that make synchronous WAN calls over internet IPSec VPNs to regional MySQL servers. **Any municipal ISP fiber cut freezes every store cash register for up to 6 hours.**
- **Web & Checkout Compute**: Monolithic Java/PHP clusters on fixed-size VMs whose custom golden images take **22 minutes** to boot and warm caches, causing HTTP 503 cart drops during 4-minute flash surges; zero bot defense against sneaker-drop scalpers.
- **PCI-DSS Scope**: Raw Primary Account Numbers (PANs) pass through main load balancers, Kafka topics, 18 internal microservices, and staging tables—pulling **65% of servers and engineering teams into PCI-DSS v4.0 audit scope**.
- **Storefront Search**: Keyword-only Solr index refreshed once every 24 hours via nocturnal MySQL table dumps.

### Business & Technical Requirements
1. **Single-Truth Global Inventory (`99.999%` SLA)**: Eliminate cross-region BOPIS and flash-sale overselling with strong global relational ACID consistency across continents and zero-downtime horizontal scale.
2. **6-Hour Store WAN Outage Autonomy**: Physical POS registers across all **2,000 stores** must continue scanning barcodes, applying local tax/pricing, and completing basket transactions offline for at least **6 hours** during a WAN fiber cut, reconciling cleanly when connectivity returns, with zero on-site IT truck rolls for patching.
3. **`> 90%` PCI-DSS v4.0 Scope Reduction**: Quarantine and tokenize cardholder PANs at the edge so core checkout, merchandising, and analytics teams operate completely outside the Cardholder Data Environment (CDE).
4. **4-Minute 10x BFCM Elasticity & Bot Defense**: Scale checkout compute rapidly with zero cold-start cart drops during 4-minute 10x spikes and block automated scalper bots.
5. **Real-Time Retail AI & Overlapping M&A Connectivity**: Update conversational product search and live inventory recommendations within seconds without taxing OLTP checkout CPU, and connect the acquired EU brand's overlapping `10.20.0.0/16` VPC privately without IP renumbering.

### Executive Statements
- **Nadia Al-Mansoor (COO)**: *"An online BOPIS buyer in London and an in-store shopper in Manchester cannot both buy our final unit—we need external ACID inventory consistency at 99.999% availability. Yet when a backhoe cuts a suburban mall's ISP fiber, local store registers must ring up sales offline for six hours."*
- **Henrik Lindholm (CISO)**: *"Our nine-month PCI-DSS audit freezes engineering because raw PANs touch eighteen microservices. Quarantine and tokenize cardholder data inside a locked edge boundary so 90% of our org leaves PCI scope."*
- **Tariq Vance (SVP of Digital Commerce)**: *"Push notifications spike traffic 10x in four minutes while scalper bots hammer limited drops. Give me instant warm autoscaling, edge bot mitigation, and conversational search fed by live inventory mutations."*

### Target Reference Topology

![HarborLine Omnichannel Retail Target Architecture](skill://gcert-pca/images/case-omnichannel-retail-pos.webp)

---

### Question 1 — Global ACID Inventory Ledger Eliminating $42M Overselling

HarborLine must replace its three batch-reconciled regional MySQL clusters with a single authoritative global inventory and order ledger supporting relational SQL joins, multi-row ACID SKU reservations across North America, Europe, and APAC, horizontal write scaling during BFCM 10x surges, and Nadia Al-Mansoor's **99.999% availability SLA**. Which database architecture satisfies every constraint?

- [x] Migrate the global inventory and order ledger to **Cloud Spanner** deployed in a **multi-region instance configuration** using interleaved order/line-item tables.
  > Correct: Cloud Spanner in a multi-region configuration uses TrueTime to deliver external ACID consistency across continents, scales reads and writes horizontally without manual application sharding, preserves relational SQL semantics, and backs workloads with a 99.999% availability SLA.
- [ ] Deploy **Cloud SQL Enterprise Plus for MySQL** in `us-central1` with cross-region read replicas in `europe-west1` and `asia-northeast1`, routing local regional writes to the nearest read replica.
  > Fails two constraints: Cloud SQL read replicas are strictly read-only (all global writes must still funnel to a single regional primary), and cross-region promotion is asynchronous—failing both multi-continent active write scaling and the 99.999% global multi-region SLA.
- [ ] Migrate inventory counts and multi-item shopping cart orders into **Cloud Bigtable** replicated across three global clusters with eventual-consistency routing profiles.
  > Fails core business constraint: Cloud Bigtable uses eventual cross-cluster replication and lacks multi-row relational ACID transactions, meaning concurrent London and Manchester purchases during flash drops would still oversell out-of-stock SKUs.
- [ ] Deploy three independent **AlloyDB for PostgreSQL** clusters in US, EU, and APAC and synchronize SKU decrements every 5 minutes using Datastream and Cloud Composer.
  > Fails core business constraint: Multi-master conflict windows over 5-minute batch intervals perpetuate the exact flash-sale split-brain overselling problem during 4-minute 10x push-notification drops.

---

### Question 2 — 2,000-Store POS Checkout Autonomy During 6-Hour WAN Fiber Cuts

Municipal fiber cuts regularly sever internet connectivity at individual HarborLine mall storefronts for up to **6 hours**. Nadia Al-Mansoor requires all **2,000 stores** to continue local barcode lookup, basket pricing, and POS receipt completion during a total store WAN blackout—while centrally managing OS and container patches from corporate headquarters without sending IT technicians to retail closets. Which edge architecture meets every constraint?

- [x] Deploy compact HA **Google Distributed Cloud (GDC) Connected** (or GKE Enterprise Fleet-registered edge Kubernetes) nodes in each store closet running a local read-cached SKU catalog and durable offline POS transaction ledger that queues offline sales locally and reconciles asynchronously via **Pub/Sub** when WAN connectivity returns, governed centrally via **Config Sync / Policy Controller**.
  > Correct: Local fleet-managed Kubernetes edge nodes execute POS pricing and persist encrypted local transactions during a 6-hour complete WAN blackout, sync deterministically via Pub/Sub on reconnect, and receive zero-touch GitOps updates across all 2,000 closets via GKE Enterprise Fleet management.
- [ ] Replace the store Windows towers with Chromebooks running a Progressive Web App pointing directly over public internet HTTPS to **Cloud Run** microservices in the nearest Google Cloud region.
  > Fails offline constraint: Without a local in-store transactional edge cache/broker shared across a store's registers and payment terminals, a 6-hour store WAN cut breaks multi-register local basket coordination and inventory visibility across the store floor.
- [ ] Order **Dedicated Interconnect** `10 Gbps` circuits across two metropolitan Edge Availability Domains to each of HarborLine's 2,000 physical mall storefronts.
  > Fails physical and financial reality: Dedicated Interconnect requires physical colocation cross-connects at Google peering facilities—not 2,000 suburban shopping malls—and would cost hundreds of millions of dollars while still sharing last-mile mall conduit trench risk.
- [ ] Deploy **Google Cloud VMware Engine (GCVE)** inside three regional Google Cloud data centers and connect each store's POS registers via **HA VPN** over a single store ISP broadband modem.
  > Fails SPOF constraint: HA VPN still rides over the store's physical last-mile fiber; when a construction backhoe severs that conduit outside the mall, both VPN tunnels drop simultaneously and GCVE in the cloud is unreachable.

---

### Question 3 — Shrinking PCI-DSS v4.0 Scope Across 90% of Engineering Teams (Choose two)

Henrik Lindholm (CISO) wants to reduce HarborLine's **PCI-DSS v4.0** Cardholder Data Environment (CDE) footprint by **over 90%**, ensuring that cart, order, Spanner inventory, and BigQuery analytics systems never process or store raw Primary Account Numbers (PANs). Which **two** architectural controls should you combine? *(Choose two.)*

- [x] Create a dedicated **PCI-DSS Folder** containing an isolated payment-capture project protected by a **VPC Service Controls** perimeter, dedicated network/firewall boundaries, Organization Policy guardrails, and Cloud HSM/CMEK encryption—accessible solely to the vetted payments security team.
  > Correct: Isolating card capture inside a dedicated folder/project with hard VPC-SC, IAM, and network segmentation establishes an auditable QSA boundary separating the CDE from the remaining 90%+ of HarborLine's cloud projects.
- [x] Intercept payment submissions at the isolated PCI edge service (or hosted payment iframe) and immediately apply **Sensitive Data Protection (or payment vault) format-preserving cryptographic tokenization**, passing only surrogate tokens downstream to Cloud Run checkout, Cloud Spanner, and BigQuery.
  > Correct: Replacing raw PANs with non-reversible surrogate tokens before traffic ever reaches cart, order, or analytics services removes those 18 downstream microservices and BigQuery warehouses from PCI-DSS CDE scope.
- [ ] Place PCI payment microservices and non-PCI merchandising microservices inside the same Shared VPC subnet and rely purely on Kubernetes Namespace labels to separate CDE traffic.
  > Fails QSA compliance boundary: Sharing a flat L3 subnet and shared cluster worker nodes without hard network/host/perimeter isolation typically pulls co-resident namespaces and cluster admins straight back into PCI-DSS audit scope.
- [ ] Stream raw PANs into BigQuery first and apply a scheduled hourly SQL `SHA256(pan)` update query while restricting the raw staging table with IAM `roles/bigquery.dataViewer`.
  > Fails two constraints: Raw PANs landing inside BigQuery immediately drag the entire data warehouse project into PCI-DSS CDE scope, and unsalted `SHA256` over a low-entropy 16-digit Luhn card space is trivially reversible via rainbow tables.
- [ ] Grant all 400 HarborLine application developers `roles/iam.serviceAccountTokenCreator` on the PCI payment service account so they can debug checkout issues rapidly during BFCM.
  > Fails constraint: Granting 400 developers impersonation rights into CDE credentials pulls the entire engineering organization back into PCI-DSS personnel, MFA, and access-review audit scope.

---

### Question 4 — Real-Time Spanner Inventory Mutations to Storefront Search & Analytics

Tariq Vance wants HarborLine's storefront product search and conversational shopping assistant to reflect live SKU sellouts and price markdowns within **seconds**—rather than 24 hours—without running heavy analytical or polling queries that compete with transactional BFCM checkout writes on Cloud Spanner. Which pipeline design meets every requirement?

- [x] Enable **Cloud Spanner Change Streams** on the inventory and catalog tables, process mutations continuously via **Dataflow**, and stream real-time updates into **Vertex AI Search for commerce** and **BigQuery**.
  > Correct: Cloud Spanner Change Streams emit committed row-level inserts/updates/deletes asynchronously with minimal OLTP overhead; Dataflow scales horizontally to stream live stock mutations into Vertex AI Search for commerce (conversational/vector retail search) and BigQuery within seconds.
- [ ] Deploy a Cloud Scheduler job triggering a Cloud Run service every 5 seconds to execute `SELECT * FROM global_inventory WHERE last_updated > @checkpoint` directly against the primary Cloud Spanner leader splits.
  > Fails performance constraint: High-frequency polling scans across millions of rapidly mutating SKUs during BFCM 10x checkout spikes consume transactional Spanner CPU and risk clock-skew/transaction-commit watermark misses.
- [ ] Configure BigQuery federated queries (`EXTERNAL_QUERY`) directly from the public mobile storefront search bar against the live Cloud Spanner checkout database on every customer keystroke.
  > Fails latency, scale, and isolation constraints: BigQuery `EXTERNAL_QUERY` is designed for ad-hoc analytical federation—not hundreds of thousands of sub-100ms customer storefront search keystrokes per second—and hammers transactional Spanner nodes directly.
- [ ] Schedule nightly Cloud Spanner Avro exports to Cloud Storage at 02:00 UTC and rebuild a self-managed Solr cluster on Compute Engine VMs.
  > Fails business constraint: Nightly exports preserve the exact 24-hour stale-inventory lag causing out-of-stock recommendations and add unmanaged VM search infrastructure toil.

---

### Question 5 — Surviving 4-Minute 10x BFCM Surges & Sneaker-Drop Scalper Bots (Choose two)

When an influencer push notification fires, HarborLine's digital traffic jumps **10x in under 4 minutes**, accompanied by distributed credential-stuffing and automated scalper bots targeting limited-edition drops. Previously, 22-minute VM boot times caused massive HTTP 503 cart drops. Which **two** architectural components should you deploy together? *(Choose two.)*

- [x] Front all web and mobile APIs with a **Global External Application Load Balancer** configured with **Cloud CDN** for cacheable catalog responses and **Google Cloud Armor** adaptive DDoS, rate-limiting, and bot-management rules.
  > Correct: Terminating Anycast HTTPS at Google edge POPs offloads cacheable catalog bursts via Cloud CDN and drops automated scalper bots and L7 floods via Cloud Armor *before* malicious requests reach HarborLine's checkout compute or Spanner database.
- [x] Run stateless containerized cart and checkout APIs on **Cloud Run** configured with pre-warmed **`min-instances`** (and tuned container concurrency) so baseline capacity responds with zero cold starts while horizontal instances scale out in seconds during 4-minute 10x spikes.
  > Correct: Cloud Run spins up lightweight container instances in seconds rather than 22-minute VM golden-image boots, and setting `min-instances` keeps baseline containers warm to prevent initial cold-start cart latency when push notifications land.
- [ ] Keep the 22-minute Packer VM golden-image architecture on a Compute Engine Managed Instance Group and set the CPU autoscaler target threshold from `80%` down to `65%`.
  > Fails time-constant constraint: Lowering a reactive CPU threshold from 80% to 65% cannot overcome a 22-minute VM boot + JVM warm-up delay when traffic explodes 10x inside 4 minutes.
- [ ] Replace the HTTP(S) ingress tier with a **Regional External Passthrough Network Load Balancer** pointing directly to GKE pod IPs to shave TLS proxy hops.
  > Fails security and edge constraints: Passthrough L4 Network Load Balancers do not terminate HTTPS at global edge POPs and cannot attach Cloud CDN or Cloud Armor L7 WAF/bot-management policies.
- [ ] Queue every live interactive customer "View Cart" HTTP `GET` request inside a batch Cloud Composer (Apache Airflow) DAG scheduled every 5 minutes.
  > Fails interactive UX constraint: Cloud Composer is an asynchronous workflow orchestrator for data/ETL pipelines—never an interactive sub-second e-commerce checkout request server.

---

### Question 6 — Integrating the Acquired European Brand Across Overlapping `10.20.0.0/16` CIDRs

HarborLine must give its newly acquired European boutique subsidiary private, low-latency access from the subsidiary's GCP VPC (`10.20.0.0/16`) to HarborLine's internal regional Wholesale Order API hosted in HarborLine's Shared VPC—which also allocates **`10.20.0.0/16`** in `europe-west1`. Neither organization can renumber subnets for 18 months, and Henrik Lindholm prohibits traversing the public internet or granting bidirectional full-network reachability. Which connectivity design works immediately?

- [x] Front HarborLine's Wholesale Order API with an Internal Application Load Balancer published via a **Private Service Connect (PSC) service attachment**, and create a **Private Service Connect endpoint** inside the acquired subsidiary's VPC using an unused local IP.
  > Correct: Private Service Connect performs unidirectional producer/consumer NAT across overlapping RFC 1918 CIDRs (`10.20.0.0/16` on both sides) without IP renumbering, exposes only the single published service rather than the whole VPC, and keeps all traffic strictly on Google's private Andromeda network.
- [ ] Establish **VPC Network Peering** between HarborLine's Shared VPC host project and the acquired European subsidiary's VPC with custom route export enabled.
  > Fails Google Cloud networking invariant: VPC Network Peering explicitly rejects peering creation or subnet expansion whenever any peered subnet CIDR ranges overlap (`10.20.0.0/16`).
- [ ] Attach the acquired subsidiary's project directly as a Service Project to HarborLine's Shared VPC while keeping the subsidiary's existing `10.20.0.0/16` VPC bridged via Cloud Router.
  > Fails networking and security constraints: Bridging two VPCs with identical `10.20.0.0/16` space via Cloud Router/HA VPN creates ambiguous routing collisions, and full Shared VPC attachment violates the unidirectional service-only trust boundary for an unintegrated M&A acquisition.
- [ ] Expose the Wholesale Order API on a public External Passthrough Network Load Balancer and allowlist the acquired subsidiary's Cloud NAT public egress IPs in VPC firewall rules.
  > Fails security constraint: Exposing an internal wholesale API on a public IP directly violates the CISO's prohibition against traversing public internet addressing.

---

### Question 7 — Principal-Architect Trade-Off Defense: CAP Theorem at the Disconnected Store Edge

During an executive review, Nadia Al-Mansoor (COO) asks a classic distributed-systems question:

*"You promised me **Cloud Spanner** external ACID consistency so we never oversell our last cashmere coat online—AND you promised me that a Manchester store whose WAN fiber is cut for **6 hours** can keep ringing up physical sales offline. Suppose Store #142 in Manchester has `1` physical coat left on the rack while its WAN is severed: an online BOPIS customer buys it against Cloud Spanner, and ten minutes later an in-store shopper walks up to the offline Manchester cash register with that physical coat in their hands. How does our architecture resolve that CAP theorem conflict without freezing the physical register or corrupting Cloud Spanner?"*

Write a Principal-Consultant response explaining the CAP theorem trade-off during a network partition (`P`), why **Availability (`A`)** must win at the physical POS register while **Consistency (`C`)** governs digital reservations, and the concrete business/technical compensating controls (e.g., store safety-stock buffers / heartbeat lease expiry disabling BOPIS on unreachable stores + deterministic idempotent Pub/Sub/Dataflow conflict reconciliation upon reconnect).

<textarea placeholder="Explain the CAP theorem partition behavior, heartbeat-driven BOPIS safety-stock fencing when a store edge node stops heartbeating, why in-hand physical sales always commit locally, and idempotent post-partition ledger reconciliation..."></textarea>
