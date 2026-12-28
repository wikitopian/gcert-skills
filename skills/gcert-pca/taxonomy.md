# Professional Cloud Architect Decision Taxonomy (`skill://gcert-pca/taxonomy.md`)

Master visual decision trees and corpus map for the **Google Cloud Professional Cloud Architect** (`gcert-pca`) Deep Skill. Return to [`SKILL.md`](SKILL.md) for query recipes or inspect [`catalog.json`](catalog.json) for machine-readable indexes.

---

## 1. Compute & Container Selection Decision Tree

```mermaid
flowchart TD
    START["Workload Compute Selection"] --> LIFT{"Zero-refactor VMware / COTS OS / BYOL?"}
    LIFT -->|"vSphere/vSAN/NSX cluster"| GCVE["Google Cloud VMware Engine (GCVE)"]
    LIFT -->|"Custom OS / Sole-Tenant BYOL"| GCE["Compute Engine VMs / MIGs"]
    LIFT -->|"Containerized or modern code"| PATTERN{"Execution Pattern?"}

    PATTERN -->|"Massive parallel HPC / Spot queue"| BATCH["Google Cloud Batch"]
    PATTERN -->|"Run-to-completion script (<24h)"| CRJ["Cloud Run Jobs"]
    PATTERN -->|"Stateless HTTP / gRPC / Event API"| K8SNEED{"Need K8s APIs, Service Mesh, or DaemonSets?"}

    K8SNEED -->|"No (Minimize ops overhead)"| CRUN["Cloud Run Services (Serverless default)"]
    K8SNEED -->|"Yes"| NODECTL{"Need privileged nodes, custom kernel, or gVisor?"}
    NODECTL -->|"No (Managed node ops)"| GKEA["GKE Autopilot"]
    NODECTL -->|"Untrusted multi-tenant code"| GKESB["GKE Autopilot/Standard + GKE Sandbox (gVisor)"]
    NODECTL -->|"Custom kernel / raw host control"| GKES["GKE Standard"]
```

---

## 2. Database & Storage Selection Decision Tree

```mermaid
flowchart TD
    DATA["Data & Storage Workload"] --> SHAPE{"Structured vs. Unstructured?"}
    SHAPE -->|"Unstructured blobs / backups / media"| POSIX{"Shared POSIX NFS mount needed?"}
    POSIX -->|"Yes (GKE RWX / HPC)"| FILE["Filestore / Parallelstore"]
    POSIX -->|"No (Object API + lifecycle/Autoclass)"| GCS["Cloud Storage (Standard / Nearline / Coldline / Archive)"]

    SHAPE -->|"Structured / Semi-Structured"| MODE{"Transactional (OLTP) vs. Analytical (OLAP)?"}
    MODE -->|"Petabyte SQL OLAP / BI / ML"| BQ["BigQuery (+ BigLake / BI Engine)"]
    MODE -->|"Sub-ms ephemeral cache / sessions"| MEM["Memorystore for Redis / Valkey"]
    MODE -->|"Operational NoSQL"| NOSQL{"Access Pattern & Scale?"}
    NOSQL -->|"Mobile/web sync, JSON docs, <1M ops"| FIRE["Firestore"]
    NOSQL -->|"Wide-column time-series/IoT, >10k ops/s @ <10ms"| BT["Cloud Bigtable"]

    MODE -->|"Relational SQL (ACID)"| REL{"Global multi-region writes & 99.999% SLA?"}
    REL -->|"Yes (Horizontal scale)"| SPAN["Cloud Spanner"]
    REL -->|"No (Regional HA)"| ENGINE{"Engine & Throughput?"}
    ENGINE -->|"Enterprise PostgreSQL + HTAP + pgvector"| ALLOY["AlloyDB for PostgreSQL"]
    ENGINE -->|"Standard MySQL / PostgreSQL / SQL Server (<64 TB)"| CSQL["Cloud SQL Enterprise / Enterprise Plus"]
```

---

## 3. Hybrid, Private Connectivity & Load Balancing Decision Tree

```mermaid
flowchart TD
    NET["Networking & Connectivity"] --> KIND{"Design Problem?"}

    KIND -->|"On-Premises to GCP Hybrid"| BW{"Bandwidth & SLA Requirement?"}
    BW -->|"<= 3 Gbps/tunnel, fast setup over internet"| HAVPN["HA VPN (2 interfaces, 99.99% SLA w/ BGP)"]
    BW -->|"50 Mbps - 50 Gbps via carrier"| PIC["Partner Interconnect (4 VLANs across 2 metros = 99.99%)"]
    BW -->|"10 - 200+ Gbps direct colocation"| DIC["Dedicated Interconnect (+ HA VPN / MACsec encryption)"]

    KIND -->|"Cross-VPC / SaaS Private Access"| OVERLAP{"Overlapping CIDRs or Producer/Consumer Boundary?"}
    OVERLAP -->|"Central IT network governance across teams"| SVPC["Shared VPC (Host + Service Projects)"]
    OVERLAP -->|"Overlapping CIDRs or unidirectional SaaS API"| PSC["Private Service Connect (Endpoints / Backends)"]
    OVERLAP -->|"Non-overlapping bidirectional full mesh (<25 VPCs)"| PEER["VPC Network Peering"]

    KIND -->|"Traffic Ingress Load Balancing"| LAYER{"Protocol & Scope?"}
    LAYER -->|"Global HTTP(S) / WAF / CDN"| GALB["Global External Application LB (+ Cloud Armor + CDN)"]
    LAYER -->|"Global TCP/TLS termination (non-HTTP)"| GPROXY["Global External Proxy Network LB"]
    LAYER -->|"Preserve client IP / UDP / all ports"| PASS["External/Internal Passthrough Network LB"]
```

---

## 4. Zero-Trust Security, Data Perimeter & Encryption Decision Tree

```mermaid
flowchart TD
    SEC["Security & Governance Requirement"] --> GOAL{"Primary Threat / Control?"}
    GOAL -->|"Who can call an API?"| IAM["IAM Allow + IAM Deny + PAM (JIT elevation)"]
    GOAL -->|"Which resource configs are legal?"| ORGPOL["Organization Policy Constraints (e.g., no public IPs, region lock)"]
    GOAL -->|"Block data exfiltration via stolen credentials"| VPCSC["VPC Service Controls Perimeter (+ Access Context Manager)"]
    GOAL -->|"External IdP workloads (AWS/GitHub/On-Prem) w/o keys"| WIF["Workload Identity Federation (Zero SA JSON keys)"]
    GOAL -->|"Encryption key custody"| KEYS{"Compliance Key Mandate?"}
    KEYS -->|"Customer-controlled rotation Schedule"| CMEK["Cloud KMS (Software CMEK)"]
    KEYS -->|"FIPS 140-3 Level 3 hardware backing"| HSM["Cloud HSM"]
    KEYS -->|"Keys never leave external on-prem/3rd-party vault"| EKM["Cloud External Key Manager (Cloud EKM)"]
```

---

## 5. Complete Skill Directory

### Exam Domain Sections (`sections/`)
1. [Section 1: Designing and Planning a Cloud Solution Architecture](sections/01-designing-and-planning/index.md)
2. [Section 2: Managing and Provisioning a Cloud Solution Infrastructure](sections/02-managing-and-provisioning/index.md)
3. [Section 3: Designing for Security and Compliance](sections/03-security-and-compliance/index.md)
4. [Section 4: Analyzing and Optimizing Technical and Business Processes](sections/04-analyzing-and-optimizing-processes/index.md)
5. [Section 5: Managing Implementation](sections/05-managing-implementation/index.md)
6. [Section 6: Ensuring Solution and Operations Excellence](sections/06-operations-excellence/index.md)

### Enterprise Case-Study Teardowns (`case-studies/`)
- [Meridian EHR Health (Healthcare HIPAA Colocation Exit)](case-studies/meridian-ehr-health/index.md)
- [Vanguard Stream Media (Global Transcoding, DRM & Multimodal GenAI)](case-studies/vanguard-stream-media/index.md)
- [HarborLine Omnichannel Retail (Global Spanner POS & Edge Autonomy)](case-studies/harborline-omnichannel-retail/index.md)
- [ApexDrive Connected Mobility (High-Scale Vehicle Telemetry & Predictive ML)](case-studies/apexdrive-connected-mobility/index.md)

### Portable Assessment Decks (`decks/`)
- **Diagnostic**: [`pca-trailhead-diagnostic.md`](decks/diagnostic/pca-trailhead-diagnostic.md)
- **Case-Study Split-Screen Clinics**:
  - [`meridian-ehr-clinic.md`](decks/clinics/meridian-ehr-clinic.md)
  - [`vanguard-media-clinic.md`](decks/clinics/vanguard-media-clinic.md)
  - [`harborline-retail-clinic.md`](decks/clinics/harborline-retail-clinic.md)
  - [`apexdrive-iot-clinic.md`](decks/clinics/apexdrive-iot-clinic.md)
- **Domain Adversarial Clinics**:
  - [`01-architecture-tradeoffs.md`](decks/clinics/01-architecture-tradeoffs.md)
  - [`02-networking-and-compute.md`](decks/clinics/02-networking-and-compute.md)
  - [`03-security-vpc-sc-iam.md`](decks/clinics/03-security-vpc-sc-iam.md)
  - [`04-finops-dr-optimization.md`](decks/clinics/04-finops-dr-optimization.md)
  - [`05-iac-cicd-api-delivery.md`](decks/clinics/05-iac-cicd-api-delivery.md)
  - [`06-sre-slo-observability.md`](decks/clinics/06-sre-slo-observability.md)
- **Full 50-Question Proctored-Scale Benchmark Mock**:
  - [`pca-mock-01.md`](decks/mocks/pca-mock-01.md)
