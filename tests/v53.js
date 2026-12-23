// v0.53 — 규칙 시험: 새 땅(도시 여섯 · 길 · 물길) · 시대마다의 주인 · 옛 저장에 붙이기 · 이주의 숨은 장면.   node tests/v53.js   (OLD=<0.52 의 소스 폴더> · LONG=1 이면 AI 끼리 더 오래)
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src'), old = process.env.OLD || path.join(base, 'build/logs/v053/src052');
const INV = fs.readFileSync(path.join(__dirname, 'sim.js'), 'utf8').match(/function invariants\(\)[\s\S]*?\n}\nfunction summary/)[0].replace(/\nfunction summary$/, '').replace("t === 's' || t === 'x'", "(t === 's' && !(typeof WTR !== 'undefined' && WTR[K(u.c, u.r)])) || t === 'x'");
function mk(r) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array, Uint16Array };
  vm.createContext(ctx); for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'rel.js', 'grand.js', 'tribes.js', 'isle.js', 'ai.js']) if (fs.existsSync(path.join(r, f))) vm.runInContext(fs.readFileSync(path.join(r, f), 'utf8'), ctx, { filename: f }); vm.runInContext(INV, ctx);
  return ctx;
}
let pass = 0, fail = 0; function ok(c, m) { if (c) { pass++; if (process.env.V) console.log('  ✓ ' + m); } else { fail++; console.log('  ✗ ' + m); } }
const run = (ctx, code, S) => { try { ctx.S = S; return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); } catch (e) { console.log(String(e.stack).split('\n').filter(l => l.length < 300).slice(0, 6).join('\n')); throw new Error('시험의 글이 멈췄다'); } };
const N = mk(root), NEW = ['부릉', '장가', '울림', '여릉', '건안', '동야'];
console.log('A 땅');
{
  const a = run(N, `var M = MAPDATA, x = 0, i, comp = new Uint8Array(NHEX), hole = []; for (i = 0; i < NHEX; i++) if (M.t.charAt(i) === 'x' && !comp[i]) { var q = [i], n = 0, edge = false; comp[i] = 1; while (q.length) { var p = q.pop(), c = p % W, r = (p - c) / W; n++; if (!c || !r || c === W - 1 || r === M.H - 1) edge = true; for (var j = 0; j < 6; j++) { var m = NBR[p * 6 + j]; if (m >= 0 && M.t.charAt(m) === 'x' && !comp[m]) { comp[m] = 1; q.push(m); } } } if (!edge) hole.push(n); }
    var seen = new Uint8Array(NHEX), s = [K(M.bases[0].c, M.bases[0].r)]; seen[s[0]] = 1; while (s.length) { var p2 = s.pop(); for (var j2 = 0; j2 < 6; j2++) { var m2 = NBR[p2 * 6 + j2]; if (m2 >= 0 && !seen[m2] && 'msx'.indexOf(M.t.charAt(m2)) < 0) { seen[m2] = 1; s.push(m2); } } }
    return { b: M.bases.map(function (b) { return b.n; }), city: M.bases.filter(function (b) { return b.k === 'city'; }).length, hole: hole, cut: M.bases.filter(function (b) { return !seen[K(b.c, b.r)]; }).map(function (b) { return b.n; }), e: M.edges.filter(function (e) { return e[0] > 52 || e[1] > 52; }).length, bad: M.edges.filter(function (e) { return e[0] === e[1] || !M.bases[e[0]] || !M.bases[e[1]]; }).length,
      port: M.bases.map(function (b, i) { return PORT[i] >= 0 ? b.n : ''; }).filter(Boolean), pl: ${JSON.stringify(NEW)}.map(function (n) { var L = M.plots[n]; return L.length + (L.every(function (q) { return 'pfhd'.indexOf(M.t.charAt(K(q[0], q[1]))) >= 0 && BAT[K(q[0], q[1])] === undefined; }) ? '' : '!'); }) };`);
  ok(a.b.length === 59 && a.city === 52 && a.b.slice(53).join() === NEW.join(), `거점 59(도시 52) — 새 도시는 맨 뒤에: ${a.b.slice(53).join(' · ')}`); ok(!a.hole.length, '지도 안쪽에 갈 수 없는 빈자리가 없다'); ok(!a.cut.length, '모든 거점이 뭍길로 이어진다');
  ok(a.e === 19 && !a.bad, `새 이웃 길 ${a.e}`); ok(['부릉', '울림', '여릉', '건안', '동야'].every(n => a.port.includes(n)) && !a.port.includes('장가') && a.port.length === 25, `나루 ${a.port.length}곳 — 새 도시 다섯도 물에 닿는다`); ok(a.pl.join() === '10,10,10,13,10,10', '부지: ' + a.pl.join(' · '));
}
console.log('B 시대마다의 주인');
{
  const a = run(N, `return SCENS.map(function (s) { scenarioUse(s.id); newGame(0, 5, s.id); return [s.id, ${JSON.stringify(NEW)}.map(function (n) { var b = G.bases[baseByName(n)]; return [b.owner >= 0 ? facName(b.owner) : '-', baseOfficers(b).length]; }), G.bases.filter(function (b) { return b.owner >= 0 && b.kind === 'city' && !baseOfficers(b).length; }).map(function (b) { return b.n; })]; });`), w = {}; a.forEach(q => w[q[0]] = q[1].map(v => v[0]).join());
  ok(w['184'] === '유언,-,-,-,-,-' && w['190'] === '유언,-,사섭,-,-,왕랑' && w['200'] === '유장,-,사섭,손책,-,손책' && w['207'] === '유장,-,사섭,손권,손권,손권' && w['219'] === '유비,유비,손권,손권,손권,손권' && w['234'] === '유선,유선,손권,손권,손권,손권', JSON.stringify(w));
  ok(a.every(q => q[1].every(v => v[0] === '-' || v[1] > 0)), '주인이 있는 새 도시에는 맡은 사람이 있다'); ok(a.every(q => !q[2].length), '사람을 옮기느라 빈 성이 생기지 않았다 ' + a.map(q => q[2].join()).filter(Boolean));
}
if (fs.existsSync(path.join(old, 'core.js'))) {
  console.log('C 옛 저장');
  const O = mk(old);
  for (const [sc, s, t, p] of [['219', 3, 24, '유비'], ['194', 8, 36, '유비'], ['207', 2, 60, '손권']]) {
    const sv = run(O, `scenarioUse('${sc}'); newGame(SCENARIO.factions.map(function (f) { return f.n; }).indexOf('${p}'), ${s}, '${sc}'); G.aiOnly = true; for (var i = 0; i < ${t} && !G.over; i++) { endTurn(); EVQ.length = 0; } G.aiOnly = false; return { s: serialize(), n: G.bases.length, b: G.bases.map(function (b) { return [b.n, b.owner, b.troops, b.gold]; }), o: G.officers.length, own: ['강주', '건녕', '창오', '시상', '회계', '회계'].map(function (n) { return G.bases[baseByName(n)].owner; }) };`);
    const g = run(N, `var okk = deserialize(S); var o = { ok: okk !== false, n: G.bases.length, b: G.bases.slice(0, ${sv.n}).map(function (b) { return [b.n, b.owner, b.troops, b.gold]; }), o: G.officers.length, own: G.bases.slice(53).map(function (b) { return b.owner; }), bad: G.units.filter(function (u) { return 'msx'.indexOf(terr(u.c, u.r)) >= 0 && !wet(u.c, u.r); }).length, inv: invariants() }; var s1 = serialize(); deserialize(s1); o.st = serialize() === s1; G.aiOnly = true; for (var i = 0; i < 24 && !G.over; i++) { endTurn(); EVQ.length = 0; } o.inv2 = invariants(); return o;`, sv.s);
    ok(g.ok && g.n === 59 && JSON.stringify(g.b) === JSON.stringify(sv.b) && g.o === sv.o, `${sc}년 ${p} ${t}턴의 0.52 저장 — 전의 거점 ${sv.n}곳 · 사람 ${g.o}명은 그대로, 거점 59`); ok(g.own.join() === sv.own.join(), `새 도시의 주인은 이웃 성의 주인: ${g.own}`); ok(!g.bad && !g.inv.length && !g.inv2.length && g.st, '부대의 자리 · 저장이 온전하고 24턴 더 굴러간다 ' + g.inv.concat(g.inv2).slice(0, 2));
  }
} else console.log('  (0.52 의 소스가 없어 옛 저장은 건너뜀)');
console.log('D 이주');
{
  const a = run(N, `HIST_K.on = 0; REL_K.p = 0; SKY_K.on = 0; TRIBE_K.on = 0; var o = {}; scenarioUse('219'); newGame(SCENARIO.factions.map(function (f) { return f.n; }).indexOf('손권'), 5, '219'); ISLE_K.on = 1; G.peace.until = 999; var b = hBase('동야'), L = baseOfficers(b).slice(); b.troops = 20000; b.food = 60000; b.w.spear = 9000;
    var r = cmdDeploy(b, { type: 'spear', ids: [L[0].id], troops: 4000, food: 9000 }); o.dep = !!r.ok || r.msg; var u = r.unit || G.units[G.units.length - 1], n0 = G.officers.length; o.lead = L[0].n;
    var goal = null, bd = 1e9; for (var i = 0; i < NHEX; i++) if (ISLE[i] && TCH[i] !== 109) { var c = i % W, rr = (i - c) / W, d = hdist(u.c, u.r, c, rr); if (d < bd) { bd = d; goal = [c, rr]; } } o.far = bd;
    o.t = 0; o.trail = []; while (!isleOn(u) && o.t < 14) { var rc = unitReach(u), best = null, bv = 1e9; for (var k in rc.stop) { var kc = k % W, kr = (k - kc) / W, v = hdist(kc, kr, goal[0], goal[1]) + (WTR[k] || ISLE[k] ? 0 : 6); if (v < bv) { bv = v; best = [kc, kr]; } } if (!best || (best[0] === u.c && best[1] === u.r)) break; unitMove(u, best[0], best[1], rc); o.trail.push(best.join()); if (isleOn(u)) break; o.t++; endTurn(); EVQ.length = 0; if (!UMAP[u.id]) break; u = UMAP[u.id]; }
    o.on = isleOn(u); o.ask = histAsk() && histAsk().E.id; o.n0 = G.officers.length - n0; if (!o.ask) return o;
    var A = histAsk(); o.txt = A.E.text(A.x); o.say = A.E.say(A.x); o.k1 = A.E.opts(A.x).map(function (q) { return q.k; }); var r1 = histAnswer('bye'); o.bye = [!!G.hist.ask, G.isle.later === G.turn]; isleStep(u); o.again0 = !!histAsk(); G.turn += ISLE_K.again; isleStep(u); o.again = !!histAsk();
    var r2 = histAnswer('climb'); o.sec = histAsk() && histAsk().E.id; o.chain = histAsk().E.chain; var B = histAsk(); o.por = B.E.por(B.x)[0].n; o.k2 = B.E.opts(B.x).map(function (q) { return q.k; }); histAnswer('ask'); var C = histAsk(); o.k3 = C.E.opts(C.x).map(function (q) { return q.k; }); o.t3 = C.E.text(C.x);
    var s = serialize(), g0 = hHome(G.player).gold; var r3 = histAnswer('join'), m = offByName('아론'); if (!r3.e) { o.err = r3; return o; } o.join = [r3.e.join(), m.f === G.player, m.st, m.loy, SKILLS[m.sk] ? m.sk : '', bioOf(m).length > 20]; o.done = !!G.isle.done; isleStep(u); o.no = !histAsk(); o.ch = G.chr ? JSON.stringify(G.chr.e || G.chr).indexOf('isle') >= 0 : 'x';
    deserialize(s); ISLE_K.on = 1; histAnswer('stay'); o.stay = G.isle.k; b = hBase('동야'); o.inv = invariants(); var gi = 0; for (var q = 0; q < 40 && !G.over; q++) { var bg = hBase('동야').gold; endTurn(); EVQ.length = 0; if (G.log.some(function (l) { return JSON.stringify(l).indexOf('이주에서 배가 왔다') >= 0; })) { gi = 1; break; } } o.gift = gi; o.inv2 = invariants(); return o;`);
  if (process.env.V) console.log(JSON.stringify(a).slice(0, 1500)); ok(a.dep === true && a.far > 14, `동야에서 ${a.lead}의 부대가 떠난다(섬까지 ${a.far}칸)`); ok(a.on && a.t <= 10, `배로 ${a.t + 1}턴 만에 섬의 뭍을 밟는다 ${a.trail}`); ok(a.ask === 'is_land' && a.n0 === 0, '밟은 그 자리에서 장면이 열린다 — 만나기 전에는 사람이 늘지 않는다');
  if (a.ask) {
    ok(a.say[0] === a.lead && a.k1.join() === 'gift,climb,bye', '첫 장면: ' + a.say.join(' — ')); ok(!a.bye[0] && a.bye[1] && !a.again0 && a.again, '돌아서면 끝나지 않고, 뒤에 다시 밟으면 또 열린다'); ok(a.sec === 'is_man' && a.chain && a.por === '아론' && a.k2.join() === 'join,stay,ask,bye', '산마루의 사람: ' + a.k2);
    ok(a.k3.join() === 'join,stay,bye' && /제가 그리는 것이 아닙니다/.test(a.t3), '물으면 답하고 다시 고른다'); ok(a.join[1] && a.join[2] === 'active' && a.join[3] === 100 && a.join[4] && a.join[5] && a.done && a.no && a.ch, '함께 가면 신하가 되고, 두 번 열리지 않는다 ' + JSON.stringify(a.join)); ok(a.stay === 'stay' && a.gift && !a.inv.length && !a.inv2.length, '남으면 정월마다 배가 온다 ' + a.inv.concat(a.inv2).slice(0, 2));
  }
  const b = run(N, `ISLE_K.on = 1; scenarioUse('219'); newGame(0, 5, '219'); G.aiOnly = true; for (var i = 0; i < 20; i++) { endTurn(); EVQ.length = 0; } return !G.isle && !offByName('아론');`); ok(b, '컴퓨터끼리만 하는 판에는 아무 일도 없다');
}
{ // 다른 일이 먼저 걸려 있으면: 그 일이 끝난 뒤 턴이 넘어갈 때 다시 연다
  const r = run(N, `HIST_K.on = 0; REL_K.p = 0; SKY_K.on = 0; TRIBE_K.on = 0; scenarioUse('219'); newGame(FACTIONS219(), 5, '219'); ISLE_K.on = 1; var me = G.player, b = G.bases.filter(function (x) { return x.owner === me; })[0], cell = -1;
    for (var k = 0; k < NHEX; k++) if (ISLE[k] && TCH[k] !== 109) { cell = k; break; }
    histOf().ask = { id: 'zz', x: {}, turn: G.turn }; var o = G.officers.filter(function (x) { return x.f === me && x.loc === b.id && x.st === 'active' && !x.unit; })[0];
    var u = cmdDeploy(b, { type: 'spear', ids: [o.id], troops: 1000, food: 5000 }); u = G.units[G.units.length - 1]; placeUnit(u, cell % W, cell / W | 0);
    var a1 = histOf().ask.id; histOf().ask = null; isleTurn(false); return [a1, histOf().ask && histOf().ask.id, isleOn(u)];`.replace('FACTIONS219()', '0'));
  ok(r[0] === 'zz' && r[1] === 'is_land' && r[2], '다른 일이 먼저 걸려 있으면 다음 턴에 연다 ' + r); }
{ // 올리는 공사와 합병이 겹쳐도 레벨은 3 을 넘지 않는다(무작위 시험이 찾은 것)
  const r = run(N, `newGame(0, 1); var b = facCities(0)[0], pi = -1, pj = -1; b.plots.forEach(function (p, i) { if (pi >= 0) return; nbrsAll(p.c, p.r).forEach(function (n) { var q = PAT[K(n[0], n[1])]; if (pi < 0 && q && q.b === b.id) { pi = i; pj = q.i; } }); });
    b.plots[pi].fac = { t: 'market', lv: 2, done: true, hp: 800 }; b.plots[pj].fac = { t: 'market', lv: 1, done: true, hp: 800 }; var a = mergeCandidates(b, pi).length; b.plots[pi].fac.up = { prog: 0, need: 100, rate: 60, by: [], t0: G.turn }; var c = mergeCandidates(b, pi).length;
    b.plots[pi].fac.lv = 3; G.aiOnly = true; for (var i = 0; i < 4; i++) { endTurn(); EVQ.length = 0; } return [a, c, b.plots[pi].fac ? b.plots[pi].fac.lv : 0, goldIncome(b) > 0];`);
  ok(r[0] === 1 && r[1] === 0 && r[2] === 3 && r[3], '올리는 중에는 합병하지 않고 레벨은 3 까지 ' + r); }
if (process.env.LONG) { console.log('E 오래'); for (const [s, y] of [[11, '190'], [4, '200'], [9, '221']]) { const g = run(N, `scenarioUse('${y}'); newGame(0, ${s}, '${y}'); G.aiOnly = true; for (var i = 0; i < 180 && !G.over; i++) { endTurn(); EVQ.length = 0; if (i % 30 === 29) { var v = invariants(); if (v.length) return { v: v, i: i }; } } return { v: [], i: i, o: G.bases.slice(53).map(function (b) { return b.owner >= 0 ? facName(b.owner) : '-'; }) };`); ok(!g.v.length, `${y}년 ${g.i}턴: ${g.o || g.v.slice(0, 2)}`); } }
console.log(`\n${pass} 통과 · ${fail} 실패`); process.exit(fail ? 1 : 0);
