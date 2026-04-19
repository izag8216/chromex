"""Tests for export formats."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.extractor import ExtractedColor
from src.exporters import export_css, export_json, export_svg, export_tailwind, export_to_file


@pytest.fixture
def sample_colors() -> list[ExtractedColor]:
    return [
        ExtractedColor.from_rgb(255, 0, 0, 40.0),
        ExtractedColor.from_rgb(0, 128, 0, 35.0),
        ExtractedColor.from_rgb(0, 0, 255, 25.0),
    ]


class TestExportJson:
    def test_valid_json(self, sample_colors: list[ExtractedColor]):
        output = export_json(sample_colors)
        data = json.loads(output)
        assert len(data) == 3

    def test_json_fields(self, sample_colors: list[ExtractedColor]):
        output = export_json(sample_colors)
        data = json.loads(output)
        item = data[0]
        assert "hex" in item
        assert "rgb" in item
        assert "name" in item
        assert "delta_e" in item
        assert "percentage" in item

    def test_hex_format_in_json(self, sample_colors: list[ExtractedColor]):
        output = export_json(sample_colors)
        data = json.loads(output)
        assert data[0]["hex"] == "#ff0000"


class TestExportCss:
    def test_css_format(self, sample_colors: list[ExtractedColor]):
        output = export_css(sample_colors)
        assert output.startswith(":root {")
        assert output.strip().endswith("}")
        assert "--color-1:" in output
        assert "--color-3:" in output

    def test_css_values(self, sample_colors: list[ExtractedColor]):
        output = export_css(sample_colors)
        assert "#ff0000" in output


class TestExportTailwind:
    def test_tailwind_format(self, sample_colors: list[ExtractedColor]):
        output = export_tailwind(sample_colors)
        assert "module.exports" in output
        assert "theme:" in output
        assert "colors:" in output

    def test_tailwind_values(self, sample_colors: list[ExtractedColor]):
        output = export_tailwind(sample_colors)
        assert '"palette-1"' in output


class TestExportSvg:
    def test_svg_structure(self, sample_colors: list[ExtractedColor]):
        output = export_svg(sample_colors)
        assert "<svg" in output
        assert "</svg>" in output
        assert 'xmlns="http://www.w3.org/2000/svg"' in output

    def test_svg_rects(self, sample_colors: list[ExtractedColor]):
        output = export_svg(sample_colors)
        assert output.count("<rect") == 3
        assert "#ff0000" in output

    def test_svg_text_labels(self, sample_colors: list[ExtractedColor]):
        output = export_svg(sample_colors)
        assert output.count("<text") >= 3


class TestExportToFile:
    def test_json_file(self, sample_colors: list[ExtractedColor], tmp_path: Path):
        out = export_to_file(sample_colors, "json", tmp_path / "p.json")
        assert out.exists()
        data = json.loads(out.read_text())
        assert len(data) == 3

    def test_css_file(self, sample_colors: list[ExtractedColor], tmp_path: Path):
        out = export_to_file(sample_colors, "css", tmp_path / "p.css")
        assert out.exists()
        content = out.read_text()
        assert ":root" in content

    def test_invalid_format(self, sample_colors: list[ExtractedColor], tmp_path: Path):
        with pytest.raises(ValueError, match="Unknown format"):
            export_to_file(sample_colors, "xml", tmp_path / "p.xml")

    def test_creates_parent_dirs(self, sample_colors: list[ExtractedColor], tmp_path: Path):
        out = export_to_file(sample_colors, "json", tmp_path / "sub" / "dir" / "p.json")
        assert out.exists()
