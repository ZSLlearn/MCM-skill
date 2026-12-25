# 🎯 MCM Math Modeling Skill

<div align="center">

**为美赛（MCM/ICM，COMAP 主办）提供的结构化三阶段工作流程**

![License](https://img.shields.io/badge/license-MIT-green.svg)

<br/>

> 📌 **本项目由原 CUMCM（国赛）版本改造而来**：架构、流程、角色（三角色 + 一指导、三阶段 + 门禁）保持不变，全部上下游内容已改为美赛口径——英文论文、25 页总限制、Summary Sheet 置首、控制号页眉、COMAP 的 AI 使用政策与 `Report on Use of AI`。

</div>

---

## 📖 简介

本技能为美赛（MCM/ICM）提供**建模分析 → 代码实现 → 论文撰写**三阶段协作工作流程，配合**指导教师**阶段门禁审查，确保建模、编程、论文撰写三个环节紧密衔接，产出可提交的高质量英文建模论文。

与国赛版的根本差别：

| 维度 | 国赛（CUMCM） | 美赛（MCM/ICM） |
| --- | --- | --- |
| 论文语言 | 中文 | **英文（≥12 pt）** |
| 篇幅 | 正文 ≤20 页，无目录 | **整个提交 ≤25 页**（Summary + 正文 + 目录 + 参考文献 + 附录 + 代码全计入） |
| 摘要 | ≥300 字 ≤1000 字 | **Summary Sheet 必须是第 1 页**，一页以内，评委权重极高 |
| 身份标识 | 按国内手册 | **每页页眉 `Team # 控制号, Page X of 25`，不得出现姓名/学校/指导教师** |
| 参考文献 | GB/T 7714 | **APA / IEEE 等英文学术格式，AI 工具也要列入** |
| AI 政策 | 声明 + 支撑材料 | **正文行内引用 + References 列工具 + 25 页之后追加 `Report on Use of AI`（不计页数）** |
| 评审侧重 | 结果精准、格式规范 | **思路过程、模型论证、敏感性/误差/稳定性、优缺点、英文表达** |

## 💡 创新指南

本技能鼓励创新和灵活性：

### 🔗 算法组合

- 可组合多个算法：如"机理微分方程 + 启发式优化 + 蒙特卡洛不确定性传播"
- 参考不同类别的算法：如 PageRank 用于评价指标网络、博弈论用于政策题

### 🔍 题目特殊分析

- 当常规方法不适用时，灵活调整
- 分析题目独特性，为本题**自造一个有名字的指标或模型**（O 奖常见动作，如 Subset Entropy、香槟塔模型）

### 📝 创新记录

- 在分析文档中说明选择理由（为什么不是别的模型）
- 在论文中突出创新点，并在 Summary 里给出可量化的创新收益

## ✨ 特性

- 🔄 **三阶段协作**：建模分析、代码实现、论文撰写，各司其职
- 🎓 **指导教师把关**：赛前思路启发 + 三阶段门禁审查 + 终稿全面审查，不通过不放行
- 🌐 **全英文产出**：论文 Markdown 正文、图表文字、术语表一律英文，Summary 单独打磨
- 📚 **算法资源库**：涵盖优化、预测、评价、图论、统计、综合、机器学习7大类60+算法（速查起点，不是白名单；库外文献方法可用，写 DOI + justification）
- 💻 **代码模板**：Python 代码模板，符合美赛正文可读的出版级图表标准
- 📄 **论文规范**：美赛专用模板，包含 Summary Sheet、Assumptions、Model Justification、Sensitivity/Error/Stability、Strengths & Weaknesses 等必写章节，符合 25 页硬约束
- 🎤 **论文叙事（反防御 + 去报告化）**：论文是学术发布会，不是实验报告——`references/论文叙事/` 提供一句话论证 / headline strength / Claim–Evidence–Boundary 表、自弱词黑名单、Weaknesses 写成"适用边界"、Results 按 claim 组织、claim-first 段落、Introduction 漏斗；建模手在 `题目分析报告.md §8` 起草叙事主线，论文手写作前必读、审查 agent 取证、`check_review.py` 启发式扫防御词 / 过程流水账 / 图先行段落
- 🎨 **出版级绘图**：`tools/figure` 科研可视化子 skill（数据剖析 → 图表契约 → 选图 → 绘制 → 自检 → 导出，含 Nature 布局观察与 18 条避坑）+ `scripts/plot_style.py` 增色 helper + **17 个**论文级绘图模板；**默认 5.9 in 正文宽、单面板**，多面板必须先分配证据角色（setup/主证据/对照/消融/分层/正交验证/扰动/边界/机理）并采用 hero + 从属的不等分布局；语义角色固定，配色组可选（默认 mcm，项目级锁定）
- 🧭 **论文示意图**：Our Work 总体框架图（Figure 1，整合整篇工作）、数据管线、算法架构、机理/反馈、决策/政策流程；**Mermaid** 做逻辑/低–中密度（`.mmd` → SVG + PNG），**HTML/CSS** 做高密度架构图（`.html` → PDF + PNG），Matplotlib/TikZ 兜底
- 📚 **数据源目录**：`tools/data_sources` 按题型/领域检索公开数据集（`--fast` 只出无需账号/订阅/重格式的源），附获取协议、来源台账模板与 `check_ledger.py` 检查
- 📐 **终稿导出双线（二选一，由你定）**：终审通过后把 `paper.md` 导出为终稿——
  **A 线 LaTeX → PDF**（`tools/latex/`：默认使用 **MCM_Latex2026（mcmthesis）** 模板，本 skill 编译，自动校验 25 页/字体嵌入/内嵌 DPI/子问题覆盖，合并成控制号命名的单个 PDF）；
  **B 线 Word**（`tools/docx/`：生成 `完整论文.docx`，第 1 页 Summary Sheet、页眉控制号、公式为 Word 原生 OMML，你在 Word 里改并自行另存 PDF）。
  **两条线都：交接后 md 冻结，改动只进所选那条线的源文件**
- 🛠️ **附带子skill**：`tools/` 附带 docx、pdf、xlsx、paper_search、data_sources、review、figure、latex 等子skill 目录（含各自 SKILL.md 与脚本），支持：
  - 📑 **pdf skill**：读取PDF题目、提取文本和表格数据
  - 📊 **xlsx skill**：处理Excel表格数据、结果输出，使用公式而非硬编码
  - 🔎 **paper_search skill**：免费三源（OpenAlex / arXiv / CrossRef）搜学术论文；支持按年份 / 引用 / 日期排序、`--doi` 复核（OpenAlex 建议设 `OPENALEX_API_KEY`）；含读文献（三遍法 / 阅读卡 / 对比矩阵）
  - 📚 **data_sources skill**：按题型/领域检索公开数据集，记录来源/许可/访问日期/引用
  - 📋 **review skill**：阶段门禁自动检查（`check_review.py`）
  - 📝 **docx skill**：仅用于**读取** Word 输入（本 skill 不产出 docx，论文与报告均为 Markdown）
- 📝 **Markdown 撰写 → 终稿导出**：写作与审阅阶段用 Markdown（`paper.md`，支持 LaTeX 公式）；终审通过后按 `references/终稿导出与交付冻结.md` 二选一导出（LaTeX 出 PDF / Word 自转 PDF），之后改动只进所选那条线的源文件
- 🏆 **美赛适配**：建模策略、论文结构、英文表达、AI 披露全面适配 MCM/ICM 评审标准
- 📄 **O 奖语料**：24 篇 2022/2023 美赛 O 奖论文 + 12 篇真实 Summary 原文，供对照学习
- ⚠️ **避坑指南**：整理了 6 项致命错误 + 25 个竞赛常见错误（含防御性写作、实验报告腔）、时间管理建议、提交前终极检查清单

## 🔄 工作流程

下图是**全流程详图**：实线为正常推进，虚线为门禁不通过时的退回路径。

- **三道门禁**（门禁 1 建模 / 门禁 2 编程 / 终审）固定三步：跑自动检查脚本 → 启动独立审查 agent → 汇总结论；**任一 FAIL 必须退回修正**。
- **AI 合规**是条件分支：使用了 AI 才走留痕 → 行内引用 → `AI_Use_Report.md`。
- **终稿导出二选一**（A 线 LaTeX 出 PDF，B 线 Word 自转 PDF），**转换即冻结 `paper.md`**，之后只改所选线路的源文件。
- 每一步对应的命令、校验口径与常见阻塞，见 [references/终稿导出与交付冻结.md](references/终稿导出与交付冻结.md) 与 [SKILL.md](SKILL.md)。

```mermaid
flowchart TB
    N_Rules["第零步 赛前准备 让用户提供当届官方 Instructions 并逐项核验 25 页 12 pt Summary 首页 匿名 AI 政策"]
    N_Schedule["排期与锚点 内容冻结 最迟安全导出 全程维护 Checkpoint V1"]
    N_Survey["O 奖论文调研 按题号检索 只学结构与写法 不照搬"]

    subgraph S_Stage1["第一阶段 建模分析 建模手"]
        N_Model["读题定题 问题分析 模型选择与论证 算法设计 Validation Plan"]
        N_Out1["题目分析报告 md 加 术语表格 md 术语以英文为准"]
    end

    N_G1["门禁 1 自动检查 modeling 加 独立审查 agent"]

    subgraph S_Stage2["第二阶段 代码实现 编程手"]
        N_Code["qN_solve.py 逐问求解 固定随机种子"]
        N_Plot["出图 走 plot_style 加 tools figure 规范 默认单面板"]
        N_Out2["results 目录 加 figures 目录 加 README"]
    end

    N_G2["门禁 2 自动检查 programming 加 figure_audit 加 独立审查 agent"]

    subgraph S_Stage3["第三阶段 论文撰写 论文手"]
        N_Draft["英文正文 从 Introduction 写到 Conclusion"]
        N_Summary["Summary Sheet 最后写 投入约 20 时间 严格 1 页"]
        N_Paper["paper md 第 1 页即 Summary Sheet"]
    end

    N_G3["终审 自动检查 paper 加 独立审查 agent"]
    N_AIGate{"本队是否使用了 AI"}

    subgraph S_AI["AI 合规 使用了 AI 时条件触发"]
        N_Log["ai_usage_log md 各阶段门禁冻结时留痕"]
        N_AI["正文行内引用 加 References 工具条目"]
        N_Report["AI_Use_Report md 附在正文之后 不占 25 页"]
    end

    subgraph S_Export["第五步 终稿导出 二选一 由用户决定"]
        N_Decide{"用户要求导出 并选定线路"}
        N_Tex["A 线 md_to_latex convert 生成 LaTeX 工程"]
        N_Freeze["交接即冻结 paper md 之后只改所选线路的源文件"]
        N_Build["latex_paper build 编译 任何预警默认阻断发布"]
        N_Val["latex_paper validate 页数 字体嵌入 内嵌 DPI 子问题覆盖"]
        N_Merge["merge 正文加 AI 报告 生成 控制号 pdf"]
        N_Docx["B 线 md_to_docx convert 在 Word 模板上增量填充"]
        N_DocxVal["paper_format validate 加 office validate"]
        N_WordPdf["Word 中确认正文不超 25 页 另存 PDF 小于 20 MB"]
    end

    N_Spot["人工逐页抽检 首页 Summary 页眉控制号 无身份信息 图表清晰"]
    N_Submit["在线表单提交 控制号 加 Advisor ID 加 题号 加 AI 是否使用"]

    N_Rules --> N_Schedule
    N_Schedule --> N_Survey
    N_Survey --> N_Model
    N_Model --> N_Out1
    N_Out1 --> N_G1
    N_G1 -->|"通过"| N_Code
    N_G1 -.->|"不通过 退回修正"| N_Model
    N_Code --> N_Plot
    N_Plot --> N_Out2
    N_Out2 --> N_G2
    N_G2 -->|"通过"| N_Draft
    N_G2 -.->|"不通过 退回修正"| N_Code
    N_Draft --> N_Summary
    N_Summary --> N_Paper
    N_Paper --> N_G3
    N_G3 -->|"通过"| N_AIGate
    N_G3 -.->|"不通过 退回修正"| N_Paper
    N_G1 --> N_Log
    N_G2 --> N_Log
    N_G3 --> N_Log
    N_AIGate -->|"使用了 AI"| N_Report
    N_AIGate -->|"未使用 AI"| N_Decide
    N_Log --> N_AI
    N_AI --> N_Report
    N_Report --> N_Decide
    N_Decide -->|"A 线 LaTeX 出 PDF"| N_Tex
    N_Decide -->|"B 线 Word 自转 PDF"| N_Docx
    N_Tex --> N_Freeze
    N_Docx --> N_Freeze
    N_Freeze --> N_Build
    N_Freeze --> N_DocxVal
    N_Build --> N_Val
    N_Val --> N_Merge
    N_DocxVal --> N_WordPdf
    N_Merge --> N_Spot
    N_WordPdf --> N_Spot
    N_Spot --> N_Submit
```

### 各阶段详细任务

|        阶段        | 任务                                                                                 | 产出                        |
| :----------------: | ------------------------------------------------------------------------------------ | --------------------------- |
| **建模分析** | 题目分析、文献/算法搜索、**三档方案（保守/中庸/创新）→ 用户选择**、模型选择、算法设计、英文术语规范、**Narrative Spine（一句话论证 + claim–evidence 表）**，使用pdf/xlsx skill读取题目和数据 | 分析报告 + 术语表 |
| **代码实现** | 代码编写、结果求解、结果验证、迭代改进、数据可视化、文档说明，使用xlsx skill处理表格 | 代码 + 结果 + 图表 + README |
| **论文撰写** | 资料收集、论文规划、**叙事设计（反防御 + 去报告化）**、英文撰写、Summary 打磨，使用 Markdown 格式撰写论文 | `paper.md` + `AI_Use_Report.md` |

### 四角色介绍

本技能采用**三角色（建模/编程/论文）+ 一指导**的四角色协作模式：

|        角色        | 定位 | 核心能力                 | 介入时机                        |
| :----------------: | ---- | ------------------------ | ------------------------------- |
|  **建模手**  | 大脑 | 数学建模、算法设计       | 第一阶段：建模分析              |
|  **编程手**  | 双手 | 代码实现、数据可视化     | 第二阶段：代码实现              |
|  **论文手**  | 喉舌 | 英文学术写作、成果整理   | 第三阶段：论文撰写              |
| **指导教师** | 舵手 | 方向把关、质量审查、答疑 | 赛前 + 三阶段门禁 + 终审 + 全程 |

**📘 建模手** - 团队的大脑

建模手负责将实际问题转化为数学模型，是整个建模过程的起点。主要工作包括：深入理解题目背景、判断题型（A 连续 / B 离散 / C 数据 / D 网络 / E 可持续 / F 政策）、选择合适的数学模型和算法、设计求解思路、建立**英文**术语规范确保全文一致性。

**💻 编程手** - 团队的双手

编程手负责将建模手的理论设计转化为可运行的代码。主要工作包括：严格按照建模分析的思路编写代码、求解问题并验证结果、生成符合美赛正文（5.9 in、≥300 DPI）且**图内文字全英文**的可视化图表、撰写项目说明文档。

**📝 论文手** - 团队的发言人

论文手负责将前两个阶段的工作成果整理成**英文**学术论文。主要工作包括：收集分析建模文档和代码结果、规划论文章节结构、撰写符合美赛规范的完整论文、确保图表引用正确、Summary Sheet 最后写并反复打磨、对 AI 使用做行内披露。

**🎓 指导教师** - 团队的舵手

指导教师负责在三个阶段的切换点进行质量门禁审查，不通过则退回修正。赛前给出思路启发和避坑提醒，建模完成后审查分析文档，编程完成后检查结果完整性，论文完成后进行终审和英文反 AI 味专项检查。全程可答疑，但不替代建模手/编程手/论文手做具体决策。

## 🚀 快速开始

### 📦 安装

#### 方法一：手动安装（推荐）

1. 下载本项目的 ZIP 或克隆到本地
2. 将文件夹复制到对应工具的 skills 目录：

   **Claude Code:**

   - **macOS/Linux**: `~/.claude/skills/`
   - **Windows**: `%USERPROFILE%\.claude\skills\`

   **WorkBuddy / 其他支持 Skill 的工具：** 放到其 skills 目录或用户级 `~/.workbuddy/skills/`
3. 确保文件夹结构如下：

```
MCM-skill/
├── SKILL.md              # 技能主文档
├── README.md             # 本说明文件
├── .claude/              # 独立审查 agent（math-reviewer，可选）
├── scripts/              # 绘图工具箱（plot_style / figure_audit）
├── assets/               # 算法资源库 + 期刊配色 + 绘图模板
├── references/           # 角色/模板/避坑/优秀论文/摘要写作/论文叙事/AI使用报告/终稿导出
└── tools/                # 附带的子skill（docx/pdf/xlsx/paper_search/data_sources/review/figure/latex）
```

#### ✅ 验证安装

重启工具或重新加载 skills 后，在对话中输入"帮我做这道美赛题"，技能应被激活。

---

### ⚠️ 使用提醒（重要）

1. **两个目录**：技能目录 `SKILL_ROOT`（安装后含 `SKILL.md` 的本目录）与解题目录 `PROJECT_ROOT` 不同。技能内所有 `references/`、`tools/`、`assets/`、`scripts/` 的**读取与脚本命令均以 `SKILL_ROOT` 为基准**，运行脚本时写成 `python <SKILL_ROOT>/tools/...`（详见 `SKILL.md` 顶部「资源路径约定」）。
2. **官方规则优先**：本技能记录的数值（25 页、≥12 pt、控制号页眉、提交截止时间等）以 2027 届官方页面核验为准，**开赛前必须用当届官方 Instructions 复核**。与官方冲突时一律以官方为准并记录依据。
3. **独立审查 agent**：门禁使用的审查员定义见 `.claude/agents/math-reviewer.md`；若运行环境不注册该 subagent（如 WorkBuddy），改用 `tools/review/审查agent提示词模板.md` 里的提示词，通过通用 Agent 工具启动一个独立审查子代理。
4. **pdf/xlsx/paper_search/data_sources 等子skill**：本库在 `tools/` 附带各子skill 的完整副本（`SKILL.md` + 脚本）。若环境未单独注册同名官方 skill，按其目录内 `SKILL.md` 用 Bash 调用脚本即可，无需额外安装。

### ▶️ 使用

#### 基础用法

**1. 直接调用技能**

```
/mcm-math-modeling 帮我做这道美赛 C 题
```

**2. 在对话中使用**

```
用户: "帮我分析这道 MCM B 题用什么模型"

模型:
1. 📋 建模分析：分析题目，选择模型
2. 💻 代码实现：编写代码，求解结果
3. 📝 论文撰写：撰写英文论文 + Summary Sheet
```

**3. 分阶段使用**

```
/mcm-math-modeling 进行建模分析
/mcm-math-modeling 进行代码实现
/mcm-math-modeling 进行论文撰写
/mcm-math-modeling 帮我写 Report on Use of AI
```

> **⚠️ 重要提示**
>
> AI 生成的英文论文同样有明显的"AI 味道"（套路连接词、空洞重要性陈述、机械三段式）。**请勿直接使用 AI 生成的全文**，建议：
>
> - 将 AI 生成的内容作为参考和框架
> - 结合自己的理解和分析进行修改润色
> - 添加个人见解和创新点
> - 按 `references/roles/论文手说明.md` 的英文反 AI 味清单逐项自查
>
> **另：COMAP 要求对 AI 使用公开透明并逐项人工核验**，隐瞒或虚假声明可能直接 Disqualified。

---

## ⚙️ 配置说明

> **运行时依赖（按需）**：求解与脚本基于 Python 3。基础解题需 `numpy pandas scipy scikit-learn matplotlib openpyxl`；`tools/pdf` 需 `pdfplumber`/`pypdf`，`tools/docx` 需 `python-docx`（仅读取 Word 输入用），`tools/xlsx` 公式重算需本机 LibreOffice，`paper_search` 需联网（OpenAlex 建议设 `OPENALEX_API_KEY`；arXiv / CrossRef 免 key）。未装对应库时，对应子skill 的自动能力不可用，其余功能不受影响。

### 🔎 Paper Search 配置（免费）

`paper_search` skill 使用三个免费来源：**OpenAlex**（跨学科；建议设免费 `OPENALEX_API_KEY`，无 key 共享每日额度易 429）、**arXiv**（最新预印本）、**CrossRef**（回退 / DOI 复核）。`--email` / `--mailto` 可选（向后兼容）。检索策略见 `tools/paper_search/references/search_strategy.md`。

| 项目 | 说明 |
|---|---|
| **来源** | OpenAlex / arXiv / CrossRef（均免费） |
| **OpenAlex API** | https://api.openalex.org |
| **文档** | https://docs.openalex.org/ |
| **认证方式** | OpenAlex 建议免费 API key（`OPENALEX_API_KEY`）；`--email/--mailto` 可选；arXiv / CrossRef 免 key |
| **费用** | 完全免费（不使用付费 Scopus / ScienceDirect） |

**1. 命令行运行脚本时传入**

```bash
python tools/paper_search/scripts/openalex_scholar.py \
  --query "sensitivity analysis model" --year-from 2021 --sort cited_by_count \
  --email "your-email@example.com"   # 邮箱可选；建议设 OPENALEX_API_KEY
```

**2. 代码中调用时传入**

```python
from openalex_scholar import OpenAlexScholar

scholar = OpenAlexScholar(email="your-email@example.com")
papers = scholar.search_papers("linear programming optimization")
```

**3. 在各角色文档中使用**

建模手和论文手建议在建模分析阶段设置 `OPENALEX_API_KEY`；arXiv / CrossRef 无需 key。检索策略/新鲜度/去重/留痕见 `tools/paper_search/references/search_strategy.md`。

#### 注意事项

- 🔑 OpenAlex 建议设置免费 `OPENALEX_API_KEY`（无 key 共享每日额度，易 429）；`--email/--mailto` 可选
- 🆕 近 1–2 年新预印本用 arXiv（`arxiv_search.py --sort date`）；CrossRef（`crossref_search.py`）作免费回退
- 🧪 引用前用 `--doi` 复核；策略 / 去重 / 留痕见 `tools/paper_search/references/search_strategy.md`

---

## 📂 目录结构

```
MCM-skill/
├── SKILL.md                    # 技能主文档（工作流 + 资源索引）
├── README.md                   # 本文件
├── .claude/                    # 独立审查 agent（可选）
│   └── agents/math-reviewer.md # 门禁独立审查员
├── scripts/                    # 绘图工具箱（顶层）
│   ├── plot_style.py           # 出版级统一样式（语义角色 + 可选配色组，默认 mcm）
│   └── figure_audit.py         # 图表自检（子问题覆盖/空文件）
├── assets/                     # 算法资源库 + 绘图模板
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
│   ├── roles/                  # 角色说明文件夹
│   │   ├── 指导教师说明.md     # 指导教师工作细则（全程答疑+阶段门禁审查）
│   │   ├── 建模手说明.md       # 建模分析阶段工作细则
│   │   ├── 编程手说明.md       # 代码实现阶段工作细则
│   │   └── 论文手说明.md       # 论文撰写阶段工作细则（英文写作 + 反AI味）
│   ├── Outstanding Thesis/     # 优秀论文资源库
│   │   ├── MCM/                # 美赛 O 奖论文 24 篇（2022/2023，A–F 各 2 篇×2 年）
│   │   │   ├── 标签索引.md     # 按题号/算法/年份/写作特点检索
│   │   │   └── _summary_raw.txt# 24 篇 Summary Sheet 原文抽取稿
│   │   └── README.md           # 论文索引
│   ├── 美赛论文模板.md         # MCM/ICM 专用模板（英文，25 页硬约束 + Summary Sheet）
│   ├── 常见错误与避坑指南.md   # 竞赛常见错误与避坑指南
│   ├── 摘要写作/               # Summary 写作方法学
│   │   ├── 摘要写作方法论.md   # 入口：起草 → 二次验证 → 定稿
│   │   ├── Summary语料.md      # 12 篇 O 奖 Summary 原文 + 结构观察
│   │   └── analysis/templates/mistakes/checklist/example.md
│   ├── 论文叙事/               # 论文叙事方法学（反防御 + 去报告化）
│   │   ├── 论文叙事方法论.md   # 入口：一句话论证 / headline strength / Claim–Evidence–Boundary / 证据分配
│   │   ├── 反防御写作.md       # 自弱词黑名单、不利结果处置、Weaknesses 写成适用边界
│   │   ├── 去报告化.md         # 实验报告腔 → 论文腔：宏观章节 moves + 微观 claim-first 段落
│   │   └── 自查清单.md         # N/D/M/P/F 五组可勾选清单
│   └── AI使用报告/             # COMAP AI 政策合规模块
│       ├── README.md           # 模块入口（触发/流程/红线/门禁）
│       ├── 规范与红线.md
│       ├── 报告结构模板.md
│       ├── 一致性自检清单.md
│       └── scripts/ai_report_audit.py
└── tools/                      # 附带的子skill 目录（含各自 SKILL.md 与脚本）
    ├── docx/                   # Word 读取（只读；本 skill 不产出 docx）
    ├── pdf/                    # PDF 文档读取/处理
    ├── xlsx/                   # Excel 表格读取/处理
    ├── paper_search/           # OpenAlex 学术论文搜索
    ├── data_sources/           # 公开数据集目录 + 获取协议 + 来源台账（lookup/check_ledger）
    ├── review/                 # 门禁自动检查（check_review.py + 审查agent提示词模板）
    └── figure/                 # 科研可视化子 skill（选图/示意图/面板角色/语义色/自检）
        ├── scripts/render_mermaid.py   # Mermaid .mmd → SVG + 300 DPI PNG
        ├── scripts/render_html.py      # HTML/CSS → PDF + 300 DPI PNG
        └── templates/schematic/        # Mermaid 模板 + architecture.html 高密度模板
```

> 📌 **安装时可裁剪**：本工作区根目录下另有两个**开发素材目录**，不属于 skill 本体，
> 安装到 `~/.workbuddy/skills/` 时**不必一起拷贝**：
> - `参考论文/` — 82 篇 O 奖论文原始全集（未索引）。已精选 24 篇进
>   `references/Outstanding Thesis/MCM/`，索引齐全，够用。
> - `_参考skill/` — 改造时参照的第三方 skill，仅作对照。
>
> 只拷贝上面结构树里列出的内容，skill 即可正常工作。

## 🧮 算法覆盖

| 类别          | 算法数量 | 代表算法                                                                                     |
| ------------- | -------- | -------------------------------------------------------------------------------------------- |
| ⚙️ 优化算法 | 15       | 线性规划、遗传算法、PSO、模拟退火、鲸鱼优化、麻雀搜索、多目标优化                            |
| 📈 预测算法   | 11       | 灰色预测、ARIMA、神经网络、Prophet、LSTM、XGBoost/LightGBM、时空预测                         |
| ⭐ 评价算法   | 11       | AHP、TOPSIS、熵权法、灰色关联、DEA、区间数评价、改进TOPSIS                                   |
| 🕸️ 图论网络 | 6        | 最短路径、最大流、MST、匹配问题                                                              |
| 📊 统计分析   | 9        | K-Means、层次聚类、DBSCAN、SOM、GMM、PCA、因子分析、CCA、NMF                                 |
| 🎲 综合算法   | 6        | 蒙特卡洛、排队论、博弈论、马尔科夫链、微分方程                                               |
| 🤖 机器学习   | 10       | 随机森林、AdaBoost、孤立森林、CNN、RNN/LSTM、Transformer、GNN、强化学习、集成学习、SHAP/LIME |

## 🏆 适用竞赛

- 🇺🇸 美赛 MCM（A 连续 / B 离散 / C 数据洞察）
- 🌐 美赛 ICM（D 运筹与网络科学 / E 可持续性 / F 政策）
- 📚 其他要求英文论文的数学建模竞赛和课程项目

---

## 📋 更新日志

### 🇺🇸 美赛版 (2026-09)

> 由 CUMCM（国赛）版本改造：**架构、流程、角色不变**，上下游内容全面改为美赛口径。

- 🌐 全流程英文化：论文正文、术语表、图表文字、Summary Sheet、参考文献（APA/IEEE）
- 📄 论文模板改为 `references/美赛论文模板.md`：25 页总限制、Summary Sheet 置首、`Team # xxx, Page X of 25` 页眉、身份信息禁令
- 🏆 参考论文库替换：CUMCM 论文 → **24 篇 2022/2023 美赛 O 奖论文**（A–F 全覆盖）+ 检索索引
- ✍️ Summary 语料：新增 `references/摘要写作/Summary语料.md`（12 篇真实 O 奖 Summary 原文 + 结构观察）
- 🤖 AI 合规改为 COMAP 口径：正文行内引用 + References 列工具 + 25 页之后追加 `Report on Use of AI`（不计页数）
- 🛡️ 反 AI 味清单改为**英文写作**语境（AI 高频英文词、套路连接词、空洞重要性陈述）
- 🔍 门禁脚本 `check_review.py` 改为美赛口径：Summary 词数/一页、References ≥5 且含 AI 工具条目、图表全英文标签、页数预算
- 🗂️ 原国赛资料（CUMCM 论文与中文摘要语料）已备份到仓库外（开发者本机目录，不随库分发），未删除

### v2.0 (原国赛版)

- 引入论文 AI 味去除系统（基于 Wikipedia "Signs of AI writing"）
- 引入独立审查 agent 门禁机制（自动检查 + 证据化审查）

---

#### 🛠️ 专业子 Skill 概览

| 子Skill                  | 功能                      | 使用场景                       |
| ------------------------ | ------------------------- | ------------------------------ |
| 📑`tools/pdf`          | PDF文档读取、文本表格提取 | 读取比赛题目、学习优秀论文     |
| 📊`tools/xlsx`         | Excel表格处理、公式计算   | 处理题目数据、输出结果表格     |
| 🔎`tools/paper_search` | OpenAlex学术文献搜索      | 自动生成参考文献（需配置邮箱） |
| 📚`tools/data_sources` | 公开数据集目录 + 获取协议 + 来源台账 | 找数据、核验许可/访问日期、写 Data Sources；`lookup.py` + `check_ledger.py` |
| 📋`tools/review`       | 阶段门禁自动检查（可验证项） | 模型选型/数据有效性/结果可追溯/格式检查 |
| 📝`tools/docx`         | Word 文档**读取**（只读） | 读取用户提供的 .docx 输入；本 skill 不产出 docx |
| 🎨`tools/figure`       | 科研可视化子 skill（选图/契约/自检/导出/示意图/面板角色/语义色） | 画图前读 `tools/figure/SKILL.md`：面板与拆图原则、Mermaid/HTML Our Work、18 条避坑 |
| 📐`tools/latex`        | MD→LaTeX 转换 + 编译 + 官方硬约束校验（A 线） | 终审后转 LaTeX/出 PDF：`md_to_latex.py` + `latex_paper.py`（默认 MCM_Latex2026/mcmthesis 模板；页数/字体嵌入/DPI/子问题覆盖） |
| 📝`tools/docx`         | Word 读取 + 美赛论文 Word 构建与校验（B 线） | 终审后导出 Word：`md_to_docx.py` + `mcm_paper.py`（OMML 公式/控制号页眉/OOXML 校验），PDF 由用户自转 |

**⚠️ Paper Search 配置提醒**：使用 `paper_search skill` 前需配置邮箱，详见上方【⚙️ 配置说明】部分。

**🕵️ 独立审查机制**：阶段门禁不再由指导教师"自己写、自己审"——先运行 `tools/review` 自动检查脚本获得客观报告，再由独立审查 agent 基于证据做对抗性审查。详见 `references/roles/指导教师说明.md` 的【🔀 门禁执行方式】。

**各角色必须正确使用对应skill：**

- 🧠 **建模手**：使用 `pdf skill` 读题目、`xlsx skill` 分析数据、`data_sources skill` 找公开数据、`paper_search skill` 搜索文献
- 💻 **编程手**：使用 `xlsx skill` 处理Excel数据、使用公式而非硬编码、产出 Our Work 框架图与示意图、图内文字全英文
- ✍️ **论文手**：使用 Markdown 撰写英文论文、引用 Figure 1 与数据来源台账、使用 `paper_search skill` 交叉验证文献、Summary 最后写
