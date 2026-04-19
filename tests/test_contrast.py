"""Tests for WCAG contrast ratio calculations."""

from __future__ import annotations

from src.contrast import check_palette, contrast_ratio


class TestContrastRatio:
    def test_black_on_white(self):
        result = contrast_ratio("#000000", "#ffffff")
        assert result.ratio == 21.0
        assert result.aa_normal is True
        assert result.aaa_normal is True

    def test_white_on_black(self):
        result = contrast_ratio("#ffffff", "#000000")
        assert result.ratio == 21.0

    def test_same_color(self):
        result = contrast_ratio("#ff0000", "#ff0000")
        assert result.ratio == 1.0
        assert result.aa_normal is False
        assert result.aa_large is False

    def test_mid_gray_on_white(self):
        result = contrast_ratio("#808080", "#ffffff")
        assert 3.5 < result.ratio < 5.0
        assert result.aa_large is True

    def test_light_gray_on_white_fails_aa(self):
        result = contrast_ratio("#cccccc", "#ffffff")
        assert result.ratio < 4.5
        assert result.aa_normal is False

    def test_level_property(self):
        assert contrast_ratio("#000000", "#ffffff").level == "AAA"
        assert contrast_ratio("#767676", "#ffffff").level == "AA"
        assert contrast_ratio("#cccccc", "#ffffff").level == "Fail"

    def test_shorthand_hex(self):
        result = contrast_ratio("#000", "#fff")
        assert result.ratio == 21.0


class TestCheckPalette:
    def test_multiple_colors(self):
        palette = ["#000000", "#ff0000", "#0000ff"]
        results = check_palette(palette, background="#ffffff")
        assert len(results) == 3
        assert results[0].aa_normal is True  # black on white

    def test_failing_palette(self):
        palette = ["#cccccc", "#dddddd"]
        results = check_palette(palette, background="#ffffff")
        assert all(not r.aa_normal for r in results)

    def test_custom_background(self):
        results = check_palette(["#ffffff"], background="#000000")
        assert results[0].ratio == 21.0
