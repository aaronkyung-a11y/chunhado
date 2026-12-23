#!/bin/bash
# v0.46 의 소스(build/*.v046.*)에 build/v047/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v047/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel duelfx duelart voice bios cine roster hist histart mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37 war; do cp build/$f.v046.js src/$f.js; done
cp build/style.v046.css src/style.css; cp build/index.v046.html src/index.html; cp build/sw.v046.js pwa/sw.js
for p in build/v047/s*.py; do python3 "$p"; done
for f in roster ai core hist histart data fx ui3d ui_panels duel duelfx duelart voice bios cine soldiers sfxdata sprites mapdata war guide; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.47 applied"
