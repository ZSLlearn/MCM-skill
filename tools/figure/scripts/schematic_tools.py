#!/usr/bin/env python3
"""论文示意图的最小绘制工具（Matplotlib only）。

用于 Our Work 总体框架图、数据管线图、算法架构图、机理/反馈图、决策/政策流程图。
所有颜色走固定语义色（style_constants.SEMANTIC_COLORS），字体/尺寸与数据图一致。

用法::

    import sys
    sys.path.insert(0, "<SKILL_ROOT>/tools/figure/scripts")
    from schematic_tools import new_canvas, box, arrow, save_schematic

    fig, ax = new_canvas()
    box(ax, (1.2, 3.0), "Raw data", role="input", shape="parallelogram")
    box(ax, (3.6, 3.0), "Preprocessing", role="proposed")
    arrow(ax, (1.9, 3.0), (3.0, 3.0))
    save_schematic(fig, "figures/figure1_our_work")

约束：
    - 节点/连线必须来自已确认的模型、数据或代码，不画装饰性模块。
    - 图内文字全英文；术语与论文 `术语表格.md` 一致。
    - 终稿同时导出 SVG（可编辑）与 >=300 DPI PNG。
    - 配色：先 `setup_style(journal=...)` 或 `style_constants.use_palette(...)`，
      再调用本模块的语义角色；不要写死 hex。
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

try:
    from style_constants import SEMANTIC_COLORS, semantic_color
except ImportError:  # 允许作为独立脚本/被复制到项目后使用
    SEMANTIC_COLORS = {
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
    }

    def semantic_color(role: str) -> str:
        try:
            return SEMANTIC_COLORS[role]
        except KeyError as exc:
            raise ValueError(f"未知语义色角色: {role!r}") from exc


def _luminance(hex_color: str) -> float:
    value = hex_color.lstrip("#")
    if len(value) != 6:
        return 0.0
    r, g, b = (int(value[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b


def new_canvas(
    *,
    width_in: float = 5.9,
    height_in: float = 3.2,
    xlim: tuple[float, float] = (0, 10),
    ylim: tuple[float, float] = (0, 6),
):
    """创建一张无坐标轴的示意图画布，尺寸按论文栏宽（美赛约 5.9 in）。"""
    fig, ax = plt.subplots(figsize=(width_in, height_in))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor(SEMANTIC_COLORS["background"])
    return fig, ax


def box(
    ax,
    center: tuple[float, float],
    text: str,
    *,
    width: float = 1.8,
    height: float = 0.7,
    role: str = "proposed",
    shape: str = "round",
    fontsize: float = 8,
    fontcolor: str | None = None,
    edgecolor: str | None = None,
    linewidth: float = 0.9,
    zorder: int = 2,
    **text_kwargs,
):
    """画一个语义化节点。

    shape:
        - ``round`` / ``start_end``: 圆角矩形（起止/通用）
        - ``rect``: 直角矩形（处理/模型）
        - ``diamond``: 菱形（判断/分支）
        - ``parallelogram``: 平行四边形（数据/文件）
        - ``database``: 圆柱（数据库/持久化输出）
    """
    cx, cy = center
    fill = semantic_color(role)
    edge = edgecolor or (SEMANTIC_COLORS["text"] if _luminance(fill) > 0.55 else fill)
    text_color = fontcolor or (
        "white" if _luminance(fill) < 0.52 else SEMANTIC_COLORS["text"]
    )

    if shape in {"round", "start_end"}:
        patch = FancyBboxPatch(
            (cx - width / 2, cy - height / 2),
            width,
            height,
            boxstyle="round,pad=0.02,rounding_size=0.10",
            facecolor=fill,
            edgecolor=edge,
            linewidth=linewidth,
            zorder=zorder,
        )
    elif shape == "rect":
        patch = Rectangle(
            (cx - width / 2, cy - height / 2),
            width,
            height,
            facecolor=fill,
            edgecolor=edge,
            linewidth=linewidth,
            zorder=zorder,
        )
    elif shape == "diamond":
        patch = Polygon(
            [
                (cx, cy + height / 2),
                (cx + width / 2, cy),
                (cx, cy - height / 2),
                (cx - width / 2, cy),
            ],
            closed=True,
            facecolor=fill,
            edgecolor=edge,
            linewidth=linewidth,
            zorder=zorder,
        )
    elif shape == "parallelogram":
        skew = min(width * 0.18, height * 0.45)
        patch = Polygon(
            [
                (cx - width / 2 + skew, cy + height / 2),
                (cx + width / 2, cy + height / 2),
                (cx + width / 2 - skew, cy - height / 2),
                (cx - width / 2, cy - height / 2),
            ],
            closed=True,
            facecolor=fill,
            edgecolor=edge,
            linewidth=linewidth,
            zorder=zorder,
        )
    elif shape == "database":
        # 简化的圆柱：主体矩形 + 上下椭圆
        body = Rectangle(
            (cx - width / 2, cy - height / 2),
            width,
            height,
            facecolor=fill,
            edgecolor="none",
            zorder=zorder,
        )
        top = Ellipse(
            (cx, cy + height / 2),
            width,
            height * 0.28,
            facecolor=fill,
            edgecolor=edge,
            linewidth=linewidth,
            zorder=zorder + 1,
        )
        bottom = Ellipse(
            (cx, cy - height / 2),
            width,
            height * 0.28,
            facecolor=fill,
            edgecolor=edge,
            linewidth=linewidth,
            zorder=zorder,
        )
        ax.add_patch(body)
        ax.add_patch(top)
        ax.add_patch(bottom)
        patch = None
    else:
        raise ValueError(
            f"未知节点形状: {shape!r}；可选 round/rect/diamond/parallelogram/database"
        )

    if patch is not None:
        ax.add_patch(patch)

    ax.text(
        cx,
        cy,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=text_color,
        zorder=zorder + 3,
        wrap=True,
        **text_kwargs,
    )
    return patch


def arrow(
    ax,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    label: str | None = None,
    role: str = "text",
    linewidth: float = 1.0,
    style: str = "-|>",
    connectionstyle: str = "arc3,rad=0",
    fontsize: float = 7,
    zorder: int = 1,
    **kwargs,
):
    """画一条有向连线；label 表示数据流/控制流含义。"""
    color = semantic_color(role)
    patch = FancyArrowPatch(
        start,
        end,
        arrowstyle=style,
        mutation_scale=10,
        linewidth=linewidth,
        color=color,
        connectionstyle=connectionstyle,
        shrinkA=2,
        shrinkB=2,
        zorder=zorder,
        **kwargs,
    )
    ax.add_patch(patch)
    if label:
        mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        ax.text(
            mx,
            my + 0.12,
            label,
            ha="center",
            va="bottom",
            fontsize=fontsize,
            color=SEMANTIC_COLORS["text"],
            zorder=zorder + 2,
        )
    return patch


def row(
    ax,
    items: Iterable[str],
    *,
    y: float,
    x0: float = 0.8,
    gap: float = 2.4,
    width: float = 1.8,
    height: float = 0.7,
    role: str = "proposed",
    shape: str = "round",
    fontsize: float = 8,
    connect: bool = True,
):
    """横向放置一排节点，并可选地用箭头依次连接。"""
    centers: list[tuple[float, float]] = []
    for i, text in enumerate(items):
        center = (x0 + i * gap, y)
        box(
            ax,
            center,
            text,
            width=width,
            height=height,
            role=role,
            shape=shape,
            fontsize=fontsize,
        )
        centers.append(center)
    if connect:
        for left, right in zip(centers, centers[1:]):
            arrow(
                ax,
                (left[0] + width / 2, y),
                (right[0] - width / 2, y),
            )
    return centers


def feedback(
    ax,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    label: str | None = None,
    role: str = "comparison",
    rad: float = 0.35,
    linewidth: float = 1.0,
    fontsize: float = 7,
):
    """画一条反馈回路（默认向上绕行的弧线）。"""
    return arrow(
        ax,
        start,
        end,
        label=label,
        role=role,
        connectionstyle=f"arc3,rad={rad}",
        linewidth=linewidth,
        fontsize=fontsize,
    )


def save_schematic(
    fig,
    stem: str | Path,
    *,
    dpi: int = 300,
    svg: bool = True,
    pad_inches: float = 0.02,
):
    """导出示意图：PNG（>=300 DPI）+ SVG（可编辑文本）。"""
    stem = Path(stem).expanduser()
    if stem.suffix.lower() in {".png", ".svg", ".pdf"}:
        stem = stem.with_suffix("")
    stem.parent.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, str] = {}
    png_path = stem.with_suffix(".png")
    fig.savefig(png_path, dpi=dpi, bbox_inches="tight", pad_inches=pad_inches)
    outputs["png"] = str(png_path)
    if svg:
        svg_path = stem.with_suffix(".svg")
        fig.savefig(svg_path, bbox_inches="tight", pad_inches=pad_inches)
        outputs["svg"] = str(svg_path)
    plt.close(fig)
    return outputs


__all__ = [
    "SEMANTIC_COLORS",
    "arrow",
    "box",
    "feedback",
    "new_canvas",
    "row",
    "save_schematic",
    "semantic_color",
]
