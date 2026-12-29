#!/usr/bin/env python3
"""把美赛论文 Markdown（paper.md）转换为可编译的 LaTeX 工程，并合并成单个提交 PDF。

用法：终稿门禁（`tools/review` 或独立审查 agent）通过后，用户要求"把 md 转 Latex"时执行。
转换完成后 **paper.md 冻结**，后续修改一律在 LaTeX 里做（见
`references/终稿导出与交付冻结.md`）。

默认使用 `assets/templates/mcmthesis-2026/`（即 MCM_Latex2026 的 mcmthesis 模板）；
老的内置 article 基线仍可用 `--template builtin` 选择。

命令行
------
    python md_to_latex.py <PROJECT_ROOT> --control 2612345
    python md_to_latex.py <PROJECT_ROOT> --control 2612345 --template builtin
    python md_to_latex.py <PROJECT_ROOT> --control 2612345 --ai-report AI_Use_Report.md
    python md_to_latex.py <PROJECT_ROOT> --control 2612345 --no-toc --no-summary-header

产物（默认写入 <PROJECT_ROOT>/完整论文-LaTeX/）
---------------------------------------------
    main.tex          正文（第 1 页 = Summary Sheet，逐页页眉 Team #控制号 + 页码）
    mcmthesis.cls     mcmthesis 文档类（`--template mcmthesis` 时）
    ai-report.tex      Report on Use of AI（可选；单独编译，附在正文之后，不计入 25 页）
    figures/          论文实际引用的图（从 <PROJECT_ROOT>/figures 复制）
    build/            latex_paper.py 的编译中间产物

随后用同一个工具链编译与校验：

    python latex_paper.py build "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" \
        --publish "<PROJECT_ROOT>/正文.pdf"
    python latex_paper.py validate "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" \
        --pdf "<PROJECT_ROOT>/正文.pdf" --contest mcm-icm --max-pages 25 --questions q1 q2 q3

最后 `md_to_latex.py merge` 把正文与 AI 报告合成一个提交 PDF（文件名 = 控制号）。
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 预览常量
# ---------------------------------------------------------------------------

HEADING_LEVEL = {
    1: "section", 2: "subsection", 3: "subsubsection", 4: "paragraph",
    5: "subparagraph",
}

# 渲染图/表题注前缀（`Figure 3: xxx` → 题注取 xxx）
CAPTION_PREFIX = re.compile(r"^\s*(?:Figure|Table|图|表)\s*\d+\s*[:：.]\s*", re.I)
NUM_PREFIX = re.compile(r"^\s*\d+(?:\.\d+)*\s*[.、:：)）]?\s*")
KEYWORDS_RE = re.compile(r"^\s*(?:Keywords|Key words|关键词)\s*[:：]\s*(.+?)\s*$", re.I | re.M)
REF_ITEM_RE = re.compile(r"^\s*(?:[-*+]\s*)?(?:\[(\d+)\]|(\d+)[.)])\s+(.*)$")

# 文本模式下 LaTeX 默认字体可能缺失的 Unicode 符号（xelatex + newunicodechar 兜底）
UNICODE_FALLBACKS = {
    "°": r"\textdegree{}", "±": r"$\pm$", "×": r"$\times$", "÷": r"$\div$",
    "≥": r"$\geq$", "≤": r"$\leq$", "≈": r"$\approx$", "≠": r"$\neq$",
    "→": r"$\rightarrow$", "←": r"$\leftarrow$", "⇒": r"$\Rightarrow$",
    "α": r"$\alpha$", "β": r"$\beta$", "γ": r"$\gamma$", "δ": r"$\delta$",
    "ε": r"$\varepsilon$", "θ": r"$\theta$", "λ": r"$\lambda$", "μ": r"$\mu$",
    "σ": r"$\sigma$", "ρ": r"$\rho$", "ω": r"$\omega$", "Δ": r"$\Delta$",
    "Σ": r"$\Sigma$", "Ω": r"$\Omega$", "−": r"$-$", "–": "--", "—": "---",
    "“": "``", "”": "''", "‘": "`", "’": "'", "…": r"\ldots{}",
    "²": r"$^{2}$", "³": r"$^{3}$", "·": r"$\cdot$", "∝": r"$\propto$",
    "∈": r"$\in$", "∑": r"$\sum$", "√": r"$\sqrt{\ }$", "∞": r"$\infty$",
}

# LaTeX 特殊字符转义（仅用于普通文本，数学与已生成的命令已先行隔离）
TEXT_ESCAPES = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


class ConversionError(RuntimeError):
    """转换过程中的可读错误（缺文件、结构不符合模板等）。"""


# ---------------------------------------------------------------------------
# 行内 Markdown → LaTeX
# ---------------------------------------------------------------------------

def protect_math(text: str) -> tuple[str, list[str]]:
    """把 $...$ / $$...$$ 换成占位符，避免被文本转义破坏。"""
    stash: list[str] = []

    def stash_math(match: re.Match) -> str:
        stash.append(match.group(0))
        return f"\x00MATH{len(stash) - 1}\x00"

    text = re.sub(r"\$\$.+?\$\$", stash_math, text, flags=re.S)
    text = re.sub(r"(?<!\\)\$(?!\s)(?:[^$]|\\.)+?(?<!\\)\$", stash_math, text)
    return text, stash


def escape_text(text: str) -> str:
    return "".join(TEXT_ESCAPES.get(ch, ch) for ch in text)


def inline_to_tex(text: str, *, link_citations: bool = False,
                  reference_count: int = 0) -> str:
    """行内元素：代码 → 粗体 → 斜体 → 链接 → Unicode 兜底。"""
    text, code_stash = protect_spans(text, r"`[^`]+`")
    text, math_stash = protect_math(text)
    text = escape_text(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"\\emph{\1}", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\\href{\2}{\1}", text)
    if link_citations and reference_count > 0:
        text = link_citation_refs(text, reference_count)
    for index, span in enumerate(code_stash):
        text = text.replace(f"\x00CODE{index}\x00", r"\texttt{" + escape_text(span[1:-1]) + "}")
    for index, span in enumerate(math_stash):
        text = text.replace(f"\x00MATH{index}\x00", span)
    return apply_unicode_fallbacks(text)


def protect_spans(text: str, pattern: str) -> tuple[str, list[str]]:
    stash: list[str] = []

    def repl(match: re.Match) -> str:
        stash.append(match.group(0))
        return f"\x00CODE{len(stash) - 1}\x00"

    return re.sub(pattern, repl, text), stash


def apply_unicode_fallbacks(text: str) -> str:
    for char, replacement in UNICODE_FALLBACKS.items():
        if char in text:
            text = text.replace(char, replacement)
    return text


# ---------------------------------------------------------------------------
# 块级 Markdown → LaTeX
# ---------------------------------------------------------------------------

LATEX_CITE_RE = re.compile(r"\\cite[a-zA-Z]*\{([^}]*)\}")


def strip_latex_cites(text: str) -> tuple[str, list[str]]:
    """Markdown 论文里不该出现 LaTeX 的 \\cite{key}：直接留着会被转义成字面文本漏进 PDF。

    这里去掉并返回被去掉的 key，由调用方提示改用 (Author, Year)（APA）或 [n]（IEEE）。
    """
    keys = LATEX_CITE_RE.findall(text)
    return LATEX_CITE_RE.sub("", text), keys


def take_table(lines: list[str], start: int) -> tuple[list[str], list[str], int] | None:
    """从 lines[start] 起取一张连续 pipe table，返回 (header, rows, 消费行数)。

    只吃**连续**的表格行——空行或不含 `|` 的行即表格结束，
    否则会把后面的正文/图片一并吞成表格行。
    """
    if start + 1 >= len(lines):
        return None
    header_line = lines[start].strip()
    separator = lines[start + 1].strip()
    if "|" not in header_line or not re.fullmatch(r"\|?[\s:\-|]+\|?", separator) or "-" not in separator:
        return None

    def cells(row: str) -> list[str]:
        return [c.strip() for c in row.strip().strip("|").split("|")]

    rows: list[str] = []
    index = start + 2
    while index < len(lines):
        candidate = lines[index].strip()
        if not candidate or "|" not in candidate:
            break
        if candidate.startswith(("![", "#", "```", ">")):
            break
        rows.append(cells(candidate))
        index += 1
    return cells(header_line), rows, index - start


def render_table(header: list[str], rows: list[str], caption: str | None,
                 placement: str = "htbp", mcmthesis: bool = False,
                 label: str | None = None) -> list[str]:
    columns = len(header)
    out: list[str] = []
    if caption:
        out.append(r"\begin{table}[" + placement + "]")
        if mcmthesis:
            out.append(r"\small")
        out.append(r"\centering")
        out.append(r"\caption{" + inline_to_tex(caption) + "}")
        if label:
            out.append(r"\label{" + label + "}")
    out.append(r"\begin{tabular}{" + "l" * columns + "}")
    out.append(r"\toprule")
    out.append(" & ".join(inline_to_tex(c) for c in header) + r" \\")
    out.append(r"\midrule")
    for row in rows:
        padded = row + [""] * (columns - len(row))
        out.append(" & ".join(inline_to_tex(c) for c in padded[:columns]) + r" \\")
    out.append(r"\bottomrule")
    out.append(r"\end{tabular}")
    if caption:
        out.append(r"\end{table}")
    return out


def figure_label(path: str, counter: list[int]) -> str:
    """由文件名生成 label（qN 前缀必须保留，供校验器按子问题核对）。"""
    stem = Path(path).stem
    match = re.match(r"q(\d+)[_-](.+)$", stem, flags=re.I)
    if match:
        slug = re.sub(r"[^a-z0-9]+", "-", match.group(2).lower()).strip("-")
        return f"fig:q{match.group(1)}-{slug}"
    counter[0] += 1
    slug = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")
    return f"fig:{slug or 'figure-' + str(counter[0])}"


IMAGE_LINE_RE = re.compile(r"^!\[(.*?)\]\(([^)]+)\)\s*$")


def collect_figures(lines: list[str]) -> tuple[dict[int, str], dict[int, str], set[str]]:
    """预扫正文：按出现顺序分配 label，返回 (行号→label, 文中 Figure 编号→label, 图片集合)。

    先把 label 定下来，正文里的 "Figure 3" 才能自动改写成 `\\ref{}`（否则校验器判孤儿图）。
    """
    label_by_line: dict[int, str] = {}
    number_to_label: dict[int, str] = {}
    used: set[str] = set()
    counter = [0]
    for index, line in enumerate(lines):
        match = IMAGE_LINE_RE.match(line.strip())
        if not match:
            continue
        alt, path = match.group(1), match.group(2)
        used.add(path)
        label = figure_label(path, counter)
        label_by_line[index] = label
        number = re.search(r"(?:Figure|图)\s*(\d+)", alt, flags=re.I)
        if number:
            number_to_label[int(number.group(1))] = label
    return label_by_line, number_to_label, used


def link_figure_refs(text: str, number_to_label: dict[int, str]) -> str:
    """正文里的 "Figure 3" / "Figures 3 and 4" → `Figure~\\ref{...}`（超链接 + 消除孤儿图）。"""
    if not number_to_label:
        return text

    def repl(match: re.Match) -> str:
        numbers = [int(n) for n in re.findall(r"\d+", match.group(0))]
        labels = [number_to_label[n] for n in numbers if n in number_to_label]
        if not labels:
            return match.group(0)
        if len(labels) == 1:
            return "Figure~" + r"\ref{" + labels[0] + "}"
        return "Figures~" + " and~".join(r"\ref{" + label + "}" for label in labels)

    return re.sub(r"\bFigures?\s*\d+(?:\s*(?:,|and|&)\s*\d+)*", repl, text)


def collect_table_numbers(lines: list[str]) -> dict[int, str]:
    """扫描 `Table N:` 题注，建立编号 → label 映射，供正文引用自动改写。"""
    mapping: dict[int, str] = {}
    for line in lines:
        match = re.match(r"^\s*table\s*(\d+)\s*[:：]", line.strip(), flags=re.I)
        if match:
            mapping[int(match.group(1))] = f"tbl:table-{match.group(1)}"
    return mapping


def link_table_refs(text: str, number_to_label: dict[int, str]) -> str:
    """正文里的 "Table 3" / "Tables 3 and 4" → `Table~\\ref{...}`（消除孤儿表）。"""
    if not number_to_label:
        return text

    def repl(match: re.Match) -> str:
        numbers = [int(n) for n in re.findall(r"\d+", match.group(0))]
        labels = [number_to_label[n] for n in numbers if n in number_to_label]
        if not labels:
            return match.group(0)
        if len(labels) == 1:
            return "Table~" + r"\ref{" + labels[0] + "}"
        return "Tables~" + " and~".join(r"\ref{" + label + "}" for label in labels)

    return re.sub(r"\bTables?\s*\d+(?:\s*(?:,|and|&)\s*\d+)*", repl, text)


SECTION_NUM_RE = re.compile(r"^\s*(\d+(?:\.\d+)*)\s*[.、:：)）]?\s*")


def collect_section_labels(lines: list[str]) -> dict[str, str]:
    """扫描带编号的标题，建立 `Section N` 引用可用的 label 映射。"""
    mapping: dict[str, str] = {}
    for line in lines:
        heading = re.match(r"^#{1,6}\s+(.*)$", line.strip())
        if not heading:
            continue
        number = SECTION_NUM_RE.match(heading.group(1))
        if number:
            mapping[number.group(1)] = f"sec:{number.group(1)}"
    return mapping


def link_section_refs(text: str, section_labels: dict[str, str]) -> str:
    """正文里的 `Section 2` / `Section 7.2` → `Section~\\ref{sec:...}`（可点击）。"""
    if not section_labels:
        return text

    def repl(match: re.Match) -> str:
        label = section_labels.get(match.group(1))
        if not label:
            return match.group(0)
        return "Section~" + r"\ref{" + label + "}"

    return re.sub(r"\bSection\s+(\d+(?:\.\d+)*)", repl, text)


CITATION_RE = re.compile(r"\[(\d+(?:\s*[,;\u2013-]\s*\d+)*)\]")


def link_citation_refs(text: str, reference_count: int) -> str:
    """IEEE 正文引用 `[1]` / `[1, 2]` / `[1-3]` → 指向 References 条目的超链接。"""
    if reference_count <= 0:
        return text

    def repl(match: re.Match) -> str:
        inner = match.group(1)
        tokens = re.split(r"(\s*[,;\u2013-]\s*)", inner)
        nums = [part.strip() for part in tokens if part.strip().isdigit()]
        if not nums or any(int(n) > reference_count for n in nums):
            return match.group(0)
        out = []
        for part in tokens:
            stripped = part.strip()
            if stripped.isdigit():
                leading = part[:len(part) - len(part.lstrip())]
                out.append(leading + r"\hyperlink{ref" + stripped + "}{" + stripped + "}")
            else:
                out.append(part)
        return "[" + "".join(out) + "]"

    return CITATION_RE.sub(repl, text)


def image_width_spec(source: Path) -> str:
    """按图片原生尺寸定宽，**绝不放大**，保证 PDF 内嵌位图 DPI ≥ 原图 DPI。"""
    native_inches = None
    try:
        from PIL import Image

        with Image.open(source) as image:
            dpi = image.info.get("dpi") or (300, 300)
            horizontal = float(dpi[0]) if dpi and dpi[0] else 300.0
            native_inches = image.size[0] / horizontal
    except Exception:  # noqa: BLE001 —— 读不到就当满栏
        native_inches = None
    text_width_inches = 6.0  # Letter/A4 + 1in 页边距的可排版宽度
    if native_inches and native_inches < text_width_inches:
        return f"width={native_inches:.2f}in"
    return r"width=\linewidth"


MATH_BLOCK_RE = re.compile(r"\$\$(.+?)\$\$", re.S)


def heading_base_level(lines: list[str]) -> int:
    """返回正文中最高一级标题的层级，用于把 `#` / `##` 两种写法都映射到正确章节。"""
    levels = [
        len(match.group(1))
        for line in lines
        if (match := re.match(r"^(#{1,6})\s+", line.strip()))
    ]
    return min(levels) if levels else 1


def blocks_to_tex(
    lines: list[str],
    label_by_line: dict[int, str],
    number_to_label: dict[int, str],
    figures_used: set[str],
    source_root: Path | None = None,
    mcmthesis: bool = False,
    section_labels: dict[str, str] | None = None,
    table_numbers_override: dict[int, str] | None = None,
    citation_style: str = "ieee",
    reference_count: int = 0,
) -> list[str]:
    """把正文块（标题/段落/列表/表/图/公式/代码）逐块转成 LaTeX。

    `mcmthesis=True` 时按 MCM_Latex2026 的体例输出：图/表用 `[H]`、代码用
    `lstlisting`、`Appendix` 章节包进 `appendices` 环境。
    """
    out: list[str] = []
    index = 0
    list_stack: list[str] = []
    in_appendices = False
    table_counter = 0
    base_heading = heading_base_level(lines)
    if section_labels is None:
        section_labels = collect_section_labels(lines)
    table_numbers = (dict(table_numbers_override)
                     if table_numbers_override is not None
                     else collect_table_numbers(lines))
    link_cites = citation_style == "ieee" and reference_count > 0

    def render_inline(text: str) -> str:
        return inline_to_tex(text, link_citations=link_cites,
                             reference_count=reference_count)

    def close_lists() -> None:
        while list_stack:
            out.append(r"\end{" + list_stack.pop() + "}")

    while index < len(lines):
        raw = lines[index]
        line = raw.rstrip()
        stripped = line.strip()

        if not stripped:
            close_lists()
            out.append("")
            index += 1
            continue

        # 代码块：mcmthesis 用 listings（类已配置），其余用 verbatim
        if stripped.startswith("```"):
            close_lists()
            fence = stripped[3:].strip()
            index += 1
            code: list[str] = []
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code.append(lines[index])
                index += 1
            index += 1
            language = LISTINGS_LANGUAGES.get(fence.casefold())
            if mcmthesis and language and not any(r"\end{lstlisting}" in row for row in code):
                out.append(r"\begin{lstlisting}[language=" + language + "]")
                out.extend(code)
                out.append(r"\end{lstlisting}")
            else:
                out.append(r"\begin{verbatim}")
                out.extend(code)
                out.append(r"\end{verbatim}")
            continue

        # 标题
        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            close_lists()
            level = min(len(heading.group(1)), 5)
            # 把“正文最高一级标题”归一为 \section：`# 1. Introduction` 与
            # `## 1. Introduction` 两种写法都能得到正确层级。
            level = min(max(1, level - base_heading + 1), 5)
            raw_title = heading.group(2)
            section_number = SECTION_NUM_RE.match(raw_title)
            title = NUM_PREFIX.sub("", raw_title).strip()
            out.append("")
            # mcmthesis：一级标题 `Appendix A: ...` 进入 appendices 环境，
            # 否则附录会和正文一起编号（模板 demo 用 \begin{appendices} + \section）
            if mcmthesis and level == 1:
                appendix = re.match(
                    r"^appendix(?:\s+[A-Z])?\s*[:：.\-]?\s*(.*)$", title, flags=re.I
                )
                if appendix:
                    if not in_appendices:
                        out.append(r"\begin{appendices}")
                        out.append("")
                        in_appendices = True
                    appendix_title = appendix.group(1).strip() or "Appendix"
                    out.append(r"\section{" + render_inline(appendix_title) + "}")
                    index += 1
                    continue
            # 用模板的**编号**章节体例（\section{...}），md 里手写的 "1." / "4.1" 已在上面剥掉，
            # 编号交给 LaTeX 自动生成，与模板和绝大多数美赛提交稿一致
            out.append("\\" + HEADING_LEVEL[level] + "{" + render_inline(title) + "}")
            if section_number:
                out.append(r"\label{sec:" + section_number.group(1) + "}")
            index += 1
            continue

        # 图片：![Figure N: caption](path)
        image = re.match(r"^!\[(.*?)\]\(([^)]+)\)\s*$", stripped)
        if image:
            close_lists()
            alt, path = image.group(1), image.group(2)
            if path.startswith(("http://", "https://")):
                raise ConversionError(f"图片必须本地化后再转换（远程链接不可提交）：{path}")
            figures_used.add(path)
            caption = CAPTION_PREFIX.sub("", alt).strip() or Path(path).stem.replace("_", " ")
            label = label_by_line.get(index) or figure_label(path, [0])
            source = (source_root / path) if source_root is not None else None
            width = image_width_spec(source) if source and source.exists() else r"width=\linewidth"
            placement = "H" if mcmthesis else "htbp"
            out.append(r"\begin{figure}[" + placement + "]")
            if mcmthesis:
                out.append(r"\small")
            out.append(r"\centering")
            out.append(r"\includegraphics[" + width + "]{" + path.replace("\\", "/") + "}")
            out.append(r"\caption{" + render_inline(caption) + "}")
            out.append(r"\label{" + label + "}")
            out.append(r"\end{figure}")
            index += 1
            continue

        # 独立公式块：$$ ... $$
        if stripped.startswith("$$"):
            close_lists()
            block: list[str] = []
            while index < len(lines):
                block.append(lines[index])
                if index > 0 and lines[index].strip().endswith("$$") and len(block) > 1:
                    index += 1
                    break
                if len(block) == 1 and stripped.count("$$") >= 2:
                    index += 1
                    break
                index += 1
            body = "\n".join(block).strip().strip("$").strip()
            out.append(r"\[")
            out.append(body)
            out.append(r"\]")
            continue

        # 没有闭合的 $$ 单独一行
        if stripped == "$$":
            close_lists()
            index += 1
            continue

        # 表题行（`Table 2: ...`）+ pipe table（允许题注与表格之间隔一个空行）
        caption_match = re.match(r"^\s*table\s*(\d+)\s*[:：]", stripped, flags=re.I)
        if caption_match:
            caption = CAPTION_PREFIX.sub("", stripped).strip()
            table_start = index + 1
            while table_start < len(lines) and not lines[table_start].strip():
                table_start += 1
            table = take_table(lines, table_start)
            if table:
                table_counter += 1
                table_number = caption_match.group(1)
                out.extend(render_table(table[0], table[1], caption,
                                        placement="H" if mcmthesis else "htbp",
                                        mcmthesis=mcmthesis,
                                        label=f"tbl:table-{table_number}"))
                index = table_start + table[2]
                continue

        # 无题注的 pipe table：以内联表格排版（不生成 float，避免空题注）
        table = take_table(lines, index)
        if table:
            out.extend(render_table(table[0], table[1], None, mcmthesis=mcmthesis))
            index += table[2]
            continue

        # 引用块
        if stripped.startswith(">"):
            close_lists()
            quote: list[str] = []
            while index < len(lines) and lines[index].strip().startswith(">"):
                quote.append(lines[index].strip().lstrip(">").strip())
                index += 1
            out.append(r"\begin{quote}")
            out.append(render_inline(" ".join(quote)))
            out.append(r"\end{quote}")
            continue

        # 分隔线：Markdown 的 --- / *** / ___ 只是小节分隔，不生成横线
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            close_lists()
            index += 1
            continue

        # 列表（含跨行续写：空行/新列表项/块级元素才结束当前项）
        item = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", line)
        if item:
            depth = len(item.group(1)) // 2 + 1
            kind = "itemize" if item.group(2) in "-*+" else "enumerate"
            while len(list_stack) > depth - 1:
                out.append(r"\end{" + list_stack.pop() + "}")
            if len(list_stack) == depth - 1:
                list_stack.append(kind)
                out.append(r"\begin{" + kind + "}")
            item_text = item.group(3).strip()
            index += 1
            while index < len(lines):
                following = lines[index]
                if not following.strip():
                    break
                stripped_following = following.strip()
                if re.match(r"^(#{1,6}\s|!\[|```|>|\||\s*(?:[-*+]|\d+[.)])\s)", following):
                    break
                if stripped_following.startswith(("$$", r"\[")):
                    break
                if take_table(lines, index):
                    break
                item_text += " " + stripped_following
                index += 1
            out.append(r"\item " + link_section_refs(link_table_refs(
                link_figure_refs(render_inline(item_text), number_to_label),
                table_numbers), section_labels))
            continue

        close_lists()
        paragraph = [stripped]
        index += 1
        while index < len(lines) and lines[index].strip() and not re.match(
            r"^(#{1,6}\s|!\[|```|>|\||\s*(?:[-*+]|\d+[.)])\s)", lines[index]
        ):
            paragraph.append(lines[index].strip())
            index += 1
        out.append(link_section_refs(link_table_refs(
            link_figure_refs(render_inline("\n".join(paragraph)), number_to_label),
            table_numbers), section_labels))
        out.append("")

    close_lists()
    if in_appendices:
        out.append(r"\end{appendices}")
    return out


# ---------------------------------------------------------------------------
# Markdown 文档切分
# ---------------------------------------------------------------------------

def split_summary(text: str) -> tuple[str | None, str, str]:
    """切出 Summary Sheet 正文与正文部分；返回 (摘要, 关键词行, 正文)。"""
    lines = text.splitlines()
    summary_lines: list[str] = []
    body_lines: list[str] = []
    mode = "before"
    for line in lines:
        heading = re.match(r"^(#{1,2})\s+(.*)$", line.strip())
        if mode == "before" and heading and re.fullmatch(
            r"\s*summary(\s+sheet)?\s*", heading.group(2), flags=re.I
        ):
            mode = "summary"
            continue
        if mode == "summary" and heading and len(heading.group(1)) <= 2:
            mode = "body"
        (summary_lines if mode == "summary" else body_lines).append(line)
    summary = "\n".join(summary_lines).strip()
    body = "\n".join(body_lines).strip()
    return (summary or None), body


def extract_keywords(summary: str) -> tuple[str, str]:
    match = KEYWORDS_RE.search(summary)
    if not match:
        return summary, ""
    keywords = match.group(1).strip()
    cleaned = KEYWORDS_RE.sub("", summary).strip()
    return cleaned, keywords


def split_references(body: str) -> tuple[str, list[str]]:
    """把 References 章节从正文中拆出来，保持为手工编号列表（不伪造 \\cite）。"""
    lines = body.splitlines()
    start = None
    for index, line in enumerate(lines):
        heading = re.match(r"^#{1,6}\s+(.*)$", line.strip())
        if heading and re.fullmatch(r"references?|bibliography|works cited",
                                    NUM_PREFIX.sub("", heading.group(1)).strip(), flags=re.I):
            start = index
            break
    if start is None:
        return body, []
    after = lines[start + 1:]
    end = len(after)
    for index, line in enumerate(after):
        if re.match(r"^#{1,6}\s+", line.strip()):
            end = index
            break
    entries = [line.strip() for line in after[:end] if line.strip()]
    return "\n".join(lines[:start] + after[end:]), entries


def clean_reference_entry(entry: str) -> str:
    match = REF_ITEM_RE.match(entry)
    text = match.group(3) if match else entry.lstrip("-*+ ").strip()
    return inline_to_tex(text)


# ---------------------------------------------------------------------------
# LaTeX 组装
# ---------------------------------------------------------------------------

# 模板根目录与两套模板：
#   mcmthesis-2026 —— 用户提供的 MCM_Latex2026（mcmthesis v6.3.3 + 2026 修改），**默认**
#   mcm-icm        —— 随包 article 基线，保留为 `--template builtin` 兜底
TEMPLATE_ROOT = Path(__file__).resolve().parents[1] / "assets" / "templates"
MCMTHESIS_TEMPLATE = TEMPLATE_ROOT / "mcmthesis-2026"
MCMTHESIS_CLASS = MCMTHESIS_TEMPLATE / "mcmthesis.cls"
DEFAULT_TEMPLATE = TEMPLATE_ROOT / "mcm-icm" / "main.tex"

# 代码块语言名 → listings 语言名
LISTINGS_LANGUAGES = {
    "python": "Python", "py": "Python",
    "matlab": "Matlab", "octave": "Matlab",
    "r": "R",
    "c": "C", "cpp": "C++", "c++": "C++", "cxx": "C++",
    "java": "Java",
    "mathematica": "Mathematica", "mma": "Mathematica",
}

# 本库在模板之上追加的部分（模板本身不提供，但美赛必需或有实际必要）：
#   1) fancyhdr + lastpage —— 官方要求每页页眉 `Team #<控制号> + 页码`
#   2) fontspec + newunicodechar —— xelatex 下 ± ° → ≥ 等符号不报缺字
#   3) enumitem —— 列表间距收紧（25 页预算）
#   4) abstract 还原为正文尺寸 —— article 的 abstract 默认缩到 ~11pt，低于官方 12pt 下限
MCM_ADDITIONS = r"""
% ===== 以下为 MCM-skill 在模板基线之上追加（不属于模板原文）=====
\usepackage{fancyhdr}
\usepackage{lastpage}
\setlength{\headheight}{16pt}
\addtolength{\topmargin}{-4pt}
\renewcommand{\headrulewidth}{0pt}
\fancypagestyle{paper}{%
  \fancyhf{}%
  \fancyhead[C]{Team \#__CONTROL__, Page \thepage\ of \pageref{LastPageOfPaper}}%
}
\usepackage{enumitem}
\setlist[itemize]{leftmargin=1.4em,itemsep=0.15em,topsep=0.25em}
\setlist[enumerate]{leftmargin=1.6em,itemsep=0.15em,topsep=0.25em}
% 模板已定义 \keywords；换成不含该命令的官方导言区时，这里保证它仍可用
\providecommand{\keywords}[1]{\par\medskip\noindent\textbf{Keywords: }#1}
% ===== 追加结束 =====
"""

# 仅在用**内置模板**时套用：article 的 abstract 默认把字号缩到约 11pt，
# 低于美赛「可读字体 ≥12pt」下限。引用官方模板时不覆盖其自有摘要样式。
MCM_ABSTRACT_12PT = r"""
% 把 abstract 还原为正文尺寸（美赛要求可读字体 ≥12pt）
\renewenvironment{abstract}{\par\noindent\ignorespaces}{\par}
"""

UNICODE_PREAMBLE = r"""
\usepackage{fontspec}
\usepackage{newunicodechar}
"""


def load_template_preamble(path: Path) -> str:
    """读出模板的导言区（`\\begin{document}` 之前的部分），并去掉待填的标题占位。"""
    if not path.is_file():
        raise ConversionError(f"找不到模板：{path}")
    text = path.read_text(encoding="utf-8")
    head = text.split(r"\begin{document}")[0]
    head = re.sub(r"^\\title\{.*?\}\s*$", "", head, flags=re.M)
    head = re.sub(r"^\\author\{.*?\}\s*$", "", head, flags=re.M)
    head = re.sub(r"^\\date\{.*?\}\s*$", "", head, flags=re.M)
    return head.rstrip()


REPORT_HEADER_ADDITION = r"""
\usepackage{fancyhdr}
\usepackage{lastpage}
\setlength{\headheight}{16pt}
\addtolength{\topmargin}{-4pt}
\renewcommand{\headrulewidth}{0pt}
\fancypagestyle{aireport}{%
  \fancyhf{}%
  \fancyhead[C]{Team \#__CONTROL__ --- Report on Use of AI, Page \thepage\ of \pageref{LastPage}}%
}
\usepackage{enumitem}
\setlist[itemize]{leftmargin=1.4em,itemsep=0.15em,topsep=0.25em}
"""


def build_preamble(control: str, base_preamble: str, *, custom: bool,
                   style: str = "paper") -> str:
    """模板导言区（基线）+ 本库追加项 + Unicode 兜底。

    `custom=True` 表示导言区来自当届官方模板：此时**不覆盖其摘要样式**（abstract 由官方
    模板决定），页眉与 Unicode 兜底照旧追加——因为页眉是官方硬约束，不能因为换了模板就不加。
    """
    lines = [base_preamble.replace("__CONTROL__", control), ""]
    additions = (REPORT_HEADER_ADDITION if style == "report" else MCM_ADDITIONS)
    if style != "report" and not custom:
        additions += MCM_ABSTRACT_12PT  # 官方模板自带摘要样式，不覆盖
    additions = additions.replace("__CONTROL__", control)
    lines.append(additions)
    lines.append(UNICODE_PREAMBLE)
    for char, replacement in sorted(UNICODE_FALLBACKS.items()):
        lines.append(f"\\newunicodechar{{{char}}}{{{replacement}}}")
    return "\n".join(lines)


def render_references(references: list[str], citation_style: str) -> list[str]:
    """References 列表；IEEE 给每条加超链接目标，正文 [n] 可跳转。"""
    out = [r"\phantomsection", r"\addcontentsline{toc}{section}{References}",
           r"\section*{References}"]
    if citation_style == "ieee":
        out.append(r"\begin{enumerate}[label={[\arabic*]},leftmargin=2.4em,itemsep=0.2em]")
        for index, entry in enumerate(references, 1):
            out.append(r"\item \hypertarget{ref" + str(index) + "}{}"
                       + clean_reference_entry(entry))
        out.append(r"\end{enumerate}")
    else:
        out.append(r"\begin{enumerate}[label={},leftmargin=0pt,itemsep=0.2em]")
        for entry in references:
            out.append(r"\item " + clean_reference_entry(entry))
        out.append(r"\end{enumerate}")
    return out


def build_main_tex(
    control: str,
    title: str,
    problem: str | None,
    summary_lines: list[str],
    keywords: str,
    body_lines: list[str],
    references: list[str],
    preamble: str,
    ai_attached: bool,
    citation_style: str = "ieee",
) -> str:
    # 标题区沿用模板的 \title/\author/\date + \maketitle 体例：
    # 作者栏只放控制号（美赛不得出现姓名/学校/指导教师）
    parts: list[str] = [preamble, "", r"\begin{document}", r"\pagestyle{paper}"]
    parts.append(r"\thispagestyle{paper}")
    if title:
        parts.append(r"\title{" + inline_to_tex(title) + "}")
    parts.append(r"\author{Team \#" + control + r"}")
    parts.append(r"\date{}")
    parts.append(r"\maketitle")
    parts.append(r"\vspace{-1.2em}")
    if problem:
        parts.append(r"\begin{center}\textbf{Problem Chosen:} " + inline_to_tex(problem)
                     + r"\end{center}")
    parts.append(r"\begin{abstract}")
    parts.extend(summary_lines)
    parts.append(r"\end{abstract}")
    if keywords:
        parts.append(r"\keywords{" + inline_to_tex(keywords) + "}")
    parts.append(r"\clearpage")
    # 不重置页码：Summary Sheet 是第 1 页，正文从第 2 页开始（官方要求首页即 Summary）
    parts.extend(body_lines)
    if references:
        parts.append("")
        parts.extend(render_references(references, citation_style))
    parts.append("")
    parts.append(r"\label{LastPageOfPaper}")
    if ai_attached:
        parts.append(r"% Report on Use of AI 以独立文件 ai-report.tex 编译，合并时附在本文件之后。")
    parts.append(r"\end{document}")
    return "\n".join(parts) + "\n"


def build_ai_tex(control: str, report_lines: list[str], preamble: str) -> str:
    parts = [preamble, "", r"\begin{document}", r"\pagestyle{aireport}",
             r"\thispagestyle{aireport}", r"\section*{Report on Use of AI}"]
    parts.extend(report_lines)
    parts.append(r"\end{document}")
    return "\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# MCM_Latex2026（mcmthesis）模板
# ---------------------------------------------------------------------------

def normalize_problem(problem: str | None) -> str:
    """`MCM A` / `ICM E` / `A` → `A` / `E`；mcmthesis 的 Problem Chosen 只放题号字母。"""
    if not problem:
        return "A"
    match = re.search(r"\b([A-F])\b", problem, flags=re.I)
    if match:
        return match.group(1).upper()
    letters = re.findall(r"[A-F]", problem.upper())
    return letters[-1] if letters else problem.strip()


def build_mcmthesis_preamble(control: str, problem: str, *,
                             toc: bool, summary_header: bool,
                             report: bool = False) -> str:
    """生成 mcmthesis 导言区（沿用 MCM_Latex2026 demo 的宏包组合）。

    `report=True` 用于独立的 AI 报告：不加载图表宏包，避免 caption 的
    “Unused \\captionsetup” 预警触发构建门禁。
    """
    sheet = "false" if report else "true"
    title_in_sheet = "false" if report else "true"
    keywords_in_sheet = "false" if report else "true"
    abstract = "false" if report else "true"
    lines = [
        r"\documentclass{mcmthesis}",
        r"\mcmsetup{tstyle = \color{red}\bfseries,",
        f"          tcn = {control}, problem = {problem},",
        f"          sheet = {sheet}, titleinsheet = {title_in_sheet}, "
        f"keywordsinsheet = {keywords_in_sheet},",
        f"          titlepage = false, abstract = {abstract}}}",
        r"\usepackage{txfonts}",
        r"\usepackage{textcomp}",
        r"\usepackage{microtype}",
        r"\setlength{\emergencystretch}{3em}",
        r"\usepackage{enumitem}",
        r"\setlist[itemize]{leftmargin=1.4em,itemsep=0.15em,topsep=0.25em}",
        r"\setlist[enumerate]{leftmargin=1.6em,itemsep=0.15em,topsep=0.25em}",
        r"\setlength{\headheight}{14pt}",
        r"\addtolength{\topmargin}{-1.6pt}",
    ]
    if not report:
        lines.extend([
            r"\usepackage{caption}",
            r"\captionsetup[figure]{font=small}",
            r"\captionsetup[table]{font=small}",
            r"\usepackage{indentfirst}",
            r"\usepackage{esint}",
            r"\usepackage{subcaption}",
            r"\usepackage{floatrow}",
            r"\usepackage{float}",
            r"\floatstyle{plaintop}",
            r"\restylefloat{table}",
            r"\usepackage{xcolor}",
            r"\usepackage{tabularray}",
        ])
        if toc:
            lines.append(r"\setcounter{tocdepth}{2}")
        if summary_header:
            # 模板默认把 Summary Sheet 的页眉留空（控制号在卷首框内）。
            # 当届规则若要求“每页含页眉”，用 --summary-header 打开这一行。
            lines.extend([
                r"\makeatletter",
                r"\patchcmd{\makesheet}{\thispagestyle{empty}}{\thispagestyle{main}}{}{}",
                r"\patchcmd{\maketitle}{\thispagestyle{empty}}{\thispagestyle{main}}{}{}",
                # 首页页眉占用顶部空间：把卷首内容的 -5pc 上移量收回到 -3pc，避免重叠
                r"\patchcmd{\makesheet}{\vspace*{-5pc}}{\vspace*{-3pc}}{}{}",
                r"\makeatother",
            ])
    lines.append(r"\usepackage{newunicodechar}")
    for char, replacement in sorted(UNICODE_FALLBACKS.items()):
        lines.append(f"\\newunicodechar{{{char}}}{{{replacement}}}")
    return "\n".join(lines)


def build_mcmthesis_main_tex(
    control: str,
    title: str,
    problem: str,
    summary_lines: list[str],
    keywords: str,
    body_lines: list[str],
    references: list[str],
    *,
    toc: bool,
    summary_header: bool,
    ai_attached: bool,
    citation_style: str = "ieee",
) -> str:
    """按 MCM_Latex2026 的体例组装正文。

    与 article 基线的关键差别：
    - Summary 与 Keywords 必须在 `\\maketitle` **之前**（类会捕获并在第 1 页排版）；
    - `\\mcmsetup{tcn=..., problem=...}` 提供卷首控制号与题号，不再写 `\\author`；
    - `\\maketitle` 会把页面样式切回 fancy，随后必须 `\\pagestyle{main}` 恢复模板块页眉；
    - 末尾 `\\label{LastPage}` 供页眉的 `Page X of Y` 使用（不使用 lastpage 宏包，避免重复 label）。
    """
    parts: list[str] = [
        build_mcmthesis_preamble(control, problem, toc=toc,
                                 summary_header=summary_header),
        "",
        r"\title{" + (inline_to_tex(title) if title else "") + "}",
        r"\date{}",
        "",
        r"\begin{document}",
        r"\begin{abstract}",
    ]
    parts.extend(summary_lines)
    if keywords:
        parts.append(r"\begin{keywords}")
        parts.append(inline_to_tex(keywords))
        parts.append(r"\end{keywords}")
    parts.append(r"\end{abstract}")
    parts.append(r"\maketitle")
    parts.append(r"\pagestyle{main}")
    if toc:
        parts.append(r"\tableofcontents")
        parts.append(r"\newpage")
    parts.extend(body_lines)
    if references:
        parts.append("")
        parts.extend(render_references(references, citation_style))
    parts.append("")
    parts.append(r"\label{LastPage}")
    if ai_attached:
        parts.append(r"% Report on Use of AI 以独立文件 ai-report.tex 编译，合并时附在本文件之后。")
    parts.append(r"\end{document}")
    return "\n".join(parts) + "\n"


def build_mcmthesis_ai_tex(control: str, problem: str, report_lines: list[str]) -> str:
    """AI 报告也用 mcmthesis 类排版，页眉只保留控制号 + 页码，不计入正文 25 页。"""
    preamble = build_mcmthesis_preamble(control, problem, toc=False,
                                        summary_header=False, report=True)
    parts = [
        preamble,
        "",
        r"\begin{document}",
        r"\pagestyle{aimain}",
        r"\thispagestyle{aimain}",
        r"\begin{center}{\Large\bfseries Report on Use of AI}\end{center}",
    ]
    parts.extend(report_lines)
    parts.append(r"\end{document}")
    return "\n".join(parts) + "\n"


def strip_leading_title(body_text: str, title: str | None) -> str:
    """删掉正文开头与论文标题重复的一级标题（`# 标题` 已由 \\title{} 承担）。"""
    if not title:
        return body_text
    lines = body_text.splitlines()
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        match = re.match(r"^#\s+(.*)$", line.strip())
        if match:
            candidate = NUM_PREFIX.sub("", match.group(1)).strip()
            if candidate.casefold() == title.strip().casefold():
                del lines[index]
                return "\n".join(lines)
        return body_text
    return body_text


def convert_markdown(md_text: str) -> tuple[str, str, str]:
    """返回 (Summary 正文, 关键词, 去掉 Summary 与 References 之外的全部正文)。"""
    summary_raw, body = split_summary(md_text)
    if summary_raw is None:
        raise ConversionError("paper.md 里找不到 `# Summary`（或 `# Summary Sheet`）章节——"
                              "美赛要求第 1 页是 Summary Sheet，请先补齐再转换")
    summary, keywords = extract_keywords(summary_raw)
    return summary, keywords, body


def to_latex_project(
    project: Path,
    control: str,
    out_dir: Path,
    title: str | None,
    problem: str | None,
    ai_report: Path | None,
    preamble_file: Path | None,
    overwrite: bool,
    template: str = "mcmthesis",
    toc: bool = True,
    summary_header: bool = True,
    citation_style: str = "ieee",
) -> dict:
    if template not in {"mcmthesis", "builtin"}:
        raise ConversionError(f"未知模板：{template}（可选 mcmthesis / builtin）")
    if citation_style not in {"ieee", "apa"}:
        raise ConversionError(f"未知引用风格：{citation_style}（可选 ieee / apa）")
    if template == "mcmthesis" and preamble_file is not None:
        raise ConversionError("--preamble-file 只用于内置模板（builtin）或当届官方导言区；"
                              "mcmthesis 模板请直接用 --template mcmthesis")
    paper = project / "paper.md"
    if not paper.exists():
        legacy = project / "论文.md"
        if legacy.exists():
            paper = legacy
        else:
            raise ConversionError(f"找不到 {project / 'paper.md'}（美赛论文产物）")

    md_text = paper.read_text(encoding="utf-8")
    md_text, cite_keys = strip_latex_cites(md_text)
    if cite_keys:
        print("[WARN] paper.md 里发现 LaTeX 引用命令并已移除："
              + "、".join(sorted(set(cite_keys)))
              + " —— 美赛论文请改用 [n]（IEEE，默认）或 (Author, Year)（APA）标注引用")
    summary, keywords, body_text = convert_markdown(md_text)
    body_text = strip_leading_title(body_text, title)
    body, references = split_references(body_text)
    if not references:
        raise ConversionError("paper.md 里找不到 References 章节——美赛要求正文末尾列出参考文献")

    if out_dir.exists() and any(out_dir.iterdir()) and not overwrite:
        raise ConversionError(f"输出目录已存在且非空：{out_dir}（确认可覆盖后加 --overwrite）")
    out_dir.mkdir(parents=True, exist_ok=True)
    figures_dir = out_dir / "figures"
    figures_dir.mkdir(exist_ok=True)

    # 先定 label（正文里的 "Figure 3" 才能改写成 \ref），再逐块渲染
    body_source = body.splitlines()
    body_labels, body_numbers, body_figures = collect_figures(body_source)
    summary_source = summary.splitlines()
    summary_labels, summary_numbers, summary_figures = collect_figures(summary_source)
    figures_used: set[str] = body_figures | summary_figures
    use_mcmthesis = template == "mcmthesis"
    body_section_labels = collect_section_labels(body_source)
    body_table_numbers = collect_table_numbers(body_source)
    body_lines = blocks_to_tex(body_source, body_labels, body_numbers, figures_used,
                               project, mcmthesis=use_mcmthesis,
                               section_labels=body_section_labels,
                               citation_style=citation_style,
                               reference_count=len(references))
    # Summary 里引用的 Figure/Table/Section 也指向正文中的同一 label
    merged_figure_numbers = {**body_numbers, **summary_numbers}
    summary_lines = blocks_to_tex(summary_source, summary_labels, merged_figure_numbers,
                                  figures_used, project, mcmthesis=use_mcmthesis,
                                  section_labels=body_section_labels,
                                  table_numbers_override=body_table_numbers,
                                  citation_style=citation_style,
                                  reference_count=len(references))

    copied, missing = [], []
    for rel in sorted(figures_used):
        source = (project / rel) if not Path(rel).is_absolute() else Path(rel)
        if not source.exists():
            missing.append(rel)
            continue
        target = out_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        copied.append(rel)
    if missing:
        raise ConversionError("论文引用的图片不存在，请先补齐再转换：" + "、".join(missing))

    control = re.sub(r"\D", "", control) or control
    problem_letter = normalize_problem(problem)

    if use_mcmthesis:
        # 复制文档类；同时保留 LPPL 许可文本。模板其余 demo 文件留在 SKILL_ROOT，
        # 不进题目的交付目录（避免把示例图/示例代码当成论文资源）。
        if not MCMTHESIS_CLASS.is_file():
            raise ConversionError(f"找不到 mcmthesis.cls：{MCMTHESIS_CLASS}")
        shutil.copy2(MCMTHESIS_CLASS, out_dir / "mcmthesis.cls")
        license_file = MCMTHESIS_TEMPLATE / "LICENSE"
        if license_file.is_file():
            shutil.copy2(license_file, out_dir / "mcmthesis-LICENSE.txt")

    # builtin 基线 = 随包 article 模板；给了当届官方模板导言区时以它为基线（custom=True）
    base_preamble = ""
    custom = False
    if not use_mcmthesis:
        if preamble_file:
            base_preamble = preamble_file.read_text(encoding="utf-8")
            custom = True
        else:
            base_preamble = load_template_preamble(DEFAULT_TEMPLATE)
        preamble = build_preamble(control, base_preamble, custom=custom)

    ai_tex_written = False
    if ai_report is not None:
        report_path = ai_report if ai_report.is_absolute() else project / ai_report
        if not report_path.exists():
            raise ConversionError(f"找不到 AI 使用报告：{report_path}")
        report_text, report_cites = strip_latex_cites(report_path.read_text(encoding="utf-8"))
        if report_cites:
            print("[WARN] AI 报告里发现 LaTeX 引用命令并已移除：" + "、".join(sorted(set(report_cites))))
        report_source = report_text.splitlines()
        # 报告标题由生成器统一输出，md 里再写一个会变成重复标题
        if report_source and re.match(r"^#\s+report on use of ai\s*$",
                                      report_source[0].strip(), flags=re.I):
            report_source = report_source[1:]
        report_lines = blocks_to_tex(report_source, {}, {}, set(), report_path.parent,
                                     mcmthesis=use_mcmthesis)
        if use_mcmthesis:
            ai_tex = build_mcmthesis_ai_tex(control, problem_letter, report_lines)
        else:
            ai_tex = build_ai_tex(control, report_lines,
                                  build_preamble(control, base_preamble, custom=custom,
                                                 style="report"))
        (out_dir / "ai-report.tex").write_text(ai_tex, encoding="utf-8")
        ai_tex_written = True

    if use_mcmthesis:
        main_tex = build_mcmthesis_main_tex(
            control, title or "", problem_letter, summary_lines, keywords,
            body_lines, references, toc=toc, summary_header=summary_header,
            ai_attached=ai_tex_written, citation_style=citation_style,
        )
    else:
        main_tex = build_main_tex(control, title or "", problem, summary_lines, keywords,
                                  body_lines, references, preamble, ai_tex_written,
                                  citation_style=citation_style)
    (out_dir / "main.tex").write_text(main_tex, encoding="utf-8")

    return {
        "out_dir": str(out_dir),
        "template": template,
        "control": control,
        "problem": problem_letter if use_mcmthesis else problem,
        "figures_copied": copied,
        "references": len(references),
        "ai_report": ai_tex_written,
        "main_tex": str(out_dir / "main.tex"),
    }


# ---------------------------------------------------------------------------
# 合并（正文 + AI 报告 → 单 PDF，文件名 = 控制号）
# ---------------------------------------------------------------------------

def merge_pdfs(paper_pdf: Path, report_pdf: Path | None, target: Path,
               overwrite: bool) -> dict:
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError as exc:  # pragma: no cover
        raise ConversionError("合并 PDF 需要 pypdf：pip install pypdf") from exc

    if not paper_pdf.exists():
        raise ConversionError(f"找不到正文 PDF：{paper_pdf}")
    # 指定了 AI 报告却没编译出来时必须报错，不能静默合并出一个"缺报告"的提交件
    if report_pdf is not None and not report_pdf.exists():
        raise ConversionError(
            f"找不到 AI 报告 PDF：{report_pdf}——请先编译 ai-report.tex 再合并"
            "（提交件必须包含报告；若本队确未使用 AI，请不要传 --report-pdf）"
        )
    if target.exists() and not overwrite:
        raise ConversionError(f"提交 PDF 已存在：{target}（确认可替换后加 --overwrite）")

    # 用 append() 而不是逐页 add_page()：append 会一并复制 PDF 的
    # 书签（outline）和命名目标（named destinations），否则合并后
    # 目录与图表/章节的交叉引用链接全部失效。
    writer = PdfWriter()
    paper_reader = PdfReader(str(paper_pdf))
    paper_pages = len(paper_reader.pages)
    writer.append(paper_reader)
    report_pages = 0
    if report_pdf is not None and report_pdf.exists():
        report_reader = PdfReader(str(report_pdf))
        report_pages = len(report_reader.pages)
        writer.append(report_reader)

    suffix = target.suffix or ".pdf"
    tmp = target.with_suffix(suffix + ".tmp")
    with tmp.open("wb") as handle:
        writer.write(handle)
    tmp.replace(target)

    size_mb = target.stat().st_size / (1024 * 1024)
    return {
        "pdf": str(target),
        "paper_pages": paper_pages,
        "report_pages": report_pages,
        "total_pages": paper_pages + report_pages,
        "size_mb": round(size_mb, 2),
        "over_25_pages": paper_pages > 25,
        "over_size_limit": size_mb >= 20,   # 官方页面写 20MB（保守口径）
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="美赛论文 Markdown → LaTeX 工程")
    sub = parser.add_subparsers(dest="command")

    convert = sub.add_parser("convert", help="paper.md → LaTeX 工程（默认命令）")
    convert.add_argument("project", type=Path, help="PROJECT_ROOT")
    convert.add_argument("--control", required=True, help="队伍控制号（页眉与提交文件名）")
    convert.add_argument("--out", type=Path, default=None,
                         help="输出目录（默认 <PROJECT_ROOT>/完整论文-LaTeX）")
    convert.add_argument("--title", default=None, help="论文标题（默认取 paper.md 的首个一级标题）")
    convert.add_argument("--problem", default=None, help="Problem Chosen，如 MCM A / ICM E")
    convert.add_argument("--template", choices=["mcmthesis", "builtin"], default=None,
                         help="mcmthesis（默认，MCM_Latex2026 模板）/ builtin（随包 article 基线；"
                              "给 --preamble-file 时默认 builtin）")
    convert.add_argument("--no-toc", dest="toc", action="store_false", default=True,
                         help="mcmthesis：不生成目录（省 1 页；默认生成）")
    convert.add_argument("--summary-header", dest="summary_header",
                         action="store_true", default=True,
                         help="mcmthesis：Summary Sheet 也显示 Team # + Page X of Y 页眉"
                              "（默认开启，符合官方每页页眉要求）")
    convert.add_argument("--no-summary-header", dest="summary_header",
                         action="store_false",
                         help="mcmthesis：隐藏 Summary Sheet 页眉（仅当确认当届规则允许）")
    convert.add_argument("--citation-style", choices=["ieee", "apa"], default="ieee",
                         help="引用风格：ieee（默认，正文 [n] 可点击跳转 References）/ apa（作者-年份）")
    convert.add_argument("--ai-report", type=Path, default=None,
                         help="Report on Use of AI（如 AI_Use_Report.md），单独编译后附在正文之后")
    convert.add_argument("--preamble-file", type=Path, default=None,
                         help="用当届官方模板的导言区替换内置导言区（仅 --template builtin）")
    convert.add_argument("--overwrite", action="store_true", help="允许覆盖非空输出目录")

    merge = sub.add_parser("merge", help="正文 PDF + AI 报告 PDF → 提交 PDF")
    merge.add_argument("--paper-pdf", type=Path, required=True)
    merge.add_argument("--report-pdf", type=Path, default=None)
    merge.add_argument("--out", type=Path, required=True, help="提交 PDF 路径（文件名 = 控制号）")
    merge.add_argument("--overwrite", action="store_true")

    argv = sys.argv[1:]
    if argv and argv[0] not in {"convert", "merge"}:
        argv = ["convert", *argv]
    args = parser.parse_args(argv)

    try:
        if args.command == "merge":
            print(merge_pdfs(args.paper_pdf, args.report_pdf, args.out, args.overwrite))
            return 0
        out_dir = args.out or (args.project / "完整论文-LaTeX")
        title = args.title
        if title is None:
            first = re.match(r"^#\s+(.*)$", (args.project / "paper.md").read_text(
                encoding="utf-8").strip(), flags=re.M)
            if first and not re.fullmatch(r"\s*summary(\s+sheet)?\s*", first.group(1), flags=re.I):
                title = first.group(1).strip()
        template = args.template or ("builtin" if args.preamble_file else "mcmthesis")
        info = to_latex_project(args.project, args.control, out_dir, title, args.problem,
                                args.ai_report, args.preamble_file, args.overwrite,
                                template=template, toc=args.toc,
                                summary_header=args.summary_header,
                                citation_style=args.citation_style)
        print("LaTeX 工程已生成：")
        for key, value in info.items():
            print(f"  {key}: {value}")
        print("\n下一步：")
        print(f"  python {Path(__file__).name} ... 之外，用 latex_paper.py 编译与校验：")
        print(f'  python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" build '
              f'"{info["main_tex"]}" --publish "{args.project / "正文.pdf"}"')
        return 0
    except ConversionError as exc:
        print(f"[FAIL] {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
