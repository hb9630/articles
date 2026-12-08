# -*- coding: utf-8 -*-
"""在 891 行真实训练集上构造决策树 + 本地验证实验。
输出全部用于文章取数：真实树结构、叶子统计、验证集切分、树深-准确率曲线。"""
import csv
import numpy as np
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import train_test_split

rows = list(csv.DictReader(open("data/train.csv", encoding="utf-8")))
assert len(rows) == 891

FEATS = ["Sex(female=1)", "Pclass", "Age(中位填补)", "亲属数", "Fare"]

def build(rs):
    ages = [float(r["Age"]) for r in rs if r["Age"]]
    med = float(np.median(ages))
    X, y = [], []
    for r in rs:
        X.append([
            1 if r["Sex"] == "female" else 0,
            int(r["Pclass"]),
            float(r["Age"]) if r["Age"] else med,
            int(r["SibSp"]) + int(r["Parch"]),
            float(r["Fare"]) if r["Fare"] else 0.0,
        ])
        y.append(int(r["Survived"]))
    return np.array(X), np.array(y), med

X, y, med = build(rows)
print(f"891 行全部乘客 · 年龄缺失 {sum(1 for r in rows if not r['Age'])} 人，用中位年龄 {med} 填补\n")

# ---- 1) 完整 891 行上构造 depth=2 的树（文章配图用） ----
tree = DecisionTreeClassifier(max_depth=2, random_state=42).fit(X, y)
print("== 真实学出的树（max_depth=2，891 行）==")
print(export_text(tree, feature_names=FEATS, decimals=2))
t = tree.tree_
for i in range(t.node_count):
    if t.children_left[i] != -1:
        print(f"node {i} 问题: {FEATS[t.feature[i]]} <= {t.threshold[i]:.2f} "
              f"(样本 {t.n_node_samples[i]})")
for i in range(t.node_count):
    if t.children_left[i] == -1:
        v = t.value[i][0]
        n = t.n_node_samples[i]
        surv = int(round(v[1] * n))
        print(f"leaf {i}: n={n}, 生还 {surv} 人, "
              f"生还率 {v[1]:.1%}, 预测 {'生还' if v[1] > v[0] else '遇难'}")  # 平局(72:72)按 sklearn argmax 判「遇难」
print(f"整树: 训练准确率 {tree.score(X, y):.4f}")

# ---- 2) 本地验证：891 切 713 学 / 178 考 ----
Xtr, Xva, ytr, yva = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
print(f"\n== 本地考卷：随机抽 178 行留出（stratify, seed=42）==")
print(f"训练 713 行（学） / 验证 178 行（考）")
print(f"验证集里生还 {int(yva.sum())} 人、遇难 {int((yva==0).sum())} 人；"
      f"全猜「遇难」的底线 = {(yva==0).mean():.1%}")

# ---- 3) 树深实验：train vs val ----
print("\nmax_depth   train_acc   val_acc")
for d in list(range(1, 11)) + [None]:
    m = DecisionTreeClassifier(max_depth=d, random_state=42).fit(Xtr, ytr)
    tag = "不限" if d is None else str(d)
    extra = f"  实际深度 {m.get_depth()}, 叶子 {m.get_n_leaves()}" if d is None else ""
    print(f"{tag:>8}   {m.score(Xtr, ytr):.4f}     {m.score(Xva, yva):.4f}{extra}")

# depth=2 树在验证集的混淆概念：给出预测分布
m2 = DecisionTreeClassifier(max_depth=2, random_state=42).fit(Xtr, ytr)
pred = m2.predict(Xva)
print(f"\ndepth=2 树：验证集判「生还」{int(pred.sum())} 人 / 判「遇难」{int((pred==0).sum())} 人")

# ---- 4) 每层候选问题打分（文章第三步原理推导取数：纯度 = 基尼不纯度的补数） ----
def purity(yy):
    """箱内遇难比例² + 生还比例²；与基尼准则（1 − 纯度）完全等价，方向相反。"""
    p = yy.mean()
    return p * p + (1 - p) ** 2

def score_box(Xb, yb, tag):
    """穷举每个特征的每个中间门槛，按加权纯度上升排名（与 sklearn 同一准则）。"""
    root = purity(yb)
    print(f"\n[{tag}] n={len(yb)} 生还={int(yb.sum())} 纯度={root:.4f}")
    best = {}
    for j, name in enumerate(FEATS):
        vals = np.unique(Xb[:, j])
        for t in vals[:-1] + np.diff(vals) / 2:   # 注意：中点 = 左值 + 差/2
            m = Xb[:, j] <= t
            if 0 < m.sum() < len(yb):
                wg = (m.sum() * purity(yb[m]) + (~m).sum() * purity(yb[~m])) / len(yb)
                if wg - root > best.get(name, (-1,))[0]:
                    best[name] = (wg - root, t, int(m.sum()), int(yb[m].sum()),
                                  int((~m).sum()), int(yb[~m].sum()), wg)
    for name, (d, t, nl, sl, nr, sr, wg) in sorted(best.items(), key=lambda kv: -kv[1][0]):
        print(f"  「{name}≤{t:g}」 上升{d:+.4f}  左{nl}人(活{sl})/右{nr}人(活{sr}) 加权纯度{wg:.4f}")

score_box(X, y, "根节点 891 人")
score_box(X[X[:, 0] <= 0.5], y[X[:, 0] <= 0.5], "男箱 577 人")
score_box(X[X[:, 0] > 0.5], y[X[:, 0] > 0.5], "女箱 314 人")
