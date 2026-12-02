// v0.28 — 47 옛 부하의 복귀 · 40 세력이 멸망한 까닭을 사건에 적는다 · 초상 묶음(색 보정 · 다시 그린 8장).   node tests/v28.js
//   A 포로로 잡혀 넘어간 무장(exF · exTo)을 옛 세력이 다시 사로잡으면 포로가 아니라 곧바로 돌아온다 — 부대가 궤멸할 때 · 거점이 떨어질 때 · 어느 세력에나 같다
//   B 돌아오지 않는 경우: 그 뒤 또 다른 세력으로 갔다 · 처음부터 그 세력 사람이다 · 군주다
//   C 멸망 사건(fallen): 무너뜨린 세력 · 마지막 거점 · 흩어진 무장 수
//   D 초상: 묶음의 장수는 그대로이고 그림은 0.27 과 다르다(다시 만들었다)
const fs = require('fs'), vm = require('vm'), path = require('path'), crypto = require('crypto');
const root = process.env.SRC || path.join(__dirname, '..', 'src');
function mk() {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0;
function ok(c, msg) { if (c) pass++; else { fail++; console.log('  ✗ ' + msg); } }
const PRE = `newGame(0, 11); G.aiOnly = false;
  var me = 0, en = 1, mine = facCities(me)[0], theirs = facCities(en)[0];
  function pick(f) { return G.officers.filter(function (o) { return o.f === f && o.st === 'active' && !isLord(o) && o.unit === null && G.factions[f].adv !== o.id && !bondOf(o); })[0]; }      /* 주군과 인연이 없는 사람(인연이 있으면 등용에 거의 응하지 않는다) */
  function capt(o, byF) { var hb = facCities(byF)[0]; o.loc = hb.id; captureOfficer(o, byF, hb); return hb; }          /* 사로잡는다 */
  function turn(o, byB) { var i = byB.captives.indexOf(o.id); if (i >= 0) byB.captives.splice(i, 1); if (o.st === 'captive' && o.f >= 0 && o.f !== byB.owner && G.factions[o.f].alive) { o.exF = o.f; o.exTo = byB.owner; } o.st = 'active'; o.f = byB.owner; o.capF = -1; o.loc = byB.id; pastNote(o); }   /* 등용에 응한 것과 같은 결과(주사위 없이) */
`;

console.log('A 옛 부하의 복귀');
const a1 = run(mk(), PRE + `
  var o = pick(me), name = o.n, hb = capt(o, en); var st1 = o.st, capF = o.capF; o.loy = 20;      /* 충성이 낮아야 등용에 응한다 */
  /* 진짜 등용으로 넘어가게: 확률을 볼 것 없이 응하게 주사위를 고른다 — recruitRoll 이 정한 값이 p 보다 작을 때까지 달을 넘긴다 */
  var env = G.officers.filter(function (x) { return x.f === en && x.st === 'active' && x.loc === hb.id && !isLord(x); })[0] || off(G.factions[en].lord);
  env.loc = hb.id; env.acted = false; G.factions[en].ap = 999;
  var joined = false, tries = 0;
  for (tries = 0; tries < 60 && !joined; tries++) { delete o.ask; env.acted = false; G.factions[en].ap = 999; var p = recruitChance(hb, env, o); if (recruitRoll(o) < p) { var r = cmdRecruit(hb, env.id, o.id); joined = !!(r.ok && r.joined); } else { { G.turn += 3; G.month = G.month % 12 + 1; if (G.month === 1) G.year++; }      /* 다음 달(주사위는 달마다 새로 정해진다) */; } }
  var mid = { f: o.f, exF: o.exF, exTo: o.exTo, st: o.st };
  if (!joined) { turn(o, hb); mid.forced = 1; mid.f = o.f; mid.exF = o.exF; mid.exTo = o.exTo; }
  /* 이제 내가 다시 사로잡는다 */
  EVQ.length = 0; var n0 = mine.captives.length, res = captureOfficer(o, me, mine), evs = EVQ.filter(function (e) { return e.t === 'back'; });
  return { name: name, st1: st1, capF: capF, joined: joined, tries: tries, mid: mid, res: res, f: o.f, st: o.st, loc: o.loc === mine.id, cap: mine.captives.length - n0, loy: o.loy, exF: o.exF === undefined, exTo: o.exTo === undefined, ev: evs.length ? evs[0] : null, log: G.log[G.log.length - 1].t, back: comesBack(o, me) };`);
ok(a1.st1 === 'captive' && a1.capF === 1, a1.name + ': 먼저 적에게 사로잡혔다');
ok(a1.mid.f === 1 && a1.mid.exF === 0 && a1.mid.exTo === 1, '적의 등용에 응해 넘어가면 떠나온 세력 · 넘어간 세력이 적힌다(exF 0 · exTo 1)' + (a1.joined ? ' — cmdRecruit 로 ' + a1.tries + '번째에' : ' — (주사위가 맞지 않아 같은 결과를 손으로 적용) ' + JSON.stringify(a1.mid)));
ok(a1.res === 'back' && a1.f === 0 && a1.st === 'active' && a1.loc && a1.cap === 0, '내가 다시 사로잡으면 포로가 되지 않고 곧바로 내 무장이 된다(잡은 거점에 선다 · 포로 칸은 그대로) ' + JSON.stringify([a1.res, a1.f, a1.st, a1.cap]));
ok(a1.loy >= 80 && a1.exF && a1.exTo && !a1.back, '충성 ' + a1.loy + '(80 이상) · 표시는 지워진다(다시 잡혀도 두 번 돌아오지 않는다)');
ok(a1.ev && a1.ev.o !== undefined && a1.ev.f === 0 && a1.ev.from === 1 && /옛 주군/.test(a1.log), '화면에 알릴 사건(back)과 기록이 남는다: ' + a1.log);

const a2 = run(mk(), PRE + `
  /* 부대가 궤멸할 때: 넘어간 옛 부하가 적 부대를 이끌다가 내게 궤멸당한다 */
  var o = pick(me), hb = capt(o, en); turn(o, hb);
  var u = { id: G.nextUnit++, f: en, type: 'spear', troops: 100, off: [o.id], c: mine.c + 2, r: mine.r, mor: 50, food: 100, dest: -1 }; o.unit = u.id; addUnit(u); u._capMul = 100;
  var n0 = mine.captives.length; destroyUnit(u, me);
  var r1 = { f: o.f, st: o.st, unit: o.unit, cap: mine.captives.length - n0, atMine: G.bases[o.loc].owner === me };
  /* 거점이 떨어질 때: 넘어간 옛 부하가 지키던 적의 성을 내가 함락한다 */
  var o2 = pick(me), hb2 = capt(o2, en); turn(o2, hb2);
  var E = facBases(en).filter(function (b) { return b.id !== theirs.id; })[0] || theirs; o2.loc = E.id;
  var others = baseOfficers(E).filter(function (x) { return x.id !== o2.id; }); others.forEach(function (x) { if (!isLord(x)) x.loc = theirs.id; });
  var mu = { id: G.nextUnit++, f: me, type: 'spear', troops: 5000, off: [pick(me).id], c: E.c + 1, r: E.r, mor: 80, food: 500, dest: -1 }; off(mu.off[0]).unit = mu.id; addUnit(mu);
  var tries = 0, got = null;
  for (var sd = 1; sd < 40 && !got; sd++) { var keep = JSON.stringify([o2.f, o2.st, o2.loc, o2.exF, o2.exTo]); G.seed = sd * 7919; var c0 = E.owner; if (c0 !== en) break; var sv = serialize(); captureBase(E, mu); if (o2.f === me && o2.st === 'active') got = { loc: o2.loc === E.id, owner: E.owner === me, cap: E.captives.indexOf(o2.id) < 0 }; else { loadGame(sv); mu = UMAP[mu.id]; E = G.bases[E.id]; o2 = off(o2.id); } tries++; }
  return { r1: r1, got: got, tries: tries };`);
ok(a2.r1.f === 0 && a2.r1.st === 'active' && a2.r1.unit === null && a2.r1.cap === 0 && a2.r1.atMine, '부대가 궤멸할 때 사로잡히면: 포로가 아니라 내 무장으로 가까운 내 성에 선다 ' + JSON.stringify(a2.r1));
ok(a2.got && a2.got.loc && a2.got.owner && a2.got.cap, '거점이 떨어질 때 사로잡히면: 그 거점의 내 무장이 된다 ' + JSON.stringify(a2.got) + ' (' + a2.tries + '번째 주사위)');

const a3 = run(mk(), PRE + `
  /* 어느 세력에나 같다: 적의 무장이 내게 잡혀 넘어왔다가, 적이 다시 사로잡으면 적에게 돌아간다 */
  var o = pick(en), name = o.n; capt(o, me); turn(o, mine); var mid = [o.f, o.exF, o.exTo];
  EVQ.length = 0; var res = captureOfficer(o, en, theirs), evs = EVQ.filter(function (e) { return e.t === 'back'; });
  return { name: name, mid: mid, res: res, f: o.f, st: o.st, ev: evs.length ? [evs[0].f, evs[0].from] : null };`);
ok(a3.mid.join() === '0,1,0' && a3.res === 'back' && a3.f === 1 && a3.st === 'active', a3.name + ': 내게 넘어왔던 적의 옛 무장도 적이 다시 잡으면 돌아간다(같은 규칙)');
ok(a3.ev && a3.ev[0] === 1 && a3.ev[1] === 0, '그 일도 내게 알린다(back: 돌아간 세력 1 · 떠난 세력 0)');

console.log('B 돌아오지 않는 경우');
const b = run(mk(), PRE + `
  var out = {};
  /* 처음부터 적의 사람 */
  var o1 = pick(en); out.plain = captureOfficer(o1, me, mine); out.plainSt = o1.st;
  /* 넘어간 뒤 또 다른 세력으로 갔다(셋째 세력의 등용) */
  var o2 = pick(me), third = 2, tb = facCities(third)[0]; capt(o2, en); turn(o2, facCities(en)[0]); capt(o2, third); o2.loy = 20;
  var env = G.officers.filter(function (x) { return x.f === third && x.st === 'active' && !isLord(x); })[0]; env.loc = tb.id; env.acted = false; G.factions[third].ap = 999;
  var joined = false; for (var t = 0; t < 80 && !joined; t++) { delete o2.ask; env.acted = false; G.factions[third].ap = 999; if (recruitRoll(o2) < recruitChance(tb, env, o2)) { var r = cmdRecruit(tb, env.id, o2.id); joined = !!(r.ok && r.joined); } else { G.turn += 3; G.month = G.month % 12 + 1; if (G.month === 1) G.year++; } }
  out.joined = joined; out.ex = [o2.exF, o2.exTo, o2.f];
  if (joined) { out.again = captureOfficer(o2, me, mine); out.againSt = o2.st; }
  /* 군주 */
  var L = off(G.factions[en].lord); L.exF = me; L.exTo = en; out.lord = comesBack(L, me);
  /* 넘어간 세력을 떠나 재야가 됐다 */
  var o3 = pick(me); capt(o3, en); turn(o3, facCities(en)[0]); o3.f = -1; o3.st = 'free'; out.free = comesBack(o3, me);
  return out;`);
ok(b.plain === 'cap' && b.plainSt === 'captive', '처음부터 적의 사람은 전처럼 포로가 된다');
ok(b.joined && b.ex[0] === 1 && b.ex[1] === 2 && b.ex[2] === 2 && b.again === 'cap' && b.againSt === 'captive', '넘어간 뒤 또 다른 세력으로 갔으면(포로로 잡혀 셋째 세력에) 표시는 그 세력 사이의 것으로 바뀐다 — 내가 잡으면 포로 ' + JSON.stringify(b.ex) + ' ' + b.again);
ok(b.lord === false && b.free === false, '군주는 돌아오지 않는다 · 넘어간 세력을 떠난 사람(재야)도 해당이 없다');

console.log('C 멸망 사건');
const c = run(mk(), `newGame(0, 11); G.aiOnly = false; var en = 1, bs = facBases(en), last = bs[0], i;
  for (i = 1; i < bs.length; i++) { bs[i].owner = -1; bs[i].troops = 0; }
  facUnits(en).forEach(function (u) { removeUnit(u); u.off.forEach(function (id) { off(id).unit = null; off(id).loc = last.id; }); });
  var nOff = G.officers.filter(function (o) { return o.f === en && (o.st === 'active' || o.st === 'travel'); }).length;
  var mine = facCities(0)[0], lead = G.officers.filter(function (o) { return o.f === 0 && o.st === 'active' && !isLord(o) && o.unit === null; })[0];
  var mu = { id: G.nextUnit++, f: 0, type: 'spear', troops: 9000, off: [lead.id], c: last.c + 1, r: last.r, mor: 80, food: 900, dest: -1 }; lead.unit = mu.id; addUnit(mu);
  EVQ.length = 0; captureBase(last, mu);
  var e = EVQ.filter(function (x) { return x.t === 'fallen'; })[0], cap = G.officers.filter(function (o) { return o.st === 'captive' && o.capF === 0; }).length;
  var out = { alive: G.factions[en].alive, e: e, nOff: nOff, cap: cap, free: G.officers.filter(function (o) { return o.pf === en && o.f === -1 && o.st === 'free'; }).length };
  /* 뒤를 이을 사람이 없어 사라질 때 */
  newGame(0, 11); EVQ.length = 0; factionCollapse(2); out.e2 = EVQ.filter(function (x) { return x.t === 'fallen'; })[0];
  /* 마지막 부대가 무너질 때 */
  newGame(0, 11); var f3 = 3, b3 = facBases(f3); b3.forEach(function (b) { b.owner = -1; }); var L3 = off(G.factions[f3].lord);
  facUnits(f3).forEach(function (u) { removeUnit(u); });
  var u3 = { id: G.nextUnit++, f: f3, type: 'spear', troops: 10, off: [L3.id], c: 5, r: 5, mor: 10, food: 0, dest: -1 }; L3.unit = u3.id; addUnit(u3);
  G.factions[f3].alive = true; EVQ.length = 0; destroyUnit(u3, 0); out.e3 = EVQ.filter(function (x) { return x.t === 'fallen'; })[0];
  return out;`);
ok(c.alive === false && c.e && c.e.f === 1 && c.e.by === 0 && c.e.b >= 0, '성을 함락해 무너뜨리면: 사건에 무너뜨린 세력(0) · 마지막 거점이 적힌다 ' + JSON.stringify(c.e));
ok(c.e && c.e.free + c.e.cap === c.nOff && c.e.capBy === c.cap && c.e.capBy <= c.e.cap, '그 세력의 무장 ' + c.nOff + '명 = 재야로 흩어진 ' + (c.e ? c.e.free : '?') + ' + 사로잡힌 채 주인을 잃은 ' + (c.e ? c.e.cap : '?') + '(그 가운데 무너뜨린 내가 잡은 ' + (c.e ? c.e.capBy : '?') + '명)');
ok(c.e2 && c.e2.f === 2 && c.e2.by === -1 && c.e2.b === -1, '뒤를 이을 사람이 없어 사라지면 무너뜨린 세력이 없다(by -1) ' + JSON.stringify(c.e2));
ok(c.e3 && c.e3.f === 3 && c.e3.by === 0 && c.e3.b === -1, '마지막 부대가 무너져 사라지면 거점이 없다(b -1) ' + JSON.stringify(c.e3));

console.log('D 초상 묶음');
function pack(name, dir) { const t = fs.readFileSync(path.join(dir || root, 'assets_' + name + '.js'), 'utf8'); return JSON.parse(t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1)); }
function main(dir) { const a = {}; vm.createContext(a); vm.runInContext(fs.readFileSync(path.join(dir || root, 'assets.js'), 'utf8'), a); return { por: JSON.parse(vm.runInContext('JSON.stringify(PORTRAITS)', a)), scn: JSON.parse(vm.runInContext('JSON.stringify(SCENES)', a)), title: vm.runInContext('TITLE_IMG.length', a) }; }
const M = main(), P = pack('p253'), Q = pack('pool');
ok(Object.keys(M.por).length === 265 && Object.keys(M.scn).length === 265 && Object.keys(P.por).length === 253 && Object.keys(Q.por).length === 120, '장수는 그대로: 주요 265 · 개별 253 · 공용 120');
ok([M.por, M.scn, P.por, P.scn, Q.por, Q.scn].every(d => Object.keys(d).every(k => d[k].startsWith('UklGR') && d[k].length > 8000)), '모두 WebP 그림이다');
const OLD = path.join(__dirname, '..', 'build');
if (fs.existsSync(path.join(OLD, 'assets.v027.js'))) {
  const sha = s => crypto.createHash('sha1').update(s).digest('hex');
  const a0 = {}; vm.createContext(a0); vm.runInContext(fs.readFileSync(path.join(OLD, 'assets.v027.js'), 'utf8'), a0);
  const m0 = JSON.parse(vm.runInContext('JSON.stringify(PORTRAITS)', a0)), t0 = vm.runInContext('TITLE_IMG.length', a0);
  const pt = fs.readFileSync(path.join(OLD, 'assets_p253.v027.js'), 'utf8'), p0 = JSON.parse(pt.slice(pt.indexOf('{'), pt.lastIndexOf('}') + 1));
  const qt = fs.readFileSync(path.join(OLD, 'assets_pool.v027.js'), 'utf8'), q0 = JSON.parse(qt.slice(qt.indexOf('{'), qt.lastIndexOf('}') + 1));
  const ks = Object.keys(M.por), same = ks.filter(k => sha(M.por[k]) === sha(m0[k])), diff = ks.filter(k => sha(M.por[k]) !== sha(m0[k]));
  ok(Object.keys(m0).join() === ks.join() && M.title === t0, '주요 인물: 열쇠와 제목 그림은 0.27 그대로');
  ok(diff.length >= 60 && diff.length <= 110 && same.length >= 150 && ['caocao', 'zhaoyun', 'guanyu', 'zhangfei', 'lubu', 'zhugeliang'].every(k => same.includes(k)), '주요 인물: 색을 고친 것만 바뀌었다(바뀐 흉상 ' + diff.length + '장 · 그대로 ' + same.length + '장 — 조조 · 조운 · 관우 · 장비 · 여포 · 제갈량은 그대로)');
  ok(['ganning', 'fengji', 'guanping', 'gongsunzan'].every(k => diff.includes(k)), '다시 그린 넷(감녕 · 봉기 · 관평 · 공손찬)은 바뀌었다');
  const pd = Object.keys(P.por).filter(k => sha(P.por[k]) !== sha(p0.por[k])).length, qd = Object.keys(Q.por).filter(k => sha(Q.por[k]) !== sha(q0.por[k])).length;
  ok(pd >= 200 && qd >= 90, '개별 ' + pd + ' / 253 · 공용 ' + qd + ' / 120 장의 흉상이 0.27 과 다르다(색 보정 — 원본에 색이 거의 없던 그림은 같은 값이 나올 수 있다)');
} else console.log('  (build/assets.v027.js 가 없어 0.27 과 견주지 않았다)');
if (process.env.V) console.log(JSON.stringify({ a1: a1, a2: a2, a3: a3, b: b, c: c }));
console.log(`\nv28: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
