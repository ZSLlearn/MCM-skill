# 文献检索策略（MCM 版）

> 目标：**广泛**（跨学科来源）+ **新鲜**（近年新方法 / 新变体）+ **可核验**（DOI / arXiv ID）。
> 本文件是 `tools/paper_search/SKILL.md` 的配套；建模阶段与论文 References 阶段都用它。

## 1. 来源路由

| 需求 | 首选 | 补充 |
|---|---|---|
| 跨学科 / 常规方法（优化、评价、统计、网络、政策） | **OpenAlex**（`openalex_scholar.py`） | **CrossRef**（免费回退，`crossref_search.py`）；arXiv（最新预印本） |
| CS / 物理 / 数学 / 工程的最新预印本 | **arXiv**（`arxiv_search.py`，`--sort date`） | OpenAlex / CrossRef（找正式发表版） |
| 引用复核（已有一串 DOI） | OpenAlex `--doi <DOI>` | CrossRef `--doi <DOI>` |
| 中文文献 | 手工 CNKI / 万方（不自动抓取） | — |
| OpenAlex 限流 / 不可用（429） | **CrossRef**（免费、无 key） | arXiv；或设 `OPENALEX_API_KEY` 后重试 |

> **全部首选来源免费**：OpenAlex（免费 API key 可选，无 key 共享每日额度）、arXiv（无 key）、CrossRef（无 key）。
> 不使用需要付费订阅的 Scopus / ScienceDirect。
> OpenAlex 已收录 CrossRef / PubMed / arXiv 收录的作品，所以它作为"广泛"的默认入口；
> 但索引有延迟，**近 1–2 年的预印本用 arXiv 直接查**。

## 2. 查询构造（query）

1. 用**英文** 2–4 个核心概念，不要整句；如 `microgrid rolling horizon optimization`。
2. 每个概念想 1–2 个同义词/变体；做 2–3 条检索（宽 → 窄）：
   - 宽：`heat risk index`
   - 窄：`heat risk index canopy population density`
3. Boolean 用 `AND` 组合概念即可；OpenAlex 的 `--query` 是全文相关性检索。
4. arXiv 支持字段与分类：`all:"microgrid scheduling"`、`--cats eess.SY,math.OC,cs.LG`。
5. 结果太多（> 100）→ 加年份/更具体词；结果太少（< 5）→ 删词、换同义词、放宽年份。

## 3. 排序与"新鲜"

| 目的 | 命令要点 |
|---|---|
| 找**权威 / 奠基**文献 | `--sort cited_by_count`（脚本会在本地按相关性过滤后重排） |
| 找**最新**文献 | `--year-from <近 3–5 年> --sort publication_date` |
| arXiv 最新预印本 | `arxiv_search.py ... --sort date --year-from <年>` |
| 默认相关性 | 不传 `--sort` |

**MCM 建议**：
- 每个候选档（保守/中庸/创新）至少 1 条**近 5 年**文献；创新档优先近 3 年；
- 方法类文献要能追到**原始论文**（不只是综述）；综述可作为背景；
- 不要为了"新"硬引低质量/不相关预印本；每篇引用要能说清"支撑什么"。

## 4. 去重与核验

- 去重：优先按 DOI（小写、去掉 `https://doi.org/`）；无 DOI 用「规范化标题 + 年份」。
- 核验：每条拟引用文献用 `openalex_scholar.py --doi <DOI>` 精确查一次；查不到就换/删，**不得编造**。
- arXiv 预印本若后续正式发表，优先引正式版（DOI / journal_ref）。

## 5. 检索留痕 `文献检索记录.json`

建议在项目根维护一份（示例结构）：

```json
{
  "queries": [
    {"query": "microgrid rolling horizon optimization", "source": "openalex",
     "date": "2026-01-10", "filters": {"year_from": 2021, "sort": "cited_by_count"}, "returned": 10},
    {"query": "microgrid scheduling", "source": "arxiv",
     "date": "2026-01-10", "filters": {"year_from": 2024, "sort": "date", "cats": "eess.SY,math.OC"}, "returned": 8}
  ],
  "selected": [
    {"title": "...", "authors": ["..."], "year": 2023, "doi": "10.xxxx/xxxx",
     "venue": "...", "url": "...", "sources": ["openalex"], "used_for": "Q1 预测模型",
     "tier": "中庸", "verified": true}
  ]
}
```

## 6. 失败处理

- OpenAlex 返回 429：说明无 key 共享额度用尽 → 设 `OPENALEX_API_KEY`（免费）或稍后重试；仍失败改 `crossref_search.py` / `arxiv_search.py`。
- CrossRef 返回 429/5xx：重试（无 key；可加 `--mailto`）；仍失败用 OpenAlex / arXiv。
- arXiv 返回 503 / 超时：等待 ≥3 秒重试；仍失败换查询/先用 OpenAlex / CrossRef。
- 需要代理时：`export http_proxy=... https_proxy=...`（或 Windows 环境变量）。
- 任何来源失败都要**报告缺口**，不得编造文献。
