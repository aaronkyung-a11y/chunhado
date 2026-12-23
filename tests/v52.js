// v0.52 — 규칙 시험: 특기 · 계략의 새 이름(v0.53 부터 AI 의 견줌은 0.52 의 소스로 — 지도가 달라졌다). 이름만 바뀌고 하는 일은 0.51 과 같은가 · 옛 저장과 직접 만든 무장이 새 이름으로 열리는가.   node tests/v52.js   (OLD=<0.51 의 소스 폴더>)
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src'), old = process.env.OLD || path.join(base, 'build/logs/v052/src051');
const NM = JSON.parse(fs.readFileSync(path.join(base, 'build/v052/names.json'), 'utf8')), SK = {}; for (const k in NM.sk) SK[k] = NM.sk[k][0];
function mk(r) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array, Uint16Array };
  vm.createContext(ctx); for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'rel.js', 'grand.js', 'tribes.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(r, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
let pass = 0, fail = 0; function ok(c, m) { if (c) { pass++; if (process.env.V) console.log('  ✓ ' + m); } else { fail++; console.log('  ✗ ' + m); } }
const run = (ctx, code) => JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx));
const P052 = path.join(base, 'build/logs/v053/src052'), N = mk(root), news = Object.values(SK), olds = Object.keys(SK);
console.log('A 이름');
{
  const a = run(N, `return { tag: Object.keys(SKILL_TAG), txt: Object.keys(SKILLS), all: JSON.stringify([SKILL_TAG, SKILLS]), pl: PLOYS.map(function (p) { return p.id + ':' + p.name; }), pd: JSON.stringify(PLOYS), old: SK_OLD, st: ['rumor', 'confused'].map(function (s) { return statusName ? statusName(s) : ''; }) };`.replace('statusName ? statusName(s) : \'\'', "''"));
  ok(a.tag.length === 46 && a.txt.length === 46 && new Set(a.tag).size === 46 && a.tag.every(k => news.includes(k)) && a.txt.every(k => news.includes(k)), '특기 마흔여섯이 모두 새 이름이다');
  ok(!olds.some(k => k !== '화공' && a.all.includes(k + ' ') || a.tag.includes(k)), '풀이에도 옛 이름이 없다');
  ok(a.pl.join() === 'fire:화공,confuse:현혹,rumor:허보,douse:불 끄기,calm:수습,ambush:매복,discord:이간', '계략 일곱: ' + a.pl.join(' · ')); ok(!/화계|교란|위보/.test(a.pd + a.all), '풀이의 계략 이름도 새것이다');
  const names = new Set(run(N, `return SCENARIO.officers.map(function (o) { return o.n; });`)); ok(!news.some(k => names.has(k)), '특기의 이름이 무장의 이름과 겹치지 않는다');
  const b = run(N, `var bad = [], n = 0; SCENARIO.officers.forEach(function (o) { if (o.sk) { n++; if (!SKILLS[o.sk]) bad.push(o.n + o.sk); } }); return { bad: bad, n: n };`); ok(!b.bad.length && b.n > 250, `명부의 특기 ${b.n}명 모두 새 이름 ${b.bad.slice(0, 4)}`);
}
if (fs.existsSync(path.join(old, 'core.js'))) {
  console.log('B 하는 일은 0.51 과 같다');
  const O = mk(old), W2 = fs.existsSync(path.join(P052, 'core.js')) ? mk(P052) : N, sim = (s, y, n) => `scenarioUse('${y}'); newGame(0, ${s}, '${y}'); G.aiOnly = true; for (var i = 0; i < ${n} && !G.over; i++) { endTurn(); EVQ.length = 0; } var g = JSON.parse(serialize()); delete g.log; return { t: G.turn, off: g.officers.map(function (o) { return [o.n, o.sk || '', o.f, o.st, o.loc, o.loy, o.merit]; }), b: g.bases.map(function (b) { return [b.owner, b.troops, b.gold, b.food, b.order]; }), u: g.units, f: g.factions };`;
  for (const [s, y, n] of [[7, '194', process.env.LONG ? 90 : 30], [21, '207', process.env.LONG ? 90 : 30]]) {
    const o = run(O, sim(s, y, n)), w = run(W2, sim(s, y, n)); o.off.forEach(x => { if (x[1]) x[1] = SK[x[1]]; });
    const A = JSON.stringify([o.t, o.off, o.b]), C = JSON.stringify([w.t, w.off, w.b]); ok(A === C, `${y}년 · 씨 ${s}: AI 끼리 ${n}턴 — 무장과 거점이 0.51 과 글자 하나 다르지 않다(이름만 빼고)`);
    ok(JSON.stringify(o.u) === JSON.stringify(w.u), `${y}년: 싸움터의 부대도 같다`);
  }
  console.log('C 옛 저장');
  const sv = run(O, `scenarioUse('200'); newGame(0, 3, '200'); customAdd([{ n: '홍길동', ldr: 60, war: 90, int: 60, pol: 50, cha: 60, apt: 'ABBBB', sk: '논객', por: CUSTOM_POR[0] }]); for (var i = 0; i < 4; i++) { endTurn(); EVQ.length = 0; } return { s: serialize(), sk: G.officers.map(function (o) { return o.sk || ''; }) };`);
  const c = run(N, `deserialize(${JSON.stringify(sv.s)}); var a = G.officers.map(function (o) { return o.sk || ''; }); var s2 = serialize(); deserialize(s2); return { a: a, b: G.officers.map(function (o) { return o.sk || ''; }), bio: bioOf(offByName('홍길동')), k: customClean({ n: '홍길동', ldr: 60, war: 90, int: 60, pol: 50, cha: 60, apt: 'SABBC', sk: '논객', por: CUSTOM_POR[0] }).sk };`);
  ok(c.a.length >= sv.sk.length && sv.sk.every((k, i) => c.a[i] === (k ? SK[k] : '')) && c.a.join() === c.b.join(), `0.51 의 저장: 특기 ${sv.sk.filter(Boolean).length}명이 제 짝의 새 이름으로 바뀐다 · 다시 열어도 그대로`);
  ok(c.k === '언변' && !/논객/.test(c.bio), '직접 만든 무장의 옛 특기도 새 이름으로 — ' + c.k);
} else console.log('  (0.51 의 소스가 없어 견줌은 건너뜀)');
console.log(`\n${pass} 통과 · ${fail} 실패`); process.exit(fail ? 1 : 0);
