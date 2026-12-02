#!/bin/bash
# v0.31 의 소스(build/*.v031.*)에 build/v032/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v032/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253; do cp build/$f.v031.js src/$f.js; done
cp build/style.v031.css src/style.css; cp build/index.v031.html src/index.html; cp build/sw.v031.js pwa/sw.js
# 명부(src/roster.js): tools/hist23.py 에 221년 이릉대전과 시대의 작위(titles)를 더했다 — 0.25 와 같은 법으로 다시 만든다(무장 508명과 앞선 여덟 시대는 글자 하나 다르지 않다 — s1_scen.py 가 확인한다)
POOL=1 P253=art/por25_scenes.tsv python3 tools/roster23.py > build/v032/roster.log
for p in build/v032/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.32 applied"
