# -*- coding: utf-8 -*-
"""v0.39 (61) 시설 레벨 올리기를 0.37 의 값으로 되돌린다.
   (12-09 20:57) "시장 농장 병영 등 레벨 업 조건이 지나치게 어렵다. 이전으로 돌려라"
   0.38: 시장 · 농장 금 3,000 · 8,000 / 공사량 2,000 · 4,000 / 맡는 무장의 정치 70 · 85, 그 밖 금 1,500 · 4,000 / 공사량 1,000 · 2,000, AI 는 금 5,000 이 남을 때만.
   0.39: 0.36 ~ 0.37 의 값 그대로 — 모든 시설 금 400 · 800 / 공사량 500 · 800 / 조건 없음, AI 는 금 300 이 남으면.
         갈래마다 값을 줄 수 있는 틀(UP_K · upCost · upBuild · upPol)은 그대로 둔다(값이 0 이면 조건은 화면에도 나오지 않는다).
         0.38 에서 비싼 값으로 올리던 시설: 공사량을 새 값으로 줄이고, 더 낸 금을 그 성에 돌려준다(저장을 처음 열 때 한 번)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""   aiKeep: AI 는 값을 치르고도 이만큼의 금이 남을 때만 올린다.   (0.36 ~ 0.37: 모든 시설 금 400 · 800 / 공사량 500 · 800 / 조건 없음) */
var UP_K = { cost:  { def: [0, 1500, 4000], market: [0, 3000, 8000], farm: [0, 3000, 8000] },
             build: { def: [0, 1000, 2000], market: [0, 2000, 4000], farm: [0, 2000, 4000] },
             pol:   { def: [0, 0, 0],       market: [0, 70, 85],     farm: [0, 70, 85] }, aiKeep: 5000 };""",
      """   aiKeep: AI 는 값을 치르고도 이만큼의 금이 남을 때만 올린다.   (0.36 ~ 0.37: 모든 시설 금 400 · 800 / 공사량 500 · 800 / 조건 없음)
   v0.39(61) "지나치게 어렵다. 이전으로 돌려라" → 0.37 의 값 그대로. 갈래마다 값을 줄 수 있는 틀은 둔다.
   UP_K38 = 0.38 의 값(옛 저장에서 그 값으로 올리던 시설을 알아보고, 더 낸 금을 돌려주는 데만 쓴다) */
var UP_K = { cost:  { def: [0, 400, 800], market: [0, 400, 800], farm: [0, 400, 800] },
             build: { def: [0, 500, 800], market: [0, 500, 800], farm: [0, 500, 800] },
             pol:   { def: [0, 0, 0],     market: [0, 0, 0],     farm: [0, 0, 0] }, aiKeep: 300 };
var UP_K38 = { cost:  { def: [0, 1500, 4000], market: [0, 3000, 8000], farm: [0, 3000, 8000] },
               build: { def: [0, 1000, 2000], market: [0, 2000, 4000], farm: [0, 2000, 4000] } };""")
d.save()

c = F('src/core.js')
# 새 판: 이미 새 값이다
c.rep("""  G.r38 = 1;                                                            // v0.38: 명부의 나이는 이미 새 값이다
""",
      """  G.r38 = 1;                                                            // v0.38: 명부의 나이는 이미 새 값이다
  G.up39 = 1;                                                           // v0.39(61): 레벨 올리기는 이미 되돌린 값이다
""")
# 옛 저장: 0.38 의 값으로 올리던 시설 — 공사량을 줄이고 더 낸 금을 돌려준다
c.rep("""  if (G.court === undefined) {                                       // v0.39(59): 임명의 한계""",
      """  if (!G.up39) {                                                     // v0.39(61): 레벨 올리기를 0.37 의 값으로 되돌렸다 — 0.38 의 비싼 값으로 올리던 시설은 공사량을 줄이고 더 낸 금을 돌려준다
    G.up39 = 1; var u39 = upFix39(), u39b = facCities(G.player)[0] || facBases(G.player)[0];
    logMsg('레벨 올리기를 전의 값으로 되돌렸습니다(v0.39) — 모든 시설 금 ' + nf(upCost('market', 1)) + ' · ' + nf(upCost('market', 2)) + ', 정치 조건 없음' + (u39.n ? ' · 올리던 시설 ' + u39.n + '곳의 공사를 줄이고 더 낸 금 ' + nf(u39.gold) + '을 돌려받았습니다' : ''), u39b ? u39b.c : undefined, u39b ? u39b.r : undefined, G.player, 2);
  }
  if (G.court === undefined) {                                       // v0.39(59): 임명의 한계""")
c.rep("""/* v0.36(16) 시설 올리기: 옆의 시설을 삼키지 않는다. 금 · 공사량(짓기와 같은 셈) — 올리는 동안에도 지금 레벨로 돌아간다.""",
      """/* v0.39(61): 0.38 의 값(UP_K38)으로 올리던 시설을 새 값에 맞춘다 — 공사량을 줄이고(이미 한 만큼은 그대로), 더 낸 금을 그 성에 돌려준다 → 내 세력의 { n: 시설 수, gold: 돌려받은 금 } */
function upFix39() {
  var out = { n: 0, gold: 0 };
  G.bases.forEach(function (b) {
    (b.plots || []).forEach(function (p) {
      var f = p.fac; if (!f || !f.up) return;
      var ob = (UP_K38.build[f.t] || UP_K38.build.def)[f.lv], oc = (UP_K38.cost[f.t] || UP_K38.cost.def)[f.lv], nb = upBuild(f.t, f.lv);
      if (f.up.need !== ob || !(nb < ob)) return;                    // 0.37 에서 시작한 것(공사량 500 · 800)은 그대로
      f.up.need = nb; var back = Math.max(0, oc - upCost(f.t, f.lv));
      if (b.owner >= 0) { b.gold += back; if (b.owner === G.player) { out.n++; out.gold += back; } }
    });
  });
  return out;
}
/* v0.36(16) 시설 올리기: 옆의 시설을 삼키지 않는다. 금 · 공사량(짓기와 같은 셈) — 올리는 동안에도 지금 레벨로 돌아간다.""")
c.save()

a = F('src/ai.js')
a.rep("""      // v0.38(53): 값이 크게 올랐다 — 치르고도 UP_K.aiKeep 이 남을 때만, 맡을 사람(시장 · 농장은 정치)이 쉬고 있을 때만(upgradeErr 가 본다)""",
      """      // v0.38(53): 치르고도 UP_K.aiKeep 이 남을 때만, 맡을 사람(정치 조건이 있으면)이 쉬고 있을 때만(upgradeErr 가 본다) — v0.39(61): 값은 0.37 의 것으로 돌아갔다(금 300 이 남으면 · 조건 없음)""")
a.save()

u = F('src/ui_panels.js')
u.rep("""<b>레벨 올리기</b>(v0.38 — 훨씬 어려워졌습니다)는 <b>시장 · 농장</b>이 Lv2 금 ' + fmt(upCost('market', 1)) + ' · Lv3 금 ' + fmt(upCost('market', 2)) + '에 <b>맡는 무장 가운데 한 사람의 정치가 ' + upPol('market', 1) + ' · ' + upPol('market', 2) + ' 이상</b>이어야 하고, 병영 · 대장간 · 마구간은 Lv2 금 ' + fmt(upCost('barracks', 1)) + ' · Lv3 금 ' + fmt(upCost('barracks', 2)) + '입니다. 걸리는 날도 길어졌습니다(공사량 시장 · 농장 ' + fmt(upBuild('market', 1)) + ' · ' + fmt(upBuild('market', 2)) + ', 그 밖 ' + fmt(upBuild('barracks', 1)) + ' · ' + fmt(upBuild('barracks', 2)) + ' — 짓기는 ' + FAC.market.build + ' ~ ' + FAC.workshop.build + '). 담당 무장이 끝날 때까지 묶이고,""",
      """<b>레벨 올리기</b>는 어느 시설이나 Lv2 금 ' + fmt(upCost('market', 1)) + ' · Lv3 금 ' + fmt(upCost('market', 2)) + '이고 맡는 무장의 조건은 없습니다(0.38 에서 크게 올렸던 값 · 정치 조건을 0.39 에서 전으로 되돌렸습니다). 담당 무장이 끝날 때까지 묶이고,""")
u.save()
print('s5 ok')
