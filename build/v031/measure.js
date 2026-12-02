// v0.31 재기: AI 끼리 N 턴 × 씨앗들 — 새 규칙이 얼마나 일어나는가.   node build/v031/measure.js [턴=360] [씨앗들=1,2,3]
//   · 항복 권고의 조건(도시 하나 · 이웃 · 병력 5배)이 서는 때: 몇 번, 그때부터 그 세력이 사라질 때까지 몇 턴
//   · 설전(걸린 수 · 응한 수 · 혼란) · 인연(의형제 · 혼인) · 연구(마친 턴) · 보물(사로잡아 거둔 수 · AI 가 준 수) · 곁에서 거든 수
const fs = require('fs'), vm = require('vm'), path = require('path');
const root = process.env.SRC || path.join(__dirname, '..', '..', 'src');
const turns = +(process.argv[2] || 360), seeds = (process.argv[3] || '1,2,3').split(',').map(Number);
for (const seed of seeds) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  const t0 = Date.now();
  const out = JSON.parse(vm.runInContext(`JSON.stringify((function () {
    var C = { ask: 0, acc: 0, conf: 0, sworn: 0, wed: 0, tech: [], seize: 0, give: 0, sup: 0, supDmg: 0, atk: 0, kids: 0 };
    var _ud = unitDebate0; unitDebate0 = function (u, t) { var r = _ud(u, t); if (r && r.ok) { C.ask++; if (r.accepted) C.acc++; if (r.duel && r.duel.confused) C.conf++; } return r; };
    var _ct = cmdTie; cmdTie = function (f, a, b, k) { var r = _ct(f, a, b, k); if (r.ok) C[k]++; return r; };
    var _tt = techTick; techTick = function (f) { var t = _tt(f); if (t) C.tech.push([G.turn, f, t.id]); return t; };
    var _is = itemsSeize; itemsSeize = function (o, byF) { C.seize += itemsOf(o).length; return _is(o, byF); };
    var _ai = aiItems; aiItems = function (f) { var n = _ai(f); C.give += n; return n; };
    var _ua = unitAttack0; unitAttack0 = function (u, t) { var r = _ua(u, t); if (r && r.ok && t.kind === 'unit') { C.atk++; if (r.sup) { C.sup++; C.supDmg += r.sup.dmg; } } return r; };
    newGame(0, ${seed}); G.aiOnly = true;
    var Y = {}, yl = [], alive0 = G.factions.filter(function (x) { return x.alive; }).length;
    for (var t = 0; t < ${turns} && !G.over; t++) {
      endTurn();
      for (var f = 0; f < G.factions.length; f++) for (var e = 0; e < G.factions.length; e++) {
        if (f === e || !G.factions[f].alive || !G.factions[e].alive) continue;
        var k = f + '>' + e;
        if (yieldCan(f, e) === '') { if (!Y[k]) Y[k] = { from: G.turn, n: 0, t: e, f: f, p: yieldChance(f, e, off(G.factions[f].lord)) }; Y[k].n++; }
      }
      for (var k2 in Y) if (!Y[k2].end && !G.factions[Y[k2].t].alive) { Y[k2].end = G.turn; }
    }
    for (var k3 in Y) yl.push([k3, Y[k3].from, Y[k3].n, Y[k3].end ? Y[k3].end - Y[k3].from : -1, Y[k3].p]);
    C.kids = G.officers.filter(function (o) { return o.kid && o.mom; }).length;
    return { turn: G.turn, alive0: alive0, alive: G.factions.filter(function (x) { return x.alive; }).length, C: C, Y: yl, ties: (G.ties || []).length,
      over100: G.officers.filter(function (o) { return o.war > 100 || o.int > 100 || o.ldr > 100 || o.cha > 100; }).map(function (o) { return o.n; }) };
  })())`, ctx));
  const C = out.C, sec = ((Date.now() - t0) / 1000).toFixed(1);
  console.log(`씨앗 ${seed}: ${out.turn}턴 · 세력 ${out.alive0} → ${out.alive} · ${sec}초`);
  console.log(`  설전 ${C.ask}번 걸림(응함 ${C.acc} · 혼란 ${C.conf}) · 의형제 ${C.sworn} · 혼인 ${C.wed}(아이 ${C.kids}) · 곁에서 거듦 ${C.sup}/${C.atk}번(평균 ${C.sup ? Math.round(C.supDmg / C.sup) : 0}) · 보물: 사로잡아 거둠 ${C.seize} · AI 가 줌 ${C.give}`);
  console.log(`  연구 ${C.tech.length}건: ` + C.tech.map(x => `${x[0]}턴 f${x[1]} ${x[2]}`).join(' · '));
  console.log(`  항복 권고의 조건이 선 쌍 ${out.Y.length}: ` + out.Y.map(y => `${y[0]}(${y[1]}턴부터 ${y[2]}턴 동안, ${y[3] < 0 ? '끝까지 살아남음' : y[3] + '턴 뒤 멸망'}, 군주가 가면 ${y[4]}%)`).join(' · '));
  console.log(`  능력이 100 을 넘는 사람: ${out.over100.join(' ')}`);
}
