#!/usr/bin/env python3
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""
Deterministic HTML-to-GFM converter for verified `docs.cloud.google.com` CC-BY-4.0
documentation pages and upstream Apache-2.0 Markdown normalization.
"""

from __future__ import annotations

import re
import urllib.parse
from bs4 import BeautifulSoup, Tag
from markdownify import MarkdownConverter

from tools.license_gate import build_cc_by_attribution_footer, verify_cc_by_4_html

DEVSITE_CHROME_SELECTORS: tuple[str, ...] = (
    "script",
    "style",
    "noscript",
    "nav",
    "header",
    "footer",
    "devsite-toc",
    "devsite-page-rating",
    "devsite-feedback",
    "devsite-thumb-rating",
    "devsite-bookmark",
    "devsite-content-footer",
    "devsite-hats-survey",
    "devsite-Banner",
    ".devsite-article-meta",
    ".devsite-banner",
    ".devsite-breadcrumb-list",
    ".devsite-collections-banner",
    ".nocontent",
)

ALERT_CLASS_MAP: tuple[tuple[tuple[str, ...], str], ...] = (
    (("caution", "danger"), "CAUTION"),
    (("warning",), "WARNING"),
    (("important", "key-point", "dogfood"), "IMPORTANT"),
    (("success", "tip", "best-practice"), "TIP"),
    (("note", "special", "aside"), "NOTE"),
)


def _classify_aside_alert(tag: Tag) -> str:
    classes = {c.lower() for c in (tag.get("class") or [])}
    for keys, alert in ALERT_CLASS_MAP:
        if any(k in classes for k in keys):
            return alert
    lead = tag.get_text(" ", strip=True)[:40].lower()
    if lead.startswith(("caution:", "danger:")):
        return "CAUTION"
    if lead.startswith("warning:"):
        return "WARNING"
    if lead.startswith(("important:", "key point:")):
        return "IMPORTANT"
    if lead.startswith(("tip:", "best practice:")):
        return "TIP"
    return "NOTE"


def _detect_code_lang(pre: Tag) -> str:
    candidates: list[str] = []
    for attr in ("data-lang", "lang"):
        v = pre.get(attr)
        if isinstance(v, str) and v.strip():
            candidates.append(v.strip().lower())
    for cls in pre.get("class") or []:
        candidates.append(cls.lower())
    code = pre.find("code")
    if isinstance(code, Tag):
        for cls in code.get("class") or []:
            candidates.append(cls.lower())
    joined = " ".join(candidates)
    for token, normalized in (
        ("language-python", "python"),
        ("lang-py", "python"),
        ("python", "python"),
        ("language-typescript", "ts"),
        ("typescript", "ts"),
        ("language-javascript", "js"),
        ("javascript", "js"),
        ("language-bash", "bash"),
        ("language-sh", "bash"),
        ("shell", "bash"),
        ("bash", "bash"),
        ("hcl", "hcl"),
        ("terraform", "hcl"),
        ("yaml", "yaml"),
        ("json", "json"),
        ("sql", "sql"),
        ("go", "go"),
    ):
        if token in joined:
            return normalized
    return ""


class _GfmConverter(MarkdownConverter):
    """Custom MarkdownConverter emitting GFM alerts, fenced code blocks, and clean pipe tables."""

    def convert_pre(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        lang = _detect_code_lang(el)
        raw = el.get_text("", strip=False).strip("\r\n")
        fence = "````" if "```" in raw else "```"
        return f"\n\n{fence}{lang}\n{raw}\n{fence}\n\n"

    def convert_aside(self, el: Tag, text: str, parent_tags: set[str]) -> str:
        kind = _classify_aside_alert(el)
        cleaned = re.sub(
            r"^(?:\*\*\s*)?(?:Note|Warning|Caution|Important|Tip|Key Point)\s*:?\s*(?:\*\*)?\s*:?\s*",
            "",
            text.strip(),
            flags=re.IGNORECASE,
        )
        if not cleaned:
            return ""
        quoted = "\n".join(f"> {line}" if line.strip() else ">" for line in cleaned.splitlines())
        return f"\n\n> [!{kind}]\n{quoted}\n\n"


def normalize_gfm_whitespace(markdown: str) -> str:
    """Collapse excess blank lines, strip trailing spaces, and ensure trailing newline."""
    lines = [line.rstrip() for line in markdown.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    out: list[str] = []
    blank_run = 0
    in_fence = False
    fence_marker = ""

    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif stripped.startswith(fence_marker):
                in_fence = False
                fence_marker = ""
            blank_run = 0
            out.append(line)
            continue

        if not in_fence and line == "":
            blank_run += 1
            if blank_run <= 1:
                out.append("")
            continue

        blank_run = 0
        out.append(line)

    while out and out[0] == "":
        out.pop(0)
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


def convert_cc_by_4_html_to_gfm(
    *,
    final_url: str,
    html: str,
    title_override: str | None = None,
    modifications: str = "Converted from Google Cloud documentation HTML to normalized GitHub-Flavored Markdown for offline Deep Skill progressive disclosure.",
) -> str:
    """
    Verify that `html` at `final_url` passes the fail-closed CC-BY-4.0 license gate,
    extract the article body, convert to normalized GFM, absolutize relative doc links,
    strip external hotlinked `<img>` tags (figures must be local EXIF `.webp` files),
    and append the mandatory CC-BY-4.0 / Apache-2.0 provenance footer.
    """
    provenance = verify_cc_by_4_html(final_url, html)
    canonical_url = provenance["canonicalUrl"]

    soup = BeautifulSoup(html, "html.parser")
    h1_tag = soup.find("h1")
    detected_title = (
        title_override
        or (h1_tag.get_text(" ", strip=True) if isinstance(h1_tag, Tag) else "")
        or (soup.title.get_text(" ", strip=True) if soup.title else "")
        or canonical_url
    )

    root = (
        soup.select_one(".devsite-article-body")
        or soup.find("article")
        or soup.find("main")
        or soup.body
        or soup
    )

    for selector in DEVSITE_CHROME_SELECTORS:
        for node in root.select(selector):
            node.decompose()

    # Strip remote `<img>` tags so skills never hotlink external web images; diagrams
    # are authored/bundled locally as EXIF-tagged WebP assets per SPEC.md §4.
    for img in list(root.find_all("img")):
        alt = (img.get("alt") or "").strip()
        if alt:
            placeholder = soup.new_tag("p")
            em = soup.new_tag("em")
            em.string = f"[Upstream diagram reference: {alt}]"
            placeholder.append(em)
            img.replace_with(placeholder)
        else:
            img.decompose()

    # Absolutize relative links against `canonical_url` so zero broken relative links enter the skill.
    for anchor in list(root.find_all("a", href=True)):
        href = str(anchor["href"]).strip()
        if not href or href.startswith("#") or href.startswith("mailto:"):
            continue
        if href.lower().startswith(("javascript:", "data:", "vbscript:", "tel:")):
            anchor.unwrap()
            continue
        anchor["href"] = urllib.parse.urljoin(canonical_url, href)

    body_md = _GfmConverter(heading_style="ATX", bullets="-").convert_soup(root)
    # Catch unrendered raw root-relative Markdown links `[label](/path)` left in upstream devsite prose.
    origin_base = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(canonical_url))
    body_md = re.sub(
        r"(\[[^\]]+\]\()(/[A-Za-z0-9._~:/?#\[\]@!$&'*+,;=%-]+)(\))",
        lambda m: f"{m.group(1)}{origin_base}{m.group(2)}{m.group(3)}",
        body_md,
    )
    body_md = normalize_gfm_whitespace(body_md)

    if not body_md.startswith("# "):
        body_md = f"# {detected_title}\n\n{body_md}"

    footer = build_cc_by_attribution_footer(
        canonical_url=canonical_url,
        title=detected_title,
        modifications=modifications,
        has_code_samples=(provenance["codeLicense"] == "Apache-2.0"),
    )
    return normalize_gfm_whitespace(f"{body_md}\n\n{footer}")
