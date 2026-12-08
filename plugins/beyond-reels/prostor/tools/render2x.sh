#!/bin/zsh
# Finální render ve 2x hustotě pro jakýkoli formát (i 4:3, které hf --resolution neumí).
# Kopie projektu dostane hlavní kompozici s dvojnásobným data-width/height a transform: scale(2),
# vyrenderuje se ve 2x a zmenší plochou (area) zpátky. Text při zoomu pak skoro neposkakuje (vkus/fundamentals/motion.md).
#   zsh render2x.sh <projekt> <výstup.mp4> [další volby hf render, třeba --workers 3]
set -e; source ~/.config/beyond-reels/env.sh
P=${1:?projekt}; O=${2:?výstup.mp4}; shift 2; P=${P:A}; O=${O:A}
W=$(mktemp -d); rsync -a --exclude renders --exclude snapshots --exclude .git "$P/" "$W/"
$PY - "$W/index.html" <<'PYEOF'
import re, sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
m = re.search(r'<[^>]*data-composition-id="main"[^>]*>', s)
if not m: sys.exit("v index.html chybí hlavní kompozice data-composition-id=\"main\"")
tag = m.group(0); w = int(re.search(r'data-width="(\d+)"', tag).group(1)); h = int(re.search(r'data-height="(\d+)"', tag).group(1))
new = tag.replace(f'data-width="{w}"', f'data-width="{2*w}"').replace(f'data-height="{h}"', f'data-height="{2*h}"')
s = s.replace(tag, new, 1)
css = f'<style>[data-composition-id="main"]{{width:{w}px;height:{h}px;transform:scale(2);transform-origin:0 0}}</style>'
s = s.replace("</head>", css + "</head>", 1)
open(p, "w", encoding="utf-8").write(s); print(f"{w}x{h} -> render {2*w}x{2*h}")
PYEOF
cd "$W"; hf render . -o "$W/r2x.mp4" --quality delivery "$@"
IFS=, read W1 H1 <<< $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$W/r2x.mp4")
ffmpeg -v error -y -i "$W/r2x.mp4" -vf "scale=$((W1/2)):$((H1/2)):flags=area" -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p -c:a copy "$O"
rm -rf "$W"; echo "$O"
