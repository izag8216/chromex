"""WCAG 2.1 contrast ratio calculations."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ContrastResult:
    """Contrast ratio result with WCAG compliance info."""

    foreground: str
    background: str
    ratio: float
    aa_normal: bool
    aa_large: bool
    aaa_normal: bool
    aaa_large: bool

    @property
    def level(self) -> str:
        """Highest WCAG level passed."""
        if self.aaa_normal:
            return "AAA"
        if self.aa_normal:
            return "AA"
        if self.aa_large:
            return "AA Large"
        return "Fail"


def _relative_luminance(r: int, g: int, b: int) -> float:
    """Calculate relative luminance per WCAG 2.1 spec."""
    def linearize(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def _parse_hex(hex_str: str) -> tuple[int, int, int]:
    """Parse a hex color string to RGB tuple."""
    h = hex_str.lstrip("#")
    if len(h) == 3:
        h = h[0] * 2 + h[1] * 2 + h[2] * 2
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def contrast_ratio(fg_hex: str, bg_hex: str) -> ContrastResult:
    """Calculate WCAG contrast ratio between two colors.

    Args:
        fg_hex: Foreground color hex string (e.g., '#ffffff').
        bg_hex: Background color hex string (e.g., '#000000').

    Returns:
        ContrastResult with ratio and WCAG compliance flags.
    """
    fg_r, fg_g, fg_b = _parse_hex(fg_hex)
    bg_r, bg_g, bg_b = _parse_hex(bg_hex)

    l1 = _relative_luminance(fg_r, fg_g, fg_b)
    l2 = _relative_luminance(bg_r, bg_g, bg_b)

    lighter = max(l1, l2)
    darker = min(l1, l2)
    ratio = (lighter + 0.05) / (darker + 0.05)

    return ContrastResult(
        foreground=fg_hex,
        background=bg_hex,
        ratio=round(ratio, 2),
        aa_normal=ratio >= 4.5,
        aa_large=ratio >= 3.0,
        aaa_normal=ratio >= 7.0,
        aaa_large=ratio >= 4.5,
    )


def check_palette(
    palette_hexes: list[str],
    background: str = "#ffffff",
) -> list[ContrastResult]:
    """Check all palette colors against a background.

    Args:
        palette_hexes: List of foreground hex colors.
        background: Background hex color to check against.

    Returns:
        List of ContrastResult, one per palette color.
    """
    return [contrast_ratio(c, background) for c in palette_hexes]
