<p align="center">
  <img src="docs/header.svg" alt="chromex - Dominant Color Palette Extractor" width="800">
</p>

<p align="center">
  <a href="https://github.com/izag8216/chromex/blob/main/LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="License">
  </a>
  <a href="https://www.python.org/">
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  </a>
  <a href="https://github.com/izag8216/chromex/actions">
    <img src="https://img.shields.io/badge/CI-passing-brightgreen?style=flat-square" alt="CI">
  </a>
  <a href="https://pypi.org/project/chromex/">
    <img src="https://img.shields.io/badge/PyPI-0.1.0-orange?style=flat-square" alt="PyPI">
  </a>
</p>

<p align="center">
  <strong>English</strong> | <a href="README.ja.md">日本語</a>
</p>

---

Extract dominant color palettes from any image. Name colors. Check contrast. Export everywhere.

chromex is a CLI tool that uses **k-means clustering** to pull the dominant colors out of images, matches them to **CSS named colors** using CIEDE2000 perceptual distance, runs **WCAG 2.1 contrast checks**, and exports to **CSS / Tailwind / JSON / SVG**.

## Features

- **Color Extraction** - K-means clustering finds dominant colors in any image
- **Color Naming** - CIEDE2000 perceptual matching to 147 CSS named colors
- **WCAG Contrast Checking** - AA/AAA compliance for accessibility
- **Multi-format Export** - CSS variables, Tailwind config, JSON, SVG swatches
- **Batch Processing** - Extract palettes from entire directories
- **Terminal-native** - Rich color table output with inline swatches

## Quick Start

### Install

```bash
pip install chromex
```

### Extract Colors

```bash
chromex extract photo.jpg
```

Output:

```
┌──────────────────────────────────────────────────┐
│              Color Palette: photo.jpg             │
├───┬──────────┬──────────┬───────────┬────────────┤
│ # │ Swatch   │ Hex      │ Name      │ %          │
├───┼──────────┼──────────┼───────────┼────────────┤
│ 1 │ ██       │ #3a6b35  │ forestgreen │ 38.2%   │
│ 2 │ ██       │ #87ceeb  │ skyblue   │ 27.1%     │
│ 3 │ ██       │ #f5f5dc  │ beige     │ 18.5%     │
│ 4 │ ██       │ #8b4513  │ saddlebrown│ 10.8%    │
│ 5 │ ██       │ #2f4f4f  │ darkslategray│ 5.4%  │
└───┴──────────┴──────────┴───────────┴────────────┘
```

### Export to Formats

```bash
# CSS custom properties
chromex extract photo.jpg --format css --output palette.css

# Tailwind config
chromex extract photo.jpg --format tailwind --output tailwind-colors.js

# JSON (pipe-friendly)
chromex extract photo.jpg --json-output

# SVG swatch card
chromex extract photo.jpg --format svg --output palette.svg
```

### Batch Processing

```bash
chromex batch ./images/ --count 3
```

### Contrast Checking

```bash
# First export a palette, then check it
chromex extract photo.jpg --json-output > palette.json
chromex check palette.json --bg "#ffffff"
```

## Usage

```
Usage: chromex [OPTIONS] COMMAND [ARGS]...

  chromex - Dominant color palette extractor from images.

Commands:
  extract  Extract dominant colors from an image
  batch    Extract palettes from all images in a directory
  check    Check WCAG contrast ratios for a palette JSON file

Options:
  --version  Show version and exit
  --help     Show this message and exit
```

### extract

```
Usage: chromex extract [OPTIONS] IMAGE

  Extract dominant colors from an image.

Options:
  -n, --count INTEGER     Number of colors to extract (default: 5)
  -f, --format [json|css|tailwind|svg]  Export format
  -o, --output PATH       Output file path
  --json-output           Output as JSON to stdout
```

### batch

```
Usage: chromex batch [OPTIONS] DIRECTORY

  Extract palettes from all images in a directory.

Options:
  -n, --count INTEGER     Number of colors per image (default: 5)
  -f, --format [json|css|tailwind|svg]  Combined export format
  -o, --output PATH       Output file path
```

### check

```
Usage: chromex check [OPTIONS] PALETTE_FILE

  Check WCAG contrast ratios for a palette JSON file.

Options:
  --bg TEXT  Background color for contrast check (default: #ffffff)
```

## How It Works

1. **Resize** - Image is resized to max 200px for performance
2. **Cluster** - Mini-batch K-means groups pixels into N clusters
3. **Name** - Each cluster center is matched to nearest CSS named color via CIEDE2000
4. **Rank** - Colors sorted by dominance percentage
5. **Export** - Output in your preferred format

## Supported Formats

| Format | Output | Use Case |
|--------|--------|----------|
| JSON | Structured data | APIs, scripts, piping |
| CSS | `:root` variables | Web stylesheets |
| Tailwind | JS module | Tailwind CSS projects |
| SVG | Swatch card | Design documentation |

## Development

```bash
# Clone
git clone https://github.com/izag8216/chromex.git
cd chromex

# Setup
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Test
pytest

# Lint
ruff check src/ tests/
```

## License

MIT License - see [LICENSE](LICENSE) for details.
