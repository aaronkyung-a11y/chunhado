// v0.55 — 신무장의 생년과 수군(12-25 "신무장은 무조건 25세로 나오는게 아니라, 생년을 정해서 어느 시대에 시작하느냐에 따라 나이가 결정되게끔 해줘" · "신무장 수군에 관련된 능력은?")      node tests/v55.js
//   A 신무장이 없으면 0.54 와 똑같다   B 시대마다의 나이 · 어리면 숨었다가 장성해서 온다 · 수명이 다하면 없다   C 수군 적성 · 적성 점수   D 옛 정의   E 저장
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src'), old = process.env.OLD || path.join(base, 'build/logs/v055/src054');
function mk(r) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array, Uint16Array }; vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'rel.js', 'grand.js', 'tribes.js', 'isle.js', 'ai.js']) if (fs.existsSync(path.join(r, f))) vm.runInContext(fs.readFileSync(path.join(r, f), 'utf8'), ctx, { filename: f });
  const src = fs.readFileSync(path.join(__dirname, 'sim.js'), 'utf8'), m = src.match(/function invariants[\s\S]*?\n}\n/); if (m) vm.runInContext(m[0], ctx); return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0; function ok(c, m) { if (c) { pass++; if (process.env.V) console.log('  ok ' + m); } else { fail++; console.log('  ✗ ' + m); } }
const N = mk(root), ERAS = ['184', '190', '194', '200', '207', '219', '221', '227', '234'];
const P = `function X(n, at, by, o) { var x = { n: n, ldr: 80, war: 80, int: 80, pol: 80, cha: 80, apt: 'BBBBB', nav: 'A', by: by, sk: '', por: 'n37m03', on: true, at: at }; for (var k in o || {}) x[k] = o[k]; return x; }
  function V(n) { var o = offByName(n); return o ? { st: o.st, age: ageOf(o), f: o.f >= 0 ? G.factions[o.f].name : '', y: o.y || 0, nav: navApt(o) } : null; }`;
console.log('A 신무장이 없으면 0.54 와 똑같다');
{
  const O = mk(old), sim = (y, s) => `scenarioUse('${y}'); newGame(0, ${s}, '${y}'); G.aiOnly = true; for (var i = 0; i < 40 && !G.over; i++) { endTurn(); EVQ.length = 0; } return strHash(serialize());`;
  for (const [y, s] of [['184', 2], ['200', 9], ['227', 3]]) { const a = run(O, sim(y, s)), b = run(N, sim(y, s)); ok(a === b, `${y}년 씨앗 ${s}: AI 끼리 40턴이 0.54 와 같다 ${a} ${b}`); }
}
console.log('B 시대마다의 나이');
for (const y of ERAS) {
  const r = run(N, P + `var D = [X('가람', 'lord', 170), X('나래', 'lord', 200), X('다온', 'serve', 195, { to: '조조' }), X('라온', 'me', 200), X('마루', 'free', 200), X('바론', 'me', 150), X('사라', 'serve', 170, { to: '나래' })], n = scenarioPeek('${y}').factions.length;
    newGame(0, 4, '${y}', true, 'normal', D); customAdd(D.filter(function (x) { return x.at === 'me'; }));
    return { me: G.factions[0].name, g: V('가람'), n: V('나래'), d: V('다온'), r: V('라온'), m: V('마루'), b: V('바론'), s: V('사라'), fs: G.factions.slice(n).map(function (f) { return f.name; }), bad: invariants().slice(0, 3), ph: D.map(function (x) { return custPhase(customClean(x), ${y}); }), dy: D.map(function (x) { return custDy(customClean(x)); }) };`);
  const a = by => +y - by + 1, kid = by => a(by) < 15;
  ok(r.ph[0] === 'ok' ? r.g.st === 'active' && r.g.age === a(170) && r.fs.includes('가람') : r.g === null && r.ph[0] === 'dead', `${y}: 170년생 군주는 ${r.g ? r.g.age + '세' : '세상을 떠났다'}`);
  ok(kid(200) ? r.n.st === 'hidden' && r.n.y === 214 && !r.fs.includes('나래') : r.n.st === 'active' && r.n.age === a(200) && r.fs.includes('나래'), `${y}: 200년생 군주 — ${kid(200) ? '어려서 세력이 없다(214년에 재야로)' : a(200) + '세에 세력을 세운다'} ${JSON.stringify(r.n)}`);
  ok(kid(200) ? r.r.st === 'hidden' && r.r.y === 214 && r.m.st === 'hidden' && r.m.y === 214 : r.r.st === 'active' && r.r.f === r.me && r.m.st === 'hidden', `${y}: 200년생 내 부하 · 재야 ${JSON.stringify([r.r, r.m])}`);
  ok(+y >= r.dy[5] ? r.b === null : r.b.st === 'active' && r.b.age === a(150), `${y}: 150년생 내 부하(수명 ${r.dy[5]}년) ${JSON.stringify(r.b)}`);
  ok(kid(200) ? r.s.st === 'hidden' : r.s.f === '나래', `${y}: 아직 세력이 없는 군주를 섬기는 사람은 재야로`); ok(!r.bad.length, `${y}: 판의 셈이 맞다 ${JSON.stringify(r.bad)}`);
}
{
  const r = run(N, P + `var out = []; for (var s = 1; s <= 4; s++) { var D = [X('다온', 'serve', 188, { to: '조조' }), X('마루', 'free', 188), X('나래', 'lord', 188)]; newGame(1, s, '200', true, 'normal', D); customAdd([X('라온', 'me', 188)]); var me = G.factions[1].name, was = V('라온'); G.aiOnly = true; while (G.year < 203 && !G.over) { endTurn(); EVQ.length = 0; } out.push({ me: me, was: was, d: V('다온'), r: V('라온'), n: V('나래'), log: G.log.filter(function (e) { return /장성하여/.test(e.t) && /다온|라온/.test(e.t); }).length }); } return out;`);
  ok(r.every(x => x.was.st === 'hidden' && x.was.age === 13), '200년 시작 · 188년생은 13세라 아직 나오지 않는다'); ok(r.every(x => x.d.st !== 'hidden' && x.r.st !== 'hidden' && x.d.age === 16), `202년(15세)이 되면 섬길 군주에게 온다 ${JSON.stringify(r.map(x => [x.d.f, x.me, x.r.f]))}`);
}
console.log('C 수군 적성');
{
  const r = run(N, P + `var c = function (o) { var q = customClean(o); return [q.apt, q.nav, q.by]; }; var a = c(X('가람', 'me', 170, { apt: 'SSSBC', nav: 'S' })), b = c(X('가람', 'me', 170, { apt: 'SSSSC', nav: 'S' })), d = c(X('가람', 'me', 170, { nav: 'D' })), e = c(X('가람', 'me', 999, { nav: 'S', apt: 'CCCCC' }));
    newGame(0, 4, '194', true, 'normal', []); customAdd([X('수장', 'me', 160, { nav: 'S', war: 90 }), X('육장', 'me', 160, { nav: 'C', war: 90 })]); return { a: a, b: b, d: d, e: e, s: navApt(offByName('수장')), c: navApt(offByName('육장')), k: CUSTOM_K.apt, mul: [APT_MUL.S, APT_MUL.C] };`);
  ok(r.a.join() === 'SSSBC,B,170' || r.a.join() === 'SSSBC,A,170', `적성 점수(${r.k}) 안에서: ${r.a}`); ok(r.b.join() === 'SSSSC,C,170', `다섯에 다 쓰면 수군은 C ${r.b}`); ok(r.d[1] === 'C' && r.e.join() === 'CCCCC,S,170', `없는 등급 · 범위 밖의 생년은 기본으로 ${r.d} ${r.e}`); ok(r.s === 'S' && r.c === 'C' && r.mul[0] > r.mul[1], '판에서도 그 수군 적성을 쓴다');
}
console.log('D 옛 정의 · E 저장');
{
  const r = run(N, `var q = customClean({ n: '옛사람', ldr: 60, war: 90, int: 60, pol: 50, cha: 60, apt: 'SABBC', sk: '', por: 'n37m02', on: true, at: 'me' }); newGame(0, 4, '194', true, 'normal', []); customAdd([q]); var o = offByName('옛사람'), s = serialize(); o.nav = 'S'; var s2 = serialize(); deserialize(s2); var p = offByName('옛사람'); return { by: q.by, nav: q.nav, apt: q.apt, age: ageOf(o), b: [p.by, p.nav, p.cust, ageOf(p)] };`);
  ok(r.by === 170 && r.nav === 'C' && r.apt === 'SABBC' && r.age === 25, `0.54 까지 만든 사람은 170년생(194년에 25세) · 수군 C ${JSON.stringify(r)}`); ok(r.b.join() === '170,S,1,25', `저장하고 열어도 생년 · 수군이 남는다 ${r.b}`);
}
console.log(`v55: ${pass} 통과 · ${fail} 실패`); process.exit(fail ? 1 : 0);
