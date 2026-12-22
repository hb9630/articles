# 房价回归 · 一起学AI

「一起学AI」系列回归篇的配套仓库：文章全文、数据、复现脚本、手机互动页。

- 文章（官网专栏）：https://ieoss.cn/articles/2026-12-10-house-price-regression/
- 数据：美国 Ames 地区 2006–2010 年间 **1460 套房子的真实成交记录**（Kaggle「House Prices」训练集）

## 仓库内容

| 文件 / 目录 | 说明 |
|---|---|
| `article.md` | 文章全文 |
| `data/train.csv` | 训练数据（1460 行 × 81 列） |
| `data/house-prices-advanced-regression-techniques.zip` | Kaggle 原始数据包（train + test + 字段说明 + 提交样例） |
| `data/ames-official-decock-2011.xls` | De Cock (2011) 官方全量数据（2930 套） |
| `scripts/` | 实算脚本：分析（analyze.py）、绘图（plot.py）、账单复现（bill.py）、Excel 工具包 |
| `play/index.html` | 手机互动页：两个滑杆拖「质量分 + 面积」，机器当场出价 |
| `imgs/` | 文章配图 |

## 数据出处

- De Cock, D. (2011). *Ames, Iowa: Alternative to the Boston Housing Data*. Journal of Statistics Education, 19(3)
- Kaggle：[House Prices - Advanced Regression Techniques](https://www.kaggle.com/competitions/house-prices-advanced-regression-techniques)
- OpenML：[数据集 42165](https://www.openml.org/d/42165)

数据仅供学习使用。