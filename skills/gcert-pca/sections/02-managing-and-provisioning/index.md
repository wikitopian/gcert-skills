# Section 2: Managing and Provisioning a Cloud Solution Infrastructure (`~17.5%` Exam Weight)

**Navigation**: [Skill Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Prev: Section 1 — Designing and Planning](../01-designing-and-planning/index.md) · [Adversarial Clinic (`02-networking-and-compute.md`)](../../decks/clinics/02-networking-and-compute.md) · [Next: Section 3 — Security and Compliance](../03-security-and-compliance/index.md)

Section 2 (`~17.5%` of exam score) tests deep infrastructure topology precision across Google Cloud's global software-defined network (Andromeda), hybrid interconnect SLAs, L4/L7 load balancing planes, compute/container execution runtimes, and block/file/object storage provisioning.

---

## 1. Official Blueprint Objective Breakdown (`2.1` – `2.5`)

| Objective | Principal-Architect Engineering Scope | Google Cloud Control-Plane Anchors |
| :--- | :--- | :--- |
| **`2.1` Configuring network topologies** | Architect multi-project Shared VPCs, RFC 1918 IPAM allocation (including GKE secondary ranges), cross-VPC service publishing across overlapping CIDRs, hybrid `99.99%` SLA circuits, dynamic BGP failover, and L4/L7 load balancing. | Shared VPC, Private Service Connect (PSC), Dedicated/Partner Interconnect, HA VPN, Cloud Router, Cloud NAT, Global/Regional Cloud Load Balancing, Cloud DNS peering/forwarding. |
| **`2.2` Configuring individual storage systems** | Provision block, shared POSIX file, and object storage matched to durability, throughput/IOPS decoupling, regional vs. dual-region `15-min` RPO replication, and automated lifecycle transitions. | Hyperdisk (`Balanced`, `Extreme`, `Throughput`, `ML`), Persistent Disk, Local SSD, Filestore (`Zonal`, `Enterprise`), Parallelstore, Cloud Storage Autoclass & OLM. |
| **`2.3` Configuring compute systems** | Select and harden VM families, preemptible/Spot capacity, stateful vs. stateless Regional MIGs, GKE Autopilot vs. Standard clusters, Dataplane V2, Workload Identity, and serverless Cloud Run concurrency/VPC egress. | Compute Engine MIGs, Sole-Tenant Nodes, GCVE, GKE (`Autopilot`, `Standard`, `GKE Sandbox`), Cloud Run (`Direct VPC Egress`), Google Cloud Batch. |
| **`2.4` Automating resource provisioning** | Eliminate ClickOps via declarative Infrastructure as Code, immutable golden VM images, startup metadata templates, and policy-validated deployment pipelines. | Infrastructure Manager / Terraform, Packer golden images, OS Config / VM Manager, Config Connector. |
| **`2.5` Managing provisioned infrastructure** | Execute zero-downtime rolling/canary MIG updates, live-migration maintenance policies, GKE release channels and surge/blue-green node upgrades, and quota/IP exhaustion mitigation. | Regional MIG Rolling Updates (`maxSurge`, `maxUnavailable`), GKE Release Channels (`Rapid`, `Regular`, `Stable`), Non-RFC 1918 / Class E Pod CIDRs. |

---

## 2. Compute & Container Provisioning Spectrum

![Architectural decision flow across Cloud Run, GKE Autopilot/Standard, Compute Engine MIGs, Batch, and Google Cloud VMware Engine — Labels: Serverless (Lowest Ops Overhead), Kubernetes Portable Containers, VM & Bare-Metal Control, Cloud Run Services, Cloud Run Jobs & Functions, App Engine (Legacy PaaS), GKE Autopilot, GKE Standard, GKE Sandbox (gVisor), Compute Engine & MIGs, Google Cloud Batch, Google Cloud VMware Engine, Default App, Jobs/Events, Legacy PaaS, Default K8s, Node Control, Isolation](../../images/compute-selection-matrix.webp "Compute & Container Decision Spectrum: Architectural decision flow across Cloud Run, GKE Autopilot/Standard, Compute Engine MIGs, Batch, and Google Cloud VMware Engine")
<!-- image-meta: {"file":"../../images/compute-selection-matrix.webp","skill":"gcert-pca","section":"Compute & Container Decision Spectrum","width":1920,"height":1120,"caption":"Architectural decision flow across Cloud Run, GKE Autopilot/Standard, Compute Engine MIGs, Batch, and Google Cloud VMware Engine","labels":["Serverless (Lowest Ops Overhead)","Kubernetes Portable Containers","VM & Bare-Metal Control","Cloud Run Services","Cloud Run Jobs & Functions","App Engine (Legacy PaaS)","GKE Autopilot","GKE Standard","GKE Sandbox (gVisor)","Compute Engine & MIGs","Google Cloud Batch","Google Cloud VMware Engine","Default App","Jobs/Events","Legacy PaaS","Default K8s","Node Control","Isolation","IaaS VMs","HPC/Batch","Lift-Shift","Need K8s Mesh","Privileged Node","Raw OS/BYOL"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

| Runtime | Node & OS Management | Scaling Unit & Latency | Ideal Architectural Fit | Key Provisioning Detail |
| :--- | :--- | :--- | :--- | :--- |
| **[Cloud Run](../../reference/compute/cloud-run-serverless.md)** (`Services` & `Jobs`) | 100% Google-managed serverless microVMs | Container instance (`0 -> 1000s` in seconds; up to `1000` concurrent requests/instance) | Stateless HTTP/gRPC APIs, Eventarc consumers, scheduled/parallel run-to-completion jobs (`< 24h`). | Use **Direct VPC Egress** (lower latency, no proxy VM cost vs. legacy Serverless VPC Access connectors) and `--min-instances` to eliminate cold starts. |
| **[GKE Autopilot](../../reference/compute/gke-cluster-architecture.md)** | Google manages control plane **and** worker nodes, hardening, and security defaults | Per-Pod vCPU/RAM/GPU request billing | Default Kubernetes choice when teams need K8s manifests, Gateway API, Cloud Service Mesh, or stateful operators without node management toil. | Enforces Workload Identity, Shielded Nodes, and blocks raw host `privileged: true` pods; supports **GKE Sandbox (`gVisor`)** and GPU/TPU workloads. |
| **[GKE Standard](../../reference/compute/gke-cluster-architecture.md)** | Google manages control plane; customer manages Node Pools | GCE VM node (`Cluster Autoscaler` + `Node Auto-Provisioning`) | Workloads requiring custom Linux kernel sysctls, privileged host-network agents, custom OS images, or specialized local-SSD topologies. | Always deploy **VPC-native** clusters (Alias IPs) with **GKE Dataplane V2** (`Cilium`/eBPF built-in `NetworkPolicy`) and **Private Nodes**. |
| **[Compute Engine & Regional MIGs](../../reference/compute/compute-engine-and-migs.md)** | Customer manages guest OS, patching (`VM Manager`), and image lifecycle | VM instance across 3 zones (`Regional MIG` autoscaling on CPU, LB utilization, Cloud Monitoring metric, or schedule) | COTS binaries, Windows Server / SQL Server, custom kernel modules, GPU VMs (`OnHostMaintenance: TERMINATE`), BYOL physical-core licenses (**Sole-Tenant Nodes**). | Use **Proactive** update mode with `maxUnavailable = 0` and `maxSurge >= 3` (at least 1 per zone) for zero-capacity-drop rolling replacements; use **Stateful MIGs** to preserve per-VM disk/IP/metadata across autohealing. |
| **Google Cloud Batch** | Managed batch scheduler over GCE / Spot VMs | Task / Job array | Massively parallel genomics, Monte Carlo financial simulations, media transcoding queues. | Native Spot VM orchestration, automatic retry on preemption, and GCS/Filestore volume mounting without running a 24/7 Slurm or K8s cluster. |

---

## 3. VPC Topologies, Overlapping CIDRs & Private Service Connect

![Shared VPC host/service topology paired with Private Service Connect endpoints and backends across overlapping RFC 1918 CIDRs — Labels: Shared VPC Host Project (10.10.0.0/16), Acquired / Producer VPC (Overlapping 10.10.0.0/16), Google Managed APIs & SaaS, Service Project A: GKE, Service Project B: Cloud Run, PSC Endpoint (10.10.50.10), PSC for Google APIs, PSC Service Attachment, Internal Passthrough/App LB, Storage & BigQuery APIs, Consumer, Endpoint, VIP, Producer, Backend, Managed, HTTPS, PSC Tunnel](../../images/shared-vpc-psc-hub-spoke.webp "VPC & Private Service Connect: Shared VPC host/service topology paired with Private Service Connect endpoints and backends across overlapping RFC 1918 CIDRs")
<!-- image-meta: {"file":"../../images/shared-vpc-psc-hub-spoke.webp","skill":"gcert-pca","section":"VPC & Private Service Connect","width":1920,"height":1120,"caption":"Shared VPC host/service topology paired with Private Service Connect endpoints and backends across overlapping RFC 1918 CIDRs","labels":["Shared VPC Host Project (10.10.0.0/16)","Acquired / Producer VPC (Overlapping 10.10.0.0/16)","Google Managed APIs & SaaS","Service Project A: GKE","Service Project B: Cloud Run","PSC Endpoint (10.10.50.10)","PSC for Google APIs","PSC Service Attachment","Internal Passthrough/App LB","Storage & BigQuery APIs","Consumer","Endpoint","VIP","Producer","Backend","Managed","HTTPS","PSC Tunnel","Producer NAT","TLS","Private VIP"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### 3.1 Multi-Project & Cross-VPC Connectivity Comparison

| Pattern | CIDR Overlap Allowed? | Transitive? | Directionality & Blast Radius | When to Select on the PCA Exam |
| :--- | :--- | :--- | :--- | :--- |
| **[Shared VPC](../../reference/networking/shared-vpc-topology.md)** (`Host` + `Service` Projects) | N/A (Single shared RFC 1918 network) | Native single VPC | Central NetOps owns Host VPC, subnets, routes, firewalls, and Interconnect; App teams deploy VMs/GKE into delegated subnets via subnet-level `roles/compute.networkUser`. | **Default enterprise standard** inside one Organization when central networking governs IPAM and hybrid connectivity for multiple application teams. |
| **VPC Network Peering** | **No** (Fails if any subnet overlaps across peers) | **No** (`A <-> B` and `B <-> C` never routes `A <-> C`) | Bidirectional L3 full-subnet visibility between two VPCs; strict `25`-peering-group quota ceiling and shared dynamic/subnet route tables. | Low-latency, full-mesh private L3 communication between a small number of non-overlapping VPCs (e.g., managed service producer VPC with unique CIDR). |
| **[Private Service Connect (PSC)](../../reference/networking/private-service-connect.md)** | **Yes** (Producer NAT translates consumer IPs) | Endpoint-local VIP (or propagated via NCC / Hybrid) | **Unidirectional, service-granular** (`Consumer PSC Endpoint / Backend -> Producer Service Attachment -> Internal LB`); zero full-VPC exposure and no 25-peer mesh ceiling. | Acquired company with **overlapping `10.0.0.0/8` CIDRs**, third-party SaaS / multi-org API publishing, or custom internal VIPs for Google APIs (`private.googleapis.com` / `restricted.googleapis.com`). |

- **IP Exhaustion Mitigation for GKE**: A `/24` node subnet (`252` usable node IPs) quickly starves if Pods also consume scarce corporate RFC 1918 space. Assign **Privately Used Public IPs (PUPI)** or **Class E (`240.0.0.0/4`) / CGNAT (`100.64.0.0/10`)** ranges as secondary Pod Alias CIDRs, combined with **IP Masquerade Agent** (or Cloud NAT) when Pods talk to on-premises hosts that only route corporate RFC 1918 ranges.
- **Private Outbound Access Without External IPs**:
  - Reaching **Google APIs** (`storage.googleapis.com`, `bigquery.googleapis.com`): Enable **Private Google Access (PGA)** on the subnet or create a **PSC Endpoint for Google APIs** (no Cloud NAT charges, traffic never touches the public internet).
  - Reaching **External Internet Endpoints** (OS package mirrors, third-party webhooks): Provision **Public Cloud NAT** (outbound-only SNAT; blocks unsolicited inbound internet connections).

---

## 4. Hybrid Connectivity (`99.99%` vs. `99.9%` SLA) & Cloud Load Balancing

![99.99% SLA Dedicated Interconnect topology across two metropolitan Edge Availability Domains alongside HA VPN over Cloud Router dynamic BGP — Labels: On-Premises Data Centers, 2x Metro Colocation Facilities (2 EADs each), Google Cloud VPC (Global Dynamic Routing Mode), On-Prem Router Metro A, On-Prem Router Metro B, 2x Dedicated/Partner VLANs, HA VPN over Interconnect, Cloud Router (us-east4), Cloud Router (us-central1), Multi-Region Workloads, DC-East, DC-Central, Metro A, Encrypted, Metro B, Region A, Region B, Compute](../../images/hybrid-connectivity-ha.webp "Hybrid & Multicloud Connectivity: 99.99% SLA Dedicated Interconnect topology across two metropolitan Edge Availability Domains alongside HA VPN over Cloud Router dynamic BGP")
<!-- image-meta: {"file":"../../images/hybrid-connectivity-ha.webp","skill":"gcert-pca","section":"Hybrid & Multicloud Connectivity","width":1920,"height":1120,"caption":"99.99% SLA Dedicated Interconnect topology across two metropolitan Edge Availability Domains alongside HA VPN over Cloud Router dynamic BGP","labels":["On-Premises Data Centers","2x Metro Colocation Facilities (2 EADs each)","Google Cloud VPC (Global Dynamic Routing Mode)","On-Prem Router Metro A","On-Prem Router Metro B","2x Dedicated/Partner VLANs","HA VPN over Interconnect","Cloud Router (us-east4)","Cloud Router (us-central1)","Multi-Region Workloads","DC-East","DC-Central","Metro A","Encrypted","Metro B","Region A","Region B","Compute","2x Circuits","BGP","Global Routes"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

### 4.1 Hybrid Connectivity Matrix ([Hybrid Interconnect Reference](../../reference/networking/hybrid-cloud-interconnect.md))

| Connectivity Option | Bandwidth | `99.99%` Production SLA Topology Requirement | Built-In Wire Encryption | Primary Exam Trigger |
| :--- | :--- | :--- | :--- | :--- |
| **HA VPN** | Up to `3 Gbps` per tunnel (`250k pps`) | `1` HA VPN gateway (`2` interfaces) connected via **2 IPsec tunnels** (`active/active` or `active/passive`) to peer gateway(s) + **Cloud Router dynamic BGP**. | **Yes** (`IPsec` IKEv2 over internet or over Interconnect). | Fast provisioning (minutes, no physical cross-connect), modest bandwidth, or backup path for Interconnect. (Classic VPN is deprecated—never select it!) |
| **Partner Interconnect** | `50 Mbps` – `50 Gbps` per VLAN attachment | **4 VLAN attachments** across **2 distinct metropolitan areas** (`2` Edge Availability Domains per metro) terminating on Cloud Routers in `2` GCP regions + **Global Dynamic Routing**. (`2` EADs in `1` metro = `99.9%` SLA only!) | Unencrypted VLAN by default -> layer **HA VPN over Cloud Interconnect** for IPsec encryption. | Private carrier circuit needed, customer data center is **not** physically colocated in a Google Interconnect facility, or sub-10 Gbps capacity. |
| **Dedicated Interconnect** | `10 Gbps` or `100 Gbps` physical circuits (`up to 8 × 10G` or `2 × 100G` per bundle) | **4 physical connections across 2 distinct metros** (`2` connections in EAD 1 + EAD 2 of Metro A, `2` connections in EAD 1 + EAD 2 of Metro B) + Cloud Routers in `2` regions + **Global Dynamic Routing**. | Unencrypted fiber cross-connect by default -> enable **MACsec for Cloud Interconnect** (L2 line-rate) or **HA VPN over Interconnect** (L3 IPsec). | `>= 10 Gbps` high-volume hybrid throughput where customer equipment sits inside (or dark-fiber extends into) a Google colocation PoP. |
| **Cross-Cloud Interconnect** | `10 Gbps` or `100 Gbps` | Redundant connections across two metros/locations directly into AWS, Azure, OCI, or Alibaba Cloud. | **MACsec** or **HA VPN** overlay. | High-bandwidth multicloud lakehouse, AI training, or migration traffic avoiding public internet egress. |

> [!IMPORTANT]
> Set the VPC's **Dynamic Routing Mode** to **`Global`** whenever Cloud Routers in Region A must advertise learned on-premises routes to subnets and workloads running in Region B (and enable failover across regions if Region A's Interconnect drops). In `Regional` dynamic routing mode, Cloud Router only programs routes for subnets in its own region.

### 4.2 Cloud Load Balancing Decision Matrix ([Load Balancing Reference](../../reference/networking/cloud-load-balancing-selection.md))

![Global External Application Load Balancer terminating Anycast TLS at Google POPs with Cloud Armor WAF, Cloud CDN, and multi-region backends — Labels: Google Global Edge POPs, Multi-Region & Hybrid Backend Services, Global Clients, Global External App LB, Google Cloud Armor, Cloud CDN / Media CDN, Serverless NEG (us & eu), GKE Container-Native / MIG, Cloud Storage Backend Bucket, Hybrid Connectivity NEG, Clients, L7 HTTPS, WAF/DDoS, Edge Cache, Serverless, Containers/VMs, Static, On-Premises](../../images/global-load-balancing-armor.webp "Load Balancing & Edge Security: Global External Application Load Balancer terminating Anycast TLS at Google POPs with Cloud Armor WAF, Cloud CDN, and multi-region backends")
<!-- image-meta: {"file":"../../images/global-load-balancing-armor.webp","skill":"gcert-pca","section":"Load Balancing & Edge Security","width":1920,"height":1120,"caption":"Global External Application Load Balancer terminating Anycast TLS at Google POPs with Cloud Armor WAF, Cloud CDN, and multi-region backends","labels":["Google Global Edge POPs","Multi-Region & Hybrid Backend Services","Global Clients","Global External App LB","Google Cloud Armor","Cloud CDN / Media CDN","Serverless NEG (us & eu)","GKE Container-Native / MIG","Cloud Storage Backend Bucket","Hybrid Connectivity NEG","Clients","L7 HTTPS","WAF/DDoS","Edge Cache","Serverless","Containers/VMs","Static","On-Premises","Anycast 443","Pre-filter","Cache Hit","Dynamic","Pod IP","Origin Fill","Hybrid"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

| Load Balancer | Layer & Proxy Model | Scope / Network Tier | Preserves Raw L3 Client Source IP? | Decisive Capability |
| :--- | :--- | :--- | :--- | :--- |
| **Global External Application LB** | L7 Envoy Proxy (`HTTP`, `HTTPS`, `HTTP/2`, `HTTP/3`, `gRPC`, `WebSocket`) | Global Anycast VIP (`Premium Tier`) | No (terminates TCP/TLS at Google Edge PoP; injects original client IP in `X-Forwarded-For` header) | Closest-healthy-region global routing, URL/host/header routing, **Cloud Armor WAF**, **Cloud CDN**, **IAP**, Serverless/Container-Native/Hybrid NEGs. |
| **Regional External Application LB** | L7 Envoy Proxy (`HTTP(S)`) | Single Region (`Standard` or `Premium` Tier) | No (`X-Forwarded-For`) | Strict **regulatory TLS jurisdiction residency** (TLS termination and proxy inspection never leave the regulated country/region). |
| **Global External Proxy Network LB** | L4 Envoy Proxy (`TCP` / `SSL` non-HTTP) | Global Anycast VIP (`Premium Tier`) | No (appends **PROXY protocol v1** header if backend needs client IP) | Global Anycast multi-region failover + edge SSL offload for non-HTTP TCP protocols (MQTT, custom TLS framing, gaming TCP). |
| **External / Internal Passthrough Network LB** | L4 Andromeda/Maglev Packet Passthrough (`TCP`, `UDP`, `ESP`, `ICMP` — all ports) | Single Region | **Yes** (Backend VM receives unmodified packet with original client source IP and destination VIP) | **UDP** workloads, VoIP/gaming, IPsec/firewall virtual appliances (`all-ports` next-hop), or mTLS pass-through where backend must terminate client TLS and read raw L3 client IP. |
| **Cross-Region / Regional Internal Application LB** | L7 Envoy Proxy (`HTTP(S)`, `gRPC`) | Internal RFC 1918 VIP (Single or Multi-Region) | No (`X-Forwarded-For`) | Private microservice L7 routing, traffic splitting/canarying, mTLS, and PSC Service Attachment publishing. |

---

## 5. Storage Provisioning Nuances (`Block`, `File`, `Object`)

- **Hyperdisk vs. Persistent Disk**: Modern `C3`, `C4`, `N4`, `M3`, and `A3` machine series pair with **Google Cloud Hyperdisk** (`Hyperdisk Balanced`, `Hyperdisk Extreme`, `Hyperdisk Throughput`, `Hyperdisk ML`), allowing you to provision and dynamically tune **IOPS and throughput independently of disk capacity** without over-allocating multi-terabyte empty volumes just to buy IOPS. (**Hyperdisk ML** allows read-only multi-writer attachment of massive model weight datasets across up to thousands of GPU/TPU VMs simultaneously.)
- **Local SSD**: Physically attached NVMe scratch storage delivering sub-millisecond latency and multi-million IOPS—strictly **ephemeral** (wiped if the VM stops or experiences a host error; blocks live migration on certain configs unless explicitly handled). Use only for stateless scratch caches, Spark shuffle, or replicated database caches.
- **[Cloud Storage](../../reference/data-and-storage/cloud-storage-classes-and-lifecycle.md) Classes & Replication**:
  - `Standard` (0-day min, $0 retrieval) -> `Nearline` (30-day min, ~1/month) -> `Coldline` (90-day min, ~1/quarter) -> `Archive` (365-day min, `<1/year`; online millisecond first-byte latency—no multi-hour glacier thaw!).
  - When access frequency across buckets is unpredictable, enable **Autoclass** so Google automatically transitions untouched objects down to Archive and promotes re-read objects back to Standard with **zero retrieval fees or early-deletion penalties**.
  - For strict cross-region compliance (`RPO <= 15 minutes`) over unstructured objects, provision a **Dual-Region bucket with Turbo Replication** enabled (standard asynchronous dual/multi-region replication does not carry the 15-minute RPO SLA).

---

## 6. Constraint-Keyword -> Google-Recommended Architecture Trigger Table

| Exam Scenario Qualifier / Constraint Keyword | Winning Google Cloud Architecture | Plausible Runner-Up (Why It Loses) |
| :--- | :--- | :--- |
| *"Central IT manages subnets, firewalls, and Interconnect while 15 product teams manage their own GKE and VMs in isolated billing/quota projects"* | **Shared VPC** (`1` Host Project + `15` Service Projects with subnet-level `roles/compute.networkUser`) | **15 Standalone VPCs connected via VPC Peering** (Hits 25-peer full-mesh limits, breaks transitivity to on-prem Interconnect without extra NVA/VPN hops, duplicates firewall governance). |
| *"Expose an internal microservice to a newly acquired subsidiary whose VPC uses the exact same `10.10.0.0/16` CIDR"* | **Private Service Connect (PSC)** (`Service Attachment` on Producer Internal LB + `PSC Endpoint` in Consumer VPC) | **VPC Network Peering** or **HA VPN** (Both fail routing checks when source and destination RFC 1918 subnets overlap without NAT). |
| *"Hybrid connectivity requiring 25 Gbps bandwidth, a 99.99% availability SLA, and wire-level encryption"* | **Dedicated Interconnect: 4 × 10 Gbps circuits across 2 metros (2 EADs each) + Global Dynamic Routing + MACsec (or HA VPN over Interconnect)** | **2 × 10 Gbps Dedicated Interconnects in a single colocation metro** (Single-metro 2-EAD topology only qualifies for the `99.9%` SLA, failing `99.99%`). |
| *"Hybrid connectivity needing 500 Mbps private link with 99.99% SLA; company has no presence in a Google colocation facility"* | **Partner Interconnect: 4 VLAN attachments across 2 metros + Cloud Routers in 2 regions + Global Dynamic Routing** | **Dedicated Interconnect** (Minimum `10 Gbps` physical port and requires customer presence inside a Google colocation PoP). |
| *"Global HTTPS web application needing single Anycast IPv4/IPv6 VIP, DDoS/WAF protection, and automatic failover between `us-central1` and `europe-west1`"* | **Global External Application Load Balancer (Premium Network Tier) + Cloud Armor** | **Regional External Application LB (Standard Tier)** (Standard Tier IPs are regional only—cannot provide a single global Anycast VIP across continents). |
| *"UDP multiplayer game traffic (or mTLS pass-through) that must preserve the raw L3 client source IP packet header to backend VMs"* | **External Passthrough Network Load Balancer** | **Global External Proxy Network LB** (Terminates TCP/TLS only—does not support UDP and rewrites packet source IP to proxy IP). |
| *"Regulatory mandate requires TLS termination to occur strictly inside Frankfurt (`europe-west3`), never at an edge PoP in another country"* | **Regional External Application Load Balancer in `europe-west3`** | **Global External Application LB** (Anycast terminates client TLS at the geographically nearest Google Edge PoP worldwide before backhauling). |
| *"Private VMs with no external IPs must download OS patches from `apt`/`yum` internet mirrors AND write to Cloud Storage"* | **Public Cloud NAT** (for internet mirrors) + **Subnet Private Google Access** (for Cloud Storage) | **Assign ephemeral external IPs** (Violates security policy) or **route GCS traffic through Cloud NAT** (Wastes per-GB Cloud NAT processing charges when PGA is free). |
| *"Zero-downtime VM image rollout across a Regional Managed Instance Group with strict no-capacity-reduction mandate"* | **Regional MIG Proactive Rolling Replace with `maxUnavailable = 0` and `maxSurge = 3` (1 per zone)** | **Opportunistic update** (Leaves old VMs running indefinitely until autoscaling/failure) or **`maxUnavailable > 0`** (Drops active serving capacity below target during rollout). |
| *"Run Kubernetes workloads including untrusted third-party tenant containers with strong kernel-syscall isolation and zero node ops"* | **GKE Autopilot with GKE Sandbox (`runtimeClassName: gvisor`)** | **Default GKE Standard Linux namespaces** (Containers share the host Linux kernel directly without a user-space kernel interception boundary). |
| *"GKE cluster running out of corporate RFC 1918 Pod IPs while nodes still communicate over Shared VPC to on-premises"* | **Non-RFC 1918 secondary Pod CIDR (`240.0.0.0/4` Class E or PUPI) + IP Masquerade Agent (`ip-masq-agent`)** | **Expand primary corporate RFC 1918 `/16` allocation** (Impossible when enterprise IPAM has zero contiguous RFC 1918 space left). |
| *"Scale-up database VM needs 120,000 IOPS on only a 500 GB data volume without paying for 10+ TB of unused disk capacity"* | **Hyperdisk Extreme (or Hyperdisk Balanced high-IOPS configuration)** | **Standard Zonal SSD Persistent Disk (`pd-ssd`)** (Legacy PD IOPS scale linearly per provisioned GB, forcing massive over-provisioning of capacity). |

---

## 7. Distractor Trap Clinic ("Why Plausible Option B Fails on Google's Exam")

1. **Trap: Assuming VPC Network Peering Is Transitive**
   - *Plausible Distractor*: *"Peer `VPC-Spoke-A` to `VPC-Hub` and `VPC-Hub` to `VPC-Spoke-B` (or terminate HA VPN in `VPC-Hub`) so `VPC-Spoke-A` automatically reaches `VPC-Spoke-B` and on-premises."*
   - *Why It Fails*: VPC Network Peering is strictly **non-transitive** (`1-hop` only), and an HA VPN / Interconnect in `VPC-Hub` only exports custom dynamic routes to `VPC-Spoke-A` if custom route export/import is explicitly configured—and `Spoke-A` still can **never** talk to `Spoke-B` across `Hub` via Peering alone. Use **Shared VPC**, **Private Service Connect**, or **Network Connectivity Center (NCC)** hubs/spokes.
2. **Trap: Confusing `2` Connections in `1` Metro (`99.9%`) with `4` Connections Across `2` Metros (`99.99%`)**
   - *Plausible Distractor*: *"Order two Dedicated Interconnect circuits in different Edge Availability Domains within the Chicago colocation facility to meet the `99.99%` SLA."*
   - *Why It Fails*: Two EADs in a **single metropolitan area** yield only the **`99.9%`** availability SLA. Google's **`99.99%`** Interconnect SLA unconditionally requires **two distinct metropolitan areas** (`2` redundant circuits across EAD 1 & EAD 2 in Metro A + `2` redundant circuits across EAD 1 & EAD 2 in Metro B = `4` circuits total) paired with `Global` VPC dynamic routing.
3. **Trap: Assuming Cloud Interconnect Encrypts Traffic on the Wire by Default**
   - *Plausible Distractor*: *"Switch from HA VPN to Dedicated Interconnect to satisfy the auditor's strict L2/L3 in-transit wire-encryption mandate over third-party dark fiber."*
   - *Why It Fails*: Dedicated and Partner Interconnect VLAN attachments carry **unencrypted** IEEE 802.1Q Ethernet frames unless you explicitly enable **MACsec for Cloud Interconnect** or deploy **HA VPN over Cloud Interconnect**.
4. **Trap: Picking Standard Network Tier for a Global Multi-Region Load Balancer**
   - *Plausible Distractor*: *"Switch the Global External Application Load Balancer to Standard Network Tier to reduce egress costs while keeping a single Anycast IP across North America, Europe, and Asia."*
   - *Why It Fails*: Global Anycast VIPs ride Google's global fiber backbone and require **Premium Network Tier**. Standard Network Tier supports **regional** external IPs and regional load balancers only.
5. **Trap: Using Cloud NAT to Allow Inbound Customer Traffic to Private VMs**
   - *Plausible Distractor*: *"Configure Public Cloud NAT on the subnet so external internet users can initiate HTTPS requests to private GKE pods."*
   - *Why It Fails*: Cloud NAT performs **outbound-only** source NAT (`SNAT`) for connections initiated from inside the VPC (plus return packets for those established sessions). Inbound client traffic requires an **External Load Balancer** (or IAP / Cloud Service Mesh ingress).

---

## 8. Tier-4 Reference Chapters & Clinic Drills

### Linked Reference Corpus (`reference/`)
- [Compute Engine Virtual Machines and Instance Groups](../../reference/compute/compute-engine-and-migs.md)
- [Google Kubernetes Engine (GKE) Cluster Architecture & Autopilot](../../reference/compute/gke-cluster-architecture.md)
- [Cloud Run Serverless Containers & Jobs Overview](../../reference/compute/cloud-run-serverless.md)
- [Shared VPC Host and Service Project Architecture](../../reference/networking/shared-vpc-topology.md)
- [Private Service Connect (PSC) Endpoints, Backends & Service Attachments](../../reference/networking/private-service-connect.md)
- [Cloud Interconnect & Hybrid Network Connectivity](../../reference/networking/hybrid-cloud-interconnect.md)
- [Choosing a Cloud Load Balancer (Global vs. Regional, L7 vs. L4)](../../reference/networking/cloud-load-balancing-selection.md)
- [Cloud Storage Classes, Autoclass & Object Lifecycle Management](../../reference/data-and-storage/cloud-storage-classes-and-lifecycle.md)
- [Infrastructure Manager Managed Terraform Provisioning](../../reference/operations/infrastructure-manager-terraform.md)

### Domain Adversarial Clinic
- Drill networking, hybrid SLA, PSC, and compute scenarios in [`02-networking-and-compute.md`](../../decks/clinics/02-networking-and-compute.md).
