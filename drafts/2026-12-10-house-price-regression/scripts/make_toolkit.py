# -*- coding: utf-8 -*-
"""生成房价篇 Excel 工具包 scripts/excel-toolkit/house-price-excel.xlsx。
sheet 数据:1460 行关键列 + 预测/残差公式列;sheet 求解:LINEST + 三条件验证 + 代入;
sheet 账单:复现正文账单表(贡献 = w × 差分);sheet 调价单摘录:bill.py 口径 w 前 10 行。
在文章目录下运行: python3 scripts/make_toolkit.py
"""
import os
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "scripts", "excel-toolkit")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(os.path.join(ROOT, "data", "train.csv"))
y = df["SalePrice"].values

# 账单口径(bill.py):原始域 + 中心化 + 最小二乘, 取 w 供调价单摘录
num_cols = df.select_dtypes("number").columns.drop(["Id", "SalePrice"])
X = df[num_cols].copy()
X["YearBuilt"] = df["YearBuilt"].max() - df["YearBuilt"]
X = X.fillna(X.median())
cat_cols = [c for c in df.columns if c not in num_cols and c not in ("Id", "SalePrice")]
Xcat = pd.get_dummies(df[cat_cols].astype(str), dummy_na=False)
Nv = (X - X.mean(axis=0)).values.astype(float)
Cv = (Xcat - Xcat.mean(axis=0)).values.astype(float)
A = np.hstack([Nv, Cv, np.ones((len(df), 1))])
w, *_ = np.linalg.lstsq(A, y, rcond=None)
names = list(X.columns) + list(Xcat.columns) + ["<截距>"]
order = np.argsort(-np.abs(w[: Nv.shape[1]]))[:10]

wb = Workbook()

# ---------- 数据 ----------
ws = wb.active
ws.title = "数据"
cols = ["Id", "质量分", "居住面积", "成交价", "房龄", "地下室面积", "车位数"]
ws.append(cols + ["预测价(公式)", "残差(公式)"])
yr_max = int(df["YearBuilt"].max())
for _, row in df.iterrows():
    ws.append([row["Id"], row["OverallQual"], row["GrLivArea"], row["SalePrice"],
               yr_max - row["YearBuilt"], row["TotalBsmtSF"], row["GarageCars"], None, None])
n = len(df)
# LINEST 溢出在 求解!B3:B5: B3=面积系数c, B4=质量系数b, B5=截距a
for r in range(2, n + 2):
    ws.cell(row=r, column=8, value=f"=求解!$B$5+求解!$B$4*B{r}+求解!$B$3*C{r}")
    ws.cell(row=r, column=9, value=f"=D{r}-H{r}")
for c in "ABCDEFGHI":
    ws.column_dimensions[c].width = 12
ws.freeze_panes = "A2"

# ---------- 求解 ----------
ws = wb.create_sheet("求解")
ws["B1"] = "两列算式:价格 = a + b×质量分 + c×面积;最小二乘一个函数解出"
ws["B2"] = "把鼠标点在下格上,编辑栏里就是公式本身(365 自动溢出三行;老版本选中按 Ctrl+Shift+Enter):"
ws["B3"] = "=LINEST(数据!D2:D1461, 数据!B2:C1461, TRUE, FALSE)"
ws["C3"] = "溢出三行:第 1 行=面积系数 c(≈56),第 2 行=质量系数 b(≈32,800),第 3 行=截距(≈ −104,093);LINEST 返回顺序与列序相反。正文的「18.1 万打底」是平均房处的预测,见 B17"
ws["B7"] = "最小值三条件:残差加总 / 按质量加权 / 按面积加权,都≈零(浮点尾巴,量级 1e-5~1e-2,而数据量级 1e5~1e9)"
ws["B8"] = "残差加总";     ws["C8"] = "=SUM(数据!I2:I1461)"
ws["B9"] = "质量加权加总"; ws["C9"] = "=SUMPRODUCT(数据!I2:I1461,数据!B2:B1461)"
ws["B10"] = "面积加权加总"; ws["C10"] = "=SUMPRODUCT(数据!I2:I1461,数据!C2:C1461)"
ws["B12"] = "代入样例两套房(正文:Id 1 预测 22.1 万差 6%;Id 2 预测 16.3 万差 10%)"
ws["B13"] = "Id 1 CollgCr 预测"; ws["C13"] = "=$B$5+$B$4*数据!B2+$B$3*数据!C2"
ws["B14"] = "Id 2 Veenker 预测"; ws["C14"] = "=$B$5+$B$4*数据!B3+$B$3*数据!C3"
ws["B15"] = "实际价";           ws["C15"] = "=数据!D2"; ws["D15"] = "=数据!D3"
ws["B16"] = "差(预测÷实际−1)"; ws["C16"] = "=C13/C15-1"; ws["D16"] = "=C14/D15-1"
ws["B17"] = "平均房处的预测(=正文 18.1 万打底,应≈180,921)"
ws["C17"] = "=$B$5+$B$4*AVERAGE(数据!B2:B1461)+$B$3*AVERAGE(数据!C2:C1461)"
ws.column_dimensions["B"].width = 46
ws.column_dimensions["C"].width = 34
for r in (1, 7, 12):
    ws.cell(row=r, column=2).font = Font(bold=True)

# ---------- 账单 ----------
ws = wb.create_sheet("账单")
ws["A1"] = "给 Id 1 (CollgCr) 开账单:贡献 = w × (这套房 − 平均房);w 为 79 列模型解出(摘录见「调价单摘录」)"
rows = [
    ("平均房基准价", None, 180921),
    ("房龄 7 年(平均 38.7)", "E", w[names.index("YearBuilt")]),
    ("面积 1710(平均 1515)", "C", w[names.index("GrLivArea")]),
    ("质量分 7(平均 6.1)", "B", w[names.index("OverallQual")]),
    ("地下室 856(平均 1057)", "F", w[names.index("TotalBsmtSF")]),
    ("车位 2 个(平均 1.8)", "G", w[names.index("GarageCars")]),
    ("其余数值列合计", None, 8515),
    ("文字开关列合计", None, -5986),
]
ws.append(["账单项目", "这套房−平均房(公式)", "贡献(美元,公式)"])
r0 = 2
for i, (label, col, wv) in enumerate(rows):
    r = r0 + i
    ws.append([label, f"=数据!{col}2-AVERAGE(数据!{col}:{col}1461)" if col else "",
               f"={wv:.1f}*B{r}" if col else None])
ws.append(["模型出价", "", f"=SUM(C{r0}:C{r0 + len(rows) - 1})"])
ws.append(["实际成交", "", 208500])
ws.column_dimensions["A"].width = 26
ws.column_dimensions["B"].width = 26
ws.column_dimensions["C"].width = 18

# ---------- 调价单摘录 ----------
ws = wb.create_sheet("调价单摘录")
ws.append(["列", "w(美元/单位)"])
for k in order:
    ws.append([names[k], round(float(w[k]), 1)])
ws.append(["…共 838 行,完整值见 bill.py", ""])
ws.column_dimensions["A"].width = 22
ws.column_dimensions["B"].width = 16

path = os.path.join(OUT, "house-price-excel.xlsx")
wb.save(path)
print("saved:", path, os.path.getsize(path), "bytes")