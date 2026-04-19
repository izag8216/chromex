"""Tests for color extraction module."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from src.extractor import ExtractedColor, extract_colors


@pytest.fixture
def red_image(tmp_path: Path) -> Path:
    """Create a solid red test image."""
    img = Image.new("RGB", (100, 100), (255, 0, 0))
    path = tmp_path / "red.png"
    img.save(path)
    return path


@pytest.fixture
def gradient_image(tmp_path: Path) -> Path:
    """Create a gradient image with multiple colors."""
    arr = np.zeros((100, 100, 3), dtype=np.uint8)
    arr[:, :33] = [255, 0, 0]      # red
    arr[:, 33:66] = [0, 255, 0]    # green
    arr[:, 66:] = [0, 0, 255]      # blue
    img = Image.fromarray(arr)
    path = tmp_path / "gradient.png"
    img.save(path)
    return path


@pytest.fixture
def small_image(tmp_path: Path) -> Path:
    """Create a tiny 2x2 image."""
    img = Image.new("RGB", (2, 2))
    img.putpixel((0, 0), (255, 0, 0))
    img.putpixel((0, 1), (0, 255, 0))
    img.putpixel((1, 0), (0, 0, 255))
    img.putpixel((1, 1), (255, 255, 255))
    path = tmp_path / "tiny.png"
    img.save(path)
    return path


class TestExtractedColor:
    def test_from_rgb(self):
        c = ExtractedColor.from_rgb(255, 128, 0, 33.3)
        assert c.hex_value == "#ff8000"
        assert c.rgb == (255, 128, 0)
        assert c.percentage == 33.3

    def test_hex_format(self):
        c = ExtractedColor.from_rgb(0, 0, 0, 100.0)
        assert c.hex_value == "#000000"

    def test_hex_format_white(self):
        c = ExtractedColor.from_rgb(255, 255, 255, 100.0)
        assert c.hex_value == "#ffffff"


class TestExtractColors:
    def test_solid_red(self, red_image: Path):
        colors = extract_colors(red_image, count=3)
        assert len(colors) == 3
        dominant = colors[0]
        assert dominant.rgb[0] > 200  # high red channel
        assert dominant.rgb[1] < 50   # low green
        assert dominant.rgb[2] < 50   # low blue

    def test_color_count(self, gradient_image: Path):
        colors = extract_colors(gradient_image, count=5)
        assert len(colors) == 5

    def test_percentages_sum_to_100(self, gradient_image: Path):
        colors = extract_colors(gradient_image, count=3)
        total = sum(c.percentage for c in colors)
        assert abs(total - 100.0) < 1.0

    def test_sorted_by_dominance(self, gradient_image: Path):
        colors = extract_colors(gradient_image, count=3)
        for i in range(len(colors) - 1):
            assert colors[i].percentage >= colors[i + 1].percentage

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            extract_colors(Path("/nonexistent/image.png"))

    def test_invalid_count(self, red_image: Path):
        with pytest.raises(ValueError):
            extract_colors(red_image, count=0)

    def test_small_image(self, small_image: Path):
        colors = extract_colors(small_image, count=2)
        assert len(colors) == 2

    def test_corrupt_image(self, tmp_path: Path):
        bad_file = tmp_path / "corrupt.png"
        bad_file.write_bytes(b"not an image")
        with pytest.raises(ValueError, match="Cannot open image"):
            extract_colors(bad_file)
