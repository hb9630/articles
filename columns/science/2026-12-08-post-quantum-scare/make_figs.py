# -*- coding: utf-8 -*-
"""后量子恐慌文章 · 配图生成（matplotlib，规范：白底 / 蓝 #257de0 / 红 #dc3c3d 仅危险语义 / Noto Sans CJK）"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import matplotlib.patches as mpatches
import numpy as np

plt.rcParams["font.family"] = "Noto Sans CJK SC"
plt.rcParams["svg.fonttype"] = "none"  # 保留中文字体名，便于审查

BLUE = "#257de0"
RED = "#dc3c3d"
INK = "#0b0b0b"
MUTED = "#52514e"
GRID = "#e1e0d9"
SURFACE = "#fcfcfb"

def style_ax(ax):
    ax.set_facecolor(SURFACE)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color("#c3c2b7")
    ax.tick_params(colors=MUTED, labelsize=10)
    ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)

def save(fig, name):
    fig.savefig(f"columns/science/2026-12-08-post-quantum-scare/imgs/{name}", dpi=150, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print("wrote imgs/" + name)

# ---------- 1. 本周消息串时间线 ----------
def fig_01():
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    rows = [
        ("11-30", "Anthropic 发布四篇格密码理论论文（含 Lean 形式化）", BLUE),
        ("11-30", "网络疯传「前沿 AI 破了 RSA-2048」——实为后量子格方案", RED),
        ("12-01", "Cloudflare 博客：《后量子加密仍然安全》", BLUE),
        ("12-02", "NSA 建议国家安全系统立即加速向后量子密码迁移", RED),
        ("12-03", "CISA/ONCD/NSA 联合表态；加密市场跌破 2 万亿美元", BLUE),
        ("12-03", "Cloudflare 时间表从 2029 提前到 2027", BLUE),
    ]
    y = 8.6
    for d, e, c in rows:
        ax.add_patch(mpatches.FancyBboxPatch((0.2, y-1.0), 0.7, 1.0,
            boxstyle="round,pad=0.02,rounding_size=0.12", fc=c, ec="none", alpha=0.9))
        ax.text(0.85, y-0.5, d, ha="center", va="center", color="white",
                fontsize=10, fontweight="bold")
        ax.add_patch(mpatches.FancyBboxPatch((1.1, y-0.95), 8.5, 0.95,
            boxstyle="round,pad=0.02,rounding_size=0.10", fc=SURFACE, ec=GRID, lw=1.0))
        ax.text(1.3, y-0.5, e, ha="left", va="center", color=INK, fontsize=10.5)
        y -= 1.35
    ax.text(5, 9.7, "本周消息串", ha="center", va="center", fontsize=14, fontweight="bold", color=INK)
    save(fig, "01-news-timeline.svg")

# ---------- 2. 锁与钥匙 ----------
def fig_02():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(5, 9.4, "公钥密码＝信箱", ha="center", fontsize=14, fontweight="bold", color=INK)
    # 信箱（公钥）—— 投信口公开
    ax.add_patch(mpatches.FancyBboxPatch((1.2, 4.6), 3.0, 2.2,
        boxstyle="round,pad=0.02,rounding_size=0.18", fc=BLUE, ec="none", alpha=0.12))
    ax.text(2.7, 5.7, "信箱（公钥）", ha="center", va="center", fontsize=11, fontweight="bold", color=BLUE)
    # 投信动作
    ax.annotate("", xy=(3.3, 6.2), xytext=(5.5, 7.2),
        arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=2))
    ax.text(6.2, 7.2, "任何人可投信", ha="left", va="center", fontsize=10.5, color=INK)
    # 私钥（只有你能开）
    ax.add_patch(mpatches.FancyBboxPatch((6.0, 4.6), 2.6, 2.2,
        boxstyle="round,pad=0.02,rounding_size=0.18", fc=RED, ec="none", alpha=0.12))
    ax.text(7.3, 5.7, "私钥（你）", ha="center", va="center", fontsize=11, fontweight="bold", color=RED)
    ax.annotate("", xy=(7.3, 6.2), xytext=(6.4, 5.2),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=2))
    ax.text(8.6, 5.2, "唯一能开箱", ha="left", va="center", fontsize=10.5, color=INK)
    # 说明
    ax.text(5, 3.6, "公钥像信箱投信口：任何人可投，只有私钥能开。",
        ha="center", fontsize=11, color=INK)
    ax.text(5, 2.6, "加密 = 锁 + 钥匙；公钥密码 = 公开锁 + 私钥。",
        ha="center", fontsize=11, color=MUTED)
    save(fig, "02-lock-key.svg")

# ---------- 3. RSA 分解难度 ----------
def fig_03():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    style_ax(ax)
    labels = ["小数字\n（95×87=8265）", "大数\n（600 位）"]
    vals = [1, 20]
    bars = ax.bar(labels, vals, color=[BLUE, "#9ec5f4"], width=0.5, zorder=3)
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+0.4, str(v) if v==1 else ">20",
            ha="center", va="bottom", fontsize=11, fontweight="bold", color=INK)
    ax.text(0, 0.2, "相乘秒算", ha="center", fontsize=9.5, color=MUTED)
    ax.text(1, 0.2, "分解需试到宇宙年龄", ha="center", fontsize=9.5, color=RED)
    ax.set_ylim(0, 24)
    ax.set_ylabel("所需时间（对数量级）", fontsize=10)
    ax.set_title("RSA：相乘秒算，分解极难", fontsize=13, fontweight="bold", color=INK, pad=12)
    save(fig, "03-rsa-scale.svg")

# ---------- 4. 量子计算机攻击目标 ----------
def fig_04():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    style_ax(ax)
    labels = ["RSA / ECC", "格密码（ML-KEM / ML-DSA）"]
    vals = [1, 8]
    bars = ax.bar(labels, vals, color=[RED, BLUE], width=0.5, zorder=3)
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+0.3, str(v), ha="center", va="bottom",
            fontsize=12, fontweight="bold", color=INK)
    ax.text(0, 0.2, "量子计算机先被咬", ha="center", fontsize=9.5, color=RED)
    ax.text(1, 0.2, "格密码最后（量子计算机更可能先破 RSA/ECC）", ha="center", fontsize=9.5, color=BLUE)
    ax.set_ylim(0, 10)
    ax.set_ylabel("需要量子比特的量级", fontsize=10)
    ax.set_title("量子计算机能咬谁：RSA/ECC 先，格密码最后",
        fontsize=13, fontweight="bold", color=INK, pad=12)
    save(fig, "04-quantum-targets.svg")

# ---------- 5. 先存后解 ----------
def fig_05():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(5, 9.2, "先存后解（harvest now, decrypt later）", ha="center",
        fontsize=13, fontweight="bold", color=INK)
    # 时间轴
    ax.plot([1, 9], [5, 5], color=GRID, lw=2, zorder=1)
    ax.plot([1, 9], [5, 5], color=RED, lw=2, zorder=2, alpha=0.5)
    steps = [
        (1.2, "今天", "截获并保存\n加密数据", BLUE),
        (4.5, "近十年", "密文持续积累", BLUE),
        (7.8, "将来", "量子计算机\n造出来后解密", RED),
    ]
    for x, t, d, c in steps:
        ax.add_patch(mpatches.Circle((x, 5), 0.32, fc=c, ec="white", lw=2, zorder=4))
        ax.text(x, 6.6, t, ha="center", fontsize=11, fontweight="bold", color=INK)
        ax.text(x, 3.6, d, ha="center", fontsize=10, color=INK)
    ax.text(5, 2.2, "数据一旦被存了十年，就等着被解——哪怕机器还没造出来。",
        ha="center", fontsize=11, color=INK)
    save(fig, "05-harvest-now.svg")

# ---------- 6. 换地基 ----------
def fig_06():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(5, 9.2, "后量子密码：换地基，不换锁", ha="center", fontsize=13,
        fontweight="bold", color=INK)
    # 旧地基
    ax.add_patch(mpatches.FancyBboxPatch((1.2, 5.2), 3.0, 2.0,
        boxstyle="round,pad=0.02,rounding_size=0.18", fc=RED, ec="none", alpha=0.10))
    ax.text(2.7, 6.2, "旧地基（被量子计算机啃得动）", ha="center", fontsize=11,
        fontweight="bold", color=RED)
    # 新地基
    ax.add_patch(mpatches.FancyBboxPatch((5.5, 5.2), 3.0, 2.0,
        boxstyle="round,pad=0.02,rounding_size=0.18", fc=BLUE, ec="none", alpha=0.14))
    ax.text(7.0, 6.2, "新地基（连量子计算机也啃不动）", ha="center", fontsize=11,
        fontweight="bold", color=BLUE)
    ax.annotate("", xy=(6.7, 5.6), xytext=(4.2, 5.6),
        arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.5, linestyle="--"))
    ax.text(5, 4.2, "换地基 ≠ 换锁", ha="center", fontsize=11, fontweight="bold", color=INK)
    ax.text(5, 2.6, "公钥密码的锁不变，地基换成格/编码/多变量/哈希签名。",
        ha="center", fontsize=11, color=MUTED)
    save(fig, "06-ground-swap.svg")

# ---------- 7. 12 月事件时间线 ----------
def fig_07():
    fig, ax = plt.subplots(figsize=(9, 4.2))
    rows = [
        ("11-30", "Anthropic 四篇格密码论文（含 Lean 形式化）", BLUE),
        ("12-01", "Cloudflare 博客：后量子加密仍然安全", BLUE),
        ("12-02", "NSA 建议立即加速向后量子密码迁移", RED),
        ("12-03", "CISA/ONCD/NSA 联合表态；加密市场跌破 2 万亿美元", BLUE),
        ("12-03", "Cloudflare 时间表提前到 2027；OpenAI/Anthropic 加速迁移", BLUE),
    ]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(5, 9.4, "12 月事件时间线", ha="center", fontsize=14, fontweight="bold", color=INK)
    y = 7.8
    for d, e, c in rows:
        ax.add_patch(mpatches.FancyBboxPatch((0.3, y-0.9), 0.7, 0.9,
            boxstyle="round,pad=0.02,rounding_size=0.12", fc=c, ec="none"))
        ax.text(0.95, y-0.45, d, ha="left", va="center", color="white", fontsize=10, fontweight="bold")
        ax.add_patch(mpatches.FancyBboxPatch((1.2, y-0.95), 8.3, 0.9,
            boxstyle="round,pad=0.02,rounding_size=0.10", fc=SURFACE, ec=GRID, lw=1.0))
        ax.text(1.4, y-0.45, e, ha="left", va="center", color=INK, fontsize=10.5)
        y -= 1.3
    save(fig, "07-timeline.svg")

# ---------- 8. 73% 进度 ----------
def fig_08():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(5, 9.2, "Cloudflare：73% 的人类流量已是后量子加密",
        ha="center", fontsize=13, fontweight="bold", color=INK)
    ax.add_patch(mpatches.FancyBboxPatch((2.5, 4.2), 5.0, 2.0,
        boxstyle="round,pad=0.02,rounding_size=0.20", fc=BLUE, ec="none", alpha=0.14))
    ax.text(5, 5.2, "73%", ha="center", va="center", fontsize=26, fontweight="bold", color=BLUE)
    ax.text(5, 3.4, "人类流量已是后量子加密（2026-12-01 博客）", ha="center", fontsize=10.5, color=MUTED)
    ax.text(5, 2.0, "2019 开始迁移 → 2022 全站支持 → 2027 提前", ha="center", fontsize=10, color=MUTED)
    save(fig, "08-73-percent.svg")

for f in [fig_01, fig_02, fig_03, fig_04, fig_05, fig_06, fig_07, fig_08]:
    f()
print("ALL DONE")
