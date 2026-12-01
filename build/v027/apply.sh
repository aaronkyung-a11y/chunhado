#!/bin/bash
# v0.26 의 소스(build/*.v026.*)에 build/v027/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v027/apply.sh
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites sfxdata assets assets_pool assets_p253; do cp build/$f.v026.js src/$f.js; done
cp build/style.v026.css src/style.css; cp build/index.v026.html src/index.html; cp build/sw.v026.js pwa/sw.js
cp build/v027/sprites2x.js src/sprites.js      # 22②: 성 · 시설 · 부대 그림 2배(SPR_SCALE=2 tools/make_sprites_ink.py art/spr_raw3 … → SPR_SCALE=2 tools/units22.py …)
for p in build/v027/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine; do node --check src/$f.js; done
node --check pwa/sw.js
echo "v0.27 applied"
