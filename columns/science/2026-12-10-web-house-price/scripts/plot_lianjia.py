# -*- coding: utf-8 -*-
"""链家北京数据配图(4 张)。风格延续 dataviz 调色板,light 模式,Noto Sans CJK SC。"""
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

BLUE, ORANGE, RED, MUTED, GRID = "#2a78d6", "#eb6834", "#d03b3b", "#898781", "#e1e0d9"
INK, INK2 = "#0b0b0b", "#52514e"
OUT = "/home/huangbin/articles/columns/science/2026-12-10-house-price-regression/imgs"

# 数据与清洗(与 analyze_lianjia.py 同口径)
df = pd.read_csv("/tmp/mm-house/new.csv", encoding="gb18030", low_memory=False)
d = df[(df['totalPrice'] >= 10) & (df['square'] >= 5) & (df['square'] <= 2000)].copy()
for c in ['livingRoom', 'drawingRoom', 'bathRoom', 'constructionTime']:
    d[c] = pd.to_numeric(d[c], errors='coerce')
d = d[(d['constructionTime'] >= 1900) | (d['constructionTime'].isna())]
fl = d['floor'].str.extract(r'^(?P<fhi>[高中低顶底])\s*(?P<flvl>\d+)')
d = d.loc[fl['fhi'].notna()].copy()
d['tradeTime'] = pd.to_datetime(d['tradeTime'])
y = d['totalPrice'].values
print("行数:", len(d))


def style(ax, ygrid=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if ygrid:
        ax.grid(axis="y", color=GRID, lw=0.7)
        ax.set_axisbelow(True)


# ---------- 01 成交总价直方图(右偏) ----------
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
sub = y[y <= 1500]
cover = (y <= 1500).mean()
ax.hist(sub, bins=48, color="#3987e5", edgecolor="#fcfcfb", lw=0.6)
med_v, mean_v = np.median(y), y.mean()
peak = ax.get_ylim()[1]
ax.axvline(med_v, color=MUTED, lw=1.6, ls=(0, (4, 3)))
ax.axvline(mean_v, color=ORANGE, lw=2)
ax.annotate(f"中位数 {med_v:.0f} 万\n(一半的房子比它便宜)", xy=(med_v, peak * 0.80),
            xytext=(760, peak * 0.74), color=INK2, fontsize=10.5,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
ax.annotate(f"均值 {mean_v:.0f} 万\n(被豪宅尾巴拉高)", xy=(mean_v, peak * 0.52),
            xytext=(760, peak * 0.46), color=ORANGE, fontsize=10.5,
            arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1))
ax.text(1150, peak * 0.10, "最贵 1.8 亿\n(在轴外)", fontsize=9.5, color=MUTED, ha="center")
ax.set_xlim(0, 1500)
ax.set_xlabel(f"成交总价(万元;只画 1500 万以内,覆盖 {cover:.1%} 的成交)")
ax.set_ylabel("套数")
ax.set_title(f"{len(d):,} 套北京二手房的成交总价:一条右偏的长尾巴", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/01-price-hist.png")
plt.close(fig)

# ---------- 02 年度中位价(行情) ----------
yr = d.groupby(d['tradeTime'].dt.year)['totalPrice'].agg(['size', 'median'])
yr = yr[(yr['size'] >= 1000)]  # 2011-2017
fig, ax = plt.subplots(figsize=(7.2, 3.9), dpi=150)
ax.plot(yr.index, yr['median'], color=BLUE, lw=2, marker="o", ms=8,
        markerfacecolor="#fcfcfb", markeredgewidth=2, markeredgecolor=BLUE)
for yr_, row in yr.iterrows():
    ax.annotate(f"{row['median']:.0f}", xy=(yr_, row['median']),
                xytext=(0, 9), textcoords="offset points", ha="center", fontsize=10, color=INK)
ax.set_xticks(yr.index, [f"{int(y_)} 年" for y_ in yr.index])
ax.set_ylabel("年度成交中位价(万元)")
ax.set_ylim(120, 520)
ax.set_title("数据自带一轮大牛市:中位价 2011 年 155 万 → 2017 年 458 万(×3)", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/02-year-trend.png")
plt.close(fig)

# ---------- 03 面积-总价散点(log-log)+ 直线 ----------
rng = np.random.default_rng(7)
samp = rng.choice(len(d), 12000, replace=False)
ds = d.iloc[samp]
lg_sq, lg_tp = np.log(ds['square']), np.log(ds['totalPrice'])
c1, c0 = np.polyfit(lg_sq, lg_tp, 1)  # polyfit 返回 [斜率, 截距]
fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=150)
ax.scatter(lg_sq, lg_tp, s=8, color="#86b6ef", alpha=0.45, lw=0)
xs = np.linspace(np.log(10), np.log(400), 50)
ax.plot(xs, c0 + c1 * xs, color=BLUE, lw=2)
ax.set_xticks([np.log(v) for v in (20, 50, 100, 200, 400)], ["20", "50", "100", "200", "400"])
ax.set_yticks([np.log(v) for v in (50, 100, 300, 1000, 3000)], ["50", "100", "300", "1000", "3000"])
ax.text(np.log(24), np.log(1800), f"面积翻倍,总价约 ×{2 ** c1:.2f}\n(斜率 {c1:.2f},收益递减)", fontsize=10.5, color=INK2)
ax.set_xlabel("面积(㎡,对数刻度)")
ax.set_ylabel("成交总价(万元,对数刻度)")
ax.set_title("面积与总价:取对数后一条直线,大面积单价略降", loc="left", pad=10)
style(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/03-area-scatter.png")
plt.close(fig)
print(f"斜率 {c1:.3f} → 面积翻倍 ×{2 ** c1:.2f}")

# ---------- 04 成绩单 ----------
names = ["全猜中位数", "只用面积\n一条直线", "按小区分组\n猜中位数", "全属性线性\n(不含年份)",
         "小区×年份\n分组中位数", "全属性线性\n(含年份)", "作弊:\n误用单价列"]
vals = [0.5613, 0.4782, 0.4206, 0.3592, 0.3173, 0.2833, 0.0001]
pct = [f"±{np.expm1(v):.0%}" if v > 0.01 else "±0%" for v in vals]
colors = [BLUE] * 6 + [RED]
fig, ax = plt.subplots(figsize=(7.2, 4.8), dpi=150)
ys_ = np.arange(len(names))[::-1]
ax.barh(ys_, vals, height=0.62, color=colors)
for yy, v, p, nm in zip(ys_, vals, pct, names):
    if nm.startswith("作弊"):
        ax.text(0.012, yy, f"{v:.4f}  ({p}) —— 分数好到离谱,是答案溜进来了",
                va="center", fontsize=10, color=RED, fontweight="bold")
    else:
        ax.text(v + 0.008, yy, f"{v:.3f}  ({p})", va="center", fontsize=10, color=INK)
ax.set_yticks(ys_, names)
ax.set_xlim(0, 0.70)
ax.set_xlabel("log-RMSE(越低越好;括号内 ≈ 典型偏差幅度)")
ax.set_title("七种猜法的成绩单:好到离谱的 0.000,是答案溜进来了", loc="left", pad=10)
style(ax, ygrid=False)
ax.grid(axis="x", color=GRID, lw=0.7)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(f"{OUT}/04-scores.png")
plt.close(fig)

print("done:", OUT)
