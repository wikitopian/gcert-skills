# Private Service Connect

![Shared VPC host/service topology paired with Private Service Connect endpoints and backends across overlapping RFC 1918 CIDRs — Labels: Shared VPC Host Project (10.10.0.0/16), Acquired / Producer VPC (Overlapping 10.10.0.0/16), Google Managed APIs & SaaS, Service Project A: GKE, Service Project B: Cloud Run, PSC Endpoint (10.10.50.10), PSC for Google APIs, PSC Service Attachment, Internal Passthrough/App LB, Storage & BigQuery APIs, Consumer, Endpoint, VIP, Producer, Backend, Managed, HTTPS, PSC Tunnel](../../images/shared-vpc-psc-hub-spoke.webp "VPC & Private Service Connect: Shared VPC host/service topology paired with Private Service Connect endpoints and backends across overlapping RFC 1918 CIDRs")
<!-- image-meta: {"file":"../../images/shared-vpc-psc-hub-spoke.webp","skill":"gcert-pca","section":"VPC & Private Service Connect","width":1920,"height":1120,"caption":"Shared VPC host/service topology paired with Private Service Connect endpoints and backends across overlapping RFC 1918 CIDRs","labels":["Shared VPC Host Project (10.10.0.0/16)","Acquired / Producer VPC (Overlapping 10.10.0.0/16)","Google Managed APIs & SaaS","Service Project A: GKE","Service Project B: Cloud Run","PSC Endpoint (10.10.50.10)","PSC for Google APIs","PSC Service Attachment","Internal Passthrough/App LB","Storage & BigQuery APIs","Consumer","Endpoint","VIP","Producer","Backend","Managed","HTTPS","PSC Tunnel","Producer NAT","TLS","Private VIP"],"license":"CC-BY-4.0","attribution":"CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC"} -->

This document provides an overview of Private Service Connect.

Private Service Connect is a capability of Google Cloud networking that
allows *consumers* to access *managed services* privately from
inside their VPC network. Similarly, it allows managed service
*producers* to host these services in their own separate VPC
networks and offer a private connection to their consumers. For example, when
you use Private Service Connect to access Cloud SQL, you are
the service consumer, and Google is the service producer.

With Private Service Connect, consumers can use their own internal IP
addresses to access services without leaving their VPC networks.
Traffic remains entirely within Google Cloud. Private Service Connect
provides service-oriented access between consumers and producers with granular
control over how services are accessed.

Private Service Connect lets you send
traffic to endpoints and backends that forward the traffic to managed
services, including Google APIs and published services. Private Service Connect interfaces let managed services
initiate connections to consumer VPC networks.

## Choosing a Private Service Connect feature

The following table summarizes which Private Service Connect
features to use for different use cases.

| Use case | Private Service Connect feature |
| --- | --- |
| Consume services | - [Endpoints](#endpoints) provide layer 4 connectivity to   services. - If you need load balancer features, such as custom URLs or   advanced traffic management, use [backends](#backends). |
| Produce services | - [Published services](#published-services) let consumers   send requests to your service. - If you need to initiate connections to consumers, use   [interfaces.](#interfaces) |

## Private Service Connect types

Private Service Connect is available in different types that
provide different capabilities and modes of communication.

*Service producers* publish their applications to consumers by creating
Private Service Connect services. *Service consumers* access
those Private Service Connect services directly through one of
these Private Service Connect types:

- [Private Service Connect endpoints](#endpoints). Endpoints
  are deployed by using forwarding rules that provide the consumer an IP
  address that is mapped to the Private Service Connect
  service.
- [Private Service Connect backends](#backends). Backends are
  deployed by using network endpoint groups (NEGs) that let consumers direct
  traffic to their load balancer before reaching a
  Private Service Connect service.

Service producers can initiate connections to service consumers by using
[Private Service Connect interfaces](https://docs.cloud.google.com/vpc/docs/about-private-service-connect-interfaces).
Private Service Connect interfaces provide bidirectional
communication and can be used in the same VPC network as
endpoints and backends.

### Endpoints

Private Service Connect endpoints are internal IP addresses in a
consumer VPC network that can be directly accessed by clients in
that network. Endpoints are created by deploying a [forwarding
rule](https://docs.cloud.google.com/sdk/gcloud/reference/compute/forwarding-rules/create)
that references a [service attachment](#service-attachments), a [bundle of
global Google APIs](https://docs.cloud.google.com/vpc/docs/about-accessing-google-apis-endpoints#supported-apis),
or a [regional or multi-regional API](https://docs.cloud.google.com/vpc/docs/about-accessing-regional-google-apis-endpoints).

The following diagram shows a Private Service Connect endpoint
that targets a published service that is running in a separate
VPC network and organization.
Private Service Connect endpoints and published services let two
independent companies communicate with each other by using internal IP addresses.
For more information, see [About accessing published services through
endpoints](https://docs.cloud.google.com/vpc/docs/about-accessing-vpc-hosted-services-endpoints).

Private Service Connect lets you send
traffic to endpoints that forward the traffic to published services in
another VPC network.

Similarly, a Private Service Connect endpoint can be used to
access Google APIs such as Cloud Storage or BigQuery.
This functionality is similar to Private Google Access, except that you can
use your own internal IP addresses for endpoints.
Private Service Connect lets you more directly control routing
and create as many endpoints as necessary for your network. For more
information, see [About accessing Google APIs through
endpoints](https://docs.cloud.google.com/vpc/docs/about-accessing-google-apis-endpoints).

Private Service Connect lets you send
traffic to endpoints that forward the traffic to Google APIs.

### Backends

[Private Service Connect backends](https://docs.cloud.google.com/vpc/docs/private-service-connect-backends)
let Google Cloud load
balancers send traffic through Private Service Connect to reach
published services or Google APIs. The backends are deployed through
Private Service Connect [network endpoint groups
(NEGs)](https://docs.cloud.google.com/sdk/gcloud/reference/compute/network-endpoint-groups/create)
that reference a producer service attachment or a supported Google API. Placing a
load balancer in front of a managed service provides the consumer with more
visibility and control than is possible through a
Private Service Connect endpoint. Backends let you create
configurations such as the following:

- Customer-owned domains and certificates in front of managed services
- Consumer-controlled failover between managed services in different
  regions
- Centralized security configuration and access control for managed services

The following diagram shows an internal Application Load Balancer deployed with
Private Service Connect backends that reference a published
service. There are two load balancers in the configuration:

- The consumer load balancer that provides control, visibility, and security
  of traffic to the service.
- The producer load balancer that load balances traffic across the service
  backends.

Private Service Connect lets you send
traffic to backends that forward the traffic to published services.

Similarly to Private Service Connect endpoints, backends also
support targeting Google APIs. The following diagram shows an internal Application Load Balancer
that targets a Cloud Storage bucket and terminates traffic by using a
customer-owned domain.

Private Service Connect lets you send
traffic to backends that forward the traffic to a regional Google API.

### Interfaces

A [Private Service Connect interface](https://docs.cloud.google.com/vpc/docs/about-private-service-connect-interfaces) is a special type of
[network interface](https://docs.cloud.google.com/vpc/docs/multiple-interfaces-concepts#specifications)
that refers to a [network attachment](https://docs.cloud.google.com/vpc/docs/about-network-attachments).

A service producer can create a Private Service Connect interface
and request a connection to a network attachment. If the service consumer
accepts the connection, Google Cloud allocates the interface an IP address
from a subnet in the consumer VPC network that's specified by the
network attachment. The VM of the Private Service Connect
interface has a second standard network interface that connects to the
producer's VPC network.

A connection between a Private Service Connect interface and a
network attachment is similar to the connection between a
Private Service Connect [endpoint](#endpoints)
and a
[service attachment](#service-attachments), but
it has two key differences:

- A Private Service Connect interface lets a producer
  VPC network initiate connections to a consumer VPC
  network (managed service egress). An endpoint works in the reverse direction,
  letting a consumer VPC network initiate connections to a producer
  VPC network (managed service ingress).
- A Private Service Connect interface connection is transitive.
  This means that workloads in a producer network can initiate connections to
  other workloads that are
  [connected to the consumer VPC network](https://docs.cloud.google.com/vpc/docs/about-private-service-connect-interfaces#other-networks).
  Private Service Connect endpoints can only initiate connections
  to the producer VPC network.

Private Service Connect interfaces
let service producers initiate connections to service consumers.

## Private Service Connect managed services

Managed services are services that are owned and managed by someone other than
the service consumer. Private Service Connect can be used to
access managed services that are owned by Google, third-party software as a
service (SaaS) companies, or other teams within the consumer's own company. Both
published services and Google APIs can be targets of
Private Service Connect.

Private Service Connect supports access to the following types of
managed services:

- Published VPC-hosted services
- Google APIs

### Published services

[Published services](https://docs.cloud.google.com/vpc/docs/about-vpc-hosted-services) are VPC-hosted
services that are deployed in the producer's VPC network and are
accessed from the consumer's VPC network. Publishing a service
lets the service producer own and control the deployment of the service in their
own VPC network. Published services can include the following:

- [**Google services**](https://docs.cloud.google.com/vpc/docs/private-service-connect-compatibility#google-services)
  such as GKE, Apigee, or Managed Service for Apache Airflow.
  These services run in tenant projects and VPC networks that
  are managed by Google.
- [**Third-party services**](https://docs.cloud.google.com/vpc/docs/private-service-connect-compatibility#third-party-services)
  where third parties offer private access to a published service in
  Google Cloud.
- **Intra-organization services** where a single company has clients
  accessing internal applications across different VPC
  networks. Some organizations use separate VPC networks for
  internal segmentation. Given that configuration, one team can offer a
  managed service to a different team that operates in a separate
  VPC network.

#### Service attachments

[Service
attachments](https://docs.cloud.google.com/sdk/gcloud/reference/compute/service-attachments/create)
are resources that are used to create Private Service Connect
published services.

Service attachments can be accessed by using
[endpoints](https://docs.cloud.google.com/vpc/docs/about-accessing-vpc-hosted-services-endpoints) or
[backends](https://docs.cloud.google.com/vpc/docs/private-service-connect-backends). Multiple backends or
endpoints can connect to the same service attachment, which lets multiple
VPC networks or multiple consumers access the same service
instance.

A service attachment targets a producer load balancer and lets clients in a
consumer VPC network access the load balancer. The service
attachment configuration defines the following:

- A consumer accept list that defines which consumers are allowed to connect
  to the service.
- The [NAT subnet](https://docs.cloud.google.com/vpc/docs/about-vpc-hosted-services#psc-subnets) where
  translated traffic is sourced from in the producer VPC
  network.
- An optional [DNS
  domain](https://docs.cloud.google.com/vpc/docs/dns-vpc-hosted-services#dns-configuration-producer), if
  provided, that is used in the [DNS entries for
  endpoints](https://docs.cloud.google.com/vpc/docs/dns-vpc-hosted-services#auto-dns-consumer) that are
  automatically created in the consumer's Cloud DNS zone.

### Google APIs

Using Private Service Connect to access Google APIs is an
alternative to using Private Google Access or the public domain names
for Google APIs. In this case, the producer is Google.

Google APIs can be accessed by using endpoints or backends.

- Endpoints let you target a [bundle of global Google
  APIs](https://docs.cloud.google.com/vpc/docs/about-accessing-google-apis-endpoints#supported-apis), or a
  [regional or multi-regional Google API](https://docs.cloud.google.com/vpc/docs/regional-service-endpoints).
- Backends let you target a [global Google
  API](https://docs.cloud.google.com/vpc/docs/private-service-connect-backends#global-google-apis), a
  [regional Google API](https://docs.cloud.google.com/vpc/docs/private-service-connect-backends#google-apis), or a
  [multi-regional Google API](https://docs.cloud.google.com/vpc/docs/private-service-connect-backends#multiregional-google-apis).

Using Private Service Connect lets you do the following:

- Create one or more internal IP addresses to access Google APIs for different
  use cases.
- Direct on-premises traffic to specific IP addresses and regions when
  accessing Google APIs.

- Centralize Google API traffic through a
  [supported load balancer](https://docs.cloud.google.com/vpc/docs/about-vpc-hosted-services#backend-support)
  to apply your own certificates, security policies, or observability.

## Private Service Connect characteristics

Private Service Connect provides private connectivity that has
the following characteristics:

- **Service-oriented design**. Producer services are published through load
  balancers that expose a single IP address to the consumer
  VPC network. Consumer traffic that accesses producer services
  is unidirectional and can only access the service IP address, rather than
  having access to an entire peered VPC network.
- **Explicit authorization**. Private Service Connect provides
  an authorization model that gives consumers and producers granular control,
  ensuring that only the intended service endpoints and no other resources can
  connect to a service.
- **No shared dependencies**. Traffic between consumer and producers uses NAT
  so that no IP address coordination or other shared resource dependencies
  exist between the consumer and producer VPC networks. This
  independence helps to simplify deployment and scaling of the service.
- **Line-rate performance**. [Private Service Connect traffic](https://docs.cloud.google.com/vpc/docs/private-service-connect-architecture)
  goes directly from the physical machine that hosts the consumer client
  VM to the physical machine that hosts the producer load balancer VM. The physical host machines perform NAT directly, reducing latency. The
  bandwidth capacity of Private Service Connect is limited only
  by the bandwidth capacity of the physical host machines that are
  directly communicating.

To learn more about the internal design of
Private Service Connect, see
[Private Service Connect architecture and
performance](https://docs.cloud.google.com/vpc/docs/private-service-connect-architecture).

## What's next

- Learn about [accessing published services through endpoints](https://docs.cloud.google.com/vpc/docs/about-accessing-vpc-hosted-services-endpoints).
- Learn about [accessing Google APIs through endpoints](https://docs.cloud.google.com/vpc/docs/about-accessing-google-apis-endpoints).
- Learn about [backends](https://docs.cloud.google.com/vpc/docs/private-service-connect-backends).
- Learn about [publishing
  services](https://docs.cloud.google.com/vpc/docs/about-vpc-hosted-services).
- Complete a codelab to [use Private Service Connect to publish and consume services with
  GKE](https://codelabs.developers.google.com/cloudnet-psc-ilb-gke#0).

---

## Attribution & Provenance

- **Source**: [Private Service Connect (PSC) Endpoints, Backends & Service Attachments](https://docs.cloud.google.com/vpc/docs/private-service-connect)
- **Copyright**: © Google LLC
- **Prose License**: [Creative Commons Attribution 4.0 International (`CC-BY-4.0`)](https://creativecommons.org/licenses/by/4.0/)
- **Code Samples License**: [Apache License, Version 2.0 (`Apache-2.0`)](https://www.apache.org/licenses/LICENSE-2.0)
- **Modifications**: Converted from Google Cloud documentation HTML to normalized GitHub-Flavored Markdown for offline Deep Skill progressive disclosure.
