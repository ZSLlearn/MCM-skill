#!/usr/bin/env python3
"""检查数据来源台账（Markdown 表格）。

用法：
    python check_ledger.py <PROJECT_ROOT>/数据来源台账.md
    python check_ledger.py <PROJECT_ROOT>/data/README.md
    python check_ledger.py <PROJECT_ROOT>          # 自动查找
    python check_ledger.py <path> --json

必需列（大小写/中英文别名均可）：
    Dataset | Source | URL | Access date | License | Citation

建议列（缺失只 WARN）：
    Version | Variables | Unit | Coverage | Preprocessing | Limitations

退出码：0 = 无 FAIL；1 = 有 FAIL。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED = {
    "dataset": {"dataset", "data set", "数据集", "数据文件", "数据表"},
    "source": {"source", "publisher", "来源", "数据源", "发布机构"},
    "url": {"url", "link", "链接", "网址", "下载地址"},
    "access_date": {"access date", "accessed", "date accessed", "访问日期", "获取日期"},
    "license": {"license", "licence", "许可", "授权", "使用条款"},
    "citation": {"citation", "引用", "引用格式", "参考文献"},
}

OPTIONAL = {
    "version": {"version", "版本"},
    "variables": {"variables", "fields", "变量", "字段"},
    "unit": {"unit", "units", "单位"},
    "coverage": {"coverage", "scope", "覆盖范围", "范围"},
    "preprocessing": {"preprocessing", "processing", "预处理"},
    "limitations": {"limitations", "局限", "限制", "备注"},
}

DATE_RE = re.compile(r"\b(19|20)\d{2}\s*[-/.]\s*\d{1,2}\s*[-/.]\s*\d{1,2}\b")
YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")


def _norm(value: str) -> str:
    return re.sub(r"[\s_*`]+", " ", (value or "").strip().lower())


def _split_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip() for cell in text.split("|")]


def _is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.strip()) for cell in cells)


def parse_tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    tables: list[tuple[list[str], list[list[str]]]] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        if not lines[index].strip().startswith("|"):
            index += 1
            continue
        header = _split_row(lines[index])
        index += 1
        if index < len(lines) and _is_separator(_split_row(lines[index])):
            index += 1
        rows: list[list[str]] = []
        while index < len(lines) and lines[index].strip().startswith("|"):
            cells = _split_row(lines[index])
            if not _is_separator(cells):
                rows.append(cells)
            index += 1
        tables.append((header, rows))
    return tables


def _find_column(header: list[str], aliases: set[str]) -> int | None:
    normalized = [_norm(cell) for cell in header]
    for idx, name in enumerate(normalized):
        if name in aliases:
            return idx
    # 宽松匹配：包含别名
    for idx, name in enumerate(normalized):
        if any(alias in name for alias in aliases):
            return idx
    return None


def check_ledger(path: Path, *, strict: bool = False) -> tuple[list[str], list[str], list[str], dict]:
    text = path.read_text(encoding="utf-8", errors="replace")
    tables = parse_tables(text)
    passes: list[str] = []
    warns: list[str] = []
    fails: list[str] = []
    summary: dict = {"path": str(path), "tables": len(tables), "rows": 0, "datasets": []}

    if not tables:
        return [], [], ["未找到 Markdown 表格；台账必须是 Markdown 表格（不是列表/纯文本）"], summary

    best: tuple[list[str], list[list[str]], dict[str, int | None]] | None = None
    for header, rows in tables:
        columns = {key: _find_column(header, aliases) for key, aliases in REQUIRED.items()}
        found = sum(1 for value in columns.values() if value is not None)
        if best is None or found > sum(1 for value in best[2].values() if value is not None):
            best = (header, rows, columns)
    assert best is not None
    header, rows, columns = best

    missing = [key for key, idx in columns.items() if idx is None]
    if missing:
        fails.append("台账缺少必需列：" + ", ".join(missing))
        return passes, warns, fails, summary

    optional_missing = [key for key, aliases in OPTIONAL.items()
                        if _find_column(header, aliases) is None]
    if optional_missing:
        warns.append("建议补充列：" + ", ".join(optional_missing))
        if strict:
            fails.append("--strict：缺少建议列 " + ", ".join(optional_missing))

    datasets: set[str] = set()
    for row_number, row in enumerate(rows, start=1):
        def cell(key: str) -> str:
            idx = columns[key]
            assert idx is not None
            return row[idx].strip() if idx < len(row) else ""

        dataset = cell("dataset")
        if not dataset or dataset.lower() in {"dataset", "数据集", "..."}:
            warns.append(f"第 {row_number} 行数据集为空，已跳过")
            continue
        if dataset in datasets:
            fails.append(f"数据集重复：{dataset}")
        datasets.add(dataset)
        summary["datasets"].append(dataset)
        summary["rows"] += 1

        if not cell("source"):
            fails.append(f"{dataset}: 缺少 Source/发布机构")
        url = cell("url")
        if not url:
            fails.append(f"{dataset}: 缺少 URL")
        elif not url.startswith(("http://", "https://")):
            fails.append(f"{dataset}: URL 不以 http(s) 开头：{url}")
        access = cell("access_date")
        if not access:
            fails.append(f"{dataset}: 缺少访问日期")
        elif not DATE_RE.search(access):
            if YEAR_RE.search(access):
                warns.append(f"{dataset}: 访问日期只有年份（{access}），建议写 YYYY-MM-DD")
            else:
                fails.append(f"{dataset}: 访问日期无法识别：{access}")
        if not cell("license"):
            fails.append(f"{dataset}: 缺少 License/许可")
        if not cell("citation"):
            fails.append(f"{dataset}: 缺少 Citation/引用格式")

    if summary["rows"] == 0:
        fails.append("台账没有有效数据行")
    elif not fails:
        passes.append(f"台账 {summary['rows']} 个数据集，必需列与字段齐全")

    return passes, warns, fails, summary


def find_ledger(target: Path) -> Path | None:
    if target.is_file():
        return target
    candidates = [
        target / "数据来源台账.md",
        target / "data" / "README.md",
        target / "data" / "数据来源台账.md",
        target / "data_sources.md",
    ]
    return next((path for path in candidates if path.is_file()), None)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a data-source ledger in Markdown.")
    parser.add_argument("path", help="ledger file or project root")
    parser.add_argument("--strict", action="store_true", help="missing optional columns are FAIL")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    target = Path(args.path).expanduser().resolve()
    ledger = find_ledger(target)
    if ledger is None:
        message = f"未找到台账：{target}（可放在 数据来源台账.md 或 data/README.md）"
        if args.json:
            print(json.dumps({"pass": [], "warn": [], "fail": [message]}, ensure_ascii=False, indent=2))
        else:
            print(f"FAIL: {message}")
        return 1

    passes, warns, fails, summary = check_ledger(ledger, strict=args.strict)
    if args.json:
        print(json.dumps({
            "pass": passes, "warn": warns, "fail": fails, "summary": summary,
        }, ensure_ascii=False, indent=2))
    else:
        for item in passes:
            print(f"PASS: {item}")
        for item in warns:
            print(f"WARN: {item}")
        for item in fails:
            print(f"FAIL: {item}")
        print("结果:", "FAIL" if fails else ("PASS（含警告）" if warns else "PASS"))
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
