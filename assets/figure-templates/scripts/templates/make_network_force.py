"""力导向网络图（社区结构 + 中心性映射）——ICM D 题与 B 题网络类。

单面板；纯 numpy 手写 FR 布局（不依赖 networkx）；
节点大小 = 度数，节点颜色 = 社区，边宽 = 权重，直接标注度数前 5 的枢纽。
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

COMMUNITY_COLORS = ["#0072B2", "#E69F00", "#009E73", "#CC79A7"]
COMMUNITY_NAMES = ["Community A", "Community B", "Community C"]
COMMUNITY_SIZES = [14, 12, 10]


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


def build_graph(rng: np.random.Generator):
    """三个社区：内部稠密（p=0.34），社区之间少量桥接边。"""
    offsets = np.cumsum([0] + COMMUNITY_SIZES)
    n = offsets[-1]
    community = np.concatenate([
        np.full(size, i, dtype=int) for i, size in enumerate(COMMUNITY_SIZES)
    ])
    edges: list[tuple[int, int, float]] = []
    for i in range(n):
        for j in range(i + 1, n):
            p = 0.34 if community[i] == community[j] else 0.045
            if rng.random() < p:
                edges.append((i, j, float(rng.integers(1, 4))))
    # 保证每个节点至少一度（否则会出现漂浮孤点）
    degree = np.zeros(n, dtype=int)
    for i, j, _ in edges:
        degree[i] += 1
        degree[j] += 1
    for node in np.flatnonzero(degree == 0):
        partner = int(rng.integers(0, n))
        edges.append((int(node), partner, 1.0))
    return community, edges


def force_layout(n: int, edges, rng: np.random.Generator,
                 iterations: int = 420) -> np.ndarray:
    """Fruchterman–Reingold 的简化版：斥力 + 沿边引力 + 线性降温。"""
    pos = rng.uniform(-1.0, 1.0, size=(n, 2))
    k = np.sqrt(4.0 / n)
    temperature = 0.28
    src = np.array([e[0] for e in edges])
    dst = np.array([e[1] for e in edges])
    weight = np.array([e[2] for e in edges], dtype=float)
    for step in range(iterations):
        delta = pos[:, None, :] - pos[None, :, :]
        dist = np.linalg.norm(delta, axis=-1) + 1e-9
        repulse = (k * k) / dist
        np.fill_diagonal(repulse, 0.0)
        disp = (delta / dist[..., None] * repulse[..., None]).sum(axis=1)

        edge_vec = pos[src] - pos[dst]
        edge_dist = np.linalg.norm(edge_vec, axis=1) + 1e-9
        attract = ((edge_dist ** 2) / k) * weight / 3.0
        pull = (edge_vec / edge_dist[:, None]) * attract[:, None]
        force = np.zeros_like(pos)
        np.add.at(force, src, pull)
        np.add.at(force, dst, -pull)
        total = disp * 0.65 + force

        length = np.linalg.norm(total, axis=1, keepdims=True) + 1e-9
        pos = pos + (total / length) * np.minimum(length, temperature)
        temperature *= 0.985
        pos -= pos.mean(axis=0, keepdims=True)
        span = np.abs(pos).max() or 1.0
        pos /= span / 1.05
    return pos


def make_figure(output_stem: Path) -> None:
    configure_matplotlib()
    rng = np.random.default_rng(4242)

    community, edges = build_graph(rng)
    n = community.size
    pos = force_layout(n, edges, rng)

    degree = np.zeros(n, dtype=int)
    weight_of = np.zeros(n, dtype=float)
    for i, j, w in edges:
        degree[i] += 1
        degree[j] += 1
        weight_of[i] += w
        weight_of[j] += w

    fig, ax = plt.subplots(figsize=(6.6, 5.4), layout="constrained")
    ax.set_axis_off()

    for i, j, w in edges:
        same = community[i] == community[j]
        ax.plot(
            [pos[i, 0], pos[j, 0]],
            [pos[i, 1], pos[j, 1]],
            color="#9AA5B1" if same else "#4B5563",
            linewidth=0.45 + 0.55 * w,
            alpha=0.32 if same else 0.65,
            zorder=1,
            solid_capstyle="round",
        )

    for c in range(len(COMMUNITY_SIZES)):
        mask = community == c
        ax.scatter(
            pos[mask, 0], pos[mask, 1],
            s=90 + 62 * degree[mask],
            c=COMMUNITY_COLORS[c],
            edgecolors="white",
            linewidths=1.1,
            label=f"{COMMUNITY_NAMES[c]} (n={int(mask.sum())})",
            zorder=3,
        )

    hubs = np.argsort(degree)[-5:][::-1]
    for rank, node in enumerate(hubs, start=1):
        ax.annotate(
            f"N{node + 1} (deg {degree[node]})",
            xy=pos[node],
            xytext=(10, 8),
            textcoords="offset points",
            fontsize=8.2,
            color="#222222",
            arrowprops={"arrowstyle": "-", "lw": 0.6, "color": "#666666"},
            zorder=5,
        )

    legend = ax.legend(
        loc="upper left", bbox_to_anchor=(0.0, 1.02), fontsize=8.4,
        handletextpad=0.5, borderaxespad=0.0,
    )
    for text in legend.get_texts():
        text.set_color("#333333")

    ax.annotate(
        "Node size ∝ degree   ·   Edge width ∝ weight   ·   "
        f"n = {n}, |E| = {len(edges)}",
        xy=(0.0, -0.045), xycoords="axes fraction",
        ha="left", va="top", fontsize=8.2, color="#666666",
    )
    ax.set_xlim(pos[:, 0].min() - 0.22, pos[:, 0].max() + 0.42)
    ax.set_ylim(pos[:, 1].min() - 0.16, pos[:, 1].max() + 0.16)

    output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_stem.with_suffix(".png"), dpi=300, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def main() -> None:
    make_figure(ROOT / "outputs" / "network_force_replica")


if __name__ == "__main__":
    main()
