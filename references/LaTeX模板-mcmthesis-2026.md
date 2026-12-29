# MCM_Latex2026（mcmthesis）终稿模板填充指南

> 本模板即用户提供的 `MCM_Latex2026/`：基于 **mcmthesis v6.3.3** 的 2026 修改版。
> 技能内已收录到 `tools/latex/assets/templates/mcmthesis-2026/`，A 线（LaTeX → PDF）
> 默认使用它；老的内置 article 基线保留为 `--template builtin`。

---

## 1. 这个模板在哪里、由谁用

| 位置 | 作用 |
|---|---|
| `tools/latex/assets/templates/mcmthesis-2026/mcmthesis.cls` | 文档类本体（只读，不改） |
| `.../mcmthesis-demo.tex` | 模板作者提供的 O 奖完整示例（结构/表格/子图参考） |
| `.../main.tex` | 给 `latex_paper.py init` 用的填空骨架 |
| `.../figures/`、`.../code/` | demo 用示例资源，**不会**被自动复制进题目交付目录 |
| `MCM_Latex2026/`（仓库根） | 用户原始下载，保持不动，作为溯源 |

`md_to_latex.py convert --template mcmthesis` 只把 `mcmthesis.cls`（和 LPPL `LICENSE`）
复制进 `PROJECT_ROOT/完整论文-LaTeX/`，其余 demo 文件留在技能目录，避免示例图/示例代码
混进正式论文。

---

## 2. paper.md 与 main.tex 的对应关系（填充地图）

转换器会按下面映射自动生成 `main.tex`；生成后仍建议按第 4 节逐项人工检查。

| `paper.md` 里的内容 | 生成到 `main.tex` 的位置 | 说明 |
|---|---|---|
| 首个一级标题（`# 论文标题`） | `\title{...}` | 出现在 Summary Sheet 标题区；正文里重复的标题会被删掉 |
| `# Summary` 章节正文 | `\begin{abstract}...\end{abstract}`，位于 `\maketitle` **之前** | 类会捕获并在第 1 页排版；必须保持这个顺序 |
| `Keywords: a; b; c` | `\begin{keywords}...\end{keywords}`，嵌套在 abstract 内 | 模板用环境而不是 `\keywords{}` 命令 |
| `--control 2612345` | `\mcmsetup{tcn = 2612345}` + 每页页眉 | 不写 `\author`，避免身份信息 |
| `--problem "MCM A"` | `\mcmsetup{problem = A}` | 模板只接受题号字母；`MCM A` / `ICM E` 会被归一为 `A` / `E` |
| 一级/二级标题 | `\section{}` / `\subsection{}` | 自动编号；md 里的手写 `1.` / `4.1` 会被剥掉 |
| `![Figure N: 题注](figures/qN_xxx.png)` 或 `figures/figure1_our_work.png` | `figure[H]` + `\includegraphics` + `\caption` + `\label{fig:...}` | 图按原生尺寸放置，不放大；正文 `Figure N` 自动改写为引用 |
| `Table N: 题注` + pipe table | `table[H]` + booktabs 三线表 + `\label{tbl:table-N}` | 表题在表上方；正文 `Table N` 自动改写为引用 |
| `$$ ... $$` | `\[ ... \]` | 独立公式；行内 `$...$` 原样保留 |
| 代码块 ```` ```python ```` | `lstlisting[language=Python]` | 类已配置 listings；未知语言回退 verbatim |
| `# Appendix A: ...` | `\begin{appendices}` + `\section{...}` | 自动去掉 "Appendix A:" 前缀，由 LaTeX 重新编号 |
| `# References` + 条目 | `\phantomsection` + `\addcontentsline` + `\section*{References}` + `enumerate[label={[\arabic*]}]` | 参考文献进目录/书签，列表编号为 `[1]` `[2]`；保持手工编号/APA 文本，不伪造 `\cite` |
| 文末 | `\label{LastPage}` | 页眉 `Page X of Y` 依赖它；**不要**再加 `lastpage` 宏包，否则重复 label |
| Markdown `---` / `***` / `___` 分隔线 | 忽略 | 只是小节分隔，不转成 `\hrule`，否则会在章节之间出现多余横线 |
| 正文 `Figure N` / `Table N` / `Section N` | 自动改写为 `\ref{}`（可点击） | Summary 里引用正文的 Figure/Table/Section 也会指向同一 label |

### 生成的正文骨架（节选）

```latex
\documentclass{mcmthesis}
\mcmsetup{tstyle = \color{red}\bfseries,
          tcn = 2612345, problem = A,
          sheet = true, titleinsheet = true, keywordsinsheet = true,
          titlepage = false, abstract = true}
...
\title{...}
\begin{document}
\begin{abstract}
...Summary...
\begin{keywords}
...
\end{keywords}
\end{abstract}
\maketitle
\pagestyle{main}          % 模板的 \maketitle 会切回 fancy，必须恢复 main
\tableofcontents
\newpage
\section{Introduction}
...
\label{LastPage}
\end{document}
```

---

## 3. 终稿流程（A 线）

### 0. 环境诊断

```bash
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" doctor \
  --engine xelatex --bibliography-backend biber
```

mcmthesis 模板本身不依赖 biber；只有你把它改成 `biblatex` + `references.bib` 时才需要。

### 1. Markdown → mcmthesis 工程

```bash
python "<SKILL_ROOT>/tools/latex/scripts/md_to_latex.py" convert "<PROJECT_ROOT>" \
  --control 2612345 --problem "MCM A" \
  --template mcmthesis \
  --ai-report AI_Use_Report.md          # 使用了 AI 时
```

常用开关：

| 开关 | 作用 |
|---|---|
| `--no-toc` | 不生成目录，省 1 页；默认生成（模板 demo 的体例） |
| `--citation-style` | 默认 `ieee`：正文 `[n]` 可点击跳转到 References；`--citation-style apa` 改为作者-年份、References 不编号 |
| `--summary-header` / `--no-summary-header` | Summary Sheet 页眉**默认开启**（官方要求每页有 `Team # + Page X of Y`；转换器同时缩小卷首内容的上移量，避免页眉与 Problem Chosen 框重叠）。只有确认当届规则允许空白首页时才用 `--no-summary-header` 关闭 |
| `--overwrite` | 允许覆盖已存在的 `完整论文-LaTeX/` |

### 2. 编译正文

```bash
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" build \
  "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" \
  --publish "<PROJECT_ROOT>/正文.pdf" --timeout 600
```

mcmthesis 首次编译可能触发 MiKTeX 安装宏包，给足超时。构建器默认拒绝任何 warning；
本模板已在导言区加 `microtype` 与 `\emergencystretch=3em` 降低 Overfull 概率，
若仍出现个别无害 Overfull，先改正文断行/改写长词，不要直接用 `--allow-warning` 放行。

### 3. 校验（A 线终审依据）

```bash
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" validate \
  "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" --pdf "<PROJECT_ROOT>/正文.pdf" \
  --contest mcm-icm --quality-checks \
  --questions q1 q2 q3 q4 --min-image-dpi 300 --max-pages 25
```

校验器已兼容 mcmthesis 的 `\begin{keywords}` 环境；页数口径仍是**正文 PDF 总页数
（含 Summary Sheet、目录、References、附录）**，AI 报告单独编译后合并，不参与 25 页。

### 4. 编译 AI 报告并合并

```bash
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" build \
  "<PROJECT_ROOT>/完整论文-LaTeX/ai-report.tex" --publish "<PROJECT_ROOT>/AI报告.pdf"

python "<SKILL_ROOT>/tools/latex/scripts/md_to_latex.py" merge \
  --paper-pdf "<PROJECT_ROOT>/正文.pdf" --report-pdf "<PROJECT_ROOT>/AI报告.pdf" \
  --out "<PROJECT_ROOT>/2612345.pdf"
```

AI 报告同样用 mcmthesis 类排版，页眉是 `Team #控制号 + Page X`（`aimain` 样式），
附在正文之后，不计入 25 页。

合并用 pypdf `append()`，保留正文 PDF 的书签与命名目标；提交件里的目录项、Figure/Table/Section 引用仍可点击。

### 5. 人工抽检（不能省）

```bash
pdftoppm -r 110 -png "<PROJECT_ROOT>/2612345.pdf" 预览/页
```

逐页确认：第 1 页 Summary Sheet、页眉控制号与页码连续、无身份信息、公式/表格不断裂、
图清晰、References 完整、AI 报告在正文之后。

---

## 4. 转换后必须人工填充/检查的项

自动转换只保证结构和常规元素；下面这些需要作者按题目补完或微调：

| 项 | 怎么做 |
|---|---|
| **Summary** | 最后写；1 页以内；含每问数值结果；不要重述题目。模板会把 Summary 排版在首页 |
| **标题** | 可用 `--title` 覆盖；标题过长时手动在 `\title{}` 里断行或缩短 |
| **题号/控制号** | `--problem`、`--control` 已写入 `\mcmsetup`；终稿前核对卷首框 |
| **身份信息** | 全文不得出现姓名/学校/指导教师；`mcmthesis.cls` 的 demo 注释里如有示例信息，不要带进正文 |
| **并排子图** | 自动转换只支持单图。需要并排时按 `mcmthesis-demo.tex` 的 `subfigure` / `floatrow` 写法手工改 `figure` 环境 |
| **复杂表格** | 合并单元格、彩色表头用 `tblr`（模板已加载 `tabularray`）；示例见 demo 的 `tbl3` / `tbl4` |
| **公式对齐/编号** | 需要多行对齐时把 `\[...\]` 改成 `equation` + `aligned`；需要引用公式时加 `\label{eq:...}` |
| **参考文献格式** | 默认 IEEE：`enumerate[label={[\arabic*]}]` 编号，正文 `[n]` 自动生成 `\hyperlink` 跳到对应条目（`--citation-style ieee`，默认）。APA：`--citation-style apa`，正文作者-年份、列表不编号。若要 `biblatex` + `references.bib`：在导言区加 `\usepackage[style=numeric,backend=biber]{biblatex}`，正文改用 `\cite{}`，文末用 `\printbibliography`；此时编译需 `latexmk` + `biber` |
| **附录代码** | 自动用 `lstlisting`；只放核心片段/伪代码，代码也占 25 页 |
| **特殊交付物** | 题目要求 memo / letter 时，参考 demo 的 `memo` / `letter` 环境手工加在正文或附录中（计入 25 页） |
| **AI 报告** | 使用了 AI 才提交；`AI_Use_Report.md` 经 `--ai-report` 生成 `ai-report.tex`，合并到正文之后 |

---

## 5. 25 页预算（mcmthesis 版）

| 部分 | 页数 |
|---|---|
| Summary Sheet | 1（固定） |
| 目录（可选） | 1（`--no-toc` 可省） |
| Introduction + Assumptions + Notation | 2–3 |
| Model Development（各问） | 10–14 |
| Results and Analysis | 4–8 |
| Validation（误差/灵敏度/稳定性） | 2–3 |
| Strengths & Weaknesses + Conclusion | 1–2 |
| References | 0.5–1 |
| Appendix（代码节选/补充表） | 1–3（超页时第一个砍） |

> 目录是否保留由你决定：模板默认生成；页数紧张时用 `--no-toc`。

---

## 6. 模板专属注意事项

1. **Summary/Keywords 必须在 `\maketitle` 之前**。`mcmthesis` 用 `\RenewEnviron{abstract}`
   捕获内容，`\makesheet` 在 `\maketitle` 时排版；顺序反了首页就是空的。
2. **`\maketitle` 后要 `\pagestyle{main}`**。类的 `\maketitle` 会把页面样式切回 `fancy`，
   不恢复就没有 `Team # + Page X of Y` 页眉。
3. **不要把 `lastpage` 宏包和 `\label{LastPage}` 同时用**。模板第 401 行的 `\AImatter`
   或文件末尾的手工 `\label{LastPage}` 二选一；本转换器用后者，避免重复 label 触发构建门禁。
4. **首页页眉**：类默认 `\thispagestyle{empty}`，本 skill 的转换器默认用 `\patchcmd` 改成 `\thispagestyle{main}`，Summary Sheet 也有 `Team # + Page X of Y`；仅当确认当届规则允许时用 `--no-summary-header` 关掉。
5. **题号只放字母**：`\mcmsetup{problem=A}`。写 `MCM A` 会让卷首框显示整串。
6. **图片路径**：转换器保留 md 中的 `figures/` 相对路径（数据图 `qN_*.png`，示意图
   `figure1_our_work.png` / `schematic_*`），不使用类内置 `\graphicspath` 的裸文件名；
   这样校验器能找到文件。
7. **不启用 shell escape**：代码块走 listings/verbatim，不跑 minted/externalize。
8. **不要改模板类**：`mcmthesis.cls` 是只读模板；需要版式微调时改 `main.tex` 导言区
   （转换器已经把可调项集中在那里），或按 `references/美赛论文排版规范.md` 记录理由。
9. **冻结语义**：转换完成即冻结 `paper.md`；之后改 `main.tex` / `ai-report.tex`，
   改完重新 build + validate，不要回头维护两份真源。

---

## 7. 与内置 article 基线的差别

| | `--template mcmthesis`（默认） | `--template builtin` |
|---|---|---|
| 文档类 | `mcmthesis.cls`（已收录） | `article` 12pt |
| 第 1 页 | 模板自带 Summary Sheet（题号/控制号/标题/摘要/关键词） | `\maketitle` + abstract |
| 页眉 | 类自带 `Team # + Page X of Y` | 转换器追加 `fancyhdr` + `lastpage` |
| 目录 | 默认生成 | 不生成 |
| 表格/图 | `[H]`、`lstlisting`、`appendices` | `[htbp]`、`verbatim` |
| 适合 | 想直接使用用户下载的 MCM_Latex2026 模板 | 需要极简、可预测的兜底 |

> 若当届 COMAP 官方发布了新的 LaTeX 模板，仍按“官方模板优先”：用
> `latex_paper.py init --template <官方模板目录>` + `md_to_latex.py convert --template builtin
> --preamble-file <官方导言区>`，或直接把官方模板作为 `mcmthesis` 的替代基线（需先核验
> 其摘要/页眉机制）。
