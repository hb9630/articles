# =====================================================================
#  抓取链家在售挂牌数据（CDP 版）—— 只用 Windows 自带 PowerShell + Chrome
#
#  说明：链家北京站的成交页现在大面积显示「暂无价格」（网签价格不再公开展示），
#        所以本脚本抓【在售挂牌价】：价格、面积、户型、楼层、建造年代都是公开的。
#  用法见同目录《使用说明.md》。小区名单放 communities.txt（每行一个小区名）。
#  红线：只读公开在售页；页间停 2–5 秒、小区间停 10 秒以上；验证码/登录一律人工完成。
# =====================================================================
param(
    [string]$City = "bj",                                     # 城站前缀：北京=bj 上海=sh 广州=gz 深圳=sz …
    [string]$CommunityFile = "$PSScriptRoot\communities.txt", # 小区名单（UTF-8 或 ANSI 均可，每行一个，# 开头是注释）
    [string]$OutCsv = "$env:USERPROFILE\Desktop\小区挂牌.csv", # 输出
    [switch]$Quiet                                            # 无人值守模式（不问最后的“打开看看”）
)
$ErrorActionPreference = "Stop"
$Port = 9222
$LogFile = "$PSScriptRoot\lianjia-run.log"

# ---------- 小工具 ----------
function Write-Log([string]$msg) {
    $line = "[{0}] {1}" -f (Get-Date -Format "HH:mm:ss"), $msg
    Write-Host $line
    try { [IO.File]::AppendAllText($LogFile, $line + "`r`n", (New-Object Text.UTF8Encoding $false)) } catch {}
}
function New-Beep {
    try { 1..3 | ForEach-Object { [Console]::Beep(740, 260); Start-Sleep -Milliseconds 120 } } catch {}
}

# ---------- HTTP 直连 CDP（不走系统代理；PowerShell 5.1 / 7 通用） ----------
function Get-CdpHttp([string]$Path, [string]$Method = "GET") {
    $req = [System.Net.HttpWebRequest]::Create("http://127.0.0.1:$Port" + $Path)
    $req.Method = $Method; $req.Proxy = $null; $req.Timeout = 8000
    $resp = $req.GetResponse()
    $sr = New-Object IO.StreamReader($resp.GetResponseStream(), [Text.Encoding]::UTF8)
    $txt = $sr.ReadToEnd(); $resp.Close()
    return ($txt | ConvertFrom-Json)
}

# ---------- 找一个页面标签页（type=page），没有就开一个 ----------
function Get-PageTab {
    $tabs = @(Get-CdpHttp "/json")
    if ($tabs.Count -eq 1 -and $tabs[0] -is [System.Array]) { $tabs = @($tabs[0]) }
    $t = @($tabs | Where-Object { $_.type -eq "page" })
    if ($t.Count -gt 0) { return $t[0] }
    return $null
}

# ---------- 浏览器：找到、没起就拉起带调试端口的独立实例 ----------
function Find-Browser {
    $paths = @(
        "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
        "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
        "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe",
        "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
        "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
    )
    foreach ($p in $paths) { if (Test-Path $p) { return $p } }
    return $null
}
function Ensure-Browser {
    try { $v = Get-CdpHttp "/json/version"; if ($v.Browser) { return } } catch {}
    $exe = Find-Browser
    if (-not $exe) { throw "没找到 Chrome/Edge，请安装 Chrome，或把浏览器完整路径加进脚本里 `$paths 列表" }
    Write-Log "启动浏览器（独立用户目录，不影响你日常的 Chrome）：$exe"
    $profile = "$env:TEMP\lianjia-cdp-profile"
    Start-Process $exe -ArgumentList "--remote-debugging-port=$Port", "--user-data-dir=$profile", "--window-size=1250,900", "about:blank"
    $ok = $false
    for ($i = 0; $i -lt 20 -and -not $ok; $i++) {
        Start-Sleep -Seconds 1
        try { $v = Get-CdpHttp "/json/version"; if ($v.Browser) { $ok = $true } } catch {}
    }
    if (-not $ok) { throw "调试端口 $Port 没起来。请先关掉之前抓数据用的浏览器窗口再试。" }
}

# ---------- WebSocket 一问一答 ----------
$script:ws = $null
$script:seq = 0
function Connect-Page {
    $tab = Get-PageTab
    if (-not $tab) {
        $null = Get-CdpHttp "/json/new?about:blank" "PUT"
        Start-Sleep -Milliseconds 800
        $tab = Get-PageTab
    }
    if (-not $tab) { throw "拿不到浏览器标签页" }
    $script:ws = [System.Net.WebSockets.ClientWebSocket]::new()
    [void]$script:ws.ConnectAsync([Uri]$tab.webSocketDebuggerUrl, [System.Threading.CancellationToken]::None).GetAwaiter().GetResult()
    $script:seq = 0
    [void](Send-Cdp "Page.enable" @{})
}
function Send-Cdp([string]$method, $params) {
    $script:seq++
    $payload = @{ id = $script:seq; method = $method; params = $params } | ConvertTo-Json -Compress -Depth 8
    $bytes = [Text.Encoding]::UTF8.GetBytes($payload)
    $cts = New-Object System.Threading.CancellationTokenSource(45000)
    $null = $script:ws.SendAsync([ArraySegment[byte]]::new($bytes), [System.Net.WebSockets.WebSocketMessageType]::Text, $true, $cts.Token).GetAwaiter().GetResult()
    while ($true) {
        $buf = [byte[]]::new(1MB); $ms = [IO.MemoryStream]::new()
        do {
            $res = $script:ws.ReceiveAsync([ArraySegment[byte]]::new($buf), $cts.Token).GetAwaiter().GetResult()
            $ms.Write($buf, 0, $res.Count)
        } while (-not $res.EndOfMessage)
        $msg = [Text.Encoding]::UTF8.GetString($ms.ToArray()) | ConvertFrom-Json
        if ($msg.id -eq $script:seq) { return $msg }
    }
}
function Invoke-InPage([string]$js) {
    $r = Send-Cdp "Runtime.evaluate" @{ expression = $js; returnByValue = $true }
    return $r.result.result.value
}

# ---------- 导航 + 等加载 + 人工验证协议 ----------
function Test-NeedsHuman([string]$href) {
    return ($href -match "captcha|passport|clogin|forbidden")
}
function Wait-PageReady([int]$TimeoutSec = 30) {
    for ($i = 0; $i -lt ($TimeoutSec * 2); $i++) {
        Start-Sleep -Milliseconds 500
        try { if ((Invoke-InPage "document.readyState") -eq "complete") { return $true } } catch {}
    }
    return $false
}
function Wait-ListStable {
    # 懒加载竞速保护：满 30 条的页连续 2 次采样一致即可；不满 30 条的小页要连续 4 次（约 6 秒）
    $hits = 0; $prev = -1
    for ($i = 0; $i -lt 13; $i++) {
        Start-Sleep -Milliseconds 1500
        $n = 0
        try {
            $n = [int](Invoke-InPage "var u=document.querySelector('ul.sellListContent')||document.querySelector('ul.listContent');u?u.children.length:0")
        } catch {}
        if ($n -gt 0 -and $n -eq $prev) {
            $hits++
            if (($n -ge 30 -and $hits -ge 2) -or $hits -ge 4) { return $true }
        } else { $hits = 0 }
        $prev = $n
    }
    return $false
}
function Navigate-Url([string]$url) {
    [void](Send-Cdp "Page.navigate" @{ url = $url })
    $null = Wait-PageReady
    Start-Sleep -Milliseconds 1500
    $href = ""
    try { $href = [string](Invoke-InPage "location.href") } catch {}
    if (Test-NeedsHuman $href) {
        Write-Log "*** 链家要求人机验证/登录（$href）***"
        Write-Host ""
        Write-Host "  >>> 请到刚打开的浏览器窗口里手动完成滑块/验证/登录 <<<" -ForegroundColor Yellow
        Write-Host "  >>> 完成后这里会自动继续（最多等 5 分钟），不用按任何键 <<<" -ForegroundColor Yellow
        Write-Host ""
        New-Beep
        $deadline = (Get-Date).AddSeconds(300)
        while ((Get-Date) -lt $deadline) {
            Start-Sleep -Seconds 3
            try { $href = [string](Invoke-InPage "location.href") } catch { continue }
            if (-not (Test-NeedsHuman $href)) {
                Write-Log "人工验证已通过，继续"
                $null = Wait-PageReady
                Start-Sleep -Milliseconds 1500
                return ([string](Invoke-InPage "location.href"))
            }
        }
        throw "等了 5 分钟还没通过人工验证，本次结束（已抓的数据都在 CSV 里）"
    }
    return $href
}

# ---------- 页内解析（按文本模式，不写死选择器） ----------
# 每条挂牌的真实文本（2026-12 实测）：
#   东南小区全明三居50万精装视野好 满五唯一拎包住 房主自荐      <- 标题（含噪声数字，如“50万精装”）
#   东南小区 - 中关村                                           <- 小区 - 商圈
#   3室1厅 | 76.9平米 | 南 北 | 精装 | 顶层(共6层) | 1983年 | 板楼  <- 竖线分隔的字段行
#   77人关注 / 6个月以前发布 VR房源 房本满五年
#   699 万 90,898元/平                                          <- 挂牌总价 + 单价（配对锚定，避开标题噪声）
$JsExtract = @'
(function(){
  var best=null, bestN=0;
  var cands=document.querySelectorAll("ul,div");
  for(var i=0;i<cands.length;i++){
    var p=cands[i], n=0;
    for(var j=0;j<p.children.length;j++){
      var t=p.children[j].innerText||"";
      if(t.replace(/\s/g,"").length>60 && t.indexOf("|")>=0) n++;
    }
    if(n>bestN){best=p;bestN=n;}
  }
  if(!best||bestN<1) return JSON.stringify([]);
  var rows=[];
  for(var k=0;k<best.children.length;k++){
    var raw=best.children[k].innerText||"";
    if(raw.replace(/\s/g,"").length<60 || raw.indexOf("|")<0) continue;
    var S=raw.replace(/\s+/g," ");
    var row={community:null,bizcircle:null,layout:null,area:null,floor:null,totalFloor:null,
             year:null,orient:null,deco:null,price:null,unitPrice:null,pubAge:null,follow:null,
             note:S.slice(0,200)};
    var cm=S.match(/([一-龥A-Za-z0-9]+)\s+-\s+([一-龥A-Za-z0-9]+)\s+\d+室/);
    if(!cm) cm=S.match(/([一-龥A-Za-z0-9]+)\s+-\s+([一-龥A-Za-z0-9]+)\s+\d+居/);
    if(cm){ row.community=cm[1]; row.bizcircle=cm[2]; }
    var parts=S.split("|");
    for(var pi=0;pi<parts.length;pi++){
      var f=parts[pi].trim(); var x;
      if(!row.layout){
        if(pi===0){
          var lastd=null, re=/(\d+)室(\d+)厅/g, mm;
          while((mm=re.exec(f))!==null){ lastd=mm[1]+"室"+mm[2]+"厅"; }
          if(!lastd){ var re2=/(\d+)居/g; while((mm=re2.exec(f))!==null){ lastd=mm[1]+"居"; } }
          if(lastd) row.layout=lastd;
        } else {
          if(x=f.match(/(\d+)室(\d+)厅/)) row.layout=x[1]+"室"+x[2]+"厅";
          else if(x=f.match(/(\d+)居/)) row.layout=x[1]+"居";
        }
      }
      if(x=f.match(/([\d.]+)\s*平米/)){ row.area=parseFloat(x[1]); }
      if(!row.floor){
        x=f.match(/(顶|高|中|低|底)(?:楼)?层\s*[（(]\s*共?\s*(\d+)\s*层\s*[)）]/);
        if(!x) x=f.match(/(顶|高|中|低|底)楼层?\s*\/?\s*(\d+)\s*层/);
        if(x){ row.floor=x[1]; row.totalFloor=parseInt(x[2],10); }
      }
      if(!row.year && (x=f.match(/((?:19|20)\d{2})\s*年(?![以内])/))){ row.year=parseInt(x[1],10); }
      if(!row.deco && (x=f.match(/^(精装|简装|毛坯|豪装|其他)/))){ row.deco=x[1]; }
      if(!row.orient && /^[东南西北\s]+$/.test(f)){ row.orient=f.replace(/\s+/g,""); }
    }
    var pm=S.match(/(\d+(?:\.\d+)?)\s*万\s*([\d,]+)\s*元\/平/);
    if(pm){ row.price=parseFloat(pm[1]); row.unitPrice=parseInt(pm[2].replace(/,/g,""),10); }
    else{
      var all=S.match(/([\d.]+)\s*万/g)||[];
      if(all.length) row.price=parseFloat(all[all.length-1]);
    }
    var fm=S.match(/(\d+)人关注/); if(fm) row.follow=parseInt(fm[1],10);
    var gm=S.match(/(\d+)(天|个月|月|年)以前发布/); if(gm) row.pubAge=gm[0];
    rows.push(row);
  }
  return JSON.stringify(rows);
})()
'@
$JsPageCount = @'
(function(){
  var m=document.body.innerText.match(/共\s*([\d,]+)\s*套/);
  var a=[].slice.call(document.querySelectorAll("a")).map(function(x){
    var mm=(x.href||"").match(/pg(\d+)/);return mm?+mm[1]:0;});
  var byLink=a.length?Math.max.apply(null,a):1;
  if(m){ var byCount=Math.ceil(parseInt(m[1].replace(/,/g,""),10)/30); if(byCount>byLink) return Math.min(byCount,100); }
  return Math.max(1,Math.min(byLink,100));
})()
'@

# ---------- 小区名单 ----------
function Read-Communities {
    $list = @()
    if (Test-Path $CommunityFile) {
        $raw = [IO.File]::ReadAllBytes($CommunityFile)
        $enc = $null
        if ($raw.Length -ge 3 -and $raw[0] -eq 0xEF -and $raw[1] -eq 0xBB -and $raw[2] -eq 0xBF) { $enc = [Text.Encoding]::UTF8 }
        else {
            $strict = New-Object Text.UTF8Encoding($false, $true)
            try { $null = $strict.GetString($raw); $enc = [Text.Encoding]::UTF8 }
            catch { $enc = [Text.Encoding]::GetEncoding("GB18030") }
        }
        $txt = $enc.GetString($raw)
        foreach ($ln in ($txt -split "`r?`n")) {
            $s = $ln.Trim()
            if ($s -ne "" -and -not $s.StartsWith("#")) { $list += $s }
        }
    }
    return $list
}

# ---------- CSV 追加（UTF-8 带 BOM，Excel 直开不乱码） ----------
function Add-Rows([object[]]$rows) {
    if (-not $rows -or $rows.Count -eq 0) { return }
    $encName = if ($PSVersionTable.PSVersion.Major -ge 6) { "utf8BOM" } else { "UTF8" }
    if (Test-Path $OutCsv) {
        $rows | Export-Csv -Path $OutCsv -Append -NoTypeInformation -Encoding $encName
    } else {
        $rows | Export-Csv -Path $OutCsv -NoTypeInformation -Encoding $encName
    }
}

# =====================================================================
#  主流程
# =====================================================================
Write-Host "====================================================="
Write-Host " 链家在售挂牌数据抓取（$City.lianjia.com）"
Write-Host " 输出：$OutCsv"
Write-Host " 规矩：页间 2–5 秒、小区间 10 秒以上、验证码人工完成"
Write-Host "====================================================="
if (Test-Path $LogFile) { Remove-Item $LogFile -Force }
Write-Log "开始：城市=$City 输出=$OutCsv"

$communities = Read-Communities
if ($communities.Count -eq 0) {
    Write-Host ""
    Write-Host "没在 $CommunityFile 里找到小区名，手动输入（每行一个，空行结束）：" -ForegroundColor Yellow
    while ($true) {
        $s = Read-Host "  小区名（直接回车结束）"
        if ($s.Trim() -eq "") { break }
        $communities += $s.Trim()
    }
}
if ($communities.Count -eq 0) { throw "一个小区名都没有，结束" }
Write-Log ("小区名单（{0} 个）：{1}" -f $communities.Count, ($communities -join "、"))

Ensure-Browser
Connect-Page
Write-Log "CDP 已连接"

$seen = @{}
$globalTotal = 0
foreach ($name in $communities) {
    $enc = [Uri]::EscapeDataString($name)
    $base = "https://$City.lianjia.com/ershoufang/rs$enc/"
    # rs 搜索是模糊匹配（搜「黄庄小区」会混进「小南庄社区」），按关键词核心字过滤
    $core = ($name -replace "小区$", "").Trim()
    if ($core.Length -lt 2) { $core = $name }
    Write-Log "---- 小区：$name ----"
    $pg = 1; $maxPg = 1; $cnt = 0; $filtered = 0; $firstPage = $true
    $communityObjs = @()
    while ($pg -le $maxPg -and $pg -le 100) {
        $url = if ($pg -eq 1) { $base } else { "${base}pg$pg/" }
        $null = Navigate-Url $url
        $null = Wait-ListStable
        $rowsJson = ""
        try { $rowsJson = Invoke-InPage $JsExtract } catch { Write-Log ("解析出错：" + $_.Exception.Message) }
        $rows = @()
        if ($rowsJson) {
            $rows = @($rowsJson | ConvertFrom-Json)
            # PS 5.1 的 ConvertFrom-Json 不展开数组：[大数组] 会被包成单元素，这里剥掉一层
            if ($rows.Count -eq 1 -and $rows[0] -is [System.Array]) { $rows = @($rows[0]) }
        }
        if ($rows.Count -eq 0) {
            if ($pg -eq 1) { Write-Log "  没搜到在售房源（或页面结构变了），跳过"; break }
            else { Write-Log "  第 $pg 页没有更多，翻完"; break }
        }
        $objs = @()
        foreach ($r in $rows) {
            $cname = $r.community; if (-not $cname) { $cname = $name }
            if ($cname -notlike "*$core*") { $filtered++; continue }
            $key = "$cname|$($r.price)|$($r.area)|$($r.layout)|$($r.floor)"
            if ($seen.ContainsKey($key)) { continue }
            $seen[$key] = $true
            $objs += [pscustomobject][ordered]@{
                "小区名"       = $cname
                "商圈"         = $r.bizcircle
                "挂牌价(万)"   = $r.price
                "单价(元/平)"  = $r.unitPrice
                "面积(㎡)"     = $r.area
                "户型"         = $r.layout
                "楼层"         = $r.floor
                "总层数"       = $r.totalFloor
                "建造年代"     = $r.year
                "朝向"         = $r.orient
                "装修"         = $r.deco
                "关注人数"     = $r.follow
                "发布时长"     = $r.pubAge
                "抓取页URL"    = $url
                "备注"         = $r.note
            }
        }
        $communityObjs += $objs
        $cnt += $objs.Count; $globalTotal += $objs.Count
        if ($firstPage) {
            $firstPage = $false
            try { $maxPg = [int](Invoke-InPage $JsPageCount) } catch { $maxPg = 1 }
        }
        Write-Log ("  第 {0}/{1} 页：解析 {2} 行，保留 {3} 行（本小区累计 {4}，总累计 {5}）" -f $pg, $maxPg, $rows.Count, $objs.Count, $cnt, $globalTotal)
        $pg++
        if ($pg -le $maxPg) { Start-Sleep -Seconds (Get-Random -Minimum 2 -Maximum 6) }
    }
    if ($filtered -gt 0) { Write-Log ("  过滤掉 {0} 行（rs 模糊搜索混进来的其他小区，即不含核心字 {1} 的）" -f $filtered, $core) }
    # 建造年代是小区属性：约一半房源页面不展示，用本小区已解析年份的中位数回填
    $ylist = @()
    foreach ($o in $communityObjs) {
        $v = $o."建造年代"
        $n = 0
        if ($null -ne $v -and "$v" -ne "" -and [int]::TryParse("$v", [ref]$n)) { $ylist += $n }
    }
    if ($ylist.Count -gt 0) {
        $sorted = $ylist | Sort-Object
        $med = $sorted[[int](($sorted.Count - 1) / 2)]
        $filled = 0
        foreach ($o in $communityObjs) {
            $v = $o."建造年代"
            $n = 0
            if ($null -eq $v -or -not [int]::TryParse("$v", [ref]$n)) { $o."建造年代" = $med; $filled++ }
        }
        if ($filled -gt 0) { Write-Log ("  建造年代缺失 {0} 行，按小区中位年份 {1} 回填" -f $filled, $med) }
    } else {
        Write-Log "  警告：本小区没有任何一条解析出建造年代"
    }
    Add-Rows $communityObjs
    Write-Log ("小区 $name 完成，共 $cnt 行")
    Start-Sleep -Seconds (Get-Random -Minimum 10 -Maximum 17)
}

Write-Log "全部完成：$globalTotal 行 -> $OutCsv"
Write-Host ""
Write-Host "====================================================="
Write-Host (" 完成！共 {0} 行，已存到：{1}" -f $globalTotal, $OutCsv) -ForegroundColor Green
Write-Host " 用 Excel 打开检查一下中文和数字列。日志：$LogFile"
Write-Host "====================================================="
if (-not $Quiet) {
    $ok = Read-Host "现在就用 Excel 打开看看？（y/n）"
    if ($ok -eq "y" -or $ok -eq "Y") { try { Invoke-Item $OutCsv } catch {} }
}
