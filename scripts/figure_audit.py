"""图表审计：检查目录中图表文件的完整性与基本质量。

用法:
    python figure_audit.py <figures_dir> [--questions q1 q2 ...] [--strict]

子问题命名:
    - 美赛规范（与 编程手说明.md 一致）：文件名一律英文，多问项目用 q1/q2/q3...
      （如 q1_xxx.png）；单问项目或总览图用 figureN_*.png
    - 兼容识别：旧国赛命名 问题1/问题2、问题一/问题二 仍能参与覆盖判定，
      但会输出 WARN 提示改名（美赛交付物文件名禁止中文）
    - 单问项目：存在任意图（含 figure1.png 这类无标记名）即视为覆盖

规则:
    - 多问项目：每个 --questions 声明的子问题必须至少有一张带对应标记的图；
      图里出现未声明的 qN/问题N 标记 → 提示（可能属于其它子问题，需补传或改名）。
    - 默认只要求 PNG 非空；SVG 存在时文本检查降级为提示，不判 FAIL；不强制 SVG/PNG 配对。
    - 必须有一张 Our Work 总体框架图（figure1_our_work / overview / framework 等命名）；
      示意图（schematic/pipeline/architecture/mechanism/decision/flow_）需 SVG/PDF + PNG 成对。
    - 示意图源（.mmd / .html）必须同时有渲染产物（SVG/PDF/PNG）；只交源会给 WARN。
    - 建议提供 figure_plan.md（Figure 号 / 子问题 / claim / 面板角色 / 源数据）。
    - --strict 是**终稿质量门**：空文件、子问题覆盖缺失、示意图缺配对判 FAIL。
      Our Work 图 / figure_plan 是本 skill 约定，不是 COMAP 官方要求；默认只 WARN，
      只有显式加 --require-our-work / --require-plan 才升为 FAIL。
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

_CN_DIGITS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
              "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}

# Our Work 总体框架图（Figure 1）与示意图命名提示
OVERVIEW_HINTS = (
    "figure1_our_work", "figure1_", "fig1_", "our_work", "overview",
    "framework", "flow_overall_model", "fig1_our_work",
)
SCHEMATIC_HINTS = (
    "schematic", "pipeline", "architecture", "mechanism",
    "decision", "flow_",
)


def _question_index(s: str) -> int | None:
    """把子问题标识（q1 / 问题1 / 问题一 / 一）规整成数字；无法解析返回 None。"""
    digits = re.sub(r"[^0-9一二三四五六七八九十]", "", s or "")
    if not digits:
        return None
    if digits.isdigit():
        return int(digits)
    if digits in _CN_DIGITS:
        return _CN_DIGITS[digits]
    return None


def _file_indices(name: str) -> set[int]:
    """返回文件名中出现的子问题数字标记（qN 与 问题N/问题N中文 均计入）。"""
    idxs: set[int] = set()
    for m in re.finditer(r"q(\d+)", name, flags=re.IGNORECASE):
        idxs.add(int(m.group(1)))
    for m in re.finditer(r"问题([0-9]+|[一二三四五六七八九十]+)", name):
        v = _question_index(m.group(1))
        if v is not None:
            idxs.add(v)
    return idxs


def audit_dir(fig_dir: str, questions: list[str], strict: bool,
              plan: str | None = None, require_our_work: bool = False,
              require_plan: bool = False) -> int:
    if not os.path.isdir(fig_dir):
        print(f"FAIL: 图表目录不存在: {fig_dir}")
        return 1

    files = sorted(os.listdir(fig_dir))
    pngs = [f for f in files if f.lower().endswith(".png")]
    svgs = [f for f in files if f.lower().endswith(".svg")]
    pdfs = [f for f in files if f.lower().endswith(".pdf")]
    mmds = [f for f in files if f.lower().endswith(".mmd")]
    htmls = [f for f in files if f.lower().endswith(".html")]
    sources = mmds + htmls
    imgs = pngs + svgs + pdfs

    fails: list[str] = []
    warns: list[str] = []
    print(f"目录: {fig_dir}")
    print(f"PNG: {len(pngs)} 张, SVG: {len(svgs)} 张, PDF: {len(pdfs)} 张, MMD: {len(mmds)} 个, HTML: {len(htmls)} 个")

    for name in sources:
        stem = os.path.splitext(name)[0]
        rendered = any(os.path.exists(os.path.join(fig_dir, stem + ext))
                       for ext in (".png", ".svg", ".pdf"))
        if not rendered:
            hint = "render_mermaid.py" if name.lower().endswith(".mmd") else "render_html.py"
            warns.append(f"示意图源 {name} 没有渲染产物（SVG/PDF/PNG）——请运行 {hint}")

    # ---- Our Work 总体框架图（Figure 1）----
    overview = [f for f in imgs if any(h in f.lower() for h in OVERVIEW_HINTS)]
    overview_source = [f for f in sources if any(h in f.lower() for h in OVERVIEW_HINTS)]
    if overview:
        print(f"Our Work 总体框架图: {overview}")
    elif overview_source:
        pass  # source-without-render warning above covers it
    else:
        msg = ("未发现 Our Work 总体框架图（建议 figure1_our_work.svg/png 或 .html + .pdf/.png）——"
               "本 skill 推荐的质量约定，非 COMAP 硬性要求；C–F/多子问题题建议补，A/B 可用算法流程图")
        if require_our_work:
            fails.append(msg)
        else:
            warns.append(msg)

    # ---- 示意图 SVG/PNG 配对 ----
    schematics = [f for f in imgs if any(h in f.lower() for h in SCHEMATIC_HINTS)]
    for name in schematics:
        stem, ext = os.path.splitext(name)
        ext = ext.lower().lstrip(".")
        stem_path = os.path.join(fig_dir, stem)
        has_png = os.path.exists(stem_path + ".png")
        has_vector = os.path.exists(stem_path + ".svg") or os.path.exists(stem_path + ".pdf")
        missing = []
        if ext in {"svg", "pdf"} and not has_png:
            missing.append("PNG")
        if ext == "png" and not has_vector:
            missing.append("SVG/PDF")
        if missing:
            msg = f"示意图 {name} 缺少 {' / '.join(missing)}——示意图需同时交付可编辑矢量与 ≥300 DPI PNG"
            if strict:
                fails.append(msg)
            else:
                warns.append(msg)
    if schematics:
        print(f"示意图: {len(schematics)} 个文件（含 SVG/PNG 配对检查）")

    # ---- figure_plan.md ----
    plan_path = Path(plan) if plan else Path(fig_dir).resolve().parent / "figure_plan.md"
    if not plan_path.is_file():
        msg = f"未找到图表计划：{plan_path}——建议先写 figure_plan.md（含 Figure 1 / 子问题 / 面板角色 / 源数据）"
        if require_plan:
            fails.append(msg)
        else:
            warns.append(msg)
    else:
        plan_text = plan_path.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"our\s*work|figure\s*1|总体框架|framework", plan_text, flags=re.I):
            warns.append("figure_plan.md 未提及 Our Work 总体框架图（Figure 1）")
        missing_q = []
        for token in questions:
            idx = _question_index(token)
            if idx is not None and not re.search(rf"\bq?{idx}\b", plan_text, flags=re.I):
                missing_q.append(token)
        if missing_q:
            warns.append(f"figure_plan.md 未覆盖子问题：{missing_q}")
        else:
            print("figure_plan.md: 已找到并覆盖声明的子问题")

    empty = [
        f
        for f in files
        if os.path.isfile(os.path.join(fig_dir, f)) and os.path.getsize(os.path.join(fig_dir, f)) == 0
    ]
    if empty:
        msg = f"空文件: {empty}"
        if strict:
            fails.append(msg)
        else:
            warns.append(msg)

    for f in pngs:
        path = os.path.join(fig_dir, f)
        try:
            from PIL import Image

            with Image.open(path) as im:
                print(f"  {f}: {im.size[0]}x{im.size[1]}px, mode={im.mode}")
        except Exception as exc:  # noqa: BLE001
            warns.append(f"{f}: 无法读取图像尺寸 ({exc})")

    if svgs:
        warns.append(
            f"检测到 {len(svgs)} 张 SVG（存在即可，文本检查降级为提示，不判 FAIL）"
        )

    # 中文图名：识别但不认可为规范命名（编程手说明.md「文件名一律英文，禁止 问题1_*.png」）
    cn_named = [f for f in imgs if "问题" in f]
    if cn_named:
        warns.append(
            "中文图名与 编程手说明.md 的命名规则冲突（文件名一律英文）："
            + str(cn_named)
            + "——美赛请改名为 qN_*.png / figureN_*.png"
        )

    if questions:
        declared = [(_question_index(t), t) for t in questions]
        # 出现但未在 --questions 声明的子问题标记 → 提示
        found_q: set[int] = set()
        for f in imgs:
            found_q.update(_file_indices(f))
        declared_idx = {i for i, _ in declared if i is not None}
        extra = sorted(found_q - declared_idx)
        if extra:
            warns.append(
                "目录包含未在 --questions 中声明的子问题图(q" + "/q".join(str(i) for i in extra)
                + ")：若属于当前审计范围，请补传对应 --questions，或属无关图"
            )

        missing_q: list[str] = []
        if len(declared) == 1:
            # 单问项目：存在任意图即视为覆盖（figureN.png 等无标记名亦可）
            if not imgs:
                missing_q = [questions[0]]
            else:
                print("单问题项目：检测到图表，视为覆盖（figureN 命名亦可）")
        else:
            for idx, tok in declared:
                if idx is None:
                    covered = [f for f in imgs if tok in f]  # 兼容任意文本标识
                else:
                    covered = [f for f in imgs if idx in _file_indices(f)]
                if not covered:
                    missing_q.append(tok)
        if missing_q:
            msg = f"以下子问题无图表覆盖: {missing_q}"
            if strict:
                fails.append(msg)
            else:
                warns.append(msg)
        else:
            print(f"子问题覆盖: {', '.join(questions)} 均有图表")

    for w in warns:
        print(f"WARN: {w}")
    for f in fails:
        print(f"FAIL: {f}")

    if fails:
        print("结果: FAIL")
        return 1
    print("结果: PASS" + ("（含警告）" if warns else ""))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="图表审计")
    ap.add_argument("fig_dir", help="图表目录")
    ap.add_argument(
        "--questions", nargs="*", default=[],
        help="子问题标识，如 q1 q2 q3 或 问题一 问题二（多问必带标记；单问可不带）",
    )
    ap.add_argument("--strict", action="store_true",
                    help="严格模式：空文件/子问题覆盖缺失/示意图缺配对判 FAIL")
    ap.add_argument("--require-our-work", action="store_true",
                    help="把 Our Work 框架图当作必交项（本 skill 约定，非 COMAP 要求）")
    ap.add_argument("--require-plan", action="store_true",
                    help="把 figure_plan.md 当作必交项")
    ap.add_argument("--plan", help="figure_plan.md 路径（默认 <figures>/../figure_plan.md）")
    args = ap.parse_args()
    return audit_dir(args.fig_dir, args.questions, args.strict, args.plan,
                     args.require_our_work, args.require_plan)


if __name__ == "__main__":
    raise SystemExit(main())
