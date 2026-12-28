#!/usr/bin/env python3
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""
Deterministic `catalog.json` compiler for `skills/gcert-pca/catalog.json`.

Walks `sections/`, `case-studies/`, `reference/`, `images/`, and `decks/` inside
`skills/gcert-pca/`, extracts titles, deck card counts, and figure labels, emits
`catalog.json`, and registers `"gcert-pca"` in `sources.lock.json` (`publishedSkills`).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from tools.license_gate import DEFAULT_LOCK_PATH, DEFAULT_NOTICES_PATH, render_third_party_notices

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "gcert-pca"
SKILL_DIR = REPO_ROOT / "skills" / SKILL_NAME
FIGURES_MANIFEST = REPO_ROOT / "cache" / "pca-figures-manifest.json"
REFS_MANIFEST = REPO_ROOT / "cache" / "pca-references-manifest.json"

SECTION_WEIGHTS: dict[str, str] = {
    "01-designing-and-planning": "25%",
    "02-managing-and-provisioning": "17.5%",
    "03-security-and-compliance": "17.5%",
    "04-analyzing-and-optimizing-processes": "15%",
    "05-managing-implementation": "12.5%",
    "06-operations-excellence": "12.5%",
}


def extract_first_heading(md_path: Path) -> str:
    for line in md_path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*#{1,3}\s+(.+?)\s*#*\s*$", line)
        if m:
            return m.group(1).strip()
    return md_path.stem


def count_deck_cards(md_path: Path) -> int:
    in_fence = False
    fence_marker = ""
    cards: list[str] = []
    cur: list[str] = []
    for line in md_path.read_text(encoding="utf-8").splitlines():
        fm = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fm:
            marker = fm.group(1)
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker[0] == fence_marker[0] and len(marker) >= len(fence_marker):
                in_fence = False
                fence_marker = ""
            cur.append(line)
            continue
        if not in_fence and re.match(r"^\s*---\s*$", line):
            if "\n".join(cur).strip():
                cards.append("\n".join(cur).strip())
            cur = []
            continue
        cur.append(line)
    if "\n".join(cur).strip():
        cards.append("\n".join(cur).strip())
    return len(cards)


def main() -> None:
    figures_by_slug: dict[str, Any] = (
        json.loads(FIGURES_MANIFEST.read_text(encoding="utf-8"))
        if FIGURES_MANIFEST.exists()
        else {}
    )
    refs_list: list[dict[str, Any]] = (
        json.loads(REFS_MANIFEST.read_text(encoding="utf-8"))
        if REFS_MANIFEST.exists()
        else []
    )
    refs_by_path = {r["path"]: r for r in refs_list}

    sections: list[dict[str, Any]] = []
    sections_dir = SKILL_DIR / "sections"
    for sec_dir in sorted(p for p in sections_dir.iterdir() if p.is_dir()):
        idx = sec_dir / "index.md"
        if not idx.is_file():
            continue
        slug = sec_dir.name
        sections.append(
            {
                "slug": slug,
                "title": extract_first_heading(idx),
                "examWeight": SECTION_WEIGHTS.get(slug, ""),
                "path": f"sections/{slug}/index.md",
            }
        )

    case_studies: list[dict[str, Any]] = []
    cases_dir = SKILL_DIR / "case-studies"
    if cases_dir.exists():
        for c_dir in sorted(p for p in cases_dir.iterdir() if p.is_dir()):
            idx = c_dir / "index.md"
            if not idx.is_file():
                continue
            slug = c_dir.name
            case_studies.append(
                {
                    "slug": slug,
                    "title": extract_first_heading(idx),
                    "path": f"case-studies/{slug}/index.md",
                    "clinicDeck": {
                        "meridian-ehr-health": "decks/clinics/meridian-ehr-clinic.md",
                        "vanguard-stream-media": "decks/clinics/vanguard-media-clinic.md",
                        "harborline-omnichannel-retail": "decks/clinics/harborline-retail-clinic.md",
                        "apexdrive-connected-mobility": "decks/clinics/apexdrive-iot-clinic.md",
                    }.get(slug),
                }
            )

    references: list[dict[str, Any]] = []
    ref_root = SKILL_DIR / "reference"
    for md_file in sorted(ref_root.rglob("*.md")):
        rel = md_file.relative_to(SKILL_DIR).as_posix()
        info = refs_by_path.get(rel, {})
        references.append(
            {
                "slug": md_file.stem,
                "title": info.get("title") or extract_first_heading(md_file),
                "domain": md_file.parent.name,
                "section": info.get("section", ""),
                "path": rel,
                "sourceUrl": info.get("sourceUrl", ""),
                "license": info.get("license", "CC-BY-4.0"),
            }
        )

    figures: list[dict[str, Any]] = []
    images_dir = SKILL_DIR / "images"
    for webp_file in sorted(images_dir.glob("*.webp")):
        slug = webp_file.stem
        finfo = figures_by_slug.get(slug, {})
        figures.append(
            {
                "slug": slug,
                "path": f"images/{webp_file.name}",
                "section": finfo.get("section", ""),
                "caption": finfo.get("caption", ""),
                "labels": finfo.get("labels", []),
                "width": finfo.get("width"),
                "height": finfo.get("height"),
                "license": "CC-BY-4.0",
            }
        )

    decks: list[dict[str, Any]] = []
    decks_dir = SKILL_DIR / "decks"
    for deck_file in sorted(decks_dir.rglob("*.md")):
        rel = deck_file.relative_to(SKILL_DIR).as_posix()
        category = deck_file.parent.name
        decks.append(
            {
                "slug": deck_file.stem,
                "category": category,
                "title": extract_first_heading(deck_file),
                "path": rel,
                "cardCount": count_deck_cards(deck_file),
            }
        )

    catalog = {
        "skill": SKILL_NAME,
        "title": "Google Cloud Professional Cloud Architect Deep Skill",
        "exam": {
            "credential": "Google Cloud Certified - Professional Cloud Architect",
            "format": "2 hours, 50-60 multiple-choice and multiple-select questions (including 2 split-screen enterprise case studies)",
            "validityYears": 2,
        },
        "counts": {
            "sections": len(sections),
            "caseStudies": len(case_studies),
            "references": len(references),
            "figures": len(figures),
            "decks": len(decks),
            "totalDeckCards": sum(d["cardCount"] for d in decks),
        },
        "sections": sections,
        "caseStudies": case_studies,
        "references": references,
        "figures": figures,
        "decks": decks,
    }

    (SKILL_DIR / "catalog.json").write_text(
        json.dumps(catalog, indent=2) + "\n", encoding="utf-8"
    )

    lock_data = json.loads(DEFAULT_LOCK_PATH.read_text(encoding="utf-8"))
    pubs = set(lock_data.get("publishedSkills", []))
    pubs.add(SKILL_NAME)
    lock_data["publishedSkills"] = sorted(pubs)
    DEFAULT_LOCK_PATH.write_text(json.dumps(lock_data, indent=2) + "\n", encoding="utf-8")
    DEFAULT_NOTICES_PATH.write_text(render_third_party_notices(lock_data), encoding="utf-8")

    print(json.dumps(catalog["counts"], indent=2))


if __name__ == "__main__":
    main()
