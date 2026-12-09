# -*- coding: utf-8 -*-
"""v0.39 (58) 병영을 더 지으면 징병 한도가 는다.
   (12-09 19:59) "a 안으로 하고 그럼 병영이 여러개면 그만큼 높아지나?" → (내 물음 a 그대로 · b 하나 더 지을 때마다 +20% · c 레벨의 곱을 더함 에) (20:00) "b"
   0.36 ~ 0.38: 한도 = 성의 크기 × 가장 높은 병영의 단계 — 병영을 둘째부터 지어도 달라지는 것이 없었다.
   0.39:        한도 = 성의 크기 × 가장 높은 병영의 단계 × (1 + 0.2 × (다 지은 병영의 수 − 1)).  징병량(한 번에 뽑는 수)은 전처럼 가장 높은 한 곳만 센다."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""TROOP_CAP_LV = [0, 1, 1.25, 1.5];      // v0.39(57)""",
      """TROOP_CAP_LV = [0, 1, 1.25, 1.5], TROOP_CAP_MORE = 0.2;      // TROOP_CAP_MORE(v0.39 — 58): 다 지은 병영이 하나 더 있을 때마다 한도에 더하는 몫   // v0.39(57)""")
d.save()

c = F('src/core.js')
c.rep("""function draftCap(b) { return b.kind === 'city' ? Math.round(TROOP_CAP[b.sz] * TROOP_CAP_LV[Math.max(1, bestFacLv(b, 'barracks'))]) : 0; }""",
      """function facCount(b, type) { var n = 0; for (var i = 0; i < b.plots.length; i++) { var f = b.plots[i].fac; if (f && f.done && f.t === type) n++; } return n; }      // 다 지은 그 시설의 수
/* v0.39(58): 성의 크기 × 가장 높은 병영의 단계 × (1 + TROOP_CAP_MORE × (다 지은 병영의 수 − 1)) — 병영을 더 지으면 한도가 는다(징병량은 가장 높은 한 곳만 센다) */
function draftCapOf(b, lv, n) { return Math.round(TROOP_CAP[b.sz] * TROOP_CAP_LV[Math.max(1, lv)] * (1 + TROOP_CAP_MORE * Math.max(0, n - 1))); }
function draftCap(b) { return b.kind === 'city' ? draftCapOf(b, bestFacLv(b, 'barracks'), facCount(b, 'barracks')) : 0; }""")
c.rep("""return ERR('병력이 이 성의 한도에 찼습니다 (' + nf(cap) + ' — 성의 크기와 병영 단계)');""",
      """return ERR('병력이 이 성의 한도에 찼습니다 (' + nf(cap) + ' — 성의 크기 · 병영의 단계와 수)');""")
c.save()

u = F('src/ui_panels.js')
u.rep("""' · 병력 한도 ' + fmt(Math.round(TROOP_CAP[b.sz] * TROOP_CAP_LV[fc.lv])) + ' → ' + fmt(Math.round(TROOP_CAP[b.sz] * TROOP_CAP_LV[fc.lv + 1]));""",
      """' · 병력 한도 ' + fmt(draftCap(b)) + ' → ' + fmt(draftCapOf(b, Math.max(bestFacLv(b, 'barracks'), fc.lv + 1), facCount(b, 'barracks')));      // v0.39(58): 병영의 수까지 넣은 실제 한도""")
u.rep("""  return ['이미 있음' + (facHasLv(t) ? ' (Lv' + lv + ')' : ''), 'warn'];""",
      """  if (t === 'barracks') return ['병력 한도 +' + fmt(draftCapOf(b, lv, facCount(b, t) + 1) - draftCap(b)), ''];      // v0.39(58): 병영은 하나 더 지으면 한도가 는다(징병량은 가장 높은 한 곳)
  return ['이미 있음' + (facHasLv(t) ? ' (Lv' + lv + ')' : ''), 'warn'];""")
u.rep("""에 찼습니다 — 병영의 레벨을 올리면 한도가 늡니다', 3400);""", """에 찼습니다 — 병영의 레벨을 올리거나 병영을 더 지으면 한도가 늡니다', 3400);""")
u.rep("""'<p><b>병력 한도(v0.36)</b> — 성마다 징병으로 모을 수 있는 병력에 위가 있습니다: 성의 크기(소 ' + fmt(TROOP_CAP.S) + ' · 중 ' + fmt(TROOP_CAP.M) + ' · 대 ' + fmt(TROOP_CAP.L) + ') × 병영 단계(Lv1 ×' + TROOP_CAP_LV[1] + ' · Lv2 ×' + TROOP_CAP_LV[2] + ' · Lv3 ×' + TROOP_CAP_LV[3] + '). 한도에 차면""",
      """'<p><b>병력 한도(v0.36 · 0.39 에서 값을 올렸습니다)</b> — 성마다 징병으로 모을 수 있는 병력에 위가 있습니다: 성의 크기(소 ' + fmt(TROOP_CAP.S) + ' · 중 ' + fmt(TROOP_CAP.M) + ' · 대 ' + fmt(TROOP_CAP.L) + ') × 병영 단계(Lv1 ×' + TROOP_CAP_LV[1] + ' · Lv2 ×' + TROOP_CAP_LV[2] + ' · Lv3 ×' + TROOP_CAP_LV[3] + ' — 가장 높은 한 곳) × <b>병영의 수</b>(다 지은 병영이 하나 더 있을 때마다 +' + Math.round(TROOP_CAP_MORE * 100) + '% — v0.39). 징병량(한 번에 뽑는 수)은 가장 높은 병영 한 곳만 셉니다. 한도에 차면""")
u.save()
print('s2 ok')
