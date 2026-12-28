# Case Study Dossier: Meridian EHR Health (HIPAA Colocation Exit & Clinical AI)

**Navigation**: [PCA Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Practice Split-Screen Clinic (`meridian-ehr-clinic.md`)](../../decks/clinics/meridian-ehr-clinic.md)

---

## 1. Company Overview

**Meridian EHR Health** is a US-based clinical SaaS provider delivering multi-tenant Electronic Health Record (EHR), computerized physician order entry (CPOE), diagnostic imaging review, and patient engagement portals to **1,400 ambulatory clinics** and **38 regional hospital affiliates**. Over the past two years, acquisitions of regional specialty practices tripled active clinical volume to **22 million patient records** and **8.5 million daily clinical API calls**.

Meridian's infrastructure currently runs inside two leased colocation facilities in Atlanta (`ATL-DC1`) and Dallas (`DFW-DC2`). Both colocation leases expire in **9 months** with punitive 250% monthly holdover surcharges. Rather than funding a $14M hardware refresh, the Board of Directors mandated a full evacuation onto Google Cloud while simultaneously launching predictive clinical analytics to help hospital affiliates reduce 30-day patient readmissions. Because several hospital laboratory analyzers and PACS radiology modalities must remain on-premises at affiliate clinics for an additional 6 months post-cutover, Meridian requires high-availability encrypted hybrid connectivity throughout the transition.

---

## 2. Executive Statements

> **Dr. Elena Vance — Chief Executive Officer (CEO)**
> "Hospital systems renew with Meridian when we improve clinical outcomes and never interrupt patient care. We must vacate both colocation data centers before our leases expire in nine months, shift from lumpy hardware CapEx to predictable cloud OpEx, and launch predictive 30-day readmission risk scoring without exposing sensitive patient identities."

> **Marcus Thorne — Chief Information Security Officer (CISO)**
> "Every byte we process is Protected Health Information regulated under HIPAA. I need a signed Business Associate Agreement, technical enforcement guaranteeing all data and backups remain strictly inside United States regions, customer-controlled encryption key rotation, and an API perimeter that blocks bulk data exfiltration even if an engineer's credentials are phished. Furthermore, compliance auditors require seven years of immutable, tamper-proof access and admin audit logs."

> **Priya Nair — VP of Platform Engineering**
> "My seven-person SRE team spends half its week patching Linux worker nodes, rotating expired Kubernetes cluster certificates, and nursing brittle PostgreSQL failover scripts. We want to retain our Kubernetes deployment manifests without managing cluster infrastructure, cut over each clinical database shard with under five minutes of write downtime, and maintain a 99.99% SLA encrypted hybrid link to remaining on-premises laboratory systems."

---

## 3. Existing Technical Environment

| Layer | Current Colocation Implementation | Operational SPOFs, Bottlenecks & Compliance Gaps |
| :--- | :--- | :--- |
| **Compute & Containers** | 420 VMware vSphere VMs running legacy Java/Spring clinical APIs; 18 containerized scheduling and e-prescribing microservices on a self-managed `kubeadm` Kubernetes cluster (`ATL-DC1`). | Single-facility Kubernetes control plane outage takes down e-prescribing; manual OS/kernel patching consumes 40% of SRE capacity; unsigned container images are deployed directly from developer laptops. |
| **Relational OLTP Databases** | Self-managed **PostgreSQL 14** clusters (18 TB primary clinical OLTP across 6 shards) in `ATL-DC1` with asynchronous streaming replication to `DFW-DC2` via custom Bash promotion scripts. | Manual failover averages **45 minutes RTO** and loses in-flight clinical orders during split-brain incidents; maintenance windows exceeding **5 minutes** violate hospital affiliate SLAs. |
| **Clinical Data & Imaging** | 650 TB of DICOM radiology studies, HL7v2 MLLP laboratory feeds, and Continuity of Care Documents stored on aging SAN NFS volumes backed by custom Mirth/Python parsers. | SAN storage is at 91% capacity; brittle schema parsers break on affiliate HL7v2 dialect updates; zero standardized FHIR R4 API surface for mobile or partner integrations. |
| **Networking & Identity** | Single carrier MPLS link (99.5% availability) between `ATL-DC1` and `DFW-DC2`; hardware F5 load balancers lacking Layer-7 WAF; clinicians and third-party billing contractors connect over a flat `/16` OpenVPN subnet; patient portal uses custom database-salted passwords without MFA. | Lateral movement risk across the flat `/16` VPN; no bot or OWASP Top-10 protection on public patient portals; single MPLS circuit failure severs cross-site replication. |
| **Security & Audit Logging** | `syslog` daemons writing audit trails to local RAID arrays with 90-day log rotation; ad-hoc CSV exports copied to data scientists' staging VMs after manual SQL column drops. | Violates **7-year HIPAA audit retention** policy; manual SQL column drops still leak quasi-identifiers (dates of birth, ZIP codes, free-text physician notes) into analytics sandboxes. |

---

## 4. Requirements & Implicit Exam Triggers

### 4.1 Business Requirements

| Stated Business Requirement | Implicit PCA Architectural Trigger |
| :--- | :--- |
| Vacate `ATL-DC1` and `DFW-DC2` within **9 months** and eliminate hardware refresh CapEx. | Avoid multi-year greenfield database rewrites (e.g., rewriting 18 TB of PostgreSQL stored procedures into NoSQL or Spanner dialects before exit); prioritize managed PostgreSQL-compatible targets (**AlloyDB** or **Cloud SQL**) via continuous CDC. |
| Launch predictive 30-day hospital readmission analytics without exposing patient identities. | Ingest clinical records into **Cloud Healthcare API** and run automated **Sensitive Data Protection (Cloud DLP)** PHI de-identification (Safe Harbor / crypto-hashing + free-text redaction) *before* landing datasets in **BigQuery** and **Vertex AI**. |
| Enforce strict **HIPAA** compliance, US-only data residency, and 7-year tamper-proof audit retention. | Execute Google Cloud **HIPAA BAA**, provision projects inside **Assured Workloads (US HIPAA)** enforcing `constraints/gcp.resourceLocations` + **Cloud KMS CMEK**, and lock an organization-level aggregated log sink bucket with **Cloud Storage Bucket Lock (7-year Retention Policy)**. |
| Minimize operational toil for a **7-person SRE team** while preserving existing Kubernetes workflows. | Select **GKE Autopilot** (Google manages control plane and worker nodes, SLA-backed pod billing, pre-hardened security) rather than self-managed GKE Standard node pools or raw Compute Engine VMs. |

### 4.2 Technical Requirements

| Stated Technical Requirement | Implicit PCA Architectural Trigger |
| :--- | :--- |
| **99.99% availability SLA** and end-to-end encryption for hybrid HL7v2 traffic during the 6-month transition. | Provision **4 VLAN attachments across 2 metropolitan Edge Availability Domains** (2 Dedicated or Partner Interconnect connections in 2 separate metros connected to dual regional Cloud Routers with `GLOBAL` VPC dynamic routing) **plus HA VPN over Cloud Interconnect** (or MACsec where supported end-to-end) for encrypted PHI transit. |
| Cut over 18 TB PostgreSQL 14 clinical shards with **`< 5 minutes` write downtime**. | Use **Database Migration Service (DMS)** continuous Change Data Capture (CDC) over private interconnect connectivity into **AlloyDB for PostgreSQL** (or **Cloud SQL Enterprise Plus**), promoting the cloud replica only after replication lag reaches near-zero. |
| Block bulk PHI exfiltration even if a developer's or service account's credentials are stolen. | Wrap PHI projects (`Cloud Healthcare API`, `BigQuery`, `Cloud Storage`, `AlloyDB`, `Vertex AI`) inside a **VPC Service Controls** security perimeter (`restricted.googleapis.com`) gated by **Access Context Manager** device/IP trust levels. |
| Eliminate corporate flat-network VPNs for clinicians/contractors and add adaptive MFA for 22M patients. | Replace OpenVPN with **Identity-Aware Proxy (IAP)** backed by **Cloud Identity / Workforce Identity Federation** for workforce users, and adopt **Identity Platform** (HIPAA-covered BAA service supporting MFA and OIDC/SAML) for external patient portal authentication. |
| Prevent unsigned or vulnerable container images from reaching clinical production. | Build images in **Cloud Build**, scan in **Artifact Registry**, and enforce **Binary Authorization** requiring cryptographic Cloud KMS attestations on GKE Autopilot admission. |

---

## 5. Target Google Cloud Reference Architecture

![Target architecture for HIPAA-regulated healthcare SaaS migrating off expiring colocation facilities onto Google Cloud — Labels: Closing Colocation DC, GCP Assured Workloads (HIPAA BAA + VPC-SC Perimeter), Legacy EHR & HL7/FHIR, 2x2 Partner/Dedicated IC, Global App LB + Cloud Armor, GKE Autopilot Microservices, Database Migration Service, Cloud Healthcare API, BigQuery + Vertex AI, Cloud Logging & Monitoring, On-Prem, Hybrid, Ingress, Compute, OLTP DB, FHIR/PHI, Analytics, Compliance](../../images/case-hipaa-healthcare-exit.webp "Case Study Clinic: Meridian EHR Health: Target architecture for HIPAA-regulated healthcare SaaS migrating off expiring colocation facilities onto Google Cloud")
<!-- image-meta: {"file":"../../images/case-hipaa-healthcare-exit.webp","skill":"gcert-pca","section":"Case Study Clinic: Meridian EHR Health","width":1920,"height":1120,"caption":"Target architecture for HIPAA-regulated healthcare SaaS migrating off expiring colocation facilities onto Google Cloud","labels":["Closing Colocation DC","GCP Assured Workloads (HIPAA BAA + VPC-SC Perimeter)","Legacy EHR & HL7/FHIR","2x2 Partner/Dedicated IC","Global App LB + Cloud Armor","GKE Autopilot Microservices","Database Migration Service","Cloud Healthcare API","BigQuery + Vertex AI","Cloud Logging & Monitoring","On-Prem","Hybrid","Ingress","Compute","OLTP DB","FHIR/PHI","Analytics","Compliance","Encrypted","CDC Stream","HTTPS","Private IP","FHIR","De-ID Export"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### End-to-End Architectural Flow

```mermaid
flowchart LR
    COLO["Closing Colocation DCs (PostgreSQL 14 + HL7v2 Labs)"] -->|"2x2 Interconnect + HA VPN IPsec (99.99%)"| VPC["Assured Workloads HIPAA Shared VPC (US Regions)"]
    USERS["Clinicians & Patients"] -->|"HTTPS + Cloud Armor WAF"| GALB["Global External App LB + IAP / Identity Platform MFA"]
    GALB --> GKE["GKE Autopilot (Workload Identity + Binary Auth)"]
    COLO -->|"DMS Continuous CDC"| ALLOY["AlloyDB for PostgreSQL (Multi-Zone HA + CMEK)"]
    GKE -->|"Private Service Connect"| ALLOY
    GKE -->|"FHIR R4 / DICOM / HL7v2"| HCAPI["Cloud Healthcare API (Inside VPC-SC Perimeter)"]
    HCAPI -->|"SDP Safe Harbor + Free-Text Redaction"| BQ["BigQuery De-Identified Clinical Lakehouse"]
    BQ --> VAI["Vertex AI Readmission Risk Models"]
    VPC -->|"Org Aggregated Audit Sink"| LOCK["Cloud Storage (7-Year Locked Retention Policy)"]
```

---

## 6. Architectural Mapping & Common Exam Trap Matrix

| Architectural Domain | Winning Google Cloud Design | Common Runner-Up Exam Trap & Why It Fails |
| :--- | :--- | :--- |
| **Hybrid Interconnect SLA & PHI Encryption** | **2x2 Dedicated or Partner Interconnect** (4 VLAN attachments across 2 metro EADs, global dynamic routing) + **HA VPN over Cloud Interconnect** for IPsec encryption. | **2 VLAN attachments in a single metropolitan colocation facility**: Achieves only a **99.9% SLA** (violates the 99.99% requirement) and sends traffic unencrypted over the interconnect VLAN unless HA VPN or MACsec is layered on top. |
| **Zero-Downtime Relational Migration** | **Database Migration Service (DMS)** continuous CDC into **AlloyDB for PostgreSQL** (or **Cloud SQL Enterprise Plus**) with CMEK and Private IP/PSC. | **`pg_dump` / `pg_restore` to Cloud Storage** or **rewriting to Cloud Spanner**: Offline dump/restore of 18 TB takes hours of write downtime (violating `< 5 min` cutover), while refactoring 18 TB of PostgreSQL schemas/queries to Spanner risks missing the hard 9-month lease deadline. |
| **Microservice Compute Platform** | **GKE Autopilot** with Workload Identity Federation for GKE and **Binary Authorization**. | **GKE Standard with custom Ubuntu node pools** or **Cloud Run alone**: GKE Standard re-introduces node OS patching toil for the 7-person SRE team; Cloud Run does not natively accept multi-container Kubernetes CRDs, Stateful/Daemon patterns, or cluster-internal K8s service discovery without refactoring manifests. |
| **Clinical Data & PHI De-Identification** | **Cloud Healthcare API** (HL7v2, FHIR R4, DICOM) with native **Sensitive Data Protection** de-identification export into **BigQuery**. | **BigQuery Authorized Views / Column-Level Policy Tags alone on raw PHI**: Masking structured SSN/name columns leaves embedded patient names and MRNs exposed inside unstructured physician clinical notes (`TEXT` fields) and DICOM pixel burn-in headers. |
| **Exfiltration Defense-in-Depth** | **VPC Service Controls** perimeter around PHI projects (`restricted.googleapis.com`) + **Assured Workloads** (`gcp.resourceLocations` + CMEK). | **IAM least-privilege roles + VPC Firewall egress rules alone**: IAM cannot stop a phished principal or compromised service account token from calling `bq extract` or `gcloud storage cp` from an external network to copy PHI into a personal GCP project. |
| **7-Year Immutable Audit Archive** | Organization-level **aggregated log sink** (`--include-children`) writing to a CMEK-encrypted **Cloud Storage bucket with a locked Retention Policy (Bucket Lock)** and lifecycle tiering to Archive. | **Project-level log sinks** or **Cloud Logging `_Default` bucket**: Project Owners can delete or disable project-level sinks, and Cloud Logging buckets max out at 3,650 days without WORM SEC-17a-4 / HIPAA Bucket Lock immutability guarantees at Archive storage price points. |

---

## 7. Deep-Dive Reference Cross-Links

- **Hybrid Connectivity & 99.99% Topologies**: [`hybrid-cloud-interconnect.md`](../../reference/networking/hybrid-cloud-interconnect.md) · [`shared-vpc-topology.md`](../../reference/networking/shared-vpc-topology.md) · [`private-service-connect.md`](../../reference/networking/private-service-connect.md)
- **HIPAA Governance, Perimeters & Encryption**: [`resource-hierarchy-and-org-policy.md`](../../reference/security/resource-hierarchy-and-org-policy.md) · [`vpc-service-controls-perimeters.md`](../../reference/security/vpc-service-controls-perimeters.md) · [`cloud-kms-and-cmek.md`](../../reference/security/cloud-kms-and-cmek.md) · [`iam-access-control.md`](../../reference/security/iam-access-control.md)
- **Compute, Databases & Migration**: [`migration-to-google-cloud.md`](../../reference/architecture/migration-to-google-cloud.md) · [`gke-cluster-architecture.md`](../../reference/compute/gke-cluster-architecture.md) · [`alloydb-for-postgresql.md`](../../reference/data-and-storage/alloydb-for-postgresql.md) · [`bigquery-analytics-lakehouse.md`](../../reference/data-and-storage/bigquery-analytics-lakehouse.md)
- **Sibling Case Dossiers**: [Vanguard Stream Media](../vanguard-stream-media/index.md) · [HarborLine Omnichannel Retail](../harborline-omnichannel-retail/index.md) · [ApexDrive Connected Mobility](../apexdrive-connected-mobility/index.md)

---

## Attribution & Provenance

- **Provenance Class**: First-party clean-room enterprise scenario (`clean-room`)
- **Copyright**: Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
- **License**: [Creative Commons Attribution 4.0 International (`CC-BY-4.0`)](https://creativecommons.org/licenses/by/4.0/)
