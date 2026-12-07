# Figure contract before plotting

A publication-quality scientific figure is a visual argument, not an isolated pretty plot. Every figure starts from a claim, an evidence hierarchy, and a review-risk check before code or aesthetics. Before generating or editing code, establish the contract below.

## Backend: Python only

本库只分发 **Python** 工具链：`setup_style.py` / `export_figure.py` / `visual_qa.py` /
`check_figure.py`，以及项目内轻量入口 `scripts/plot_style.py`。

- MATLAB、R 与 `nature_figure_backend.py` 相关内容来自上游仓库，**本库未分发、一律忽略**；
  不要用另一种语言画替代图，也不要因此降低图型选择。
- 缺依赖时：先确认 matplotlib / numpy / pandas / seaborn 是否可用，报出确切阻塞点，
  **不要**改用别的绘图后端蒙混过去。

## One canvas, one claim

同一张画布上的面板必须彼此支撑（明确对比 或 共享坐标轴的连贯关系），
否则**拆成独立 Figure**——默认单面板是本库硬口径，见 `SKILL.md` 的"面板与拆图原则"。

需要合图时，先按 `references/design/panel_roles.md` 给每个面板分配**证据角色**
（setup / 主证据 / 对照 / 消融 / 分层 / 正交验证 / 扰动 / 边界 / 机理），
再决定 hero panel 与不等分布局；**禁止等分 2×2 拼盘**。

## Data-integrity gate

Use all user-provided observations and requested variables unless an exclusion has a scientific or statistical justification or the user explicitly requests a subset. Never reduce data merely to make a plot easier or faster to render. For large point clouds, prefer rasterized marks, hexbin/density representations, aggregation with a stated rule, or another backend-native rendering strategy.

If any row, column, replicate, image, or category is excluded, record the before/after counts, the exact rule, and the reason in the QA notes. Preserve the unmodified source data and never silently select convenient columns to satisfy a template.

## The five-point contract

1. **Core conclusion**: write the one-sentence claim the figure must defend.
2. **Evidence chain**: map each planned panel to its evidence role and the claim; drop panels that do not carry a unique piece of evidence. Use the role table in `references/design/panel_roles.md`.
3. **Archetype**: classify the figure as `quantitative grid`, `schematic-led composite`, `image plate + quant`, or `asymmetric mixed-modality figure`. Schematics follow `references/chart-types/schematic.md`.
4. **Backend**: Python only, for all figure drawing, previewing, exporting, and visual QA.
5. **Journal/export contract**: set final dimensions, editable text, source data, statistics, image-integrity notes, export formats, and **fixed semantic colors** (`references/design/semantic_colors.md`) before styling.

The highest-priority rule is: **the chart serves the scientific logic**. Aesthetic polish, template matching, and complex layout are subordinate to making the core conclusion clear, defensible, and reviewable.

For the full method to convert a request into core conclusion, evidence hierarchy, panel map, and review-risk checks, open `references/figure-contract.md`.
