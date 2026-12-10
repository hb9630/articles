# -*- coding: utf-8 -*-
"""链家北京成交数据:合篇版「从网上找数据预测房价」全部分析数字。
数据:Kaggle ruiqurm/lianjia(2011-2017 北京链家成交,318,851 行 × 26 列)。"""
import numpy as np
import pandas as pd

df = pd.read_csv("/tmp/mm-house/new.csv", encoding="gb18030", low_memory=False)
print("=" * 60)
print("A. 规模与时间范围")
print(f"行×列: {df.shape}; tradeTime {df['tradeTime'].min()} → {df['tradeTime'].max()}")
print(f"唯一小区数 Cid: {df['Cid'].nunique()}")

print("=" * 60)
print("B. 脏数据盘点(清洗前)")
print(f"totalPrice<10 万: {(df['totalPrice'] < 10).sum()} 套; >20000 万: {(df['totalPrice'] > 20000).sum()} 套")
print(f"square 异常(<5 或 >2000): {((df['square'] < 5) | (df['square'] > 2000)).sum()}")
ct = pd.to_numeric(df['constructionTime'], errors='coerce')
print(f"constructionTime 非年份数值(如「未知」): {ct.isna().sum() - df['constructionTime'].isna().sum()}")
print(f"livingRoom 非数值样本: {pd.to_numeric(df['livingRoom'], errors='coerce').isna().sum()}")
print("floor 示例:", df['floor'].dropna().sample(3, random_state=1).tolist())

# ---------- 清洗 ----------
d = df.copy()
d['tradeTime'] = pd.to_datetime(d['tradeTime'], errors='coerce')
d = d[(d['totalPrice'] >= 10) & (d['totalPrice'] <= 20000)]
d = d[(d['square'] >= 5) & (d['square'] <= 2000)]
for c in ['livingRoom', 'drawingRoom', 'bathRoom', 'constructionTime', 'ladderRatio', 'buildingType',
          'renovationCondition', 'buildingStructure']:
    d[c] = pd.to_numeric(d[c], errors='coerce')
d = d[(d['constructionTime'] >= 1900) | (d['constructionTime'].isna())]
fl = d['floor'].str.extract(r'^(?P<fhi>[高中低顶底])\s*(?P<flvl>\d+)')
d['floorHi'], d['floorLvl'] = fl['fhi'], pd.to_numeric(fl['flvl'])
d = d.dropna(subset=['floorHi'])
y = d['totalPrice'].values
lg = np.log(y)
print(f"\n清洗后:{len(d)} 行(丢弃 {len(df) - len(d)} 行,{(len(df) - len(d)) / len(df):.1%})")

print("=" * 60)
print("C. 分布")
print(f"中位数 {np.median(y):.0f} 万 / 均值 {y.mean():.0f} 万 / 偏度 {pd.Series(y).skew():.2f}")
print(f"P10 {np.percentile(y, 10):.0f} / P90 {np.percentile(y, 90):.0f} / max {y.max():.0f} 万")
print(f"面积中位 {d['square'].median():.0f} ㎡;建造年代中位 {d['constructionTime'].median():.0f}")

print("=" * 60)
print("D. 行情:2011 vs 2017(分布漂移的活例)")
d['year'] = d['tradeTime'].dt.year
yr = d.groupby('year').agg(n=('totalPrice', 'size'), med=('totalPrice', 'median'))
print(yr.to_string())

print("=" * 60)
print("E. 小区差价:分组中位价的最高 vs 最低(样本>=50 套的小区)")
g = d.groupby('Cid')['totalPrice'].agg(['size', 'median'])
g = g[g['size'] >= 50]
print(f"达标小区 {len(g)} 个;中位价最低 {g['median'].min():.0f} 万,最高 {g['median'].max():.0f} 万,倍数 {g['median'].max() / g['median'].min():.1f}x")

print("=" * 60)
print("F. 方法阶梯 log-RMSE(10 折 CV,种子 42)")
rng = np.random.default_rng(42)
idx = rng.permutation(len(d))
folds = np.array_split(idx, 10)

def logrmse(p, a):
    return np.sqrt(np.mean((np.log1p(p) - np.log1p(a)) ** 2))

def cv(fn):
    return np.mean([logrmse(fn(np.setdiff1d(idx, folds[k]), folds[k]), y[folds[k]]) for k in range(10)])

def p_median(tr, te):
    return np.full(len(te), np.median(y[tr]))

def p_cid(tr, te):
    tab = d.iloc[tr].groupby('Cid')['totalPrice'].median()
    return d.iloc[te]['Cid'].map(tab).fillna(np.median(y[tr])).values

def p_area(tr, te):
    Xtr = np.c_[np.ones(len(tr)), np.log(d['square'].values[tr])]
    c, *_ = np.linalg.lstsq(Xtr, lg[tr], rcond=None)
    return np.expm1(np.c_[np.ones(len(te)), np.log(d['square'].values[te])] @ c)

def p_cid_year(tr, te):
    tab = d.iloc[tr].groupby(['Cid', 'year'])['totalPrice'].median()
    keys = pd.MultiIndex.from_arrays([d.iloc[te]['Cid'].values, d.iloc[te]['year'].values])
    return pd.Series(keys.map(tab).values, index=d.iloc[te].index).fillna(np.median(y[tr])).values

# 线性回归特征:面积/户型/楼层/年代/装修/结构/电梯/地铁/区/梯户比 + 成交年份
# (不含小区 id 维度爆炸;不含 price 单价/社区均价 = 泄漏列)
d['floorHiMid'] = (d['floorHi'] == '中').astype(float)
d['floorHiHigh'] = (d['floorHi'] == '高').astype(float)
d['yearNum'] = d['year'] - 2010
num_cols = ['square', 'livingRoom', 'drawingRoom', 'bathRoom', 'floorLvl', 'constructionTime',
            'ladderRatio', 'elevator', 'subway', 'floorHiMid', 'floorHiHigh', 'yearNum']
cat_cols = ['buildingType', 'renovationCondition', 'buildingStructure', 'district']
Xn = d[num_cols].copy()
for c in num_cols:
    Xn[c] = Xn[c].fillna(Xn[c].median())
Xc = pd.get_dummies(d[cat_cols].astype(str).fillna('nan'), dummy_na=False)
Nv, Cv = Xn.values.astype(float), Xc.values.astype(float)
print(f"[线性矩阵] 数值 {Nv.shape[1]} + 独热 {Cv.shape[1]}")

def p_linear(tr, te):
    mu, sd = Nv[tr].mean(0), Nv[tr].std(0)
    sd[sd < 1e-8] = 1.0
    Xtr = np.hstack([(Nv[tr] - mu) / sd, Cv[tr], np.ones((len(tr), 1))])
    Xte = np.hstack([(Nv[te] - mu) / sd, Cv[te], np.ones((len(te), 1))])
    lam = 10.0
    pen = np.eye(Xtr.shape[1]) * lam
    pen[-1, -1] = 0.0
    c = np.linalg.solve(Xtr.T @ Xtr + pen, Xtr.T @ lg[tr])
    return np.clip(np.expm1(Xte @ c), 10, None)

# 泄漏演示:「单价」列 = 总价÷面积,是答案的镜像
def p_cheat_price(tr, te):
    return d['price'].values[te] * d['square'].values[te] / 10000

def p_linear_noyear(tr, te):
    m_ = Nv[tr][:, :-1]
    mu, sd = m_.mean(0), m_.std(0)
    sd[sd < 1e-8] = 1.0
    Xtr = np.hstack([(m_ - mu) / sd, Cv[tr], np.ones((len(tr), 1))])
    Xte = np.hstack([(Nv[te][:, :-1] - mu) / sd, Cv[te], np.ones((len(te), 1))])
    pen = np.eye(Xtr.shape[1]) * 10.0
    pen[-1, -1] = 0.0
    c = np.linalg.solve(Xtr.T @ Xtr + pen, Xtr.T @ lg[tr])
    return np.clip(np.expm1(Xte @ c), 10, None)

res = []
for name, fn in [("全猜中位数", p_median), ("按小区分组猜中位数", p_cid),
                 ("小区×成交年份 分组", p_cid_year),
                 ("只用面积一条直线", p_area), ("全属性线性回归(不含年份)", p_linear_noyear),
                 ("全属性线性回归(含年份)", p_linear),
                 ("作弊·误用单价列", p_cheat_price)]:
    m = cv(fn)
    res.append((name, m))
    print(f"{name:16s} log-RMSE = {m:.4f}(±{np.expm1(m):.0%})")

print("\nG. 面积 log-log 斜率")
c, *_ = np.linalg.lstsq(np.c_[np.ones(len(d)), np.log(d['square'])], lg, rcond=None)
print(f"斜率 {c[1]:.3f} → 面积翻倍总价 ×{2 ** c[1]:.2f}")

print("\nH. 相关性 TOP(数值列,剔除泄漏列)")
corr = d[num_cols + ['totalPrice']].corr()['totalPrice'].drop('totalPrice').abs().sort_values(ascending=False)
print(corr.round(3).to_string())
