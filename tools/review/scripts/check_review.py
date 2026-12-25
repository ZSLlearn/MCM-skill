#!/usr/bin/env python3
"""
MCM/ICM 阶段门禁自动检查脚本（可验证检查）

在 建模分析 → 代码实现 → 论文撰写 的阶段切换时，对被审产物做客观、
可验证的检查，输出 [PASS]/[WARN]/[FAIL] 报告，供独立审查 agent 与
指导教师汇总使用。任何 [FAIL] 项都必须在进入下一阶段前处理。

用法:
    python check_review.py --stage modeling    --project <项目目录>
    python check_review.py --stage programming --project <项目目录> [--rerun]
    python check_review.py --stage paper       --project <项目目录> [--json]

退出码:
    0 = 无 FAIL（WARN 可忽略，但审查 agent 需人工核验）
    1 = 存在 FAIL，不能进入下一阶段
"""

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 美赛题号 → 推荐算法 映射（与 SKILL.md「题型速查」保持一致）
# ⚠️ 修改题型推荐后必须同步更新本表。
# ---------------------------------------------------------------------------
TYPE_MODEL_MAP = {
    "连续型": ["微分方程", "动力系统", "最优控制", "ODE", "PDE", "finite difference",
               "finite element", "Runge-Kutta", "stability analysis", "Lotka-Volterra",
               "bifurcation", "phase plane"],
    "Continuous": ["ODE", "PDE", "differential equation", "dynamical system",
                   "optimal control", "Runge-Kutta", "finite difference",
                   "Lotka-Volterra", "bifurcation", "phase plane"],
    "离散型": ["整数规划", "线性规划", "图论", "组合优化", "最短路径", "Dijkstra", "Floyd",
               "TSP", "遗传算法", "模拟退火", "粒子群", "MILP", "branch and bound",
               "差分进化", "禁忌搜索", "CP-SAT"],
    "Discrete": ["integer programming", "MILP", "linear programming", "graph",
                 "Dijkstra", "TSP", "genetic algorithm", "simulated annealing",
                 "particle swarm", "branch and bound", "differential evolution",
                 "tabu search", "CP-SAT"],
    "数据洞察": ["回归", "ARIMA", "SARIMA", "Prophet", "LSTM", "XGBoost", "随机森林",
                 "聚类", "K-Means", "PCA", "熵权法", "TOPSIS", "时间序列",
                 "贝叶斯", "GARCH", "梯度提升", "空间自相关", "莫兰指数"],
    "Data": ["regression", "ARIMA", "SARIMA", "Prophet", "LSTM", "XGBoost",
             "random forest", "clustering", "K-Means", "PCA", "time series",
             "Bayesian", "MCMC", "GARCH", "gradient boosting", "LightGBM",
             "Gaussian process", "spatial autocorrelation", "Moran"],
    "运筹": ["图论", "网络", "最短路径", "最大流", "最小费用流", "排队论", "整数规划",
             "network", "graph", "shortest path", "max flow", "queuing"],
    "网络科学": ["图论", "网络", "PageRank", "中心性", "社群发现", "多层网络",
                 "network", "graph", "PageRank", "centrality", "community detection"],
    "Network": ["network", "graph", "PageRank", "centrality", "community detection",
                "multilayer"],
    "可持续性": ["AHP", "层次分析法", "TOPSIS", "熵权法", "DEA", "数据包络", "系统动力学",
                 "情景模拟", "耦合协调", "模糊综合评价", "system dynamics", "scenario",
                 "entropy weight", "coupling coordination", "fuzzy"],
    "Sustainability": ["AHP", "TOPSIS", "entropy weight", "DEA", "system dynamics",
                       "scenario simulation"],
    "政策": ["AHP", "TOPSIS", "博弈", "系统动力学", "情景模拟", "综合评价",
             "game theory", "system dynamics", "scenario", "policy"],
    "Policy": ["game theory", "system dynamics", "scenario", "AHP", "TOPSIS", "policy"],
}

# 常见模型/算法关键词（中英文），用于从文档中识别"所选模型"
MODEL_KEYWORDS = [
    # 中文
    "线性规划", "整数规划", "0-1规划", "非线性规划", "动态规划", "多目标优化",
    "最短路径", "Dijkstra", "Floyd", "TSP",
    "遗传算法", "模拟退火", "粒子群", "蚁群", "贪心算法", "蒙特卡洛", "元胞自动机",
    "AHP", "层次分析法", "TOPSIS", "VIKOR", "熵权法", "DEA", "数据包络",
    "灰色预测", "GM(1,1)", "ARIMA", "SARIMA", "Prophet", "LSTM", "XGBoost",
    "指数平滑", "回归", "组合预测", "时间序列",
    "K-Means", "K-means", "层次聚类", "DBSCAN", "PCA", "主成分分析",
    "随机森林", "AdaBoost", "SVM", "BP神经网络", "孤立森林", "图神经网络",
    "NSGA-II", "马尔可夫", "排队论", "图论", "最大流", "最小费用流", "系统动力学",
    "博弈论", "PageRank", "中心性", "社群发现",
    "贝叶斯", "模糊综合评价", "模糊评价", "耦合协调度", "耦合协调",
    "莫兰指数", "空间自相关", "投影寻踪", "差分进化", "禁忌搜索", "灰狼优化",
    "逻辑斯蒂回归", "梯度提升", "空间回归", "地理加权回归",
    # 英文
    "linear programming", "integer programming", "MILP", "mixed-integer",
    "nonlinear programming", "dynamic programming", "multi-objective",
    "shortest path", "genetic algorithm", "simulated annealing",
    "particle swarm", "ant colony", "greedy", "Monte Carlo", "cellular automata",
    "analytic hierarchy process", "entropy weight", "data envelopment",
    "grey model", "exponential smoothing", "regression", "time series",
    "clustering", "principal component", "random forest", "support vector",
    "neural network", "isolation forest", "graph neural", "Markov", "queuing",
    "graph theory", "max flow", "min-cost flow", "system dynamics",
    "game theory", "agent-based",
    # 英文（补：美赛高频方法，避免"不在资源库/选型需复核"的假 WARN）
    "Bayesian", "Bayes", "MCMC", "fuzzy", "Lotka-Volterra", "logistic",
    "GARCH", "gradient boosting", "LightGBM", "CatBoost",
    "Gaussian process", "kriging", "GWR", "geographically weighted",
    "spatial autocorrelation", "Moran", "differential evolution",
    "tabu search", "projection pursuit", "coupling coordination",
    "CP-SAT", "metapopulation", "SIR", "SEIR",
    # 文献 / 新方法（资源库是速查不是白名单；仅用于识别方法名，不代表必须在库内）
    "Transformer", "attention", "reinforcement learning", "强化学习", "diffusion model",
    "PINN", "physics-informed", "Koopman", "Kalman", "hidden Markov", "HMM",
    "GRU", "autoencoder", "state space", "state-space", "Bayesian optimization",
]

# 题目分析报告的必需章节（对应 建模手说明.md 的文档模板）
# 每项给出可接受写法（英文为模板正式写法，兼容中文写法）
REPORT_SECTIONS = [
    ["1. Problem Analysis", "一、问题分析"],
    ["1.3 Problem Type", "1.3 问题类型"],
    ["2. Model Selection", "二、模型选择"],
    ["2.1 Justification of Model Choice", "2.1 模型选择依据"],
    ["2.2 Models Adopted", "2.2 所选模型介绍"],
    ["2.3 References", "2.3 参考文献信息"],
    ["2.4 Applicability Analysis", "2.4 模型适用性分析"],
    ["3. Algorithm Design", "三、算法设计"],
    ["4. Data Requirements", "四、数据要求"],
    ["4.2 Data Preprocessing", "4.2 数据预处理"],
    ["4.3 Data Sources and Provenance", "4.3 数据来源与获取记录"],
    ["5. Validation Plan", "五、检验计划"],
    ["6. Implementation Requirements", "六、实现要求"],
    ["6.4 Figure Plan", "6.4 图表计划"],
]

# 术语表格的必需章节
TERM_SECTIONS = [
    ["1. Core Concepts", "一、核心概念术语"],
    ["2. Mathematical Symbols", "二、数学符号术语"],
    ["3. Model-related Terms", "三、模型相关术语"],
    ["4. Algorithm-related Terms", "四、算法相关术语"],
    ["5. Evaluation Metrics", "五、评价指标术语"],
]

# 美赛论文必写要素（终稿检查）
# 每项 = (显示名, 标题级正则列表, 正文弱证据正则)
# 判定（避免"正文出现该词就算有这一章"的假 PASS）：
#   1) 标题级命中（该词真实出现在 # 标题行）           → PASS
#   2) 仅正文提及、没有独立章节                        → WARN（人工确认是否并入其他章节）
#   3) 标题与正文均无                                  → FAIL
# 官方要求这些"内容"必须存在但不规定章节名，故弱证据只降级为 WARN，不直接 FAIL。
PAPER_REQUIRED = [
    ("Summary", [r"^summary(\s+sheet)?$"], [r"\bsummary\b"]),
    ("Assumptions and Justification", [r"assumption"], [r"\bassumptions\b"]),
    ("Notation", [r"\b(notation|glossary|nomenclature|symbol(s)? table)\b"],
     [r"\b(notation|glossary|nomenclature)\b"]),
    ("Model Development", [r"\bmodel\b", r"^methodolog", r"^methods?$"],
     [r"\bmodel development\b", r"\bmethodolog", r"mathematical model"]),
    ("Results", [r"\bresult"],
     [r"\bresults and analysis\b", r"\bresults (for|of|and)\b", r"^results\b"]),
    ("Sensitivity", [r"sensitivit", r"validation"],
     [r"\bsensitivity (analysis|of|study)\b", r"\bsensitivity\b"]),
    ("Strengths and Weaknesses", [r"strength", r"weakness"],
     [r"\bstrengths and weaknesses\b", r"\bstrengths\b", r"\bweaknesses\b"]),
    ("References", [r"^references?$", r"^bibliography$", r"^works cited$"],
     [r"\breferences\b"]),
]

# 官方硬约束相关的禁用/必用串
HEADER_RE = re.compile(r"Team\s*#\s*\d+")
# 身份词表：必须与 references/AI使用报告/scripts/ai_report_audit.py 的 identity_words
# 保持同一份内容（两边同口径、均大小写不敏感、均排除 References/Bibliography）
IDENTITY_WORDS = ["指导教师", "Advisor", "Instructor", "University", "College",
                  "大学", "学院", "School of", "Department of"]

# 英文 AI 味高频词/短语
AI_TELLS = [
    "delve", "delving", "underscore", "underscores", "pivotal", "crucial",
    "vital role", "testament", "ever-evolving", "landscape of", "realm of",
    "it is worth noting", "it should be noted", "in conclusion",
    "plays a significant role", "broad application prospects",
    "of great significance", "comprehensively", "seamless", "cutting-edge",
    "state-of-the-art", "furthermore", "moreover",
    # NOAI 英文适配补充（references/roles/论文手说明.md §九）
    "paradigm shift", "synergy", "leverage", "utilize", "holistic", "closed-loop",
    "empower", "unlock", "actionable insights", "best-in-class", "game-changer",
    "transformative", "it is important to note", "it is important to emphasize",
    "for the sake of completeness", "the key insight is", "what really matters is",
]
SEQ_TELLS = [r"\bFirstly\b", r"\bSecondly\b", r"\bThirdly\b", r"\bFinally\b"]
# 翻案句 / 伪对仗 / 分层话术（NOAI §九）
REVERSAL_TELLS = [
    r"\bnot\s+(?:just|only|merely|simply)\s+[^.;]{0,80}\bbut\b",
    r"\bis\s+not\s+(?:about|a|an|the)\s+[^.;]{0,80}\b(?:it\s+is|but)\b",
    r"\bat\s+its\s+core\b",
    r"\bthere\s+are\s+two\s+layers\b",
]

# 防御性写作 / 自弱表达（来自 references/论文叙事/反防御写作.md §2）
DEFENSIVE_TELLS = [
    r"\bunfortunately\b", r"\bregrettably\b", r"\bmerely\b",
    r"\bonly achieves\b", r"\bstill lags\b", r"\blimited improvement\b",
    r"\bseverely insufficient\b", r"\bfails? to (?:surpass|outperform|reach)\b",
    r"\bwe (?:could|were) not\b", r"\bwe (?:were|are) unable to\b",
    r"\bdue to (?:the )?(?:time|data|resource) (?:constraints?|limitations?)\b",
    r"\badmittedly\b", r"\bto be honest\b", r"\bwe acknowledge\b",
    r"\bunderperforms?\b", r"\bfalls? short\b", r"\binferior\b",
    r"\bour (?:model|method|approach) (?:is|was) (?:weak|poor|inferior)\b",
]
# 实验报告腔：过程流水账（按时间顺序叙述做了什么，来自 references/论文叙事/去报告化.md）
REPORT_TELLS = [
    r"\bwe first\b", r"\bfirst,? we\b", r"\bwe then\b", r"\bthen,? we\b",
    r"\bnext,? we\b", r"\bafter that,? we\b", r"\bfinally,? we\b",
    r"\bin the first step\b", r"\bwe begin by\b", r"\bwe started by\b",
    r"\bwe proceeded to\b", r"\bsubsequently,? we\b",
    r"\bin this (?:section|step),? we (?:first|then|will)\b",
    r"\bthis (?:section|chapter) (?:presents|describes|introduces)\b",
]
# 图先行段落开头（报告式：以图表而非 claim 开头）
FIGURE_FIRST_RE = re.compile(
    r"^\s*(?:As shown in|As seen in|From)\s+(?:Figure|Table|Fig\.)\s*\d+", re.I)

CJK_RE = re.compile(r"[一-鿿]")
CJK_PUNCT_RE = re.compile(r"[，。、；：？！（）《》“”‘’—…]")

# 脚本位于 tools/review/scripts/，仓库根在其三级父目录
REPO_ROOT = Path(__file__).resolve().parents[3]
ASSETS_DIR = REPO_ROOT / "assets"


class CheckReport:
    """收集检查项，统一输出。"""

    def __init__(self):
        self.items = []  # (level, message)
        self.fail_count = 0

    def add(self, level, msg):
        self.items.append((level, msg))
        if level == "FAIL":
            self.fail_count += 1

    def emit(self, as_json):
        if as_json:
            print(json.dumps({
                "fail_count": self.fail_count,
                "items": [{"level": l, "message": m} for l, m in self.items],
            }, ensure_ascii=False, indent=2))
        else:
            for level, msg in self.items:
                print(f"[{level}] {msg}")
            print(f"\n== 结果：{self.fail_count} 项 FAIL ==")
        sys.exit(1 if self.fail_count else 0)


# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------

def read_text(path):
    """按 utf-8 / utf-8-sig / gbk 顺序尝试读取文本。"""
    for enc in ("utf-8", "utf-8-sig", "gbk"):
        try:
            return Path(path).read_text(encoding=enc)
        except (UnicodeDecodeError, LookupError):
            continue
        except OSError:
            return ""
    return ""


def find_section(text, heading):
    """返回 heading 之后的内容，到下一个同级或更高级标题为止。"""
    lines = text.splitlines()
    out, active, active_level = [], False, None
    for line in lines:
        m = re.match(r"^\s*(#{1,6})\s+(.*)$", line)
        if m:
            level, h = len(m.group(1)), m.group(2).strip()
            if not active and heading.lower() in h.lower():
                active, active_level = True, level
                continue
            if active and level <= active_level:
                break
        if active:
            out.append(line)
    return "\n".join(out)


def has_any(text, aliases):
    low = text.lower()
    return any(a.lower() in low for a in aliases)


def heading_titles(text):
    """yield 去掉 '#' 与章节编号后的标题文本（用于标题级匹配）。"""
    for line in text.splitlines():
        m = re.match(r"^\s*(#{1,6})\s+(.*)$", line)
        if not m:
            continue
        title = re.sub(r"^\s*\d+(?:\.\d+)*\s*[\.、:：\-–—]?\s*", "", m.group(2)).strip()
        yield title


def find_heading_section(text, title_pattern):
    """按标题正则精确取节内容（对"去除编号后的标题"做匹配，避免子串误命中）。"""
    lines = text.splitlines()
    active, level, out = False, 0, []
    for line in lines:
        m = re.match(r"^\s*(#{1,6})\s+(.*)$", line)
        if m:
            lvl = len(m.group(1))
            title = re.sub(r"^\s*\d+(?:\.\d+)*\s*[\.、:：\-–—]?\s*", "", m.group(2)).strip()
            if not active and re.fullmatch(title_pattern, title, flags=re.I):
                active, level = True, lvl
                continue
            if active and lvl <= level:
                break
        if active:
            out.append(line)
    return "\n".join(out)


def has_keyword(text, kw):
    """单个关键词匹配：英文词加词边界（避免 DEA 命中 idea），中文按子串。"""
    if not kw:
        return False
    if kw.isascii() and re.search(r"[A-Za-z0-9]", kw):
        low = text.lower()
        return re.search(r"(?<![a-z0-9])" + re.escape(kw.lower()) + r"(?![a-z0-9])", low) is not None
    return kw in text or kw.lower() in text.lower()


def match_keywords(text, keywords):
    """带词边界的关键词批量匹配（中英文混排安全）。"""
    return [kw for kw in keywords if has_keyword(text, kw)]


def norm_symbol(s):
    """符号归一化：去掉 LaTeX 的 $、{、}、\\、空白与大小写差异。"""
    return re.sub(r"[\s${}\\]", "", s or "").lower()


def read_csv_rows(path, delim=None):
    """解析 csv/txt，返回 (header, body_rows)；失败返回 (None, None)。"""
    try:
        raw = Path(path).read_bytes()
    except OSError:
        return None, None
    text = None
    for enc in ("utf-8-sig", "utf-8", "gbk"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        return None, None
    if delim is None:
        sample = text[:4096]
        delim = "," if "," in sample else ("\t" if "\t" in sample else None)
    if delim is None:
        return None, None
    rows = list(csv.reader(text.splitlines(), delimiter=delim))
    if not rows:
        return None, None
    return rows[0], rows[1:]


# ---------------------------------------------------------------------------
# 数据有效性
# ---------------------------------------------------------------------------

def check_data_provenance(report, project):
    """检查数据来源台账：外部数据/题目附件是否有来源、访问日期、许可、引用。"""
    candidates = [
        project / "数据来源台账.md",
        project / "data" / "README.md",
        project / "data" / "数据来源台账.md",
    ]
    ledger = next((path for path in candidates if path.is_file()), None)
    data_dir = project / "data"
    has_data_files = bool(
        data_dir.exists()
        and any(f.is_file() for f in data_dir.iterdir() if f.suffix.lower() in (".csv", ".xlsx", ".xls", ".txt"))
    )

    if ledger is None:
        if has_data_files:
            report.add("WARN", "有 data/ 附件但缺少 数据来源台账.md/data/README.md——题目附件也要登记来源与引用")
        else:
            report.add("WARN", "未找到数据来源台账——若自行收集外部数据，请建 数据来源台账.md 并登记 URL/访问日期/许可/引用")
        return

    text = read_text(ledger)
    header_ok = all(
        re.search(pattern, text, flags=re.I)
        for pattern in (r"\bdataset\b|数据集", r"\burl\b|链接|网址", r"citation|引用")
    )
    if not header_ok:
        report.add("FAIL", f"{ledger.name} 缺少必需列（Dataset / URL / Citation）；请用 data_sources 模板")
        return

    if not re.search(r"https?://", text):
        report.add("FAIL", f"{ledger.name} 没有任何 http(s) 链接——外部数据必须给出可访问来源")
    else:
        report.add("PASS", f"{ledger.name} 包含可访问 URL")
    if not re.search(r"(19|20)\d{2}\s*[-/.]\s*\d{1,2}\s*[-/.]\s*\d{1,2}|访问日期|access date", text, flags=re.I):
        report.add("WARN", f"{ledger.name} 未发现明确的访问日期（建议 YYYY-MM-DD）")
    if not re.search(r"license|licence|许可|授权", text, flags=re.I):
        report.add("WARN", f"{ledger.name} 未发现 License/许可列——外部数据必须写清使用条款")
    report.add("PASS", f"已找到数据来源台账：{ledger.name}")


def check_figure_plan(report, project):
    """检查 figure_plan.md 与 Our Work 总体框架图是否已规划/产出。"""
    plan = project / "figure_plan.md"
    if not plan.exists():
        report.add("WARN", "未找到 figure_plan.md——建议先规划每个子问题的图、面板角色、源数据与 Figure 1")
    else:
        text = read_text(plan)
        if re.search(r"our\s*work|figure\s*1|总体框架|framework", text, flags=re.I):
            report.add("PASS", "figure_plan.md 已包含 Our Work / Figure 1 规划")
        else:
            report.add("WARN", "figure_plan.md 未提及 Our Work 总体框架图（Figure 1）")
        palettes = re.findall(r"^\s*Palette:\s*([^\s#]+)", text, flags=re.M | re.I)
        if not palettes:
            report.add("WARN", "figure_plan.md 未记录 Palette（配色组）；建议写 `Palette: mcm` 或选定组")
        elif len(set(palettes)) > 1:
            report.add("WARN", f"figure_plan.md 混用了多个配色组：{sorted(set(palettes))}——一篇论文只锁定一个")
        else:
            report.add("PASS", f"figure_plan.md 已锁定配色组：{palettes[0]}")

    figures = project / "figures"
    if not figures.is_dir():
        report.add("WARN", "缺少 figures/ 目录——Our Work 框架图与示意图应放在这里")
        return
    overview_hints = ("figure1_our_work", "figure1_", "fig1_", "our_work", "overview", "framework", "flow_overall_model")
    overview_all = [
        path for path in figures.iterdir()
        if path.is_file() and any(hint in path.name.lower() for hint in overview_hints)
    ]
    overview = [path for path in overview_all if path.suffix.lower() in (".png", ".svg", ".pdf")]
    source_overview = [path for path in overview_all if path.suffix.lower() in (".mmd", ".html")]
    if not overview and source_overview:
        renderer = "render_mermaid.py 生成 SVG/PNG" if source_overview[0].suffix.lower() == ".mmd" else "render_html.py 生成 PDF/PNG"
        report.add("WARN", f"找到 Our Work 源 {source_overview[0].name}，但没有渲染产物——运行 {renderer}")
    if overview:
        report.add("PASS", f"已找到 Our Work 总体框架图：{', '.join(p.name for p in overview[:4])}")
    elif source_overview:
        pass  # the source-without-render warning above already covers it
    else:
        report.add("WARN", "未找到 Our Work 总体框架图（建议 figures/figure1_our_work.svg + .png 或 .html + .pdf/.png）——"
                           "本 skill 推荐的质量约定，非 COMAP 硬性要求；C–F/多子问题题建议补，A/B 可用算法流程图")

    schematic_hints = ("schematic", "pipeline", "architecture", "mechanism", "decision", "flow_")
    schematics = [
        path for path in figures.iterdir()
        if path.is_file() and path.suffix.lower() in (".png", ".svg", ".pdf")
        and any(hint in path.name.lower() for hint in schematic_hints)
    ]
    for path in schematics:
        stem = path.with_suffix("")
        has_png = stem.with_suffix(".png").exists()
        has_vector = stem.with_suffix(".svg").exists() or stem.with_suffix(".pdf").exists()
        if not (has_png and has_vector):
            report.add("WARN", f"示意图 {path.name} 缺少 SVG/PDF 或 PNG——示意图需同时交付可编辑矢量与 ≥300 DPI PNG")
    if schematics:
        report.add("PASS", f"检测到 {len(schematics)} 个示意图文件（含配对检查）")


def check_data_files(report, project):
    data_dir = project / "data"
    if not data_dir.exists():
        report.add("WARN", "未找到 data/ 目录（若题目无附件数据可忽略）")
        return
    files = [f for f in sorted(data_dir.iterdir())
             if f.is_file() and f.suffix.lower() in (".csv", ".txt", ".xlsx", ".xls")]
    if not files:
        report.add("WARN", "data/ 目录为空（若题目无附件数据可忽略）")
        return
    for f in files:
        if f.suffix.lower() in (".xlsx", ".xls"):
            try:
                import openpyxl
            except ImportError:
                report.add("WARN", f"{f.name}：openpyxl 未安装，仅确认文件存在，跳过详细解析")
                continue
            try:
                wb = openpyxl.load_workbook(f, read_only=True)
                ws = wb.active
                nrows = sum(1 for _ in ws.iter_rows())
                ncols = ws.max_column
                report.add("PASS", f"数据文件 {f.name} 可解析（{nrows} 行 × {ncols} 列）")
                wb.close()
            except Exception as e:
                report.add("FAIL", f"数据文件 {f.name} 无法解析：{e}")
            continue
        header, body = read_csv_rows(f)
        if header is None:
            report.add("FAIL", f"数据文件 {f.name} 无法解析（编码或分隔符无法识别）")
            continue
        if len(body) < 1:
            report.add("WARN", f"数据文件 {f.name} 无数据行（疑似空数据）")
            continue
        ncol = len(header)
        missing = sum(1 for r in body for c in r if c.strip() == "")
        dup = len(body) - len({tuple(r) for r in body})
        empty_cols = [header[i] for i in range(ncol)
                      if all((i >= len(r) or r[i].strip() == "") for r in body)]
        report.add("PASS", f"数据文件 {f.name}：{len(body)} 行 × {ncol} 列")
        if missing:
            report.add("WARN", f"数据文件 {f.name}：缺失值 {missing} 个（须在 Data Preprocessing 中交代）")
        if dup:
            report.add("WARN", f"数据文件 {f.name}：完全重复行 {dup} 行")
        if empty_cols:
            report.add("WARN", f"数据文件 {f.name}：空列 {empty_cols}")


# ---------------------------------------------------------------------------
# 模型选型合理性
# ---------------------------------------------------------------------------

def check_model_selection(report, project):
    report_path = project / "题目分析报告.md"
    text = read_text(report_path)
    sec_model = find_section(text, "2. Model Selection") or find_section(text, "二、模型选择") or text
    chosen = sorted(set(match_keywords(sec_model, MODEL_KEYWORDS)))
    if not chosen:
        report.add("WARN", "模型选择区未识别到关键词表中的方法名——请写模型/算法的英文全名 + 文献 DOI；"
                           "资源库是速查、不是白名单，文献新方法/自研方法同样可用（只需写清 justification）")
        return
    report.add("PASS", f"识别到所选模型/算法：{'、'.join(chosen[:10])}")

    # 1) 模型 ↔ 题号/题型 交叉核验
    type_text = find_section(text, "1.3 Problem Type") or find_section(text, "1.3 问题类型")
    matched_types = [t for t in TYPE_MODEL_MAP if t.lower() in type_text.lower()]
    if not matched_types:
        report.add("WARN", "1.3 Problem Type 未映射到题号/题型分类，跳过交叉核验（请写明 MCM A–F 或题型）")
    else:
        rec = set()
        for t in matched_types:
            rec.update(TYPE_MODEL_MAP[t])
        overlap = [c for c in chosen
                   if any(c.lower() in r.lower() or r.lower() in c.lower() for r in rec)]
        if overlap:
            report.add("PASS", f"所选模型与题型（{'、'.join(matched_types)}）推荐算法匹配：{'、'.join(overlap[:8])}")
        else:
            report.add("WARN", f"所选模型 {'、'.join(chosen[:6])} 不在该题型推荐表中——推荐表是速查、不是白名单；"
                               "以本题数据/机理/约束 + 文献依据为准（人工复核）")

    # 2) 模型在算法资源库中存在性
    in_lib, not_in_lib = [], []
    if ASSETS_DIR.exists():
        lib_text = "\n".join(read_text(a) for a in sorted(ASSETS_DIR.glob("0*.md"))).lower()
    else:
        lib_text = ""
    for c in chosen:
        (in_lib if has_keyword(lib_text, c) else not_in_lib).append(c)
    if in_lib:
        report.add("PASS", f"所选模型在算法资源库中：{'、'.join(in_lib[:8])}")
    if not_in_lib:
        report.add("WARN", f"所选模型不在资源库速查表（允许：文献方法/自研扩展；须写英文全名 + 文献 DOI + Justification）：{'、'.join(not_in_lib[:6])}")

    # 3) Justification（美赛核心）
    just = find_section(text, "2.1 Justification of Model Choice")
    if not just:
        just = find_section(text, "2.1 模型选择依据")
    if len(just.strip()) > 10:
        report.add("PASS", "2.1 Justification of Model Choice 已有实质内容")
    else:
        report.add("FAIL", "2.1 Justification of Model Choice 缺失——美赛要求说明「为什么选这个模型」")

    # 4) 适用性分析
    fit = (find_section(text, "2.4 Applicability Analysis")
           or find_section(text, "2.4 模型适用性分析")).strip()
    if len(fit) > 10:
        report.add("PASS", "2.4 Applicability Analysis 已有实质内容")
    else:
        report.add("FAIL", "2.4 Applicability Analysis 缺失或只有占位符")

    # 5) 参考文献信息
    ref = (find_section(text, "2.3 References") or find_section(text, "2.3 参考文献信息")).strip()
    if len(ref) > 5:
        report.add("PASS", "2.3 References 已记录")
    else:
        report.add("WARN", "2.3 References 为空——需记录所选模型的英文文献（含 DOI）")

    # 6) Validation Plan（美赛三项检验：error / sensitivity / stability 缺一不可）
    val = (find_section(text, "5. Validation Plan") or find_section(text, "五、检验计划")).strip().lower()
    groups = [("error/误差", ("error", "误差")),
              ("sensitivity/灵敏度", ("sensitivity", "灵敏度")),
              ("stability/稳定性", ("stability", "稳定性"))]
    missed = [name for name, kws in groups if not any(has_keyword(val, k) for k in kws)]
    if not missed:
        if not re.search(r"\d", val):
            report.add("WARN", "5. Validation Plan 三类检验齐全，但未给出任何数值指标——"
                               "建议写明检验的量化判据（阈值/误差范围）")
        else:
            report.add("PASS", "5. Validation Plan 已覆盖 error / sensitivity / stability 三件套")
    else:
        report.add("FAIL", f"5. Validation Plan 缺少：{'、'.join(missed)}"
                           "——美赛三项检验缺一不可（各写一段并给出判据）")


# ---------------------------------------------------------------------------
# 阶段1：建模分析
# ---------------------------------------------------------------------------

def check_modeling(report, project):
    report_path = project / "题目分析报告.md"
    if not report_path.exists():
        report.add("FAIL", "缺少 题目分析报告.md —— 建模手未完成必产出物")
    else:
        text = read_text(report_path)
        missing = [aliases[0] for aliases in REPORT_SECTIONS if not has_any(text, aliases)]
        if missing:
            report.add("FAIL", f"题目分析报告缺少必需章节：{'、'.join(missing)}")
        else:
            report.add("PASS", "题目分析报告包含全部必需章节")
        if not re.search(r"MCM|ICM", text, flags=re.I):
            report.add("WARN", "分析文档开头未标注 MCM/ICM（含题号与控制号位）——请按模板注明")
        if re.search(r"narrative\s+spine|叙事主线|one[- ]sentence argument|一句话论证", text, flags=re.I):
            report.add("PASS", "题目分析报告含 Narrative Spine（一句话论证 / headline strength / claim–evidence 表）")
        else:
            report.add("WARN", "题目分析报告未含 §8 Narrative Spine（一句话论证 / headline strength / "
                               "Claim–Evidence–Boundary 表）——论文手将缺少叙事主线，"
                               "见 references/论文叙事/论文叙事方法论.md §2")
        has_tiers = bool(re.search(r"三档方案|Plan Options", text, flags=re.I) or
                         all(k in text for k in ("保守", "中庸", "创新")))
        if has_tiers:
            report.add("PASS", "题目分析报告含三档方案（创新 / 中庸 / 保守）")
            if re.search(r"Selected\s*[:：]|已选\s*[:：]|选定\s*[:：]|用户确认\s*[:：]", text, flags=re.I):
                report.add("PASS", "三档方案记录了用户选择（Selected）")
            else:
                report.add("WARN", "三档方案未记录用户选择（Selected / 理由）——停问用户选一档；未回复默认中庸")
        else:
            report.add("WARN", "题目分析报告未含 §2.5 三档方案（创新 / 中庸 / 保守）+ 用户选择——"
                               "建模阶段应先做文献/算法/模型搜集并给三档方案（见 references/roles/建模手说明.md 第二步）")

    term_path = project / "术语表格.md"
    if not term_path.exists():
        report.add("FAIL", "缺少 术语表格.md —— 建模手未完成必产出物")
    else:
        ttext = read_text(term_path)
        missing = [aliases[0] for aliases in TERM_SECTIONS if not has_any(ttext, aliases)]
        if missing:
            report.add("FAIL", f"术语表格缺少必需章节：{'、'.join(missing)}")
        else:
            report.add("PASS", "术语表格包含全部必需章节")
        # 术语以英文为准 + 单位列
        sym = find_section(ttext, "2. Mathematical Symbols") or find_section(ttext, "二、数学符号术语")
        if sym and not re.search(r"[Uu]nit", sym):
            report.add("WARN", "术语表符号区缺少 Unit（单位）列——美赛要求所有有量纲的量给出单位")
        cjk = len(CJK_RE.findall(ttext))
        if cjk > 300:
            report.add("WARN", f"术语表中中文字符较多（{cjk}）——术语应以英文为准，中文仅作备注")

    check_data_files(report, project)
    check_data_provenance(report, project)
    if report_path.exists():
        check_model_selection(report, project)


# ---------------------------------------------------------------------------
# 阶段2：代码实现
# ---------------------------------------------------------------------------

def check_programming(report, project):
    check_figure_plan(report, project)
    results_dir = project / "results"
    if not results_dir.exists():
        report.add("FAIL", "缺少 results/ 目录")
    else:
        csvs = sorted(results_dir.glob("*.csv"))
        if not csvs:
            report.add("FAIL", "results/ 下没有 *.csv 结果文件")
        for f in csvs:
            header, body = read_csv_rows(f)
            if header is None:
                report.add("FAIL", f"结果文件 {f.name} 无法解析")
                continue
            if not body:
                report.add("FAIL", f"结果文件 {f.name} 为空")
                continue
            numeric, bad = 0, 0
            for r in body:
                for v in r:
                    s = (v or "").strip().replace(",", "")
                    if not s:
                        continue
                    try:
                        fv = float(s)
                    except ValueError:
                        continue
                    numeric += 1
                    if fv != fv or fv in (float("inf"), float("-inf")):
                        bad += 1
            if bad:
                report.add("FAIL", f"结果文件 {f.name} 含 NaN/Inf 值 {bad} 个")
            elif numeric == 0:
                report.add("WARN", f"结果文件 {f.name} 未检测到数值（全为文本列？）")
            else:
                report.add("PASS", f"结果文件 {f.name} 可解析：{len(body)} 行，数值 {numeric} 个")

    # 每个求解脚本应有对应结果（美赛命名：qN_solve.py）
    scripts = sorted(project.glob("q*_solve.py"))
    legacy_scripts = sorted(project.glob("问题*_求解.py"))
    if legacy_scripts:
        report.add("WARN", f"检测到国赛旧命名脚本 {[p.name for p in legacy_scripts]}"
                           "——美赛交付链路统一用 qN_solve.py，请改名并同步 results/ 前缀")
        scripts += legacy_scripts
    if not scripts:
        report.add("WARN", "未找到求解脚本（q1_solve.py / q2_solve.py …）")
    for py in scripts:
        stem = re.sub(r"_solve$", "", py.stem)
        matched = list(results_dir.glob(f"{stem}*")) if results_dir.exists() else []
        if matched:
            report.add("PASS", f"{py.name} → 有对应结果文件")
        else:
            report.add("WARN", f"{py.name} 未找到对应结果文件（需在 results/ 中输出）")

    figures_dir = project / "figures"
    if not figures_dir.exists():
        report.add("FAIL", "缺少 figures/ 目录")
    else:
        pngs = sorted(figures_dir.glob("*.png"))
        if not pngs:
            report.add("FAIL", "figures/ 下没有 PNG 图表（每问至少 1 张）")
        else:
            report.add("PASS", f"figures/ 含 {len(pngs)} 张 PNG 图表")
            if len(pngs) < 3:
                report.add("WARN", "图表数量偏少（<3）——请确认覆盖各子问题 + 误差/灵敏度/稳定性三张检验图")
            # 按分隔符切成词元再比对，避免 "error" 命中 "terror" 之类的子串误报
            name_tokens = set(re.split(r"[^a-z0-9]+", " ".join(p.name.lower() for p in pngs)))
            if not name_tokens & {"error", "residual", "rmse", "mae", "mape"}:
                report.add("WARN", "figures/ 中未发现误差类图（error / residual / rmse）")
            if not name_tokens & {"sensitivity", "sensibility"}:
                report.add("WARN", "figures/ 中未发现灵敏度图（sensitivity）")
            if not name_tokens & {"stability", "stable", "seed"}:
                report.add("WARN", "figures/ 中未发现稳定性图（stability / seed）")

    if not (project / "README.md").exists():
        report.add("FAIL", "缺少 README.md（编程手须写明运行方式、参数与随机种子）")
    else:
        rtext = read_text(project / "README.md").lower()
        report.add("PASS", "README.md 存在")
        if "seed" not in rtext:
            report.add("WARN", "README.md 未说明随机种子——美赛要求结果可复现")


def rerun_scripts(report, project):
    """可选(--rerun)：重跑求解脚本，验证可复现性（退出码=0 视为通过）。"""
    scripts = sorted(project.glob("q*_solve.py")) + sorted(project.glob("问题*_求解.py"))
    if not scripts:
        report.add("WARN", "--rerun：未找到求解脚本，跳过重跑")
        return
    legacy = [p for p in scripts if "问题" in p.name]
    if legacy:
        report.add("WARN", f"--rerun：发现国赛旧命名 {[p.name for p in legacy]}，建议改名 qN_solve.py")
    for py in scripts:
        try:
            proc = subprocess.run(
                [sys.executable, str(py)], cwd=str(project),
                timeout=300, capture_output=True, text=True)
            if proc.returncode == 0:
                report.add("PASS", f"--rerun：{py.name} 可运行（退出码 0）")
            else:
                report.add("FAIL", f"--rerun：{py.name} 运行失败（退出码 {proc.returncode}）\n"
                                   f"        stderr 前 3 行：{proc.stderr.strip().splitlines()[:3]}")
        except subprocess.TimeoutExpired:
            report.add("WARN", f"--rerun：{py.name} 运行超时（300s），跳过")
        except Exception as e:
            report.add("WARN", f"--rerun：{py.name} 无法运行：{e}")


# ---------------------------------------------------------------------------
# 阶段3：论文终稿
# ---------------------------------------------------------------------------

def strip_code_and_math(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    text = re.sub(r"\$[^$]*\$", " ", text)
    return text


def check_paper(report, project):
    paper = project / "paper.md"
    if not paper.exists():
        legacy = project / "论文.md"
        if legacy.exists():
            paper = legacy
            report.add("WARN", "检测到旧命名 论文.md，美赛请统一使用 paper.md")
        else:
            report.add("FAIL", "缺少 paper.md（美赛论文产物）")
            return
    text = read_text(paper)
    clean = strip_code_and_math(text)

    # ---- 1) 必写要素（标题级判定，杜绝子串假 PASS）----
    titles = list(heading_titles(clean))
    missing, weak = [], []
    for name, hpat, wpat in PAPER_REQUIRED:
        if any(re.search(p, t, flags=re.I) for t in titles for p in hpat):
            continue
        if any(re.search(p, clean, flags=re.I) for p in wpat):
            weak.append(name)
        else:
            missing.append(name)
    if missing:
        report.add("FAIL", f"论文缺少美赛必写章节/要素：{'、'.join(missing)}（既无对应标题，正文也未提及）")
    elif weak:
        report.add("WARN", f"以下要素未见独立章节，仅在正文中被提及：{'、'.join(weak)}"
                           "——请确认已实质覆盖（官方不规定章节名，但内容不可缺）")
    else:
        report.add("PASS", "论文以独立章节形式覆盖全部美赛必写要素（Summary / Assumptions+Justification / "
                           "Notation / Model / Results / Sensitivity / Strengths & Weaknesses / References）")

    # ---- 2) Summary Sheet ----
    # 精确匹配 Summary / Summary Sheet 标题，避免命中 "Executive Summary"、
    # "Summary statistics" 等更早的同名小节（P2-11）
    summary = find_heading_section(clean, r"summary(\s+sheet)?") or ""
    summary = re.split(r"\n#+\s", summary)[0]
    words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", summary))
    if words == 0:
        report.add("FAIL", "未找到 Summary / Summary Sheet 章节内容（官方要求它是提交的第 1 页）")
    else:
        if 350 <= words <= 600:
            report.add("PASS", f"Summary 篇幅约 {words} 词（目标区间 350–600 词）")
        elif words < 200:
            report.add("WARN", f"Summary 仅约 {words} 词，信息量明显不足（建议 350–600 词）")
        elif words < 350:
            report.add("WARN", f"Summary 约 {words} 词，略短于 350–600 词目标区间（可补足每问结论与关键数值）")
        elif words <= 650:
            report.add("WARN", f"Summary 约 {words} 词，已超过 600 词目标上限（务必排版后确认 ≤1 页）")
        else:
            report.add("WARN", f"Summary 约 {words} 词，大概率超过一页（务必排版后确认 ≤1 页）")
        nums = re.findall(r"\d+(?:\.\d+)?", summary)
        if len(nums) >= 3:
            report.add("PASS", f"Summary 含 {len(nums)} 处数值结果")
        else:
            report.add("FAIL", f"Summary 中数值偏少（{len(nums)} 处）——每问必须给出量化结果"
                               "（本 skill 质量门槛，非 COMAP 硬性规定）")
        if re.search(r"Keywords?\s*:", clean, flags=re.I):
            report.add("PASS", "Summary 含 Keywords")
        else:
            report.add("WARN", "未发现 Keywords 行（建议 3–6 个，与正文术语一致）")

    # ---- 2b) 数据来源与 Our Work 总体框架图 ----
    if re.search(r"data\s+(sources?|preparation|availability)|数据来源", clean, flags=re.I):
        report.add("PASS", "论文含 Data Sources / Data Preparation 段落")
    else:
        report.add("WARN", "未发现 Data Sources 段落——外部数据/题目附件必须在正文引用来源")
    if re.search(r"\bFigure\s*1\b", clean, flags=re.I) and re.search(
        r"our\s+work|framework|overview|overall", clean, flags=re.I
    ):
        report.add("PASS", "论文引用 Figure 1 / Our Work 总体框架图")
    else:
        report.add("WARN", "未发现 Figure 1 / Our Work 总体框架图——建议在 Introduction 放整篇工作框架图")

    # ---- 3) 参考文献 ----
    ref_sec = (find_heading_section(clean, r"references?|bibliography|works cited")
               or find_section(clean, "References") or find_section(clean, "Reference") or "")
    ref_count = len(re.findall(r"^\s*(?:\[\d+\]|\d+\.\s|[-•]\s)", ref_sec, flags=re.M))
    if ref_count == 0:
        ref_count = len([l for l in ref_sec.splitlines()
                         if re.search(r"(19|20)\d{2}", l) and len(l.strip()) > 20])
    if ref_count >= 5:
        report.add("PASS", f"References {ref_count} 条（≥5）")
    else:
        report.add("FAIL", f"References {ref_count} 条（需 ≥5——本 skill 质量门槛，"
                           "COMAP 只要求所有外部来源含 AI 均须列出）")

    ai_tools = ["ChatGPT", "GPT-4", "OpenAI", "Claude", "Anthropic", "Gemini", "Copilot",
                "Codex", "DeepSeek", "DeepL", "Grammarly", "Qwen", "Llama", "Trae",
                "Grok", "Kimi", "Doubao", "豆包", "Ernie", "Wenxin", "GLM", "Zhipu",
                "Windsurf", "Cursor", "Perplexity"]
    if any(t.lower() in ref_sec.lower() for t in ai_tools):
        report.add("PASS", "References 已列出 AI 工具条目（COMAP 要求）")
    else:
        log = project / "ai_usage_log.md"
        if log.exists() and log.stat().st_size > 50:
            report.add("FAIL", "存在 AI 使用留痕，但 References 未列出 AI 工具——违反 COMAP 引用要求")
        else:
            report.add("WARN", "References 未列出 AI 工具条目（若未使用 AI 可忽略）")

    # ---- 4) 英文合规 ----
    cjk = len(CJK_RE.findall(clean))
    if cjk > 200:
        report.add("FAIL", f"论文中残留 {cjk} 个中文字符——美赛论文必须全英文（请删除模板中的中文写作提示）")
    elif cjk > 0:
        report.add("WARN", f"论文中残留 {cjk} 个中文字符——请确认是否已清除（含图题、表题、注释）")
    else:
        report.add("PASS", "论文无中文字符残留")
    cjkp = len(CJK_PUNCT_RE.findall(clean))
    if cjkp:
        report.add("WARN", f"论文中出现 {cjkp} 个中文标点（，。：；（）等）——需改为英文半角标点")
    else:
        report.add("PASS", "未发现中文标点")

    # ---- 5) 官方硬约束 ----
    if HEADER_RE.search(text):
        report.add("PASS", "论文含 `Team # <控制号>` 页眉串")
    else:
        report.add("WARN", "未发现 `Team # <控制号>` 页眉串——排版时每页必须带控制号与页码")
    # 排除 References / Bibliography / Works Cited（引用机构名不算身份泄露）
    drop = ref_sec
    for alt in (r"bibliography", r"works cited"):
        sec = find_heading_section(clean, alt)
        if sec:
            drop += "\n" + sec
    body_no_ref = re.sub(re.escape(drop), " ", clean) if drop.strip() else clean
    ident = [w for w in IDENTITY_WORDS if w.lower() in body_no_ref.lower()]
    if ident:
        report.add("WARN", f"正文（不含 References）出现可能的身份信息字样：{'、'.join(ident[:5])}"
                           "——美赛任何页面不得出现队员/指导教师/学校")
    else:
        report.add("PASS", "正文未发现身份信息字样")

    # ---- 6) 页数估算 ----
    n_words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", clean))
    n_figs = len(re.findall(r"!\[[^\]]*\]\(", text))
    n_tables = len(re.findall(r"^\s*\|.*\|\s*$", clean, flags=re.M)) // 4
    est = n_words / 480.0 + n_figs * 0.35 + n_tables * 0.2
    if est > 30:
        report.add("FAIL", f"页数估算约 {est:.1f} 页（按 480 词/页 + 图 0.35 页估算），远超 25 页上限——必须删减")
    elif est > 25:
        report.add("WARN", f"页数估算约 {est:.1f} 页，可能超过 25 页——排版后务必复核（优先砍附录）")
    else:
        report.add("PASS", f"页数估算约 {est:.1f} 页（≤25）")

    # ---- 7) 反 AI 味（英文）----
    low = clean.lower()
    hits = {w: len(re.findall(rf"\b{re.escape(w)}\b", low)) for w in AI_TELLS}
    hits = {k: v for k, v in hits.items() if v}
    total_ai = sum(hits.values())
    if total_ai == 0:
        report.add("PASS", "未发现英文 AI 高频词")
    elif total_ai <= 6:
        report.add("WARN", f"英文 AI 高频词 {total_ai} 处：{list(hits)[:6]}——建议替换")
    else:
        report.add("WARN", f"英文 AI 高频词 {total_ai} 处（偏多）：{sorted(hits, key=hits.get, reverse=True)[:8]}——需重写相关段落")
    seq = sum(len(re.findall(p, clean)) for p in SEQ_TELLS)
    if seq > 2:
        report.add("WARN", f"Firstly/Secondly/Thirdly/Finally 出现 {seq} 次（>2），存在 AI 味风险")
    else:
        report.add("PASS", f"Firstly/Secondly/Finally 出现 {seq} 次（≤2）")
    rev = sum(len(re.findall(p, clean, flags=re.I)) for p in REVERSAL_TELLS)
    if rev > 2:
        report.add("WARN", f"翻案句 / 伪对仗 / 分层话术（not X but Y 等）出现 {rev} 次（>2）——"
                           "保留 ≤1–2 次并给证据（references/roles/论文手说明.md §九）")
    else:
        report.add("PASS", f"翻案句 / 伪对仗出现 {rev} 次（≤2）")

    # ---- 7b) 防御性写作（自弱表达）----
    def_hits = {}
    for pat in DEFENSIVE_TELLS:
        n = len(re.findall(pat, clean, flags=re.I))
        if n:
            def_hits[pat] = n
    total_def = sum(def_hits.values())
    if total_def == 0:
        report.add("PASS", "未发现防御性自弱表达（unfortunately / merely / fails to / we could not 等）")
    else:
        report.add("WARN", f"防御性写作线索 {total_def} 处：{list(def_hits)[:6]}"
                           "——按 references/论文叙事/反防御写作.md 改为边界表述或删去")

    # ---- 7c) 实验报告腔：过程流水账 ----
    rep_hits = {}
    for pat in REPORT_TELLS:
        n = len(re.findall(pat, clean, flags=re.I))
        if n:
            rep_hits[pat] = n
    total_rep = sum(rep_hits.values())
    if total_rep == 0:
        report.add("PASS", "未发现过程流水账式叙述（we first ... then ...）")
    elif total_rep <= 3:
        report.add("WARN", f"过程流水账线索 {total_rep} 处：{list(rep_hits)[:6]}"
                           "——检查是否按时间顺序叙述（references/论文叙事/去报告化.md）")
    else:
        report.add("WARN", f"过程流水账线索 {total_rep} 处（偏多）："
                           f"{sorted(rep_hits, key=rep_hits.get, reverse=True)[:6]}"
                           "——Results 应按 claim 组织，不按实验时间顺序")

    # ---- 7d) 图先行段落（claim-first 检查）----
    paras = [p.strip() for p in re.split(r"\n\s*\n", clean) if p.strip()]
    fig_first = [p for p in paras if FIGURE_FIRST_RE.search(p)]
    if len(fig_first) >= 3:
        report.add("WARN", f"{len(fig_first)} 个段落以 'As shown in Figure/Table' 开头——"
                           "应改为 claim-first 的主题句，图号放句中或句末")
    else:
        report.add("PASS", f"图先行段落 {len(fig_first)} 个（<3）")

    # ---- 8) 图表引用完整性 ----
    figures_dir = project / "figures"
    img_refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    missing_img = [f for f in img_refs if not (project / f).exists()]
    if missing_img:
        report.add("FAIL", f"论文引用的图片文件不存在：{missing_img}")
    else:
        report.add("PASS", f"论文引用的 {len(img_refs)} 张图片文件均存在")
    if figures_dir.exists():
        # 孤儿图判定：figures/ 文件名集合 − 论文 ![](path) 链接的 basename 集合
        # （旧实现拿正文 Figure 编号与文件名做子串匹配，既漏报又误报，已重写）
        exist = {p.name for p in figures_dir.iterdir() if p.is_file()}
        referenced = {Path(u).name for u in img_refs}
        orphan = sorted(exist - referenced)
        if orphan:
            report.add("WARN", f"figures/ 中 {len(orphan)} 个文件未被论文以图片链接引用"
                               f"（确认为孤儿图则删除，否则补插正文）：{orphan[:6]}")
        elif exist:
            report.add("PASS", f"figures/ 中 {len(exist)} 个文件均已在正文以 ![](...) 引用")
    else:
        report.add("WARN", "未找到 figures/ 目录或为空")

    # ---- 9) 数值可追溯 ----
    nums = set(re.findall(r"\d+(?:\.\d+)?%?", clean))
    data_nums = {n for n in nums if "." in n or n.endswith("%")
                 or len(n.rstrip("%").replace(".", "")) >= 3}
    data_nums = {n for n in data_nums
                 if not re.fullmatch(r"(?:19|20)\d{2}", n.rstrip("%"))
                 and not re.fullmatch(r"[1-9]\.\d", n)}
    pool_text = ""
    for d in [project / "results", project / "data"]:
        if d.exists():
            pool_text += "\n".join(read_text(p) for p in d.iterdir() if p.is_file())
    untrace = [n for n in sorted(data_nums)
               if n not in pool_text and n.rstrip("%") not in pool_text]
    if untrace:
        report.add("WARN", f"论文中 {len(untrace)} 个数据型数值在 results/ 与 data/ 中找不到（需人工核验）：{untrace[:8]}")
    else:
        report.add("PASS", "论文中数据型数值均可在 results/ 或 data/ 中找到")

    # ---- 10) 符号一致性 ----
    term_path = project / "术语表格.md"
    if term_path.exists():
        ttext = read_text(term_path)
        sym_sec = (find_section(ttext, "2. Mathematical Symbols")
                   or find_section(ttext, "二、数学符号术语"))
        cells = [m.strip("| ").strip() for m in re.findall(r"^\s*\|?([^|]+?)\s*\|", sym_sec, flags=re.M)]
        header_tokens = {"symbol", "symbols", "meaning", "unit", "definition", "notation",
                         "term", "name", "note", "abbr", "符号", "变量", "含义", "单位", "定义"}
        symbols = [s for s in cells
                   if s and not re.fullmatch(r"[-:|=]+", s)
                   and s.strip().lower() not in header_tokens
                   and re.search(r"[A-Za-z0-9\\$一-鿿]", s)]
        # 符号必须在"未剥离数学公式"的原文上比对（clean 已把 $...$ 删光），
        # 并归一化 $、{、}、\、空白与大小写，使 $x_i$ / $x_{i}$ / x_i 视为同一符号
        paper_norm = norm_symbol(text)
        unused = [s for s in symbols if norm_symbol(s) and norm_symbol(s) not in paper_norm]
        if unused:
            report.add("WARN", f"术语表中 {len(unused)} 个符号未在论文中出现（可能未用到或书写不一致）：{unused[:6]}")

    # ---- 11) 模型一致性 ----
    analysis_path = project / "题目分析报告.md"
    if analysis_path.exists():
        analysis_text = read_text(analysis_path)
        paper_models = match_keywords(text, MODEL_KEYWORDS)
        new_models = [m for m in paper_models if not has_keyword(analysis_text, m)]
        if new_models:
            report.add("WARN", f"论文中出现但建模阶段未记录的模型：{new_models[:6]}（需回补 Justification）")


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="MCM/ICM 阶段门禁自动检查")
    parser.add_argument("--stage", choices=["modeling", "programming", "paper"],
                        required=True, help="审查阶段")
    parser.add_argument("--project", default=".",
                        help="项目目录（含 题目分析报告.md / data / results / paper.md 等）")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出")
    parser.add_argument("--rerun", action="store_true",
                        help="重跑求解脚本验证可运行性（仅 programming 阶段有意义）")
    args = parser.parse_args()

    project = Path(args.project)
    if not project.exists():
        print(f"[FAIL] 项目目录不存在：{args.project}")
        sys.exit(1)

    report = CheckReport()
    if args.stage == "modeling":
        check_modeling(report, project)
    elif args.stage == "programming":
        check_programming(report, project)
        if args.rerun:
            rerun_scripts(report, project)
    else:
        check_paper(report, project)
    report.emit(args.json)


if __name__ == "__main__":
    main()
