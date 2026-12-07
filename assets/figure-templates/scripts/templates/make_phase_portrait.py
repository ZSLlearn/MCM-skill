"""相图 / 向量场（微分方程系统的定性分析）——MCM A 题的标配图。

单面板；流线(streamplot) + 向量箭头(quiver) + 多条初值轨迹 + 零斜线 +
平衡点；纯 numpy + matplotlib。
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

# Lotka–Volterra 参数（捕食者-猎物）
ALPHA, BETA, DELTA, GAMMA = 1.1, 0.4, 0.1, 0.4
EQUILIBRIUM = (GAMMA / DELTA, ALPHA / BETA)  # (x*, y*)

TRAJECTORY_ICS = [
    ((0.6, 0.9), "#0072B2", "-"),
    ((2.6, 2.4), "#E69F00", "--"),
    ((1.4, 2.8), "#009E73", "-."),
    ((3.2, 0.7), "#CC79A7", ":"),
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
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.frameon": False,
        }
    )


def derivatives(state: np.ndarray) -> np.ndarray:
    x, y = state
    return np.array([x * (ALPHA - BETA * y), y * (DELTA * x - GAMMA)])


def integrate(initial, t_max: float = 26.0, steps: int = 2600) -> np.ndarray:
    dt = t_max / steps
    path = np.empty((steps + 1, 2))
    path[0] = initial
    state = np.array(initial, dtype=float)
    for i in range(steps):
        k1 = derivatives(state)
        k2 = derivatives(state + 0.5 * dt * k1)
        k3 = derivatives(state + 0.5 * dt * k2)
        k4 = derivatives(state + dt * k3)
        state = state + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        state = np.clip(state, 1e-6, None)
        path[i + 1] = state
    return path


def make_figure(output_stem: Path) -> None:
    configure_matplotlib()

    x = np.linspace(0.05, 4.2, 260)
    y = np.linspace(0.05, 3.6, 230)
    xx, yy = np.meshgrid(x, y)
    u = xx * (ALPHA - BETA * yy)
    v = yy * (DELTA * xx - GAMMA)

    fig, ax = plt.subplots(figsize=(6.6, 5.2), layout="constrained")

    # 底层流线：整体趋势
    speed = np.hypot(u, v)
    ax.streamplot(
        xx, yy, u, v,
        color="#C9D6E3", linewidth=0.7, density=1.5,
        arrowsize=0.8, zorder=1,
    )

    # 中层向量箭头：方向与量级（箭头长度按量级归一，避免大值压死小值）
    every = 10
    mag = np.hypot(u[::every, ::every], v[::every, ::every])
    ax.quiver(
        xx[::every, ::every], yy[::every, ::every],
        u[::every, ::every] / (mag + 1e-9),
        v[::every, ::every] / (mag + 1e-9),
        mag, cmap="Blues", scale=17.0, width=0.0032,
        alpha=0.75, zorder=2,
    )

    # 零斜线：dx/dt=0 → y = α/β；dy/dt=0 → x = γ/δ
    ax.axhline(ALPHA / BETA, color="#6B7280", linewidth=1.0, linestyle="--",
               label=f"dx/dt = 0  (y* = {ALPHA / BETA:.2f})", zorder=3)
    ax.axvline(GAMMA / DELTA, color="#92400E", linewidth=1.0, linestyle="--",
               label=f"dy/dt = 0  (x* = {GAMMA / DELTA:.2f})", zorder=3)

    # 多条初值轨迹 + 沿途箭头
    for initial, color, style in TRAJECTORY_ICS:
        path = integrate(initial)
        ax.plot(path[:, 0], path[:, 1], color=color, linestyle=style,
                linewidth=2.0, zorder=4, label=f"IC = ({initial[0]:.1f}, {initial[1]:.1f})")
        for frac in (0.30, 0.66):
            idx = int(frac * (len(path) - 1))
            p0, p1 = path[idx], path[idx + 6]
            ax.annotate(
                "", xy=p1, xytext=p0,
                arrowprops={"arrowstyle": "-|>", "color": color, "lw": 1.3,
                            "mutation_scale": 11, "shrinkA": 0, "shrinkB": 0},
                zorder=5,
            )

    ax.scatter(*EQUILIBRIUM, s=90, marker="*", facecolor="#D55E00",
               edgecolor="#222222", linewidth=0.7, zorder=6,
               label=f"Equilibrium ({EQUILIBRIUM[0]:.2f}, {EQUILIBRIUM[1]:.2f})")
    ax.annotate(
        "saddle-free centre: closed orbits",
        xy=EQUILIBRIUM, xytext=(14, -26), textcoords="offset points",
        fontsize=8.0, color="#B45309",
        arrowprops={"arrowstyle": "-", "lw": 0.7, "color": "#B45309"},
        zorder=6,
    )

    ax.set_xlabel("Prey density (individuals m⁻²)", fontsize=10)
    ax.set_ylabel("Predator density (individuals m⁻²)", fontsize=10)
    ax.set_xlim(x.min(), x.max())
    ax.set_ylim(y.min(), y.max())
    ax.set_xticks(np.arange(0, 4.5, 1.0))
    ax.set_yticks(np.arange(0, 4.0, 1.0))
    ax.grid(color="#EEF2F6", linewidth=0.7, zorder=0)

    legend = ax.legend(loc="upper right", fontsize=8.0, frameon=True,
                       framealpha=0.92, edgecolor="#D1D5DB")
    for text in legend.get_texts():
        text.set_color("#333333")

    output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_stem.with_suffix(".png"), dpi=300, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def main() -> None:
    make_figure(ROOT / "outputs" / "phase_portrait_replica")


if __name__ == "__main__":
    main()
