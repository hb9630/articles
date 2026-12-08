# -*- coding: utf-8 -*-
"""特征表格 → 图片（公众号不渲染 markdown 表格）。
沿用系列规范：白底、表头蓝底白字、数据居中、乘客列左对齐、one-hot 的 1 加粗。"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

BLUE, INK, INK2, GRID, BASE = "#257de0", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
          "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"]:
    try:
        fm.fontManager.addfont(f)
    except Exception:
        pass
plt.rcParams.update({"font.family": "Noto Sans CJK SC", "axes.unicode_minus": False,
                     "figure.facecolor": "white"})

HEAD = ["乘客", "女=1", "舱位", "年龄", "亲属数", "票价", "Mr", "Mrs", "Miss", "Master", "罕见"]
ROWS = [
    ["Braund, Mr.",      "0", "3", "22", "1", "7.25",   "1", "0", "0", "0", "0"],
    ["Cumings, Mrs.",    "1", "1", "38", "1", "71.28",  "0", "1", "0", "0", "0"],
    ["Heikkinen, Miss.", "1", "3", "26", "0", "7.93",   "0", "0", "1", "0", "0"],
    ["Palsson, Master.", "0", "3", "2",  "4", "21.08",  "0", "0", "0", "1", "0"],
]
SOLO = ["0", "0", "1", "0"]

def draw(path, extra=None):
    cols = HEAD + ([extra] if extra else [])
    data = [r + ([SOLO[i]] if extra else []) for i, r in enumerate(ROWS)]
    ncol, nrow = len(cols), len(data) + 1
    cw = [1.55] + [0.62] * (ncol - 6) + [0.66, 0.72, 0.72, 0.85, 0.72] + ([0.95] if extra else [])
    if extra:
        cw = [1.55, 0.62, 0.62, 0.62, 0.75, 0.7] + [0.58, 0.6, 0.62, 0.78, 0.68, 0.98]
    W = sum(cw)
    fig, ax = plt.subplots(figsize=(6.9, 1.5), dpi=200)
    ax.set_xlim(0, W); ax.set_ylim(0, nrow); ax.set_axis_off()

    def cell(x, y, w, h, text, bold=False, fill=None, color=INK):
        if fill:
            ax.add_patch(plt.Rectangle((x, y), w, h, fc=fill, ec="none", zorder=0))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=10.5, color=color, fontweight="bold" if bold else "normal", zorder=2)

    x = 0
    for j, c in enumerate(cols):  # 表头
        cell(x, nrow - 1, cw[j], 1, c, bold=True, fill=BLUE, color="white")
        x += cw[j]
    for i, row in enumerate(data):  # 数据行
        x = 0
        for j, v in enumerate(row):
            is_one = v == "1" and j >= 6
            if i % 2 == 1:
                ax.add_patch(plt.Rectangle((x, nrow - 2 - i), cw[j], 1, fc="#f4f8fd", ec="none", zorder=0))
            if j == 0:
                ax.text(x + 0.12, nrow - 1.5 - i, v, ha="left", va="center",
                        fontsize=10, color=INK, zorder=2)
            else:
                cell(x, nrow - 2 - i, cw[j], 1, v, bold=is_one,
                     color=BLUE if is_one else INK)
            x += cw[j]
    # 网格线
    x = 0
    for j in range(ncol + 1):
        ax.plot([x, x], [0, nrow], color=GRID, lw=0.8, zorder=1)
        if j < ncol:
            x += cw[j]
    for i in range(nrow + 1):
        ax.plot([0, W], [i, i], color=GRID, lw=0.8, zorder=1)
    ax.plot([0, W], [nrow, nrow], color=BLUE, lw=2.2, zorder=3)
    ax.plot([0, W], [0, 0], color=BLUE, lw=1.4, zorder=3)

    fig.savefig(path, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("已生成", path)

draw("imgs/03-table-onehot.png")
draw("imgs/05-table-solo.png", extra="独自上船")

# ============ 成绩表 ============
rows3 = [
    ("上一篇的两层树（5 个原始特征）", "77.0", False),
    ("加五列称谓", "76.6，不涨", False),
    ("称谓 + 独自上船（收走亲属数）", "78.2", False),
    ("再加幸运家庭查询，交给森林", "80.6", True),
    ("（参照：公认天花板 0.82 上下）", "", False),
]
fig, ax = plt.subplots(figsize=(6.9, 2.3), dpi=200)
W, H = 5.6, 1.0
ax.set_xlim(0, W); ax.set_ylim(0, len(rows3) + 1); ax.set_axis_off()
ax.add_patch(plt.Rectangle((0, len(rows3)), W, 1, fc=BLUE, ec="none", zorder=0))
ax.text(0.18, len(rows3) + 0.5, "版本", ha="left", va="center", fontsize=11.5, color="white", fontweight="bold")
ax.text(W - 0.18, len(rows3) + 0.5, "判卷", ha="right", va="center", fontsize=11.5, color="white", fontweight="bold")
for i, (name, score, bold) in enumerate(rows3):
    y = len(rows3) - 1 - i
    if i % 2 == 1:
        ax.add_patch(plt.Rectangle((0, y), W, 1, fc="#f4f8fd", ec="none", zorder=0))
    ax.text(0.18, y + 0.5, name, ha="left", va="center", fontsize=11,
            color=INK, fontweight="bold" if bold else "normal", zorder=2)
    ax.text(W - 0.18, y + 0.5, score, ha="right", va="center", fontsize=12,
            color=BLUE if bold else INK, fontweight="bold" if bold else "normal", zorder=2)
for i in range(len(rows3) + 2):
    ax.plot([0, W], [i - 0.5, i - 0.5], color=GRID, lw=0.8, zorder=1)
ax.plot([0, W], [len(rows3) + 0.5, len(rows3) + 0.5], color=BLUE, lw=2.2, zorder=3)
ax.plot([0, W], [-0.5, -0.5], color=BLUE, lw=1.4, zorder=3)
fig.savefig("imgs/07-table-score.png", bbox_inches="tight", pad_inches=0.06)
plt.close(fig)
print("已生成 imgs/07-table-score.png")
