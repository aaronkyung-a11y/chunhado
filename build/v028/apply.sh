#!/bin/bash
# v0.27 의 소스(build/*.v027.*)에 build/v028/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v028/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites sfxdata assets assets_pool assets_p253; do cp build/$f.v027.js src/$f.js; done
cp build/style.v027.css src/style.css; cp build/index.v027.html src/index.html; cp build/sw.v027.js pwa/sw.js
# 2: 색을 고친 초상(tools/por28_fix.py fix → art/fix28 → tools/por28_build.py all art/fix28 build/v028/por)
for f in assets assets_p253 assets_pool; do if [ -e build/v028/por/$f.js ]; then cp build/v028/por/$f.js src/$f.js; fi; done
for p in build/v028/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.28 applied"
