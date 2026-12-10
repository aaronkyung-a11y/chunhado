#!/bin/bash
# v0.39 의 소스(build/*.v039.*)에 build/v040/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v040/apply.sh
# 지도 그림(src/sprites.js)은 진 · 망루를 더한 것(tools/make_works40.py → build/v040/sprites40.js)을 쓴다.
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37; do cp build/$f.v039.js src/$f.js; done
cp build/style.v039.css src/style.css; cp build/index.v039.html src/index.html; cp build/sw.v039.js pwa/sw.js
[ -f build/v040/sprites40.js ] || python3 tools/make_works40.py
cp build/v040/sprites40.js src/sprites.js
for p in build/v040/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers sfxdata sprites; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.40 applied"
