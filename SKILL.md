---
name: mcm-math-modeling
description: 本技能应在用户要求"数学建模"、"建模比赛"、"数模论文"、"数学建模竞赛"、"建模分析"、"建模求解"、"美赛"、"MCM"、"ICM"、"COMAP"、"美国大学生数学建模竞赛"，或要求用英文撰写数学建模论文/求解建模题、查找公开数据集、绘制论文示意图（总体框架/数据管线/算法架构/机理/决策流程）时使用。专用于美赛（MCM/ICM）。
agent_created: true
---
# 数学建模技能 - Math Modeling (MCM/ICM 专用)

本技能为美赛（MCM/ICM，COMAP 主办）提供**三角色 + 一指导**协作模式的三阶段工作流程：建模分析 → 代码实现 → 论文撰写，阶段切换时由指导教师质量门禁审查。

## 工作流程

```
┌──────────────────────────────────────────────────────────────────────────┐
│  建模分析            代码实现            论文撰写                         │
│  (建模手)    ──→    (编程手)    ──→    (论文手)                          │
│       │   审查通过        │   审查通过        │  终审通过                  │
│       ▼                  ▼                  ▼                            │
│  ┌─────────┐       ┌─────────┐       ┌─────────┐                        │
│  │ 指导教师 │       │ 指导教师 │       │ 指导教师 │                        │
│  │ 思路启发 │       │ 建模审查 │       │ 结果检查 │                        │
│  │ 避坑提醒 │       │ 编码提醒 │       │ 写作提醒 │                        │
│  └─────────┘       └─────────┘       └─────────┘                        │
│       ↑                  ↑                  ↑          ┌─────────┐      │
│       │                  │                  │          │ 指导教师 │      │
│       │                  │                  │          │ 终稿审查 │      │
│       └──────────────────┴──────────────────┴──────────┴─────────┘      │
│                          全程答疑                                         │
└──────────────────────────────────────────────────────────────────────────┘
```

|        角色        | 定位 | 阶段        | 核心职责                               |
| :----------------: | ---- | ----------- | -------------------------------------- |
|  **建模手**  | 大脑 | 第一阶段    | 题目分析、模型选择、算法设计、术语规范 |
|  **编程手**  | 双手 | 第二阶段    | 代码编写、模型求解、数据可视化         |
|  **论文手**  | 喉舌 | 第三阶段    | 英文论文撰写、成果整理、Summary 打磨   |
| **指导教师** | 舵手 | 全程 + 门禁 | 方向把关、阶段审查、终审、答疑         |

## 美赛核心要求

本技能专为美赛（MCM/ICM）设计。与国赛最大的差别是：**论文必须用英文写、评审看"思路与表达"而非"标准答案"、格式硬约束由 COMAP 规则而非国内手册规定**。

### 官方硬约束（违反即降档 / 取消资格）

> ⚠️ 下列数值以 **2027 届官方页面核验结果**为准。开赛前必须让用户提供当届官方规则（或再次核对 <https://www.contest.comap.org/undergraduate/contests/mcm/instructions.html>），以当届为准；本技能不替代官方规则。

| 约束项 | 要求 |
|---|---|
| **总页数** | 整个提交 **≤ 25 页**（含 Summary Sheet、正文、目录、参考文献、注释、附录、代码、题目特殊要求） |
| **语言与字号** | 全文**英文**，可读字体 **≥ 12 pt** |
| **页眉** | 每页顶部必须有 `Team # <控制号>` + 页码，如 `Team # 0000000, Page 6 of 25` |
| **身份信息** | 学生/指导教师/学校名称**不得出现在任何页面**，除控制号外不得有任何身份识别信息 |
| **文件** | 单个 Adobe PDF，文件名即控制号（如 `0000000.pdf`），**< 20 MB**（官方页面写 20 MB，保守执行；以当届说明为准） |
| **第 1 页** | 必须是 Summary Sheet，其后才是 Solution、References、Appendices |
| **附件禁令** | 不得另发数据文件、程序、数据库——评委不接收，也不要放进提交包 |
| **引用** | 所有外部来源（含图片、数据、AI 工具）必须行内引用并在 References 列出 |
| **AI 政策** | 使用 AI 须在正文行内引用 + References 列出工具；并在 25 页**之后**追加 `Report on Use of AI` 章节（**无页数限制、不计入 25 页**） |

### 评审偏好（决定奖项档位）

- **Summary 权重极高**："judges place considerable weight on the summary"；O 奖论文常凭摘要质量拉开差距。必须**最后写**，写方法与最重要的结论，**不能重述题目**、不能照抄 Introduction
- **必须有的四件事**：`State and justify reasonable assumptions` / `motivating or justifying the model` / `error analysis, sensitivity and/or stability` / `strengths or weaknesses`
- **评委主要看**："the team's thought processes, analysis of the problem, modeling approaches, and mathematical methods"
- **模型选择**：成熟可解释的经典模型优先；复杂模型必须有"为什么这里非它不可"的论证，**拒绝为复杂而复杂**
- **结果必须定量**：写具体数字与单位，不写"效果良好"
- **数据可追溯**：每个数值来自题目数据、代码输出或已引用文献，严禁编造
- **奖项档位**（由高到低）：Outstanding Winner → Finalist → Meritorious Winner → Honorable Mention → Successful Participant

### 题型速查

| 题号 | 类型 | 常见套路 |
|---|---|---|
| **MCM A** | 连续型 | 微分方程 / 动力系统 / 最优控制，机理建模后离散化求解 |
| **MCM B** | 离散型 | 规划、图论、组合优化、启发式 |
| **MCM C** | 数据洞察 | 数据清洗 → 特征/指标构造 → 统计与机器学习 → 预测与决策 |
| **ICM D** | 运筹 / 网络科学 | 图模型、网络指标、多层网络、优先级排序 |
| **ICM E** | 可持续性 | 多指标评价体系 + 情景模拟 + 政策干预优化 |
| **ICM F** | 政策 / 策略 | 指标体系 + 博弈/政策情景 + 影响评估与建议 |

## 执行顺序

> **产物位置约定**：本技能所有文档/代码产物默认放在解题工作目录（`PROJECT_ROOT`，即你解题所在文件夹）下——`题目分析报告.md`、`术语表格.md`、`优秀论文调研笔记.md`、`数据来源台账.md`、`figure_plan.md`、求解代码（`qN_solve.py`）、`results/`、`figures/`、`README.md`、`paper.md`、`ai_usage_log.md`、`AI_Use_Report.md`。`data/` 只读存放题目数据。门禁命令里的 `<项目目录>` 即 `PROJECT_ROOT`。

> **资源路径约定（SKILL_ROOT，务必先读）**：本 skill 的文档与脚本存放在**技能根目录** `SKILL_ROOT`（即本文件 `SKILL.md` 所在目录，内含 `references/`、`assets/`、`scripts/`、`tools/`），它与解题目录 `PROJECT_ROOT` 是**两个不同目录**。
> 1. 下文所有形如 `references/…`、`assets/…`、`scripts/…`、`tools/…` 的**读取路径均以 `SKILL_ROOT` 为基准**（按绝对路径打开，不相对当前工作目录）；
> 2. 运行脚本的命令统一写成 `python <SKILL_ROOT>/tools/review/scripts/check_review.py …`（把 `<SKILL_ROOT>` 替换为技能根绝对路径；命令一律不在 `PROJECT_ROOT` 下裸跑相对路径）；
> 3. 文中"pdf/xlsx/paper_search skill"指 `tools/<名>` 下附带的子 skill（各含 `SKILL.md` 与脚本）。若你的环境未单独注册同名官方 skill，按其目录内 `SKILL.md` 用 Bash 调用脚本即可，无需先安装同名 skill。

### 第零步：赛前准备

1. 读取 `references/roles/指导教师说明.md`，执行"时机1"——思路启发与避坑提醒。
2. **确认当届官方规则**：请用户提供当届官方 Instructions / 题目 PDF，核对页数上限、截止时间**与时区**、提交方式、AI 政策；未确认项明确标注"待核验"，**不得用往届数值代替官方要求**。
3. **排期与 Checkpoint**：读取 `references/交付与截止时间协议.md`，算出内容冻结与最迟安全导出两个内部锚点，全程维护一个**可立即提交的版本**（Checkpoint V1），并尽早走通一次从代码到 PDF 的完整链路。
4. **优秀论文调研（必做）**：浏览 `references/Outstanding Thesis/MCM/标签索引.md`，按题号检索出 1-2 篇同题号（同题型）O 奖论文，快速读一遍，提炼结构、方法、表述上的可借鉴点。**只学思路，不照抄**。除章节骨架外，重点看它如何**开场**（problem + contribution）、如何用 **claim 组织 Results**、如何**收束**（对照 `references/论文叙事/去报告化.md` 与 `反防御写作.md`）。详见 `references/roles/建模手说明.md` 与 `references/roles/论文手说明.md` 中的调研流程。可借鉴点整理到 `PROJECT_ROOT/优秀论文调研笔记.md`（建模手记模型向、论文手补写作向，供撰写与终审参考）。

### 第一步：建模分析（建模手）

**先读取** `references/roles/建模手说明.md`。
**先调研**：用 `references/Outstanding Thesis/MCM/标签索引.md` 定位同题号优秀论文，参考其模型组合与算法求解思路（参考不照搬）。
**三档方案**：用 `assets/README.md`、`references/建模常见模式.md`（**速查起点，不是白名单**）与 `tools/paper_search` 搜集模型 / 算法 / 文献；先产出 **保守 / 中庸（默认推荐）/ 创新** 三档方案（`题目分析报告.md §2.5`，每档含模型算法、可核验文献 DOI、数据假设、可行性、验证、风险与回退），**交用户选定一档**并写入 Selected；未回复默认中庸。未选两档留作论文 Model Justification 的候选对比。
**产出**：`题目分析报告.md`（含 `§2.5 三档方案 + 用户选择` 与 `§8 Narrative Spine`：一句话论证 + headline strength + Claim–Evidence–Boundary 表，见 `references/论文叙事/论文叙事方法论.md`）+ `术语表格.md`（术语以**英文**为准，供英文论文直接取用）+ `数据来源台账.md`（使用外部数据时）+ `figure_plan.md`（建议含 Figure 1 Our Work 总体框架图规划）。不写代码。
**数据**：题目无附件或附件不足时，用 `tools/data_sources` 检索公开数据源，按
`tools/data_sources/references/acquisition_protocol.md` 记录来源、许可、访问日期与引用；
拿不到就写假设 + 敏感性分析，不得编造。
**门禁**：按 `references/roles/指导教师说明.md` 执行"时机2"门禁——先运行自动检查（`python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage modeling --project <项目目录>`），再启动独立审查 agent 审查产物（提示词模板见 `tools/review/审查agent提示词模板.md`），汇总结论通过后方可进入下一阶段。

### 第二步：代码实现（编程手）

**先读取** `references/roles/编程手说明.md`。
**产出**：`qN_solve.py` 求解代码 + `results/` 结果 + `figures/` 可视化图表 + `README.md`。
**推荐**：按 `figure_plan.md` 产出 **Our Work 总体框架图**（本 skill 约定，非 COMAP 官方要求；
C–F/多子问题/数据政策题强烈建议，A/B 纯机理题可改用 Model Development 的算法流程图）：
- 低–中密度：Mermaid `figures/figure1_our_work.mmd` + `.svg` + `.png`
  （`render_mermaid.py --template our_work`）；
- 高密度（多容器/公式/反馈）：HTML/CSS `figures/figure1_our_work.html` + `.pdf` + `.png`
  （`render_html.py --template architecture`）。
整合整篇工作（输入→数据/假设→各子问题模型→结果→验证→结论/建议）；
按需产出数据管线、算法架构、机理/反馈、决策/政策示意图
（`tools/figure/templates/schematic/` + 对应渲染器）。
**注意**：图表内所有文字（标题、轴标签、图例、单位）一律**英文**；多面板按
`tools/figure/references/design/panel_roles.md` 分配角色与 hero；配色用当前 Palette 的语义角色
（`tools/figure/references/design/semantic_colors.md`）。
**门禁**：按 `references/roles/指导教师说明.md` 执行"时机3"门禁——先运行自动检查（`python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage programming --project <项目目录> [--rerun]`），再启动独立审查 agent 审查产物，汇总结论通过后方可进入下一阶段。

### 第三步：论文撰写（论文手）

**先读取** `references/roles/论文手说明.md` + `references/美赛论文模板.md` + `references/论文叙事/论文叙事方法论.md`。
**叙事与反防御**：写作前先定**一句话论证 + headline strength + Claim–Evidence–Boundary 表**（核对/修订 `题目分析报告.md §8`）；按 `references/论文叙事/去报告化.md` 写正文（Results 按 claim 组织、段落 claim-first、Intro 漏斗）；按 `references/论文叙事/反防御写作.md` 清理自弱词、把 Weaknesses 写成适用边界；写完按 `references/论文叙事/自查清单.md` 自检。**论文是学术发布会，不是实验报告。**
**产出**：`paper.md`（Markdown 格式，**正文英文**；Markdown 便于协作与逐轮审核）。终审通过、用户要求后走第五步的终稿导出（LaTeX 出 PDF 或 Word 由用户自转 PDF）。
**若使用**：在 Introduction 的 `Our Work` 引用 **Figure 1 总体框架图**，说明整篇工作的结构；
Data Sources 与 `数据来源台账.md` 对齐；示意图图题说明结构，面板图图题指认每个面板角色。
**注意**：Summary Sheet 最后写，用总时间约 20% 打磨；写/改/评按 `references/摘要写作/摘要写作方法论.md` 的"起草 → 二次验证 → 定稿"两阶段闭环执行，并对照反 AI 味检查清单自查。
**终审**：按 `references/roles/指导教师说明.md` 执行"时机4"终审——先运行自动检查（`python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage paper --project <项目目录>`），再启动独立审查 agent 审查论文，汇总结论通过后论文完成。

### 第四步：Report on Use of AI（提交前 · 条件触发）

本队解题过程使用了 AI 工具时，正式提交前按 `references/roles/指导教师说明.md` 的"时机5"执行，并读取 `references/AI使用报告/README.md`。
产出：`PROJECT_ROOT/ai_usage_log.md`（留痕，各阶段门禁冻结时已同步追加）、`paper.md` 正文中的 AI 行内引用 + References 中的工具条目、`PROJECT_ROOT/AI_Use_Report.md`（单一 md 文件，置于 25 页之后，**不计页数**）。
一致性核验用 `ai_report_audit.py`（见 `references/AI使用报告/README.md`）。

### 第五步：终稿导出（终审通过后 · 用户触发 · 两条线二选一）

**触发条件**：论文终审通过（时机4）+ AI 报告就绪（如使用 AI）+ **用户明确要求导出并选定格式**。
缺一不可，不要自作主张提前转换。

| | **A 线：LaTeX → PDF** | **B 线：Word → 用户自行转 PDF** |
|---|---|---|
| 命令 | `tools/latex/scripts/md_to_latex.py` | `tools/docx/scripts/md_to_docx.py` |
| 默认模板 | **MCM_Latex2026（mcmthesis）**，`--template builtin` 可回退 article 基线 | 内置 Word 模板 |
| PDF 由谁产出 | **本 skill 编译**（xelatex + latexmk） | **用户在 Word 里另存为 PDF** |
| 页数/字体/DPI 校验 | ✅ 自动（`validate --max-pages 25`） | ⚠️ 人工在 Word 中确认 |
| 公式 | LaTeX 原生公式 | Word 原生 OMML（可在 Word 里继续编辑） |
| 适合 | 排版要求精确、要自动卡 25 页 | 习惯在 Word 里改稿/批注 |

```bash
# A 线：转 mcmthesis → 编译正文 → 硬约束校验 → 编译 AI 报告 → 合并成 <控制号>.pdf
python "<SKILL_ROOT>/tools/latex/scripts/md_to_latex.py" convert "<PROJECT_ROOT>" \
  --control <控制号> --problem "MCM A" --template mcmthesis --ai-report AI_Use_Report.md

# B 线：转 Word（第 1 页 Summary Sheet、页眉控制号、OMML 公式、AI 报告单独成节）
python "<SKILL_ROOT>/tools/docx/scripts/md_to_docx.py" convert "<PROJECT_ROOT>" \
  --control <控制号> --problem "MCM A" --ai-report AI_Use_Report.md
```

A 线的逐项填充地图（Summary、标题、图/表、公式、附录、References、AI 报告分别落在
mcmthesis 模板的哪里，转换后还要人工补什么）见
**[references/LaTeX模板-mcmthesis-2026.md](references/LaTeX模板-mcmthesis-2026.md)**。

两条线完整对照、命令序列、校验口径、常见阻塞与处理见
**[references/终稿导出与交付冻结.md](references/终稿导出与交付冻结.md)**。

> **交接即冻结**：转换完成后 `paper.md` 只读，之后改动只进所选那条线的源文件
> （`完整论文-LaTeX/*.tex` 或 `完整论文.docx`）并重新校验；确实要回改 Markdown 时，
> 必须显式声明"解冻"、重跑论文门禁，再重新导出（不要两边并行维护）。

## 资源索引

所有详细内容均按需读取，不在本文件中展开：

| 资源                | 路径                                            | 用途                                         |
| ------------------- | ----------------------------------------------- | -------------------------------------------- |
| **算法库**    | `assets/README.md`                              | 7大类60+算法速查索引，按题型匹配算法（**速查起点，不是白名单**；库外文献方法可用，写 DOI + justification）         |
| **角色指南**  | `references/roles/指导教师说明.md / 建模手说明.md / 编程手说明.md / 论文手说明.md` | 四个角色的详细工作流程和规范                 |
| **论文模板**  | `references/美赛论文模板.md`                    | 美赛论文结构模板，含 25 页硬约束与 Summary Sheet 格式 |
| **避坑指南**  | `references/常见错误与避坑指南.md`              | 6 项赛前官方规则类致命错误 + 23 个常见错误 + 终极检查清单 + 翻车案例 |
| **优秀论文**  | `references/Outstanding Thesis/README.md`、`MCM/标签索引.md` | 30 篇 2022/2023/2025 美赛 O 奖论文 + 按题号/算法/年份检索索引 |
| **Summary 语料** | `references/摘要写作/Summary语料.md`            | 18 篇 O 奖 Summary 原文 + 结构观察（只读学写法，严禁复制） |
| **PDF处理**   | `tools/pdf/SKILL.md`                            | 读取题目PDF、提取文本表格                    |
| **Excel处理** | `tools/xlsx/SKILL.md`                           | 处理数据表格、结果输出                       |
| **论文搜索**  | `tools/paper_search/SKILL.md`                   | 免费三源：OpenAlex（广泛）/ arXiv（最新预印本）/ CrossRef（回退 + DOI 复核）；年份 / 排序 / DOI 核验；含读文献（三遍法 / 阅读卡 / 对比矩阵） |
| **数据源目录** | `tools/data_sources/SKILL.md` + `catalog.json` + `scripts/lookup.py` | 按题型/领域检索公开数据集；获取协议、来源台账、引用格式 |
| **数据来源台账** | `tools/data_sources/templates/数据来源台账.md` + `scripts/check_ledger.py` | 每个外部数据集登记 URL/访问日期/版本/许可/引用；门禁检查 |
| **论文示意图** | `tools/figure/references/chart-types/schematic.md` + `api-templates/schematic_recipes.md` + `templates/schematic/` + `scripts/render_mermaid.py` + `scripts/render_html.py` | Mermaid 做逻辑/低–中密度；HTML 做高密度 Our Work/架构图；Matplotlib/TikZ 兜底 |
| **面板角色/语义色** | `tools/figure/references/design/panel_roles.md` + `semantic_colors.md` | 9 种证据角色、hero panel、不等分布局、语义角色 + 可选配色组 |
| **Word处理**  | `tools/docx/SKILL.md`                           | 只读 Word 输入（如用户给的 .docx）；本 skill 不产出 docx，论文与报告均为 Markdown |
| **门禁审查**  | `tools/review/SKILL.md` + `tools/review/审查agent提示词模板.md` | 阶段切换自动检查（可验证项）+ 独立审查 agent 提示词 |
| **排版规范** | `references/美赛论文排版规范.md` | 官方硬性要求 + 可覆盖的社区惯例基线；Word 线的实现口径以它为准（与模板冲突时按模板） |
| **LaTeX 交付（A 线）** | `tools/latex/SKILL.md` + `scripts/md_to_latex.py` + `scripts/latex_paper.py` + `assets/templates/mcmthesis-2026/` | 终审通过后 MD→LaTeX→PDF：默认 MCM_Latex2026（mcmthesis）模板，第 1 页 Summary Sheet、页眉控制号、图不放大保 ≥300 DPI、25 页与字体嵌入校验、合并成控制号命名的提交件 |
| **mcmthesis 填充指南** | `references/LaTeX模板-mcmthesis-2026.md` | MCM_Latex2026 模板的逐项填充地图：paper.md 各元素 → main.tex 的落点、转换后人工补全项、`--no-toc`/`--no-summary-header`、25 页预算与模板专属注意事项 |
| **摘要写作方法学** | `references/摘要写作/摘要写作方法论.md`（入口）+ 同目录 `analysis.md / templates.md / mistakes.md / checklist.md / example.md / Summary语料.md` | 写/改/评 Summary 必读：两阶段闭环 + 句式/误区/清单 + O 奖语料 |
| **论文叙事（反防御 + 去报告化）** | `references/论文叙事/论文叙事方法论.md`（入口）+ 同目录 `反防御写作.md / 去报告化.md / 自查清单.md` | 论文是发布会不是实验报告：一句话论证、claim–evidence–boundary、自弱词黑名单、Weaknesses 写成适用边界、Results 按 claim 组织、claim-first 段落；论文手写作前必读、审查 agent 取证依据 |
| **建模常见模式** | `references/建模常见模式.md`                   | 14 个模型组合模式 + "证据链"概念 + 组合决策树，建模手选题用 |
| **英文化工作流** | `references/英文化工作流.md`                   | 中文素材/中文思维 → 英文学术表达（兜底路径）：句式转换 + 中式英语纠正 + 动词强度校准 |
| **交付与截止时间协议** | `references/交付与截止时间协议.md`        | 美赛赛程（官方窗口约 99 h + 提交缓冲 1 h，俗称 96 h）：时差核验、Checkpoint V1、尽早走通链路、提交前最低检查 |
| **Word 交付（B 线）** | `tools/docx/SKILL.md` + `scripts/md_to_docx.py` + `scripts/mcm_paper.py` + `tools/docx/templates/mcm-icm-template.docx` | 在**已有 Word 模板**上增量填充（沿用其样式/分节/版式；标题自动编号、页眉变量化、OMML 公式、三线表），PDF 由用户自转 |
| **终稿导出交接** | `references/终稿导出与交付冻结.md` | 终审通过后的两条导出线（LaTeX→PDF / Word→用户自转 PDF）：怎么选、冻结语义、命令序列、校验口径、常见阻塞、交接后门禁口径切换 |
| **AI使用报告** | `references/AI使用报告/README.md` + `scripts/ai_report_audit.py` | 使用了 AI 时，提交前：行内引用 + References 列工具 + `Report on Use of AI`（单 md；不产出 docx） |
| **绘图工具箱** | `scripts/plot_style.py`、`scripts/figure_audit.py`、`assets/期刊配色方案.md`、`assets/figure-templates/README.md` | 语义角色 + mcm 默认/7 套可选配色组 + 增色 helper + 图表自检 + 17 个论文级科研绘图模板 |
| **科研可视化子 skill** | `tools/figure/SKILL.md`（数据剖析 → 图表契约 → 选图 → 绘制 → 自检 → 导出，含 Nature 布局观察与 18 条避坑） | 选图决策、面板/拆图原则、出版级自检与导出门禁（画图前读它的"面板与拆图原则"） |

## 关键原则

1. **美赛标准贯穿始终**：英文写作、25 页总限制、Summary Sheet 置首、控制号页眉、敏感度/误差/稳定性与优缺点齐全
2. **严格按序执行**：建模 → 编程 → 论文，每次阶段切换必须通过指导教师门禁审查
3. **术语统一**：建模阶段创建的英文术语表，后续阶段必须沿用
4. **必写核心不可省**：Assumptions、Model justification、Sensitivity/Error/Stability、Strengths & Weaknesses 缺一不可
5. **摘要决定生死**：写完正文后回头打磨 Summary，一页以内、含具体数值、突出最重要结论
6. **避免AI味**：论文完成后用 `references/roles/论文手说明.md` 中的英文反 AI 味检查清单逐项自查
7. **AI 合规披露**：使用了 AI 工具时，各阶段门禁冻结即向 `PROJECT_ROOT/ai_usage_log.md` 留痕；提交前落定正文引用与 `AI_Use_Report.md`，不得隐瞒或虚假声明
8. **图表统一出版风且全英文**：绘图用 `scripts/plot_style.py`（默认 mcm，可选 nature/science/cell/ieee/okabe-ito/wong/general + 自定义）统一风格、`figure_audit.py` 自检；高级科研图可套用 `assets/figure-templates/`（17 个）模板；**默认单面板**——只有"明确对比"或"共享坐标轴的连贯关系"才合图，多面板必须先分配证据角色（setup/主证据/对照/消融/分层/正交验证/扰动/边界/机理）并采用 hero + 从属的不等分布局，禁止等分 2×2（详见 `tools/figure/references/design/panel_roles.md`）
9. **语义角色固定、配色组可选、项目锁定**：proposed/comparison/improvement/degradation/baseline/highlight/input 的语义不变，具体颜色由 `Palette` 决定（默认 mcm，可选 nature/science/cell/ieee/okabe-ito/wong/general/custom）；一篇论文只用一个配色组，写在 `figure_plan.md` 的 `Palette:`；详见 `tools/figure/references/design/semantic_colors.md`
10. **Our Work 总体框架图是本 skill 推荐的质量约定，不是 COMAP 官方硬性要求**：`Figure 1` 整合“输入→数据/假设→各子问题模型→结果→验证→结论/建议”，放在 Introduction 的 Our Work；C–F/多子问题/数据政策题强烈建议，A/B 纯机理题可用算法流程图替代；若使用，Mermaid 保留 `.mmd`+SVG+PNG，HTML 保留 `.html`+PDF+PNG，节点/连线可追溯到模型或代码
11. **数据可追溯且来源可核验**：外部数据必须登记到 `数据来源台账.md`（URL/访问日期/版本/许可/引用）；题目附件也要引用；拿不到数据就用假设 + 敏感性分析，禁止编造
12. **官方规则优先**：本技能提供的年份数值（如 25 页、截止时间）只是核验参考，与当届官方冲突时一律以官方为准并记录依据
13. **交接即冻结**：终审通过且用户要求后才导出终稿（LaTeX 或 Word 二选一）；转换完成即冻结 `paper.md`，此后改动只进所选格式的源文件，杜绝 md/终稿双源并行
14. **论文是学术发布会，不是实验报告**：先找唯一卖点（headline strength），用一句话论证串起全文；Results 按 claim 组织、段落 claim-first、Introduction 漏斗；不写过程流水账（见 `references/论文叙事/论文叙事方法论.md`）
15. **反防御写作（不等于夸大）**：不写 `unfortunately / merely / fails to / we could not / due to time constraints` 等自弱词；Weaknesses 写成"适用边界"（条件 + 量化后果 + 缓解），不写自我否定；Conclusion 不临门自我否定；反防御只改措辞与组织，**不改事实、不删影响结论的证据**（见 `references/论文叙事/反防御写作.md`）
17. **多 agent 是可选加速**：文献扇出 / 独立验证 / 多视角审查可用子代理；主线写作与最终选择留在一个主 agent；不投票、不并行写正文；契约见 `references/多agent协作指南.md`。
16. **建模先给三档方案**：搜集文献 / 算法 / 模型后，产出 **保守 / 中庸（默认推荐）/ 创新** 三档方案（每档含可核验文献 DOI、可行性、验证与风险；创新档给回退），**交用户选择**并记录 Selected；未回复默认中庸；未选两档作为 Model Justification 的候选对比（见 `references/roles/建模手说明.md` 第二步）

## 典型使用场景

- "帮我做这道美赛题"
- "分析这道 MCM 题目用什么模型"
- "帮我写美赛论文 / 英文建模论文"
- "这道 MCM C 题怎么用Python求解"
- "帮我完善美赛论文、打磨 Summary Sheet"
- "帮我写 Report on Use of AI"
