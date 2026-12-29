---
name: LaTeX工具
description: 美赛（MCM/ICM）论文的 LaTeX 工具链——把审阅通过的 paper.md 转成 LaTeX 工程、编译出 PDF、按官方硬约束校验（页数/字体嵌入/图表 DPI/子问题覆盖），并合并成单个提交 PDF。当用户说「转 LaTeX」「生成 PDF」「排版提交」时使用。
---

# LaTeX 工具

## 路径与写入

- 当前目录为 `LATEX_TOOL_ROOT`，只读。
- 模板和脚本从本目录读取；论文项目只写入 `PROJECT_ROOT`。
- 官方模板、题目附件和 Skill 文件保持只读；先复制，再填充。
- 默认不覆盖已有输出目录。
- 初始化生成 `latex-project.json`，记录主入口、竞赛配置、模板来源、版本、哈希与资源绑定；不要手工删除或伪造。

## 环境诊断

开始初始化和写作前，按官方模板选择引擎与参考文献后端并执行：

```bash
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" doctor   --engine xelatex --bibliography-backend biber
```

诊断会检查 `latexmk`、所选引擎、BibTeX/Biber、`pypdf`、`pdfimages`、`pdftoppm`。
任一必需项缺失都先报告阻塞，不要写完正文才发现无法编译或校验。

## 模板优先级

1. 用户提供的当届官方 LaTeX 模板项目。
2. 从目标竞赛官方网站取得的当届 LaTeX 模板项目。
3. **`assets/templates/mcmthesis-2026/`（默认）**：用户提供的 MCM_Latex2026
   （mcmthesis v6.3.3 + 2026 修改）——Summary Sheet、`Team # + Page X of Y` 页眉、
   `[H]` 图表、`lstlisting`、`appendices` 都由模板类提供。
4. `assets/templates/mcm-icm/`：极简 article 基线（`--template builtin` 兜底）。

内置模板只在没有官方 LaTeX 模板时使用，不替代当届官方规则。复制官方模板目录时保留其 `.cls`、`.sty`、`.bst`、字体和图片资源，不重写导言区或文档类。
mcmthesis 模板的类文件只读；需要版式微调时改生成后的 `main.tex` 导言区，不修改
`mcmthesis.cls`。完整填充地图见 `../../references/LaTeX模板-mcmthesis-2026.md`。

## 初始化

```bash
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" init \
  "<PROJECT_ROOT>/完整论文-LaTeX" --contest mcm-icm \
  --template "<PROJECT_ROOT>/当届官方LaTeX模板" --main "src/paper.tex" \
  --template-source "<官方模板页面URL>" --template-version "<适用届次或版本>"
```

没有官方模板时同时省略 `--template`、`--main` 和模板元数据。官方模板入口为 `main.tex` 或只有一个顶层 `.tex` 时可省略 `--main`；入口位于子目录或存在多个候选文件时必须按官方说明显式指定，不能猜测。非美赛场景使用 `--contest generic`，且必须提供当届官方模板。初始化后在复制件中填充正文，并把核验后的 BibTeX 条目放入项目；不得修改模板源文件。

技能内置模板名可直接传给 `--template`（无需绝对路径）：

```bash
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" init \
  "<PROJECT_ROOT>/完整论文-LaTeX" --contest mcm-icm \
  --template mcmthesis-2026
```

此时入口是 `main.tex` 填空骨架；`mcmthesis-demo.tex` 与 `figures/`、`code/` 只作参考。
若从 `md_to_latex.py convert` 走自动转换，则只会把 `mcmthesis.cls` 复制进交付目录，
不会带上 demo 资源。

## 绑定代码与图表资源

代码和图表的权威版本保留在 `PROJECT_ROOT`，不要只在 LaTeX 项目中维护第二份。把需要随论文交付的代码或图表复制到 LaTeX 项目后，立即建立哈希绑定：

```powershell
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" bind `
  "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" `
  "<PROJECT_ROOT>/figures" `
  "figs"

python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" bind `
  "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" `
  "<PROJECT_ROOT>/code" `
  "code"
```

权威代码位于项目根目录时也可逐文件绑定，例如把 `<PROJECT_ROOT>/问题1_求解.py` 绑定到现有副本 `code/问题1_求解.py`。命令只在权威来源与现有副本内容一致时写入 `latex-project.json`，不会替用户复制或覆盖文件。权威来源或副本变化后，先重新同步文件，再重跑 `bind`。校验和编译会扫描任意目录中的新增或已修改代码、数据和图像资源，并阻断缺失、未绑定或哈希漂移的副本，不局限于固定目录名。

## 编译

优先使用 `latexmk` 管理交叉引用和参考文献；未安装时，只对不含外部 BibTeX/BibLaTeX 文献库的项目回退为连续两次运行指定引擎。含外部文献库的完整论文必须安装 `latexmk`。默认使用 XeLaTeX，且不启用 shell escape。实际编译在系统临时目录中的完整项目副本执行，真实源码目录保持只读语义；编译后再次比较副本与原始源码哈希，任何改写都会阻断发布。

```powershell
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" build `
  "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" `
  --engine xelatex `
  --timeout 180 `
  --publish "<PROJECT_ROOT>/完整论文.pdf"
```

若官方模板明确要求 LuaLaTeX 或 pdfLaTeX，再改用 `--engine lualatex` 或 `--engine pdflatex`。缺少宏包时报告环境问题，不自动联网安装，也不擅自替换官方文档类。编译日志中的未解析引用、LaTeX/宏包/文档类预警、Overfull/Underfull box 和字体预警默认阻断发布；构建目录可以保留失败产物用于诊断，但不会生成 `PROJECT_ROOT/完整论文.pdf`。

只有已经逐项确认且当届官方规则或用户明确允许的预警，才能用精确正则和具体理由覆盖：

```powershell
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" build `
  "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" `
  --publish "<PROJECT_ROOT>/完整论文.pdf" `
  --allow-warning "Overfull \\hbox \(0\.1pt" `
  --override-reason "已在最终尺寸逐页检查，0.1pt 不造成裁切"
```

构建中间产物固定写入项目根目录的 `build/`，不接受其他 `--output-dir`，避免生成文件混入源码哈希。默认拒绝覆盖已发布 PDF；确认旧版本可以替换时才加 `--overwrite`。每次构建都会在 PDF 旁写入 `.build.json`，记录源码/PDF/模板哈希、工具版本、关键参数、原始命令、告警与覆盖理由。PDF 与清单成对替换，任一替换失败都会恢复旧文件；发布 PDF 只有在清单标记通过时才生成。

## 校验

```bash
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" validate \
  "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" --pdf "<PROJECT_ROOT>/正文.pdf" \
  --contest mcm-icm --quality-checks \
  --questions q1 q2 q3 q4 --min-image-dpi 300 --max-pages 25
```

美赛口径：`--max-pages` 校验的是**正文 PDF 的总页数**（第 1 页即 Summary Sheet），
不接受正文/附录页码参数；AI 使用报告单独编译、合并时附在正文之后，**不参与 25 页校验**。
`--max-pages` 的具体数值以当届官方规则为准，本库不内置永久阈值。

校验器递归读取项目内的 `\input` 与 `\include`，忽略 `verbatim`、`lstlisting`、`minted`、`comment` 和 `\verb` 中的伪命令，并检查：

- 摘要、关键词（`\keywords{}` 命令或 mcmthesis 的 `keywords` 环境均可）和未清理占位符；
- 字词单位、成对的行间公式、非空图/表、PDF 总页数和正文页数；
- 图片文件是否存在，`label` 是否重复，图表是否有题注、真实内容和图表环境外的正文引用；
- `fig:q1-*` 等标签是否覆盖 `--questions` 声明的全部子问题；
- `\cite` 是否能在 BibTeX 或 `\bibitem` 中找到对应条目；
- 手工参考文献是否被正文引用；
- PDF 是否由当前源码构建，源码与 PDF 哈希是否匹配；
- LaTeX 项目中的代码和图表副本是否与 `PROJECT_ROOT` 权威来源绑定且未漂移；
- PDF 空白页、页面尺寸、字体嵌入和内嵌位图 DPI。

MCM/ICM 默认质量目标：至少 8 幅图、图片内嵌 ≥300 DPI、每个子问题至少一幅带 `fig:qN-*` 标签的图。页数上限等官方硬约束从当届规则读取后通过参数传入（`--max-pages`），本库不内置永久阈值。

所有阈值必须是非负数，页数上限和最低 DPI 必须为正数。降低默认质量目标或临时使用 `--no-require-pdf` 跳过 PDF 审计时，必须同时传入 `--override-reason "<官方条款、用户要求或阶段性原因>"`，并由校验报告记录；跳过 PDF 的报告不能用于最终交付。质量校验必须通过 `--questions` 明确列出全部子问题，不能只为问题一集中出图。

安全编译链不启用 shell escape，因此 `\includegraphics` 只直接接受 PDF、PNG、JPG/JPEG。编程手仍可保留可编辑 SVG 源图，但论文引用前必须从同一绘图代码导出 PDF 或 PNG；不要依赖编译期 SVG/EPS 转换。

通过自动校验后仍需用 `pdftoppm` 渲染并打开编译 PDF，抽检摘要页、分页、页眉页脚、字体、公式、表格、图片和参考文献。源码正则、PDF 对象检查或一次成功编译都不能替代版面抽检。

## 从 Markdown 交接（美赛主路径）

本库的论文先以 `paper.md` 写作与审阅，**终稿门禁通过、用户明确要求后**再转 LaTeX：

```bash
python "<SKILL_ROOT>/tools/latex/scripts/md_to_latex.py" convert "<PROJECT_ROOT>" \
  --control 2612345 --problem "MCM A" \
  --template mcmthesis \
  --title "<论文标题>" --ai-report AI_Use_Report.md
```

**默认模板就是 MCM_Latex2026**：转换器复制 `assets/templates/mcmthesis-2026/mcmthesis.cls`
到交付目录，并按该类的体例生成：

| 生成项 | mcmthesis 的做法 |
|---|---|
| Summary Sheet | `# Summary` → `abstract` 环境 + `keywords` 环境，放在 `\maketitle` **之前**；类负责第 1 页排版 |
| 卷首信息 | `\mcmsetup{tcn=<控制号>, problem=<题号字母>}`，不写 `\author` |
| 页眉 | 类自带 `Team # <控制号>` + `Page X of Y`；默认用 `\patchcmd` 让 Summary 页也显示页眉；`\maketitle` 后补 `\pagestyle{main}` 恢复 |
| 目录 | 默认生成（省页用 `--no-toc`） |
| 图 / 表 | `figure[H]` / `table[H]` + booktabs；正文 `Figure N` / `Table N` 自动改写为引用 |
| 参考文献 / 引用 | 默认 IEEE：列表 `[1]` 编号并加 `\hypertarget`，正文 `[n]` 变成可点击 `\hyperlink`；`--citation-style apa` 切换作者-年份 |
| 代码 | `lstlisting`（语言按围栏标记识别） |
| 附录 | `# Appendix A: ...` → `\begin{appendices}` + `\section{}` |
| 末页 | `\label{LastPage}` 供页眉分母使用（不再加载 `lastpage`，避免重复 label） |

老的内置 article 基线仍可用 `--template builtin`（此时才使用 `--preamble-file` 套当届官方导言区）。
mcmthesis 的详细填充地图、`--no-summary-header` 开关、手动补全项与 25 页预算见
**[references/LaTeX模板-mcmthesis-2026.md](../../references/LaTeX模板-mcmthesis-2026.md)**。

转换器还会：切出 Summary、正文标题层级归一（`#` / `##` 两种写法都映射到 `\section`）、
公式/表格/列表/代码转换、按**原生尺寸**置图（绝不放大，保证内嵌 ≥300 DPI），
并生成独立的 `ai-report.tex`（同样用 mcmthesis 类排版）。

随后编译、校验、合并：

```bash
python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" build   "<PROJECT_ROOT>/完整论文-LaTeX/main.tex" --publish "<PROJECT_ROOT>/正文.pdf"   --overwrite            # 重新发布时必须显式加

python "<SKILL_ROOT>/tools/latex/scripts/latex_paper.py" build   "<PROJECT_ROOT>/完整论文-LaTeX/ai-report.tex" --publish "<PROJECT_ROOT>/AI报告.pdf"

python "<SKILL_ROOT>/tools/latex/scripts/md_to_latex.py" merge   --paper-pdf "<PROJECT_ROOT>/正文.pdf" --report-pdf "<PROJECT_ROOT>/AI报告.pdf"   --out "<PROJECT_ROOT>/2612345.pdf"
```

完整流程、冻结语义与常见问题见 `references/终稿导出与交付冻结.md`。
