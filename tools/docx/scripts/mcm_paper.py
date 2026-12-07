"""美赛（MCM/ICM）Word 论文构建层 —— 以**已有模板**为基线的增量填充。

设计口径（对齐 `references/美赛论文排版规范.md`）：

1. **模板驱动**：默认加载 `tools/docx/templates/mcm-icm-template.docx`（用户提供的
   美赛 Word 模板），沿用它定义的**样式**（Heading 1/2/3 自动编号、`图表标题` 题注、
   `AMDisplayEquation` 公式、Normal 正文）与**分节结构**（第 1 节 = Summary Sheet 页，
   其后为正文），只替换内容、按规范补几处硬约束，不重画版式。
2. **样式驱动**：正文靠 `Normal` 样式，标题靠 `Heading N` 样式（**自动编号**，因此
   md 里手打的 "1." / "4.1" 必须剥掉）；不逐段手调字体字号。
3. **规范硬项**：
   - 页眉每页 `Team #<控制号>`（左）+ `Page X of Y`（右，Word 域），控制号来自参数、不硬编码；
   - 正文 ≥ 12 pt（把模板里 11 pt 的摘要样式提到 12 pt）；
   - 首行缩进方案 A（不缩进 + 段后 6 pt，规范 2.0 明确不要中文式 2 字符缩进）；
   - 题注 10–11 pt、居中、无首行缩进；三线表：顶/底 1.5 pt、栏目线 0.75 pt、无竖线；
   - 公式为 Word 原生 OMML，右对齐编号 (1)(2)…；
   - References 悬挂缩进 0.5 in。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import paper_format as pf  # noqa: E402

TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "mcm-icm-template.docx"

BODY_FONT = "Times New Roman"
BODY_SIZE = 12          # 官方下限，不得更小
CAPTION_SIZE = 10.5     # 规范 2.5：题注 10–11 pt
HEADER_SIZE = 10.5      # 规范 2.2：页眉 10–11 pt
CELL_SIZE = 10.5        # 规范 2.5：表内文字 10–10.5 pt
CODE_SIZE = 10.5        # 代码清单：等宽字体小一号（正文仍 ≥12pt，代码属清单体）
AFTER_PT = 6            # 规范 2.3 方案 A：首行不缩进 + 段后 6 pt

TEXT_WIDTH_IN = 6.0     # A4/Letter + 1.25in 左右页边距的正文宽度（近似，取保守值）
NUM_PREFIX = re.compile(r"^\s*\d+(?:\.\d+)*\s*[.、:：)）]?\s*")

_CJK = re.compile(r"[一-鿿]")


# ---------------------------------------------------------------------------
# 模板装载与样式/页眉
# ---------------------------------------------------------------------------

def _set_spacing(style, *, before=None, after=None, first_line=None):
    """段间距/缩进走 python-docx API——它按 OOXML schema 的顺序插入元素。

    直接 append `w:spacing`/`w:ind` 会排在 `w:jc` 之后，违反 CT_PPr 的元素顺序，
    OOXML 校验（office/validate.py）会判定为结构错误。
    """
    format_ = style.paragraph_format
    if before is not None:
        format_.space_before = Pt(before / 20)
    if after is not None:
        format_.space_after = Pt(after / 20)
    if first_line is not None:
        format_.first_line_indent = Pt(first_line / 20)
        pPr = style.element.get_or_add_pPr()
        ind = pPr.find(qn("w:ind"))
        if ind is not None:
            ind.set(qn("w:firstLineChars"), "0")   # 清掉中文式"2 字符"缩进


def _set_style_font(style, *, size=None, font=None, bold=None):
    """字体/字号同样走 API 设置，避免 rPr 子元素顺序错误。"""
    if size:
        style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if font:
        style.font.name = font
        rPr = style.element.get_or_add_rPr()
        rfonts = rPr.find(qn("w:rFonts"))
        if rfonts is not None:
            for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rfonts.set(qn(attr), font)


def patch_styles(doc) -> None:
    """校准模板样式——**缩进/对齐等版式一律沿用模板**（用户口径：有出入按模板来），
    只动两类东西：

    1) 与**官方硬性要求**冲突的：摘要样式模板里是 11 pt，低于官方"可读字体 ≥12 pt"下限，提到 12 pt；
    2) 用户明确要求的：英文**两端对齐**（模板的 Normal 已是两端对齐，摘要用的 `正文文本 (3)`
       在模板里是左对齐，这里改成两端对齐）。
    """
    normal = doc.styles["Normal"]
    _set_style_font(normal, size=BODY_SIZE, font=BODY_FONT)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY   # 英文两端对齐

    for name in ("正文文本 (3)", "正文文本(3)"):
        try:
            style = doc.styles[name]
        except KeyError:
            continue
        _set_style_font(style, size=BODY_SIZE)                       # 11 pt → 12 pt（官方下限）
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        break

    try:
        caption = doc.styles["图表标题"]
        _set_style_font(caption, size=CAPTION_SIZE)                  # 模板未定字号 → 用规范 10–11 pt
    except KeyError:
        pass

    try:
        _set_style_font(doc.styles["Header"], size=HEADER_SIZE, font=BODY_FONT)  # 模板 9 pt → 规范 10–11 pt
    except KeyError:
        pass


def add_field(paragraph, instruction: str, *, size: float = HEADER_SIZE) -> None:
    run = paragraph.add_run()
    run.font.size = Pt(size)
    run.font.name = BODY_FONT
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for node in (begin, instr, end):
        run._r.append(node)


def rewrite_headers(doc, control: str, *, pages_field: str = "NUMPAGES") -> None:
    """把模板里硬编码的页眉改成变量化页眉（所有节）。"""
    for section in doc.sections:
        rewrite_section_header(doc, section, control, pages_field=pages_field)


def load_template(template_path: Path | None = None):
    """装载模板（默认本库内置的美赛 Word 模板），并校准样式。"""
    path = Path(template_path) if template_path else TEMPLATE
    if not path.is_file():
        raise FileNotFoundError(f"找不到 Word 模板：{path}")
    doc = Document(str(path))
    patch_styles(doc)
    return doc


# ---------------------------------------------------------------------------
# 模板内容替换（Summary 页 + 清空示例正文）
# ---------------------------------------------------------------------------

def find_paragraph(doc, predicate, *, start: int = 0) -> int | None:
    for index in range(start, len(doc.paragraphs)):
        if predicate(doc.paragraphs[index]):
            return index
    return None


def set_paragraph_text(paragraph, text: str, *, keep_style: bool = True) -> None:
    """只换文字、保留段落样式与首个 run 的字体设置。"""
    runs = paragraph.runs
    template_run = runs[0] if runs else None
    for run in list(runs):
        run._r.getparent().remove(run._r)
    run = paragraph.add_run(text)
    if template_run is not None:
        run.font.size = template_run.font.size
        run.font.bold = template_run.font.bold
        run.font.name = template_run.font.name
        run._r.insert(0, template_run._r.get_or_add_rPr())


def fill_summary_sheet(doc, *, title: str, problem: str | None, summary_lines: list[str],
                       keywords: str) -> None:
    """在模板的 Summary 页上就地替换：标题、摘要正文、关键词。

    `summary_lines` 是 Markdown 摘要的**段落行**（Summary Sheet 不放标题/图/表），
    这里只做行内格式（粗体/斜体/行内公式），不需要完整的块级渲染器。
    """
    title_index = find_paragraph(doc, lambda p: "your paper" in p.text.lower() and p.text.strip())
    if title_index is None:
        title_index = find_paragraph(doc, lambda p: p.text.strip() != "")
    if title_index is not None and title:
        if problem:
            note = doc.paragraphs[title_index].insert_paragraph_before(f"Problem Chosen: {problem}")
            note.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_paragraph_text(doc.paragraphs[title_index + (1 if problem else 0)], title)

    summary_index = find_paragraph(doc, lambda p: p.text.strip().lower() == "summary")
    keywords_index = find_paragraph(
        doc, lambda p: p.text.strip().lower().startswith("keywords"), start=summary_index or 0)

    if summary_index is not None:
        # 沿用模板摘要区自己的样式（记为 summary_style），不要另起一套
        summary_style = "Normal"
        if keywords_index is not None and keywords_index > summary_index + 1:
            summary_style = doc.paragraphs[keywords_index - 1].style.name
        # 清掉模板里的示例摘要文字（Summary 标题与 Keywords 之间）
        limit = keywords_index if keywords_index is not None else len(doc.paragraphs)
        for paragraph in list(doc.paragraphs[summary_index + 1: limit]):
            paragraph._p.getparent().remove(paragraph._p)
        anchor = doc.paragraphs[
            find_paragraph(doc, lambda p: p.text.strip().lower().startswith("keywords"))
            if keywords_index is not None else len(doc.paragraphs) - 1]
        paragraphs = [line.strip() for line in summary_lines if line.strip()]
        for line in paragraphs:
            new_paragraph = anchor.insert_paragraph_before("")
            new_paragraph.style = doc.styles[summary_style]      # 沿用模板摘要样式
            new_paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _write_runs(new_paragraph, line)

    index = find_paragraph(doc, lambda p: p.text.strip().lower().startswith("keywords"))
    if index is not None and keywords:
        set_paragraph_text(doc.paragraphs[index], f"Keywords: {keywords}")


def rewrite_section_header(doc, section, control: str, *, label: str | None = None,
                           pages_field: str = "NUMPAGES") -> None:
    """只改写一个节的页眉（新增 AI 报告节时单独调用）。"""
    section.different_first_page_header_footer = False
    header = section.header
    header.is_linked_to_previous = False
    paragraph = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
    for run in list(paragraph.runs):
        run._r.getparent().remove(run._r)
    paragraph.style = doc.styles["Header"]
    paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.tab_stops.clear_all()
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Inches(TEXT_WIDTH_IN), WD_TAB_ALIGNMENT.RIGHT)
    text = f"Team #{control}" + (f" {label}" if label else "")
    run = paragraph.add_run(text + "\t")
    run.font.size = Pt(HEADER_SIZE)
    run.font.name = BODY_FONT
    run = paragraph.add_run("Page ")
    run.font.size = Pt(HEADER_SIZE)
    add_field(paragraph, "PAGE")
    run = paragraph.add_run(" of ")
    run.font.size = Pt(HEADER_SIZE)
    add_field(paragraph, pages_field)


def _has_section_break(paragraph) -> bool:
    pPr = paragraph._p.find(qn("w:pPr"))
    return pPr is not None and pPr.find(qn("w:sectPr")) is not None


def clear_demo_body(doc) -> None:
    """删掉模板里的示例正文，并把分节收敛成"第 1 节 = Summary 页 + 正文节"。

    模板的分节符分布在示例正文之前（Summary 页那一段），直接按"从第一个 Heading 1 起删"
    会漏掉它们，导致节数虚增（页眉分节也跟着乱）。这里显式处理：
    保留 Summary 页末尾那个分节符，其余段落级分节符与示例内容一并删除。
    """
    first_heading = find_paragraph(doc, lambda p: p.style.name.startswith("Heading 1"))
    if first_heading is None:
        return
    paragraphs = list(doc.paragraphs)

    keep_index = None
    for index, paragraph in enumerate(paragraphs[:first_heading]):
        if _has_section_break(paragraph):     # Summary 页末尾的分节符
            keep_index = index

    for index, paragraph in enumerate(paragraphs):
        if index == keep_index:
            continue
        if index >= first_heading or _has_section_break(paragraph):
            paragraph._p.getparent().remove(paragraph._p)

    for table in list(doc.tables):            # 示例表格也一并清掉
        table._tbl.getparent().remove(table._tbl)


def plain_heading(doc, text: str, level: int = 1):
    """不带自动编号的加粗标题（用于 AI 报告这类"不属于论文编号体系"的章节）。"""
    paragraph = doc.add_paragraph(style=doc.styles["Normal"])
    paragraph.paragraph_format.first_line_indent = Pt(0)
    paragraph.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(NUM_PREFIX.sub("", text).strip())
    run.bold = True
    run.font.name = BODY_FONT
    run.font.size = Pt({1: 14, 2: 12, 3: 12}.get(level, 12))
    return paragraph


# ---------------------------------------------------------------------------
# 内容写入（样式驱动）
# ---------------------------------------------------------------------------

def _write_runs(paragraph, text: str) -> None:
    """行内 `**bold**` / `*italic*` / `` `code` `` / `$...$` → 段落内容。"""
    pattern = re.compile(
        r"(\*\*.+?\*\*|(?<!\*)\*(?!\*).+?(?<!\*)\*(?!\*)|`[^`]+`|(?<!\$)\$[^$\n]+\$(?!\$))"
    )
    for chunk in pattern.split(text):
        if not chunk:
            continue
        if chunk.startswith("**") and chunk.endswith("**"):
            run = paragraph.add_run(chunk[2:-2]); run.bold = True; run.font.name = BODY_FONT
        elif chunk.startswith("`") and chunk.endswith("`"):
            run = paragraph.add_run(chunk[1:-1]); run.font.name = "Courier New"
            run.font.size = Pt(10.5)
        elif chunk.startswith("$") and chunk.endswith("$"):
            if not add_inline_math(paragraph, chunk.strip("$")):
                run = paragraph.add_run(math_to_plain(chunk)); run.font.name = BODY_FONT
        elif chunk.startswith("*") and chunk.endswith("*"):
            run = paragraph.add_run(chunk[1:-1]); run.italic = True; run.font.name = BODY_FONT
        else:
            run = paragraph.add_run(chunk); run.font.name = BODY_FONT


def add_inline_math(paragraph, latex: str) -> bool:
    """行内公式 → Word 原生 OMML（段落级 `m:oMath`）。"""
    try:
        from lxml import etree

        math = OxmlElement("m:oMath")
        for child in etree.fromstring(pf._latex2omml(latex)):
            math.append(child)
        paragraph._p.append(math)
        return True
    except Exception:  # noqa: BLE001
        return False


GREEK_MAP = {
    r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ", r"\epsilon": "ε",
    r"\varepsilon": "ε", r"\theta": "θ", r"\lambda": "λ", r"\mu": "μ", r"\sigma": "σ",
    r"\rho": "ρ", r"\omega": "ω", r"\Delta": "Δ", r"\Sigma": "Σ", r"\Omega": "Ω",
    r"\pi": "π", r"\eta": "η", r"\tau": "τ", r"\phi": "φ", r"\pm": "±", r"\times": "×",
    r"\leq": "≤", r"\geq": "≥", r"\approx": "≈", r"\neq": "≠", r"\to": "→",
    r"\in": "∈", r"\sum": "Σ", r"\infty": "∞", r"\cdot": "·",
}


def math_to_plain(text: str) -> str:
    body = text.strip().strip("$")
    body = re.sub(r"\\text\{([^}]*)\}", r"\1", body)
    body = re.sub(r"\\mathrm\{([^}]*)\}", r"\1", body)
    for command, symbol in GREEK_MAP.items():
        body = body.replace(command, symbol)
    return body.replace("\\", "")


def heading(doc, text: str, level: int = 1):
    """标题用模板的 Heading 样式（**自动编号**），文字里手打的编号先剥掉。"""
    title = NUM_PREFIX.sub("", text).strip()
    style_name = f"Heading {min(max(level, 1), 3)}"
    try:
        paragraph = doc.add_paragraph(style=doc.styles[style_name])
    except KeyError:
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(title)
        run.bold = True
        run.font.size = Pt({1: 16, 2: 14, 3: 12}.get(level, 12))
        run.font.name = "Arial"
        return paragraph
    paragraph.add_run(title)
    return paragraph


def body_paragraph(doc, *, justify: bool = True):
    paragraph = doc.add_paragraph(style=doc.styles["Normal"])
    paragraph.paragraph_format.first_line_indent = Pt(0)
    paragraph.paragraph_format.space_after = Pt(AFTER_PT)
    if justify:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return paragraph


def bullet(doc, *, ordered: bool = False, level: int = 0):
    try:
        paragraph = doc.add_paragraph(style=doc.styles["List Paragraph"])
    except KeyError:
        paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Pt(18 + 18 * level)
    paragraph.paragraph_format.first_line_indent = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    return paragraph


def caption(doc, text: str):
    """题注：模板的 `图表标题` 样式（居中、无首行缩进），字号由规范定为 10.5 pt。"""
    try:
        paragraph = doc.add_paragraph(style=doc.styles["图表标题"])
    except KeyError:
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Pt(0)   # 题注不缩进
    paragraph.paragraph_format.left_indent = Pt(0)
    _write_runs(paragraph, text)
    return paragraph


def image(doc, path: Path, *, width_in: float | None = None) -> None:
    """插图：按原生尺寸置入，**绝不放大**；居中。"""
    width_in = min(width_in or TEXT_WIDTH_IN, TEXT_WIDTH_IN)
    doc.add_picture(str(path), width=Cm(width_in * 2.54))
    paragraph = doc.paragraphs[-1]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Pt(0)     # 图不缩进（居中即可）
    paragraph.paragraph_format.left_indent = Pt(0)


def _border(element, edge: str, size_eighth_pt: int) -> None:
    node = OxmlElement(f"w:{edge}")
    node.set(qn("w:val"), "single")
    node.set(qn("w:sz"), str(size_eighth_pt))     # 单位 1/8 pt
    node.set(qn("w:space"), "0")
    node.set(qn("w:color"), "000000")
    element.append(node)


def three_line_table(doc, header: list[str], rows: list[list[str]]):
    """三线表：顶/底 1.5 pt、栏目线 0.75 pt、**无竖线**（规范 2.5）。"""
    table = doc.add_table(rows=len(rows) + 1, cols=len(header))
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    table.autofit = True
    borders = OxmlElement("w:tblBorders")
    _border(borders, "top", 12)        # 1.5 pt
    _border(borders, "bottom", 12)
    for edge in ("left", "right", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "none")
        node.set(qn("w:sz"), "0")
        borders.append(node)
    tblPr = table._tbl.tblPr
    tblPr.append(borders)

    for col, text in enumerate(header):
        cell = table.cell(0, col)
        cell.text = ""
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Pt(0)
        paragraph.paragraph_format.left_indent = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(text)
        run.bold = True
        run.font.size = Pt(CELL_SIZE)
        run.font.name = BODY_FONT
        cell_borders = OxmlElement("w:tcBorders")
        _border(cell_borders, "bottom", 6)         # 0.75 pt 栏目线
        cell._tc.get_or_add_tcPr().append(cell_borders)

    for row_index, row in enumerate(rows, start=1):
        for col, text in enumerate(row[:len(header)]):
            cell = table.cell(row_index, col)
            cell.text = ""
            paragraph = cell.paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = Pt(0)
            paragraph.paragraph_format.left_indent = Pt(0)
            paragraph.paragraph_format.space_after = Pt(0)
            run = paragraph.add_run(text)
            run.font.size = Pt(CELL_SIZE)
            run.font.name = BODY_FONT
    return table


def equation(doc, latex: str, number: int | None = None):
    """独立公式：Word 原生 OMML + 右对齐编号 (n)（规范 2.6）。"""
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.first_line_indent = Pt(0)
    paragraph.paragraph_format.left_indent = Pt(0)
    paragraph.paragraph_format.tab_stops.clear_all()
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Inches(TEXT_WIDTH_IN / 2), WD_TAB_ALIGNMENT.CENTER)
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Inches(TEXT_WIDTH_IN), WD_TAB_ALIGNMENT.RIGHT)
    paragraph.add_run("\t")
    if not add_inline_math(paragraph, latex.strip().strip("$").strip()):
        run = paragraph.add_run(latex)
        run.font.name = BODY_FONT
    if number is not None:
        paragraph.add_run(f"\t({number})")
    return paragraph


def references(doc, entries: list[str], heading_text: str = "References") -> None:
    """参考文献：一级标题样式 + **无缩进**（用户口径：参考文献不缩进）。"""
    heading(doc, heading_text, 1)
    for entry in entries:
        paragraph = doc.add_paragraph(style=doc.styles["Normal"])
        paragraph.paragraph_format.left_indent = Pt(0)
        paragraph.paragraph_format.first_line_indent = Pt(0)
        paragraph.paragraph_format.space_after = Pt(2)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _write_runs(paragraph, entry)


def count_chinese(doc) -> int:
    return len(_CJK.findall("\n".join(p.text for p in doc.paragraphs)))

def code_block(doc, lines: list[str]) -> None:
    """代码块：等宽字体、无首行缩进、单倍行距（附录里的伪代码/核心片段）。"""
    for line in lines:
        paragraph = doc.add_paragraph(style=doc.styles["Normal"])
        paragraph.paragraph_format.first_line_indent = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.left_indent = Pt(18)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = paragraph.add_run(line or " ")
        run.font.name = "Courier New"
        run.font.size = Pt(CODE_SIZE)


def write_inline(paragraph, text: str) -> None:
    _write_runs(paragraph, text)

def save(doc, project_root: Path, filename: str, *, overwrite: bool = False,
         min_figures: int = 0) -> Path:
    """校验后原子写入 PROJECT_ROOT。

    与 `paper_format.save_document` 的区别：**不套用国赛的图数量门槛（≥8）**——
    美赛没有强制的图数量下限，本库只把它当建议。路径安全与原子写入沿用同一约束：
    不许写进 SKILL_ROOT，不许越出 PROJECT_ROOT。
    """
    import os

    project = Path(project_root).resolve()
    skill_root = pf.SKILL_ROOT.resolve()
    if skill_root == project or skill_root in project.parents:
        raise ValueError("PROJECT_ROOT 不能位于 SKILL_ROOT 内部")
    output = (project / filename).resolve()
    if project not in output.parents:
        raise ValueError("论文输出必须位于 PROJECT_ROOT 内部")

    issues = pf.validate_paper_structure(doc, "mcm-icm", quality_checks=True,
                                         min_figures=min_figures)
    errors = [issue for issue in issues if not issue.startswith("预警：")]
    if errors:
        raise ValueError("论文结构校验失败: " + "；".join(errors))
    if output.exists() and not overwrite:
        raise FileExistsError(f"输出已存在，未覆盖: {output}（确认可覆盖后加 --overwrite）")

    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp")
    doc.save(temporary)
    os.replace(temporary, output)
    return output
