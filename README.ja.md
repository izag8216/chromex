<p align="center">
  <img src="docs/header.svg" alt="chromex - ドミナントカラーパレット抽出ツール" width="800">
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
  <a href="README.md">English</a> | <strong>日本語</strong>
</p>

---

画像からドミナントカラーパレットを抽出。色に名前をつける。コントラストをチェック。あらゆる形式にエクスポート。

chromex は **K-means クラスタリング**で画像からドミナントカラーを抽出し、CIEDE2000 知覚距離で **CSS カラーネーム**にマッチング、**WCAG 2.1 コントラストチェック**を実行、**CSS / Tailwind / JSON / SVG** にエクスポートする CLI ツールです。

## 特徴

- **カラー抽出** - K-means クラスタリングでドミナントカラーを発見
- **カラー命名** - CIEDE2000 知覚マッチングで 147 色の CSS カラーネームに対応
- **WCAG コントラストチェック** - アクセシビリティのための AA/AAA 準拠判定
- **マルチフォーマットエクスポート** - CSS 変数、Tailwind 設定、JSON、SVG スウォッチ
- **バッチ処理** - ディレクトリ全体からパレットを抽出
- **ターミナルネイティブ** - インラインスウォッチ付きリッチカラーテーブル出力

## クイックスタート

### インストール

```bash
pip install chromex
```

### カラー抽出

```bash
chromex extract photo.jpg
```

### フォーマットエクスポート

```bash
# CSS カスタムプロパティ
chromex extract photo.jpg --format css --output palette.css

# Tailwind 設定
chromex extract photo.jpg --format tailwind --output tailwind-colors.js

# JSON（パイプ対応）
chromex extract photo.jpg --json-output

# SVG スウォッチカード
chromex extract photo.jpg --format svg --output palette.svg
```

### バッチ処理

```bash
chromex batch ./images/ --count 3
```

### コントラストチェック

```bash
chromex extract photo.jpg --json-output > palette.json
chromex check palette.json --bg "#ffffff"
```

## 仕組み

1. **リサイズ** - パフォーマンスのため最大 200px に縮小
2. **クラスタリング** - ミニバッチ K-means でピクセルを N クラスタに分類
3. **命名** - 各クラスタ中心を CIEDE2000 で最近傍 CSS カラーネームにマッチング
4. **ランキング** - 出現割合で降順ソート
5. **エクスポート** - 選択したフォーマットで出力

## 対応フォーマット

| フォーマット | 出力 | ユースケース |
|-------------|------|-------------|
| JSON | 構造化データ | API、スクリプト、パイプ |
| CSS | `:root` 変数 | Web スタイルシート |
| Tailwind | JS モジュール | Tailwind CSS プロジェクト |
| SVG | スウォッチカード | デザインドキュメント |

## 開発

```bash
git clone https://github.com/izag8216/chromex.git
cd chromex

python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

pytest
ruff check src/ tests/
```

## ライセンス

MIT License - 詳細は [LICENSE](LICENSE) を参照。
