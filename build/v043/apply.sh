#!/bin/bash
# v0.42 의 소스(build/*.v042.*)에 build/v043/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v043/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel duelfx duelart voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37; do cp build/$f.v042.js src/$f.js; done
cp build/style.v042.css src/style.css; cp build/index.v042.html src/index.html; cp build/sw.v042.js pwa/sw.js
for p in build/v043/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel duelfx duelart voice bios cine soldiers sfxdata sprites; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.43 applied"
