# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for fail-closed license_gate, html_to_gfm, diagram_svg, and exif_webp."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools.diagram_svg import ArchitectureDiagram, DiagramEdge, DiagramNode, DiagramZone, render_architecture_svg
from tools.exif_webp import render_svg_to_exif_webp
from tools.html_to_gfm import convert_cc_by_4_html_to_gfm
from tools.license_gate import (
    LicenseGateError,
    assert_url_permitted,
    render_third_party_notices,
    validate_sources_lock,
    verify_cc_by_4_html,
)

VALID_CC_HTML = """<!DOCTYPE html>
<html>
<head><title>Google Cloud Well-Architected Framework</title></head>
<body>
  <nav>Sidebar noise</nav>
  <article class="devsite-article-body">
    <h1>Google Cloud Well-Architected Framework</h1>
    <p>Design secure, reliable systems with <a href="/iam/docs/overview">Cloud IAM</a>.</p>
    <aside class="important"><strong>Important:</strong> Enforce least privilege across service accounts.</aside>
    <pre class="lang-py"><code>from google.adk.agents import LlmAgent
agent = LlmAgent(name="architect")</code></pre>
    <table>
      <thead><tr><th>Workload</th><th>Database</th></tr></thead>
      <tbody><tr><td>Global ACID relational</td><td>Cloud Spanner</td></tr></tbody>
    </table>
    <img src="https://docs.cloud.google.com/static/diagram.png" alt="Multi-region Spanner topology">
    <devsite-feedback>Was this helpful?</devsite-feedback>
  </article>
  <footer>
    Except as otherwise noted, the content of this page is licensed under the
    <a href="https://creativecommons.org/licenses/by/4.0/">Creative Commons Attribution 4.0 License</a>,
    and code samples are licensed under the
    <a href="https://www.apache.org/licenses/LICENSE-2.0">Apache 2.0 License</a>.
  </footer>
</body>
</html>
"""


class LicenseGateTests(unittest.TestCase):
    def test_accepts_verified_docs_cloud_cc_by_4_html(self) -> None:
        prov = verify_cc_by_4_html(
            "https://docs.cloud.google.com/architecture/framework?hl=en#pillars",
            VALID_CC_HTML,
        )
        self.assertEqual(prov["provenanceClass"], "cc-by-4.0-docs")
        self.assertEqual(prov["canonicalUrl"], "https://docs.cloud.google.com/architecture/framework")
        self.assertEqual(prov["proseLicense"], "CC-BY-4.0")
        self.assertEqual(prov["codeLicense"], "Apache-2.0")

    def test_rejects_blocked_and_non_cc_urls(self) -> None:
        blocked = [
            "https://cloud.google.com/learn/certification/guides/professional-cloud-architect",
            "https://services.google.com/fh/files/blogs/master_case_study_ehr_healthcare.pdf",
            "https://antigravity.google/docs/models.md",
            "https://www.skills.google/paths/123",
            "https://www.cloudskillsboost.google/course_templates/1",
            "https://www.examtopics.com/exams/google/professional-cloud-architect/",
            "http://docs.cloud.google.com/architecture/framework",
        ]
        for url in blocked:
            with self.subTest(url=url):
                with self.assertRaises(LicenseGateError):
                    assert_url_permitted(url)

    def test_rejects_html_missing_cc_by_4_notice(self) -> None:
        no_cc_html = "<html><body><h1>Marketing Page</h1><footer>© Google LLC. All rights reserved.</footer></body></html>"
        with self.assertRaises(LicenseGateError):
            verify_cc_by_4_html("https://docs.cloud.google.com/some-page", no_cc_html)

        with self.assertRaises(LicenseGateError):
            verify_cc_by_4_html("https://cloud.google.com/model-armor/overview", VALID_CC_HTML)

    def test_validates_sources_lock_and_rejects_unpinned_commits(self) -> None:
        valid_lock = {
            "schemaVersion": 1,
            "publishedSkills": [],
            "gitSources": [
                {
                    "id": "google-adk-docs",
                    "repository": "https://github.com/google/adk-docs",
                    "commit": "3687c0400d06bf4d4b1ad8bf36cb6258ed27154a",
                    "license": "Apache-2.0",
                    "licenseUrl": "https://github.com/google/adk-docs/blob/3687c0400d06bf4d4b1ad8bf36cb6258ed27154a/LICENSE",
                    "copyrightHolder": "Google LLC",
                    "purpose": "Agent Development Kit (ADK) architecture and API reference",
                }
            ],
            "docSources": [],
        }
        validate_sources_lock(valid_lock)
        notices = render_third_party_notices(valid_lock)
        self.assertIn("`3687c0400d06`", notices)
        self.assertIn("Apache-2.0", notices)

        bad_lock = json.loads(json.dumps(valid_lock))
        bad_lock["gitSources"][0]["commit"] = "main"
        with self.assertRaises(LicenseGateError):
            validate_sources_lock(bad_lock)


class HtmlToGfmAndExifWebpTests(unittest.TestCase):
    def test_converts_cc_html_to_clean_gfm_with_alerts_and_provenance(self) -> None:
        md = convert_cc_by_4_html_to_gfm(
            final_url="https://docs.cloud.google.com/architecture/framework",
            html=VALID_CC_HTML,
        )
        self.assertIn("# Google Cloud Well-Architected Framework", md)
        self.assertIn("[Cloud IAM](https://docs.cloud.google.com/iam/docs/overview)", md)
        self.assertIn("> [!IMPORTANT]\n> Enforce least privilege across service accounts.", md)
        self.assertIn("```python\nfrom google.adk.agents import LlmAgent", md)
        self.assertIn("Cloud Spanner", md)
        self.assertNotIn("Was this helpful?", md)
        self.assertNotIn("<img", md)
        self.assertIn("## Attribution & Provenance", md)
        self.assertIn("CC-BY-4.0", md)

    def test_renders_declarative_svg_to_exif_webp_and_markdown_pair(self) -> None:
        spec = ArchitectureDiagram(
            title="Agent Gateway & Model Armor Security Perimeter",
            subtitle="Inbound prompt-injection defense and least-privilege MCP tool routing",
            zones=[
                DiagramZone(
                    id="vpc-sc",
                    label="VPC Service Controls Perimeter",
                    x=240,
                    y=90,
                    width=690,
                    height=420,
                    palette="teal",
                )
            ],
            nodes=[
                DiagramNode(id="client", title="Enterprise Client", subtitle="HTTPS / OAuth 2.0", x=30, y=240, width=170, palette="slate"),
                DiagramNode(id="gateway", title="Agent Gateway", subtitle="Inline Model Armor", badge="L7 MCP", x=275, y=240, width=195, palette="amber"),
                DiagramNode(id="adk", title="ADK Orchestrator", subtitle="Agent Identity + PAB", badge="Runtime", x=515, y=240, width=195, palette="blue"),
                DiagramNode(id="mcp", title="Vetted MCP Server", subtitle="Agent Registry bound", x=740, y=240, width=165, palette="emerald"),
            ],
            edges=[
                DiagramEdge(source="client", target="gateway", label="Prompt"),
                DiagramEdge(source="gateway", target="adk", label="Sanitized"),
                DiagramEdge(source="adk", target="mcp", label="JSON-RPC"),
            ],
        )
        svg = render_architecture_svg(spec)
        self.assertIn("<svg", svg)
        labels = spec.collect_labels()
        self.assertIn("Agent Gateway", labels)
        self.assertIn("VPC Service Controls Perimeter", labels)

        with tempfile.TemporaryDirectory() as tmp:
            out_webp = Path(tmp) / "agent-gateway.webp"
            meta, md_block = render_svg_to_exif_webp(
                svg_source=svg,
                out_path=out_webp,
                skill="gcert-agentic",
                rel_href="../../images/agent-gateway.webp",
                section="Securing and Governing Agentic Workflows",
                caption="Inline Model Armor screening and Agent Identity boundary across MCP traffic",
                labels=labels,
            )
            self.assertTrue(out_webp.is_file())
            raw = out_webp.read_bytes()
            self.assertEqual(raw[:4], b"RIFF")
            self.assertEqual(raw[8:12], b"WEBP")
            self.assertIn(b"EXIF", raw)
            self.assertIn(b"ASCII\x00\x00\x00{", raw)
            self.assertEqual(meta["width"], 1920)
            self.assertEqual(meta["height"], 1120)
            self.assertIn("<!-- image-meta:", md_block)


if __name__ == "__main__":
    unittest.main()
