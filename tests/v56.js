// v0.56 — 일본어 판(12-26 "일본어 버전으로 만들어볼까? 처음에 언어를 선택가능하게해서")
//   A 표로 바꾼 코드를 한국어로 돌리면 본래 코드와 똑같다   B 일본어로 돌려도 판(저장)이 같다 — 다른 것은 기록의 글뿐이다   C 이름과 옛 기록을 옮긴다   D 다른 언어로 저장한 판을 연다
const fs = require('fs'), vm = require('vm'), path = require('path'), cp = require('child_process'), os = require('os');
const base = path.join(__dirname, '..'), root = path.join(base, 'src'), dir = fs.mkdtempSync(path.join(os.tmpdir(), 'v56-'));
cp.execFileSync('python3', [path.join(base, 'tools/langpack.py'), 'emit', dir]);
const RULE = ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'rel.js', 'grand.js', 'tribes.js', 'isle.js', 'ai.js'];
function mk(r, lang) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, RegExp, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array, Uint16Array }; if (lang) ctx.LANG = lang; vm.createContext(ctx);
  for (const f of (lang ? ['_lang.js', 'lang.js'] : []).concat(RULE)) vm.runInContext(fs.readFileSync(path.join(r, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0; function ok(c, m) { if (c) { pass++; if (process.env.V) console.log('  ok ' + m); } else { fail++; console.log('  ✗ ' + m); } }
const OLD = process.env.OLD || path.join(base, 'build/logs/v056/src0551'), S = mk(root, ''), K = mk(dir, 'ko'), J = mk(dir, 'ja');
const sim = (y, s, n) => `scenarioUse('${y}'); newGame(0, ${s}, '${y}'); G.aiOnly = true; for (var i = 0; i < ${n} && !G.over; i++) { endTurn(); EVQ.length = 0; }`;
const GAMES = process.env.FAST ? [["200", 9, 20]] : [['184', 2, 90], ['194', 5, 60], ['200', 9, 60], ['207', 1, 60], ['219', 4, 60], ['227', 3, 90], ['234', 6, 60]];
if (fs.existsSync(OLD)) {
  console.log('0 규칙이 0.55.1 과 똑같다'); const O = mk(OLD, '');
  for (const [y, s, n] of GAMES) { const a = run(O, sim(y, s, n) + 'return strHash(serialize());'), b = run(S, sim(y, s, n) + 'return strHash(serialize());'); ok(a === b, `${y}년 씨앗 ${s}: ${n}턴 뒤가 0.55.1 과 같다 ${a} ${b}`); }
}
console.log('A 한국어로 돌리면 본래 코드와 같다');
for (const [y, s, n] of GAMES) { const a = run(S, sim(y, s, n) + 'return strHash(serialize());'), b = run(K, sim(y, s, n) + 'return strHash(serialize());'); ok(a === b, `${y}년 씨앗 ${s}: ${n}턴 뒤의 저장이 글자까지 같다 ${a} ${b}`); }
console.log('B 일본어로 돌려도 판이 같다');
const HAN = /[가-힣]/, JA = /[ぁ-んァ-ヶ一-龥]/;
function diff(a, b, p, out) {
  if (a === b) return; if (a && b && typeof a === 'object' && typeof b === 'object') { const ks = new Set(Object.keys(a).concat(Object.keys(b))); for (const k of ks) diff(a[k], b[k], p.concat(Array.isArray(a) ? '#' : k), out); return; }
  out.push([p.join('.'), a, b]);
}
const seen = {};
for (const [y, s, n] of GAMES) {
  const code = sim(y, s, n) + 'var g = JSON.parse(serialize()); return g;', a = run(K, code), b = run(J, code), D = []; diff(a, b, [], D);
  const tx = D.filter(x => typeof x[1] === 'string' && typeof x[2] === 'string'), no = D.filter(x => !(typeof x[1] === 'string' && typeof x[2] === 'string'));
  for (const x of tx) (seen[x[0]] = seen[x[0]] || []).push([x[1], x[2]]);
  ok(!no.length, `${y}년: 글이 아닌 것이 다르지 않다 ${JSON.stringify(no.slice(0, 4)).slice(0, 300)}`);
}
for (const k in seen) console.log('   글이 다른 자리', k, seen[k].length, JSON.stringify(seen[k][0]).slice(0, 160));
const LOGS = /^(log|events|succ)\./; const other = Object.keys(seen).filter(k => !LOGS.test(k)); ok(!other.length, '글이 다른 곳은 기록뿐이다 ' + JSON.stringify(other));
console.log('C 이름과 옛 기록을 옮긴다');
{
  const T = (s) => run(J, 'return tl(' + JSON.stringify(s) + ');'), eq = (a, b) => { const r = T(a); ok(r === b, a + ' → ' + r + (r === b ? '' : '   (바란 것 ' + b + ')')); };
  eq('조조', '曹操'); eq('제갈량', '諸葛亮'); eq('허창', '許昌'); eq('조조軍', '曹操軍'); eq('관우が 허창を 占領', '関羽が許昌を占領'); eq('武力 90 対 80', '武力 90 対 80');
  eq('불 끄기', '消火'); eq('장강 어귀', run(J, "return L_V['장강 어귀'];")); eq('200년 1월 상순', '200年 1月上旬'); eq('조조군이 허창을 점령', '曹操軍が許昌を占領');
  const mine = run(J, sim('200', 3, 2) + "G.aiOnly = false; customAdd([{ n: '김경호', ldr: 70, war: 70, int: 70, pol: 70, cha: 70, apt: 'BBBBB', nav: 'B', by: 170, sk: '', por: 'n37m03', on: true, at: 'me' }]); return [offByName('김경호') ? 1 : 0, tl('김경호が 허창で'), tl('김경호')];");
  ok(mine[0] && mine[1] === '김경호が許昌で' && mine[2] === '김경호', '이용자가 지은 한글 이름은 그대로: ' + mine);
  // 한국어로 하던 판의 기록을 일본어로 본다: 옛 기록 가운데 한글이 남는 것이 드물어야 한다
  const old = run(K, sim('200', 9, 60) + 'return G.log.map(function (x) { return x.t; });').concat(run(K, sim('219', 4, 60) + 'return G.log.map(function (x) { return x.t; });'));
  const r = run(J, 'return ' + JSON.stringify(old) + '.map(tl);'), left = r.map((x, i) => [old[i], x]).filter(x => HAN.test(x[1])); ok(left.length < old.length * 0.02, `옛 기록 ${old.length}줄 가운데 한글이 남은 것 ${left.length}`); left.slice(0, 12).forEach(x => console.log('     ' + x.join('  →  ')));
  if (process.env.SHOW) r.filter((x, i) => i % 12 === 0).forEach((x) => console.log('   ' + x));
}
console.log('D 아이의 이름');
{
  const r = run(J, `var out = []; ['184', '200', '219'].forEach(function (y) { ${sim('XX', 7, 200).replace(/'XX'/g, 'y')} G.officers.forEach(function (o) { if (o.kid) out.push([o.n, o.sex || 'm', o.dad, tl(o.n)]); }); }); return out;`);
  const bad = r.filter(x => HAN.test(x[3])); ok(r.length > 5 && !bad.length, `아이 ${r.length}명의 이름이 모두 한자로 나온다 ${JSON.stringify(bad.slice(0, 5))}`); console.log('     ' + r.slice(0, 14).map(x => x[0] + '(' + x[2] + ')=' + x[3]).join(' '));
}
console.log('E 사건의 글');
{
  const SETUP = fs.readFileSync(path.join(__dirname, 'v44.js'), 'utf8').match(/const SETUP = `([\s\S]*?)`;/)[1].replace('/산 위에/', '/山の上/'); const E = mk(dir, 'ja'); vm.runInContext(fs.readFileSync(path.join(__dirname, 'sim.js'), 'utf8').match(/function invariants[\s\S]*?\n}\n/)[0], E); vm.runInContext(SETUP, E);
  const r = run(E, `var out = [], seen = {}; function put(id, a) { a.forEach(function (s) { s = tl(String(s || '')); if (s && !seen[id + s]) { seen[id + s] = 1; out.push([id, s]); } }); }
    function ask(E, x) { put(E.id, [E.n, E.text(x), E.say(x)[1]]); E.opts(x).forEach(function (o) { put(E.id, [o.t, o.s]); }); }
    HIST.forEach(function (E) { var sets = E.id === 'sangu' ? ['sangu', 'sangu1', 'sangu2'] : [E.id]; sets.forEach(function (sn) { if (!SET[sn]) return; [0, 1].forEach(function (hu) { try { SET[sn](); var x = E.who(); if (!x) return; if (hu) { G.player = x.f; x = E.who(); if (!x) return; } ask(E, x);
      E.opts(x).map(function (o) { return o.k; }).forEach(function (k) { for (var s = 0; s < 6; s++) { var kp = G.player; SET[sn](); if (hu) G.player = kp; for (var z = 0; z < s * 3; z++) rnd(); var y = E.who(); if (!y) continue; var o = E.opts(y).filter(function (q) { return q.k === k; })[0]; if (!o) continue; var r = histDo(E, y, o); put(E.id, [r.t].concat(r.e)); } }); } catch (e) { out.push([E.id, '오류 ' + e.message]); } }); }); });
    return out;`);
  const S2 = run(E, `var out = [], seen = {}; function put(id, a) { a.forEach(function (s) { s = tl(String(s || '')); if (s && !seen[id + s]) { seen[id + s] = 1; out.push([id, s]); } }); }
    [['184', 1], ['194', 2], ['200', 3], ['207', 4], ['219', 5], ['227', 6]].forEach(function (q) { scenarioUse(q[0]); newGame(0, q[1], q[0]); HIST_K.on = 1; SKY_K.on = 1; SKY_K.gap = 4; TRIBE_K.on = 1; TRIBE_K.raidP = 100; TRIBE_K.raidCool = 2; GRAND_K.on = 1; ISLE_K.on = 1;
      for (var i = 0; i < 150 && !G.over; i++) { endTurn(); EVQ.length = 0; var A = histAsk(), H = histOf(); if (!A && i % 6 === 5) { var bb = facBases(G.player).filter(function (z) { return z.kind === 'city' && baseOfficers(z).length > 1; })[0], os = bb ? baseOfficers(bb).slice(0, 2).map(function (o) { return o.id; }) : [];
        if (os.length) { if (i % 12 === 5) { var tid = TRIBES[Math.floor(i / 12) % 4].id; try { H.trWant = 0; trOf(tid).c = trOf(tid).c || {}; trOf(tid).x = { f: G.player, st: 'go', t: G.turn, n: 6000 + 4000 * (i % 3), o: os, b: bb.id }; H.ask = { id: 'tr_war', x: { f: G.player, tr: tid }, turn: G.turn }; } catch (e) { out.push(['tr_war', '오류 ' + e.message]); } } else H.ask = { id: i % 24 === 11 ? 'is_land' : 'is_man', x: { f: G.player, u: 0, o: os[0] }, turn: G.turn }; A = histAsk(); } } if (A) { var x = A.x; put(A.E.id, [A.E.n, A.E.text(x), A.E.say(x)[1]]); var L = A.E.opts(x); L.forEach(function (o) { put(A.E.id, [o.t, o.s]); }); var r = histAnswer(L[Math.floor(rnd() * L.length)].k); if (r) put(A.E.id, [r.t].concat(r.e || [])); } } });
    return out;`);
  const all = r.concat(S2), left = all.filter(x => HAN.test(x[1])), odd = all.filter(x => /undefined|NaN|[ぁ-ん一-龥] [ぁ-ん]/.test(x[1])), ids = [...new Set(all.map(x => x[0]))];
  ok(all.length > 300 && !left.length, `사건 ${ids.length}가지의 글 ${all.length}마디에 한글이 없다`); left.slice(0, 20).forEach(x => console.log('     ' + x.join('  '))); console.log('     띄어쓰기가 어색한 글 ' + odd.length); odd.slice(0, 25).forEach(x => console.log('     ' + x.join('  ')));
  if (process.env.OUT) fs.writeFileSync(process.env.OUT, all.map(x => x.join('\t').replace(/\n/g, '\\n')).join('\n'));
}
module.exports = { S, K, J, run, sim };
if (process.env.SHOW) { const L = run(J, sim('200', 9, 60) + 'return G.log.map(function (x) { return x.m || x.t || x; });'); const T = L.map(x => typeof x === 'string' ? x : JSON.stringify(x)); console.log(T.filter((x, i) => i % Math.max(1, Math.floor(T.length / 60)) === 0).join('\n')); }
console.log(`v56: ${pass} 통과 · ${fail} 실패`); process.exit(fail ? 1 : 0);
