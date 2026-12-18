#!/usr/bin/env python3
"""Render MCM/ICM schematic templates with Mermaid.

Templates:
    our_work_framework, data_pipeline, algorithm_architecture,
    mechanism_feedback, decision_flow

Examples:
    python render_mermaid.py --template our_work --out <PROJECT_ROOT>/figures/figure1_our_work
    python render_mermaid.py --template our_work --palette nature --out ...
    python render_mermaid.py --input my_flow.mmd --out <PROJECT_ROOT>/figures/figure1_our_work
    python render_mermaid.py --template our_work --check
    python render_mermaid.py --list
    python render_mermaid.py --list-palettes

Rendering uses ``@mermaid-js/mermaid-cli`` through npx. The source ``.mmd`` is
copied next to the output so the figure stays reproducible. PNG is written with
300 DPI metadata; SVG is the editable vector source for paper production.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TOOL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = TOOL_ROOT / "templates" / "schematic"
CONFIG_PATH = TEMPLATE_DIR / "mermaid-config.json"

try:
    from style_constants import PALETTE_PACKS
except ImportError:  # 允许作为独立脚本复制后使用
    PALETTE_PACKS = {
        "mcm": {
            "proposed": "#0072B2", "comparison": "#E69F00",
            "improvement": "#009E73", "degradation": "#D55E00",
            "baseline": "#6B7280", "highlight": "#CC79A7",
            "input": "#56B4E9", "text": "#222222", "background": "#FFFFFF",
        }
    }

TEMPLATES = {
    "our_work": "our_work_framework.mmd",
    "our_work_framework": "our_work_framework.mmd",
    "data_pipeline": "data_pipeline.mmd",
    "algorithm_architecture": "algorithm_architecture.mmd",
    "mechanism_feedback": "mechanism_feedback.mmd",
    "decision_flow": "decision_flow.mmd",
}

CJK_RE = re.compile(r"[㐀-鿿豈-﫿＀-￯]")
CLASSDEF_RE = re.compile(
    r"classDef\s+(\w+)\s+fill:[^,\n]+,\s*stroke:[^,\n]+,\s*color:[^,\n]+"
)


def _text_on(hex_color: str) -> str:
    value = hex_color.lstrip("#")
    if len(value) != 6:
        return "#222222"
    r, g, b = (int(value[i:i + 2], 16) / 255 for i in (0, 2, 4))
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return "#FFFFFF" if luminance < 0.52 else "#222222"


def apply_palette(text: str, palette: str) -> str:
    """把模板里的 classDef 颜色替换成当前配色组的角色色。"""
    if palette not in PALETTE_PACKS:
        raise ValueError(f"未知配色组: {palette!r}; 可选 {sorted(PALETTE_PACKS)}")
    pack = PALETTE_PACKS[palette]
    aliases = {
        "result": "highlight",
        "decision": "highlight",
        "validation": "improvement",
        "risk": "degradation",
    }

    def replace(match: re.Match) -> str:
        role = match.group(1)
        color_role = aliases.get(role, role)
        if color_role not in pack:
            return match.group(0)
        fill = pack[color_role]
        return f"classDef {role} fill:{fill},stroke:#222222,color:{_text_on(fill)}"

    return CLASSDEF_RE.sub(replace, text)


def check_source(text: str) -> list[tuple[str, str]]:
    """Lightweight MCM/Mermaid safety checks. Returns (severity, message)."""
    issues: list[tuple[str, str]] = []
    if not re.search(r"^\s*(flowchart|graph)\b", text, flags=re.M):
        issues.append(("FAIL", "缺少 flowchart/graph 声明"))
    if CJK_RE.search(text):
        issues.append(("FAIL", "图内出现中文；美赛图必须全英文"))
    if re.search(r"^\s*subgraph\b", text, flags=re.M) and re.search(
        r"^\s*direction\b", text, flags=re.M
    ):
        issues.append(("WARN", "subgraph 内出现 direction；部分渲染器会静默失败，建议删除"))
    if not re.search(r"classDef\s+\w+", text):
        issues.append(("WARN", "没有 classDef；建议用 input/proposed/result/validation/decision 语义色"))
    elif not re.search(r"classDef\s+(input|proposed|result|validation|decision|baseline|comparison|risk)\b", text):
        issues.append(("WARN", "classDef 未使用固定语义角色；请对照 semantic_colors.md"))
    # Node IDs must be ASCII; detect common accidental non-ASCII IDs.
    for line in text.splitlines():
        stripped = line.strip()
        match = re.match(r"([^\s\[\]{}()]+)\s*\[", stripped)
        if match and not re.match(r"^[A-Za-z0-9_]+$", match.group(1)):
            issues.append(("WARN", f"节点 ID 可能不是纯 ASCII: {match.group(1)}"))
            break
    return issues


def _npx_command() -> list[str]:
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if npx is None:
        raise RuntimeError("未找到 npx；请安装 Node.js 后重试，或使用 --no-render 只输出 .mmd")
    if os.name == "nt":
        return ["cmd", "/c", npx]
    return [npx]


def _resolve_source(args) -> tuple[Path, str]:
    if args.input:
        source = Path(args.input).expanduser().resolve()
        if not source.is_file():
            raise FileNotFoundError(f"Mermaid 源文件不存在: {source}")
        return source, source.stem
    if args.template:
        key = args.template if args.template in TEMPLATES else args.template
        if key not in TEMPLATES:
            raise ValueError(f"未知模板: {args.template}; 可选 {sorted(TEMPLATES)}")
        source = TEMPLATE_DIR / TEMPLATES[key]
        if not source.is_file():
            raise FileNotFoundError(f"模板不存在: {source}")
        return source, args.template
    raise ValueError("必须提供 --template 或 --input")


def _out_stem(args, source: Path) -> Path:
    if args.out:
        stem = Path(args.out).expanduser().resolve()
        if stem.suffix.lower() in {".svg", ".png", ".pdf", ".mmd"}:
            stem = stem.with_suffix("")
        return stem
    return source.with_name(source.stem)


def _render_one(npx: list[str], source: Path, target: Path, fmt: str,
                size: int, scale: float, timeout: int) -> bool:
    target.parent.mkdir(parents=True, exist_ok=True)
    cmd = npx + [
        "-y", "@mermaid-js/mermaid-cli",
        "-i", str(source),
        "-o", str(target),
        "-c", str(CONFIG_PATH),
        "-b", "white",
        "--size", str(size),
    ]
    if scale != 1:
        cmd += ["-s", str(scale)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        err = (result.stderr or result.stdout or "").strip()
        print(f"FAIL: Mermaid {fmt} 渲染失败\n{err[-2000:]}", file=sys.stderr)
        return False
    if not target.is_file() or target.stat().st_size == 0:
        print(f"FAIL: Mermaid {fmt} 输出不存在或为空: {target}", file=sys.stderr)
        return False
    return True


def _set_png_dpi(path: Path, dpi: int = 300) -> None:
    try:
        from PIL import Image
    except ImportError:
        print("WARN: Pillow 未安装，跳过 PNG DPI 写入", file=sys.stderr)
        return
    with Image.open(path) as image:
        image.save(path, dpi=(dpi, dpi))


def main() -> int:
    parser = argparse.ArgumentParser(description="Render MCM-style Mermaid schematics.")
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument("--template", help=f"one of {sorted(TEMPLATES)}")
    source_group.add_argument("--input", help="custom .mmd source")
    parser.add_argument("--out", help="output stem, e.g. figures/figure1_our_work")
    parser.add_argument("--palette", default="mcm",
                        help="palette pack: mcm/nature/science/cell/ieee/okabe-ito/wong/general")
    parser.add_argument("--formats", default="svg,png",
                        help="comma-separated: svg,png,pdf (default: svg,png)")
    parser.add_argument("--size", type=int, default=1770,
                        help="max output dimension in px (default 1770 = 5.9 in @ 300 DPI)")
    parser.add_argument("--scale", type=float, default=1.0,
                        help="Puppeteer scale factor (default 1.0)")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--no-render", action="store_true", help="copy .mmd only")
    parser.add_argument("--check", action="store_true", help="validate source only")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--list-palettes", action="store_true")
    args = parser.parse_args()

    if args.list:
        for name in sorted(TEMPLATES):
            print(name)
        return 0

    if args.list_palettes:
        for name in sorted(PALETTE_PACKS):
            print(name)
        return 0

    try:
        source, _ = _resolve_source(args)
    except (ValueError, FileNotFoundError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    text = source.read_text(encoding="utf-8")
    try:
        text = apply_palette(text, args.palette)
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    issues = check_source(text)
    for severity, message in issues:
        print(f"{severity}: {message}")
    if args.check:
        return 1 if any(severity == "FAIL" for severity, _ in issues) else 0

    if args.no_render:
        stem = _out_stem(args, source)
        stem.parent.mkdir(parents=True, exist_ok=True)
        stem.with_suffix(".mmd").write_text(text, encoding="utf-8")
        print(f"source: {stem.with_suffix('.mmd')}")
        return 0

    formats = [item.strip().lower() for item in args.formats.split(",") if item.strip()]
    bad = [fmt for fmt in formats if fmt not in {"svg", "png", "pdf"}]
    if bad:
        print(f"FAIL: 不支持的格式 {bad}", file=sys.stderr)
        return 1

    stem = _out_stem(args, source)
    if stem.with_suffix(".svg").exists() and not args.overwrite:
        print(f"FAIL: 输出已存在（加 --overwrite 覆盖）: {stem.with_suffix('.svg')}", file=sys.stderr)
        return 1

    try:
        npx = _npx_command()
    except RuntimeError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    stem.parent.mkdir(parents=True, exist_ok=True)
    target_source = stem.with_suffix(".mmd")
    target_source.write_text(text, encoding="utf-8")
    print(f"source: {target_source}")

    ok = True
    for fmt in formats:
        target = stem.with_suffix(f".{fmt}")
        print(f"render: {fmt} -> {target}")
        if not _render_one(npx, target_source, target, fmt, args.size, args.scale, args.timeout):
            ok = False
            continue
        if fmt == "png":
            _set_png_dpi(target)
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
