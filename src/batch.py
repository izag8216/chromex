"""Batch directory processing for multiple images."""

from __future__ import annotations

from pathlib import Path

from .extractor import ExtractedColor, extract_colors


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif", ".webp"}


def find_images(directory: Path) -> list[Path]:
    """Find all supported image files in a directory."""
    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    return sorted(
        p for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def batch_extract(
    directory: Path,
    count: int = 5,
) -> list[tuple[str, list[ExtractedColor]]]:
    """Extract palettes from all images in a directory.

    Args:
        directory: Directory containing images.
        count: Number of colors to extract per image.

    Returns:
        List of (filename, colors) tuples.
    """
    images = find_images(directory)
    if not images:
        raise FileNotFoundError(f"No supported images found in: {directory}")

    results: list[tuple[str, list[ExtractedColor]]] = []
    for img_path in images:
        try:
            colors = extract_colors(img_path, count=count)
            results.append((img_path.name, colors))
        except Exception:
            continue

    return results
