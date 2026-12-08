# -*- coding: utf-8 -*-
"""第三篇《最后一张王牌，藏在被扔掉的票号里》取数脚本。

判卷口径与整个系列一致：418 人答案按姓名对回 titanic3 找回（891 人自查 100% 一致）。
主线：在第二篇 11 特征之上引入 writeup 的衍生特征——浅水区四招逐根试，
深水区「幸运家庭」翻车又翻盘。模型全程老朋友（两层树 / 随机森林 / 逻辑回归）。"""
import csv
import re
import numpy as np
from collections import defaultdict, Counter
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

DATA = "../2026-12-07-titanic-decision-tree/data/"
train = list(csv.DictReader(open(DATA + "train.csv", encoding="utf-8")))
test = list(csv.DictReader(open(DATA + "test.csv", encoding="utf-8")))
ans = {r["PassengerId"]: int(r["Survived"])
       for r in csv.DictReader(open(DATA + "test_answer.csv", encoding="utf-8"))}
y = np.array([ans[r["PassengerId"]] for r in test])
ytr = np.array([int(r["Survived"]) for r in train])
med = float(np.median([float(r["Age"]) for r in train if r["Age"]]))
TITS = ("Mr", "Mrs", "Miss", "Master", "Rare")

def title(n):
    t = re.search(r", ([^.]*)\.", n).group(1).strip()
    return t if t in TITS else "Rare"

def is_wc(r):
    """妇女儿童：女性或 Master（小男孩）——1912 年救生艇的放行单位。"""
    return r["Sex"] == "female" or title(r["Name"]) == "Master"

med_by_tit = {t: float(np.median([float(r["Age"]) for r in train
                                  if title(r["Name"]) == t and r["Age"]]))
              for t in TITS}
print("== 各称谓的年龄中位数（按组填补的依据，891 行）==")
for t in TITS:
    print(f"{t:7s} {med_by_tit[t]:.1f} 岁")

tk_cnt = Counter(r["Ticket"] for r in train + test)  # 同票号人数：两份合并统计

# 幸运家庭：同票号里其他妇女儿童在练习册上的生还率（防泄漏三工法：
# 只用 891 行标签；算自己时剔除自己；测试集只查练习册同组）
groups = defaultdict(list)
for r in train:
    if is_wc(r):
        groups[r["Ticket"]].append(int(r["Survived"]))
glob = ytr[[is_wc(r) for r in train]].mean()  # 兜底：练习册妇女儿童总生还率

def lucky_rate(r, src):
    g = groups.get(r["Ticket"], [])
    if src == "tr" and is_wc(r) and len(g) > 1:
        return (sum(g) - int(r["Survived"])) / (len(g) - 1)
    return sum(g) / len(g) if g else glob

def base(r, src):
    t = title(r["Name"])
    return [1 if r["Sex"] == "female" else 0, int(r["Pclass"]),
            float(r["Age"]) if r["Age"] else med,
            float(r["Fare"]) if r["Fare"] else 0.0] \
           + [1 if t == k else 0 for k in TITS] \
           + [1 if int(r["SibSp"]) + int(r["Parch"]) == 0 else 0]

def f_group(r, src):   # 浅水区 +同票号团体人数
    return base(r, src) + [tk_cnt[r["Ticket"]]]

def f_fpp(r, src):     # 浅水区 +人均票价
    f = float(r["Fare"]) if r["Fare"] else 0.0
    return base(r, src) + [f / tk_cnt[r["Ticket"]]]

def f_impute(r, src):  # 浅水区：年龄改按称谓组中位填补
    b = base(r, src)
    b[2] = float(r["Age"]) if r["Age"] else med_by_tit[title(r["Name"])]
    return b

def f_deck(r, src):    # 浅水区 +甲板层（Cabin 首字母序号，缺失=U）
    d = r["Cabin"][0] if r["Cabin"] else "U"
    return base(r, src) + [ord(d) - ord("A")]

def f_lucky(r, src):   # 深水区 +幸运家庭
    return base(r, src) + [lucky_rate(r, src)]

def run(tag, ftr):
    Xtr = np.array([ftr(r, "tr") for r in train]); Xte = np.array([ftr(r, "te") for r in test])
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
    t2 = DecisionTreeClassifier(max_depth=2, random_state=42).fit(Xtr, ytr)
    print(f"{tag:22s} 逻辑回归 {lr.score(Xte, y)*100:.1f} / 两层树 {t2.score(Xte, y)*100:.1f}")

print("\n== 浅水区四招（418 期末判卷%）==")
run("基线（第二篇 11 特征）", base)
run("+同票号团体人数", f_group)
run("+人均票价", f_fpp)
run("年龄按称谓组填补", f_impute)
run("+甲板层", f_deck)

print("\n== 深水区：幸运家庭 ==")
Xtr = np.array([f_lucky(r, "tr") for r in train]); Xte = np.array([f_lucky(r, "te") for r in test])
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
print(f"逻辑回归              期末 {lr.score(Xte, y)*100:.1f}")
for d in (2, 3):
    t = DecisionTreeClassifier(max_depth=d, random_state=42).fit(Xtr, ytr)
    print(f"树{d}层               练习 {t.score(Xtr, ytr)*100:.1f} / 期末 {t.score(Xte, y)*100:.1f}")
for n in (100, 500):
    rf = RandomForestClassifier(n_estimators=n, max_depth=4, random_state=42).fit(Xtr, ytr)
    print(f"森林 {n} 棵（限深4）    练习 {rf.score(Xtr, ytr)*100:.1f} / 期末 {rf.score(Xte, y)*100:.1f}")
print("\n== 稳健性：森林限深4 × 种子（期末）==")
for seed in (0, 1, 7, 42, 2026):
    m = RandomForestClassifier(n_estimators=500, max_depth=4, random_state=seed).fit(Xtr, ytr)
    print(f"  seed={seed:4d}: {m.score(Xte, y)*100:.1f}")

# 两层树拿到王牌后的根问题（正文「翻车」段取数）
t2 = DecisionTreeClassifier(max_depth=2, random_state=42).fit(Xtr, ytr)
from sklearn.tree import export_text
names = ["女性", "舱位", "年龄", "票价", "Mr", "Mrs", "Miss", "Master", "Rare", "独乘", "团体生还率"]
print("\n== 两层树 + 幸运家庭 学到的树 ==")
print(export_text(t2, feature_names=names, decimals=2))
