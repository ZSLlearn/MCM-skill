#!/usr/bin/env python3
"""可复用的绘图常量与工具函数。

从原 plot_style.py 提取，供 tools/figure/ 下各脚本和外部代码共用。
布局审计和导出功能由 visual_qa.py 和 export_figure.py 替代。
"""

from __future__ import annotations

import warnings
from pathlib import Path
from typing import Sequence


# ---------------------------------------------------------------------------
# SKILL_ROOT 定位
# ---------------------------------------------------------------------------

def _is_math_modeling_skill_root(path: Path) -> bool:
    """识别本 skill 根目录（两种布局都认）。

    MCM-skill 布局：根目录有 SKILL.md 且 scripts/plot_style.py；
    上游布局：根目录另有 VERSION，且 plot_style.py 在
    references/roles/编程手/scripts/ 下。
    """
    if not (path / "SKILL.md").is_file():
        return False
    if (path / "scripts" / "plot_style.py").is_file():
        return True
    return (path / "VERSION").is_file() and (
        path / "references" / "roles" / "编程手" / "scripts" / "plot_style.py"
    ).is_file()


def _find_skill_root(path: Path) -> Path | None:
    directory = path.resolve().parent
    return next(
        (candidate for candidate in (directory, *directory.parents)
         if _is_math_modeling_skill_root(candidate)),
        None,
    )


SKILL_ROOT = _find_skill_root(Path(__file__))

# ---------------------------------------------------------------------------
# 色盲安全配色（以色觉可达性为先，颜色名称表达用途而不是绑定具体模型）
# ---------------------------------------------------------------------------

PALETTE = {
    "primary": "#0072B2",
    "secondary": "#E69F00",
    "positive": "#009E73",
    "contrast": "#D55E00",
    "accent": "#CC79A7",
    "sky": "#56B4E9",
    "neutral": "#6B7280",
    "dark": "#222222",
}

COLOR_SEQUENCE = tuple(PALETTE[name] for name in (
    "primary",
    "secondary",
    "positive",
    "contrast",
    "accent",
    "sky",
    "neutral",
))

# ---------------------------------------------------------------------------
# 语义角色层 + 配色组层
# ---------------------------------------------------------------------------
# 角色语义固定（proposed 永远是本文方法），具体 hex 由当前 palette pack 决定。
# 一篇论文锁定一个 pack；不要每张图换组。详细规则见 semantic_colors.md。

REQUIRED_SEMANTIC_ROLES = (
    "proposed", "comparison", "improvement", "degradation",
    "baseline", "highlight", "input",
)

PALETTE_PACKS: dict[str, dict[str, str]] = {
    # 美赛默认：Okabe-Ito 系，色盲安全，信息角色清晰。
    "mcm": {
        "proposed": "#0072B2",
        "comparison": "#E69F00",
        "improvement": "#009E73",
        "degradation": "#D55E00",
        "baseline": "#6B7280",
        "highlight": "#CC79A7",
        "input": "#56B4E9",
        "text": "#222222",
        "background": "#FFFFFF",
        "neutral_light": "#E5E7EB",
    },
    "nature": {
        "proposed": "#0F6BBD",
        "comparison": "#F26F21",
        "improvement": "#009E73",
        "degradation": "#D55E00",
        "baseline": "#6B7280",
        "highlight": "#083C5F",
        "input": "#9ECAE1",
        "text": "#222222",
        "background": "#FFFFFF",
        "neutral_light": "#E5E7EB",
    },
    "science": {
        "proposed": "#E41937",
        "comparison": "#2F6EB5",
        "improvement": "#008B45",
        "degradation": "#A31A30",
        "baseline": "#6B7280",
        "highlight": "#8F8F8F",
        "input": "#8FC1E1",
        "text": "#222222",
        "background": "#FFFFFF",
        "neutral_light": "#E5E7EB",
    },
    "cell": {
        "proposed": "#1E8449",
        "comparison": "#8E44AD",
        "improvement": "#186138",
        "degradation": "#B85450",
        "baseline": "#6B7280",
        "highlight": "#566573",
        "input": "#82E0AA",
        "text": "#222222",
        "background": "#FFFFFF",
        "neutral_light": "#E5E7EB",
    },
    "ieee": {
        "proposed": "#0072BD",
        "comparison": "#D95319",
        "improvement": "#77AC30",
        "degradation": "#A2142F",
        "baseline": "#6B7280",
        "highlight": "#7E2F8E",
        "input": "#4DBEEE",
        "text": "#222222",
        "background": "#FFFFFF",
        "neutral_light": "#E5E7EB",
    },
    "okabe-ito": {
        "proposed": "#0072B2",
        "comparison": "#E69F00",
        "improvement": "#009E73",
        "degradation": "#D55E00",
        "baseline": "#999999",
        "highlight": "#CC79A7",
        "input": "#56B4E9",
        "text": "#222222",
        "background": "#FFFFFF",
        "neutral_light": "#E5E7EB",
    },
    "wong": {
        "proposed": "#0077BB",
        "comparison": "#EE7733",
        "improvement": "#009988",
        "degradation": "#CC3311",
        "baseline": "#BBBBBB",
        "highlight": "#FFB000",
        "input": "#33BBEE",
        "text": "#222222",
        "background": "#FFFFFF",
        "neutral_light": "#E5E7EB",
    },
    "general": {
        "proposed": "#1f77b4",
        "comparison": "#ff7f0e",
        "improvement": "#2ca02c",
        "degradation": "#d62728",
        "baseline": "#7f7f7f",
        "highlight": "#9467bd",
        "input": "#17becf",
        "text": "#222222",
        "background": "#FFFFFF",
        "neutral_light": "#E5E7EB",
    },
}

ACTIVE_PALETTE = "mcm"


def _validate_pack(pack: dict[str, str]) -> dict[str, str]:
    missing = [role for role in REQUIRED_SEMANTIC_ROLES if role not in pack]
    if missing:
        raise ValueError(f"配色组缺少角色: {missing}")
    checked = dict(pack)
    checked.setdefault("text", "#222222")
    checked.setdefault("background", "#FFFFFF")
    checked.setdefault("neutral_light", "#E5E7EB")
    for role, value in checked.items():
        if not isinstance(value, str) or not value.startswith("#") or len(value) != 7:
            raise ValueError(f"角色 {role} 的颜色必须是 #RRGGBB: {value!r}")
    return checked


def use_palette(palette: str | dict[str, str], *, name: str | None = None) -> dict[str, str]:
    """切换/注册配色组。

    - ``use_palette("nature")``：切换内置组；
    - ``use_palette({...}, name="my_team")``：注册自定义角色映射并切换。
    """
    global ACTIVE_PALETTE
    if isinstance(palette, str):
        if palette not in PALETTE_PACKS:
            raise ValueError(f"未知配色组: {palette!r}; 可选 {sorted(PALETTE_PACKS)}")
        ACTIVE_PALETTE = palette
        return PALETTE_PACKS[palette]
    key = name or "custom"
    PALETTE_PACKS[key] = _validate_pack(palette)
    ACTIVE_PALETTE = key
    return PALETTE_PACKS[key]


def active_palette_name() -> str:
    return ACTIVE_PALETTE


def active_sequence() -> tuple[str, ...]:
    pack = PALETTE_PACKS[ACTIVE_PALETTE]
    return tuple(pack[role] for role in (
        "proposed", "comparison", "input", "highlight", "baseline",
    ))


# 向后兼容：默认 mcm 包；semantic_color() 实际跟随 ACTIVE_PALETTE。
SEMANTIC_COLORS = PALETTE_PACKS["mcm"]
SEMANTIC_SEQUENCE = active_sequence()


def semantic_color(role: str) -> str:
    """按当前配色组的语义角色取色；未知角色直接报错。"""
    pack = PALETTE_PACKS[ACTIVE_PALETTE]
    try:
        return pack[role]
    except KeyError as exc:
        raise ValueError(
            f"当前配色组 {ACTIVE_PALETTE!r} 无角色 {role!r}; 可选 {sorted(pack)}"
        ) from exc

# ---------------------------------------------------------------------------
# 论文栏宽（英寸）
# ---------------------------------------------------------------------------

WIDTHS_IN = {
    "single": 3.5,
    "double": 7.2,
    "report": 6.3,
    "mcm": 5.9,      # 美赛正文版心（Letter + 1 in 页边距）
    "cumcm": 5.9,    # 旧名兼容，指向同一宽度
}

# ---------------------------------------------------------------------------
# 字体选择
# ---------------------------------------------------------------------------

_CJK_SANS = (
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "Microsoft YaHei",
    "SimHei",
    "PingFang SC",
)


def _available_fonts() -> set[str]:
    from matplotlib import font_manager
    return {item.name for item in font_manager.fontManager.ttflist}


def choose_font(language: str = "zh") -> str:
    """选择可用字体；中文字体缺失时给出警告并安全回退。"""
    if language not in {"zh", "en"}:
        raise ValueError("language 只能是 'zh' 或 'en'")
    available = _available_fonts()
    if language == "zh":
        for name in _CJK_SANS:
            if name in available:
                return name
        warnings.warn(
            "未检测到常用中文字体，已回退到 DejaVu Sans；导出前必须检查中文和特殊符号是否缺字。",
            RuntimeWarning,
            stacklevel=2,
        )
    for name in ("Arial", "Helvetica", "DejaVu Sans"):
        if name in available:
            return name
    return "DejaVu Sans"


# ---------------------------------------------------------------------------
# 尺寸计算
# ---------------------------------------------------------------------------

def figure_size(width: str = "mcm", aspect: float = 0.62) -> tuple[float, float]:
    """按最终使用宽度返回英寸尺寸，避免在论文中二次大幅缩放。"""
    if width not in WIDTHS_IN:
        raise ValueError(f"未知宽度方案: {width}")
    if aspect <= 0:
        raise ValueError("aspect 必须大于 0")
    width_in = WIDTHS_IN[width]
    return width_in, width_in * aspect


# ---------------------------------------------------------------------------
# 子图创建
# ---------------------------------------------------------------------------

def publication_subplots(
    nrows: int = 1,
    ncols: int = 1,
    *,
    width: str = "mcm",
    aspect: float = 0.62,
    width_ratios: Sequence[float] | None = None,
    height_ratios: Sequence[float] | None = None,
    squeeze: bool = True,
    panel_labels: bool | str = "auto",
):
    """按最终尺寸创建子图，并允许显式声明主次面板比例。

    panel_labels 与 scripts/plot_style.py 同口径："auto" = 多面板自动编号、
    单面板不编号（本库硬口径）。
    """
    import matplotlib.pyplot as plt

    if nrows < 1 or ncols < 1:
        raise ValueError("nrows 和 ncols 必须大于 0")
    if width_ratios is not None and len(width_ratios) != ncols:
        raise ValueError("width_ratios 数量必须与 ncols 一致")
    if height_ratios is not None and len(height_ratios) != nrows:
        raise ValueError("height_ratios 数量必须与 nrows 一致")
    gridspec_kw = {}
    if width_ratios is not None:
        gridspec_kw["width_ratios"] = list(width_ratios)
    if height_ratios is not None:
        gridspec_kw["height_ratios"] = list(height_ratios)
    fig, axes = plt.subplots(
        nrows,
        ncols,
        figsize=figure_size(width, aspect),
        layout="constrained",
        gridspec_kw=gridspec_kw or None,
        squeeze=squeeze,
    )
    want_labels = (nrows * ncols > 1) if panel_labels == "auto" else bool(panel_labels)
    if want_labels:
        flat = list(axes.flat) if hasattr(axes, "flat") else [axes]
        add_panel_labels(flat)
    return fig, axes


# ---------------------------------------------------------------------------
# 面板标签
# ---------------------------------------------------------------------------

from collections.abc import Iterable as _Iterable


def add_panel_labels(
    axes: _Iterable,
    labels: Sequence[str] | None = None,
    *,
    x_offset_pt: float = -8.0,
    y_offset_pt: float = 1.0,
) -> None:
    """在各面板左上外侧添加小写粗体编号。"""
    axes_list = list(axes)
    panel_labels = list(labels) if labels is not None else [chr(97 + i) for i in range(len(axes_list))]
    if len(panel_labels) != len(axes_list):
        raise ValueError("labels 数量必须与 axes 数量一致")
    for axis, label in zip(axes_list, panel_labels):
        axis.annotate(
            label,
            xy=(0, 1),
            xycoords="axes fraction",
            xytext=(x_offset_pt, y_offset_pt),
            textcoords="offset points",
            ha="right",
            va="bottom",
            fontsize=8,
            fontweight="bold",
            annotation_clip=False,
        )


# ---------------------------------------------------------------------------
# 路径安全
# ---------------------------------------------------------------------------

def resolve_output_stem(output_stem: str | Path) -> Path:
    """解析导出路径，并禁止把任务产物写回 Skill 目录。"""
    stem = Path(output_stem).expanduser().resolve()
    if stem.suffix.lower() in {".svg", ".png", ".pdf"}:
        stem = stem.with_suffix("")
    if any(
        _is_math_modeling_skill_root(candidate)
        for candidate in (stem.parent, *stem.parent.parents)
    ):
        raise ValueError("图形产物必须写入 PROJECT_ROOT，不能写入 SKILL_ROOT")
    return stem


__all__ = [
    "ACTIVE_PALETTE",
    "COLOR_SEQUENCE",
    "PALETTE",
    "PALETTE_PACKS",
    "REQUIRED_SEMANTIC_ROLES",
    "SEMANTIC_COLORS",
    "SEMANTIC_SEQUENCE",
    "WIDTHS_IN",
    "SKILL_ROOT",
    "active_palette_name",
    "active_sequence",
    "add_panel_labels",
    "choose_font",
    "figure_size",
    "publication_subplots",
    "resolve_output_stem",
    "semantic_color",
    "use_palette",
]
