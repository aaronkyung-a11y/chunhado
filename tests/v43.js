// v0.43 — 규칙 시험: 강한 경쟁자와 연합(99).   node tests/v43.js      (SRC=<소스 폴더> · LONG=1 이면 194년을 네 번, 나머지 여덟 시대를 한 번씩 AI 끼리 10년 돌려 세력이 합쳐지는 모습을 잰다)
//   A 군주의 뜻과 먹잇감   B 여러 성이 함께 친다   C 행동력   D 항복   E 연합: 서고 · 겨누고 · 빠지고 · 흩어진다   F 나에게 온 격문   G 군사의 말   H 저장 · 옛 판   I 길게
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src');
function mk() {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0;
function ok(c, msg) { if (c) { pass++; if (process.env.V) console.log('  ✓ ' + msg); } else { fail++; console.log('  ✗ ' + msg); } }
const PRE = `
  scenarioUse('194'); newGame(0, 11, '194'); if (G.peace) G.peace.until = 0; G.turn = 40; EVQ.length = 0;
  var ME = G.player; function fac(n) { return G.factions.filter(function (F) { return F.name === n; })[0].id; }
  function give(f, ids) { ids.forEach(function (i) { G.bases[i].owner = f; if (G.bases[i].troops < 6000) G.bases[i].troops = 6000; }); reindex(); }
  function tr(f, n) { G.bases.forEach(function (b) { if (b.owner === f) b.troops = n; }); }
  function near(f) { var N = dipNbrs(); return Object.keys(N[f] || {}).map(Number); }
  function lordAt(x) { return G.officers.some(function (o) { return o.st === 'active' && o.loc === x.id && isLord(o); }); }
  function grow(f, n) {                                                 // 맞닿은 성부터 하나씩 f 의 것으로(군주가 있는 성은 빼고 — 없으면 가까운 성)
    for (var g = 0; facCities(f).length < n && g < 200; g++) {
      var mine = facBases(f), nb = G.bases.filter(function (x) { return x.kind === 'city' && x.owner !== f && !lordAt(x); }).map(function (x) { return { x: x, d: Math.min.apply(null, mine.map(function (b) { return hdist(b.c, b.r, x.c, x.r); })) }; }).sort(function (a, b) { return a.d - b.d; })[0];
      if (!nb) break; nb = nb.x; G.officers.forEach(function (o) { if (o.loc === nb.id && o.st === 'active' && o.f === nb.owner && nb.owner >= 0) { var h = facBases(nb.owner).filter(function (q) { return q.id !== nb.id; })[0]; if (h) o.loc = h.id; } });
      nb.owner = f; nb.troops = 7000; reindex();
    }
    return facCities(f).length;
  }
`;

console.log('A 군주의 뜻과 먹잇감');
{
  const a = run(mk(), PRE + `
    var cao = fac('조조'), lb = fac('유표'), out = { amb: [ambOf(cao), ambOf(lb), ambWord(cao), ambWord(lb)], prey: {} };
    G.factions.forEach(function (F) { delete F.prey; }); tr(cao, 60000); var N = dipNbrs(); rivalPrey(cao, N); out.prey.cao = preyOf(cao); out.nb = (N[cao] && N[cao][out.prey.cao]) ? 1 : 0; out.weak = dipPower(out.prey.cao) * RIVAL_K.ratio <= dipPower(cao);
    tr(lb, 60000); rivalPrey(lb, N); out.prey.lb = preyOf(lb); var x = near(lb)[0]; dipOf().war[dipKey(lb, x)] = G.turn; tr(x, 3000); rivalPrey(lb, N); out.prey.lb2 = preyOf(lb); out.x = x;
    grow(lb, RIVAL_K.meekTop); G.factions[lb].prey = null; rivalPrey(lb, dipNbrs()); out.prey.lb3 = preyOf(lb);
    // 협정을 맺으면 그만둔다 · 비가 뒤집히면 그만둔다
    var p = preyOf(cao); dipSign(cao, p, 'truce'); out.pact = preyOf(cao); return out;`);
  ok(a.amb[0] >= 1.2 && a.amb[1] < 0.75 && a.amb[2] === '패업을 노린다' && a.amb[3] === '지키려 한다', `조조 ${a.amb[0]}(${a.amb[2]}) · 유표 ${a.amb[1]}(${a.amb[3]})`);
  ok(a.prey.cao >= 0 && a.nb === 1 && a.weak, '야심 있는 군주는 저보다 약한 이웃 하나를 먹잇감으로 정한다');
  ok(a.prey.lb === -1 && a.prey.lb2 === a.x && a.prey.lb3 === -1, '유표는 먼저 걸지 않고, 저를 친 세력에게는 갚고, 넉넉히 커지면 갚는 것도 그만둔다');
  ok(a.pact === -1, '협정을 맺으면 먹잇감에서 빠진다');
}

console.log('B 여러 성이 함께 친다');
{
  const b = run(mk(), PRE + `
    var yuan = fac('원소'), out = {}; G.officers.forEach(function (o) { o.acted = false; });
    // 원소의 두 성과 맞닿은 남의 성 하나를 찾아, 한 성만으로는 모자라고 둘을 합치면 넉넉하게
    var pick = null; G.bases.forEach(function (T) { if (pick || T.kind !== 'city' || T.owner === yuan || isNaN(T.id)) return; var R = aiReach(yuan, T), k = Object.keys(R).filter(function (i) { return baseOfficers(G.bases[i]).filter(function (o) { return !isLord(o); }).length >= 2; }); if (k.length >= 2 && ADJ[T.id].some(function (e) { return G.bases[e.to].owner === yuan; })) pick = { T: T, k: k.map(Number) }; });
    if (!pick) return { none: 1 };
    var foe = fac('공손찬'); if (pick.T.owner !== foe) { pick.T.owner = foe; reindex(); } var T = pick.T; tr(foe, 60000); T.troops = 9000; T.dur = 1000;
    G.bases.forEach(function (x) { if (x.owner === yuan) { x.troops = 3000; x.morale = 90; x.ai = {}; x.food = 90000; x.w = { spear: 30000, halberd: 30000, bow: 30000, horse: 0, ram: 0 }; } });
    pick.k.slice(0, 2).forEach(function (i) { G.bases[i].troops = 12000; });
    G.factions[yuan].prey = { f: foe, until: G.turn + 9 }; G.factions[yuan].ap = 200; G.factions[yuan].rest = 0; G.units.slice().forEach(removeUnit);
    out.need = Math.round(aiNeed(yuan, T, T.troops, 1.25) * aiWant(yuan, T, foe).k); out.one = aiSpare(yuan, G.bases[pick.k[0]]); out.sum = aiPool(yuan, foe)[T.id].sum;
    var plan = aiPlanOf(yuan, G.bases[pick.k[0]]); out.plan = plan ? plan.T.id === T.id : null;
    aiOffense(yuan); var us = G.units.filter(function (u) { return u.f === yuan && u.ai && u.ai.target === T.id; }); out.from = us.map(function (u) { return u.home !== undefined ? u.home : u.ai.home; }).filter(function (x, i, A) { return A.indexOf(x) === i; }).length; out.sent = us.reduce(function (s, u) { return s + u.troops; }, 0);
    // 행동력이 모자라면 모은다
    G.units.slice().forEach(removeUnit); G.officers.forEach(function (o) { if (o.f === yuan) { o.unit = null; o.acted = false; } }); G.bases.forEach(function (x) { if (x.owner === yuan) x.ai = {}; }); pick.k.slice(0, 2).forEach(function (i) { G.bases[i].troops = 12000; }); G.factions[yuan].ap = 30; aiOffense(yuan); out.save = G.factions[yuan].save === G.turn; out.none30 = G.units.filter(function (u) { return u.f === yuan && u.ai && u.ai.target === T.id; }).length;
    // 숨 고르기
    G.factions[yuan].ap = 200; G.factions[yuan].rest = G.turn + 3; aiOffense(yuan); out.rest = G.units.filter(function (u) { return u.f === yuan && u.ai && u.ai.target === T.id; }).length; return out;`);
  ok(!b.none && b.one < b.need && b.sum >= b.need, `한 성(${b.one})으로는 모자라고 합치면(${b.sum}) 넘는다 — 바라는 병력 ${b.need}`);
  ok(b.from >= 2 && b.sent > b.one, `두 성이 같은 턴에 나선다(${b.from}곳 · ${b.sent}명)`);
  ok(b.plan === true, '군사가 읽는 셈도 그 성을 짚는다');
  ok(b.save && b.none30 === 0, '행동력이 모자라면 나서지 않고 모은다');
  ok(b.rest === 0, '성을 빼앗은 뒤 숨을 고르는 동안에는 새로 나서지 않는다');
}

console.log('C 행동력');
{
  const c = run(mk(), PRE + `var y = fac('원소'), out = {}; grow(y, 5); out.a = apRegen(y); grow(y, 14); out.b = apRegen(y); grow(ME, 14); out.me = apRegen(ME); return out;`);
  ok(c.a <= 160 && c.b > 160 && c.b <= 230 && c.me <= 160, `AI 의 큰 세력은 도시만큼 늘고(${c.a} → ${c.b}) 나는 그대로(${c.me} — 군단마다 따로 있다)`);
}

console.log('D 항복');
{
  const d = run(mk(), PRE + `
    var t = fac('공융'), n = near(t).filter(function (x) { return x !== ME; }), out = {}; RIVAL_K.yieldP = 100;
    tr(t, 3000); n.forEach(function (x) { tr(x, 2000); }); out.no = rivalYield(t, dipNbrs()); var big = n[0]; tr(big, 60000); var c0 = facCities(big).length; out.yes = rivalYield(t, dipNbrs()); out.alive = G.factions[t].alive; out.got = facCities(big).length - c0; out.ev = EVQ.some(function (e) { return e.t === 'fallen' && e.yield && e.f === t; });
    // 나에게는 저절로 항복하지 않는다(권고는 내가 한다) · 도시가 둘이면 하지 않는다
    var t2 = near(ME).filter(function (x) { return facCities(x).length === 1; })[0]; out.t2 = t2; if (t2 !== undefined) { near(t2).forEach(function (x) { tr(x, 1000); }); tr(t2, 1500); tr(ME, 90000); out.me = rivalYield(t2, dipNbrs()); } return out;`);
  ok(d.no === false && d.yes === true && d.alive === false && d.got === 1 && d.ev, '도시 하나 남은 세력이 훨씬 큰 이웃에게만 항복하고, 멸망 화면의 사건이 남는다');
  ok(d.t2 === undefined || d.me === false, '나에게 저절로 항복해 오지는 않는다');
}

console.log('E 연합');
{
  const e = run(mk(), PRE + `
    var out = {}; COAL_K.p = 100; G.diff = 'normal'; coalMonth(dipNbrs()); out.none = !G.coal; out.n = grow(ME, 10); coalMonth(dipNbrs()); out.ten = !!G.coal; out.n2 = grow(ME, 12); out.top = coalTop() === ME; EVQ.length = 0; coalMonth(dipNbrs()); var C = G.coal; if (!C) return out;
    out.mem = C.mem.length; out.max = COAL_K.max; out.lead = C.mem.every(function (m) { return dipPower(m) * ambOf(m) <= dipPower(C.lead) * ambOf(C.lead) + 1; }); out.ev = EVQ.filter(function (x) { return x.t === 'coal' && x.on; }).length; out.pair = C.mem.every(function (a) { return C.mem.every(function (b) { return a === b || (pactOn(a, b) && pactLeft(a, b) >= COAL_K.turns); }); });
    out.prey = C.mem.every(function (m) { return preyOf(m) === ME; }); var m0 = C.mem[1], b1 = facCities(ME)[0], w = aiWant(m0, b1, ME); C.press = G.turn; var w2 = aiWant(m0, b1, ME); out.k = [w.k, w2.k];
    var o0 = facOfficers(ME)[0], t0 = dipTerms(ME, m0, 'truce', o0); out.coal = t0.coal; out.out0 = dipTerms(ME, C.mem[0], 'ally', o0).coal;
    // 하나를 떼어 낸다
    dipSign(ME, m0, 'truce'); out.left = coalMems(C).indexOf(m0) < 0 && coalVsOf(m0) === -1; out.log = G.log.some(function (l) { return /연합에서 빠졌다/.test(l.m || l.t || l.text || JSON.stringify(l)); });
    // 둘이 남지 않으면 흩어진다
    C.mem.slice().forEach(function (m, i) { if (i !== 0 && m !== m0) dipSign(ME, m, 'truce'); }); EVQ.length = 0; coalMonth(dipNbrs()); out.end = !G.coal && EVQ.some(function (x) { return x.t === 'coal' && !x.on; }); out.cd = G.coalCd - G.turn; coalMonth(dipNbrs()); out.cool = !G.coal; return out;`);
  ok(e.none && !e.ten && e.n === 10, '도시 열까지는 연합이 서지 않는다(보통)');
  ok(e.n2 >= 11 && e.top && e.mem >= 2 && e.mem <= e.max && e.ev === 1 && e.lead, `도시 ${e.n2}개에서 ${e.mem}세력이 연합하고(많아야 ${e.max}) 힘 × 야심이 가장 큰 세력이 맹주가 된다`);
  ok(e.pair && e.prey, '든 세력끼리는 기한까지 정전이고, 모두 나를 먼저 노린다');
  ok(e.k[0] < 1 && e.k[1] < e.k[0], `누가 나서면 잇따라 나선다(바라는 병력 ×${e.k[0]} → ×${(e.k[1] || 0).toFixed(2)})`);
  ok(e.coal === -20 && e.out0 === -20, '연합에 든 세력은 정전에 덜 응한다(−20)');
  ok(e.left && e.log, '정전을 맺은 세력은 빠진다');
  ok(e.end && e.cd >= 30 && e.cool, `둘이 남지 않으면 흩어지고, 한동안(${e.cd}턴) 다시 서지 않는다`);
  const x = run(mk(), PRE + `var out = {}; COAL_K.p = 100; grow(ME, 12); coalMonth(dipNbrs()); var C = G.coal; if (!C) return out; G.turn = C.until; coalMonth(dipNbrs()); out.time = !G.coal; var bad = 0; Object.keys(G.dip.pact).forEach(function (k) { if (G.dip.pact[k].coal && G.dip.pact[k].until > G.turn + 3) bad++; }); out.bad = bad;
    G.coalCd = 0; coalMonth(dipNbrs()); out.again = !!G.coal; if (G.coal) { var cs = facCities(ME); cs.slice(0, Math.ceil(cs.length * 0.4)).forEach(function (b) { b.owner = G.coal.mem[0]; }); reindex(); coalMonth(dipNbrs()); } out.exit = !G.coal; G.diff = 'easy'; out.easy = coalMark(ME); G.diff = 'hard'; out.hard = coalMark(ME); return out;`);
  ok(x.time && x.bad === 0 && x.again && x.exit, '기한이 다하거나 내 기세가 꺾이면(도시가 7할로) 흩어진다');
  ok(x.easy === 14 && x.hard === 9, '난이도: 쉬움 14 · 어려움 9');
}

console.log('F 나에게 온 격문');
{
  const f = run(mk(), PRE + `
    var out = {}; COAL_K.p = 100; var big = near(ME).filter(function (x) { return x !== ME; }).sort(function (a, b) { return dipPower(b) - dipPower(a); })[0]; out.n = grow(big, 17); G.factions[ME].ap = 200; dipOf(); G.dip.offers = []; coalMonth(dipNbrs()); var C = G.coal; if (!C) return out;
    out.vs = C.vs === big; out.off = dipOffers().filter(function (o) { return o.kind === 'coal'; }).length; var r = dipAnswer(C.lead, 'coal', true); out.ok = r.ok && r.success; out.in = C.mem.indexOf(ME) >= 0; out.safe = C.mem.every(function (m) { return m === ME || (pactOn(ME, m) && !aiMayStrike(m, ME)); }); out.gone = dipOffers().length; out.again = coalJoin(ME);
    dipSign(ME, big, 'truce'); out.out = coalVsOf(ME) === -1; return out;`);
  ok(f.vs && f.off === 1, `큰 AI 세력(${f.n}성)을 겨눈 연합이 서면 이웃한 나에게도 격문이 온다`);
  ok(f.ok && f.in && f.safe && f.gone === 0 && f.again === false, '들면 기한까지 든 세력들과 서로 치지 않는다');
  ok(f.out, '겨누던 세력과 협정을 맺으면 빠진다');
}

console.log('G 군사의 말');
{
  const g = run(mk(), PRE + `COAL_K.p = 100; grow(ME, 12); coalMonth(dipNbrs()); var L = counselDeep0(ME).filter(function (c) { return c.kind === 'coal'; }); return { n: L.length, x: L[0] ? L[0].x : null, mem: G.coal ? G.coal.mem : [] };`);
  ok(g.n === 1 && g.mem.indexOf(g.x.f) >= 0, '지력 90 이상의 군사가 연합에서 가장 떼어 내기 쉬운 세력을 짚는다');
}

console.log('H 저장 · 옛 판');
{
  const h = run(mk(), PRE + `COAL_K.p = 100; grow(ME, 12); coalMonth(dipNbrs()); var s = serialize(); deserialize(s); var a = coalNow() && coalMems().length, s2 = serialize() === s; var o = JSON.parse(s); delete o.coal; delete o.coalCd; o.factions.forEach(function (F) { delete F.prey; delete F.rest; delete F.save; }); deserialize(JSON.stringify(o)); var e = ''; try { for (var i = 0; i < 6; i++) { endTurn(); EVQ.length = 0; } } catch (x) { e = String(x); } return { a: a, s2: s2, e: e };`);
  ok(h.a >= 2 && h.s2, '연합을 저장했다 불러와도 그대로다');
  ok(h.e === '', '연합 · 먹잇감이 없던 옛 저장도 이어진다 ' + h.e);
}

if (process.env.LONG) {
  console.log('I 길게(AI 끼리 10년)');
  const R = [], T0 = Date.now();
  for (const [sc, sd] of [['194', 12345], ['194', 4], ['194', 777], ['194', 31]]) {
    const r = run(mk(), `scenarioUse('${sc}'); newGame(0, ${sd}, '${sc}'); G.aiOnly = true; for (var t = 0; t < 360 && !G.over; t++) { endTurn(); EVQ.length = 0; REPORT.length = 0; } var L = G.factions.filter(function (f) { return f.alive; }).map(function (f) { return facCities(f.id).length; }).sort(function (a, b) { return b - a; }); return { n: L.length, top: L[0] };`);
    R.push(r); console.log(`      ${sc} #${sd}: 남은 세력 ${r.n} · 가장 큰 세력 ${r.top}성 (${Math.round((Date.now() - T0) / 1000)}초)`);
  }
  const mn = R.reduce((s, r) => s + r.n, 0) / R.length, mt = R.reduce((s, r) => s + r.top, 0) / R.length;
  ok(mn <= 11 && mn >= 5, `194년 네 판의 10년 뒤: 남은 세력 평균 ${mn}(0.42 는 15.3)`);
  ok(mt >= 11 && mt <= 20, `가장 큰 세력 평균 ${mt}성(0.42 는 7.3)`);
}
console.log(`v0.43 규칙: 통과 ${pass} · 실패 ${fail}`);
process.exit(fail ? 1 : 0);
