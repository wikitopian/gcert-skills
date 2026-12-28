#!/usr/bin/env python3
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""
SVG / raster to EXIF-tagged WebP encoder and Markdown `<!-- image-meta -->` emitter.

Implements SPEC.md §4:
- Encodes crisp WebP (`RIFF....WEBP` VP8X container with `EXIF` chunk).
- Writes IFD0 `0x010D DocumentName`, `0x010E ImageDescription`, `0x013B Artist`,
  `0x8298 Copyright`, and Exif SubIFD (`0x8769`) `0x9286 UserComment` carrying
  `"ASCII\\x00\\x00\\x00"` + compact ASCII JSON so `@plurnk/plurnk-mimetypes-image`
  (`ImageHandler.facts()`) projects every tag without pixel decoding.
"""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any

import pymupdf
from PIL import Image

ASCII_REPLACEMENTS: dict[str, str] = {
    "—": " - ",
    "–": "-",
    "→": "->",
    "←": "<-",
    "↔": "<->",
    "’": "'",
    "‘": "'",
    "“": '"',
    "”": '"',
    "…": "...",
    "\u00a0": " ",
}


def ascii_clean(text: str) -> str:
    """Normalize Unicode punctuation to clean 7-bit ASCII for TIFF IFD0 string fields."""
    out = text
    for src, dst in ASCII_REPLACEMENTS.items():
        out = out.replace(src, dst)
    return out.encode("ascii", errors="ignore").decode("ascii").strip()


def rasterize_svg_to_image(svg_source: str | bytes, scale: float = 2.0) -> Image.Image:
    """Rasterize an SVG string or byte buffer to a crisp RGB PIL Image via PyMuPDF."""
    svg_bytes = svg_source.encode("utf-8") if isinstance(svg_source, str) else svg_source
    doc = pymupdf.open(stream=svg_bytes, filetype="svg")
    try:
        page = doc[0]
        matrix = pymupdf.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    finally:
        doc.close()


def write_exif_webp(
    *,
    image: Image.Image,
    out_path: Path,
    skill: str,
    rel_href: str,
    section: str,
    caption: str,
    labels: list[str],
    topic: str | None = None,
    artist: str = "PossumTech Laboratories, LLC",
    copyright_notice: str = "CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC",
    license_spdx: str = "CC-BY-4.0",
    quality: int = 88,
) -> tuple[dict[str, Any], str]:
    """
    Save `image` to `out_path` as an EXIF-tagged WebP and return `(meta_dict, markdown_block)`.
    """
    if not caption or not caption.strip():
        raise ValueError("Figure caption must be non-empty.")
    clean_labels = [lbl.strip() for lbl in labels if isinstance(lbl, str) and lbl.strip()]
    if not clean_labels:
        raise ValueError("Figure labels must contain at least one non-empty architectural callout.")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgb = image.convert("RGB")
    width, height = rgb.size

    meta: dict[str, Any] = {
        "file": rel_href,
        "skill": skill,
        "section": section.strip(),
        **(({"topic": topic.strip()}) if topic and topic.strip() else {}),
        "width": width,
        "height": height,
        "caption": caption.strip(),
        "labels": clean_labels,
        "license": license_spdx,
        "attribution": copyright_notice,
    }

    doc_name = f"{skill}/images/{out_path.name}"
    label_preview = ", ".join(clean_labels[:18])
    full_desc = f"{skill} · {section.strip()}: {caption.strip()} | Labels: {label_preview}"

    exif = Image.Exif()
    exif[0x010D] = ascii_clean(doc_name)
    exif[0x010E] = ascii_clean(full_desc)[:900]
    exif[0x013B] = ascii_clean(artist)
    exif[0x8298] = ascii_clean(copyright_notice)
    exif_sub_ifd = exif.get_ifd(0x8769)
    exif_sub_ifd[0x9286] = b"ASCII\x00\x00\x00" + json.dumps(
        meta, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")

    rgb.save(out_path, format="WEBP", quality=quality, method=6, exif=exif.tobytes())

    alt_text = f"{caption.strip()} — Labels: {label_preview}".replace("[", "(").replace("]", ")").replace('"', "'")
    title_text = f"{section.strip()}: {caption.strip()}".replace('"', "'")
    meta_json = json.dumps(meta, separators=(",", ":"), ensure_ascii=False)
    markdown_block = f'![{alt_text}]({rel_href} "{title_text}")\n<!-- image-meta: {meta_json} -->'
    return meta, markdown_block


def render_svg_to_exif_webp(
    *,
    svg_source: str | bytes,
    out_path: Path,
    skill: str,
    rel_href: str,
    section: str,
    caption: str,
    labels: list[str],
    topic: str | None = None,
    artist: str = "PossumTech Laboratories, LLC",
    copyright_notice: str = "CC-BY-4.0 - Matthew Parrott / PossumTech Laboratories, LLC",
    license_spdx: str = "CC-BY-4.0",
    scale: float = 2.0,
    quality: int = 88,
) -> tuple[dict[str, Any], str]:
    """Convenience pipeline: rasterize SVG vector topology -> write EXIF WebP -> emit Markdown pair."""
    pil_img = rasterize_svg_to_image(svg_source, scale=scale)
    return write_exif_webp(
        image=pil_img,
        out_path=out_path,
        skill=skill,
        rel_href=rel_href,
        section=section,
        caption=caption,
        labels=labels,
        topic=topic,
        artist=artist,
        copyright_notice=copyright_notice,
        license_spdx=license_spdx,
        quality=quality,
    )
