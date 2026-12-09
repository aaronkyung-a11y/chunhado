# -*- coding: utf-8 -*-
"""v0.38 (53) 시설 레벨 올리기를 훨씬 어렵게 — 특히 시장 · 농장.
   (12-09 16:40) "건설 레벨 올리기를 훨씬 더 어렵게 하자(특히, 시장, 농장)"
   0.36 ~ 0.37: 모든 시설 금 400 · 800, 공사량 500 · 800, 조건 없음 → AI 끼리 10년에 Lv3 시설이 77 · 73곳에서 389 · 386곳으로 늘었다.
   0.38: 금과 공사량을 크게(시장 · 농장은 그 두 배), 시장 · 농장은 맡는 무장 가운데 한 사람의 정치가 70(Lv2) · 85(Lv3) 이상이어야 한다."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""/* v0.36 시설 올리기(16): 옆의 시설을 삼키지 않고 금과 시일로 — UP_COST[지금 레벨] 의 금, UP_BUILD[지금 레벨] 의 공사량(짓기와 같은 셈) */
var UP_COST = [0, 400, 800], UP_BUILD = [0, 500, 800];""",
"""/* v0.36 시설 올리기(16): 옆의 시설을 삼키지 않고 금과 시일로(짓기와 같은 셈).
   v0.38(53) 훨씬 어렵게 — 시설의 갈래마다 [0, Lv1→2, Lv2→3]: cost 금 · build 공사량 · pol 맡는 무장 가운데 가장 높은 정치가 이만큼은 되어야 한다(def = 그 밖의 시설).
   aiKeep: AI 는 값을 치르고도 이만큼의 금이 남을 때만 올린다.   (0.36 ~ 0.37: 모든 시설 금 400 · 800 / 공사량 500 · 800 / 조건 없음) */
var UP_K = { cost:  { def: [0, 1500, 4000], market: [0, 3000, 8000], farm: [0, 3000, 8000] },
             build: { def: [0, 1000, 2000], market: [0, 2000, 4000], farm: [0, 2000, 4000] },
             pol:   { def: [0, 0, 0],       market: [0, 70, 85],     farm: [0, 70, 85] }, aiKeep: 5000 };""")
d.save()

c = F('src/core.js')
c.rep("""/* v0.36(16) 시설 올리기: 옆의 시설을 삼키지 않는다. 금 UP_COST · 공사량 UP_BUILD(짓기와 같은 셈) — 올리는 동안에도 지금 레벨로 돌아간다 */
function upgradeErr(b, pi) {
  var p = b.plots[pi], f = p && p.fac;
  if (!f || !f.done) return '다 지은 시설이 아닙니다';
  if (!facHasLv(f.t)) return FAC[f.t].name + '에는 레벨이 없습니다';
  if (f.lv >= 3) return '가장 높은 레벨입니다';
  if (f.up) return '이미 올리고 있습니다';
  if (b.gold < UP_COST[f.lv]) return '금이 부족합니다 (' + UP_COST[f.lv] + ' 필요)';
  return '';
}
function cmdUpgrade(b, pi, ids) {
  var why = upgradeErr(b, pi); if (why) return ERR(why);
  var f = b.plots[pi].fac, os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('담당 무장을 고르세요');
  if (!needAP(b.owner, AP.develop)) return ERR('행동력이 부족합니다');
  b.gold -= UP_COST[f.lv]; useAP(b.owner, AP.develop);
  var rate = 60 + Math.round((bestOf(os, 'pol') + sumOthers(os, 'pol') * 0.5) * 0.6);
  if (anyHas(os, '축성')) rate *= 2;
  f.up = { prog: 0, need: UP_BUILD[f.lv], rate: rate, by: os.map(function (o) { return o.id; }), t0: G.turn };""",
"""/* v0.36(16) 시설 올리기: 옆의 시설을 삼키지 않는다. 금 · 공사량(짓기와 같은 셈) — 올리는 동안에도 지금 레벨로 돌아간다.
   v0.38(53): 값은 시설의 갈래 · 레벨마다(UP_K), 시장 · 농장은 맡는 무장 가운데 한 사람의 정치가 upPol 이상이어야 한다 */
function upCost(t, lv) { return (UP_K.cost[t] || UP_K.cost.def)[lv] || 0; }
function upBuild(t, lv) { return (UP_K.build[t] || UP_K.build.def)[lv] || 0; }
function upPol(t, lv) { return (UP_K.pol[t] || UP_K.pol.def)[lv] || 0; }
function upFit(b, t, lv) { var np = upPol(t, lv); return idleOfficers(b).filter(function (o) { return o.pol >= np; }); }      // 그 일을 이끌 만한(정치가 되는) 쉬는 무장
function upgradeErr(b, pi) {
  var p = b.plots[pi], f = p && p.fac;
  if (!f || !f.done) return '다 지은 시설이 아닙니다';
  if (!facHasLv(f.t)) return FAC[f.t].name + '에는 레벨이 없습니다';
  if (f.lv >= 3) return '가장 높은 레벨입니다';
  if (f.up) return '이미 올리고 있습니다';
  if (b.gold < upCost(f.t, f.lv)) return '금이 부족합니다 (' + nf(upCost(f.t, f.lv)) + ' 필요)';
  if (upPol(f.t, f.lv) && !upFit(b, f.t, f.lv).length) return '정치 ' + upPol(f.t, f.lv) + ' 이상인 쉬는 무장이 있어야 합니다';
  return '';
}
function cmdUpgrade(b, pi, ids) {
  var why = upgradeErr(b, pi); if (why) return ERR(why);
  var f = b.plots[pi].fac, os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('담당 무장을 고르세요');
  if (bestOf(os, 'pol') < upPol(f.t, f.lv)) return ERR('정치 ' + upPol(f.t, f.lv) + ' 이상인 무장이 한 사람은 맡아야 합니다');
  if (!needAP(b.owner, AP.develop)) return ERR('행동력이 부족합니다');
  b.gold -= upCost(f.t, f.lv); useAP(b.owner, AP.develop);
  var rate = 60 + Math.round((bestOf(os, 'pol') + sumOthers(os, 'pol') * 0.5) * 0.6);
  if (anyHas(os, '축성')) rate *= 2;
  f.up = { prog: 0, need: upBuild(f.t, f.lv), rate: rate, by: os.map(function (o) { return o.id; }), t0: G.turn };""")
c.save()

a = F('src/ai.js')
a.rep("""      var ups = []; for (var mp = 0; mp < b.plots.length; mp++) { var uf = b.plots[mp].fac; if (uf && !upgradeErr(b, mp) && b.gold >= UP_COST[uf.lv] + 300) ups.push(mp); }
      ups.sort(function (x, y) { var fx = b.plots[x].fac, fy = b.plots[y].fac, px = fx.t === 'market' || fx.t === 'farm' ? 0 : 1, py = fy.t === 'market' || fy.t === 'farm' ? 0 : 1; return px - py || fx.lv - fy.lv || x - y; });
      if (ups.length) { os = idle(); if (os.length) { os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdUpgrade(b, ups[0], [os[0].id]); } }""",
"""      // v0.38(53): 값이 크게 올랐다 — 치르고도 UP_K.aiKeep 이 남을 때만, 맡을 사람(시장 · 농장은 정치)이 쉬고 있을 때만(upgradeErr 가 본다)
      var ups = []; for (var mp = 0; mp < b.plots.length; mp++) { var uf = b.plots[mp].fac; if (uf && !upgradeErr(b, mp) && b.gold >= upCost(uf.t, uf.lv) + UP_K.aiKeep) ups.push(mp); }
      ups.sort(function (x, y) { var fx = b.plots[x].fac, fy = b.plots[y].fac, px = fx.t === 'market' || fx.t === 'farm' ? 0 : 1, py = fy.t === 'market' || fy.t === 'farm' ? 0 : 1; return px - py || fx.lv - fy.lv || x - y; });
      if (ups.length) { var upf = b.plots[ups[0]].fac; os = idle().filter(function (x) { return x.pol >= upPol(upf.t, upf.lv); }); if (os.length) { os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdUpgrade(b, ups[0], [os[0].id]); } }""")
a.save()
print('s1 ok')
