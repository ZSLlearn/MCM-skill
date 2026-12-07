#!/usr/bin/env python3
"""Render an HTML/CSS architecture figure to PDF + PNG for the MCM paper.

HTML is the **source**; the paper receives the exported PDF/PNG. This lane is
for high-density Our Work / system architecture diagrams that Mermaid cannot
lay out reliably (nested containers, formulas, feedback arrows, emphasis).

Example:
    python render_html.py --template architecture --palette mcm \
      --out <PROJECT_ROOT>/figures/figure1_our_work --formats pdf,png --overwrite

Pipeline:
    HTML + palette CSS -> headless Chrome/Edge print-to-PDF
    -> pdftoppm 300 DPI PNG (if requested)

Requires Chrome or Edge, and pdftoppm (MiKTeX/TeX Live) for PNG.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = TOOL_ROOT / "templates" / "schematic"
TEMPLATES = {"architecture": "architecture.html"}

try:
    from style_constants import PALETTE_PACKS
except ImportError:  # allow copying the script alone
    PALETTE_PACKS = {
        "mcm": {
            "input": "#56B4E9", "proposed": "#0072B2", "highlight": "#CC79A7",
            "improvement": "#009E73", "baseline": "#6B7280",
            "degradation": "#D55E00",
        }
    }

ROLE_CSS_VARS = {
    "input": "--c-input",
    "proposed": "--c-proposed",
    "highlight": "--c-result",
    "improvement": "--c-improvement",
    "baseline": "--c-baseline",
    "degradation": "--c-risk",
}


def _which_browser(explicit: str | None) -> str:
    if explicit:
        path = Path(explicit).expanduser()
        if path.is_file():
            return str(path)
        raise FileNotFoundError(f"浏览器不存在: {explicit}")
    candidates = [
        shutil.which("chrome"), shutil.which("google-chrome"),
        shutil.which("msedge"), shutil.which("microsoft-edge"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    raise FileNotFoundError("未找到 Chrome/Edge；请安装浏览器或传 --browser")


def _which_pdftoppm() -> str:
    path = shutil.which("pdftoppm")
    if path:
        return path
    # MiKTeX / TeX Live common Windows locations
    for root in (r"C:\Program Files\MiKTeX", r"C:\Users"):
        for candidate in Path(root).glob("**/pdftoppm.exe") if Path(root).exists() else []:
            return str(candidate)
    raise FileNotFoundError("未找到 pdftoppm；请安装 MiKTeX/TeX Live 或用 --formats pdf")


def _palette_css(palette: str) -> str:
    if palette not in PALETTE_PACKS:
        raise ValueError(f"未知配色组: {palette!r}; 可选 {sorted(PALETTE_PACKS)}")
    pack = PALETTE_PACKS[palette]
    declarations = []
    for role, css_var in ROLE_CSS_VARS.items():
        if role in pack:
            declarations.append(f"{css_var}:{pack[role]}")
    return "<style id=\"palette-override\">:root{" + ";".join(declarations) + "}</style>"


def _inject_palette(html: str, palette: str) -> str:
    override = _palette_css(palette)
    if "</head>" not in html:
        return override + html
    return html.replace("</head>", override + "\n</head>", 1)


def _resolve_source(args) -> Path:
    if args.input:
        source = Path(args.input).expanduser().resolve()
        if not source.is_file():
            raise FileNotFoundError(f"HTML 源文件不存在: {source}")
        return source
    if args.template:
        key = args.template
        if key not in TEMPLATES:
            raise ValueError(f"未知模板: {key}; 可选 {sorted(TEMPLATES)}")
        source = TEMPLATE_DIR / TEMPLATES[key]
        if not source.is_file():
            raise FileNotFoundError(f"模板不存在: {source}")
        return source
    raise ValueError("必须提供 --template 或 --input")


def _out_stem(args, source: Path) -> Path:
    if args.out:
        stem = Path(args.out).expanduser().resolve()
        if stem.suffix.lower() in {".html", ".pdf", ".png"}:
            stem = stem.with_suffix("")
        return stem
    return source.with_name(source.stem)


def _render_pdf(browser: str, html_path: Path, pdf_path: Path, timeout: int) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mcm-html-profile-") as profile:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            "--virtual-time-budget=1500",
            f"--user-data-dir={profile}",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0 or not pdf_path.is_file() or pdf_path.stat().st_size == 0:
        detail = (result.stderr or result.stdout or "").strip()[-2000:]
        raise RuntimeError(f"Chrome/Edge 导出 PDF 失败\n{detail}")


def _render_png(pdf_path: Path, png_path: Path) -> None:
    pdftoppm = _which_pdftoppm()
    prefix = png_path.with_suffix("")
    cmd = [pdftoppm, "-r", "300", "-png", str(pdf_path), str(prefix)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if result.returncode != 0:
        raise RuntimeError((result.stderr or result.stdout or "").strip()[-2000:])
    produced = sorted(prefix.parent.glob(prefix.name + "-*.png"))
    if not produced:
        raise RuntimeError(f"pdftoppm 未生成 PNG: {prefix.name}-*.png")
    os.replace(produced[0], png_path)
    for extra in produced[1:]:
        extra.unlink(missing_ok=True)
    try:
        from PIL import Image
        with Image.open(png_path) as image:
            image.save(png_path, dpi=(300, 300))
    except ImportError:
        print("WARN: Pillow 未安装，跳过 PNG DPI 元数据写入", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render HTML architecture figure to PDF/PNG.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--template", default="architecture", help=f"one of {sorted(TEMPLATES)}")
    group.add_argument("--input", help="custom .html source")
    parser.add_argument("--out", help="output stem, e.g. figures/figure1_our_work")
    parser.add_argument("--palette", default="mcm", help="mcm/nature/science/cell/ieee/okabe-ito/wong/general")
    parser.add_argument("--formats", default="pdf,png", help="comma-separated: pdf,png (default: pdf,png)")
    parser.add_argument("--browser", help="path to chrome.exe / msedge.exe")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--no-render", action="store_true", help="write the palette-injected .html only")
    parser.add_argument("--list-palettes", action="store_true")
    args = parser.parse_args()

    if args.list_palettes:
        for name in sorted(PALETTE_PACKS):
            print(name)
        return 0

    try:
        source = _resolve_source(args)
    except (ValueError, FileNotFoundError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    stem = _out_stem(args, source)
    html_out = stem.with_suffix(".html")
    if html_out.exists() and not args.overwrite and source.resolve() != html_out.resolve():
        print(f"FAIL: 输出已存在（加 --overwrite 覆盖）: {html_out}", file=sys.stderr)
        return 1

    html = _inject_palette(source.read_text(encoding="utf-8"), args.palette)
    stem.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() != html_out.resolve():
        html_out.write_text(html, encoding="utf-8")
    print(f"source: {html_out}")

    if args.no_render:
        return 0

    formats = [item.strip().lower() for item in args.formats.split(",") if item.strip()]
    if not formats or any(fmt not in {"pdf", "png"} for fmt in formats):
        print(f"FAIL: --formats 只支持 pdf,png: {args.formats}", file=sys.stderr)
        return 1

    pdf_path = stem.with_suffix(".pdf")
    png_path = stem.with_suffix(".png")
    for target in ([pdf_path] if "pdf" in formats else []) + ([png_path] if "png" in formats else []):
        if target.exists() and not args.overwrite:
            print(f"FAIL: 输出已存在（加 --overwrite 覆盖）: {target}", file=sys.stderr)
            return 1

    try:
        browser = _which_browser(args.browser)
        _render_pdf(browser, html_out, pdf_path, args.timeout)
        print(f"render: {pdf_path}")
        if "png" in formats:
            _render_png(pdf_path, png_path)
            print(f"render: {png_path}")
        if "pdf" not in formats:
            pdf_path.unlink(missing_ok=True)
    except (FileNotFoundError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
