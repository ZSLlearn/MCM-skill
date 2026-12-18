"""平行坐标图（多方案多指标排序）——E/F 题、多目标优化方案筛选。

单面板；所有轴统一"越高越好"（原生方向相反的轴先翻转）；
灰线 = 落选方案，彩线 = 帕累托前沿/前 3 名，端点直标单位与量程。
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mplconfig"))

import matplotlib as mpl

mpl.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

# (轴名, 单位, 更高是否更好, 原生量程)
AXES = [
    ("Capital cost", "M$", False, (12.0, 48.0)),
    ("Operating cost", "k$/yr", False, (1.8, 6.4)),
    ("CO₂ emission", "kt/yr", False, (38.0, 96.0)),
    ("Reliability", "%", True, (91.0, 99.4)),
    ("Capacity factor", "%", True, (44.0, 82.0)),
    ("Payback", "yr", False, (3.2, 11.5)),
]

TOP_K = 3
HIGHLIGHT = ["#009E73", "#E69F00", "#0072B2"]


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
            "axes.spines.left": False,
            "legend.frameon": False,
        }
    )


def make_figure(output_stem: Path) -> None:
    configure_matplotlib()
    rng = np.random.default_rng(2027)

    n_schemes = 16
    raw = np.empty((n_schemes, len(AXES)))
    for j, (_, _, higher_better, (low, high)) in enumerate(AXES):
        values = rng.uniform(low, high, n_schemes)
        raw[:, j] = values if higher_better else -values

    normalised = (raw - raw.min(axis=0)) / (raw.max(axis=0) - raw.min(axis=0))
    score = normalised.mean(axis=1)
    order = np.argsort(score)[::-1]
    rank = np.empty(n_schemes, dtype=int)
    rank[order] = np.arange(n_schemes)  # rank 0 = 最好

    x = np.arange(len(AXES))
    fig, ax = plt.subplots(figsize=(7.2, 4.5), layout="constrained")

    for i in range(n_schemes):
        if rank[i] < TOP_K:
            ax.plot(x, normalised[i], color=HIGHLIGHT[rank[i]], linewidth=2.3,
                    zorder=4, solid_capstyle="round",
                    label=f"Plan {i + 1} (rank {rank[i] + 1})" if rank[i] < TOP_K else None)
        else:
            ax.plot(x, normalised[i], color="#B8BEC8", linewidth=0.9,
                    alpha=0.75, zorder=2)

    for j, (name, unit, higher_better, (low, high)) in enumerate(AXES):
        ax.axvline(j, color="#9CA3AF", linewidth=0.9, zorder=1)
        ax.annotate(name, xy=(j, 1.045), xycoords=("data", "axes fraction"),
                    ha="center", va="bottom", fontsize=8.8, fontweight="bold")
        ax.annotate(f"unit: {unit}", xy=(j, 1.0), xycoords=("data", "axes fraction"),
                    ha="center", va="bottom", fontsize=7.6, color="#6B7280")
        # 端点标原生量程（方向箭头：▲ 表示该方向更优）
        arrow = "▲" if higher_better else "▼"
        ax.annotate(f"{high:g}", xy=(j, 1.0), xycoords=("data", "axes fraction"),
                    ha="center", va="top", fontsize=7.4, color="#6B7280",
                    xytext=(0, -4), textcoords="offset points")
        ax.annotate(f"{arrow} {low:g}", xy=(j, 0.0), xycoords=("data", "axes fraction"),
                    ha="center", va="top", fontsize=7.4, color="#6B7280",
                    xytext=(0, -16), textcoords="offset points")

    ax.set_xticks(x)
    ax.set_xticklabels([])
    ax.set_yticks([0.0, 0.5, 1.0])
    ax.set_yticklabels(["worst", "mid", "best"], fontsize=8)
    ax.set_ylim(-0.06, 1.06)
    ax.set_xlim(-0.35, len(AXES) - 0.65)
    ax.grid(axis="y", color="#E5E7EB", linewidth=0.6)

    legend = ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.04),
                       fontsize=8.4, borderaxespad=0.0, title="Top plans")
    legend.get_title().set_fontsize(8.4)
    legend.get_title().set_color("#444444")
    for text in legend.get_texts():
        text.set_color("#333333")

    ax.annotate(
        "All axes oriented so that 'up' = better; values normalised per axis",
        xy=(0.0, -0.135), xycoords="axes fraction",
        ha="left", va="top", fontsize=8.2, color="#6B7280",
    )

    output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_stem.with_suffix(".png"), dpi=300, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def main() -> None:
    make_figure(ROOT / "outputs" / "parallel_coordinates_replica")


if __name__ == "__main__":
    main()
