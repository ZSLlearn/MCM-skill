---
name: paper_search
description: "Search academic papers for MCM/ICM modeling and references via free sources: OpenAlex (cross-disciplinary, year filters, citation/date sort, DOI verification), arXiv (fresh CS/physics/math preprints), CrossRef (free fallback / DOI verification). Invoke when user needs literature search, paper references, or when writing papers requires citations."
---

# Paper Search Skill — 论文搜索（MCM 版）

**三个免费来源**，不需要付费订阅：

| 脚本 | 来源 | 适合 | 需要 API key？ |
|---|---|---|---|
| `scripts/openalex_scholar.py` | OpenAlex（跨学科；收录 CrossRef / PubMed / arXiv 收录的作品） | 默认、广泛 | 可选（免费 key，**强烈建议**） |
| `scripts/arxiv_search.py` | arXiv 官方 API | **最新预印本**（CS / 物理 / 数学 / 工程） | 否 |
| `scripts/crossref_search.py` | CrossRef REST | 正式发表元数据 + DOI 复核；OpenAlex 限流时回退 | 否（可选 mailto） |

> 检索策略/去重/留痕/失败回退见 **[references/search_strategy.md](references/search_strategy.md)**。

---

## 快速使用

### 1. OpenAlex（默认；广泛 + 可排序/按年份）

```bash
# 权威/奠基：按引用数（脚本会先在相关性候选池里过滤弱相关，再重排）
python <SKILL_ROOT>/tools/paper_search/scripts/openalex_scholar.py \
  --query "microgrid stochastic model predictive control" --year-from 2020 --sort cited_by_count --limit 10

# 最新：按发表时间
python <SKILL_ROOT>/tools/paper_search/scripts/openalex_scholar.py \
  --query "heat risk canopy interaction" --year-from 2022 --sort publication_date --limit 10

# 按 DOI 精确复核（引用前必做）
python <SKILL_ROOT>/tools/paper_search/scripts/openalex_scholar.py --doi 10.1109/tia.2019.2918051

# JSON 数组输出（接入 `文献检索记录.json`）
python <SKILL_ROOT>/tools/paper_search/scripts/openalex_scholar.py -q "..." --json
```

### 2. arXiv（近 1–2 年新预印本；无 key）

```bash
# 最新提交优先
python <SKILL_ROOT>/tools/paper_search/scripts/arxiv_search.py \
  --query "microgrid rolling horizon" --year-from 2024 --sort date --limit 10

# 限定分类（CS/数学/工程/物理：cs.LG, cs.AI, math.OC, eess.SY, stat.ML, physics.soc-ph）
python <SKILL_ROOT>/tools/paper_search/scripts/arxiv_search.py \
  --query "battery degradation" --cats eess.SY,math.OC --year-from 2023
```

可用 arXiv 语法：`all:"phrase"`、`cat:eess.SY`、`AND` / `OR`。

### 3. CrossRef（免费回退 + DOI 复核）

```bash
python <SKILL_ROOT>/tools/paper_search/scripts/crossref_search.py \
  --query "stochastic mpc microgrid" --year-from 2021 --sort citations --limit 10
python <SKILL_ROOT>/tools/paper_search/scripts/crossref_search.py --doi 10.1016/j.jprocont.2016.04.008
```

---

## 配置

### OpenAlex API key（推荐，免费）

- **无 key**：所有请求共享所在网络 IP 的免费日额度（约 $0.10/天），容易 `429`。
- **免费 key**：个人额度约 $1/天。获取方式：
  1. 浏览器登录 <https://openalex.org/settings/api-key>（或 <https://openalex.org/settings/api>）创建；
  2. 或由代理调用 `POST https://api.openalex.org/api-keys`，body `{"email": "<你的邮箱>"}`，打开邮件里的链接激活。
- **设置（三选一）**：

```bash
# Git Bash / macOS / Linux（当前会话）
export OPENALEX_API_KEY="你的key"
# Windows PowerShell（当前会话）
$env:OPENALEX_API_KEY = "你的key"
# Windows CMD（当前会话）
set OPENALEX_API_KEY=你的key
```

  持久化：Windows 用 `setx OPENALEX_API_KEY "你的key"`（新开终端生效）或 PowerShell `[Environment]::SetEnvironmentVariable("OPENALEX_API_KEY","你的key","User")`；Linux/macOS 写入 `~/.bashrc` / `~/.zshrc`。
- **命令行**：`python .../openalex_scholar.py --query "..." --api-key "你的key"`（优先于环境变量）。
- **代码**：`OpenAlexScholar(api_key="你的key")`；不传则读取 `OPENALEX_API_KEY`。
- 脚本用 `Authorization: Bearer` 请求头发送 key（OpenAlex 也接受 `?api_key=` 查询参数）；**不要把 key 写进仓库、论文或共享文件**。
- 验证：运行一次查询应不再 `429`，响应 `meta.notice` 不再出现 "No API key"。
- `--email` / `--mailto` 仍保留为向后兼容参数（可选）。

### 网络代理（如需）

```bash
export http_proxy=http://127.0.0.1:10090
export https_proxy=http://127.0.0.1:10090
```

---

## 查询策略（简版）

1. 用**英文** 2–4 个核心概念，不要整句；做 2–3 条变体（宽 → 窄）。
2. 想权威 → `--sort cited_by_count`；想新鲜 → `--year-from <近 3–5 年>` + `--sort publication_date`（arXiv 用 `--sort date`）。
3. 每个候选方案（保守 / 中庸 / 创新）至少 1 条**近 5 年**文献；创新档优先近 3 年；方法能追到原始论文。
4. 每条拟引用用 `--doi` 复核；查不到就换/删，**不得编造**。
5. 详细规则、去重、`文献检索记录.json` 结构见 [references/search_strategy.md](references/search_strategy.md)。

---

## 读文献（不只是搜）

搜索返回的是元数据 + 摘要；**不能只看摘要就决定采用方法**。按 [references/reading_and_analysis.md](references/reading_and_analysis.md) 做：

1. **三遍阅读**：Pass 1 筛选（2–3 分钟）→ Pass 2 方法理解（10–20 分钟，只对候选）→ Pass 3 精读（只对被选/创新档方法）。读到什么程度要标注：`abstract` / `method` / `full`。
2. **写阅读卡**：模板 `templates/文献阅读卡.md` → `PROJECT_ROOT/文献阅读卡.md`；字段：问题/数据、方法骨架、关键公式、假设与边界、报告指标与条件、局限/失败模式、对本题的迁移、风险与验证、决定（adopt/adapt/reject）、读到什么程度。
3. **方法对比矩阵**：放进 `文献阅读卡.md`，供三档方案与 `2.1 Justification` 使用；三档文献栏写**方法要点 + 适配点**，不只贴 DOI。
4. **写迁移差异（adaptation delta）**：采用什么 / 改什么（数据尺度、约束、目标、时间粒度）/ 为什么能迁移 / 怎么验证 → `题目分析报告.md §2.4`。
5. **引用诚实**：只引用读过的（至少 abstract + method）；abstract-only 标注；survey 用于背景并追原始方法论文；每篇引用对应 `Supports`。

> 找不到全文时用摘要 + 公开元数据并标 `abstract-only`；不要编造方法细节。PDF 用 `tools/pdf/SKILL.md` 读；下载的 PDF 只本地阅读，不入库、不随论文提交。

**可选并行（多 agent）**：待检索 query ≥ 3 / 来源 ≥ 2 / 候选 ≥ 6 篇时，可按 `references/多agent协作指南.md` 的 A 模式按来源或 query 扇出；子 agent 仍须 `--doi` 核验并输出结构化记录，主 agent 合并去重。无子代理工具时单 agent 串行执行。

---

## 返回字段

**OpenAlex / CrossRef / arXiv** 都尽量给出：`title`、`authors`、年份、引用数、DOI（arXiv 可能无 DOI）、venue/来源、abstract。
OpenAlex 额外：`publication_date`、`volume/issue/first_page/last_page`、`openalex_id`。
arXiv 额外：`arxiv_id`、`published`、`primary_category`。

`citation_format`（OpenAlex 的 `Paper`）是简化 APA 风格；提交前按 **APA 7**（或全文统一的 IEEE）补齐卷期页码与 `https://doi.org/` 链接。

---

## 引用与核验

- 正文/References 中每一篇文献都必须真实存在，且能用 `--doi`（或 arXiv ID）复核。
- 未使用 AI 工具时不要列出 AI 工具条目；使用 AI 时必须列出（见 AI 使用报告规范）。
- 不复制 O 奖论文的句子/数据；O 奖论文只作结构参考，不作为可引文献。

---

## 检索留痕

建议在 `PROJECT_ROOT/文献检索记录.json` 记录 `queries`（查询、来源、日期、过滤条件）与 `selected`（标题、作者、年份、DOI、来源、支撑什么、档位、是否核验）。结构见 `references/search_strategy.md` §5。

---

## 数学建模常用搜索关键词（英文）

- 优化：`linear programming optimization`、`mixed integer programming scheduling`、`genetic algorithm optimization`、`particle swarm optimization`、`multi-objective NSGA-II`
- 预测：`ARIMA time series forecasting`、`LSTM forecasting`、`gradient boosting regression`、`Bayesian structural time series`
- 评价：`analytic hierarchy process AHP`、`entropy weight TOPSIS`、`data envelopment analysis DEA`
- 图论/网络：`network centrality`、`shortest path algorithm`、`vehicle routing problem`
- 微分方程/机理：`Lotka-Volterra`、`logistic growth`、`SIR epidemic model`、`optimal control`
- 数据/不确定：`scenario generation`、`robust optimization uncertainty`、`sensitivity analysis simulation`

---

## 局限与失败处理

| 情况 | 处理 |
|---|---|
| OpenAlex 429（无 key 共享额度） | 设 `OPENALEX_API_KEY`，或改用 `crossref_search.py` / `arxiv_search.py` |
| CrossRef 5xx / 超时 | 重试；仍失败用 OpenAlex / arXiv |
| arXiv 503 / 超时 | 等 ≥3 秒重试；换查询；先用 OpenAlex / CrossRef |
| 全部失败 | 报告缺口；不得编造文献；可换同义词/放宽年份 |

> 未接入：Scopus / ScienceDirect（可能需要付费订阅）、Google Scholar（易被拦）、Web of Science（需机构权限）、中文 CNKI/万方（需手工）。如确需，请手工检索并记录来源。
