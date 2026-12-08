# -*- coding: utf-8 -*-
"""诊断 Kaggle ↔ titanic3 姓名/票号差异，设计二次匹配键。"""
import csv
from collections import defaultdict
import unicodedata, difflib

def read_arff():
    recs = []
    with open("data/titanic3.arff", encoding="utf-8") as f:
        for line in f:
            if line.startswith("@") or not line.strip():
                continue
            r = next(csv.reader([line]))
            recs.append(dict(pclass=int(r[0]), survived=int(r[1]), name=r[2], sex=r[3],
                             age=r[4], sibsp=r[5], parch=r[6], ticket=r[7]))
    return recs

recs = read_arff()
train = list(csv.DictReader(open("data/train.csv", encoding="utf-8")))

def norm_age(a):
    return "" if a in ("", "?", None) else f"{float(a):.4f}"

idx = defaultdict(list)
for r in recs:
    idx[(r["name"], r["sex"])].append(r)

unmatched = []
for row in train:
    if (row["Name"], row["Sex"]) not in idx:
        unmatched.append(row)
print(len(unmatched), "行未按(name,sex)匹配\n")

names3 = [(r["name"], r["sex"]) for r in recs]
for row in unmatched[:20]:
    cand = difflib.get_close_matches(row["Name"], [n for n, s in names3], n=1, cutoff=0.75)
    print(f"K: {row['Name']!r:60s} sex={row['Sex']:7s} age={row['Age']:5s} tk={row['Ticket']:12s}")
    if cand:
        r = idx[(cand[0], row["Sex"])][0] if (cand[0], row["Sex"]) in idx else None
        print(f"T: {cand[0]!r:60s} sex={row['Sex']:7s} age={r['age'] if r else '?':5s} tk={r['ticket'] if r else '?':12s} pclass={r['pclass'] if r else '?'}")
    else:
        # 按票号找
        by_tk = [r for r in recs if r["ticket"] == row["Ticket"]]
        for r in by_tk:
            print(f"T(tk): {r['name']!r:56s} sex={r['sex']:7s} age={r['age']:5s} pclass={r['pclass']}")
    print()
