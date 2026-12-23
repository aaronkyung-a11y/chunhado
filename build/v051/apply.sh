#!/bin/bash
# v0.50 의 소스(build/*.v050.*)에 build/v051/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v051/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel duelfx duelart voice bios cine roster hist histart mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37 war guide chron rel grand; do cp build/$f.v050.js src/$f.js; done
cp build/style.v050.css src/style.css; cp build/index.v050.html src/index.html; cp build/sw.v050.js pwa/sw.js
for p in build/v051/s*.py; do python3 "$p"; done
for f in roster ai core hist histart data fx ui3d ui_panels duel duelfx duelart voice bios cine soldiers sfxdata sprites mapdata war guide chron rel grand tribes; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.51 applied"
