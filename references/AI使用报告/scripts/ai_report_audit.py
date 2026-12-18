"""Report on Use of AI 一致性审计（美赛版 · Markdown · 提交前门禁）。

本 skill 的产物全部为 Markdown（paper.md / AI_Use_Report.md / ai_usage_log.md），
本脚本直接核验 Markdown，不依赖 docx/pdf。

用法:
    python ai_report_audit.py <PROJECT_ROOT> [--report <AI_Use_Report.md>] [--paper <paper.md>]
                              [--no-ai | --used-ai]

检查:
   1. paper.md 中存在 AI 工具的行内引用，且 References 段落中列出了 AI 工具条目
      （仅当报告声明"使用了 AI"或无法判定时；报告声明 No 时按 COMAP 政策豁免，
        且不得因"没有 AI 引用"而 FAIL——不用 AI 完全合规）;
   2. AI_Use_Report.md 各部分结构齐全（是否使用 / 工具清单 / 总表 / 分环节 / 提示方式 / 人工贡献）;
   3. 报告"是否使用"与 ai_usage_log.md 留痕一致（留痕有使用却写 No -> FAIL）;
   4. 报告与论文引用口径一致（论文引用了 X，报告工具清单/References 中无 X -> WARN/FAIL）;
   5. 报告声明置于 25 页之后（文本提示）;
   6. 隐私与身份信息扫描（姓名/学校/邮箱/密钥 -> WARN）。

退出码: 0=无 FAIL（允许 WARN）, 1=存在 FAIL。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# 常见 AI 工具名（用于识别引用与工具清单；可按需扩展）
AI_TOOLS = [
    "ChatGPT", "GPT-4", "GPT-4o", "OpenAI", "Claude", "Anthropic",
    "Gemini", "Bard", "Copilot", "GitHub Copilot", "Codex",
    "DeepSeek", "DeepL", "Grammarly", "Midjourney", "Llama", "Qwen",
    "WorkBuddy", "CodeBuddy", "Cursor", "Perplexity", "Notion AI",
    # 宿主与国产/新兴工具（漏检会导致"正文引用了但审计没认出来"）
    "Trae", "Claude Code", "Grok", "Kimi", "Doubao", "豆包",
    "Ernie", "Wenxin", "文心一言", "GLM", "Zhipu", "智谱",
    "Windsurf", "Tabnine", "NotebookLM", "Julius",
]

HEADINGS_REPORT = [
    "Whether AI was used",
    "AI tools used",
    "Overview of use",
    "Stage-by-stage record",
    "Prompting approach",
    "Human contribution",
]

SECTION_ALIASES = {
    "Whether AI was used": ["Whether AI was used", "Whether AI Was Used", "1. Whether AI was used"],
    "AI tools used": ["AI tools used", "AI Tools Used", "Tools used"],
    "Overview of use": ["Overview of use", "Overview", "Overview of Use"],
    "Stage-by-stage record": ["Stage-by-stage record", "Stage-by-stage", "Stage by stage"],
    "Prompting approach": ["Prompting approach", "Prompting", "Prompt"],
    "Human contribution": ["Human contribution", "Human Contribution"],
}

PRIVACY_PATTERNS = [
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "email"),
    (r"sk-[A-Za-z0-9]{16,}", "api key"),
    (r"\bAKIA[0-9A-Z]{16}\b", "aws key"),
    (r"https?://10\.\d+\.\d+\.\d+", "internal ip"),
    (r"https?://192\.168\.\d+\.\d+", "internal ip"),
]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def find_section_range(text: str, names: list[str]) -> tuple[int, int] | None:
    """按标题名找到该节的起止字符位置（到下一个同级/更高级标题为止）。"""
    lines = text.splitlines()
    start = None
    start_level = 0
    for i, ln in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.*)$", ln.strip())
        if not m:
            continue
        title = norm(m.group(2))
        if start is None:
            if any(norm(n).lower() in title.lower() for n in names):
                start = i
                start_level = len(m.group(1))
        else:
            lvl = len(m.group(1))
            if lvl <= start_level:
                end_pos = sum(len(x) + 1 for x in lines[:i])
                begin_pos = sum(len(x) + 1 for x in lines[:start])
                return begin_pos, end_pos
    if start is not None:
        begin_pos = sum(len(x) + 1 for x in lines[:start])
        return begin_pos, len(text)
    return None


def section_text(text: str, names: list[str]) -> str:
    rng = find_section_range(text, names)
    return text[rng[0]:rng[1]] if rng else ""


def tools_found(text: str) -> list[str]:
    low = text
    return [t for t in AI_TOOLS if t.lower() in low.lower()]


def count_log_usage(log_path: Path) -> tuple[int, list[str]]:
    """统计留痕中的实质使用行（首列形如 S1 / Q1 且有内容）。"""
    if not log_path.exists():
        return 0, []
    used = []
    for ln in read_text(log_path).splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 3:
            continue
        if re.match(r"^(S\d+|Q\d+|A\d+)$", cells[0]):
            used.append(cells[0])
    return len(used), used


def report_used_flag(report_text: str) -> str | None:
    """从报告"是否使用"节解析 Yes / No。"""
    sec = section_text(report_text, SECTION_ALIASES["Whether AI was used"])
    if not sec:
        sec = report_text[:2000]
    m = re.search(r"\b(Yes|No)\b", sec, flags=re.I)
    return m.group(1).capitalize() if m else None


def audit(project: Path, report_md: Path | None, paper_md: Path | None,
          force_flag: str | None = None) -> int:
    """force_flag='Yes'/'No' 时强制覆盖报告中的声明（对应 --used-ai / --no-ai）。"""
    fails: list[str] = []
    warns: list[str] = []
    passes: list[str] = []

    # ---- 0. 输入 ----
    if not project.is_dir():
        print(f"[FAIL] PROJECT_ROOT 不存在: {project}")
        return 1

    paper = paper_md or (project / "paper.md")
    if not paper.exists() and (project / "论文.md").exists():
        # 兼容旧命名（国赛版遗留），命中即提示改名
        paper = project / "论文.md"
        print(f"[WARN] 检测到旧命名 论文.md，美赛请统一使用 paper.md：{paper}")
    if not paper.exists():
        print(f"[FAIL] 找不到论文 Markdown（默认 {project / 'paper.md'}）: {paper}")
        return 1
    p_text = read_text(paper)

    # ---- 1. 报告路径与"是否使用 AI"（必须先于引用检查判定，见 P0-1 修复）----
    report = report_md or (project / "AI_Use_Report.md")
    if not report.exists() and (project / "AI使用报告.md").exists():
        report = project / "AI使用报告.md"
        print(f"[WARN] 检测到旧命名 AI使用报告.md，美赛请统一使用 AI_Use_Report.md：{report}")
    r_text = read_text(report) if report.exists() else ""
    flag = force_flag if force_flag else (report_used_flag(r_text) if r_text else None)

    # ---- 2. 留痕 ----
    log_path = project / "ai_usage_log.md"
    log_count, log_ids = count_log_usage(log_path)
    if log_count:
        passes.append(f"ai_usage_log.md 有 {log_count} 条使用记录（{', '.join(log_ids[:8])}）")
    elif flag == "No":
        passes.append("无 ai_usage_log.md 使用留痕（与『未使用 AI』声明一致）")
    else:
        warns.append("ai_usage_log.md 缺失或无实质使用行——若使用了 AI，生成报告前需补留痕")

    # ---- 3. 正文行内引用与 References 条目 ----
    body_tools = tools_found(p_text)
    refs = section_text(p_text, ["References", "Reference"])
    if not refs:
        # 退化：取文末 15% 内容
        refs = p_text[int(len(p_text) * 0.85):]
    ref_tools = tools_found(refs)

    if flag == "No":
        # COMAP AI 政策：不使用 AI 的队伍无需正文引用、无需 Report on Use of AI
        passes.append("报告声明未使用 AI——按 COMAP 政策无需正文行内引用与 References AI 条目")
        if log_count > 0:
            fails.append("报告声明 No，但 ai_usage_log.md 存在使用记录——前后矛盾")
        elif body_tools:
            fails.append("报告声明 No，但论文正文存在 AI 工具引用——前后矛盾")
        if ref_tools and not body_tools:
            warns.append(f"声明未使用 AI，但 References 中出现 AI 工具字样: {', '.join(ref_tools[:6])}——需人工确认")
    else:
        # 无报告 + 无留痕 + 正文与 References 均无 AI 痕迹：不能断言"漏引用"，
        # 只提示人工确认口径（避免把"不用 AI"的合规队伍判成 FAIL）
        no_evidence = (flag is None and not r_text and log_count == 0
                       and not body_tools and not ref_tools)

        if body_tools:
            passes.append(f"论文中出现 AI 工具字样: {', '.join(body_tools[:6])}")
        elif not no_evidence:
            fails.append("论文中未发现任何 AI 工具引用（正文行内引用缺失）")
        else:
            warns.append("未检测到 AI 使用痕迹且未提供 AI_Use_Report.md——若确未使用 AI，"
                         "请在报告『是否使用』处声明 No（或加 --no-ai 重跑）；若使用了 AI，需补行内引用")

        if ref_tools:
            passes.append(f"References 中列出 AI 工具: {', '.join(ref_tools[:6])}")
        elif not no_evidence:
            fails.append("References 中未列出 AI 工具条目——COMAP 要求所有使用过的 AI 工具必须列入 References")

        missing_in_refs = [t for t in body_tools if t not in ref_tools]
        if missing_in_refs:
            warns.append(f"正文出现但 References 未列出的工具（需人工确认别名）: {', '.join(missing_in_refs)}")

    # ---- 4. 报告结构与口径 ----
    if flag == "No":
        passes.append("未使用 AI：无需 Report on Use of AI（结构检查按政策跳过）")
    elif not r_text:
        warns.append("未提供 AI_Use_Report.md（生成报告后再审计其结构）")
    else:
        low = r_text.lower()
        for key in HEADINGS_REPORT:
            aliases = SECTION_ALIASES[key]
            if any(norm(a).lower() in low for a in aliases):
                passes.append(f"报告包含结构: {key}")
            else:
                fails.append(f"Report on Use of AI 缺少结构部分: {key}")

        if flag == "Yes":
            passes.append("报告声明: Yes（使用了 AI）")
        elif flag is None:
            warns.append("未能解析报告『是否使用』的 Yes/No，需人工核对")

        # 报告工具清单 vs References 工具
        tools_sec = section_text(r_text, SECTION_ALIASES["AI tools used"]) or r_text
        rep_tools = tools_found(tools_sec)
        if rep_tools:
            passes.append(f"报告工具清单: {', '.join(rep_tools[:6])}")
            gap = [t for t in rep_tools if t not in ref_tools]
            if gap:
                warns.append(f"报告列出但 References 未列出的工具（需补齐引用条目）: {', '.join(gap)}")
        else:
            warns.append("报告工具清单未识别到具体工具名，需人工核对")

        # 报告位置提示
        if re.search(r"(25\s*pages?|page\s*25|after\s*the\s*25)", r_text, flags=re.I):
            passes.append("报告已注明位于 25 页之后")
        else:
            warns.append("报告未注明『置于 25 页之后』——提交排版时须放在 25 页之后（不计页数）")

    # 隐私扫描（无论是否使用 AI 都执行）
    for pat, label in PRIVACY_PATTERNS:
        if r_text and re.search(pat, r_text):
            warns.append(f"报告中疑似含{label}信息，提交前须脱敏")

    # ---- 5. 身份信息（美赛匿名评审）——与 check_review.py 的 IDENTITY_WORDS 同口径 ----
    identity_words = ["指导教师", "Advisor", "Instructor", "University", "College",
                      "大学", "学院", "School of", "Department of"]
    refs_sec = section_text(p_text, ["References", "Reference", "Bibliography", "Works Cited"])
    body_no_ref = re.sub(re.escape(refs_sec), " ", p_text) if refs_sec else p_text
    haystack = (body_no_ref + "\n" + r_text).lower()
    ident = [w for w in identity_words if w.lower() in haystack]
    if ident:
        warns.append(f"检测到可能的身份信息字样：{'、'.join(ident[:5])}"
                     "——美赛任何页面（含 References 之外的报告）不得出现身份信息，请清除")

    # ---- 6. 输出 ----
    for p in passes:
        print(f"[PASS] {p}")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"RESULT: PASS={len(passes)} WARN={len(warns)} FAIL={len(fails)}")
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Report on Use of AI 一致性审计（美赛 Markdown 版）")
    ap.add_argument("project", type=Path, help="PROJECT_ROOT")
    ap.add_argument("--report", type=Path, default=None,
                    help="AI_Use_Report.md 路径（默认 <PROJECT_ROOT>/AI_Use_Report.md）")
    ap.add_argument("--paper", type=Path, default=None,
                    help="论文 Markdown 路径（默认 <PROJECT_ROOT>/paper.md）")
    grp = ap.add_mutually_exclusive_group()
    grp.add_argument("--no-ai", dest="force_flag", action="store_const", const="No",
                     help="显式声明本队未使用 AI（豁免正文引用与 References 条目检查）")
    grp.add_argument("--used-ai", dest="force_flag", action="store_const", const="Yes",
                     help="显式声明本队使用了 AI（强制执行引用与报告结构检查）")
    args = ap.parse_args()
    return audit(args.project, args.report, args.paper, args.force_flag)


if __name__ == "__main__":
    raise SystemExit(main())
