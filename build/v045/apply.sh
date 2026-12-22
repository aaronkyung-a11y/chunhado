#!/bin/bash
# v0.44 의 소스(build/*.v044.*)에 build/v045/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v045/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel duelfx duelart voice bios cine roster hist histart mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37; do cp build/$f.v044.js src/$f.js; done
cp build/style.v044.css src/style.css; cp build/index.v044.html src/index.html; cp build/sw.v044.js pwa/sw.js; cp build/v045/terrain.jpg build/terrain.jpg      # 바탕 그림(남쪽이 늘었다)
for p in build/v045/s*.py; do python3 "$p"; done
for f in roster ai core hist histart data fx ui3d ui_panels duel duelfx duelart voice bios cine soldiers sfxdata sprites mapdata; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.45 applied"
