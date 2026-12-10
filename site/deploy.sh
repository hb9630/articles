#!/bin/sh
# 发布文章专栏：构建 + 推到 tx:/var/www/articles（nginx 已配 ^~ /articles/ 静态别名，无需再动）
# 用法（amdr9，仓库根目录）：sh site/deploy.sh
set -e
cd "$(dirname "$0")/.."
python3 site/build.py
rsync -a --delete site/out/ tx:articles-out/
ssh tx 'sudo rsync -a --delete ~/articles-out/ /var/www/articles/'
echo "发布完成: https://ieoss.cn/articles/"