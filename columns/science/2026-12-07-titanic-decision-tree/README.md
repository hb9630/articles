# 泰坦尼克公众号文章 · 工作文档

> 本目录是「泰坦尼克号机器学习科普文章（上篇：决策树）」的工作区。**上篇已发布**（公众号《九十三号楼》，标题《泰坦尼克，Jack 和 Rose 谁更能活下来？》）：https://mp.weixin.qq.com/s/ziCrxm1_pcNs4VzKnkh_Eg，已归入 posts 仓库 `columns/science/2026-12-07-titanic-decision-tree/`（图片在 `imgs/`）。
> **下篇（特征工程专题）在隔壁 `../2026-12-07-titanic-feature-engineering/`**：writeup 讲解 + 亲手造特征（称谓/独乘/幸运家庭，森林 80.6 登顶）。
> 内含 `verify_writeup.py`、`verify_features.py`、`make_charts.py`（三张图）；判卷口径与本目录一致（418 人答案按姓名对回 titanic3，data 指回本目录）。
> 最后更新：2026-12-07

## 这是什么项目

把泰坦尼克号乘客数据写成一篇**入门培训向的公众号科普文章**：讲数据、讲算法（决策树 + 随机森林对比），面向完全没学过机器学习的读者。原始方向是「竞赛满分之谜」的评论文章，后来按用户要求改成教学向，竞赛梗只保留结尾一句预告。

## 文件清单

| 文件 | 说明 |
|---|---|
| `article.md` | **文章正文（当前主稿）**。frontmatter 里是标题和摘要 |
| `make_charts.py` | 五张配图的绘图脚本（matplotlib，重跑即重渲） |
| `train_tree.py` | 真实实验脚本：891 行上构造决策树（文章图4 取数来源；**末尾 713/178 验证切分段是早期方案，已不进文章**，判卷数字一律以 `score_test.py` 为准） |
| `score_test.py` | **判卷脚本**：从 titanic3 按姓名找回 418 人真实结局（891 自查 100% 一致）→ 各模型判卷 + 深度扫描（891 练习 / 418 期末），文章所有判卷数字的来源 |
| `diag_match.py` | 一次性诊断脚本（排查 Kaggle↔titanic3 姓名差异用，可删） |
| `data/train.csv` | 训练集 891 行（datasciencedojo/datasets 镜像，头两行与文章一致） |
| `data/test.csv` | 测试集 418 行（PassengerId 892–1309，无答案列） |
| `data/titanic3.arff` | **全船 1309 人名单**（OpenML did=40945，Thomas Cason / Frank Harrell 版）——判卷答案出处；只用 survived 列，boat/body 两列会泄漏答案、绝不使用 |
| `data/test_answer.csv` | `score_test.py` 生成的 418 人真实结局（PassengerId + Survived） |
| `chart_scores.png` | 图：期末判卷成绩单（树3层 77.5 / 树2层 77.0 / 性别规则 76.6 / 随机森林 74.4 / 不限深 73.2 / 全猜 62.2，全部本机实测） |
| `chart_survival.png` | 图：舱位×性别生还率（96.8 / 92.1 / 50.0 / 36.9 / 15.7 / 13.5） |
| `chart_family.png` | 图：按同船亲属数逐档生还率（30.4 / 55.3 / 57.8 / 72.4 / 20.0 / 13.6） |
| `chart_tree.png` | 图：**真实学出的决策树**（根=性别；男问年龄≤6.5；女问一二等舱；四叶带真实人数/生还率） |
| `chart_depth.png` | 图：树深双曲线（891 练习涨到 98.0，418 期末回落 73.2，过拟合演示） |

所有产出只放本目录，**不往 C 盘复制**（用户要求）。

## 文章当前结构（约 4500 字）

1. **开头** — 为什么这份数据是机器学习第一课
2. **第一步 认识数据** — 数据框架：**1309 人全量名单 = 891 训练（带答案）+ 418 测试（抽掉答案）**；CSV 原始两行 → 真表格 → 字段小字典 → 标签/特征 → 数据脏（Age 缺 20%、Cabin 缺 77%）
3. **第二步 EDA** — 图2 + 图3，「妇女儿童优先」量化
4. **第三步 构造决策树** — 20 问比喻 → 三步构造（翻译成数字/选算法/按回车）→ 图4 真实树（根=性别、男问年龄≤6.5、女问一二等舱）→ 三个问题全是机器挑的 + 算法泛化（邮件/体检例子）
5. **第四步 判卷（期末大考）** — 418 人按姓名对回 titanic3 全量名单补答案（891 自查 100% 一致）；底线 62.2、性别规则 76.6、两层树 77.0；括号里一句带过「真实项目用验证集」
6. **第五步 过拟合** — 图5 深度扫描（891 练习 78.7→98.0，418 期末 77→73.2，不限深 22 层 202 叶）→ 定义 + 限深应对
7. **第六步 随机森林** — 展开讲透：行放回抽样（每棵树约 37% 乘客没见过）、列限制（每次分叉只看 2 个特征）、投票抵巧合；图1 总成绩单（六个正文角色）+ 四个看点；特征工程比选算法重要；逻辑回归/SVM 删去留作下一篇
8. **彩蛋** — Jack/Rose 走真实树：Jack 男+>6.5岁→遇难（叶 16.8%）；Rose 女+一等舱→生还（叶 94.7%）
9. **结尾** — 流程地图 + 「数据泄漏」下期预告（呼应：名单公开、当年有人抄答案拿满分）
10. **参考来源** — 5 条

## 用户已定的偏好（改稿时必须遵守）

- **下篇（船票的秘密）不用竞赛叙事**（2026-12-07 定）：正文不提 writeup/解题报告/排行榜/作弊线/A·B 报告，用「高手/前人的拆解」泛指；方法出处只留在参考来源。称谓一节必须先讲透「年龄缺失两成」这个动机（呼应上篇脏数据），否则读者会问「称谓与年龄相关为何不用年龄」。行文用词：不说「开关」，直接叫「特征」（如「独自上船」特征）。算法对比只用文字，不画图（正文图仅 01-titles、02-final 两张）。

- **正文不提 Kaggle**（用「数据竞赛平台」泛指；只有参考来源的 URL 里有，用户知情）
- **数据叙事（定稿）**：不讲「答案被收走/找回来」的故事——直接讲「底子是 1309 人的全船名单，拆成 891 训练 + 418 测试」；**有测试集就不拆验证集**（旧的 713/178 方案已全部删除），真实项目的验证集做法只在判卷节括号里一句带过；全文不用「出题方/考试方/提交」这类竞赛腔
- 术语统一（2026-12-08 改定）：正文用标准术语 891 = 「训练集」、418 = 「测试集」（上篇发布版用的「练习题/期末大考」，仓库上篇正文保持发布原样；下篇起统一训练集/测试集，「判卷」一词保留指对测试集打分）
- 教学/培训向，**不评论比赛**；面向零基础读者，不用公式
- 标题要**营销感**且必须含「泰坦尼克号」：当前 `泰坦尼克号上，Jack 和 Rose 谁能活下来？机器学习：这题我会`
- 提 418 人之前必须先交代两份文件（已改）
- 原始 CSV 两行 + 调整后表格**都要**，并说明「为了容易看懂调整了格式，内容一字未动」
- 流程：**先做内容给用户 review，发布方式之后再选**

## 事实来源（写新内容前先查这个）

完整调研在 `~/videos/titanic-explainer/research/调研.md`（视频项目遗留，事实部分通用）：每个数字带来源 URL 和可信度分级；**「待核清单」里的数字不得进文章**。

已用数字：891/418/1309、全船 891 人 549 遇难 / 342 生还（38.4%）、六组生还率 96.8 / 92.1 / 50.0 / 36.9 / 15.7 / 13.5（train.csv 实算）、亲属逐档 30.4/55.3/57.8/72.4/20.0/13.6（Géron RelativesOnboard）、Cabin 缺 77%、Age 缺 20%、候选问题共 345 个（性别 1 / 舱位 2 / 年龄 87 / 票价 247 / 亲属数 8 格旋钮，门槛=相邻取值中点）、年龄列成色（714 记录：70 整数 + 13 种 x.5 + 婴儿小数 0.42/0.67/0.75/0.83/0.92，共 88 取值，无 6.5/6.6 岁的人）、根节点纯度 0.527 与候选问题上升 +0.140/+0.049/+0.043/+0.020/+0.011、6.5 = 相邻年龄 6 与 7 的中点（无 6.5 岁整乘客）、三等舱女性叶 72:72 平局按 sklearn argmax 判「遇难」（图与脚本已同步，77.0 分本就按此计算）、男箱年龄≤6.5 +0.020、女箱舱位≤2.5 +0.099（train_tree.py §4，纯度=基尼补数，树仍为 sklearn 默认 gini 训练）、瑟堡生还率 55.4%（一等舱占 50.6%）/ 南安普顿 33.7%（19.7%）。
**本机实测数字（文章判卷的依据，seed=42，`score_test.py` 可重跑核对）**：
- 真实树（891 行训练，max_depth=2）：根=Sex、男分支 Age≤6.5（叶 24 人 66.7% / 553 人 16.8%）、女分支 Pclass≤2.5（叶 170 人 94.7% / 144 人 50.0%）
- 答案找回：891 自查 100% 一致；公知校验 全猜死 0.6220（260/418）、性别规则 0.7656（320/418，公榜 0.76555）
- 判卷：树3层 77.5 / 树2层 77.0（322 对）/ 性别规则 76.6（320 对，树只多对 2 人） / 随机森林 74.4 / 不限深树 73.2 / 全猜 62.2（逻辑回归 76.1 / SVM 78.5 移至下期，score_test.py 单独分组输出）；森林事实：bootstrap 891 放回抽 891、未见者概率 (1−1/891)^891 ≈ 36.8%，每次分叉只看 √5 取整 = 2 个特征
- 深度扫描：练习 78.7→98.0（不限深 22 层 202 叶）vs 期末 76.6→77.5 峰值→73.2
示例两行原始值（Braund `1,0,3,...,22,...,7.25,,S` / Cumings `2,1,1,...,38,...,71.2833,C85,C`）经 pandas 官方教程数据镜像核实，且与本地 `data/train.csv` 一致。
Jack/Rose 是电影虚构角色，**不在真实数据集里**——文中已声明。

## 工具链

> 原 `~/.venvs/a2e` 已不存在。本目录可随时重建：`uv venv .venv --python 3.12 && uv pip install --python .venv/bin/python scikit-learn numpy matplotlib`（本机 uv 在 `~/.local/bin/uv`）。

- **重跑实验**：`.venv/bin/python train_tree.py`（构造树取数）与 `.venv/bin/python score_test.py`（判卷+深度扫描；会重写 data/test_answer.csv）；续集取数：`cd ../2026-12-07-titanic-writeup-lessons && ../2026-12-07-titanic-decision-tree/.venv/bin/python verify_writeup.py`
- **重渲图表**：`.venv/bin/python make_charts.py`（matplotlib + Noto Sans CJK；续集图表在续集目录 `make_charts.py`，同一规范）
- 跑 baoyu 脚本用 `npx -y bun <script>`（bun 已可用；系统已装 ffmpeg 和 Noto CJK 字体）

## 使用的 skill（新环境需要安装）

本机的 `~/.claude/skills/` 是**用户级**目录——同一台机器换目录开新会话，下面的 skill 都还在，不用重装；**换机器**才需要按命令装：

| Skill | 来源 | 用途 | 安装 |
|---|---|---|---|
| `baoyu-format-markdown` | [JimLiu/baoyu-skills](https://github.com/jimliu/baoyu-skills)（宝玉，MIT） | 草稿整理成规范 markdown 结构 | `npx skills add jimliu/baoyu-skills`，装完只保留需要的这几个 |
| `baoyu-post-to-wechat` | 同上 | markdown→公众号 HTML、API/浏览器发布 | 同上 |
| `baoyu-cover-image` | 同上 | 公众号封面图 | 同上 |
| `baoyu-article-illustrator` | 同上 | 文章插图 | 同上 |
| `anything2explainer` | [Vincentwei1021/anything2explainer](https://github.com/Vincentwei1021/anything2explainer)（PolyForm 非商用） | 视频项目用（见文末遗留节） | clone 后 `ln -s` 进 `~/.claude/skills/`；依赖 Node≥18、ffmpeg、`~/.venvs/a2e`（edge-tts≥7.4.2、numpy、pillow、scipy） |
| `dataviz` | 本环境内置 skill（非 GitHub 安装） | 全部图表的设计规范 | 新环境没有的话，按 `make_charts.py` 里已固化的规范改图即可 |

注意：本机网络 GitHub 直连 git 不通，下载仓库走 codeload：`curl -sL https://codeload.github.com/<user>/<repo>/tar.gz/refs/heads/main`。本机源码备份在 `~/skills/baoyu-skills-src/` 和 `~/skills/anything2explainer/`，直接拷走也行。

图表规范速记（已固化进 `make_charts.py`，改图别破坏）：白底、细柱≤24px、数据端 4px 圆角、蓝 `#257de0` 主色、状态红 `#dc3c3d` 仅用于「遇难」语义、柱尖直接标值、细实线网格、单系列不出图例；配色已过 CVD 验证。

## 发布配置（下篇已验证）

- 技能：`baoyu-post-to-wechat`（装在 `~/.claude/skills/`，源码 codeload 下载）
- 命令要点：`npx -y bun ~/.claude/skills/baoyu-post-to-wechat/scripts/wechat-api.ts <md> --theme grace --color blue --author "九十三号楼" --cover <png> --remote --remote-host 101.43.229.230 --remote-user ubuntu --remote-identity-file ~/.ssh/tx_ed25519`
- **本机 IP 不在微信白名单**：走 remote-api 经 tx 主机（ubuntu 用户）SSH SOCKS5 隧道；脚本默认 root@ 会 Permission denied，必须显式 `--remote-user ubuntu`
- 凭证：`articles/.baoyu-skills/.env`（公众号 AppID/Secret）；偏好 `articles/.baoyu-skills/baoyu-post-to-wechat/EXTEND.md`（grace/blue）
- 下篇发布于 2026-12-08（草稿），上篇样式为 default 主题，下篇 grace/blue 换风格

## 下一步（待用户 review 后）

1. 按 review 意见改 `article.md`
2. 需要的话：封面图（`baoyu-cover-image`，问用户要什么风格）
3. 转公众号 HTML：`baoyu-post-to-wechat` 的转换流程（markdown 进，公众号内联样式 HTML 出，外链自动转底部引用）；SVG 图需先转 PNG（当前都是 PNG，无问题）
4. 发布方式三选一：API 直发草稿箱（需用户提供公众号 AppID/AppSecret 并配 IP 白名单，凭证放 `.baoyu-skills/.env`）/ 浏览器方式（Chrome 登录 mp.weixin.qq.com）/ 只交 HTML 手动粘贴

## 遗留（另一个项目，别动）

`~/videos/titanic-explainer/` 是**视频项目**（anything2explainer skill，已装好、依赖全通、解说词已定稿在 `script/narration.txt`，中文配音 TTS 已验证）。用户中途改成先做文章，视频随时可续：从「跑 tts_build.py 配音 → 分镜 → 并行构建」继续，详见 `~/skills/anything2explainer/SKILL.md`。
