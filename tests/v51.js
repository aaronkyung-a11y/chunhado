// v0.51 — 규칙 시험: 이민족(102 b) — 선물 · 토벌 · 칠종칠금 · 습격 · 원병 · 따르는 부족.   node tests/v51.js   (SRC=<소스 폴더> · LONG=1: 여러 해를 AI 끼리)
const fs = require('fs'), vm = require('vm'), path = require('path');
const root = process.env.SRC || path.join(__dirname, '..', 'src');
function mk(r) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array, Uint16Array };
  vm.createContext(ctx); for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'rel.js', 'grand.js', 'tribes.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(r, f), 'utf8'), ctx, { filename: f });
  vm.runInContext('TRIBE_K.on = 1; function T(n, f) { for (var i = 0; i < n && !G.over; i++) { endTurn(); EVQ.length = 0; if (f) f(); } }', ctx); return ctx;
}
let pass = 0, fail = 0; function ok(c, m) { if (c) { pass++; if (process.env.V) console.log('  ✓ ' + m); } else { fail++; console.log('  ✗ ' + m); } }
const run = (ctx, code) => JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx));
const N = mk(root), Q = `scenarioUse('207'); newGame(0, 5, '207'); G.histOff = true; G.peace.until = 9999; HIST_K.p = 0; REL_K.p = 0; var me = G.player, b = hBase('건녕'); b.owner = me; var home = G.bases[off(G.factions[me].lord).loc]; baseOfficers(home).filter(function (o) { return !isLord(o); }).slice(0, 6).forEach(function (o) { o.loc = b.id; o.acted = false; }); b.gold = 30000; b.food = 60000; b.troops = 30000; b.w.horse = 0; G.factions[me].ap = 250; reindex(); var D = trDef('nan'), os = idleOfficers(b).sort(function (x, y) { return y.ldr + y.war - x.ldr - x.war; }), ids = os.slice(0, 3).map(function (o) { return o.id; });`;
console.log('A 바탕');
{
  const a = run(N, Q + `var bad = []; TRIBES.forEach(function (d) { d.at.forEach(function (n) { if (!hBase(n)) bad.push(n); }); d.kings.forEach(function (n) { if (!offByName(n)) bad.push(n); }); }); return { bad: bad, k: TRIBES.map(function (d) { return trKingName(d); }), str: trStr('nan'), m: trMood('nan', me), far: cmdTrGift('nan', home, 0).msg };`);
  ok(!a.bad.length, '맞닿은 성과 우두머리의 이름이 모두 있다 ' + a.bad); console.log('    207년의 우두머리 ' + a.k.join(' · ')); ok(a.k[0] === '맹획' && a.str > 4000 && a.m === 30, `남만: 맹획 · ${a.str}명 · 마음 30`); ok(/맞닿은 성이 아닙니다/.test(a.far), '맞닿은 성에서만');
}
console.log('B 선물 · 원병');
{
  const c = run(N, Q + `var r = {}, x = cmdTrGift('nan', b, ids[0]); r.x = x; r.again = cmdTrGift('nan', b, ids[1]).msg; for (var i = 0; i < 12; i++) { trOf('nan').gt = 0; off(ids[1]).acted = false; b.gold = 9000; G.factions[me].ap = 200; var y = cmdTrGift('nan', b, ids[1]); if (!y.ok) break; } r.cap = trMood('nan', me); r.no = y.msg; trOf('nan').m[me] = 72; var t0 = b.troops, z = cmdTrAid('nan', b); r.aid = b.troops - t0; r.aid2 = cmdTrAid('nan', b).msg; return r;`);
  ok(c.x.ok && c.x.d >= 10 && c.x.d <= 16, `선물 한 번에 마음 +${c.x.d}`); ok(/뒤에 다시/.test(c.again), '연달아 보낼 수 없다'); ok(c.cap === 60 && /선물만으로는/.test(c.no), '선물로는 60 까지'); ok(c.aid === 3000 && /뒤에 다시/.test(c.aid2), '원병 3,000');
}
console.log('C 토벌과 칠종칠금');
{
  const d = run(N, Q + `var r = { n: 0, w: 0, l: 0, tx: [], bad: [] }, t0 = b.troops; r.x = cmdTrWar('nan', b, ids, 9000); r.away = t0 - b.troops; r.job = ids.every(function (i) { return !!jobOf(off(i)); }); r.idle = idleOfficers(b).some(function (o) { return ids.indexOf(o.id) >= 0; });
    function chk(A) { var s = A.E.text(A.x) + A.E.say(A.x).join() + A.E.opts(A.x).map(function (o) { return o.t + o.s; }).join(); if (/undefined|NaN|null/.test(s)) r.bad.push(s); return s; }
    for (var i = 0; i < 260 && trOf('nan').sub !== me; i++) { b.owner = me; if (!trOf('nan').x && G.turn > trOf('nan').q) { b.troops = Math.max(b.troops, 26000); b.food = 60000; b.gold = 9000; G.factions[me].ap = 250; ids.forEach(function (q) { var o = off(q); o.acted = false; o.job = null; o.loc = b.id; o.st = 'active'; o.f = me; o.unit = null; }); var y = cmdTrWar('nan', b, ids, 9000); if (y.ok) r.n++; else r.why = y.msg; }
      endTurn(); EVQ.length = 0; var A = histAsk(), g = 0; while (A && g++ < 3) { chk(A); if (A.E.id === 'tr_war') { var h = histAnswer('ploy'); if (/사로잡았다/.test(h.e.join())) r.w++; else r.l++; if (/undefined|NaN/.test(h.t + h.e.join())) r.bad.push(h.t + h.e.join()); } else if (A.E.id === 'tr_king') { r.por = A.E.por(A.x).length; var h2 = histAnswer('free'); r.tx.push(h2.e.join(' / ')); } else histAnswer(A.E.opts(A.x)[0].k); A = histAsk(); } }
    r.sub = trOf('nan').sub === me; T(3, function () { b.owner = me; }); r.c = trOf('nan').c[me]; r.mh = offByName('맹획').f === me; r.mood = trMood('nan', me); r.free = ids.every(function (i) { return !jobOf(off(i)); }); r.turns = i; var tr = b.troops; b.owner = me; T(4, function () { b.owner = me; }); return r;`);
  ok(d.x.ok && d.away === d.x.n && d.x.n >= 5000 && d.job && !d.idle, `토벌: 병사 ${d.away} 이 떠나고 세 사람이 묶인다`); ok(!d.bad.length, '글이 옳다 ' + d.bad.slice(0, 2)); ok(d.w >= 3 && d.por === 1, `나선 것 ${d.n + 1}번 — 이김 ${d.w} · 짐 ${d.l}`); ok(d.sub && d.mh && d.free, `놓아준 것 ${d.c}번에 남만이 따르고 맹획이 신하가 되었다(${d.turns}턴)`); console.log('    ' + d.tx.slice(-2).join('\n    '));
  const k = run(N, Q + `var r = {}; TRIBE_K.exGo = 1; cmdTrWar('nan', b, ids, 9000); trOf('nan').p = 5; T(1); var A = histAsk(); r.a = A && A.E.id; for (var i = 0; i < 9 && histAsk() && histAsk().E.id === 'tr_war'; i++) { var h = histAnswer('force'); } r.b = histAsk() && histAsk().E.id; if (r.b) { r.k = histAnswer('kill'); } r.dead = offByName('맹획').st; r.next = trKingName(D); r.mood = trMood('nan', me); r.q = trOf('nan').q - G.turn; TRIBE_K.exGo = 3; return r;`);
  ok(k.a === 'tr_war', '닿으면 어떻게 싸울지 묻는다'); if (k.b) ok(k.dead === 'dead' && k.next !== '맹획' && k.mood === 0 && k.q === 72, `베면 두 해 잠잠하고 다음 우두머리가 선다(${k.next})`); else console.log('    (이 씨앗에서는 졌다)');
}
console.log('D 습격');
{
  const e = run(N, Q + `var r = { ask: 0, bad: [], opt: {} }; G.peace.until = 0; TRIBE_K.raidP = 100; b.troops = 9000; for (var i = 0; i < 70; i++) { b.owner = me; b.gold = Math.max(b.gold, 5000); b.food = Math.max(b.food, 9000); b.troops = Math.max(b.troops, 6000); endTurn(); EVQ.length = 0; var A = histAsk(); if (!A) continue; var L = A.E.opts(A.x), s = A.E.text(A.x) + A.E.say(A.x).join() + L.map(function (o) { return o.t + o.s; }).join(), o = L[r.ask % L.length]; if (A.E.id === 'tr_raid') { r.ask++; r.opt[o.k] = 1; } var h = histAnswer(o.k); if (/undefined|NaN|null/.test(s + h.t + h.e.join())) r.bad.push(s + h.t + h.e.join()); } r.calm = 0; TRIBES.forEach(function (d) { trOf(d.id).m[me] = 70; }); for (i = 0; i < 40; i++) { endTurn(); EVQ.length = 0; if (histAsk()) { if (histAsk().E.id === 'tr_raid') r.calm++; histAnswer(histAsk().E.opts(histAsk().x)[0].k); } TRIBES.forEach(function (d) { trOf(d.id).m[me] = 70; }); } TRIBE_K.raidP = 11; return r;`);
  ok(e.ask >= 3 && !e.bad.length, `습격 ${e.ask}번 · 고른 것 ${Object.keys(e.opt)} ${e.bad.slice(0, 1)}`); ok(e.calm === 0, '마음이 온화하면 치지 않는다');
}
console.log('E 옛 저장 · 결정성');
{
  const code = `scenarioUse('207'); newGame(0, 3, '207'); G.aiOnly = true; T(60); var s = serialize(); return [s.length, strHash(s), JSON.stringify(G.tr).length];`, a = run(mk(root), code), b = run(mk(root), code); ok(a[0] === b[0] && a[1] === b[1] && a[2] > 50, '같은 씨앗은 같은 판');
  const g = run(N, Q + `T(6); var s = JSON.parse(serialize()); (function del(o) { if (o && typeof o === 'object') { delete o.tr; } })(s); if (s.G) delete s.G.tr; deserialize(JSON.stringify(s)); var e = ''; try { T(9); } catch (x) { e = String(x); } return e;`); ok(!g, '기록이 없는 옛 저장도 이어진다 ' + g);
}
if (process.env.LONG) { console.log('F AI 끼리 여덟 해'); for (const [sc, seed] of [['194', 3], ['219', 2]]) { const e = run(mk(root), `scenarioUse('${sc}'); newGame(0, ${seed}, '${sc}'); G.aiOnly = true; var n = 0; T(288, function () { G.log.forEach(function (l) {}); }); return { tr: G.tr, n: G.factions.filter(function (f) { return f.alive; }).length };`); console.log('    ' + sc, JSON.stringify(e).slice(0, 400)); ok(e.n >= 1, '멈추지 않는다'); } }
console.log(`v51: ${pass} pass, ${fail} fail`); process.exit(fail ? 1 : 0);
