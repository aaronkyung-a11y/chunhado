#!/bin/bash
# v0.55 의 소스(build/*.v055.*)에 build/v0551/s*.py 를 입혀 src/ 를 만든다(다시 돌려도 같다).  bash build/v0551/apply.sh
#   바뀌는 것은 data.js(판 번호) · index.html · style.css · sw.js 넷뿐이다. 나머지 소스는 0.55 그대로 쓴다.
set -e
cd "$(dirname "$0")/../.."
cp build/data.v055.js src/data.js; cp build/style.v055.css src/style.css; cp build/index.v055.html src/index.html; cp build/sw.v055.js pwa/sw.js
for p in build/v0551/s*.py; do python3 "$p"; done
node --check src/data.js; node --check pwa/sw.js
echo "v0.55.1 applied"
