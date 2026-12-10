# -*- coding: utf-8 -*-
"""自家片区配图(5 张):CDP 实操版文章。dataviz 调色板,light 模式。"""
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
OUT = "/home/huangbin/articles/columns/science/2026-12-10-web-house-price/imgs"

# 片区数据(与 analyze_local.py 同口径)
df = pd.read_csv("/tmp/mm-house/new.csv", encoding="gb18030", low_memory=False)
HOME = 1111027375945
xy = df.groupby("Cid")[["Lng", "Lat"]].first()
dist = np.sqrt(((xy - xy.loc[HOME]) * np.array([85.4, 111])) ** 2).sum(axis=1)
near = dist[dist <= 1.5].index
d = df[df["Cid"].isin(near)].copy()
d = d[(d["totalPrice"] >= 10) & (d["square"] >= 5) & (d["square"] <= 2000)]
fl = d["floor"].str.extract(r'^(?P<fhi>[高中低顶底])\s*(?P<flvl>\d+)')
d = d.loc[fl["fhi"].notna()].copy()
d["tradeTime"] = pd.to_datetime(d["tradeTime"])
d["year"] = d["tradeTime"].dt.year
y = d["totalPrice"].values


def style(ax, ygrid=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if ygrid:
        ax.grid(axis="y", color=GRID, lw=0.7)
        ax.set_axisbelow(True)


# ---------- 01 片区成交价直方图 ----------
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
ax.hist(y, bins=40, color="#3987e5", edgecolor="#fcfcfb", lw=0.6)
med_v, mean_v = np.median(y), y.mean()
ax.axvline(med_v, color=MUTED, lw=1.6, ls=(0, (4, 3)))
ax.axvline(mean_v, color=ORANGE, lw=2)
ax.annotate(f"中位数 {med_v:.0f} 万\n(一半的房子比它便宜)", xy=(med_v, 300),
            xytext=(med_v + 130, 330), color=GRAY, fontsize=10.5,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
ax.annotate(f"均值 {mean_v:.0f} 万\n(被尾巴拉高)", xy=(mean_v, 210),
            xytext=(mean_v + 90, 235), color=ORANGE, fontsize=10.5,
            arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1))
ax.set_xlabel("成交总价(万元)")
ax.set_ylabel("套数")
ax.set_title(f"抓回来的片区数据:{len(d):,} 套成交,还是一条右偏的尾巴", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/01-price-hist.png")
plt.close(fig)

# ---------- 02 年度中位价 ----------
yr = d.groupby("year")["totalPrice"].agg(["size", "median"])
yr = yr[yr["size"] >= 30]
fig, ax = plt.subplots(figsize=(7.2, 3.9), dpi=150)
ax.plot(yr.index, yr["median"], color=BLUE, lw=2, marker="o", ms=8,
        markerfacecolor="#fcfcfb", markeredgewidth=2, markeredgecolor=BLUE)
for yr_, row in yr.iterrows():
    ax.annotate(f"{row['median']:.0f}", xy=(yr_, row["median"]),
                xytext=(0, 9), textcoords="offset points", ha="center", fontsize=10, color=INK)
ax.set_xticks(yr.index, [f"{int(y_)} 年" for y_ in yr.index])
ax.set_ylabel("年度成交中位价(万元)")
ax.set_ylim(100, 460)
ax.set_title("行情是最凶的变量:片区中位价 2011 年 130 万 → 2017 年 400 万(×3)", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/02-year-trend.png")
plt.close(fig)

# ---------- 03 面积-总价(log-log) ----------
lg_sq, lg_tp = np.log(d["square"]), np.log(d["totalPrice"])
c1, c0 = np.polyfit(lg_sq, lg_tp, 1)
fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=150)
ax.scatter(lg_sq, lg_tp, s=14, color="#86b6ef", alpha=0.5, lw=0)
xs = np.linspace(lg_sq.min(), lg_sq.max(), 50)
ax.plot(xs, c0 + c1 * xs, color=BLUE, lw=2)
ax.set_xticks([np.log(v) for v in (30, 50, 100, 150, 250)], ["30", "50", "100", "150", "250"])
ax.set_yticks([np.log(v) for v in (100, 200, 300, 600, 1000)], ["100", "200", "300", "600", "1000"])
ax.text(np.log(33), np.log(700), f"面积翻倍,总价约 ×{2 ** c1:.2f}", fontsize=10.5, color=GRAY)
ax.set_xlabel("面积(㎡,对数刻度)")
ax.set_ylabel("成交总价(万元,对数刻度)")
ax.set_title("面积与总价:对数刻度下一条直线", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/03-area-scatter.png")
plt.close(fig)
print(f"斜率 {c1:.3f}")

# ---------- 04 成绩单(含全市模型对照) ----------
names = ["全猜中位数", "只用面积\n一条直线", "按年份分组\n猜中位数", "年份×面积档\n分组中位数",
         "片区线性回归\n(2,964 套)", "全市线性模型\n(31.7 万套)", "作弊:\n误用单价列"]
vals = [0.4281, 0.3447, 0.3013, 0.1878, 0.1805, 0.2908, 0.0001]
pct = [f"±{np.expm1(v):.0%}" if v > 0.01 else "±0%" for v in vals]
colors = [BLUE, BLUE, BLUE, BLUE, BLUE, "#898781", RED]
fig, ax = plt.subplots(figsize=(7.2, 4.8), dpi=150)
ys_ = np.arange(len(names))[::-1]
ax.barh(ys_, vals, height=0.62, color=colors)
for yy, v, p, nm in zip(ys_, vals, pct, names):
    if nm.startswith("作弊"):
        ax.text(0.012, yy, f"{v:.4f} ({p}) —— 分数好到离谱,是答案溜进来了",
                va="center", fontsize=10, color=RED, fontweight="bold")
    else:
        ax.text(v + 0.006, yy, f"{v:.3f}  ({p})", va="center", fontsize=10, color=INK)
ax.set_yticks(ys_, names)
ax.set_xlim(0, 0.56)
ax.set_xlabel("log-RMSE(越低越好;括号内 ≈ 典型偏差幅度)")
ax.set_title("成绩单:2,964 套近邻数据,赢了 31.7 万套全市数据", loc="left", pad=10)
style(ax, ygrid=False)
ax.grid(axis="x", color=GRID, lw=0.7)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(f"{OUT}/04-scores.png")
plt.close(fig)

# ---------- 05 留一预测:给你家出价 ----------
pred, true = 317, 375
lo, hi = pred / 1.22, pred * 1.22
fig, ax = plt.subplots(figsize=(7.2, 2.9), dpi=150)
ax.barh(0, hi - lo, left=lo, height=0.34, color="#cde2fb", edgecolor=BLUE, lw=1.2)
ax.axvline(pred, color=BLUE, lw=2)
ax.axvline(true, color=ORANGE, lw=2, ls=(0, (4, 3)))
ax.text(pred, 0.34, f"模型预测 {pred} 万", ha="center", fontsize=11, color=BLUE, fontweight="bold")
ax.text(true, -0.42, f"真实成交 {true} 万\n(2017-12,偏差 −15%)", ha="center", fontsize=10.5, color=ORANGE)
ax.text(hi + 4, 0.0, f"模型区间\n{lo:.0f}–{hi:.0f} 万\n(±20%)", fontsize=9.5, color=GRAY, va="center")
ax.set_xlim(180, 470)
ax.set_ylim(-0.75, 0.75)
ax.set_yticks([])
ax.set_xlabel("价格(万元)")
ax.set_title("「给你家出价」实算:71 ㎡、1 居、高楼层、2017 年冬", loc="left", pad=10)
ax.xaxis.grid(color=GRID, lw=0.7)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(f"{OUT}/05-predict.png")
plt.close(fig)

print("done:", OUT)
