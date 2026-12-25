#!/usr/bin/env python3
"""
CrossRef Search - 跨学科元数据搜索（MCM 免费补充/回退来源）

CrossRef REST API：免费、无需 API key（mailto 走礼貌池）。
适合：OpenAlex 限流/不可用时作跨学科回退；按 DOI 精确复核引用。

用法：
  python crossref_search.py --query "microgrid stochastic mpc" --year-from 2021 --limit 10
  python crossref_search.py --query "heat risk index" --sort citations --limit 10
  python crossref_search.py --doi 10.1109/tia.2019.2918051
  python crossref_search.py --query "rolling horizon optimization" --json
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional

__all__ = ["CrossrefPaper", "CrossrefScholar"]

CROSSREF_API = "https://api.crossref.org/works"
RELEVANCE_FLOOR = 0.3


@dataclass
class CrossrefPaper:
    title: str
    authors: List[str]
    publication_year: Optional[int]
    cited_by_count: int
    doi: str
    venue: str = ""
    publication_date: str = ""
    volume: str = ""
    issue: str = ""
    page: str = ""
    abstract: str = ""
    type: str = ""
    url: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


def _clean(text) -> str:
    if isinstance(text, list):
        text = " ".join(str(x) for x in text if x)
    return " ".join(str(text or "").split())


class CrossrefScholar:
    def __init__(self, mailto: Optional[str] = None):
        self.mailto = mailto
        self.last_error: Optional[str] = None

    def _headers(self) -> Dict[str, str]:
        ua = "MCM-CrossrefSearch/1.0"
        if self.mailto:
            ua += f" (mailto:{self.mailto})"
        return {"User-Agent": ua}

    def _get(self, url: str, retries: int = 2) -> Optional[Dict]:
        last = None
        for attempt in range(retries + 1):
            try:
                req = urllib.request.Request(url, headers=self._headers())
                with urllib.request.urlopen(req, timeout=30) as response:
                    return json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                break
            except Exception as e:
                last = f"{type(e).__name__}: {e}"
                if attempt < retries:
                    time.sleep(1.0)
                    continue
                break
        self.last_error = last
        return None

    def _parse_item(self, item: Dict) -> Optional[CrossrefPaper]:
        doi = item.get("DOI") or ""
        if not doi:
            return None
        authors = []
        for a in item.get("author", []) or []:
            name = " ".join(x for x in (a.get("given"), a.get("family")) if x).strip()
            if not name:
                name = a.get("name", "")
            if name:
                authors.append(name)
        issued = (item.get("issued") or {}).get("date-parts") or [[None]]
        parts = (issued[0] if issued else [None]) or [None]
        year = parts[0] if parts and isinstance(parts[0], int) else None
        pub_date = "-".join(str(x) for x in parts if x is not None) if parts else ""
        title = _clean(item.get("title")) or "Unknown Title"
        venue = _clean(item.get("container-title"))
        page = _clean(item.get("page"))
        return CrossrefPaper(
            title=title,
            authors=authors,
            publication_year=year,
            cited_by_count=int(item.get("is-referenced-by-count") or 0),
            doi=doi,
            venue=venue,
            publication_date=pub_date,
            volume=_clean(item.get("volume")),
            issue=_clean(item.get("issue")),
            page=page,
            abstract=_clean(item.get("abstract")),
            type=_clean(item.get("type")),
            url=f"https://doi.org/{doi}",
        )

    def search_papers(self, query: str, limit: int = 8, year_from: Optional[int] = None,
                      year_to: Optional[int] = None, sort: str = "relevance") -> List[CrossrefPaper]:
        """
        sort: relevance（默认）| citations | published
        query + 非 relevance 时：取较大的 score 候选池，本地按引用/日期重排并保留相关性。
        """
        if sort not in ("relevance", "citations", "published"):
            sort = "relevance"
        rerank = bool(query) and sort != "relevance"
        rows = min(max(limit * 5, limit), 200) if rerank else min(limit, 50)
        params = {"query": query, "rows": rows}
        filters = []
        if year_from:
            filters.append(f"from-pub-date:{year_from}-01-01")
        if year_to:
            filters.append(f"until-pub-date:{year_to}-12-31")
        if filters:
            params["filter"] = ",".join(filters)
        if self.mailto:
            params["mailto"] = self.mailto
        url = f"{CROSSREF_API}?{urllib.parse.urlencode(params)}"
        data = self._get(url)
        if data is None:
            return []
        items = (data.get("message") or {}).get("items") or []
        papers = []
        scores = []
        for item in items:
            p = self._parse_item(item)
            papers.append(p)
            scores.append(item.get("score") or 0)
        valid = [(p, s) for p, s in zip(papers, scores) if p is not None]
        if rerank:
            if valid:
                max_score = max(s for _, s in valid)
                if max_score > 0:
                    valid = [(p, s) for p, s in valid if s >= RELEVANCE_FLOOR * max_score]
            if sort == "citations":
                valid.sort(key=lambda t: t[0].cited_by_count or 0, reverse=True)
            else:
                valid.sort(key=lambda t: t[0].publication_date or "", reverse=True)
        return [p for p, _ in valid][:limit]

    def get_paper_by_doi(self, doi: str) -> Optional[CrossrefPaper]:
        doi = (doi or "").strip()
        for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
            if doi.lower().startswith(prefix):
                doi = doi[len(prefix):]
        if not doi:
            return None
        url = f"{CROSSREF_API}/{urllib.parse.quote(doi, safe='')}"
        if self.mailto:
            url += "?" + urllib.parse.urlencode({"mailto": self.mailto})
        data = self._get(url)
        if data is None:
            return None
        item = (data.get("message") or {})
        return self._parse_item(item) if item else None


def _print_papers(papers: List[CrossrefPaper], as_json: bool):
    if as_json:
        print(json.dumps([p.to_dict() for p in papers], ensure_ascii=False, indent=2))
        return
    for i, p in enumerate(papers, 1):
        print(f"[{i}] {p.title}")
        print(f"    作者: {', '.join(p.authors[:5])}{' et al.' if len(p.authors) > 5 else ''}")
        print(f"    年份: {p.publication_year or 'Unknown'}    引用: {p.cited_by_count}")
        if p.venue:
            print(f"    来源: {p.venue}")
        print(f"    DOI: {p.doi}")
        if p.abstract:
            print(f"    摘要: {p.abstract[:200]}{'...' if len(p.abstract) > 200 else ''}")
        print()


def main():
    parser = argparse.ArgumentParser(description="CrossRef 跨学科元数据搜索（免费，无需 API key）")
    parser.add_argument("--query", "-q", default=None, help="搜索关键词（与 --doi 二选一）")
    parser.add_argument("--doi", default=None, help="按 DOI 精确复核")
    parser.add_argument("--limit", "-n", type=int, default=8, help="返回数量（默认 8）")
    parser.add_argument("--year-from", type=int, default=None)
    parser.add_argument("--year-to", type=int, default=None)
    parser.add_argument("--sort", choices=["relevance", "citations", "published"],
                        default="relevance", help="relevance（默认）/ citations / published")
    parser.add_argument("--mailto", "-e", default=None, help="可选邮箱（礼貌池）")
    parser.add_argument("--json", "-j", action="store_true", help="以 JSON 数组输出")
    args = parser.parse_args()

    if not args.query and not args.doi:
        parser.error("请给出 --query 或 --doi")

    scholar = CrossrefScholar(mailto=args.mailto)

    if args.doi:
        paper = scholar.get_paper_by_doi(args.doi)
        if paper is None:
            msg = scholar.last_error or "未找到该 DOI"
            if args.json:
                print(json.dumps({"found": False, "doi": args.doi, "error": msg}, ensure_ascii=False))
            else:
                print(f"未找到/查询失败：{args.doi}（{msg}）")
            sys.exit(1)
        _print_papers([paper], args.json)
        return

    papers = scholar.search_papers(args.query, limit=args.limit, year_from=args.year_from,
                                   year_to=args.year_to, sort=args.sort)
    if not papers:
        msg = scholar.last_error or "未找到相关文献"
        print(f"未找到相关文献（{msg}）")
        print("提示：换同义词/更短查询，放宽年份，或改用 openalex_scholar.py / arxiv_search.py")
        sys.exit(1)
    if not args.json:
        print(f"正在搜索: {args.query}")
        print(f"来源: CrossRef | 排序: {args.sort} | 年份: {args.year_from or '不限'}–{args.year_to or '不限'}")
        print("-" * 80)
        print(f"找到 {len(papers)} 篇相关文献:\n")
    _print_papers(papers, args.json)


if __name__ == "__main__":
    main()
