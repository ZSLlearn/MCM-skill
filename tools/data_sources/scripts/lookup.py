#!/usr/bin/env python3
"""MCM/ICM 数据源目录检索。

用法：
    python lookup.py --type C --keyword energy
    python lookup.py --domain health --format json
    python lookup.py --id world_bank --format citation
    python lookup.py --list-categories
    python lookup.py --format markdown > sources.md
    python lookup.py --check

目录文件：tools/data_sources/catalog.json
所有条目的 license/access 都应以源站当前说明为准；last_verified 只是最后核验日期。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CATALOG_PATH = Path(__file__).resolve().parents[1] / "catalog.json"

VALID_TYPES = {"A", "B", "C", "D", "E", "F"}

REQUIRED_FIELDS = [
    "id", "name", "category", "domains", "mcm_types", "coverage",
    "url", "access", "formats", "license", "citation", "update",
    "best_for", "notes", "last_verified",
]


def load_catalog(path: Path = CATALOG_PATH) -> dict:
    if not path.is_file():
        raise SystemExit(f"catalog not found: {path}")
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def normalize_type(value: str) -> str:
    text = (value or "").upper().strip()
    for prefix in ("MCM", "ICM", "PROBLEM"):
        text = text.replace(prefix, "")
    text = text.strip(" -_")
    if text in VALID_TYPES:
        return text
    raise ValueError(f"unknown MCM type: {value!r}; expected A-F")


def _tokens(value: str) -> list[str]:
    return [part for part in value.lower().replace(",", " ").split() if part]


def friction(source: dict) -> list[str]:
    """返回访问摩擦标签；用于 --fast 过滤和输出提示。"""
    flags: list[str] = []
    if source.get("subscription"):
        flags.append("subscription")
    if source.get("requires_account"):
        flags.append("account")
    if source.get("format_complexity") == "high":
        flags.append("heavy-format")
    return flags


def matches(source: dict, *, types: list[str], domains: list[str],
            keywords: list[str], fast: bool = False) -> bool:
    if fast and friction(source):
        return False
    if types and not (set(source.get("mcm_types", [])) & set(types)):
        return False
    if domains:
        source_domains = {d.lower() for d in source.get("domains", [])}
        if not any(domain.lower() in source_domains for domain in domains):
            return False
    if keywords:
        haystack = " ".join([
            source.get("id", ""),
            source.get("name", ""),
            source.get("category", ""),
            " ".join(source.get("domains", [])),
            " ".join(source.get("best_for", [])),
            source.get("coverage", ""),
            source.get("notes", ""),
        ]).lower()
        if not all(token in haystack for token in keywords):
            return False
    return True


def print_card(source: dict) -> None:
    print(f"[{source['id']}] {source['name']}")
    print(f"  类别 / 题型: {source.get('category', '-')} / "
          f"{', '.join(source.get('mcm_types', []))}")
    print(f"  领域: {', '.join(source.get('domains', []))}")
    print(f"  覆盖: {source.get('coverage', '-')}")
    print(f"  访问: {', '.join(source.get('access', []))}")
    print(f"  URL: {source.get('url', '-')}")
    if source.get("api"):
        print(f"  API: {source['api']}")
    print(f"  格式: {', '.join(source.get('formats', []))}")
    print(f"  许可: {source.get('license', '-')}")
    print(f"  适合: {', '.join(source.get('best_for', []))}")
    print(f"  更新: {source.get('update', '-')}")
    print(f"  访问摩擦: {', '.join(friction(source)) or 'direct'}")
    if source.get("access_notes"):
        print(f"  访问提示: {source['access_notes']}")
    print(f"  引用: {source.get('citation', '-')}")
    print(f"  备注: {source.get('notes', '-')}")
    print(f"  最后核验: {source.get('last_verified', '-')}")
    print()


def print_markdown(sources: list[dict]) -> None:
    print("| ID | 数据源 | 类别 | 题型 | 领域 | 访问 | 访问摩擦 | 许可 | 最后核验 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for source in sources:
        print(
            "| {id} | [{name}]({url}) | {category} | {types} | {domains} | "
            "{access} | {friction} | {license} | {verified} |".format(
                id=source.get("id", ""),
                name=source.get("name", ""),
                url=source.get("url", ""),
                category=source.get("category", ""),
                types=", ".join(source.get("mcm_types", [])),
                domains=", ".join(source.get("domains", [])),
                access=", ".join(source.get("access", [])),
                friction=", ".join(friction(source)) or "direct",
                license=source.get("license", ""),
                verified=source.get("last_verified", ""),
            )
        )


def check_catalog(catalog: dict) -> int:
    problems: list[str] = []
    seen: set[str] = set()
    for index, source in enumerate(catalog.get("sources", []), start=1):
        source_id = source.get("id", "")
        if not source_id:
            problems.append(f"#{index}: missing id")
        elif source_id in seen:
            problems.append(f"{source_id}: duplicate id")
        seen.add(source_id)
        for field in REQUIRED_FIELDS:
            if field not in source:
                problems.append(f"{source_id or index}: missing field {field}")
        for mcm_type in source.get("mcm_types", []):
            if mcm_type not in VALID_TYPES:
                problems.append(f"{source_id}: invalid MCM type {mcm_type!r}")
        if source.get("url") and not str(source["url"]).startswith("http"):
            problems.append(f"{source_id}: url does not start with http")
        if not source.get("citation"):
            problems.append(f"{source_id}: missing citation")
        for flag in ("requires_account", "subscription"):
            if flag in source and not isinstance(source[flag], bool):
                problems.append(f"{source_id}: {flag} must be boolean")
        if source.get("format_complexity") not in (None, "low", "medium", "high"):
            problems.append(f"{source_id}: invalid format_complexity")
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print(f"PASS: {len(seen)} sources, schema OK")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Search the MCM/ICM data source catalog.")
    parser.add_argument("--type", dest="types", action="append", default=[],
                        help="MCM problem type: A-F (repeatable)")
    parser.add_argument("--domain", dest="domains", action="append", default=[],
                        help="domain filter, e.g. health, energy, transport")
    parser.add_argument("--keyword", default="", help="free-text search")
    parser.add_argument("--id", dest="source_id", help="show/cite one source by id")
    parser.add_argument("--fast", action="store_true",
                        help="only direct-access sources (no account/subscription/heavy format)")
    parser.add_argument("--format", choices=["cards", "json", "markdown", "citation"],
                        default="cards")
    parser.add_argument("--limit", type=int, default=0, help="0 = no limit")
    parser.add_argument("--list-categories", action="store_true")
    parser.add_argument("--list-domains", action="store_true")
    parser.add_argument("--check", action="store_true", help="validate catalog schema")
    args = parser.parse_args()

    catalog = load_catalog()

    if args.check:
        return check_catalog(catalog)

    sources = catalog.get("sources", [])

    if args.list_categories:
        for category in sorted({s.get("category", "") for s in sources}):
            print(category)
        return 0

    if args.list_domains:
        for domain in sorted({d for s in sources for d in s.get("domains", [])}):
            print(domain)
        return 0

    if args.source_id:
        selected = [s for s in sources if s.get("id") == args.source_id]
        if not selected:
            print(f"FAIL: unknown source id: {args.source_id}")
            return 1
    else:
        try:
            types = [normalize_type(value) for value in args.types]
        except ValueError as exc:
            print(f"FAIL: {exc}")
            return 1
        keywords = _tokens(args.keyword)
        selected = [
            source for source in sources
            if matches(source, types=types, domains=args.domains, keywords=keywords, fast=args.fast)
        ]

    if args.limit > 0:
        selected = selected[: args.limit]

    if not selected:
        print("没有匹配的数据源。试试 --list-categories / --list-domains，或放宽关键词。")
        return 1

    if args.format == "json":
        print(json.dumps(selected, ensure_ascii=False, indent=2))
    elif args.format == "markdown":
        print_markdown(selected)
    elif args.format == "citation":
        for source in selected:
            print(source.get("citation", ""))
    else:
        for source in selected:
            print_card(source)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
