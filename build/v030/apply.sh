#!/bin/bash
# v0.29 의 소스(build/*.v029.*)에 build/v030/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v030/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253; do cp build/$f.v029.js src/$f.js; done
cp build/style.v029.css src/style.css; cp build/index.v029.html src/index.html; cp build/sw.v029.js pwa/sw.js
for p in build/v030/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.30 applied"
