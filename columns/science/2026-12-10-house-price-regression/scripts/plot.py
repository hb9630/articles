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
ax.hist(y / 1000, bins=40, color="#3987e5", edgecolor="#fcfcfb", lw=0.6)
mean_v, med_v = y.mean() / 1000, np.median(y) / 1000
ax.axvline(mean_v, color=ORANGE, lw=2)
ax.axvline(med_v, color=MUTED, lw=1.6, ls=(0, (4, 3)))
ax.annotate(f"均值 18.1 万\n(被豪宅拉高)", xy=(mean_v, ax.get_ylim()[1] * 0.86),
            xytext=(mean_v + 62, ax.get_ylim()[1] * 0.80), color=ORANGE, fontsize=10.5,
            arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1))
ax.annotate("中位数 16.3 万\n(一半房子比它便宜)", xy=(med_v, ax.get_ylim()[1] * 0.46),
            xytext=(med_v + 95, ax.get_ylim()[1] * 0.40), color=INK2, fontsize=10.5,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
ax.set_xlabel("成交价(千美元)")
ax.set_ylabel("套数")
ax.set_title("1460 套房的成交价分布:一条右偏的长尾巴", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/01-price-hist.png")
plt.close(fig)

# ---------- 02 OverallQual 分组中位价 ----------
g = df.groupby("OverallQual")["SalePrice"].agg(["count", "median"])
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
xs = g.index.values
vals = g["median"].values / 1000
ax.bar(xs, vals, color=BLUE, width=0.72)
for x, v in zip(xs, vals):
    ax.text(x, v + 8, f"{v * 1000:,.0f}", ha="center", fontsize=9, color=INK)
ax.set_xticks(xs, [f"{q} 分\n({g.loc[q, 'count']} 套)" for q in xs])
ax.set_xlabel("OverallQual 整体建造与装修质量评分(1–10,验收员打的分)")
ax.set_ylabel("组内成交价中位数(千美元)")
ax.set_title("先按质量分组,再数中位数:一道 8.6 倍的台阶", loc="left", pad=10)
ax.set_ylim(0, 480)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/02-qual-price.png")
plt.close(fig)

# ---------- 03 面积散点 + 回归线 + 离群点 ----------
fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=150)
ax.scatter(df["GrLivArea"], y / 1000, s=14, color="#86b6ef", alpha=0.55, lw=0)
A = np.vstack([np.ones(len(df)), df["GrLivArea"]]).T
coef, *_ = np.linalg.lstsq(A, y, rcond=None)
xx = np.array([0, df["GrLivArea"].max()])
ax.plot(xx, (coef[0] + coef[1] * xx) / 1000, color=BLUE, lw=2)
out = df[(df["GrLivArea"] > 4000) & (df["SalePrice"] < 300000)]
ax.scatter(out["GrLivArea"], out["SalePrice"] / 1000, s=52, facecolor="none",
           edgecolor=ORANGE, lw=1.8, zorder=5)
ax.annotate("4,676 平方英尺\n只卖 18.5 万", xy=(4676, 184.75), xytext=(3620, 380),
            fontsize=10, color=ORANGE, arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1))
ax.annotate("5,642 平方英尺\n16 万", xy=(5642, 160), xytext=(5000, 288),
            fontsize=10, color=ORANGE, arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1))
ax.text(150, 700, "一条最朴素的直线:每多 1 平方英尺 ≈ +107 美元", fontsize=10.5, color=INK2)
ax.set_xlabel("GrLivArea 地上居住面积(平方英尺;1,000 平方英尺 ≈ 93 平方米)")
ax.set_ylabel("成交价(千美元)")
ax.set_title("面积与价格:大体上一条直线,外加两个讲道理的例外", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/03-area-scatter.png")
plt.close(fig)

# ---------- 04 基线成绩单 ----------
names = ["全猜均值\n(一个数都不看)", "全猜中位数", "只用面积\n一条直线", "按质量分组\n猜组中位数",
         "质量×面积档\n猜组中位数", "全特征\n线性回归"]
vals = [0.4067, 0.3991, 0.2860, 0.2304, 0.2064, 0.1268]
pct = [f"±{np.expm1(v):.0%}" for v in vals]
fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=150)
ys_ = np.arange(len(names))[::-1]
ax.barh(ys_, vals, height=0.62, color=BLUE)
for yy, v, p in zip(ys_, vals, pct):
    ax.text(v + 0.006, yy, f"{v:.3f}  ({p})", va="center", fontsize=10, color=INK)
ax.set_yticks(ys_, names)
ax.set_xlim(0, 0.53)
ax.set_xlabel("log-RMSE(越低越好;括号内 ≈ 典型偏差幅度)")
ax.axvline(0.10, color=MUTED, lw=1.4, ls=(0, (4, 3)))
ax.text(0.101, 5.35, "0.10 = 高手线(±11%)", fontsize=9.5, color=INK2)
ax.set_title("六种猜法的期末成绩:特征用得越多,猜得越准", loc="left", pad=10)
style(ax, ygrid=False)
ax.grid(axis="x", color=GRID, lw=0.7)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(f"{OUT}/04-scores.png")
plt.close(fig)

# ---------- 05 2006-2010 年中位价 ----------
ys = df.groupby("YrSold")["SalePrice"].agg(["count", "median"])
fig, ax = plt.subplots(figsize=(7.2, 3.9), dpi=150)
ax.plot(ys.index, ys["median"] / 1000, color=BLUE, lw=2, marker="o", ms=8,
        markerfacecolor="#fcfcfb", markeredgewidth=2, markeredgecolor=BLUE)
for yr, row in ys.iterrows():
    ax.annotate(f"{row['median'] / 1000:.0f}", xy=(yr, row["median"] / 1000),
                xytext=(0, 9), textcoords="offset points", ha="center", fontsize=10, color=INK)
ax.set_xticks(ys.index, [f"{int(yr)} 年\n({int(c)} 套)" for yr, c in zip(ys.index, ys["count"])])
ax.set_ylabel("年度成交价中位数(千美元)")
ax.set_ylim(145, 175)
ax.set_title("数据自带一次真实下行:次贷危机中的大学城(2006→2010 中位数 −5.5%)",
             loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/05-years.png")
plt.close(fig)

print("done:", OUT)
