# -*- coding: utf-8 -*-
"""122 套挂牌数据配图(4 张):与 plot_local.py 同款视觉,数字与正文一致。在 amdr9 上运行。"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

font_manager.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams.update({
    "font.sans-serif": ["Noto Sans CJK SC"], "axes.unicode_minus": False,
    "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
    "text.color": "#0b0b0b", "axes.edgecolor": "#c3c2b7", "axes.labelcolor": "#52514e",
    "xtick.color": "#898781", "ytick.color": "#898781",
    "xtick.labelsize": 10.5, "ytick.labelsize": 10.5, "axes.labelsize": 11, "axes.titlesize": 13,
})
BLUE, ORANGE, RED, MUTED, GRID, GRAY = "#2a78d6", "#eb6834", "#d03b3b", "#898781", "#e1e0d9", "#52514e"
INK = "#0b0b0b"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "imgs")


def style(ax, ygrid=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if ygrid:
        ax.grid(axis="y", color=GRID, lw=0.7)
        ax.set_axisbelow(True)


df = pd.read_csv(os.path.join(HERE, "xiaoqu.csv"))
y = df["挂牌价(万)"].values
sq = df["面积(㎡)"].values

# ---------- 01 挂牌价直方图 ----------
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
ax.hist(y, bins=30, color="#3987e5", edgecolor="#fcfcfb", lw=0.6)
med_v, mean_v = np.median(y), y.mean()
ax.axvline(med_v, color=MUTED, lw=1.6, ls=(0, (4, 3)))
ax.axvline(mean_v, color=ORANGE, lw=2)
ax.annotate(f"中位数 {med_v:.0f} 万\n(一半的房子比它便宜)", xy=(med_v, 34),
            xytext=(med_v - 300, 38), color=GRAY, fontsize=10.5,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
ax.annotate(f"均值 {mean_v:.0f} 万\n(被 1920 万那条尾巴拉高)", xy=(mean_v, 24),
            xytext=(mean_v + 60, 27), color=ORANGE, fontsize=10.5,
            arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1))
ax.set_xlabel("挂牌总价(万元)")
ax.set_ylabel("套数")
ax.set_title(f"抓回来的 122 套挂牌价:右偏的尾巴,均价是被拽出来的", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/01-price-hist.png")
plt.close(fig)

# ---------- 03 面积-挂牌价(log-log) ----------
lg_sq, lg_y = np.log(sq), np.log(y)
c1, c0 = np.polyfit(lg_sq, lg_y, 1)
fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=150)
ax.scatter(lg_sq, lg_y, s=16, color="#86b6ef", alpha=0.55, lw=0)
xs = np.linspace(lg_sq.min(), lg_sq.max(), 50)
ax.plot(xs, c0 + c1 * xs, color=BLUE, lw=2)
ax.set_xticks([np.log(v) for v in (30, 50, 100, 150)], ["30", "50", "100", "150"])
ax.set_yticks([np.log(v) for v in (400, 600, 800, 1200, 2000)], ["400", "600", "800", "1200", "2000"])
ax.text(np.log(36), np.log(1500), f"面积翻倍,报价约 ×{2 ** c1:.2f}\n斜率 b={c1:.2f}", fontsize=10.5, color=GRAY)
ax.set_xlabel("面积(㎡,对数刻度)")
ax.set_ylabel("挂牌总价(万元,对数刻度)")
ax.set_title("面积与报价:对数刻度下一条直线,一个变量解释 84%", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/03-area-scatter.png")
plt.close(fig)
print(f"slope={c1:.3f}")

# ---------- 04 成绩单 ----------
names = ["全猜中位数", "小区×面积档\n分组中位", "多特征线性回归", "只用面积\n一条直线"]
vals = [0.2790, 0.2126, 0.1184, 0.1140]
pct = [f"±{np.expm1(v):.0%}" for v in vals]
colors = ["#898781", "#898781", "#898781", BLUE]
fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=150)
ys_ = np.arange(len(names))[::-1]
ax.barh(ys_, vals, height=0.58, color=colors)
for yy, v, p in zip(ys_, vals, pct):
    ax.text(v + 0.004, yy, f"{v:.3f}  ({p})", va="center", fontsize=10.5, color=INK)
ax.set_yticks(ys_, names)
ax.set_xlim(0, 0.33)
ax.set_xlabel("log-RMSE(越低越好;括号内 ≈ 典型偏差幅度)")
ax.set_title("成绩单:122 套上,最简单的一条直线赢了所有花哨", loc="left", pad=10)
style(ax, ygrid=False)
ax.grid(axis="x", color=GRID, lw=0.7)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(f"{OUT}/04-scores.png")
plt.close(fig)

# ---------- 05 留一报价 ----------
lo, hi, true = 670, 682, 610
fig, ax = plt.subplots(figsize=(7.2, 2.9), dpi=150)
ax.barh(0, hi - lo, left=lo, height=0.34, color="#cde2fb", edgecolor=BLUE, lw=1.2)
for v, lab in ((670, "分组 670"), (680, "中位 680"), (682, "回归 682")):
    ax.axvline(v, color=BLUE, lw=1.1)
ax.axvline(true, color=ORANGE, lw=2, ls=(0, (4, 3)))
ax.text((lo + hi) / 2, 0.36, "模型位置 670–682 万", ha="center", fontsize=11,
        color=BLUE, fontweight="bold")
ax.text(true, -0.44, "房主实际挂牌 610 万\n(留一考试,模型没见过这套)", ha="center", fontsize=10.5, color=ORANGE)
ax.set_xlim(540, 760)
ax.set_ylim(-0.75, 0.75)
ax.set_yticks([])
ax.set_xlabel("价格(万元)")
ax.set_title("「给你家出价」:东南小区 2室1厅 61.6㎡ 中间楼层", loc="left", pad=10)
ax.xaxis.grid(color=GRID, lw=0.7)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(f"{OUT}/05-predict.png")
plt.close(fig)

print("done:", OUT)