// v0.54 — 신무장의 자리(12-24 "a,d 로 하고 신무장 메뉴를 메인으로 빼서 시나리오와 전혀 독립적으로 운영되어야한다")      node tests/v54.js      LONG=1 이면 AI 끼리 오래
//   A 신무장이 없으면 0.53 과 똑같다   B 아홉 시대 어디서나 나온다 · 본래의 시대 자료는 그대로   C 본거지   D 소속(뒤를 이은 집안 · 재야)   E 첫 한 해   F 저장 · 옛 정의
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src'), old = process.env.OLD || path.join(base, 'build/logs/v054/src053');
function mk(r) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array, Uint16Array }; vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'rel.js', 'grand.js', 'tribes.js', 'isle.js', 'ai.js']) if (fs.existsSync(path.join(r, f))) vm.runInContext(fs.readFileSync(path.join(r, f), 'utf8'), ctx, { filename: f });
  const src = fs.readFileSync(path.join(__dirname, 'sim.js'), 'utf8'), m = src.match(/function invariants[\s\S]*?\n}\n/); if (m) vm.runInContext(m[0], ctx); return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0; function ok(c, m) { if (c) { pass++; if (process.env.V) console.log('  ok ' + m); } else { fail++; console.log('  ✗ ' + m); } }
const N = mk(root), ERAS = ['184', '190', '194', '200', '207', '219', '221', '227', '234'];
const P = `function X(n, at, o) { var x = { n: n, ldr: 80, war: 80, int: 80, pol: 80, cha: 80, apt: 'AABAB', sk: '', por: 'n37m03', on: true, at: at }; for (var k in o || {}) x[k] = o[k]; return x; }
  function own(S) { var m = {}; S.factions.forEach(function (f) { f.cities.forEach(function (c) { m[c] = (m[c] ? m[c] + '+' : '') + f.n; }); }); return m; }`;
console.log('A 신무장이 없으면 0.53 과 똑같다');
{
  const O = mk(old), sim = (y, s) => `scenarioUse('${y}'); newGame(0, ${s}, '${y}'); G.aiOnly = true; for (var i = 0; i < 40 && !G.over; i++) { endTurn(); EVQ.length = 0; } return strHash(serialize());`;
  for (const [y, s] of [['190', 5], ['200', 9], ['219', 3]]) { const a = run(O, sim(y, s)), b = run(N, sim(y, s)); ok(a === b, `${y}년 씨앗 ${s}: AI 끼리 40턴이 0.53 과 같다 ${a} ${b}`); }
}
console.log('B 아홉 시대');
for (const y of ERAS) {
  const r = run(N, P + `var D = [X('가람', 'lord', { home: '신야', col: 1 }), X('나래', 'lord'), X('다온', 'serve', { to: '가람' }), X('라온', 'serve', { to: '조조' }), X('마루', 'free'), X('바론', 'me'), X('사라', 'lord', { on: false })]; D.forEach(function (x) { x.by = ${y} - 24; });      
    var S0 = scenarioPeek('${y}'), h = JSON.stringify(S0), n = S0.factions.length, n0 = S0.officers.length; newGame(n, 4, '${y}', true, 'normal', D); customAdd(D.filter(function (x) { return x.at === 'me'; }));
    var g = offByName('가람'), F = G.factions[n], bad = invariants ? invariants() : [], dup = own(custScen(S0, D, 4)), d2 = 0; for (var k in dup) if (dup[k].indexOf('+') > 0) d2++;
    return { same: JSON.stringify(S0) === h && !SCENARIO.cust && SCENARIO === S0, nf: G.factions.length - n, lord: F.lord === g.id && F.name === '가람' && F.cust === 1 && F.lord >= n0, city: facCities(n).map(function (b) { return b.n; }).join(), idx: S0.officers.every(function (o, i) { return G.officers[i].n === o.n; }),
      vas: offByName('다온').f === n, me: offByName('바론').f === n, rest: !offByName('사라'), free: offByName('마루').st === 'hidden' && offByName('마루').f === -1 && G.bases[offByName('마루').loc].kind === 'city', cnt: facOfficers(n).length, age: ageOf(g), bad: (bad || []).slice(0, 3), dup: d2, empty: G.factions.filter(function (f) { return !facCities(f.id).length; }).length, peace: G.peace.until, lords: G.factions.every(function (f) { return f.lord >= 0 && G.officers[f.lord].f === f.id && G.bases[G.officers[f.lord].loc].owner === f.id; }), stray: G.officers.filter(function (o) { return o.f >= 0 && o.st === 'active' && G.bases[o.loc].owner !== o.f; }).length };`);
  ok(r.same && r.idx, `${y}: 본래의 시대 자료 · 무장의 번호가 그대로다`);
  ok(r.nf === 2 && r.lord && r.vas && r.me && r.rest && r.free && r.cnt >= 5 && r.age === 25 && r.peace === 37, `${y}: 군주 둘(가람은 ${r.city}) · 부하 · 내 부하 · 재야 · 쉼 — 무장 ${r.cnt}명 · 보호 ${r.peace - 1}턴`);
  ok(!r.dup && !r.empty && r.lords && !r.stray && !r.bad.length, `${y}: 한 성에 두 주인이 없고, 성이 없는 세력도, 남의 성에 선 무장도 없다 ${JSON.stringify(r)}`);
}
console.log('C 본거지');
{
  const r = run(N, P + `var S = scenarioPeek('194'), o0 = own(S), a = custScen(S, [X('가람', 'lord', { home: '신야' })], 1), b = custScen(S, [X('가람', 'lord', { home: '업' })], 1), c = custScen(S, [X('가람', 'lord', { home: '평원' })], 1), d = custScen(S, [X('가람', 'lord', { home: '신야' }), X('나래', 'lord', { home: '신야' })], 1), e = custScen(scenarioPeek('219'), [X('가람', 'lord')], 1), n = S.factions.length;
    var six = custScen(S, ['가람', '나래', '다온', '라온', '마루', '바론', '사라'].map(function (q) { return X(q, 'lord'); }), 1), yu = S.factions.map(function (f) { return f.n; }).indexOf('원소');
    return { a: a.factions[n].cities, b: b.factions[n].cities, bo: o0['업'], c: c.factions[n].cities, cy: c.factions[yu].cities, moved: c.officers.filter(function (o) { return o.f === yu && o.c === '평원'; }).length, was: S.officers.filter(function (o) { return o.f === yu && o.c === '평원'; }).length, d: [d.factions[n].cities[0], d.factions[n + 1].cities[0]], e: [e.factions[4].cities[0], own(scenarioPeek('219'))[e.factions[4].cities[0]]], six: six.factions.length - n, cols: six.factions.slice(n).map(function (f) { return f.color; }), desc: [a.factions[n].desc, c.factions[n].desc] };`);
  ok(r.a.join() === '신야' && r.b.join() !== '업' && r.bo === '원소', `빈 성은 그대로(신야), 남의 본거지(업)면 가까운 성(${r.b}) `);
  ok(r.c.join() === '평원' && r.cy.indexOf('평원') < 0 && r.moved === 0, `주인이 있는 성(평원)은 떼어 받는다 — 있던 ${r.was}명은 원소의 다른 성(${r.cy})으로`);
  ok(r.d[0] === '신야' && r.d[1] !== '신야', `둘이 같은 성을 바라면 나중 사람은 가까운 성(${r.d[1]})`);
  ok(r.e[1] === '조조', `빈 성이 없는 시대(219)에는 가장 큰 세력의 성(${r.e.join(' · ')})`);
  ok(r.six === 5 && new Set(r.cols).size === 5, `군주는 다섯까지 · 색이 저마다 다르다 ${r.cols}`); ok(/깃발/.test(r.desc[0]) && /원소에게서 평원을 얻어/.test(r.desc[1]), '소개: ' + r.desc.join(' / '));
}
console.log('D 소속');
{
  const r = run(N, P + `function who(y, to, more) { var S = custScen(scenarioPeek(y), [X('라온', 'serve', { to: to })].concat(more || []), 1), o = S.officers[S.officers.length - 1 - (more ? 0 : 0)]; o = S.officers.filter(function (q) { return q.n === '라온'; })[0]; return o.f >= 0 ? S.factions[o.f].n : '재야'; }
    return [who('194', '조조'), who('227', '조조'), who('194', '조비'), who('219', '손견'), who('234', '원소'), who('200', '가람', [X('가람', 'lord')]), who('200', '가람', [X('가람', 'lord', { on: false })]), who('200', '가람', [X('가람', 'free')])];`);
  ok(r.join() === '조조,조예,조조,손권,재야,가람,재야,재야', '이름 → 뒤를 이은(앞선) 집안 → 재야 ' + r);
  const f = run(N, P + `var D = [X('마루', 'free')], out = []; for (var s = 1; s < 9; s++) { newGame(0, s, '200', true, 'normal', D); out.push(G.bases[offByName('마루').loc].n); } var b = G.bases[offByName('마루').loc]; return { c: out, h: hiddenOfficers(b).some(function (o) { return o.n === '마루'; }), w: isWoman(offByName('마루')) };`);
  ok(new Set(f.c).size >= 4 && f.h && !f.w, '재야는 판마다 다른 도시에 숨어 있고 탐색에 걸린다 ' + f.c);
}
console.log('E 첫 한 해');
{
  const r = run(N, P + `newGame(0, 4, '194', true, 'normal', [X('가람', 'lord', { home: '신야' })]); var n = G.factions.length - 1; G.turn = 30; var a = [aiMayStrike(2, n), aiMayStrike(n, 2), aiMayStrike(n, -1), aiMayStrike(n, 0)]; G.peace.broken[n] = true; a.push(aiMayStrike(n, 0)); G.turn = 37; return a.concat([aiMayStrike(3, n), aiMayStrike(n, 3), custCalm(n)]);`);
  ok(r.join() === 'false,false,true,false,true,true,true,false', '첫 한 해는 서로 성을 치지 않는다(빈 성은 차지한다) · 내가 먼저 치면 내게는 되갚는다 · 한 해가 지나면 끝 ' + r);
}
console.log('F 저장 · 옛 정의');
{
  const r = run(N, P + `var D = [X('가람', 'lord', { home: '신야', col: 3 }), X('다온', 'serve', { to: '가람', por: 'n37f02' })]; newGame(20, 4, '194', true, 'normal', D); for (var i = 0; i < 6; i++) { endTurn(); EVQ.length = 0; } var s = serialize(); deserialize(s); var F = G.factions[20], g = offByName('가람'), k = customClean({ n: '옛사람', ldr: 60, war: 60, int: 60, pol: 60, cha: 60, por: 'n37m01' }), k2 = customClean({ n: '둘', at: 'serve', ldr: 60, war: 60, int: 60, pol: 60, cha: 60 }), k3 = customClean({ n: '셋', at: 'lord', home: '함곡관', col: 99, ldr: 60, war: 60, int: 60, pol: 60, cha: 60 });
    return { n: F.name, d: F.desc, c: F.color, h: homeF(g), w: isWoman(offByName('다온')), at: [k.at, k2.at, k3.home, k3.col], house: facHouse(20), t: G.turn, bio: bioOf(g), n: G.factions.length };`);
  ok(r.n === 21 && r.d && r.c === '#5ea4bd' && r.w && r.house === '가람' && r.t === 7 && /주인이 되었다/.test(r.bio), '저장하고 열어도 세력 · 소개 · 색 · 열전이 그대로 ' + r.bio); ok(r.at.join() === 'me,free,,-1', '옛 정의는 내 부하 · 섬길 이가 없으면 재야 · 관문은 본거지가 못 된다 ' + r.at);
}
if (process.env.LONG) {
  console.log('G AI 끼리(신무장 군주 다섯)');
  for (const y of ERAS) { const r = run(N, P + `newGame(0, 11, '${y}', true, 'normal', [X('가람', 'lord'), X('나래', 'lord', { home: '낙양' }), X('다온', 'lord', { home: '성도' }), X('라온', 'lord', { home: '건업' }), X('마루', 'lord', { home: '양평' }), X('바론', 'serve', { to: '가람' }), X('사라', 'free')]); G.aiOnly = true; var bad = []; var y1 = 0; for (var i = 0; i < 120 && !G.over; i++) { endTurn(); EVQ.length = 0; if (i === 35) y1 = G.factions.slice(-5).filter(function (f) { return f.alive && facCities(f.id).length; }).length; if (i % 12 === 0) { bad = bad.concat(invariants() || []); if (bad.length) break; } } return { bad: bad.slice(0, 3), y1: y1, live: G.factions.slice(-5).filter(function (f) { return f.alive && facCities(f.id).length; }).length, t: G.turn };`);
    ok(!r.bad.length && r.y1 >= 4, `${y}: 120턴 동안 어긋남 없음 ${r.bad} — 신무장 군주 다섯 가운데 한 해 뒤 ${r.y1} · 40달 뒤 ${r.live}`); if (!process.env.V) console.log('   ' + y, JSON.stringify(r)); }
}
console.log(`v54: ${pass} 통과 · ${fail} 실패`); process.exit(fail ? 1 : 0);
