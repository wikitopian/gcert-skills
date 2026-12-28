#!/usr/bin/env python3
# Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
# SPDX-License-Identifier: Apache-2.0
"""
Clean-room declarative SVG architecture diagram renderer (`CC-BY-4.0` output).

Generates crisp, high-contrast cloud and agentic system topology SVGs (trust zones,
perimeter boundaries, service nodes, directional labeled edges, and footer attribution)
with zero proprietary third-party icon assets, ready for `exif_webp.render_svg_to_exif_webp`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from html import escape

PALETTES: dict[str, tuple[str, str, str]] = {
    # name -> (fill, stroke, badge_text)
    "blue": ("#eff6ff", "#1d4ed8", "#1e3a8a"),
    "teal": ("#f0fdfa", "#0f766e", "#134e4a"),
    "amber": ("#fffbeb", "#b45309", "#78350f"),
    "purple": ("#faf5ff", "#7e22ce", "#581c87"),
    "rose": ("#fff1f2", "#be123c", "#881337"),
    "emerald": ("#ecfdf5", "#047857", "#064e3b"),
    "slate": ("#f8fafc", "#475569", "#1e293b"),
}


@dataclass(frozen=True)
class DiagramZone:
    """Visual boundary box (VPC, VPC-SC Perimeter, Trust Zone, On-Premises, GKE Cluster)."""

    id: str
    label: str
    x: float
    y: float
    width: float
    height: float
    palette: str = "slate"
    dashed: bool = True


@dataclass(frozen=True)
class DiagramNode:
    """Architectural component box inside a topology diagram."""

    id: str
    title: str
    subtitle: str = ""
    badge: str = ""
    x: float = 0.0
    y: float = 0.0
    width: float = 190.0
    height: float = 72.0
    palette: str = "blue"


@dataclass(frozen=True)
class DiagramEdge:
    """Directed or bidirectional connection between two `DiagramNode` IDs."""

    source: str
    target: str
    label: str = ""
    dashed: bool = False
    bidirectional: bool = False
    color: str = "#334155"


@dataclass(frozen=True)
class ArchitectureDiagram:
    """Complete declarative specification for a clean-room architecture figure."""

    title: str
    subtitle: str = ""
    width: int = 960
    height: int = 560
    zones: list[DiagramZone] = field(default_factory=list)
    nodes: list[DiagramNode] = field(default_factory=list)
    edges: list[DiagramEdge] = field(default_factory=list)
    footer: str = "gcert-skills clean-room reference architecture · CC-BY-4.0"

    def collect_labels(self) -> list[str]:
        """Extract ordered unique callout labels across zones, nodes, and labeled edges."""
        seen: set[str] = set()
        ordered: list[str] = []
        for candidate in (
            *[z.label for z in self.zones],
            *[n.title for n in self.nodes],
            *[n.badge for n in self.nodes if n.badge],
            *[e.label for e in self.edges if e.label],
        ):
            clean = candidate.strip()
            if clean and clean not in seen:
                seen.add(clean)
                ordered.append(clean)
        return ordered


def _anchor_points(
    src: DiagramNode, dst: DiagramNode
) -> tuple[tuple[float, float], tuple[float, float]]:
    sx, sy = src.x + src.width / 2.0, src.y + src.height / 2.0
    dx, dy = dst.x + dst.width / 2.0, dst.y + dst.height / 2.0
    vx, vy = dx - sx, dy - sy
    if abs(vx) >= abs(vy):
        if vx >= 0:
            return (src.x + src.width, sy), (dst.x, dy)
        return (src.x, sy), (dst.x + dst.width, dy)
    if vy >= 0:
        return (sx, src.y + src.height), (dx, dst.y)
    return (sx, src.y), (dx, dst.y + dst.height)


def render_architecture_svg(spec: ArchitectureDiagram) -> str:
    """Render an `ArchitectureDiagram` to a self-contained SVG 1.1 document string."""
    node_map = {n.id: n for n in spec.nodes}
    if len(node_map) != len(spec.nodes):
        raise ValueError("Duplicate DiagramNode id detected.")

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{spec.width}" height="{spec.height}" '
        f'viewBox="0 0 {spec.width} {spec.height}">',
        "  <defs>",
        '    <marker id="arrow-end" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">',
        '      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#334155"/>',
        "    </marker>",
        "  </defs>",
        f'  <rect x="0" y="0" width="{spec.width}" height="{spec.height}" fill="#ffffff"/>',
        f'  <rect x="12" y="12" width="{spec.width - 24}" height="{spec.height - 24}" rx="12" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>',
        f'  <text x="32" y="44" font-family="DejaVu Sans, Arial, sans-serif" font-size="19" font-weight="700" fill="#0f172a">{escape(spec.title)}</text>',
    ]
    if spec.subtitle:
        parts.append(
            f'  <text x="32" y="66" font-family="DejaVu Sans, Arial, sans-serif" font-size="12.5" fill="#475569">{escape(spec.subtitle)}</text>'
        )

    # Render zones
    for zone in spec.zones:
        fill, stroke, text_col = PALETTES.get(zone.palette, PALETTES["slate"])
        dash = ' stroke-dasharray="7 5"' if zone.dashed else ""
        parts.extend(
            [
                f'  <rect x="{zone.x:.1f}" y="{zone.y:.1f}" width="{zone.width:.1f}" height="{zone.height:.1f}" '
                f'rx="10" fill="{fill}" fill-opacity="0.55" stroke="{stroke}" stroke-width="1.8"{dash}/>',
                f'  <text x="{zone.x + 14:.1f}" y="{zone.y + 22:.1f}" font-family="DejaVu Sans, Arial, sans-serif" '
                f'font-size="12" font-weight="700" fill="{text_col}">{escape(zone.label)}</text>',
            ]
        )

    # Render edges underneath node cards
    for edge in spec.edges:
        if edge.source not in node_map or edge.target not in node_map:
            raise ValueError(f"Edge references unknown node: {edge.source!r} -> {edge.target!r}")
        (x1, y1), (x2, y2) = _anchor_points(node_map[edge.source], node_map[edge.target])
        dash = ' stroke-dasharray="5 4"' if edge.dashed else ""
        marker_start = ' marker-start="url(#arrow-end)"' if edge.bidirectional else ""
        parts.append(
            f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{escape(edge.color)}" stroke-width="2"{dash}{marker_start} marker-end="url(#arrow-end)"/>'
        )
        if edge.label:
            mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            label_w = max(56.0, len(edge.label) * 6.8 + 16.0)
            parts.extend(
                [
                    f'  <rect x="{mx - label_w / 2:.1f}" y="{my - 11:.1f}" width="{label_w:.1f}" height="20" '
                    f'rx="5" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>',
                    f'  <text x="{mx:.1f}" y="{my + 3:.1f}" text-anchor="middle" '
                    f'font-family="DejaVu Sans, Arial, sans-serif" font-size="10.5" font-weight="600" fill="#1e293b">{escape(edge.label)}</text>',
                ]
            )

    # Render nodes
    for node in spec.nodes:
        fill, stroke, text_col = PALETTES.get(node.palette, PALETTES["blue"])
        parts.append(
            f'  <rect x="{node.x:.1f}" y="{node.y:.1f}" width="{node.width:.1f}" height="{node.height:.1f}" '
            f'rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
        )
        title_y = node.y + (26.0 if node.subtitle else node.height / 2.0 + 5.0)
        if node.badge:
            badge_w = max(44.0, len(node.badge) * 6.6 + 14.0)
            parts.extend(
                [
                    f'  <rect x="{node.x + node.width - badge_w - 8:.1f}" y="{node.y + 7:.1f}" '
                    f'width="{badge_w:.1f}" height="17" rx="4" fill="{stroke}"/>',
                    f'  <text x="{node.x + node.width - badge_w / 2 - 8:.1f}" y="{node.y + 19:.1f}" '
                    f'text-anchor="middle" font-family="DejaVu Sans, Arial, sans-serif" font-size="9.5" '
                    f'font-weight="700" fill="#ffffff">{escape(node.badge)}</text>',
                ]
            )
            title_y = node.y + (34.0 if node.subtitle else node.height / 2.0 + 7.0)

        parts.append(
            f'  <text x="{node.x + 12:.1f}" y="{title_y:.1f}" font-family="DejaVu Sans, Arial, sans-serif" '
            f'font-size="12.5" font-weight="700" fill="{text_col}">{escape(node.title)}</text>'
        )
        if node.subtitle:
            for idx, subline in enumerate(node.subtitle.split("\n")[:2]):
                parts.append(
                    f'  <text x="{node.x + 12:.1f}" y="{title_y + 17.0 + idx * 14.0:.1f}" '
                    f'font-family="DejaVu Sans, Arial, sans-serif" font-size="10.5" fill="#334155">{escape(subline)}</text>'
                )

    parts.extend(
        [
            f'  <text x="{spec.width - 28}" y="{spec.height - 22}" text-anchor="end" '
            f'font-family="DejaVu Sans, Arial, sans-serif" font-size="10" fill="#64748b">{escape(spec.footer)}</text>',
            "</svg>",
        ]
    )
    return "\n".join(parts) + "\n"
