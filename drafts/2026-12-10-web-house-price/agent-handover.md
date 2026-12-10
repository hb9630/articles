# 工作交接笔记（2026-12-10，Windows 端 agent 会话归档）

> 本文是《利用互联网数据科学报价？》从抓取到成文的全过程工作笔记。
> 任务已全部完成，后续工作转到 amdr9 继续。环境：文章与脚本在 `~/articles`（posts 仓库，main 已推），
> 网站静态在 `tx:/var/www/articles`（nginx `^~ /articles/` 别名），桌面 CSV 副本在 Windows 端。

## 任务终态（全部完成）

- ✅ 数据采集：链家在售挂牌，北京中关村三小区（东南 56 / 黄庄 34 / 科育 32 = 122 套），
  桌面 `小区挂牌.csv`，全字段 100% 齐全（年代按小区中位回填）
- ✅ 读者脚本：`scripts/lianjia/`（lianjia.ps1 / communities.txt / start.bat / 使用说明.md），
  PS 5.1 与 pwsh 7 双版本端到端实测通过；发布日自动打 zip 挂文章页下载卡片
- ✅ 成文：`article.md`（3586 字符，4 张配图），当前在 `drafts/`，**发布日 git mv 进 columns/science/ 再 `sh site/deploy.sh`**
- ✅ 官网：https://ieoss.cn/articles/ 表格目录已上线；CLAUDE.md 已固化双发流程

## 数据口径（写后续分析必须知道）

- **为什么是挂牌不是成交**：链家成交页大面积「暂无价格」（网签不再公开），用户拍板用挂牌价
- 采集过程：滑块验证 1 次 + 登录 1 次，均用户手动完成（红线合规）；页间 2–5s 随机、小区间 10–16s
- 阶梯成绩（10 折 CV，log-RMSE）：全猜中位 0.279(±32%) / 面积直线 **0.114(±12%)** /
  小区×面积档 0.213(±24%) / 多特征回归 0.118(±13%)——小样本上简单模型赢
- 对数直线：b=0.938、R²=0.840（60㎡→677 万，90㎡→990 万）；留一：610 万实挂 vs 模型 670–682 万
- 复现：`scripts/analyze_guapai.py`（数字）、`scripts/plot_guapai.py`（四张图，配图与正文数字同源）

## 实现踩坑全记录（改脚本前先读）

1. **PS 5.1 `ConvertFrom-Json` 不展开数组**：`@($s | ConvertFrom-Json)` 得 Object[1] 内嵌数组，
   症状是「每页只解析 1 行、字段值变成空格拼接串」——必须 `if ($rows.Count -eq 1 -and $rows[0] -is [array]) {$rows=@($rows[0])}`。
   同族：pwsh 7 `Invoke-RestMethod` 对 JSON 数组不枚举，5.1 单元素数组解包——CDP 的 HTTP 全走
   `HttpWebRequest`(Proxy=$null) + 手动 `ConvertFrom-Json` 最稳（顺带绕开 Clash 类代理劫持 127.0.0.1）
2. **全角弯引号是 PowerShell 合法字符串定界符**：文案里写 `“…”` 会提前闭串 → ParserError，中文文案用「」
3. **`Get-Random` 无参返回大整数**（0..[int]::MaxValue），任务书里 `2+(Get-Random)*3` 会睡 11 亿秒；
   用 `Get-Random -Minimum 2 -Maximum 6`
4. **`innerText` 换行结构不稳定**：字段提取要先把整个条目压平成单行再按 `|` 切分逐段正则，
   不能按行找「含竖线且含户型」；价格锚定「万 + 元/平」配对避开标题里「50万精装」噪声
5. **链家页格式**（2026-12 实测）：楼层 `顶层(共6层)`（顶/底无「楼」字）、年代 `1983年`（无「建」字）、
   rs 搜索是模糊匹配（搜「黄庄小区」混进「小南庄社区」，按去「小区」后缀的核心字过滤）、
   约 50% 条目页面不展示年代（按小区中位回填）、翻页懒加载要等列表条数连续 3 次采样一致
6. **Chrome CDP**：`/json/new` 要 PUT；标签页列表混 browser_ui 目标要按 type=page 过滤；
   pwsh 会把 async 调用链的 VoidTaskResult 漏进管道输出——`.ConnectAsync(...)` 前缀 `[void]`
7. **tx nginx 暗坑**：`sites-enabled/ieoss` 是独立文件（非符号链接），与 `sites-available/ieoss`
   （一份过时配置）已漂移——改配置要改 enabled 正主；`sites-enabled/ieoss.bak-1206-replay`
   按字母序先加载导致 conflicting server name 警告，其 server 块整个被忽略（/c/rplay* 实为死配置），
   建议运维清理；本次改动备份在 `sites-backup/ieoss.enabled.bak-1210-articles`

## 环境事实

- Windows 端：Chrome 158、PS 5.1.26100 + pwsh 7 并存；CDP profile 在 `%TEMP%\lianjia-cdp-profile`
  （抓取用 Chrome 窗口可能还开着，可关）
- amdr9：python3.14（numpy 2.5.4 / pandas 3.1.0 / matplotlib 可用，noto CJK 字体在
  `/usr/share/fonts/opentype/noto/`）；markdown 库 vendor 在 `site/vendor/`（PEP 668 拦系统 pip）
- posts 仓库 origin：`git@big2:repository/posts.git`（main）

## 待办（发布日）

1. 公众号群发后：`git mv drafts/2026-12-10-web-house-price columns/science/`，article 的 `status` 改 ready
2. `sh site/deploy.sh` 同步官网（脚本 zip 自动挂回页面）
3. 可选：`topics.md` 勾掉该题
