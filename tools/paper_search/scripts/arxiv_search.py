#!/usr/bin/env python3
"""
arXiv Search - 预印本搜索（MCM 新鲜文献补充）

用途：OpenAlex 索引有延迟；需要近 1–2 年的 CS / 物理 / 数学 / 工程新方法时，
用 arXiv 官方 API 直接查最新预印本（无需 API key）。

用法：
  python arxiv_search.py --query "battery degradation" --year-from 2024 --limit 10
  python arxiv_search.py --query "rolling horizon optimization" --sort date --limit 10
  python arxiv_search.py --query "microgrid" --cats eess.SY,math.OC --year-from 2023
  python arxiv_search.py --query "heat risk" --json

注意：arXiv 请求频率限制约 1 次 / 3 秒；本脚本单次运行只发 1–2 次请求。
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional

__all__ = ["ArxivPaper", "ArxivScholar"]

ARXIV_API = "https://export.arxiv.org/api/query"
NS = {
    "a": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}


@dataclass
class ArxivPaper:
    title: str
    authors: List[str]
    publication_year: Optional[int]
    published: str
    arxiv_id: str
    url: str
    abstract: str
    doi: Optional[str] = None
    journal_ref: Optional[str] = None
    primary_category: Optional[str] = None

    def to_dict(self) -> Dict:
        return asdict(self)


def _clean(text: Optional[str]) -> str:
    return " ".join((text or "").split())


def _build_query(query: str, cats: Optional[str]) -> str:
    q = (query or "").strip()
    # 允许直接传 arXiv 查询语法（含字段前缀 / AND / OR）
    if any(tok in q for tok in (":", " AND ", " OR ")):
        base = q
    elif " " in q and '"' not in q:
        base = f'all:"{q}"'
    else:
        base = f"all:{q}"
    if cats:
        cat_terms = [c.strip() for c in cats.split(",") if c.strip()]
        if cat_terms:
            cat_query = " OR ".join(f"cat:{c}" for c in cat_terms)
            base = f"({base}) AND ({cat_query})"
    return base


class ArxivScholar:
    def __init__(self):
        self.last_error: Optional[str] = None

    def _request(self, url: str, retries: int = 1) -> Optional[bytes]:
        last = None
        for attempt in range(retries + 1):
            try:
                req = urllib.request.Request(
                    url, headers={"User-Agent": "MCM-ArxivSearch/1.0 (mailto:example@example.com)"}
                )
                with urllib.request.urlopen(req, timeout=30) as response:
                    return response.read()
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code in (429, 503) and attempt < retries:
                    time.sleep(3)
                    continue
                break
            except Exception as e:
                last = f"{type(e).__name__}: {e}"
                if attempt < retries:
                    time.sleep(2)
                    continue
                break
        self.last_error = last
        return None

    def _parse(self, raw: bytes) -> List[ArxivPaper]:
        try:
            root = ET.fromstring(raw)
        except Exception as e:
            self.last_error = f"XML 解析失败: {e}"
            return []
        papers: List[ArxivPaper] = []
        for entry in root.findall("a:entry", NS):
            id_url = _clean(entry.findtext("a:id", default="", namespaces=NS))
            arxiv_id = id_url.rstrip("/").rsplit("/", 1)[-1] if id_url else ""
            published = _clean(entry.findtext("a:published", default="", namespaces=NS))
            year = None
            if published[:4].isdigit():
                year = int(published[:4])
            authors = [
                _clean(a.findtext("a:name", default="", namespaces=NS))
                for a in entry.findall("a:author", NS)
            ]
            authors = [a for a in authors if a]
            cat_el = entry.find("arxiv:primary_category", NS)
            papers.append(ArxivPaper(
                title=_clean(entry.findtext("a:title", default="Unknown Title", namespaces=NS)),
                authors=authors,
                publication_year=year,
                published=published,
                arxiv_id=arxiv_id,
                url=id_url,
                abstract=_clean(entry.findtext("a:summary", default="", namespaces=NS)),
                doi=_clean(entry.findtext("arxiv:doi", default="", namespaces=NS)) or None,
                journal_ref=_clean(entry.findtext("arxiv:journal_ref", default="", namespaces=NS)) or None,
                primary_category=(cat_el.get("term") if cat_el is not None else None),
            ))
        return papers

    def search_papers(self, query: str, limit: int = 8, year_from: Optional[int] = None,
                      sort: str = "relevance", cats: Optional[str] = None) -> List[ArxivPaper]:
        """
        sort: relevance（默认）| date（最新提交优先）
        year_from: 只保留 published 年份 >= year_from
        cats: 逗号分隔 arXiv 分类，如 eess.SY,math.OC,cs.LG
        """
        sort_by = "submittedDate" if sort == "date" else "relevance"
        # 有年份过滤时多取一些候选，过滤后再截断
        max_results = min(max(limit * 3, limit), 100) if year_from else min(limit, 50)
        search_query = _build_query(query, cats)
        params = {
            "search_query": search_query,
            "start": 0,
            "max_results": max_results,
            "sortBy": sort_by,
            "sortOrder": "descending",
        }
        url = f"{ARXIV_API}?{urllib.parse.urlencode(params)}"
        raw = self._request(url)
        if raw is None:
            return []
        papers = self._parse(raw)
        # 短语无结果时，退回 AND 分词重试一次
        if not papers and " AND " not in search_query and '"' in search_query:
            words = [w for w in query.split() if w]
            if len(words) > 1:
                alt = " AND ".join(f"all:{w}" for w in words)
                if cats:
                    alt = f"({alt}) AND (" + " OR ".join(f"cat:{c.strip()}" for c in cats.split(",") if c.strip()) + ")"
                params["search_query"] = alt
                raw = self._request(f"{ARXIV_API}?{urllib.parse.urlencode(params)}")
                papers = self._parse(raw) if raw else []
        if year_from:
            papers = [p for p in papers if (p.publication_year or 0) >= year_from]
        return papers[:limit]


def _print_papers(papers: List[ArxivPaper], as_json: bool):
    if as_json:
        print(json.dumps([p.to_dict() for p in papers], ensure_ascii=False, indent=2))
        return
    for i, p in enumerate(papers, 1):
        print(f"[{i}] {p.title}")
        print(f"    作者: {', '.join(p.authors[:5])}{' et al.' if len(p.authors) > 5 else ''}")
        print(f"    年份: {p.publication_year or 'Unknown'}    提交: {p.published[:10]}")
        print(f"    arXiv: {p.arxiv_id}    {p.url}")
        if p.primary_category:
            print(f"    分类: {p.primary_category}")
        if p.doi:
            print(f"    DOI: {p.doi}")
        if p.abstract:
            print(f"    摘要: {p.abstract[:200]}{'...' if len(p.abstract) > 200 else ''}")
        print()


def main():
    parser = argparse.ArgumentParser(description="arXiv 预印本搜索（MCM 补充来源）")
    parser.add_argument("--query", "-q", required=True,
                        help='查询；可用 arXiv 语法（如 all:"microgrid" AND cat:eess.SY）')
    parser.add_argument("--limit", "-n", type=int, default=8, help="返回数量（默认 8）")
    parser.add_argument("--year-from", type=int, default=None, help="只保留该年份及之后的预印本")
    parser.add_argument("--sort", choices=["relevance", "date"], default="relevance",
                        help="relevance（默认）或 date（最新提交优先）")
    parser.add_argument("--cats", default=None,
                        help="arXiv 分类过滤，逗号分隔，如 eess.SY,math.OC,cs.LG")
    parser.add_argument("--json", "-j", action="store_true", help="以 JSON 数组输出")
    args = parser.parse_args()

    scholar = ArxivScholar()
    papers = scholar.search_papers(args.query, limit=args.limit, year_from=args.year_from,
                                   sort=args.sort, cats=args.cats)
    if not papers:
        msg = scholar.last_error or "未找到相关预印本"
        print(f"未找到相关预印本（{msg}）")
        print("提示：换同义词/更短查询，去掉年份限制，或检查 arXiv 网络可达性。")
        sys.exit(1)
    if not args.json:
        print(f"正在搜索: {args.query}")
        print(f"来源: arXiv | 排序: {args.sort} | 年份: {args.year_from or '不限'} | 分类: {args.cats or '不限'}")
        print("-" * 80)
        print(f"找到 {len(papers)} 篇预印本:\n")
    _print_papers(papers, args.json)


if __name__ == "__main__":
    main()
