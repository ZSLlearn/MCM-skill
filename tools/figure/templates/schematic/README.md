# 示意图模板（Mermaid + HTML）

> 按密度选路线：
> - **Mermaid**（`.mmd`）：逻辑/低–中密度，渲染器 `../../scripts/render_mermaid.py`；
> - **HTML/CSS**（`architecture.html`）：高密度 Our Work/系统架构，渲染器 `../../scripts/render_html.py`。
> 规则见 `../../references/chart-types/schematic.md`；语义色见
> `../../references/design/semantic_colors.md`。

## 1. 模板清单

| 模板 | 用途 | 推荐文件名 |
|---|---|---|
| `our_work_framework.mmd` | Our Work 总体框架（论文 Figure 1） | `figures/figure1_our_work.mmd` |
| `data_pipeline.mmd` | 数据准备管线 | `figures/schematic_data_pipeline.mmd` |
| `algorithm_architecture.mmd` | 算法架构/求解流程 | `figures/schematic_qN_algorithm.mmd` |
| `mechanism_feedback.mmd` | 机理/反馈回路 | `figures/schematic_qN_mechanism.mmd` |
| `decision_flow.mmd` | 决策/政策流程 | `figures/schematic_decision_flow.mmd` |
| `architecture.html` | 高密度 Our Work/系统架构 | `figures/figure1_our_work.html` |

Mermaid 图输出 `.mmd`（权威源）+ `.svg` + `.png`；HTML 图输出 `.html`（权威源）+ `.pdf` + `.png`。

## 2. Our Work 架构规划（美赛 + Nature）

### 2.1 内容（必须覆盖）

```text
Problem inputs → Scope/assumptions → Data preparation
  → Q1 model / Q2 model / Q3 model
  → Q1 results / Q2 results / Q3 results
  → Validation (error, sensitivity, stability)
  → Recommendation / special deliverable
```

- 每个节点必须能对应正文的章节、模型、数据或代码；
- 每个子问题必须出现；共享数据/模型要画清楚；
- 有依赖的子问题用虚线并标注意义（如 `Q1 output`）；没有依赖不要硬连；
- 验证必须接收各问结果，再指向结论/建议；不要“模型→建议”直连；
- 特殊交付物（memo / letter / policy brief）作为最终节点。

### 2.2 版式（Nature 风格约束）

| 维度 | 做法 |
|---|---|
| 图级 claim | 一句话：整篇工作如何从输入走到可验证的建议 |
| 阅读方向 | `flowchart LR`，三列：输入/数据 → 模型 → 结果/验证/决策 |
| 分组 | 每个阶段一个 `subgraph`，标签用阶段名；不嵌套超过 1 层 |
| 主边 | 实线 = 数据流/控制流；箭头方向与正文叙述一致 |
| 反馈 | 虚线 = 反馈/可选依赖，必须标注（如 `recalibration`、`Q1 output`） |
| 标签 | 节点 ≤6 个词；只写“谁做什么”，不写公式/数值 |
| 颜色 | `classDef` 语义角色：input/proposed/result/validation/baseline/risk；具体 hex 由 `--palette` 决定（默认 mcm） |
| 装饰 | 不用 3D、阴影、渐变、图标堆砌；留白承担层级 |
| 尺寸 | 5.9 in 正文宽；图内文字最终 ≥7.5 pt |
| 输出 | `.mmd` + SVG + 300 DPI PNG；SVG 文本可编辑 |

### 2.3 常见结构选择

- **Q1–Q3 并行**：数据节点分别连到三个模型，再分别连到三个结果；
- **串行依赖**：`Q1 results -.->|"Q1 output"| Q2 model`（虚线，仅在真实依赖时）；
- **共享数据**：数据节点 → Q1/Q2/Q3（实线，表示同一输入）；
- **政策/决策题**：在结果后加“指标/约束 → 决策规则 → 建议”节点；
- **A/B 纯机理题**：可用一张算法流程图替代 Our Work，不必硬塞数据准备节点。

## 3. 使用流程

### 3.1 Mermaid（逻辑/低–中密度）

1. 复制模板到 `PROJECT_ROOT/figures/`（或直接 `--template` 输出）；
2. 按论文实际工作改节点、边、`classDef`；术语与 `术语表格.md` 一致；
3. 检查 Mermaid 源：

```bash
python "<SKILL_ROOT>/tools/figure/scripts/render_mermaid.py" \
  --template our_work --check
```

4. 渲染：

```bash
python "<SKILL_ROOT>/tools/figure/scripts/render_mermaid.py" \
  --template our_work \
  --palette mcm \
  --out "<PROJECT_ROOT>/figures/figure1_our_work" \
  --formats svg,png --overwrite
```

`--palette` 可选 mcm/nature/science/cell/ieee/okabe-ito/wong/general；
角色语义不变，classDef 颜色按该组角色映射替换。一篇论文锁定一个组。

5. 用 `check_figure.py` 检查 PNG/SVG；在正文 `Figure 1` 引用并写读图指引；
6. 把 `.mmd`、SVG、PNG 一起保留；`.mmd` 是权威源，改了要重新渲染。

### 3.2 HTML（高密度 Our Work/系统架构）

```bash
python "<SKILL_ROOT>/tools/figure/scripts/render_html.py" \
  --template architecture --palette mcm \
  --out "<PROJECT_ROOT>/figures/figure1_our_work" \
  --formats pdf,png --overwrite
```

- 修改 `architecture.html` 的节点/容器/箭头；CSS 变量控制语义色；
- 输出 `.html`（权威源）+ `.pdf`（矢量）+ `.png`（300 DPI）；
- 页面固定 5.9×4.0 in；节点 15–25 个；超过就拆图或加宽到 6.5 in；
- 需要 Chrome/Edge + `pdftoppm`；HTML 不作为提交件。

## 4. Mermaid 安全写法

- 节点 ID 纯 ASCII（`N_PROB`、`N_Q1`），显示文字一律双引号；
- 不在 `subgraph` 内写 `direction`（兼容性差）；
- 边标签双引号；避免在边标签里用 `/`；
- 一个节点至少连一条边；不要留下孤立节点；
- 不用 `click`、外部图标、未安装的 icon pack；
- 颜色/字体由 `mermaid-config.json` + `classDef` 控制，不手改 SVG。

## 5. 与论文的关系

- Our Work 图放在 `### 1.4 Our Work`，编号 Figure 1；A/B 可用算法流程图替代；
- 数据管线放 Data Preparation；算法架构放 Model；机理/反馈放机理/政策分析；
- 图题模板：`Figure 1: Overall framework of our work. ...`；
- 图内不写标题；图题在正文图下方；
- 每张图在正文至少引用一次，并说明“从图中读出什么结构关系”。
