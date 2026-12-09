# -*- coding: utf-8 -*-
"""v0.34 (35) 특기를 적성에 맞춘다: 하후돈 기장 → 극장(극병 적성 S) · 관색 창장 → 극장(극병 적성 A — 창병은 B). 옛 저장의 두 사람도 열 때 고친다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

r = F('src/roster.js')
r.rep('{"n":"하후돈","ldr":89,"war":90,"int":58,"pol":62,"cha":81,"apt":"ASBAC","sk":"기장",', '{"n":"하후돈","ldr":89,"war":90,"int":58,"pol":62,"cha":81,"apt":"ASBAC","sk":"극장",')
r.rep('{"n":"관색","ldr":72,"war":82,"int":54,"pol":48,"cha":74,"apt":"BABAC","sk":"창장",', '{"n":"관색","ldr":72,"war":82,"int":54,"pol":48,"cha":74,"apt":"BABAC","sk":"극장",')
r.save()

c = F('src/core.js')
c.rep("  var grown = rosterGrow(g);                                             // v0.17: 무장이 늘었다 — 옛 저장에 새 무장을 덧붙인다",
      """  var grown = rosterGrow(g);                                             // v0.17: 무장이 늘었다 — 옛 저장에 새 무장을 덧붙인다
  g.officers.forEach(function (o) { if ((o.n === '하후돈' && o.sk === '기장') || (o.n === '관색' && o.sk === '창장')) o.sk = '극장'; });      // v0.34(35): 특기를 적성에 맞췄다""")
c.save()
print('s7 ok')
