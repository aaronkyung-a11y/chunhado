#!/bin/bash
# v0.36 의 소스(build/*.v036.*)에 build/v037/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v037/apply.sh
# 그림 묶음 n37(신무장의 초상 30 · 저수 · 보물 25 · 맺는 자리의 장면 2 — tools/make_pack37.py 가 art/pack37/assets_n37.js 로 만든다)을 src/ 로 옮긴다.
# 영상 네 편(207 · 190 · 221 · 234)은 tools/vid37_make.py 가 video/ 에 다시 만든다(여기서는 하지 않는다 — 오래 걸린다).
set -e
cd "$(dirname "$0")/../.."
for f in ai core data fx ui3d ui_panels duel voice bios cine roster mapdata map3d sprites soldiers sfxdata assets assets_pool assets_p253; do cp build/$f.v036.js src/$f.js; done
cp build/style.v036.css src/style.css; cp build/index.v036.html src/index.html; cp build/sw.v036.js pwa/sw.js
[ -f art/pack37/assets_n37.js ] || python3 tools/make_pack37.py
cp art/pack37/assets_n37.js src/assets_n37.js
for p in build/v037/s*.py; do python3 "$p"; done
for f in roster ai core data fx ui3d ui_panels duel voice bios cine soldiers sfxdata; do node --check src/$f.js; done
node --check pwa/sw.js
grep -q "'pool', 'p253', 'n37'" tools/build.py || { echo "tools/build.py 의 PACKS 에 n37 이 없다" >&2; exit 1; }
echo "v0.37 applied"
