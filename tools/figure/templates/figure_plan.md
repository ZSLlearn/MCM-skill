# Figure Plan（开画前先填）

Palette: mcm
Density: standard   # standard（Mermaid）| high（HTML/CSS 架构图）

> 复制到 `PROJECT_ROOT/figure_plan.md`。每个子问题至少一张结果图；
> **Figure 1 建议是 Our Work 总体框架图**（本 skill 约定，非 COMAP 官方要求），
> 整合整篇论文的工作；A/B 纯机理题可用 Model Development 的算法流程图替代。
> `Palette:` 写本文锁定的配色组（mcm/nature/science/cell/ieee/okabe-ito/wong/general/custom）；
> 全文只用一个，不要每张图换组。角色语义固定，颜色由该组决定。
> 面板角色见 `tools/figure/references/design/panel_roles.md`；示意图见 `chart-types/schematic.md`。

## 1. 图清单

| Figure | Section | 子问题 | 它要捍卫的 claim（一句带动词） | 类型 | 面板角色 | 源数据 | 图注统计 | 状态 |
|---|---|---|---|---|---|---|---|---|
| Figure 1 | Introduction / Our Work | All | The pipeline integrates data preparation, three sub-problem models, validation, and the final recommendation. | 总体框架示意图 | 单面板 | `figure_plan.md` | — | planned |
| Figure 2 | Data Preparation | All | Cleaning removes X% invalid records without changing the distribution. | 数据管线示意图 | setup | `data/README.md` | n_before / n_after | planned |
| Figure 3 | Results Q1 | q1 | The proposed model reduces RMSE by Z% versus the baseline. | 数据图 | 主证据 / 对照 / 扰动 | `results/q1_*.csv` | n / SD / test | planned |
| Figure 4 | Results Q2 | q2 | The optimized strategy remains feasible under ±10% demand shocks. | 数据图 | 主证据 / 边界 | `results/q2_*.csv` | n / CI / sensitivity range | planned |
| Figure 5 | Validation | q1–q3 | The conclusion is stable across seeds and data splits. | 数据图 | 正交验证 / 分层 | `results/validation_*.csv` | seeds / CI | planned |

## 2. 逐图面板角色（多面板时填）

| Panel | Scientific question | Role | Decisive comparison | Unique inference gain | Destination |
|---|---|---|---|---|---|
| a |  |  |  |  |  |
| b |  |  |  |  |  |
| c |  |  |  |  |  |

## 3. 示意图清单

| Type | File | 放在哪里 | 覆盖内容 | 生成源 |
|---|---|---|---|---|
| Our Work（标准） | `figures/figure1_our_work.mmd` + `.svg` + `.png` | Introduction 1.4 Our Work | 输入→数据/假设→Q1–Q3→结果→验证→建议 | `render_mermaid.py --template our_work` |
| Our Work（高密度） | `figures/figure1_our_work.html` + `.pdf` + `.png` | Introduction 1.4 Our Work | 多容器/公式/反馈/强调的完整架构 | `render_html.py --template architecture --palette <name>` |
| 数据管线 | `figures/schematic_data_pipeline.mmd` + `.svg` + `.png` | Data Preparation | 原始→清洗→特征→模型输入 | `--template data_pipeline` |
| 算法架构 | `figures/schematic_qN_algorithm.mmd` + `.svg` + `.png` | Model QN | 模块/循环/分支/输出 | `--template algorithm_architecture` |
| 机理/反馈 | `figures/schematic_qN_mechanism.mmd` + `.svg` + `.png` | Model QN | 因果链/反馈回路/干预点 | `--template mechanism_feedback` |
| 决策/政策 | `figures/schematic_decision_flow.mmd` + `.svg` + `.png` | Results / Policy | 情景→指标→约束→决策→建议 | `--template decision_flow` |

## 4. 交付前检查

- [ ] Figure 1 已存在，且在正文 Introduction / Our Work 被引用。
- [ ] `Density: high` 时使用 `.html + .pdf + .png`；`standard` 时用 `.mmd + .svg + .png`；不要两套源并行维护。
- [ ] 每个子问题至少一张结果图；每个结果图都有 claim、源数据、图注统计。
- [ ] 多面板图有 hero + 从属的不等分布局；没有等分 2×2。
- [ ] 每个面板有唯一证据角色；删掉它论证会缺一步。
- [ ] 示意图 SVG + PNG 成对；SVG 文本可编辑；PNG ≥300 DPI。
- [ ] 全文图型 ≥3 种；颜色语义一致（`semantic_colors.md`）。
- [ ] 没有孤儿图；每张图都在正文引用并解释。
