#!/bin/bash
# v0.34 의 소스(build/*.v034.*)에 build/v035/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v035/apply.sh
# 일기토 곡(40)도 여기서 바꾼다: art/sfx35/duel.mp3 → bgm/duel.mp3 (앞의 곡은 bgm_old/duel.v034.mp3 로 남긴다 — 싣지 않는다)
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253; do cp build/$f.v034.js src/$f.js; done
cp build/style.v034.css src/style.css; cp build/index.v034.html src/index.html; cp build/sw.v034.js pwa/sw.js
for p in build/v035/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers sfxdata; do node --check src/$f.js; done
node --check pwa/sw.js
mkdir -p bgm_old
if [ ! -f bgm_old/duel.v034.mp3 ]; then cp bgm/duel.mp3 bgm_old/duel.v034.mp3; fi
cp art/sfx35/duel.mp3 bgm/duel.mp3
echo "v0.35 applied"
