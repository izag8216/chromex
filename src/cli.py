"""CLI entry point for chromex."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from . import __version__
from .batch import batch_extract
from .contrast import check_palette, contrast_ratio
from .exporters import export_json, export_to_file
from .extractor import extract_colors
from .color_names import name_color

console = Console()


def _display_colors(colors, title: str = "Color Palette") -> None:
    """Display extracted colors as a rich table with swatches."""
    table = Table(title=title, show_lines=False)
    table.add_column("#", style="dim", width=3)
    table.add_column("Swatch", width=8)
    table.add_column("Hex", style="bold")
    table.add_column("RGB")
    table.add_column("Name")
    table.add_column("Delta-E", justify="right")
    table.add_column("%", justify="right")

    for i, c in enumerate(colors, 1):
        name, de = name_color(*c.rgb)
        swatch = f"[on {c.hex_value}]  [/]"
        table.add_row(
            str(i),
            swatch,
            c.hex_value,
            str(c.rgb),
            name,
            f"{de:.1f}",
            f"{c.percentage:.1f}%",
        )

    console.print(table)


@click.group()
@click.version_option(version=__version__)
def main() -> None:
    """chromex - Dominant color palette extractor from images."""


@main.command()
@click.argument("image", type=click.Path(exists=True, path_type=Path))
@click.option("-n", "--count", default=5, help="Number of colors to extract.")
@click.option("-f", "--format", "fmt", default=None,
              type=click.Choice(["json", "css", "tailwind", "svg"]),
              help="Export format (default: display only).")
@click.option("-o", "--output", type=click.Path(path_type=Path), default=None,
              help="Output file path (used with --format).")
@click.option("--json-output", "as_json", is_flag=True, help="Output as JSON to stdout.")
def extract(image: Path, count: int, fmt: str | None, output: Path | None, as_json: bool) -> None:
    """Extract dominant colors from an image."""
    try:
        colors = extract_colors(image, count=count)
    except (FileNotFoundError, ValueError) as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)

    if as_json:
        console.print(export_json(colors))
        return

    if fmt:
        out_path = output or Path(f"palette.{fmt}")
        export_to_file(colors, fmt, out_path)
        console.print(f"[green]Exported to[/green] {out_path}")
        return

    _display_colors(colors, title=str(image.name))


@main.command()
@click.argument("directory", type=click.Path(exists=True, path_type=Path))
@click.option("-n", "--count", default=5, help="Number of colors per image.")
@click.option("-f", "--format", "fmt", default=None,
              type=click.Choice(["json", "css", "tailwind", "svg"]),
              help="Export format for combined output.")
@click.option("-o", "--output", type=click.Path(path_type=Path), default=None,
              help="Output file path.")
def batch(directory: Path, count: int, fmt: str | None, output: Path | None) -> None:
    """Extract palettes from all images in a directory."""
    try:
        results = batch_extract(directory, count=count)
    except (NotADirectoryError, FileNotFoundError) as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)

    if not results:
        console.print("[yellow]No images processed.[/yellow]")
        return

    for filename, colors in results:
        _display_colors(colors, title=filename)

    if fmt:
        all_colors = []
        for _, colors in results:
            all_colors.extend(colors)

        out_path = output or Path(f"batch-palette.{fmt}")
        export_to_file(all_colors, fmt, out_path)
        console.print(f"\n[green]Combined palette exported to[/green] {out_path}")


@main.command()
@click.argument("palette_file", type=click.Path(exists=True, path_type=Path))
@click.option("--bg", default="#ffffff", help="Background color for contrast check.")
def check(palette_file: Path, bg: str) -> None:
    """Check WCAG contrast ratios for a palette JSON file."""
    try:
        data = json.loads(palette_file.read_text())
    except (json.JSONDecodeError, OSError) as e:
        console.print(f"[red]Error:[/red] Cannot read palette: {e}")
        sys.exit(1)

    hexes = [item["hex"] for item in data]
    results = check_palette(hexes, background=bg)

    table = Table(title=f"WCAG Contrast Check (vs {bg})")
    table.add_column("Color", style="bold")
    table.add_column("Ratio", justify="right")
    table.add_column("AA Normal")
    table.add_column("AA Large")
    table.add_column("AAA Normal")
    table.add_column("AAA Large")
    table.add_column("Level")

    for item, result in zip(data, results):
        def _mark(passed: bool) -> str:
            return "[green]PASS[/green]" if passed else "[red]FAIL[/red]"

        table.add_row(
            item["hex"],
            f"{result.ratio:.2f}",
            _mark(result.aa_normal),
            _mark(result.aa_large),
            _mark(result.aaa_normal),
            _mark(result.aaa_large),
            result.level,
        )

    console.print(table)
