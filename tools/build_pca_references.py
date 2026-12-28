#!/usr/bin/env python3
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""
Fail-closed CC-BY-4.0 reference corpus ingester for `skills/gcert-pca/reference/`.

Fetches verified `docs.cloud.google.com` documentation pages, caches raw HTML under
`cache/html/gcert-pca/` (gitignored), converts to normalized GFM with mandatory
CC-BY-4.0 / Apache-2.0 attribution footers, embeds paired EXIF-WebP architecture
diagrams, and updates `sources.lock.json` (`docSources`) + `THIRD_PARTY_NOTICES.md`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tools.html_to_gfm import convert_cc_by_4_html_to_gfm, normalize_gfm_whitespace
from tools.license_gate import (
    DEFAULT_LOCK_PATH,
    DEFAULT_NOTICES_PATH,
    LicenseGateError,
    fetch_verified_cc_by_4_html,
    render_third_party_notices,
    verify_cc_by_4_html,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "gcert-pca"
REF_ROOT = REPO_ROOT / "skills" / SKILL_NAME / "reference"
HTML_CACHE_DIR = REPO_ROOT / "cache" / "html" / SKILL_NAME
FIGURES_MANIFEST_PATH = REPO_ROOT / "cache" / "pca-figures-manifest.json"

PCA_REFERENCE_SPECS: tuple[dict[str, Any], ...] = (
    # Domain 1: Architecture, Migration & DR
    {
        "id": "pca-well-architected-framework",
        "domain": "architecture",
        "slug": "well-architected-framework",
        "section": "01-designing-and-planning",
        "title": "Google Cloud Well-Architected Framework",
        "urls": ["https://docs.cloud.google.com/architecture/framework"],
        "figure": "well-architected-pillars",
    },
    {
        "id": "pca-disaster-recovery-planning",
        "domain": "architecture",
        "slug": "disaster-recovery-planning",
        "section": "04-analyzing-and-optimizing-processes",
        "title": "Disaster Recovery Scenarios and Planning Guide",
        "urls": ["https://docs.cloud.google.com/architecture/dr-scenarios-planning-guide"],
        "figure": None,
    },
    {
        "id": "pca-migration-foundation",
        "domain": "architecture",
        "slug": "migration-to-google-cloud",
        "section": "01-designing-and-planning",
        "title": "Migrate to Google Cloud: Getting Started & Foundations",
        "urls": ["https://docs.cloud.google.com/architecture/migration-to-gcp-getting-started"],
        "figure": None,
    },
    # Domain 2: Compute & Containers
    {
        "id": "pca-compute-engine-instances",
        "domain": "compute",
        "slug": "compute-engine-and-migs",
        "section": "02-managing-and-provisioning",
        "title": "Compute Engine Virtual Machines and Instance Groups",
        "urls": [
            "https://docs.cloud.google.com/compute/docs/instances",
            "https://docs.cloud.google.com/compute/docs/instance-groups",
        ],
        "figure": "compute-selection-matrix",
    },
    {
        "id": "pca-gke-cluster-architecture",
        "domain": "compute",
        "slug": "gke-cluster-architecture",
        "section": "02-managing-and-provisioning",
        "title": "Google Kubernetes Engine (GKE) Cluster Architecture & Autopilot",
        "urls": ["https://docs.cloud.google.com/kubernetes-engine/docs/concepts/cluster-architecture"],
        "figure": None,
    },
    {
        "id": "pca-cloud-run-architecture",
        "domain": "compute",
        "slug": "cloud-run-serverless",
        "section": "01-designing-and-planning",
        "title": "Cloud Run Serverless Containers & Jobs Overview",
        "urls": ["https://docs.cloud.google.com/run/docs/overview/what-is-cloud-run"],
        "figure": None,
    },
    # Domain 3: Networking, Hybrid & Load Balancing
    {
        "id": "pca-shared-vpc",
        "domain": "networking",
        "slug": "shared-vpc-topology",
        "section": "02-managing-and-provisioning",
        "title": "Shared VPC Host and Service Project Architecture",
        "urls": ["https://docs.cloud.google.com/vpc/docs/shared-vpc"],
        "figure": None,
    },
    {
        "id": "pca-private-service-connect",
        "domain": "networking",
        "slug": "private-service-connect",
        "section": "02-managing-and-provisioning",
        "title": "Private Service Connect (PSC) Endpoints, Backends & Service Attachments",
        "urls": ["https://docs.cloud.google.com/vpc/docs/private-service-connect"],
        "figure": "shared-vpc-psc-hub-spoke",
    },
    {
        "id": "pca-cloud-interconnect-hybrid",
        "domain": "networking",
        "slug": "hybrid-cloud-interconnect",
        "section": "02-managing-and-provisioning",
        "title": "Cloud Interconnect & Hybrid Network Connectivity",
        "urls": ["https://docs.cloud.google.com/network-connectivity/docs/interconnect/concepts/overview"],
        "figure": "hybrid-connectivity-ha",
    },
    {
        "id": "pca-choosing-load-balancer",
        "domain": "networking",
        "slug": "cloud-load-balancing-selection",
        "section": "02-managing-and-provisioning",
        "title": "Choosing a Cloud Load Balancer (Global vs. Regional, L7 vs. L4)",
        "urls": ["https://docs.cloud.google.com/load-balancing/docs/choosing-load-balancer"],
        "figure": "global-load-balancing-armor",
    },
    # Domain 4: Storage, Databases & Analytics
    {
        "id": "pca-cloud-storage-classes",
        "domain": "data-and-storage",
        "slug": "cloud-storage-classes-and-lifecycle",
        "section": "02-managing-and-provisioning",
        "title": "Cloud Storage Classes, Autoclass & Object Lifecycle Management",
        "urls": ["https://docs.cloud.google.com/storage/docs/storage-classes"],
        "figure": "database-decision-topology",
    },
    {
        "id": "pca-cloud-spanner-architecture",
        "domain": "data-and-storage",
        "slug": "cloud-spanner-global-relational",
        "section": "01-designing-and-planning",
        "title": "Cloud Spanner Instances, Replication & External Consistency",
        "urls": [
            "https://docs.cloud.google.com/spanner/docs/instances",
            "https://docs.cloud.google.com/spanner/docs/true-time-external-consistency",
        ],
        "figure": None,
    },
    {
        "id": "pca-alloydb-overview",
        "domain": "data-and-storage",
        "slug": "alloydb-for-postgresql",
        "section": "01-designing-and-planning",
        "title": "AlloyDB for PostgreSQL Architecture & HTAP Performance",
        "urls": ["https://docs.cloud.google.com/alloydb/docs/overview"],
        "figure": None,
    },
    {
        "id": "pca-bigtable-overview",
        "domain": "data-and-storage",
        "slug": "cloud-bigtable-wide-column",
        "section": "01-designing-and-planning",
        "title": "Cloud Bigtable Wide-Column Architecture & Schema Design",
        "urls": ["https://docs.cloud.google.com/bigtable/docs/overview"],
        "figure": None,
    },
    {
        "id": "pca-bigquery-architecture",
        "domain": "data-and-storage",
        "slug": "bigquery-analytics-lakehouse",
        "section": "01-designing-and-planning",
        "title": "BigQuery Enterprise Data Warehouse & Lakehouse Introduction",
        "urls": ["https://docs.cloud.google.com/bigquery/docs/introduction"],
        "figure": "streaming-lakehouse-genai",
    },
    {
        "id": "pca-pubsub-event-ingestion",
        "domain": "data-and-storage",
        "slug": "pubsub-event-streaming",
        "section": "01-designing-and-planning",
        "title": "Pub/Sub Global Messaging & Event-Driven Ingestion",
        "urls": [
            "https://docs.cloud.google.com/pubsub/docs/overview",
            "https://docs.cloud.google.com/pubsub/docs/ subscriber",
        ],
        "figure": None,
    },
    # Domain 5: Security, Identity & Compliance
    {
        "id": "pca-resource-hierarchy",
        "domain": "security",
        "slug": "resource-hierarchy-and-org-policy",
        "section": "03-security-and-compliance",
        "title": "Google Cloud Resource Hierarchy (Organizations, Folders & Projects)",
        "urls": ["https://docs.cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy"],
        "figure": "resource-hierarchy-iam",
    },
    {
        "id": "pca-iam-overview",
        "domain": "security",
        "slug": "iam-access-control",
        "section": "03-security-and-compliance",
        "title": "IAM Allow, Deny Policies & Principal Access Control",
        "urls": [
            "https://docs.cloud.google.com/iam/docs/overview",
            "https://docs.cloud.google.com/iam/docs/deny-overview",
        ],
        "figure": None,
    },
    {
        "id": "pca-vpc-service-controls",
        "domain": "security",
        "slug": "vpc-service-controls-perimeters",
        "section": "03-security-and-compliance",
        "title": "VPC Service Controls Perimeters, Bridges & Ingress/Egress Rules",
        "urls": ["https://docs.cloud.google.com/vpc-service-controls/docs/overview"],
        "figure": "vpc-service-controls-kms",
    },
    {
        "id": "pca-cloud-kms-encryption",
        "domain": "security",
        "slug": "cloud-kms-and-cmek",
        "section": "03-security-and-compliance",
        "title": "Cloud Key Management Service (CMEK, Cloud HSM & Cloud EKM)",
        "urls": [
            "https://docs.cloud.google.com/kms/docs/resource-hierarchy",
            "https://docs.cloud.google.com/kms/docs/symmetric-keys",
            "https://docs.cloud.google.com/storage/docs/encryption/customer-managed-keys",
        ],
        "figure": None,
    },
    # Domain 6: Operations, CI/CD & IaC
    {
        "id": "pca-slo-monitoring",
        "domain": "operations",
        "slug": "slo-monitoring-and-error-budgets",
        "section": "06-operations-excellence",
        "title": "Service Monitoring, SLIs, SLOs & Error Budget Alerting",
        "urls": ["https://docs.cloud.google.com/stackdriver/docs/solutions/slo-monitoring"],
        "figure": None,
    },
    {
        "id": "pca-cloud-deploy-progressive",
        "domain": "operations",
        "slug": "cloud-deploy-progressive-delivery",
        "section": "05-managing-implementation",
        "title": "Cloud Deploy Managed Continuous Delivery Pipelines",
        "urls": ["https://docs.cloud.google.com/deploy/docs/overview"],
        "figure": "cicd-iac-delivery-pipeline",
    },
    {
        "id": "pca-infrastructure-manager-iac",
        "domain": "operations",
        "slug": "infrastructure-manager-terraform",
        "section": "05-managing-implementation",
        "title": "Infrastructure Manager Managed Terraform Provisioning",
        "urls": ["https://docs.cloud.google.com/infrastructure-manager/docs/overview"],
        "figure": None,
    },
)


def fetch_or_load_cached(source_id: str, candidate_urls: list[str]) -> tuple[str, dict[str, str]]:
    HTML_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = HTML_CACHE_DIR / f"{source_id}.json"
    if cache_file.exists():
        cached = json.loads(cache_file.read_text(encoding="utf-8"))
        prov = verify_cc_by_4_html(cached["finalUrl"], cached["html"])
        return cached["html"], prov

    errors: list[str] = []
    for url in candidate_urls:
        try:
            html, prov = fetch_verified_cc_by_4_html(url.strip(), timeout=20.0)
            cache_file.write_text(
                json.dumps({"finalUrl": prov["canonicalUrl"], "html": html}),
                encoding="utf-8",
            )
            return html, prov
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{url} -> {exc}")
    raise LicenseGateError(
        f"All candidate URLs failed fail-closed CC-BY-4.0 verification for '{source_id}': {'; '.join(errors)}"
    )


def inject_figure_after_h1(markdown: str, figure_block: str) -> str:
    lines = markdown.split("\n")
    if lines and lines[0].startswith("# "):
        rebuilt = "\n".join([lines[0], "", figure_block, *lines[1:]])
        return normalize_gfm_whitespace(rebuilt)
    return normalize_gfm_whitespace(f"{figure_block}\n\n{markdown}")


def main() -> None:
    figures = json.loads(FIGURES_MANIFEST_PATH.read_text(encoding="utf-8"))
    lock_data = json.loads(DEFAULT_LOCK_PATH.read_text(encoding="utf-8"))

    other_docs = [
        d for d in lock_data.get("docSources", []) if d.get("skill") != SKILL_NAME
    ]
    pca_doc_entries: list[dict[str, Any]] = []
    chapter_manifest: list[dict[str, Any]] = []

    for spec in PCA_REFERENCE_SPECS:
        html, prov = fetch_or_load_cached(spec["id"], spec["urls"])
        md = convert_cc_by_4_html_to_gfm(
            final_url=prov["canonicalUrl"],
            html=html,
            title_override=spec["title"],
        )
        fig_slug = spec.get("figure")
        if fig_slug:
            fig_info = figures[fig_slug]
            md = inject_figure_after_h1(md, fig_info["mdDepth2"])

        out_file = REF_ROOT / spec["domain"] / f"{spec['slug']}.md"
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(md, encoding="utf-8")

        pca_doc_entries.append(
            {
                "id": spec["id"],
                "skill": SKILL_NAME,
                "title": spec["title"],
                "url": prov["canonicalUrl"],
                "proseLicense": prov["proseLicense"],
                "codeLicense": prov["codeLicense"],
                "copyrightHolder": prov["copyrightHolder"],
            }
        )
        chapter_manifest.append(
            {
                "slug": spec["slug"],
                "title": spec["title"],
                "domain": spec["domain"],
                "section": spec["section"],
                "path": f"reference/{spec['domain']}/{spec['slug']}.md",
                "sourceUrl": prov["canonicalUrl"],
                "license": prov["proseLicense"],
                "figure": fig_slug,
            }
        )
        print(f"Converted {spec['id']} -> {out_file.relative_to(REPO_ROOT)} ({len(md)} chars)")

    lock_data["docSources"] = other_docs + pca_doc_entries
    DEFAULT_LOCK_PATH.write_text(json.dumps(lock_data, indent=2) + "\n", encoding="utf-8")
    DEFAULT_NOTICES_PATH.write_text(render_third_party_notices(lock_data), encoding="utf-8")

    ref_manifest_path = REPO_ROOT / "cache" / "pca-references-manifest.json"
    ref_manifest_path.write_text(json.dumps(chapter_manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Ingested {len(chapter_manifest)} verified CC-BY-4.0 PCA reference chapters.")


if __name__ == "__main__":
    main()
