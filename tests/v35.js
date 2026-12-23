// v0.35 — 싸움 묶음의 규칙.   node tests/v35.js      (SRC=<소스 폴더> 로 다른 곳의 소스를 볼 수 있다)
//   A 시설 파괴 없음(24)   B 충차 · 벽력거(31 · 37)   C 큰 산 너머(45)   D 불길(44)   E 군자금 — 진 · 망루 · 독려 · 징발(43)
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src');
function mk() {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0;
function ok(c, msg) { if (c) pass++; else { fail++; console.log('  ✗ ' + msg); } }
// 시험판: 넓은 평지에 내 부대와 적 부대를 세운다. mkU(세력, 병과, c, r, 병력) — 무장은 그 세력의 쉬는 무장 가운데 군주가 아닌 첫 사람
const PRE = `
  newGame(0, 11); if (G.peace) G.peace.until = 0; EVQ.length = 0;
  var ME = G.player, FOE = -1; for (var _i = 0; _i < G.factions.length; _i++) if (_i !== ME && G.factions[_i].alive && FOE < 0) FOE = _i;
  function field(n) { for (var r = 20; r < H - 20; r++) for (var c = 20; c < W - 20; c++) { var good = true; for (var dr = -n; dr <= n && good; dr++) for (var dc = -n; dc <= n && good; dc++) { var k = K(c + dc, r + dr); if (terr(c + dc, r + dr) !== 'p' || ZONE[k] >= 0 || BAT[k] !== undefined || PAT[k] || UAT[k] || RDB[k]) good = false; } if (good) return [c, r]; } return null; }
  var _used = {};
  function mkU(f, type, c, r, troops, gold) {
    var b = facBases(f)[0], o = G.officers.filter(function (x) { return x.f === f && x.st === 'active' && x.unit === null && !isLord(x) && !_used[x.id]; })[0]; _used[o.id] = 1;
    var u = { id: G.nextUnit++, f: f, c: c, r: r, type: type, off: [o.id], troops: troops || 5000, max: troops || 5000, morale: 80, food: 5000, gold: gold || 0, cargo: null, status: null, stT: 0, done: false, moved: false, mp: 0, home: b.id, ox: -1, oy: -1, omp: 0, born: -9, ai: null, dest: -1 };
    o.unit = u.id; u.mp = uMaxMp(u); addUnit(u); return u;
  }
  var F0 = field(4);
`;

console.log('A 시설 파괴 없음(24)');
{
  const a = run(mk(), PRE + `
    var eb = facBases(FOE).filter(function (b) { return b.kind === 'city' && b.plots.some(function (p) { return p.fac; }); })[0], p = eb.plots.filter(function (x) { return x.fac; })[0];
    var free = nbrs(p.c, p.r).filter(function (n) { var k = K(n[0], n[1]); return !UAT[k] && BAT[k] === undefined && moveCost({ type: 'spear', off: [G.factions[ME].lord], f: ME }, n[0], n[1]) < 99; })[0];
    var u = mkU(ME, 'spear', free[0], free[1]); var t1 = attackTargets(u).map(function (t) { return t.kind; });
    placeUnit(u, p.c, p.r); var t2 = attackTargets(u).map(function (t) { return t.kind; }), under = facUnder(u);
    var fire = ployTargets(Object.assign(u, { morale: 100 }), PLOYS[0]).length;
    placeUnit(u, free[0], free[1]); var fire2 = ployTargets(u, PLOYS[0]).some(function (t) { return t.c === p.c && t.r === p.r; });
    var hp0 = p.fac.hp; setFire(p.c, p.r, 3); var k = K(p.c, p.r);
    return { t1: t1, t2: t2, under: under, fire2: fire2, hp0: hp0, fires: G.fires[k] };`);
  ok(a.t1.indexOf('fac') < 0 && a.t2.indexOf('fac') < 0 && a.under === null, `부대는 옆 칸의 시설도, 올라선 시설도 치지 못한다(대상 ${JSON.stringify(a.t1)} · ${JSON.stringify(a.t2)})`);
  ok(a.fire2 === true && a.fires === 3, '화공은 전처럼 남의 시설 칸에 지를 수 있다(불이 시설을 태우는 것은 그대로)');
}

console.log('B 충차 · 벽력거(31 · 37)');
{
  const b = run(mk(), PRE + `
    var out = { def: UNIT_TYPES.ram.def, vs: VS_TYPE.ram, k: RAM_K.baseCounter, rg0: 0, rg1: 0 };
    var a = mkU(FOE, 'spear', F0[0], F0[1], 6000), ram = mkU(ME, 'ram', F0[0] + 1, F0[1], 6000), sp = mkU(ME, 'spear', F0[0] - 1, F0[1], 6000);
    // 같은 부대가 충차와 창병을 칠 때의 예상 피해(주사위 없이)
    out.toRam = Math.round(dmgUU(a, ram, 1, false)); out.toSpear = Math.round(dmgUU(a, sp, 1, false));
    out.rg0 = uRange(ram); techOf(ME).done.treb = 1; out.rg1 = uRange(ram);
    // 성의 반격: 충차는 절반
    var eb = facBases(FOE).filter(function (x) { return x.kind === 'city'; })[0]; eb.troops = 20000; eb.dur = eb.maxDur;
    out.cbRam = Math.round(dmgBU(eb, ram) * RAM_K.baseCounter); out.cbSpear = dmgBU(eb, sp);
    var spot = nbrs(eb.c, eb.r).filter(function (n) { var k = K(n[0], n[1]); return !UAT[k] && BAT[k] === undefined && terr(n[0], n[1]) !== 'm' && terr(n[0], n[1]) !== 's'; })[0];
    delete techOf(ME).done.treb; placeUnit(ram, spot[0], spot[1]); ram.born = -9; var t0 = ram.troops, r1 = unitAttack(ram, { kind: 'base', b: eb, c: eb.c, r: eb.r });
    out.counter = r1.counter; out.lost = t0 - (UMAP[ram.id] ? ram.troops : 0); out.dur = r1.dur;
    // 세 칸 밖에서: 벽력거만
    techOf(ME).done.treb = 1; var far = null; for (var rr = eb.r - 4; rr <= eb.r + 4 && !far; rr++) for (var cc = eb.c - 4; cc <= eb.c + 4 && !far; cc++) { var kk = K(cc, rr); if (inMap(cc, rr) && hdist(cc, rr, eb.c, eb.r) === 3 && !UAT[kk] && BAT[kk] === undefined && terr(cc, rr) !== 'm' && terr(cc, rr) !== 's' && terr(cc, rr) !== 'w') far = [cc, rr]; }
    placeUnit(ram, far[0], far[1]); ram.done = false; var ts = attackTargets(ram).filter(function (t) { return t.kind === 'base' && t.b === eb; }); out.far = ts.length ? ts[0].d : 0;
    // 세 칸 밖의 노병은 되쏘지 못한다(두 칸이면 되쏜다)
    var bw = mkU(FOE, 'bow', F0[0] + 2, F0[1] + 3, 6000), r3 = mkU(ME, 'ram', F0[0] - 1, F0[1] + 3, 6000); out.bd3 = hdist(bw.c, bw.r, r3.c, r3.r); out.ex3 = Math.round(attackExpect(r3, bw).recv); var q3 = unitAttack(r3, { kind: 'unit', u: bw, c: bw.c, r: bw.r }); out.cnt3 = q3.counter || 0;
    placeUnit(r3, F0[0], F0[1] + 3); r3.done = false; out.bd2 = hdist(bw.c, bw.r, r3.c, r3.r); out.ex2 = Math.round(attackExpect(r3, bw).recv); var q2 = unitAttack(r3, { kind: 'unit', u: bw, c: bw.c, r: bw.r }); out.cnt2 = q2.counter || 0;
    var d0 = eb.dur, t1 = ram.troops, r2 = unitAttack(ram, { kind: 'base', b: eb, c: eb.c, r: eb.r }); out.farDur = d0 - eb.dur; out.farCounter = r2.counter || 0; out.farLost = t1 - ram.troops;
    return out;`);
  const ratio = b.toRam / b.toSpear;
  ok(b.def === 0.95 && b.vs === 1.1 && ratio >= 1.05 && ratio <= 1.3, `같은 부대에게 충차가 받는 피해는 창병의 ${ratio.toFixed(2)}배(${b.toRam} : ${b.toSpear}) — 0.34 까지는 약 1.86배(방어 0.70 · 근접 1.3)`);
  ok(b.k === 0.5 && Math.abs(b.counter - b.cbRam) <= Math.max(60, b.cbRam * 0.25) && b.lost === b.counter, `성의 반격: 충차 ${b.counter}(어림 ${b.cbRam}) — 같은 자리의 창병이면 ${b.cbSpear} 안팎`);
  ok(b.bd3 === 3 && b.ex3 === 0 && b.cnt3 === 0 && b.bd2 === 2 && b.ex2 > 0 && b.cnt2 > 0, `세 칸 밖에서 맞은 노병은 되쏘지 못한다(두 칸이면 되쏜다 — 반격 ${b.cnt2})`);
  ok(b.rg0 === 1 && b.rg1 === 3 && b.far === 3 && b.farDur > 0 && b.farCounter === 0 && b.farLost === 0, `벽력거의 사거리 3 — 세 칸 밖에서 성의 내구 −${b.farDur}, 반격 없음`);
}

console.log('C 큰 산 너머(45)');
{
  const c = run(mk(), PRE + `
    var out = { straight: null, bent: null, flat: losBlocked(F0[0], F0[1], F0[0] + 2, F0[1]) };
    // 지도에서 찾는다: 곧은 줄 — 가운데 한 칸이 산 · 비스듬한 줄 — 사이 두 칸이 모두 산 / 하나만 산
    function land(c, r) { var t = terr(c, r); return inMap(c, r) && t !== 'm' && t !== 's' && t !== 'x' && t !== 'w' && BAT[K(c, r)] === undefined; }
    for (var r = 2; r < H - 2 && !(out.straight && out.bent && out.half); r++) for (var c = 2; c < W - 2; c++) {
      if (!land(c, r)) continue;
      for (var rr = r - 2; rr <= r + 2; rr++) for (var cc = c - 2; cc <= c + 2; cc++) {
        if (!land(cc, rr) || hdist(c, r, cc, rr) !== 2) continue;
        var mid = nbrs(c, r).filter(function (n) { return hdist(n[0], n[1], cc, rr) === 1; }), m = mid.filter(function (n) { return terr(n[0], n[1]) === 'm'; }).length;
        if (mid.length === 1 && m === 1 && !out.straight) out.straight = [c, r, cc, rr];
        if (mid.length === 2 && m === 2 && !out.bent) out.bent = [c, r, cc, rr];
        if (mid.length === 2 && m === 1 && !out.half) out.half = [c, r, cc, rr];
      }
    }
    function shoot(P, type) { var a = mkU(ME, type, P[0], P[1]), e = mkU(FOE, 'spear', P[2], P[3]); var can = attackTargets(a).some(function (t) { return t.kind === 'unit' && t.u === e; }), aim = aimInRange(a, e), tac = (TACTICS[type] || []).length ? tacticTargets(a, TACTICS[type][0]).some(function (t) { return t.u === e; }) : null, sk0 = off(a.off[0]).sk, ploy = (off(a.off[0]).sk = '원모', ployTargets(Object.assign(a, { morale: 100 }), PLOYS[1]).some(function (t) { return t.u === e; })); off(a.off[0]).sk = sk0; removeUnit(a); removeUnit(e); off(a.off[0]).unit = null; off(e.off[0]).unit = null; return [can, aim, tac, ploy]; }
    out.bowS = out.straight ? shoot(out.straight, 'bow') : null; out.bowB = out.bent ? shoot(out.bent, 'bow') : null; out.bowH = out.half ? shoot(out.half, 'bow') : null;
    techOf(ME).done.treb = 1; out.ramS = out.straight ? shoot(out.straight, 'ram') : null;
    return out;`);
  ok(c.flat === false && c.straight && c.bent && c.half, '지도에 산 너머의 자리가 있다(곧은 줄 · 비스듬한 줄 · 한쪽만 산)');
  ok(c.bowS && c.bowS[0] === false && c.bowS[1] === false && c.bowS[2] === false && c.bowB && c.bowB[0] === false, `노병은 큰 산 너머(사이 칸이 모두 산)를 쏘지 못한다 — 통상 · 공격 명령 · 전법(${JSON.stringify(c.bowS)})`);
  ok(c.bowH && c.bowH[0] === true, '사이 두 칸 가운데 하나만 산이면 쏜다');
  ok(c.bowS && c.bowS[3] === true && c.ramS && c.ramS[0] === true, '계략(원모 — 사거리 2)은 넘어가고, 벽력거는 넘겨 던진다');
}

console.log('D 불길(44)');
{
  const d = run(mk(), PRE + `
    var out = {}, c0 = F0[0] - 3, r0 = F0[1];
    var u = mkU(ME, 'spear', c0, r0, 5000); u.morale = 80;
    // 불의 벽 두 줄(돌아갈 수 없게) 너머의 불 칸에 선다 — 지나가는 불 2 + 멈춘 불 1
    for (var fr = r0 - 4; fr <= r0 + 4; fr++) { setFire(c0 + 1, fr, 3); setFire(c0 + 2, fr, 3); } setFire(c0 + 3, r0, 3);
    u.mp = 30; var rc = unitReach(u); out.costFire = rc.cost[K(c0 + 1, r0)]; out.costPlain = MOVE_COST.p[0];
    var path = pathFromReach(rc, u, c0 + 3, r0); out.path = path.map(function (k) { return [k % W, (k - k % W) / W, !!G.fires[k]]; });
    var nHot = path.filter(function (k, i) { return G.fires[k] && i < path.length - 1; }).length, stop = G.fires[path[path.length - 1]] ? 1 : 0;
    var res = unitMove(u, c0 + 3, r0, rc); out.res = { burn: res.burn, burnM: res.burnM, hot: (res.hot || []).length, dead: !!res.dead }; out.want = nHot * FIRE_K.pass + stop * FIRE_K.stop; out.wantM = nHot * FIRE_K.passM;
    out.after = [u.troops, u.morale, u.ox >= 0]; var un = unitUndoMove(u); out.undo = [un, u.troops, u.morale, u.c, u.r];
    // 병력이 적으면: 전멸하지 않는다
    u.troops = 180; u.done = false; u.mp = 30; var r2 = unitMove(u, c0 + 3, r0, unitReach(u)); out.small = [r2.burn, u.troops, !!UMAP[u.id]];
    // 염제
    var v = mkU(ME, 'spear', c0 - 1, r0 + 2, 5000); off(v.off[0]).sk = '염제'; v.mp = 30; var r3 = unitMove(v, c0 + 1, r0 + 2, unitReach(v)); out.god = [r3.burn || 0, v.troops];
    out.K = FIRE_K; return out;`);
  ok(d.costFire === d.costPlain + d.K.mp, `불 칸의 이동 비용 ${d.costPlain} → ${d.costFire}`);
  ok(d.res.burn === d.want && d.res.burn > 0 && d.res.burnM === d.wantM && d.after[0] === 5000 - d.want && d.after[1] === 80 - d.wantM && !d.res.dead, `불길을 지나 불 칸에 멈춤: 병력 −${d.res.burn}(지나간 칸마다 ${d.K.pass} · 멈춘 칸 ${d.K.stop}) · 기력 −${d.res.burnM}`);
  ok(d.after[2] === true && d.undo[0] === true && d.undo[1] === 5000 && d.undo[2] === 80, `이동을 취소하면 병력 · 기력도 되돌아온다(${d.undo[1]} · ${d.undo[2]})`);
  ok(d.small[1] === d.K.keep && d.small[2] === true, `이 피해로는 전멸하지 않는다(180명 → ${d.small[1]}명)`);
  ok(d.god[0] === 0 && d.god[1] === 5000, '염제은 불길에 다치지 않는다');
}

console.log('E 군자금(43)');
{
  const e = run(mk(), PRE + `
    var out = { K: WAR_K }, c0 = F0[0], r0 = F0[1];
    var b0 = facBases(ME)[0], o0 = idleOfficers(b0).filter(function (x) { return !isLord(x); })[0]; b0.gold = 5000; b0.troops = 30000; b0.w.spear = 30000; b0.food = 90000; G.factions[ME].ap = 200;
    var dp = cmdDeploy(b0, { type: 'spear', ids: [o0.id], troops: 3000, food: 3000, gold: 700 }); out.deploy = [dp.ok, dp.unit ? dp.unit.gold : -1, b0.gold]; _used[o0.id] = 1;
    var u = dp.unit; placeUnit(u, c0, r0); u.done = false; u.born = -9; u.morale = 60; o0.sk = '토목';                    // v0.41: 토목이면 바로 선다(날이 걸리는 것은 tests/v41.js)
    out.err0 = [warErr(u, 'camp'), warErr(u, 'tower'), warErr(u, 'cheer'), warErr(u, 'forage')];
    var f0 = u.food, ch = cmdWar(u, 'cheer'), fg = cmdWar(u, 'forage'); out.cheer = [ch.ok, u.morale, u.gold, u.done, cmdWar(u, 'cheer').ok]; out.forage = [fg.ok, u.food - f0, u.gold, cmdWar(u, 'forage').ok];
    u.gold = 800; var cp = cmdWar(u, 'camp'); out.camp = [cp.ok, u.done, u.gold, !!campOf(u), G.works.length, warErr(Object.assign({}, u, { done: false }), 'camp')];
    // 진 안에서: 받는 피해 ×campDef · 차례마다 기력
    var e1 = mkU(FOE, 'spear', c0 + 1, r0, 5000); var inCamp = defMods(u, 1000, 'normal'); var w0 = G.works[0]; workRemove(w0); var noCamp = defMods(u, 1000, 'normal'); workAdd('camp', ME, c0, r0); out.def = [inCamp, noCamp];
    u.morale = 50; phaseStart(ME); out.rest = u.morale;
    // 망루: 옆의 빈 땅(가장 가까운 적 쪽) · 길을 막는다 · 차례마다 쏜다
    u.done = false; u.gold = 900; var sp = towerSpot(u), tw = cmdWar(u, 'tower'); out.tower = [tw.ok, tw.c, tw.r, sp, hdist(tw.c, tw.r, e1.c, e1.r), u.gold, u.done, worksOf(ME, 'tower').length];
    var T = worksOf(ME, 'tower')[0], tk = K(T.c, T.r); out.block = [moveCost(e1, T.c, T.r), !!unitReach(Object.assign(e1, { mp: 99 })).cost[tk], canPushInto(T.c, T.r, e1)];
    EVQ.length = 0; var t0 = e1.troops; phaseStart(ME); out.shot = [t0 - e1.troops, EVQ.filter(function (x) { return x.t === 'tower'; }).length]; var t1 = e1.troops; phaseStart(FOE); out.notMine = t1 - e1.troops;
    // 적이 친다: 내구가 깎이고 무너진다 · 반격 없음 · AI 는 칠 것이 없으면 망루를 친다
    removeUnit(e1); off(e1.off[0]).unit = null; var e2 = mkU(FOE, 'spear', T.c + (T.c >= u.c ? 1 : -1), T.r, 6000); if (hdist(e2.c, e2.r, T.c, T.r) !== 1 || hdist(e2.c, e2.r, u.c, u.r) < 2) { var q = nbrs(T.c, T.r).filter(function (n) { return !UAT[K(n[0], n[1])] && hdist(n[0], n[1], u.c, u.r) >= 2 && terr(n[0], n[1]) === 'p'; })[0]; placeUnit(e2, q[0], q[1]); }
    var ts = attackTargets(e2).filter(function (t) { return t.kind === 'work'; }); out.tgt = ts.length; var h0 = T.hp, et = e2.troops, ra = unitAttack(e2, ts[0]); out.hit = [ra.ok, ra.dmg, h0 - T.hp, et - e2.troops, ra.tk, ra.tname];
    e2.done = false; e2.mp = uMaxMp(e2); removeUnit(u); off(u.off[0]).unit = null; T.hp = 50; var n0 = G.works.length; aiUnitAct(e2); out.ai = [n0 - G.works.length, !!WAT[tk]];
    // 저장 · 열기 / 남의 진에 들어서면 사라진다 / 옛 저장
    workAdd('tower', ME, c0 + 3, r0 + 3); var s = serialize(); deserialize(s); out.load = [G.works.length, !!WAT[K(c0 + 3, r0 + 3)], !!WAT[K(c0, r0)]];
    var e3 = G.units.filter(function (x) { return x.f === FOE; })[0]; e3.done = false; e3.mp = 99; placeUnit(e3, c0 + 1, r0 + 1 - 1 + 1); var rr = unitMove(e3, c0, r0, unitReach(e3)); out.raze = [rr.ok, moveCost(e3, c0, r0), !!WAT[K(c0, r0)]];
    var j = JSON.parse(serialize()); delete j.works; deserialize(JSON.stringify(j)); out.old = [Array.isArray(G.works), G.works.length, Object.keys(WAT).length];
    return out;`);
  const K = e.K;
  ok(e.deploy[0] === true && e.deploy[1] === 700 && e.deploy[2] === 4300, `싸우는 부대도 출진할 때 금을 싣는다(700 — 성의 금 5,000 → ${e.deploy[2]})`);
  ok(e.err0.join('|') === '|||' , `금이 있으면 넷 다 할 수 있다(${JSON.stringify(e.err0)})`);
  ok(e.cheer[0] && e.cheer[1] === 60 + K.cheerM && e.cheer[2] === 700 - K.cheer - K.forage && e.cheer[3] === false && e.cheer[4] === false, `독려: 금 ${K.cheer} → 기력 +${K.cheerM} · 행동을 쓰지 않는다 · 턴에 한 번`);
  ok(e.forage[0] && e.forage[1] === K.forage * K.forageK && e.forage[2] === 700 - K.cheer - K.forage && e.forage[3] === false, `징발: 금 ${K.forage} → 병량 +${K.forage * K.forageK} · 턴에 한 번`);
  ok(e.camp[0] && e.camp[1] === true && e.camp[2] === 800 - K.camp && e.camp[3] && e.camp[4] === 1 && /이미 진/.test(e.camp[5]), `진: 금 ${K.camp} · 그 턴의 행동을 마친다 · 같은 칸에 또 치지 못한다`);
  ok(e.def[0] === Math.round(1000 * K.campDef) && e.def[1] === 1000 && e.rest === 50 + K.campMorale, `진 안에서 받는 피해 ×${K.campDef} · 차례마다 기력 +${K.campMorale}`);
  ok(e.tower[0] && e.tower[4] === 1 && e.tower[5] === 900 - K.tower && e.tower[6] === true && e.tower[7] === 1 && JSON.stringify(e.tower[3]) === JSON.stringify([e.tower[1], e.tower[2]]), `망루: 금 ${K.tower} · 가장 가까운 적 쪽의 옆 칸 ${JSON.stringify(e.tower[3])}`);
  ok(e.block[0] === 99 && e.block[1] === false && e.block[2] === false, '망루가 선 칸은 지나지도 밀려 들어가지도 못한다');
  ok(e.shot[0] >= K.towerDmg[0] && e.shot[0] <= K.towerDmg[1] && e.shot[1] === 1 && e.notMine === 0, `망루는 제 세력의 차례마다 ${K.towerRange}칸 안의 적을 쏜다(여럿을 한꺼번에 쏘는 것은 v41) (−${e.shot[0]})`);
  ok(e.tgt === 1 && e.hit[0] && e.hit[1] > 0 && e.hit[2] === e.hit[1] && e.hit[3] === 0 && e.hit[4] === 'work' && e.hit[5] === '망루', `적이 망루를 친다: 내구 −${e.hit[1]} · 반격 없음`);
  ok(e.ai[0] === 1 && e.ai[1] === false, 'AI 부대는 칠 부대 · 성이 없으면 닿는 망루를 부순다');
  ok(e.load[0] === 2 && e.load[1] && e.load[2], '저장하고 열어도 진 · 망루가 그대로다');
  ok(!e.raze[0] && e.raze[1] === 99 && e.raze[2] === true, '남의 진에는 들어설 수 없고, 진은 그대로 남는다(v0.41 — 쳐서 부순다)');
  ok(e.old[0] && e.old[1] === 0 && e.old[2] === 0, '옛 저장(진 · 망루가 없던 판)을 열면 빈 목록으로 채운다');
}

console.log(`\nv35: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
