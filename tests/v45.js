// v0.45 — 규칙 시험: 수군과 교주(95 · 103).   node tests/v45.js      (SRC=<소스 폴더> · OLD=<0.44 의 소스 폴더, 없으면 build/logs/v045/src044> · LONG=1 이면 판을 더 돌린다)
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src'), OLD = process.env.OLD || path.join(base, 'build/logs/v045/src044');
const INV = fs.readFileSync(path.join(__dirname, 'sim.js'), 'utf8').match(/function invariants\(\)[\s\S]*?\n}\nfunction summary/)[0].replace(/\nfunction summary$/, '').replace("t === 's' || t === 'x'", "(t === 's' && !(typeof WTR !== 'undefined' && WTR[K(u.c, u.r)])) || t === 'x'");
function mk(r) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx); for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(r || root, f), 'utf8'), ctx, { filename: f });
  vm.runInContext(INV + `
  function P(n) { return G.officers.filter(function (o) { return o.n === n; })[0]; }
  function start(sc) { scenarioUse(sc || '207'); newGame(0, 11, sc || '207'); G.peace.until = 0; EVQ.length = 0; if (typeof HIST_K !== 'undefined') HIST_K.on = 0; }
  function U(f, k, type, names, n, ship) { var os = names.map(function (x) { var o = P(x); if (o.unit !== null) { var u0 = UMAP[o.unit]; if (u0) removeUnit(u0); } o.st = 'active'; o.f = f; o.unit = null; return o; }), u = { id: G.nextUnit++, f: f, c: k % W, r: (k - k % W) / W, type: type || 'spear', off: os.map(function (o) { return o.id; }), troops: n || 8000, max: n || 8000, morale: 100, food: 90000, gold: 0, cargo: null, status: null, stT: 0, done: false, moved: false, mp: 0, home: 0, ox: -1, oy: -1, omp: 0, born: 0, ai: null, dest: -1 }; if (ship) u.ship = ship; os.forEach(function (o) { o.unit = u.id; }); u.mp = uMaxMp(u); addUnit(u); return u; }
  var _rm = removeUnit; removeUnit = function (u) { _rm(u); if (T_FREE) u.off.forEach(function (i) { var o = off(i); if (o && o.unit === u.id) o.unit = null; }); }; var T_FREE = false;
  function lake(n) { return MAPDATA.wn[n].filter(function (k) { return WTR[k] === 2 && nbrs(k % W, (k - k % W) / W).every(function (q) { return WTR[K(q[0], q[1])]; }); }); }
  function step(k, d) { return NBR[k * 6 + d]; }`, ctx);
  return ctx;
}
let pass = 0, fail = 0;
function ok(c, msg) { if (c) { pass++; if (process.env.V) console.log('  ✓ ' + msg); } else { fail++; console.log('  ✗ ' + msg); } }
const run = (code, ctx) => JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)), C = mk(), hasOld = fs.existsSync(path.join(OLD, 'mapdata.js')), O = hasOld ? mk(OLD) : null;

console.log('A 지도');
{
  const a = run(`var n = G; return { W: W, H: H, b: MAPDATA.bases.map(function (b) { return b.n; }), port: MAPDATA.bases.filter(function (b, i) { return PORT[i] >= 0; }).map(function (b) { return b.n; }), far: (function () { var n = 0; for (var k = 0; k < NHEX; k++) if (TCH[k] === 115 && !WTR[k]) n++; return n; })(), wet: (function () { var n = 0; for (var k = 0; k < NHEX; k++) if (WTR[k]) n++; return n; })(),
    join: [['양양', '건업'], ['강릉', '시상'], ['회계', '남해'], ['남해', '교지'], ['창오', '남해'], ['장사', '오'], ['수춘', '건업']].map(function (p) { return p.join('-') + ':' + sameWater({ id: baseByName(p[0]) }, { id: baseByName(p[1]) }); }),
    sea: ADJ[baseByName('남해')].filter(function (e) { return e.sea; }).length, plots: ['교지', '남해', '창오'].map(function (n) { return MAPDATA.plots[n].length; }) };`, C);
  ok(a.W === 220 && a.H === 282 && a.b.length === 59 && a.b.slice(50, 53).join() === '창오,남해,교지', '220 × 282칸 · 거점 59(v0.53) — 교주의 셋은 쉰하나째부터'); ok(a.join.every(x => /true$/.test(x)), '뱃길로 이어진다: ' + a.join.join(' '));
  ok(a.port.length >= 18 && ['양양', '강릉', '강하', '시상', '건업', '오', '회계', '장사', '남해', '교지', '창오'].every(n => a.port.includes(n)), '나루가 있는 도시 ' + a.port.length + '곳: ' + a.port.join(' ')); ok(a.far > 2000 && a.wet > 3000, `배로 다니는 물 ${a.wet}칸 · 먼바다 ${a.far}칸은 닫혀 있다`); ok(a.sea === 3 && a.plots.join() === '13,13,10', '남해의 뱃길 셋(v0.53: 동야) · 부지 13 · 13 · 10');
  if (O) {
    const o = run(`return { t: MAPDATA.t, road: MAPDATA.road, b: MAPDATA.bases.map(function (b) { return [b.n, b.c, b.r].join(); }), plots: MAPDATA.plots, e: MAPDATA.edges }`, O), n = run(`return { t: MAPDATA.t, road: MAPDATA.road, b: MAPDATA.bases.map(function (b) { return [b.n, b.c, b.r].join(); }), plots: MAPDATA.plots, e: MAPDATA.edges }`, C);
    let ch = {}, cnt = 0; for (let k = 0; k < o.t.length; k++) if (o.t[k] !== n.t[k]) { const q = o.t[k] + '→' + n.t[k]; ch[q] = (ch[q] || 0) + 1; cnt++; }
    ok(o.b.every((x, i) => n.b[i] === x) && Object.keys(o.plots).every(k => JSON.stringify(o.plots[k]) === JSON.stringify(n.plots[k])) && o.e.every((x, i) => JSON.stringify(x) === JSON.stringify(n.e[i])), '옛 거점 · 부지 · 길의 번호와 자리가 그대로다'); ok(Object.keys(ch).every(q => /→[sw]$/.test(q) || /^x/.test(q) || (/^(h→p|m→h)$/.test(q) && ch[q] <= 10)) && Object.keys(ch).filter(q => !/^x/.test(q)).reduce((s, q) => s + ch[q], 0) < 300, `옛 칸 ${cnt}곳만 바뀌었다 — 물이 되었거나 변경에서 열린 것뿐(v0.53: 새 도시의 둘레 열한 칸은 구릉을 고름) ${JSON.stringify(ch)}`);
  }
}

console.log('B 이동');
{
  const b = run(`start(); var L = lake('운몽택'), k = L[Math.floor(L.length / 2)], u = U(2, k, 'spear', ['황조'], 5000), rc = unitReach(u), m = 0, bad = 0, x; for (x in rc.stop) { var p = pathFromReach(rc, u, +x % W, (+x - +x % W) / W), s = 0; for (var i = 0; i < p.length; i++) s += stepCost(u, p, i); if (s !== rc.cost[x]) bad++; if (WTR[x]) m = Math.max(m, hdist(u.c, u.r, +x % W, (+x - +x % W) / W)); }
    var out = { mp: u.mp, far: m, bad: bad, n: Object.keys(rc.stop).length }; removeUnit(u);
    var h = U(2, k, 'cav', ['문빙'], 5000); out.cav = [h.mp, navX(h, k, step(k, 0))]; removeUnit(h); var t = U(2, k, 'spear', ['황조'], 5000, 's3'); out.s3 = navX(t, k, step(k, 0)); removeUnit(t);
    var shore = -1, land = -1; for (var q = 0; q < NHEX && shore < 0; q++) if (WTR[q] === 1 && !RDB[q]) for (var d = 0; d < 6; d++) { var z = step(q, d); if (z >= 0 && TCH[z] === 112 && !RDB[z] && BAT[z] === undefined) { shore = q; land = z; } }
    var g = U(2, land, 'spear', ['황조'], 5000); out.on = moveCost(g, shore % W, (shore - shore % W) / W) + navX(g, land, shore); out.off = moveCost(g, land % W, (land - land % W) / W) + navX(g, shore, land); removeUnit(g);
    var a = G.bases[baseByName('양양')], z2 = G.bases[baseByName('건업')], sp = deploySpot(a, z2), v = U(2, K(sp[0], sp[1]), 'spear', ['황조'], 5000), pa = marchPath(v, K(z2.c, z2.r)); out.water = pa.filter(function (x) { return WTR[x]; }).length; out.len = pa.length; out.turns = marchTurns(v, pa); v.done = false;
    var sim = 0; G.bases.forEach(function (b) { if (b.owner !== 2) b.owner = 2; }); while (alive(v) && sim < 60) { sim++; v.done = false; v.mp = uMaxMp(v); v.dest = K(z2.c, z2.r); unitMarch(v); } out.sim = sim; return out;`, C);
  ok(b.bad === 0 && b.n > 20, `갈 수 있는 칸 ${b.n}곳의 값이 길을 따라 더한 값과 같다`); ok(b.far === b.mp, `물 위에서는 한 칸에 1 — 이동력 ${b.mp} 로 ${b.far}칸(큰길의 두 배)`); ok(b.s3 === 1 && b.cav[1] === 1, '누선 · 기병은 한 칸에 1 더 든다'); ok(b.on === 6 && b.off === 5, `배에 오르기 ${b.on} · 평지에 내리기 ${b.off}`);
  ok(b.water > b.len * 0.5 && Math.abs(b.sim - b.turns) <= 1, `양양에서 건업까지 ${b.len}칸 가운데 ${b.water}칸이 뱃길 — ${b.turns}턴으로 어림, 실제 ${b.sim}턴`);
}

console.log('C 물 위의 싸움');
{
  const c = run(`start(); var L = lake('운몽택'), k = L[Math.floor(L.length / 2)], k2 = step(k, 0), o = {}, a, d; function T(n1, s1, n2, s2, t1, t2) { a = U(4, k, t1 || 'spear', [n1], 8000, s1); d = U(0, k2, t2 || 'spear', [n2], 8000, s2); var v = attackExpect(a, d), r = [uApt(a), uApt(d), Math.round(v.dealt), Math.round(v.recv), terrMods(a, d, false).map(function (m) { return m.k; }).join()]; removeUnit(a); removeUnit(d); return r; }
    o.gn = T('감녕', 's1', '장료', 's1'); o.gn2 = T('감녕', 's1', '하후돈', 's1'); o.tri = [T('감녕', 's2', '감녕', 's3').length ? 0 : 0]; o.a23 = T('여몽', 's2', '하후돈', 's3')[4]; o.a31 = T('여몽', 's3', '하후돈', 's1')[4]; o.a12 = T('여몽', 's1', '하후돈', 's2')[4]; o.a32 = T('여몽', 's3', '하후돈', 's2')[4];
    o.type = [T('여몽', 's1', '하후돈', 's1', 'spear', 'cav')[2], T('여몽', 's1', '하후돈', 's1', 'halberd', 'spear')[2], T('여몽', 's1', '하후돈', 's1', 'spear', 'spear')[2]]; o.tr = T('여몽', 's1', '하후돈', 's1', 'spear', 'trans')[2];
    a = U(4, k, 'spear', ['여몽'], 8000, 's3'); o.rg = uRange(a); o.base3 = durDmgUB(a); removeUnit(a); a = U(4, k, 'spear', ['여몽'], 8000); o.rg1 = uRange(a); o.base1 = durDmgUB(a); removeUnit(a); a = U(4, k, 'bow', ['여몽'], 8000); o.rgb = uRange(a); removeUnit(a);
    o.apt = ['감녕', '주유', '여몽', '조조', '장료', '하후돈', '제갈량', '사섭'].map(function (n) { return n + navApt(P(n)); }).join(' '); var cnt = {}; G.officers.forEach(function (x) { var q = navApt(x); cnt[q] = (cnt[q] || 0) + 1; }); o.cnt = cnt; return o;`, C);
  ok(c.gn[0] === 'S' && c.gn2[1] === 'D' && c.gn2[2] > c.gn2[3] * 2.2, `감녕(S)이 하후돈(D)을 물에서 치면 ${c.gn2[2]} : ${c.gn2[3]}`); ok(/몽충이 누선/.test(c.a23) && /누선이 주가/.test(c.a31) && /주가가 몽충/.test(c.a12) && !c.a32, '몽충 → 누선 → 주가 → 몽충'); ok(c.type[0] === c.type[1] && c.type[1] === c.type[2] && c.tr > c.type[2] * 1.5, '물 위에서는 병과의 물고 물림이 없다 · 짐배는 약하다'); ok(c.rg === 2 && c.rg1 === 1 && c.rgb === 2 && c.base3 > c.base1 * 3, `누선은 두 칸까지 쏘고 성도 친다(${c.base1} → ${c.base3})`); ok(/감녕S 주유S 여몽A/.test(c.apt) && /하후돈D/.test(c.apt), '수군 적성 ' + c.apt + ' · ' + JSON.stringify(c.cnt));
  const e = run(`start(); var q, land = -1, sh = -1; for (q = 0; q < NHEX && sh < 0; q++) if (WTR[q] && !G.fires[q]) for (var d = 0; d < 6; d++) { var z = step(q, d); if (z >= 0 && TCH[z] === 112 && BAT[z] === undefined && !UAT[z] && !PAT[z] && ELV[z] === ELV[q]) { sh = q; land = z; } }
    var a = U(4, sh, 'spear', ['여몽'], 8000), d2 = U(0, land, 'spear', ['장료'], 8000), o = { k1: terrMods(a, d2, false).map(function (m) { return m.k + m.m; }), k2: terrMods(d2, a, false).map(function (m) { return m.k + m.m; }), k3: terrMods(d2, a, true).map(function (m) { return m.k; }), t: tacticList(a).map(function (t) { return t.id; }), tl: tacticList(d2).map(function (t) { return t.id; }) }; a.ship = 's3'; o.k4 = terrMods(a, d2, false).map(function (m) { return m.m; }); return o;`, C);
  ok(/배에서 뭍으로0.75/.test(e.k1.join()) && /뭍에서 물 위/.test(e.k2.join()) && !e.k3.length && e.k4[0] === 0.95, '배에서 뭍으로 −25%(누선 −5%) · 뭍에서 물 위로 −20%(쏘면 그대로)'); ok(e.t.join() === 'hwaseon,jeophyeon' && e.tl[0] === 'dolchul', '배를 탔으면 배의 전법(주가는 충각을 못 쓴다), 뭍에서는 병과의 전법');
}

console.log('D 배의 전법 · 불');
{
  const d = run(`T_FREE = true; var o = { fire: 0, spread: 0, out: 0, ram: 0, pushed: 0, gain: 0, prize: 0, n: 0, bad: [] };
    for (var s = 0; s < 40; s++) { start(); G.seed = 1000 + s * 77; var L = lake('운몽택'), k = L[(s * 7) % L.length], k2 = step(k, 0), k3 = step(k2, 0); if (!WTR[k2] || !WTR[k3]) continue; o.n++;
      var a = U(4, k, 'spear', ['감녕'], 9000, 's2'), b = U(0, k2, 'spear', ['장료'], 9000), c = U(0, k3, 'spear', ['우금'], 9000), T = {}; TACTICS.ship.forEach(function (t) { T[t.id] = t; });
      var r = unitTactic(a, T.hwaseon, { kind: 'unit', u: b, c: b.c, r: b.r }); if (r.ok && !r.fail) { if (G.fires[K(b.c, b.r)]) o.fire++; roundEnd(); if (alive(c) && G.fires[K(c.c, c.r)]) o.spread++; var kb = K(b.c, b.r), dst = nbrs(b.c, b.r).filter(function (q) { return WTR[K(q[0], q[1])] && !UAT[K(q[0], q[1])] && !G.fires[K(q[0], q[1])]; })[0]; if (dst && G.fires[kb] && alive(b)) { placeUnit(b, dst[0], dst[1]); roundEnd(); if (!G.fires[kb]) o.out++; else o.bad.push('불이 남음'); } }
      if (!alive(a)) continue; a.done = false; a.morale = 100; if (alive(b)) removeUnit(b); if (alive(c)) removeUnit(c); placeUnit(a, k % W, (k - k % W) / W); var e = U(0, k2, 'spear', ['장료'], 9000, 's3'); r = unitTactic(a, T.chunggak, { kind: 'unit', u: e, c: e.c, r: e.r }); if (r.ok && !r.fail) { o.ram++; if (r.pushed || r.slam) o.pushed++; }
      if (!alive(a)) continue; if (alive(e)) removeUnit(e); a.done = false; a.morale = 100; a.troops = 5000; a.max = 9000; a.ship = 's1'; e = U(0, k2, 'spear', ['우금'], 500, 's3'); r = unitTactic(a, T.jeophyeon, { kind: 'unit', u: e, c: e.c, r: e.r }); if (r.ok && !r.fail) { if (r.gain) o.gain++; if (r.killed && a.ship === 's3') o.prize++; }
      var iv = invariants(); if (iv.length) o.bad.push(iv[0]); }
    T_FREE = false; return o;`, C);
  ok(d.fire > 15 && d.spread > 0 && d.out > 5, `화선 ${d.fire}번 불이 붙음 · 곁의 배로 옮겨 붙음 ${d.spread} · 떠난 자리의 불은 꺼짐 ${d.out}`); ok(d.ram > 15 && d.pushed === d.ram, `충각 ${d.ram}번 모두 밀어내거나 막혀 더 아프다`); ok(d.gain > 5 && d.prize > 5, `접현: 적병을 얻음 ${d.gain} · 누선을 빼앗음 ${d.prize}`); ok(!d.bad.length, '어긋남 없음 ' + d.bad.slice(0, 2));
}

console.log('E 만들기 · 출진 · 돌려놓기');
{
  const e = run(`start(); var b = G.bases[baseByName('건업')], x = G.bases[baseByName('허창')], o = {}, os = idleOfficers(b), f = b.owner; G.factions[f].ap = 200; b.gold = 5000; b.plots.forEach(function (p) { p.fac = null; });
    o.no = cmdProduce(b, 's2', [os[0].id]).msg; b.plots[3].fac = { t: 'workshop', lv: 1, done: true, prog: 0, need: 0, rate: 0, hp: FAC_HP }; o.g0 = b.gold; o.mk = cmdProduce(b, 's2', [os[0].id]); o.g1 = b.gold; o.mk3 = cmdProduce(b, 's3', [os[1].id]).ok; o.w = [b.w.s2, b.w.s3];
    x.gold = 5000; x.plots[4].fac = { t: 'workshop', lv: 1, done: true, prog: 0, need: 0, rate: 0, hp: FAC_HP }; var xo = idleOfficers(x); G.factions[x.owner].ap = 200; o.inland = cmdProduce(x, 's2', [xo[0].id]).msg;
    b.troops = 20000; b.food = 90000; b.w.spear = 20000; os = idleOfficers(b); var r = cmdDeploy(b, { type: 'spear', ids: [os[0].id], troops: 3000, food: 3000, ship: 's3' }); o.dep = r.ok; o.ship = r.unit && r.unit.ship; o.w2 = b.w.s3; o.none = cmdDeploy(b, { type: 'spear', ids: [os[1].id], troops: 3000, food: 3000, ship: 's3' }).msg; enterBase(r.unit, b); o.w3 = b.w.s3; o.save = (function () { var s = serialize(); deserialize(s); return G.bases[b.id].w.s2; })(); return o;`, C);
  ok(/공방/.test(e.no) && /나루/.test(e.inland), '공방이 있어야 하고(' + e.no + ') 나루가 있어야 한다(' + e.inland + ')'); ok(e.mk.ok && e.g0 - e.g1 === 400 && e.mk3 && e.w.join() === '1,1', '몽충 금 400 · 누선도 만든다'); ok(e.dep && e.ship === 's3' && e.w2 === 0 && /누선/.test(e.none) && e.w3 === 1 && e.save === 1, '싣고 나가면 재고가 줄고, 들어오면 돌아온다 · 저장된다');
}

console.log('F 교주');
{
  const f = run(`var o = {}; ['184', '190', '194', '200', '207', '219', '221', '227', '234'].forEach(function (s) { start(s); o[s] = ['교지', '남해', '창오'].map(function (n) { var b = G.bases[baseByName(n)]; return b.owner < 0 ? '-' : facName(b.owner); }).join() + ' ' + SOUTH_P.map(function (n) { return P(n).st[0]; }).join('') + ' ' + invariants().length + ' ' + (G.factions.filter(function (F) { return F.name === '사섭'; }).map(function (F) { return offByName('사섭').id === F.lord && F.lord >= 0; })[0]); }); o.por = SOUTH_P.map(function (n) { return P(n).por; }); o.bio = SOUTH_P.every(function (n) { return bioOf(P(n)).length > 10; }); return o;`, C);
  ok(f['194'] === '사섭,사섭,사섭 aaaahh 0 true' && f['190'] === '사섭,사섭,사섭 aaaahh 0 true', '190 · 194년: 사섭이 세 도시를 다스린다'); ok(/^사섭,사섭,유표 aaaaaa 0 true/.test(f['207']) && /^손권,손권,손권 aaadad 0/.test(f['219']) && /^-,-,- /.test(f['184']), '207년 창오는 유표의 오거 · 219년 뒤는 손권 · 184년은 빈 땅'); ok(f['234'].startsWith('손권,손권,손권 dddddd') && f.bio, '234년에는 모두 세상을 떠났다 · 열전 여섯');
}

console.log('G 옛 저장');
if (O) {
  for (const [sc, t] of (process.env.LONG ? [['184', 30], ['190', 60], ['194', 100], ['200', 220], ['207', 40], ['219', 50], ['221', 30], ['227', 30], ['234', 30], ['194', 1200]] : [['194', 60], ['207', 20], ['219', 20]])) {
    O.S = ''; const s = vm.runInContext(`(function () { scenarioUse('${sc}'); newGame(0, 7, '${sc}'); G.aiOnly = true; for (var t = 0; t < ${t} && !G.over; t++) { endTurn(); EVQ.length = 0; } return serialize(); })()`, O); C.S = s;
    const g = run(`var n0 = JSON.parse(S), okk = deserialize(S), o = { ok: okk }; if (!okk) return o; G.aiOnly = true; o.y = n0.year; o.inv = invariants(); o.b = G.bases.length; o.same = n0.bases.every(function (b, i) { return G.bases[i].n === b.n && G.bases[i].owner === b.owner && G.bases[i].troops === b.troops; }) && n0.officers.every(function (x, i) { return G.officers[i].n === x.n && G.officers[i].f === x.f && G.officers[i].st === x.st; }); o.own = G.bases.slice(50).map(function (b) { return b.owner < 0 ? '-' : facName(b.owner); }).join(); o.names = SOUTH_P.every(function (n) { return G.officers.filter(function (x) { return x.n === n; }).length === 1; });
      for (var t = 0; t < 36 && !G.over; t++) { endTurn(); EVQ.length = 0; } o.inv2 = invariants(); var s2 = serialize(); deserialize(s2); o.again = G.bases.length === 59 && G.officers.length === JSON.parse(s2).officers.length; return o;`, C);
    ok(g.ok && !g.inv.length && !g.inv2.length && g.same && g.b === 59 && g.names && g.again, `${sc}년 판을 ${t}턴 굴린 0.44 의 저장(${g.y}년) — 전의 것은 그대로, 새 도시의 주인 ${g.own} · 한 해를 더 돌려도 어긋나지 않는다`);
  }
} else console.log('  (OLD 가 없어 건너뜀)');

console.log('H AI 끼리');
for (const [sc, seed, y] of (process.env.LONG ? [['194', 12345, 10], ['207', 4, 8], ['190', 9, 6], ['219', 3, 6]] : [['207', 4, 3]])) {
  const h = run(`scenarioUse('${sc}'); newGame(0, ${seed}, '${sc}'); G.aiOnly = true; var o = { sea: 0, tac: 0, made: 0, wet: 0, un: 0, inv: null }, P0 = cmdProduce, T0 = unitTactic, A0 = unitAttack; cmdProduce = function (b, k, i) { var r = P0(b, k, i); if (r.ok && SHIPS[k]) o.made++; return r; }; unitTactic = function (u, t, g) { if (afloat(u)) o.tac++; return T0(u, t, g); }; unitAttack = function (u, g) { if (afloat(u) && g.kind === 'unit' && afloat(g.u)) o.sea++; return A0(u, g); };
    for (var t = 0; t < ${y * 36} && !G.over; t++) { endTurn(); EVQ.length = 0; G.units.forEach(function (u) { o.un++; if (afloat(u)) o.wet++; }); var e = invariants(); if (e.length) { o.inv = t + ' ' + e[0]; break; } } cmdProduce = P0; unitTactic = T0; unitAttack = A0; o.top = G.factions.filter(function (F) { return F.alive; }).map(function (F) { return F.name + facCities(F.id).length; }).join(' '); return o;`, C);
  ok(!h.inv && h.wet > 20, `${sc}년 #${seed} ${y}해: 물 위에 있던 때 ${(100 * h.wet / h.un).toFixed(1)}% · 물 위의 싸움 ${h.sea} · 배의 전법 ${h.tac} · 만든 배 ${h.made} | ${h.top}${h.inv ? ' 어긋남 ' + h.inv : ''}`);
}
console.log('v0.45 규칙: 통과 ' + pass + ' · 실패 ' + fail); process.exit(fail ? 1 : 0);
