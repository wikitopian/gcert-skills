#!/usr/bin/env python3
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""
Fail-closed license and provenance gate for gcert-skills.

Enforces SPEC.md §3:
- Web documentation ingestion admits ONLY verified `docs.cloud.google.com` pages
  explicitly carrying the Creative Commons Attribution 4.0 (`CC-BY-4.0`) grant.
- Non-CC marketing/certification landing pages (`cloud.google.com/learn/**`),
  standalone PDFs on `services.google.com/**`, `antigravity.google/**`,
  gated lab platforms (`skills.google`, `cloudskillsboost.google`, `qwiklabs`),
  and exam-dump domains are mechanically rejected.
- Open-source Git repositories in `sources.lock.json` must be pinned to full
  40-character hexadecimal commit SHAs under approved permissive SPDX licenses.
- Deterministically generates and verifies `THIRD_PARTY_NOTICES.md`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOCK_PATH = REPO_ROOT / "sources.lock.json"
DEFAULT_NOTICES_PATH = REPO_ROOT / "THIRD_PARTY_NOTICES.md"

SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
SKILL_SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")

APPROVED_GIT_LICENSES = frozenset(
    {
        "Apache-2.0",
        "MIT",
        "CC-BY-4.0",
        "Apache-2.0 AND CC-BY-4.0",
        "Apache-2.0 AND MIT AND CC-BY-4.0",
        "MIT OR Apache-2.0",
    }
)

APPROVED_CC_DOC_HOSTS = frozenset(
    {
        "docs.cloud.google.com",
    }
)

REDIRECT_ALLOWED_DOC_HOSTS = frozenset(
    {
        "docs.cloud.google.com",
        "cloud.google.com",
    }
)

BLOCKED_URL_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "Google Cloud certification portal / non-CC marketing pages",
        re.compile(r"^https?://(?:www\.)?cloud\.google\.com/learn(?:/|$)", re.IGNORECASE),
    ),
    (
        "Standalone Google services.google.com files lacking CC-BY-4.0 grants",
        re.compile(r"^https?://services\.google\.com/", re.IGNORECASE),
    ),
    (
        "Antigravity documentation lacking CC-BY-4.0 license grants",
        re.compile(r"^https?://(?:[a-z0-9-]+\.)?antigravity\.google/", re.IGNORECASE),
    ),
    (
        "Gated Google Skills / Qwiklabs lab platforms",
        re.compile(
            r"^https?://(?:[a-z0-9-]+\.)?(?:skills\.google|cloudskillsboost\.google|qwiklabs\.com)(?:/|$)",
            re.IGNORECASE,
        ),
    ),
    (
        "Prohibited exam-dump or braindump domains",
        re.compile(
            r"(?:examtopics|spoto|pass4sure|certlibrary|braindump|examcollection|actualtests|itexams|dumps)",
            re.IGNORECASE,
        ),
    ),
)

CC_BY_4_PHRASE_RE = re.compile(
    r"Except as otherwise noted,\s*the content of this page is licensed under the\s*"
    r"(?:<[^>]+>\s*)*Creative Commons Attribution 4\.0 License",
    re.IGNORECASE | re.DOTALL,
)

CC_BY_4_URL_RE = re.compile(
    r"creativecommons\.org/licenses/by/4\.0",
    re.IGNORECASE,
)


class LicenseGateError(ValueError):
    """Raised when an upstream URL, HTML document, or lock entry fails provenance validation."""


def assert_url_permitted(url: str) -> urllib.parse.SplitResult:
    """Reject blocked domains, non-HTTPS schemes, and unapproved documentation hosts."""
    if not isinstance(url, str) or not url.strip():
        raise LicenseGateError("Source URL must be a non-empty string.")
    cleaned = url.strip()
    for reason, pattern in BLOCKED_URL_PATTERNS:
        if pattern.search(cleaned):
            raise LicenseGateError(f"Blocked source URL '{cleaned}': {reason}.")

    parsed = urllib.parse.urlsplit(cleaned)
    if parsed.scheme.lower() != "https":
        raise LicenseGateError(f"Source URL '{cleaned}' must use https://.")
    if parsed.username or parsed.password:
        raise LicenseGateError(f"Source URL '{cleaned}' must not embed credentials.")
    host = (parsed.hostname or "").lower()
    if not host:
        raise LicenseGateError(f"Source URL '{cleaned}' is missing a hostname.")
    return parsed


def verify_cc_by_4_html(final_url: str, html: str) -> dict[str, str]:
    """
    Fail-closed verification that a fetched documentation page lives on an approved
    `docs.cloud.google.com` host and explicitly carries Google's CC-BY-4.0 grant.
    """
    parsed = assert_url_permitted(final_url)
    host = (parsed.hostname or "").lower()
    if host not in APPROVED_CC_DOC_HOSTS:
        raise LicenseGateError(
            f"Documentation URL '{final_url}' resolved to host '{host}', "
            f"which is not in approved CC-BY-4.0 hosts {sorted(APPROVED_CC_DOC_HOSTS)}."
        )
    if not isinstance(html, str) or not html.strip():
        raise LicenseGateError(f"Empty HTML body for '{final_url}'.")

    has_grant_phrase = bool(CC_BY_4_PHRASE_RE.search(html))
    has_cc_link = bool(CC_BY_4_URL_RE.search(html))
    if not (has_grant_phrase or (has_cc_link and "Creative Commons Attribution 4.0" in html)):
        raise LicenseGateError(
            f"Document at '{final_url}' lacks an explicit Creative Commons Attribution 4.0 "
            "license notice; refusing ingestion."
        )

    has_apache_code = "Apache 2.0 License" in html or "apache.org/licenses/LICENSE-2.0" in html
    canonical_url = urllib.parse.urlunsplit(
        ("https", host, parsed.path or "/", "", "")
    )
    return {
        "provenanceClass": "cc-by-4.0-docs",
        "canonicalUrl": canonical_url,
        "proseLicense": "CC-BY-4.0",
        "codeLicense": "Apache-2.0" if has_apache_code else "CC-BY-4.0",
        "copyrightHolder": "Google LLC",
    }


def fetch_verified_cc_by_4_html(url: str, timeout: float = 20.0) -> tuple[str, dict[str, str]]:
    """Fetch an HTTPS URL, verify redirect target and CC-BY-4.0 license grant, and return `(html, provenance)`."""
    initial = assert_url_permitted(url)
    initial_host = (initial.hostname or "").lower()
    if initial_host not in REDIRECT_ALLOWED_DOC_HOSTS:
        raise LicenseGateError(
            f"Initial documentation URL '{url}' host '{initial_host}' is not permitted."
        )

    req = urllib.request.Request(
        url.strip(),
        headers={"User-Agent": "gcert-skills-license-gate/0.1 (+https://github.com/wikitopian/gcert-skills)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        final_url = resp.geturl()
        raw = resp.read()
    html = raw.decode("utf-8", errors="replace")
    provenance = verify_cc_by_4_html(final_url, html)
    return html, provenance


def verify_git_source_entry(entry: dict[str, Any]) -> None:
    """Validate a single `gitSources` entry in `sources.lock.json`."""
    if not isinstance(entry, dict):
        raise LicenseGateError("Git source lock entry must be a JSON object.")
    source_id = entry.get("id")
    if not isinstance(source_id, str) or not SKILL_SLUG_RE.match(source_id):
        raise LicenseGateError(f"Invalid git source id: {source_id!r}.")

    repo_url = entry.get("repository")
    parsed = assert_url_permitted(repo_url if isinstance(repo_url, str) else "")
    if (parsed.hostname or "").lower() != "github.com":
        raise LicenseGateError(f"Git source '{source_id}' must use https://github.com/...")

    commit = entry.get("commit")
    if not isinstance(commit, str) or not SHA40_RE.match(commit):
        raise LicenseGateError(
            f"Git source '{source_id}' must pin an immutable 40-char lowercase hex commit SHA, got {commit!r}."
        )

    spdx = entry.get("license")
    if not isinstance(spdx, str) or spdx not in APPROVED_GIT_LICENSES:
        raise LicenseGateError(
            f"Git source '{source_id}' uses unapproved license {spdx!r}; "
            f"expected one of {sorted(APPROVED_GIT_LICENSES)}."
        )

    for key in ("copyrightHolder", "licenseUrl", "purpose"):
        val = entry.get(key)
        if not isinstance(val, str) or not val.strip():
            raise LicenseGateError(f"Git source '{source_id}' is missing required field '{key}'.")
    assert_url_permitted(entry["licenseUrl"])


def verify_doc_source_entry(entry: dict[str, Any]) -> None:
    """Validate a single `docSources` entry in `sources.lock.json`."""
    if not isinstance(entry, dict):
        raise LicenseGateError("Doc source lock entry must be a JSON object.")
    source_id = entry.get("id")
    if not isinstance(source_id, str) or not SKILL_SLUG_RE.match(source_id):
        raise LicenseGateError(f"Invalid doc source id: {source_id!r}.")

    url = entry.get("url")
    parsed = assert_url_permitted(url if isinstance(url, str) else "")
    if (parsed.hostname or "").lower() not in APPROVED_CC_DOC_HOSTS:
        raise LicenseGateError(
            f"Doc source '{source_id}' URL '{url}' must reside on {sorted(APPROVED_CC_DOC_HOSTS)}."
        )
    if entry.get("proseLicense") != "CC-BY-4.0":
        raise LicenseGateError(f"Doc source '{source_id}' must declare proseLicense 'CC-BY-4.0'.")
    if entry.get("codeLicense") not in ("Apache-2.0", "CC-BY-4.0"):
        raise LicenseGateError(
            f"Doc source '{source_id}' must declare codeLicense 'Apache-2.0' or 'CC-BY-4.0'."
        )
    for key in ("title", "copyrightHolder", "skill"):
        val = entry.get(key)
        if not isinstance(val, str) or not val.strip():
            raise LicenseGateError(f"Doc source '{source_id}' is missing required field '{key}'.")


def validate_sources_lock(lock_data: dict[str, Any]) -> None:
    """Validate the entire `sources.lock.json` manifest structure."""
    if not isinstance(lock_data, dict):
        raise LicenseGateError("sources.lock.json root must be a JSON object.")
    if lock_data.get("schemaVersion") != 1:
        raise LicenseGateError(
            f"Unsupported sources.lock.json schemaVersion: {lock_data.get('schemaVersion')!r}."
        )

    published = lock_data.get("publishedSkills")
    if not isinstance(published, list) or not all(
        isinstance(s, str) and SKILL_SLUG_RE.match(s) for s in published
    ):
        raise LicenseGateError("sources.lock.json 'publishedSkills' must be a list of valid skill slugs.")

    git_sources = lock_data.get("gitSources")
    if not isinstance(git_sources, list) or len(git_sources) == 0:
        raise LicenseGateError("sources.lock.json must declare a non-empty 'gitSources' array.")
    seen_ids: set[str] = set()
    for entry in git_sources:
        verify_git_source_entry(entry)
        if entry["id"] in seen_ids:
            raise LicenseGateError(f"Duplicate source id '{entry['id']}' in sources.lock.json.")
        seen_ids.add(entry["id"])

    doc_sources = lock_data.get("docSources", [])
    if not isinstance(doc_sources, list):
        raise LicenseGateError("sources.lock.json 'docSources' must be an array.")
    for entry in doc_sources:
        verify_doc_source_entry(entry)
        if entry["id"] in seen_ids:
            raise LicenseGateError(f"Duplicate source id '{entry['id']}' in sources.lock.json.")
        seen_ids.add(entry["id"])


def build_cc_by_attribution_footer(
    *,
    canonical_url: str,
    title: str,
    modifications: str = "Converted to normalized GitHub-Flavored Markdown, condensed for architectural decision review, and paired with structured metadata.",
    has_code_samples: bool = True,
) -> str:
    """Build the standardized `## Attribution & Provenance` footer required on adapted CC-BY-4.0 chapters."""
    assert_url_permitted(canonical_url)
    lines = [
        "---",
        "",
        "## Attribution & Provenance",
        "",
        f"- **Source**: [{title}]({canonical_url})",
        "- **Copyright**: © Google LLC",
        "- **Prose License**: [Creative Commons Attribution 4.0 International (`CC-BY-4.0`)](https://creativecommons.org/licenses/by/4.0/)",
    ]
    if has_code_samples:
        lines.append(
            "- **Code Samples License**: [Apache License, Version 2.0 (`Apache-2.0`)](https://www.apache.org/licenses/LICENSE-2.0)"
        )
    lines.append(f"- **Modifications**: {modifications.strip()}")
    return "\n".join(lines) + "\n"


def build_oss_git_attribution_footer(
    *,
    repo_name: str,
    repo_url: str,
    commit: str,
    source_path: str,
    license_spdx: str,
    license_url: str,
    copyright_holder: str,
    modifications: str = "Adapted and structured into a progressive-disclosure Deep Skill reference chapter.",
) -> str:
    """Build the standardized `## Attribution & Provenance` footer for pinned open-source Git adaptations."""
    if not SHA40_RE.match(commit):
        raise LicenseGateError(f"Commit must be a 40-char lowercase hex SHA, got {commit!r}.")
    clean_repo = repo_url.rstrip("/").removesuffix(".git")
    clean_path = source_path.lstrip("/")
    blob_url = f"{clean_repo}/blob/{commit}/{clean_path}" if clean_path else f"{clean_repo}/tree/{commit}"
    return (
        "\n".join(
            [
                "---",
                "",
                "## Attribution & Provenance",
                "",
                f"- **Upstream Repository**: [`{repo_name}` @ `{commit[:12]}`]({blob_url})",
                f"- **Copyright**: © {copyright_holder}",
                f"- **License**: [`{license_spdx}`]({license_url})",
                f"- **Modifications**: {modifications.strip()}",
            ]
        )
        + "\n"
    )


def build_clean_room_footer(
    *,
    scope_note: str = "First-party clean-room architectural synthesis and study guide authored for gcert-skills.",
) -> str:
    """Build the standardized `## Attribution & Provenance` footer for first-party clean-room chapters."""
    return (
        "\n".join(
            [
                "---",
                "",
                "## Attribution & Provenance",
                "",
                "- **Origin**: First-party clean-room authorship (`clean-room`)",
                "- **Copyright**: © 2026 Matthew Parrott / PossumTech Laboratories, LLC",
                "- **License**: Prose and diagrams under [`CC-BY-4.0`](https://creativecommons.org/licenses/by/4.0/); code listings under [`Apache-2.0`](https://www.apache.org/licenses/LICENSE-2.0)",
                f"- **Notes**: {scope_note.strip()}",
            ]
        )
        + "\n"
    )


def render_third_party_notices(lock_data: dict[str, Any]) -> str:
    """Render `THIRD_PARTY_NOTICES.md` deterministically from validated `sources.lock.json` data."""
    validate_sources_lock(lock_data)
    lines: list[str] = [
        "# Third-Party Notices and Upstream Attribution",
        "",
        "This file is deterministically generated from [`sources.lock.json`](sources.lock.json) by `tools/license_gate.py`.",
        "Do not edit manually; run `npm run notices` after updating `sources.lock.json`.",
        "",
        "`gcert-skills` is an independent open-source project and is not affiliated with, endorsed by, or sponsored by Google LLC.",
        "Google Cloud, Vertex AI, Gemini, BigQuery, Kubernetes, and related marks are trademarks of Google LLC.",
        "",
        "---",
        "",
        "## 1. Open-Source Git Repositories (`Apache-2.0` / `MIT` / `CC-BY-4.0`)",
        "",
        "| Source ID | Repository | Pinned Commit | License | Copyright Holder | Scope in `gcert-skills` |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for entry in lock_data["gitSources"]:
        repo_clean = entry["repository"].rstrip("/").removesuffix(".git")
        short_sha = entry["commit"][:12]
        tree_url = f"{repo_clean}/tree/{entry['commit']}"
        lines.append(
            f"| `{entry['id']}` | [{repo_clean.removeprefix('https://github.com/')}]({repo_clean}) "
            f"| [`{short_sha}`]({tree_url}) | [`{entry['license']}`]({entry['licenseUrl']}) "
            f"| {entry['copyrightHolder']} | {entry['purpose']} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Google Cloud Technical Documentation (`CC-BY-4.0` & `Apache-2.0`)",
            "",
            "Where reference chapters adapt pages from `https://docs.cloud.google.com/**`, each source page is mechanically verified at ingestion time to carry Google's Creative Commons Attribution 4.0 grant:",
            "",
            "> Except as otherwise noted, the content of this page is licensed under the [Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/), and code samples are licensed under the [Apache 2.0 License](https://www.apache.org/licenses/LICENSE-2.0).",
            "",
        ]
    )

    doc_sources = lock_data.get("docSources", [])
    if doc_sources:
        lines.extend(
            [
                "| Source ID | Target Skill | Upstream Documentation Page | Prose License | Code License |",
                "| :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for doc in doc_sources:
            lines.append(
                f"| `{doc['id']}` | `{doc['skill']}` | [{doc['title']}]({doc['url']}) "
                f"| `{doc['proseLicense']}` | `{doc['codeLicense']}` |"
            )
    else:
        lines.append(
            "*Individual `docs.cloud.google.com` page entries are appended here and in per-chapter `## Attribution & Provenance` footers as skill corpora are built.*"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 3. Excluded & Clean-Room Boundaries",
            "",
            "The build pipeline mechanically blocks non-CC certification landing pages (`cloud.google.com/learn/**`), standalone non-CC PDFs (`services.google.com/**`), non-CC product docs (`antigravity.google/**`), gated lab instructions (`skills.google`, `cloudskillsboost.google`, `qwiklabs.com`), and all exam-dump sites. Enterprise case-study clinics, Section 2 coding-agent guides, architecture decision matrices, SVG-derived diagrams, hands-on lab challenges, and benchmark assessment decks are authored clean-room under `CC-BY-4.0` and `Apache-2.0`.",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate sources.lock.json and manage THIRD_PARTY_NOTICES.md.")
    parser.add_argument("--lock", type=Path, default=DEFAULT_LOCK_PATH, help="Path to sources.lock.json")
    parser.add_argument(
        "--notices", type=Path, default=DEFAULT_NOTICES_PATH, help="Path to THIRD_PARTY_NOTICES.md"
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write-notices", action="store_true", help="Write THIRD_PARTY_NOTICES.md from lockfile")
    mode.add_argument("--check", action="store_true", help="Verify lockfile and THIRD_PARTY_NOTICES.md sync")
    args = parser.parse_args(argv)

    lock_data = json.loads(args.lock.read_text(encoding="utf-8"))
    rendered = render_third_party_notices(lock_data)

    if args.write_notices:
        args.notices.write_text(rendered, encoding="utf-8")
        return 0

    if not args.notices.exists():
        print(f"Missing {args.notices}; run `npm run notices`.", file=sys.stderr)
        return 1
    existing = args.notices.read_text(encoding="utf-8")
    if existing != rendered:
        print(
            f"{args.notices} is out of sync with {args.lock}; run `npm run notices`.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
