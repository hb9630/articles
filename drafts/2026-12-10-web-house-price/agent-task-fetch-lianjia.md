# 任务书：用 CDP 抓取自家小区及周边小区的链家成交数据（Windows / 零安装）

> 执行者：Windows 机器上的 AI agent（Claude Code / 其他）。
> 原则：只用 Windows 自带的 PowerShell（5.1+，推荐 7）和用户已装的 Chrome，**不安装任何软件**。
> 需要人工时（验证码、登录、选小区）——**明确喊用户来点，等用户确认后继续**。这是设计的一部分，不要试图绕过验证码。

## 0. 目标与产出

抓取「自家小区 + 周边 1.5 公里内小区」在链家的**成交记录**（不是在售），存成一张 CSV：

```
成交日期, 总价(万), 面积(㎡), 户型, 楼层, 总层数, 建造年代, 小区名, 抓取页URL
2023-04-18, 438, 88.6, 2室1厅, 高, 26, 2004, XX花园, https://...
```

**完成判据**：`小区成交.csv` 存在；行数 ≥ 200（小区少于 200 套成交时以实际全部页数为准）；用 Excel 打开无乱码、每行字段齐全；覆盖用户指定的全部小区。

## 1. 向用户收集参数（开始前问一次）

- 城市（决定域名，如北京 = `bj.lianjia.com`，上海 = `sh.lianjia.com`，其余城市同理）
- 自家小区名（链家站内叫法，例：「望京西园三区」）
- 周边小区名单（让用户说 3–10 个；或让用户在链家地图上把附近小区名念出来）
- 输出路径（默认 `桌面\小区成交.csv`）

## 2. 启动带 CDP 的 Chrome

关键认知：`--remote-debugging-port` **只在全新实例上生效**。如果 Chrome 已经在跑，这条命令只会往旧实例里塞一个新标签页，端口起不来。两个办法，用 A：

**A（推荐）独立用户目录**：不动用户日常 Chrome，另开一个干净实例——

```powershell
$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"   # 不在就试 C:\Program Files (x86)\... 或问用户
$profile = "$env:TEMP\lianjia-cdp-profile"
Start-Process $chrome -ArgumentList "--remote-debugging-port=9222", "--user-data-dir=$profile", "--window-size=1250,900", "about:blank"
Start-Sleep -Seconds 4
Invoke-RestMethod http://127.0.0.1:9222/json/version    # 能返回 Browser 版本即成功
```

B（备选）接管日常浏览器：先让用户**完全退出** Chrome（托盘也退），再不带 `--user-data-dir` 启动——好处是带着用户的日常 Cookie 与登录态，遇到验证码的概率更低。

**首次人工点**：新窗口打开后，先 `Page.navigate` 到 `https://{城市}.lianjia.com/` 让它热身；如果跳到 `hip.lianjia.com/captcha`（滑块）或 `passport.lianjia.com`（登录），**喊用户来手动完成**，你只负责轮询等待（见第 4 步协议）。

## 3. CDP 一问一答（PowerShell 零依赖实现）

CDP 的用法：HTTP 拿标签页列表 → WebSocket 连上某个标签页 → 发 JSON 命令、收 JSON 回包。WebSocket 用 Windows 自带的 .NET 类：

```powershell
$ErrorActionPreference = "Stop"
# --- 取一个 page 标签页 ---
$tab = Invoke-RestMethod http://127.0.0.1:9222/json | Where-Object type -eq 'page' | Select-Object -First 1

# --- 连 WebSocket（.NET 自带，无需安装） ---
$ws = [System.Net.WebSockets.ClientWebSocket]::new()
$ct = [System.Threading.CancellationToken]::None
$ws.ConnectAsync([Uri]$tab.webSocketDebuggerUrl, $ct).GetAwaiter().GetResult()

$script:seq = 0
function Send-Cdp([string]$method, $params) {
    $script:seq++
    $payload = @{ id = $script:seq; method = $method; params = $params } | ConvertTo-Json -Compress -Depth 6
    $bytes = [Text.Encoding]::UTF8.GetBytes($payload)
    $ws.SendAsync([ArraySegment[byte]]::new($bytes), [System.Net.WebSockets.WebSocketMessageType]::Text, $true, $ct).GetAwaiter().GetResult()
    # 收包：跳过无 id 的事件通知，等 id 对上的回包
    while ($true) {
        $buf = [byte[]]::new(1MB); $ms = [IO.MemoryStream]::new()
        do {
            $res = $ws.ReceiveAsync([ArraySegment[byte]]::new($buf), $ct).GetAwaiter().GetResult()
            $ms.Write($buf, 0, $res.Count)
        } while (-not $res.EndOfMessage)
        $msg = [Text.Encoding]::UTF8.GetString($ms.ToArray()) | ConvertFrom-Json
        if ($msg.id -eq $script:seq) { return $msg }
    }
}
function Invoke-InPage([string]$js) {
    # 在页面里执行 JS，拿返回值
    $r = Send-Cdp "Runtime.evaluate" @{ expression = $js; returnByValue = $true }
    return $r.result.result.value
}
```

> 脚本文件保存为 **UTF-8 with BOM** 再运行（Windows PowerShell 5.1 读无 BOM 的中文脚本会乱码；或直接用 PowerShell 7 运行）。

常用三条命令，后面全是它们的排列组合：

```powershell
[void](Send-Cdp "Page.enable" @{})
[void](Send-Cdp "Page.navigate" @{ url = "https://bj.lianjia.com/chengjiao/" })
Invoke-InPage "document.readyState + ' / ' + document.title"     # → "complete / 北京二手房成交..." 
```

## 4. 人工介入协议（验证码 / 登录）

每次导航后检查落点，`location.href` 一旦包含 `captcha` 或 `forbidden` 或 `passport`：

1. **提示用户**：「链家需要验证/登录，请在刚打开的 Chrome 窗口里手动完成，完成后回复我"好了"」（或直接轮询页面离开验证页，两者取先到）。
2. 轮询等待（每 3 秒查一次 `location.href`，最多等 5 分钟）。
3. 通过后继续。**绝不要**尝试自动滑块、自动识别验证码——那是红线。

## 5. 抓一个小区的成交页

**进入小区成交列表**：链家成交频道搜索小区名后的 URL 形如：

```
https://{城市}.lianjia.com/chengjiao/rs{小区名URL编码}/
```

直接 `Page.navigate` 到这个地址即可；也可以在页面搜索框里输入小区名（`document.querySelector('input').value=...` 后触发搜索按钮点击），失败时让 agent 自己看 DOM 调整。

**解析一页**（`Runtime.evaluate` 注入一段 JS，返回 JSON 数组）：
不要写死选择器——链家改版会失效。按下面的**探索策略**现场找：

```js
// 1) 找"重复结构"的列表项：页面上最大的那组兄弟元素（常见 ul.listContent 的子 li，
//    或 class 含 info/deal 的 div），每个 li 对应一套成交房
// 2) 每一项里按文本模式抽字段（innerText 就够，不依赖 class）：
//    - 价格：/([\d.]+)万/ 里最大的那个数
//    - 面积：/([\d.]+)(平米|平|㎡)/
//    - 户型：/(\d+)室(\d+)厅/
//    - 楼层：/(高|中|低|顶|底)楼层?\s*\/?\s*(\d+)层/ 或 /(共?(\d+)层)/
//    - 年代：/(19|20)\d{2}年(建|建造)/
//    - 日期：/(\d{4}[-.\/]\d{1,2}[-.\/]\d{1,2})/ 或「X天前/X月前」原样保留
// 3) 兜底：解析不出的字段存 null，并把整个 innerText 存进"备注"列——宁可多存原始文本，不要丢行
JSON.stringify(rows)
```

PowerShell 侧拿到后 `ConvertFrom-Json` 进对象数组。

**翻页**：列表页底部分页，URL 规律是 `.../rs小区名/pg2/`、`pg3`…。循环：解析当前页 → `Page.navigate` 到 `pg+1` → **`Start-Sleep -Seconds (2 + (Get-Random)*3)`**（2–5 秒随机停顿，别匀速也别太快）→ 直到 `Invoke-InPage "document.querySelectorAll('li').length"` 解析不出新行或出现「没有更多」。

**换小区**：外层循环，小区名单逐个来；每个小区之间停 10 秒以上。

## 6. 汇总导出

```powershell
$all | Select-Object 成交日期, @{n='总价万';e={$_.price}}, @{n='面积';e={$_.square}},
    户型, 楼层, 总层数, 建造年代, 小区名, 来源URL |
    Export-Csv "$env:USERPROFILE\Desktop\小区成交.csv" -NoTypeInformation -Encoding UTF8
```

导出后自检三件事：行数、乱码（用记事本打开看中文）、字段缺失率（备注列为空的行占比）。

## 7. 分寸（红线）

- 只读**公开成交页**；不碰个人信息、不抓用户数据。
- 限速：页间 2–5 秒随机、小区间 ≥10 秒；总量控制在几百到几千行（个人研究足够）。
- 验证码、登录，一律**人工完成**；agent 不做任何绕过。
- 只在用户自己的电脑上、为用户自己的研究跑；不分发抓取的数据。
- 如果链家连续多次跳 forbidden：停，报告用户「今天到此为止」，别加大频率硬闯。

## 8. 完成判据（自查清单）

- [ ] CSV 在用户桌面，行数达标（或说明每个小区实际页数）
- [ ] 涵盖用户指定的全部小区
- [ ] 日期/价格/面积/户型/楼层/年代六列齐全率 > 90%，缺的进备注列
- [ ] 遇到的验证码/登录都由用户手动完成（记录次数）
- [ ] 全程页间停顿 ≥ 2 秒

## 9. 后续（可选，用户要求才做）

CSV 拿到后，可以直接按同仓库文章《经济下行，你的房子值多少？》的第四步方法阶梯分析（分组中位数 → 直线 → 线性回归），或把 CSV 交给分析 agent 按 `scripts/analyze_local.py` 的口径跑。
