# -*- coding: utf-8 -*-
"""房价回归篇配图(5 张)。风格:dataviz 参考调色板,light 模式,Noto Sans CJK SC。"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
    try:
        font_manager.fontManager.addfont(f)
    except Exception:
        pass

plt.rcParams.update({
    "font.sans-serif": ["Noto Sans CJK SC", "AR PL UMing CN"],
    "axes.unicode_minus": False,
    "figure.facecolor": "#fcfcfb",
    "axes.facecolor": "#fcfcfb",
    "text.color": "#0b0b0b",
    "axes.edgecolor": "#c3c2b7",
    "axes.labelcolor": "#52514e",
    "xtick.color": "#898781",
    "ytick.color": "#898781",
    "xtick.labelsize": 10.5,
    "ytick.labelsize": 10.5,
    "axes.labelsize": 11,
    "axes.titlesize": 13,
})

BLUE, ORANGE, MUTED, GRID = "#2a78d6", "#eb6834", "#898781", "#e1e0d9"
INK, INK2 = "#0b0b0b", "#52514e"
OUT = "/home/huangbin/articles/columns/science/2026-12-10-house-price-regression/imgs"

df = pd.read_csv("/tmp/mm-house/train_kaggle.csv", na_values=["?"])
y = df["SalePrice"].values
lg = np.log(y)


def style(ax, ygrid=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if ygrid:
        ax.grid(axis="y", color=GRID, lw=0.7)
        ax.set_axisbelow(True)


# ---------- 01 房价直方图(右偏) ----------
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
ax.hist(y / 1e4, bins=np.arange(0, 81, 1), color="#3987e5", edgecolor="#fcfcfb", lw=0.6)
mean_v, med_v = y.mean() / 1e4, np.median(y) / 1e4
peak = ax.get_ylim()[1]
# 半高参考线:钉在横轴上的两个「值」,不再画成穿透的竖线
ax.vlines(med_v, 0, peak * 0.52, color=MUTED, lw=1.6, ls=(0, (4, 3)))
ax.vlines(mean_v, 0, peak * 0.52, color=ORANGE, lw=2)
ax.plot([med_v], [0], marker="v", color=MUTED, ms=10, clip_on=False, zorder=6)
ax.plot([mean_v], [0], marker="v", color=ORANGE, ms=10, clip_on=False, zorder=6)
# 轴下直接标值:中位数的文字往左排、均值的文字往右排,同一行不会叠
ax.text(med_v - 1.2, -0.16, "中位数 16.3 万\n(一半的房子更便宜) ▲", ha="right", va="top",
        transform=ax.get_xaxis_transform(), color="#52514e", fontsize=10.5, linespacing=1.5)
ax.text(mean_v + 1.2, -0.16, "▲ 均值 18.1 万\n(被豪宅尾巴拉高)", ha="left", va="top",
        transform=ax.get_xaxis_transform(), color=ORANGE, fontsize=10.5, linespacing=1.5)
ax.set_xlabel("成交价(万美元)")
ax.set_ylabel("套数")
ax.set_title("1460 套房的成交价分布:尾巴拖向右边,均值被拽过中位数", loc="left", pad=10)
style(ax)
fig.subplots_adjust(bottom=0.24)
fig.savefig(f"{OUT}/01-price-hist.png")
plt.close(fig)

# ---------- 02 挑列:一图四列(位置=面积×价格,颜色=质量,大小=地下室,形状=壁炉) ----------
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
fig, ax = plt.subplots(figsize=(8.2, 4.8), dpi=150)
blues_cut = LinearSegmentedColormap.from_list("blues_cut", plt.cm.Blues(np.linspace(0.30, 1.0, 256)))
bsmt = df["TotalBsmtSF"].fillna(0)
quart = pd.qcut(bsmt.rank(method="first"), 4, labels=False)  # 四分位分箱,与正文面积分组表同口径
size_map = {0: 12, 1: 18, 2: 27, 3: 46}
size = quart.map(size_map).values.astype(float)
fp = (df["Fireplaces"].fillna(0) > 0).values
for marker, m in (("s", ~fp), ("o", fp)):  # 无壁炉(方)先画垫底,有壁炉(圆)后画
    order = np.argsort(-size[m])  # 组内大点垫底,小点后画少被盖
    ax.scatter(df["GrLivArea"].values[m][order], y[m][order] / 1e4, c=df["OverallQual"].values[m][order],
               cmap=blues_cut, s=size[m][order], marker=marker, alpha=0.55,
               vmin=1, vmax=10, edgecolors="#fcfcfb", linewidths=0.4)
cb = fig.colorbar(plt.cm.ScalarMappable(cmap=blues_cut, norm=plt.Normalize(1, 10)), ax=ax, pad=0.02)
cb.set_label("质量分（1–10）")
cb.outline.set_visible(False)
cb.ax.tick_params(color="#898781", labelcolor="#52514e")
mid = "#8fb3de"
handles = [Line2D([], [], marker="o", ls="", mfc=mid, mec="none", ms=8, label="有壁炉（圆）"),
           Line2D([], [], marker="s", ls="", mfc=mid, mec="none", ms=8, label="无壁炉（方）"),
           Line2D([], [], marker="o", ls="", mfc=mid, mec="none", ms=np.sqrt(12), label="地下室最小 1/4"),
           Line2D([], [], marker="o", ls="", mfc=mid, mec="none", ms=np.sqrt(18), label="次小"),
           Line2D([], [], marker="o", ls="", mfc=mid, mec="none", ms=np.sqrt(27), label="次大"),
           Line2D([], [], marker="o", ls="", mfc=mid, mec="none", ms=np.sqrt(46), label="最大 1/4")]
ax.legend(handles=handles, loc="upper left", frameon=False, fontsize=9.5, labelcolor="#52514e")
ax.set_xlabel("居住面积（平方英尺）")
ax.set_ylabel("成交价（万美元）")
ax.set_title("一套房一个点，一张图装四列：往右面积大、色深质量高、点大地下室大、圆点有壁炉", loc="left", pad=10)
style(ax, ygrid=False)
ax.grid(axis="x", color=GRID, lw=0.7)
ax.set_axisbelow(True)
fig.savefig(f"{OUT}/02-pick-scatter.png")
plt.close(fig)

# ---------- 03 两列模型:三档质量各一格,同斜率不同高度 ----------
fig, axes = plt.subplots(1, 3, figsize=(10.8, 4.2), dpi=150, sharey=True)
bins = [(1, 4, "质量 1–4 分", 4), (5, 7, "质量 5–7 分", 6), (8, 10, "质量 8–10 分", 8)]
xx = np.linspace(300, 4500, 50)
for ax, (lo, hi, lab, qq) in zip(axes, bins):
    m = (df["OverallQual"] >= lo) & (df["OverallQual"] <= hi)
    ax.scatter(df["GrLivArea"][m], y[m] / 1e4, s=12, color="#3987e5", alpha=0.45, lw=0)
    yy = (180000 + 32800 * (qq - 6.1) + 56 * (xx - 1515)) / 1e4
    ax.plot(xx, yy, color="#0b0b0b", lw=2, ls=(0, (5, 3)))
    ax.set_title(f"{lab}（{m.sum()} 套）", fontsize=11.5, loc="left")
    ax.set_xlabel("面积（平方英尺）")
    ax.set_xlim(300, 4600)
    ax.set_ylim(0, 80)
    style(ax)
axes[0].set_ylabel("成交价（万美元）")
fig.suptitle("三格的线斜率相同（面积每 +1 平方英尺 +56 美元），整体高度一档比一档高（质量每 +1 分 +32,800）",
             x=0.02, ha="left", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.90))
fig.savefig(f"{OUT}/03-area-scatter.png")
plt.close(fig)

print("done:", OUT)
