#!/bin/bash
# v0.53 의 소스(build/*.v053.*)에 build/v054/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v054/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel duelfx duelart voice bios cine roster hist histart mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37 war guide chron rel grand tribes isle; do cp build/$f.v053.js src/$f.js; done
cp build/style.v053.css src/style.css; cp build/index.v053.html src/index.html; cp build/sw.v053.js pwa/sw.js; cp build/v053/terrain.jpg build/terrain.jpg      # 바탕 그림(새 땅)
for p in build/v054/s*.py; do python3 "$p"; done
for f in roster ai core hist histart data fx ui3d ui_panels duel duelfx duelart voice bios cine soldiers sfxdata sprites mapdata war guide chron rel grand tribes isle; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.54 applied"
