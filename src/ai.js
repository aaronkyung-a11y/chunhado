/* ===== 천하도 — AI ===== */
/* 군단(v0.10): 군단의 차례를 돌리는 동안만 그 군단(그 밖에는 null = 세력 전체). 아래 판단들이 이 값으로 볼 거점·부대를 좁힌다 */
var AISCOPE = null;
function aiBases(f) { var bs = facBases(f); return AISCOPE ? bs.filter(function (b) { return b.corps === AISCOPE.id; }) : bs; }
function aiCities(f) { var cs = facCities(f); return AISCOPE ? cs.filter(function (b) { return b.corps === AISCOPE.id; }) : cs; }
/* 부대가 돌아갈 곳: 군단의 부대는 제 군단의 거점으로(없으면 아무 내 거점) */
function aiNearBase(u) {
  if (u.corps) {
    var best = null, bd = 1e9;
    for (var i = 0; i < G.bases.length; i++) { var b = G.bases[i]; if (b.owner !== u.f || b.corps !== u.corps) continue; var d = hdist(u.c, u.r, b.c, b.r) + (b.kind === 'gate' ? 3 : 0); if (d < bd) { bd = d; best = b; } }
    if (best) return best;
  }
  return nearestOwnBase(u.f, u.c, u.r);
}
function estUU(a, d, mult, ranged) {
  var x = 620 * Math.pow(uAtk(a) / Math.max(10, uDef(d)), 0.9) * troopFactor(a.troops) * mult;
  x *= typeMul(a, d, ranged) * navMul(a, d, ranged);                   // v0.45: 배와 배 · 배와 뭍
  var td = terr(d.c, d.r);
  if (td === 'f' || td === 'h') x *= 0.85;
  if (d.status === 'confuse') x *= 1.25;
  if (rlFace(a, d)) x *= REL_K.rage;
  return x;
}
function enemyUnitsNear(f, c, r, rad) {
  var out = [];
  for (var i = 0; i < G.units.length; i++) { var u = G.units[i]; if (u.f !== f && hdist(c, r, u.c, u.r) <= rad && !pactOn(f, u.f)) out.push(u); }      // v0.14: 협정을 맺은 세력의 부대는 적으로 세지 않는다
  return out;
}
function aiMilScore(o) { return o.war * 0.55 + o.ldr * 0.45; }

function aiChooseType(b, leader, want) {
  var best = 'sword', bs = -1, types = ['spear', 'halberd', 'bow', 'cav'];
  for (var i = 0; i < types.length; i++) {
    var t = types[i], wp = UNIT_TYPES[t].weapon, stock = b.w[wp];
    if (stock < Math.min(want, 1500)) continue;
    var s = APT_RANK[leader.apt.charAt(APT_IDX[t])] * 10 + (t === 'cav' ? 3 : t === 'spear' ? 2 : 1) + Math.min(1, stock / want) * 6;
    if (s > bs) { bs = s; best = t; }
  }
  return best;
}
/* v0.45: 가는 길에 물이 NAVY_K.aiRoute 칸 넘게 있고 성에 배가 있으면 태운다(누선 먼저 — 수군 적성이 D 면 태우지 않는다) */
function aiShip(b, type, leader, toward) {
  if (!toward || !(shipN(b, 's2') || shipN(b, 's3')) || navApt(leader) === 'D') return undefined;
  var sp = deploySpot(b, toward), gk = K(toward.c, toward.r); if (!sp) return undefined;
  var tmp = { id: -1, f: b.owner, c: sp[0], r: sp[1], type: type, off: [leader.id], troops: 1000, done: false, mp: 0 }, path = longPath(tmp, function (k) { return k === gk; }, 3000, [toward.c, toward.r, 0]), n = 0;
  if (path) path.forEach(function (k) { if (WTR[k]) n++; });
  if (n < NAVY_K.aiRoute) return undefined;
  return shipN(b, 's2') && (n >= NAVY_K.aiFar || !shipN(b, 's3')) ? 's2' : 's3';                   // 먼 뱃길은 빠른 몽충, 가까운 싸움은 누선
}
/* 배를 갖춰 둘 도시인가: 나루가 있고, 같은 물에 닿은 다른 세력의 나루 도시가 이웃에 있다 */
function aiNaval(f, b) { return isPort(b) && ADJ[b.id].some(function (e) { var x = G.bases[e.to]; return x.owner >= 0 && x.owner !== f && sameWater(b, x) && !pactOn(f, x.owner); }); }
function aiDeploy(b, leader, subs, troops, turns, ai, toward, forceType) {
  var type = forceType || aiChooseType(b, leader, troops);
  var wp = UNIT_TYPES[type].weapon;
  troops = Math.min(troops, cmdCap(leader), b.troops);
  if (wp && wp !== 'ram') troops = Math.min(troops, b.w[wp]);
  troops = Math.floor(troops / 100) * 100;
  if (troops < 500) return null;
  var food = Math.min(foodPer({ off: [leader.id].concat(subs.map(function (o) { return o.id; })) }, troops) * turns, Math.floor(b.food * 0.6));      // v0.41: 절량이면 절반만 싣는다
  var wg = 0;                                                        // v0.38(54): 싸우러 나가는 AI 부대는 군자금을 싣는다(내 군단 · 수송대는 아니다) — 성의 금이 넉넉할 때만
  if (!AISCOPE && type !== 'trans' && ai && (ai.mode === 'attack' || ai.mode === 'defend')) for (var gi = 0; gi < AI_WAR.gold.length; gi++) if (b.gold - AI_WAR.gold[gi][1] >= AI_WAR.gold[gi][0]) { wg = AI_WAR.gold[gi][1]; break; }
  var res = cmdDeploy(b, { type: type, ids: [leader.id].concat(subs.map(function (o) { return o.id; })), troops: troops, food: food, gold: wg, toward: toward, ship: type === 'trans' ? undefined : aiShip(b, type, leader, toward) });
  if (!res.ok) return null;
  res.unit.ai = ai;
  if (AISCOPE) { res.unit.corps = AISCOPE.id; if (type !== 'trans') res.unit.morale = Math.min(100, res.unit.morale + corpsLeadMor(corpsLead(AISCOPE))); }      // v0.30: 군단장의 통솔
  return res.unit;
}

/* ---------- 부대 행동 ---------- */
var CORPS_DO = { order: 75, morale: 85, search: 2, searchAp: 45 };      // v0.29(43) 군단의 내정: 치안이 이보다 낮으면 순찰 · 사기가 이보다 낮으면 훈련 · 한 도시에서 한 턴에 보내는 탐색의 수 · 탐색을 보낼 만한 행동력
var AI_FIRE_STAY = 350, AI_TRANS_PATH = { zoc: 1, shy: 1 };      // v0.29: 불난 칸에 머물러 치는 수의 감점 · 수송대의 길(적 부대 옆과 남의 성 둘레를 피한다)
/* ---------- v0.38(54) AI 의 진 · 망루 ---------- */
function aiWorkNote(u, res, kind) {                                  // 내 부대 · 거점의 가까이(여섯 칸)에서 벌어졌으면 기록에 적고 화면으로 보여 준다
  if (G.aiOnly || G.player < 0) return;
  var near = false, c = res.c, r = res.r, i;
  for (i = 0; i < G.units.length && !near; i++) if (G.units[i].f === G.player && hdist(G.units[i].c, G.units[i].r, c, r) <= 6) near = true;
  for (i = 0; i < G.bases.length && !near; i++) if (G.bases[i].owner === G.player && hdist(G.bases[i].c, G.bases[i].r, c, r) <= 6) near = true;
  if (!near) return;
  logMsg(facName(u.f) + ' ' + uLeader(u).n + '대 — ' + (kind === 'tower' ? (res.left ? '망루를 세우기 시작' : '망루를 세움') : (res.left ? '진을 치기 시작' : '진을 침')), c, r, G.player, 1);
  ev({ t: 'work', id: res.id, f: u.f, kind: kind, c: c, r: r, n: uLeader(u).n + '대', left: res.left || 0 });
}
/* v0.41: 성 가까이에는 진을 칠 수 없다(전에는 성을 치기 전에 그 앞에 진을 쳤다) — 성을 치는 부대는 싣고 온 군자금으로, 기력이 떨어지면 독려한다(행동을 쓰지 않는다) */
function aiCheerSiege(u) { if (AISCOPE || u.corps || u.morale >= AI_WAR.cheer || warErr(u, 'cheer')) return false; return !!cmdWar(u, 'cheer').ok; }
/* 내가 벌인 공사가 곁(한 칸)에 있으면 끝날 때까지 지킨다 — 떠나면 공사가 멈춘다. 적이 닿으면 싸우는 것이 먼저다(그 뒤에 부른다) */
function aiSiteStay(u) { if (AISCOPE || u.corps) return false; return worksOf(u.f).some(function (w) { return w.left > 0 && hdist(u.c, u.r, w.c, w.r) <= 1; }); }
/* 이번 턴에 칠 것이 없을 때: 적 부대가 가까이 있으면 망루를 세우고, 지키러 나간 부대는 적이 곁(두 칸)에 왔으면 진을 친다 */
function aiFieldWork(u, mode) {
  if (AISCOPE || u.corps || u.done || u.type === 'trans' || u.status || (mode !== 'attack' && mode !== 'defend')) return false;
  var gold = u.gold || 0, f = u.f, res;
  if (gold < WAR_K.camp) return false;
  var en = enemyUnitsNear(f, u.c, u.r, AI_WAR.towerNear); if (!en.length) return false;
  if (workNeed(u) > AI_WAR.siteMax + (mode === 'defend' ? 1 : 0)) return false;      // v0.41: 오래 걸리는 공사는 벌이지 않는다(지키는 부대는 한 턴 더 참는다)
  if (gold >= WAR_K.tower && !warErr(u, 'tower')) {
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
/* v0.29(42) 불난 칸에 선 부대: 불 밖의 가장 가까운 칸으로 비키고, 비킬 데가 없으면 불을 끈다(불 끄기 — 기력 10). 한 일이 있으면 true */
function aiOutOfFire(u, rc) {
  if (!alive(u) || u.done || u.status || !G.fires[K(u.c, u.r)] || uHas(u, '염제')) return false;
  var eb = -1, ec = 1e9, k;
  for (k in rc.stop) { k = +k; if (BAT[k] !== undefined || G.fires[k]) continue; if (rc.cost[k] < ec) { ec = rc.cost[k]; eb = k; } }
  if (eb >= 0) { var c = eb % W, mv = unitMove(u, c, (eb - c) / W, rc); if (mv && mv.ok) { if (alive(u) && !u.done) unitWait(u); return true; } }
  if (alive(u) && !u.done && u.morale >= PLOYS[3].cost) { var dz = unitPloy(u, PLOYS[3], { c: u.c, r: u.r }); if (dz && dz.ok) { jot('act', null, 0, 'ploy'); return true; } }
  return false;
}
function aiUnitAct(u) {
  if (!alive(u) || u.done) return;
  var f = u.f, ai = u.ai || (u.ai = { mode: 'return' });
  var T = (ai.target !== undefined && ai.target >= 0) ? G.bases[ai.target] : null;
  var mode = ai.mode;
  if (u.type === 'trans') mode = 'supply';
  if (mode === 'attack') { if (!T) mode = 'return'; else if (T.owner === f) mode = 'garrison'; else if (T.owner >= 0 && !aiMayStrike(f, T.owner)) ai.mode = mode = 'return'; }   // 아직 칠 수 없는 세력이 먼저 들어간 성: 그 앞에 눌러앉지 않고 돌아간다
  if (mode === 'defend') {
    var home = G.bases[ai.home];
    if (!home || home.owner !== f || enemyUnitsNear(f, home.c, home.r, 5).length === 0) mode = 'return';
  }
  var nbH = aiNearBase(u), tHome = nbH ? Math.ceil(hdist(u.c, u.r, nbH.c, nbH.r) / 4.5) + 1 : 2;
  var lowFood = u.food < foodPer(u) * tHome, weak = u.troops < Math.max(600, u.max * (u.corps ? 0.35 : 0.2));
  if ((lowFood || weak) && mode !== 'supply' && mode !== 'garrison') mode = 'return';

  var rc = unitReach(u), k, c, r, i;
  var stops = [K(u.c, u.r)];
  for (k in rc.stop) { k = +k; if (BAT[k] === undefined && !G.fires[k]) stops.push(k); }
  var onFire = !!G.fires[K(u.c, u.r)] && !uHas(u, '염제');      // v0.29(42): 지금 불 속에 서 있다

  // 1) 공격 기회
  var best = null, bv = 0, rg = uRange(u), uc0 = u.c, ur0 = u.r, wet0 = afloat(u);
  if (corpsHolds(u) && mode !== 'supply' && mode !== 'garrison') mode = 'return';      // v0.18: 싸우러 나가지 않는 군단의 부대 — 돌아간다
  if (mode !== 'supply' && !corpsHolds(u)) {
    var en = enemyUnitsNear(f, u.c, u.r, 9);
    var onlyHere = (mode === 'return');
    for (i = 0; i < en.length; i++) {
      var e = en[i];
      for (var s = 0; s < stops.length; s++) {
        if (onlyHere && s > 0) break;
        k = stops[s]; c = k % W; r = (k - c) / W;
        var d = hdist(c, r, e.c, e.r), wk = wet(c, r), rgk = rg;
        if (d < 1 || d > 2) continue;
        if (wk !== wet0) { u.c = c; u.r = r; rgk = uRange(u); }                             // v0.45: 배에 오르거나 내려서 칠 때는 그 자리의 힘으로 잰다
        var ranged = d > 1, dmg = 0, v = -1e9;
        if (d <= rgk) { dmg = estUU(u, e, 1.2, ranged); v = dmg + (dmg >= e.troops ? 600 : 0) + (e.type === 'trans' ? 300 : 0); if (!ranged && e.status !== 'confuse') v -= estUU(e, u, 0.55, false) * 0.6; }
        u.c = uc0; u.r = ur0;
        if (d > rgk) continue;
        if (rg > 1 && ranged) v += 80;
        if (wk && !afloat(e)) v -= 120;                                                     // v0.45: 뭍의 적을 치러 물에 들지는 않는다
        if (onFire && s === 0) v -= AI_FIRE_STAY;                                           // v0.29(42): 불 속에 머물러 치는 것은 웬만하면 하지 않는다
        if (T && mode === 'attack') v -= hdist(c, r, T.c, T.r) * 4;
        if (v > bv) { bv = v; best = { kind: 'unit', u: e, k: k }; }
      }
    }
    if (mode === 'attack' && T && T.owner >= 0 && T.owner !== f && aiMayStrike(f, T.owner)) {
      for (s = 0; s < stops.length; s++) {
        k = stops[s]; c = k % W; r = (k - c) / W;
        var db = hdist(c, r, T.c, T.r);
        if (db < 1 || db > (wet(c, r) === wet0 ? rg : (wet(c, r) ? Math.max(u.type === 'bow' ? 2 : 1, shipOf(u).range) : (u.type === 'bow' ? 2 : 1)))) continue;      // v0.45
        if (justOut(u)) continue;                                                          // 출진한 턴에는 거점을 칠 수 없다
        var vb = 260 + durDmgUB(u) * 0.5 + (wet(c, r) ? (u.ship === 's3' ? 0 : -150) : 0) + (db > 1 ? 60 : 0) - (onFire && s === 0 ? AI_FIRE_STAY : 0);
        if (T.troops < 800) vb += 500;
        if (u.corps) vb += clamp((4500 - T.troops) / 2, 0, 1500);                           // 군단: 수비가 얇아진 성은 들판의 적보다 먼저 친다
        if (vb > bv) { bv = vb; best = { kind: 'base', b: T, k: k }; }
      }
    }
    // 길을 막는 적 시설
    if (!best && mode === 'attack') {
      var ats = attackTargets(u);
      for (i = 0; i < ats.length; i++) if (ats[i].kind === 'fac' && aiMayStrike(f, ats[i].b.owner) && chance(15)) { best = { kind: 'fac', t: ats[i], k: K(u.c, u.r) }; bv = 1; break; }
    }
    if (!best) {                                                     // v0.35(43): 칠 부대 · 성이 없으면 닿는 남의 망루를 부순다(가만두면 차례마다 맞는다)
      var wts = attackTargets(u).filter(function (x) { return x.kind === 'work'; }).sort(function (x, y) { return x.w.hp - y.w.hp; });
      if (wts.length) { best = { kind: 'fac', t: wts[0], k: K(u.c, u.r) }; bv = 1; }
    }
  }
  if (best && bv > 0) {
    if (best.k !== K(u.c, u.r)) { c = best.k % W; r = (best.k - c) / W; var mv = unitMove(u, c, r, rc); if (!mv.ok || !alive(u)) return; }
    if (best.kind === 'base') {
      aiCheerSiege(u);                                                // v0.41
      var rb = unitAttack(u, { kind: 'base', b: best.b, c: best.b.c, r: best.b.r }); if (rb && rb.ok) jot('siege', best.b, rb.dmg || 0); return;
    }
    if (best.kind === 'fac') { unitAttack(u, best.t); return; }
    var tg = best.u;
    if (!alive(tg)) { unitWait(u); return; }
    var tgt = { kind: 'unit', u: tg, c: tg.c, r: tg.r };
    // v0.16: 일기토를 건다(주장의 무력이 높고 상대와 겨룰 만할 때)
    if (DUEL_K.aiAsk > 0 && aiWantsDuel(u, tg) && chance(DUEL_K.aiAsk) && aiChallenge(u, tg)) return;
    if (TALK_K.aiAsk > 0 && aiWantsTalk(u, tg) && chance(TALK_K.aiAsk) && aiDebate(u, tg)) return;      // v0.31: 설전을 건다(지력이 높고 상대보다 나을 때)
    // v0.30 새 계략: 곁의 아군이 혼란 · 허보에 걸렸으면 수습 / 숲 · 구릉에 서 있고 대상이 곁이면 매복 / 대상 곁에 제 편이 있으면 이간
    if (uInt(u) >= PLOY_K.aiInt && u.morale >= 30) {
      var nw = [[PLOYS[4], PLOY_K.aiCalm, { c: u.c, r: u.r }], [PLOYS[5], PLOY_K.aiAmbush, null], [PLOYS[6], PLOY_K.aiDiscord, null]];
      for (var ni = 0; ni < nw.length; ni++) {
        var npl = nw[ni][0], nts = ployTargets(u, npl), nt = nw[ni][2];
        if (!nts.length || u.morale < npl.cost + 15) continue;
        if (!nt) { for (i = 0; i < nts.length; i++) if (nts[i].u === tg) nt = nts[i]; }
        if (!nt || ployChance(u, npl, nt.u || null) < PLOY_K.aiMin || !chance(nw[ni][1])) continue;
        aiReport(u, unitPloy(u, npl, nt), nt.u || u); return;
      }
    }
    // 계략
    if (uInt(u) >= 78 && u.morale >= 30 && hdist(u.c, u.r, tg.c, tg.r) <= ployRange(u) && chance(30)) {
      var pl = (!tg.status && chance(50)) ? PLOYS[1] : PLOYS[0];
      var pts = ployTargets(u, pl), pt = null;
      for (i = 0; i < pts.length; i++) if (pts[i].u === tg) pt = pts[i];
      if (pt && pl.id === 'fire') { var hf = actHoldF(pt, pl); if (hf >= 0 && hf !== f && !aiMayStrike(f, hf)) pt = null; }   // 초반 보호: 남의 시설 위에는 불을 놓지 않는다
      if (pt && ployChance(u, pl, tg) >= 55) { aiReport(u, unitPloy(u, pl, pt), tg); return; }
    }
    // 전법
    var tl = tacticList(u), bt = null, bm = -9;
    for (i = 0; i < tl.length; i++) {
      if (u.morale < tl[i].cost) continue;
      var tt = tacticTargets(u, tl[i]), okT = false;
      for (var q = 0; q < tt.length; q++) if (tt[q].u === tg) okT = true;
      if (!okT) continue;
      // v0.9.1: 보통 공격과 견준 이득 = (기대 피해의 차이 − 받는 반격의 차이 × 0.6) ÷ 보통 공격의 피해. 반격의 무게 0.6 은 칠 상대를 고를 때와 같다.
      //         함께 맞는 적의 피해는 실제로 센다(v0.8~0.9: 주는 피해만 보고, 여럿을 치는 전법에는 어림으로 +0.2)
      var ex = tacticExpect(u, tg, tl[i]);
      var m = ((ex.dealt - ex.nDealt) - 0.6 * (ex.recv - ex.nRecv)) / Math.max(1, ex.nDealt);
      if (m > bm) { bm = m; bt = tl[i]; }
    }
    if (bt && bm >= 0.1 && chance(85)) { aiReport(u, unitTactic(u, bt, tgt), tg); return; }      // 보통 공격보다 나을 때만 쓴다(v0.7: 가장 센 전법을 75% 확률로 무조건)
    aiReport(u, unitAttack(u, tgt), tg);
    return;
  }

  if (!onFire && aiSiteStay(u)) { unitWait(u); return; }                // v0.41(67): 벌여 둔 공사를 지킨다
  // 2) 목표로 이동
  var goalFn = null, gb = null, hint = null;
  if (mode === 'attack') {
    if (T.owner === -1) { gb = T; }
    else { var tc = T.c, tr = T.r; goalFn = function (kk) { var cc = kk % W, rr = (kk - cc) / W; return BAT[kk] === undefined && hdist(cc, rr, tc, tr) <= rg; }; hint = [tc, tr, rg]; }
  } else if (mode === 'defend') {
    var hm = G.bases[ai.home], es = enemyUnitsNear(f, hm.c, hm.r, 5);
    if (es.length) { var ex = es[0]; goalFn = function (kk) { var cc = kk % W, rr = (kk - cc) / W; return BAT[kk] === undefined && hdist(cc, rr, ex.c, ex.r) <= 1; }; hint = [ex.c, ex.r, 1]; }
  }
  if (!goalFn && !gb) {
    if ((mode === 'garrison' || mode === 'supply') && T && T.owner === f) gb = T;
    else gb = aiNearBase(u);
    if (!gb) { unitWait(u); return; }
  }
  if (gb) { var gk = K(gb.c, gb.r); goalFn = function (kk) { return kk === gk; }; hint = [gb.c, gb.r, 0]; }
  var path = longPath(u, goalFn, 0, hint, u.type === 'trans' ? AI_TRANS_PATH : null);      // v0.29(57): 수송대는 남의 성 둘레를 피해 간다
  if (!path) { if (onFire && aiOutOfFire(u, rc)) return; ai.stuck = (ai.stuck || 0) + 1; if (ai.stuck > 3 && mode === 'attack') ai.mode = 'return'; unitWait(u); return; }
  var dest = -1;
  for (i = 0; i < path.length; i++) { k = path[i]; if (rc.stop[k] && (BAT[k] === undefined ? !G.fires[k] : i === path.length - 1)) dest = k; }      // v0.21: 지나가는 관문 칸에는 서지 않는다
  if (dest >= 0) {
    c = dest % W; r = (dest - c) / W;
    var res = unitMove(u, c, r, rc);
    if (!res.ok) { unitWait(u); return; }
    if (res.captured !== undefined || res.entered !== undefined) return;
    ai.stuck = 0;
  } else { if (onFire && aiOutOfFire(u, rc)) return; ai.stuck = (ai.stuck || 0) + 1; }      // v0.29(42): 갈 길로는 못 움직인다 — 불 밖으로 비키거나 끈다
  if (ai.stuck > 5 && mode === 'attack') ai.mode = 'return';
  if (alive(u) && aiFieldWork(u, mode)) return;                       // v0.38(54): 칠 것이 없는 턴 — 적이 가까우면 망루(지키는 부대는 진)
  if (alive(u)) unitWait(u);
}
function aiReport(u, res, tg) {
  if (!res || !res.ok || G.aiOnly) return;
  jot('act', null, res.dmg || 0, res.kind);
  if (tg && tg.f === G.player) {
    var txt = facName(u.f) + ' ' + uLeader(u).n + '대';
    if (res.kind === 'ploy') txt += '의 ' + res.ploy + (res.success ? ' 성공' : ' 실패') + ' → ' + (uLeaderSafe(tg)) + (res.dmg ? ' (-' + nf(res.dmg) + ')' : '') + (res.success && res.st ? ' — ' + statusName(res.st) + ' ' + res.stN * 10 + '일' : '');
    else if (res.kind === 'tactic') txt += '의 ' + res.tac + (res.fail ? ' 실패' : (res.crit ? ' 대성공' : '')) + ' → ' + uLeaderSafe(tg) + ' (-' + nf(res.dmg) + ')' + (res.pulled ? ' — 끌어당김' : '') + (res.confused ? ' — 혼란 ' + res.stN * 10 + '일' : '');
    else txt += '의 공격 → ' + uLeaderSafe(tg) + ' (-' + nf(res.dmg) + ')';
    if (res.duel) txt += ' · 일기토 ' + (res.duel.draw ? '비김' : (res.duel.win ? res.duel.a : res.duel.d) + ' 승');
    if (res.killed) txt += ' 궤멸';
    logMsg(txt, res.c, res.r, G.player, 1);
  }
}
function uLeaderSafe(u) { return (u && u.off && u.off.length) ? off(u.off[0]).n + '대' : '아군'; }
function aiUnits(f) {
  var us = facUnits(f);
  us.sort(function (a, b) { return a.id - b.id; });
  for (var i = 0; i < us.length; i++) { if (G.over) return; aiUnitAct(us[i]); }
}

/* ---------- 내정 ---------- */
function aiCountFac(b) {
  var n = { market: 0, farm: 0, barracks: 0, smithy: 0, stable: 0, workshop: 0, mint: 0, granary: 0 };
  for (var i = 0; i < b.plots.length; i++) if (b.plots[i].fac) n[b.plots[i].fac.t]++;
  return n;
}
function aiPickFacility(b) {
  var n = aiCountFac(b);
  if (!n.barracks) return 'barracks';
  if (!n.market) return 'market';
  if (!n.farm) return 'farm';
  if (!n.smithy) return 'smithy';
  if (n.market < 2) return 'market';
  if (n.farm < 2) return 'farm';
  if (!n.stable && b.plots.length >= 8) return 'stable';
  if (n.market < 3) return 'market';
  if (n.farm < 3) return 'farm';
  if (!n.mint && b.plots.length >= 8) return 'mint';
  if (!n.granary && b.plots.length >= 8) return 'granary';
  if (!n.workshop && b.plots.length >= 10) return 'workshop';
  return n.market <= n.farm ? 'market' : 'farm';
}
function aiPickPlot(b, type) {
  var free = [], i;
  for (i = 0; i < b.plots.length; i++) if (!b.plots[i].fac && !UAT[K(b.plots[i].c, b.plots[i].r)]) free.push(i);
  if (!free.length) return -1;
  if (type === 'mint' || type === 'granary') {
    var want = type === 'mint' ? 'market' : 'farm', bi = free[0], bn = -1;
    for (i = 0; i < free.length; i++) {
      var p = b.plots[free[i]], ns = nbrsAll(p.c, p.r), cnt = 0;
      for (var j = 0; j < ns.length; j++) { var q = PAT[K(ns[j][0], ns[j][1])]; if (q && q.b === b.id) { var fc = b.plots[q.i].fac; if (fc && fc.t === want) cnt++; } }
      if (cnt > bn) { bn = cnt; bi = free[i]; }
    }
    return bi;
  }
  return free[0];
}
function aiCaptives(f) {
  var F = G.factions[f], bs = aiBases(f);
  for (var bi = 0; bi < bs.length; bi++) {
    var b = bs[bi], caps = b.captives.slice();
    for (var i = 0; i < caps.length; i++) {
      var cp = off(caps[i]), os = idleOfficers(b);
      b.ai.capTry = b.ai.capTry || {};
      var n = b.ai.capTry[cp.id] = (b.ai.capTry[cp.id] || 0) + 1;
      if (os.length && F.ap >= AP.recruit && !(AISCOPE && n > 3 && n % 3)) {      // 군단: 세 번 권한 뒤에는 석 턴에 한 번만
        os.sort(function (a, c2) { return recruitChance(b, c2, cp) - recruitChance(b, a, cp) || c2.cha - a.cha || a.id - c2.id; });      // v0.11: 옛 주군 · 옛 동료가 있으면 그 사람이 간다
        var rr = cmdRecruit(b, os[0].id, cp.id);
        if (rr.ok && rr.joined) { delete b.ai.capTry[cp.id]; continue; }
      }
      if (n >= 3 && !AISCOPE) { cmdCaptive(b, cp.id, 'release'); delete b.ai.capTry[cp.id]; }      // 군단은 포로를 풀어 주지 않는다(내가 정할 일)
    }
  }
}
/* ---------- 다른 세력 무장 등용(v0.9) ---------- */
/* v0.31: 보물고의 것을 알맞은 사람에게 준다(턴마다 하나, 행동력을 쓰지 않는다) */
function aiItems(f) {
  var L = itemsOfFac(f);
  for (var i = 0; i < L.length; i++) {
    var o = itemBestFor(f, L[i]); if (!o) continue;
    itemPut(L[i], o); if (!isLord(o)) o.loy = Math.min(100, o.loy + ITEM_K.give);
    return 1;
  }
  return 0;
}
/* v0.31: 해가 바뀔 때 aiP% 로, 금이 넉넉한 성에 함께 있는 두 사람을 맺어 준다(혼인 먼저) */
function aiTies(f) {
  if (!(G.xun === 0 && G.month === 1) || omenRoll('tie|' + f + '|' + G.year) >= TIE_K.aiP) return 0;
  if (G.factions[f].ap < TIE_K.ap + 20) return 0;
  var bs = aiCities(f);
  for (var bi = 0; bi < bs.length; bi++) {
    var b = bs[bi]; if (b.gold < TIE_K.gold * TIE_K.aiGold) continue;
    var os = baseOfficers(b);
    for (var i = 0; i < os.length; i++) for (var j = i + 1; j < os.length; j++) {
      var solo = !spouseOf(os[i]) && !spouseOf(os[j]), lone = !swornHas(os[i]) && !swornHas(os[j]);      // v0.37(12): AI 는 전처럼 한 사람에 한 번씩만 맺는다(아내를 여럿 두거나 셋이 맺지 않는다)
      var kind = (solo && !tieErr(f, os[i], os[j], 'wed')) ? 'wed' : ((lone && !tieErr(f, os[i], os[j], 'sworn')) ? 'sworn' : '');
      if (kind) return cmdTie(f, os[i].id, os[j].id, kind).ok ? 1 : 0;
    }
  }
  return 0;
}
/* v0.31: 기술 연구 — aiFrom 턴부터, 정해진 차례로, 그 시설이 있는 도시의 금이 값의 aiGold 배 이상일 때. 하나를 마치면 aiGap 턴을 쉰다 */
function aiTechWho(b, t) {                                           // 그 도시에서 연구를 맡길 사람: 자격이 되는 쉬는 무장(군주 말고) 가운데 싸움에 가장 덜 쓰이는 사람
  var os = idleOfficers(b).filter(function (o) { return !isLord(o) && techFit(o, t); }).sort(function (x, y) { return (x.ldr + x.war) - (y.ldr + y.war) || x.id - y.id; });
  return os.length ? os[0] : null;
}
function aiTech(f) {
  var T = techOf(f); if (T.cur || G.turn < TECH_K.aiFrom || G.factions[f].ap < AP.develop + 20) return 0;
  var last = 0, k; for (k in T.done) if (T.done[k] > last) last = T.done[k];
  if (last && G.turn < last + TECH_K.aiGap) return 0;
  for (var i = 0; i < TECH_K.aiOrder.length; i++) {
    var t = techDef(TECH_K.aiOrder[i]); if (T.done[t.id] || (t.need && !T.done[t.need])) continue;
    var bs = aiCities(f).filter(function (b) { return b.gold >= t.gold * TECH_K.aiGold && !techErr(f, t.id, b) && aiTechWho(b, t); });      // v0.36: 시설의 레벨 · 맡을 무장까지 본다
    if (!bs.length) continue;
    bs.sort(function (x, y) { return y.gold - x.gold || x.id - y.id; });
    return cmdResearch(bs[0], t.id, aiTechWho(bs[0], t).id).ok ? 1 : 0;
  }
  return 0;
}
function aiPoachScore(o) { return o.cha * POACH.cha + o.pol * POACH.pol + (o.sk === '언변' ? POACH.talker : 0); }
function aiPoach(f) {
  var F = G.factions[f];
  if (F.ap < AP.recruit + 20 || !chance(POACH_AI.tryPct)) return;
  var bs = aiBases(f), best = null, bv = 0;
  for (var bi = 0; bi < bs.length; bi++) {
    var b = bs[bi], os = idleOfficers(b); if (!os.length) continue;
    var ts = poachTargets(b); if (!ts.length) continue;
    os.sort(function (a, c) { return aiPoachScore(c) - aiPoachScore(a) || a.id - c.id; });
    var o = os[0];
    for (var i = 0; i < ts.length; i++) {
      var t = ts[i];
      if (askWait(t)) continue;
      if (t.f === G.player && G.peace && G.turn < G.peace.until) continue;      // 초반 보호: 그동안은 플레이어의 무장에게 권하지 않는다
      if (pactOn(f, t.f)) continue;                                              // v0.14: 협정을 맺은 세력의 무장도
      if (facOfficers(t.f).length <= POACH_AI.spare) continue;                  // 무장이 몇 안 되는 세력은 건드리지 않는다
      var p = recruitChance(b, o, t); if (p < POACH_AI.min) continue;
      var v = p * (t.ldr + t.war + t.int + t.pol);
      if (v > bv) { bv = v; best = { b: b, o: o, t: t }; }
    }
  }
  if (best) cmdRecruit(best.b, best.o.id, best.t.id);
}
function aiInternal(f) {
  var F = G.factions[f], cities = aiCities(f), ci, i, DIR = AISCOPE ? AISCOPE.dir : '';      // DIR: 군단의 방침('' = AI 세력)
  if (AISCOPE && cities.length > 1) cities = cities.slice(G.turn % cities.length).concat(cities.slice(0, G.turn % cities.length));      // 군단: 도는 차례를 턴마다 돌린다(앞의 도시가 행동력을 다 쓰지 않게)
  for (ci = 0; ci < cities.length; ci++) {
    var b = cities[ci];
    var threatened = enemyUnitsNear(f, b.c, b.r, 4).length > 0;
    var idle = function () { return idleOfficers(b); };
    var os, o;
    // 포상
    os = baseOfficers(b);
    for (i = 0; i < os.length; i++) if (os[i].loy < 72 && !isLord(os[i]) && b.gold >= COST.reward + 110 && F.ap >= AP.reward) cmdReward(b, os[i].id);
    // 재야 등용
    var fr = freeOfficers(b);
    for (i = 0; i < fr.length; i++) { os = idle(); if (!os.length || F.ap < AP.recruit) break; var frT = fr[i]; os.sort(function (a, c2) { return recruitChance(b, c2, frT) - recruitChance(b, a, frT) || c2.cha - a.cha || a.id - c2.id; }); cmdRecruit(b, os[0].id, frT.id); }
    // 순찰
    if (b.order < (AISCOPE ? CORPS_DO.order : 60) && b.gold >= COST.patrol + 40 && F.ap >= AP.patrol) { os = idle(); if (os.length) { os.sort(function (a, c2) { return Math.max(c2.war, c2.ldr) - Math.max(a.war, a.ldr); }); cmdPatrol(b, [os[0].id]); } }
    // 개발 — 공사를 맡은 무장은 완공까지 묶이므로: 적이 가까우면 새로 짓지 않고, 싸움에 가장 쓸모 있는 둘은 남겨 두고, 한꺼번에 벌이는 공사 수를 줄인다
    var nOff = baseOfficers(b).length, building = b.plots.filter(function (p) { return p.fac && !p.fac.done; }).length;
    var keep = (nOff > 3 && DIR !== 'dev') ? baseOfficers(b).sort(function (a, c2) { return aiMilScore(c2) - aiMilScore(a); }).slice(0, 2) : [];
    for (var rep = 0; rep < (DIR === 'dev' ? 3 : 2) && !threatened; rep++) {
      if (building >= (nOff <= 4 ? 1 : 2) + (DIR === 'dev' ? 1 : 0)) break;
      os = idle().filter(function (x) { return keep.indexOf(x) < 0; }); if (!os.length || F.ap < AP.develop + 10) break;
      var type = aiPickFacility(b), pi = aiPickPlot(b, type);
      if (pi < 0 || b.gold < FAC[type].cost + 70) break;
      os.sort(function (a, c2) { return c2.pol - a.pol; });
      var rdev = cmdDevelop(b, pi, type, os.slice(0, Math.min(nOff <= 5 ? 1 : 2, os.length)).map(function (x) { return x.id; }));
      if (rdev.ok) building++; else break;
    }
    // v0.36(16) 시설 올리기: 부지가 다 찼으면 금이 넉넉할 때 한 채씩 올린다(시장 · 농장 먼저, 낮은 레벨부터) — 0.35 까지는 흡수합병
    if (F.ap >= AP.develop + 10 && !b.plots.some(function (p) { return !p.fac; }) && !b.plots.some(function (p) { return p.fac && p.fac.up; })) {
      // v0.38(53): 치르고도 UP_K.aiKeep 이 남을 때만, 맡을 사람(정치 조건이 있으면)이 쉬고 있을 때만(upgradeErr 가 본다) — v0.39(61): 값은 0.37 의 것으로 돌아갔다(금 300 이 남으면 · 조건 없음)
      var ups = []; for (var mp = 0; mp < b.plots.length; mp++) { var uf = b.plots[mp].fac; if (uf && !upgradeErr(b, mp) && b.gold >= upCost(uf.t, uf.lv) + UP_K.aiKeep) ups.push(mp); }
      ups.sort(function (x, y) { var fx = b.plots[x].fac, fy = b.plots[y].fac, px = fx.t === 'market' || fx.t === 'farm' ? 0 : 1, py = fy.t === 'market' || fy.t === 'farm' ? 0 : 1; return px - py || fx.lv - fy.lv || x - y; });
      if (ups.length) { var upf = b.plots[ups[0]].fac; os = idle().filter(function (x) { return x.pol >= upPol(upf.t, upf.lv); }); if (os.length) { os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdUpgrade(b, ups[0], [os[0].id]); } }
    }
    // 징병
    var cap = Math.min(45000, 10000 + baseOfficers(b).length * 3500);
    if (!AISCOPE && diffAI(f)) cap = Math.round(cap * diffOf().draft);      // v0.30 난이도
    if (DIR === 'dev') { if (!threatened) cap = Math.min(cap, 8000); }            // 내정: 지킬 만큼만
    else if (!DIR && !threatened && !aiIsFront(f, b)) cap = Math.min(cap, 8000);      // 군비·공격·지원: 전선이 아니어도 한도까지 모은다
    if (hasFac(b, 'barracks') && b.gold >= COST.draft + 80 && b.order >= 55 && b.troops < cap && b.food >= Math.ceil((b.troops + 2500) / 60) * 10 && F.ap >= AP.draft) {
      os = idle(); if (os.length) { os.sort(function (a, c2) { return c2.cha - a.cha; }); cmdDraft(b, os.slice(0, Math.min(2, os.length)).map(function (x) { return x.id; })); }
    }
    // 생산
    if (b.gold >= COST.produce + 50 && F.ap >= AP.produce) {
      os = idle();
      if (os.length) {
        os.sort(function (a, c2) { return c2.int - a.int; });
        var tot = b.w.spear + b.w.halberd + b.w.bow;
        if (hasFac(b, 'smithy') && tot < b.troops * (DIR === 'dev' ? 0.5 : 0.9)) {      // 내정: 병기는 모자랄 때만
          var lead = baseOfficers(b).sort(function (a, c2) { return aiMilScore(c2) - aiMilScore(a); })[0];
          var kinds = ['spear', 'halberd', 'bow'], bk = 'spear', bsc = -1;
          for (i = 0; i < 3; i++) { var sc = APT_RANK[lead.apt.charAt(i)] * 3 - b.w[kinds[i]] / 4000 + (i === 0 ? 0.5 : 0) + (DIR === 'atk' && i === 2 ? 6 : 0);      /* 공격 방침: 성을 칠 노부터 갖춘다 */ if (sc > bsc) { bsc = sc; bk = kinds[i]; } }
          cmdProduce(b, bk, [os[0].id]);
        } else if (hasFac(b, 'stable') && b.w.horse < b.troops * (DIR === 'dev' ? 0.15 : 0.35)) cmdProduce(b, 'horse', [os[0].id]);
        else if (DIR !== 'dev' && hasFac(b, 'workshop') && shipN(b, 's2') + shipN(b, 's3') < 2 && b.gold >= COST.s2 + 300 && aiNaval(f, b)) cmdProduce(b, !shipN(b, 's3') && b.gold >= COST.s3 + 700 ? 's3' : 's2', [os[0].id]);      // v0.45
        else if (DIR !== 'dev' && hasFac(b, 'workshop') && b.w.ram < 1 && b.gold >= COST.ram + 200) cmdProduce(b, 'ram', [os[0].id]);
      }
    }
    // 훈련
    if (b.morale < (AISCOPE ? CORPS_DO.morale : 75) && b.troops >= 2000 && F.ap >= AP.train) { os = idle(); if (os.length) { os.sort(function (a, c2) { return c2.ldr - a.ldr; }); cmdTrain(b, [os[0].id]); } }
    // 탐색
    if (!AISCOPE) { if (F.ap >= 60 && chance(35)) { os = idle(); if (os.length >= 2) { os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdSearch(b, os[0].id); } } }
    else for (var sn = 0; sn < CORPS_DO.search; sn++) {                   // v0.29(43) 군단: 쉬는 무장이 둘 넘게 남았으면 탐색을 보낸다(한 명은 남긴다) — 0.28 까지 한 도시에 한 번, 행동력 60 이상일 때만
      if (F.ap < CORPS_DO.searchAp || !chance(sn ? 60 : (DIR === 'dev' ? 100 : 70))) break;
      os = idle(); if (os.length < 2) break;
      os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdSearch(b, os[0].id);
    }
    // 거래
    if (hasFac(b, 'market') && F.ap >= AP.trade) {
      if (b.food < b.troops * 0.35 && b.gold >= 600) cmdTrade(b, 'buy', Math.min(400, b.gold - 300));
      else if (b.gold < 200 && b.food > b.troops * 1.2 + 6000) cmdTrade(b, 'sell', 200);
    }
  }
}

/* ---------- 방어·공격·보급 ---------- */
function aiDefense(f) {
  var F = G.factions[f], bs = aiBases(f);
  for (var bi = 0; bi < bs.length; bi++) {
    var b = bs[bi];
    var en = enemyUnitsNear(f, b.c, b.r, 4);
    if (!en.length || b.troops < 4000) continue;
    var et = 0; en.forEach(function (e) { et += e.troops; });
    var mine = 0; G.units.forEach(function (u) { if (u.f === f && hdist(u.c, u.r, b.c, b.r) <= 4) mine += u.troops; });
    var n = 0;
    while (n < 3 && F.ap >= AP.deploy && b.troops - 2000 >= 1500 && mine < et * 1.3) {
      var os = idleOfficers(b).filter(function (o) { return !isLord(o) || b.troops > 12000; });
      if (!os.length) break;
      os.sort(function (a, c) { return aiMilScore(c) - aiMilScore(a); });
      var u = aiDeploy(b, os[0], [], b.troops - 2000, 6, { mode: 'defend', home: b.id }, en[0]);
      if (!u) break;
      mine += u.troops; n++;
    }
  }
}
function aiTargets(f, b) {
  var out = [], seen = {};
  seen[b.id] = 1;
  function add(id, len) {
    if (seen[id]) return; seen[id] = 1;
    var T = G.bases[id];
    if (T.owner === f) { if (T.kind === 'gate') ADJ[id].forEach(function (e) { add(e.to, len + e.len); }); return; }
    out.push({ T: T, len: len });
  }
  ADJ[b.id].forEach(function (e) { add(e.to, e.len); });
  return out;
}
/* AI 세력이 남의 거점을 치러 나설 때 바라는 병력: 수비 × mul + 2,500(관문 +1,500). v0.30: 난이도의 need 를 곱한다 — 대상이 누구든 같다 */
function aiNeed(f, T, def, mul) { var n = def * mul + 2500 + (T.kind === 'gate' ? 1500 : 0); return diffAI(f) ? n * diffOf().need : n; }
/* v0.43(99) 거점 T 를 함께 칠 수 있는 도시들: T 에서 내 땅만 밟고 이어진 길이 RIVAL_K.reach 안 → { 도시 id: 길이 } */
function aiReach(f, T) {
  var dist = {}, open = [T.id], out = {}, i; dist[T.id] = 0;
  while (open.length) {
    var bi = 0; for (i = 1; i < open.length; i++) if (dist[open[i]] < dist[open[bi]]) bi = i;
    var cur = open.splice(bi, 1)[0], A = ADJ[cur];
    for (i = 0; i < A.length; i++) { var to = A[i].to, nd = dist[cur] + A[i].len; if (nd > RIVAL_K.reach || G.bases[to].owner !== f || (dist[to] !== undefined && dist[to] <= nd)) continue; if (dist[to] === undefined) open.push(to); dist[to] = nd; if (G.bases[to].kind === 'city') out[to] = nd; }
  }
  return out;
}
/* 도시 b 가 원정에 낼 수 있는 병력: 지킬 몫(25%, 적어도 2,500 — 군주가 있으면 4,000)을 뺀 것과 나설 무장 다섯의 지휘 한도 가운데 작은 쪽. 나설 형편이 아니면 0 */
function aiSpare(f, b) { return b.morale < 55 || (b.ai.cool || 0) > G.turn || enemyUnitsNear(f, b.c, b.r, 5).length ? 0 : corpsAvail(b); }
/* 먹잇감을 칠 때 바라는 병력의 곱: 판이 열렸을 때 early → ripe 턴 뒤 need */
function rivalNeed() { return RIVAL_K.need + (RIVAL_K.early - RIVAL_K.need) * clamp(1 - G.turn / RIVAL_K.ripe, 0, 1); }
/* 세력 f 가 거점 T 에 더 얹는 마음: 과녁 점수 s · 바라는 병력의 곱 k — 동맹의 청(v0.16) → 연합의 맹세 → 먹잇감 */
function aiWant(f, T, prey) {
  if (dipAimOf(f) === T.owner) return { s: DIP_K.aimScore, k: DIP_K.aimNeed };
  if (coalVsOf(f) === T.owner) return { s: COAL_K.score, k: COAL_K.need * (G.coal.press !== undefined && G.turn - G.coal.press <= COAL_K.press ? COAL_K.pressNeed : 1) };      // 누가 나서면 잇따라 나선다
  if (prey === T.owner) return { s: RIVAL_K.score, k: rivalNeed() * clamp(1 / ambOf(f), 0.85, 1.4) };
  return { s: 0, k: 1 };
}
/* 지금은 남의 거점 T 를 새로 치지 않는가: 한 곳을 빼앗고 숨을 고르는 중이거나, 먼저 싸움을 걸지 않는 군주 */
function aiHold(f, T, prey) { return (G.factions[f].rest || 0) > G.turn || (T.owner !== prey && !ambMay(f, T.owner)); }
/* AI 세력의 원정 셈: 먹잇감의 거점마다 함께 칠 도시와 그 병력 */
function aiPool(f, prey) {
  var P = {}; if (prey < 0) return P;
  facBases(prey).forEach(function (T) {
    var R = aiReach(f, T), near = ADJ[T.id].some(function (e) { return G.bases[e.to].owner === f; }), t = 0, L = {}, k; if (!near) return;
    for (k in R) { var s = aiSpare(f, G.bases[k]); if (s) { L[k] = R[k]; t += s; } }
    P[T.id] = { T: T, len: L, sum: t };
  });
  return P;
}
function aiOffense(f) {
  var F = G.factions[f], cities = aiCities(f), prey = AISCOPE ? -1 : preyOf(f), PO = AISCOPE ? {} : aiPool(f, prey), k0;
  if (!AISCOPE) F.save = 0;
  for (var ci = 0; ci < cities.length; ci++) {
    var b = cities[ci];
    if (F.ap < AP.deploy * 2) { if (AISCOPE && !AISCOPE.wait) AISCOPE.wait = { ap: 1 }; return; }
    if (enemyUnitsNear(f, b.c, b.r, 5).length) continue;
    var idle = idleOfficers(b);
    if (!idle.length) continue;
    var tg = AISCOPE ? corpsTargets(AISCOPE, b) : aiTargets(f, b), best = null, bs = -1e9, i;
    var pool = AISCOPE ? corpsPool(AISCOPE, b) : 0;                                 // 군단: 같은 군단의 다른 도시가 낼 수 있는 병력
    if (!AISCOPE) for (k0 in PO) if (PO[k0].len[b.id] !== undefined && !tg.some(function (x) { return x.T.id === +k0; })) tg.push({ T: PO[k0].T, len: PO[k0].len[b.id] });      // v0.43(99): 바로 이웃이 아니어도 뒤에서 함께 나선다
    var sendable = AISCOPE ? corpsAvail(b) : 0;                                     // 군단: 이 도시가 실제로 낼 수 있는 병력(무장의 지휘 한도까지)
    var hasLord = baseOfficers(b).some(isLord);
    var reserve = Math.max(hasLord ? 4000 : 2500, Math.round(b.troops * (!AISCOPE && cities.length === 1 ? RIVAL_K.lone : 0.25)));      // v0.43(99): 성이 하나뿐이면 더 남긴다
    var avail = b.troops - reserve;
    for (i = 0; i < tg.length; i++) {
      var T = tg[i].T, len = tg[i].len, sc, need;
      if (T.owner === -1 && !AISCOPE && cities.length >= RIVAL_K.meekMax && ambOf(f) < RIVAL_K.meek) continue;      // v0.43(99)
      if (T.owner === -1) { need = 600; sc = 90 - len * 0.5 + (T.kind === 'city' ? 10 : 0); }
      else {
        if (!aiMayStrike(f, T.owner)) continue;                      // 초반 보호: 남이 지키는 거점을 먼저 치지 않는다
        var ramp = T.owner === G.player && peaceRamp(f);              // 보호가 끝난 뒤의 완충 기간
        if (ramp && othersOnPlayer(f)) continue;                     //   한 번에 한 세력만 플레이어를 치러 온다
        var def = T.troops, mul = aiNeedMul(f, T.owner);
        enemyUnitsNear(f, T.c, T.r, 3).forEach(function (e) { if (e.f === T.owner) def += e.troops; });
        need = AISCOPE ? corpsNeed(corpsDef(T), len, T) : aiNeed(f, T, def, mul);
        if (!AISCOPE && avail >= 12000 && avail < need && aiFacTroops(f) >= def * 4 * mul / 1.25 && chance(50)) need = avail;   // 국력이 압도적이면 파상 공세(완충 기간에는 문턱도 함께 높다)
        sc = 50 - def / 400 - len * 0.5 + (T.kind === 'city' ? 15 : 0) + (T.sz === 'L' ? 8 : 0);      // v0.8.1: 플레이어의 성에 주던 가산점(+3)을 없앰
        if (!AISCOPE) { var wt = aiWant(f, T, prey); sc += wt.s; need *= wt.k; }      // v0.16 동맹의 청 · v0.43(99) 연합 · 먹잇감
        if (b.morale < 55 || (b.ai.cool || 0) > G.turn) continue;
      }
      // 이미 그 거점으로 향하는 아군이 충분하면 건너뛴다
      var going = 0; G.units.forEach(function (u) { if (u.f === f && u.ai && u.ai.mode === 'attack' && u.ai.target === T.id) going += u.troops; });
      if (T.owner === -1 && going > 0) continue;
      var PT = !AISCOPE && PO[T.id], mates = PT && PT.len[b.id] !== undefined ? Math.max(0, PT.sum - aiSpare(f, b)) : 0;      // v0.43(99): 함께 나설 이웃 도시들의 병력
      var joined = (AISCOPE && T.owner >= 0 && (going > 0 || AISCOPE.go === G.turn)) || (mates > 0 && going > 0);      // 군단: 이미 싸움이 벌어졌으면(가고 있는 부대가 있거나 이번 턴에 다른 도시가 나섰으면) 문턱을 다시 묻지 않고 보탠다
      if (!AISCOPE && T.owner >= 0 && (avail < 1500 || (going <= 0 && aiHold(f, T, prey)))) continue;      // v0.43(99): 한 곳을 빼앗고 나면 숨을 고른다 · 야심이 작은 군주는 먼저 걸지 않는다
      if (!joined && mates && avail + going < need && avail + going + mates >= need && F.ap < RIVAL_K.ap) { F.save = G.turn; continue; }      // v0.43(99): 병력은 모였는데 행동력이 모자라다 → 다음 턴의 내정을 줄이고 모은다
      if (!joined && (AISCOPE ? sendable : avail) + going + pool + mates < need) { if (AISCOPE) AISCOPE.wait = { need: Math.round(need), have: Math.round(sendable + going + pool) }; continue; }
      if (!joined && AISCOPE && T.owner >= 0 && going < need && F.ap < AP.deploy * 6) { AISCOPE.wait = { ap: 1, need: Math.round(need), have: Math.round(sendable + going + pool) }; continue; }      // 군단: 병력은 찼어도 여러 부대를 한꺼번에 낼 행동력(60)이 모일 때까지 기다린다
      if (going >= need) continue;
      if (sc > bs) { bs = sc; best = tg[i]; best.need = need; }
    }
    if (!best) continue;
    var Tb = best.T, turns = Math.ceil(best.len / 4) + (AISCOPE ? 16 : 8);      // 군단: 성을 오래 에워쌀 군량을 싣는다
    if (Tb.owner === -1) {
      if (avail < 800) continue;
      idle.sort(function (a, c) { return (c.pol + c.ldr) - (a.pol + a.ldr); });
      var gov = idle[0];
      if (isLord(gov) && idle.length > 1) gov = idle[1];
      aiDeploy(b, gov, [], Math.min(3000, Math.max(800, avail)), turns, { mode: 'attack', target: Tb.id, home: b.id }, Tb);
      continue;
    }
    idle = idle.filter(function (o) { return !isLord(o) || facCities(f).length === 1 && b.troops > 15000; });
    idle.sort(function (a, c) { return aiMilScore(c) - aiMilScore(a); });
    var nUnits = AISCOPE ? Math.min(idle.length, 5) : Math.min(idle.length, 5, Math.ceil(best.need / 5000) + 1), sent = 0, cnt = 0;      // 군단: 나서기로 했으면 낼 수 있는 대로 낸다
    if (b.w.ram >= 1 && idle.length > nUnits && avail > 6000) {
      var ro = idle.pop();
      if (aiDeploy(b, ro, [], 1500, turns, { mode: 'attack', target: Tb.id, home: b.id }, Tb, 'ram')) avail -= 1500;
    }
    for (i = 0; i < nUnits && F.ap >= AP.deploy; i++) {
      var left = b.troops - reserve;
      if (left < 1500) break;
      if (!idle[i]) break;
      var subs = (i === 0 && idle.length > nUnits + 1) ? [idle.pop()] : [];
      var share = Math.floor(left / (nUnits - i)), ft = (AISCOPE && i >= 1 && b.w.bow >= Math.min(share, cmdCap(idle[i]), 1500)) ? 'bow' : undefined;
      var u = aiDeploy(b, idle[i], subs, share, turns, { mode: 'attack', target: Tb.id, home: b.id }, Tb, ft);
      if (u) { sent += u.troops; cnt++; }
    }
    if (cnt) {
      b.ai.cool = G.turn + 8;
      if (AISCOPE) AISCOPE.go = G.turn;
      else if (coalVsOf(f) === Tb.owner) G.coal.press = G.turn;
      if (Tb.owner === G.player) {
        logMsg(facName(f) + '군이 ' + b.n + '에서 ' + Tb.n + ' 방면으로 출진 (' + cnt + '부대)', b.c, b.r, G.player, 2);
        ev({ t: 'news', f: f, c: b.c, r: b.r, warn: 1, text: '<b>' + facName(f) + '군이 ' + b.n + '에서 우리 ' + Tb.n + ' 방면으로 출진</b> (' + cnt + '부대)' });
      } else if (!AISCOPE) logMsg(facName(f) + '군이 ' + b.n + '에서 ' + Tb.n + (Tb.owner >= 0 ? '(' + facName(Tb.owner) + '군)' : '') + ' 방면으로 출진', b.c, b.r, f, 1);
    }
  }
}
/* v0.41(83) 세력 f 의 도시 b 가 다음에 어디를 칠 생각인가 — aiOffense 와 같은 셈(주사위는 굴리지 않고, 아무것도 바꾸지 않는다). 군사의 '앞일'이 읽는다 → { T, need, avail } 또는 null */
function aiPlanOf(f, b, PO) {
  var prey = preyOf(f); PO = PO || aiPool(f, prey);
  if (b.troops < 3000 || b.morale < 55 || (b.ai && (b.ai.cool || 0) > G.turn) || enemyUnitsNear(f, b.c, b.r, 5).length) return null;
  var os = baseOfficers(b), hasLord = os.some(isLord), avail = b.troops - Math.max(hasLord ? 4000 : 2500, Math.round(b.troops * 0.25)), best = null, bs = -1e9;
  if (!os.some(function (o) { return !isLord(o) && !jobOf(o); })) return null;
  aiTargets(f, b).forEach(function (x) {
    var T = x.T; if (T.owner < 0 || !aiMayStrike(f, T.owner) || aiHold(f, T, prey)) return;
    var def = T.troops; enemyUnitsNear(f, T.c, T.r, 3).forEach(function (e) { if (e.f === T.owner) def += e.troops; });
    var need = aiNeed(f, T, def, aiNeedMul(f, T.owner)), sc = 50 - def / 400 - x.len * 0.5 + (T.kind === 'city' ? 15 : 0) + (T.sz === 'L' ? 8 : 0);
    var wt = aiWant(f, T, prey), PT = PO[T.id], all = avail + (PT && PT.len[b.id] !== undefined ? Math.max(0, PT.sum - aiSpare(f, b)) : 0); sc += wt.s; need *= wt.k;      // v0.43(99): 함께 나설 이웃 도시들까지
    if (all < need * 0.75) return;                                   // 아직 멀었다
    if (sc > bs) { bs = sc; best = { T: T, need: Math.round(need), avail: Math.min(all, Math.max(avail, Math.round(need * 1.2))) }; }
  });
  return best;
}
/* 우리를 노리는 도시들 → [{ f, from, T, need, avail }](칠 준비가 된 것부터) */
function aiForesee(me) {
  var out = [], PO = {};
  G.bases.forEach(function (b) { if (b.kind !== 'city' || b.owner < 0 || b.owner === me || pactOn(b.owner, me)) return; var p = aiPlanOf(b.owner, b, PO[b.owner] || (PO[b.owner] = aiPool(b.owner, preyOf(b.owner)))); if (p && p.T.owner === me) out.push({ f: b.owner, from: b.id, T: p.T.id, need: p.need, avail: p.avail }); });
  return out.sort(function (x, y) { return y.avail / y.need - x.avail / x.need || x.from - y.from; });
}
function aiFacTroops(f) { var t = 0; G.bases.forEach(function (b) { if (b.owner === f) t += b.troops; }); return t; }
function aiIsFront(f, b) {
  if (enemyUnitsNear(f, b.c, b.r, 6).length) return true;
  return aiTargets(f, b).length > 0;
}
/* v0.41(R4) 후방의 남는 금 · 병량도 수송대가 싣고 간다. v0.40 까지는 길 · 거리 · 부대와 관계없이 그 자리에서 전선으로 옮겨졌다(간이 수송 — 194년 판 360턴에 239번 · 금 55만 · 병량 170만, 측정).
   이제는 가는 길에 칠 수 있다. 내정에 무장을 다 쓰기 전에 부른다(세 턴에 한 번 · 한 성에서 한 번에 하나 · 성을 지킬 사람은 남긴다) */
function aiHaul(f) {
  if (AISCOPE || (G.turn + f) % 3 !== 0) return;
  var F = G.factions[f], cities = aiCities(f), front; if (cities.length < 2) return;
  front = cities.filter(function (c3) { return aiIsFront(f, c3); }); if (!front.length) return;
  cities.forEach(function (b) {
    if (front.indexOf(b) >= 0 || F.ap < AP.deploy + 10 || !(b.gold > 2500 || b.food > 30000) || b.troops < AI_WAR.haulKeep + AI_WAR.haul) return;
    if (facUnits(f).some(function (x) { return x.type === 'trans' && x.home === b.id; })) return;
    var idle = idleOfficers(b).filter(function (o) { return !isLord(o); }), dest = null, bd = 1e9; if (!idle.length || baseOfficers(b).length < 2) return;
    front.forEach(function (fb) { var d = hdist(b.c, b.r, fb.c, fb.r) + fb.troops / 3000; if (d < bd) { bd = d; dest = fb; } });
    idle.sort(function (x, y) { return aiMilScore(x) + x.pol * 0.5 - aiMilScore(y) - y.pol * 0.5; });      // 싸움에도 내정에도 덜 아쉬운 사람
    var big = b.troops >= 6000, n2 = big ? Math.min(b.troops - 3000, 12000) : AI_WAR.haul, k6 = big ? 0.6 : 0, g2 =      // 병력도 넉넉하면 함께 보낸다(뒤의 aiLogistics 까지 가면 쉬는 무장이 남아 있지 않다)
      Math.max(0, Math.floor((b.gold - 1200) * 0.7)), f2 = Math.max(0, Math.floor((b.food - 15000) * 0.6)), need2 = foodPer({ off: [idle[0].id] }, n2) * 12;
    var r2 = cmdDeploy(b, { type: 'trans', ids: [idle[0].id], troops: n2, food: Math.min(b.food, Math.max(f2, need2)), gold: g2, cargo: { spear: Math.floor(b.w.spear * k6), halberd: Math.floor(b.w.halberd * k6), bow: Math.floor(b.w.bow * k6), horse: Math.floor(b.w.horse * k6), ram: 0 }, toward: dest });
    if (r2.ok) r2.unit.ai = { mode: 'supply', target: dest.id, home: b.id };
  });
}
function aiLogistics(f) {
  var F = G.factions[f];
  var cities = aiCities(f);
  if (cities.length < 2) return;
  var ci, b;
  // 1) 태수 없는 도시에 한 명 보낸다
  var moved = 0;
  for (ci = 0; ci < cities.length && moved < 2; ci++) {
    b = cities[ci];
    if (baseOfficers(b).length > 0 || F.ap < AP.move) continue;
    var coming = G.officers.some(function (o) { return o.st === 'travel' && o.f === f && o.dest === b.id; });
    if (coming) continue;
    var src = null, sd = 1e9;
    cities.forEach(function (c2) { if (c2 === b) return; var n = idleOfficers(c2).filter(function (o) { return !isLord(o); }).length; if (n >= 1 && baseOfficers(c2).length >= 3) { var d = hdist(b.c, b.r, c2.c, c2.r); if (d < sd) { sd = d; src = c2; } } });
    if (!src) continue;
    var cand = idleOfficers(src).filter(function (o) { return !isLord(o); });
    cand.sort(function (a, c) { return (c.pol - aiMilScore(c) * 0.5) - (a.pol - aiMilScore(a) * 0.5); });
    if (cmdMoveOfficers(src, [cand[0].id], b.id).ok) moved++;
  }
  if ((G.turn + f) % 3 !== 0) return;
  var front = cities.filter(function (c3) { return aiIsFront(f, c3); }), prey = AISCOPE ? -1 : preyOf(f);
  if (!front.length) return;
  for (ci = 0; ci < cities.length; ci++) {
    b = cities[ci];
    if (front.indexOf(b) >= 0 || F.ap < AP.deploy + 10) continue;
    var dest = null, bd = 1e9;
    front.forEach(function (fb) { var d = hdist(b.c, b.r, fb.c, fb.r) + fb.troops / 3000 - (prey >= 0 && ADJ[fb.id].some(function (e) { return G.bases[e.to].owner === prey; }) ? RIVAL_K.lean : 0); if (d < bd) { bd = d; dest = fb; } });      // v0.43(99): 먹잇감과 맞닿은 성부터
    if (!dest) continue;
    var here = baseOfficers(b).length;
    var idle = idleOfficers(b).filter(function (o) { return !isLord(o); });
    // 2) 병력·물자 수송 (태수 한 명은 남긴다)
    if (b.troops >= 6000 && idle.length && here >= 2) {
      idle.sort(function (a, c) { return aiMilScore(a) - aiMilScore(c); });
      var keep = 3000, troops = b.troops - keep;
      var gold = Math.max(0, Math.floor((b.gold - 800) * 0.6)), food = Math.max(0, Math.floor((b.food - Math.ceil(keep / 60) * 30) * 0.5));
      var cargo = { spear: Math.floor(b.w.spear * 0.6), halberd: Math.floor(b.w.halberd * 0.6), bow: Math.floor(b.w.bow * 0.6), horse: Math.floor(b.w.horse * 0.6), ram: b.w.ram };
      var res = cmdDeploy(b, { type: 'trans', ids: [idle[0].id], troops: troops, food: food, gold: gold, cargo: cargo, toward: dest });
      if (res.ok) { res.unit.ai = { mode: 'supply', target: dest.id, home: b.id }; if (AISCOPE) res.unit.corps = AISCOPE.id; idle.shift(); here--; }
    }
    if (idle.length > 1 && here > 3 && F.ap >= AP.move) {
      idle.sort(function (a, c) { return aiMilScore(c) - aiMilScore(a); });
      cmdMoveOfficers(b, idle.slice(0, Math.min(2, here - 3, idle.length)).map(function (o) { return o.id; }), dest.id);
    }
  }
}

/* 한 세력의 차례를 '한 행동' 단위로 쪼갠 실행기. 부를 때마다 한 단계 하고, 더 할 일이 없으면 false */
function aiPhaseStepper(f) {
  var stage = 0, list = null, i = 0;
  function oneUnit() { while (i < list.length) { var u = list[i++]; if (alive(u) && !u.done) { aiUnitAct(u); return true; } } return false; }
  return function () {
    if (!G.factions[f].alive || G.over) return false;
    if (stage === 0) { if (!AISCOPE) aiWorksTidy(f); list = facUnits(f); list.sort(function (a, b) { return a.id - b.id; }); i = 0; stage = 1; }      // v0.38(54): 쓰지 않는 진 · 망루를 먼저 걷는다
    if (stage === 1) { if (oneUnit()) return true; stage = 2; }
    if (stage === 2) {
      aiItems(f); aiTies(f); aiTech(f); aiGrand(f);                            // v0.31 보물 · 의형제와 혼인 · 기술 연구
      aiDefense(f); aiHaul(f);                                       // aiHaul: v0.41(R4)
      aiOffense(f);                                                  // v0.43(99): 내정보다 먼저 — 전에는 내정이 행동력과 무장을 다 쓴 뒤에 물어서, 큰 세력일수록 나서지 못했다
      aiCaptives(f); aiPoach(f);
      var Fk = G.factions[f], sv = Fk.save === G.turn ? Math.min(Fk.ap, RIVAL_K.ap) : 0; Fk.ap -= sv; aiInternal(f); Fk.ap += sv;
      aiLogistics(f);
      list = facUnits(f).filter(function (u) { return !u.done; }); i = 0; stage = 3;
      return true;
    }
    if (stage === 3) { if (oneUnit()) return true; stage = 4; }
    return false;
  };
}
function aiPhase(f) { var next = aiPhaseStepper(f); while (next()) { /* */ } }

/* ---------- 군단(v0.10) ---------- */
/* 거점 그래프에서 a → b 까지의 길이(칸). 길이 없으면 곧은 거리의 1.3배 */
function routeLen(a, b) {
  if (a.id === b.id) return 0;
  var dist = {}, open = [a.id], i; dist[a.id] = 0;
  while (open.length) {
    var bi = 0; for (i = 1; i < open.length; i++) if (dist[open[i]] < dist[open[bi]]) bi = i;
    var cur = open.splice(bi, 1)[0];
    if (cur === b.id) return dist[cur];
    for (i = 0; i < ADJ[cur].length; i++) { var e = ADJ[cur][i], nd = dist[cur] + e.len; if (dist[e.to] === undefined || nd < dist[e.to]) { if (dist[e.to] === undefined) open.push(e.to); dist[e.to] = nd; } }
  }
  return Math.round(hdist(a.c, a.r, b.c, b.r) * 1.3);
}
/* 군단이 칠 곳: 방침이 공격일 때 그 거점 하나 */
function corpsTargets(cp, b) {
  if (cp.dir !== 'atk') return [];
  var T = G.bases[cp.target];
  if (!T || T.owner === G.player) return [];
  return [{ T: T, len: routeLen(b, T) }];
}
/* 군단이 나서는 문턱: (지금의 수비 + 가는 동안 늘어날 몫) × mul + add. AI 세력의 문턱(수비 × 1.25 + 2,500)보다 높다 —
   맡긴 군단이 모자란 병력으로 나섰다가 무너지는 것을 막는다(tests/corpsatk10.js 로 잰 값) */
function corpsNeed(def, len, T) {
  return (def + CORPS_ATK.grow * Math.ceil(len / 5)) * CORPS_ATK.mul * corpsFoeK(T) + CORPS_ATK.add + (T.kind === 'gate' ? 1500 : 0);
}
/* 지키는 쪽의 병력: 그 거점의 주둔군 + 그 세력이 12칸 안에 내놓은 부대(잠깐 성을 비운 틈에 속지 않게) */
function corpsDef(T) {
  var def = T.troops;
  if (T.owner >= 0) G.units.forEach(function (e) { if (e.f === T.owner && hdist(e.c, e.r, T.c, T.r) <= 12) def += e.troops; });
  return def;
}
/* 지키는 장수의 몫: 그 거점에서 가장 뛰어난 무장의 무력·통솔(큰 쪽)이 75 를 넘는 만큼 문턱을 높인다(100 이면 1.5배) */
function corpsFoeK(T) {
  if (T.owner < 0) return 1;
  var best = 0; baseOfficers(T).forEach(function (o) { best = Math.max(best, o.war, o.ldr); });
  G.units.forEach(function (e) { if (e.f === T.owner && hdist(e.c, e.r, T.c, T.r) <= 12) uMembers(e).forEach(function (o) { best = Math.max(best, o.war, o.ldr); }); });
  return 1 + Math.max(0, best - 75) / 50;
}
/* 지금 그 거점을 치러 나서면 어떤가(화면용 — 주사위를 굴리지 않는다): { need(나서는 문턱), have(낼 수 있는 병력), going(이미 가고 있는 병력), len(가장 가까운 도시에서의 길) } */
function corpsOutlook(cp, T) {
  T = T || G.bases[cp.target];
  if (!T) return null;
  var f = G.player, cities = corpsCities(cp), len = null, have = 0, going = 0;
  cities.forEach(function (b) { var l = routeLen(b, T); if (len === null || l < len) len = l; have += corpsAvail(b); });
  G.units.forEach(function (u) { if (u.f === f && u.corps === cp.id && u.ai && u.ai.mode === 'attack' && u.ai.target === T.id) going += u.troops; });
  if (len === null) { len = 1e9; corpsBases(cp).forEach(function (b) { len = Math.min(len, routeLen(b, T)); }); if (len === 1e9) len = 0; }
  if (T.owner < 0) return { need: 600, have: have, going: going, len: len };
  return { need: Math.round(corpsNeed(corpsDef(T), len, T)), have: have, going: going, len: len, k: corpsFoeK(T) };
}
/* 한 도시가 한 번에 낼 수 있는 병력: 지킬 몫(25%, 적어도 2,500 — 군주가 있으면 4,000)을 뺀 것과, 나설 수 있는 무장 다섯의 지휘 한도를 더한 것 가운데 작은 쪽 */
function corpsAvail(b) {
  var res = Math.max(baseOfficers(b).some(isLord) ? 4000 : 2500, Math.round(b.troops * 0.25)), a = b.troops - res;
  if (a < 1500) return 0;
  var os = idleOfficers(b).filter(function (o) { return !isLord(o); }).sort(function (x, y) { return aiMilScore(y) - aiMilScore(x); }).slice(0, 5), cap = 0;
  os.forEach(function (o) { cap += cmdCap(o); });
  return Math.min(a, cap);
}
/* 같은 군단의 다른 도시들이 함께 낼 수 있는 병력. 그 도시들도 제 차례에 같은 셈을 한다 */
function corpsPool(cp, b) {
  var t = 0;
  aiCities(G.player).forEach(function (c) {
    if (c === b || enemyUnitsNear(G.player, c.c, c.r, 5).length || c.morale < 55 || (c.ai.cool || 0) > G.turn) return;
    t += corpsAvail(c);
  });
  return t;
}
/* 지원: 한 달에 한 번, 지킬 만큼만 남기고 병력·금·병량·병기를 고른 거점으로 실어 보낸다(수송대 — 이끈 무장은 도착한 거점에 남는다) */
function corpsSupply(cp) {
  var f = G.player, F = G.factions[f], dest = G.bases[cp.target];
  if (!dest || dest.owner !== f || (G.turn + cp.id) % 3 !== 0) return;
  var cities = aiCities(f);
  for (var ci = 0; ci < cities.length; ci++) {
    var b = cities[ci];
    if (F.ap < AP.deploy) break;
    if (enemyUnitsNear(f, b.c, b.r, 5).length) continue;                                  // 적이 가까우면 보내지 않는다
    var idle = idleOfficers(b).filter(function (o) { return !isLord(o) && o.id !== cp.lead; });
    if (!idle.length || baseOfficers(b).length < 2) continue;                              // 태수 한 명은 남긴다
    idle.sort(function (a, c) { return aiMilScore(a) - aiMilScore(c); });
    var keep = 3000, troops = Math.floor(Math.max(0, b.troops - keep) / 100) * 100;
    var gold = Math.max(0, Math.floor((b.gold - 800) * 0.6)), food = Math.max(0, Math.floor((b.food - Math.ceil(keep / 60) * 30) * 0.5));
    var cargo = { spear: Math.floor(b.w.spear * 0.6), halberd: Math.floor(b.w.halberd * 0.6), bow: Math.floor(b.w.bow * 0.6), horse: Math.floor(b.w.horse * 0.6), ram: 0 };
    var goods = gold >= 300 || food >= 3000 || cargo.spear + cargo.halberd + cargo.bow + cargo.horse >= 1000;
    if (troops < 2000 && !goods) continue;                                                // 보낼 것이 없다
    if (troops < 500) troops = Math.min(500, Math.floor(b.troops / 100) * 100);           // 물자만 보낼 때의 호위
    if (troops < 100) continue;
    var plan = transPlan(b, idle[0].id, K(dest.c, dest.r), true);                          // v0.29(57): 안전한 길이 없으면 미루고 보고한다
    if (plan && plan.near >= 0) { jot('shy', b, plan.near); continue; }
    var res = cmdDeploy(b, { type: 'trans', ids: [idle[0].id], troops: troops, food: Math.max(food, Math.min(b.food, foodPer({ off: [idle[0].id] }, troops) * 8)), gold: gold, cargo: cargo, toward: dest });
    if (res.ok) { res.unit.ai = { mode: 'supply', target: dest.id, home: b.id }; res.unit.corps = cp.id; }
  }
}
/* 군단장이 내리는 명령 한 묶음(내 차례의 끝에 한 번) */
function corpsOrders(cp) {
  var f = G.player;
  cp.wait = null;                                                     // 공격인데 아직 나서지 못한 까닭: { need, have }(병력) · { ap: 1 }(행동력)
  if (corpsSortie(cp)) aiDefense(f);                                  // v0.18: 내정 방침 · 출격 금지에서는 막으러 나가지 않는다(성이 스스로 막는다)
  if (cp.dir === 'atk') aiOffense(f);                                 // 공격: 나설 수 있으면 내정보다 먼저 나선다
  if (cp.dir === 'sup') corpsSupply(cp);                              // 지원: 보낼 것부터 싣는다(내정에 무장을 다 쓰기 전에)
  var saving = cp.dir === 'atk' && cp.wait && cp.wait.ap;             // 병력은 찼는데 행동력이 모자라다 → 이번 턴은 내정을 쉬고 모은다
  if (!saving) { aiCaptives(f); aiPoach(f); aiInternal(f); if (cp.dir !== 'sup') aiLogistics(f); }
}
/* 한 군단의 차례를 '한 행동' 단위로 쪼갠 실행기(aiPhaseStepper 와 같은 꼴). 도는 동안 세력의 행동력 자리에 군단의 행동력을 잠깐 넣는다 */
function corpsStepper(cp) {
  var f = G.player, stage = 0, list = null, i = 0;
  function oneUnit() { while (i < list.length) { var u = list[i++]; if (alive(u) && !u.done && u.corps === cp.id) { aiUnitAct(u); return true; } } return false; }
  function step() {
    if (stage === 0) { list = corpsUnits(cp); list.sort(function (a, b) { return a.id - b.id; }); i = 0; stage = 1; }
    if (stage === 1) { if (oneUnit()) return true; stage = 2; }
    if (stage === 2) { corpsOrders(cp); list = corpsUnits(cp).filter(function (u) { return !u.done; }); i = 0; stage = 3; return true; }
    if (stage === 3) { if (oneUnit()) return true; stage = 4; }
    return false;
  }
  return function () {
    if (G.over || !G.factions[f].alive || !corpsById(cp.id)) return false;
    var F = G.factions[f], keep = F.ap, r = false;
    F.ap = cp.ap; AISCOPE = cp;
    try { r = step(); } finally { cp.ap = F.ap; F.ap = keep; AISCOPE = null; }
    return r;
  };
}
