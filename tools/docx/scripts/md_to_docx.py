#!/usr/bin/env python3
"""把美赛论文 Markdown（paper.md）增量填进**已有 Word 模板**，产出可编辑的论文 DOCX。

与 `tools/latex/scripts/md_to_latex.py` 是并列的两条终稿导出线（用户二选一）：

    A 线  md → LaTeX → PDF（本 skill 编译并自动校验页数/字体/DPI）
    B 线  md → Word  → 用户在 Word 中另存为 PDF

B 线的工作方式（对齐 `references/美赛论文排版规范.md`）：

- **以模板为基线**：默认用 `tools/docx/templates/mcm-icm-template.docx`，
  沿用它的样式（Heading 1/2/3 自动编号、`图表标题`、`AMDisplayEquation`、Normal）
  与分节结构（第 1 节 = Summary Sheet 页）；**只替换内容并补规范硬项，不重画版式**。
- 标题**自动编号**：md 里手打的 "1." / "4.1" 会被剥掉，交给 Word 多级列表。
- 页眉变量化：`Team #<控制号>`（左）+ `Page X of Y`（右，PAGE/NUMPAGES 域）。
- 公式写 Word 原生 OMML；三线表无竖线；题注 10.5 pt；正文 Times New Roman 12 pt。

用法:
    python md_to_docx.py convert <PROJECT_ROOT> --control 2612345 [--problem "MCM A"]
        [--title "..."] [--ai-report AI_Use_Report.md] [--template 官方模板.docx]
        [--out 完整论文.docx] [--overwrite]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import mcm_paper as mp  # noqa: E402
import paper_format as pf  # noqa: E402

# 复用 LaTeX 线的 Markdown 解析（同一份 paper.md，两条导出线口径必须一致）
_LATEX_SCRIPTS = Path(__file__).resolve().parents[2] / "latex" / "scripts"
if not (_LATEX_SCRIPTS / "md_to_latex.py").is_file():
    print("[FAIL] 找不到 tools/latex/scripts/md_to_latex.py —— 两条导出线需一起分发")
    raise SystemExit(2)
sys.path.insert(0, str(_LATEX_SCRIPTS))
import md_to_latex as md  # noqa: E402

IMAGE_LINE_RE = md.IMAGE_LINE_RE
CAPTION_PREFIX = md.CAPTION_PREFIX
LATEX_CITE = re.compile(r"\\cite[a-zA-Z]*\{([^}]*)\}")

WARNINGS: list[str] = []
PROJECT_ROOT = Path(".")


class ConversionError(RuntimeError):
    """可读的转换错误。"""


# ---------------------------------------------------------------------------
# 行内 / 单元格
# ---------------------------------------------------------------------------

def strip_latex_cites(text: str) -> tuple[str, list[str]]:
    keys = LATEX_CITE.findall(text)
    return LATEX_CITE.sub("", text), keys


def clean_cell(text: str) -> str:
    """表格单元格：去掉 Markdown 标记，行内公式降级为可读纯文本。"""
    text = re.sub(r"\$([^$]+)\$", lambda m: mp.math_to_plain(m.group(0)), text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return text.replace("\\", "")


def _resolve_figure(rel: str) -> Path:
    path = Path(rel)
    if not path.is_absolute():
        path = PROJECT_ROOT / rel
    if not path.exists():
        raise ConversionError(f"论文引用的图片不存在：{rel}")
    return path


def _native_width_inches(path: Path, *, max_inches: float = mp.TEXT_WIDTH_IN) -> float:
    """按原生尺寸返回图宽（英寸），**绝不放大**（放大必然糊图）。"""
    try:
        from PIL import Image

        with Image.open(path) as image:
            dpi = image.info.get("dpi") or (300, 300)
            horizontal = float(dpi[0]) if dpi and dpi[0] else 300.0
            return min(image.size[0] / horizontal, max_inches)
    except Exception:  # noqa: BLE001
        return max_inches


# ---------------------------------------------------------------------------
# 块级渲染（写入模板文档）
# ---------------------------------------------------------------------------

def render_blocks(doc, lines: list[str], *, figure_counter: list[int],
                  equation_counter: list[int], table_counter: list[int] | None = None,
                  in_summary: bool = False, plain_headings: bool = False) -> None:
    table_counter = table_counter if table_counter is not None else [0]
    index = 0
    while index < len(lines):
        stripped = lines[index].strip()

        if not stripped:
            index += 1
            continue

        if stripped.startswith("```"):
            index += 1
            code: list[str] = []
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code.append(lines[index])
                index += 1
            index += 1
            mp.code_block(doc, code)
            continue

        heading_match = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading_match:
            level = min(len(heading_match.group(1)), 5)
            doc_level = 1 if level <= 2 else (2 if level == 3 else 3)
            # md 里手打的编号会被剥掉：正文交给 Word 多级列表自动编号；
            # AI 报告用普通加粗标题（不进入论文编号体系）
            if plain_headings:
                mp.plain_heading(doc, heading_match.group(2), doc_level)
            else:
                mp.heading(doc, heading_match.group(2), doc_level)
            index += 1
            continue

        if IMAGE_LINE_RE.match(stripped):
            alt, rel = IMAGE_LINE_RE.match(stripped).groups()
            figure_counter[0] += 1
            text = CAPTION_PREFIX.sub("", alt).strip() or Path(rel).stem.replace("_", " ")
            path = _resolve_figure(rel)
            mp.image(doc, path, width_in=_native_width_inches(path))
            mp.caption(doc, f"Figure {figure_counter[0]}: {text}")   # 图题在图下
            index += 1
            continue

        if stripped.startswith("$$"):
            block: list[str] = []
            while index < len(lines):
                block.append(lines[index].strip())
                index += 1
                if block and block[-1].endswith("$$") and len(block) > 1:
                    break
            latex = "\n".join(block).strip().strip("$").strip()
            equation_counter[0] += 1
            mp.equation(doc, latex, number=equation_counter[0])
            continue

        if re.match(r"^\s*table\s*\d+\s*[:：]", stripped, flags=re.I):
            caption = CAPTION_PREFIX.sub("", stripped).strip()
            table_counter[0] += 1
            mp.caption(doc, f"Table {table_counter[0]}: {caption}")   # 表题在表上（编号连续）
            lookahead = index + 1
            while lookahead < len(lines) and not lines[lookahead].strip():
                lookahead += 1            # 题注与表格之间允许空行
            table = md.take_table(lines, lookahead)
            if table:
                header, rows, consumed = table
                mp.three_line_table(doc, [clean_cell(c) for c in header],
                                    [[clean_cell(c) for c in row] for row in rows])
                index = lookahead + consumed
            else:
                index += 1
            continue

        table = md.take_table(lines, index)
        if table:
            header, rows, consumed = table
            mp.three_line_table(doc, [clean_cell(c) for c in header],
                                [[clean_cell(c) for c in row] for row in rows])
            index += consumed
            continue

        if stripped.startswith(">"):
            quote: list[str] = []
            while index < len(lines) and lines[index].strip().startswith(">"):
                quote.append(lines[index].strip().lstrip(">").strip())
                index += 1
            paragraph = mp.body_paragraph(doc)
            mp.write_inline(paragraph, " ".join(quote))
            continue

        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            index += 1
            continue

        bullet_match = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", lines[index])
        if bullet_match:
            level = len(bullet_match.group(1)) // 2
            ordered = bullet_match.group(2) not in "-*+"
            paragraph = mp.bullet(doc, ordered=ordered, level=level)
            mp.write_inline(paragraph, bullet_match.group(3))
            index += 1
            continue

        paragraph = mp.body_paragraph(doc)
        chunk = [stripped]
        index += 1
        while index < len(lines) and lines[index].strip() and not re.match(
            r"^(#{1,6}\s|!\[|```|>|\||\s*(?:[-*+]|\d+[.)])\s|table\s*\d+\s*[:：])",
            lines[index], flags=re.I,
        ):
            chunk.append(lines[index].strip())
            index += 1
        mp.write_inline(paragraph, " ".join(chunk))


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------

def convert(project: Path, control: str, out_name: str, title: str | None, problem: str | None,
            ai_report: Path | None, template: Path | None, overwrite: bool) -> dict:
    global PROJECT_ROOT
    PROJECT_ROOT = project

    paper = project / "paper.md"
    if not paper.exists():
        legacy = project / "论文.md"
        if legacy.exists():
            paper = legacy
        else:
            raise ConversionError(f"找不到 {project / 'paper.md'}（美赛论文产物）")

    md_text, cite_keys = strip_latex_cites(paper.read_text(encoding="utf-8"))
    if cite_keys:
        WARNINGS.append("paper.md 里发现 LaTeX 引用命令并已移除："
                        + "、".join(sorted(set(cite_keys)))
                        + " —— 请改用 [n]（IEEE，默认）或 (Author, Year)（APA）")
    summary, keywords, body_text = md.convert_markdown(md_text)
    body, refs = md.split_references(body_text)
    if not refs:
        raise ConversionError("paper.md 里找不到 References 章节——美赛要求正文末尾列出参考文献")

    control_digits = re.sub(r"\D", "", control) or control

    # 1) 以模板为基线：装载 + 校准样式 + 页眉变量化
    doc = mp.load_template(template)
    mp.rewrite_headers(doc, control_digits)          # 左 Team#，右 Page X of Y

    # 2) Summary 页就地替换（标题 / 摘要 / 关键词），第 1 页 = Summary Sheet
    mp.fill_summary_sheet(doc, title=title or "", problem=problem,
                          summary_lines=summary.splitlines(), keywords=keywords)

    # 3) 清掉模板的示例正文（保留 Summary 页那个分节符），再写入我们的正文
    mp.clear_demo_body(doc)
    counter, equations, tables = [0], [0], [0]
    render_blocks(doc, body.splitlines(), figure_counter=counter, equation_counter=equations,
                  table_counter=tables)
    mp.references(doc, [entry.lstrip("-*+ ").strip() for entry in refs])

    # 4) 可选：AI 报告单独成节附在正文之后
    if ai_report is not None:
        report_path = ai_report if ai_report.is_absolute() else project / ai_report
        if not report_path.exists():
            raise ConversionError(f"找不到 AI 使用报告：{report_path}")
        report_text, report_cites = strip_latex_cites(report_path.read_text(encoding="utf-8"))
        if report_cites:
            WARNINGS.append("AI 报告里发现 LaTeX 引用命令并已移除："
                            + "、".join(sorted(set(report_cites))))
        report_lines = report_text.splitlines()
        if report_lines and re.match(r"^#\s+report on use of ai\s*$",
                                     report_lines[0].strip(), flags=re.I):
            report_lines = report_lines[1:]          # 标题由下面统一写，避免重复
        from docx.enum.section import WD_SECTION

        section = doc.add_section(WD_SECTION.NEW_PAGE)
        mp.rewrite_section_header(doc, section, control_digits,
                                  label="— Report on Use of AI")
        # 报告不属于论文的章节编号体系：用不带自动编号的加粗标题
        mp.plain_heading(doc, "Report on Use of AI", 1)
        render_blocks(doc, report_lines, figure_counter=counter, equation_counter=equations,
                      table_counter=tables, plain_headings=True)

    output = mp.save(doc, project, out_name, overwrite=overwrite)
    issues = pf.validate_paper_structure(doc, "mcm-icm")
    return {
        "docx": str(output),
        "control": control_digits,
        "template": str(template or mp.TEMPLATE),
        "figures": counter[0],
        "tables": tables[0],
        "equations": equations[0],
        "references": len(refs),
        "ai_report": ai_report is not None,
        "chinese_left": mp.count_chinese(doc),
        "validation": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="美赛论文 Markdown → Word（基于模板增量填充）")
    sub = parser.add_subparsers(dest="command")
    convert_cmd = sub.add_parser("convert", help="paper.md → 完整论文.docx")
    convert_cmd.add_argument("project", type=Path, help="PROJECT_ROOT")
    convert_cmd.add_argument("--control", required=True, help="队伍控制号（页眉）")
    convert_cmd.add_argument("--out", default="完整论文.docx", help="输出文件名")
    convert_cmd.add_argument("--title", default=None, help="论文标题")
    convert_cmd.add_argument("--problem", default=None, help="Problem Chosen，如 MCM A / ICM E")
    convert_cmd.add_argument("--ai-report", type=Path, default=None,
                             help="Report on Use of AI（如 AI_Use_Report.md），单独成节附在正文之后")
    convert_cmd.add_argument("--template", type=Path, default=None,
                             help="当届官方 Word 模板（默认用本库内置的美赛模板）")
    convert_cmd.add_argument("--overwrite", action="store_true")

    argv = sys.argv[1:]
    if argv and argv[0] != "convert":
        argv = ["convert", *argv]
    args = parser.parse_args(argv)

    if args.command != "convert":
        parser.print_help()
        return 2

    try:
        title = args.title
        if title is None:
            first = re.match(r"^#\s+(.*)$",
                             (args.project / "paper.md").read_text(encoding="utf-8").strip(),
                             flags=re.M)
            if first and not re.fullmatch(r"\s*summary(\s+sheet)?\s*", first.group(1), flags=re.I):
                title = first.group(1).strip()
        info = convert(args.project, args.control, args.out, title, args.problem,
                       args.ai_report, args.template, args.overwrite)
    except (ConversionError, FileNotFoundError, ValueError, FileExistsError) as exc:
        print(f"[FAIL] {exc}")
        return 2

    print("Word 论文已生成（基于模板增量填充）：")
    for key, value in info.items():
        if key == "validation":
            continue
        print(f"  {key}: {value}")
    if info["validation"]:
        print("  结构校验：")
        for issue in info["validation"]:
            print(f"    - {issue}")
    for warning in WARNINGS:
        print(f"  [WARN] {warning}")

    print("\n交付前自查（Word 路径不做渲染，以下必须人工在 Word 中确认）：")
    print("  1) 第 1 页是 Summary Sheet；每页页眉左侧 Team #<控制号>、右侧 Page X of Y（打开时按 F9 更新域）")
    print("  2) **正文**（不含 AI 报告）≤ 25 页：页码分母含报告页，按'报告起始页 − 1'数正文页数")
    print("  3) 标题编号由 Word 自动生成（不要在 md 里手打编号）；无中文残留、无 Markdown 标记")
    print("  4) 公式可双击编辑（原生 OMML），图清晰、三线表无竖线")
    print("  5) 另存为 PDF：文件名 = 控制号，体积 < 20 MB（规范按官方页面保守口径）")
    print("\n结构复核（可选，不需要 LibreOffice）：")
    print(f'  python "<SKILL_ROOT>/tools/docx/scripts/paper_format.py" validate "{info["docx"]}" '
          f'--contest mcm-icm --rendered-pages <Word 中确认的正文页数>')
    print(f'  python "<SKILL_ROOT>/tools/docx/scripts/office/validate.py" "{info["docx"]}"')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
