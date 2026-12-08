# -*- coding: utf-8 -*-
"""续集配图 — 规范沿用上篇 make_charts.py：白底、细柱、数据端 4px 圆角、
柱尖直接标值（文本色）、细实线网格、单系列蓝、状态红仅「遇难」语义。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
import matplotlib.patches as mpatches
import matplotlib.font_manager as fm

BLUE, RED = "#257de0", "#dc3c3d"
INK, INK2, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
          "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"]:
    try:
        fm.fontManager.addfont(f)
    except Exception:
        pass
plt.rcParams.update({
    "font.family": "Noto Sans CJK SC", "axes.unicode_minus": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
})

R_PX = 4

def _px(ax, n):
    inv = ax.transData.inverted()
    x0, y0 = inv.transform((0, 0)); x1, y1 = inv.transform((n, n))
    return abs(x1 - x0), abs(y1 - y0)

def hbar(ax, y, w, h, color, x0=0, r_px=R_PX):
    rx, ry = _px(ax, r_px)
    ry = min(ry, h / 2); rx = min(rx, w / 2, ry * (_px(ax, 1)[0] / _px(ax, 1)[1]))
    p = Path([(x0, y-h/2), (x0+w-rx, y-h/2), (x0+w, y-h/2), (x0+w, y-h/2+ry),
              (x0+w, y+h/2-ry), (x0+w, y+h/2), (x0+w-rx, y+h/2), (x0, y+h/2), (x0, y-h/2)],
             [Path.MOVETO, Path.LINETO, Path.CURVE3, Path.CURVE3,
              Path.LINETO, Path.CURVE3, Path.CURVE3, Path.LINETO, Path.CLOSEPOLY])
    ax.add_patch(mpatches.PathPatch(p, facecolor=color, lw=0))

def vbar(ax, x, h, w, color, r_px=R_PX, y0=0):
    top = y0 + h
    rx, ry = _px(ax, r_px)
    rx = min(rx, w / 2); ry = min(ry, h, rx * (_px(ax, 1)[1] / _px(ax, 1)[0]))
    p = Path([(x-w/2, y0), (x-w/2, top-ry), (x-w/2, top), (x-w/2+rx, top),
              (x+w/2-rx, top), (x+w/2, top), (x+w/2, top-ry), (x+w/2, y0), (x-w/2, y0)],
             [Path.MOVETO, Path.LINETO, Path.CURVE3, Path.CURVE3,
              Path.LINETO, Path.CURVE3, Path.CURVE3, Path.LINETO, Path.CLOSEPOLY])
    ax.add_patch(mpatches.PathPatch(p, facecolor=color, lw=0))

def style(ax):
    for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE); ax.spines["bottom"].set_linewidth(1)
    ax.tick_params(colors=INK2, labelsize=13, length=0)

def heading(fig, ax, title, subtitle, rect):
    fig.suptitle(title, x=0.02, ha="left", fontsize=16.5, color=INK, fontweight="bold")
    ax.set_title(subtitle, loc="left", fontsize=11, color=INK2, pad=8)
    fig.tight_layout(rect=rect)

# ============ 图 1：各称谓生还率（verify_writeup.py 实算，891 行） ============
fig, ax = plt.subplots(figsize=(6.9, 4.6), dpi=200)
ax.set_xlim(-0.5, 4.5); ax.set_ylim(0, 100)
vals = [79.2, 69.8, 57.5, 44.4, 15.7]
ticks = ["Mrs\n已婚女性\n125 人", "Miss\n未婚女性\n182 人",
         "Master\n小男孩（0–12 岁）\n40 人", "罕见称谓\n（其他）\n27 人", "Mr\n成年男性\n517 人"]
for x, v in enumerate(vals):
    vbar(ax, x, v, 0.52, BLUE)
    ax.text(x, v + 2.5, f"{v:.1f}%", ha="center", fontsize=13.5, color=INK, fontweight="bold")
ax.set_xticks(range(5)); ax.set_xticklabels(ticks, fontsize=10.5)
ax.set_yticks([0, 25, 50, 75, 100])
ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
style(ax)
ax.spines["bottom"].set_color(GRID)
heading(fig, ax, "把姓名里的称谓拆出来，生还率自己排成台阶",
        "891 名乘客按称谓分组 · 柱下为各组人数（Master = 当年对小男孩的专称）",
        rect=[0, 0, 1, 0.93])
fig.savefig("imgs/02-titles.png", bbox_inches="tight")
plt.close(fig)

# ============ 图 4：换了根问题的决策树（称谓+独乘 11 列，真实训练输出） ============
fig, ax = plt.subplots(figsize=(6.9, 5.0), dpi=200)
ax.set_xlim(0, 10); ax.set_ylim(0, 6.75); ax.set_axis_off()

Q_FILL, Q_EDGE = "#dceafc", "#257de0"
G_FILL, G_DOT  = "#e6f6e8", "#0aac23"
R_FILL, R_DOT  = "#fdeaea", "#dc3c3d"

def node(cx, cy, w, h, lines, fill, edge=None, dot=None):
    ax.add_patch(mpatches.FancyBboxPatch((cx-w/2, cy-h/2), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.14", fc=fill,
        ec=edge or "none", lw=1.4))
    if dot:
        ax.plot([cx-w/2+0.32], [cy+h/2-0.32], "o", ms=7, color=dot)
    if len(lines) == 1:
        ax.text(cx, cy, lines[0], ha="center", va="center", fontsize=13,
                color=INK, fontweight="bold")
    else:
        ax.text(cx + (0.25 if len(lines) > 2 else 0), cy + h/2 - 0.42, lines[0],
                ha="center", va="center", fontsize=13, color=INK, fontweight="bold")
        dy2 = -0.02 if len(lines) > 2 else 0.30
        ax.text(cx, cy + dy2, lines[1], ha="center", va="center", fontsize=9.5, color=INK2)
        if len(lines) > 2:
            ax.text(cx, cy - 0.34, lines[2], ha="center", va="center",
                    fontsize=9.5, color=INK2)

def branch(x1, y1, x2, y2, label, lab_dx=0.28):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=BASE, lw=1.4,
                                shrinkA=2, shrinkB=2, mutation_scale=14))
    ax.text((x1+x2)/2 + lab_dx, (y1+y2)/2, label, ha="left", va="center",
            fontsize=11.5, color=INK2)

node(5.0, 5.95, 2.6, 0.85, ["是 Mr 吗？"], Q_FILL, Q_EDGE)
node(2.5, 3.85, 2.9, 0.85, ["是一等或二等舱吗？"], Q_FILL, Q_EDGE)
node(7.5, 3.85, 2.9, 0.85, ["票价 ≤ 26.27 镑吗？"], Q_FILL, Q_EDGE)
node(1.25, 1.2, 2.3, 1.7, ["预测：生还", "生还率 88.1%", "202 人（妇女儿童为主）"],
     G_FILL, dot=G_DOT)
node(3.72, 1.2, 2.3, 1.7, ["预测：遇难", "生还率 48.3%", "172 人（三等舱为主）"],
     R_FILL, dot=R_DOT)
node(6.28, 1.2, 2.3, 1.7, ["预测：遇难", "生还率 10.0%", "390 名穷 Mr"],
     R_FILL, dot=R_DOT)
node(8.75, 1.2, 2.3, 1.7, ["预测：遇难", "生还率 33.1%", "127 名富 Mr"],
     R_FILL, dot=R_DOT)

branch(5.0, 5.5, 2.5, 4.3, "否（女性、小男孩…）", lab_dx=-1.55)
branch(5.0, 5.5, 7.5, 4.3, "是（517 名成年男性）", lab_dx=0.22)
branch(2.5, 3.4, 1.25, 2.07, "是", lab_dx=-0.32)
branch(2.5, 3.4, 3.72, 2.07, "否（三等舱）")
branch(7.5, 3.4, 6.28, 2.07, "是（便宜票）", lab_dx=-0.85)
branch(7.5, 3.4, 8.75, 2.07, "否")

fig.suptitle("换了根问题的决策树", x=0.02, ha="left", fontsize=16.5,
             color=INK, fontweight="bold")
ax.set_title("称谓 + 独自上船递进去之后 · 还是两层，78.2 分 · 问题与数字为真实训练结果",
             loc="left", fontsize=11, color=INK2, pad=8)
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig("imgs/04-tree.png", bbox_inches="tight", pad_inches=0.2); plt.close(fig)

# ============ 图 3：最终成绩单（verify_features.py 实测） ============
fig, ax = plt.subplots(figsize=(6.9, 4.5), dpi=200)
rows = [  # 从上到下 = 三部曲时间顺序
    ("随机森林 · +幸运家庭", 80.6, "80.6"),
    ("两层树 · +称谓+独乘", 78.2, "78.2"),
    ("两层树 · 5 特征（上篇）", 77.0, "77.0"),
    ("一条性别规则", 76.6, "76.6"),
    ("随机森林（第一篇）", 74.4, "74.4"),
    ("全猜「遇难」", 62.2, "62.2"),
]
H = 20 / 72
n = len(rows)
ax.set_xlim(55, 85); ax.set_ylim(-0.6, 6.8)
for i, (label, v, txt) in enumerate(rows):
    y = n - 1 - i + 0.7
    hbar(ax, y, v - 55, H, BLUE)
    ax.text(v + 0.35, y, txt, va="center", fontsize=13, color=INK, fontweight="bold")
    ax.text(54.6, y, label, va="center", ha="right", fontsize=11.5, color=INK)
# 合法区间带 + 高手原型参照线（虚线放柱后）
ax.axvspan(78, 82, color="#f2f2f2", zorder=0)
ax.axvline(78, color=BASE, lw=1, ls=(0, (4, 3)), zorder=0.5)
ax.axvline(82, color=BASE, lw=1, ls=(0, (4, 3)), zorder=0.5)
ax.text(79, 6.5, "合法区间 78–82", ha="center", fontsize=10.5, color=INK2)

ax.set_xticks([55, 60, 65, 70, 75, 80, 85]); ax.set_yticks([])
ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(BASE); ax.spines["bottom"].set_linewidth(1)
ax.tick_params(colors=INK2, labelsize=12, length=0)
ax.set_xlabel("418 人测试集 · 判卷准确率（%）· 上下两篇全程只用决策树与随机森林",
              fontsize=10.5, color=INK2, labelpad=6)
fig.suptitle("从称谓到票号，77.0 涨到 80.6",
             x=0.02, ha="left", fontsize=16.5, color=INK, fontweight="bold")
ax.set_title("上篇机器挑问题，下篇人造特征 · 上下两篇用的都是这两样工具",
             loc="left", fontsize=11, color=INK2, pad=8)
fig.tight_layout(rect=[0, 0.04, 1, 0.93])
fig.savefig("imgs/05-final.png", bbox_inches="tight")
plt.close(fig)
print("已生成 imgs/05-final.png")
