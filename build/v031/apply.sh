#!/bin/bash
# v0.30 의 소스(build/*.v030.*)에 build/v031/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v031/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253; do cp build/$f.v030.js src/$f.js; done
cp build/style.v030.css src/style.css; cp build/index.v030.html src/index.html; cp build/sw.v030.js pwa/sw.js
for p in build/v031/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.31 applied"
