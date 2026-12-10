# -*- coding: utf-8 -*-
"""挂牌数据方法阶梯：全猜中位数 -> 面积直线 -> 分组中位 -> 线性回归，10 折 CV + 留一报价"""
import numpy as np
import pandas as pd

df = pd.read_csv("xiaoqu.csv")
print(f"原始行数: {len(df)}")
# 清洗
df = df[(df["挂牌价(万)"] >= 100) & (df["面积(㎡)"] >= 20) & (df["面积(㎡)"] <= 200)]
df["室"] = df["户型"].str.extract(r"^(\d+)室").astype(float)
df["厅"] = df["户型"].str.extract(r"室(\d+)厅").astype(float)
df = df.dropna(subset=["室", "厅", "面积(㎡)", "楼层"])
print(f"清洗后: {len(df)} 套")
print(df.groupby("小区名")["挂牌价(万)"].agg(["size", "median", "min", "max"]).to_string())

y = df["挂牌价(万)"].values
lg = np.log(y)
print(f"\n全表: 中位 {np.median(y):.0f} 万, 均值 {y.mean():.0f} 万, 范围 {y.min():.0f}-{y.max():.0f}")

# ---- 10 折 CV ----
rng = np.random.default_rng(42)
idx = rng.permutation(len(df))
folds = np.array_split(idx, 10)

def logrmse(p, a):
    return np.sqrt(np.mean((np.log1p(p) - np.log1p(a)) ** 2))

def cv(fn):
    return np.mean([logrmse(fn(np.setdiff1d(idx, folds[k]), folds[k]), y[folds[k]]) for k in range(10)])

def p_median(tr, te):
    return np.full(len(te), np.median(y[tr]))

def p_area(tr, te):
    Xtr = np.c_[np.ones(len(tr)), np.log(df["面积(㎡)"].values[tr])]
    c, *_ = np.linalg.lstsq(Xtr, lg[tr], rcond=None)
    return np.expm1(np.c_[np.ones(len(te)), np.log(df["面积(㎡)"].values[te])] @ c)

abin = np.digitize(df["面积(㎡)"], np.percentile(df["面积(㎡)"], [33, 66]))
def p_group(tr, te):
    g = df["小区名"].values
    tab = pd.DataFrame({"g": g[tr], "a": abin[tr], "y": y[tr]}).groupby(["g", "a"])["y"].median()
    keys = list(zip(g[te], abin[te]))
    return pd.Series(keys).map(tab).fillna(np.median(y[tr])).values

# 线性回归特征：log面积/室/厅/总层数/年代/楼层档/南北/小区哑变量
fl = df["楼层"].map({"高": 2, "中": 1, "低": 0, "顶": 2, "底": 0}).values.astype(float)
feat = np.c_[
    np.log(df["面积(㎡)"].values), df["室"].values, df["厅"].values,
    df["总层数"].values.astype(float), df["建造年代"].values.astype(float),
    (fl >= 2).astype(float), (fl == 1).astype(float),
    df["朝向"].str.contains("南").astype(float).values,
    (df["小区名"] == "黄庄小区").astype(float).values,
    (df["小区名"] == "科育小区").astype(float).values,
]
Nv = feat.astype(float)
Nv = np.nan_to_num(Nv, nan=np.nanmedian(Nv, axis=0))

def p_linear(tr, te):
    mu, sd = Nv[tr].mean(0), Nv[tr].std(0)
    sd[sd < 1e-8] = 1.0
    Xtr = np.hstack([(Nv[tr] - mu) / sd, np.ones((len(tr), 1))])
    Xte = np.hstack([(Nv[te] - mu) / sd, np.ones((len(te), 1))])
    pen = np.eye(Xtr.shape[1]) * 3.0
    pen[-1, -1] = 0.0
    c = np.linalg.solve(Xtr.T @ Xtr + pen, Xtr.T @ lg[tr])
    return np.clip(np.expm1(Xte @ c), 50, None)

print("\n方法阶梯（10 折交叉验证）")
res = []
for name, fn in [("全猜中位数", p_median), ("只用面积直线", p_area),
                 ("小区x面积档分组中位", p_group), ("多特征线性回归", p_linear)]:
    m = cv(fn)
    res.append((name, m))
    print(f"{name:16s} log-RMSE = {m:.4f}  平均报偏 ±{np.expm1(m):.0%}")

# ---- 「给你家那套房报价」：留一演示（东南小区 2室1厅 中位面积那套真房源）----
cand = df[(df["小区名"] == "东南小区") & (df["室"] == 2) & (df["厅"] == 1)].copy()
hold_i = (cand["面积(㎡)"] - cand["面积(㎡)"].median()).abs().idxmin()
hold = df.loc[hold_i]
rest = df.drop(hold_i)
print(f"\n留一演示: 东南小区 {hold['户型']} {hold['面积(㎡)']}㎡ {hold['楼层']}楼层(共{hold['总层数']}层) {int(hold['建造年代'])}年 实际挂牌 {hold['挂牌价(万)']:.0f} 万")
yr2 = rest["挂牌价(万)"].values
print(f"  全猜片区中位: {np.median(yr2):.0f} 万")
g2 = pd.DataFrame({"g": rest["小区名"].values, "a": np.digitize(rest["面积(㎡)"], np.percentile(df["面积(㎡)"], [33, 66])), "y": yr2}).groupby(["g", "a"])["y"].median()
print(f"  小区x面积档: {g2.loc[(hold['小区名'], abin[hold_i])]:.0f} 万")
lg2 = np.log(yr2)
Nv2 = feat[df.index.get_indexer(rest.index)].astype(float)
mu, sd = Nv2.mean(0), Nv2.std(0)
sd[sd < 1e-8] = 1.0
Xtr = np.hstack([(Nv2 - mu) / sd, [[1.0]] * len(rest)])
xte = np.hstack([(feat[hold_i].astype(float).reshape(1, -1) - mu) / sd, [[1.0]]])
pen = np.eye(Xtr.shape[1]) * 3.0
pen[-1, -1] = 0.0
c, *_ = np.linalg.lstsq(Xtr.T @ Xtr + pen, Xtr.T @ lg2, rcond=None)
pred = np.expm1(xte @ c)[0]
print(f"  线性回归预测: {pred:.0f} 万 (相对实际挂牌偏差 {pred / hold['挂牌价(万)'] - 1:+.0%})")

# 面积-价格直观关系（给文章用）
print("\n按面积档的全表中位价:")
for lo, hi in [(30, 50), (50, 70), (70, 90), (90, 200)]:
    seg = df[(df["面积(㎡)"] >= lo) & (df["面积(㎡)"] < hi)]
    if len(seg):
        print(f"  {lo}-{hi}㎡: n={len(seg)} 中位 {seg['挂牌价(万)'].median():.0f} 万")

# ---- 居室与楼层:分组统计 + 特征消融(给文章「居室与楼层,市场认多少」一节) ----
print("\n== 按居室 ==")
print(df.groupby("室").agg(n=("挂牌价(万)", "size"), 中位总价=("挂牌价(万)", "median"),
                           中位面积=("面积(㎡)", "median"), 中位单价=("单价(元/平)", "median")).round(0).to_string())
print("\n== 同面积档(50-90㎡)内按楼层位置看单价 ==")
mid = df[(df["面积(㎡)"] >= 50) & (df["面积(㎡)"] < 90)]
print(mid.groupby("楼层")["单价(元/平)"].agg(["size", "median"]).reindex(["低", "中", "高", "顶"]).to_string())

print("\n== 消融:面积 → +居室 → +楼层(10 折 CV) ==")
def reg_factory(cols_fn):
    def f(tr, te):
        Xtr, Xte = cols_fn(tr), cols_fn(te)
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd[sd < 1e-8] = 1.0
        A = np.hstack([(Xtr - mu) / sd, np.ones((len(tr), 1))])
        B = np.hstack([(Xte - mu) / sd, np.ones((len(te), 1))])
        pen = np.eye(A.shape[1]) * 3.0
        pen[-1, -1] = 0.0
        c = np.linalg.solve(A.T @ A + pen, A.T @ lg[tr])
        return np.clip(np.expm1(B @ c), 50, None)
    return f

la = np.log(df["面积(㎡)"].values)
flv = df["楼层"].map({"高": 2, "中": 1, "低": 0, "顶": 2, "底": 0}).values.astype(float)
for name, fn in [
    ("面积 only", lambda tr: np.c_[la[tr]]),
    ("面积+居室", lambda tr: np.c_[la[tr], df["室"].values[tr]]),
    ("面积+居室+楼层档", lambda tr: np.c_[la[tr], df["室"].values[tr], (flv >= 2)[tr].astype(float), (flv == 1)[tr].astype(float)]),
]:
    m = cv(reg_factory(fn))
    print(f"{name:14s} log-RMSE = {m:.4f} (±{np.expm1(m):.0%})")
