# -*- coding: utf-8 -*-
"""v0.42(92) 일기토 · 설전: 무대(그림판)에서 실제로 싸운다.
   (12-18 17:07) "일기토와 설전 그래픽의 완성도를 높이고 실제로 싸우는 애니메이션이 들어가면 좋겠다."
   src/duel.js 는 통째로 바꾼다(build/v042/duel.js) · 새 파일 src/duelfx.js(무대) · src/duelart.js(그림 차림표 — tools/duel42_make.py) · 그림은 duel/*.webp"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from _p import F, rd, wr
import io
def here(n): return io.open(os.path.join(HERE, n), encoding='utf-8').read()
wr('src/duel.js', here('duel.js')); wr('src/duelfx.js', here('duelfx.js')); wr('src/duelart.js', here('duelart.js'))
s = rd('src/style.css'); m = '\n/* ===== v0.42(92)'
s = s[:s.index(m)] if m in s else s.rstrip('\n') + '\n'
wr('src/style.css', s + here('duel42.css'))
w = F('pwa/sw.js')
w.rep("var SHELL = 'chunhado-shell-2',", "/* v0.42: 일기토 · 설전의 움직이는 그림(duel/*.webp)은 미리 받지 않고 처음 쓸 때 받아 둔다. 이름에 내용의 지문이 있어 바뀌면 새로 받는다 */\nvar DUEL = 'chunhado-duel-1';\nvar SHELL = 'chunhado-shell-2',")
w.rep("k !== VID && k !== TILE;", "k !== VID && k !== TILE && k !== DUEL;")
w.rep("    if (/\\/voice\\/[^/]+\\.json$/.test(url.pathname))", "    if (/\\/duel\\/[^/]+\\.webp$/.test(url.pathname)) { e.respondWith(caches.open(DUEL).then(function (c) { return c.match(req.url).then(function (hit) { return hit || fetch(req).then(function (r) { if (r && r.status === 200) c.put(req.url, r.clone()); return r; }); }); })); return; }\n    if (/\\/voice\\/[^/]+\\.json$/.test(url.pathname))")
w.save()
print('s1 ok')
