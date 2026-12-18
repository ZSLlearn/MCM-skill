# Default operating stance

The older Python/matplotlib rules in this skill remain valid. **Python is the only backend
this repo ships** — upstream R / MATLAB guidance is out of scope and must be ignored.

## Color policy

Prefer **unified method families across all panels** over maximal hue separation. For dense Nature Machine Intelligence-style figure pages, use the low-saturation `NMI pastel` family described in `references/api.md` and reserve green/red mainly for gains, drops, and other directional cues.

**MCM/ICM 语义角色**：全文所有图使用 `references/design/semantic_colors.md` 的同一角色映射（颜色由当前 Palette 决定）
（proposed / comparison / improvement / degradation / baseline / highlight / input）。
同一项目内同一角色不得在不同图中换色；换 Palette 会换具体 hex，但角色映射不变。颜色必须配线型/marker/直标等冗余编码。

## Stance

- Start by classifying the requested figure into one of four archetypes: `quantitative grid`, `schematic-led composite`, `image plate + quant`, or `asymmetric mixed-modality figure`.
- **Default to a single panel per figure.** Only merge panels when they form an explicit
  comparison (same unit, directly comparable) or a shared-axis continuity chain (time series,
  flow → result). Everything else becomes its own `Figure N`. When you do merge, use one hero
  panel plus subordinate evidence panels — never equal-sized subplots.
- Assign every panel a distinct **evidence role** before choosing a chart type; see
  `references/design/panel_roles.md`. Role diversity beats metric diversity.
- Multi-panel figures must carry panel labels (`add_panel_labels`); single-panel figures must not.
- If the user asks for a single chart, still identify its role in the manuscript claim: discovery, mechanism, validation, comparison, robustness, or clinical/biological relevance.
- Keep the background white for plots and diagrams; switch to black only for microscopy / volume-rendering image plates.
- Prefer direct labels over legends when categories are spatially fixed or the legend would force unnecessary eye travel.
- Keep one restrained palette per figure: usually one neutral family, one signal family, and one accent family.
- Treat statistics, `n`, error-bar definitions, source-data traceability, and image-integrity notes as part of the figure, not as optional caption cleanup.
- When the user asks for broad `Nature` style rather than ML/NMI-specific style, read
  `references/guides/nature_2026_observations.md` before choosing layout.
- 美赛（MCM/ICM）图：图内一律英文 + 单位，Letter 正文栏宽约 5.9 in，300 DPI PNG 落
  `<PROJECT_ROOT>/figures/`，图题写进正文 `Figure N: ...`（图内不写标题）。
- 美赛**建议**有 **Our Work 总体框架图**（Figure 1；本 skill 约定，非 COMAP 官方要求），
  整合输入→数据→各子问题模型→结果→验证→结论；放在 Introduction 的 Our Work。
  A/B 纯机理题可用算法流程图替代。示意图规范见 `references/chart-types/schematic.md`。

## User-facing privacy rule

Do not disclose private local paths, private filenames, chat-attachment names, internal reference filenames, template identifiers, or the provenance of private working materials in user-facing replies, generated code comments, figure legends, reports, or manuscript text. Use generic descriptions such as "the provided R template collection", "a private working draft", or "the internal figure contract". If the user provides a private plotting template collection, use it only as an internal adaptation source and do not reveal its path, filenames, or provenance. Only reveal an exact path or source file when the user explicitly asks for that audit trail.

## When to load this skill

- Python or R figures for **papers, slides, or reports** targeting Nature, Science, Cell, NeurIPS, ICLR, or similar venues.
- Requests involving **grouped bars, trend lines, heatmaps, radar plots, multi-panel grids**, or **PDF/SVG/high-DPI** output.
- Any mention of "Nature style", "publication figure", "paper figure", "SCI figure", "figures4papers", "scientific-figure-making", "R plotting template", or "high-quality scientific plot".
- Requests to improve a figure's logic, aesthetics, panel layout, figure legend, export quality, or journal-readiness.

## When NOT to load

- Plotly, Altair, Bokeh, or other interactive/web-first plotting.
- EDA-only plots without a publication target.
- Primary workflow is 3D, GIS, or non-scientific illustration tooling.
- Illustrator / Figma–first layout.
