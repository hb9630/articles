#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""posts 仓库 -> ieoss.cn/articles 静态专栏

用法（在仓库根目录）:
    python3 site/build.py            # 输出到 site/out/
    python3 site/deploy.sh           # 构建并推到 tx:/var/www/articles/

规则:
- 收录 columns/<栏目>/<YYYY-MM-DD-slug>/article.md，一篇一目录
- frontmatter 解析为元信息；正文 Markdown(GFM 表格/代码块) 渲染成 HTML
- 只放最终文章：仅拷贝 imgs/（正文配图），不带源数据与脚本
"""
import html
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
COLUMNS_CN = {"science": "科普", "news": "新闻综述", "editorial": "社评", "ads": "软文", "draft": "草稿"}

sys.path.insert(0, os.path.join(HERE, "vendor"))
import markdown  # noqa: E402  (vendored, 见 site/vendor/)


def parse_fm(text):
    fm, body = {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            mm = re.match(r"^([A-Za-z_]+):\s*(.*)$", line.strip())
            if mm:
                k, v = mm.group(1), mm.group(2).strip()
                if v.startswith("[") and v.endswith("]"):
                    v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
                fm[k] = v
        body = m.group(2)
    return fm, body


def human_size(n):
    for unit in ("B", "KB", "MB"):
        if n < 1024:
            return f"{n:.0f}{unit}" if unit == "B" else f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}GB"


STYLE = """
:root { --ink:#24292f; --mut:#57606a; --acc:#0969da; --bg:#ffffff; --soft:#f6f8fa; --bd:#d0d7de; }
@media (prefers-color-scheme: dark) {
  :root { --ink:#e6edf3; --mut:#8b949e; --acc:#58a6ff; --bg:#0d1117; --soft:#161b22; --bd:#30363d; }
}
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--ink);
  font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif;
  line-height:1.9; font-size:17px; }
a { color:var(--acc); text-decoration:none; } a:hover { text-decoration:underline; }
.wrap { max-width:720px; margin:0 auto; padding:48px 20px 80px; }
.meta { color:var(--mut); font-size:14px; margin:8px 0 28px; }
.meta .chip { display:inline-block; border:1px solid var(--bd); border-radius:99px; padding:0 10px;
  margin-right:8px; background:var(--soft); }
h1 { font-size:1.7em; line-height:1.4; margin:24px 0 4px; }
h2 { font-size:1.3em; margin-top:2em; padding-bottom:.3em; border-bottom:1px solid var(--bd); }
h3 { font-size:1.1em; margin-top:1.6em; }
img { max-width:100%; height:auto; border-radius:6px; margin:8px 0; }
.cover { width:100%; border-radius:10px; margin-bottom:8px; }
table { border-collapse:collapse; width:100%; margin:1em 0; font-size:.95em; }
th, td { border:1px solid var(--bd); padding:6px 12px; text-align:left; }
th { background:var(--soft); }
tr:nth-child(even) td { background:color-mix(in srgb, var(--soft) 55%, transparent); }
code { font-family:ui-monospace,Consolas,monospace; background:var(--soft);
  border:1px solid var(--bd); border-radius:4px; padding:1px 5px; font-size:.88em; }
pre { background:var(--soft); border:1px solid var(--bd); border-radius:8px; padding:14px; overflow-x:auto; }
pre code { border:0; background:none; padding:0; }
blockquote { margin:1em 0; padding:2px 16px; border-left:4px solid var(--bd); color:var(--mut); }
hr { border:0; border-top:1px solid var(--bd); margin:2.4em 0; }
.attach { margin-top:3em; padding:16px 20px; background:var(--soft); border:1px solid var(--bd); border-radius:10px; }
.attach h3 { margin:0 0 8px; font-size:1em; }
.attach ul { margin:0; padding-left:20px; font-size:.92em; }
.foot { margin-top:3em; color:var(--mut); font-size:14px; border-top:1px solid var(--bd); padding-top:16px; }
.toc { width:100%; border-collapse:collapse; margin-top:20px; }
.toc th { text-align:left; font-size:.85em; color:var(--mut); border-bottom:2px solid var(--bd);
  background:none; padding:6px 10px; }
.toc td { border-bottom:1px solid var(--bd); padding:12px 10px; vertical-align:top; background:none; }
.toc td.date, .toc td.col { white-space:nowrap; color:var(--mut); font-size:.9em; }
.toc td.tags { font-size:.85em; color:var(--mut); white-space:nowrap; }
.toc .sum { color:var(--mut); font-size:.85em; max-width:440px; white-space:nowrap;
  overflow:hidden; text-overflow:ellipsis; margin:3px 0 0; }
@media (max-width:640px) {
  .toc th:nth-child(3), .toc td:nth-child(3),
  .toc th:nth-child(4), .toc td:nth-child(4) { display:none; }
  .toc .sum { max-width:170px; }
}
"""

PAGE_TPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · ieoss.cn</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="/articles/style.css">
</head>
<body>
<div class="wrap">
{cover}
<h1>{title}</h1>
<div class="meta">{meta}</div>
{body}
{attach}
<div class="foot">
  <a href="/articles/">&larr; 所有文章</a> ·
  <a href="/">ieoss.cn</a>
</div>
</div>
</body>
</html>
"""

INDEX_TPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>文章 · ieoss.cn</title>
<link rel="stylesheet" href="/articles/style.css">
</head>
<body>
<div class="wrap idx">
<h1>文章</h1>
<div class="meta">公众号同步更新 · 采集、分析与工程实践</div>
<table class="toc">
<thead><tr><th>日期</th><th>标题</th><th>栏目</th><th>标签</th></tr></thead>
<tbody>
{items}
</tbody>
</table>
<div class="foot"><a href="/">ieoss.cn</a></div>
</div>
</body>
</html>
"""


def collect():
    arts = []
    for col in sorted(os.listdir(os.path.join(ROOT, "columns"))):
        coldir = os.path.join(ROOT, "columns", col)
        if not os.path.isdir(coldir):
            continue
        for d in sorted(os.listdir(coldir)):
            adir = os.path.join(coldir, d)
            am = os.path.join(adir, "article.md")
            if not (os.path.isdir(adir) and os.path.isfile(am)):
                continue
            fm, body = parse_fm(open(am, encoding="utf-8").read())
            arts.append({"dir": d, "col": col, "fm": fm, "body": body, "src": adir})
    arts.sort(key=lambda a: str(a["fm"].get("date", "")), reverse=True)
    return arts


def build():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    arts = collect()
    idx_items = []
    for a in arts:
        fm = a["fm"]
        slug = a["dir"]
        page_dir = os.path.join(OUT, slug)
        os.makedirs(page_dir)

        # 只放最终文章：仅拷 imgs/（正文配图与封面）与 play/（手机互动页），不拷源数据/脚本
        attachments = []
        imgs_src = os.path.join(a["src"], "imgs")
        if os.path.isdir(imgs_src):
            shutil.copytree(imgs_src, os.path.join(page_dir, "imgs"), dirs_exist_ok=True)
        play_src = os.path.join(a["src"], "play")
        if os.path.isdir(play_src):
            shutil.copytree(play_src, os.path.join(page_dir, "play"), dirs_exist_ok=True)

        # 例外：文章自带工具包（scripts/ 下任意子目录，如 excel-toolkit）打成 zip 挂页面，浏览器直下
        scripts_src = os.path.join(a["src"], "scripts")
        if os.path.isdir(scripts_src):
            for tool_name in sorted(os.listdir(scripts_src)):
                tool_src = os.path.join(scripts_src, tool_name)
                if not os.path.isdir(tool_src):
                    continue
                zpath = os.path.join(page_dir, f"{tool_name}.zip")
                if os.path.isfile(zpath):
                    os.remove(zpath)
                import zipfile
                with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as zf:
                    for root, dirs, files in os.walk(tool_src):
                        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
                        for f in sorted(files):
                            absf = os.path.join(root, f)
                            zf.write(absf, os.path.relpath(absf, tool_src))
                attachments.append((f"{tool_name}.zip", human_size(os.path.getsize(zpath))))

        cover = ""
        ci = str(fm.get("coverImage", ""))
        if ci and os.path.isfile(os.path.join(page_dir, ci)):
            cover = f'<img class="cover" src="{html.escape(ci)}" alt="cover">'

        tags = fm.get("tags", [])
        if isinstance(tags, str):
            tags = [tags]
        meta_bits = [f'<span class="chip">{COLUMNS_CN.get(a["col"], a["col"])}</span>',
                     html.escape(str(fm.get("date", "")))]
        meta = " ".join(meta_bits) + ("<br>" + " · ".join(html.escape(str(t)) for t in tags) if tags else "")

        body_html = markdown.markdown(a["body"], extensions=["tables", "fenced_code"])

        attach_html = ""
        if attachments:
            lis = "\n".join(
                f'<li><a href="{html.escape(r)}" download>{html.escape(r)}</a>'
                f'<span style="color:var(--mut);font-size:.85em"> ({s})</span></li>'
                for r, s in attachments)
            attach_html = (f'<div class="attach"><h3>附件下载</h3><ul>\n{lis}\n</ul>'
                           f'<p style="color:var(--mut);font-size:.85em;margin:8px 0 0">'
                           f'解压后先读《使用说明.md》，双击 start.bat 即可。</p></div>')

        title = html.escape(str(fm.get("title", slug)))
        desc = html.escape(str(fm.get("summary", "")))
        page = PAGE_TPL.format(title=title, desc=desc, cover=cover, meta=meta,
                               body=body_html, attach=attach_html)
        open(os.path.join(page_dir, "index.html"), "w", encoding="utf-8").write(page)

        idx_items.append(
            f'<tr><td class="date">{html.escape(str(fm.get("date", "")))}</td>'
            f'<td><a href="/articles/{slug}/">{title}</a>'
            f'<p class="sum">{html.escape(str(fm.get("summary", "")))}</p></td>'
            f'<td class="col">{COLUMNS_CN.get(a["col"], a["col"])}</td>'
            f'<td class="tags">{html.escape(" · ".join(str(t) for t in tags))}</td></tr>')
        print(f"  + {slug}  ({len(attachments)} 附件)")

    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(
        INDEX_TPL.format(items="\n".join(idx_items)))
    open(os.path.join(OUT, "style.css"), "w", encoding="utf-8").write(STYLE)
    print(f"共 {len(arts)} 篇 -> {OUT}")


if __name__ == "__main__":
    build()
