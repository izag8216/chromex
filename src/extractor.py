"""K-means color extraction from images."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image
from sklearn.cluster import MiniBatchKMeans


@dataclass(frozen=True)
class ExtractedColor:
    """A single extracted color with metadata."""

    hex_value: str
    rgb: tuple[int, int, int]
    percentage: float

    @classmethod
    def from_rgb(cls, r: int, g: int, b: int, percentage: float) -> ExtractedColor:
        return cls(
            hex_value=f"#{r:02x}{g:02x}{b:02x}",
            rgb=(r, g, b),
            percentage=round(percentage, 1),
        )


def _load_and_prepare(path: Path, max_size: int = 200) -> np.ndarray:
    """Load image and convert to numpy array of pixels."""
    img = Image.open(path).convert("RGB")
    img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    return np.array(img).reshape(-1, 3).astype(np.float64)


def extract_colors(
    path: Path,
    count: int = 5,
    max_size: int = 200,
) -> list[ExtractedColor]:
    """Extract dominant colors from an image using k-means clustering.

    Args:
        path: Path to the image file.
        count: Number of colors to extract.
        max_size: Maximum dimension for resize before clustering.

    Returns:
        List of ExtractedColor sorted by dominance (descending).

    Raises:
        FileNotFoundError: If the image file does not exist.
        ValueError: If the image cannot be opened or count < 1.
    """
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")
    if count < 1:
        raise ValueError(f"Count must be >= 1, got {count}")

    try:
        pixels = _load_and_prepare(path, max_size)
    except Exception as e:
        raise ValueError(f"Cannot open image: {path}: {e}") from e

    if len(pixels) < count:
        count = len(pixels)

    kmeans = MiniBatchKMeans(
        n_clusters=count,
        random_state=42,
        batch_size=min(1024, len(pixels)),
        n_init="auto",
    )
    labels = kmeans.fit_predict(pixels)

    counts = np.bincount(labels, minlength=count)
    total = counts.sum()

    colors: list[ExtractedColor] = []
    for i, center in enumerate(kmeans.cluster_centers_):
        r, g, b = np.clip(center, 0, 255).astype(int)
        percentage = (counts[i] / total) * 100
        colors.append(ExtractedColor.from_rgb(int(r), int(g), int(b), float(percentage)))

    colors.sort(key=lambda c: c.percentage, reverse=True)
    return colors
