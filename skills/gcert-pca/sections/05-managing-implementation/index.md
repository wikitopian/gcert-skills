# Section 5: Managing Implementation (`~12.5%` Exam Weight)

**Navigation**: [Skill Playbook (`SKILL.md`)](../../SKILL.md) · [Decision Taxonomy (`taxonomy.md`)](../../taxonomy.md) · [Prev: Section 4 — Analyzing and Optimizing Processes](../04-analyzing-and-optimizing-processes/index.md) · [Adversarial Clinic (`05-iac-cicd-api-delivery.md`)](../../decks/clinics/05-iac-cicd-api-delivery.md) · [Next: Section 6 — Operations Excellence](../06-operations-excellence/index.md)

Section 5 (`~12.5%` of exam score) focuses on how Principal Architects guide engineering teams from architecture diagrams to repeatable, supply-chain-hardened production delivery: declarative Terraform / Infrastructure Manager pipelines, SLSA-attested container builds, progressive canary rollouts with instant rollback, API gateway selection (`Apigee` vs. `API Gateway` vs. `Cloud Endpoints`), and idiomatic CLI/SDK automation.

![Supply-chain-hardened delivery pipeline combining Infrastructure Manager Terraform, Cloud Build, Artifact Registry, Binary Authorization, and Cloud Deploy canary gates — Labels: 1. Source & Build Attestation, 2. Policy Gate & Progressive Promotion, Git Repository, Infrastructure Manager, Cloud Build (Private Pool), Artifact Registry, Binary Authorization, Cloud Deploy, Prod GKE / Cloud Run, Source, IaC, CI Build, Registry, Gate, CD, Production, Commit, TF Plan/Apply](../../images/cicd-iac-delivery-pipeline.webp "CI/CD, Infrastructure as Code & Progressive Delivery: Supply-chain-hardened delivery pipeline combining Infrastructure Manager Terraform, Cloud Build, Artifact Registry, Binary Authorization, and Cloud Deploy canary gates")
<!-- image-meta: {"file":"../../images/cicd-iac-delivery-pipeline.webp","skill":"gcert-pca","section":"CI/CD, Infrastructure as Code & Progressive Delivery","width":1920,"height":1120,"caption":"Supply-chain-hardened delivery pipeline combining Infrastructure Manager Terraform, Cloud Build, Artifact Registry, Binary Authorization, and Cloud Deploy canary gates","labels":["1. Source & Build Attestation","2. Policy Gate & Progressive Promotion","Git Repository","Infrastructure Manager","Cloud Build (Private Pool)","Artifact Registry","Binary Authorization","Cloud Deploy","Prod GKE / Cloud Run","Source","IaC","CI Build","Registry","Gate","CD","Production","Commit","TF Plan/Apply","Push Digest","Attest","Release","Admit","Canary"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

---

## 1. Official Blueprint Objective Breakdown (`5.1` – `5.4`)

| Objective | Principal-Architect Engineering Scope | Google Cloud Control-Plane Anchors |
| :--- | :--- | :--- |
| **`5.1` Advising development and operation teams to ensure successful deployment of the solution** | Establish GitOps and declarative Infrastructure as Code (`Terraform`), isolate environment state and least-privilege deployment service accounts, and implement progressive canary/blue-green rollouts with automated verification and rollback. | Infrastructure Manager, Terraform (`google` / `google-beta` providers), Cloud Foundation Toolkit, Config Connector, Cloud Build (`Private Pools`), Artifact Registry, Binary Authorization, Cloud Deploy. |
| **`5.2` Interacting with Google Cloud programmatically** | Automate administrative, storage, warehouse, and Kubernetes workflows via modern CLI tools, Cloud Client Libraries, service account impersonation, and private developer workstations/emulators. | `gcloud`, `gcloud storage` (replacing `gsutil`), `bq`, `kubectl` (`gke-gcloud-auth-plugin`), Cloud Shell, Cloud Workstations, Google Cloud Emulators (`Pub/Sub`, `Spanner`, `Firestore`, `Bigtable`). |
| **`5.3` Implementing API management and microservice exposure** | Select and govern external/partner/internal API facades for rate limiting, OAuth/JWT verification, monetization, protocol transcoding (`gRPC <-> REST`), and OpenAPI schema enforcement. | Apigee (`Apigee X` / `Apigee Hybrid`), API Gateway, Cloud Endpoints (`ESPv2`), Cloud Service Mesh (`Gateway API`). |
| **`5.4` Enforcing software supply-chain security and testing** | Validate IaC against policy-as-code before `apply`; scan container images for CVEs; enforce cryptographic build provenance attestations at cluster/serverless admission; run staging contract and load tests. | Artifact Analysis (vulnerability scanning), Binary Authorization + Cloud KMS attestors, Policy Controller (`OPA Gatekeeper`), `gcloud beta terraform vet`. |

---

## 2. Infrastructure as Code (`Terraform` & `Infrastructure Manager`)

- **Why [Infrastructure Manager](../../reference/operations/infrastructure-manager-terraform.md) Replaces Legacy Deployment Manager**:
  - Google Cloud's strategic IaC standard is **Terraform** (backed by Google-maintained **Cloud Foundation Toolkit** modules). **Infrastructure Manager** executes standard Terraform configurations as a managed Google Cloud service—automatically managing remote state storage in Cloud Storage, state locking, deployment previews (`preview`), resource drift visibility, and mandatory per-deployment custom Service Account isolation (`--service-account`) without teams operating self-hosted Terraform runners.
- **Self-Managed Terraform Best Practices on Google Cloud**:
  1. Store `.tfstate` in a dedicated **Cloud Storage bucket with Object Versioning, Uniform Bucket-Level Access, and CMEK** (state files can contain sensitive attribute values—never commit `.tfstate` to Git!).
  2. Separate state files and deployment Service Accounts strictly per environment (`dev`, `staging`, `prod`) so a `dev` pipeline compromise can never mutate `prod`.
  3. Validate `terraform plan -out=tfplan.binary` outputs in CI using **`gcloud beta terraform vet`** (or OPA/Rego against Organization Policy / CAI constraints) *before* executing `terraform apply`.
- **Config Connector (`KRM`)**:
  - When platform engineering teams standardize 100% on Kubernetes GitOps (`Config Sync` / `ArgoCD`), **Config Connector** lets them provision Cloud SQL, Pub/Sub, IAM, and GCS buckets declaratively via Kubernetes Custom Resource Definitions (`CRDs`) reconciled continuously by a GKE controller.

---

## 3. Supply-Chain-Hardened CI/CD & Progressive Delivery ([Cloud Deploy Reference](../../reference/operations/cloud-deploy-progressive-delivery.md))

A zero-trust software delivery pipeline enforces five sequential gates from `git push` to production traffic:

1. **Cloud Build (Private Pools)**:
   - Default Cloud Build pools run on public Google networks and cannot reach private GKE control planes, private Cloud SQL instances, or on-premises Git servers. Provision **Cloud Build Private Pools** connected via VPC Peering or Private Service Connect (`Shared VPC`) with zero public internet egress when compliance requires hermetic builds.
2. **Artifact Registry (Immutable Digests + Vulnerability Scanning)**:
   - Replaces deprecated Container Registry (`gcr.io`). Hosts Docker/OCI images, Maven, npm, Python, Go, Apt/Yum, and Helm charts with regional/multi-region CMEK encryption, cleanup policies, **Remote Repositories** (caching proxy for Docker Hub/PyPI with CVE scanning), and **Virtual Repositories**.
   - Always deploy immutable **`@sha256:...` digests**—never mutable `:latest` tags!
3. **Binary Authorization (Cryptographic Admission Control)**:
   - Even if a developer holds `Kubernetes Engine Developer` or `Cloud Run Admin`, **Binary Authorization** blocks deployment of any container image that lacks a cryptographic signature (**Attestation** backed by asymmetric **Cloud KMS** keys) proving it passed Cloud Build CI unit tests and Artifact Analysis CVE thresholds (`CRITICAL == 0`). Break-glass deployments require an explicit `breakglass` pod annotation that fires an immediate high-severity Cloud Audit Log alert.
4. **Cloud Deploy (Managed Progressive Continuous Delivery)**:
   - Separates *CI build* (Cloud Build) from *CD promotion* across ordered targets (`dev -> staging -> prod` on **GKE**, **Cloud Run**, or **GKE Enterprise**):
     - **Canary Strategy**: Shifts traffic incrementally (e.g., `10% -> 50% -> 100%`) using native Cloud Run revision traffic splitting, GKE Service networking, or Gateway API / Cloud Service Mesh.
     - **Automated Verification (`verify: true`)**: Runs smoke-test / synthetic latency verification containers after each canary phase before advancing.
     - **Approval Gates & Instant Rollback**: Requires `roles/clouddeploy.approver` sign-off prior to `prod` and restores the previous known-good release digest in a single atomic `gcloud deploy targets rollback` action.

---

## 4. API Management Decision Matrix (`Apigee` vs. `API Gateway` vs. `Cloud Endpoints`)

| Dimension | **Apigee (`Apigee X` / `Apigee Hybrid`)** | **API Gateway** | **Cloud Endpoints (`ESPv2`)** |
| :--- | :--- | :--- | :--- |
| **Primary Architectural Role** | Full-lifecycle enterprise API platform for **external partner ecosystems, commercial API monetization, and complex legacy mediation** | Fully managed serverless OpenAPI facade in front of **Cloud Run, Cloud Functions, and App Engine** | Lightweight, ultra-low-latency sidecar/proxy (`Envoy`-based `ESPv2`) for **high-throughput internal/external gRPC & REST microservices** |
| **Developer Portal & Monetization** | **Yes** (Turnkey branded developer portal, self-service API keys, rate-plan billing/monetization, API analytics) | **No** | **No** (Deprecated basic portal; no monetization) |
| **Payload Transformation & Mediation** | **Rich** (`SOAP/XML <-> REST/JSON`, GraphQL aggregation, OAuth 2.0 token minting, Spike Arrest, Java/JS callouts, Apigee Sense bot detection) | Basic OpenAPI v2 routing, API key / JWT auth, and simple quota/rate limiting | High-speed **gRPC-to-JSON REST transcoding**, JWT authentication (Firebase/Auth0/Google ID tokens), API keys |
| **Hybrid / On-Premises Runtime Option** | **Yes (`Apigee Hybrid`)** runs runtime data-plane pods on customer GKE Enterprise / on-prem K8s while Google manages control plane | **No** (Google Cloud managed serverless only) | **Yes** (`ESPv2` container runs alongside workloads on GKE or Compute Engine) |
| **Cost & Operational Footprint** | Enterprise platform investment (VPC peering/PSC instance provisioning) | Pay-per-call serverless consumption (`$0` idle baseline) | Pay only for underlying Envoy sidecar CPU/RAM + minimal API logging |

---

## 5. Programmatic `gcloud` & CLI Idioms Tested on the Exam

- **`gcloud storage` vs. Legacy `gsutil`**:
  - Prefer **`gcloud storage cp / rsync`** over legacy `gsutil`. `gcloud storage` automatically uses dynamic parallel composite uploads, multi-threading, and unified IAM/impersonation flags (`--impersonate-service-account`), delivering dramatically faster multi-gigabyte/terabyte transfers.
- **Named Configurations & Impersonation (Zero JSON Keys)**:
  - Switch cleanly between multiple projects/environments locally with `gcloud config configurations create staging` / `gcloud config configurations activate staging`.
  - Test service-account permissions safely via `gcloud ... --impersonate-service-account=app-runner@prod-proj.iam.gserviceaccount.com` (requires `roles/iam.serviceAccountTokenCreator` + [IAM Audit Log](../../reference/security/iam-access-control.md) attribution).
- **Local Development Without Cloud Costs or Internet Access**:
  - Use **Google Cloud CLI Emulators** (`gcloud beta emulators pubsub / spanner / firestore / bigtable start`) for deterministic unit/integration testing on developer laptops and CI runners, or **Cloud Workstations** inside the private Shared VPC when contractors must never store source code on local endpoints.

---

## 6. Constraint-Keyword -> Google-Recommended Architecture Trigger Table

| Exam Scenario Qualifier / Constraint Keyword | Winning Google Cloud Architecture | Plausible Runner-Up (Why It Loses) |
| :--- | :--- | :--- |
| *"Publish commercial partner APIs with a branded developer portal, usage-tier monetization, OAuth 2.0 minting, and XML-to-JSON legacy ERP mediation"* | **Apigee X** (or **Apigee Hybrid** if data-plane runtime must stay in on-prem data centers) | **API Gateway** or **Cloud Endpoints** (Neither provides API monetization, SOAP/XML payload mediation policies, or a turnkey partner developer portal). |
| *"Expose high-throughput internal gRPC microservices on GKE while automatically transcoding HTTP/JSON REST clients with sub-millisecond sidecar overhead"* | **Cloud Endpoints with Extensible Service Proxy v2 (`ESPv2`)** | **Apigee X** (Heavyweight enterprise gateway cost and extra network hop unnecessary for internal gRPC-to-JSON transcoding). |
| *"Add simple API-key quota limiting and Firebase JWT validation in front of three serverless Cloud Functions / Cloud Run services at near-zero idle cost"* | **API Gateway** | **Apigee X** (Massive cost overkill when no monetization, payload transformation, or developer portal is required). |
| *"Guarantee that zero unverified or developer-laptop-built container images can ever run on production GKE or Cloud Run, even if an engineer holds cluster admin rights"* | **Binary Authorization** enforcing **Cloud KMS-signed Cloud Build + Vulnerability Scan Attestations** | **Artifact Registry IAM alone** (A user with GKE pod creation access could still pull an external image from Docker Hub unless Binary Authorization blocks untrusted registries/digests at admission). |
| *"CI runner must run integration migrations against a private-IP Cloud SQL database inside Shared VPC with no public endpoints"* | **Cloud Build Private Pool** connected via VPC Peering / Private Service Connect to the Shared VPC | ** Cloud Build Default Pool** (Runs on public Google infrastructure outside your VPC and cannot route to RFC 1918 private IPs). |
| *"Managed Terraform execution where Google Cloud stores state, runs drift/preview checks, and enforces per-deployment Service Account least privilege without self-hosted runners"* | **Infrastructure Manager** | **Cloud Deployment Manager** (Legacy proprietary YAML/Jinja tool; Terraform via Infrastructure Manager is Google's canonical IaC path). |
| *"Roll out new container releases to production Cloud Run / GKE incrementally (`10% -> 50% -> 100%`) with automated smoke-test verification and one-click rollback"* | **Cloud Deploy** canary deployment strategy with `verify: true` and target approval gate | **Custom bash `kubectl set image` script inside Cloud Build** (Fragile imperative scripting with no managed release state, audit approval gate, or native canary phase orchestration). |
| *"Cache upstream PyPI and Docker Hub dependencies privately, scan cached packages for CVEs, and insulate builds from upstream registry outages"* | **Artifact Registry Remote Repository + Virtual Repository** with Artifact Analysis enabled | **Direct `pip install` / `docker pull` over Cloud NAT during every build** (Exposes builds to upstream supply-chain tampering, rate limits, and external outages). |
| *"Offshore contractors need browser-based VS Code/JetBrains IDEs inside the private VPC with zero source code or credentials ever touching local laptops"* | **Cloud Workstations** (with VPC Service Controls & disabled clipboard/download policies) | **Cloud Shell** (Runs in an ephemeral Google-managed VPC outside your private Shared VPC and grants user-scoped default internet/download behavior unless heavily restricted). |
| *"Maximize upload throughput for 5,000 × 2 GB genomic BAM files from a Linux server to Cloud Storage via CLI"* | **`gcloud storage cp --recursive`** (parallel composite & multi-process transfers enabled automatically) | **Single-threaded sequential `curl` or un-tuned legacy `gsutil cp` without `-m`** (Underutilizes NIC bandwidth by orders of magnitude). |

---

## 7. Distractor Trap Clinic ("Why Plausible Option B Fails on Google's Exam")

1. **Trap: Recommending Deployment Manager or Container Registry (`gcr.io`) on Modern Designs**
   - *Plausible Distractor*: *"Standardize multi-team infrastructure templates on Cloud Deployment Manager and push images to `gcr.io`."*
   - *Why It Fails*: Container Registry (`gcr.io`) is superseded by **Artifact Registry (`*.pkg.dev`)**, and Google Cloud's modern declarative IaC standard is **Terraform / Infrastructure Manager** (or **Config Connector** for K8s-native CRDs).
2. **Trap: Deploying `:latest` Tags Instead of `@sha256` Digests with Binary Authorization**
   - *Plausible Distractor*: *"Configure Cloud Deploy and Binary Authorization to attest the `prod-app:latest` mutable Docker tag."*
   - *Why It Fails*: Mutable tags can be overwritten to point at a completely different binary after signing (`time-of-check to time-of-use` supply-chain vulnerability). Binary Authorization attestations cryptographically bind to the immutable **`image@sha256:<digest>`**, never a mutable tag.
3. **Trap: Running `kubectl apply` From Default Cloud Build Against a Private-Endpoint-Only GKE Cluster**
   - *Plausible Distractor*: *"Disable the GKE public control-plane endpoint for maximum security and trigger `kubectl apply` directly from the default Cloud Build worker pool."*
   - *Why It Fails*: When a GKE cluster disables its external endpoint (or restricts `masterAuthorizedNetworks` strictly to RFC 1918 CIDRs), the public default Cloud Build pool cannot reach the Kubernetes API server. You must use a **Cloud Build Private Pool** (or **Connect Gateway** / **Cloud Deploy** execution environment routed into the private network).
4. **Trap: Committing `terraform.tfstate` to a Private Git Repository**
   - *Plausible Distractor*: *"Commit `terraform.tfstate` to a private Git repository so all engineers share infrastructure state history via pull requests."*
   - *Why It Fails*: Terraform state stores cleartext resource attributes/secrets and causes race-condition state corruption when two pipelines run concurrently without atomic remote locking. Always store state in a **versioned, CMEK-encrypted Cloud Storage remote backend** (or use **Infrastructure Manager**).

---

## 8. Tier-4 Reference Chapters & Clinic Drills

### Linked Reference Corpus (`reference/`)
- [Infrastructure Manager Managed Terraform Provisioning](../../reference/operations/infrastructure-manager-terraform.md)
- [Cloud Deploy Managed Continuous Delivery Pipelines](../../reference/operations/cloud-deploy-progressive-delivery.md)
- [Migrate to Google Cloud: Getting Started & Foundations](../../reference/architecture/migration-to-google-cloud.md)
- [Cloud Run Serverless Containers & Jobs Overview](../../reference/compute/cloud-run-serverless.md)
- [Google Kubernetes Engine (GKE) Cluster Architecture & Autopilot](../../reference/compute/gke-cluster-architecture.md)
- [IAM Allow, Deny Policies & Principal Access Control](../../reference/security/iam-access-control.md)

### Domain Adversarial Clinic
- Drill Terraform/Infrastructure Manager, Binary Authorization, Cloud Deploy, and Apigee vs. API Gateway scenarios in [`05-iac-cicd-api-delivery.md`](../../decks/clinics/05-iac-cicd-api-delivery.md).
