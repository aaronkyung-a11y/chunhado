#!/bin/bash
# v0.40.2 의 소스(build/*.v0402.*)에 build/v041/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v041/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37; do cp build/$f.v0402.js src/$f.js; done
cp build/style.v0402.css src/style.css; cp build/index.v0402.html src/index.html; cp build/sw.v0402.js pwa/sw.js
for p in build/v041/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers sfxdata sprites; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.41 applied"
