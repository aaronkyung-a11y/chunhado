#!/bin/bash
# v0.38 의 소스(build/*.v038.*)에 build/v039/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v039/apply.sh
# 그림 묶음 n37 은 관은병을 더해 다시 묶은 것(tools/make_pack39.py → art/pack39/assets_n37.js)을 쓴다.
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37; do cp build/$f.v038.js src/$f.js; done
cp build/style.v038.css src/style.css; cp build/index.v038.html src/index.html; cp build/sw.v038.js pwa/sw.js
[ -f art/pack39/assets_n37.js ] || python3 tools/make_pack39.py
cp art/pack39/assets_n37.js src/assets_n37.js
for p in build/v039/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers sfxdata; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.39 applied"
