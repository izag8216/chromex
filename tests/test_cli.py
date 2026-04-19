"""Tests for CLI commands."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from click.testing import CliRunner
from PIL import Image

from src.cli import main


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def test_image(tmp_path: Path) -> Path:
    arr = np.zeros((100, 100, 3), dtype=np.uint8)
    arr[:, :50] = [200, 50, 50]
    arr[:, 50:] = [50, 50, 200]
    img = Image.fromarray(arr)
    path = tmp_path / "test.png"
    img.save(path)
    return path


@pytest.fixture
def palette_json(tmp_path: Path, test_image: Path) -> Path:
    """Create a palette JSON file for `check` command tests."""
    palette = [
        {"hex": "#000000", "rgb": [0, 0, 0], "name": "black", "delta_e": 0.0, "percentage": 50.0},
        {"hex": "#ff0000", "rgb": [255, 0, 0], "name": "red", "delta_e": 0.0, "percentage": 50.0},
    ]
    path = tmp_path / "palette.json"
    path.write_text(json.dumps(palette))
    return path


class TestExtractCommand:
    def test_basic_extract(self, runner: CliRunner, test_image: Path):
        result = runner.invoke(main, ["extract", str(test_image)])
        assert result.exit_code == 0
        assert "#" in result.output

    def test_json_output(self, runner: CliRunner, test_image: Path):
        result = runner.invoke(main, ["extract", str(test_image), "--json-output"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert isinstance(data, list)
        assert len(data) > 0

    def test_custom_count(self, runner: CliRunner, test_image: Path):
        result = runner.invoke(main, ["extract", str(test_image), "-n", "3", "--json-output"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert len(data) == 3

    def test_export_json(self, runner: CliRunner, test_image: Path, tmp_path: Path):
        out = tmp_path / "out.json"
        result = runner.invoke(main, ["extract", str(test_image), "-f", "json", "-o", str(out)])
        assert result.exit_code == 0
        assert out.exists()

    def test_export_css(self, runner: CliRunner, test_image: Path, tmp_path: Path):
        out = tmp_path / "out.css"
        result = runner.invoke(main, ["extract", str(test_image), "-f", "css", "-o", str(out)])
        assert result.exit_code == 0
        content = out.read_text()
        assert ":root" in content

    def test_export_svg(self, runner: CliRunner, test_image: Path, tmp_path: Path):
        out = tmp_path / "out.svg"
        result = runner.invoke(main, ["extract", str(test_image), "-f", "svg", "-o", str(out)])
        assert result.exit_code == 0
        assert "<svg" in out.read_text()

    def test_export_tailwind(self, runner: CliRunner, test_image: Path, tmp_path: Path):
        out = tmp_path / "tw.js"
        result = runner.invoke(main, ["extract", str(test_image), "-f", "tailwind", "-o", str(out)])
        assert result.exit_code == 0
        assert "module.exports" in out.read_text()

    def test_nonexistent_file(self, runner: CliRunner):
        result = runner.invoke(main, ["extract", "/no/such/file.png"])
        assert result.exit_code != 0

    def test_version(self, runner: CliRunner):
        result = runner.invoke(main, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output


class TestBatchCommand:
    def test_batch_directory(self, runner: CliRunner, tmp_path: Path):
        for color, name in [((255, 0, 0), "a.png"), ((0, 255, 0), "b.png")]:
            Image.new("RGB", (100, 100), color).save(tmp_path / name)

        result = runner.invoke(main, ["batch", str(tmp_path)])
        assert result.exit_code == 0
        assert "a.png" in result.output
        assert "b.png" in result.output

    def test_batch_empty_dir(self, runner: CliRunner, tmp_path: Path):
        result = runner.invoke(main, ["batch", str(tmp_path)])
        assert result.exit_code != 0


class TestCheckCommand:
    def test_check_palette(self, runner: CliRunner, palette_json: Path):
        result = runner.invoke(main, ["check", str(palette_json)])
        assert result.exit_code == 0
        assert "PASS" in result.output or "FAIL" in result.output

    def test_check_with_bg(self, runner: CliRunner, palette_json: Path):
        result = runner.invoke(main, ["check", str(palette_json), "--bg", "#000000"])
        assert result.exit_code == 0

    def test_check_invalid_json(self, runner: CliRunner, tmp_path: Path):
        bad = tmp_path / "bad.json"
        bad.write_text("not json")
        result = runner.invoke(main, ["check", str(bad)])
        assert result.exit_code != 0
