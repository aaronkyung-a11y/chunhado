# -*- coding: utf-8 -*-
"""v0.41(83) 군사의 조언: 지력 90 이상이면 거점 하나의 일을 넘어 형세 · 앞일 · 여러 수를 말한다.
   (12-14 18:26) "군사의 조언이 자력이 높을 수록 좀 더 고차원적인 이야기를 하면 좋겠는데" → (18:49) "d"
   threat 적의 다음 과녁(AI 가 실제로 쓰는 셈 aiPlanOf 를 읽는다 — 적중률만큼 맞는다. 95 이상이면 규모까지) · famine 병량이 바닥날 날 · grand 누구와 손잡고 누구를 칠까
   plan 지금은 못 치는 성을 치기까지의 순서 · shift 후방에 노는 병력 · tech 주력 병과에 맞는 연구 · 겨울의 출진은 strike 의 말에 덧붙인다"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js'); c = F('src/core.js'); a = F('src/ai.js'); u = F('src/ui_panels.js')
d.rep("urgent: 70, poachMin: 20 };", "urgent: 70, poachMin: 20, deep: 90, sharp: 95 };      // deep(v0.41 — 83): 이 지력부터 형세 · 앞일 · 여러 수를 말한다 · sharp: 적의 규모까지 짚는다\n//")

c.rep("function techHas(f, id) {", "function techSeen(f) { var F = G.factions[f]; return F && F.tech ? F.tech : { done: {}, cur: null }; }      // v0.41: 보기만 한다(판에 빈 칸을 만들지 않는다 — 조언이나 창이 판을 바꾸면 저장한 것과 달라진다)\nfunction techHas(f, id) {")
c.rep("  var t = techDef(id), T = techOf(f); if (!t) return '알 수 없는 연구입니다';", "  var t = techDef(id), T = techSeen(f); if (!t) return '알 수 없는 연구입니다';")
a.rep("function aiFacTroops(f) {", """/* v0.41(83) 세력 f 의 도시 b 가 다음에 어디를 칠 생각인가 — aiOffense 와 같은 셈(주사위는 굴리지 않고, 아무것도 바꾸지 않는다). 군사의 '앞일'이 읽는다 → { T, need, avail } 또는 null */
function aiPlanOf(f, b) {
  if (b.troops < 3000 || b.morale < 55 || (b.ai && (b.ai.cool || 0) > G.turn) || enemyUnitsNear(f, b.c, b.r, 5).length) return null;
  var os = baseOfficers(b), hasLord = os.some(isLord), avail = b.troops - Math.max(hasLord ? 4000 : 2500, Math.round(b.troops * 0.25)), best = null, bs = -1e9;
  if (!os.some(function (o) { return !isLord(o) && !jobOf(o); })) return null;
  aiTargets(f, b).forEach(function (x) {
    var T = x.T; if (T.owner < 0 || !aiMayStrike(f, T.owner)) return;
    var def = T.troops; enemyUnitsNear(f, T.c, T.r, 3).forEach(function (e) { if (e.f === T.owner) def += e.troops; });
    var need = aiNeed(f, T, def, aiNeedMul(f, T.owner)), sc = 50 - def / 400 - x.len * 0.5 + (T.kind === 'city' ? 15 : 0) + (T.sz === 'L' ? 8 : 0);
    if (dipAimOf(f) === T.owner) { sc += DIP_K.aimScore; need *= DIP_K.aimNeed; }
    if (avail < need * 0.75) return;                                   // 아직 멀었다
    if (sc > bs) { bs = sc; best = { T: T, need: Math.round(need), avail: avail }; }
  });
  return best;
}
/* 우리를 노리는 도시들 → [{ f, from, T, need, avail }](칠 준비가 된 것부터) */
function aiForesee(me) {
  var out = [];
  G.bases.forEach(function (b) { if (b.kind !== 'city' || b.owner < 0 || b.owner === me || pactOn(b.owner, me)) return; var p = aiPlanOf(b.owner, b); if (p && p.T.owner === me) out.push({ f: b.owner, from: b.id, T: p.T.id, need: p.need, avail: p.avail }); });
  return out.sort(function (x, y) { return y.avail / y.need - x.avail / x.need || x.from - y.from; });
}
function aiFacTroops(f) {""")

c.rep("  var seenNb = {};                                                       // 같은 이웃 거점", """  if (f === G.player && !G.aiOnly) counselDeep(f).forEach(function (x) { out.push(x); });      // v0.41(83)
  var seenNb = {};                                                       // 같은 이웃 거점""")
c.rep("function counselRaw(f) {", """/* v0.41(83) 형세 · 앞일 · 여러 수. 지력이 COUNSEL.deep 에 못 미치는 군사는 말하지 않는다(counsel 이 거른다) */
function foodOutTurn(b) {                                               // 이대로면 몇 턴 뒤에 병량이 바닥나는가(36턴 안에 바닥나지 않으면 −1): 턴마다 먹고, 분기마다 들어온다
  var need = Math.ceil(b.troops / 60), fd = b.food, x = G.xun, m = G.month, inc = foodIncome(b), t;
  for (t = 1; t <= 36; t++) { fd -= need; if (fd < 0) return t; if (++x > 2) { x = 0; if (++m > 12) m = 1; if (m === 1 || m === 4 || m === 7 || m === 10) fd += inc; } }
  return -1;
}
var CDEEP = { k: '', v: [] };
function counselDeep(f) {                                               // 같은 턴에 병력 · 물자가 그대로면 앞서 헤아린 것을 돌려준다(STATUS 창을 그릴 때마다 묻는다)
  var k = [G.seed0, G.turn, f, G.factions[f].ap, G.units.length], t = 0; G.bases.forEach(function (b) { t += b.troops * 3 + b.gold + b.food + (b.owner + 2) * 7919 * (b.id + 1); }); k = k.concat(t, JSON.stringify(G.dip ? G.dip.pact : 0)).join('|');
  if (CDEEP.k !== k) { CDEEP.v = counselDeep0(f); CDEEP.k = k; }
  return CDEEP.v.map(function (c) { var x = {}, q; for (q in c.x) x[q] = c.x[q]; return { kind: c.kind, b: c.b, w: c.w, d: c.d, deep: 1, x: x }; });
}
function counselDeep0(f) {
  var out = [], F = G.factions[f], bs = directBases(f), all = facBases(f), i;
  if (!bs.length) return out;
  function add(kind, b, w, x) { out.push({ kind: kind, b: b.id, w: w, d: COUNSEL.deep, x: x, deep: 1 }); }
  // 앞일 1: 누가 어디를 노리는가
  var fs = typeof aiForesee === 'function' ? aiForesee(f).filter(function (x) { return !enemyUnitsNear(f, G.bases[x.T].c, G.bases[x.T].r, 4).length; }) : [];
  if (fs.length) { var t0 = fs[0], same = fs.filter(function (x) { return x.T === t0.T; }); add('threat', G.bases[t0.T], 69, { f: t0.f, from: t0.from, T: t0.T, avail: same.filter(function (x) { return x.f === t0.f; }).reduce(function (s, x) { return s + x.avail; }, 0), ready: t0.avail >= t0.need, mine: G.bases[t0.T].troops }); }
  // 앞일 2: 병량이 바닥날 날(코앞의 것은 buyfood 가 말한다)
  var fm = null; bs.forEach(function (b) { if (b.kind !== 'city' || cityFoodTurns(b) < 9) return; var t = foodOutTurn(b); if (t > 0 && (!fm || t < fm.t)) fm = { b: b, t: t }; });
  if (fm) { var src = null; all.forEach(function (q) { if (q.id === fm.b.id || q.kind !== 'city') return; var spare = q.food - Math.ceil(q.troops / 60) * 27; if (spare >= 5000 && (!src || hdist(q.c, q.r, fm.b.c, fm.b.r) < hdist(src.c, src.r, fm.b.c, fm.b.r))) src = q; }); add('famine', fm.b, 66, { t: fm.t, src: src ? src.id : -1 }); }
  // 형세: 길로 맞닿은 세력들
  var nbF = {}; all.forEach(function (b) { ADJ[b.id].forEach(function (e) { var q = G.bases[e.to]; if (q.owner < 0 || q.owner === f) return; var N = nbF[q.owner] || (nbF[q.owner] = { f: q.owner, soft: null, at: b }); if (q.kind === 'city' && (!N.soft || q.troops < N.soft.troops)) { N.soft = q; N.at = b; } }); });
  function power(k) { var t = 0; G.bases.forEach(function (b) { if (b.owner === k) t += b.troops; }); G.units.forEach(function (x) { if (x.f === k) t += x.troops; }); return t; }
  var L = Object.keys(nbF).map(function (k) { var N = nbF[k]; N.pw = power(N.f); N.pact = pactOn(f, N.f); return N; }).sort(function (x, y) { return y.pw - x.pw; }), mine = power(f), big = null, prey = null;
  L.forEach(function (N) { if (!N.pact && !big && N.pw > mine * 1.1) big = N; });
  L.slice().reverse().forEach(function (N) { if (!N.pact && !prey && N.soft && N !== big && N.pw < mine * 0.8) prey = N; });
  if (big && prey && !dipCan(f, big.f, 'truce')) add('grand', bs[0], 64, { big: big.f, bigPw: big.pw, prey: prey.f, at: prey.soft.id, def: prey.soft.troops, mine: mine });
  else if (prey && !big && L.length >= 2) add('grand', prey.at, 56, { big: -1, prey: prey.f, at: prey.soft.id, def: prey.soft.troops, mine: mine });
  // 여러 수: 지금은 못 치는 가장 약한 이웃 성
  var pl = null; bs.forEach(function (b) {
    if (b.kind !== 'city' || b.troops < 4000) return;
    ADJ[b.id].forEach(function (e) { var T = G.bases[e.to]; if (T.kind !== 'city' || T.owner < 0 || T.owner === f || pactOn(f, T.owner) || (big && T.owner === big.f) || peaceWouldBreak(T.owner)) return;
      var need = Math.round(T.troops * 1.5 + 2000), gap = need - b.troops; if (gap <= 0 || gap > 12000) return; if (!pl || gap < pl.gap) pl = { b: b, T: T, gap: gap, need: need }; });
  });
  if (pl && !out.some(function (o) { return o.kind === 'grand' && o.x.big >= 0 && o.x.at === pl.T.id; })) { out = out.filter(function (o) { return !(o.kind === 'grand' && o.x.at === pl.T.id); }); add('plan', pl.b, 58, { nb: undefined, T: pl.T.id, gap: Math.ceil(pl.gap / 100) * 100, def: pl.T.troops, ram: pl.b.w.ram < 1, mor: pl.b.morale < 80, winter: G.month >= 10 || G.month <= 1 }); }      // 형세의 말과 어긋나지 않게: 같은 성을 두고 '치십시오'와 '때가 아닙니다'를 함께 말하지 않는다
  // 후방에 노는 병력
  var rear = null, front = null; bs.forEach(function (b) { var th = nbrThreat(b); if (!th && b.kind === 'city' && b.troops >= 8000 && (!rear || b.troops > rear.troops)) rear = b; if (th && b.troops < th.troops * 0.8 && (!front || th.troops - b.troops > front.g)) front = { b: b, g: th.troops - b.troops, th: th }; });
  if (rear && front) add('shift', rear, 60, { to: front.b.id, n: rear.troops - 3000, nb: undefined, foe: front.th.nb, foeN: front.th.troops, has: front.b.troops });
  // 주력에 맞는 연구
  if (!techSeen(f).cur) {
    var w = { spear: 0, halberd: 0, bow: 0, cav: 0 }; all.forEach(function (b) { w.spear += b.w.spear; w.halberd += b.w.halberd; w.bow += b.w.bow; w.cav += b.w.horse * 1.2; }); facUnits(f).forEach(function (x) { if (w[x.type] !== undefined) w[x.type] += x.troops; });
    var ty = Object.keys(w).sort(function (x, y) { return w[y] - w[x]; }), got = null;
    ty.slice(0, 2).forEach(function (k) { if (got) return; TECHS.forEach(function (t) { if (got || t.type !== k) return; bs.forEach(function (b) { if (!got && b.gold >= t.gold && !techErr(f, t.id, b)) got = { t: t, b: b, k: k, n: w[k] }; }); }); });
    if (got) add('tech', got.b, 47, { id: got.t.id, type: got.k, n: Math.round(got.n) });
  }
  return out;
}
function counselRaw(f) {""")
c.rep("      if (c.d > A.int && omenRoll('adv|see|' + key, true) < (c.d - A.int) * COUNSEL.seeK) return;      // 놓쳤다\n", """      if (c.deep && A.int < COUNSEL.deep) return;                        // v0.41(83): 형세 · 앞일은 지력 90 부터
      if (c.kind === 'threat') {                                         // 적의 속내: 적중률만큼 맞히고, 아니면 그 세력과 맞닿은 다른 곳을 짚는다
        if (omenRoll('adv|fore' + c.x.f, true) >= acc0) { var alt = facBases(f).filter(function (q) { return q.id !== c.x.T && ADJ[q.id].some(function (e) { return G.bases[e.to].owner === c.x.f; }); })[0]; if (!alt) return; c.x.T = alt.id; c.x.mine = alt.troops; c.b = alt.id; b = alt; key = 'threat:' + alt.id; }
        c.x.sharp = A.int >= COUNSEL.sharp;
      }
      if (c.d > A.int && omenRoll('adv|see|' + key, true) < (c.d - A.int) * COUNSEL.seeK) return;      // 놓쳤다
""")
c.rep("  if (!A) { if (c.d > 40) return;", "  if (!A) { if (c.d > 40) return;") if "  if (!A) { if (c.d > 40) return;" in c.s else None

u.rep("""+ (x.brk ? ' 다만 먼저 치면 그 세력과의 보호가 풀립니다.' : '');
  }
""", """+ (x.brk ? ' 다만 먼저 치면 그 세력과의 보호가 풀립니다.' : '') + (L === 2 && wxOn() && (G.month === 12 || G.month <= 2) && facAdv(b.owner) && facAdv(b.owner).int >= COUNSEL.deep ? ' 다만 눈길에 행군이 느립니다. 3월을 기다리시는 편이 낫습니다.' : '');
  } else if (c.kind === 'threat') {                                  // v0.41(83) — 지력 90 부터의 말
    var T1 = G.bases[x.T], F1 = G.bases[x.from]; go = ['base', T1.id, T1.kind === 'city' ? 'home' : 'mil']; tip = facName(x.f) + '군이 노림';
    say = F1.n + '의 ' + facName(x.f) + '군이 ' + josa(T1.n, '을를') + ' 노리고 있습니다. ' + (x.sharp ? (x.ready ? '머지않아 ' : '병력을 채우는 대로 ') + fmtK(x.avail) + '까지 낼 것입니다. ' + T1.n + '의 병력은 ' + fmtK(x.mine) + '입니다 — ' : '') + '미리 병력을 채우고 길목에 망루를 세워 두십시오.';
  } else if (c.kind === 'famine') {
    var S1 = x.src >= 0 ? G.bases[x.src] : null; go = S1 ? ['base', S1.id, 'mil'] : ['base', b.id, 'fac']; tip = '병량 ' + days(x.t) + ' 뒤 바닥';
    say = '이대로면 ' + b.n + '의 병량이 ' + days(x.t) + ' 뒤에 바닥납니다. ' + (S1 ? S1.n + '의 남는 병량을 수송대로 실어 오시고, ' : '') + '농장을 늘리거나 병력을 나누어 두십시오.';
  } else if (c.kind === 'grand') {
    var A1 = G.bases[x.at]; go = x.big >= 0 ? ['dipfac', b.id, x.big] : ['base', b.id, 'mil']; tip = x.big >= 0 ? facName(x.big) + '군과 화친 · ' + facName(x.prey) + '군부터' : facName(x.prey) + '군부터';
    say = x.big >= 0 ? '사방을 한꺼번에 상대할 수는 없습니다. 병력 ' + fmtK(x.bigPw) + '의 ' + facName(x.big) + '군과는 먼저 화친하고, 그사이 ' + facName(x.prey) + '군을 치십시오. ' + A1.n + '의 수비가 ' + fmtK(x.def) + '로 가장 얇습니다.'
      : '이웃 가운데 ' + facName(x.prey) + '군이 가장 약합니다. 여러 곳에 힘을 나누지 말고 ' + A1.n + '(수비 ' + fmtK(x.def) + ')부터 치십시오.';
  } else if (c.kind === 'plan') {
    var T2 = G.bases[x.T], st = ['병력을 ' + fmtK(x.gap) + ' 더 모으고']; if (x.ram) st.push('충차를 마련하고'); if (x.mor) st.push('훈련으로 기력을 끌어올린 뒤');
    go = ['base', b.id, 'home']; tip = T2.n + '까지 병력 ' + fmtK(x.gap) + ' 모자람';
    say = T2.n + '(' + facName(T2.owner) + '군 · 수비 ' + fmtK(x.def) + ')은 지금 칠 때가 아닙니다. 먼저 ' + st.join(', ') + (x.mor ? ' ' : ', ') + (x.winter && wxOn() ? '눈이 녹는 3월에 ' : '') + b.n + '에서 나서십시오.';
  } else if (c.kind === 'shift') {
    var T3 = G.bases[x.to]; go = ['base', b.id, 'mil']; tip = '후방 병력 → ' + T3.n;
    say = b.n + '에는 맞닿은 적이 없는데 병력 ' + fmtK(b.troops) + '이 놀고 있습니다. ' + G.bases[x.foe].n + '의 ' + fmtK(x.foeN) + josa(fmtK(x.foeN), '을를').slice(fmtK(x.foeN).length) + ' 마주한 ' + T3.n + '(' + fmtK(x.has) + ')에 ' + fmtK(x.n) + '까지 옮기십시오.';
  } else if (c.kind === 'tech') {
    var TT = techDef(x.id); go = ['base', b.id, 'home']; tip = TT.n + ' 연구';
    say = '우리 군의 주력은 ' + UNIT_TYPES[x.type].name + '입니다. ' + b.n + '에서 ' + josa(TT.n, '을를') + ' 연구해 두면 — ' + TT.desc + '.';
  }
""")
u.rep("  else if (g[0] === 'dip') flowDipOffer(g[1], g[2]);", "  else if (g[0] === 'dip') flowDipOffer(g[1], g[2]);\n  else if (g[0] === 'dipfac') { gotoBase(G.bases[g[1]], 'home'); flowDipFac(G.bases[g[1]], g[2]); }      // v0.41(83)")
for x in (d, c, a, u): x.save()
print('s7 ok')
