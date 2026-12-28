# VPC Service Controls Perimeters, Bridges & Ingress/Egress Rules

![Defense-in-depth data protection pairing VPC Service Controls perimeters, context-aware ingress/egress rules, Sensitive Data Protection, and Cloud KMS CMEK/EKM — Labels: Untrusted / External Context, VPC Service Controls Security Perimeter (restricted.googleapis.com), Authorized Corp Engineer, Stolen Service Account Key, VPC-SC Ingress / Egress Rules, Protected BigQuery & GCS, Sensitive Data Protection, Cloud KMS / HSM / EKM, Security Command Center, ACM Policy, Blocked!, Boundary, Protected API, DLP/SDP, Encryption, SecOps, Passes ACM, 403 VPC-SC](../../images/vpc-service-controls-kms.webp "Zero-Trust Data Perimeter & Encryption: Defense-in-depth data protection pairing VPC Service Controls perimeters, context-aware ingress/egress rules, Sensitive Data Protection, and Cloud KMS CMEK/EKM")
<!-- image-meta: {"file":"../../images/vpc-service-controls-kms.webp","skill":"gcert-pca","section":"Zero-Trust Data Perimeter & Encryption","width":1920,"height":1120,"caption":"Defense-in-depth data protection pairing VPC Service Controls perimeters, context-aware ingress/egress rules, Sensitive Data Protection, and Cloud KMS CMEK/EKM","labels":["Untrusted / External Context","VPC Service Controls Security Perimeter (restricted.googleapis.com)","Authorized Corp Engineer","Stolen Service Account Key","VPC-SC Ingress / Egress Rules","Protected BigQuery & GCS","Sensitive Data Protection","Cloud KMS / HSM / EKM","Security Command Center","ACM Policy","Blocked!","Boundary","Protected API","DLP/SDP","Encryption","SecOps","Passes ACM","403 VPC-SC","Allowed","Tokenize","CMEK Wrap","Audit Logs"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

VPC Service Controls lets you create service perimeters that protect the resources
and data of Google Cloud services that you specify, such as Cloud Storage
and BigQuery. Service perimeters help reduce data exfiltration risks
by controlling access based on context, such as identity and network origin.
They also add a layer of defense that is independent of Identity and Access Management
(IAM).

This document describes who should use VPC Service Controls, how it works, and
its security benefits and capabilities.

## Who should use VPC Service Controls

Your organization might own intellectual property in the form of highly
sensitive data, or your organization might handle sensitive data that is subject
to additional data protection regulations, such as PCI DSS. Unintended loss or
disclosure of sensitive data can lead to significant negative business
implications.

If you are migrating from on-premises to the cloud, one of your goals might be
to replicate your on-premises network based security architecture as you move
your data to Google Cloud. To protect your highly sensitive data, you might want
to ensure that your resources can only be accessed from trusted networks. Some
organizations might allow public access to resources as long as the request
originates from a trusted network, which can be identified based on the IP
address of the request.

To mitigate data exfiltration risks, your organization might also want to ensure
secure data exchange across organizational boundaries with fine-grained
controls. As an administrator, you might want to ensure the following:

- Clients with privileged access don't also have access to partner resources.
- Clients with access to sensitive data can only read public data sets but not
  write to them.

## How VPC Service Controls reduces data exfiltration risks

VPC Service Controls helps protect against accidental or targeted action
by external entities or insider entities, which helps to minimize unwarranted
data exfiltration risks from Google Cloud services such as Cloud Storage
and BigQuery. You can use VPC Service Controls to create perimeters
that protect the resources and data of services that you explicitly specify.

VPC Service Controls secures your Google Cloud services by defining the
following controls:

- Clients within a perimeter that have private access to resources do not
  have access to unauthorized (potentially public) resources outside the
  perimeter.
- Data cannot be copied to unauthorized resources outside the perimeter using
  service operations such as [`gcloud storage cp`](https://docs.cloud.google.com/sdk/gcloud/reference/storage/cp)
  or [`bq mk`](https://docs.cloud.google.com/bigquery/docs/reference/bq-cli-reference#bq_mk).
- Data exchange between clients and resources separated by perimeters
  is secured by using
  [ingress and egress rules](https://docs.cloud.google.com/vpc-service-controls/docs/ingress-egress-rules).
- Context-aware access to resources is based on client attributes, such as
  identity type (service account or user), identity, device data, and network
  origin (IP address or VPC network). The following are examples of
  context-aware access:

  - Clients outside the perimeter that are on Google Cloud or
    on-premises are within authorized VPC resources and use
    Private Google Access to access resources within a perimeter.
  - Internet access to resources within a perimeter is restricted to a range
    of IPv4 and IPv6 addresses.

  For more information, see
  [Context-aware access using ingress rules](https://docs.cloud.google.com/vpc-service-controls/docs/context-aware-access).
- Access to Google services not fully integrated with VPC Service Controls on
  private network paths can be controlled by using
  [VPC Service Controls service patterns](https://docs.cloud.google.com/vpc-service-controls/docs/vpc-accessible-services#service-patterns).
  Administrators can permit access only to specific unsupported API URL
  patterns, which mitigates risks associated with overly broad access.

VPC Service Controls provides an extra layer of security defense for
Google Cloud services that is independent of Identity and Access Management
(IAM). While IAM enables granular *identity-based
access control*, VPC Service Controls enables broader *context-based perimeter
security*, including controlling data egress across the perimeter. We recommend
using both VPC Service Controls and IAM for defense in depth.

VPC Service Controls lets you monitor resource access patterns across your
service perimeters using Cloud Audit Logs. For more information, see
[VPC Service Controls audit logging](https://docs.cloud.google.com/vpc-service-controls/docs/audit-logging).

## Security benefits of VPC Service Controls

VPC Service Controls helps mitigate the following security risks without
sacrificing the performance advantages of direct private access to
Google Cloud resources:

- **Access from unauthorized networks using stolen credentials**: By
  allowing private access only from authorized VPC networks,
  VPC Service Controls helps protect against the risk of data exfiltration
  presented by clients using stolen OAuth or service account credentials.
- **Data exfiltration by malicious insiders or compromised code:**
  VPC Service Controls complements network egress controls by preventing
  clients within those networks from accessing the resources of Google-managed
  services outside the perimeter.

  VPC Service Controls also prevents reading data from or copying data to a
  resource outside the perimeter. VPC Service Controls prevents
  service operations such as a `gcloud storage cp` command copying to a public
  Cloud Storage bucket or a `bq mk` command copying to a permanent
  external BigQuery table.

  Google Cloud also provides a restricted virtual IP that is integrated
  with VPC Service Controls.
  The restricted VIP also allows requests to be
  made to
  [services supported by VPC Service Controls](https://docs.cloud.google.com/vpc-service-controls/docs/supported-products)
  without exposing those requests to the internet.
- **Public exposure of private data caused by misconfigured IAM
  policies**: VPC Service Controls provides an extra layer of security by
  denying access from unauthorized networks, even if the data is exposed by
  misconfigured IAM policies.
- **Monitoring access to services**: Use VPC Service Controls in [dry run
  mode](https://docs.cloud.google.com/vpc-service-controls/docs/dry-run-mode) to monitor requests to
  protected services without preventing access and to understand traffic
  requests to your projects. You can also create honeypot perimeters to
  identify unexpected or malicious attempts to probe accessible services.

You can use an organization access policy and configure VPC Service Controls for
your entire Google Cloud organization, or use [scoped
policies](https://docs.cloud.google.com/access-context-manager/docs/scoped-policies) and configure
VPC Service Controls for a folder or project in the organization. You retain the
flexibility to process, transform, and copy data within the perimeter.

VPC Service Controls configurations are managed at the organization level by
default, but scoped access policies for folders or projects can be used to
delegate administration of service perimeters further down the resource
hierarchy.

### VPC Service Controls and metadata

VPC Service Controls is not designed to enforce comprehensive controls on
metadata movement.

In this context, *data* is defined as content stored in
a Google Cloud resource. For example, the contents of a
Cloud Storage object. *Metadata* is defined as the attributes of the
resource or its parent. For example, Cloud Storage bucket names.

The primary goal of VPC Service Controls is to control the movement of data,
rather than metadata, across a service perimeter through supported services.
VPC Service Controls also manages access to metadata, but there might be
scenarios in which metadata can be copied and accessed without
VPC Service Controls policy checks.

We recommend that you rely on IAM, including the use of
[custom roles](https://docs.cloud.google.com/iam/docs/understanding-custom-roles),
to ensure appropriate control over access to metadata.

## Capabilities

VPC Service Controls lets you define security policies that prevent access
to Google-managed services outside of a trusted perimeter, block access to data
from untrusted locations, and mitigate data exfiltration risks.

You can use VPC Service Controls for the following use cases:

- [Isolate Google Cloud resources and VPC networks](#isolate)
  into service perimeters.
- [Extend perimeters to on-premises networks](#hybrid_access) by using
  authorized VPC networks that contain VPN or
  Cloud Interconnect landing zones.
- [Control access to Google Cloud resources](#internet) from the internet.
- [Protect data exchange across perimeters and organizations](https://docs.cloud.google.com/vpc-service-controls/docs/secure-data-exchange)
  by using ingress and egress rules.
- [Allow context-aware access to resources](https://docs.cloud.google.com/vpc-service-controls/docs/context-aware-access)
  based on client attributes by using ingress rules.

### Isolate Google Cloud resources into service perimeters

A **service perimeter** creates a security boundary around Google Cloud
resources. A service perimeter allows free communication within the perimeter
but, by default, blocks communication to Google Cloud services across the
perimeter.

The perimeter works specifically with Google Cloud managed services. The
perimeter doesn't block access to any third-party APIs or services on the
internet.

You can configure a perimeter to control the following types of communications:

- From public internet to customer resources within managed services
- From virtual machines (VMs) to a Google Cloud service (API)
- Between Google Cloud services

VPC Service Controls doesn't require you to have a Virtual Private Cloud
(VPC) network. To use
VPC Service Controls without having any resources on a VPC
network, you can allow traffic from external IP ranges or certain
[IAM](https://docs.cloud.google.com/iam/docs) principals. For more information, see
[Create and manage access levels](https://docs.cloud.google.com/vpc-service-controls/docs/use-access-levels#create_and_manage_access_levels).

Here are some examples of VPC Service Controls creating a security boundary:

- A VM within a [VPC network](https://docs.cloud.google.com/vpc/docs/vpc)
  that is part of a service perimeter can read from or write to a Cloud Storage
  bucket in the same perimeter. However, VPC Service Controls doesn't allow
  VMs within VPC networks that are outside the perimeter to
  access Cloud Storage buckets that are inside the perimeter. You must
  specify an ingress policy to allow VMs within VPC networks that are outside the
  perimeter to access Cloud Storage buckets that are inside the perimeter.
- A host project contains separate VPC networks for
  development and production, and each network is in a different service
  perimeter. A VM in the development network can access resources in the
  development perimeter, but it can't access resources in the production
  perimeter. For more information, see
  [Management of VPC networks in service perimeters](https://docs.cloud.google.com/vpc-service-controls/docs/vpc-perimeters-management).
- A copy operation between two Cloud Storage buckets succeeds if both
  buckets are in the same service perimeter, but if one of the
  buckets is outside the perimeter, the copy operation fails.
- VPC Service Controls doesn't allow a VM within a VPC network that is inside a
  service perimeter to access Cloud Storage buckets that
  are outside the perimeter.

The following diagram shows a service perimeter that allows communication between a
VPC project and Cloud Storage bucket inside the perimeter but blocks
all communication across the perimeter:

### Extend perimeters to an authorized VPN or Cloud Interconnect

You can extend a service perimeter to on-premises workloads that connect to
Google Cloud through Cloud VPN or Cloud Interconnect. The
VPC network where the Cloud VPN tunnel or
Cloud Interconnect attachment terminates is called the *landing zone*
VPC network. When the landing zone network is in a service perimeter and you use
[Private Google Access for on-premises hosts](https://docs.cloud.google.com/vpc-service-controls/docs/private-connectivity),
VPC Service Controls treats requests from on-premises hosts that are routed
through that network as requests from inside the perimeter. Google recommends
sending these requests to the
[restricted VIP](https://docs.cloud.google.com/vpc-service-controls/docs/private-connectivity#ip-ranges).

- On-premises hosts can privately access protected resources inside the same
  service perimeter.
- On-premises hosts can't access protected resources outside the perimeter,
  including resources in other perimeters, unless a perimeter bridge or an
  egress rule allows the access. Access to another perimeter by using an egress
  rule also requires a matching ingress rule.

If necessary, you can still let on-premises workloads use the internet to
access Google APIs and services that VPC Service Controls doesn't support,
such as Gmail.

The following diagram shows a service perimeter that extends to hybrid environments
with Private Google Access:

### Control access to Google Cloud resources from the internet

Access from the internet to managed resources within a service perimeter is
denied by default. Optionally, you can enable access based on the context of the
request. To do so, you can create ingress rules or access levels to permit
access based on various attributes, such as the source IP address, identity, or
source Google Cloud project. If requests made from the internet don't meet
the criteria defined in the ingress rule or access level, the requests are
denied.

To use the Google Cloud console to access resources within a perimeter,
you must configure an access level that allows access from one or more IPv4
and IPv6 ranges, or to specific user accounts.

The following diagram shows a service perimeter that allows access from the internet
to protected resources based on the configured access levels, such as IP address or device policy:

## Other controls to mitigate data exfiltration risks

- **Domain restricted sharing**: You can consider setting up an
  organizational policy to limit resource sharing to identities that belong to a
  particular organization resource. For more information, see
  [Restricting
  identities by domain](https://docs.cloud.google.com/resource-manager/docs/organization-policy/restricting-domains).
- **Uniform bucket-level access**: To uniformly control access to your
  Cloud Storage buckets, consider setting up bucket-level
  IAM permissions. Using uniform bucket-level access lets you use
  other Google Cloud security features such as domain restricted sharing,
  [Workforce Identity Federation](https://docs.cloud.google.com/iam/docs/workforce-identity-federation),
  and [IAM conditions](https://docs.cloud.google.com/iam/docs/conditions-overview).
- **Multi-factor authentication**: We recommend using
  [multi-factor authentication to
  access your Google Cloud resources](https://docs.cloud.google.com/identity/solutions/enforce-mfa).
- **Post-deployment scans**: You can consider using the following
  post-deployment scanning tools to scan for open Cloud Storage buckets:
  1. [Security Command Center](https://docs.cloud.google.com/security-command-center/docs/security-command-center-overview)
  2. [Cloud Asset Inventory](https://docs.cloud.google.com/asset-inventory/docs/overview) to search asset metadata history and analyze
     IAM policy to understand who has access to what.
  3. Third-party tools like Palo Alto Prisma Cloud
- **De-identification of sensitive data**: You can consider using
  [Sensitive Data Protection](https://docs.cloud.google.com/sensitive-data-protection/docs/sensitive-data-protection-overview) to discover, classify, and de-identify
  sensitive data inside and outside Google Cloud. De-identification of
  sensitive data can be done by redaction, tokenization, or encryption.
- **Automation using infrastructure-as-code tools**: We recommend that
  you deploy Cloud Storage buckets using an automation tool to control access
  to the buckets. Pass the infrastructure-as-code through human or automated
  reviews before deployment.

## Unsupported services

For more information about products and services that VPC Service Controls
supports, see
[Supported products and
limitations](https://docs.cloud.google.com/vpc-service-controls/docs/supported-products).

> [!WARNING]
> Don't enable unsupported services to access the data of
> supported products and services. Unexpected issues can occur when an
> unsupported service accesses a supported service, especially within the same
> project.
>
> Unsupported services might not function in a project protected by
> VPC Service Controls, especially when storage services such as
> Cloud Storage or Pub/Sub are restricted. Deploy
> unsupported Google Cloud services in projects outside perimeters. To
> allow an external service account inbound access to supported resources in a
> perimeter, configure an
> [access level](https://docs.cloud.google.com/vpc-service-controls/docs/use-access-levels) or
> [ingress
> rule](https://docs.cloud.google.com/vpc-service-controls/docs/ingress-egress-rules#ingress-rules-reference) and
> [apply
> it to the perimeter](https://docs.cloud.google.com/vpc-service-controls/docs/manage-service-perimeters#add-access-level).

When you configure a service perimeter in the Google Cloud console, the
Google Cloud console displays only supported services. You can't add an
unsupported service to a perimeter's restricted services list. the `gcloud` command-line tool and
the Access Context Manager API return an error. VPC Service Controls doesn't protect
data stored in unsupported services. Access levels, ingress rules, and egress
rules don't control requests to unsupported APIs.

VPC Service Controls blocks cross-project access to data in supported
services. Routing traffic through the
[restricted VIP](https://docs.cloud.google.com/vpc-service-controls/docs/private-connectivity)
(`restricted.googleapis.com`) blocks workloads in a perimeter from
calling unsupported APIs, regardless of access levels or egress rules. To
allow calls to specific unsupported APIs over the
[private
VIP](https://docs.cloud.google.com/vpc/docs/configure-private-google-access#config-options) (`private.googleapis.com`), configure
[VPC Service Controls
service patterns](https://docs.cloud.google.com/vpc-service-controls/docs/vpc-accessible-services#service-patterns). Service patterns only filter reachable API URL patterns.
They don't prevent data exfiltration through an allowed unsupported API.

## Known limitations

There are some known limitations with certain Google Cloud services,
products, and interfaces when you use VPC Service Controls. For example,
VPC Service Controls doesn't support all Google Cloud services.
Therefore, don't enable unsupported Google Cloud services in the
perimeter. For more information, see the
[VPC Service Controls supported products list](https://docs.cloud.google.com/vpc-service-controls/docs/supported-products#supported_products).
If you need to use a service that VPC Service Controls doesn't support,
enable the service in a project that is outside the perimeter.

We recommend that you review known limitations before you include
Google Cloud services in the perimeter. For more information, see the
[VPC Service Controls service limitations](https://docs.cloud.google.com/vpc-service-controls/docs/supported-products#service-limitations).

## Glossary

In this document, you have learned about several new concepts introduced by
VPC Service Controls:

VPC Service Controls
:   Technology that enables you to define a service perimeter
    around resources of Google-managed services to control communication to and
    between those services.

service perimeter
:   A service perimeter around Google-managed resources. Allows free
    communication within the perimeter but, by default, blocks all communication
    across the perimeter.

ingress rule
:   A rule that allows an API client that is outside the perimeter to access
    resources within a perimeter. For more information, see
    [Ingress and egress rules](https://docs.cloud.google.com/vpc-service-controls/docs/ingress-egress-rules).

egress rule
:   A rule that allows an API client or resource that is inside the perimeter to
    access Google Cloud resources outside the perimeter. The perimeter
    does not block access to any third-party API or services on the internet.

service perimeter bridge
:   A perimeter bridge allows projects in different service perimeters to
    communicate. Perimeter bridges are bidirectional, allowing projects from
    each service perimeter equal access within the scope of the bridge.

    > [!NOTE]
    > Instead of using a perimeter bridge, we recommend using ingress and
    > egress rules that provide more granular controls.

Access Context Manager
:   A context-aware request classification service that can map a request to
    an access level based on specified attributes of the client, such as the
    source IP address. For more information, see
    [Overview of Access Context Manager](https://docs.cloud.google.com/access-context-manager/docs/overview).

access level
:   A classification of requests over the internet based on several attributes,
    such as source IP range, client device, geolocation, and others. Just like
    an ingress rule, you can use an access level to configure a service
    perimeter to grant access from the internet based on the access level
    associated with a request. You can
    [create an access level using Access Context Manager](https://docs.cloud.google.com/access-context-manager/docs/create-basic-access-level).

access policy
:   A Google Cloud resource object that defines service perimeters. You
    can create access policies that are scoped to specific folders or projects
    alongside an access policy that can apply to the entire organization. An
    organization can have only one organization-level access policy.

scoped policy
:   A scoped policy is an access policy that is scoped to specific folders or
    projects alongside an access policy that applies to the entire organization.
    For more information, see
    [Overview of scoped policies](https://docs.cloud.google.com/access-context-manager/docs/scoped-policies).

restricted VIP
:   The restricted VIP provides a private network route for products and APIs
    supported by VPC Service Controls in order to make data and resources used by
    those products inaccessible from the internet. `restricted.googleapis.com`
    resolves to `199.36.153.4/30`.
    This IP address range is not announced to the internet.

## What's next

- Learn about
  [service perimeter configuration](https://docs.cloud.google.com/vpc-service-controls/docs/service-perimeters).
- Understand how to manage
  [VPC networks in service perimeters](https://docs.cloud.google.com/vpc-service-controls/docs/vpc-perimeters-management).
- Review the [known service limitations](https://docs.cloud.google.com/vpc-service-controls/docs/supported-products#service-limitations).

---

## Attribution & Provenance

- **Source**: [VPC Service Controls Perimeters, Bridges & Ingress/Egress Rules](https://docs.cloud.google.com/vpc-service-controls/docs/overview)
- **Copyright**: © Google LLC
- **Prose License**: [Creative Commons Attribution 4.0 International (`CC-BY-4.0`)](https://creativecommons.org/licenses/by/4.0/)
- **Code Samples License**: [Apache License, Version 2.0 (`Apache-2.0`)](https://www.apache.org/licenses/LICENSE-2.0)
- **Modifications**: Converted from Google Cloud documentation HTML to normalized GitHub-Flavored Markdown for offline Deep Skill progressive disclosure.
