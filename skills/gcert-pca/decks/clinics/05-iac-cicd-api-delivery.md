## Section 5 Clinic Primer: IaC, Supply-Chain CI/CD & API Gateways

> [!IMPORTANT]
> Keep this delivery pipeline reference open across Cards 2–8. Section 5 tests whether you select **Infrastructure Manager / Terraform** (never legacy Deployment Manager), connect **Cloud Build Private Pools** into isolated VPCs, bind **Binary Authorization** KMS attestations to immutable **`@sha256` digests** in **Artifact Registry**, orchestrate canaries/rollbacks in **Cloud Deploy**, and distinguish **Apigee vs. API Gateway vs. Cloud Endpoints**.

![Supply-chain-hardened delivery pipeline combining Infrastructure Manager Terraform, Cloud Build, Artifact Registry, Binary Authorization, and Cloud Deploy canary gates](skill://gcert-pca/images/cicd-iac-delivery-pipeline.webp)

### API Management & Delivery Quick-Select

| Requirement | Winning Google Cloud Service | Plausible Runner-Up Trap |
| :--- | :--- | :--- |
| Partner developer portal + **API monetization** + OAuth minting + `SOAP/XML <-> JSON` | **Apigee X** (or **Apigee Hybrid** for on-prem K8s runtime) | **API Gateway** or **Cloud Endpoints** (no monetization, portal, or XML mediation) |
| High-throughput internal/external **gRPC-to-REST JSON transcoding** sidecar on GKE | **Cloud Endpoints (`ESPv2`)** | **Apigee X** (excessive cost & hop latency for internal gRPC transcoding) |
| Lightweight serverless OpenAPI auth/quota facade over **Cloud Run / Functions** | **API Gateway** | **Apigee X** (enterprise cost overkill) |
| Block any untrusted/unscanned container image at GKE / Cloud Run admission | **Binary Authorization** + **Cloud KMS** attestor + `@sha256` digest | **Artifact Registry IAM alone** or attesting mutable `:latest` tags |

Review the full domain index in [Section 5: Managing Implementation](../../sections/05-managing-implementation/index.md).

---

## Card 2: Enforcing Cryptographic Supply-Chain Admission Control

A regulated payments team discovered that a senior engineer with `roles/run.admin` and `roles/container.admin` bypassed CI unit tests during an urgent hotfix by building a Docker image locally on a macOS laptop, pushing it to Docker Hub, and deploying it straight to production GKE Autopilot and Cloud Run. Security leadership mandates a technical preventive control guaranteeing that **only** container images built by Cloud Build from the main Git repository and verified to contain zero `CRITICAL` Artifact Analysis vulnerabilities can ever start in production—even if deployed by a cluster admin, while preserving an audited emergency override path. Which architecture enforces this guarantee?

- [x] Store images in Artifact Registry with Artifact Analysis vulnerability scanning, configure Cloud Build to sign immutable `@sha256` image digests using a Binary Authorization attestor backed by asymmetric Cloud KMS keys once tests and CVE checks pass, and enforce Binary Authorization `REQUIRE_ATTESTATION` on production GKE and Cloud Run (using the audited `breakglass` mechanism for emergencies).
  > Correct. Binary Authorization verifies cryptographic Cloud KMS signatures against the immutable `@sha256` digest at admission time on both GKE and Cloud Run—blocking local builds or Docker Hub pulls even from admins while logging any explicit break-glass event to Cloud Audit Logs.
- [ ] Revoke `roles/container.admin` from developers, push builds from Cloud Build using the `:prod-latest` tag to Container Registry (`gcr.io`), and verify tag names using a custom bash script inside Cloud Build.
  > Fails on three gaps: `gcr.io` is legacy/deprecated, mutable `:prod-latest` tags suffer time-of-check/time-of-use overwrite vulnerabilities, and CI scripts do not enforce admission control against out-of-band API deployments.
- [ ] Restrict Artifact Registry `roles/artifactregistry.writer` solely to the Cloud Build service account and leave Binary Authorization disabled on GKE and Cloud Run.
  > Fails against external registry pulls: restricting writes to your own Artifact Registry does nothing to stop an engineer holding `container.admin` or `run.admin` from referencing `docker.io/attacker/hotfix:v1` directly in a pod spec or Cloud Run service manifest.
- [ ] Enable GKE Shielded Nodes and Secure Boot on the production cluster so unsigned container application Dockerfiles fail UEFI boot checks.
  > Fails on layer confusion: Shielded Nodes / Secure Boot verify the **host VM kernel and boot loader**, not user-space OCI container image provenance inside Kubernetes pods.

---

## Card 3: CI/CD Connectivity Into an Air-Gapped Private GKE & Cloud SQL VPC (Choose Two)

A healthcare SaaS platform runs a private-endpoint-only GKE cluster (`enablePrivateEndpoint: true`, zero public control-plane IP) and a private-IP Cloud SQL for PostgreSQL database inside a production Shared VPC governed by VPC Service Controls. Their automated pipeline must run schema migrations against Cloud SQL during CI tests and then execute a `10% -> 50% -> 100%` progressive canary rollout to GKE with automated synthetic verification and one-click rollback. Default Cloud Build jobs currently time out with `dial tcp 10.24.0.5:5432: i/o timeout`. Which **two** components resolve the connectivity failure and orchestrate the progressive rollout cleanly? *(Choose two.)*

- [x] Provision a Cloud Build Private Pool peered (or connected via Private Service Connect / Network Attachment) into the Shared VPC and include the Private Pool inside the VPC Service Controls perimeter so CI/CD workers reach private Cloud SQL and private GKE endpoints over RFC 1918 routes.
  > Correct. Default Cloud Build workers run on public multi-tenant Google networks without RFC 1918 routes into your VPC; Cloud Build Private Pools run dedicated isolated workers routed privately into your Shared VPC and VPC-SC perimeter.
- [x] Define a Cloud Deploy delivery pipeline targeting the private GKE cluster (executing on the Private Pool) configured with a `canary` deployment strategy (`10`, `50`, `100` phases) and `verify: true` automated post-phase smoke checks.
  > Correct. Cloud Deploy natively orchestrates multi-phase canary traffic shifting, automated verification containers on private worker pools, approval gates, and single-command release rollbacks without brittle custom bash scripts.
- [ ] Temporarily open the GKE public control-plane endpoint to `0.0.0.0/0` and assign a public IPv4 address to Cloud SQL during every Cloud Build run via pre-build `gcloud` hooks.
  > Fails on security and compliance: toggling public IPs on regulated PHI databases and Kubernetes control planes violates `vmExternalIpAccess`/org guardrails and creates transient public exposure windows on every commit.
- [ ] Migrate CI/CD orchestration onto Cloud Deployment Manager Jinja templates triggered from a public bastioned Jenkins VM via static Service Account JSON keys.
  > Fails on modern Google Cloud standards and zero-key security: Deployment Manager is legacy, self-hosted public Jenkins bastions expand attack surface, and static JSON keys violate zero-trust credential hygiene.
- [ ] Deploy a Public Cloud NAT gateway in the Shared VPC so the public default Cloud Build pool can initiate inbound TCP connections to `10.24.0.5:5432`.
  > Fails on NAT directionality: Public Cloud NAT only enables *outbound* connections initiated from inside the VPC—it never routes inbound connections from external Cloud Build pools into private RFC 1918 IPs.

---

## Card 4: Selecting the Right API Management Layer (`Apigee` vs. `API Gateway` vs. `Cloud Endpoints`)

A logistics conglomerate is launching an external Open Banking & Freight Partner Ecosystem where 400 third-party freight brokers self-register on a branded developer portal, subscribe to tiered usage plans billed monthly per 1,000 API calls, obtain OAuth 2.0 credentials, and invoke clean REST/JSON endpoints that must mediate and transform legacy XML/SOAP responses returned by an on-premises IBM mainframe over Partner Interconnect. Which Google Cloud API solution should front this ecosystem?

- [x] Deploy Apigee X inside a VPC peered/PSC-linked to the hybrid network, leveraging Apigee's integrated developer portal, API monetization rate plans, OAuth 2.0 policy engine, Spike Arrest, and XML-to-JSON mediation policies.
  > Correct. Apigee is Google Cloud's only full-lifecycle API management platform offering turnkey API monetization, a branded partner developer portal, OAuth token minting, and rich SOAP/XML-to-REST/JSON payload mediation.
- [ ] Deploy Google Cloud API Gateway in front of a pass-through Cloud Run proxy forwarding raw requests to the mainframe.
  > Fails on monetization, developer portal, and mediation: API Gateway is a lightweight OpenAPI facade for serverless backends and lacks developer portals, usage billing monetization, and declarative SOAP/XML-to-JSON transformation policies.
- [ ] Deploy Cloud Endpoints with Extensible Service Proxy v2 (`ESPv2`) on Compute Engine VMs in front of the Partner Interconnect VLAN.
  > Fails on monetization and mediation: Cloud Endpoints (`ESPv2`) excels at low-latency gRPC/REST transcoding and JWT checks for microservices, not external commercial API monetization or XML/SOAP transformation.
- [ ] Configure URL Maps and header transformations directly on a Global External Application Load Balancer with Cloud Armor rate limiting.
  > Fails on functional requirements: L7 Load Balancer URL maps route HTTP paths/hosts—they cannot host a self-service developer portal, bill usage tiers, mint OAuth 2.0 tokens, or transform XML SOAP envelopes into JSON payloads.

---

## Card 5: Managed Terraform Governance & Pre-Apply Policy Enforcement (Choose Two)

A platform engineering team manages 90 Google Cloud projects via Terraform modules based on the Cloud Foundation Toolkit, currently executed manually from senior engineers' laptops using local `.tfstate` files and personal `Owner` credentials. Last week, two concurrent laptop runs corrupted a project's state file and accidentally provisioned a public Cloud Storage bucket violating corporate policy. Leadership wants Google-managed Terraform execution with automatic remote state locking, per-environment least-privilege service accounts, and automated policy validation blocking non-compliant plans *before* `apply`. Which **two** practices should you implement? *(Choose two.)*

- [x] Transition Terraform deployments to Infrastructure Manager executed from Git-triggered Cloud Build pipelines, binding each environment deployment (`dev`, `staging`, `prod`) to its own dedicated least-privilege custom Service Account (`--service-account`).
  > Correct. Infrastructure Manager runs Terraform as a managed Google Cloud control-plane service—handling versioned GCS remote state storage, atomic state locking, preview/drift inspection, and strict per-deployment custom Service Account isolation without laptop ClickOps.
- [x] Generate a Terraform plan JSON in CI and run `gcloud beta terraform vet` (or Policy Controller / OPA policy library constraints) as a blocking pre-apply check rejecting plans that violate Organization/CAI security rules.
  > Correct. `terraform vet` validates planned resource mutations against CAI/OPA constraint policies during pull-request CI—catching public buckets or unapproved locations *before* any cloud API mutation occurs.
- [ ] Commit `terraform.tfstate` directly into a protected Git branch requiring two pull-request approvals to serialize concurrent laptop runs.
  > Fails on secret leakage and locking: Terraform state files contain sensitive resource attributes in cleartext (never commit `.tfstate` to Git!) and Git PR merges do not provide atomic runtime state locking during parallel CI applies.
- [ ] Rewrite all 90 Terraform project definitions into Cloud Deployment Manager Python templates so Google Cloud locks state natively.
  > Fails on strategic IaC direction: Cloud Deployment Manager is legacy; Infrastructure Manager natively runs existing standard HCL Terraform configurations without rewriting modules.
- [ ] Grant a single shared `terraform-org-owner` Service Account `roles/owner` at the Organization root and share its exported JSON key across `dev`, `staging`, and `prod` feature-branch PR pipelines.
  > Fails on blast-radius isolation and zero-key security: an untrusted feature-branch PR in `dev` could extract or invoke the org-wide `Owner` credential to destroy or exfiltrate `prod`.

---

## Card 6: High-Throughput Internal gRPC Microservice Transcoding

An AdTech engineering team runs 45 latency-critical Go microservices on GKE Autopilot communicating internally via Protocol Buffers over **gRPC** (`p99 < 4 ms`). Mobile and web partner SDKs now require calling six of those services externally as standard **HTTP/1.1 JSON REST** endpoints authenticated via Firebase Auth JWTs, without maintaining duplicate REST wrapper microservices in Go and without paying enterprise API-monetization platform licensing fees. Which component should you place in front of those six GKE services?

- [x] Deploy Cloud Endpoints using the Envoy-based Extensible Service Proxy v2 (`ESPv2`) sidecar/gateway configured with the compiled gRPC `.pb` descriptor to perform native HTTP/JSON-to-gRPC transcoding and JWT verification.
  > Correct. Cloud Endpoints (`ESPv2`) natively transcodes external HTTP/JSON REST requests into upstream gRPC calls at sub-millisecond Envoy proxy speed and validates Firebase/Google/Auth0 JWTs directly at minimal cost.
- [ ] Provision a dedicated Apigee X organization and multi-region runtime instances solely to proxy the six internal GKE gRPC endpoints.
  > Fails on cost proportionality: standing up a full enterprise Apigee X organization when neither monetization, developer portals, nor complex legacy XML mediation is needed adds unnecessary fixed cost and extra hop latency.
- [ ] Replace gRPC across all 45 internal Go microservices with text-based XML-RPC over Cloud Pub/Sub topics.
  > Fails on latency and synchronous request/response semantics: Pub/Sub is an asynchronous messaging bus unsuitable for synchronous `< 4 ms` request/reply mobile API calls.
- [ ] Expose the GKE pods directly via an External Passthrough Network Load Balancer and require mobile browsers to compile raw binary TCP gRPC frames natively without TLS termination.
  > Fails on client compatibility and security: standard web browsers cannot speak raw HTTP/2 gRPC binary framing without a proxy (`gRPC-Web` or REST transcoding) and exposing unauthenticated pods without TLS violates basic edge security.

---

## Card 7: Modern High-Throughput Cloud Storage CLI Command

You are updating legacy bash data-ingestion scripts on a 32-core Linux extraction host that currently run `gsutil cp -r /mnt/nvme/genomics-batch/ gs://prod-genomics-raw/` and underutilize the host's `25 Gbps` NIC. What modern Google Cloud CLI command prefix (`two words`, replacing `gsutil`) automatically activates dynamic parallel composite uploads and unified `gcloud` credential impersonation (`<command> cp --recursive ...`)?

<input value="gcloud storage|gcloud storage cp" placeholder="e.g., gcloud ...">

---

## Card 8: Principal-Architect Defense — Hermetic Supply Chain & Contractor Workstation Isolation

A healthcare startup hiring 25 external offshore contractors currently lets contractors clone proprietary repositories onto personal laptops, run `docker build` locally pulling unpinned base images straight from Docker Hub, and push `:latest` tags using long-lived personal access tokens to deploy directly to Cloud Run.

Design and defend a target developer & delivery architecture covering:
1. Why **Cloud Workstations** inside a private Shared VPC (paired with **VPC Service Controls**) eliminates source-code and credential exfiltration on unmanaged contractor laptops compared to local IDEs or default Cloud Shell.
2. How **Artifact Registry Remote + Virtual Repositories** with **Artifact Analysis** insulate builds from Docker Hub/PyPI poisoning and outages.
3. How **Cloud Build -> Artifact Registry (`@sha256`) -> Binary Authorization -> Cloud Deploy** enforces separation of duties from commit to canary rollout.

<textarea placeholder="Present an end-to-end developer & supply-chain architecture combining Cloud Workstations in a VPC-SC perimeter, Artifact Registry Remote/Virtual repositories, Binary Authorization @sha256 KMS attestations, and Cloud Deploy canary gates..."></textarea>
