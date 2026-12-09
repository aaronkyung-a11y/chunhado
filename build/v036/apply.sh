#!/bin/bash
# v0.35 의 소스(build/*.v035.*)에 build/v036/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v036/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253; do cp build/$f.v035.js src/$f.js; done
cp build/style.v035.css src/style.css; cp build/index.v035.html src/index.html; cp build/sw.v035.js pwa/sw.js
for p in build/v036/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers sfxdata; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.36 applied"
