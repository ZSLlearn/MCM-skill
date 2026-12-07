"""地理风险分布图（格网填色 + 城市标注）——ICM D/E/F 题的高频"花"图。

单面板；无 GIS 依赖（纯 numpy + matplotlib）；无图内标题；
颜色语义：暖色 = 高风险（与 plot_style 语义色一致）。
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
from matplotlib.colors import LinearSegmentedColormap, Normalize

# 区域内的"城市"：名称、经度、纬度、强度
CITIES = [
    ("Northport", 103.4, 41.6, 1.00),
    ("Riverton", 109.8, 36.2, 0.86),
    ("Lakeside", 114.5, 32.4, 0.74),
    ("Hillford", 106.1, 29.8, 0.55),
    ("Bayview", 117.2, 38.9, 0.63),
]

# 单一暖色族、明度单调的顺序色阶（顺序型数据禁用彩虹色；validate 已核）
RISK_CMAP = LinearSegmentedColormap.from_list(
    "risk", ["#FFF7EC", "#FEE0C2", "#FDB877", "#E6552D", "#8C2D04"]
)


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
            "xtick.direction": "out",
            "ytick.direction": "out",
        }
    )


def region_mask(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """解析定义的行政边界（超椭圆 + 低频扰动），避免依赖 shapefile。"""
    lon0, lat0 = 110.5, 35.5
    dx = (lon - lon0) / 10.6
    dy = (lat - lat0) / 8.2
    wobble = 0.10 * np.sin(3.1 * np.arctan2(dy, dx) + 0.7)
    radius = (np.abs(dx) ** 2.4 + np.abs(dy) ** 2.4) ** (1 / 2.4)
    return radius + wobble <= 1.0


def risk_surface(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """三个热点的高斯叠加 + 轻噪声，归一到 [0, 1]。"""
    rng = np.random.default_rng(2027)
    value = np.zeros_like(lon, dtype=float)
    for cx, cy, scale in ((103.4, 41.6, 1.0), (114.5, 32.4, 0.78), (117.2, 38.9, 0.62)):
        value += scale * np.exp(-(((lon - cx) / 3.4) ** 2 + ((lat - cy) / 2.9) ** 2))
    value += 0.16 * np.exp(-(((lon - 107.0) / 4.6) ** 2 + ((lat - 33.0) / 4.2) ** 2))
    value += 0.05 * rng.standard_normal(lon.shape)
    span = np.nanmax(value) - np.nanmin(value)
    return (value - np.nanmin(value)) / span if span > 0 else value


def make_figure(output_stem: Path) -> None:
    configure_matplotlib()

    lon = np.linspace(97.5, 123.5, 260)
    lat = np.linspace(24.0, 45.5, 215)
    lon_grid, lat_grid = np.meshgrid(lon, lat)
    inside = region_mask(lon_grid, lat_grid)
    risk = risk_surface(lon_grid, lat_grid)
    risk_masked = np.ma.masked_where(~inside, risk)

    fig, ax = plt.subplots(figsize=(6.4, 5.0), layout="constrained")

    mesh = ax.pcolormesh(
        lon_grid,
        lat_grid,
        risk_masked,
        cmap=RISK_CMAP,
        norm=Normalize(0.0, 1.0),
        shading="auto",
        rasterized=True,
    )

    # 经纬网（细、淡，只做定位参考）
    for x in range(100, 124, 4):
        ax.axvline(x, color="white", linewidth=0.5, alpha=0.55, zorder=1.5)
    for y in range(26, 46, 4):
        ax.axhline(y, color="white", linewidth=0.5, alpha=0.55, zorder=1.5)

    # 城市：位置 + 强度（标记大小按强度），直接标注避免图例
    for name, cx, cy, strength in CITIES:
        ax.scatter(
            cx,
            cy,
            s=46 + 120 * strength,
            marker="o",
            facecolor="white",
            edgecolor="#222222",
            linewidth=1.0,
            zorder=5,
        )
        ax.annotate(
            f"{name} ({strength:.2f})",
            xy=(cx, cy),
            xytext=(7, 6),
            textcoords="offset points",
            fontsize=8.0,
            color="#222222",
            zorder=6,
            path_effects=None,
        )

    # 边界描边
    boundary_lon, boundary_lat = [], []
    theta = np.linspace(0, 2 * np.pi, 721)
    dx = np.cos(theta)
    dy = np.sin(theta)
    wobble = 0.10 * np.sin(3.1 * np.arctan2(dy, dx) + 0.7)
    radius = (np.abs(dx) ** 2.4 + np.abs(dy) ** 2.4) ** (1 / 2.4)
    r = 1.0 - wobble
    boundary_lon = 110.5 + 10.6 * dx * r
    boundary_lat = 35.5 + 8.2 * dy * r
    ax.plot(boundary_lon, boundary_lat, color="#333333", linewidth=1.1, zorder=7)

    colorbar = fig.colorbar(mesh, ax=ax, pad=0.015, fraction=0.045)
    colorbar.set_label("Composite risk index (0–1)", fontsize=9)
    colorbar.outline.set_linewidth(0.6)

    ax.set_xlabel("Longitude (°E)", fontsize=10)
    ax.set_ylabel("Latitude (°N)", fontsize=10)
    ax.set_xlim(lon.min(), lon.max())
    ax.set_ylim(lat.min(), lat.max())
    ax.set_aspect(1.15)
    ax.grid(False)

    output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_stem.with_suffix(".png"), dpi=300, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.03)
    fig.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def main() -> None:
    make_figure(ROOT / "outputs" / "geo_hex_map_replica")


if __name__ == "__main__":
    main()
