#!/bin/bash
# v0.37 의 소스(build/*.v037.*)에 build/v038/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v038/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37; do cp build/$f.v037.js src/$f.js; done
cp build/style.v037.css src/style.css; cp build/index.v037.html src/index.html; cp build/sw.v037.js pwa/sw.js
for p in build/v038/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers sfxdata; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.38 applied"
