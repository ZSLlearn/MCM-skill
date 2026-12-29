# MCM Math Modeling Skill

<div align="center">

**为美赛（MCM/ICM，COMAP 主办）提供的三阶段工作流程**

![License](https://img.shields.io/badge/license-MIT-green.svg)

</div>

> 本项目由原 CUMCM（国赛）版本改造而来：架构、流程、角色（三角色 + 一指导、三阶段 + 门禁）保持不变，上下游内容改为美赛口径：英文论文、25 页总限制、Summary Sheet 置首、控制号页眉、COMAP 的 AI 政策与 `Report on Use of AI`。

## 简介

本技能面向美赛（MCM/ICM），把建模分析、代码实现、论文撰写分成三个阶段，阶段切换时由门禁检查。每个阶段的详细流程在 `references/roles/`，模板、语料与清单在 `references/`，算法资源库在 `assets/`。

与国赛版的差别：

| 维度 | 国赛（CUMCM） | 美赛（MCM/ICM） |
| --- | --- | --- |
| 论文语言 | 中文 | 英文（≥12 pt） |
| 篇幅 | 正文 ≤20 页，无目录 | 整个提交 ≤25 页（Summary + 正文 + 目录 + 参考文献 + 附录 + 代码全计入） |
| 摘要 | ≥300 字 ≤1000 字 | Summary Sheet 必须是第 1 页，一页以内，评委权重极高 |
| 身份标识 | 按国内手册 | 每页页眉 `Team # 控制号, Page X of 25`，不得出现姓名/学校/指导教师 |
| 参考文献 | GB/T 7714 | IEEE（默认）/APA 等英文学术格式，AI 工具也要列入 |
| AI 政策 | 声明 + 支撑材料 | 正文行内引用 + References 列工具 + 25 页之后追加 `Report on Use of AI`（不计页数） |
| 评审侧重 | 结果精准、格式规范 | 思路过程、模型论证、敏感性/误差/稳定性、优缺点、英文表达 |

## 工作流程

三个阶段各有产出与门禁。门禁固定三步：跑自动检查脚本，启动独立审查 agent，汇总结论。任一 FAIL 必须退回修正后重新过门禁。AI 合规是条件分支：使用了 AI 才走留痕、行内引用与 `AI_Use_Report.md`。终稿导出在终审通过且用户明确要求后二选一：A 线 LaTeX 出 PDF，B 线 Word 转 PDF；转换完成即冻结 `paper.md`。

```mermaid
flowchart TB
    N_Rules["第零步 赛前准备 官方规则 时间锚点"]
    N_Survey["O 奖论文调研 只学结构与写法"]

    subgraph S_Stage1["第一阶段 建模分析 建模手"]
        N_Lit["文献检索与阅读卡 OpenAlex arXiv CrossRef"]
        N_Tiers["三档方案 保守 中庸 创新 用户选择 Selected"]
        N_Model["模型选择与算法设计 Validation Plan Narrative Spine"]
        N_Out1["题目分析报告 术语表格 数据来源台账 figure_plan"]
    end

    N_G1["门禁 1 自动检查 modeling 加 独立审查"]

    subgraph S_Stage2["第二阶段 代码实现 编程手"]
        N_Code["qN_solve.py 逐问求解 固定随机种子"]
        N_Verify["算法正确性自检 结果验证"]
        N_Plot["出图 plot_style 规范 默认单面板"]
        N_Out2["results figures README"]
    end

    N_G2["门禁 2 自动检查 programming 加 独立审查"]

    subgraph S_Stage3["第三阶段 论文撰写 论文手"]
        N_Draft["英文正文 写作顺序 claim 表到 Results 到 Intro 到 Model"]
        N_Audit["定稿前 Audit 4 清单 自查清单"]
        N_Summary["Summary 最后写 一页以内"]
        N_Paper["paper.md 第 1 页 Summary"]
    end

    N_G3["终审 自动检查 paper 加 独立审查"]
    N_AIGate{"本队是否使用 AI"}

    N_Log["ai_usage_log 各阶段门禁冻结时留痕"]
    N_AI["正文行内引用 加 References 工具条目"]
    N_Report["AI_Use_Report 附在正文之后 不占 25 页"]

    N_ExportGate{"终审通过 且用户要求导出"}
    N_Tex["A 线 LaTeX 到 PDF"]
    N_Docx["B 线 Word 到 PDF"]
    N_Freeze["交接即冻结 paper.md"]
    N_Submit["人工抽检 提交"]

    N_Rules --> N_Survey
    N_Survey --> N_Lit
    N_Lit --> N_Tiers
    N_Tiers --> N_Model
    N_Model --> N_Out1
    N_Out1 --> N_G1
    N_G1 -->|"通过"| N_Code
    N_G1 -.->|"不通过 退回修正"| N_Model
    N_Code --> N_Verify
    N_Verify --> N_Plot
    N_Plot --> N_Out2
    N_Out2 --> N_G2
    N_G2 -->|"通过"| N_Draft
    N_G2 -.->|"不通过 退回修正"| N_Code
    N_Draft --> N_Audit
    N_Audit --> N_Summary
    N_Summary --> N_Paper
    N_Paper --> N_G3
    N_G3 -->|"通过"| N_AIGate
    N_G3 -.->|"不通过 退回修正"| N_Draft
    N_AIGate -->|"使用了 AI"| N_Log
    N_AIGate -->|"未使用 AI"| N_ExportGate
    N_Log --> N_AI
    N_AI --> N_Report
    N_Report --> N_ExportGate
    N_ExportGate -->|"A 线 LaTeX"| N_Tex
    N_ExportGate -->|"B 线 Word"| N_Docx
    N_Tex --> N_Freeze
    N_Docx --> N_Freeze
    N_Freeze --> N_Submit
```

### 各阶段详细任务

| 阶段 | 任务 | 产出 |
| :---: | --- | --- |
| **建模分析** | 题目分析、文献检索与阅读卡、三档方案（保守/中庸/创新）→ 用户选择、模型选择与 justification、算法设计、英文术语规范、Narrative Spine（一句话论证 + claim–evidence 表） | 分析报告 + 术语表 |
| **代码实现** | 代码编写、结果求解、算法正确性自检、结果验证、迭代改进、数据可视化、文档说明 | 代码 + 结果 + 图表 + README |
| **论文撰写** | 资料收集、论文规划、叙事设计（反防御 + 去报告化）、英文撰写、Summary 打磨 | `paper.md` + `AI_Use_Report.md` |

### 四角色

本技能采用三角色（建模/编程/论文）加一指导的协作模式。角色是分工视角，不是四个独立进程。

| 角色 | 定位 | 核心能力 | 介入时机 |
| :---: | --- | --- | --- |
| **建模手** | 建模 | 数学建模、模型与算法设计 | 第一阶段：建模分析 |
| **编程手** | 实现 | 代码实现、数据可视化 | 第二阶段：代码实现 |
| **论文手** | 写作 | 英文学术写作、成果整理 | 第三阶段：论文撰写 |
| **指导教师** | 把关 | 方向把关、质量审查、答疑 | 赛前 + 三阶段门禁 + 终审 + 全程 |

**建模手**负责将实际问题转化为数学模型。工作包括理解题目背景、判断题号与题型（A 连续 / B 离散 / C 数据 / D 网络 / E 可持续 / F 政策）、选择模型与算法、设计求解思路、建立英文术语规范。

**编程手**负责把建模设计转成可运行的代码。工作包括按建模手的设计编写求解代码、验证结果、生成符合美赛正文要求的图表（5.9 in 宽、≥300 DPI、图内文字全英文）、撰写 README。

**论文手**负责把前两个阶段的成果整理成英文论文。工作包括整理建模文档与代码结果、规划章节结构、撰写完整论文、核对图表引用、最后写并打磨 Summary Sheet、完成 AI 使用披露。

**指导教师**负责在阶段切换点做门禁审查，不通过则退回修正；赛前给思路启发和避坑提醒，全程答疑，但不替代建模手、编程手、论文手做具体决策。

### 多 agent（可选）

文献检索/阅读卡、结果验证/复现、终审/门禁这三类工作可以按需使用独立子 agent。触发条件、分工、回传格式与合并规则见 [references/多agent协作指南.md](references/多agent协作指南.md)。主线写作、Narrative Spine、术语与符号一致性、模型/算法的最终选择留在一个主 agent；不投票，不并行写同一文件。

```mermaid
flowchart LR
    N_Main["主 agent 主笔与最终选择"]
    N_Lit["文献扇出子 agent"]
    N_Verify["独立验证子 agent"]
    N_Review["多视角审查子 agent"]

    N_Main -->|"文献检索与阅读卡"| N_Lit
    N_Lit -->|"结构化记录"| N_Main
    N_Main -->|"结果验证与复现"| N_Verify
    N_Verify -->|"claim 数值 trace 表"| N_Main
    N_Main -->|"时间允许时终审"| N_Review
    N_Review -->|"带证据的问题清单"| N_Main
```

## 特性

- **三阶段协作**：建模分析、代码实现、论文撰写，各有产出与门禁。
- **独立审查 agent**：门禁使用 `math-reviewer`（定义在 `.claude/agents/math-reviewer.md`）做证据化审查；没有该 subagent 的运行环境，用 `tools/review/审查agent提示词模板.md` 通过通用 Agent 工具启动。
- **全英文产出**：论文正文、图表文字、术语表一律英文，Summary 单独打磨。
- **三档方案**：建模阶段先给保守 / 中庸（默认推荐）/ 创新三档方案，每档含模型算法、可核验文献 DOI、数据假设、可行性、验证、风险与回退，交用户选择后写入 Selected。
- **文献检索与阅读卡**：`tools/paper_search` 支持 OpenAlex / arXiv / CrossRef 三个免费来源，可按年份、引用、日期排序，按 DOI 复核；配套 `search_strategy.md`、`reading_and_analysis.md` 与 `templates/文献阅读卡.md`。
- **论文叙事（反防御 + 去报告化）**：`references/论文叙事/` 提供一句话论证、headline strength、Claim–Evidence–Boundary 表、自弱词黑名单、Weaknesses 适用边界写法、claim-first 段落、Introduction 漏斗；建模手在 `题目分析报告.md §8` 起草 Narrative Spine，论文手写作前必读，审查 agent 取证，`check_review.py` 做启发式提示。
- **算法资源库**：`assets/` 覆盖优化、预测、评价、图论、统计、综合、机器学习 7 类 60+ 算法，含公式、适用范围、关键文献与代码实现要点（速查起点，不是白名单；库外文献方法可用，写 DOI + justification）。
- **论文模板与规范**：`references/美赛论文模板.md` 含 Summary Sheet、Assumptions、Model Justification、Sensitivity/Error/Stability、Strengths & Weaknesses 等必写章节，遵循 25 页硬约束。
- **出版级绘图**：`tools/figure` 负责数据剖析、选图、面板/拆图、自检与导出；`scripts/plot_style.py` 统一样式与语义色；`assets/figure-templates/` 提供 17 个论文级绘图模板。默认 5.9 in 正文宽、单面板；多面板先分配证据角色（setup/主证据/对照/消融/分层/正交验证/扰动/边界/机理），采用 hero + 从属的不等分布局；语义角色固定，配色组可选（默认 mcm，项目级锁定）。
- **论文示意图**：Our Work 总体框架图（Figure 1）、数据管线、算法架构、机理/反馈、决策/政策流程。Mermaid 用于逻辑/低–中密度，HTML/CSS 用于高密度架构图，Matplotlib/TikZ 兜底。
- **数据源目录**：`tools/data_sources` 按题型/领域检索公开数据集（`--fast` 只出无需账号/订阅/重格式的源），附获取协议、来源台账模板与 `check_ledger.py` 检查。
- **终稿导出双线**：A 线 `tools/latex/` 默认使用 MCM_Latex2026（mcmthesis）模板，自动校验 25 页、字体嵌入、内嵌 DPI、子问题覆盖并合并成控制号命名的 PDF；B 线 `tools/docx/` 生成 `完整论文.docx`，含 Summary Sheet、控制号页眉、Word 原生 OMML 公式，由用户在 Word 中另存 PDF。两条线都是交接后 `paper.md` 冻结，改动只进所选线路的源文件。
- **AI 合规**：各阶段门禁冻结时写 `ai_usage_log.md`，提交前落定正文行内引用、References 工具条目与 `AI_Use_Report.md`（25 页之后，不计页数）。
- **O 奖语料**：30 篇 2022/2023/2025 美赛 O 奖论文 + 18 篇 Summary 原文，供对照学习。
- **避坑指南**：`references/常见错误与避坑指南.md` 整理 6 项致命错误、25 个常见错误（含防御性写作、实验报告腔）、时间管理建议与提交前检查清单。
- **附带子 skill**：`tools/` 含 docx、pdf、xlsx、paper_search、data_sources、review、figure、latex；各目录自带 `SKILL.md` 与脚本。

## 创新与灵活性

技能鼓励灵活建模，但不把“创新”作为必须的标签。

- 模型组合：如机理微分方程 + 启发式优化 + 蒙特卡洛不确定性传播；PageRank 可用于评价指标网络，博弈论可用于政策题。
- 题目特殊分析：当常规方法不适用时调整思路；为本题自造一个有名字的指标或模型（O 奖常见做法，如 Subset Entropy、香槟塔模型）。
- 创新记录：在分析文档中说明选择理由（为什么不是别的模型），在论文中突出创新点，并在 Summary 中给出可量化的收益。

## 快速开始

### 安装

手动安装：

1. 下载本项目的 ZIP 或克隆到本地。
2. 将文件夹复制到对应工具的 skills 目录：
   - Claude Code：macOS/Linux 为 `~/.claude/skills/`，Windows 为 `%USERPROFILE%\.claude\skills\`
   - WorkBuddy 或其他支持 Skill 的工具：放到其 skills 目录或用户级 `~/.workbuddy/skills/`
3. 目录结构应包含 `SKILL.md`、`README.md`、`.claude/`、`scripts/`、`assets/`、`references/` 与 `tools/`。

验证安装：重启工具或重新加载 skills 后，在对话中输入“帮我做这道美赛题”，技能应被激活。

### 目录结构

```
MCM-skill/
├── SKILL.md                    # 技能主文档（工作流 + 资源索引）
├── README.md                   # 本文件
├── .claude/                    # 独立审查 agent（可选）
│   └── agents/math-reviewer.md # 门禁独立审查员
├── scripts/                    # 绘图工具箱（顶层）
│   ├── plot_style.py           # 出版级统一样式（语义角色 + 可选配色组，默认 mcm）
│   └── figure_audit.py         # 图表自检（子问题覆盖/空文件）
├── assets/                     # 算法资源库 + 配色 + 绘图模板
│   ├── README.md               # 算法快速索引（7 大类，按题型匹配）
│   ├── 01-优化算法说明.md
│   ├── 02-预测类算法说明.md
│   ├── 03-评价类算法说明.md
│   ├── 04-图论与网络分析算法说明.md
│   ├── 05-统计分析与数据处理算法说明.md
│   ├── 06-综合类算法说明.md
│   ├── 07-机器学习算法说明.md
│   ├── 期刊配色方案.md         # 语义角色 + mcm 默认/7 套可选配色组规则
│   └── figure-templates/       # 17 个论文级科研绘图模板（render_template.py）
├── references/                 # 各阶段说明文档
│   ├── roles/                  # 角色说明
│   │   ├── 指导教师说明.md     # 指导教师工作细则
│   │   ├── 建模手说明.md       # 建模分析阶段工作细则
│   │   ├── 编程手说明.md       # 代码实现阶段工作细则
│   │   └── 论文手说明.md       # 论文撰写阶段工作细则
│   ├── Outstanding Thesis/     # 优秀论文资源库
│   │   ├── MCM/                # 美赛 O 奖论文 30 篇（2022/2023/2025）
│   │   │   ├── 标签索引.md     # 按题号/算法/年份/写作特点检索
│   │   │   └── _summary_raw.txt
│   │   └── README.md
│   ├── 美赛论文模板.md         # MCM/ICM 专用模板（英文，25 页 + Summary Sheet）
│   ├── 常见错误与避坑指南.md
│   ├── 摘要写作/               # Summary 写作方法学
│   │   ├── 摘要写作方法论.md
│   │   ├── Summary语料.md
│   │   └── analysis/templates/mistakes/checklist/example.md
│   ├── 论文叙事/               # 论文叙事方法学（反防御 + 去报告化）
│   │   ├── 论文叙事方法论.md
│   │   ├── 反防御写作.md
│   │   ├── 去报告化.md
│   │   └── 自查清单.md
│   ├── 多agent协作指南.md      # 多 agent 协作（可选）
│   └── AI使用报告/             # COMAP AI 政策合规模块
│       ├── README.md
│       ├── 规范与红线.md
│       ├── 报告结构模板.md
│       ├── 一致性自检清单.md
│       └── scripts/ai_report_audit.py
└── tools/                      # 附带的子 skill（含各自 SKILL.md 与脚本）
    ├── docx/                   # Word 读取 + 美赛 B 线导出
    ├── pdf/                    # PDF 文档读取/处理
    ├── xlsx/                   # Excel 表格读取/处理
    ├── paper_search/           # OpenAlex / arXiv / CrossRef 文献检索与阅读卡
    ├── data_sources/           # 公开数据集目录 + 获取协议 + 来源台账
    ├── review/                 # 门禁自动检查（check_review.py + 审查agent提示词模板）
    └── figure/                 # 科研可视化子 skill
        ├── scripts/render_mermaid.py
        ├── scripts/render_html.py
        └── templates/schematic/
```

> 安装时可裁剪：如果工作区里还有开发素材目录（如 `参考论文/`、`_参考skill/`），它们不属于 skill 本体，不必一起拷贝。30 篇 O 奖论文已精选进 `references/Outstanding Thesis/MCM/`。

### 使用提醒

1. **两个目录**：技能目录 `SKILL_ROOT`（含 `SKILL.md` 的目录）与解题目录 `PROJECT_ROOT` 不同。技能内 `references/`、`tools/`、`assets/`、`scripts/` 的读取与脚本命令都以 `SKILL_ROOT` 为基准，运行脚本时写成 `python <SKILL_ROOT>/tools/...`（详见 `SKILL.md` 顶部资源路径约定）。
2. **官方规则优先**：本技能记录的数值（25 页、≥12 pt、控制号页眉、提交截止时间等）以 2027 届官方页面核验为准；开赛前必须用当届官方 Instructions 复核，与官方冲突时以官方为准并记录依据。
3. **独立审查 agent**：门禁使用 `.claude/agents/math-reviewer.md`；若运行环境不注册该 subagent（如 WorkBuddy），改用 `tools/review/审查agent提示词模板.md` 里的提示词，通过通用 Agent 工具启动独立审查子代理。
4. **pdf/xlsx/paper_search/data_sources 等子 skill**：本库在 `tools/` 提供各子 skill 的副本（`SKILL.md` + 脚本）。若环境未单独注册同名 skill，按其目录内 `SKILL.md` 用 Bash 调用脚本即可，无需额外安装。

### 使用

直接调用技能：

```
/mcm-math-modeling 帮我做这道美赛 C 题
```

在对话中使用：

```
用户: "帮我分析这道 MCM B 题用什么模型"

模型:
1. 建模分析：分析题目，选择模型
2. 代码实现：编写代码，求解结果
3. 论文撰写：撰写英文论文 + Summary Sheet
```

分阶段使用：

```
/mcm-math-modeling 进行建模分析
/mcm-math-modeling 进行代码实现
/mcm-math-modeling 进行论文撰写
/mcm-math-modeling 帮我写 Report on Use of AI
```

> **AI 使用提示**
>
> AI 生成的英文论文常有套路连接词、空洞的重要性陈述与机械三段式。请勿直接使用 AI 生成的全文，建议把生成内容作为参考和框架，结合自己的理解和分析修改，并补充个人见解与创新点；按 `references/roles/论文手说明.md` 的英文反 AI 味清单与 `references/论文叙事/自查清单.md` 逐项自查。COMAP 要求对 AI 使用公开透明并逐项人工核验，隐瞒或虚假声明可能直接 Disqualified。

## 配置说明

运行时依赖（按需）：求解与脚本基于 Python 3。基础解题需 `numpy pandas scipy scikit-learn matplotlib openpyxl`；`tools/pdf` 需 `pdfplumber`/`pypdf`，`tools/docx` 需 `python-docx`，`tools/xlsx` 公式重算需本机 LibreOffice，`paper_search` 需联网（OpenAlex 建议设 `OPENALEX_API_KEY`，arXiv / CrossRef 免 key）。未装对应库时，对应子 skill 的自动能力不可用，其余功能不受影响。

### Paper Search 配置（免费）

`paper_search` 使用三个免费来源：OpenAlex（跨学科；建议设免费 `OPENALEX_API_KEY`，无 key 共享每日额度易 429）、arXiv（最新预印本）、CrossRef（回退 / DOI 复核）。`--email` / `--mailto` 可选，向后兼容。检索策略见 `tools/paper_search/references/search_strategy.md`。

| 项目 | 说明 |
|---|---|
| 来源 | OpenAlex / arXiv / CrossRef（均免费） |
| OpenAlex API | https://api.openalex.org |
| 文档 | https://docs.openalex.org/ |
| 认证方式 | OpenAlex 建议免费 API key（`OPENALEX_API_KEY`）；`--email/--mailto` 可选；arXiv / CrossRef 免 key |
| 费用 | 完全免费（不使用付费 Scopus / ScienceDirect） |

命令行运行脚本：

```bash
python tools/paper_search/scripts/openalex_scholar.py \
  --query "sensitivity analysis model" --year-from 2021 --sort cited_by_count \
  --email "your-email@example.com"   # 邮箱可选；建议设 OPENALEX_API_KEY
```

代码调用：

```python
from openalex_scholar import OpenAlexScholar

scholar = OpenAlexScholar(email="your-email@example.com")
papers = scholar.search_papers("linear programming optimization")
```

建模手和论文手建议在建模分析阶段设置 `OPENALEX_API_KEY`；arXiv / CrossRef 无需 key。检索策略、新鲜度、去重与留痕见 `tools/paper_search/references/search_strategy.md`。

注意事项：

- OpenAlex 建议设置免费 `OPENALEX_API_KEY`（无 key 共享每日额度，易 429）；`--email/--mailto` 可选。
- 近 1–2 年新预印本用 arXiv（`arxiv_search.py --sort date`）；CrossRef（`crossref_search.py`）作免费回退。
- 引用前用 `--doi` 复核；策略、去重、留痕见 `tools/paper_search/references/search_strategy.md`。

## 算法资源库

`assets/` 覆盖优化、预测、评价、图论网络、统计分析、综合算法、机器学习 7 类。资源库是速查起点，不是选型白名单；库外文献方法可用，写 DOI + justification 即可。选题时还要结合 `references/建模常见模式.md`（模型组合模式）与 `tools/paper_search` 文献检索。

| 类别 | 算法数量 | 代表算法 |
| --- | --- | --- |
| 优化算法 | 15 | 线性规划、遗传算法、PSO、模拟退火、鲸鱼优化、麻雀搜索、多目标优化 |
| 预测算法 | 11 | 灰色预测、ARIMA、神经网络、Prophet、LSTM、XGBoost/LightGBM、时空预测 |
| 评价算法 | 11 | AHP、TOPSIS、熵权法、灰色关联、DEA、区间数评价、改进 TOPSIS |
| 图论网络 | 6 | 最短路径、最大流、MST、匹配问题 |
| 统计分析 | 9 | K-Means、层次聚类、DBSCAN、SOM、GMM、PCA、因子分析、CCA、NMF |
| 综合算法 | 6 | 蒙特卡洛、排队论、博弈论、马尔科夫链、微分方程 |
| 机器学习 | 10 | 随机森林、AdaBoost、孤立森林、CNN、RNN/LSTM、Transformer、GNN、强化学习、集成学习、SHAP/LIME |

## 适用竞赛

- 美赛 MCM（A 连续 / B 离散 / C 数据洞察）
- 美赛 ICM（D 运筹与网络科学 / E 可持续性 / F 政策）
- 其他要求英文论文的数学建模竞赛和课程项目

## 更新日志

### 2026-12

- 新增 `references/论文叙事/`：反防御写作、去报告化、自查清单、论文叙事方法论；论文手与审查 agent 接入。
- 建模阶段新增三档方案（保守 / 中庸 / 创新）→ 用户选择；`题目分析报告.md` 新增 §2.5。
- `tools/paper_search` 升级：OpenAlex / arXiv / CrossRef 三个免费来源，支持年份过滤、引用/日期排序、`--doi` 复核与阅读卡（`reading_and_analysis.md`）。
- 新增 `references/多agent协作指南.md`：文献扇出、独立验证、多视角审查（可选）。
- 参考论文库新增 6 篇 2025 年 O 奖论文（A–F 各 1 篇，来源 Running-Turtle1/MCM-ICM）；标签索引、Summary 语料与检索表同步更新。
- 新增 NOAI 英文适配与 Hard steps（防跳步）检查。

### 2026-09 美赛版

- 由 CUMCM（国赛）版本改造：架构、流程、角色不变，上下游内容改为美赛口径。
- 全流程英文化：论文正文、术语表、图表文字、Summary Sheet、参考文献（IEEE 默认 / APA 可选）。
- 论文模板改为 `references/美赛论文模板.md`：25 页总限制、Summary Sheet 置首、`Team # xxx, Page X of 25` 页眉、身份信息禁令。
- 参考论文库替换为 24 篇 2022/2023 美赛 O 奖论文（A–F 全覆盖）+ 检索索引。
- 新增 `references/摘要写作/Summary语料.md`（12 篇 O 奖 Summary 原文 + 结构观察）。
- AI 合规改为 COMAP 口径：正文行内引用 + References 列工具 + 25 页之后追加 `Report on Use of AI`。
- 反 AI 味清单改为英文写作语境（AI 高频英文词、套路连接词、空洞重要性陈述）。
- 门禁脚本 `check_review.py` 改为美赛口径：Summary 词数/一页、References ≥5 且含 AI 工具条目、图表全英文标签、页数预算。
- 原国赛资料（CUMCM 论文与中文摘要语料）备份到仓库外，未随库分发。

### v2.0（原国赛版）

- 引入论文 AI 味去除系统（基于 Wikipedia "Signs of AI writing"）。
- 引入独立审查 agent 门禁机制（自动检查 + 证据化审查）。

## 附带的子 skill

| 子 skill | 功能 | 使用场景 |
| --- | --- | --- |
| `tools/pdf` | PDF 文档读取、文本与表格提取 | 读取比赛题目、学习优秀论文 |
| `tools/xlsx` | Excel 表格处理、公式计算 | 处理题目数据、输出结果表格 |
| `tools/paper_search` | OpenAlex / arXiv / CrossRef 文献检索 + 阅读卡 | 文献检索、DOI 复核、阅读卡；建议设 `OPENALEX_API_KEY` |
| `tools/data_sources` | 公开数据集目录 + 获取协议 + 来源台账 | 找数据、核验许可/访问日期、写 Data Sources |
| `tools/review` | 阶段门禁自动检查（可验证项） | 模型选型/数据有效性/结果可追溯/格式检查 |
| `tools/docx` | Word 读取 + 美赛论文 Word 构建与校验（B 线） | 读取 .docx 输入；终审后导出 Word（OMML 公式/控制号页眉/OOXML 校验），PDF 由用户自转 |
| `tools/figure` | 科研可视化子 skill（选图/契约/自检/导出/示意图/面板角色/语义色） | 画图前读 `tools/figure/SKILL.md` |
| `tools/latex` | MD→LaTeX 转换 + 编译 + 官方硬约束校验（A 线） | 终审后转 LaTeX/出 PDF（默认 MCM_Latex2026/mcmthesis 模板） |

Paper Search 配置提醒：使用 `paper_search` 前建议设置 `OPENALEX_API_KEY`；详见上方配置说明。

独立审查机制：阶段门禁由 `tools/review` 自动检查脚本先给出客观报告，再由独立审查 agent 做证据化审查；详见 `references/roles/指导教师说明.md`。

各角色使用的工具：

- 建模手：`pdf` 读题目、`xlsx` 分析数据、`data_sources` 找公开数据、`paper_search` 检索文献、`tools/figure` 规划图表。
- 编程手：`xlsx` 处理表格、使用公式而非硬编码、产出 Our Work 框架图与示意图、图内文字全英文。
- 论文手：用 Markdown 撰写英文论文、引用 Figure 1 与数据来源台账、用 `paper_search` 交叉验证文献、最后写 Summary。
