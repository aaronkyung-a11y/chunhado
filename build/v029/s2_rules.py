# -*- coding: utf-8 -*-
"""v0.29 규칙(src/core.js · src/ai.js): 15 길 막는 적과 자동 교전 · 14 막힌 길 돌아가기 · 57 수송대가 남의 성을 피한다 · 42 불 속의 적."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

c = F('src/core.js')

# ---- 14 · 57. 행군 길: 적 부대 옆 칸(지나가면 그 턴의 이동이 끝난다)과 — 수송대는 — 협정 없는 다른 세력의 거점 둘레를 비싸게 본다 ----
#   (11-26 21:22) "적때문에 zoc 이동 안되는데 마치 되는 것처럼 표현되어있는 경우가 있다." — 0.27 이 표시를 고쳤고, 막힌 길을 고집하는 것은 이번에 고친다
#   (11-30 20:13) "위임된 군단에서 수송할 때 남의 성을 지나가는 건 너무 바보같은 짓인거 같아"
c.rep("""var LP_COST = new Float32Array(NHEX), LP_PREV = new Int32Array(NHEX), LP_STAMP = new Uint32Array(NHEX), LP_GEN = 0;
function longPath(u, goalFn, maxCost, hint) {""",
      """var LP_COST = new Float32Array(NHEX), LP_PREV = new Int32Array(NHEX), LP_STAMP = new Uint32Array(NHEX), LP_GEN = 0, LP_ZOC = new Uint32Array(NHEX), LP_SHY = new Uint32Array(NHEX);
/* v0.29 길의 값(opt 를 준 길 찾기에만 — 내 행군 · 공격 명령 · 수송대):
     zoc  적 부대의 바로 옆 칸 +6 — 그 칸에 들어서면 그 턴의 이동이 끝나므로(ZOC), 조금 돌더라도 피하는 편이 빠르다. 0.28 까지는 이 값이 없어 적 옆을 스치는 길을 고집했다
     shy  협정을 맺지 않은 다른 세력의 거점에서 2칸 안 +40 — 수송대만. 0.28 까지는 가장 짧은 길이면 남의 성 바로 옆으로도 지나갔다 */
var PATH_K = { zoc: 6, shy: 40, shyR: 2 };
function shyBase(f, b) { return b.owner >= 0 && b.owner !== f && !pactOn(f, b.owner); }
/* 길이 협정 없는 다른 세력의 거점 둘레(2칸 안)를 지나는가 → 가장 먼저 만나는 그 거점, 없으면 null */
function pathNear(f, path) {
  for (var i = 0; i < path.length; i++) {
    var k = path[i], pc0 = k % W, pr0 = (k - pc0) / W;
    for (var j = 0; j < G.bases.length; j++) { var b = G.bases[j]; if (shyBase(f, b) && hdist(pc0, pr0, b.c, b.r) <= PATH_K.shyR) return b; }
  }
  return null;
}
function longPath(u, goalFn, maxCost, hint, opt) {""")
c.rep("""  maxCost = maxCost || 900;
  LP_GEN++;""",
      """  maxCost = maxCost || 900;
  LP_GEN++;
  var zoc = !!(opt && opt.zoc) && !uHas(u, '비장'), shy = !!(opt && opt.shy), zi, zj;
  if (zoc) for (zi = 0; zi < G.units.length; zi++) { var zu = G.units[zi]; if (zu.f === u.f) continue; var zk = K(zu.c, zu.r); for (zj = 0; zj < 6; zj++) { var zn = NBR[zk * 6 + zj]; if (zn >= 0) LP_ZOC[zn] = LP_GEN; } }
  if (shy) for (zi = 0; zi < G.bases.length; zi++) {
    var zb = G.bases[zi]; if (!shyBase(u.f, zb)) continue;
    for (var zc = zb.c - PATH_K.shyR - 1; zc <= zb.c + PATH_K.shyR + 1; zc++) for (var zr = zb.r - PATH_K.shyR; zr <= zb.r + PATH_K.shyR; zr++) if (inMap(zc, zr) && hdist(zc, zr, zb.c, zb.r) <= PATH_K.shyR) LP_SHY[K(zc, zr)] = LP_GEN;
  }""")
c.rep("""      if (G.fires[nk]) mc += 6;
      var nd = d + mc;""",
      """      if (G.fires[nk]) mc += 6;
      if (zoc && LP_ZOC[nk] === LP_GEN) mc += PATH_K.zoc;
      if (shy && LP_SHY[nk] === LP_GEN) mc += PATH_K.shy;
      var nd = d + mc;""")
c.rep("""function marchPath(u, gk) { var gc = gk % W; return longPath(u, function (k) { return k === gk; }, 3000, [gc, (gk - gc) / W, 0]); }""",
      """function marchPath(u, gk) { var gc = gk % W; return longPath(u, function (k) { return k === gk; }, 3000, [gc, (gk - gc) / W, 0], { zoc: 1, shy: u.type === 'trans' }); }      // v0.29: 적 부대 옆을 피하고, 수송대는 남의 성 둘레도 피한다""")
# 수송의 어림: 그 길이 남의 성 둘레를 지나는지도 알려 준다(near = 그 거점, 없으면 -1)
c.rep("""    var t = here ? 0 : marchTurns(fu, path), sc = t * 1000 + path.length;
    if (!out || sc < out.sc) out = { spot: sp[i], turns: t, goal: gk, sc: sc };""",
      """    var t = here ? 0 : marchTurns(fu, path), nb0 = here ? null : pathNear(b.owner, path), sc = t * 1000 + path.length + (nb0 ? 100000 : 0);      // v0.29: 남의 성 둘레를 지나지 않는 쪽이 먼저
    if (!out || sc < out.sc) out = { spot: sp[i], turns: t, goal: gk, sc: sc, near: nb0 ? nb0.id : -1 };""")

# ---- 15. 길을 막는 적과 싸운다: 공격 명령을 받은 부대가 대상에 닿지 못했을 때 ----
#   (11-26 21:26) "성을 공격하는 걸로 위임해도 가는 동안에 다른 군대가 막으면 알아서 싸워야한다"
c.rep("""/* 한 부대의 공격 명령을 한 번 수행한다: 다가가고, 닿으면 친다.""",
      """/* v0.29 길을 막는 적: 공격 명령의 대상에 닿지 못했을 때 칠 적 부대.
   막혔다고 보는 때: 갈 길(앞으로 여덟 칸)에 다른 세력의 부대가 서 있거나, 적 부대 바로 옆에 서 있어 더 나아가지 못한다(ZOC). 멀어서 못 닿은 것뿐이면 아무도 치지 않는다.
   고르는 법: 사거리 안의 적 가운데 길 위에 선 것이 먼저, 그다음 바로 옆의 것 — 여럿이면 병력이 적은 쪽. 협정을 맺은 세력은 치지 않는다.
   무리한 싸움은 걸지 않는다(aimReckless) — 받을 피해가 내 병력의 1/3 이상이거나, 줄 피해의 두 배를 넘으면서 내 병력의 2할을 넘을 때(그런 싸움은 직접 명령한다). */
var AIM_RISK = { lose: 1 / 3, trade: 2, tradeLose: 0.2 };
function aimReckless(u, d) { var N = attackExpect(u, d); return N.recv >= u.troops * AIM_RISK.lose || (N.recv > N.dealt * AIM_RISK.trade && N.recv > u.troops * AIM_RISK.tradeLose); }
function aimBlocker(u) {
  var rg = uRange(u), path = u.dest >= 0 ? marchPath(u, u.dest) : null, onPath = {}, blocked = false, i, best = null, bs = 0;
  if (path) for (i = 0; i < Math.min(path.length, 8); i++) { onPath[path[i]] = 1; var pu = UAT[path[i]]; if (pu && pu.f !== u.f) blocked = true; }
  if (!blocked && !(!uHas(u, '비장') && enemyAdjacent(u.f, u.c, u.r))) return null;
  for (i = 0; i < G.units.length; i++) {
    var d = G.units[i]; if (d.f === u.f || pactOn(u.f, d.f)) continue;
    var dist = hdist(u.c, u.r, d.c, d.r); if (dist < 1 || dist > rg) continue;
    var on = onPath[K(d.c, d.r)] ? 1 : 0; if (!on && dist > 1) continue;
    if (aimReckless(u, d)) continue;
    var sc = on * 1000000 + 500000 - d.troops;
    if (best === null || sc > bs) { best = d; bs = sc; }
  }
  return best;
}
/* 한 부대의 공격 명령을 한 번 수행한다: 다가가고, 닿으면 친다.""")
c.rep("""  if (!aimInRange(u, t) || u.done) return out;
  if (t.kind === 'base') { if (justOut(u)) return out;""",
      """  if (!aimInRange(u, t)) {                                 // v0.29(15): 닿지 못했다 — 길을 막는 적이 있으면 그 부대를 친다(명령은 남는다. 뚫리면 다음 턴에 다시 대상으로 간다)
    var bl = (!u.done && !u.status) ? aimBlocker(u) : null;
    if (bl) {
      var bs0 = bestStrike(u, bl), tg0 = { kind: 'unit', u: bl, c: bl.c, r: bl.r }, bn = uName(bl);
      logMsg(me + ' — 길을 막는 ' + josa(bn, '을를') + ' 침', u.c, u.r, u.f, 1);
      out.res = bs0.tac ? unitTactic(u, bs0.tac, tg0) : unitAttack(u, tg0); out.blocker = bn;
    }
    return out;
  }
  if (u.done) return out;
  if (t.kind === 'base') { if (justOut(u)) return out;""")
# 군단의 한 줄 보고: 남의 성 옆을 지나야 해서 미룬 수송
c.rep("""    else if (e.k === 'act') d.fights++;
    else if (e.k === 'siege') d.sieges++;
  }""",
      """    else if (e.k === 'act') d.fights++;
    else if (e.k === 'siege') d.sieges++;
    else if (e.k === 'shy') shyAt = G.bases[e.n] ? G.bases[e.n].n : '남의 성';
  }
  if (shyAt) out.push('수송 미룸 — ' + shyAt + ' 옆을 지나야 합니다');      // v0.29(57)""")
c.rep("""sup = 0, supN = 0, moved = 0, i;
  for (i = 0; i < J.length; i++) {
    var e = J[i];
    if (e.k === 'draft') d.draft += e.n;""",
      """sup = 0, supN = 0, moved = 0, shyAt = '', i;
  for (i = 0; i < J.length; i++) {
    var e = J[i];
    if (e.k === 'draft') d.draft += e.n;""")
c.save()

a = F('src/ai.js')
# ---- 42. 불 속의 적: 불난 칸에 서 있으면 빠져나오고, 비킬 데가 없으면 불을 끈다 ----
#   (11-28 16:39) "그리고 적들이 불길 속에 있어도 빠져나오려고 하지 않는다? 소화를 하거나 하지도 않고"
#   0.28 까지: 불난 칸에 '새로 서지' 않을 뿐이었다 — 이미 불 속에 선 부대는 그 자리에서 칠 적이 있으면 치고, 갈 길이 막히면 그대로 서서 탔다. 소화는 쓰지 않았다.
a.rep("""function aiUnitAct(u) {""",
      """var AI_FIRE_STAY = 350, AI_TRANS_PATH = { zoc: 1, shy: 1 };      // v0.29: 불난 칸에 머물러 치는 수의 감점 · 수송대의 길(적 부대 옆과 남의 성 둘레를 피한다)
/* v0.29(42) 불난 칸에 선 부대: 불 밖의 가장 가까운 칸으로 비키고, 비킬 데가 없으면 불을 끈다(소화 — 기력 10). 한 일이 있으면 true */
function aiOutOfFire(u, rc) {
  if (!alive(u) || u.done || u.status || !G.fires[K(u.c, u.r)] || uHas(u, '화신')) return false;
  var eb = -1, ec = 1e9, k;
  for (k in rc.stop) { k = +k; if (BAT[k] !== undefined || G.fires[k]) continue; if (rc.cost[k] < ec) { ec = rc.cost[k]; eb = k; } }
  if (eb >= 0) { var c = eb % W, mv = unitMove(u, c, (eb - c) / W, rc); if (mv && mv.ok) { if (alive(u) && !u.done) unitWait(u); return true; } }
  if (alive(u) && !u.done && u.morale >= PLOYS[3].cost) { var dz = unitPloy(u, PLOYS[3], { c: u.c, r: u.r }); if (dz && dz.ok) { jot('act', null, 0, 'ploy'); return true; } }
  return false;
}
function aiUnitAct(u) {""")
a.rep("""  var stops = [K(u.c, u.r)];
  for (k in rc.stop) { k = +k; if (BAT[k] === undefined && !G.fires[k]) stops.push(k); }""",
      """  var stops = [K(u.c, u.r)];
  for (k in rc.stop) { k = +k; if (BAT[k] === undefined && !G.fires[k]) stops.push(k); }
  var onFire = !!G.fires[K(u.c, u.r)] && !uHas(u, '화신');      // v0.29(42): 지금 불 속에 서 있다""")
a.rep("""        if (terr(c, r) === 'w') v -= 200;
        if (T && mode === 'attack') v -= hdist(c, r, T.c, T.r) * 4;""",
      """        if (terr(c, r) === 'w') v -= 200;
        if (onFire && s === 0) v -= AI_FIRE_STAY;                                           // v0.29(42): 불 속에 머물러 치는 것은 웬만하면 하지 않는다
        if (T && mode === 'attack') v -= hdist(c, r, T.c, T.r) * 4;""")
a.rep("""        var vb = 260 + durDmgUB(u) * 0.5 + (terr(c, r) === 'w' ? -150 : 0) + (db > 1 ? 60 : 0);""",
      """        var vb = 260 + durDmgUB(u) * 0.5 + (terr(c, r) === 'w' ? -150 : 0) + (db > 1 ? 60 : 0) - (onFire && s === 0 ? AI_FIRE_STAY : 0);""")
a.rep("""  var path = longPath(u, goalFn, 0, hint);
  if (!path) { ai.stuck = (ai.stuck || 0) + 1; if (ai.stuck > 3 && mode === 'attack') ai.mode = 'return'; unitWait(u); return; }""",
      """  var path = longPath(u, goalFn, 0, hint, u.type === 'trans' ? AI_TRANS_PATH : null);      // v0.29(57): 수송대는 남의 성 둘레를 피해 간다
  if (!path) { if (onFire && aiOutOfFire(u, rc)) return; ai.stuck = (ai.stuck || 0) + 1; if (ai.stuck > 3 && mode === 'attack') ai.mode = 'return'; unitWait(u); return; }""")
a.rep("""    ai.stuck = 0;
  } else ai.stuck = (ai.stuck || 0) + 1;""",
      """    ai.stuck = 0;
  } else { if (onFire && aiOutOfFire(u, rc)) return; ai.stuck = (ai.stuck || 0) + 1; }      // v0.29(42): 갈 길로는 못 움직인다 — 불 밖으로 비키거나 끈다""")
# ---- 57. 군단의 수송: 길이 남의 성 둘레를 지나야 하면 보내지 않고 보고한다 ----
a.rep("""    if (troops < 100) continue;
    var res = cmdDeploy(b, { type: 'trans', ids: [idle[0].id],""",
      """    if (troops < 100) continue;
    var plan = transPlan(b, idle[0].id, K(dest.c, dest.r), true);                          // v0.29(57): 안전한 길이 없으면 미루고 보고한다
    if (plan && plan.near >= 0) { jot('shy', b, plan.near); continue; }
    var res = cmdDeploy(b, { type: 'trans', ids: [idle[0].id],""")
a.save()
print('s2_rules ok')
