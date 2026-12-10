# 公众号文章仓库

每日 1 篇公众号文章的写作与管理。所有指令与文章均使用简体中文

## 目录结构

```
posts/
├── CLAUDE.md            # 本文件：写作规范与流程
├── topics.md            # 选题池（想法、交叉选题、待写清单）
├── columns/             # 定稿按主栏目归档
│   ├── editorial/       # 社评：以观点为主
│   ├── science/         # 科普：讲透一个主题
│   ├── news/            # 新闻综述：梳理事实、来源随文标注
│   └── ads/             # 广告软文：推广与转化
├── drafts/              # 写作中与未发布的稿子；发布日才挪进 columns/（官网不可见）
└── templates/           # 各栏目写作模板
```

## 一篇文章一个目录

每篇文章独立成目录，命名 `YYYY-MM-DD-<slug>`：

```
columns/news/2026-11-24-ai-frontier-and-reality/
├── article.md    # 正文（唯一必需）
├── outline.md    # 配图大纲（可选，交由配图技能使用）
└── imgs/         # 该文配图：cover.svg + 01-xxx.svg, 02-xxx.svg …
```

- slug 用英文短横线命名，与文章主题对应
- 正文中图片一律用相对路径 `imgs/xxx.svg`
- 配图在文章目录内生成，禁止把图堆进公共目录

## frontmatter 规范

```yaml
---
title: 文章标题
slug: english-slug
date: 2026-11-24
column: news            # 主栏目：editorial | science | news | ads | draft
tags: [黎曼猜想, 数学]   # 自由标注，交叉属性也写在这里
status: draft           # draft | ready | published
summary: 一句话摘要（列表页/检索用）
description: 发公众号时的摘要文案
coverImage: imgs/cover.svg
---
```

## 交叉选题规则

- **主栏目唯一**：按文章的主要成分决定放哪个目录。事实梳理为主体、观点仅作编者按 → news；观点为主体 → editorial；讲透一个知识主题 → science。
- **交叉属性写在 tags**：如"黎曼猜想的社评"放 editorial，tags 写 `[黎曼猜想, 数学, 时评]`。检索某主题全部文章：`grep -rl "黎曼猜想" columns/`。
- 同一主题的新闻、科普、社评各成独立文章，互相在文末加"相关阅读"链接。

## 每日写作流程

1. **选题**：查看 `topics.md`，选定今日 1~2 题；临时想法随时补进选题池
2. **建目录**：`drafts/YYYY-MM-DD-<slug>/`，从 `templates/<栏目>.md` 复制骨架（先住草稿区，官网不可见）
3. **写作**：按模板结构展开，status: draft
4. **配图**：按需调用 baoyu-article-illustrator 技能，图存入该文 `imgs/`
5. **定稿**：status 改为 ready，视情况在 topics.md 勾掉该题
6. **提交**：commit 并 push 到 `git@big2:repository/posts.git`（main 分支）
7. **发布日双发**：公众号群发后 `git mv drafts/<slug> columns/<主栏目>/`，commit push，再跑 `sh site/deploy.sh` 同步官网

## 官网双发（ieoss.cn/articles）

官网文章专栏与公众号同步，纯静态直读磁盘，构建发布全在仓库内：

- **收录规则**：`site/build.py` 只收录 `columns/` 下的文章——未发布稿放 `drafts/`，官网自然不可见
- **只放最终文章**：每篇只带 `article.md` + `imgs/` 配图，源数据/大文件不上官网；`video/` 不进 git（.gitignore）
- **附件**：文章若带 `scripts/lianjia/` 式工具包，构建时自动打 zip 挂页面下载卡片（浏览器直下，无需专门下载位）
- **发布**：amdr9 上 `sh site/deploy.sh` —— 构建 + rsync 到 `tx:/var/www/articles`（nginx 已配 `^~ /articles/` 静态别名，平时不用动）
- markdown 渲染库 vendor 在 `site/vendor/`，任何机器零依赖可跑

## 文风要求（沿用已发文章的基线）

- 事实与观点分离：综述类文章正文只陈述事实，个人观点放"编者按"
- 来源随文标注（媒体、机构、论文编号、链接），不空口断言
- 长文分节，每节配小标题；配图有信息量而非装饰
- 文末附 AI 辅助声明，列出事实素材来源
