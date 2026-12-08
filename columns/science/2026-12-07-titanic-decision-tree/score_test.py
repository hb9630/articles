# -*- coding: utf-8 -*-
"""从 titanic3（1309 人全量、Frank Harrell 整理版，OpenML did=40945）找回 418 名测试乘客的真实结局。

流程：先用 891 行训练集验证「按姓名+性别匹配」100% 正确，再给 418 行判卷。
两个公知数字做最终校验：全猜遇难 0.6220、性别规则 0.76555（Kaggle 公榜）。
只用 titanic3 的 survived 列；boat/body 两列会泄漏答案，绝不作为特征。"""
import csv
import re
from collections import defaultdict
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# ---- 读 titanic3.arff ----
recs = []
with open("data/titanic3.arff", encoding="utf-8") as f:
    for line in f:
        if line.startswith("@") or not line.strip():
            continue
        r = next(csv.reader([line]))
        recs.append(dict(pclass=int(r[0]), survived=int(r[1]), name=r[2], sex=r[3],
                         age=r[4], sibsp=r[5], parch=r[6], ticket=r[7]))
print(f"titanic3 共 {len(recs)} 人；生还 {sum(r['survived'] for r in recs)} 人")

def norm(name):
    """Kaggle 与 titanic3 的姓名只差引号（风格/位置偶有错乱）和首尾空格：
    干脆剥掉所有引号再压缩空白。"""
    return re.sub(r"\s+", " ", re.sub(r"['\"]", "", name).strip())

idx = defaultdict(list)
for r in recs:
    idx[(norm(r["name"]), r["sex"])].append(r)
by_ticket = defaultdict(list)
for r in recs:
    by_ticket[r["ticket"]].append(r)
dups = {k: len(v) for k, v in idx.items() if len(v) > 1}
print("重名(name,sex)键：", dups if dups else "无")

def norm_age(a):
    return "" if a in ("", "?", None) else f"{float(a):.4f}"

def same_person(c, row):
    return (c["pclass"] == int(row["Pclass"]) and norm_age(c["age"]) == norm_age(row["Age"])
            and c["sibsp"] == row["SibSp"] and c["parch"] == row["Parch"])

def find(row):
    cands = idx.get((norm(row["Name"]), row["Sex"]), [])
    if len(cands) == 1:
        return cands[0]
    for c in cands:  # 重名：舱位+年龄+亲属数消歧
        if same_person(c, row):
            return c
    tk = by_ticket.get(row["Ticket"], [])  # 兜底：同票号且同性别唯一
    tk = [c for c in tk if c["sex"] == row["Sex"] and same_person(c, row)]
    return tk[0] if len(tk) == 1 else None

# ---- 1) 在 891 行训练集上验证匹配 ----
train = list(csv.DictReader(open("data/train.csv", encoding="utf-8")))
ok = bad = miss = 0
for row in train:
    m = find(row)
    if m is None:
        miss += 1
    elif m["survived"] == int(row["Survived"]):
        ok += 1
    else:
        bad += 1
print(f"训练集验证：匹配且答案一致 {ok} / 答案不一致 {bad} / 未匹配 {miss}")

# ---- 2) 找回 418 行答案并落盘 ----
test = list(csv.DictReader(open("data/test.csv", encoding="utf-8")))
answers, miss_ids = {}, []
for row in test:
    m = find(row)
    if m is None:
        miss_ids.append(row["PassengerId"])
    else:
        answers[row["PassengerId"]] = m["survived"]
print(f"测试集找回答案：{len(answers)} 人；未匹配：{miss_ids if miss_ids else '无'}")

with open("data/test_answer.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["PassengerId", "Survived"])
    for pid in sorted(answers, key=int):
        w.writerow([pid, answers[pid]])

# ---- 3) 公知数字校验 ----
y = np.array([answers[r["PassengerId"]] for r in test])
gender = np.array([1 if r["Sex"] == "female" else 0 for r in test])
print(f"校验·全猜遇难 = {(y==0).mean():.4f}（公知 0.6220，260/418）")
print(f"校验·性别规则 = {(y==gender).mean():.4f}（公知 0.76555，320/418）")

# ---- 4) 判卷：各模型（全在 891 行上训练，同 5 个特征） ----
ages = [float(r["Age"]) for r in train if r["Age"]]
med = float(np.median(ages))
fares = [float(r["Fare"]) for r in train if r["Fare"]]
fmed = float(np.median(fares))

def feat(rows):
    X = []
    for r in rows:
        X.append([1 if r["Sex"] == "female" else 0, int(r["Pclass"]),
                  float(r["Age"]) if r["Age"] else med,
                  int(r["SibSp"]) + int(r["Parch"]),
                  float(r["Fare"]) if r["Fare"] else fmed])
    return np.array(X)

Xtr, ytr = feat(train), np.array([int(r["Survived"]) for r in train])
Xte = feat(test)

models = [
    ("决策树（2 层，正文那棵）", DecisionTreeClassifier(max_depth=2, random_state=42)),
    ("决策树（3 层）", DecisionTreeClassifier(max_depth=3, random_state=42)),
    ("随机森林（100 棵）", RandomForestClassifier(n_estimators=100, random_state=42)),
    ("决策树（不限深）", DecisionTreeClassifier(random_state=42)),
]
print("\n== 418 行真实答案判卷（准确率%）==")
print(f"全猜遇难      {(y==0).mean()*100:.1f}")
print(f"性别规则      {(y==gender).mean()*100:.1f}")
for name, m in models:
    m.fit(Xtr, ytr)
    print(f"{name}   {m.score(Xte, y)*100:.1f}")

print("\n== 下期预告：别的流派（本文未展开，仅供下一篇取数）==")
for name, m in [
    ("逻辑回归", make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))),
    ("支持向量机", make_pipeline(StandardScaler(), SVC(random_state=42))),
]:
    m.fit(Xtr, ytr)
    print(f"{name}   {m.score(Xte, y)*100:.1f}")

# ---- 5) 深度扫描：全在 891 行上训练，练习(891) vs 期末(418) ----
print("\n== 深度扫描（891 练习 / 418 期末）==")
for d in list(range(1, 11)) + [None]:
    m = DecisionTreeClassifier(max_depth=d, random_state=42).fit(Xtr, ytr)
    tag = "不限" if d is None else str(d)
    extra = f"（实际 {m.get_depth()} 层、{m.get_n_leaves()} 片叶）" if d is None else ""
    print(f"{tag}: 练习 {m.score(Xtr, ytr)*100:.1f} / 期末 {m.score(Xte, y)*100:.1f}{extra}")
