# 论文示意图规范（Our Work / 数据管线 / 算法架构 / 机理 / 决策）

> 示意图回答“**工作怎么组织、数据怎么流、模型为什么这样搭**”，不是“数据长什么样”。
> 它与数据图并列，**不占**数据图的选图配额，也不能替代每个子问题的结果图。
>
> 本文件是 `flowchart.md` 的上位规范：`flowchart.md` 只管“总体/子问题建模流程图”；
> 本文件覆盖论文里所有结构性示意图，尤其是 **Introduction 的 Our Work 总体框架图**。
>
> **输出路线（按密度选）**：
> - **Mermaid**：逻辑草稿 / 低–中密度流程图，`.mmd` → SVG/PNG；
> - **HTML/CSS + inline SVG**：**高密度 Our Work / 系统架构图**，`.html` → PDF/PNG；
> - **Matplotlib/TikZ**：示意图 + 定量面板复合图、特殊版式或 LaTeX 字体一致性要求。
> 三者的角色语义保持一致，只是布局能力不同；不要为了“高级”把简单流程硬做成高密度。

## 1. 五类示意图

| 类型 | 回答的问题 | 典型内容 | 放在哪里 |
|---|---|---|---|
| **Our Work 总体框架图** | “整篇论文做了什么、各部分怎么接起来？” | 题目输入 → 数据/预处理 → 子问题拆解 → 模型/算法 → 结果 → 验证 → 结论/建议 | **Introduction 的 Our Work（Figure 1）** |
| **数据管线图** | “原始数据怎样变成模型输入？” | 原始数据 → 清洗 → 缺失/异常处理 → 特征/指标 → 训练/求解输入 | Data Preparation 或 Model Development 开头 |
| **算法架构图** | “算法由哪些模块组成、在哪循环/分支？” | 模块、循环、判断、数据流、并行/迭代、终止条件 | 对应子问题的 Model / Algorithm 小节 |
| **机理/反馈图** | “为什么会这样？反馈回路在哪？” | 因果链、正/负反馈、库存-流量、传播路径、干预点 | 机理模型、系统动力学、政策分析 |
| **决策/政策流程图** | “从情景到建议怎么走？” | 情景设定 → 指标评价 → 约束/权衡 → 决策 → 建议/适用范围 | Results、Policy Recommendation 或特殊交付物（memo/policy brief） |

**选择规则**：

- **Our Work 总体框架图是本 skill 的质量约定，不是 COMAP 官方硬性要求。**
  建议每篇论文有且只有一张（Figure 1）；C–F 题、多子问题题、数据/政策题**强烈建议**；
  A/B 纯机理题**可选**，可用 Model Development 的算法流程图替代。
- 其他四类只在对应章节确实需要“结构解释”时画；不要为了凑图重复画同一流程。
- 一张示意图只回答一个结构问题。要同时讲“数据流 + 算法 + 政策”，优先拆成两张，
  或用一张总体框架图 + 若干局部示意图。

## 2. Our Work 总体框架图（推荐，非官方强制）

### 2.1 它必须整合什么

按论文实际工作，从左到右（或从上到下）覆盖：

```text
Problem / Inputs
   │  (题面附件、外部数据、参数、约束)
   ▼
Scope & Assumptions
   │  (范围界定、关键假设、单位/口径)
   ▼
Data Preparation ──────────────┐
   │  (清洗、缺失/异常、特征/指标) │
   ▼                            │
Question 1 → Model/Algorithm ──┤
Question 2 → Model/Algorithm ──┼──→ Results (per question)
Question 3 → Model/Algorithm ──┤
   │                            │
   ▼                            ▼
Validation (error / sensitivity / stability)
   │
   ▼
Conclusion / Recommendation / Special deliverable
```

要求：

1. **每个节点都能对应到正文的真实章节、模型或代码**；不得出现没有依据的模块。
2. **子问题必须显式出现**，并画出依赖关系（并行、串行、共享数据/模型）。
3. **验证环节必须出现**（error / sensitivity / stability），不能只画“模型→结果”。
4. **输出必须具体**：数值结论、方案、政策建议、特殊交付物（memo/letter/policy brief）。
5. 如果某问的输出是下一问的输入，必须画出箭头；没有依赖就不要硬连。
6. 图内文字**全英文**、术语与 `术语表格.md` 一致；节点标签建议 ≤ 6 个词。

### 2.2 放在论文哪里

- 位置：`## 1. Introduction` 下的 `### 1.4 Our Work`（在 Problem Restatement 与 Roadmap 之后）。
- 编号：**Figure 1**（全文第一张图），正文必须先引用再出现图。
- 图题模板：

```text
Figure 1: Overall framework of our work. The framework integrates problem inputs,
data preparation, the models for Questions 1–3, validation, and the final recommendations.
```

- 正文必须有一句“读图指引”，例如：

```text
Figure 1 summarizes the overall workflow. The three sub-problems share the same
preprocessing pipeline but use different models; Section 7 reports the validation
that supports the final recommendation.
```

### 2.3 版式（MCM + Nature 规划）

**一图一主张**：Our Work 图的主张是“整篇工作如何从输入走到可验证的建议”。
Nature 风格的克制 + MCM 的可读性：层级清楚、边少、标签短、语义角色固定（颜色随 Palette）。

推荐 Mermaid 结构（三列，左到右）：

```text
[Inputs, scope and data]  →  [Sub-problem models]  →  [Results, validation, decision]
  Problem inputs              Q1 model                 Q1 results
  Data preparation            Q2 model                 Q2 results
                              Q3 model                 Q3 results
                                                       Validation (error/sensitivity/stability)
                                                       Recommendation
```

- **列 = 阶段**：输入/数据 → 模型 → 结果/验证/决策；同一阶段放进一个 `subgraph`。
- **主边 = 数据/控制流**（实线）；**反馈/可选依赖 = 虚线**，且必须标注意义
  （如 `Q1 output`、`recalibration`）。没有真实依赖就不要画。
- 子问题并行时，从数据节点分别连到 Q1/Q2/Q3；如果 Q1 的输出喂给 Q2，用虚线并标注。
- 验证节点必须接收各问结果，再指向结论/建议；不要把“模型→建议”直连。
- 节点只写**结构**（谁做什么），不写公式/数值；数值结果留给 Results 图。
- 图内全英文、标签 ≤ 6 个词；不使用 3D、阴影、渐变、图标堆砌。
- 单面板、整页宽（MCM 正文栏宽约 5.9 in），不适用“多面板编号”。
- 只有真实分支才用菱形；否则用矩形/圆角矩形，避免“为了像流程图而加判断”。

Mermaid 布局规则：

- `flowchart LR` 或 `flowchart TD`；Our Work 推荐 `LR`（三列），子问题多时可用 `TD`。
- `subgraph` 只嵌套 1 层；不要在 subgraph 内用 `direction`（兼容性差）。
- 节点 ID 用纯 ASCII；显示文字一律双引号；边标签也双引号。
- 语义角色用 `classDef`：input/proposed/result/decision/validation/baseline/risk；
  具体 hex 由 `--palette` 决定（默认 mcm：input 天蓝、proposed 蓝、result/decision 紫红、
  validation 绿、baseline 灰、risk 朱红）；颜色映射写在图注或正文。
- 输出 `.mmd` 源文件 + SVG + ≥300 DPI PNG；SVG 保留可编辑文本。

## 3. 其余四类示意图

### 3.1 数据管线图

- 只画真实存在的数据处理步骤；每一步写清输入→输出与关键参数。
- 必须标出：缺失值处理、异常值处理、单位统一、时间/空间对齐、特征/指标构造。
- 若做了数据剔除，标 `n_before → n_after` 与规则；不得静默删数据。
- 与 Data Preparation 章节的表格一一对应。

### 3.2 算法架构图

- 模块按“输入 → 处理 → 输出”排列；循环要画出终止条件，分支要写判断条件。
- 每个模块名与正文/代码中的函数或类名可对应（不必写代码名，但要能追溯）。
- 标注关键超参数（种群规模、迭代次数、学习率、窗口长度）或指向参数表。
- 不要画“万能黑箱”；读者应能看出算法在哪里迭代、在哪里比较、在哪里输出。

### 3.3 机理/反馈图

- 节点是变量/状态/主体，边是因果或物质/信息流；正负反馈用符号或线型区分。
- 每条边尽量有方向与含义（增加/减少/促进/抑制）；不要只画无标签箭头。
- 反馈回路要能对应到方程、规则或代码；不能只画概念。
- 若用于政策题，标出可干预点（policy lever）与受影响变量。

### 3.4 决策/政策流程图

- 从情景/输入 → 评价指标 → 约束/权衡 → 决策规则 → 建议/适用范围。
- 明确“谁决策、依据什么、在什么条件下成立”；不要画成空泛的“分析→建议”。
- 若题目要求 memo / letter / policy brief，图中应出现该交付物节点。

## 4. 命名、导出与追溯

### 4.1 文件命名

| 类型 | 推荐命名 | 说明 |
|---|---|---|
| Our Work 总体框架 | `figures/figure1_our_work.mmd` + `.svg` + `.png` 或 `.html` + `.pdf` + `.png` | 论文 Figure 1；旧名 `flow_overall_model.*` 仍可识别，但建议改名 |
| 数据管线 | `figures/schematic_data_pipeline.mmd` + `.svg` + `.png` | 单问项目也可用 |
| 算法架构 | `figures/schematic_qN_algorithm.mmd` + `.svg` + `.png` | 多问项目带 qN |
| 机理/反馈 | `figures/schematic_qN_mechanism.mmd` + `.svg` + `.png` | 反馈回路多时加 `feedback` |
| 决策/政策 | `figures/schematic_decision_flow.mmd` + `.svg` + `.png` | 政策题常用 |

- **Mermaid 源**：`.mmd` 是权威源，`.svg` 用于排版/编辑，`.png` 用于 Word/预览。
- **HTML 高密度源**：`.html` 是权威源，`.pdf` 是矢量交付件，`.png` 是 300 DPI 预览；
  不要只交 PNG 而丢失 `.mmd` 或 `.html` 源。

- Mermaid 主路径：`.mmd` 源 + SVG（可编辑矢量）+ ≥300 DPI PNG 三件套；
  SVG 必须保留可编辑文本，`.mmd` 必须保留以便重渲染和审计。
- 不把 PowerPoint 截图、手工位图、AI 概念图作为权威源。
- 生成代码保留在 `PROJECT_ROOT/scripts/` 或对应 `qN_solve.py` 中，图与代码同步演进。

### 4.2 图注与正文引用

- 图题写在图下方，格式 `Figure N: <名词短语>.`，不写“流程图如下”这类空话。
- 多面板（若示意图与定量面板合图）必须按 `panel_roles.md` 编号 a/b/c，并在图注解释每个面板。
- 正文至少引用一次，并说明“从图中能读出什么结构关系”，不要只写“see Figure N”。

## 5. 工具路线

### 5.1 Mermaid（逻辑草稿 / 低–中密度流程图）

模板在 `tools/figure/templates/schematic/`：

| 模板 | 用途 |
|---|---|
| `our_work_framework.mmd` | Our Work 总体框架（Figure 1） |
| `data_pipeline.mmd` | 数据管线 |
| `algorithm_architecture.mmd` | 算法架构/求解流程 |
| `mechanism_feedback.mmd` | 机理/反馈回路 |
| `decision_flow.mmd` | 决策/政策流程 |

渲染：

```bash
python "<SKILL_ROOT>/tools/figure/scripts/render_mermaid.py" \
  --template our_work \
  --palette mcm \
  --out "<PROJECT_ROOT>/figures/figure1_our_work" \
  --formats svg,png --overwrite
```

- `--palette` 可选 mcm（默认）/nature/science/cell/ieee/okabe-ito/wong/general；
  角色语义不变，classDef 颜色按该组角色映射替换；一篇论文锁定一个组。
- 输出 `.mmd`（权威源，已写入所选 palette 颜色）+ `.svg`（可编辑矢量）+ `.png`（300 DPI 元数据）。
- `--check` 只检查源：中文、节点 ID、`direction`、语义 classDef；
- `--size` 默认 1770（5.9 in @300 DPI 的最大边），`--scale` 控制 Puppeteer 倍率；
- 用 `npx @mermaid-js/mermaid-cli`；首次运行会下载 CLI，之后缓存。
- 颜色/字体由 `templates/schematic/mermaid-config.json` 和模板里的 `classDef` 控制；
  语义色必须与 `semantic_colors.md` 一致。

### 5.2 HTML/CSS + inline SVG（高密度 Our Work / 系统架构图）

模板：`tools/figure/templates/schematic/architecture.html`

```bash
python "<SKILL_ROOT>/tools/figure/scripts/render_html.py" \
  --template architecture --palette mcm \
  --out "<PROJECT_ROOT>/figures/figure1_our_work" \
  --formats pdf,png --overwrite
```

- 适合图一那种：多容器、嵌套分组、公式、反馈回路、图例、红圈强调；
- CSS 变量接入 `PALETTE_PACKS`（`--palette` 同一套角色映射）；
- 输出 `.html`（权威源）+ `.pdf`（矢量）+ `.png`（300 DPI）；
- 依赖 Chrome/Edge headless + `pdftoppm`；不把 HTML 当提交件。
- 5.9×4.0 in 内节点建议 15–25 个；再密就 6.5×4.5 in 或拆图。

### 5.3 Matplotlib（复合图兜底）

- 需要“示意图 + 定量面板”同一画布、或 HTML/Mermaid 布局无法表达复杂嵌套时使用；
- 与数据图共用字体/语义色/尺寸；参考 `schematic_recipes.md` 与
  `tools/figure/scripts/schematic_tools.py`。

### 5.4 TikZ（A 线 LaTeX 可选）

- 字体与正文一致、矢量清晰；适合最终版 Our Work 或复杂架构图；
- 用 `\input{}` 引入，或单独编译成 PDF 后 `\includegraphics`；
- 不要在 TikZ 里写正文没有的模块。

### 5.5 禁止

- AI 生成的概念图、PPT 截图、带水印的模板、不可编辑的位图作为唯一版本；
- 只交 PNG 不交 `.mmd` / `.html` 源（无法重渲染/审计）；
- Graphviz/Mermaid/HTML 之外的临时工具生成后不回写可复现源。

## 6. 自检清单

- [ ] 若使用 Our Work 图：全篇有且只有一张，位于 Introduction 的 Our Work，编号 Figure 1；
      A/B 纯机理题若改用 Model Development 的算法流程图，不扣分。
- [ ] 图中覆盖：输入 → 数据/假设 → 各子问题模型 → 结果 → 验证 → 结论/建议。
- [ ] 每个节点/连线都能对应正文、模型或代码；没有装饰性模块。
- [ ] 子问题依赖关系正确；共享数据/模型画清楚；没有虚假连线。
- [ ] 图内全英文、术语与 `术语表格.md` 一致；节点标签简短。
- [ ] 箭头方向、判断/数据/起止形状语义正确；无交叉混乱。
- [ ] 语义色与全文一致（见 `semantic_colors.md`）；灰度下可辨。
- [ ] Mermaid 路线：`.mmd` 源 + SVG + ≥300 DPI PNG；SVG 文本可编辑；生成命令保留。
- [ ] HTML 路线：`.html` 源 + PDF（矢量）+ ≥300 DPI PNG；生成命令保留。
- [ ] Mermaid 源无中文、无 subgraph 内 `direction`、节点 ID 纯 ASCII；
      `render_mermaid.py --check` 通过。
- [ ] HTML 节点/连线/配色与正文一致；没有文字裁切；`render_html.py` 成功导出。
- [ ] 图题、编号、正文引用齐全；不是孤儿图。
- [ ] 图与最终模型/代码一致，没有“论文画一套、代码跑另一套”。

## 7. 相关文件

- `flowchart.md`：总体/子问题建模流程图，节点形状与导出约束。
- `panel_roles.md`：示意图 + 定量面板合图时的面板角色、hero panel 与不等分布局。
- `semantic_colors.md`：语义角色 + 可选配色组。
- `../api-templates/schematic_recipes.md`：Mermaid/HTML 模板说明 + Matplotlib/TikZ 兜底配方。
- `../../scripts/render_mermaid.py`：Mermaid 渲染器。
- `../../scripts/render_html.py`：HTML → PDF/PNG 渲染器。
- `../../templates/schematic/`：五类 Mermaid 模板 + `architecture.html` + 配置。
- `../guides/figure_contract.md`：图级 claim、证据链与审稿风险。
- `../quality/qa_contract.md`：交付前 QA 与统计图注。
