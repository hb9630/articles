# -*- coding: utf-8 -*-
"""泰坦尼克公众号文章配图 — 按 dataviz 规范：白底、细柱、数据端 4px 圆角（像素精确）、
柱尖直接标值（文字用文本色）、细实线网格、单系列不出图例。
圆角半径按像素换算且不超过柱宽/厚的一半，杜绝鼓包导致的宽窄不一。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
import matplotlib.patches as mpatches
import matplotlib.font_manager as fm

# ---- 调色板（已过 validate_palette.js：蓝红 CVD ΔE 24.8）----
BLUE, RED = "#257de0", "#dc3c3d"
BLUE_LIGHT = "#9dc8f7"          # 区间段（同色系浅一档）
INK, INK2, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
          "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"]:
    try: fm.fontManager.addfont(f)
    except Exception: pass
plt.rcParams.update({
    "font.family": "Noto Sans CJK SC", "axes.unicode_minus": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
})

R_PX = 4  # 数据端圆角：4 像素

def _px(ax, n):
    """把 n 像素换算成 (x, y) 各自的数据单位（须在 set_xlim/ylim 之后调用）。"""
    inv = ax.transData.inverted()
    x0, y0 = inv.transform((0, 0)); x1, y1 = inv.transform((n, n))
    return abs(x1 - x0), abs(y1 - y0)

def hbar(ax, y, w, h, color, x0=0, r_px=R_PX):
    """横向柱：基线端方角、数据端 r_px 圆角，半径 ≤ 半厚。"""
    rx, ry = _px(ax, r_px)
    ry = min(ry, h / 2); rx = min(rx, w / 2, ry * (_px(ax, 1)[0] / _px(ax, 1)[1]))
    p = Path([(x0, y-h/2), (x0+w-rx, y-h/2), (x0+w, y-h/2), (x0+w, y-h/2+ry),
              (x0+w, y+h/2-ry), (x0+w, y+h/2), (x0+w-rx, y+h/2), (x0, y+h/2), (x0, y-h/2)],
             [Path.MOVETO, Path.LINETO, Path.CURVE3, Path.CURVE3,
              Path.LINETO, Path.CURVE3, Path.CURVE3, Path.LINETO, Path.CLOSEPOLY])
    ax.add_patch(mpatches.PathPatch(p, facecolor=color, lw=0))

def vbar(ax, x, h, w, color, r_px=R_PX, y0=0, square_top=False):
    """纵向柱：底部方角、顶端 r_px 圆角（square_top=True 时顶端也方角），半径 ≤ 半宽。"""
    top = y0 + h
    if square_top or r_px == 0:
        p = Path([(x-w/2, y0), (x-w/2, top), (x+w/2, top), (x+w/2, y0), (x-w/2, y0)],
                 [Path.MOVETO, Path.LINETO, Path.LINETO, Path.LINETO, Path.CLOSEPOLY])
    else:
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

def heading(fig, ax, title, subtitle):
    fig.suptitle(title, x=0.02, ha="left", fontsize=16.5, color=INK, fontweight="bold")
    ax.set_title(subtitle, loc="left", fontsize=11, color=INK2, pad=8)
    fig.tight_layout(rect=[0, 0, 1, 0.93])

# ============ 图 1：最终判卷成绩单（横向柱，单系列蓝） ============
# 数字来自 score_test.py：418 行真实答案（titanic3 找回）判卷
fig, ax = plt.subplots(figsize=(6.9, 4.4), dpi=200)
rows = [  # (标签, 值, 柱尖标注, 释义小字)
    ("决策树（3 层）", 77.5, "77.5", "多问一层"),
    ("决策树（2 层）", 77.0, "77.0", "正文构造的那棵"),
    ("一条性别规则", 76.6, "76.6", "女性生还，男性遇难"),
    ("随机森林（100 棵）", 74.4, "74.4", "两处随机 + 投票"),
    ("决策树（不限深）", 73.2, "73.2", "练习 98 分的背题之王"),
    ("全猜「遇难」", 62.2, "62.2", "不建模的底线"),
]
H = 20 / 72
ax.set_xlim(0, 92); ax.set_ylim(-0.6, len(rows) - 0.4)
for i, (name, v, lab, sub) in enumerate(rows):
    y = len(rows) - 1 - i
    hbar(ax, y, v, H * 0.45, BLUE)
    ax.text(v + 1.6, y, lab, ha="left", va="center", fontsize=15,
            color=INK, fontweight="bold")
    ax.text(1.2, y - 0.26, sub, ha="left", va="center", fontsize=10.5, color=INK2)
ax.set_yticks([len(rows)-1-i for i in range(len(rows))])
ax.set_yticklabels([r[0] for r in rows], fontsize=13, color=INK)
ax.set_xticks([0, 25, 50, 75]); ax.set_xticklabels(["0", "25%", "50%", "75%"])
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
style(ax)
heading(fig, ax, "最终判卷：418 人逐个对答案", "同一套 5 个特征、全部在 891 行上训练 · 按历史整理出的真实结局打分")
fig.savefig("chart_scores.png", bbox_inches="tight"); plt.close(fig)

# ============ 图 2：舱位 × 性别生还率（纵向柱，单系列） ============
fig, ax = plt.subplots(figsize=(6.9, 4.05), dpi=200)
cats = [("一等舱\n女性", 96.8), ("二等舱\n女性", 92.1), ("三等舱\n女性", 50.0),
        ("一等舱\n男性", 36.9), ("二等舱\n男性", 15.7), ("三等舱\n男性", 13.5)]
ax.set_xlim(-0.6, len(cats) - 0.4); ax.set_ylim(0, 106)
for i, (name, v) in enumerate(cats):
    vbar(ax, i, v, 0.36, BLUE)
    ax.text(i, v + 2.5, f"{v}%", ha="center", va="bottom", fontsize=14.5,
            color=INK, fontweight="bold")
ax.set_xticks(range(len(cats))); ax.set_xticklabels([c[0] for c in cats], fontsize=13, color=INK)
ax.set_yticks([0, 25, 50, 75]); ax.set_yticklabels(["0", "25%", "50%", "75%"])
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
style(ax)
heading(fig, ax, "同一艘船上，生死各不相同", "训练集 891 名乘客的生还率 · 按舱位与性别分组，从高到低")
fig.savefig("chart_survival.png", bbox_inches="tight", pad_inches=0.2); plt.close(fig)

# ============ 图 3：按同船亲属数逐档（纵向柱，Géron RelativesOnboard 表精确值） ============
fig, ax = plt.subplots(figsize=(6.9, 3.8), dpi=200)
fam = [("独自上船", 30.4), ("带 1 位\n亲属", 55.3), ("带 2 位\n亲属", 57.8),
       ("带 3 位\n亲属", 72.4), ("带 4 位\n亲属", 20.0), ("带 5 位\n亲属", 13.6)]
ax.set_xlim(-0.6, len(fam) - 0.4); ax.set_ylim(0, 84)
for i, (name, v) in enumerate(fam):
    vbar(ax, i, v, 0.42, BLUE)
    ax.text(i, v + 2.5, f"{v}%", ha="center", va="bottom", fontsize=14,
            color=INK, fontweight="bold")
ax.set_xticks(range(len(fam))); ax.set_xticklabels([f[0] for f in fam], fontsize=12.5, color=INK)
ax.set_yticks([0, 25, 50, 75]); ax.set_yticklabels(["0", "25%", "50%", "75%"])
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
style(ax)
heading(fig, ax, "拖家带口，反而更容易活", "训练集 891 名乘客的生还率 · 按同船亲属数逐档")
fig.savefig("chart_family.png", bbox_inches="tight", pad_inches=0.2); plt.close(fig)

# ============ 图 4：真实学出的决策树（891 行训练，自上而下分叉） ============
# 结构与数字来自 train_tree.py 实际输出（DecisionTreeClassifier, max_depth=2）：
# 根=Sex；男分支问 Age<=6.5；女分支问 Pclass<=2.5（一/二等舱）
fig, ax = plt.subplots(figsize=(6.9, 5.0), dpi=200)
ax.set_xlim(0, 10); ax.set_ylim(0, 6.75); ax.set_axis_off()

Q_FILL, Q_EDGE = "#dceafc", "#257de0"   # 问题节点：蓝系浅底
G_FILL, G_DOT  = "#e6f6e8", "#0aac23"   # 生还叶：good 色系
R_FILL, R_DOT  = "#fdeaea", "#dc3c3d"   # 遇难叶：critical 色系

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

# 根（891 人）→ 两问 → 四叶（叶子数字为真实训练结果）
node(5.0, 5.95, 2.6, 0.85, ["是女性吗？"], Q_FILL, Q_EDGE)
node(2.5, 3.85, 2.7, 0.85, ["年龄 ≤ 6.5 岁吗？"], Q_FILL, Q_EDGE)
node(7.5, 3.85, 2.7, 0.85, ["是一等或二等舱吗？"], Q_FILL, Q_EDGE)
node(1.25, 1.2, 2.3, 1.7, ["预测：生还", "生还率 66.7%", "24 名小男孩，16 人活"],
     G_FILL, dot=G_DOT)
node(3.72, 1.2, 2.3, 1.7, ["预测：遇难", "生还率 16.8%", "553 人里，93 人活"],
     R_FILL, dot=R_DOT)
node(6.28, 1.2, 2.3, 1.7, ["预测：生还", "生还率 94.7%", "170 人里，161 人活"],
     G_FILL, dot=G_DOT)
node(8.75, 1.2, 2.3, 1.7, ["预测：遇难", "生还率 50.0%", "72 对 72，平局判遇难"],
     R_FILL, dot=R_DOT)

branch(5.0, 5.5, 2.5, 4.3, "否（男性）")
branch(5.0, 5.5, 7.5, 4.3, "是（女性）")
branch(2.5, 3.4, 1.25, 2.07, "是（小孩）")
branch(2.5, 3.4, 3.72, 2.07, "否")
branch(7.5, 3.4, 6.28, 2.07, "是")
branch(7.5, 3.4, 8.75, 2.07, "否（三等舱）")

fig.suptitle("机器自己学出来的决策树", x=0.02, ha="left", fontsize=16.5,
             color=INK, fontweight="bold")
ax.set_title("三个问题全部由算法从 891 行数据里挑出 · 从上往下问，走到叶子出结论",
             loc="left", fontsize=11, color=INK2, pad=8)
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig("chart_tree.png", bbox_inches="tight", pad_inches=0.2); plt.close(fig)

# ============ 图 5：树越深越会背（891 练习 vs 418 期末真判） ============
# 数据来自 score_test.py 深度扫描（891 行训练，418 行对回历史名单判卷）
fig, ax = plt.subplots(figsize=(6.9, 4.1), dpi=200)
depths = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "不限\n(22 层)"]
train_s = [78.7, 79.6, 82.7, 83.5, 84.1, 86.9, 87.9, 88.8, 90.0, 91.1, 98.0]
test_s  = [76.6, 77.0, 77.5, 76.8, 77.0, 76.8, 75.4, 76.1, 76.1, 75.1, 73.2]
x = range(len(depths))
ax.plot(x, train_s, "-o", color=INK2, lw=2, ms=4.5)
ax.plot(x, test_s, "-o", color=BLUE, lw=2.4, ms=4.5)
ax.axhline(62.2, color=BASE, lw=1.2, ls=(0, (4, 3)))
ax.text(0.02, 63.3, "全猜「遇难」的底线 62.2%", fontsize=10, color=INK2)
# 末端点标值与线名
ax.text(len(depths)-1 + 0.25, train_s[-1], "98.0", ha="left", va="center",
        fontsize=13, color=INK, fontweight="bold")
ax.text(len(depths)-1 + 0.25, test_s[-1], "73.2", ha="left", va="center",
        fontsize=13, color=BLUE, fontweight="bold")
ax.text(len(depths)-1 + 0.25, 90.5, "练习题", ha="left", va="center", fontsize=10.5, color=INK2)
ax.text(len(depths)-1 + 0.25, 78.8, "期末大考", ha="left", va="center", fontsize=10.5, color=BLUE)
ax.set_xlim(-0.5, len(depths) + 1.3); ax.set_ylim(55, 103)
ax.set_xticks(list(x)); ax.set_xticklabels(depths, fontsize=11.5, color=INK)
ax.set_yticks([60, 70, 80, 90, 100]); ax.set_yticklabels(["60", "70", "80", "90", "100%"])
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
style(ax)
heading(fig, ax, "越深越会背：练习题 98 分，期末大考只剩 73",
        "891 行上训练、418 行上判卷 · 同一种算法，只改「最多问几层」")
fig.savefig("chart_depth.png", bbox_inches="tight", pad_inches=0.2); plt.close(fig)

print("5 charts done")
