---
name: data_sources
description: 美赛（MCM/ICM）数据源目录与获取协议。按题型/领域检索公开数据集，记录来源、许可、访问日期与引用，生成本地数据来源台账；当需要找数据、下载数据集、判断数据源可用性或写 Data Sources 时使用。
---

# 数据源目录与获取协议

## 路径

- 当前目录为 `DATA_SOURCES_TOOL_ROOT`，只读。
- 本子 skill 通过主 `mcm-math-modeling` skill 的脚本路径调用；Claude Code **不会**把它
  单独注册成 `/data_sources` 斜杠命令（嵌套在 `tools/` 下）。
- 目录：`catalog.json`（唯一数据源清单）。
- 脚本：`scripts/lookup.py`（检索/导出引用）、`scripts/check_ledger.py`（检查台账）。
- 模板：`templates/数据来源台账.md`、`templates/data_readme.md`。
- 协议：`references/acquisition_protocol.md`。

## 先查目录（不要凭记忆找数据）

```bash
# 按题型 + 关键词
python "<SKILL_ROOT>/tools/data_sources/scripts/lookup.py" --type C --keyword energy

# 只要“直接可下载”（排除需账号/订阅/重格式）
python "<SKILL_ROOT>/tools/data_sources/scripts/lookup.py" --type C --keyword energy --fast

# 按领域
python "<SKILL_ROOT>/tools/data_sources/scripts/lookup.py" --domain health

# 看某条详情 / 直接拿引用
python "<SKILL_ROOT>/tools/data_sources/scripts/lookup.py" --id world_bank
python "<SKILL_ROOT>/tools/data_sources/scripts/lookup.py" --id world_bank --format citation

# 列类别 / 领域 / 全部 Markdown 表
python "<SKILL_ROOT>/tools/data_sources/scripts/lookup.py" --list-categories
python "<SKILL_ROOT>/tools/data_sources/scripts/lookup.py" --list-domains
python "<SKILL_ROOT>/tools/data_sources/scripts/lookup.py" --format markdown
```

## 目录覆盖

| 类别 | 代表源 |
|---|---|
| 题目附件 | COMAP problem package（永远第一） |
| 国际官方统计 | World Bank、OECD、UN Data、IMF、Eurostat、UN Comtrade、UNCTADstat、BIS |
| 美国政府 | Census、BLS、BEA、FRED、SEC EDGAR、Data.gov |
| 中国官方 | 国家统计局、data.gov.cn |
| 环境/气候 | NOAA NCEI、NASA Earthdata、Copernicus CDS、Sentinel Hub、USGS、EPA、Global Forest Watch |
| 能源/农业 | EIA、IEA、IRENA、FAOSTAT、AQUASTAT |
| 健康 | WHO GHO、CDC WONDER、IHME GHDx |
| 地理/交通/网络 | OSM、Natural Earth、GADM、Transitland/GTFS、BTS、NYC TLC、SNAP、Network Repository |
| 事件/冲突 | GDELT、ACLED |
| 社会调查 | WVS、ESS、GSS、PISA、IPUMS、ICPSR、V-Dem、WID |
| 学术仓库 | Zenodo、Figshare、Dryad、Harvard Dataverse |
| ML 基准 | UCI、OpenML、Hugging Face、Kaggle |
| 发现入口 | Google Dataset Search、Google Earth Engine |

目录是**起点不是白名单**：没有匹配项时按协议继续找，找到后把源卡补进 `catalog.json`
（`id` 唯一、`last_verified` 写当天）。每条源卡字段：
`id / name / category / domains / mcm_types / coverage / url / api / access / formats /
license / citation / update / best_for / notes / last_verified`，
以及访问摩擦字段 `access_notes / requires_account / subscription / format_complexity`。

**访问摩擦**：目录里标了 `requires_account`、`subscription`、`format_complexity`。
带 `account/subscription/heavy-format` 的源（如 IEA、ICPSR、IHME、IPUMS、ACLED、
NASA Earthdata、Copernicus CDS、Google Earth Engine）**不是不能用**，但在 96h 赛程里
可能把时间花在登录/申请/格式转换上。优先用 `--fast` 的直连源；确实需要时先确认能否在
30–60 分钟内拿到可用表，否则换代理变量 + 敏感性分析。

## 获取流程

1. **题目附件优先**：先看题面给的文件、字段、约束和特殊交付物。
2. **定义需求**：每个子问题需要什么变量、时间/空间粒度、单位、用途。
3. **检索**：先用本目录，再用 Google Dataset Search / 官方门户 / 论文补充材料。
4. **评估**：权威性、覆盖、口径、完整性、更新、许可、可复现（见协议第 3 节）。
5. **确认访问与许可**：优先 API/批量 CSV；不绕付费墙、不违反 ToS、不整站下载。
6. **下载与快照**：原始文件放 `data/raw/`（题目附件放 `data/`，只读）；记录日期、版本、
   URL、许可、SHA256。
7. **预处理**：缺失/异常规则、`n_before → n_after`、单位统一、时间/空间对齐、特征构造。
8. **登记**：复制 `templates/数据来源台账.md` 到 `PROJECT_ROOT/数据来源台账.md`；
   `data/` 另写 `README.md`（可用 `templates/data_readme.md`）。
9. **引用**：论文 Data Sources + References；数据集用 DataCite 风格（与论文的 IEEE/APA 引用格式一致）。

## 台账检查

```bash
python "<SKILL_ROOT>/tools/data_sources/scripts/check_ledger.py" "<PROJECT_ROOT>/数据来源台账.md"
python "<SKILL_ROOT>/tools/data_sources/scripts/check_ledger.py" "<PROJECT_ROOT>" --json
```

必需列：`Dataset / Source / URL / Access date / License / Citation`。
缺 URL、访问日期、许可或引用 → FAIL；缺建议列 → WARN。
稿件里每个外部数据源都必须在台账中有一行，并与 `paper.md` 的 Data Sources/References 对齐。

## 硬规则

- **禁止编造数据、伪造来源、伪造 DOI/许可**。
- 所有外部数据（含题目附件）都要引用；没有来源的数据不能进论文。
- 找得到就用可核验的公开数据；找不到就用代理变量 + 明确假设 + 敏感性分析，
  或明确写 limitation；**不要把模拟数据说成真实数据**。
- 数据源许可不确定时，写作 `check terms` 并**在提交前核验**；不能假设“应该可以”。
- 美赛不接收数据附件：最终只提交 PDF，原始数据/程序不要放进提交包。
- 数据文件只读；预处理输出写入新文件，不覆盖原始数据。

## 与其他阶段衔接

- **建模手**：在 `题目分析报告.md` 的 `4.3 Data Sources and Provenance` 写台账；
  数据需求写进 `4.1 Data Files` / `4.2 Data Preprocessing`。
- **编程手**：`data/README.md` 记录文件、字段、预处理；结果文件能回指数据与 run。
- **论文手**：Data Sources 段落 + References 引用台账；不要只写“data from the internet”。
- **指导教师**：建模门禁检查台账；论文终审检查 Data Sources/References 一致性。

## 相关文件

- `references/acquisition_protocol.md`：来源优先级、时间盒、七步流程、质量清单、按题型坑、引用示例。
- `references/data_source_catalog.md`：按类别浏览全部 63 个数据源（由 `catalog.json` 生成）。
- `templates/数据来源台账.md`：项目根目录台账模板（完整列）。
- `templates/data_readme.md`：`data/` 文件说明模板。
- `catalog.json`：数据源清单（源卡字段见文件内条目）。
