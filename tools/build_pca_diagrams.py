#!/usr/bin/env python3
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""
Deterministic generator for all 14 clean-room EXIF-tagged WebP architecture
diagrams in `skills/gcert-pca/images/` plus `cache/pca-figures-manifest.json`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tools.diagram_svg import (
    ArchitectureDiagram,
    DiagramEdge,
    DiagramNode,
    DiagramZone,
    render_architecture_svg,
)
from tools.exif_webp import render_svg_to_exif_webp

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "gcert-pca"
IMAGES_DIR = REPO_ROOT / "skills" / SKILL_NAME / "images"
MANIFEST_PATH = REPO_ROOT / "cache" / "pca-figures-manifest.json"


def pca_diagram_specs() -> list[dict[str, Any]]:
    return [
        {
            "slug": "well-architected-pillars",
            "section": "Well-Architected Framework",
            "caption": "Google Cloud Well-Architected Framework six pillars feeding continuous architectural trade-off evaluation",
            "diagram": ArchitectureDiagram(
                title="Google Cloud Well-Architected Framework — Six Pillars",
                subtitle="Translating business KPIs, compliance constraints, and SLO budgets into cloud topology choices",
                zones=[
                    DiagramZone("pillars", "Core Architectural Pillars", 30, 95, 610, 415, "slate"),
                    DiagramZone("outcomes", "Architectural Decision Loop", 670, 95, 260, 415, "blue"),
                ],
                nodes=[
                    DiagramNode("opex", "Operational Excellence", "IaC, CI/CD, progressive\ndelivery, blameless postmortems", "Pillar 1", 55, 135, 265, 95, "blue"),
                    DiagramNode("sec", "Security, Privacy & Compliance", "Zero trust, IAM least privilege,\nVPC-SC, CMEK, Assured Workloads", "Pillar 2", 350, 135, 265, 95, "rose"),
                    DiagramNode("rel", "Reliability", "Multi-zone/region HA, SLOs,\nerror budgets, tested RPO/RTO", "Pillar 3", 55, 260, 265, 95, "emerald"),
                    DiagramNode("perf", "Performance Optimization", "Right-sized compute, caching,\nglobal Anycast LB, tiering", "Pillar 4", 350, 260, 265, 95, "purple"),
                    DiagramNode("cost", "Cost Optimization", "CUDs, Spot/Batch, Autoclass,\nautoscaling, FinOps attribution", "Pillar 5", 55, 385, 265, 95, "amber"),
                    DiagramNode("sust", "Sustainability", "Low-CFE regions, carbon-aware\nbatch scheduling, idle pruning", "Pillar 6", 350, 385, 265, 95, "teal"),
                    DiagramNode("req", "Constraint Intake", "Latency, RPO/RTO, residency,\nteam ops capacity & budget", "", 700, 150, 200, 95, "slate"),
                    DiagramNode("matrix", "Managed-First Trade-Off", "Prefer managed services unless\ncustom kernel/control required", "", 700, 285, 200, 95, "blue"),
                    DiagramNode("obs", "SLO & Cost Telemetry", "Cloud Monitoring, Billing\nExports & Recommender loop", "", 700, 410, 200, 80, "emerald"),
                ],
                edges=[
                    DiagramEdge("sec", "req", "Guardrails"),
                    DiagramEdge("perf", "matrix", "Sizing"),
                    DiagramEdge("sust", "obs", "Carbon/FinOps"),
                    DiagramEdge("req", "matrix", "Filter"),
                    DiagramEdge("matrix", "obs", "Validate"),
                ],
            ),
        },
        {
            "slug": "resource-hierarchy-iam",
            "section": "Resource Hierarchy & IAM Governance",
            "caption": "Enterprise Google Cloud Organization hierarchy combining inherited IAM Allow, IAM Deny guardrails, Organization Policies, and Privileged Access Manager",
            "diagram": ArchitectureDiagram(
                title="Enterprise Resource Hierarchy & Policy Inheritance",
                subtitle="Effective access = (Union of inherited + local Allow) MINUS (Any inherited or local IAM Deny)",
                zones=[
                    DiagramZone("org", "Organization Node (example.com) — Org Policies + IAM Deny Guardrails", 30, 90, 900, 425, "slate"),
                    DiagramZone("fprod", "Folder: Production (VPC-SC + Assured Workloads)", 55, 230, 545, 260, "rose"),
                    DiagramZone("fnonprod", "Folder: Non-Production / Sandbox", 630, 230, 275, 260, "teal"),
                ],
                nodes=[
                    DiagramNode("id", "Cloud Identity / Workforce Pool", "External IdP SAML/OIDC\ngroup-based RBAC", "Identity", 60, 125, 255, 80, "purple"),
                    DiagramNode("orgpol", "Organization Policies", "constraints/compute.vmExternalIpAccess\ngcp.resourceLocations", "Resource", 355, 125, 270, 80, "amber"),
                    DiagramNode("pam", "Privileged Access Manager", "JIT time-bound elevation\nwith approval + audit trail", "JIT Admin", 660, 125, 240, 80, "rose"),
                    DiagramNode("hostp", "Host Project (net-prod)", "Shared VPC subnets,\nroutes & firewall policies", "Networking", 80, 275, 235, 90, "blue"),
                    DiagramNode("svcp", "Service Project (app-prod)", "GKE / Cloud Run workloads\nWorkload Identity Federation", "Workloads", 340, 275, 235, 90, "emerald"),
                    DiagramNode("secp", "Central Logging & KMS Project", "Aggregated Log Sink,\nCloud KMS CMEK keys", "Security", 210, 385, 260, 85, "amber"),
                    DiagramNode("devp", "Dev / Staging Projects", "Budget alerts, Spot quotas,\nno prod data perimeter bridge", "Dev", 655, 295, 225, 105, "teal"),
                ],
                edges=[
                    DiagramEdge("id", "hostp", "Group Roles"),
                    DiagramEdge("orgpol", "svcp", "Constraints"),
                    DiagramEdge("pam", "secp", "JIT Breakglass", dashed=True),
                    DiagramEdge("hostp", "svcp", "Subnet IAM"),
                ],
            ),
        },
        {
            "slug": "shared-vpc-psc-hub-spoke",
            "section": "VPC & Private Service Connect",
            "caption": "Shared VPC host/service topology paired with Private Service Connect endpoints and backends across overlapping RFC 1918 CIDRs",
            "diagram": ArchitectureDiagram(
                title="Shared VPC + Private Service Connect (PSC) Topology",
                subtitle="Unidirectional, NAT-isolated service consumption across overlapping CIDRs without transitive peering",
                zones=[
                    DiagramZone("shared", "Shared VPC Host Project (10.10.0.0/16)", 30, 95, 430, 410, "blue"),
                    DiagramZone("partner", "Acquired / Producer VPC (Overlapping 10.10.0.0/16)", 500, 95, 430, 245, "purple"),
                    DiagramZone("gapis", "Google Managed APIs & SaaS", 500, 360, 430, 145, "emerald"),
                ],
                nodes=[
                    DiagramNode("gke", "Service Project A: GKE", "Pod/Service secondary ranges\nNetwork Admin separation", "Consumer", 55, 140, 195, 95, "blue"),
                    DiagramNode("run", "Service Project B: Cloud Run", "Direct VPC Egress\nto internal PSC IPs", "Consumer", 55, 265, 195, 95, "teal"),
                    DiagramNode("pscep", "PSC Endpoint (10.10.50.10)", "Forwarding rule + Private DNS\npsc.internal.example", "Endpoint", 270, 185, 170, 100, "amber"),
                    DiagramNode("pscapi", "PSC for Google APIs", "all-apis / vpc-sc bundle\n(e.g. 10.10.255.1)", "VIP", 270, 385, 170, 95, "emerald"),
                    DiagramNode("att", "PSC Service Attachment", "NAT subnet + consumer\nproject allowlist", "Producer", 525, 185, 175, 100, "purple"),
                    DiagramNode("ilb", "Internal Passthrough/App LB", "Producer backends in\nisolated tenant VPC", "Backend", 730, 185, 175, 100, "slate"),
                    DiagramNode("bq", "Storage & BigQuery APIs", "Private path inside\nVPC-SC perimeter", "Managed", 560, 395, 320, 85, "emerald"),
                ],
                edges=[
                    DiagramEdge("gke", "pscep", "HTTPS"),
                    DiagramEdge("run", "pscep", "HTTPS"),
                    DiagramEdge("pscep", "att", "PSC Tunnel"),
                    DiagramEdge("att", "ilb", "Producer NAT"),
                    DiagramEdge("run", "pscapi", "TLS"),
                    DiagramEdge("pscapi", "bq", "Private VIP"),
                ],
            ),
        },
        {
            "slug": "hybrid-connectivity-ha",
            "section": "Hybrid & Multicloud Connectivity",
            "caption": "99.99% SLA Dedicated Interconnect topology across two metropolitan Edge Availability Domains alongside HA VPN over Cloud Router dynamic BGP",
            "diagram": ArchitectureDiagram(
                title="99.99% High-Availability Hybrid Connectivity Matrix",
                subtitle="Dual-metro redundant VLAN attachments with Global Dynamic Routing + HA VPN encrypted overlay",
                zones=[
                    DiagramZone("onprem", "On-Premises Data Centers", 25, 95, 235, 415, "slate"),
                    DiagramZone("colos", "2x Metro Colocation Facilities (2 EADs each)", 285, 95, 285, 415, "amber"),
                    DiagramZone("gcp", "Google Cloud VPC (Global Dynamic Routing Mode)", 595, 95, 340, 415, "blue"),
                ],
                nodes=[
                    DiagramNode("dc1", "On-Prem Router Metro A", "Redundant BGP peers\nBFD / MED failover", "DC-East", 45, 145, 195, 100, "slate"),
                    DiagramNode("dc2", "On-Prem Router Metro B", "Distinct metro area\n99.99% SLA requirement", "DC-Central", 45, 355, 195, 100, "slate"),
                    DiagramNode("ic1", "2x Dedicated/Partner VLANs", "Metro A: Domain 1 & Domain 2\n10-100 Gbps or 50 Mbps-50 Gbps", "Metro A", 305, 145, 245, 100, "amber"),
                    DiagramNode("havpn", "HA VPN over Interconnect", "IPsec encryption layer over\nVLAN attachments (MACsec alt.)", "Encrypted", 305, 265, 245, 75, "rose"),
                    DiagramNode("ic2", "2x Dedicated/Partner VLANs", "Metro B: Domain 1 & Domain 2\nFour total attachments = 99.99%", "Metro B", 305, 355, 245, 100, "amber"),
                    DiagramNode("cr1", "Cloud Router (us-east4)", "ASN 16550 dynamic BGP\nRegional HA control plane", "Region A", 620, 145, 290, 100, "blue"),
                    DiagramNode("cr2", "Cloud Router (us-central1)", "ASN 16550 dynamic BGP\nAdvertises multi-region subnets", "Region B", 620, 355, 290, 100, "blue"),
                    DiagramNode("vms", "Multi-Region Workloads", "Automatic failover across\nus-east4 & us-central1", "Compute", 645, 265, 240, 75, "emerald"),
                ],
                edges=[
                    DiagramEdge("dc1", "ic1", "2x Circuits"),
                    DiagramEdge("ic1", "cr1", "BGP"),
                    DiagramEdge("dc2", "ic2", "2x Circuits"),
                    DiagramEdge("ic2", "cr2", "BGP"),
                    DiagramEdge("cr1", "vms", "Global Routes"),
                    DiagramEdge("cr2", "vms", "Global Routes"),
                ],
            ),
        },
        {
            "slug": "global-load-balancing-armor",
            "section": "Load Balancing & Edge Security",
            "caption": "Global External Application Load Balancer terminating Anycast TLS at Google POPs with Cloud Armor WAF, Cloud CDN, and multi-region backends",
            "diagram": ArchitectureDiagram(
                title="Global Anycast Ingress, Cloud Armor & Multi-Region Backends",
                subtitle="Choosing L7 Application LB vs. L4 Proxy/Passthrough NLB for global latency, WAF, and hybrid targets",
                zones=[
                    DiagramZone("edge", "Google Global Edge POPs", 225, 95, 285, 410, "amber"),
                    DiagramZone("backends", "Multi-Region & Hybrid Backend Services", 540, 95, 390, 410, "blue"),
                ],
                nodes=[
                    DiagramNode("users", "Global Clients", "Anycast IPv4/IPv6 VIP\nClosest Google Edge POP", "Clients", 25, 235, 170, 95, "slate"),
                    DiagramNode("glb", "Global External App LB", "TLS termination, URL maps,\nheader/path routing, mTLS", "L7 HTTPS", 245, 235, 245, 95, "blue"),
                    DiagramNode("armor", "Google Cloud Armor", "Adaptive Protection DDoS,\nWAF OWASP rules, rate limits", "WAF/DDoS", 245, 125, 245, 85, "rose"),
                    DiagramNode("cdn", "Cloud CDN / Media CDN", "Signed URLs/cookies,\ncache keys & edge offload", "Edge Cache", 245, 365, 245, 95, "amber"),
                    DiagramNode("neg1", "Serverless NEG (us & eu)", "Cloud Run multi-region\nclosest healthy region routing", "Serverless", 570, 130, 330, 85, "teal"),
                    DiagramNode("mig", "GKE Container-Native / MIG", "Zonal NEGs (Pod IP direct)\nautoscaled on RPS/utilization", "Containers/VMs", 570, 240, 330, 85, "emerald"),
                    DiagramNode("gcs", "Cloud Storage Backend Bucket", "Static SPA assets, media\npaired with Cloud CDN", "Static", 570, 345, 330, 70, "purple"),
                    DiagramNode("hyb", "Hybrid Connectivity NEG", "IP:Port endpoints over\nInterconnect / HA VPN", "On-Premises", 570, 425, 330, 65, "slate"),
                ],
                edges=[
                    DiagramEdge("users", "glb", "Anycast 443"),
                    DiagramEdge("armor", "glb", "Pre-filter"),
                    DiagramEdge("glb", "cdn", "Cache Hit"),
                    DiagramEdge("glb", "neg1", "Dynamic"),
                    DiagramEdge("glb", "mig", "Pod IP"),
                    DiagramEdge("cdn", "gcs", "Origin Fill"),
                    DiagramEdge("glb", "hyb", "Hybrid"),
                ],
            ),
        },
        {
            "slug": "compute-selection-matrix",
            "section": "Compute & Container Decision Spectrum",
            "caption": "Architectural decision flow across Cloud Run, GKE Autopilot/Standard, Compute Engine MIGs, Batch, and Google Cloud VMware Engine",
            "diagram": ArchitectureDiagram(
                title="Google Cloud Compute & Container Selection Spectrum",
                subtitle="Match operational overhead constraints against kernel, stateful, GPU, and legacy licensing demands",
                zones=[
                    DiagramZone("serverless", "Serverless (Lowest Ops Overhead)", 30, 100, 280, 405, "teal"),
                    DiagramZone("k8s", "Kubernetes Portable Containers", 340, 100, 280, 405, "blue"),
                    DiagramZone("iaas", "VM & Bare-Metal Control", 650, 100, 280, 405, "amber"),
                ],
                nodes=[
                    DiagramNode("crun", "Cloud Run Services", "Stateless HTTP/gRPC/WebSocket\nScale-to-zero, concurrency=80+, L4 GPU", "Default App", 50, 145, 240, 105, "teal"),
                    DiagramNode("crunj", "Cloud Run Jobs & Functions", "Run-to-completion tasks (<24h)\nEventarc event triggers", "Jobs/Events", 50, 275, 240, 95, "teal"),
                    DiagramNode("gae", "App Engine (Legacy PaaS)", "Maintain existing apps; prefer\nCloud Run for greenfield services", "Legacy PaaS", 50, 395, 240, 85, "slate"),
                    DiagramNode("gkea", "GKE Autopilot", "Google manages nodes/security;\npay-per-Pod K8s APIs & multi-cloud", "Default K8s", 360, 145, 240, 110, "blue"),
                    DiagramNode("gkes", "GKE Standard", "Custom node pools, privileged\nDaemonSets, custom kernels/TPUs", "Node Control", 360, 280, 240, 100, "purple"),
                    DiagramNode("gkesbox", "GKE Sandbox (gVisor)", "Untrusted multi-tenant or\nAI-generated code isolation", "Isolation", 360, 400, 240, 80, "rose"),
                    DiagramNode("gce", "Compute Engine & MIGs", "Custom OS, non-container COTS,\nstateful MIGs, Sole-Tenant BYOL", "IaaS VMs", 670, 145, 240, 105, "amber"),
                    DiagramNode("batch", "Google Cloud Batch", "HPC / massive parallel Spot VM\ntranscoding & simulation queues", "HPC/Batch", 670, 275, 240, 95, "emerald"),
                    DiagramNode("gcve", "Google Cloud VMware Engine", "Zero-refactor vSphere/vSAN/NSX\ncolocation deadline evacuation", "Lift-Shift", 670, 395, 240, 85, "slate"),
                ],
                edges=[
                    DiagramEdge("crun", "gkea", "Need K8s Mesh"),
                    DiagramEdge("gkea", "gkes", "Privileged Node"),
                    DiagramEdge("gkes", "gce", "Raw OS/BYOL"),
                ],
            ),
        },
        {
            "slug": "database-decision-topology",
            "section": "Storage & Database Selection Matrix",
            "caption": "Workload-to-database mapping across Cloud SQL, AlloyDB, Cloud Spanner, Firestore, Bigtable, Memorystore, BigQuery, and Cloud Storage",
            "diagram": ArchitectureDiagram(
                title="Google Cloud Database & Storage Selection Topology",
                subtitle="Separate OLTP relational consistency, sub-10ms NoSQL key-value, OLAP analytics, and object tiering",
                zones=[
                    DiagramZone("oltp", "Relational OLTP (SQL / ACID)", 30, 95, 285, 410, "blue"),
                    DiagramZone("nosql", "NoSQL & In-Memory State", 340, 95, 285, 410, "purple"),
                    DiagramZone("analytics", "Analytics & Unstructured Objects", 650, 95, 280, 410, "emerald"),
                ],
                nodes=[
                    DiagramNode("csql", "Cloud SQL (PG / MySQL / SQL Server)", "Regional HA (zonal failover),\nread replicas, <64 TB lift-shift", "Regional SQL", 50, 140, 245, 100, "blue"),
                    DiagramNode("alloy", "AlloyDB for PostgreSQL", "4x faster PG OLTP + 100x HTAP\npgvector AI embeddings, regional+", "High-Perf PG", 50, 265, 245, 100, "teal"),
                    DiagramNode("spanner", "Cloud Spanner", "Multi-region horizontal scale,\n99.999% SLA, external consistency", "Global SQL", 50, 385, 245, 100, "blue"),
                    DiagramNode("fire", "Firestore", "Document DB, mobile/web offline\nsync, real-time listeners, ACID", "Doc/Mobile", 360, 140, 245, 100, "purple"),
                    DiagramNode("bt", "Cloud Bigtable", "Wide-column HBase API, >10k-1M+\nops/sec at <10ms (IoT, AdTech)", "Wide-Column", 360, 265, 245, 100, "amber"),
                    DiagramNode("mem", "Memorystore (Redis / Valkey)", "Sub-millisecond cache, session\nstore & rate-limit counters", "In-Memory", 360, 385, 245, 100, "rose"),
                    DiagramNode("bq", "BigQuery", "Serverless petabyte Enterprise DW,\nBigQuery ML, BI Engine, SQL OLAP", "OLAP / EDW", 670, 140, 240, 110, "emerald"),
                    DiagramNode("gcs", "Cloud Storage (GCS)", "Standard/Nearline/Coldline/Archive\nAutoclass, Object Versioning/Locks", "Object Store", 670, 275, 240, 105, "slate"),
                    DiagramNode("file", "Filestore / Parallelstore", "Managed NFS POSIX shared mounts\nfor GKE ReadWriteMany & EDA/HPC", "POSIX/NFS", 670, 400, 240, 85, "teal"),
                ],
                edges=[
                    DiagramEdge("csql", "alloy", "PG Scale/AI"),
                    DiagramEdge("alloy", "spanner", "Global Write"),
                    DiagramEdge("bt", "bq", "Federated OLAP", dashed=True),
                    DiagramEdge("gcs", "bq", "BigLake"),
                ],
            ),
        },
        {
            "slug": "streaming-lakehouse-genai",
            "section": "Event-Driven Data, Lakehouse & GenAI",
            "caption": "Reference event streaming, Dataplex-governed lakehouse, and Vertex AI enterprise grounding pipeline",
            "diagram": ArchitectureDiagram(
                title="Streaming Analytics, Dataplex Lakehouse & Vertex AI Pipeline",
                subtitle="Decoupled ingestion, exactly-once stream processing, dual hot/analytical sinks, and RAG grounding",
                zones=[
                    DiagramZone("ingest", "1. Ingestion", 25, 105, 195, 395, "slate"),
                    DiagramZone("proc", "2. Stream/Batch ETL", 240, 105, 215, 395, "blue"),
                    DiagramZone("lake", "3. Dataplex-Governed Storage", 475, 105, 230, 395, "emerald"),
                    DiagramZone("ai", "4. AI & BI Consumption", 725, 105, 210, 395, "purple"),
                ],
                nodes=[
                    DiagramNode("pubsub", "Pub/Sub", "Global ordering keys,\ndead-letter topics, replay", "Events", 40, 155, 165, 110, "amber"),
                    DiagramNode("cdc", "Datastream (CDC)", "Serverless Oracle/MySQL/\nPG change data capture", "CDC", 40, 325, 165, 110, "teal"),
                    DiagramNode("dflow", "Dataflow (Apache Beam)", "Unified streaming + batch,\nwindowing, watermarks, DLP", "Stream ETL", 255, 155, 185, 115, "blue"),
                    DiagramNode("dproc", "Dataproc / Serverless Spark", "Lift-and-shift Hadoop/Spark\nephemeral clusters on GCS", "Spark", 255, 325, 185, 110, "slate"),
                    DiagramNode("bt2", "Cloud Bigtable", "Low-latency operational\ntime-series feature serving", "Hot Sink", 490, 145, 200, 95, "amber"),
                    DiagramNode("bq2", "BigQuery + BigLake", "Partitioned/clustered tables,\nrow/column policy tags", "Warehouse", 490, 265, 200, 100, "emerald"),
                    DiagramNode("gcs2", "Cloud Storage Raw Zone", "Parquet / Iceberg open\ntables & multimodal files", "Data Lake", 490, 390, 200, 90, "slate"),
                    DiagramNode("vertex", "Vertex AI & Vector Search", "Gemini grounding, Model\nGarden & feature embeddings", "GenAI/ML", 740, 175, 180, 120, "purple"),
                    DiagramNode("looker", "Looker + BI Engine", "Governed semantic layer &\nsub-second executive dashboards", "BI", 740, 335, 180, 110, "blue"),
                ],
                edges=[
                    DiagramEdge("pubsub", "dflow", "Push/Pull"),
                    DiagramEdge("cdc", "bq2", "Upsert"),
                    DiagramEdge("dflow", "bt2", "<10ms"),
                    DiagramEdge("dflow", "bq2", "Storage Write"),
                    DiagramEdge("dproc", "gcs2", "gcsfs"),
                    DiagramEdge("bq2", "vertex", "Embeddings"),
                    DiagramEdge("bq2", "looker", "SQL"),
                ],
            ),
        },
        {
            "slug": "vpc-service-controls-kms",
            "section": "Zero-Trust Data Perimeter & Encryption",
            "caption": "Defense-in-depth data protection pairing VPC Service Controls perimeters, context-aware ingress/egress rules, Sensitive Data Protection, and Cloud KMS CMEK/EKM",
            "diagram": ArchitectureDiagram(
                title="VPC Service Controls Perimeter & Cloud KMS Key Hierarchy",
                subtitle="Preventing credential-based data exfiltration across multi-tenant Google APIs (independent of IAM)",
                zones=[
                    DiagramZone("outside", "Untrusted / External Context", 25, 100, 225, 405, "rose"),
                    DiagramZone("perim", "VPC Service Controls Security Perimeter (restricted.googleapis.com)", 275, 100, 655, 405, "teal"),
                ],
                nodes=[
                    DiagramNode("corp", "Authorized Corp Engineer", "Access Context Manager:\ndevice posture + corp IP", "ACM Policy", 40, 155, 195, 105, "blue"),
                    DiagramNode("stolen", "Stolen Service Account Key", "Valid IAM token replayed\nfrom attacker external VPC", "Blocked!", 40, 325, 195, 115, "rose"),
                    DiagramNode("ingress", "VPC-SC Ingress / Egress Rules", "Identity + source VPC/ACM\ncontextual API gate", "Boundary", 300, 230, 200, 115, "teal"),
                    DiagramNode("bqsec", "Protected BigQuery & GCS", "Exfiltration to external GCS\nbucket denied by perimeter", "Protected API", 535, 145, 180, 105, "emerald"),
                    DiagramNode("sdp", "Sensitive Data Protection", "De-identify, format-preserving\ncrypto & column tagging", "DLP/SDP", 535, 275, 180, 95, "purple"),
                    DiagramNode("kms", "Cloud KMS / HSM / EKM", "CMEK auto-rotation, FIPS\n140-3 L3 HSM, External Key Mgr", "Encryption", 535, 395, 180, 90, "amber"),
                    DiagramNode("scc", "Security Command Center", "Event Threat Detection,\nVPC-SC dry-run & violations", "SecOps", 740, 240, 170, 115, "rose"),
                ],
                edges=[
                    DiagramEdge("corp", "ingress", "Passes ACM"),
                    DiagramEdge("stolen", "ingress", "403 VPC-SC", dashed=True, color="#be123c"),
                    DiagramEdge("ingress", "bqsec", "Allowed"),
                    DiagramEdge("sdp", "bqsec", "Tokenize"),
                    DiagramEdge("kms", "bqsec", "CMEK Wrap"),
                    DiagramEdge("ingress", "scc", "Audit Logs"),
                ],
            ),
        },
        {
            "slug": "cicd-iac-delivery-pipeline",
            "section": "CI/CD, Infrastructure as Code & Progressive Delivery",
            "caption": "Supply-chain-hardened delivery pipeline combining Infrastructure Manager Terraform, Cloud Build, Artifact Registry, Binary Authorization, and Cloud Deploy canary gates",
            "diagram": ArchitectureDiagram(
                title="SLSA-Hardened CI/CD & Terraform Infrastructure Pipeline",
                subtitle="Declarative Infrastructure Manager + cryptographic Binary Authorization attestations + Cloud Deploy canaries",
                zones=[
                    DiagramZone("ci", "1. Source & Build Attestation", 25, 105, 425, 395, "blue"),
                    DiagramZone("cd", "2. Policy Gate & Progressive Promotion", 475, 105, 455, 395, "emerald"),
                ],
                nodes=[
                    DiagramNode("git", "Git Repository", "App code + Terraform modules\nPR policy & branch protection", "Source", 45, 155, 175, 95, "slate"),
                    DiagramNode("im", "Infrastructure Manager", "Managed Terraform execution,\nstate in GCS, drift preview", "IaC", 45, 315, 175, 105, "amber"),
                    DiagramNode("cbuild", "Cloud Build (Private Pool)", "Unit tests, container build,\nSLSA provenance generation", "CI Build", 250, 155, 180, 100, "blue"),
                    DiagramNode("ar", "Artifact Registry", "Container vulnerability scan\n& Artifact Analysis metadata", "Registry", 250, 315, 180, 105, "purple"),
                    DiagramNode("binauth", "Binary Authorization", "KMS-signed attestor required;\nblocks unsigned images", "Gate", 495, 155, 195, 100, "rose"),
                    DiagramNode("cdeploy", "Cloud Deploy", "Managed promotion: staging ->\ncanary (10% -> 50%) -> prod", "CD", 495, 315, 195, 105, "teal"),
                    DiagramNode("prod", "Prod GKE / Cloud Run", "Zero-downtime traffic split +\nautomated SLO rollback", "Production", 720, 230, 190, 115, "emerald"),
                ],
                edges=[
                    DiagramEdge("git", "cbuild", "Commit"),
                    DiagramEdge("git", "im", "TF Plan/Apply"),
                    DiagramEdge("cbuild", "ar", "Push Digest"),
                    DiagramEdge("ar", "binauth", "Attest"),
                    DiagramEdge("ar", "cdeploy", "Release"),
                    DiagramEdge("binauth", "prod", "Admit"),
                    DiagramEdge("cdeploy", "prod", "Canary"),
                ],
            ),
        },
        {
            "slug": "case-hipaa-healthcare-exit",
            "section": "Case Study Clinic: Meridian EHR Health",
            "caption": "Target architecture for HIPAA-regulated healthcare SaaS migrating off expiring colocation facilities onto Google Cloud",
            "diagram": ArchitectureDiagram(
                title="Case Study 1: Meridian EHR Health — HIPAA Colocation Exit",
                subtitle="99.99% hybrid cutover, Workforce/Customer Identity, Cloud Healthcare API, CMEK & de-identified ML",
                zones=[
                    DiagramZone("colo", "Closing Colocation DC", 25, 105, 200, 395, "slate"),
                    DiagramZone("hipaa", "GCP Assured Workloads (HIPAA BAA + VPC-SC Perimeter)", 250, 105, 680, 395, "teal"),
                ],
                nodes=[
                    DiagramNode("legacy", "Legacy EHR & HL7/FHIR", "Expiring lease; phased\nzero-downtime DB migration", "On-Prem", 40, 175, 170, 105, "slate"),
                    DiagramNode("ic", "2x2 Partner/Dedicated IC", "Dual-metro 99.99% SLA +\nHA VPN IPsec encryption", "Hybrid", 40, 330, 170, 105, "amber"),
                    DiagramNode("edge", "Global App LB + Cloud Armor", "Identity-Aware Proxy (IAP) /\nIdentity Platform MFA", "Ingress", 275, 150, 200, 100, "rose"),
                    DiagramNode("gke_ehr", "GKE Autopilot Microservices", "Containerized EHR APIs,\nBinary Auth + Workload ID", "Compute", 275, 280, 200, 100, "blue"),
                    DiagramNode("dms", "Database Migration Service", "Continuous CDC into Cloud SQL\nHA / AlloyDB (CMEK)", "OLTP DB", 505, 280, 200, 100, "blue"),
                    DiagramNode("hcapi", "Cloud Healthcare API", "Managed FHIR/HL7v2/DICOM\ningest + SDP PHI de-id", "FHIR/PHI", 505, 150, 200, 100, "emerald"),
                    DiagramNode("bq_ml", "BigQuery + Vertex AI", "De-identified clinical trends\n& predictive readmission ML", "Analytics", 730, 215, 180, 115, "purple"),
                    DiagramNode("ops", "Cloud Logging & Monitoring", "Immutable audit logs (7-yr\nlocked GCS) + SLO alerts", "Compliance", 390, 405, 315, 80, "amber"),
                ],
                edges=[
                    DiagramEdge("legacy", "ic", "Encrypted"),
                    DiagramEdge("ic", "dms", "CDC Stream"),
                    DiagramEdge("edge", "gke_ehr", "HTTPS"),
                    DiagramEdge("gke_ehr", "dms", "Private IP"),
                    DiagramEdge("gke_ehr", "hcapi", "FHIR"),
                    DiagramEdge("hcapi", "bq_ml", "De-ID Export"),
                ],
            ),
        },
        {
            "slug": "case-global-media-genai",
            "section": "Case Study Clinic: Vanguard Stream Media",
            "caption": "Target architecture for high-volume global media transcoding, Cloud HSM DRM key protection, Media CDN delivery, and Vertex AI multimodal indexing",
            "diagram": ArchitectureDiagram(
                title="Case Study 2: Vanguard Stream Media — Transcoding, DRM & GenAI",
                subtitle="Elastic Spot GPU transcoding, Cloud HSM DRM licensing, Media CDN offload, and Gemini multimodal search",
                zones=[
                    DiagramZone("ingest", "Creator Upload & Pipeline", 25, 105, 445, 395, "blue"),
                    DiagramZone("serve", "DRM Security, Global Edge & AI Discovery", 495, 105, 435, 395, "purple"),
                ],
                nodes=[
                    DiagramNode("up", "Signed URL Upload -> GCS", "Resumable multipart uploads +\nTransfer Appliance archives", "Ingest", 45, 155, 195, 100, "slate"),
                    DiagramNode("ev", "Pub/Sub + Eventarc", "Object finalize triggers\ndecoupled transcode jobs", "Events", 45, 315, 195, 100, "amber"),
                    DiagramNode("trans", "Transcoder API / Batch Spot", "4K->ABR HLS/DASH ladders on\nSpot VMs/GPUs (cost cap)", "Transcode", 265, 155, 185, 110, "blue"),
                    DiagramNode("gcs_tier", "GCS Autoclass Archive", "Hot ABR segments Standard ->\nmasters auto-tier to Archive", "Storage", 265, 315, 185, 105, "teal"),
                    DiagramNode("hsm", "Cloud HSM + Secret Manager", "FIPS 140-3 Level 3 DRM keys\n& short-lived license tokens", "DRM Keys", 515, 150, 195, 105, "rose"),
                    DiagramNode("mcdn", "Media CDN + Cloud Armor", "High-throughput video cache,\ndual-token signed URLs", "Global Edge", 730, 150, 180, 105, "amber"),
                    DiagramNode("gemini", "Vertex AI Gemini Multimodal", "Scene chaptering, transcripts,\nmultilingual dub/captions", "GenAI", 515, 315, 195, 110, "purple"),
                    DiagramNode("vsearch", "Vertex AI Search & BigQuery", "Semantic video catalog search\n& viewer QoE analytics", "Discovery", 730, 315, 180, 110, "emerald"),
                ],
                edges=[
                    DiagramEdge("up", "ev", "Finalize"),
                    DiagramEdge("ev", "trans", "Queue"),
                    DiagramEdge("trans", "gcs_tier", "ABR + Master"),
                    DiagramEdge("hsm", "trans", "Encrypt"),
                    DiagramEdge("gcs_tier", "mcdn", "Origin"),
                    DiagramEdge("gcs_tier", "gemini", "Multimodal"),
                    DiagramEdge("gemini", "vsearch", "Embeddings"),
                ],
            ),
        },
        {
            "slug": "case-omnichannel-retail-pos",
            "section": "Case Study Clinic: HarborLine Omnichannel Retail",
            "caption": "Target architecture for global omnichannel retail combining Cloud Spanner global inventory consistency, GDC/Edge store resilience, and PCI-DSS isolation",
            "diagram": ArchitectureDiagram(
                title="Case Study 3: HarborLine Retail — Global POS & Inventory Modernization",
                subtitle="Strong global inventory consistency via Cloud Spanner, surviving store WAN cuts, and isolated PCI scope",
                zones=[
                    DiagramZone("stores", "Brick-and-Mortar & E-Commerce Channels", 25, 105, 250, 395, "slate"),
                    DiagramZone("core", "GCP Core Transaction & Real-Time Merchandising", 300, 105, 630, 395, "emerald"),
                ],
                nodes=[
                    DiagramNode("edge_pos", "Store Edge / GDC Connected", "Local POS cache survives WAN\noutage; syncs via Pub/Sub", "2,000 Stores", 45, 155, 210, 110, "amber"),
                    DiagramNode("ecom", "Global Web & Mobile App", "Global App LB + Cloud CDN +\nCloud Armor bot mitigation", "Digital", 45, 320, 210, 110, "blue"),
                    DiagramNode("pci", "Isolated PCI-DSS Service Proj", "Tokenizes card data at edge;\nshrinks audit blast radius", "PCI Scope", 325, 150, 200, 105, "rose"),
                    DiagramNode("microservices", "Cloud Run / GKE Checkout", "Stateless order & cart APIs\nautoscaling 10x BFCM spikes", "Services", 325, 315, 200, 110, "teal"),
                    DiagramNode("span", "Cloud Spanner (Multi-Region)", "99.999% SLA external ACID\ninventory & order ledger", "Global Ledger", 555, 150, 195, 110, "blue"),
                    DiagramNode("df_retail", "Pub/Sub + Dataflow", "Change streams from Spanner\ninto real-time analytics", "Change Stream", 555, 315, 195, 110, "amber"),
                    DiagramNode("bq_ret", "BigQuery + Vertex AI Search", "Conversational commerce,\ndemand forecast & promos", "Retail AI", 770, 225, 145, 125, "purple"),
                ],
                edges=[
                    DiagramEdge("edge_pos", "pci", "Tokenize"),
                    DiagramEdge("ecom", "pci", "Tokenize"),
                    DiagramEdge("ecom", "microservices", "Cart/Order"),
                    DiagramEdge("edge_pos", "df_retail", "Sync Queue"),
                    DiagramEdge("microservices", "span", "ACID Write"),
                    DiagramEdge("span", "df_retail", "CDC"),
                    DiagramEdge("df_retail", "bq_ret", "Stream"),
                ],
            ),
        },
        {
            "slug": "case-connected-vehicle-iot",
            "section": "Case Study Clinic: ApexDrive Connected Mobility",
            "caption": "Target architecture for multi-million connected-vehicle telemetry ingestion, Cloud Bigtable sub-10ms digital-twin state, and Vertex AI predictive maintenance",
            "diagram": ArchitectureDiagram(
                title="Case Study 4: ApexDrive Mobility — Connected-Vehicle Telemetry & AI",
                subtitle="Ingesting 1M+ msg/sec MQTT/gRPC bursts into hot Bigtable twin state, BigQuery R&D, and signed OTA updates",
                zones=[
                    DiagramZone("fleet", "Global Vehicle Fleet", 25, 105, 200, 395, "slate"),
                    DiagramZone("platform", "Google Cloud Telemetry, Twin State & ML R&D Platform", 250, 105, 680, 395, "blue"),
                ],
                nodes=[
                    DiagramNode("cars", "5M Connected Vehicles", "mTLS per-vehicle X.509 cert\nbuffered cellular bursts", "Edge Fleet", 40, 165, 170, 105, "slate"),
                    DiagramNode("ota", "Media/Cloud CDN Signed URLs", "KMS-signed OTA firmware\nbundles offloaded at POPs", "OTA Delivery", 40, 330, 170, 105, "amber"),
                    DiagramNode("mqtt", "mTLS Gateway on GKE + CAS", "Certificate Authority Service\ndevice auth -> Pub/Sub", "Fleet Ingress", 270, 165, 200, 105, "teal"),
                    DiagramNode("ps_iot", "Pub/Sub + Dataflow", "Windowed deduplication, out-\nof-order late event handling", "Stream Bus", 270, 330, 200, 105, "blue"),
                    DiagramNode("bt_iot", "Cloud Bigtable", "Tall/narrow schema: VIN#ts\n<10ms mobile app twin lookup", "Hot Twin", 500, 150, 205, 105, "amber"),
                    DiagramNode("bq_iot", "BigQuery + GCS Cold Archive", "Partitioned sensor analytics\n+ 10-yr regulatory retention", "Cold/OLAP", 500, 285, 205, 105, "emerald"),
                    DiagramNode("v_iot", "Vertex AI Pipelines", "Battery anomaly detection &\nautomated model retraining", "MLOps", 730, 215, 180, 120, "purple"),
                ],
                edges=[
                    DiagramEdge("cars", "mqtt", "mTLS"),
                    DiagramEdge("ota", "cars", "Signed OTA"),
                    DiagramEdge("mqtt", "ps_iot", "Publish"),
                    DiagramEdge("ps_iot", "bt_iot", "Hot State"),
                    DiagramEdge("ps_iot", "bq_iot", "Analytics"),
                    DiagramEdge("bq_iot", "v_iot", "Train"),
                ],
            ),
        },
    ]


def main() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, Any] = {}
    for entry in pca_diagram_specs():
        slug = entry["slug"]
        diagram: ArchitectureDiagram = entry["diagram"]
        svg = render_architecture_svg(diagram)
        labels = diagram.collect_labels()
        out_path = IMAGES_DIR / f"{slug}.webp"

        meta_depth2, md_depth2 = render_svg_to_exif_webp(
            svg_source=svg,
            out_path=out_path,
            skill=SKILL_NAME,
            rel_href=f"../../images/{slug}.webp",
            section=entry["section"],
            caption=entry["caption"],
            labels=labels,
        )
        meta_depth1 = {**meta_depth2, "file": f"images/{slug}.webp"}
        alt_part = md_depth2.split("\n", 1)[0].replace(f"../../images/{slug}.webp", f"images/{slug}.webp")
        md_depth1 = f"{alt_part}\n<!-- image-meta: {json.dumps(meta_depth1, separators=(',', ':'), ensure_ascii=False)} -->"

        manifest[slug] = {
            "slug": slug,
            "path": f"images/{slug}.webp",
            "section": entry["section"],
            "caption": entry["caption"],
            "labels": labels,
            "width": meta_depth2["width"],
            "height": meta_depth2["height"],
            "mdDepth2": md_depth2,
            "mdDepth1": md_depth1,
            "deckUri": f"skill://{SKILL_NAME}/images/{slug}.webp",
        }

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(manifest)} EXIF-tagged WebP figures in {IMAGES_DIR}")


if __name__ == "__main__":
    main()
