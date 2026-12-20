#!/bin/bash
# v0.40.1 의 소스(build/*.v0401.*)에 build/v0402/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v0402/apply.sh
# 로고 영상(video/aaronk.mp4)은 tools/logo401_make.py 가 힉스필드에서 받은 원본(art/logo401/raw/brush.mp4)을 다듬어 만든다.
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253 assets_n37; do cp build/$f.v0401.js src/$f.js; done
cp build/style.v0401.css src/style.css; cp build/index.v0401.html src/index.html; cp build/sw.v0401.js pwa/sw.js
[ -f video/aaronk.mp4 ] || python3 tools/logo401_make.py
for p in build/v0402/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers sfxdata sprites; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.40.2 applied"
