#!/bin/bash
# v0.28 초상 묶음: 다시 그린 8장을 섞은 원본(art/raw28m) → 색 보정(art/fix28) → 자르기 · 묶기(build/v028/por). 약 10분.
set -e
cd "$(dirname "$0")/../../.."
RAWS=main=art/raw28m/main,p253=art/raw28m/p253,pool=art/raw28m/pool FACES=art/por28_faces.tsv FORCE=ganning,fengji,guanping,gongsunzan,zhangxun,maxiu,gf310,gm409 python3 tools/por28_fix.py fix art/por28_scan.tsv art/fix28 2>/dev/null
FACES_MAIN=art/por28_faces_main.tsv FACES_P253=art/por28_faces_p253.tsv FACES_POOL=art/por28_faces_pool.tsv python3 tools/por28_build.py all art/fix28 build/v028/por
echo MAKE_DONE
