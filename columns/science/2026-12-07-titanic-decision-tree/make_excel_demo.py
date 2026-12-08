# -*- coding: utf-8 -*-
"""生成《决策树 Excel 演示》titanic-tree-excel.xlsx：
Sheet1 玩法说明；Sheet2 泰坦尼克真卷（嵌套 IF 公式 + 判分统计）；
Sheet3 超市品类模板（模拟示例数据 + 示例树公式）。
公式与上篇两层树完全等价（判卷 322/418 = 77.0%，已用 Python 核对）。"""
import csv
import random
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

wb = Workbook()

HEAD = Font(bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="257de0")
NOTE = Font(color="666666", size=10)

# ============ Sheet1 玩法说明 ============
ws = wb.active
ws.title = "玩法说明"
lines = [
    ("决策树，其实就是一条 Excel 公式", True),
    ("", False),
    ("上篇那棵两层决策树，翻译成 Excel 就是一行嵌套 IF：", False),
    ('=IF(B2="女", IF(C2<=2, 1, 0), IF(IF(D2="",28,D2)<=6.5, 1, 0))', True),
    ("读法：是女性吗？——是，再问「一二等舱吗」（舱位 1/2/3，≤2 即一二等）；否，问「年龄 ≤ 6.5 岁吗」（年龄空着按 28 岁算）。", False),
    ("1 = 预测生还，0 = 预测遇难。整棵树的知识，全在这一行里。", False),
    ("", False),
    ("【泰坦尼克演示】sheet：418 名真实乘客，E 列每行一条上面的公式，现场判卷——", False),
    ("顶部统计格显示「对了多少人」和准确率（应为 322 / 77.0%）。", False),
    ("试试把 E 列公式里的 6.5 改成 12、28 改成 20，向下填充：分数会动——你在亲手拧模型的旋钮。", False),
    ("", False),
    ("【超市品类模板】sheet：一份模拟的小超市在售清单（示例数据，非真实），", False),
    ("同样一行 IF 预测「好卖不好卖」。换成你自己的流水：", False),
    ("把数据整理成同样列结构，再把 AI 帮你学出的树翻成 IF 公式贴进来即可。", False),
    ("", False),
    ("怎么让 AI 学树：把销售表丢给 AI，说「用决策树分析哪些商品好卖，", False),
    ("把树写成 Excel 嵌套 IF 公式给我」——就是上篇、下篇讲的全过程。", False),
    ("", False),
    ("输入列都做了下拉框：值填什么，点单元格就有列表可选，不怕拼错。", False),
]
for i, (txt, bold) in enumerate(lines, 1):
    c = ws.cell(row=i, column=1, value=txt)
    if bold: c.font = Font(bold=True, color="257de0" if i > 1 else "191919")
ws.column_dimensions["A"].width = 78

# ============ Sheet2 泰坦尼克演示 ============
ws = wb.create_sheet("泰坦尼克演示")
DATA = "data/"
test = list(csv.DictReader(open(DATA + "test.csv", encoding="utf-8")))
ans = {r["PassengerId"]: int(r["Survived"]) for r in csv.DictReader(open(DATA + "test_answer.csv", encoding="utf-8"))}

ws["A1"] = "预测公式（可改）→"; ws["A1"].font = Font(bold=True)
ws["B1"] = '=IF(B3="女", IF(C3<=2, 1, 0), IF(IF(D3="",28,D3)<=6.5, 1, 0))'
ws["B1"].font = Font(bold=True, color="257de0")
ws["F1"] = "对了几人"; ws["G1"] = '=COUNTIF(G3:G420,1)'
ws["H1"] = "准确率"; ws["I1"] = '=AVERAGE(G3:G420)'
for col in ("F1", "H1"): ws[col].font = Font(bold=True)

headers = ["乘客编号", "性别", "舱位 1/2/3", "年龄", "预测（公式）", "真实结局", "对=1 错=0"]
for j, h in enumerate(headers, 1):
    c = ws.cell(row=2, column=j, value=h)
    c.font, c.fill = HEAD, FILL
    c.alignment = Alignment(horizontal="center")

for i, r in enumerate(test):
    row = 3 + i
    ws.cell(row=row, column=1, value=int(r["PassengerId"]))
    ws.cell(row=row, column=2, value="女" if r["Sex"] == "female" else "男")
    ws.cell(row=row, column=3, value=int(r["Pclass"]))
    ws.cell(row=row, column=4, value=float(r["Age"]) if r["Age"] else None)
    ws.cell(row=row, column=5, value=f'=IF(B{row}="女", IF(C{row}<=2, 1, 0), IF(IF(D{row}="",28,D{row})<=6.5, 1, 0))')
    ws.cell(row=row, column=6, value=ans[r["PassengerId"]])
    ws.cell(row=row, column=7, value=f'=IF(E{row}=F{row}, 1, 0)')
ws.cell(row=422, column=1, value="真实结局来自历史名单（下篇「判卷」口径）；Age 空格 = 原始缺失").font = NOTE
for col, w in zip("ABCDEFG", (10, 11, 10, 9, 12, 10, 10)):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A3"
from openpyxl.worksheet.datavalidation import DataValidation
dv_sex = DataValidation(type="list", formula1='"女,男"', allow_blank=True)
ws.add_data_validation(dv_sex); dv_sex.add("B3:B420")

# ============ Sheet3 超市品类模板（模拟数据） ============
ws = wb.create_sheet("超市品类模板")
random.seed(7)
cats = ["零食", "饮料", "日用", "生鲜"]
pos = ["收银台", "主货架", "入口端架"]
rows = []
for i in range(40):
    cat, p = random.choice(cats), random.choice(pos)
    promo = random.choice(["是", "否"])
    label = 1 if (p == "收银台" and promo == "是") or (p != "收银台" and cat == "零食") else 0
    if random.random() < 0.15:  # 一点噪声，别让示例假得完美
        label = 1 - label
    rows.append((f"{cat}-{i+1:02d}", cat, p, promo, label))

ws["A1"] = "示例树公式（模拟数据学出，仅演示形态）→"; ws["A1"].font = Font(bold=True)
ws["F1"] = '=IF(C3="收银台", IF(E3="是", 1, 0), IF(B3="零食", 1, 0))'
ws["F1"].font = Font(bold=True, color="257de0")
headers = ["商品（示例）", "品类", "位置", "是否促销", "好卖=1", "公式预测", "对=1 错=0"]
for j, h in enumerate(headers, 1):
    c = ws.cell(row=2, column=j, value=h)
    c.font, c.fill = HEAD, FILL
    c.alignment = Alignment(horizontal="center")
for i, (name, cat, p, promo, label) in enumerate(rows):
    row = 3 + i
    ws.cell(row=row, column=1, value=name)
    ws.cell(row=row, column=2, value=cat)
    ws.cell(row=row, column=3, value=p)
    ws.cell(row=row, column=4, value=promo)
    ws.cell(row=row, column=5, value=label)
    ws.cell(row=row, column=6, value=f'=IF(C{row}="收银台", IF(D{row}="是", 1, 0), IF(B{row}="零食", 1, 0))')
    ws.cell(row=row, column=7, value=f'=IF(F{row}=E{row}, 1, 0)')
ws["I2"] = "示例准确率"; ws["I2"].font = Font(bold=True)
ws["J2"] = '=AVERAGE(G3:G42)'
c = ws.cell(row=44, column=1, value="示例数据为模拟；规律：收银台看促销、其他位置看零食。换成你的真实流水 + AI 学出的树即可复用。"); c.font = NOTE
for col, w in zip("ABCDEFG", (13, 8, 10, 10, 8, 10, 10)):
    ws.column_dimensions[col].width = w
dv_cat = DataValidation(type="list", formula1='"零食,饮料,日用,生鲜"', allow_blank=True)
dv_pos = DataValidation(type="list", formula1='"收银台,主货架,入口端架"', allow_blank=True)
dv_bin = DataValidation(type="list", formula1='"是,否"', allow_blank=True)
for dv, rng in [(dv_cat, "B3:B200"), (dv_pos, "C3:C200"), (dv_bin, "D3:D200")]:
    ws.add_data_validation(dv); dv.add(rng)
c = ws.cell(row=46, column=1, value="换成你的数据三步：① 列照上面摆（品类/位置/是否促销/好卖1或0）；② 值跟下拉框写法一致；③ 公式下拉填充。值填什么，下拉框会告诉你。")
c.font = NOTE

wb.save("titanic-tree-excel.xlsx")
print("已生成 titanic-tree-excel.xlsx")
