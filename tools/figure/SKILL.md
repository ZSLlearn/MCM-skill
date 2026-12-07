---
name: 科研可视化工具
description: >-
  从数据剖析到出版级成图的完整可视化工具。先做数据剖析（列类型/样本量/分布/异常值/分组结构/相关性），
  再结合论证目标推荐图型，主动拦截科研画图经典错误，产出**美赛正文级（5.9 in）**成图；
  也可按需套用 Nature / Science / IEEE / Elsevier / PNAS 等期刊风格。覆盖数据 EDA、图表契约、
  选图决策、出版级绘制、程序自检 + AI 读图闭环、多格式
  导出和文件审计。数学建模场景额外支持子问题覆盖检查、建模流程图规范、论文示意图
  （Our Work 总体框架图、数据管线、算法架构、机理/反馈、决策/政策流程；Mermaid 做逻辑草稿，
  HTML/CSS 做高密度架构图，Matplotlib/TikZ 兜底）、
  面板角色/hero panel、语义角色与可选配色组。
  当用户涉及论文配图、科研画图、数据可视化、选图、期刊投稿图、figure、出版级图表、matplotlib、seaborn、
  plotly、误差棒、显著性标注、色盲安全配色、矢量图导出、中文论文图表、多面板、论文示意图、
  总体框架图、技术路线图、算法架构图、机理图、反馈图、决策流程图时使用；
  美赛（MCM/ICM）场景必读本文件——图内一律英文、Letter 栏宽、图题写正文 Figure N。
---

# 科研可视化工具

> 从数据剖析到出版级成图 | **Python（本库唯一分发后端）** | 自检 + AI 读图闭环

## 路径

- `SKILL_ROOT`：math-modeling-skill 仓库根目录（只读）。
- 本文件中所有 `tools/figure/...` 路径均相对于 `SKILL_ROOT`。
- CLI 命令使用 `"<SKILL_ROOT>/tools/figure/scripts/..."` 格式，确保从任何工作目录均可执行。
- Python import 使用 `sys.path.insert(0, os.path.join(SKILL_ROOT, 'tools', 'figure', 'scripts'))` 后导入。

## 概述

本工具融合 nature-figure 的图表契约/面板证据架构/后端路由与 scipilot-figure-skill 的
数据剖析/选图决策/自检闭环，并扩展数学建模特有的子问题覆盖检查、建模流程图和论文示意图。
**永远先思考再画**：

1. 先理解数据再选图——拿到数据先做 EDA，用事实驱动图型选择
2. 先想清楚"这张图要论证什么"——同样数据，不同论点 = 不同图
3. 多面板先分配**证据角色**（setup / 主证据 / 对照 / 消融 / 分层 / 正交验证 / 扰动 / 边界 / 机理），
   再决定 hero panel 与不等分布局，禁止等分拼盘
4. 主动拦截科研画图的经典错误，而不是顺从
5. 维度太多就建议拆图，不硬塞

## 面板与拆图原则（本库硬口径）

- **默认一张图一个面板、只讲一件事。** 不为"显得丰富"而拼多面板。
- 只有两类情形允许合并到同一画布：① **明确对比**（同一量纲、可直接目视比较，且必须
  hero + 从属的**不等分**版面）；② **连贯关系**（共享 x 的时序链、流程→结果链、
  同一模型的多步推导）。
- 其余一律**拆成独立 Figure**，用正文的 Figure N / Figure N+1 承载——美赛 25 页预算里，
  两个说清楚的单面板图，胜过一个说不清的四宫格。
- 多面板必须启用面板编号（`add_panel_labels`，小写 a/b/c 或 (a)(b)），单面板禁止面板编号。
- 禁止：默认 2×2 等分拼盘、一图多论点、把互不支撑的结果堆进同一画布、双 Y 轴硬凑同图。

**数据图范围**：折线、柱状、散点、箱线/小提琴、热力图、误差棒、分布图、相关性矩阵、雷达图、
3D 曲面、多面板组合。

**示意图范围**：Our Work 总体框架图（本 skill 推荐，非 COMAP 官方硬性要求）、数据管线图、算法架构图、机理/反馈图、决策/政策流程图。
示意图属于方法与结构示意，**不占用数据图配额**，也不替代结果图。按密度选路线：
**Mermaid**（逻辑/低–中密度）用 `scripts/render_mermaid.py` 输出 `.mmd + .svg + .png`；
**HTML/CSS**（高密度 Our Work/架构图）用 `scripts/render_html.py` 输出 `.html + .pdf + .png`；
Matplotlib/TikZ 只作复合图/特殊版式兜底。完整规范见
`references/chart-types/schematic.md`；配方见 `references/api-templates/schematic_recipes.md`。

**面板角色与布局**：多面板图必须先分配证据角色、再定 hero panel 与不等分布局，见
`references/design/panel_roles.md`。**语义角色 + 配色组**见 `references/design/semantic_colors.md`。

**额外覆盖建模流程图**：总体/子问题方法流程图走 `references/chart-types/flowchart.md`；
它服从 `schematic.md` 的上位规范。

## 工作流

### 第 1 步：数据剖析

```bash
python "<SKILL_ROOT>/tools/figure/scripts/profile_data.py" data.csv --group group --group condition
```

输出：每列类型、样本量、缺失率、连续列描述统计 + 偏度 + 异常值、分组样本量分布、相关性矩阵、初步图型建议。
不会读报告？查 `tools/figure/references/guides/data_profiling.md`。

**重点核对**：列类型识别对不对？每组 n 是多少？是否高度偏态？是否需要对数轴？

**数学建模场景**：从题目分析报告提取全部子问题并规范为 `q1…qN`，按子问题核对行列、类型、缺失、
分组样本量、分布、异常值和单位。

### 第 2 步：图表契约

在选图之前，先填写五点契约（详见 `tools/figure/static/core/contract.md`）：

1. **核心结论**：一句话写出这张图必须捍卫的论点
2. **证据链**：每个面板对应论点的哪个证据环节；多面板先分配角色
   （setup / 主证据 / 对照 / 消融 / 分层 / 正交验证 / 扰动 / 边界 / 机理），
   见 `references/design/panel_roles.md`
3. **版型**：quantitative grid / schematic-led composite / image plate + quant / asymmetric mixed-modality；
   多面板必须是 hero + 从属的**不等分布局**，禁止等分 2×2
4. **后端**：Python（本库只分发 Python 工具链）
5. **期刊/导出规范**：最终尺寸、可编辑文字、源数据、统计口径、导出格式、**语义角色 + 当前配色组**
   （见 `references/design/semantic_colors.md`）

### 第 3 步：选图决策

**永远先选图型，再画图。** 图型选错，画得再好看也没用。

基于第 1、2 步的事实，查 `tools/figure/references/chart-types/chart_selection.md` 的决策框架：

- **按数据形态选图**：连续变量看分布→直方图/KDE/箱线，分类+连续看比较→箱线/柱状，两连续看关系→散点+回归，时间趋势→折线，多变量相关→热力图/pairplot
- **按论证意图选图**：同一批数据，不同论点→不同图（"整体差异"用箱线，"动态变化"用折线，"个体差异"用散点）
- **给出推荐 + 简短理由 + 1-2 个备选**
- 数据维度过多（分组组合 > 12）→ **明确建议拆图**
- 用户指定图型不适合数据 → **善意指出问题并说明更好的选择**（如 n<10 要画均值柱→建议箱线/stripplot）
- 数学建模场景：查 `chart_selection.md` 末尾的"数学建模场景速查"表
- **图型多样**：全文图型种类 ≥ 3 种，避免全部柱状或全部折线；每个面板回答唯一问题，不重复展示相同数据（详见 `design_theory.md` §11 反冗余清单）
- **示意图**：Our Work 总体框架图、数据管线、算法架构、机理/反馈、决策/政策流程不在数据图决策内，
  按 `references/chart-types/schematic.md` 选择；建议有一张 Our Work 总体框架图（Figure 1，本 skill 约定，非 COMAP 硬性要求）
- **图型计划**：先写 `figure_plan.md`，把每个子问题的结果图、示意图、源数据与面板角色列清楚，
  再开始画；不要画到哪算哪

### 第 4 步：查版面规范

美赛先查 `tools/figure/references/quality/journal_specs.md` 的 **MCM/ICM 段**：
正文宽 **5.9 in**、图内文字按最终尺寸 ≥7.5 pt、≥300 DPI、图内全英文。
只有确实在准备期刊投稿时，才看 Nature / Science / IEEE 等期刊段；不要把期刊
3.5 in 单栏、7 pt 密集排版直接搬进美赛论文。

### 第 5 步：配环境

**Python**：

```python
import sys, os
sys.path.insert(0, os.path.join(SKILL_ROOT, 'tools', 'figure', 'scripts'))
from setup_style import setup_style
setup_style(journal='mcm', lang='en')                # 美赛默认：5.9 in 正文宽 + 9-10 pt
setup_style(journal='nature', lang='en')             # 仅作期刊风格参考
setup_style(journal='general', lang='zh', serif_for_zh=True)   # 中文场景（非美赛）
```

`SciencePlots` 装了自动用，没装回退到内置预设。**美赛默认用 `journal='mcm'`**；
`nature` 的 3.5 in / 7 pt 只适合期刊单栏，不要直接用于美赛正文。
需要换**配色组**时用 `setup_style(journal='nature'/'science'/...)`，或在项目内
`from plot_style import use_palette; use_palette("nature")`；一篇论文锁定一个组。

**画图时的项目内轻量入口**是根目录的 `scripts/plot_style.py`（复制到 `PROJECT_ROOT/utils/`，
编程手说明 5.1 节），两者共用同一套色板与尺寸口径；本目录的 `setup_style.py` 用于
skill 侧一次性设样式与字体诊断（`python .../setup_style.py --list-fonts`）。

### 第 6 步：绘制

按 `tools/figure/references/api-templates/plot_recipes.md` 对应章节的配方画。每节都有可直接复制的代码 + 常见坑。

**Python** 画图时强制做到：
- `figsize=(目标宽, 目标高)` 单位英寸——直接定最终尺寸
- 用当前配色组的语义角色 `semantic_color("proposed"/"baseline"/"improvement"/...)`，
  不要每张图自己配一套；类别色 ≤5，配合线型/marker 冗余编码
- 多面板先写角色表，再用 hero + 从属的不等分布局（`publication_subplots(width_ratios=...)`）
- 误差棒/阴影要在图注交代是 SD / SEM / 95% CI + n

数学建模场景：**默认单面板**（见上文"面板与拆图原则"）。确需多面板时按证据角色思考——
setup / 主证据 / 对照 / 消融 / 分层 / 正交验证 / 扰动 / 边界 / 机理（见 `panel_roles.md`），
每类内部图型要有变化，全文图型种类建议 ≥ 3 种。
文件命名：数据图 `qN_*.png`；示意图 `figure1_our_work.*`（Our Work Figure 1）、
`schematic_qN_<type>.*`（数据管线/算法/机理/决策），详见 `schematic.md`。

### 第 7 步：自检闭环（三层全过）

1. **语义层**：`tools/figure/references/design/viz_pitfalls.md` 18+ 条避坑清单——图型/配色/误差是否踩坑
2. **形式层**：`tools/figure/references/quality/publication_checklist.md` 形式合规（尺寸、DPI、字号、误差交代）
3. **视觉层**：
   - **Python**：`tools/figure/scripts/visual_qa.render_preview(fig, 'figs/_preview.png')` 渲预览，`tools/figure/scripts/visual_qa.audit_layout(fig)` 程序抓缺字/裁切/重叠
   - 用 Read 工具读 PNG，对照 `tools/figure/references/quality/visual_review.md` 的 8 项清单核对
   - 发现问题 → 回改 → 重渲 → 再读，最多 3 轮

### 第 8 步：导出

**Python**：

```python
import sys, os
sys.path.insert(0, os.path.join(SKILL_ROOT, 'tools', 'figure', 'scripts'))
from export_figure import export_figure
export_figure(
    fig, basename='figs/fig1',
    formats=['pdf', 'svg', 'png'],
    size_inches=(5.9, 3.69),
    dpi=300,
    grayscale_preview=True,
)
```

**本库交付口径**：正式图放 `<PROJECT_ROOT>/figures/`，至少 300 DPI PNG（编程手说明）；
数据图建议加 `formats=['svg']`；**示意图必须同时导出 SVG + ≥300 DPI PNG**，
SVG 保留可编辑文本。轻量路径用 `scripts/plot_style.py` 的
`export_figure(fig, 'figures/q1_xxx', dpi=300, svg=True)`；
示意图按密度选路线：

```bash
# Mermaid：逻辑/低–中密度
python "<SKILL_ROOT>/tools/figure/scripts/render_mermaid.py" \
  --template our_work --out "<PROJECT_ROOT>/figures/figure1_our_work" \
  --formats svg,png --overwrite

# HTML/CSS：高密度架构图（多容器、公式、反馈、强调）
python "<SKILL_ROOT>/tools/figure/scripts/render_html.py" \
  --template architecture --palette mcm \
  --out "<PROJECT_ROOT>/figures/figure1_our_work" \
  --formats pdf,png --overwrite
```

Mermaid 输出 `.mmd + .svg + .png`；HTML 输出 `.html + .pdf + .png`；
Matplotlib 兜底才用 `schematic_tools.save_schematic(...)`。

### 第 9 步：文件审计

两个脚本职责不同，按顺序执行：

```bash
# 1. 编程手自检：文件格式/DPI/字体合规（每张图都过）
python "<SKILL_ROOT>/tools/figure/scripts/check_figure.py" "<PROJECT_ROOT>/figures" --strict

# 2. 代码实现门禁：子问题覆盖 + 中文图名 + 三类检验图（阶段切换时执行）
python "<SKILL_ROOT>/scripts/figure_audit.py" "<PROJECT_ROOT>/figures" --questions q1 q2 ... qN --strict

# 3. 若团队采用本 skill 的 Our Work / figure_plan 约定，终稿再加：
python "<SKILL_ROOT>/scripts/figure_audit.py" "<PROJECT_ROOT>/figures" --questions q1 q2 ... qN \
  --strict --require-our-work --require-plan
```

- `check_figure.py`：检查单张图的格式合规性（DPI、字体、尺寸、矢量格式），编程手每次导出后自检用。
- Mermaid 源先用 `render_mermaid.py --template <name> --check`；输出 `.mmd + .svg + .png` 后再跑 `check_figure.py`。
- HTML 源用 `render_html.py --template architecture --palette ...` 输出 `.html + .pdf + .png`；`check_figure.py` 同时检查 PDF/PNG。
- `scripts/figure_audit.py`：本库门禁脚本，检查子问题覆盖、中文图名、error/sensitivity/stability
  三类检验图、Our Work 总体框架图（可选 `--require-our-work`）、示意图 SVG/PNG 配对与
  `figure_plan.md`（可选 `--require-plan`），由门禁审查（`tools/review`）与独立审查 agent 调用。

## 主动拦截（顾问职责）

发现用户需求触发以下错误时，**先说明再给替代方案，不要默默照做**。完整清单见
`tools/figure/references/design/viz_pitfalls.md`。

| 错误 | 后果 | 替代方案 |
|---|---|---|
| n<10/组 还想画均值柱 | 掩盖分布、掩盖 n | 箱线 + stripplot |
| 双 Y 轴显示无关变量 | 视觉假相关 | 拆成上下子图共享 x |
| 用饼图展示占比 | 人眼判角度差长度 3 倍 | 横向柱状（按值排序） |
| 3D 柱 / 3D 饼 | 视角扭曲数值 | 2D 柱、热力图 |
| 比例图 Y 轴不从 0 起 | 误导小差异 | 从 0 起或用 log |
| x 是分类却用折线连均值 | 暗示假连续 | 散点/点图/柱状 |
| rainbow / jet 色图 | 感知不均匀 | viridis / magma / RdBu_r |

尊重用户最终决定，但**留下明确的劝阻记录**。

## 参考文档

`tools/figure/references/` 下文档——**按需读，不要一次全读**：

### 选图与决策

| 文档 | 何时读 |
|---|---|
| `chart-types/chart_selection.md` | **每次选图必读**——决策框架、不同论点→不同图 |
| `chart-types/schematic.md` | **画论文示意图必读**——Our Work 总体框架图、数据管线、算法架构、机理/反馈、决策流程 |
| `chart-types/flowchart.md` | 需要画总体/子问题建模流程图时读——样式、生成路线、导出与自检 |
| `design/panel_roles.md` | **多面板图必读**——9 种证据角色、hero panel、不等分布局、合图必要性测试 |
| `guides/figure_contract.md` | 多面板图的契约工作流——核心结论→证据链→面板映射→审稿人风险 |

### 配方与模板

| 文档 | 何时读 |
|---|---|
| `api-templates/plot_recipes.md` | 各类图完整配方（含数学建模专用模式） |
| `api-templates/schematic_recipes.md` | Mermaid / HTML / Matplotlib 按密度选路线的配方 |
| `scripts/render_mermaid.py` | Mermaid 渲染器：`.mmd` → SVG/PNG（300 DPI） |
| `scripts/render_html.py` | HTML 渲染器：`.html` → PDF/PNG（300 DPI） |
| `templates/schematic/` | Mermaid 模板 + `architecture.html` 高密度模板 + 配置 |
| `scripts/schematic_tools.py` | Matplotlib 兜底 helper：new_canvas / box / arrow / row / feedback / save_schematic |
| `guides/tutorials.md` | 端到端可运行教程——分组柱状/收敛曲线/热力图/森林图 |
| `api-templates/api.md` | 可复用辅助函数（make_grouped_bar/make_trend/make_heatmap 等） |
| `api-templates/template_catalog.md` | CSV 驱动模板——ROC/热力图/收敛曲线 |

### 自检与合规

| 文档 | 何时读 |
|---|---|
| `design/viz_pitfalls.md` | 自检前必读——18+ 条避坑清单 |
| `quality/qa_contract.md` | 交付前 QA 契约——统计图注最小模板 |
| `quality/publication_checklist.md` | 投稿前最后过形式合规清单 |
| `quality/visual_review.md` | 出图后视觉自检——AI 读图 8 项清单 |

### 设计与布局

| 文档 | 何时读 |
|---|---|
| `design/design_theory.md` | 配色/字体/布局/导出理论 |
| `design/panel_roles.md` | 面板角色、hero panel、不等分布局 |
| `design/semantic_colors.md` | **语义角色 + 可选配色组**——proposed / comparison / improvement / degradation / baseline / input 等 |
| `guides/nature_2026_observations.md` | Nature 页面布局原型——示意图主导/非对称/密集分类 |
| `chart-types/chart_types.md` | 雷达/3D/散点等高级图型 |
| `design/common_patterns.md` | hero panel 等布局模式 |
| `guides/figure_legend_conventions.md` | 图注写作规范——结构/时态/自足/进阶 |

### 数据与工具

| 文档 | 何时读 |
|---|---|
| `guides/data_profiling.md` | 读不懂 `profile_data.py` 输出 |
| `quality/journal_specs.md` | 不确定目标期刊的栏宽/字号/DPI/字体 |
| `guides/asset_adaptation.md` | 复用模板时的数据映射规则 |

## 依赖

```
matplotlib>=3.7
seaborn>=0.13
plotly>=5.18
pandas>=2.0
numpy>=1.24
scipy>=1.10
Pillow>=10.0
SciencePlots>=2.1      # 可选
pypdf>=4.0             # 可选；字体嵌入检查
kaleido>=0.2.1         # 可选；plotly 导出
```

可选依赖缺失时优雅降级并提示。

## 核心原则

1. **按最终尺寸出图，不二次缩放**——figsize 直接设论文实际尺寸
2. **矢量优先**——折线/柱状/散点/热力/误差棒 → PDF/SVG，不用 JPEG；示意图必须 SVG + PNG 成对
3. **配色对色盲友好且语义固定**——用 `semantic_color()` 的固定角色色 + 冗余编码 + 灰度预览，不每张图自配一套
4. **字号可读**——美赛正文标签/刻度 8–10 pt，最小 ≥7.5 pt；示意图节点文字同样 ≥7.5 pt。期刊密集多面板才用 7–9 pt / 最小 6 pt
5. **误差必有交代**——图注必须写清误差类型、样本量 n、检验方法、显著性符号定义
6. **图型多样**——同一道题的全部图应覆盖 ≥ 3 种不同图型（如折线、柱状、散点、热力图、箱线、直方图、雷达图等），避免全部是柱状图或全部是折线图；每个面板必须回答一个唯一的问题，不得用不同图表形式重复展示相同数据（详见 `design_theory.md` §11 反冗余清单）
7. **一图一 claim，多面板按角色**——先写图级 claim，再选最小充分的面板角色集；hero 给决定性证据，禁止等分拼盘
8. **Our Work 总体框架图是推荐质量约定，非 COMAP 官方要求**——建议整合“输入→数据/假设→各子问题模型→结果→验证→结论/建议”，放在 Introduction 的 Our Work，编号 Figure 1；C–F/多子问题题强烈建议，A/B 可用算法流程图替代

## 何时加载

| 情形 | 读取 |
|---|---|
| 画图 | 本文件 `tools/figure/SKILL.md` |
| 不确定用什么图 | `tools/figure/references/chart-types/chart_selection.md` |
| 画论文示意图 / Our Work 总体框架图 | `tools/figure/references/chart-types/schematic.md` + `api-templates/schematic_recipes.md` + `templates/schematic/` |
| Mermaid 渲染 | `tools/figure/scripts/render_mermaid.py`（`--template our_work`） |
| 高密度 HTML 架构图 | `tools/figure/templates/schematic/architecture.html` + `scripts/render_html.py` |
| 多面板 / hero panel / 不等分布局 | `tools/figure/references/design/panel_roles.md` |
| 配色不确定 | `tools/figure/references/design/semantic_colors.md` + `assets/期刊配色方案.md` |
| 需要图表函数 | `tools/figure/references/api-templates/plot_recipes.md` |
| 交付前 | `tools/figure/references/quality/publication_checklist.md` |
| MATLAB 出版绘图 | `references/roles/编程手/scripts/apply_publication_style.m` + `export_publication_figure.m` |
