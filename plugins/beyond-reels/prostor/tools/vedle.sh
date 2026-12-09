#!/bin/zsh
# vedle.sh ORIGINAL NAS VYSTUP [od_orig] [od_nas] [delka]
# srovnávací video: originál vlevo, naše ukázka vpravo, obě na výšku 1080, 30 fps, zvuk z naší
O=$1; N=$2; V=$3; A=${4:-0}; B=${5:-0}; L=${6:-15}
ffmpeg -v error -y -ss $A -t $L -i "$O" -ss $B -t $L -i "$N" -filter_complex \
  "[0:v]fps=30,scale=-2:1080,setsar=1[a];[1:v]fps=30,scale=-2:1080,setsar=1[b];[a][b]hstack=inputs=2[v]" \
  -map "[v]" -map "1:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac "$V"
