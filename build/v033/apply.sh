#!/bin/bash
# v0.32 의 소스(build/*.v032.*)에 build/v033/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v033/apply.sh
# 영상(video/) · 음악(bgm/)은 따로 만든다: python3 tools/vid33_make.py · python3 tools/bgm33_make.py (받은 원본은 art/raw33/)
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253; do cp build/$f.v032.js src/$f.js; done
cp build/style.v032.css src/style.css; cp build/index.v032.html src/index.html; cp build/sw.v032.js pwa/sw.js
for p in build/v033/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.33 applied"
