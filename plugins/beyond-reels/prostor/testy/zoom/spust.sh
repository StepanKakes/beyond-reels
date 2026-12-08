#!/bin/zsh
# Test poskakování a ostrosti při zoomu: vyrenderuje varianty a změří je.  zsh spust.sh [foto.png]
# Výsledky 8. 12. 2026 jsou ve vkus/fundamentals/motion.md.
set -e; source ~/.config/beyond-reels/env.sh
D=${0:A:h}; W=$(mktemp -d); cp $D/index.html $D/hyperframes.json $W/; mkdir -p $W/assets $W/vendor
cp $BR_FONTS/HN-Bold.ttf $W/assets/; cp $BR_PROSTOR/vendor/gsap.min.js $W/vendor/
cp ${1:?cesta k fotce 16:9} $W/assets/foto.png; cd $W
for v in base wc out wcout layout rot big; do hf render . --format png-sequence -o renders/$v --variables "{\"v\":\"$v\"}" --quiet >/dev/null 2>&1; done
hf render . --format png-sequence -o renders/dpr2 --resolution square-4k --variables '{"v":"base"}' --quiet >/dev/null 2>&1
$PY $D/mer.py renders/*; echo "snímky: $W/renders"
