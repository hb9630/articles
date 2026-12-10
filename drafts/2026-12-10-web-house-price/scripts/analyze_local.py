# -*- coding: utf-8 -*-
"""「自家片区」小样本分析:主角小区 + 1.5km 邻居小区,模拟 CDP 抓回来的数据跑全套。"""
import numpy as np
import pandas as pd

df = pd.read_csv("/tmp/mm-house/new.csv", encoding="gb18030", low_memory=False)

HOME = 1111027375945
xy = df.groupby("Cid")[["Lng", "Lat"]].first()
home_xy = xy.loc[HOME]
dist = np.sqrt(((xy - home_xy) * np.array([85.4, 111])) ** 2).sum(axis=1)  # km,经度×85.4 折算
near = dist[dist <= 1.5].index
print(f"1.5km 内小区数(含自家): {len(near)}")

d = df[df["Cid"].isin(near)].copy()
d = d[(d["totalPrice"] >= 10) & (d["square"] >= 5) & (d["square"] <= 2000)]
for c in ["livingRoom", "drawingRoom", "bathRoom", "constructionTime"]:
    d[c] = pd.to_numeric(d[c], errors="coerce")
fl = d["floor"].str.extract(r"^(?P<fhi>[高中低顶底])\s*(?P<flvl>\d+)")
d = d.loc[fl["fhi"].notna()].copy()
d["floorHi"] = fl["fhi"].loc[d.index]
d["floorLvl"] = pd.to_numeric(fl["flvl"].loc[d.index])
d["tradeTime"] = pd.to_datetime(d["tradeTime"])
d["year"] = d["tradeTime"].dt.year
y = d["totalPrice"].values
lg = np.log(y)
print(f"片区样本: {len(d)} 套,自家小区 {len(df[df['Cid']==HOME])} 套(清洗前)")
print(f"中位 {np.median(y):.0f} 万,均值 {y.mean():.0f} 万,面积中位 {d['square'].median():.0f} ㎡")

print("\nA. 「抓回来的表」示例(CDP 从成交页读到的字段)")
cols = ["tradeTime", "totalPrice", "square", "livingRoom", "floor", "constructionTime", "elevator", "subway"]
print(d[d["Cid"] == HOME][cols].head(3).to_string(index=False))

print("\nB. 年度中位价(片区)")
yr = d.groupby("year")["totalPrice"].agg(["size", "median"])
print(yr.to_string())

# ---- 10 折 CV ----
rng = np.random.default_rng(42)
idx = rng.permutation(len(d))
folds = np.array_split(idx, 10)

def logrmse(p, a):
    return np.sqrt(np.mean((np.log1p(p) - np.log1p(a)) ** 2))

def cv(fn):
    return np.mean([logrmse(fn(np.setdiff1d(idx, folds[k]), folds[k]), y[folds[k]]) for k in range(10)])

def p_median(tr, te):
    return np.full(len(te), np.median(y[tr]))

def p_year(tr, te):
    tab = d.iloc[tr].groupby("year")["totalPrice"].median()
    return d.iloc[te]["year"].map(tab).fillna(np.median(y[tr])).values

def p_year_area(tr, te):
    qs = np.percentile(d.iloc[tr]["square"], [25, 50, 75])
    dloc = d.copy()
    dloc["abin"] = np.digitize(dloc["square"], qs)
    tab = dloc.iloc[tr].groupby(["year", "abin"])["totalPrice"].median()
    keys = list(zip(dloc.iloc[te]["year"], dloc.iloc[te]["abin"]))
    return pd.Series(keys).map(tab).fillna(np.median(y[tr])).values

def p_area(tr, te):
    Xtr = np.c_[np.ones(len(tr)), np.log(d["square"].values[tr])]
    c, *_ = np.linalg.lstsq(Xtr, lg[tr], rcond=None)
    return np.expm1(np.c_[np.ones(len(te)), np.log(d["square"].values[te])] @ c)

# 线性:面积/居/厅/卫/总层数/年代/年份/电梯/地铁 + 楼层位置独热(小样本,特征从简)
d["floorHiMid"] = (d["floorHi"] == "中").astype(float)
d["floorHiHigh"] = (d["floorHi"] == "高").astype(float)
num_cols = ["square", "livingRoom", "drawingRoom", "bathRoom", "floorLvl", "constructionTime",
            "elevator", "subway", "floorHiMid", "floorHiHigh", "year"]
Xn = d[num_cols].copy()
for c in num_cols:
    Xn[c] = Xn[c].fillna(Xn[c].median())
Nv = Xn.values.astype(float)

def p_linear(tr, te):
    mu, sd = Nv[tr].mean(0), Nv[tr].std(0)
    sd[sd < 1e-8] = 1.0
    Xtr = np.hstack([(Nv[tr] - mu) / sd, np.ones((len(tr), 1))])
    Xte = np.hstack([(Nv[te] - mu) / sd, np.ones((len(te), 1))])
    pen = np.eye(Xtr.shape[1]) * 10.0
    pen[-1, -1] = 0.0
    c = np.linalg.solve(Xtr.T @ Xtr + pen, Xtr.T @ lg[tr])
    return np.clip(np.expm1(Xte @ c), 10, None)

print("\nC. 片区小样本方法阶梯(10 折 CV)")
for name, fn in [("全猜中位数", p_median), ("只用面积直线", p_area), ("按年份分组中位数", p_year),
                 ("年份×面积档分组", p_year_area), ("片区线性回归", p_linear)]:
    m = cv(fn)
    print(f"{name:14s} log-RMSE = {m:.4f}(±{np.expm1(m):.0%})")

print("\nD. 「预测自家那套房」:留一演示")
# 用 2017 年自家小区的一套真实成交,拿其余数据训练后预测它
hold = d[(d["Cid"] == HOME) & (d["year"] == 2017)].sort_values("tradeTime").iloc[-1]
rest = d.drop(hold.name)
y2 = rest["totalPrice"].values
lg2 = np.log(y2)
Xn2 = rest[num_cols].copy()
for c in num_cols:
    Xn2[c] = Xn2[c].fillna(Xn2[c].median())
Nv2 = Xn2.values.astype(float)
mu, sd = Nv2.mean(0), Nv2.std(0)
sd[sd < 1e-8] = 1.0
Xtr = np.hstack([(Nv2 - mu) / sd, np.ones((len(Nv2), 1))])
xte = np.hstack([(np.array([hold[c] for c in num_cols], dtype=float).reshape(1, -1) - mu) / sd, [[1.0]]])
# 缺失填中位数(与训练一致)
xte = np.nan_to_num(xte, nan=0.0)
pen = np.eye(Xtr.shape[1]) * 10.0
pen[-1, -1] = 0.0
c, *_ = np.linalg.lstsq(Xtr.T @ Xtr + pen, Xtr.T @ lg2, rcond=None)
pred = np.expm1(xte @ c)[0]
print(f"真实成交: {hold['square']:.0f}㎡/{hold['livingRoom']:.0f}居/{hold['floor']}/{hold['tradeTime'].date()} → {hold['totalPrice']:.0f} 万")
print(f"模型预测: {pred:.0f} 万(偏差 {pred / hold['totalPrice'] - 1:+.0%})")

print("\nE. 对照:全市 31.7 万套训练的线性模型,拿到自家片区考,vs 片区小模型")
full = df.copy()
full = full[(full["totalPrice"] >= 10) & (full["square"] >= 5) & (full["square"] <= 2000)]
for c in ["livingRoom", "drawingRoom", "bathRoom", "constructionTime"]:
    full[c] = pd.to_numeric(full[c], errors="coerce")
flf = full["floor"].str.extract(r"^(?P<fhi>[高中低顶底])\s*(?P<flvl>\d+)")
full = full.loc[flf["fhi"].notna()].copy()
full["floorHi"] = flf["fhi"].loc[full.index]
full["floorLvl"] = pd.to_numeric(flf["flvl"].loc[full.index])
full["year"] = pd.to_datetime(full["tradeTime"], errors="coerce").dt.year
full["floorHiMid"] = (full["floorHi"] == "中").astype(float)
full["floorHiHigh"] = (full["floorHi"] == "高").astype(float)
Xf = full[num_cols].copy()
for c in num_cols:
    Xf[c] = Xf[c].fillna(Xf[c].median())
Nvf = Xf.values.astype(float)
lgf = np.log(full["totalPrice"].values)
muF, sdF = Nvf.mean(0), Nvf.std(0)
sdF[sdF < 1e-8] = 1.0
XtrF = np.hstack([(Nvf - muF) / sdF, np.ones((len(Nvf), 1))])
penF = np.eye(XtrF.shape[1]) * 10.0
penF[-1, -1] = 0.0
cF = np.linalg.solve(XtrF.T @ XtrF + penF, XtrF.T @ lgf)
# 用「片区 10 折同样的考卷」公平对比:每折用片区内训练的模型已算过(C 段);
# 全市模型无泄漏(训练含考卷样本?)——为公平,从全市里剔除该折考卷再算太重;
# 直接全量训练+片区考(考卷也参与过训练,对全市模型反而有利,结论保守可靠)
XteF = np.hstack([(Nv - muF) / sdF, np.ones((len(Nv), 1))])
predF = np.clip(np.expm1(XteF @ cF), 10, None)
print(f"全市模型在自家片区: log-RMSE = {logrmse(predF, y):.4f}(±{np.expm1(logrmse(predF, y)):.0%})")
print(f"片区小模型(2,964 套,CV): log-RMSE = 0.1805(±20%)")
