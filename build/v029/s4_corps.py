# -*- coding: utf-8 -*-
"""v0.29 군단 위임(43): 맡긴 군단이 턴마다 더 많이 일하게 — 행동력을 늘리고, 쉬는 무장에게 순찰 · 훈련 · 탐색을 더 시킨다.
   (11-28 16:39) "군단으로 위임했을 때 너무 별 행동이 없다. 내정 발달이든 탐색이든 수송이든 뭔가 해야하지 않나"
   잰 것(dev/scratch/v029/corps_meas.js — 36턴, 군주의 도시만 직할로 두고 나머지를 한 군단에 맡겨 턴만 넘김)은 CHANGELOG 에 적었다.
   AI 세력의 내정(aiInternal 의 AISCOPE 가 없는 길)은 그대로다 — 난수를 뽑는 차례도 바뀌지 않는다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""var CORPS_AP = { base: 20, city: 8, max: 120, cap: 255 };""",
      """var CORPS_AP = { base: 30, city: 12, max: 160, cap: 255 };      // v0.29(43): 턴마다 30 + 도시 × 12 + 군단장의 매력 ÷ 5(많아도 160). 0.28 까지 20 + 도시 × 8(많아도 120) — 군비 방침의 군단은 거의 모든 턴을 행동력이 바닥난 채로 끝냈다""")
d.save()

a = F('src/ai.js')
a.rep("""var AI_FIRE_STAY = 350,""", """var CORPS_DO = { order: 75, morale: 85, search: 2, searchAp: 45 };      // v0.29(43) 군단의 내정: 치안이 이보다 낮으면 순찰 · 사기가 이보다 낮으면 훈련 · 한 도시에서 한 턴에 보내는 탐색의 수 · 탐색을 보낼 만한 행동력
var AI_FIRE_STAY = 350,""")
a.rep("""    if (b.order < 60 && b.gold >= COST.patrol + 40 && F.ap >= AP.patrol) {""",
      """    if (b.order < (AISCOPE ? CORPS_DO.order : 60) && b.gold >= COST.patrol + 40 && F.ap >= AP.patrol) {""")
a.rep("""    if (b.morale < 75 && b.troops >= 2000 && F.ap >= AP.train) {""",
      """    if (b.morale < (AISCOPE ? CORPS_DO.morale : 75) && b.troops >= 2000 && F.ap >= AP.train) {""")
a.rep("""    if (F.ap >= 60 && chance(DIR === 'dev' ? 70 : 35)) { os = idle(); if (os.length >= 2) { os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdSearch(b, os[0].id); } }""",
      """    if (!AISCOPE) { if (F.ap >= 60 && chance(35)) { os = idle(); if (os.length >= 2) { os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdSearch(b, os[0].id); } } }
    else for (var sn = 0; sn < CORPS_DO.search; sn++) {                   // v0.29(43) 군단: 쉬는 무장이 둘 넘게 남았으면 탐색을 보낸다(한 명은 남긴다) — 0.28 까지 한 도시에 한 번, 행동력 60 이상일 때만
      if (F.ap < CORPS_DO.searchAp || !chance(sn ? 60 : (DIR === 'dev' ? 100 : 70))) break;
      os = idle(); if (os.length < 2) break;
      os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdSearch(b, os[0].id);
    }""")
a.save()
print('s4_corps ok')
