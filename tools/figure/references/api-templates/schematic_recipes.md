# 示意图配方（Mermaid / HTML / Matplotlib 按密度选）

> **Our Work / 结构示意图按密度选路线**：
> - **Mermaid**：逻辑草稿、低–中密度流程图；
> - **HTML/CSS + inline SVG**：图一那种高密度系统架构图；
> - **Matplotlib/TikZ**：示意图 + 定量面板复合图或特殊版式。
>
> 规则见 `../chart-types/schematic.md`；面板角色见 `../design/panel_roles.md`；
> 颜色见 `../design/semantic_colors.md`。图内文字一律英文。

## HTML（高密度架构图）

```bash
python "<SKILL_ROOT>/tools/figure/scripts/render_html.py" \
  --template architecture --palette mcm \
  --out "<PROJECT_ROOT>/figures/figure1_our_work" \
  --formats pdf,png --overwrite
```

- 模板：`templates/schematic/architecture.html`（5 容器、15–25 节点、CSS 变量语义色）；
- 输出 `.html`（权威源）+ `.pdf`（矢量）+ `.png`（300 DPI）；
- `--palette` 与 Mermaid/Matplotlib 使用同一套角色映射；
- 适合：嵌套容器、公式、反馈回路、图例、红圈强调；
- 不适合：简单三步流程（用 Mermaid 更省事）。

HTML 规划规则：

- 容器 = 阶段（输入/数据 → Q1/Q2/Q3 → 验证/决策）；标题条放阶段名；
- 节点 = 模块/公式/输出；每个节点对应正文或代码；
- 实线 = 数据/控制流；红色虚线 = 反馈/重校准；
- 语义色通过 CSS 变量（`--c-input/--c-proposed/...`）注入，不写死；
- 最终尺寸 5.9×4.0 in；节点文字 ≥7.5 pt；超出就拆图或加宽到 6.5 in。

## Mermaid（逻辑草稿 / 低–中密度）

```bash
python "<SKILL_ROOT>/tools/figure/scripts/render_mermaid.py" \
  --template our_work \
  --out "<PROJECT_ROOT>/figures/figure1_our_work" \
  --formats svg,png --overwrite
```

模板：

| 模板 | 输出 |
|---|---|
| `our_work` | `figure1_our_work.mmd/.svg/.png` |
| `data_pipeline` | 数据管线 |
| `algorithm_architecture` | 算法架构/求解流程 |
| `mechanism_feedback` | 机理/反馈 |
| `decision_flow` | 决策/政策流程 |

改图时只改 `.mmd`（节点、边、classDef），再重跑渲染；不要把 SVG/PNG 当唯一源。
`--check` 会查中文、subgraph 内 `direction`、节点 ID 和语义 classDef。

Mermaid 规划规则（美赛 + Nature）：

- **列 = 阶段**：输入/数据 → 模型 → 结果/验证/决策；同一阶段放进一个 `subgraph`。
- **主边 = 数据/控制流**；**反馈/可选依赖 = 虚线**并标注意义；没有真实依赖不画。
- 子问题并行时从数据节点分别连到 Q1/Q2/Q3；有依赖时用虚线并写 `Q1 output` 等。
- 验证节点必须接收各问结果，再指向结论；不要“模型→建议”直连。
- 节点只写结构（谁做什么），不写公式/数值；标签 ≤6 个词。
- 语义色用 `classDef`：input 天蓝、proposed 蓝、result/decision 紫红、validation 绿；
  基线灰、退化/风险朱红。
- `flowchart LR` 默认三列；子问题多或版面窄时用 `TD`，但不要塞成 2×2 拼盘。

## Matplotlib（兜底）

> 先用 `tools/figure/scripts/schematic_tools.py` 的 `new_canvas / box / arrow / row /
> feedback / save_schematic`，不要从零画 patch。

## 1. 公共设置

```python
import sys
sys.path.insert(0, "<SKILL_ROOT>/tools/figure/scripts")

from schematic_tools import new_canvas, box, arrow, row, feedback, save_schematic

# 画布比例按论文栏宽；Our Work 图建议 5.9 x 3.8 in
fig, ax = new_canvas(width_in=5.9, height_in=3.8, xlim=(0, 12), ylim=(0, 7))
```

常用语义角色：

| 节点 | role |
|---|---|
| 原始数据/输入 | `input` |
| 预处理/模型/算法 | `proposed` |
| 对照/备选 | `comparison` |
| 验证/通过 | `improvement` |
| 风险/边界/失败 | `degradation` |
| 决策/输出/建议 | `highlight` |
| 基线/参考 | `baseline` |

## 2. Our Work 总体框架图（论文 Figure 1）

目标：一张图讲清“输入 → 数据/假设 → 三个子问题 → 结果 → 验证 → 建议”。

```python
fig, ax = new_canvas(width_in=5.9, height_in=4.2, xlim=(0, 13), ylim=(0, 7.5))

# 第一列：输入与范围
box(ax, (1.2, 6.3), "Problem inputs\n(data, constraints)", role="input", shape="parallelogram", width=2.1)
box(ax, (1.2, 4.8), "Scope &\nassumptions", role="proposed", width=2.1)
arrow(ax, (1.2, 5.95), (1.2, 5.15))

# 第二列：数据准备
box(ax, (4.1, 5.55), "Data preparation\n(clean, features)", role="proposed", width=2.2)
arrow(ax, (2.25, 4.8), (3.0, 5.35))

# 第三列：三个子问题
box(ax, (7.0, 6.6), "Q1 model", role="proposed", width=1.9)
box(ax, (7.0, 5.5), "Q2 model", role="proposed", width=1.9)
box(ax, (7.0, 4.4), "Q3 model", role="proposed", width=1.9)
for y in (6.6, 5.5, 4.4):
    arrow(ax, (5.2, 5.55), (6.05, y))

# 第四列：结果与验证
box(ax, (9.8, 6.6), "Q1 results", role="highlight", width=1.9)
box(ax, (9.8, 5.5), "Q2 results", role="highlight", width=1.9)
box(ax, (9.8, 4.4), "Q3 results", role="highlight", width=1.9)
for y in (6.6, 5.5, 4.4):
    arrow(ax, (7.95, y), (8.85, y))

box(ax, (9.8, 2.9), "Validation\nerror | sensitivity | stability", role="improvement", width=2.4, height=0.8)
for y in (6.6, 5.5, 4.4):
    arrow(ax, (9.8, y - 0.35), (9.8, 3.35))

# 第五列：结论/建议
box(ax, (12.0, 2.9), "Conclusion &\nrecommendation", role="highlight", width=1.9, height=0.9)
arrow(ax, (10.95, 2.9), (11.05, 2.9))

save_schematic(fig, "figures/figure1_our_work")
```

检查：

- 三个子问题是否都出现？依赖关系是否正确？
- 验证是否单独成节点，而不是“模型→结果”直连？
- 结论/建议是否具体（不是空泛的 “Conclusion”）？
- 每个节点都能对应正文/模型/代码？

## 3. 数据管线图

```python
fig, ax = new_canvas(width_in=5.9, height_in=2.4, xlim=(0, 12), ylim=(0, 4))

box(ax, (1.1, 2.0), "Raw data", role="input", shape="parallelogram")
box(ax, (3.4, 2.0), "Cleaning\n(missing, outlier)", role="proposed")
box(ax, (5.7, 2.0), "Unit / time /\nspace alignment", role="proposed")
box(ax, (8.0, 2.0), "Feature /\nindex construction", role="proposed")
box(ax, (10.4, 2.0), "Model input", role="highlight", shape="database")

for x in (1.95, 4.25, 6.55, 8.85):
    arrow(ax, (x, 2.0), (x + 0.45, 2.0))

# 关键参数/剔除记录
ax.text(3.4, 1.1, "n_before = 12,480 → n_after = 11,930", ha="center", fontsize=7)
save_schematic(fig, "figures/schematic_data_pipeline")
```

## 4. 算法架构图

```python
fig, ax = new_canvas(width_in=5.9, height_in=3.2, xlim=(0, 12), ylim=(0, 6))

box(ax, (1.2, 3.0), "Input", role="input", shape="parallelogram")
box(ax, (3.6, 3.0), "Initialize\npopulation", role="proposed")
box(ax, (6.0, 3.0), "Evaluate\nobjective", role="proposed")
box(ax, (8.4, 3.0), "Update /\nselect", role="proposed")
box(ax, (10.8, 3.0), "Output", role="highlight", shape="database")

for x in (2.05, 4.45, 6.85, 9.25):
    arrow(ax, (x, 3.0), (x + 0.45, 3.0))

# 循环与终止条件
feedback(ax, (8.4, 3.35), (6.0, 3.35), label="until convergence", role="comparison", rad=0.35)
ax.text(8.4, 4.35, "max_iter = 500, tol = 1e-6", ha="center", fontsize=7)
save_schematic(fig, "figures/schematic_q1_algorithm")
```

## 5. 机理/反馈图

```python
fig, ax = new_canvas(width_in=5.9, height_in=3.0, xlim=(0, 10), ylim=(0, 6))

box(ax, (2.0, 4.2), "Intervention", role="highlight")
box(ax, (5.0, 4.2), "State variable", role="proposed")
box(ax, (8.0, 4.2), "Outcome", role="improvement")
box(ax, (5.0, 1.8), "Feedback", role="comparison")

arrow(ax, (2.9, 4.2), (4.1, 4.2), label="+")
arrow(ax, (5.9, 4.2), (7.1, 4.2), label="+")
feedback(ax, (8.0, 3.85), (5.0, 2.15), label="reinforcing", role="comparison", rad=0.35)
feedback(ax, (5.0, 2.15), (2.0, 3.85), label="response", role="comparison", rad=0.35)
save_schematic(fig, "figures/schematic_q2_mechanism")
```

## 6. 决策/政策流程图

```python
fig, ax = new_canvas(width_in=5.9, height_in=3.0, xlim=(0, 12), ylim=(0, 6))

box(ax, (1.3, 4.2), "Scenarios", role="input", shape="parallelogram")
box(ax, (3.8, 4.2), "Indicators", role="proposed")
box(ax, (6.3, 4.2), "Constraints &\ntrade-offs", role="proposed", shape="diamond")
box(ax, (8.8, 4.2), "Decision rule", role="highlight")
box(ax, (11.0, 4.2), "Policy\nrecommendation", role="highlight", shape="database")

for x in (2.2, 4.7, 7.2, 9.7):
    arrow(ax, (x, 4.2), (x + 0.4, 4.2))

ax.text(6.3, 2.9, "If indicator < threshold → scenario B", ha="center", fontsize=7)
save_schematic(fig, "figures/schematic_decision_flow")
```

## 7. TikZ 最小模板（A 线可选）

```latex
\begin{tikzpicture}[
  node distance=8mm and 10mm,
  box/.style={draw, rounded corners, align=center, font=\small, minimum height=7mm},
  data/.style={draw, trapezium, trapezium left angle=70, trapezium right angle=110,
               align=center, font=\small, minimum height=7mm},
  arr/.style={-{Latex[length=2mm]}, thick}
]
  \node[data] (in) {Problem inputs};
  \node[box, right=of in] (pre) {Data preparation};
  \node[box, right=of pre] (model) {Q1--Q3 models};
  \node[box, right=of model] (val) {Validation};
  \node[box, right=of val] (out) {Recommendation};
  \draw[arr] (in) -- (pre);
  \draw[arr] (pre) -- (model);
  \draw[arr] (model) -- (val);
  \draw[arr] (val) -- (out);
\end{tikzpicture}
```

要求：节点/连线与正文、代码一致；字体与正文一致；只导出 PDF/SVG，不截图。

## 8. 导出与自检

```bash
python <SKILL_ROOT>/tools/figure/scripts/render_mermaid.py --template our_work --check
python <SKILL_ROOT>/tools/figure/scripts/check_figure.py figures/figure1_our_work.png figures/figure1_our_work.svg --min-dpi 300
python <SKILL_ROOT>/scripts/figure_audit.py figures --questions q1 q2 q3 --strict
```

- [ ] `.mmd` 源 + SVG + PNG 成对存在，PNG ≥300 DPI，SVG 文本可编辑。
- [ ] 图内全英文、术语与 `术语表格.md` 一致。
- [ ] 没有装饰性模块/连线；每个节点能对应正文或代码。
- [ ] 语义色符合 `semantic_colors.md`；灰度下可辨。
- [ ] 图题、编号、正文引用齐全；Our Work 图是 Figure 1。
