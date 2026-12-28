## Section 2 Clinic Primer: Hybrid Networking, PSC & Compute Provisioning

> [!IMPORTANT]
> Keep this topology reference open across Cards 2–8. Section 2 distractors routinely exploit **non-transitive VPC Peering**, **overlapping RFC 1918 CIDRs**, **single-metro `99.9%` vs. dual-metro `99.99%` Interconnect SLAs**, **L4 Passthrough vs. L7 Proxy client-IP preservation**, and **GKE Autopilot vs. Cloud Run** boundaries.

![Shared VPC host/service topology paired with Private Service Connect endpoints and backends across overlapping RFC 1918 CIDRs](skill://gcert-pca/images/shared-vpc-psc-hub-spoke.webp)

### Critical Infrastructure Invariants

| Requirement | Mandatory Google Cloud Configuration | Fatal Misconfiguration |
| :--- | :--- | :--- |
| **`99.99%` Dedicated / Partner Interconnect SLA** | **4 circuits / VLANs across 2 distinct metros** (`2` EADs per metro) -> Cloud Routers in `2` GCP regions + **`Global` VPC Dynamic Routing** | `2` circuits in `2` EADs of a **single metro** (`99.9%` SLA only) or `Regional` dynamic routing |
| **Overlapping RFC 1918 Cross-VPC Service Access** | **Private Service Connect (PSC)** (`Service Attachment` + `Producer NAT` + `Consumer PSC Endpoint/Backend`) | **VPC Network Peering** or un-NATed **HA VPN** (rejected due to CIDR collision) |
| **Preserve Raw L3 Client Source IP & UDP Support** | **External / Internal Passthrough Network Load Balancer** | **Application LB** or **Proxy Network LB** (terminates TCP/TLS; rewrites L3 source IP) |
| **Zero-Capacity-Drop Regional MIG Image Rollout** | Proactive Rolling Replace with **`maxUnavailable = 0`** and **`maxSurge >= 3`** (`1` per zone) | `Opportunistic` update mode or `maxUnavailable > 0` |

Review the full domain index in [Section 2: Managing and Provisioning](../../sections/02-managing-and-provisioning/index.md).

---

## Card 2: Publishing an Internal API Across Overlapping M&A Subnets

Your enterprise operates a central Shared VPC Host Project allocated `10.20.0.0/16` across 12 Service Projects. Following an acquisition, you must expose a high-throughput gRPC risk-scoring microservice hosted on GKE in the acquired company's standalone VPC—which also uses `10.20.0.0/16`—to workloads in your Shared VPC without re-IPing either environment, without traversing the public internet, and without granting your Shared VPC broad Layer-3 routing visibility into the acquired company's other subnets. Which design should you implement?

- [x] Front the acquired company's GKE service with an Internal Passthrough/Application Load Balancer published via a Private Service Connect (PSC) Service Attachment with Producer NAT, and create a PSC Endpoint in the Shared VPC Host Project.
  > Correct. Private Service Connect translates overlapping `10.20.0.0/16` addresses via Producer NAT and exposes strictly the single published Load Balancer service unidirectionally to a local consumer VIP without full-subnet L3 exposure.
- [ ] Establish VPC Network Peering between the Shared VPC Host Project and the acquired company's VPC with custom route export disabled and firewall rules scoped to the gRPC port.
  > Fails on overlapping CIDRs: Google Cloud blocks VPC Network Peering creation whenever any primary or secondary subnet CIDR overlaps (`10.20.0.0/16` on both sides).
- [ ] Build a 2-tunnel HA VPN gateway between the Shared VPC Host Project and the acquired company's VPC using Cloud Router dynamic BGP route advertisements.
  > Fails on IP routing conflict: advertising `10.20.0.0/16` over BGP into a VPC that already owns `10.20.0.0/16` locally drops or misroutes packets because local subnet routes always take precedence over dynamic BGP routes.
- [ ] Attach the acquired company's project directly as a 13th Service Project under the existing Shared VPC Host Project while leaving its existing GKE cluster running on `10.20.0.0/16`.
  > Fails on migration constraint: existing GKE clusters are bound to their original VPC network at creation time and cannot re-home onto a Shared VPC without cluster recreation and IP reallocation.

---

## Card 3: Engineering a `99.99%` Encrypted Hybrid Interconnect Topology (Choose Two)

A hospital network is migrating clinical imaging applications to `us-east4` and `us-central1` while keeping its core HL7 admissions mainframe inside two redundant on-premises data centers in Ashburn and Chicago (both colocated inside Google Cloud Interconnect facilities). Compliance mandates `30 Gbps` of sustained hybrid throughput, a contractual **`99.99%` Google Cloud Interconnect availability SLA**, automatic cross-region failover if all circuits in Ashburn go dark, and hardware line-rate encryption in transit over the colocation cross-connects. Which **two** actions must you include in the network design? *(Choose two.)*

- [x] Provision four `10 Gbps` (or `100 Gbps`) Dedicated Interconnect connections distributed across two distinct metropolitan areas (`2` Edge Availability Domains in Ashburn and `2` Edge Availability Domains in Chicago) terminating on Cloud Routers in `us-east4` and `us-central1` with the VPC set to `Global` dynamic routing.
  > Correct. Google's `99.99%` Dedicated Interconnect production topology requires `4` physical circuits split across `2` metros (`2` EADs per metro) paired with multi-region Cloud Routers and `Global` VPC dynamic routing so `us-east4` workloads seamlessly fail over through Chicago (`us-central1`).
- [x] Enable MACsec for Cloud Interconnect on all four physical Dedicated Interconnect links between the hospital's edge routers and Google's edge routers.
  > Correct. Dedicated Interconnect circuits are unencrypted at Layer 2 by default; enabling IEEE 802.1AE MACsec delivers line-rate `30+ Gbps` hardware wire encryption without the `~3 Gbps/tunnel` throughput ceiling of individual IPsec VPN tunnels.
- [ ] Provision two `100 Gbps` Dedicated Interconnect circuits in EAD 1 and EAD 2 of the Ashburn colocation facility connected to redundant Cloud Routers in `us-east4` with `Regional` dynamic routing.
  > Fails on the `99.99%` SLA and cross-region failover: two circuits in a single metropolitan area only qualify for the `99.9%` SLA, and `Regional` dynamic routing prevents `us-central1` Cloud Routers from rescuing `us-east4` subnets during an Ashburn metro outage.
- [ ] Replace Dedicated Interconnect with a single 2-tunnel HA VPN gateway over the public internet to obtain built-in IPsec encryption and a `99.99%` SLA.
  > Fails on bandwidth: each HA VPN tunnel tops out at `~3 Gbps` (`~6 Gbps` across an active/active pair), falling far short of the sustained `30 Gbps` clinical imaging throughput requirement.
- [ ] Configure static routes with equal priority (`1000`) instead of Cloud Router BGP sessions to eliminate dynamic routing control-plane dependencies.
  > Fails on SLA requirement: Cloud Interconnect VLAN attachments unconditionally require Cloud Router dynamic BGP for automatic sub-second link failure detection and `99.99%` SLA eligibility.

---

## Card 4: L4 Client Source IP Preservation for UDP & Custom Telemetry

A connected-gaming studio operates latency-sensitive multiplayer match servers on Regional Managed Instance Groups in `us-west1`, `europe-west1`, and `asia-northeast1`. Match traffic runs over a proprietary binary **UDP** protocol on ports `27015–27030`, and the anti-cheat engine running inside each VM kernel module must inspect the **unmodified Layer-3 client source IP address** in every incoming IP packet header (it cannot parse HTTP `X-Forwarded-For` or TCP `PROXY` headers). Which load-balancing architecture should you deploy?

- [x] Deploy a Regional External Passthrough Network Load Balancer in each region backed by the regional MIG, paired with Cloud DNS Geo-location routing Policy to direct players to their nearest region.
  > Correct. External Passthrough Network Load Balancers use Andromeda/Maglev packet forwarding without proxying, supporting UDP across multi-port ranges and delivering packets to backend VMs with the original client Layer-3 source IP intact.
- [ ] Deploy a Global External Proxy Network Load Balancer on Premium Network Tier with `PROXY protocol v1` headers enabled across all three regional MIG backends.
  > Fails on protocol and header constraints: Global External Proxy Network LB supports TCP/SSL only (never UDP) and rewrites the L3 source IP to a Google proxy range.
- [ ] Deploy a Global External Application Load Balancer with Cloud Armor DDoS protection and custom request headers injecting `X-Client-Geo-Location` and client IP.
  > Fails on protocol: Application Load Balancers are Layer-7 HTTP(S)/gRPC proxies and cannot forward raw binary UDP datagrams.
- [ ] Assign ephemeral public IPs directly to individual VMs without any load balancer and publish round-robin `A` records with a 24-hour DNS TTL.
  > Fails on availability: round-robin DNS with 24-hour TTLs has no sub-second health-check blackhole protection, stranding active players on unhealthy or autoscaled-in VMs for up to a day.

---

## Card 5: GKE Pod IP Exhaustion Inside a Constrained Corporate Shared VPC

A financial enterprise assigns its production Shared VPC a strict `/22` RFC 1918 node subnet (`1,020` usable IPs) that routes over Dedicated Interconnect to on-premises mainframes; Corporate NetOps has zero remaining RFC 1918 blocks available anywhere in `10.0.0.0/8`, `172.16.0.0/12`, or `192.168.0.0/16`. An application team's VPC-native GKE cluster must scale to `250 nodes` running `12,000 concurrent Pods` that make outbound calls to on-premises mainframes—which drop any source IP outside the corporate `10.0.0.0/8` space. How should you configure GKE IP addressing?

- [x] Allocate a non-RFC 1918 secondary CIDR range (such as `240.0.0.0/12` Class E or `100.64.0.0/12` CGNAT) for GKE Pod Alias IPs and configure `ip-masq-agent` on the cluster to SNAT Pod egress bound for `10.0.0.0/8` to each node's RFC 1918 primary IP.
  > Correct. GKE VPC-native clusters support Class E / CGNAT / PUPI secondary ranges locally inside the VPC for massive Pod density, while `ip-masq-agent` masquerades traffic leaving for on-premises subnets behind the node's routable `/22` RFC 1918 IP.
- [ ] Switch the GKE cluster from VPC-native (Alias IPs) to legacy routes-based networking and advertise static Pod routes over Cloud Router BGP to on-premises routers.
  > Fails on corporate IPAM constraint and modern GKE architecture: advertising non-corporate routes to mainframes that drop non-`10.0.0.0/8` packets fails at the mainframe firewall, and legacy routes-based clusters cannot scale smoothly or use Container-Native Load Balancing / GKE Autopilot.
- [ ] Deploy Public Cloud NAT on the Shared VPC subnet to translate Pod source IPs when communicating over Dedicated Interconnect to the on-premises mainframes.
  > Fails on NAT scope: Public Cloud NAT translates traffic egressing toward the public internet default route—not private RFC 1918 hybrid traffic traversing Dedicated Interconnect (unless using Hybrid NAT specifically, which still requires corporate-routable NAT IPs rather than simpler node-IP masquerading).
- [ ] Reduce `--max-pods-per-node` to `8` so a `/28` Pod CIDR fits inside the remaining RFC 1918 node subnet.
  > Fails on capacity arithmetic: `250 nodes × 8 Pods = 2,000 Pods` maximum (requiring at least `250 × /28 = 4,000` Pod IPs due to GKE's `2x` per-node CIDR reservation), failing both the `/22` IP budget and the `12,000 Pod` target.

---

## Card 6: Untrusted Multi-Tenant Code Execution & Outbound Private Access (Choose Two)

A SaaS analytics vendor runs containerized customer-submitted Python transformation plugins inside Kubernetes pods that must never share an unisolated Linux host kernel with neighboring tenants, while the platform team insists on zero worker-node OS patching toil. The pods have no public IPs, must read/write training datasets in Cloud Storage at zero NAT processing cost, and must pull approved third-party webhooks over HTTPS on the public internet. Which **two** configurations should you provision? *(Choose two.)*

- [x] Run the tenant plugin pods on a private GKE Autopilot cluster with GKE Sandbox enabled (`runtimeClassName: gvisor`).
  > Correct. GKE Autopilot eliminates node management toil while GKE Sandbox interposes a `gVisor` user-space application kernel between untrusted multi-tenant containers and the host Linux kernel.
- [x] Enable Private Google Access on the cluster's subnet for zero-NAT-fee Cloud Storage traffic, and configure Public Cloud NAT on the VPC for outbound internet HTTPS webhooks.
  > Correct. Private Google Access keeps `storage.googleapis.com` traffic entirely on Google's internal network without per-GB Cloud NAT processing fees, while Public Cloud NAT provides outbound-only SNAT to external webhook endpoints without exposing public pod/node IPs.
- [ ] Deploy GKE Standard worker nodes with `privileged: true` security contexts enabled so a custom kernel eBPF module inside each tenant container can sandbox its own syscalls.
  > Fails on security and operational toil: granting `privileged: true` to untrusted tenant containers gives them direct root escape paths to the host kernel and forces manual node-pool management.
- [ ] Route both Cloud Storage transfers and external webhook requests exclusively through a legacy Serverless VPC Access `/28` connector `e2-micro` instance group.
  > Fails on service match and throughput: Serverless VPC Access connectors bridge serverless runtimes *into* a VPC (not GKE pods *out* to the internet) and bottleneck multi-gigabyte Cloud Storage transfers.
- [ ] Assign ephemeral external IPv4 addresses to GKE nodes and attach an egress VPC Firewall Rule allowing `0.0.0.0/0` only on TCP port `443`.
  > Fails on the private-cluster requirement: assigning public IPs to GKE nodes violates private-node security posture and expands inbound exposure surface unnecessarily when Cloud NAT + PGA keep nodes 100% private.

---

## Card 7: Zero-Capacity-Drop Regional MIG Rolling Update Parameter

You manage a 3-zone Regional Managed Instance Group running 30 stateless payment-gateway VMs at 82% steady-state CPU utilization and cannot tolerate any momentary reduction below 30 healthy serving instances during a kernel security image rollout. When executing `gcloud compute instance-groups managed rolling-action start-update` in `proactive` mode with `--max-surge=3`, what exact integer value must you set for `--max-unavailable`?

<input value="0|0%" placeholder="Enter integer value...">

---

## Card 8: Principal-Architect Defense — Cloud Run vs. GKE Autopilot vs. GKE Standard

An enterprise VP of Infrastructure mandates: *"To preserve multicloud portability, every single new workload across our 40 engineering squads—from simple 50-line internal Slack/Eventarc webhooks to stateful Istio-meshed gRPC payment services and a specialized Telco NFV packet-capture daemon requiring custom Linux kernel modules and `CAP_SYS_ADMIN`—must run solely on a single shared GKE Standard cluster."*

Author a structured architectural pushback defending a three-tier runtime standard (**Cloud Run**, **GKE Autopilot**, and **GKE Standard**). Address:
1. Why forcing event-driven webhooks onto GKE Standard destroys developer velocity and scale-to-zero FinOps compared to **Cloud Run** (noting container portability already preserves OCI image standards).
2. Why **GKE Autopilot** outperforms GKE Standard for 90% of Kubernetes microservices (security defaults, per-Pod billing, zero node-patching toil).
3. Why isolating the Telco NFV privileged kernel daemon into its own dedicated **GKE Standard** (or Compute Engine MIG) blast-radius project is mandatory rather than co-locating privileged pods on a shared multi-team cluster.

<textarea placeholder="Structure your Principal-Architect counter-proposal across OCI portability vs. runtime toil, scale-to-zero FinOps, GKE Autopilot hardened defaults, and blast-radius isolation for privileged kernel workloads..."></textarea>
