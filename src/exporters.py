"""Export palettes to multiple formats: JSON, CSS, Tailwind, SVG."""

from __future__ import annotations

import json
from pathlib import Path

from .extractor import ExtractedColor
from .color_names import name_color


def _enrich_colors(colors: list[ExtractedColor]) -> list[dict]:
    """Add color names to extracted colors."""
    result = []
    for c in colors:
        name, delta_e = name_color(*c.rgb)
        result.append({
            "hex": c.hex_value,
            "rgb": c.rgb,
            "name": name,
            "delta_e": delta_e,
            "percentage": c.percentage,
        })
    return result


def export_json(colors: list[ExtractedColor]) -> str:
    """Export palette as JSON string."""
    return json.dumps(_enrich_colors(colors), indent=2)


def export_css(colors: list[ExtractedColor]) -> str:
    """Export palette as CSS custom properties."""
    lines = [":root {"]
    for i, c in enumerate(colors, 1):
        name, _ = name_color(*c.rgb)
        lines.append(f"  --color-{i}: {c.hex_value}; /* {name} */")
    lines.append("}")
    return "\n".join(lines)


def export_tailwind(colors: list[ExtractedColor]) -> str:
    """Export palette as Tailwind config module."""
    lines = ["/** @type {import('tailwindcss').Config} */", "module.exports = {", "  theme: {", "    extend: {", "      colors: {"]
    for i, c in enumerate(colors, 1):
        name, _ = name_color(*c.rgb)
        lines.append(f'        "palette-{i}": "{c.hex_value}", // {name}')
    lines.append("      },")
    lines.append("    },")
    lines.append("  },")
    lines.append("};")
    return "\n".join(lines)


def export_svg(colors: list[ExtractedColor], width: int = 800, swatch_height: int = 120) -> str:
    """Export palette as an SVG swatch card."""
    enriched = _enrich_colors(colors)
    n = len(colors)
    swatch_width = width // max(n, 1)
    total_height = swatch_height + 60

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{total_height}" '
        f'viewBox="0 0 {width} {total_height}">',
        f'<style>',
        f'  text {{ font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }}',
        f'</style>',
    ]

    for i, item in enumerate(enriched):
        x = i * swatch_width
        parts.append(
            f'  <rect x="{x}" y="0" width="{swatch_width}" height="{swatch_height}" '
            f'fill="{item["hex"]}"/>'
        )
        parts.append(
            f'  <text x="{x + swatch_width // 2}" y="{swatch_height + 20}" '
            f'text-anchor="middle" font-size="13" font-weight="600" fill="#333">'
            f'{item["name"]}</text>'
        )
        parts.append(
            f'  <text x="{x + swatch_width // 2}" y="{swatch_height + 40}" '
            f'text-anchor="middle" font-size="11" fill="#666">'
            f'{item["hex"]}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def export_to_file(
    colors: list[ExtractedColor],
    format: str,
    output: Path,
) -> Path:
    """Export palette to a file in the specified format.

    Args:
        colors: Extracted colors.
        format: One of 'json', 'css', 'tailwind', 'svg'.
        output: Output file path.

    Returns:
        Path to the written file.
    """
    exporters = {
        "json": export_json,
        "css": export_css,
        "tailwind": export_tailwind,
        "svg": export_svg,
    }

    if format not in exporters:
        raise ValueError(f"Unknown format: {format}. Choose from: {', '.join(exporters)}")

    content = exporters[format](colors)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="utf-8")
    return output
