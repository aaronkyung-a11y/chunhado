#!/bin/bash
# v0.46(99) 전투의 장면: 받은 영상(art/raw46/vid/*.mp4 720×1280)을 '먹 + 주홍 하나'로 다듬고(tools/vid33_lut.py 의 red 표) 작게 눌러 art/battle46/out/war_<열쇠>.mp4 로.   bash tools/battle46_make.sh [열쇠 …]
cd "$(dirname "$0")/.."; mkdir -p dev/scratch/lut; [ -f dev/scratch/lut/red.cube ] || python3 tools/vid33_lut.py dev/scratch/lut 33; [ -f dev/scratch/lut/war.cube ] || python3 tools/battle46_lut.py dev/scratch/lut/war.cube
for k in ${@:-gate wall lost cav foot bow fire ship rout}; do
  case $k in lost|fire|rout) c=red;; *) c=war;; esac      # 불 · 패배의 장면은 빛깔을 돌리지 않는다 — 종이의 빛을 그대로 둔다
  nice -n 15 ffmpeg -v error -y -i art/raw46/vid/$k.mp4 -vf "lut3d=dev/scratch/lut/$c.cube,scale=608:1080:flags=lanczos,format=yuv420p" -r 24 -c:v libx264 -preset slow -crf 30 -profile:v high -movflags +faststart -af "loudnorm=I=-20:TP=-2:LRA=9,afade=t=out:st=3.4:d=0.6" -ac 1 -ar 44100 -c:a aac -b:a 72k art/battle46/out/war_$k.mp4 && echo "$k $(stat -c %s art/battle46/out/war_$k.mp4)"
done
