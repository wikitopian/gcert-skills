## PCA Trailhead Placement Diagnostic — Six-Domain Blueprint & Orientation

> [!NOTE]
> **Diagnostic Purpose**: This 20-card placement deck sweeps all six sections of the **Google Cloud Professional Cloud Architect (PCA)** blueprint using multi-constraint architecture scenarios, topology readings, deterministic CLI/policy checks, and an executive trade-off synthesis prompt.

### Blueprint Coverage Map

| PCA Exam Section | Blueprint Weight | Diagnostic Cards | Core Architectural Focus |
| :--- | :--- | :--- | :--- |
| **1. Designing and Planning a Cloud Solution Architecture** | `~25%` | Cards 2, 3, 4, 5 | Well-Architected trade-offs, GCVE/compute migration, database selection, lakehouse/GenAI, RPO/RTO |
| **2. Managing and Provisioning Infrastructure** | `~17.5%` | Cards 6, 7, 8, 17 | Private Service Connect overlapping CIDRs, GKE Autopilot + Sandbox, global load balancers, 99.99% Interconnect |
| **3. Designing for Security and Compliance** | `~17.5%` | Cards 9, 10, 11, 18 | VPC Service Controls, Workload Identity Federation, IAM Deny guardrails, Cloud EKM, Org Policy constraints |
| **4. Analyzing and Optimizing Processes** | `~15%` | Cards 12, 13 | FinOps CUDs vs. Spot Batch, cost-optimized cold/pilot-light DR vs. active-active hot topologies |
| **5. Managing Implementation** | `~12.5%` | Cards 14, 15, 19 | Binary Authorization + Cloud Deploy canaries, Apigee vs. API Gateway, zero-key `gcloud` impersonation |
| **6. Ensuring Solution and Operations Excellence** | `~12.5%` | Cards 16, 20 | Multi-window SLO burn-rate alerting, error-budget governance, and full-stack Principal-Architect synthesis |

### Well-Architected Trade-Off Lens

Every PCA question includes a **binding tie-breaker constraint** (*"while minimizing operational overhead"*, *"without renumbering overlapping subnets"*, *"preventing API exfiltration via stolen tokens"*, *"under a hard 6-month lease deadline"*). Always eliminate options that solve the functional workload while violating the operational, compliance, or FinOps qualifier.

![Well-Architected Framework Six Pillars](skill://gcert-pca/images/well-architected-pillars.webp)

---

### Diagnostic 1 (Section 1) — Urgent vSphere Data Center Exit Without Application Refactoring

A regional insurance carrier must vacate its colocation facility within **5 months** before lease termination penalties trigger. The workload consists of **380 VMware vSphere 7.0 VMs** running legacy Windows/Linux COTS underwriting software tied to static Layer-2 IP addresses, vSAN storage policies, and third-party NSX micro-segmentation rules. The infrastructure team cannot modify application source code or re-IP guest operating systems prior to exit. Which migration path meets the deadline with lowest risk?

![Compute Selection Matrix](skill://gcert-pca/images/compute-selection-matrix.webp)

- [x] Provision a private cloud in **Google Cloud VMware Engine (GCVE)** connected over Cloud Interconnect and use **VMware HCX** to live-migrate (`vMotion`) the vSphere VMs while stretching Layer-2 subnets during cutover.
  > Correct: GCVE provides native first-party vSphere, vCenter, vSAN, and NSX-T infrastructure on dedicated bare-metal Google Cloud hardware, allowing HCX Layer-2 stretched live migration with zero guest refactoring or IP changes inside the 5-month deadline.
- [ ] Containerize all 380 legacy Windows and Linux COTS VMs using Migrate to Containers and deploy them onto a multi-zone **GKE Autopilot** cluster.
  > Fails technical and schedule constraints: Legacy kernel-dependent COTS applications and NSX Layer-2 static IP dependencies often cannot be auto-containerized cleanly without code/config refactoring, endangering the hard 5-month colocation deadline.
- [ ] Convert all VMDK disks into Compute Engine custom images and deploy stateless **Compute Engine Managed Instance Groups** behind an Internal Application Load Balancer.
  > Fails stateful COTS constraint: Stateful legacy underwriting VMs requiring static Layer-2 IPs and vSAN/NSX policies cannot run as ephemeral autoscaled MIG instances without re-architecting persistence and networking.
- [ ] Refactor the underwriting business logic into event-driven **Cloud Run** services communicating over Pub/Sub and Cloud SQL.
  > Fails explicit constraint: Full serverless re-architecture violates the zero-code-modification constraint and cannot finish safely across 380 COTS VMs in 5 months.

---

### Diagnostic 2 (Section 1) — High-Throughput PostgreSQL + Operational HTAP & Vector RAG

A B2B SaaS logistics provider is migrating an overburdened `14 TB` self-managed **PostgreSQL 15** database to Google Cloud. Their platform requires **100% PostgreSQL wire and SQL compatibility**, a **99.99% regional availability SLA inclusive of planned maintenance**, real-time analytical inventory aggregations over live transactional data without impacting OLTP checkout latency, and sub-50ms `pgvector` similarity queries for an AI shipment-exception assistant. All customers and operations reside strictly in North America. Which managed database fits best?

![Database Decision Topology](skill://gcert-pca/images/database-decision-topology.webp)

- [x] **AlloyDB for PostgreSQL** configured with a Regional High-Availability primary instance, read pool nodes, and the built-in **AlloyDB columnar engine** + `pgvector` (`scann` index).
  > Correct: AlloyDB delivers full PostgreSQL 15 compatibility, a 99.99% availability SLA (inclusive of maintenance), an in-memory columnar engine accelerating real-time HTAP analytical queries up to 100x without ETL lag, and accelerated vector indexing for enterprise AI workloads.
- [ ] **Cloud Spanner** in a multi-region `nam-eur-asia1` configuration using the GoogleSQL dialect.
  > Fails compatibility and cost/scope constraints: GoogleSQL requires rewriting PostgreSQL 15 extensions/stored procedures, and paying for a tri-continent multi-region Spanner topology wastes budget when all workloads reside in North America.
- [ ] **Cloud Bigtable** with SSD storage nodes and single-row transactions enabled in `us-central1`.
  > Fails relational SQL constraint: Bigtable is a NoSQL wide-column key-value store lacking PostgreSQL SQL compatibility, multi-row ACID joins, and `pgvector` relational queries.
- [ ] **Cloud SQL Enterprise edition** (single-zone configuration) paired with nightly CSV exports to Cloud Storage.
  > Fails availability and HTAP constraints: Single-zone Cloud SQL Enterprise lacks a 99.99% HA SLA, incurs downtime during maintenance windows, and nightly CSV exports fail the real-time operational analytics requirement.

---

### Diagnostic 3 (Section 1) — Real-Time Lakehouse CDC & Grounded Enterprise GenAI (Choose two)

A healthcare equipment manufacturer wants to stream live order changes from an on-premises Oracle database into an open-format analytics lakehouse on Google Cloud while launching an internal **Gemini**-powered field-engineer assistant grounded strictly on 400,000 private PDF repair manuals in Cloud Storage—with **zero model weight fine-tuning** and strict respect for document-level employee IAM/ACL permissions. Which **two** architectural components should you combine? *(Choose two.)*

![Streaming Lakehouse and GenAI Pipeline](skill://gcert-pca/images/streaming-lakehouse-genai.webp)

- [x] Use **Datastream** for serverless Change Data Capture (CDC) from Oracle, processed via **Dataflow** into **BigQuery / BigLake** tables governed by **Dataplex**.
  > Correct: Datastream natively captures low-impact log-based CDC from Oracle without custom agents on database tables, streaming seamlessly through Dataflow into Dataplex-governed BigQuery/BigLake analytics tables.
- [x] Index the 400,000 Cloud Storage PDF repair manuals using **Vertex AI Search** (with data-store ACL enforcement enabled) to ground **Vertex AI Gemini** responses with verifiable source citations.
  > Correct: Vertex AI Search provides turnkey chunking, embedding, hybrid retrieval, citations, and enterprise document-ACL filtering for Gemini RAG grounding—eliminating the cost and staleness of pre-training or fine-tuning LLM weights.
- [ ] Fine-tune Gemini Pro weights weekly on all 400,000 PDF manuals and grant every field technician access to the single fine-tuned model endpoint.
  > Fails security and grounding constraints: Fine-tuning bakes sensitive knowledge indiscriminately into model weights (making per-document employee ACL enforcement impossible) and teaches style/tone rather than deterministic, cited fact retrieval.
- [ ] Schedule hourly `sqlplus` full-table CSV dumps over FTP from the primary Oracle database into a local Compute Engine MySQL instance.
  > Fails real-time CDC and operational overhead constraints: Hourly full-table dumps hammer production Oracle I/O and fail real-time streaming analytics.
- [ ] Store the 400,000 binary PDF manuals inside **Cloud Bigtable** cells and scan them with regex filters on every technician chat prompt.
  > Fails workload-fit constraint: Bigtable is for structured wide-column key-value/time-series access, not unstructured PDF chunking or semantic vector RAG retrieval.

---

### Diagnostic 4 (Section 1) — Translating `RPO = 0` & `< 60s RTO` Across Regional Failures

A global digital payments processor mandates **`RPO = 0` (zero committed transaction data loss)** and **`RTO < 60 seconds`** even if an entire Google Cloud region suffers a total outage. Their stateless payment validation API is containerized, and their ledger requires strict relational ACID transactions. Which architecture satisfies both resilience SLIs?

- [x] Deploy the containerized API active-active across multiple regions on **Cloud Run** behind a **Global External Application Load Balancer**, persisting transactions in a **multi-region Cloud Spanner** instance.
  > Correct: Multi-region Cloud Spanner replicates commits synchronously across regions via Paxos quorums (`RPO = 0` on regional loss, `99.999%` SLA), while the Global External Application Load Balancer automatically drains traffic away from an unhealthy Cloud Run region in seconds (`RTO < 60s`).
- [ ] Deploy **Cloud Run** in `us-central1` backed by **Cloud SQL Enterprise Plus** regional HA (`us-central1-a` and `us-central1-b`) with asynchronous cross-region read replica promotion in `us-east1`.
  > Fails `RPO = 0` regional outage constraint: While Cloud SQL regional HA achieves `RPO = 0` across zones *within* one region, cross-region replication to `us-east1` is **asynchronous**, risking loss of recently committed in-flight transactions during a sudden full-region outage.
- [ ] Run a **GKE Autopilot** cluster in `europe-west1` with hourly persistent-disk snapshots copied to `europe-west4` and Terraform scripts ready to provision a replacement cluster via Cloud Build.
  > Fails both SLIs: Hourly snapshots yield up to a `60-minute RPO` (violating `RPO = 0`), and cold cluster provisioning breaches `< 60s RTO`.
- [ ] Deploy active-active **Compute Engine MIGs** in two regions writing concurrently to two independent **Firestore** regional databases reconciled nightly by Dataflow.
  > Fails relational ACID and `RPO = 0` consistency constraints: Writing concurrently to two independent regional databases with nightly batch reconciliation causes conflicting split-brain payment ledgers.

---

### Diagnostic 5 (Section 2) — Private Service Exposure Across Overlapping M&A CIDRs

Following a corporate merger, Subsidiary B's workload VPC (`10.10.0.0/16`) needs low-latency, private, unidirectional access to an internal gRPC Risk Scoring API hosted in Parent Corp's Shared VPC—which also uses **`10.10.0.0/16`**. Corporate security forbids public internet routing, transitive network reachability, or IP renumbering. Which networking design resolves the conflict cleanly?

![Shared VPC and Private Service Connect Hub-and-Spoke](skill://gcert-pca/images/shared-vpc-psc-hub-spoke.webp)

- [x] Place Parent Corp's gRPC Risk Scoring API behind an Internal Application (or Regional Internal Proxy Network) Load Balancer published via a **Private Service Connect (PSC) service attachment**, and provision a **Private Service Connect endpoint** inside Subsidiary B's VPC.
  > Correct: Private Service Connect performs service-oriented NAT across overlapping `10.10.0.0/16` CIDRs without renumbering, enforces unidirectional consumer-to-producer initiation, and prevents transitive full-mesh network exposure.
- [ ] Configure **VPC Network Peering** between Parent Corp's Shared VPC and Subsidiary B's VPC and filter traffic with restrictive VPC firewall ingress tags.
  > Fails hard GCP platform invariant: VPC Network Peering refuses to peer two VPC networks containing overlapping subnet CIDR ranges (`10.10.0.0/16`).
- [ ] Deploy **HA VPN** with dynamic BGP Cloud Routers directly connecting Parent Corp's `10.10.0.0/16` subnet and Subsidiary B's `10.10.0.0/16` subnet without NAT.
  > Fails IP routing fundamentals: Advertising identical `10.10.0.0/16` BGP prefixes across both ends of an un-NATed VPN creates ambiguous local route shadowing so packets never traverse the tunnel correctly.
- [ ] Publish the Risk Scoring API on an External Application Load Balancer without authentication and restrict access solely by obscurity of a random DNS hostname.
  > Fails security mandate: Traverses public IPs and relies on security-by-obscurity rather than private authenticated connectivity.

---

### Diagnostic 6 (Section 2) — Untrusted Multi-Tenant Code Execution on Kubernetes (Choose two)

An educational coding SaaS platform runs student-submitted, untrusted Python and C++ container workloads inside Kubernetes pods. The platform team wants **minimal cluster/node operational overhead** while enforcing **strong kernel-level syscall isolation** so a container escape exploit inside a student pod cannot compromise the underlying host Linux kernel or neighboring tenant pods. Which **two** configurations should they combine? *(Choose two.)*

- [x] Provision the workload cluster using **GKE Autopilot** so Google Cloud manages control-plane scaling, worker node provisioning, and automated node security patching.
  > Correct: GKE Autopilot eliminates manual node pool sizing and OS patching toil while applying hardened cluster defaults out of the box.
- [x] Configure the untrusted student pod specs with `runtimeClassName: gvisor` to execute student containers inside **GKE Sandbox**.
  > Correct: GKE Sandbox (`gVisor`) interposes a user-space application kernel between the container and the host Linux kernel, blocking direct host-kernel syscall exploitation by untrusted multi-tenant code.
- [ ] Enable `privileged: true` and `hostNetwork: true` inside the student Pod `securityContext` so student C++ programs have faster raw socket throughput.
  > Fails security boundary catastrophically: Privileged pods with host networking grant direct root access to the underlying worker node kernel and network namespace, enabling trivial tenant breakout.
- [ ] Deploy self-managed Kubernetes via `kubeadm` on nested-virtualization Compute Engine bare-metal instances and patch kernels manually once per quarter.
  > Fails operational overhead constraint: Self-managed `kubeadm` clusters maximize operational toil and leave 90-day kernel vulnerability windows open.
- [ ] Rely solely on Kubernetes `NetworkPolicy` ingress rules without container runtime sandboxing to prevent host-kernel syscall exploits.
  > Fails threat model: `NetworkPolicy` restricts L3/L4 pod-to-pod packet flows, offering zero protection against local Linux kernel privilege-escalation syscalls from inside a running container.

---

### Diagnostic 7 (Section 2) — Global Non-HTTP TCP Load Balancing with Edge TLS Offload

A financial market-data vendor serves a proprietary binary **TCP/TLS protocol on port `9443` (non-HTTP)** to trading clients across New York, London, and Singapore. They need a **single global Anycast IPv4/IPv6 VIP**, TLS termination at Google edge Points of Presence (POPs) closest to clients, and automatic intelligent routing to the closest healthy regional Compute Engine MIG backend. Which Google Cloud load balancer should you choose?

![Global Load Balancing and Edge Security](skill://gcert-pca/images/global-load-balancing-armor.webp)

- [x] **Global External Proxy Network Load Balancer** (TCP/SSL proxy architecture in Premium Network Service Tier).
  > Correct: The Global External Proxy Network Load Balancer supports non-HTTP TCP/TLS workloads on a single global Anycast IP in Premium Tier, terminates TLS at Google edge POPs, and routes connections globally to the nearest healthy regional backend MIG.
- [ ] **Global External Application Load Balancer** with Cloud CDN enabled.
  > Fails protocol constraint: Application Load Balancers operate strictly at Layer 7 for HTTP, HTTPS, HTTP/2, HTTP/3, and WebSockets/gRPC—they cannot proxy arbitrary proprietary non-HTTP binary TCP protocols on custom ports.
- [ ] **Regional External Passthrough Network Load Balancer** deployed independently in `us-east4` only.
  > Fails three constraints: Passthrough Network Load Balancers are regional (no single global Anycast VIP or automatic cross-continent failover) and pass packets straight through without terminating TLS at Google edge POPs.
- [ ] **Cross-Region Internal Application Load Balancer** with Private Google Access.
  > Fails both external client access and protocol constraints: Internal Application Load Balancers serve RFC 1918 internal VPC clients over Layer-7 HTTP(S), not external internet clients over non-HTTP TCP.

---

### Diagnostic 8 (Section 3) — Zero-Key External CI/CD & Stolen-Token Exfiltration Perimeter (Choose two)

An enterprise security team uncovered two high-severity audit findings: (1) developers exported long-lived IAM Service Account JSON keys into external GitHub Actions repositories to deploy Terraform and containers, and (2) an insider test proved that a valid developer OAuth token copied onto a home laptop could extract sensitive BigQuery customer tables into an external personal GCP project. Which **two** remediations eliminate both root causes? *(Choose two.)*

![VPC Service Controls and KMS Defense-in-Depth](skill://gcert-pca/images/vpc-service-controls-kms.webp)

- [x] Replace all exported JSON keys with **Workload Identity Federation**, configuring an OIDC Workload Identity Pool and Provider trusting the organization's specific GitHub repository/workflow claims to exchange short-lived federated tokens.
  > Correct: Workload Identity Federation lets external GitHub Actions workflows authenticate directly via OIDC token exchange with zero downloadable long-lived service account JSON keys to leak or rotate.
- [x] Enclose the production BigQuery and Cloud Storage projects inside a **VPC Service Controls** security perimeter gated by **Access Context Manager** corporate device and IP access levels.
  > Correct: VPC Service Controls blocks data-plane API calls (`bigquery.googleapis.com`, `storage.googleapis.com`) originating outside trusted Access Context Manager contexts or attempting cross-perimeter copies into external personal GCP projects—even when presented with valid IAM credentials.
- [ ] Store the exported IAM Service Account JSON keys in base64 format inside GitHub repository variables and rotate them manually every 180 days.
  > Fails zero-trust credential best practice: Base64 is encoding (not security), and 180-day static JSON keys remain extractable bearer credentials if CI runners or repos are compromised.
- [ ] Remove public IP addresses from all Compute Engine VMs while leaving BigQuery projects outside any VPC Service Controls perimeter.
  > Fails Finding #2: BigQuery is a public-endpoint Google-managed API; removing VM public IPs does nothing to stop an attacker on a home laptop from running `bq extract` using a stolen developer OAuth token.
- [ ] Grant GitHub Actions runners `roles/owner` via a shared Google Workspace user password protected by SMS 2-step verification.
  > Fails automation and least-privilege principles: Shared human user credentials with `roles/owner` violate non-repudiation, break headless CI automation, and massively over-privilege deployment pipelines.

---

### Diagnostic 9 (Section 3) — Overriding Inherited IAM Allow Permissions Across an Organization

At a regulated wealth-management firm, historical IAM bindings at the **Organization** node grant a broad Platform Engineering group `roles/storage.admin`. Compliance auditors require an immediate, non-bypassable guardrail ensuring that **nobody—not even principals inheriting `roles/storage.admin` or `roles/owner` from the Organization or Folder nodes—can delete objects (`storage.objects.delete`)** inside tagged compliance buckets, *except* one dedicated Compliance Lifecycle Service Account. Which IAM mechanism enforces this deterministically?

![Resource Hierarchy and IAM Governance](skill://gcert-pca/images/resource-hierarchy-iam.webp)

- [x] Attach an **IAM Deny Policy** at the Organization (or Production Compliance Folder) node denying `storage.googleapis.com/objects.delete` to `principalSet://goog/public:all` with an `exceptionPrincipals` entry for the Compliance Lifecycle Service Account (scoped optionally via resource tags).
  > Correct: In Google Cloud IAM policy evaluation, **IAM Deny policies are evaluated before IAM Allow policies and always override Allow grants**, regardless of whether a principal holds `roles/owner` or inherits `roles/storage.admin` from a parent node.
- [ ] Edit the child compliance project's **IAM Allow Policy** to omit the Platform Engineering group from the project-level policy bindings.
  > Fails Google Cloud IAM inheritance rule: IAM Allow policies are **additive (union)** down the resource hierarchy; omitting a group at the child project level cannot revoke `roles/storage.admin` inherited from the parent Organization node.
- [ ] Attach a VPC firewall egress deny rule on port `443` inside the compliance project's default VPC network.
  > Fails control plane scope: `storage.objects.delete` is an authenticated Google Cloud Storage API call that can be issued from Cloud Shell or corporate workstations completely outside the project's VPC network.
- [ ] Add an IAM Condition on a new project-level `roles/storage.objectViewer` binding for the Platform Engineering group.
  > Fails additive union rule: Adding a more restrictive conditional Allow binding alongside an unconditional inherited `roles/storage.admin` Allow binding still evaluates to **Allowed** via union semantics.

---

### Diagnostic 10 (Section 3) — Sovereign External Encryption Key Custody Outside Google Cloud

A European central-bank clearing subsidiary is migrating analytical workloads to Google Cloud `europe-west3` (Frankfurt). Their national banking regulator mandates that cryptographic key material protecting sensitive datasets **must remain physically inside the bank's on-premises hardware security module (HSM) vault in Frankfurt at all times** and must **never** be imported into or cached at rest inside Google Cloud's key infrastructure, with immediate kill-switch revocation achievable solely from the bank's vault. Which encryption architecture satisfies this mandate?

- [x] **Cloud External Key Manager (Cloud EKM)** connected over **Private Service Connect / VPC private connectivity** to the bank's on-premises Frankfurt EKM-compatible HSM key management partner.
  > Correct: Cloud EKM delegates wrap/unwrap cryptographic operations externally to the customer's third-party/on-premises HSM vault so root key material never enters Google Cloud infrastructure and can be revoked unilaterally inside the bank's vault.
- [ ] **Cloud HSM** (`protection-level=hsm`) deployed inside a single-region `europe-west3` Cloud KMS key ring with customer-imported key material.
  > Fails regulatory boundary: Although Cloud HSM uses FIPS 140-3 Level 3 hardware in Frankfurt, imported keys reside inside Google-operated HSM clusters rather than remaining exclusively inside the bank's on-premises Frankfurt vault.
- [ ] **Software Cloud KMS CMEK** (`protection-level=software`) with automatic 24-hour key rotation schedules.
  > Fails both hardware HSM and external custody mandates: Software KMS generates and stores keys inside Google Cloud software key rings.
- [ ] **Customer-Supplied Encryption Keys (CSEK)** passed manually inside HTTP headers by BigQuery users on every interactive Looker dashboard refresh.
  > Fails service support and operational governance: BigQuery does not support raw CSEK HTTP headers (CSEK applies only to Compute Engine persistent disks and Cloud Storage objects), making Cloud EKM the standard sovereign enterprise control.

---

### Diagnostic 11 (Section 4) — FinOps Compute Strategy for Steady Microservices + Nightly Genomics Batch

A biotech firm runs two distinct workload profiles on Google Cloud:
1. **Steady 24/7 clinical APIs** consuming a predictable baseline of `400 vCPUs` across Cloud Run, GKE Autopilot, and Compute Engine (frequently upgrading machine series from `N2` to `C3`/`C4` across `us-central1` and `us-east4`).
2. **Fault-tolerant nightly DNA alignment batch jobs** requiring `2,000 vCPUs` for 3 hours each night that can checkpoint progress and tolerate preemption, provided jobs finish before 07:00 local time.

Which FinOps purchasing and provisioning combination minimizes annual compute spend without sacrificing reliability?

- [x] Purchase **3-year Compute Flexible Committed Use Discounts (spend-based CUDs)** sized to the steady 24/7 `400-vCPU` hourly spend baseline, and run the nightly `2,000-vCPU` alignment jobs via **Google Cloud Batch on Spot VMs** with checkpoint retry policies.
  > Correct: Spend-based Flexible CUDs apply discounts portably across Compute Engine machine families, GKE Autopilot, and Cloud Run across regions for steady 24/7 baseline usage, while Google Cloud Batch on Spot VMs captures 60–91% Spot savings on elastic 3-hour nightly bursts with zero daytime idle commitment.
- [ ] Purchase **3-year Resource-based CUDs** locked to `2,400 vCPUs` of `n2-standard` VMs in `us-central1` to cover both the baseline APIs and nightly genomics peak.
  > Fails two FinOps constraints: Locking 2,400 vCPUs 24/7 forces the company to pay for 2,000 idle batch vCPUs 21 hours every day, and resource-based `N2` regional CUDs break portability when migrating APIs across regions, `C3`/`C4` families, or Cloud Run/GKE Autopilot.
- [ ] Run **both** the 24/7 stateful quorum/API workloads and the nightly genomics jobs 100% on **Spot VMs** without commitments.
  > Fails reliability constraint: Running latency-sensitive 24/7 production clinical APIs exclusively on preemptible Spot capacity risks simultaneous zone reclamation brownouts during peak demand.
- [ ] Keep all workloads 100% on standard On-Demand pricing and rely solely on Sustained Use Discounts (SUDs) across `C3`, GKE Autopilot, and Cloud Run.
  > Fails FinOps optimization: Modern machine series (`C3`/`C4`), GKE Autopilot, and Cloud Run do not accrue legacy automatic SUDs—leaving up to 46–55%+ CUD and 60–91% Spot savings unrealized.

---

### Diagnostic 12 (Section 4) — Right-Sizing Disaster Recovery Topology to `RTO = 8 Hours` & `RPO = 2 Hours`

A corporate back-office HR document portal carries a business-approved **`RTO = 8 hours`**, **`RPO = 2 hours`**, and a strict CFO mandate to **minimize idle secondary-region DR spend**. The primary workload runs on GKE Autopilot and Cloud SQL for PostgreSQL in `us-central1`, managed declaratively via Terraform. Which DR pattern aligns cost accurately to the stated RPO/RTO?

- [x] **Cold / Backup-and-Restore (or minimal Pilot Light) DR**: Automate hourly Cloud SQL backups + point-in-time recovery (PITR) transaction log archiving and cross-region Cloud Storage artifact replication to `us-east1`, using **Infrastructure Manager (Terraform)** + Cloud Build runbooks tested quarterly via automated DR drills to provision the `us-east1` GKE Autopilot cluster and restore Cloud SQL only when a regional disaster is declared.
  > Correct: With an 8-hour RTO and 2-hour RPO, automated IaC provisioning + database restore (`~25–45 minutes` total execution) easily beats the 8-hour RTO and 2-hour RPO while paying near-zero idle compute charges in `us-east1` during normal operations.
- [ ] **Hot Active-Active Multi-Region**: Refactor the HR portal onto multi-region Cloud Spanner (`99.999%`) and run full-scale pre-warmed GKE clusters in both `us-central1` and `us-east1` 24/7 behind Global External Application Load Balancing.
  > Fails CFO FinOps constraint: Over-engineering a sub-second `RTO ~ 0 / RPO = 0` active-active topology for a back-office HR portal with an 8-hour RTO wastes more than 2x infrastructure and database budget for unneeded availability.
- [ ] Keep manual wiki instructions on an internal SharePoint server inside `us-central1` and take weekly manual `pg_dump` backups onto the primary VM's boot disk.
  > Fails both RPO and survivability constraints: Weekly backups yield a 168-hour RPO (violating `RPO = 2 hours`), storing backups + runbooks inside the failed `us-central1` region loses both during a regional outage, and untested manual wikis routinely fail under disaster pressure.
- [ ] Deploy synchronous persistent-disk mirroring across `us-central1` and `asia-southeast1` (`14,000 km` apart) for the primary PostgreSQL WAL disk.
  > Fails physics and product capabilities: Regional Persistent Disks replicate synchronously only across two zones *within the same region*—synchronous disk block writes across 14,000 km intercontinental RTT (`>180 ms`) would cripple every database commit.

---

### Diagnostic 13 (Section 5) — Supply-Chain-Hardened CI/CD & Automated Canary Promotion (Choose two)

A fintech engineering organization wants to modernize container delivery to production GKE clusters so that: (1) **no container image can ever execute in production unless it passed vulnerability scanning and was cryptographically attested by the corporate Cloud Build pipeline**, and (2) **production rollouts shift traffic progressively (`10% -> 50% -> 100%`) with one-click/automated rollback on SLO degradation**. Which **two** managed Google Cloud services enforce these capabilities natively? *(Choose two.)*

![SLSA-Hardened CI/CD and Terraform Delivery Pipeline](skill://gcert-pca/images/cicd-iac-delivery-pipeline.webp)

- [x] Configure **Binary Authorization** on the production GKE clusters requiring a **Cloud KMS**-backed attestor signature created by **Cloud Build** after **Artifact Registry** vulnerability scanning passes, referencing immutable `@sha256` image digests.
  > Correct: Binary Authorization acts as a cryptographic admission controller on GKE (and Cloud Run), rejecting any unsigned, tampered, or mutable `:latest`-tag image bypassed around CI security scans.
- [x] Manage progressive multi-stage promotion (`staging -> prod`) using **Google Cloud Deploy** configured with **canary deployment strategies** (`10% -> 50% -> 100%`) and verification hooks.
  > Correct: Google Cloud Deploy provides managed continuous delivery pipelines with native phased canary traffic splitting, approval gates, delivery metrics, and deterministic rollbacks across GKE and Cloud Run.
- [ ] Grant developers `roles/container.admin` on production GKE clusters so they can run `kubectl set image deployment/pay app=gcr.io/proj/app:latest` directly from their laptops during incidents.
  > Fails supply-chain security mandate: Direct laptop `kubectl` mutations with mutable `:latest` tags completely bypass CI vulnerability gates and cryptographic build provenance.
- [ ] Use **Infrastructure Manager** (`gcloud infra-manager`) to dynamically rewrite live application HTTP request headers for `10%` canary user traffic on every TCP packet.
  > Fails tool boundary: Infrastructure Manager executes declarative Terraform infrastructure lifecycle (`apply`/`preview`)—it is not a Layer-7 progressive container release controller or runtime proxy.
- [ ] Disable Artifact Analysis vulnerability scanning in Artifact Registry to shave 15 seconds off build duration and rely on monthly manual penetration tests.
  > Fails preventive requirement #1: Admitting unverified vulnerable images into fintech production for up to 30 days directly violates the pre-admission attestation policy.

---

### Diagnostic 14 (Section 5) — Selecting Enterprise API Management for Monetized Partner Ecosystems

A telecommunications provider is opening its real-time SIM-activation and fraud-scoring microservices (hosted across GKE, Cloud Run, and legacy on-premises mainframes) to **600 external fintech and retail enterprise partners**. Requirements include a branded self-service developer onboarding portal, tiered usage quotas with **per-call API monetization/billing**, OAuth 2.0 + mTLS partner token transformation, payload mediation (SOAP-to-REST), and advanced API bot/abuse analytics. Which Google Cloud API platform fits every requirement?

- [x] **Apigee API Management** (paired with Apigee monetization, developer portal, and hybrid/PSC backend connectivity).
  > Correct: Apigee is Google Cloud's full-lifecycle enterprise API management platform—uniquely providing native API monetization/rate-plan billing, customizable developer portals, XML/SOAP-to-JSON payload mediation, and deep API security analytics across hybrid backends.
- [ ] **API Gateway** (fully managed serverless gateway for Cloud Run and Cloud Functions).
  > Fails enterprise monetization and mediation constraints: While lightweight API Gateway handles basic OpenAPI auth/quotas for serverless GCP backends, it lacks native API monetization billing engines, SOAP-to-REST transformation policies, and customizable partner developer portals.
- [ ] **Cloud Endpoints** with Extensible Service Proxy v2 (ESPv2) sidecars.
  > Fails partner ecosystem requirements: Cloud Endpoints provides low-latency gRPC/OpenAPI auth and logging for internal/basic APIs without partner monetization or developer-portal lifecycle management.
- [ ] **Private Service Connect** service attachments published directly without an API proxy tier.
  > Fails L7 API governance constraints: PSC provides L4/L7 private network transport isolation, not OAuth2 partner monetization, SOAP-to-JSON payload transformation, or developer portal onboarding.

---

### Diagnostic 15 (Section 6) — Eliminating Alert Fatigue via Multi-Window Error-Budget Burn Rates

An e-commerce SRE team governs its checkout API under a **`99.9%` rolling 30-day availability SLO** (`43.2 minutes` monthly error budget). Currently, on-call engineers are paged 18 times per week by a Cloud Monitoring alert firing whenever any single GKE node's CPU exceeds `75%` for 60 seconds—even though 17 of those 18 pages cause zero user latency or HTTP `5xx` errors, leading to severe alert fatigue and missed real outages. Meanwhile, product managers push risky schema deployments even after two major outages already consumed `110%` of the monthly error budget. Which SRE overhaul resolves both dysfunctions?

- [x] Replace raw node-CPU paging alerts with **Cloud Monitoring Service Monitoring multi-window, multi-burn-rate alerts** tied to user-facing checkout availability/latency **SLIs** (paging on-call only on fast burn rates threatening the error budget, ticketing slow burns), and institute an executive-backed **error-budget policy** freezing non-critical feature releases in favor of reliability work whenever the 30-day error budget reaches `0%`.
  > Correct: Paging strictly on fast user-facing error-budget burn rates eliminates symptomless CPU noise while catching real customer impact rapidly, and an agreed error-budget freeze converts reliability vs. feature velocity from political arguments into an objective data-driven contract.
- [ ] Raise the node CPU paging threshold from `75%` to `98%` over a 30-minute sustained window and disable HTTP `5xx` alerts entirely.
  > Fails observability fundamentals: A service deadlocked on database connection-pool exhaustion can return `100%` HTTP `503` errors at `4%` node CPU—going completely undetected for half an hour while burning the entire monthly error budget.
- [ ] Lower the published checkout availability SLO retroactively from `99.9%` to `95.0%` every time an outage occurs so the monthly dashboard always stays green.
  > Fails SRE governance integrity: Moving goalposts mid-incident masks customer pain and destroys the feedback loop meant to prioritize reliability engineering.
- [ ] Page every engineer in the company via SMS whenever any single HTTP `500` log entry appears in Cloud Logging (`>= 1` error/minute).
  > Fails statistical signal-to-noise: Under a `99.9%` SLO at 10,000 req/sec, transient baseline errors (`< 0.1%`) are within budget; paging on single raw log lines amplifies alert fatigue far beyond 18 pages/week.

---

### Diagnostic 16 (Section 2 Exact Check) — 99.99% Hybrid Interconnect Minimum VLAN Count

To qualify for Google Cloud's **99.99%** availability SLA using **Dedicated Interconnect** (or Partner Interconnect) connecting on-premises routers to a production VPC (`GLOBAL` dynamic routing mode), what is the **minimum total number of VLAN attachments** you must provision across two distinct metropolitan Edge Availability Domains (two Google Cloud regions)?

<input value="4|four" placeholder="Enter integer count (e.g., 1, 2, 4, 8)">

---

### Diagnostic 17 (Section 3 Exact Check) — Organization Policy Blocking Static SA JSON Keys

Enter the exact Google Cloud boolean **Organization Policy constraint name** (with or without the leading `constraints/` prefix) that blocks users and administrators from creating downloadable user-managed IAM Service Account private keys across a folder or organization.

<input value="constraints/iam.disableServiceAccountKeyCreation|iam.disableServiceAccountKeyCreation" placeholder="constraints/iam....">

---

### Diagnostic 18 (Section 5 Exact Check) — Zero-Key `gcloud` Service Account Impersonation Flag

Under zero-trust IAM hygiene, engineers hold `roles/iam.serviceAccountTokenCreator` rather than downloading static JSON key files. Which exact `gcloud` CLI global flag (including leading `--`) temporarily executes a CLI command using short-lived credentials of a target service account?

<input value="--impersonate-service-account" placeholder="--flag-name">

---

### Diagnostic 19 (Cross-Domain Synthesis) — Principal-Architect Full-Stack Blueprint Defense

A regulated wealth-management enterprise is evacuating an expiring colocation data center onto Google Cloud within **8 months**. Their core portfolio trading API requires:
- **`99.99%` encrypted hybrid connectivity** during a 4-month phased cutover from on-premises systems.
- **`RPO = 0` across regional outages** for their relational ACID order ledger + petabyte-scale SQL risk analytics isolated from live trading I/O.
- **Technical prevention of API data exfiltration** even if a developer's credentials are phished, plus **zero static IAM JSON keys** in GitHub CI/CD pipelines.
- **Progressive canary container deployments** gated by cryptographic build attestations and governed by an **SRE error-budget policy** minimizing operational toil for a **5-person platform team**.

Synthesize a cohesive **4-layer Google Cloud architecture** addressing **(1) Hybrid & Compute**, **(2) OLTP & OLAP Data**, **(3) Zero-Trust Security & Identity**, and **(4) CI/CD Supply Chain & SRE Operations**—and explicitly name **one plausible runner-up GCP distractor you rejected** at each layer (and why).

<textarea placeholder="Structure your response across the 4 layers (1. Hybrid & Compute, 2. OLTP & OLAP Data, 3. Zero-Trust Security & Identity, 4. CI/CD & SRE Operations), naming your chosen GCP services and 1 rejected runner-up distractor per layer..."></textarea>
