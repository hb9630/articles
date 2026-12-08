# -*- coding: utf-8 -*-
"""续集《高手怎么把分数打上去》验证脚本：只验证 writeup 的招牌主张——特征工程 > 换算法。

判卷口径与 score_test.py 完全一致（418 人答案按姓名对回 titanic3 找回，891 自查 100% 一致）。
三组对照，全部只在 891 行上训练。"""
import csv
import re
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

train = list(csv.DictReader(open("../2026-12-07-titanic-decision-tree/data/train.csv", encoding="utf-8")))
test = list(csv.DictReader(open("../2026-12-07-titanic-decision-tree/data/test.csv", encoding="utf-8")))
ans = {r["PassengerId"]: int(r["Survived"])
       for r in csv.DictReader(open("../2026-12-07-titanic-decision-tree/data/test_answer.csv", encoding="utf-8"))}
y = np.array([ans[r["PassengerId"]] for r in test])
ytr = np.array([int(r["Survived"]) for r in train])
med_age = float(np.median([float(r["Age"]) for r in train if r["Age"]]))

TITS = ("Mr", "Mrs", "Miss", "Master", "Rare")

def title(name):
    t = re.search(r", ([^.]*)\.", name).group(1).strip()
    return t if t in TITS else "Rare"

def feat_a(r):
    """A 基础 5 特征：与上一篇决策树完全同款。"""
    return [1 if r["Sex"] == "female" else 0, int(r["Pclass"]),
            float(r["Age"]) if r["Age"] else med_age,
            int(r["SibSp"]) + int(r["Parch"]),
            float(r["Fare"]) if r["Fare"] else 0.0]

def feat_b(r):
    """B = A + 5 个称谓开关（writeup 手法一：从 Name 拆 Title）。"""
    t = title(r["Name"])
    return feat_a(r) + [1 if t == k else 0 for k in TITS]

def feat_c(r):
    """C = B − 亲属数 + 独乘开关（writeup 手法二：IsAlone）。
    亲属数与独乘相关，留一个即可。"""
    t = title(r["Name"])
    return ([1 if r["Sex"] == "female" else 0, int(r["Pclass"]),
             float(r["Age"]) if r["Age"] else med_age,
             float(r["Fare"]) if r["Fare"] else 0.0]
            + [1 if t == k else 0 for k in TITS]
            + [1 if int(r["SibSp"]) + int(r["Parch"]) == 0 else 0])

print("== 418 行期末判卷：writeup 手法验证（准确率%）==")
for tag, ftr in [("A 基础5特征（上一篇同款）", feat_a),
                 ("B +称谓开关", feat_b),
                 ("C +独乘开关（换掉亲属数）", feat_c)]:
    Xtr = np.array([ftr(r) for r in train]); Xte = np.array([ftr(r) for r in test])
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
    tree = DecisionTreeClassifier(max_depth=2, random_state=42).fit(Xtr, ytr)
    print(f"{tag:24s} 逻辑回归 {lr.score(Xte, y)*100:.1f} / 两层树 {tree.score(Xte, y)*100:.1f}")

# ---- 称谓的成色（train.csv 实算，文章配图取数）----
def feat_wc(r):
    """把称谓的洞察浓缩成一根：妇女儿童（女性或 Master）——救生艇的放行单位。"""
    return feat_a(r) + [1 if (r["Sex"] == "female" or title(r["Name"]) == "Master") else 0]

print("\n== 单发扫描：把称谓洞察浓缩成一根（418 期末判卷%）==")
Xtr = np.array([feat_wc(r) for r in train]); Xte = np.array([feat_wc(r) for r in test])
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
tree = DecisionTreeClassifier(max_depth=2, random_state=42).fit(Xtr, ytr)
print(f"{'+妇女儿童（单发）':24s} 逻辑回归 {lr.score(Xte, y)*100:.1f} / 两层树 {tree.score(Xte, y)*100:.1f}")
from sklearn.tree import export_text
names = ["女性", "舱位", "年龄", "亲属数", "票价", "妇女儿童"]
print(export_text(tree, feature_names=names, decimals=2))

print("\n== 各称谓的人数、生还率、年龄范围（891 行）==")
for t in TITS:
    g = [r for r in train if title(r["Name"]) == t]
    surv = np.mean([int(r["Survived"]) for r in g]) * 100
    ages = [float(r["Age"]) for r in g if r["Age"]]
    agerange = f"{min(ages):.0f}–{max(ages):.0f}" if ages else "-"
    n_miss_age = sum(1 for r in g if not r["Age"])
    print(f"{t:7s} {len(g):3d} 人  生还率 {surv:.1f}%  年龄 {agerange}  年龄缺失 {n_miss_age}")

# Master 抓的男孩 vs 上一篇树的「年龄≤6.5」抓的男孩，各自主箱生还率对照
boys_master = [r for r in train if title(r["Name"]) == "Master"]
boys_65 = [r for r in train if r["Sex"] == "male" and r["Age"] and float(r["Age"]) <= 6.5]
print(f"\nMaster 称谓：{len(boys_master)} 人，生还率 {np.mean([int(r['Survived']) for r in boys_master])*100:.1f}%")
print(f"树的问题「男 ≤6.5 岁」：{len(boys_65)} 人，生还率 {np.mean([int(r['Survived']) for r in boys_65])*100:.1f}%")
