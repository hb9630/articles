# -*- coding: utf-8 -*-
"""房价回归篇:全部分析数字一次性跑出。数据:Kaggle House Prices 训练集(OpenML 42165 镜像)。"""
import numpy as np
import pandas as pd

pd.set_option("display.width", 200)
df = pd.read_csv("data/train.csv", na_values=["?"])
y = df["SalePrice"].values

print("=" * 60)
print("A. 规模")
print(f"行×列: {df.shape}(79 特征 + Id + SalePrice)")

print("=" * 60)
print("B. SalePrice 统计")
print(f"均值 {y.mean():,.0f} / 中位数 {np.median(y):,.0f}")
print(f"min {y.min():,.0f} / max {y.max():,.0f}")
print(f"偏度 {pd.Series(y).skew():.2f}")
q = np.percentile(y, [25, 75, 90, 99])
print(f"P25 {q[0]:,.0f} / P75 {q[1]:,.0f} / P90 {q[2]:,.0f} / P99 {q[3]:,.0f}")
print(f"75 万以上: {(y > 500000).sum()} 套 / 34.9 万以下 10 套? {(y < 50000).sum()}")

print("=" * 60)
print("C. Id=1,2 两行关键字段")
cols = ["Id", "MSSubClass", "MSZoning", "LotArea", "Neighborhood", "OverallQual",
        "OverallCond", "YearBuilt", "GrLivArea", "TotalBsmtSF", "FullBath",
        "BedroomAbvGr", "GarageCars", "PoolQC", "YrSold", "MoSold", "SalePrice"]
print(df.loc[0:1, cols].to_string(index=False))

print("=" * 60)
print("D. 缺失 TOP6")
miss = df.isna().sum().sort_values(ascending=False)
for k, v in miss.head(6).items():
    print(f"{k:14s} {v:5d} / 1460 = {v / 1460 * 100:.1f}%")
print(f"有泳池的房: {df['PoolQC'].notna().sum()} 套;PoolArea>0: {(df['PoolArea'] > 0).sum()}")

print("=" * 60)
print("E. |corr| TOP10(数值列)")
num = df.select_dtypes("number")
corr = num.corr()["SalePrice"].drop(["SalePrice"]).abs().sort_values(ascending=False)
print(corr.head(10).round(3).to_string())

print("=" * 60)
print("F. OverallQual 分组")
g = df.groupby("OverallQual")["SalePrice"].agg(["count", "median", "mean"]).round(0)
print(g.to_string())

print("=" * 60)
print("G. GrLivArea 一元回归(原始域)")
A = np.vstack([np.ones(len(df)), df["GrLivArea"]]).T
coef, *_ = np.linalg.lstsq(A, y, rcond=None)
print(f"SalePrice ≈ {coef[0]:,.0f} + {coef[1]:.2f} × GrLivArea")
r = y - A @ coef
print(f"残差 std {r.std():,.0f}, 原始域 RMSE {np.sqrt((r**2).mean()):,.0f}")
# log-log(真弹性:两边都取对数)
lg = np.log(y)
la = np.log(df["GrLivArea"])
Al = np.vstack([np.ones(len(df)), la]).T
cl, *_ = np.linalg.lstsq(Al, lg, rcond=None)
print(f"log-log 斜率(弹性) {cl[1]:.3f} → 面积翻倍价格 ×{2 ** cl[1]:.2f}")
# 离群点
out = df[(df["GrLivArea"] > 4000) & (df["SalePrice"] < 300000)][["Id", "GrLivArea", "SalePrice", "OverallQual", "Neighborhood"]]
print("离群点(面积>4000 且价格<30万):")
print(out.to_string(index=False))
print(f"GrLivArea 分布: 中位 {df['GrLivArea'].median():.0f}, P90 {np.percentile(df['GrLivArea'], 90):.0f}, max {df['GrLivArea'].max()}")

print("=" * 60)
print("H. Neighbourhood 差价(中位数最低3 / 最高3)")
nb = df.groupby("Neighborhood")["SalePrice"].median().sort_values()
print(nb.head(3).round(0).to_string(), "\n---\n", nb.tail(3).round(0).to_string())

print("=" * 60)
print("I. 按销售年份(2006-2010,含次贷危机)")
ys = df.groupby("YrSold")["SalePrice"].agg(["count", "median"])
print(ys.round(0).to_string())
print(f"2006→2010 中位数变化 {(ys['median'].iloc[-1] / ys['median'].iloc[0] - 1) * 100:.1f}%")

print("=" * 60)
print("J. 基线成绩(log-RMSE,Kaggle 口径),10 折 CV")
def logrmse(p, a):
    return np.sqrt(np.mean((np.log1p(p) - np.log1p(a)) ** 2))

# 固定折:按 Id 洗牌切 10 份
rng = np.random.default_rng(42)
idx = rng.permutation(len(df))
folds = np.array_split(idx, 10)

def cv(predict_fn):
    scores = []
    for k in range(10):
        te = folds[k]
        tr = np.setdiff1d(idx, te)
        scores.append(logrmse(predict_fn(tr, te), y[te]))
    return np.mean(scores), np.std(scores)

def p_median(tr, te):
    return np.full(len(te), np.median(y[tr]))

def p_mean(tr, te):
    return np.full(len(te), y[tr].mean())

qual_tr = None
def p_qual(tr, te):
    # 训练折内按 OverallQual 查表猜组中位数
    tab = df.iloc[tr].groupby("OverallQual")["SalePrice"].median()
    glob = np.median(y[tr])
    return df.iloc[te]["OverallQual"].map(tab).fillna(glob).values

def p_qual_area(tr, te):
    # 质量×面积档(面积按训练折四分位切 4 档)分组中位数
    d = df.copy()
    qs = np.percentile(d.iloc[tr]["GrLivArea"], [25, 50, 75])
    d["area_bin"] = np.digitize(d["GrLivArea"], qs)
    tab = d.iloc[tr].groupby(["OverallQual", "area_bin"])["SalePrice"].median()
    glob = np.median(y[tr])
    return d.iloc[te].merge(tab, how="left", left_on=["OverallQual", "area_bin"], right_index=True)["SalePrice_y"].fillna(glob).values

def p_area_lin(tr, te):
    # 只用面积的一元线性(log-log)
    Xtr = np.vstack([np.ones(len(tr)), df["GrLivArea"].values[tr]]).T
    c, *_ = np.linalg.lstsq(Xtr, lg[tr], rcond=None)
    Xte = np.vstack([np.ones(len(te)), df["GrLivArea"].values[te]]).T
    return np.expm1(Xte @ c)

def p_two_log(tr, te):
    # 两列算式(质量+面积)的对数域版本:正文「砍到 0.204」的口径
    Xtr = np.vstack([np.ones(len(tr)), df["OverallQual"].values[tr], df["GrLivArea"].values[tr]]).T
    c, *_ = np.linalg.lstsq(Xtr, lg[tr], rcond=None)
    Xte = np.vstack([np.ones(len(te)), df["OverallQual"].values[te], df["GrLivArea"].values[te]]).T
    return np.exp(Xte @ c)

# 多元线性:长尾数值列 log1p 压尾 + 中位数填充 + 标准化,类别独热,log 目标,岭正则
num_cols = df.select_dtypes("number").columns.drop(["Id", "SalePrice"])
cat_cols = [c for c in df.columns if c not in num_cols and c not in ("Id", "SalePrice")]
num_med = df[num_cols].median()
Xnum = df[num_cols].fillna(num_med)
# 金额/面积/计数类长尾列取 log1p(年份、质量分等保留原值)
longtail = [c for c in num_cols if Xnum[c].max() > 200 and c not in
            ("YearBuilt", "YearRemodAdd", "GarageYrBlt", "YrSold", "OverallQual", "OverallCond", "MSSubClass")]
for c in longtail:
    Xnum[c] = np.log1p(Xnum[c])
Xcat = pd.get_dummies(df[cat_cols].astype(str), dummy_na=False)
Nv, Cv = Xnum.values.astype(float), Xcat.values.astype(float)
print(f"\n[线性矩阵] 数值 {Nv.shape[1]} 列 + 独热 {Cv.shape[1]} 列(log1p 压尾 {len(longtail)} 列)")

def p_linear(tr, te):
    # 数值列:训练折统计量标准化;独热列:保持 0/1;岭 λ=10(不罚截距)
    mu, sd = Nv[tr].mean(0), Nv[tr].std(0)
    sd[sd < 1e-8] = 1.0
    Xtr = np.hstack([(Nv[tr] - mu) / sd, Cv[tr], np.ones((len(tr), 1))])
    Xte = np.hstack([(Nv[te] - mu) / sd, Cv[te], np.ones((len(te), 1))])
    lam = 10.0
    pen = np.eye(Xtr.shape[1]) * lam
    pen[-1, -1] = 0.0
    c = np.linalg.solve(Xtr.T @ Xtr + pen, Xtr.T @ lg[tr])
    return np.clip(np.expm1(Xte @ c), 1000, None)

# 原始域 vs log 域打分对比:全猜中位数 & 质量分组,在原始 RMSE 下是多少
def rmse_raw(p, a):
    return np.sqrt(np.mean((p - a) ** 2))

results = []
for name, fn in [("全猜均值", p_mean), ("全猜中位数", p_median),
                 ("按 OverallQual 分组猜中位数", p_qual),
                 ("质量×面积档 分组中位数", p_qual_area),
                 ("面积一元线性(log-log)", p_area_lin),
                 ("两列算式(log域)", p_two_log),
                 ("全特征线性回归(log域+岭)", p_linear)]:
    m, s = cv(fn)
    results.append((name, m, s))
    print(f"{name:24s} log-RMSE = {m:.4f} ± {s:.4f}")

print("\n[诊断] 线性每折:", [round(logrmse(p_linear(np.setdiff1d(idx, folds[k]), folds[k]), y[folds[k]]), 3) for k in range(10)])

print("\nK. 原始域 RMSE 同口径对照 + 『尺子决定冠军』")
for name, fn in [("全猜均值", p_mean), ("全猜中位数", p_median), ("按 OverallQual 分组", p_qual)]:
    sc = [rmse_raw(fn(np.setdiff1d(idx, folds[k]), folds[k]), y[folds[k]]) for k in range(10)]
    print(f"{name:24s} 原始 RMSE = {np.mean(sc):,.0f}")
print("(log 域下:均值 0.4067 vs 中位数 0.3991 → 中位数赢;原始域见上)")

print("\nL. 训练集内自测 vs CV(线性,过拟合痕迹)")
self_pred = p_linear(idx, np.arange(len(df)))
print(f"全量拟合再判自己 log-RMSE = {logrmse(self_pred, y):.4f}(CV 上是 {results[-1][1]:.4f})")

print("\nM. log-RMSE 换算直觉:e^v − 1 ≈ 典型偏差比例")
for v in [0.40, 0.25, 0.20, 0.15, 0.10, 0.02]:
    print(f"log-RMSE {v:.2f} → 典型偏差约 ±{np.expm1(v):.0%} 上下")

print("\n[诊断2] 第1折 log 残差最大的 8 个样本")
tr0, te0 = np.setdiff1d(idx, folds[0]), folds[0]
pred0 = p_linear(tr0, te0)
resid = np.abs(np.log1p(pred0) - np.log1p(y[te0]))
bad = np.argsort(resid)[::-1][:8]
diag = pd.DataFrame({
    "Id": df.iloc[te0[bad]]["Id"].values,
    "真值": y[te0[bad]], "预测": pred0[bad].round(0),
    "log残差": resid[bad].round(2),
    "OverallQual": df.iloc[te0[bad]]["OverallQual"].values,
    "GrLivArea": df.iloc[te0[bad]]["GrLivArea"].values,
})
print(diag.to_string(index=False))

print("\nN. 正文补核(面积档表/社区差价/列数账/两列算式)")
qs = np.percentile(df["GrLivArea"], [25, 50, 75])
b = np.digitize(df["GrLivArea"], qs)
print("面积四分档中位价(万):", [round(df["SalePrice"][b == k].median() / 1e4, 1) for k in range(4)])
nbm = df.groupby("Neighborhood")["SalePrice"].median()
oth_med = df[df["Neighborhood"] != "StoneBr"]["SalePrice"].median()
print(f"Veenker 中位 {nbm['Veenker'] / 1e4:.1f} 万 = 全市的 {nbm['Veenker'] / np.median(y):.2f} 倍")
print(f"StoneBr 中位 {nbm['StoneBr'] / 1e4:.1f} 万 = 非 StoneBr 中位的 {nbm['StoneBr'] / oth_med:.2f} 倍")
print(f"社区 {df['Neighborhood'].nunique()} / 车库类型 {df['GarageType'].nunique()} / 供暖 {df['Heating'].nunique()}")
mq, ma = df["OverallQual"].mean(), df["GrLivArea"].mean()
X2 = np.vstack([np.ones(len(df)), df["OverallQual"], df["GrLivArea"]]).T
c2, *_ = np.linalg.lstsq(X2, y, rcond=None)
print(f"两列算式(原始域,中心化): {c2[0] + c2[1] * mq + c2[2] * ma:,.0f} + {c2[1]:,.0f}×(质量−{mq:.1f}) + {c2[2]:.0f}×(面积−{ma:.0f})")
for i in (0, 1):
    p2 = c2[0] + c2[1] * df["OverallQual"][i] + c2[2] * df["GrLivArea"][i]
    print(f"  Id{df['Id'][i]}: 预测 {p2 / 1e4:.1f} 万 实际 {y[i] / 1e4:.2f} 万 差 {(p2 / y[i] - 1) * 100:.1f}%")

print("\nP. 完整模型折外残差前6(正文「错得最惨的五套房」与样例两房口径)")
oof = np.zeros(len(df))
for k in range(10):
    oof[folds[k]] = p_linear(np.setdiff1d(idx, folds[k]), folds[k])
res = np.abs(np.log1p(oof) - np.log1p(y))
for i in np.argsort(res)[::-1][:6]:
    print(f"Id{df['Id'][i]}: {df['Neighborhood'][i]:8s} 面积 {df['GrLivArea'][i]:5d} 质量 {df['OverallQual'][i]:2d} "
          f"折外预测 {oof[i] / 1e4:5.1f} 万 实际 {y[i] / 1e4:5.1f} 万 条件 {df['SaleCondition'][i]}")
print(f"样例两房折外差: Id1 {(oof[0] / y[0] - 1) * 100:+.1f}%  Id2 {(oof[1] / y[1] - 1) * 100:+.1f}%")
