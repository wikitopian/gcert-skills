## Case-Study Clinic: Meridian EHR Health — Split-Screen Reference Dossier

> [!IMPORTANT]
> **Split-Screen Exam Mode**: Keep this enterprise dossier in mind (or expanded in your deck viewer) while answering Cards 2–8. Every distractor violates at least one explicit or implicit constraint below.

### Company Background
**Meridian EHR Health** is a US clinical SaaS provider operating multi-tenant Electronic Health Record (EHR), physician order entry (CPOE), radiology DICOM viewing, and patient portal applications across **1,400 outpatient clinics** and **38 regional hospital affiliates** (`22M` patient records; `8.5M` daily API calls). Both leased colocation data centers—Atlanta (`ATL-DC1`) and Dallas (`DFW-DC2`)—expire in **9 months** with 250% monthly holdover penalties. Hospital laboratory analyzers and PACS imaging modalities at affiliate clinics will remain on-premises for an additional **6 months** post-cutover.

### Existing Technical Environment
- **Compute**: 420 VMware vSphere VMs running Java/Spring APIs plus 18 containerized scheduling/e-prescribing microservices on a self-managed `kubeadm` Kubernetes cluster suffering from OS patching drift and manual deployments from developer laptops.
- **Databases**: Self-managed **PostgreSQL 14** clusters (`18 TB` across 6 shards) in `ATL-DC1` with asynchronous replication to `DFW-DC2` and manual Bash failover scripts (`45-minute` average RTO).
- **Clinical Feeds & Storage**: `650 TB` of DICOM radiology studies and HL7v2 MLLP lab feeds on 91%-full SAN NFS arrays parsed by brittle custom Python scripts.
- **Networking, Identity & Logs**: Single carrier MPLS circuit (`99.5%` SLA); flat `/16` OpenVPN shared by clinicians and third-party billing contractors; custom database-salted patient portal passwords without MFA; local `syslog` files rotated after **90 days**.

### Business & Technical Requirements
1. **Hard 9-Month Colocation Exit**: Evacuate `ATL-DC1` and `DFW-DC2` within 9 months, shifting from CapEx hardware refreshes to cloud OpEx.
2. **Zero-Disruption Cutover & Hybrid SLA**: Cut over PostgreSQL clinical shards with **`< 5 minutes` write downtime** and maintain an **encrypted `99.99%` availability SLA hybrid link** to remaining on-premises HL7v2 lab systems for 6 months.
3. **HIPAA Technical Safeguards**: Signed BAA, guaranteed **US-only data residency**, customer-controlled encryption key rotation (**CMEK**), API-level exfiltration protection against stolen credentials, and **7-year immutable audit log retention**.
4. **Lean Platform Operations**: Minimize infrastructure patching for a **7-person SRE team** while retaining Kubernetes manifests and enforcing cryptographic container image admission controls.
5. **Predictive Readmission AI**: Launch 30-day hospital readmission risk models without exposing raw or unstructured Protected Health Information (PHI) to data scientists.

### Executive Statements
- **Dr. Elena Vance (CEO)**: *"We must exit both colocation leases within nine months without interrupting clinical care and deliver predictive 30-day readmission scoring that helps hospitals improve patient outcomes."*
- **Marcus Thorne (CISO)**: *"I require technical guardrails enforcing US-only residency, CMEK rotation, an API perimeter blocking PHI exfiltration even if a developer's token is phished, zero-trust workforce access replacing our flat VPN, and seven years of tamper-proof audit logs."*
- **Priya Nair (VP of Platform Engineering)**: *"My seven-person SRE team cannot keep patching worker node OS kernels or babysitting 45-minute PostgreSQL failovers. Keep our Kubernetes workflows, give us sub-five-minute database cutover, and encrypt our 99.99% hybrid circuit."*

### Target Reference Topology

![Meridian EHR Health Target Architecture](skill://gcert-pca/images/case-hipaa-healthcare-exit.webp)

---

### Question 1 — 99.99% Encrypted Hybrid Interconnect for Clinical HL7v2 Feeds

Meridian must connect its remaining on-premises hospital affiliate aggregation hubs to Google Cloud for 6 months while HL7v2 laboratory analyzers finish transitioning. The design must satisfy Priya Nair's **99.99% hybrid availability SLA** and Marcus Thorne's mandate that all PHI in transit remain encrypted end-to-end across carrier circuits. Which architecture meets every constraint?

- [x] Provision four Dedicated (or Partner) Interconnect VLAN attachments split across two distinct metropolitan Edge Availability Domains connecting to two Google Cloud regions (`GLOBAL` dynamic routing mode), and deploy HA VPN tunnels over the Cloud Interconnect VLANs.
  > Correct: Achieving Google Cloud's 99.99% Interconnect SLA requires redundant connections across two separate metropolitan Edge Availability Domains (4 VLAN attachments / dual metro paths with global dynamic routing), and layering HA VPN over Cloud Interconnect guarantees FIPS-grade IPsec encryption for PHI traversing private circuits.
- [ ] Provision two Dedicated Interconnect circuits terminating in different Edge Availability Domains within the same Atlanta metropolitan colocation facility, and enable BGP dynamic routing on a single regional Cloud Router.
  > Fails two constraints: Two circuits inside a single metropolitan colocation facility qualify only for a 99.9% SLA (failing the 99.99% requirement), and standard Dedicated Interconnect VLAN traffic is unencrypted unless HA VPN over Interconnect or MACsec is configured.
- [ ] Configure Classic Cloud VPN with two static-route IPsec tunnels from `ATL-DC1` and `DFW-DC2` over the public internet into the production Shared VPC.
  > Fails constraint: Classic VPN is deprecated for HA designs and provides only a 99.9% availability SLA without dynamic BGP failover, violating the 99.99% clinical availability mandate.
- [ ] Establish VPC Network Peering over the existing 99.5% carrier MPLS circuit using a single Partner Interconnect 10 Gbps VLAN attachment encrypted with application-layer TLS 1.3.
  > Fails constraint: VPC Network Peering connects two Google Cloud VPCs (not on-premises MPLS circuits), and a single VLAN attachment over a 99.5% carrier link has no path redundancy and zero Google Cloud availability SLA.

---

### Question 2 — Enforcing HIPAA US Residency & Blocking Stolen-Credential Exfiltration (Choose two)

Marcus Thorne (CISO) warns that developers and data engineers periodically work remotely and insists on technical guardrails—not policy checklists—that guarantee all resources and backups stay inside United States regions and block bulk PHI extraction even if a valid developer or service-account token is phished. Which **two** controls must you combine? *(Choose two.)*

- [x] Provision Meridian's production and analytics projects inside an Assured Workloads folder configured for US HIPAA compliance, enforcing the `constraints/gcp.resourceLocations` Organization Policy restricted to US regions and mandatory Cloud KMS CMEK encryption.
  > Correct: Assured Workloads for US HIPAA declaratively enforces `constraints/gcp.resourceLocations` across child projects (blocking non-US bucket, replica, or VM creation) and aligns services with Meridian's signed HIPAA BAA and CMEK custody mandates.
- [x] Wrap the Cloud Healthcare API, BigQuery, Cloud Storage, AlloyDB, and Vertex AI projects inside a VPC Service Controls security perimeter (`restricted.googleapis.com`) paired with Access Context Manager device and IP trust levels.
  > Correct: VPC Service Controls establishes an API-level data perimeter independent of IAM; even if an attacker steals a valid OAuth token or service account credential, `bq extract` or `gcloud storage cp` calls from unauthorized networks or external GCP projects are denied (`403 VPC_SERVICE_CONTROLS`).
- [ ] Create VPC firewall egress deny rules blocking `0.0.0.0/0` TCP port `443` traffic across all GKE Autopilot subnets while granting developers `roles/editor` only on US-region resources.
  > Fails constraint: VPC firewall rules govern VM/pod packet routing inside Meridian's VPC; they have zero effect on an attacker invoking `bigquery.googleapis.com` or `storage.googleapis.com` from an external workstation using phished IAM credentials.
- [ ] Deploy Google Cloud Armor with regional geo-blocking rules on the Global External Application Load Balancer to drop HTTP requests originating outside the United States.
  > Fails constraint: Cloud Armor filters inbound L7 web traffic hitting the load balancer VIP; it neither prevents engineers from provisioning GCP resources in European/Asian regions nor blocks direct Google Cloud control-plane/data-plane API exfiltration.
- [ ] Enable IAM Recommender weekly jobs to revoke unused primitive roles after 30 days of inactivity and store service account JSON keys inside encrypted Git repositories.
  > Fails constraint: Post-hoc 30-day IAM cleanup is reactive rather than preventive, and generating static service account JSON keys directly violates zero-trust credential hygiene without stopping live exfiltration via compromised tokens.

---

### Question 3 — Zero-Downtime Relational Migration Under the 9-Month Deadline

Meridian must migrate `18 TB` of self-managed PostgreSQL 14 clinical OLTP databases out of `ATL-DC1` before the 9-month colocation lease expires. Hospital affiliate SLAs prohibit write maintenance windows longer than **5 minutes**, and Priya Nair wants to eliminate manual failover scripting (`45-minute` historical RTO) while preserving PostgreSQL SQL/stored-procedure compatibility. Which migration strategy should you recommend?

- [x] Configure Database Migration Service (DMS) over the private Cloud Interconnect link to run an initial snapshot followed by continuous Change Data Capture (CDC) replication into CMEK-encrypted AlloyDB for PostgreSQL configured with Multi-Zone High Availability, then promote AlloyDB during a `< 5-minute` cutover window.
  > Correct: DMS continuous CDC keeps the target AlloyDB cluster synchronized within seconds over private IP connectivity without application downtime, preserves 100% PostgreSQL 14 wire/SQL compatibility for the 9-month deadline, and replaces 45-minute Bash scripts with managed `< 60-second` regional HA failover.
- [ ] Refactor the 18 TB PostgreSQL 14 schema and Java stored procedures to Cloud Spanner multi-region SQL dialect, export CSV dumps to Cloud Storage, and bulk-load Spanner via Dataflow during a scheduled Sunday night cutover.
  > Fails two constraints: Rewriting 6 shards of PostgreSQL stored procedures and sequences to Cloud Spanner introduces severe schedule risk under the 9-month colocation deadline, and offline CSV export/import of 18 TB requires hours of write freeze—violating the `< 5-minute` cutover limit.
- [ ] Use Migrate to Virtual Machines to lift-and-shift the existing PostgreSQL 14 vSphere VMs onto Compute Engine N2 instances across two zones, keeping Meridian's existing streaming replication and Bash promotion scripts.
  > Fails constraint: Lifting unmanaged database VMs and keeping custom Bash failover scripts directly violates Priya Nair's mandate to eliminate OS patching toil and fix the brittle 45-minute manual failover architecture.
- [ ] Schedule `pg_dump` over HA VPN into a dual-region Cloud Storage bucket during a 2-hour Saturday midnight maintenance window and restore into a zonal Cloud SQL for PostgreSQL Enterprise instance.
  > Fails two constraints: A 2-hour `pg_dump`/`pg_restore` freeze breaches the `< 5-minute` hospital SLA by 24x, and a single-zone Cloud SQL deployment introduces a zonal single point of failure for critical EHR workloads.

---

### Question 4 — Clinical Interoperability & PHI-Safe Readmission ML Pipeline

Dr. Elena Vance (CEO) prioritized launching a 30-day hospital readmission prediction model using Meridian's HL7v2 lab feeds, FHIR clinical records, DICOM metadata, and unstructured physician discharge notes. Marcus Thorne prohibits data scientists from viewing direct or quasi-identifying PHI in BigQuery or Vertex AI notebooks. How should you architect the clinical analytics pipeline?

- [x] Ingest clinical feeds into managed Cloud Healthcare API HL7v2, FHIR R4, and DICOM stores, execute Cloud Healthcare API's integrated Sensitive Data Protection de-identification (date shifting, crypto-hash surrogate IDs, and free-text infoType redaction + DICOM tag/pixel scrubbing) into a separate de-identified dataset, and export to BigQuery for Vertex AI training.
  > Correct: Cloud Healthcare API natively terminates HL7v2/FHIR/DICOM protocols under the HIPAA BAA, and integrated Sensitive Data Protection scrubs both structured identifiers and unstructured physician free-text/DICOM pixels *before* data lands in BigQuery and Vertex AI—preserving longitudinal patient join keys via deterministic crypto-hashing without exposing PHI.
- [ ] Stream raw HL7v2 and FHIR JSON payloads directly into BigQuery, apply BigQuery Column-Level Security policy tags on the `patient_name` and `ssn` columns, and grant data scientists access to the `physician_notes` and `admission_date` columns for Vertex AI feature engineering.
  > Fails constraint: Masking only structured `patient_name` and `ssn` columns leaves patient names, phone numbers, and rare clinical identifiers exposed inside unstructured `physician_notes` free-text strings, causing a HIPAA PHI violation in the data science environment.
- [ ] Deploy custom Python regex scrubbing scripts on a GKE Standard cluster to strip names from NFS flat files before uploading CSVs into Vertex AI Workbench user-managed notebooks with public IPs enabled.
  > Fails multiple constraints: Hand-rolled regex scripts miss unstructured clinical PHI (`infoTypes`) and DICOM pixel burn-in, add maintenance toil for the 7-person SRE team, and public-IP user-managed notebooks violate zero-trust HIPAA perimeter best practices.
- [ ] Replicate the production AlloyDB clinical replica directly to Vertex AI Feature Store over Private Service Connect and restrict data scientists using IAM Conditions valid only during US business hours.
  > Fails constraint: Time-of-day IAM Conditions do not de-identify PHI; data scientists querying raw clinical replicas during business hours still view unredacted Protected Health Information.

---

### Question 5 — Modernizing Identity & Microservice Runtime for a 7-Person SRE Team (Choose two)

Meridian must migrate its 18 containerized scheduling and e-prescribing microservices while replacing the flat `/16` OpenVPN used by clinicians/contractors and the custom password table used by `22M` external patients. Keeping the **7-person SRE constraint**, **unsigned-image prevention**, and **HIPAA MFA** requirements in view, which **two** architectural choices should you implement? *(Choose two.)*

- [x] Deploy the containerized clinical microservices onto a private GKE Autopilot cluster using Workload Identity Federation for GKE, and enforce a Binary Authorization policy requiring cryptographic Cloud KMS attestations from Cloud Build before pod admission.
  > Correct: GKE Autopilot preserves Meridian's Kubernetes manifests while offloading all control-plane and worker-node OS patching from the 7-person SRE team, Workload Identity eliminates static SA keys, and Binary Authorization blocks unverified laptop-pushed images.
- [x] Replace the clinician/contractor OpenVPN with Identity-Aware Proxy (IAP) backed by Cloud Identity / Workforce Identity Federation context-aware access, and migrate the external patient portal to Identity Platform with multi-factor authentication (MFA) enabled.
  > Correct: IAP provides zero-trust per-application HTTPS/TCP authorization without flat `/16` network VPN lateral movement, while Identity Platform is covered under the Google Cloud HIPAA BAA and scales managed OIDC/MFA across 22M external patients.
- [ ] Migrate the 18 Kubernetes deployments onto GKE Standard node pools running custom-hardened RHEL images patched biweekly by SRE Ansible playbooks, with `kubectl apply` access granted over corporate VPN.
  > Fails constraints: GKE Standard custom OS patching directly perpetuates the 40% node-maintenance toil Priya Nair wants eliminated, and manual `kubectl apply` bypasses supply-chain attestation gates.
- [ ] Rewrite all 18 Kubernetes microservices, CRDs, and custom sidecars into Cloud Run Functions (2nd gen) triggered via public unauthenticated HTTPS endpoints secured solely by shared API keys.
  > Fails constraints: Unnecessary refactoring threatens the 9-month exit deadline, and static API keys provide neither user identity nor HIPAA-grade authentication/authorization.
- [ ] Sync all 22 million external patient accounts as full Google Workspace Cloud Identity organizational users and grant them `roles/viewer` on the patient-portal GCP project.
  > Fails constraint: Cloud Identity / Google Workspace accounts are for workforce employees and partners—never external consumer patients—and granting IAM project `roles/viewer` to patients exposes project metadata across tenants.

---

### Question 6 — Immutable 7-Year HIPAA Audit Log Architecture

Recent HITRUST gap assessments flagged Meridian's 90-day local `syslog` rotation. Marcus Thorne requires a tamper-proof **7-year audit archive** capturing all Admin Activity and Data Access audit logs across every current and future project in Meridian's Google Cloud Organization, protected against accidental or malicious deletion even by a compromised Project Owner, at minimal 7-year storage cost. Which design satisfies every requirement?

- [x] Configure an Organization-level aggregated log sink (`--include-children`) routing Admin Activity and Data Access audit logs into a dedicated security-project Cloud Storage bucket encrypted with CMEK, apply and **lock** a 7-year Retention Policy (Bucket Lock), and attach Object Lifecycle Management rules transitioning logs to Coldline (90 days) and Archive (365 days).
  > Correct: An Organization aggregated sink with `--include-children` automatically captures existing and future child projects out of reach of Project Owners; locking the Cloud Storage Retention Policy (Bucket Lock) enforces immutable WORM retention for 7 years; and lifecycle tiering to Archive minimizes multi-year storage spend.
- [ ] Enable Data Access logs in each application project and configure project-level log sinks exporting to a BigQuery dataset in each project with a 2,555-day default table expiration.
  > Fails two constraints: A compromised Project Owner can delete or modify project-level sinks and drop BigQuery tables (failing tamper-proof immutability), and keeping 7 years of cold compliance logs in active BigQuery storage is far costlier than Cloud Storage Archive.
- [ ] Retain all audit logs inside each project's Cloud Logging `_Default` log bucket by raising retention from 30 days to 2,555 days and granting Project Owners `roles/logging.admin`.
  > Fails constraint: Granting Project Owners `roles/logging.admin` allows them to alter retention settings or exclusion filters, failing the CISO's tamper-proof WORM audit immutability requirement against privileged project insiders.
- [ ] Export audit logs via Pub/Sub into a Cloud Storage bucket with Object Versioning enabled and grant the security team `roles/storage.admin` to manually purge objects older than 7 years.
  > Fails constraint: Object Versioning protects against accidental overwrites by regular users, but anyone holding `roles/storage.admin` (or compromised admin credentials) can permanently delete noncurrent versions unless a **locked** Bucket Retention Policy is enforced.

---

### Question 7 — Principal-Architect Trade-Off Defense: AlloyDB vs. Cloud SQL vs. Cloud Spanner

Meridian's architecture committee is debating the target database for the `18 TB` PostgreSQL 14 clinical OLTP shards. One board advisor suggests jumping directly to **Cloud Spanner** for `99.999%` global availability, while a finance analyst asks whether standard **Cloud SQL for PostgreSQL** is cheaper than **AlloyDB for PostgreSQL**.

Write a concise Principal-Consultant recommendation defending why **AlloyDB for PostgreSQL** (or **Cloud SQL Enterprise Plus**) via **Database Migration Service** is the right choice for Meridian's **9-month colocation exit**, explaining:
1. Why **Cloud Spanner** introduces unacceptable migration risk under Meridian's specific constraints (PostgreSQL 14 compatibility, US-only footprint, 9-month hard lease deadline).
2. Which specific technical capabilities differentiate **AlloyDB for PostgreSQL** from standard **Cloud SQL** for Meridian's `< 5-minute` cutover/failover RTO and clinical operational reporting workloads.

<textarea placeholder="Defend your relational database target across migration risk (9-month deadline, PG14 compatibility), regional HA RTO (<60s failover), US-only residency vs. global multi-region needs, and HTAP/columnar performance..."></textarea>
