# 科研绘图模板库

来自 `mathmodel-figure-templates`（已内置，自包含）+ 本库自研 6 个美赛高频图型，共
**17 个**可直接运行的科研绘图模板。

## 用法

```bash
python assets/figure-templates/scripts/render_template.py --list
python assets/figure-templates/scripts/render_template.py paired-raincloud --project <输出目录>
```

渲染器会把模板脚本复制到 `<输出目录>/scripts/` 并在其中运行，输出到 `<输出目录>/outputs/`（PNG/PDF/SVG）。

> **美赛使用前必改**：模板里的配色/尺寸是示例，正式论文请统一改为
> `setup_style(journal="mcm")`（5.9 in、9–10 pt）和 `semantic_color()` 当前 Palette 的语义角色；
> 模板只复用结构与绘图模式，不要直接沿用其色板。

## 模板清单

**通用科研图（11）**：`multiclass-shap-combo`、`paired-raincloud`、`cv-roc-ci`、`taylor-diagram`、`correlation-pairgrid`、`prediction-marginal-grid`、`rf-tpe-surface`、`grouped-corr-split-violin`、`grouped-circular-heatmap`、`urban-park-cooling-combo`、`nature-chord-diagram`

**美赛高频图型（6，自研）**：`geo-hex-map`（地理风险分布，D/E 题）、`sankey-flow`（流向图，E/F 题）、`network-force`（网络图，B/D 题）、`radar-profile`（方案画像，E/F 题）、`parallel-coordinates`（多指标方案排序，E/F 题）、`phase-portrait`（相图，A 题）

说明见 `references/figure-catalog.md`，配方见 `references/plot-recipes.md`。

> 预览图（约 10 MB）未内置；需要时从 `mathmodel-figure-templates/assets/previews/` 复制。
