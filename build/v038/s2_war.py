# -*- coding: utf-8 -*-
"""v0.38 (54) AI 세력도 진 · 망루를 쓴다.
   (12-09 16:40) "ai 들도 진, 망루를 짓도록 하자."
   0.35 에서 군자금(진 · 망루 · 독려 · 징발)을 넣었지만 AI 는 싸우는 부대에 금을 싣지 않았고 넷 가운데 아무것도 쓰지 않았다.
   · 싸우러 나가는 AI 부대(공격 · 방어)는 성의 금이 넉넉하면 군자금을 싣는다(AI_WAR.gold).
   · 진: 오래 칠 성(내구가 많이 남고 수비가 있는) 앞에 이르면 치기 전에 한 번 진을 친다. 지키러 나간 부대는 적이 곁(2칸)에 왔는데 칠 수 없을 때.
   · 망루: 적 부대가 가까이(towerNear) 있는데 이번 턴에 칠 것이 없을 때 세운다 — 제 망루 곁(towerGap)이나 길목(막으면 길이 끊기는 칸)에는 세우지 않는다.
   · 쓰지 않게 된 것은 걷는다(AI 세력만): 제 부대가 떠난 진, 적이 멀어진 망루 — 세력마다 다섯인 망루의 수가 묵은 것으로 차지 않게.
   · 내 군단(위임한 부대)은 하지 않는다 — 내 금 · 내 망루의 수(다섯)를 쓰는 일이라 사람이 정한다.
   · 가까이(여섯 칸)에서 벌어지면 화면으로 보여 주고 기록에 적는다."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""var WAR_K = { camp: 300, tower: 400,""",
"""/* v0.38(54) AI 도 진 · 망루를 쓴다 — gold 출진할 때 싣는 군자금 [싣고도 성에 이만큼 남으면, 싣는 금](위에서부터 맞는 것) · campP 성을 치기 전에 진을 칠 확률(%) · campDur 성의 내구가 이 비율보다 많이 남았을 때만
   towerP 망루를 세울 확률(턴마다) · towerNear 적 부대가 이 칸 안에 있을 때 · towerGap 제 망루와 이만큼은 떨어져서 · tidyCamp 제 부대가 곁에 없는 진을 걷는 턴 · tidyTower 적이 tidyFar 칸 안에 없는 망루를 걷는 턴 */
var AI_WAR = { gold: [[2000, 700], [1000, 300]], campP: 70, campDur: 0.4, towerP: 60, towerNear: 4, towerGap: 3, tidyCamp: 3, tidyTower: 12, tidyFar: 8 };
var WAR_K = { camp: 300, tower: 400,""")
d.save()

c = F('src/core.js')
c.rep("""function warErr(u, kind) {                                            // 지금 이 부대가 그 일을 할 수 없는 까닭('' = 할 수 있다)""",
"""/* v0.38(54) 그 칸에 망루를 세우면 길이 끊기는가(길목): 둘레의 다닐 수 있는 칸들이 그 칸 없이도 서로 이어져 있지 않으면 길목이다 — AI 는 거기에 세우지 않는다(제 군사의 길까지 막힌다) */
function towerChoke(c, r) {
  var ns = nbrs(c, r).filter(function (q) { var t = terr(q[0], q[1]); return t !== 'm' && t !== 's' && t !== 'x' && !towerAt(K(q[0], q[1])); });
  if (ns.length < 2) return ns.length === 0;
  var seen = [0], q = [0], i;
  while (q.length) { var a = ns[q.pop()]; for (i = 0; i < ns.length; i++) if (seen.indexOf(i) < 0 && hdist(a[0], a[1], ns[i][0], ns[i][1]) === 1) { seen.push(i); q.push(i); } }
  return seen.length < ns.length;
}
function warErr(u, kind) {                                            // 지금 이 부대가 그 일을 할 수 없는 까닭('' = 할 수 있다)""")
c.save()

a = F('src/ai.js')
a.rep("""  var res = cmdDeploy(b, { type: type, ids: [leader.id].concat(subs.map(function (o) { return o.id; })), troops: troops, food: food, toward: toward });
  if (!res.ok) return null;
  res.unit.ai = ai;""",
"""  var wg = 0;                                                        // v0.38(54): 싸우러 나가는 AI 부대는 군자금을 싣는다(내 군단 · 수송대는 아니다) — 성의 금이 넉넉할 때만
  if (!AISCOPE && type !== 'trans' && ai && (ai.mode === 'attack' || ai.mode === 'defend')) for (var gi = 0; gi < AI_WAR.gold.length; gi++) if (b.gold - AI_WAR.gold[gi][1] >= AI_WAR.gold[gi][0]) { wg = AI_WAR.gold[gi][1]; break; }
  var res = cmdDeploy(b, { type: type, ids: [leader.id].concat(subs.map(function (o) { return o.id; })), troops: troops, food: food, gold: wg, toward: toward });
  if (!res.ok) return null;
  res.unit.ai = ai;""")
a.rep("""/* v0.29(42) 불난 칸에 선 부대: 불 밖의 가장 가까운 칸으로 비키고, 비킬 데가 없으면 불을 끈다(소화 — 기력 10). 한 일이 있으면 true */""",
"""/* ---------- v0.38(54) AI 의 진 · 망루 ---------- */
function aiWorkNote(u, res, kind) {                                  // 내 부대 · 거점의 가까이(여섯 칸)에서 벌어졌으면 기록에 적고 화면으로 보여 준다
  if (G.aiOnly || G.player < 0) return;
  var near = false, c = res.c, r = res.r, i;
  for (i = 0; i < G.units.length && !near; i++) if (G.units[i].f === G.player && hdist(G.units[i].c, G.units[i].r, c, r) <= 6) near = true;
  for (i = 0; i < G.bases.length && !near; i++) if (G.bases[i].owner === G.player && hdist(G.bases[i].c, G.bases[i].r, c, r) <= 6) near = true;
  if (!near) return;
  logMsg(facName(u.f) + ' ' + uLeader(u).n + '대 — ' + (kind === 'tower' ? '망루를 세움' : '진을 침'), c, r, G.player, 1);
  ev({ t: 'work', f: u.f, kind: kind, c: c, r: r, n: uLeader(u).n + '대' });
}
/* 성을 치기 전에 진을 친다(나간 뒤 한 번): 오래 칠 성일 때만 — 내구가 campDur 넘게 남았고 수비가 800 이상. 진을 친 턴에는 치지 못한다 */
function aiCampSiege(u, T) {
  var ai = u.ai; if (AISCOPE || u.corps || !ai || ai.camp || (u.gold || 0) < WAR_K.camp || campOf(u)) return false;
  if (!T || T.dur < (T.maxDur || MAX_DUR[T.sz] || 0) * AI_WAR.campDur || T.troops < 800) return false;
  if (warErr(u, 'camp')) return false;
  ai.camp = 1;                                                       // 한 번만 정한다(안 치기로 한 것도)
  if (!chance(AI_WAR.campP)) return false;
  var res = cmdWar(u, 'camp'); if (res.ok) aiWorkNote(u, res, 'camp');
  return !!res.ok;
}
/* 이번 턴에 칠 것이 없을 때: 적 부대가 가까이 있으면 망루를 세우고, 지키러 나간 부대는 적이 곁(두 칸)에 왔으면 진을 친다 */
function aiFieldWork(u, mode) {
  if (AISCOPE || u.corps || u.done || u.type === 'trans' || u.status || (mode !== 'attack' && mode !== 'defend')) return false;
  var gold = u.gold || 0, f = u.f, res;
  if (gold < WAR_K.camp) return false;
  var en = enemyUnitsNear(f, u.c, u.r, AI_WAR.towerNear); if (!en.length) return false;
  if (gold >= WAR_K.tower && !warErr(u, 'tower') && !worksOf(f, 'tower').some(function (w) { return hdist(w.c, w.r, u.c, u.r) <= AI_WAR.towerGap; })) {
    var sp = towerSpot(u);
    if (sp && !towerChoke(sp[0], sp[1]) && chance(AI_WAR.towerP)) { res = cmdWar(u, 'tower'); if (res.ok) { aiWorkNote(u, res, 'tower'); return true; } }
  }
  if (mode === 'defend' && !campOf(u) && !warErr(u, 'camp') && en.some(function (x) { return hdist(x.c, x.r, u.c, u.r) <= 2; }) && chance(AI_WAR.campP)) {
    res = cmdWar(u, 'camp'); if (res.ok) { aiWorkNote(u, res, 'camp'); return true; }
  }
  return false;
}
/* 쓰지 않게 된 진 · 망루를 걷는다(AI 세력의 차례가 시작될 때): 제 부대가 곁(한 칸)에 없는 진은 tidyCamp 턴, 적(부대 · 거점)이 tidyFar 칸 안에 없는 망루는 tidyTower 턴 뒤 */
function aiWorksTidy(f) {
  worksOf(f).forEach(function (w) {
    var near;
    if (w.t === 'camp') near = G.units.some(function (x) { return x.f === f && hdist(x.c, x.r, w.c, w.r) <= 1; });
    else near = G.units.some(function (x) { return x.f !== f && !pactOn(f, x.f) && hdist(x.c, x.r, w.c, w.r) <= AI_WAR.tidyFar; }) ||
                G.bases.some(function (b) { return b.owner >= 0 && b.owner !== f && !pactOn(f, b.owner) && hdist(b.c, b.r, w.c, w.r) <= AI_WAR.tidyFar; });
    if (near) { w.idle = 0; return; }
    w.idle = (w.idle || 0) + 1;
    if (w.idle >= (w.t === 'camp' ? AI_WAR.tidyCamp : AI_WAR.tidyTower)) workRemove(w);
  });
}
/* v0.29(42) 불난 칸에 선 부대: 불 밖의 가장 가까운 칸으로 비키고, 비킬 데가 없으면 불을 끈다(소화 — 기력 10). 한 일이 있으면 true */""")
a.rep("""    if (best.kind === 'base') { var rb = unitAttack(u, { kind: 'base', b: best.b, c: best.b.c, r: best.b.r }); if (rb && rb.ok) jot('siege', best.b, rb.dmg || 0); return; }""",
"""    if (best.kind === 'base') {
      if (aiCampSiege(u, best.b)) return;                             // v0.38(54): 오래 칠 성 앞에서는 먼저 진을 친다(한 번)
      var rb = unitAttack(u, { kind: 'base', b: best.b, c: best.b.c, r: best.b.r }); if (rb && rb.ok) jot('siege', best.b, rb.dmg || 0); return;
    }""")
a.rep("""  if (ai.stuck > 5 && mode === 'attack') ai.mode = 'return';
  if (alive(u)) unitWait(u);
}""",
"""  if (ai.stuck > 5 && mode === 'attack') ai.mode = 'return';
  if (alive(u) && aiFieldWork(u, mode)) return;                       // v0.38(54): 칠 것이 없는 턴 — 적이 가까우면 망루(지키는 부대는 진)
  if (alive(u)) unitWait(u);
}""")
a.rep("""    if (stage === 0) { list = facUnits(f); list.sort(function (a, b) { return a.id - b.id; }); i = 0; stage = 1; }""",
      """    if (stage === 0) { if (!AISCOPE) aiWorksTidy(f); list = facUnits(f); list.sort(function (a, b) { return a.id - b.id; }); i = 0; stage = 1; }      // v0.38(54): 쓰지 않는 진 · 망루를 먼저 걷는다""")
a.save()
print('s2 ok')
