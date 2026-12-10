// v0.36 — 살림과 벼슬의 규칙.   node tests/v36.js      (SRC=<소스 폴더> 로 다른 곳의 소스를 볼 수 있다)
//   A 징병 한도(2)   B 연구(8 · 9)   C 시설 올리기(16)   D 관직(50)   E 보수(15)   F 포로(39)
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
function ok(c, msg) { if (c) pass++; else { fail++; console.log('  ✗ ' + msg); } }
const PRE = `
  newGame(0, 11); if (G.peace) G.peace.until = 0; EVQ.length = 0;
  var ME = G.player, FOE = -1; for (var _i = 0; _i < G.factions.length; _i++) if (_i !== ME && G.factions[_i].alive && FOE < 0) FOE = _i;
  var B0 = facCities(ME)[0]; G.factions[ME].ap = 900;
  function fac(b, t, lv) { var p = b.plots.filter(function (x) { return x.fac && x.fac.t === t; })[0] || b.plots.filter(function (x) { return !x.fac; })[0] || b.plots[b.plots.length - 1]; p.fac = { t: t, lv: lv || 1, done: true, hp: FAC_HP }; return b.plots.indexOf(p); }
  function idle(b) { return idleOfficers(b).filter(function (o) { return !isLord(o); }); }
  function month() { var t0 = G.turn; do { endTurn(); } while (G.xun !== 0 && G.turn < t0 + 9); }
`;

console.log('A 징병 한도(2)');
{
  const a = run(mk(), PRE + `
    var out = { K: TROOP_CAP, LV: TROOP_CAP_LV, sz: B0.sz }; var bi = fac(B0, 'barracks', 1); B0.gold = 9000; B0.order = 90;
    out.cap1 = draftCap(B0); B0.plots[bi].fac.lv = 2; out.cap2 = draftCap(B0); B0.plots[bi].fac.lv = 3; out.cap3 = draftCap(B0); B0.plots[bi].fac.lv = 1;
    var os = idle(B0); B0.troops = out.cap1 - 500; var want = draftAmount(B0, [os[0]]), r1 = cmdDraft(B0, [os[0].id]); out.near = [want, r1.ok, r1.n, B0.troops];
    var r2 = cmdDraft(B0, [os[1].id]); out.full = [r2.ok, r2.msg, B0.troops];
    B0.plots[bi].fac.lv = 2; var r3 = cmdDraft(B0, [os[1].id]); out.lv2 = [r3.ok, B0.troops > out.cap1];
    // AI: 한도에 찬 성은 징병하지 않는다
    var eb = facCities(FOE)[0]; fac(eb, 'barracks', 1); eb.troops = draftCap(eb); eb.gold = 9000; eb.order = 90; G.factions[FOE].ap = 900; var t0 = eb.troops; aiInternal(FOE); out.ai = eb.troops - t0;
    return out;`);
  ok(a.cap1 === a.K[a.sz] && a.cap2 === Math.round(a.K[a.sz] * 1.25) && a.cap3 === Math.round(a.K[a.sz] * 1.5), `성의 크기(${a.sz}) × 병영 단계: ${a.cap1} / ${a.cap2} / ${a.cap3}`);
  ok(a.near[0] > 500 && a.near[1] && a.near[2] === 500 && a.near[3] === a.cap1, `한도까지 500 이 남았으면 500 만 온다(바랐던 양 ${a.near[0]})`);
  ok(a.full[0] === false && /한도/.test(a.full[1]) && a.full[2] === a.cap1, `한도에 차면 징병하지 못한다 — "${a.full[1]}"`);
  ok(a.lv2[0] && a.lv2[1], '병영을 올리면 다시 징병할 수 있다');
  ok(a.ai <= 0, 'AI 도 한도에 찬 성에서는 징병하지 않는다');
}

console.log('B 연구(8 · 9)');
{
  const b = run(mk(), PRE + `
    var out = { n: TECHS.length, by: {}, who: TECH_K.who };
    TECHS.forEach(function (t) { (out.by[t.type] || (out.by[t.type] = [])).push([t.lv, t.gold, t.need || '', t.flv || 0, t.unit]); });
    var si = fac(B0, 'smithy', 1); B0.gold = 30000;
    var os = idle(B0).sort(function (x, y) { return Math.max(y.int, y.pol) - Math.max(x.int, x.pol); }), hi = os[0], lo = os[os.length - 1]; hi.int = 85; lo.int = 40; lo.pol = 40;
    out.none = cmdResearch(B0, 'xbow').msg; out.low = cmdResearch(B0, 'xbow', lo.id).msg;
    var g0 = B0.gold, r = cmdResearch(B0, 'xbow', hi.id); out.start = [r.ok, g0 - B0.gold, r.turns, hi.acted, !!jobOf(hi), jobOf(hi) && jobOf(hi).tech.id, techOf(ME).cur.by === hi.id];
    endTurn(); out.tied = [hi.acted, !!jobOf(hi), idleOfficers(B0).indexOf(hi) < 0];
    var m0 = hi.merit; techOf(ME).cur.left = 1; techTick(ME); out.done = [techHas(ME, 'xbow'), hi.job === null || hi.job === undefined, hi.acted, hi.merit - m0, typeName(ME, 'bow')];
    // 2단계: 시설 Lv2 · 지력/정치 80
    out.flv = techErr(ME, 'rep', B0); B0.plots[si].fac.lv = 2; out.flv2 = techErr(ME, 'rep', B0);
    hi.int = 79; hi.pol = 60; hi.acted = false; out.who2 = cmdResearch(B0, 'rep', hi.id).msg; hi.int = 80; var r2 = cmdResearch(B0, 'rep', hi.id); out.rep = [r2.ok, r2.turns];
    // 맡은 사람이 떠나면: 묶임은 풀리고 연구는 이어진다
    hi.st = 'travel'; out.left = [jobOf(hi) === null, !!techOf(ME).cur]; hi.st = 'active'; techOf(ME).cur.left = 1; techTick(ME); out.rep2 = techHas(ME, 'rep');
    // 대벽력거: 공방 + 대장간 Lv2
    techOf(ME).done.treb = 1; B0.plots[si].fac.lv = 1; fac(B0, 'workshop', 1); out.t2a = techErr(ME, 'treb2', B0); B0.plots[si].fac.lv = 2; out.t2b = techErr(ME, 'treb2', B0);
    out.trebK = [trebK(ME), (techOf(ME).done.treb2 = 1, trebK(ME))];
    // 곱
    function U(f, type) { return { f: f, type: type }; }
    out.mul0 = [techMul(U(FOE, 'spear'), U(ME, 'sword')), techMul(U(FOE, 'cav'), U(ME, 'sword')), techMul(U(ME, 'sword'), U(FOE, 'halberd'))];
    techOf(FOE).done = { pike: 1, phalanx: 1, armor: 1, charge: 1, shield: 1, heavy: 1 };
    out.mul1 = [techMul(U(FOE, 'spear'), U(ME, 'sword')), techMul(U(FOE, 'cav'), U(ME, 'sword')), techMul(U(ME, 'sword'), U(FOE, 'halberd'))];
    // AI: 값을 치를 금 · 시설 · 사람이 있으면 연구한다
    var eb = facCities(FOE)[0]; fac(eb, 'smithy', 1); techOf(FOE).done = {}; techOf(FOE).cur = null; eb.gold = 6000 * TECH_K.aiGold; G.turn = Math.max(G.turn, TECH_K.aiFrom); G.factions[FOE].ap = 900;
    idleOfficers(eb).forEach(function (o) { o.int = 60; o.pol = 60; }); out.aiNo = aiTech(FOE); var w = idleOfficers(eb).filter(function (o) { return !isLord(o); })[0]; w.pol = 75; out.aiYes = [aiTech(FOE), techOf(FOE).cur ? techOf(FOE).cur.by === w.id : false, !!jobOf(w)];
    return out;`);
  const two = ['bow', 'cav', 'spear', 'halberd', 'ram'].every(t => b.by[t] && b.by[t].length === 2 && b.by[t][0][0] === 1 && b.by[t][1][0] === 2 && b.by[t][0][1] === 6000 && b.by[t][1][1] === 12000 && b.by[t][1][2] && b.by[t][1][3] === 2);
  ok(b.n === 10 && two, `다섯 병종 모두 두 단계(금 6,000 · 12,000 · 2단계는 앞 단계와 시설 Lv2) — ${Object.keys(b.by).map(t => b.by[t].map(x => x[4]).join('→')).join(' · ')}`);
  ok(/맡을 무장/.test(b.none) && /지력이나 정치가 70/.test(b.low), `맡을 무장이 있어야 한다 — "${b.low}"`);
  ok(b.start[0] && b.start[1] === 6000 && b.start[3] && b.start[4] && b.start[5] === 'xbow' && b.start[6], '시작: 금 6,000 · 맡은 무장이 그 일에 묶인다');
  ok(b.tied[0] && b.tied[1] && b.tied[2], '턴이 바뀌어도 풀리지 않는다(다른 명령을 받지 못한다)');
  ok(b.done[0] && b.done[1] && b.done[2] === false && b.done[3] === 60 && b.done[4] === '강노병', '마치면 풀려나고 공적 +60');
  ok(/대장간 Lv2/.test(b.flv) && b.flv2 === '' && /80/.test(b.who2) && b.rep[0], `2단계: "${b.flv}" · "${b.who2}"`);
  ok(b.left[0] && b.left[1] && b.rep2, '맡은 사람이 그 도시를 떠나면 묶임만 풀리고 연구는 이어진다');
  ok(/대장간 Lv2/.test(b.t2a) && b.t2b === '' && b.trebK[0] === 0.6 && b.trebK[1] === 0.9, `대벽력거: 공방 + 대장간 Lv2 — 떨어져서 칠 때 내구 ×0.6 → ×0.9`);
  ok(b.mul0.join() === '1,1,1' && Math.abs(b.mul1[0] - 1.08) < 1e-9 && Math.abs(b.mul1[1] - 1.08) < 1e-9 && Math.abs(b.mul1[2] - 0.92) < 1e-9, `2단계의 곱: 창진 ×${b.mul1[0]} · 돌기 ×${b.mul1[1]} · 중갑 ×${b.mul1[2]}`);
  ok(b.aiNo === 0 && b.aiYes[0] === 1 && b.aiYes[1] && b.aiYes[2], 'AI: 자격이 되는 무장이 있어야 연구를 시작한다');
}

console.log('C 시설 올리기(16 — 값과 조건은 v0.38 의 것: tests/v38.js 가 낱낱이 본다)');
{
  const c = run(mk(), PRE + `
    var out = { K: UP_K }; B0.plots.forEach(function (p) { p.fac = null; });
    var a = fac(B0, 'market', 1); B0.plots[a + 1].fac = { t: 'market', lv: 1, done: true, hp: FAC_HP }; var w = (B0.plots[a + 2].fac = { t: 'workshop', lv: 1, done: true, hp: FAC_HP });
    var os = idle(B0); os[0].pol = 90; os[1].pol = 90;
    B0.gold = 300; out.poor = upgradeErr(B0, a); B0.gold = 30000; out.nolv = upgradeErr(B0, a + 2);
    var inc0 = goldIncome(B0), n0 = B0.plots.filter(function (p) { return p.fac; }).length, r = cmdUpgrade(B0, a, [os[0].id]);
    out.start = [r.ok, 30000 - B0.gold, r.lv, r.turns, os[0].acted, !!jobOf(os[0]), jobOf(os[0]) && !!jobOf(os[0]).up, B0.plots[a].fac.lv, goldIncome(B0) === inc0];
    out.again = upgradeErr(B0, a);
    var t = 0; while (B0.plots[a].fac.up && t < 90) { phaseStart(ME); t++; } out.done = [t, B0.plots[a].fac.lv, !B0.plots[a].fac.up, os[0].job === null, os[0].acted, goldIncome(B0) - inc0, B0.plots.filter(function (p) { return p.fac; }).length === n0];
    os[0].acted = false; var g1 = B0.gold, r2 = cmdUpgrade(B0, a, [os[0].id]); out.lv3 = [r2.ok, g1 - B0.gold]; B0.plots[a].fac.up.prog = 9999; phaseStart(ME); out.top = [B0.plots[a].fac.lv, upgradeErr(B0, a)];
    // 올리는 중에 헐면 담당이 풀린다
    os[1].acted = false; cmdUpgrade(B0, a + 1, [os[1].id]); var dm = cmdDemolish(B0, a + 1); out.dem = [dm.ok, dm.freed.length, os[1].job === null];
    // AI: 부지가 다 차면 올린다(흡수합병은 하지 않는다)
    var eb = facCities(FOE)[0]; eb.plots.forEach(function (p, i) { p.fac = { t: i % 2 ? 'farm' : 'market', lv: 1, done: true, hp: FAC_HP }; }); eb.gold = 30000; eb.order = 90; G.factions[FOE].ap = 900; var cnt0 = eb.plots.length; idleOfficers(eb)[0].pol = 90;
    aiInternal(FOE); out.ai = [eb.plots.filter(function (p) { return p.fac && p.fac.up; }).length, eb.plots.filter(function (p) { return p.fac; }).length === cnt0];
    return out;`);
  const C1 = c.K.cost.market[1], C2 = c.K.cost.market[2];
  ok(/금이 부족/.test(c.poor) && /레벨이 없습니다/.test(c.nolv), `금이 모자라면 · 레벨이 없는 시설이면 올리지 못한다 — "${c.nolv}"`);
  ok(c.start[0] && c.start[1] === C1 && c.start[2] === 2 && c.start[3] >= 1 && c.start[4] && c.start[5] && c.start[6] && c.start[7] === 1 && c.start[8], `올리기: 금 ${C1} · 약 ${c.start[3] * 10}일 · 담당이 묶이고, 그동안 지금 레벨로 돌아간다`);
  ok(/이미 올리고/.test(c.again), '올리는 중에는 또 올리지 못한다');
  ok(c.done[1] === 2 && c.done[2] && c.done[3] && c.done[4] === false && c.done[5] > 0 && c.done[6], `${c.done[0]}턴 뒤 Lv2 — 수입 +${c.done[5]} · 옆의 시설은 그대로(삼키지 않는다)`);
  ok(c.lv3[0] && c.lv3[1] === C2 && c.top[0] === 3 && /가장 높은/.test(c.top[1]), `Lv2 → Lv3 는 금 ${C2}, Lv3 이 끝이다`);
  ok(c.dem[0] && c.dem[1] === 1 && c.dem[2], '올리는 중에 헐면 담당이 풀린다');
  ok(c.ai[0] === 1 && c.ai[1], 'AI: 부지가 다 차면 한 채씩 올린다(시설 수는 그대로)');
}

console.log('D 관직(50)');
{
  const d = run(mk(), PRE + `
    var out = { seats: RANK_SEATS, bonus: RANK_BONUS, free: RANK_FREE, names: [RANKS.length, RANKS_CIV.length] };
    G.court = 0;                                                       // v0.39(59): 조정이 없는 판으로 본다 — 군주의 작위가 정하는 임명의 한계는 tests/v39.js 가 본다
    var os = facOfficers(ME).filter(function (o) { return !isLord(o); }); os.forEach(function (o) { rankSet(o, 0); delete o.tr; o.merit = 0; });
    var a = os[0], b = os[1], c2 = os[2], L = off(G.factions[ME].lord);
    a.ldr = 90; a.war = 80; a.int = 50; a.pol = 40; b.ldr = 40; b.war = 30; b.int = 88; b.pol = 92; c2.ldr = 70; c2.war = 70; c2.int = 60; c2.pol = 60;
    out.nat = [trackNat(a), trackNat(b)];
    a.merit = 1300; out.free = [rankOf(a), rankName(a), cmdCap(a)]; a.merit = 2500; out.wait = [rankOf(a), rankMerit(a), rankNext(a).seat, rankNext(a).name];
    out.err = [rankErr(a, 7, 'm'), rankErr(a, 3, 'm'), rankErr(L, 5, 'm')];
    var cap0 = cmdCap(a), r = cmdAppoint(a.id, 6, 'm'); out.app = [r.ok, r.name, rankOf(a), rankName(a), a.ldr, a.war, a.int, cmdCap(a) - cap0, rankBonus(a, 'ldr'), rankBonus(a, 'int')];
    // 문관: 능력의 덤은 지력 · 정치, 지휘 한도는 RANK_FREE 의 몫까지
    b.merit = 5000; var capB0 = cmdCap(b), rb = cmdAppoint(b.id, 12, 'c'); out.civ = [rb.ok, rb.name, b.int, b.pol, b.ldr, cmdCap(b) - capB0, rankName(b)];
    // 자리 수: 승상은 하나
    c2.merit = 5000; out.full = rankErr(c2, 12, 'c'); out.other = rankErr(c2, 12, 'm');
    // 줄기를 바꾸면 덤도 옮겨 간다 · 해임하면 되돌아온다
    cmdAppoint(b.id, 12, 'm'); out.sw = [b.int, b.pol, b.ldr, b.war, rankName(b)]; var off0 = cmdAppoint(b.id, 0); out.off = [off0.ok, b.int, b.pol, b.ldr, b.war, rankOf(b), b.tr];
    // 자동 임명: 높은 자리부터 공적 순으로, 타고난 줄기대로. 앉아 있는 사람은 내리지 않는다
    os.forEach(function (o, i) { rankSet(o, 0); delete o.tr; o.merit = 5200 - i * 200; });
    var n = rankAuto(ME), top = { m: rankHolders(ME, 'm', 12).map(function (o) { return o.n; }), c: rankHolders(ME, 'c', 12).map(function (o) { return o.n; }) };
    var mOs = os.filter(function (o) { return trackNat(o) === 'm'; }), cOs = os.filter(function (o) { return trackNat(o) === 'c'; });
    out.auto = [n, top.m.length <= 1 && top.c.length <= 1, (top.m[0] || '') === (mOs[0] ? mOs[0].n : ''), (top.c[0] || '') === (cOs[0] ? cOs[0].n : ''), rankAuto(ME)];
    out.over = [4, 5, 6, 7, 8, 9, 10, 11, 12].every(function (r2) { return rankHolders(ME, 'm', r2).length <= RANK_SEATS[r2] && rankHolders(ME, 'c', r2).length <= RANK_SEATS[r2]; });
    // 세력을 떠나면 자리도 덤도 사라진다 · 군주는 공적대로
    var h = rankHolders(ME, 'm', 12)[0] || rankHolders(ME, 'c', 12)[0], k = RANK_STAT[h.tr][0], v1 = h[k]; h.f = FOE; out.gone = [rankOf(h) <= RANK_FREE, v1 - h[k], h.rk === undefined]; h.f = ME;
    L.merit = 3000; out.lord = [rankOf(L), cmdCap(L) >= 4000 + 3000 + 7 * RANK_CAP];
    // 저장 · 열기 / 옛 저장
    var s = serialize(), hold0 = rankHolders(ME, 'm', 11).map(function (o) { return o.id; }); deserialize(s); out.load = JSON.stringify(rankHolders(ME, 'm', 11).map(function (o) { return o.id; })) === JSON.stringify(hold0);
    var j = JSON.parse(s); delete j.rk36; j.officers.forEach(function (o) { if (o.rb && o.tr) { ({ m: ['ldr', 'war'], c: ['int', 'pol'] })[o.tr].forEach(function (q) { o[q] -= o.rb; }); } delete o.rk; delete o.rkF; delete o.rb; delete o.tr; });
    deserialize(JSON.stringify(j)); out.old = [G.rk36, [4, 6, 8, 12].map(function (r2) { return rankHolders(ME, 'm', r2).length + rankHolders(ME, 'c', r2).length; })];
    return out;`);
  ok(d.names[0] === 13 && d.names[1] === 13 && d.nat.join() === 'm,c', '무관 · 문관 두 줄기(열세 품계씩) · 타고난 줄기는 능력으로 정해진다');
  ok(d.free[0] === 3 && d.free[1] === '교위' && d.wait[0] === 3 && d.wait[1] === 6 && d.wait[2] === true && d.wait[3] === '중랑장', `RANK_FREE(${d.free[0]}) 품계까지는 공적대로, 그 위는 공적이 차도 임명해야 오른다`);
  ok(/공적이 모자랍니다/.test(d.err[0]) && /임명하는 자리가 아닙니다/.test(d.err[1]) && /임명할 수 없는/.test(d.err[2]), `임명의 조건 — "${d.err[0]}"`);
  ok(d.app[0] && d.app[1] === '편장군' && d.app[2] === 6 && d.app[4] === 91 && d.app[5] === 81 && d.app[6] === 50 && d.app[7] === 3 * 500 && d.app[8] === 1 && d.app[9] === 0, `무관 편장군: 통솔 · 무력 +1, 지휘 한도 +${d.app[7]}(품계 3 → 6)`);
  ok(d.civ[0] && d.civ[1] === '승상' && d.civ[2] === 93 && d.civ[3] === 97 && d.civ[4] === 40 && d.civ[5] === 0 && d.civ[6] === '승상', '문관 승상: 지력 · 정치 +5, 지휘 한도는 그대로');
  ok(/자리가 찼습니다/.test(d.full) && d.other === '', `자리 수 — "${d.full}" (무관 대장군 자리는 비어 있다)`);
  ok(d.sw.join() === '88,92,45,35,대장군' && d.off[0] && d.off.slice(1, 6).join() === '88,92,40,30,3', '줄기를 바꾸면 덤이 옮겨 가고, 해임하면 되돌아온다(공적으로 오르는 품계는 남는다)');
  ok(d.auto[0] > 0 && d.auto[1] && d.auto[2] && d.auto[3] && d.auto[4] === 0 && d.over, `자동 임명 ${d.auto[0]}명: 높은 자리부터 공적 순 · 자리 수를 넘지 않는다 · 다시 불러도 바뀌지 않는다`);
  ok(d.gone[0] && d.gone[1] === 5 && d.gone[2] && d.lord[0] === 7 && d.lord[1], '세력을 떠나면 자리도 덤도 사라진다 · 군주는 자리 없이 공적대로');
  ok(d.load && d.old[0] === 1 && d.old[1][3] >= 1, `저장하고 열어도 그대로 · 옛 저장은 열 때 공적대로 자리를 채운다(${JSON.stringify(d.old[1])})`);
}

console.log('E 보수(15)');
{
  const e = run(mk(), PRE + `
    var out = { K: PAY_K }; var os = facOfficers(ME).filter(function (o) { return !isLord(o); }), L = off(G.factions[ME].lord); G.court = 0;      // v0.39(59): 조정이 없는 판으로(태수의 세력도 비장군을 임명한다)
    os.forEach(function (o) { rankSet(o, 0); delete o.tr; o.merit = 0; o.loy = 80; }); os[0].merit = 2000; cmdAppoint(os[0].id, 5, 'm'); os[1].merit = 900;
    out.pay = [payOf(os[0]), payOf(os[1]), payOf(os[2]), payOf(L)];
    var total = os.reduce(function (s, o) { return s + payOf(o); }, 0); facCities(ME).forEach(function (b) { b.gold = 5000; }); var g0 = facCities(ME).reduce(function (s, b) { return s + b.gold; }, 0);
    payMonth(); out.paid = [g0 - facCities(ME).reduce(function (s, b) { return s + b.gold; }, 0), total, os.every(function (o) { return o.loy === 80; })];
    // 모자라면: 품계가 높은 사람부터 받고 못 받은 사람은 충성 −2
    facCities(ME).forEach(function (b) { b.gold = 0; }); var pb = payBase(os[0]), here = os.filter(function (o) { return payBase(o) === pb; }).sort(function (x, y) { return payOf(y) - payOf(x); });
    pb.gold = payOf(here[0]) + 1; REPORT = []; var miss = payMonth(); out.short = [here[0].loy, here[here.length - 1].loy, miss, pb.gold < payOf(here[1]), REPORT.some(function (x) { return /보수를 주지 못했다/.test(x.text || x.t || JSON.stringify(x)); })];
    // 출진한 무장: 가까운 내 도시에서
    var fo = os.filter(function (o) { return o.st === 'active' && o.unit === null && !o.acted; })[0], hb = G.bases[fo.loc]; hb.troops = 20000; hb.food = 90000; hb.gold = 3000;
    var dp = cmdDeploy(hb, { type: 'sword', ids: [fo.id], troops: 1000, food: 2000 }); out.field = [dp.ok, payBase(fo) && payBase(fo).kind === 'city' && payBase(fo).owner === ME];
    // 달이 바뀌면 저절로
    facCities(ME).forEach(function (b) { b.gold = 5000; }); var gi = facCities(ME).reduce(function (s, b) { return s + goldIncome(b); }, 0), tot2 = facOfficers(ME).reduce(function (s, o) { return s + payOf(o); }, 0), g1 = facCities(ME).reduce(function (s, b) { return s + b.gold; }, 0);
    G.factions[ME].ap = 0; month(); var g2 = facCities(ME).reduce(function (s, b) { return s + b.gold; }, 0); out.month = [g2 - g1, gi, tot2];
    return out;`);
  ok(e.pay[0] === e.K.base + e.K.per * 5 && e.pay[1] === e.K.base + e.K.per * 2 && e.pay[2] === e.K.base && e.pay[3] === 0, `보수 = ${e.K.base} + ${e.K.per} × 품계(비장군 ${e.pay[0]} · 도위 ${e.pay[1]} · 무관 ${e.pay[2]}) — 군주는 받지 않는다`);
  ok(e.paid[0] === e.paid[1] && e.paid[2], `달마다 도시의 금에서 나간다(−${e.paid[0]}) · 다 받으면 충성은 그대로`);
  ok(e.short[0] === 80 && e.short[1] === 78 && e.short[2] >= 1 && e.short[3] && e.short[4], `금이 모자라면 품계가 높은 사람부터 받고, 못 받은 ${e.short[2]}명은 충성 −${e.K.loy}(기록에 남는다)`);
  ok(e.field[0] && e.field[1], '출진한 무장의 보수는 가까운 내 도시에서 나간다');
  ok(Math.abs(e.month[0] - (e.month[1] - e.month[2])) <= 30, `달이 바뀌면: 수입 +${e.month[1]} · 보수 −${e.month[2]} → 금 ${e.month[0] >= 0 ? '+' : ''}${e.month[0]}`);
}

console.log('F 포로(39)');
{
  const f = run(mk(), PRE + `
    var out = { K: CAPTIVE_K }; var eo = G.officers.filter(function (o) { return o.f === FOE && o.st === 'active' && o.unit === null && !isLord(o) && !bondOf(o); });
    captureOfficer(eo[0], ME, B0); captureOfficer(eo[1], ME, B0); out.cap = [B0.captives.length, eo[0].capT === G.turn];
    // 유지비
    B0.gold = 1000; var seed0 = G.seed; captiveMonth(); out.keep = 1000 - B0.gold;
    // 달아날 확률: 가둔 달수 × per(hi 까지) — 금이 떨어지면 broke
    function esc(months, gold, n) { var k = 0; for (var i = 0; i < n; i++) { B0.captives = [eo[0].id]; eo[0].st = 'captive'; eo[0].capF = ME; eo[0].loc = B0.id; eo[0].f = FOE; eo[0].capT = G.turn - months * 3; B0.gold = gold; EVQ.length = 0; captiveMonth(); if (eo[0].st !== 'captive') k++; } return k / n * 100; }
    removeCap(eo[1]); function removeCap(o) { var i = B0.captives.indexOf(o.id); if (i >= 0) B0.captives.splice(i, 1); o.st = 'active'; o.capF = -1; }
    out.p0 = esc(0, 1000, 400); out.p4 = esc(4, 1000, 4000); out.p20 = esc(20, 1000, 4000); out.broke = esc(0, 0, 2000);
    // 달아나면: 제 세력으로 돌아가고 알림이 뜬다(누를 때까지 멈춘다)
    B0.captives = [eo[0].id]; eo[0].st = 'captive'; eo[0].capF = ME; eo[0].loc = B0.id; eo[0].f = FOE; eo[0].capT = G.turn; B0.gold = 0; EVQ.length = 0; var tries = 0; while (eo[0].st === 'captive' && tries < 200) { captiveMonth(); tries++; }
    var nv = EVQ.filter(function (x) { return x.t === 'news'; })[0]; out.back = [eo[0].st, eo[0].f === FOE, G.bases[eo[0].loc].owner === FOE, B0.captives.length, nv ? nv.hold : 0, nv ? nv.text.replace(/<[^>]+>/g, '') : ''];
    // 옆 성의 포로도 등용한다
    var nb = null; ADJ[B0.id].forEach(function (e) { var x = G.bases[e.to]; if (!nb && x.kind === 'city' && x.id !== B0.id) nb = x; }); var far = G.bases.filter(function (x) { return x.kind === 'city' && x.id !== B0.id && !isNeighbor(B0, x.id); })[0];
    nb.owner = ME; far.owner = ME; captureOfficer(eo[2], ME, nb); captureOfficer(eo[3], ME, far); eo[2].ask = 0; eo[3].ask = 0;
    out.near = [captiveNear(B0, eo[2]), captiveNear(B0, eo[3]), captivesNear(B0).map(function (o) { return o.id; }).indexOf(eo[2].id) >= 0];
    var me = idle(B0)[0]; recruitRoll = function () { return -1; }; var r = cmdRecruit(B0, me.id, eo[2].id); out.rec = [r.ok, eo[2].f === ME, eo[2].st, eo[2].loc === nb.id, nb.captives.length, eo[2].dest === B0.id, eo[2].eta === travelTurns(nb, B0)];
    var me2 = idle(B0)[0], r2 = cmdRecruit(B0, me2.id, eo[3].id); out.farNo = [r2.ok, r2.msg];
    return out;`);
  ok(f.cap[0] === 2 && f.cap[1] && f.keep === 2 * f.K.keep, `포로 한 사람에 달마다 금 ${f.K.keep}(두 사람 −${f.keep})`);
  ok(f.p0 === 0 && f.p4 > 0.8 && f.p4 < 3.4 && f.p20 > 2.8 && f.p20 < 5.4, `달아날 확률: 갓 잡았으면 0% · 넉 달 ${f.p4.toFixed(1)}%(셈 ${4 * f.K.per}%) · 스무 달 ${f.p20.toFixed(1)}%(위 ${f.K.hi}%) — 달마다`);
  ok(f.broke > 20 && f.broke < 30, `금이 떨어져 유지비를 못 내면 ${f.broke.toFixed(1)}%(셈 ${f.K.broke}%)`);
  ok(f.back[0] === 'active' && f.back[1] && f.back[2] && f.back[3] === 0 && f.back[4] === 1 && /달아났습니다/.test(f.back[5]), `달아나면 제 세력으로 돌아가고 알림이 멈춰 선다 — "${f.back[5]}"`);
  ok(f.near[0] && !f.near[1] && f.near[2], '길로 이어진 옆 성의 포로는 등용 대상이다(이어지지 않은 성은 아니다)');
  ok(f.rec[0] && f.rec[1] && f.rec[2] === 'travel' && f.rec[3] && f.rec[4] === 0 && f.rec[5] && f.rec[6] && f.farNo[0] === false, `옆 성의 포로를 등용하면 옥에서 나와 등용한 성으로 온다(v0.40 — 0.36 ~ 0.39 는 그 성의 무장이 되었다) · 먼 성의 포로는 "${f.farNo[1]}"`);
}

console.log(`\nv36: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
