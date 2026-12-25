#!/usr/bin/env python3
"""
OpenAlex Scholar - 学术论文搜索工具（MCM）

来源：OpenAlex（跨学科；覆盖 CrossRef / PubMed / arXiv 收录的作品）。
能力：
  - 关键词搜索 + 年份过滤 + 排序（relevance / cited_by_count / publication_date）
  - DOI 精确复核（--doi）
  - API key（推荐，免费）：--api-key 或环境变量 OPENALEX_API_KEY
  - 无 key 时仍可请求，但共享每日免费额度，容易 429（脚本给出提示）

用法：
  python openalex_scholar.py --query "microgrid rolling horizon optimization" \
      --year-from 2021 --sort cited_by_count --limit 10
  python openalex_scholar.py --query "heat risk canopy interaction" \
      --year-from 2022 --sort publication_date --limit 10
  python openalex_scholar.py --doi 10.1109/tia.2019.2918051
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Dict, List, Optional

__all__ = ["Paper", "OpenAlexScholar"]

OPENALEX_API = "https://api.openalex.org/works"
RELEVANCE_FLOOR = 0.3  # 非 relevance 排序时：只保留相关性 >= 0.3 * 最高分的候选


@dataclass
class Paper:
    """论文数据类（字段向后兼容；新增 venue / 日期 / biblio）"""
    title: str
    authors: List[str]
    publication_year: Optional[int]
    cited_by_count: int
    doi: Optional[str]
    abstract: Optional[str]
    venue: str = ""
    publication_date: str = ""
    openalex_id: str = ""
    volume: str = ""
    issue: str = ""
    first_page: str = ""
    last_page: str = ""

    @property
    def citation_format(self) -> str:
        """简化 APA 风格引用串（提交前按 APA 7 补齐卷期页码）"""
        author_str = ", ".join(self.authors[:3]) if self.authors else "Unknown"
        if len(self.authors) > 3:
            author_str += " et al."
        year_str = f" ({self.publication_year})" if self.publication_year else ""
        doi_str = f" DOI: {self.doi}" if self.doi else ""
        return f"{author_str}{year_str}. {self.title}.{doi_str}"

    def to_dict(self) -> Dict:
        return {
            "title": self.title,
            "authors": self.authors,
            "publication_year": self.publication_year,
            "publication_date": self.publication_date,
            "cited_by_count": self.cited_by_count,
            "doi": self.doi,
            "venue": self.venue,
            "volume": self.volume,
            "issue": self.issue,
            "first_page": self.first_page,
            "last_page": self.last_page,
            "openalex_id": self.openalex_id,
            "abstract": self.abstract,
            "citation_format": self.citation_format,
        }


class OpenAlexScholar:
    """OpenAlex 学术搜索类"""

    def __init__(self, email: str = None, api_key: str = None):
        """
        Args:
            email: 可选，向后兼容的 mailto 参数
            api_key: 推荐；也可用环境变量 OPENALEX_API_KEY
        """
        self.base_url = OPENALEX_API
        self.email = email or os.environ.get("OPENALEX_MAILTO")
        self.api_key = api_key or os.environ.get("OPENALEX_API_KEY")
        self.last_error: Optional[str] = None

    # ------------------------------------------------------------------ HTTP
    def _headers(self) -> Dict[str, str]:
        headers = {"User-Agent": "MCM-OpenAlexScholar/2.0"}
        if self.email:
            headers["User-Agent"] += f" (mailto:{self.email})"
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _request_json(self, url: str, retries: int = 2):
        """GET JSON；失败返回 None 并把原因写入 self.last_error。"""
        last = None
        for attempt in range(retries + 1):
            try:
                req = urllib.request.Request(url, headers=self._headers())
                with urllib.request.urlopen(req, timeout=30) as response:
                    return json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code == 429:
                    last = ("HTTP 429：无 API key 时共享每日免费额度，易限流；"
                            "请设置 OPENALEX_API_KEY（免费）或稍后重试")
                if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                break
            except Exception as e:  # URLError / timeout / JSON 解析
                last = f"{type(e).__name__}: {e}"
                if attempt < retries:
                    time.sleep(1.0)
                    continue
                break
        self.last_error = last
        return None

    # -------------------------------------------------------------- parsing
    def _parse_results(self, data: Dict) -> List[Paper]:
        papers = []
        for work in data.get("results", []):
            authors = [
                a.get("author", {}).get("display_name", "")
                for a in work.get("authorships", [])
                if a.get("author", {}).get("display_name")
            ]
            abstract = None
            abstract_index = work.get("abstract_inverted_index")
            if abstract_index:
                abstract = self._get_abstract_from_index(abstract_index)
            loc = work.get("primary_location") or {}
            source = loc.get("source") or {}
            biblio = work.get("biblio") or {}
            doi = work.get("doi")
            if doi and doi.startswith("https://doi.org/"):
                doi = doi[len("https://doi.org/"):]
            oa_id = work.get("id") or ""
            if oa_id.startswith("https://openalex.org/"):
                oa_id = oa_id.rsplit("/", 1)[-1]
            papers.append(Paper(
                title=work.get("display_name") or work.get("title") or "Unknown Title",
                authors=authors,
                publication_year=work.get("publication_year"),
                cited_by_count=work.get("cited_by_count", 0) or 0,
                doi=doi,
                abstract=abstract,
                venue=source.get("display_name", "") or "",
                publication_date=work.get("publication_date", "") or "",
                openalex_id=oa_id,
                volume=str(biblio.get("volume") or ""),
                issue=str(biblio.get("issue") or ""),
                first_page=str(biblio.get("first_page") or ""),
                last_page=str(biblio.get("last_page") or ""),
            ))
        return papers

    def _get_abstract_from_index(self, abstract_inverted_index: Dict) -> str:
        try:
            max_position = max(max(positions) for positions in abstract_inverted_index.values())
            words = [""] * (max_position + 1)
            for word, positions in abstract_inverted_index.items():
                for position in positions:
                    words[position] = word
            return " ".join(words).strip()
        except Exception:
            return ""

    # --------------------------------------------------------------- search
    def search_papers(self, query: str, limit: int = 8, year_from: Optional[int] = None,
                      year_to: Optional[int] = None, sort: str = "relevance") -> List[Paper]:
        """
        搜索论文。
        sort: relevance（默认）| cited_by_count | publication_date
        - 用 query + 非 relevance 排序时：拉取更大的相关性候选池，再在本地重排，
          并用 RELEVANCE_FLOOR 过滤弱相关，避免"高引用/最新但不相关"的论文浮上来。
        """
        if sort not in ("relevance", "cited_by_count", "publication_date"):
            sort = "relevance"
        rerank = bool(query) and sort != "relevance"
        per_page = min(max(limit * 5, limit), 200) if rerank else min(limit, 50)

        params = {"per_page": per_page}
        if query:
            params["search"] = query
        if not rerank and sort != "relevance":
            params["sort"] = sort + ":desc"
        if self.email:
            params["mailto"] = self.email

        filters = []
        if year_from:
            filters.append(f"from_publication_date:{year_from}-01-01")
        if year_to:
            filters.append(f"to_publication_date:{year_to}-12-31")
        if filters:
            params["filter"] = ",".join(filters)

        url = f"{self.base_url}?{urllib.parse.urlencode(params)}"
        data = self._request_json(url)
        if data is None:
            return []
        papers = self._parse_results(data)
        raw = data.get("results", [])

        if rerank:
            scores = [w.get("relevance_score") or 0 for w in raw]
            if scores and max(scores) > 0:
                cutoff = RELEVANCE_FLOOR * max(scores)
                keep = [i for i, s in enumerate(scores) if s >= cutoff]
                papers = [papers[i] for i in keep if i < len(papers)]
            if sort == "cited_by_count":
                papers.sort(key=lambda p: p.cited_by_count or 0, reverse=True)
            else:
                papers.sort(key=lambda p: p.publication_date or "", reverse=True)
        return papers[:limit]

    def get_paper_by_doi(self, doi: str) -> Optional[Paper]:
        """按 DOI 精确取一条记录（用于引用复核）。"""
        doi = (doi or "").strip()
        for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
            if doi.lower().startswith(prefix):
                doi = doi[len(prefix):]
        if not doi:
            return None
        params = {"filter": f"doi:{doi}", "per_page": 1}
        if self.email:
            params["mailto"] = self.email
        data = self._request_json(f"{self.base_url}?{urllib.parse.urlencode(params)}")
        if data is None:
            return None
        papers = self._parse_results(data)
        return papers[0] if papers else None


def _print_papers(papers: List[Paper], as_json: bool, limit: int):
    if as_json:
        print(json.dumps([p.to_dict() for p in papers], ensure_ascii=False, indent=2))
        return
    for i, p in enumerate(papers, 1):
        print(f"[{i}] {p.title}")
        print(f"    作者: {', '.join(p.authors[:5])}{' et al.' if len(p.authors) > 5 else ''}")
        print(f"    年份: {p.publication_year or 'Unknown'}    引用: {p.cited_by_count}")
        if p.venue:
            print(f"    来源: {p.venue}")
        if p.doi:
            print(f"    DOI: {p.doi}")
        if p.abstract:
            print(f"    摘要: {p.abstract[:200]}{'...' if len(p.abstract) > 200 else ''}")
        print()


def main():
    parser = argparse.ArgumentParser(description="OpenAlex 学术论文搜索（MCM 版）")
    parser.add_argument("--query", "-q", default=None, help="搜索关键词（与 --doi 二选一）")
    parser.add_argument("--doi", default=None, help="按 DOI 精确复核一条文献")
    parser.add_argument("--email", "-e", default=None, help="可选 mailto（向后兼容）")
    parser.add_argument("--api-key", default=None, help="OpenAlex API key（或环境变量 OPENALEX_API_KEY）")
    parser.add_argument("--limit", "-n", type=int, default=8, help="返回数量（默认 8，max 50/200）")
    parser.add_argument("--year-from", type=int, default=None, help="起始年份，如 2021")
    parser.add_argument("--year-to", type=int, default=None, help="结束年份")
    parser.add_argument("--sort", choices=["relevance", "cited_by_count", "publication_date"],
                        default="relevance", help="排序：relevance（默认）/ cited_by_count / publication_date")
    parser.add_argument("--json", "-j", action="store_true", help="以 JSON 数组输出")
    args = parser.parse_args()

    if not args.query and not args.doi:
        parser.error("请给出 --query 或 --doi")

    scholar = OpenAlexScholar(email=args.email, api_key=args.api_key)

    if args.doi:
        paper = scholar.get_paper_by_doi(args.doi)
        if paper is None:
            msg = scholar.last_error or "未找到该 DOI"
            print(json.dumps({"found": False, "doi": args.doi, "error": msg}, ensure_ascii=False)
                  if args.json else f"未找到/查询失败：{args.doi}（{msg}）")
            sys.exit(1)
        _print_papers([paper], args.json, 1)
        return

    papers = scholar.search_papers(args.query, limit=args.limit,
                                   year_from=args.year_from, year_to=args.year_to,
                                   sort=args.sort)
    if not papers:
        msg = scholar.last_error or "未找到相关论文"
        print(f"未找到相关论文（{msg}）")
        print("提示：设置 OPENALEX_API_KEY（免费）可提高配额；换近义词/更短查询；或改用 crossref_search.py / arxiv_search.py")
        sys.exit(1)
    if not args.json:
        print(f"正在搜索: {args.query}")
        print(f"来源: OpenAlex | 排序: {args.sort} | 年份: {args.year_from or '不限'}–{args.year_to or '不限'}")
        print("-" * 80)
        print(f"找到 {len(papers)} 篇相关论文:\n")
    _print_papers(papers, args.json, args.limit)


if __name__ == "__main__":
    main()
