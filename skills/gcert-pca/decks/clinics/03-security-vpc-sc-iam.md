## Section 3 Clinic Primer: Zero-Trust VPC-SC, IAM & Key Custody

> [!IMPORTANT]
> Keep this defense-in-depth blueprint visible across Cards 2–8. Section 3 exam traps test whether you recognize **additive IAM Allow inheritance**, **`Deny` before `Allow` evaluation**, **Organization Policies vs. IAM**, **`restricted.googleapis.com` inside VPC Service Controls**, **Workload vs. Workforce Identity Federation**, and **CMEK vs. Cloud HSM vs. Cloud EKM**.

![Defense-in-depth data protection pairing VPC Service Controls perimeters, context-aware ingress/egress rules, Sensitive Data Protection, and Cloud KMS CMEK/EKM](skill://gcert-pca/images/vpc-service-controls-kms.webp)

### Five-Plane Security Orthogonal Checklist

| Security Question | Correct Control Plane | Common Exam Distractor |
| :--- | :--- | :--- |
| *"Can a stolen valid `Storage Admin` token copy PHI to an external GCP project?"* | **VPC Service Controls Perimeter + `restricted.googleapis.com` (`199.36.153.4/30`)** | IAM Allow/Deny alone or `private.googleapis.com` (`199.36.153.8/30`) |
| *"Can an AWS / GitHub Actions runner call GCP APIs with zero static secrets?"* | **Workload Identity Federation (WIF)** | JSON Service Account key rotated monthly in Secret Manager |
| *"Can 3,000 Okta employees use Cloud Console without Google Workspace accounts?"* | **Workforce Identity Federation** | Workload Identity Federation (machine-only) |
| *"Can even a Project `Owner` create a VM with a public IP?"* | **Organization Policy `constraints/compute.vmExternalIpAccess`** | Custom IAM role or VPC Firewall rule |
| *"Must encryption keys never physically enter Google data centers?"* | **Cloud External Key Manager (Cloud EKM)** | **Cloud HSM** (hardware FIPS 140-3 L3, but hosted inside Google Cloud) |

Review the full domain index in [Section 3: Designing for Security and Compliance](../../sections/03-security-and-compliance/index.md).

---

## Card 2: Blocking Data Exfiltration Under Compromised Privileged Credentials

A genomics research institute stores petabytes of regulated clinical DNA sequences in BigQuery and Cloud Storage inside a `prod-genomics` project. Red-team exercises demonstrated that if an attacker phishing a data scientist steals an active OAuth session or compromises a CI service account on an unmanaged home laptop, they can run `bq extract` or `gcloud storage cp` to copy datasets into a personal external Google Cloud project. Private VMs inside the institute's Shared VPC have no internet access and call Google APIs privately. Which combination of controls blocks this exfiltration vector?

- [x] Enclose `prod-genomics` inside a VPC Service Controls perimeter paired with an Access Context Manager device/IP Access Level, and route internal VPC `*.googleapis.com` DNS exclusively to `restricted.googleapis.com` (`199.36.153.4/30`).
  > Correct. VPC Service Controls enforces a project/API data perimeter that blocks cross-perimeter copies (`gs://prod` -> `gs://attacker`) and blocks API calls from untrusted laptops/networks even when valid `Owner`/`Admin` credentials are presented, while `restricted.googleapis.com` prevents side-channel bypass over non-VPC-SC APIs.
- [ ] Enable Private Google Access on all Shared VPC subnets, route `*.googleapis.com` DNS to `private.googleapis.com` (`199.36.153.8/30`), and remove external IPs from all VMs.
  > Fails on stolen-credential exfiltration and VIP choice: Private Google Access only governs VM network egress—it does nothing to stop an attacker using stolen OAuth tokens from outside your VPC against `bigquery.googleapis.com`, and `private.googleapis.com` exposes APIs not covered by VPC Service Controls.
- [ ] Encrypt all BigQuery datasets and Cloud Storage buckets with Cloud HSM CMEK keys and grant the data scientist group `roles/cloudkms.cryptoKeyEncrypterDecrypter`.
  > Fails against compromised authorized identities: when a phished data scientist's valid session already possesses BigQuery/Storage read permissions and CMEK decrypt rights, transparent envelope decryption succeeds and permits copying cleartext out to an external bucket.
- [ ] Attach a VPC Firewall egress rule denying `0.0.0.0/0` except to `prod-genomics` IP ranges and enable Cloud Armor SQLi protection.
  > Fails on control plane: BigQuery and Cloud Storage are multi-tenant Google public APIs invoked over HTTPS control/data planes—VPC Firewall rules inside your VPC never intercept API requests issued by an attacker from an external network.

---

## Card 3: Eliminating Exported JSON Keys Across AWS & GitHub Actions (Choose Two)

A fintech platform runs legacy settlement batch workers on Amazon EKS (AWS IAM roles for service accounts) and builds container artifacts in GitHub Actions, both of which currently authenticate to Google Cloud Artifact Registry and BigQuery using exported user-managed Service Account JSON keys stored in CI secrets. Following an audit finding, the CISO mandates eliminating all existing and future static Service Account JSON keys organization-wide within 30 days while maintaining uninterrupted AWS and GitHub Actions access. Which **two** steps should you execute? *(Choose two.)*

- [x] Configure Workload Identity Federation pools and OIDC/AWS providers trusting the Amazon EKS IAM role ARNs and GitHub Actions repository/branch `sub` claims, mapping them to least-privilege Google Cloud IAM roles (or service account impersonation).
  > Correct. Workload Identity Federation exchanges short-lived AWS STS and GitHub OIDC tokens directly for ephemeral Google Cloud federated access tokens via Google's Security Token Service, requiring zero static keys.
- [x] Verify unused legacy keys via Cloud Asset Inventory / IAM Policy Analyzer, delete existing user-managed keys, and enforce the Organization Policy `constraints/iam.disableServiceAccountKeyCreation` at the Organization node.
  > Correct. Auditing active key usage prevents unscheduled breakages before deletion, and enforcing `constraints/iam.disableServiceAccountKeyCreation` at the Organization root prevents any project `Owner` from minting new JSON keys in the future.
- [ ] Configure Workforce Identity Federation pools connected to AWS IAM and GitHub Actions so automated runners can log in interactively via browser SAML redirects.
  > Fails on federation type: Workforce Identity Federation is built for interactive human employees/contractors via browser/CLI SAML/OIDC flows, whereas machine-to-machine AWS/CI workloads require Workload Identity Federation.
- [ ] Move the exported Service Account JSON keys into Google Cloud Secret Manager with an automated 24-hour Cloud Scheduler rotation function and pass a bootstrap Secret Manager JSON key to AWS.
  > Fails on zero-key mandate and chicken-and-egg flaw: AWS still needs a static credential to authenticate to Secret Manager unless it already uses Workload Identity Federation—at which point the JSON key is completely redundant.
- [ ] Attach an IAM Deny policy blocking `iam.serviceAccounts.getAccessToken` across the entire Organization node.
  > Fails by breaking keyless federation: `iam.serviceAccounts.getAccessToken` (token creation/impersonation) is the exact ephemeral token-minting permission used by keyless Service Account impersonation and WIF flows, whereas static key creation is governed by `iam.serviceAccountKeys.create` / `iam.disableServiceAccountKeyCreation`.

---

## Card 4: Reversible Format-Preserving Tokenization for Legacy Schemas & BigQuery Joins

A retail bank ingests raw mainframe loan files containing 9-digit US Social Security Numbers (`###-##-####`) and 16-digit Primary Account Numbers into a landing bucket inside a dedicated ingestion project before loading curated tables into an enterprise BigQuery warehouse queried by 200 risk analysts. Legacy downstream COBOL scoring batch jobs strictly reject any record whose SSN or PAN column changes string length or character class, risk analysts must deterministically join customer records across five separate BigQuery tables, and only the three-person Financial Crimes Investigation unit may cryptographically reverse a token back to cleartext during subpoenaed audits. Which Sensitive Data Protection design satisfies every constraint?

- [x] Run a Dataflow pipeline invoking Sensitive Data Protection `CryptoReplaceFfxFpeConfig` (format-preserving AES-FFX encryption) using a Cloud KMS-wrapped surrogate crypto key whose decrypt permission is restricted strictly to the Financial Crimes group.
  > Correct. Format-Preserving Encryption (`FFX-FPE`) deterministically maps a 9-digit/16-digit numeric string to an identical-length numeric surrogate—preserving COBOL schema validation, enabling exact cross-table SQL joins in BigQuery, and allowing KMS-gated reversible re-identification solely for Financial Crimes investigators.
- [ ] Apply Sensitive Data Protection `CryptoHashConfig` (HMAC-SHA256) with a secret KMS-wrapped salt across the SSN and PAN fields prior to loading BigQuery.
  > Fails on length/format preservation and reversibility: SHA-256 outputs fixed 64-character hex strings (breaking 9/16-digit numeric COBOL field schemas) and is a one-way hash that Financial Crimes investigators can never reverse under subpoena.
- [ ] Apply BigQuery Dynamic Data Masking policy tags returning `XXXX-XXXX-XXXX-1234` to risk analysts while storing raw cleartext PANs and SSNs directly in the main BigQuery warehouse.
  > Fails on compliance scope minimization: storing raw cleartext PANs across the central enterprise analytics warehouse drags the entire 200-analyst BigQuery project into full PCI-DSS cardholder data environment (`CDE`) audit scope.
- [ ] Use Sensitive Data Protection `InfoType` redaction (`[US_SOCIAL_SECURITY_NUMBER]`) during ingestion and store original raw files in an unlocked Standard Cloud Storage bucket accessible to analysts.
  > Fails on joins, COBOL schema format, and security: replacing every SSN with the identical literal string `[US_SOCIAL_SECURITY_NUMBER]` destroys cross-table join uniqueness, breaks numeric COBOL parsers, and exposes raw PII in GCS.

---

## Card 5: Sovereign Key Custody & Unspoofable Shared VPC Micro-Segmentation (Choose Two)

A European defense contractor is deploying classified simulation workloads onto a Google Cloud Shared VPC inside the Frankfurt (`europe-west3`) region. Two mandatory regulatory controls apply:
1. All persistent disks and Cloud Storage objects must be encrypted using master keys that **physically remain inside the contractor's on-premises Thales Luna HSM cluster** in Munich, with unilateral contractor ability to sever Google's decryption access instantaneously on-premises.
2. East-west firewall micro-segmentation between `tier-frontend` and `tier-simulation` VMs inside Service Projects must be enforced centrally so that Service Project `Compute Instance Admins` **cannot** alter or spoof a VM's firewall tier membership.

Which **two** architectural controls meet these mandates? *(Choose two.)*

- [x] Configure Cloud External Key Manager (Cloud EKM) over private VPC connectivity (`EKM via VPC`) pointing to the Munich on-premises HSM appliance, and enforce CMEK/EKM policies via `constraints/gcp.restrictNonCmekServices` and `constraints/gcp.resourceLocations`.
  > Correct. Cloud EKM ensures key material never enters Google Cloud and remains physically inside the Munich HSM over private Interconnect/VPN connectivity, allowing unilateral physical key revocation on-premises.
- [x] Define Hierarchical or Network Firewall Policies in the Shared VPC Host Project matching Resource Manager IAM-governed Secure Tags (`tier=frontend`, `tier=simulation`) whose `roles/resourcemanager.tagUser` permission is withheld from Service Project VM admins.
  > Correct. Unlike legacy plain-text Compute Engine network tags (which any VM metadata editor can attach at will), Secure Tags are enforced by Resource Manager IAM bindings so Service Project admins cannot spoof firewall identity.
- [ ] Provision Cloud HSM FIPS 140-3 Level 3 keys in `europe-west3` and import contractor-generated key material (`BYOK`) into the Google-hosted HSM cluster.
  > Fails on sovereign physical custody: imported key material inside Cloud HSM still resides physically inside Google's Frankfurt data-center HSM hardware rather than remaining exclusively inside the Munich on-premises HSM.
- [ ] Implement legacy VPC Firewall rules keyed on Compute Engine network tags (`frontend`, `simulation`) inside the Host Project while granting Service Project developers `roles/compute.instanceAdmin.v1`.
  > Fails on unspoofable segmentation: `roles/compute.instanceAdmin.v1` includes `compute.instances.setTags` / `setMetadata`, letting any Service Project admin tag a rogue VM `simulation` to breach east-west firewall boundaries.
- [ ] Grant the Munich security officers standing `roles/owner` at the Organization root and rely on weekly manual Cloud Asset Inventory audits to detect non-Frankfurt VMs.
  > Fails on preventive governance and least privilege: detective weekly audits permit classified data spillage for up to 7 days, whereas preventive `constraints/gcp.resourceLocations` blocks out-of-region creation at API admission time.

---

## Card 6: Resolving Inherited IAM Over-Privilege & Standing Break-Glass Access

During an acquisition security review, you discover that the parent Organization node grants `group:all-engineers@example.com` the broad `roles/editor` role. You are launching a regulated `prod-hipaa` Folder beneath that Organization and must guarantee two outcomes immediately—even before refactoring legacy non-prod projects finishes:
1. Members of `group:all-engineers@example.com` must be strictly blocked from mutating or deleting Cloud Storage buckets and BigQuery datasets inside `prod-hipaa`, even though they inherit `roles/editor` from the Organization node.
2. When a verified P1 production incident occurs inside `prod-hipaa`, on-call SREs must obtain 90-minute elevated administrative permissions only after entering a ticket justification and receiving peer lead approval—with zero permanent standing admin bindings.

Which architecture achieves both outcomes cleanly?

- [x] Attach an IAM Deny policy on the `prod-hipaa` Folder denying destructive Storage/BigQuery permissions to `group:all-engineers@example.com` (with tag/principal exception only for the JIT break-glass role/entitlement), and configure a Privileged Access Manager (PAM) entitlement for 90-minute approved SRE elevation.
  > Correct. IAM Deny policies evaluate *before* additive IAM Allow policies—overriding the Organization-level `roles/editor` grant on `prod-hipaa` immediately—while Privileged Access Manager provides native time-bounded, approval-gated JIT role elevation with full audit logging.
- [ ] Edit the IAM Allow policy on the `prod-hipaa` Folder to explicitly remove `group:all-engineers@example.com` from `roles/editor`, and create a shared break-glass user account whose password is kept in a physical office safe.
  > Fails on IAM inheritance mechanics and individual auditability: IAM Allow policies are purely additive downward (`Org ∪ Folder ∪ Project`), so an Org-level binding cannot be removed at a child Folder, and shared break-glass accounts destroy individual user attribution.
- [ ] Move `prod-hipaa` into a separate VPC subnet with Private Google Access disabled and manage JIT access via manual weekly Terraform pull requests updating `roles/owner`.
  > Fails on both threats: network subnet controls do not block IAM-authenticated Cloud Console / public API mutations by `roles/editor`, and manual Terraform PRs leave standing privileges active until someone remembers to submit a revert PR.
- [ ] Create an Organization Policy custom constraint blocking `group:all-engineers@example.com` by email string and issue temporary 90-minute Service Account JSON keys via Slack bot during P1 incidents.
  > Fails on tool semantics and key hygiene: Organization Policies constrain *resource attributes* rather than principal group memberships, and minting downloadable JSON keys in Slack introduces high-severity credential leakage risk.

---

## Card 7: Zero-Bastion Private SSH Source Range (`Identity-Aware Proxy`)

You removed all external IPv4 addresses and deleted legacy public bastion jump hosts across a regulated Shared VPC. To allow authorized SREs (holding `roles/iap.tunnelResourceAccessor` and `roles/compute.osLogin`) to run `gcloud compute ssh --tunnel-through-iap` into private Linux VMs on TCP port `22`, what exact Google-owned IPv4 CIDR block must your ingress VPC Firewall policy allow as the source range?

<input value="35.235.240.0/20" placeholder="e.g., x.x.x.x/xx">

---

## Card 8: Principal-Architect Defense — Safe Rollout of VPC Service Controls on Brownfield Production

Your CISO demands turning on an enforced **VPC Service Controls** perimeter around 35 live production projects (`BigQuery`, `Cloud Storage`, `Vertex AI`, `Pub/Sub`, `Cloud Run`) **tonight at 5:00 PM** after reading about an industry credential-stuffing breach. Half of those projects feed partner BI dashboards in a separate Marketing Google Cloud Organization and ingest webhooks from third-party SaaS vendors.

Write a Principal-Architect execution plan pushing back on immediate blind enforcement while delivering maximum risk reduction fast. Your defense must cover:
1. Why flipping an unprofiled brownfield perimeter straight to **Enforced Mode** causes catastrophic production outages—and how **Dry-Run Mode** + `Policy Denied` Cloud Audit Logs (`VPC-SC Troubleshooter` / unique violation identifiers) eliminate guesswork safely.
2. Why granular **Ingress and Egress Rules** beat legacy **Perimeter Bridges** for cross-organization Marketing BigQuery sharing.
3. How **`restricted.googleapis.com`**, **Access Context Manager** device/IP levels, and **Organization Policy `iam.disableServiceAccountKeyCreation`** close adjacent exfiltration gaps alongside the perimeter.

<textarea placeholder="Defend a phased Dry-Run -> Audit Log Profiling -> Ingress/Egress Rule Synthesis -> Enforced Cutover plan, explaining why blind 5 PM enforcement breaks cross-org BigQuery/SaaS flows and why Ingress/Egress rules outperform Perimeter Bridges..."></textarea>
