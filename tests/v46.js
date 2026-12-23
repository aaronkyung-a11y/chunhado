// v0.46 — 규칙 시험: 전투의 장면(99) — 규칙은 하나도 바뀌지 않는다 · 무너진 부대의 기록 · 어느 장면을 고르는가.   node tests/v46.js      (SRC=<소스 폴더> · OLD=<0.45 의 소스 폴더>)
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src'), OLD = process.env.OLD || path.join(base, 'build/logs/v046/src045');
function mk(r, war) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array, Uint16Array };
  vm.createContext(ctx); for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(r, f), 'utf8'), ctx, { filename: f });
  if (war) vm.runInContext('var UI = {}, CALLS = [], POR_URL = {}; function videoOk() { return UI.video !== false; } function cinePlay(n, o, d) { CALLS.push([n, o.cap, o.sub, o.war.filter, o.war.n]); if (o.played) o.played(); if (d) d(false); } function $() { return null; }\n' + fs.readFileSync(path.join(r, 'war.js'), 'utf8'), ctx, { filename: 'war.js' });
  return ctx;
}
let pass = 0, fail = 0; function ok(c, m) { if (c) { pass++; if (process.env.V) console.log('  ✓ ' + m); } else { fail++; console.log('  ✗ ' + m); } }
const run = (ctx, code) => JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx));
const N = mk(root, true);
console.log('A 규칙은 그대로다');
if (fs.existsSync(path.join(OLD, 'core.js')) && /GAME_VERSION = 'v0\.46'/.test(fs.readFileSync(path.join(root, 'data.js'), 'utf8'))) {      // 0.46 의 소스로만 견준다(그 뒤로는 기록과 규칙이 바뀌었다)
  const O = mk(OLD, false);
  for (const [sc, seed, t] of [['194', 3, 40], ['207', 8, 40], ['219', 2, 30]]) {
    const code = `scenarioUse('${sc}'); newGame(0, ${seed}, '${sc}'); G.aiOnly = true; for (var t = 0; t < ${t} && !G.over; t++) { endTurn(); EVQ.length = 0; } var s = serialize(); return [s.length, strHash(s.replace(/v0\\.4\\d/g, 'v'))];`;
    const a = run(N, code), b = run(O, code); ok(a[0] === b[0] && a[1] === b[1], `${sc}년 #${seed} AI 끼리 ${t}턴: 0.45 와 저장이 글자까지 같다(${a[0]}자)`);
  }
} else console.log('  (OLD 가 없어 건너뜀)');
console.log('B 무너진 부대의 기록');
{
  const b = run(N, `scenarioUse('207'); newGame(8, 5, '207'); G.peace.until = 0; var o = { act: 0, dead: 0, n: 0, big: 0, ko: 0, kt: {}, bad: [], fall: 0, fallU: 0 };
    for (var t = 0; t < 110 && !G.over; t++) { REPORT = []; EVQ = []; var nx = turnStepper(), go = true; while (go) { go = nx(); EVQ.forEach(function (e) { if (e.t === 'act') { o.act++; if (e.dead) { o.dead++; e.dead.forEach(function (d) { o.n++; if (d.max >= WARF_K.min) o.big++; if (d.ko >= 0) { o.ko++; o.kt[d.kt] = (o.kt[d.kt] || 0) + 1; if (off(d.ko).f !== d.by && G.factions[d.by] && G.factions[d.by].alive && off(d.ko).st === 'active') o.bad.push(d.n); } if (!d.n || d.max <= 0) o.bad.push('빈 기록'); }); } if (e.res && e.res.killed && !e.dead) o.bad.push('궤멸인데 기록이 없다 ' + e.name); } if (e.t === 'fall') { o.fall++; if (e.ut && e.uo >= 0) o.fallU++; } }); EVQ.length = 0; } }
    o.left = DEADQ.length; return o;`);
  ok(b.dead > 20 && b.ko > b.n * 0.8 && !b.bad.length, `싸움 ${b.act}번에서 궤멸 ${b.dead}번 — 무너뜨린 부대를 아는 것 ${b.ko} / ${b.n}, 병사 ${5000} 이상이던 것 ${b.big} ${JSON.stringify(b.kt)} ${b.bad.slice(0, 3)}`); ok(b.fall > 3 && b.fallU === b.fall, `함락 ${b.fall}번 모두 친 부대가 적혀 있다`); ok(b.left < 25, '기록이 쌓이지 않는다 ' + b.left);
}
console.log('C 장면 고르기');
{
  const c = run(N, `scenarioUse('207'); newGame(0, 5, '207'); G.turn = 40; var me = G.player, zy = offByName('조조').id, D = function (x) { var d = { f: 2, n: '황개', o: 0, max: 9000, trans: false, wet: false, burn: false, by: me, ko: zy, kn: 2, kt: 'spear', kw: false }; for (var k in x) d[k] = x[k]; return d; }, K1 = function (x, b) { var w = warOfDead([D(x)], b); return w && w.k; }, o = {};
    o.kinds = [K1({}), K1({ kt: 'cav' }), K1({ kt: 'bow' }), K1({ wet: true }), K1({}, true), K1({ f: me, by: 2, ko: -1 }), K1({ max: 3000 }), K1({ by: 3 }), K1({ trans: true }), K1({ kt: 'ram' })];
    var X = baseByName('강릉'), g = baseByName('호로관'), F = function (e) { var w = warOfFall(e); return w && w.k; }; o.fall = [F({ b: X, by: me, old: 2, ut: 'spear', uo: zy }), F({ b: X, by: me, old: 2, ut: 'ram', uo: zy }), F({ b: X, by: 2, old: me, ut: 'spear', uo: 0 }), F({ b: X, by: 2, old: 3, ut: 'spear' }), F({ b: g, by: me, old: 2 }), F({ b: X, by: me, old: -1 })];
    CALLS = []; var n = 0, done = function () { n++; }; warShow(warOfDead([D({})]), done); warShow(warOfDead([D({})]), done); warShow(warOfDead([D({ kt: 'cav' })]), done); warShow(warOfDead([D({ kt: 'bow' })]), done); warShow(warOfFall({ b: X, by: me, old: 2, ut: 'spear', uo: zy }), done); warShow(null, done); o.calls = CALLS.map(function (x) { return x[0]; }); o.done = n; o.txt = CALLS.map(function (x) { return x[1] + ' / ' + x[2]; });
    G.turn += 3; CALLS = []; warShow(warOfDead([D({})]), done); o.again = CALLS.length; UI.warf = false; CALLS = []; warShow(warOfFall({ b: X, by: me, old: 2, ut: 'spear', uo: zy }), done); UI.warf = true; UI.video = false; warShow(warOfFall({ b: X, by: me, old: 2, ut: 'spear', uo: zy }), done); UI.video = true; o.off = CALLS.length; o.done2 = n;
    o.f = G.factions.map(function (F) { return F.name + ':' + warFilter('wall', F.id); }).join(' '); o.fire = warFilter('fire', 0); return o;`);
  ok(c.kinds.join() === 'foot,cav,bow,ship,fire,rout,,,,foot', '창극 · 기병 · 노 · 배 · 불 · 내 군사 / 작은 부대 · 남의 싸움 · 수송대는 없다: ' + c.kinds.join()); ok(c.fall.join() === 'wall,gate,lost,,,', '함락: 성벽 · 충차면 성문 · 내 성을 잃음 / 남의 일 · 관문 · 빈 성은 없다: ' + c.fall.join());
  ok(c.calls.join() === 'war_foot,war_cav,war_wall' && c.done === 6, '한 번에 두 편까지 · 같은 장면은 사이를 둔다 · 함락은 늘 — 어느 때든 다음으로 넘어간다: ' + c.calls.join() + ' · ' + c.done); ok(c.again === 1 && c.off === 0 && c.done2 === 9, '세 턴 뒤에는 다시 · 끄면 나오지 않는다'); console.log('     ', c.txt.join(' | ')); console.log('     ', c.f); ok(c.fire === '', '불이 나오는 장면은 빛깔을 돌리지 않는다');
}
console.log('v0.46 규칙: 통과 ' + pass + ' · 실패 ' + fail); process.exit(fail ? 1 : 0);
