"""桑基图（三段流：来源 → 转化 → 去向）——E/F 题的资源流、碳流、资金流。

单面板；纯 matplotlib（贝塞尔缎带），无 plotly 依赖；
带宽 = 流量，直接标注避免长图例。
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mplconfig"))

import matplotlib as mpl

mpl.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch, Rectangle


@dataclass(frozen=True)
class Node:
    label: str
    value: float
    color: str


SOURCES = [
    Node("Grid power", 46.0, "#0072B2"),
    Node("Natural gas", 31.0, "#E69F00"),
    Node("On-site solar", 23.0, "#009E73"),
]
STAGES = [
    Node("Boilers", 34.0, "#56B4E9"),
    Node("Turbines", 38.0, "#CC79A7"),
    Node("Storage", 17.0, "#D55E00"),
    Node("Direct use", 11.0, "#6B7280"),
]
SINKS = [
    Node("Useful heat & power", 68.0, "#009E73"),
    Node("Losses", 32.0, "#D55E00"),
]

# (from_index, to_index, value)：列 A 用 SOURCES/STAGES，列 B 用 STAGES/SINKS
FLOWS_A = [
    (0, 0, 14.0), (0, 1, 24.0), (0, 3, 8.0),
    (1, 0, 20.0), (1, 1, 8.0), (1, 3, 3.0),
    (2, 1, 6.0), (2, 2, 17.0),
]
# 与 STAGES / SINKS 的节点量守恒：出流之和 = 节点值，入流之和 = 目标节点值
FLOWS_B = [
    (0, 0, 24.0), (0, 1, 10.0),      # Boilers 34
    (1, 0, 26.0), (1, 1, 12.0),      # Turbines 38
    (2, 0, 13.0), (2, 1, 4.0),       # Storage 17
    (3, 0, 5.0), (3, 1, 6.0),        # Direct use 11
]

X_A, X_B, X_C = 0.60, 1.72, 2.84
BAR_W = 0.055
TOTAL_H = 5.4


def configure_matplotlib() -> None:
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "font.size": 9,
            "axes.linewidth": 0.75,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.bottom": False,
            "axes.spines.left": False,
            "legend.frameon": False,
        }
    )


def node_geometry(nodes: list[Node], x: float, gap: float) -> list[dict]:
    """自顶向下排列（索引 0 在最上方）。"""
    total_value = sum(node.value for node in nodes)
    scale = (TOTAL_H - gap * (len(nodes) - 1)) / total_value
    geometry, cursor = [], 0.0
    for node in nodes:
        height = node.value * scale
        geometry.append({"node": node, "x": x, "y0": cursor + height, "y1": cursor})
        cursor += height + gap
    for item in geometry:  # y1 = 顶，y0 = 底
        item["top"], item["bottom"] = item["y1"], item["y0"]
    return geometry


def ribbon(ax, x0, y_top_a, y_bottom_a, x1, y_top_b, y_bottom_b, color, alpha):
    dx = 0.42 * (x1 - x0)
    verts = [
        (x0, y_top_a),
        (x0 + dx, y_top_a),
        (x1 - dx, y_top_b),
        (x1, y_top_b),
        (x1, y_bottom_b),
        (x1 - dx, y_bottom_b),
        (x0 + dx, y_bottom_a),
        (x0, y_bottom_a),
        (x0, y_top_a),
    ]
    codes = [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
             MplPath.LINETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
             MplPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MplPath(verts, codes), facecolor=color, edgecolor="none",
                           alpha=alpha, zorder=2))


def draw_nodes(ax, geometry, label_side: str) -> None:
    for item in geometry:
        node = item["node"]
        ax.add_patch(Rectangle((item["x"], item["bottom"]), BAR_W,
                               item["top"] - item["bottom"],
                               facecolor=node.color, edgecolor="#222222",
                               linewidth=0.5, zorder=4))
        mid = (item["top"] + item["bottom"]) / 2
        text = f"{node.label}  {node.value:.0f}"
        if label_side == "left":
            ax.annotate(text, xy=(item["x"] - 0.06, mid), ha="right", va="center",
                        fontsize=8.4, color="#222222", zorder=5)
        elif label_side == "right":
            ax.annotate(text, xy=(item["x"] + BAR_W + 0.06, mid), ha="left",
                        va="center", fontsize=8.4, color="#222222", zorder=5)
        else:  # above
            ax.annotate(text, xy=(item["x"] + BAR_W / 2, item["top"] + 0.10),
                        ha="center", va="bottom", fontsize=8.4, color="#222222",
                        zorder=5)


def draw_flows(ax, left, right, flows) -> None:
    """按顺序把流量压在两端的剩余高度上（各自从顶端向下堆叠）。"""
    left_cursor = [item["top"] for item in left]
    right_cursor = [item["top"] for item in right]
    for from_idx, to_idx, value in flows:
        src, dst = left[from_idx], right[to_idx]
        h_left = value * (src["top"] - src["bottom"]) / src["node"].value
        h_right = value * (dst["top"] - dst["bottom"]) / dst["node"].value
        y_top_a = left_cursor[from_idx]
        y_bottom_a = y_top_a - h_left
        left_cursor[from_idx] = y_bottom_a
        y_top_b = right_cursor[to_idx]
        y_bottom_b = y_top_b - h_right
        right_cursor[to_idx] = y_bottom_b
        ribbon(ax, src["x"] + BAR_W, y_top_a, y_bottom_a,
               dst["x"], y_top_b, y_bottom_b,
               src["node"].color, 0.26 + 0.32 * min(value / 26.0, 1.0))


def make_figure(output_stem: Path) -> None:
    configure_matplotlib()

    fig, ax = plt.subplots(figsize=(7.4, 4.6), layout="constrained")
    ax.set_xlim(-0.05, 3.95)
    ax.set_ylim(-0.30, 6.95)
    ax.set_xticks([])
    ax.set_yticks([])

    geo_a = node_geometry(SOURCES, X_A, 0.62)
    geo_b = node_geometry(STAGES, X_B, 0.48)
    geo_c = node_geometry(SINKS, X_C, 0.90)

    draw_flows(ax, geo_a, geo_b, FLOWS_A)
    draw_flows(ax, geo_b, geo_c, FLOWS_B)
    draw_nodes(ax, geo_a, "left")
    draw_nodes(ax, geo_b, "above")
    draw_nodes(ax, geo_c, "right")

    ax.annotate("Source", xy=(X_A, 6.15), ha="center", va="bottom",
                fontsize=9.5, fontweight="bold", color="#444444")
    ax.annotate("Conversion", xy=(X_B, 6.15), ha="center", va="bottom",
                fontsize=9.5, fontweight="bold", color="#444444")
    ax.annotate("End use", xy=(X_C, 6.15), ha="center", va="bottom",
                fontsize=9.5, fontweight="bold", color="#444444")
    ax.annotate("Ribbon width = annual flow (GWh)", xy=(-0.02, 6.72),
                ha="left", va="center", fontsize=8.6, color="#666666")

    output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_stem.with_suffix(".png"), dpi=300, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def main() -> None:
    make_figure(ROOT / "outputs" / "sankey_flow_replica")


if __name__ == "__main__":
    main()
