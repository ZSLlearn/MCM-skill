"""雷达图（多方案 × 多指标画像）——ICM E/F 题方案对比。

单面板；归一化到 0–1；颜色 + 线型冗余编码（色盲安全）；
顶点直接标注数值，避免评委拿尺子量。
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
import numpy as np

INDICATORS = [
    "Cost\n(lower better)",
    "Emission\n(lower better)",
    "Reliability",
    "Coverage",
    "Scalability",
    "Acceptance",
]


@dataclass(frozen=True)
class Scheme:
    name: str
    values: tuple[float, ...]  # 已归一化 0–1，越大越好
    color: str
    linestyle: str
    marker: str


SCHEMES = [
    Scheme("Scheme A (baseline)", (0.42, 0.35, 0.61, 0.55, 0.40, 0.48),
           "#0072B2", "-", "o"),
    Scheme("Scheme B (hybrid)", (0.68, 0.72, 0.79, 0.74, 0.70, 0.66),
           "#E69F00", "--", "s"),
    Scheme("Scheme C (optimised)", (0.83, 0.86, 0.88, 0.81, 0.85, 0.77),
           "#009E73", "-.", "^"),
]


def configure_matplotlib() -> None:
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "font.size": 9,
            "axes.linewidth": 0.75,
            "legend.frameon": False,
        }
    )


def make_figure(output_stem: Path) -> None:
    configure_matplotlib()

    count = len(INDICATORS)
    angle = np.linspace(0, 2 * np.pi, count, endpoint=False) + np.pi / 2
    closed_angle = np.append(angle, angle[0])

    fig, ax = plt.subplots(figsize=(6.2, 5.6), subplot_kw={"projection": "polar"},
                           layout="constrained")
    ax.set_theta_direction(-1)  # 让第一个指标落在正上方且顺时针排列

    for level in (0.25, 0.5, 0.75, 1.0):
        ax.plot(closed_angle, [level] * closed_angle.size, color="#D1D5DB",
                linewidth=0.6, zorder=1)
    ax.set_ylim(0, 1.12)
    ax.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0.25", "0.50", "0.75", "1.00"], fontsize=7.5, color="#6B7280")
    ax.set_xticks(angle)
    ax.set_xticklabels(INDICATORS, fontsize=8.6)
    ax.tick_params(axis="x", pad=12)
    ax.grid(color="#E5E7EB", linewidth=0.6)
    ax.spines["polar"].set_color("#9CA3AF")
    ax.spines["polar"].set_linewidth(0.7)

    best = max(SCHEMES, key=lambda s: sum(s.values))
    for scheme in SCHEMES:
        values = np.append(scheme.values, scheme.values[0])
        ax.plot(closed_angle, values, color=scheme.color, linestyle=scheme.linestyle,
                linewidth=1.9, marker=scheme.marker, markersize=4.6,
                label=scheme.name, zorder=3)
        ax.fill(closed_angle, values, color=scheme.color, alpha=0.13, zorder=2)

    # 最优方案的顶点直接标数值（其余留白，避免拥挤）
    for a, v in zip(angle, best.values):
        ax.annotate(
            f"{v:.2f}",
            xy=(a, v),
            xytext=(4, 4),
            textcoords="offset points",
            ha="left",
            va="bottom",
            fontsize=7.6,
            color=best.color,
            zorder=5,
        )

    ax.annotate(
        "Scores normalised to [0, 1]; higher is better on every axis",
        xy=(0.0, -0.055), xycoords="axes fraction",
        ha="left", va="top", fontsize=8.2, color="#6B7280",
    )
    legend = ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.06),
                       fontsize=8.4, borderaxespad=0.0)
    for text in legend.get_texts():
        text.set_color("#333333")

    output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_stem.with_suffix(".png"), dpi=300, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def main() -> None:
    make_figure(ROOT / "outputs" / "radar_profile_replica")


if __name__ == "__main__":
    main()
