# -*- coding: utf-8 -*-
"""账单与调价单(原始域,中心化,全 one-hot,无岭最小二乘)——正文「打开一套房的账单」口径。
与 analyze.py 的区别:那边是 log 域+岭正则的成绩模型;这边为了账单能直接读美元,用原始价格拟合。"""
import numpy as np
import pandas as pd

df = pd.read_csv("data/train.csv")
y = df["SalePrice"].values

# 特征:数值列中位数填充;YearBuilt 换成房龄(2010−建造年),与正文「房龄」行一致
num_cols = df.select_dtypes("number").columns.drop(["Id", "SalePrice"])
X = df[num_cols].copy()
X["YearBuilt"] = df["YearBuilt"].max() - df["YearBuilt"]  # 建造年份 → 房龄
X = X.fillna(X.median())
cat_cols = [c for c in df.columns if c not in num_cols and c not in ("Id", "SalePrice")]
Xcat = pd.get_dummies(df[cat_cols].astype(str), dummy_na=False)

# 中心化:连续列减均值、0/1 列减出现比例——截距即「平均房」基准价
Nv = (X - X.mean(0)).values.astype(float)
Cv = (Xcat - Xcat.mean(0)).values.astype(float)
A = np.hstack([Nv, Cv, np.ones((len(df), 1))])
names = list(X.columns) + list(Xcat.columns) + ["<截距>"]
w, *_ = np.linalg.lstsq(A, y, rcond=None)
print(f"维度: 数值 {Nv.shape[1]} + 独热 {Cv.shape[1]} + 截距 1 = {A.shape[1]} 个 w")
print(f"截距(平均房基准价) = {w[-1]:,.0f}")

i = 0  # Id=1, CollgCr
contrib = Nv[i] * w[: Nv.shape[1]]
catc = Cv[i] * w[Nv.shape[1] : -1]
order = np.argsort(-np.abs(contrib))
print("\nId=1 账单(连续列按 |贡献| 排):")
tot = 0
for k in order[:8]:
    print(f"  {names[k]:14s} x={Nv[i][k]:8.1f}  w={w[k]:9.1f}  贡献 {contrib[k]:+10,.0f}")
rest = contrib.sum() - contrib[order[:8]].sum()
print(f"  其余连续列合计 {rest:+,.0f};文字开关列合计 {catc.sum():+,.0f}")
print(f"  模型出价 {A[i] @ w:,.0f}  实际 {y[0]:,}")

print("\n调价单抽查:")
for cname in ["OverallQual", "GrLivArea", "YearBuilt", "GarageCars", "TotalBsmtSF"]:
    k = names.index(cname)
    print(f"  {cname:12s} w = {w[k]:+9.1f}")
nb = [names.index(c) for c in Xcat.columns if c.startswith("Neighborhood_")]
nbtop = sorted(zip([names[k] for k in nb], w[nb]), key=lambda t: -t[1])[:3]
print("  社区 w 前三:", [(n.replace("Neighborhood_", ""), round(v)) for n, v in nbtop])

# 10 折 CV(log-RMSE 口径,种子 42,与成绩阶梯同尺子)
rng = np.random.default_rng(42)
idx = rng.permutation(len(df))
folds = np.array_split(idx, 10)
def logrmse(p, a):
    return np.sqrt(np.mean((np.log1p(p) - np.log1p(a)) ** 2))
sc = []
for k in range(10):
    te = folds[k]
    tr = np.setdiff1d(idx, te)
    wk, *_ = np.linalg.lstsq(A[tr], y[tr], rcond=None)
    sc.append(logrmse(np.clip(A[te] @ wk, 1000, None), y[te]))
print(f"\n本口径 10 折 log-RMSE = {np.mean(sc):.4f} ± {np.std(sc):.4f}")
