---
type: mixed
density: per-section
style: minimal-flat
palette: default
language: zh
image_count: 5
backend: hand-written-svg
note: 用户明确要求 SVG 插图，跳过 raster 后端，由 Claude 手写自包含 SVG
---

# 插图大纲

| # | 位置 | 目的 | 视觉内容 | 文件 |
|---|------|------|----------|------|
| 0 | frontmatter coverImage | 封面 | 左「数学卷子+红勾」右「工程图纸+问号」两卡片对比，中间 VS，标题居上 | cover.svg |
| 1 | 开头节末（两个新闻对比后） | 一图看懂全文对立结构 | 左面板：试卷图形+机器批改要点（绿）；右面板：图纸图形+物理说了算要点（橙） | 01-comparison-two-exams.svg |
| 2 | 「一场 AI 考砸的考试」节末 | 数据可视化：分数落差的冲击 | 三根分数条：教科书问答 90+、真实工程 <50%、获奖线 0.138，附赛制注脚 | 02-infographic-score.svg |
| 3 | 「分界线在哪」节末 | 全文核心判据的可视化 | 左：电脑里的秒级验证闭环（四节点循环，绿）；右：真实世界的断裂链路（设计→审图→盖章→工地，橙），底部引用「物理不在乎你的代码能不能编译通过」 | 03-flowchart-two-loops.svg |
| 4 | 「这堵墙也在慢慢拆」节末 | 展望：分批搬进电脑的阶梯 | 四级台阶：计算器（已拿下）→ 代码/数学（正在拿下）→ 仿真（排队中）→ 装不进的（暂时靠人） | 04-framework-ladder.svg |
