#!/bin/bash
# v0.28.1 의 소스(build/*.v0281.*)에 build/v029/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v029/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites sfxdata assets assets_pool assets_p253; do cp build/$f.v0281.js src/$f.js; done
cp build/style.v0281.css src/style.css; cp build/index.v0281.html src/index.html; cp build/sw.v0281.js pwa/sw.js
# 병사 한 명씩: 병과마다 병사 한 명의 그림 띠(tools/sol29_make.py art/raw29 art/sol29 build/v029/soldiers.js)
cp build/v029/soldiers.js src/soldiers.js
for p in build/v029/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.29 applied"
