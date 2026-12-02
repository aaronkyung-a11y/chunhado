#!/bin/bash
# v0.28 의 소스(build/*.v028.*)에 build/v0281/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v0281/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites sfxdata assets assets_pool assets_p253; do cp build/$f.v028.js src/$f.js; done
cp build/style.v028.css src/style.css; cp build/index.v028.html src/index.html; cp build/sw.v028.js pwa/sw.js
rm -f src/soldiers.js      # 0.29 에서 쓰는 병사 그림(만든 것 — build/v029/soldiers.js 에 있다). 이 판에는 넣지 않는다: tools/build.py 는 있을 때만 넣는다
for p in build/v0281/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.28.1 applied"
