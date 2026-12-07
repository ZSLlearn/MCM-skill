# 语义角色与配色组（角色固定，颜色可选）

> 颜色不是装饰，是**语义编码**。**角色**在所有图中固定（proposed 永远是本文方法），
> **具体 hex** 由当前配色组（palette pack）决定。
>
> 一篇论文锁定一个配色组；不要每张图换组。默认 `mcm`，也可选
> `nature / science / cell / ieee / okabe-ito / wong / general` 或自定义。
>
> 代码入口：`scripts/plot_style.py` 与 `tools/figure/scripts/style_constants.py` 的
> `PALETTE_PACKS` / `use_palette()` / `semantic_color()` / `active_sequence()`。
> HTML 架构图通过 `render_html.py --palette <name>` 注入同一套角色色。

## 1. 语义角色（固定）

| 角色 | 含义 | 用于 | 不要用于 |
|---|---|---|---|
| **proposed** | 本文方法/主模型 | 本文提出的模型、主方案、主流程节点 | 基线、失败、风险 |
| **comparison** | 对照/备选 | 对照方法、备选方案、第二组 | 主结论、改进量 |
| **improvement** | 改进/增益 | 提升、收益、通过验证、正向变化 | 基线、风险 |
| **degradation** | 退化/风险/失败 | 下降、失效、超界、风险、负向变化 | 普通类别、主方法 |
| **baseline** | 基线/参考/中性 | 基线、参考线、背景、无关类别 | 本文方法、改进 |
| **highlight** | 关键结论/被选情景 | 被选方案、关键情景、需要读者注意的点 | 大面积主系列 |
| **input** | 数据/输入/外部信息 | 原始数据、输入、外部信息、数据节点 | 主模型、结论 |
| **text** | 文字/坐标轴 | 文字、轴线、边框 | 数据系列 |
| **background** | 画布背景 | 画布背景 | 数据系列 |

> 上表只定义“什么角色”；具体颜色由当前 palette pack 决定。
> 默认 `mcm` 的角色色见 `PALETTE_PACKS["mcm"]`，其他组见
> `assets/期刊配色方案.md`。用 `semantic_color("proposed")` 取当前组的颜色。

## 2. 使用规则

1. **同一 Palette 下，一个角色全文一个颜色**。不要这张图蓝色代表本文方法、下张图蓝色代表基线；也不要全文混用多个 Palette。
2. **颜色必须配冗余编码**：线型、marker、hatch、直接标注至少一种；红绿不能是唯一区分手段。
3. **主色数量 ≤5**：超过 5 个类别时，优先拆图/合并次要类别；或在同一色族内用明度分层。
4. **改进/退化只用于方向性语义**：不要用绿/红给普通类别上色；普通类别用
   `proposed/comparison/baseline` 或同族明度。
5. **示意图与数据图共用同一套语义色**：输入节点用 `input`，模型节点用 `proposed`，
   验证节点用 `improvement`，风险/边界节点用 `degradation`，决策/输出节点用 `highlight`。
6. **灰度可辨**：导出后生成灰度预览；相邻语义色在灰度下仍要有明度差，必要时加线型/图案。
7. **图注写清映射**：例如 “Blue: proposed model; gray: baseline; green: improvement.”
   不能只靠颜色让读者猜。
8. **不要用 rainbow / jet**；连续数据用 viridis/magma 等感知均匀色带，发散数据用 RdBu_r 且 0 居中。
9. **背景保持白/浅灰**；不要用深色背景（除非图像版/显微图，且不适用于美赛数据图）。
10. **角色固定、配色组可选、项目锁定**：用 `use_palette("mcm"/"nature"/...)`
    切换整组；`semantic_color(role)` 跟随当前组。一篇论文只用一组；
    `figure_plan.md` 记录 `Palette: <name>`，不要每张图混用。

## 3. 多方法/多类别的顺序

当一张图有多个方法/类别且没有明确的主次时，用 `active_sequence()`：

```text
proposed → comparison → input → highlight → baseline
```

默认 mcm 下对应 `#0072B2 → #E69F00 → #56B4E9 → #CC79A7 → #6B7280`；
切换到 nature 等组后，顺序不变，颜色由该组角色映射决定。

- 第一组（本文方法）永远用 `proposed`；
- 第二组（最重要的对照）用 `comparison`；
- 其余组按顺序取色，但不要超过 5 个主色；
- 基线/参考放最后，用 `baseline` 灰色；
- 如果同一模型有多个变体（Small/Base/Large），在同一色族内用明度分层，
  不要给每个变体换一个完全不同的色相。

## 4. 代码用法

```python
import sys
sys.path.insert(0, "utils")
from plot_style import apply_publication_style, export_figure, semantic_color, use_palette

apply_publication_style(journal="mcm", lang="en")   # 默认 mcm 角色组
# use_palette("nature")                              # 换成 nature 角色映射
# use_palette({...}, name="my_team")                 # 自定义角色映射（必须含 7 个核心角色）

ax.plot(x, y_ours, color=semantic_color("proposed"), lw=1.8, label="Our model")
ax.plot(x, y_base, color=semantic_color("baseline"), lw=1.2, ls="--", label="Baseline")
ax.fill_between(x, lo, hi, color=semantic_color("proposed"), alpha=0.15, lw=0)
ax.scatter(x_gain, y_gain, color=semantic_color("improvement"), marker="^", label="Gain")
ax.scatter(x_drop, y_drop, color=semantic_color("degradation"), marker="v", label="Drop")
export_figure(fig, "figures/q1_result", dpi=300, svg=True, grayscale_preview=True)
```

示意图：

```python
from schematic_tools import box, arrow, save_schematic
from style_constants import semantic_color

box(ax, (0.5, 0.8), "Raw data", role="input")
box(ax, (2.0, 0.8), "Preprocessing", role="proposed")
box(ax, (3.5, 0.8), "Validation", role="improvement")
arrow(ax, (0.9, 0.8), (1.6, 0.8))
```

## 5. 灰度与色盲检查

- 用 `export_figure(..., grayscale_preview=True)` 生成灰度预览，逐图确认：
  - 相邻系列在灰度下可分；
  - 绿色/朱红不是唯一区分；
  - 直接标注/图例在灰度下仍可读。
- 严格色盲友好场景用 `use_palette("okabe-ito")` 或 `use_palette("wong")`；
  角色语义保持不变。
- 默认 mcm 下橙 `#E69F00`、天蓝 `#56B4E9`、紫红 `#CC79A7` 对白底对比偏低，
  **必须配文字标注（直标或图例）**；换组后同样要检查该组的低对比色。

## 6. 自检

- [ ] 全文使用同一个 `Palette`（在 `figure_plan.md` 记录），没有每张图换组？
- [ ] 本文方法在所有图中都是 `proposed`（默认 mcm 蓝）？
- [ ] 基线在所有图中都是 `baseline`（默认 mcm 灰/参考样式）？
- [ ] 改进/退化只用 `improvement`/`degradation`，没有滥用到普通类别？
- [ ] 示意图的输入/模型/验证/风险/输出节点颜色与数据图语义一致？
- [ ] 每张图都有颜色映射说明（图注或直接标注）？
- [ ] 灰度预览可区分，红绿不是唯一编码？
- [ ] 没有 rainbow/jet、没有 3D 饼图、没有无信息装饰？

## 7. 相关文件

- `../../SKILL.md`：绘图总流程与面板原则。
- `panel_roles.md`：面板角色与 hero 布局。
- `../chart-types/schematic.md`：示意图类型与 Our Work 框架图。
- `../../../../assets/期刊配色方案.md`：mcm + 7 套可选配色组。
