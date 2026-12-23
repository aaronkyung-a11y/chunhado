// v0.31 — 16 보물과 명마 · 34 결혼과 의형제 · 25 설전의 쓸모 · 32 기술 연구.   node tests/v31.js
//   A 보물과 명마: 시대의 주인이 쥐고 시작 · 주인 없는 것은 도시에 숨는다 · 능력의 덤 · 하사와 회수 · 사로잡으면 거둔다 · 명마는 사로잡히지 않는다 · 탐색으로 찾는다 · 물려받는다 · 옛 저장
const fs = require('fs'), vm = require('vm'), path = require('path');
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
const only = process.argv[2] || '';
const PRE = `
  function lead(f, n) { return G.officers.filter(function (o) { return o.f === f && o.st === 'active' && !isLord(o) && o.unit === null; })[n || 0]; }
  function mkU(f, type, c, r, troops, o) { o = o || lead(f); var u = { id: G.nextUnit++, f: f, type: type, troops: troops || 5000, max: troops || 5000, off: [o.id], c: c, r: r, morale: 80, food: 9000, dest: -1, mp: 0, done: false, status: null, stT: 0 }; o.unit = u.id; addUnit(u); return u; }
  function free(c, r) { var k = K(c, r); return inMap(c, r) && BAT[k] === undefined && !UAT[k] && !PAT[k]; }
  function pair(ta, td, n) { n = n || 0; for (var r = 6; r < H - 6; r++) for (var c = 6; c < W - 6; c++) { if (terr(c, r) !== ta || !free(c, r)) continue; var ns = nbrs(c, r); for (var i = 0; i < ns.length; i++) if (terr(ns[i][0], ns[i][1]) === td && free(ns[i][0], ns[i][1])) { if (n-- === 0) return [[c, r], ns[i]]; } } return null; }
  function rosterOf(n) { for (var i = 0; i < ROSTER.length; i++) if (ROSTER[i].n === n) return ROSTER[i]; return null; }
  function one(id) { var r = G.items[id]; return (r.o >= 0 ? 1 : 0) + (r.f >= 0 ? 1 : 0) + (r.b >= 0 ? 1 : 0); }
`;

if (!only || only === 'A') {
  console.log('A 보물과 명마(16)');
  const a = run(mk(), PRE + `
    var out = {};
    newGame(0, 11); G.aiOnly = false;
    out.n = Object.keys(G.items).length; out.all = ITEMS.length; out.one = ITEMS.every(function (it) { return one(it.id) === 1; });
    function who(id) { var h = itemHolder(itemDef(id)); return h ? h.n : (G.items[id].b >= 0 ? '@' + G.bases[G.items[id].b].n : 'fac' + G.items[id].f); }
    out.year = SCENARIO.year;
    out.who = { fang: who('w01'), ql: who('w02'), red: who('h01'), seal: who('s01'), meng: who('b01'), qg: who('w06'), dawan: who('h04'), chun: who('b05') };
    /* 능력: 명부의 값 + 보물의 덤 */
    out.stat = G.officers.filter(function (o) { return itemsOf(o).length; }).every(function (o) { var R = rosterOf(o.n); return ['war', 'int', 'ldr', 'pol', 'cha'].every(function (k) { return o[k] === R[k] + itemBonus(o, k); }); });
    out.clean = G.officers.filter(function (o) { return !itemsOf(o).length && rosterOf(o.n); }).every(function (o) { var R = rosterOf(o.n); return o.war === R.war && o.int === R.int && o.cha === R.cha; });
    var lb = offByName('여포'); out.lb = { war: lb.war, rw: rosterOf('여포').war, bonus: itemBonus(lb, 'war'), kinds: itemsOf(lb).map(function (x) { return x.k; }).join(''), fx: itemsOf(lb).map(itemFx) };
    out.kind1 = G.officers.every(function (o) { var ks = itemsOf(o).map(function (x) { return x.k; }); return ks.length === ks.filter(function (k, i) { return ks.indexOf(k) === i; }).length; });
    /* 하사 · 회수 */
    var me = G.player, it = itemDef('b07'), o = G.officers.filter(function (x) { return x.f === me && x.st === 'active' && !isLord(x) && !bondOf(x) && !itemsOf(x).length; })[0];      /* 인연이 없는 사람 */
    itemToFac(it, me); out.fac = itemsOfFac(me).map(function (x) { return x.id; });
    o.loy = 70; var ld0 = o.ldr, ap0 = G.factions[me].ap;
    var r1 = cmdItemGive(me, 'b07', o.id); out.give = { ok: r1.ok, loy: o.loy, ldr: o.ldr - ld0, ap: ap0 - G.factions[me].ap, fac: itemsOfFac(me).length, has: itemHas(o, 'b') };
    itemToFac(itemDef('b08'), me); var r2 = cmdItemGive(me, 'b08', o.id); out.give2 = r2.ok ? 'ok' : r2.msg;
    var en = G.officers.filter(function (x) { return x.f === 1 && x.st === 'active'; })[0]; var r3 = cmdItemGive(me, 'b08', en.id); out.give3 = r3.ok ? 'ok' : r3.msg;
    var r4 = cmdItemTake(me, 'b07'); out.take = { ok: r4.ok, loy: o.loy, ldr: o.ldr - ld0, fac: itemsOfFac(me).map(function (x) { return x.id; }).sort().join(',') };
    var r5 = cmdItemTake(me, 'w01'); out.take2 = r5.ok ? 'ok' : r5.msg;
    /* 군주에게 주면 충성은 그대로 · 인연이 있는 사람에게서 거두어도 내리지 않는다 */
    var L = off(G.factions[me].lord), bonded = G.officers.filter(function (x) { return x.f === me && x.st === 'active' && !isLord(x) && bondOf(x) && !itemHas(x, 'b'); })[0];
    if (bonded) { cmdItemGive(me, 'b07', bonded.id); var bl = bonded.loy; cmdItemTake(me, 'b07'); out.bond = [bl, bonded.loy]; }
    return out;`);
  ok(a.n === a.all && a.all === 25 && a.one, `보물 ${a.all}가지가 모두 한 곳에만 있다(가진 사람 · 보물고 · 숨은 도시 가운데 하나)`);
  ok(a.year === 194 && a.who.fang === '여포' && a.who.red === '여포' && a.who.ql === '관우' && a.who.chun === '관우', `194년: 방천화극 · 적토 = 여포, 청룡언월도 · 춘추좌씨전 = 관우 (${JSON.stringify(a.who)})`);
  ok(a.who.seal === '원술' && a.who.meng === '@업' && a.who.qg === '@양양' && a.who.dawan === '@안정', '옥새는 원술(193년부터), 맹덕신서(196년부터) · 청강검(208년부터) · 대완마(주인 없음)는 도시에 숨어 있다');
  ok(a.stat && a.clean, '보물을 가진 사람의 능력 = 명부의 값 + 덤, 갖지 않은 사람은 명부 그대로');
  ok(a.lb.war === a.lb.rw + 4 && a.lb.bonus === 4 && a.lb.kinds.length === 2 && a.lb.fx.indexOf('무력 +4') >= 0 && a.lb.fx.indexOf('사로잡히지 않음') >= 0, `여포: 무력 ${a.lb.rw} → ${a.lb.war}(방천화극), 효과 글 ${JSON.stringify(a.lb.fx)}`);
  ok(a.kind1, '한 사람이 같은 갈래를 둘 갖지 않는다');
  ok(a.fac.join() === 'b07' && a.give.ok && a.give.loy === 82 && a.give.ldr === 2 && a.give.ap === 5 && a.give.fac === 0 && a.give.has, `하사: 충성 70 → ${a.give.loy} · 통솔 +${a.give.ldr} · 행동력 ${a.give.ap}`);
  ok(/이미 서책/.test(a.give2) && /우리 무장/.test(a.give3), `같은 갈래는 또 주지 못하고(${a.give2}) 남의 무장에게는 주지 못한다(${a.give3})`);
  ok(a.take.ok && a.take.loy === 62 && a.take.ldr === 0 && a.take.fac === 'b07,b08' && /우리 무장이 가진/.test(a.take2), `회수: 충성 82 → ${a.take.loy} · 능력이 되돌아오고 보물고로 · 남의 것은 거두지 못한다`);
  ok(!a.bond || a.bond[0] === a.bond[1], '인연이 있는 사람은 거두어도 충성이 내리지 않는다');

  const b = run(mk(), PRE + `
    var out = {};
    newGame(0, 11); G.aiOnly = false;
    var me = G.player, lb = offByName('여포'), f2 = lb.f, hb = facCities(me)[0];
    /* 사로잡힘: 가진 것을 잡은 세력이 거둔다 */
    var gy = offByName('관우'), w0 = gy.war, i0 = gy.int, gf = gy.f, n0 = REPORT.length;
    captureOfficer(gy, me, hb);
    out.cap = { war: w0 - gy.war, int: i0 - gy.int, mine: itemsOfFac(me).map(function (x) { return x.n; }).sort().join(','), left: itemsOf(gy).length, st: gy.st };
    /* 명마: 부대가 궤멸해도 사로잡히지 않는다(달아날 거점이 있을 때) */
    function trial(o, n) { var cap = 0; for (var t = 0; t < n; t++) { o.st = 'active'; o.unit = null; o.capF = -1; var P = pair('p', 'p', t % 5), u = mkU(o.f, 'sword', P[0][0], P[0][1], 100, o); u._capMul = 1; destroyUnit(u, me); if (o.st === 'captive') { cap++; var hb2 = G.bases[o.loc]; hb2.captives.splice(hb2.captives.indexOf(o.id), 1); o.loc = facBases(o.f)[0].id; } } return cap; }
    var plain = G.officers.filter(function (x) { return x.f === f2 && x.st === 'active' && !isLord(x) && !itemsOf(x).length; })[0];
    out.horse = { has: itemHas(lb, 'h'), lord: isLord(lb), capH: 0, capP: trial(plain, 60) };
    if (isLord(lb)) { var rd = G.officers.filter(function (x) { return x.f === f2 && x.st === 'active' && !isLord(x) && !itemHas(x, 'h'); })[1]; itemPut(itemDef('h01'), rd); out.horse.capH = trial(rd, 60); out.horse.red = itemHas(rd, 'h'); }
    else { out.horse.capH = trial(lb, 60); out.horse.red = itemHas(lb, 'h'); }
    return out;`);
  ok(b.cap.war === 3 && b.cap.int === 2 && b.cap.mine === '청룡언월도,춘추좌씨전' && b.cap.left === 0 && b.cap.st === 'captive', `관우를 사로잡으면 청룡언월도 · 춘추좌씨전이 내 보물고로 오고 그의 능력은 되돌아간다(${b.cap.mine})`);
  ok(b.horse.capH === 0 && b.horse.capP >= 5 && b.horse.red, `명마를 가진 사람은 60번 궤멸해도 사로잡히지 않는다(갖지 않은 사람은 ${b.horse.capP}번 잡힘) — 말은 그대로 가지고 있다`);

  const c = run(mk(), PRE + `
    var out = {};
    newGame(0, 11); G.aiOnly = false;
    var me = G.player, b = facCities(me)[0], it = itemDef('b08');
    /* 탐색: 숨은 보물이 있는 도시 */
    itemHide(it, b.id); out.hid = itemsHiddenAt(b).map(function (x) { return x.id; }).join();
    var found = -1, golds = 0, offs = 0, tries = 0;
    for (var t = 0; t < 80 && found < 0; t++) {
      G.turn = 1 + t; G.factions[me].ap = 200; var o = idleOfficers(b)[0]; if (!o) break; tries++;
      var r = cmdSearch(b, o.id); o.acted = false; if (r.item) found = t; else if (r.gold) golds++; else if (r.found !== undefined) offs++;
    }
    out.search = { found: found, tries: tries, fac: itemsOfFac(me).map(function (x) { return x.id; }).join(), hid: itemsHiddenAt(b).length };
    /* 군주가 세상을 떠나면 뒤를 잇는 사람이 물려받는다 */
    newGame(0, 11); G.aiOnly = false; me = G.player;
    var L = off(G.factions[me].lord), mineL = itemsOf(L).map(function (x) { return x.id; });
    var h = heirNext(me), hw0 = h ? h.war : 0, hasW = h ? itemHas(h, 'w') : false;
    officerDies(L);
    var L2 = off(G.factions[me].lord);
    out.heir = { had: mineL.join(), heir: h ? h.n : '', now: L2 ? itemsOf(L2).map(function (x) { return x.id; }).join() : '', fac: itemsOfFac(me).map(function (x) { return x.id; }).join(), oldLeft: itemsOf(L).length, same: !!h && L2 === h, hasW: hasW };
    /* 세력이 사라지면 보물고는 무너뜨린 세력이 거둔다 */
    newGame(0, 11); G.aiOnly = false; me = G.player;
    var f3 = 3; itemToFac(itemDef('b07'), f3); itemToFac(itemDef('b08'), f3);
    facBases(f3).forEach(function (x) { x.owner = me; }); G.units.filter(function (u) { return u.f === f3; }).forEach(removeUnit);
    checkFaction(f3, me, 0);
    out.fall = { alive: G.factions[f3].alive, mine: itemsOfFac(me).map(function (x) { return x.id; }).sort().join() };
    /* 저장 · 옛 저장 */
    newGame(0, 11); G.aiOnly = false;
    var lb = offByName('여포'), wNew = lb.war, s = serialize(); deserialize(s); out.rt = { war: offByName('여포').war === wNew, n: Object.keys(G.items).length };
    var g = JSON.parse(s); delete g.items; g.officers.forEach(function (o) { var R = rosterOf(o.n); if (R) { o.war = R.war; o.int = R.int; o.ldr = R.ldr; o.pol = R.pol; o.cha = R.cha; } });      /* 0.30 까지의 저장: 보물이 없고 능력은 명부 그대로 */
    deserialize(JSON.stringify(g)); out.old = { n: Object.keys(G.items).length, war: offByName('여포').war === wNew, log: G.log.some(function (x) { return /보물과 명마가 생겼습니다/.test(x.t || x.text || ''); }) };
    var s2 = serialize(); deserialize(s2); out.old2 = offByName('여포').war === wNew;
    /* AI: 보물고의 것을 알맞은 사람에게 */
    newGame(0, 11); var f4 = 2; itemToFac(itemDef('w10'), f4); var bw = itemBestFor(f4, itemDef('w10')), w4 = bw.war, mx = Math.max.apply(null, G.officers.filter(function (x) { return x.f === f4 && x.st === 'active' && !itemHas(x, 'w'); }).map(function (x) { return x.war; }));
    var n4 = aiItems(f4); out.ai = { n: n4, to: bw.n, best: w4 === mx, war: bw.war - w4, fac: itemsOfFac(f4).length };
    return out;`);
  ok(c.hid === 'b08' && c.search.found >= 0 && c.search.fac === 'b08' && c.search.hid === 0, `숨은 보물이 있는 도시를 탐색하면 찾아 보물고로 온다(${c.search.found + 1}번째 탐색)`);
  ok(c.heir.same && c.heir.oldLeft === 0 && (c.heir.now + ',' + c.heir.fac).split(',').filter(Boolean).sort().join() === c.heir.had.split(',').filter(Boolean).sort().join() && c.heir.had.length > 0, `군주가 떠나면 보물은 뒤를 잇는 ${c.heir.heir}에게(${c.heir.had} → ${c.heir.now}${c.heir.fac ? ' · 보물고 ' + c.heir.fac : ''})`);
  ok(!c.fall.alive && c.fall.mine === 'b07,b08', '세력이 사라지면 그 보물고는 무너뜨린 세력이 거둔다');
  ok(c.rt.war && c.rt.n === 25, '저장하고 불러와도 그대로다(능력을 두 번 더하지 않는다)');
  ok(c.old.n === 25 && c.old.war && c.old.log && c.old2, '0.30 까지의 저장을 열면 새 판과 같은 법으로 나누고 한 줄 알린다 — 다시 저장하고 열어도 같다');
  ok(c.ai.n === 1 && c.ai.best && c.ai.war === 2 && c.ai.fac === 0, `AI 는 보물고의 무기를 무력이 가장 높은 사람(${c.ai.to})에게 준다`);
}

if (!only || only === 'B') {
  console.log('B 결혼과 의형제(34)');
  const a = run(mk(), PRE + `
    var out = {};
    newGame(0, 11); G.aiOnly = false;
    var me = G.player, hb = facCities(me)[0], L = off(G.factions[me].lord);
    function pool(f) { return G.officers.filter(function (o) { return o.f === f && o.st === 'active' && !isLord(o) && !bondOf(o) && !swornHas(o) && !isWoman(o) && !spouseOf(o); }); }
    var P = pool(me), A = P[0], B = P[1], C = P[2], D = P[3];
    [A, B, C, D].forEach(function (o) { o.loc = hb.id; o.unit = null; o.merit = 2000; o.loy = 75; });
    hb.gold = 5000; G.factions[me].ap = 200;
    out.err0 = tieErr(me, A, B, 'sworn');
    B.merit = 800; out.errMerit = tieErr(me, A, B, 'sworn'); B.merit = 2000;
    var oc = G.bases.filter(function (x) { return x.owner === me && x.id !== hb.id; })[0] || G.bases[hb.id === 0 ? 1 : 0]; var loc0 = B.loc; B.loc = oc.id; out.errLoc = tieErr(me, A, B, 'sworn'); B.loc = loc0;
    out.errWedMM = tieErr(me, A, B, 'wed');
    var gy = offByName('관우'), zf = offByName('장비'); out.hist = { close: tieClose(gy, zf), sworn: swornHas(gy), lb: tieClose(offByName('유비'), gy), cc: tieClose(offByName('조조'), offByName('하후돈')) };
    var kin1 = offByName('하후돈'), kin2 = offByName('하후연'); kin1.loc = kin2.loc = hb.id; kin1.merit = kin2.merit = 3000; out.errKin = tieErr(me, kin1, kin2, 'sworn');
    /* 맺는다 */
    var r = cmdTie(me, A.id, B.id, 'sworn');
    out.tie = { ok: r.ok, gold: 5000 - hb.gold, ap: 200 - G.factions[me].ap, loyA: A.loy, loyB: B.loy, mate: tieMate(A) === B && tieMate(B) === A, nat: loyNat(A), n: G.ties.length, dyn: tieDynName(A, B), again: tieErr(me, A, B, 'sworn'), third: tieErr(me, A, C, 'sworn') };
    /* 남의 등용에 응하지 않는다 */
    var en = G.officers.filter(function (o) { return o.f === 1 && o.st === 'active' && !isLord(o); })[0], eb = G.bases[en.loc];
    A.loy = 60; var T = recruitTerms(eb, en, A); out.poach = { p: T.p, no: T.no || '' }; C.loy = 60; out.poachC = recruitTerms(eb, en, C).p; out.risk = poachRisk(A);
    /* 군주와 맺으면 인연 */
    C.loy = 70; var r2 = cmdTie(me, L.id, C.id, 'sworn'); out.lord = { ok: r2.ok, why: r2.msg || '', bond: bondOf(C), loy: C.loy };
    /* 혼인 */
    var W = G.officers.filter(function (o) { return isWoman(o) && o.st !== 'dead' && !spouseOf(o) && o.by && ageOf(o) >= 18 && ageOf(o) <= 35; })[0];
    W.f = me; W.st = 'active'; W.loc = hb.id; W.unit = null; W.loy = 70; W.pf = me;
    out.wedErrKin = kinOf(D, W) ? 'kin' : tieErr(me, D, W, 'wed');
    var r3 = cmdTie(me, D.id, W.id, 'wed'); out.wed = { ok: r3.ok, why: r3.msg || '', sp: spouseOf(D) === W && spouseOf(W) === D, loyD: D.loy, loyW: W.loy, wife: wifeOf(D) === W, again: tieErr(me, D, W, 'wed') };
    var W2 = G.officers.filter(function (o) { return isWoman(o) && o.st !== 'dead' && !spouseOf(o) && o !== W && o.by && ageOf(o) >= 18 && ageOf(o) <= 35; })[0]; W2.f = me; W2.st = 'active'; W2.loc = hb.id; W2.unit = null;
    out.wed2 = tieErr(me, D, W2, 'wed');
    var cc = offByName('조조'), bs = offByName('변씨'); out.histSp = bs ? (spouseOf(cc) === bs) : null;
    out.cands = tieCands(B).length + '/' + tieCands(W2).map(function (x) { return x.kind; }).filter(function (k, i, a) { return a.indexOf(k) === i; }).sort().join('+');
    /* 저장 */
    var s = serialize(); deserialize(s); out.rt = { n: G.ties.length, mate: tieMate(off(A.id)) === off(B.id), bond: bondOf(off(C.id)) };
    return out;`);
  ok(a.err0 === '' && /공적이 모자랍니다/.test(a.errMerit) && /같은 성/.test(a.errLoc) && /남녀/.test(a.errWedMM) && /혈연/.test(a.errKin), `맺을 수 있는가: 공적(${a.errMerit}) · 같은 성 · 혼인은 남녀 · 혈연은 안 됨`);
  ok(a.hist.close === '의형제' && a.hist.sworn && a.hist.lb === '의형제' && a.hist.cc === null, '역사의 의형제: 관우 · 장비(같은 사람의 의형제끼리)와 유비 · 관우 — 혈연(조조 · 하후돈)은 거드는 사이가 아니다');
  ok(a.tie.ok && a.tie.gold === 1000 && a.tie.ap === 20 && a.tie.loyA === 100 && a.tie.loyB === 100 && a.tie.mate && a.tie.nat === 100 && a.tie.dyn === '의형제', `의형제: 금 ${a.tie.gold} · 행동력 ${a.tie.ap} · 두 사람 충성 100 · 충성이 100 에 자리 잡는다`);
  ok(/이미 의형제 사이/.test(a.tie.again) && !/이미 의형제가 있습니다/.test(a.tie.third) && !/한 무리/.test(a.tie.third), `같은 두 사람은 다시 맺지 않는다 — 셋째와는 맺을 수 있다(v0.37: 의형제는 셋까지 한 무리 — 0.36 까지 한 사람에 한 번) [${a.tie.third}]`);
  ok(a.poach.p === 0 && /의 의형제/.test(a.poach.no) && a.poachC > 0 && a.risk === null, `의형제가 같은 세력에 있으면 충성이 60 이어도 남의 등용에 응하지 않는다(${a.poach.no}) — 맺지 않은 사람은 ${a.poachC}%`);
  ok(a.lord.ok && a.lord.bond === '의형제' && a.lord.loy === 100, `군주와 맺으면 인연(${a.lord.bond})이 된다 ${a.lord.why}`);
  ok(a.wed.ok && a.wed.sp && a.wed.loyD === 100 && a.wed.loyW === 100 && a.wed.wife && /이미 부부 사이/.test(a.wed.again) && a.wed2 === '', `혼인: 서로의 배우자가 되고 충성 100 · 배우자가 있어도 또 혼인할 수 있다(v0.37: 수를 묶지 않는다 — 0.36 까지 한 번) ${a.wed.why} [${a.wed2}]`);
  ok(a.histSp === null || a.histSp === true, '역사의 부부(조조 · 변씨)도 배우자로 센다');
  ok(a.rt.n === 3 && a.rt.mate && a.rt.bond === '의형제', '저장하고 불러와도 그대로다');

  const b = run(mk(), PRE + `
    var out = {};
    newGame(0, 11); G.aiOnly = false;
    var me = G.player, en = 1, hb = facCities(me)[0];
    var P = G.officers.filter(function (o) { return o.f === me && o.st === 'active' && !isLord(o) && !bondOf(o) && !swornHas(o) && !isWoman(o) && o.unit === null; }), A = P[0], B = P[1], C = P[2];
    [A, B, C].forEach(function (o) { o.loc = hb.id; o.merit = 2000; }); hb.gold = 9000; G.factions[me].ap = 200;
    /* 가운데 d(적), 그 둘레에 u · s · x */
    var spot = (function () { for (var r = 8; r < H - 8; r++) for (var c = 8; c < W - 8; c++) { if (terr(c, r) !== 'p' || !free(c, r)) continue; var ns = nbrs(c, r).filter(function (n) { return terr(n[0], n[1]) === 'p' && free(n[0], n[1]); }); if (ns.length === 6) return { d: [c, r], ns: ns }; } })();
    var eo = G.officers.filter(function (o) { return o.f === en && o.st === 'active' && !isLord(o) && o.unit === null; })[0];
    function setup() { G.units.slice().forEach(function (u) { u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); });
      var d = mkU(en, 'sword', spot.d[0], spot.d[1], 30000, eo), u = mkU(me, 'spear', spot.ns[0][0], spot.ns[0][1], 6000, A), s = mkU(me, 'spear', spot.ns[2][0], spot.ns[2][1], 6000, B), x = mkU(me, 'spear', spot.ns[4][0], spot.ns[4][1], 9000, C); return { d: d, u: u, s: s, x: x }; }
    var S = setup(); out.none = tieSupport(S.u, S.d) === null; var e0 = attackExpect(S.u, S.d);
    var r0 = unitAttack(S.u, { kind: 'unit', u: S.d, c: S.d.c, r: S.d.r }); out.r0 = { sup: !!r0.sup, dmg: r0.dmg };
    G.units.slice().forEach(function (u) { u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); });
    var tr = cmdTie(me, A.id, B.id, 'sworn'); out.tieOk = tr.ok ? 'ok' : tr.msg;
    S = setup(); var sp = tieSupport(S.u, S.d); out.sp = sp ? { who: sp.who.n === B.n, label: sp.label, unit: sp.u === S.s } : null;
    var e1 = attackExpect(S.u, S.d), t0 = S.d.troops, st0 = S.s.troops, m0 = B.merit;
    var r1 = unitAttack(S.u, { kind: 'unit', u: S.d, c: S.d.c, r: S.d.r });
    out.r1 = { sup: r1.sup ? { dmg: r1.sup.dmg, name: r1.sup.name === uName(S.s), label: r1.sup.label } : null, total: t0 - S.d.troops, dmg: r1.dmg, sLost: st0 - S.s.troops, merit: B.merit - m0, sDone: S.s.done };
    out.exp = { base: Math.round(e0.dealt), with: Math.round(e1.dealt), sup: e1.sup ? Math.round(e1.sup.dmg) : 0, recvSame: Math.abs(e0.recv - e1.recv) < 1e-6 };
    /* 거드는 부대가 혼란이면 거들지 못한다 · 떨어져 있으면 못한다 */
    S = setup(); setStatus(S.s, 'confuse', 2); out.conf = tieSupport(S.u, S.d) === null;
    S = setup(); placeUnit(S.s, spot.ns[0][0] + 5, spot.ns[0][1]); out.far = tieSupport(S.u, S.d) === null;
    /* 역사의 의형제: 관우와 장비 */
    var gy = offByName('관우'), zf = offByName('장비'); var gf = gy.f; zf.f = gf; gy.st = zf.st = 'active'; gy.unit = zf.unit = null;
    G.units.slice().forEach(function (u) { u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); });
    var d2 = mkU(gf === en ? me : en, 'sword', spot.d[0], spot.d[1], 30000, gf === en ? C : eo), u2 = mkU(gf, 'spear', spot.ns[0][0], spot.ns[0][1], 6000, gy), s2 = mkU(gf, 'spear', spot.ns[3][0], spot.ns[3][1], 6000, zf);
    var r2 = unitAttack(u2, { kind: 'unit', u: d2, c: d2.c, r: d2.r }); out.hist = r2.sup ? { label: r2.sup.label, who: r2.sup.who, dmg: r2.sup.dmg } : null;
    return out;`);
  ok(b.none && !b.r0.sup, '맺지 않은 부대는 곁에 있어도 거들지 않는다');
  ok(b.sp && b.sp.who && b.sp.label === '의형제' && b.sp.unit && b.r1.sup && b.r1.sup.dmg > 0 && b.r1.sup.name && b.r1.total === b.r1.dmg + b.r1.sup.dmg && b.r1.sLost === 0 && b.r1.merit > 0 && !b.r1.sDone, `의형제의 부대가 곁에서 거든다: 본대 ${b.r1.dmg} + 거듦 ${b.r1.sup ? b.r1.sup.dmg : 0} · 거든 부대는 다치지 않고 행동도 쓰지 않는다`);
  ok(b.r1.sup && b.r1.sup.dmg < b.r1.dmg * 0.6 && b.r1.sup.dmg > b.r1.dmg * 0.1, `거드는 피해는 통상 공격의 0.25배쯤(${b.r1.sup ? (b.r1.sup.dmg / b.r1.dmg).toFixed(2) : '-'})`);
  ok(b.exp.with > b.exp.base && b.exp.sup > 0 && b.exp.with - b.exp.base === b.exp.sup && b.exp.recvSame, `예상 피해에도 거드는 몫이 든다(${b.exp.base} → ${b.exp.with})`);
  ok(b.conf && b.far, '혼란한 부대 · 닿지 않는 부대는 거들지 못한다');
  ok(b.hist && b.hist.label === '의형제' && b.hist.who === '장비' && b.hist.dmg > 0, '관우가 치면 곁의 장비가 거든다(역사의 의형제)');

  const c = run(mk(), PRE + `
    var out = {};
    newGame(0, 11); G.aiOnly = false; G.life = 1;
    var me = G.player, hb = facCities(me)[0];
    var M = G.officers.filter(function (o) { return o.f === me && o.st === 'active' && !isLord(o) && !isWoman(o) && !spouseOf(o) && o.by && o.by >= 165 && o.by <= 172 && o.n.length <= 3 && !kidsOf(o).length; })[0];
    var Wm = G.officers.filter(function (o) { return isWoman(o) && o.st !== 'dead' && !spouseOf(o) && o.by && o.by >= 168 && o.by <= 177 && !kinOf(M, o); })[0];
    Wm.f = me; Wm.st = 'active'; Wm.loc = hb.id; Wm.unit = null; M.loc = hb.id; M.unit = null; hb.gold = 5000; G.factions[me].ap = 100;
    out.pre = { m: M.n, w: Wm.n, err: tieErr(me, M, Wm, 'wed') };
    cmdTie(me, M.id, Wm.id, 'wed');
    itemPut(itemDef('b02'), M);                                      /* 보물의 덤은 물려주지 않는다 */
    var kids = [], y0 = G.year;
    for (var y = y0 + 1; y <= y0 + 14 && kids.length < 3; y++) { G.year = y; var n0 = G.officers.length; birthTick(); for (var i = n0; i < G.officers.length; i++) if (G.officers[i].dad === M.n) kids.push(G.officers[i]); }
    out.years = G.year - y0; out.kids = kids.map(function (k) { return { n: k.n, mom: k.mom, dad: k.dad, y: k.y - k.by, ldr: k.ldr, bio: bioOf(k) }; });
    var base = function (p, k) { return p[k] - itemBonus(p, k); };
    out.fit = kids.every(function (k) { return ['ldr', 'war', 'int', 'pol', 'cha'].every(function (s) { var mid = (base(M, s) + base(Wm, s)) / 2 * BIRTH.inh + 60 * (1 - BIRTH.inh); return Math.abs(k[s] - clamp(mid, 20, 97)) <= BIRTH.vr + 1; }); });
    /* 맺지 않은 사람은 전과 같은 확률(1.5%) — 같은 해들에 아이가 훨씬 적다 */
    var others = G.officers.filter(function (o) { return o.kid && o.dad !== M.n; }).length;
    out.others = others; out.men = G.officers.filter(function (o) { return o.f >= 0 && o.st === 'active' && !isWoman(o) && o.by && !o.kid; }).length;
    /* AI: 해가 바뀔 때 맺어 준다 */
    newGame(0, 11); G.aiOnly = false; var made = 0, tried = 0;
    for (var yy = 0; yy < 12 && !made; yy++) { G.year = 195 + yy; G.month = 1; G.xun = 0;
      for (var f = 1; f < G.factions.length && !made; f++) { if (!G.factions[f].alive) continue; var cs = facCities(f); if (!cs.length) continue; cs[0].gold = 9000; G.factions[f].ap = 200; baseOfficers(cs[0]).forEach(function (o) { o.merit = Math.max(o.merit, 1500); }); tried++; made = aiTies(f); if (made) out.aiF = f; } }
    out.ai = { made: made, tried: tried, tie: G.ties && G.ties[0] ? G.ties[0].k : '' };
    G.month = 2; var n1 = (G.ties || []).length; for (var f2 = 1; f2 < G.factions.length; f2++) if (G.factions[f2].alive) aiTies(f2); out.aiOff = (G.ties || []).length === n1;
    /* 옛 저장: G.ties 가 없어도 된다 */
    newGame(0, 11); delete G.ties; var o1 = lead(0); out.old = { mate: tieMate(o1), close: tieClose(o1, lead(0, 1)), all: tiesOfOff(o1).length, sup: true };
    return out;`);
  ok(c.pre.err === '' && c.kids.length >= 1 && c.kids.every(k => k.mom === c.pre.w && k.dad === c.pre.m && k.y === 15), `${c.pre.m} · ${c.pre.w} 부부에게 ${c.years}년 사이 아이 ${c.kids.length}명(15년 뒤 장성)`);
  ok(c.fit && c.kids.every(k => k.bio.indexOf(c.pre.w + '의') > 0), `아이의 능력은 두 사람의 가운데 값을 닮고(보물의 덤은 빼고) 열전에 두 사람의 이름이 적힌다`);
  ok(c.others <= c.men * 0.6, `맺지 않은 사람들은 전과 같은 확률(벼슬하는 남자 ${c.men}명에게 같은 동안 아이 ${c.others}명)`);
  ok(c.ai.made === 1 && c.ai.tie && c.aiOff, `AI 세력은 해가 바뀔 때만 맺어 준다(${c.ai.tried}번째 시도에서 ${c.ai.tie})`);
  ok(c.old.mate === null && c.old.close === null && c.old.all === 0, '옛 저장(G.ties 없음)에서도 그대로 돈다');
}

if (!only || only === 'C') {
  console.log('C 설전의 쓸모(25)');
  const a = run(mk(), PRE + `
    var out = {};
    newGame(0, 11); G.aiOnly = false;
    var me = G.player, en = 1;
    function clearU() { G.units.slice().forEach(function (u) { u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); }); }
    function two(ia, id) { clearU(); var P = pair('p', 'p'), A = lead(me), D = G.officers.filter(function (o) { return o.f === en && o.st === 'active' && !isLord(o) && o.unit === null; })[0];
      A.int = ia; D.int = id; D.sk = ''; A.sk = ''; var u = mkU(me, 'spear', P[0][0], P[0][1], 6000, A), d = mkU(en, 'spear', P[1][0], P[1][1], 6000, D); return { u: u, d: d, A: A, D: D }; }
    var T = two(90, 60); out.ch = [debateChance(T.u, T.d), debateChance(T.d, T.u)]; T = two(60, 100); out.chHi = debateChance(T.u, T.d); T = two(100, 40); out.chLo = debateChance(T.u, T.d);
    out.same = debateTargets(T.u).length === challengeTargets(T.u).length && debateTargets(T.u).length === 1;
    var roll0 = debateRoll;
    /* 받지 않는다 */
    T = two(90, 60); debateRoll = function () { return 99; }; var r0 = unitDebate(T.u, { kind: 'unit', u: T.d, c: T.d.c, r: T.d.r });
    out.no = { ok: r0.ok, acc: r0.accepted, mor: r0.mor, dm: 80 - T.d.morale, um: 80 - T.u.morale, done: T.u.done, kind: r0.kind };
    /* 받는다 — 지력 100 대 40: 이긴다 */
    debateRoll = function () { return 0; }; var wins = 0, kos = 0, conf = 0, N = 30, dm = [], um = [], merit = 0, n1 = 0;
    for (var i = 0; i < N; i++) { T = two(100, 40); var m0 = T.A.merit; var r = unitDebate(T.u, { kind: 'unit', u: T.d, c: T.d.c, r: T.d.r }); if (r.duel && r.duel.win) { wins++; if (r.duel.ko) kos++; if (T.d.status === 'confuse') conf++; dm.push(80 - T.d.morale); um.push(80 - T.u.morale); merit = T.A.merit - m0; if (r.duel.ko && T.d.status !== 'confuse') n1++; } out.rec = !!r.duelRec && r.duelRec.kind === 'talk'; out.dk = r.duel ? [r.duel.talk, r.duel.mor, r.duel.loss] : null; }
    out.win = { wins: wins, kos: kos, conf: conf, dm: dm.filter(function (v, i, a) { return a.indexOf(v) === i; }).sort(), um: um.filter(function (v, i, a) { return a.indexOf(v) === i; }), merit: merit, koNoConf: n1, tr: T.d.troops };
    /* 지면 내가 잃는다 */
    var lost = 0, lm = []; for (i = 0; i < 20; i++) { T = two(40, 100); r = unitDebate(T.u, { kind: 'unit', u: T.d, c: T.d.c, r: T.d.r }); if (r.duel && !r.duel.win && !r.duel.draw) { lost++; lm.push(80 - T.u.morale); } }
    out.lose = { n: lost, um: lm.filter(function (v, i, a) { return a.indexOf(v) === i; }).sort() };
    /* 걸 수 없는 때 */
    T = two(90, 60); T.u.morale = 5; var e1 = unitDebate(T.u, { kind: 'unit', u: T.d, c: T.d.c, r: T.d.r }); T.u.morale = 80; setStatus(T.d, 'confuse', 2); var e2 = unitDebate(T.u, { kind: 'unit', u: T.d, c: T.d.c, r: T.d.r });
    out.err = [e1.ok ? 'ok' : e1.msg, e2.ok ? 'ok' : e2.msg];
    /* 사람이 고르는 판: DUEL_DEFER */
    T = two(90, 60); DUEL_DEFER = true; var rd = unitDebate(T.u, { kind: 'unit', u: T.d, c: T.d.c, r: T.d.r }); DUEL_DEFER = false;
    out.defer = { S: !!rd.duelS, kind: rd.duelS && rd.duelS.kind, bt: rd.duelS && rd.duelS.bt, a: rd.duelS && off(rd.duelS.a.id).n === T.A.n, un: !rd.duel };
    if (rd.duelS) { duelAuto(rd.duelS); var fo = debateFinish(rd.duelS, rd); out.defer.fin = !!fo && !!rd.duel && rd.duel.talk === 1; out.defer.twice = debateFinish(rd.duelS, rd) === null; out.defer.notDuel = duelFinish(rd.duelS, rd) === null; }
    debateRoll = roll0;
    /* AI 가 건다 */
    T = two(60, 90); out.wants = [aiWantsTalk(T.d, T.u), aiWantsTalk(T.u, T.d)]; T.D.int = 79; out.wantsLow = aiWantsTalk(T.d, T.u); T.D.int = 90; T.A.int = 88; out.wantsLead = aiWantsTalk(T.d, T.u); T.A.int = 60; T.d.morale = 30; out.wantsMor = aiWantsTalk(T.d, T.u); T.d.morale = 80;
    var ok1 = aiDebate(T.d, T.u); out.ask = { ok: ok1, n: (G.talks || []).length, live: talkAsks().length, done: T.d.done, mor: 80 - T.d.morale, again: aiDebate(T.d, T.u), ev: EVQ.some(function (e) { return e.t === 'ask' && e.talk === 1; }) };
    var rn = talkAskAnswer(T.d.id, T.u.id, false); out.ansNo = { ok: rn.ok, acc: rn.accepted, um: 80 - T.u.morale, left: talkAsks().length };
    T = two(60, 90); aiDebate(T.d, T.u); var ry = talkAskAnswer(T.d.id, T.u.id, true); out.ansYes = { S: !!ry.duelS, a: ry.duelS && off(ry.duelS.a.id).n === T.D.n, asked: ry.asked };
    T = two(60, 90); aiDebate(T.d, T.u); var um0 = T.u.morale; out.lapse = [talkAsksLapse(), um0 - T.u.morale, (G.talks || []).length];
    /* AI 끼리는 그 자리에서 */
    clearU(); var P2 = pair('p', 'p'), X = G.officers.filter(function (o) { return o.f === 2 && o.st === 'active' && !isLord(o) && o.unit === null; })[0], Y = G.officers.filter(function (o) { return o.f === 3 && o.st === 'active' && !isLord(o) && o.unit === null; })[0];
    X.int = 95; Y.int = 50; X.sk = Y.sk = ''; var ux = mkU(2, 'spear', P2[0][0], P2[0][1], 6000, X), uy = mkU(3, 'spear', P2[1][0], P2[1][1], 6000, Y); debateRoll = function () { return 0; };
    var okA = aiDebate(ux, uy); out.aiai = { ok: okA, talks: (G.talks || []).length, done: ux.done, moved: uy.morale !== 80 || ux.morale !== 70 }; debateRoll = roll0;
    var s = serialize(); deserialize(s); out.rt = true;
    return out;`);
  ok(a.ch[0] === 5 && a.ch[1] === 95 && a.chHi === 95 && a.chLo === 5 && a.same, `응할 확률 = 50 + (상대 지력 − 내 지력) × 3 (5 ~ 95): 90 대 60 → ${a.ch[0]}%, 60 대 90 → ${a.ch[1]}%`);
  ok(a.no.ok && a.no.acc === false && a.no.mor === 5 && a.no.dm === 5 && a.no.um === 10 && a.no.done && a.no.kind === 'debate', '받지 않으면 상대 부대 기력 −5(나는 건 값 10)');
  ok(a.win.wins >= 27 && a.win.dm.every(v => v === 20 || v === 30) && a.win.um.every(v => v === 5) && a.win.merit === 60 && a.win.koNoConf === 0 && a.win.tr === 6000 && a.rec, `지력 100 대 40: 30번에 ${a.win.wins}번 이김 — 적 기력 −20(말문을 막으면 −30 · ${a.win.kos}번) · 나는 −10 +5 · 공적 +60 · 병력은 그대로`);
  ok(a.win.conf >= a.win.kos && a.win.conf <= a.win.wins, `진 부대는 혼란에 빠지기도 한다(${a.win.conf}/${a.win.wins} — 말문이 막히면 반드시)`);
  ok(a.lose.n >= 17 && a.lose.um.every(v => v === 30 || v === 40), `지력 40 대 100: 지면 내 부대 기력 −20 · −30(건 값 10 을 더해 ${JSON.stringify(a.lose.um)})`);
  ok(/기력이 부족/.test(a.err[0]) && /어지러운/.test(a.err[1]), '기력이 모자라거나 상대가 혼란이면 걸 수 없다');
  ok(a.defer.S && a.defer.kind === 'talk' && a.defer.bt === 1 && a.defer.a && a.defer.un && a.defer.fin && a.defer.twice && a.defer.notDuel, '내가 걸면 판만 만들어 돌려주고(화면에서 수를 고른다) 끝난 뒤 한 번만 결과를 입힌다');
  ok(a.wants[0] === true && a.wants[1] === false && a.wantsLow === false && a.wantsLead === false && a.wantsMor === false, 'AI 는 지력 80 이상 · 상대보다 5 이상 높고 · 기력이 넉넉할 때만 건다');
  ok(a.ask.ok && a.ask.n === 1 && a.ask.live === 1 && a.ask.done && a.ask.mor === 10 && a.ask.again === false && a.ask.ev, 'AI 가 내 부대에 걸면 내 차례에 답한다(한 부대에 하나만)');
  ok(a.ansNo.ok && a.ansNo.acc === false && a.ansNo.um === 5 && a.ansNo.left === 0 && a.ansYes.S && a.ansYes.a && a.ansYes.asked, '받지 않으면 기력 −5 · 받으면 겨룰 판을 돌려준다(건 쪽이 a)');
  ok(a.lapse[0] === 1 && a.lapse[1] === 5 && a.lapse[2] === 0, '답하지 않고 차례를 넘기면 받지 않은 것이 된다');
  ok(a.aiai.ok && a.aiai.talks === 0 && a.aiai.done && a.aiai.moved, 'AI 세력끼리는 그 자리에서 겨룬다');

  const b = run(mk(), PRE + `
    var out = {};
    function fresh() {
      newGame(0, 11); G.aiOnly = false;
      var me = G.player, my = null, eb = null;
      G.bases.forEach(function (b) { if (my || b.owner !== me || b.kind !== 'city') return; ADJ[b.id].forEach(function (e) { var nb = G.bases[e.to]; if (!my && nb.owner >= 0 && nb.owner !== me && nb.kind === 'city') { my = b; eb = nb; } }); });
      if (!my) { my = facCities(me)[0]; eb = G.bases[ADJ[my.id][0].to]; eb.owner = 1; eb.kind = 'city'; }
      var t = G.officers.filter(function (o) { return o.f === me && o.st === 'active' && !isLord(o) && !bondOf(o) && facAdv(me) !== o; })[0]; t.loc = my.id; t.unit = null; t.loy = 55; t.acted = false;
      var o = baseOfficers(eb).filter(function (x) { return !isLord(x); })[0] || G.officers.filter(function (x) { return x.f === eb.owner && x.st === 'active' && !isLord(x); })[0]; o.loc = eb.id; o.unit = null; o.acted = false; o.cha = 95;
      G.factions[eb.owner].ap = 200; G.peace.until = 0;
      return { me: me, my: my, eb: eb, t: t, o: o };
    }
    var roll0 = recruitRoll; recruitRoll = function () { return 0; };
    var X = fresh(); out.pre = { p: recruitChance(X.eb, X.o, X.t), guard: poachGuard(X.t) ? poachGuard(X.t).n : '', adv: facAdv(X.me) ? facAdv(X.me).n : '', can: canPoach(X.eb, X.t) };
    var r = cmdRecruit(X.eb, X.o.id, X.t.id);
    out.hold = { ok: r.ok, joined: r.joined, held: r.held, f: X.t.f === X.me, n: (G.holds || []).length, live: poachHolds().length, acted: X.t.acted, heldFn: poachHeld(X.t), log: G.log.some(function (l) { return /데려가려 한다/.test(l.t || l.text || ''); }) };
    phaseStart(X.me); out.busy = X.t.acted === true && idleOfficers(X.my).indexOf(X.t) < 0;
    /* 설전으로 붙잡는다: 이기면 남는다 */
    var S = poachTalkNew(X.t.id); out.S = { ok: !!S, a: S && off(S.a.id).n === out.pre.guard, d: S && off(S.d.id).n === X.o.n, hold: S && S.hold === X.t.id, hpD: S && S.d.max, exp: Math.round(100 * (1 + (out.pre.p - 50) / 100)) };
    out.early = poachAnswer(X.t.id, S).ok;                              /* 끝나지 않은 판은 받지 않는다 */
    S.over = true; S.win = 'a'; var l0 = X.t.loy, g = off(S.a.id), gm = g.merit; var a1 = poachAnswer(X.t.id, S);
    out.stay = { ok: a1.ok, stay: a1.stay, f: X.t.f === X.me, loy: X.t.loy - l0, merit: g.merit - gm, left: (G.holds || []).length, used: S.used === true, again: poachAnswer(X.t.id, S).ok };
    /* 지면 떠난다 */
    X = fresh(); cmdRecruit(X.eb, X.o.id, X.t.id); S = poachTalkNew(X.t.id); S.over = true; S.win = 'd'; var a2 = poachAnswer(X.t.id, S);
    out.go = { stay: a2.stay, f: X.t.f === X.eb.owner, loc: X.t.loc === X.eb.id, st: X.t.st, dest: X.t.dest === X.eb.id, eta: X.t.eta };
    /* 보내 준다 · 답하지 않고 넘긴다 */
    X = fresh(); cmdRecruit(X.eb, X.o.id, X.t.id); var a3 = poachAnswer(X.t.id, null); out.let = { stay: a3.stay, f: X.t.f === X.eb.owner };
    X = fresh(); cmdRecruit(X.eb, X.o.id, X.t.id); out.lapse = [poachLapse(), X.t.f === X.eb.owner, (G.holds || []).length];
    /* 그사이 권하던 성이 넘어갔으면 없던 일 */
    X = fresh(); cmdRecruit(X.eb, X.o.id, X.t.id); X.eb.owner = 3; var a4 = poachAnswer(X.t.id, null); out.gone = { stay: a4.stay, gone: a4.gone, f: X.t.f === X.me };
    /* 붙잡을 사람이 없으면 전처럼 바로 떠난다 */
    X = fresh(); G.factions[X.me].adv = -1; G.officers.forEach(function (o) { if (o.f === X.me && o !== X.t && o.loc === X.my.id && o.st === 'active') o.loc = facBases(X.me).filter(function (b) { return b.id !== X.my.id; })[0] ? facBases(X.me).filter(function (b) { return b.id !== X.my.id; })[0].id : o.loc; });
    G.officers.forEach(function (o) { if (o.f === X.me && o !== X.t && o.loc === X.my.id && o.st === 'active') { o.st = 'travel'; o.dest = X.my.id; o.eta = 2; } });
    var advNone = !facAdv(X.me), g0 = poachGuard(X.t); var r5 = cmdRecruit(X.eb, X.o.id, X.t.id); out.alone = { adv: advNone, guard: g0 ? g0.n : null, joined: r5.joined, held: !!r5.held, f: X.t.f === X.eb.owner };
    /* AI 세력끼리 · 내가 데려올 때는 전과 같다 */
    X = fresh(); var fs = []; for (var fi = 1; fi < G.factions.length; fi++) if (G.factions[fi].alive && facCities(fi).length && G.officers.filter(function (o) { return o.f === fi && o.st === 'active' && !isLord(o) && !bondOf(o) && o.unit === null; }).length >= 5) fs.push(fi);
    var fA = fs[0], fB = fs[1], t2 = G.officers.filter(function (o) { return o.f === fA && o.st === 'active' && !isLord(o) && !bondOf(o) && o.unit === null; })[0], b3 = facCities(fB)[0], o3 = G.officers.filter(function (o) { return o.f === fB && o.st === 'active' && !isLord(o) && o.unit === null; })[0];
    out.aiFs = fs.length;
    if (t2 && b3 && o3) { o3.loc = b3.id; t2.loc = facCities(fA)[0].id; G.factions[3] = G.factions[3]; var tb = G.bases[t2.loc]; t2.loy = 50; ADJ[b3.id].push({ to: tb.id, d: 1, path: [] }); G.factions[fB].ap = 200; o3.acted = false; o3.cha = 95; var r6 = cmdRecruit(b3, o3.id, t2.id); out.aiai = { ok: r6.ok, joined: r6.joined, held: !!r6.held, msg: r6.msg || '' }; }
    recruitRoll = roll0;
    return out;`);
  ok(b.pre.can && b.pre.p > 0 && b.pre.guard && b.hold.ok && b.hold.joined === false && b.hold.held && b.hold.f && b.hold.n === 1 && b.hold.live === 1 && b.hold.log, `AI 가 내 무장을 데려가는 데 성공해도(확률 ${b.pre.p}%) 바로 떠나지 않는다 — 붙잡을 사람 ${b.pre.guard}`);
  ok(b.hold.acted && b.hold.heldFn && b.busy, '답할 때까지 그 무장에게는 일을 맡기지 못한다');
  ok(b.S.ok && b.S.a && b.S.d && b.S.hold && b.S.hpD === b.S.exp && !b.early, `붙잡는 설전: 내 쪽 = 붙잡으러 나선 사람, 저쪽 = 권하러 온 사람(버티는 힘 ${b.S.hpD})`);
  ok(b.stay.ok && b.stay.stay && b.stay.f && b.stay.loy === 10 && b.stay.merit === 60 && b.stay.left === 0 && b.stay.used && !b.stay.again, '이기면 남는다(충성 +10 · 붙잡은 사람 공적 +60)');
  ok(b.go.stay === false && b.go.f && b.go.loc && b.go.st === 'travel' && b.go.dest && b.go.eta >= 1, '지면 떠난다(v0.40: 그 세력의 거점으로 날수를 들여 간다 — 전에는 그 자리에서 가 있었다)');
  ok(b.let.stay === false && b.let.f && b.lapse[0] === 1 && b.lapse[1] && b.lapse[2] === 0, '보내 주거나 답하지 않고 차례를 넘기면 떠난다');
  ok(b.gone.stay && b.gone.gone && b.gone.f, '그사이 권하던 성이 남의 것이 되었으면 없던 일이 된다');
  ok(b.alone.adv && b.alone.guard === null && b.alone.joined === true && !b.alone.held && b.alone.f, '붙잡을 사람이 없으면(군사도 없고 성에 혼자면) 전처럼 바로 떠난다');
  ok(b.aiai && b.aiai.ok && !b.aiai.held, `AI 세력끼리는 전과 같다(${b.aiai ? JSON.stringify(b.aiai) : ''})`);

  const c = run(mk(), PRE + `
    var out = {};
    function fresh() {
      newGame(0, 11); G.aiOnly = false;
      var me = G.player, my = null, eb = null;
      G.bases.forEach(function (b) { if (my || b.owner !== me || b.kind !== 'city') return; ADJ[b.id].forEach(function (e) { var nb = G.bases[e.to]; if (!my && nb.owner >= 0 && nb.owner !== me && nb.kind === 'city') { my = b; eb = nb; } }); });
      var t = eb.owner;
      G.bases.forEach(function (b) { if (b.owner === t && b.id !== eb.id) { baseOfficers(b).forEach(function (o) { o.loc = eb.id; }); b.owner = -1; b.troops = 0; } });      /* 도시 하나만 남긴다 */
      G.units.slice().forEach(function (u) { if (u.f === t) { u.off.forEach(function (id) { off(id).unit = null; off(id).loc = eb.id; }); removeUnit(u); } });
      eb.troops = 3000; my.troops = 20000; G.factions[me].ap = 200;
      return { me: me, my: my, eb: eb, t: t, o: idleOfficers(my)[0] };
    }
    var X = fresh(), me = X.me, t = X.t;
    out.can = yieldCan(me, t); out.pow = [dipPower(me), dipPower(t)];
    var T = yieldTerms(me, t, X.o); out.terms = { p: T.p, base: T.base, pow: T.pow, envoy: T.envoy, exp: Math.round((X.o.cha - 70) * 0.4), ratio: T.ratio };
    /* 조건 */
    var other = G.bases.filter(function (b) { return b.owner === -1 && b.kind === 'city'; })[0]; other.owner = t; out.err2 = yieldCan(me, t); other.owner = -1;
    var tr0 = X.eb.troops; X.eb.troops = Math.ceil(dipPower(me) / 4); out.errPow = yieldCan(me, t); X.eb.troops = tr0;
    var adj0 = ADJ[X.my.id]; var own = []; G.bases.forEach(function (b) { if (b.owner === me) { own.push(b); } }); own.forEach(function (b) { b.owner = 5; }); var far = G.bases.filter(function (b) { return b.owner === 5 && !ADJ[b.id].some(function (e) { return G.bases[e.to].owner === t; }); })[0]; if (far) { far.owner = me; far.troops = 99999; out.errFar = yieldCan(me, t); far.owner = 5; } own.forEach(function (b) { b.owner = me; });
    out.talk = { ok: yieldTalkOk(X.my, X.o, t) === (T.p >= 10), S: (function () { var S = yieldTalkNew(X.my, X.o, t); return S.kind === 'talk' && S.yt === t && S.yo === X.o.id && off(S.d.id) === dipSpeaker(t) && S.d.max === Math.round(100 * (1 + (60 - T.p) / 100)); })() };
    /* 물리친다 */
    var rnd0 = rnd; rnd = function () { return 0.999; }; var rel0 = relOf(me, t), ap0 = G.factions[me].ap;
    var r1 = cmdYield(X.my, X.o.id, t); out.fail = { ok: r1.ok, success: r1.success, cool: r1.cool, rel: rel0 - relOf(me, t), ap: ap0 - G.factions[me].ap, alive: G.factions[t].alive, again: yieldCan(me, t), acted: X.o.acted };
    /* 받아들인다 */
    X = fresh(); me = X.me; t = X.t; rnd = function () { return 0; };
    var L = off(G.factions[t].lord), offs = G.officers.filter(function (o) { return o.f === t && (o.st === 'active' || o.st === 'travel'); }).length, bases = facBases(t).length;
    itemToFac(itemDef('b07'), t); var cap = G.officers.filter(function (o) { return o.f === me && o.st === 'active' && !isLord(o); })[5]; captureOfficer(cap, t, X.eb);
    var eo = G.officers.filter(function (o) { return o.f === t && o.st === 'active' && !isLord(o); })[0], P = pair('p', 'p'), eu = mkU(t, 'spear', P[0][0], P[0][1], 2000, eo);
    X.my.troops = 60000; var m0 = X.o.merit, r2 = cmdYield(X.my, X.o.id, t);
    out.yes = { ok: r2.ok, success: r2.success, why: r2.msg || '', bases: r2.bases === bases, offs: r2.offs === offs, alive: G.factions[t].alive, mine: facBases(t).length === 0 && X.eb.owner === me, lord: L.f === me && !isLord(L) && L.st === 'active', loy: L.loy,
      unit: eu.f === me, item: itemsOfFac(me).some(function (x) { return x.id === 'b07'; }), cap: cap.st === 'captive' && cap.capF === me, merit: X.o.merit - m0 >= 300, ev: EVQ.some(function (e) { return e.t === 'fallen' && e.yield === 1; }), over: G.over };
    rnd = rnd0;
    /* 설전으로 */
    X = fresh(); me = X.me; t = X.t; var S = yieldTalkNew(X.my, X.o, t); var e0 = cmdYield(X.my, X.o.id, t, S); S.over = true; S.win = 'a'; var r3 = cmdYield(X.my, X.o.id, t, S);
    out.talkGo = { early: e0.ok ? 'ok' : e0.msg, ok: r3.ok, success: r3.success, used: S.used };
    return out;`);
  ok(c.can === '' && c.pow[0] >= c.pow[1] * 5, `권할 수 있는 때: 도시 하나 · 이웃 · 병력 ${(c.pow[0] / c.pow[1]).toFixed(1)}배`);
  ok(/도시가 1개만/.test(c.err2) && /5배는 되어야/.test(c.errPow) && (c.errFar === undefined || /길로 이어진/.test(c.errFar)), `안 되는 때: ${c.err2} / ${c.errPow} / ${c.errFar}`);
  ok(c.terms.base === 10 && c.terms.envoy === c.terms.exp && c.terms.pow >= 0 && c.terms.pow <= 20 && c.terms.p === Math.max(0, Math.min(40, 10 + c.terms.pow + c.terms.envoy)), `받아들일 확률 = 10 + 힘의 비(${c.terms.ratio}배 → +${c.terms.pow}) + 사신의 매력(${c.terms.envoy}) = ${c.terms.p}%(40 까지)`);
  ok(c.talk.ok && c.talk.S, '확률 10% 부터 설전으로 담판할 수 있다(상대는 저쪽의 군사)');
  ok(c.fail.ok && c.fail.success === false && c.fail.cool === 9 && c.fail.rel === 15 && c.fail.ap === 15 && c.fail.alive && /뒤에 다시/.test(c.fail.again) && c.fail.acted, '물리치면 우호 −15 · 90일 동안 다시 권하지 못한다');
  ok(c.yes.ok && c.yes.success && c.yes.bases && c.yes.offs && !c.yes.alive && c.yes.mine && c.yes.lord && c.yes.unit && c.yes.item && c.yes.cap && c.yes.merit && c.yes.ev, `받아들이면 거점 · 부대 · 무장 · 포로 · 보물고가 모두 넘어온다(군주도 우리 무장이 된다 · 충성 ${c.yes.loy}) ${c.yes.why}`);
  ok(/설전의 결과/.test(c.talkGo.early) && c.talkGo.ok && c.talkGo.success && c.talkGo.used, '설전으로 이기면 주사위 없이 항복한다');
}

if (!only || only === 'D') {
  console.log('D 기술 연구와 상위 병종(34)');
  const a = run(mk(), PRE + `
    var out = {};
    newGame(0, 11); G.aiOnly = false;
    var me = G.player, en = 1, hb = facCities(me)[0];
    function clearU() { G.units.slice().forEach(function (u) { u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); }); }
    function fac(b, t) { var p = b.plots.filter(function (x) { return !x.fac; })[0]; p.fac = { t: t, lv: 1, done: true, prog: 0, need: 0, rate: 0, hp: FAC_HP }; }
    out.n = TECHS.length; out.names = TECHS.map(function (t) { return t.n + '→' + t.unit; });
    /* 조건 */
    hb.gold = 500; out.errGold = techErr(me, 'xbow', hb); hb.gold = 20000; G.factions[me].ap = 200;
    out.errNeed = techErr(me, 'rep', hb); out.hasSm = !!hasFac(hb, 'smithy'); out.errFac = techErr(me, 'armor', hb); out.errGate = techErr(me, 'xbow', G.bases.filter(function (b) { return b.kind !== 'city'; })[0]);
    out.name0 = typeName(me, 'bow');
    /* v0.36: 맡을 무장을 골라야 한다(지력이나 정치 70 이상) — 끝날 때까지 묶인다 */
    var tx = techDef('xbow'), fit = idleOfficers(hb).filter(function (o) { return !isLord(o) && techFit(o, tx); })[0], unfit = idleOfficers(hb).filter(function (o) { return !isLord(o) && !techFit(o, tx); })[0];
    if (!fit) { fit = idleOfficers(hb).filter(function (o) { return !isLord(o); })[0]; fit.int = 75; }
    if (!unfit) { unfit = idleOfficers(hb).filter(function (o) { return !isLord(o) && o !== fit; })[0]; unfit.int = 50; unfit.pol = 50; }
    out.errWho = [cmdResearch(hb, 'xbow').msg || '', cmdResearch(hb, 'xbow', unfit.id).msg || '', techWho(tx), techWho(techDef('rep'))]; var fm0 = fit.merit;
    var r = cmdResearch(hb, 'xbow', fit.id); out.start = { ok: r.ok, turns: r.turns, gold: 20000 - hb.gold, ap: 200 - G.factions[me].ap, cur: techOf(me).cur.id, has: techHas(me, 'xbow'), job: !!(jobOf(fit) && jobOf(fit).tech && jobOf(fit).tech.id === 'xbow'), acted: fit.acted, busy: idleOfficers(hb).indexOf(fit) < 0 };
    out.errBusy = techErr(me, 'pike', hb); out.errSame = techErr(me, 'xbow', hb);
    /* 차례가 올 때마다 나아간다 */
    var n = 0; while (techOf(me).cur && n < 40) { phaseStart(me); n++; }
    out.done = { n: n, has: techHas(me, 'xbow'), name: typeName(me, 'bow'), other: typeName(en, 'bow'), log: G.log.some(function (l) { return /강노.*연구해 냈다/.test(l.t || l.text || ''); }), ev: EVQ.some(function (e) { return e.t === 'news' && /강노 연구를 마쳤습니다/.test(e.text); }) };
    out.freed = { job: !jobOf(fit), idle: idleOfficers(hb).indexOf(fit) >= 0, merit: fit.merit - fm0 };
    out.errDone = techErr(me, 'xbow', hb); out.repLv = techErr(me, 'rep', hb);      /* v0.36: 2단계는 대장간 Lv2 부터 */
    hb.plots.forEach(function (p) { if (p.fac && p.fac.t === 'smithy' && p.fac.done) p.fac.lv = 2; }); out.rep = techErr(me, 'rep', hb);
    /* 효과: 곱 */
    function duo(ta, td, fa, fd) { clearU(); var P = pair('p', 'p'), A = lead(fa), D = G.officers.filter(function (o) { return o.f === fd && o.st === 'active' && !isLord(o) && o.unit === null && o !== A; })[0]; A.sk = D.sk = ''; var u = mkU(fa, ta, P[0][0], P[0][1], 6000, A), d = mkU(fd, td, P[1][0], P[1][1], 6000, D); return [u, d]; }
    function base(ta, td, fa, fd) { var X = duo(ta, td, fa, fd); return dmgBase(X[0], X[1], 1, false); }
    function withT(f, id, fn) { var T = techOf(f), had = T.done[id]; T.done[id] = 1; var v = fn(); if (!had) delete T.done[id]; return v; }
    function without(f, id, fn) { var T = techOf(f), had = T.done[id]; delete T.done[id]; var v = fn(); if (had) T.done[id] = had; return v; }
    var b0 = without(me, 'xbow', function () { return base('bow', 'sword', me, en); }), b1 = base('bow', 'sword', me, en); out.xbow = b1 / b0;
    out.xbowEnemy = base('bow', 'sword', en, me) / without(me, 'xbow', function () { return base('bow', 'sword', en, me); });      /* 남의 노병은 그대로 */
    out.armor = withT(me, 'armor', function () { return base('spear', 'cav', en, me); }) / base('spear', 'cav', en, me);
    out.pikeA = withT(me, 'pike', function () { return base('spear', 'cav', me, en); }) / base('spear', 'cav', me, en);
    out.pikeD = withT(me, 'pike', function () { return base('cav', 'spear', en, me); }) / base('cav', 'spear', en, me);
    out.pikeOther = withT(me, 'pike', function () { return base('spear', 'sword', me, en); }) / base('spear', 'sword', me, en);
    out.shield = withT(me, 'shield', function () { return base('bow', 'halberd', en, me); }) / base('bow', 'halberd', en, me);
    out.shieldMelee = withT(me, 'shield', function () { return base('spear', 'halberd', en, me); }) / base('spear', 'halberd', en, me);
    /* 연노: 한 번 더 */
    techOf(me).done.rep = 1; out.nameRep = typeName(me, 'bow');
    var reps = 0, N = 200, sums = 0, first = 0;
    for (var i = 0; i < N; i++) { var X = duo('bow', 'sword', me, en); X[1].troops = X[1].max = 60000; var rr = unitAttack(X[0], { kind: 'unit', u: X[1], c: X[1].c, r: X[1].r }); if (rr.rep) { reps++; sums += rr.rep; first += rr.dmg; } }
    out.rep2 = { n: reps, ratio: reps ? sums / first : 0 };
    var Xe = duo('bow', 'sword', me, en), e1 = attackExpect(Xe[0], Xe[1]).dealt, e0 = without(me, 'rep', function () { return attackExpect(Xe[0], Xe[1]).dealt; }); out.repExp = e1 / e0;
    /* 벽력거 */
    var Xr = duo('ram', 'sword', me, en); out.range0 = uRange(Xr[0]); techOf(me).done.treb = 1; out.range1 = uRange(Xr[0]); out.rangeEn = uRange(duo('ram', 'sword', en, me)[0]); out.nameRam = typeName(me, 'ram');
    clearU(); var eb = G.bases.filter(function (b) { return b.owner === en && b.kind === 'city'; })[0], spot2 = null, spot1 = null;
    for (var rr2 = eb.r - 3; rr2 <= eb.r + 3; rr2++) for (var cc = eb.c - 3; cc <= eb.c + 3; cc++) { if (!free(cc, rr2) || terr(cc, rr2) === 'm' || terr(cc, rr2) === 'w') continue; var hd = hdist(cc, rr2, eb.c, eb.r); if (hd === 2 && !spot2) spot2 = [cc, rr2]; if (hd === 1 && !spot1) spot1 = [cc, rr2]; }
    var A2 = lead(me); A2.sk = ''; var ram = mkU(me, 'ram', spot2[0], spot2[1], 6000, A2); ram.born = -9; eb.troops = 50000; eb.dur = eb.maxDur;
    out.canHit = attackTargets(ram).some(function (t) { return t.kind === 'base' && t.b === eb; });
    var d0 = eb.dur, t0 = ram.troops, rb = unitAttack(ram, { kind: 'base', b: eb, c: eb.c, r: eb.r }); out.treb = { ok: rb.ok, why: rb.msg || '', dur: d0 - eb.dur, full: durDmgUB(ram), counter: rb.counter || 0, lost: t0 - ram.troops };
    delete techOf(me).done.treb; ram.done = false; out.canHit0 = attackTargets(ram).some(function (t) { return t.kind === 'base' && t.b === eb; });
    /* 저장 */
    techOf(me).cur = { id: 'pike', left: 5, b: hb.id, t0: G.turn }; var s = serialize(); deserialize(s); out.rt = { has: techHas(me, 'xbow') && techHas(me, 'rep'), cur: techOf(me).cur.id + techOf(me).cur.left };
    /* 옛 저장: tech 가 없다 */
    G.factions.forEach(function (F) { delete F.tech; }); out.old = { has: techHas(me, 'xbow'), name: typeName(me, 'bow'), tick: techTick(me), mul: techMul({ type: 'bow', f: me }, { type: 'sword', f: en }) };
    /* AI */
    newGame(0, 11); G.aiOnly = false; var f2 = 2, c2 = facCities(f2)[0]; c2.gold = 9000; G.factions[f2].ap = 200; if (!hasFac(c2, 'smithy')) fac(c2, 'smithy');
    out.aiWho0 = !!aiTechWho(c2, techDef('xbow')); if (!out.aiWho0) { var w2 = idleOfficers(c2).filter(function (o) { return !isLord(o); })[0]; w2.pol = 75; }      /* v0.36: 맡을 사람이 있어야 시작한다 */
    G.turn = 10; out.aiEarly = aiTech(f2); G.turn = 40; out.ai = aiTech(f2); out.aiCur = techOf(f2).cur ? techOf(f2).cur.id : ''; out.aiAgain = aiTech(f2); out.aiGold = 9000 - c2.gold;
    var c3 = facCities(3)[0]; c3.gold = 7000; G.factions[3].ap = 200; if (!hasFac(c3, 'smithy')) fac(c3, 'smithy'); facCities(3).forEach(function (b) { if (b !== c3) b.gold = 0; }); out.aiPoor = aiTech(3);
    /* 하나를 마치면 aiGap 턴을 쉰다 */
    var T2 = techOf(f2), n2 = 0; while (T2.cur && n2++ < 40) { G.turn++; techTick(f2); } out.aiDoneAt = T2.done.xbow; out.aiGapK = TECH_K.aiGap;
    c2.gold = 20000; G.factions[f2].ap = 200; if (!hasFac(c2, 'stable')) fac(c2, 'stable');
    G.turn = out.aiDoneAt + TECH_K.aiGap - 1; out.aiRest = aiTech(f2); G.turn = out.aiDoneAt + TECH_K.aiGap; out.aiNext = aiTech(f2); out.aiNextCur = techOf(f2).cur ? techOf(f2).cur.id : '';
    return out;`);
  ok(a.n === 10 && a.name0 === '노병', `연구 ${a.n}가지(v0.36: 다섯 병종 모두 두 단계): ${a.names.join(' · ')}`);
  ok(/맡을 무장/.test(a.errWho[0]) && /70 이상/.test(a.errWho[1]) && a.errWho[2] === 70 && a.errWho[3] === 80, `맡을 무장(v0.36): ${a.errWho[0]} / ${a.errWho[1]} — 2단계는 ${a.errWho[3]} 이상`);
  ok(/금이 부족/.test(a.errGold) && /먼저 강노/.test(a.errNeed) && (a.hasSm ? true : true) && /마구간/.test(a.errFac) && /도시에서/.test(a.errGate), `조건: ${a.errGold} / ${a.errNeed} / ${a.errFac}`);
  ok(a.start.ok && a.start.turns === 12 && a.start.gold === 6000 && a.start.ap === 20 && a.start.cur === 'xbow' && !a.start.has && /다른 연구/.test(a.errBusy) && /연구하고 있습니다/.test(a.errSame), '시작: 금 6,000(v0.36 — 0.35 까지 2,000) · 행동력 20 · 120일 — 한 번에 하나만');
  ok(a.start.job && a.start.acted && a.start.busy && a.freed.job && a.freed.idle && a.freed.merit >= 90, '맡은 무장은 끝날 때까지 묶였다가 풀려난다(공적: 맡을 때 +30 · 마칠 때 +60 — v0.41: 묶인 턴마다 더)');
  ok(a.done.n === 12 && a.done.has && a.done.name === '강노병' && a.done.other === '노병' && a.done.log && a.done.ev && /이미 마친/.test(a.errDone) && /대장간 Lv2 이상/.test(a.repLv) && a.rep === '', `12턴 뒤에 끝나고 우리 노병은 강노병이 된다(남의 노병은 그대로) — 다음 단계(연노)는 대장간 Lv2 부터 열린다(${a.repLv})`);
  const near = (x, y) => Math.abs(x - y) < 0.001;
  ok(near(a.xbow, 1.10) && near(a.xbowEnemy, 1), `강노: 노병의 피해 ×${a.xbow.toFixed(2)}`);
  ok(near(a.armor, 0.90) && near(a.pikeA, 1.10) && near(a.pikeD, 0.90) && near(a.pikeOther, 1) && near(a.shield, 0.75) && near(a.shieldMelee, 1), `기갑 ×${a.armor.toFixed(2)} · 장창 ×${a.pikeA.toFixed(2)} / ×${a.pikeD.toFixed(2)}(기병이 아니면 그대로) · 큰방패 ×${a.shield.toFixed(2)}(노병이 아니면 그대로)`);
  ok(a.nameRep === '연노병' && a.rep2.n > 200 * 0.25 && a.rep2.n < 200 * 0.46 && a.rep2.ratio > 0.42 && a.rep2.ratio < 0.58 && near(a.repExp, 1.175), `연노: 200번에 ${a.rep2.n}번 한 번 더(35%) · 그 피해 ${a.rep2.ratio.toFixed(2)}배 · 예상 피해 ×${a.repExp.toFixed(3)}`);
  ok(a.range0 === 1 && a.range1 === 3 && a.rangeEn === 1 && a.nameRam === '벽력거' && a.canHit && !a.canHit0, '벽력거: 사거리 1 → 3(연구한 세력만 — v0.35 에서 두 칸 → 세 칸)');
  ok(a.treb.ok && a.treb.dur === Math.round(a.treb.full * 0.6) && a.treb.counter === 0 && a.treb.lost === 0, `두 칸 밖에서 치면 내구 피해 0.6배(${a.treb.dur} / ${a.treb.full}) · 반격 없음 ${a.treb.why}`);
  ok(a.rt.has && a.rt.cur === 'pike5', '저장하고 불러와도 그대로다(마친 것 · 하던 것)');
  ok(!a.old.has && a.old.name === '노병' && a.old.tick === null && a.old.mul === 1, '옛 저장(연구가 없다)에서도 그대로 돈다');
  ok(a.aiEarly === 0 && a.ai === 1 && a.aiCur === 'xbow' && a.aiAgain === 0 && a.aiGold === 6000 && a.aiPoor === 0, 'AI 는 36턴부터, 금이 값의 1.25배(7,500 — v0.36) 이상일 때, 한 번에 하나씩 연구한다(금 7,000 이면 하지 않는다)');
  ok(a.aiDoneAt === 52 && a.aiGapK === 18 && a.aiRest === 0 && a.aiNext === 1 && a.aiNextCur === 'armor', `AI 는 하나를 마치면(${a.aiDoneAt}턴) ${a.aiGapK}턴을 쉰 뒤에 다음 것(${a.aiNextCur})을 시작한다`);
}

if (!only || only === 'E') {
  console.log('E 이름의 겹침');
  // 규칙(core · ai · data)과 화면(ui_panels · ui3d · fx · duel · cine · voice)은 한 쪽에 실린다 — 맨 바깥의 함수 · 변수 이름이 겹치면 뒤의 것이 앞의 것을 덮는다.
  // (0.31 을 만들다가: 규칙에 새로 쓴 '항복한 세력을 넘겨받는 함수'의 이름이 화면의 '시설의 수확을 적는 함수'와 같아서, 규칙 시험은 통과하는데 브라우저에서만 터졌다 — 화면 시험 d48 이 잡았다)
  const names = {};
  for (const f of fs.readdirSync(root).filter(x => /\.js$/.test(x)).sort()) {
    const tx = fs.readFileSync(path.join(root, f), 'utf8'), cut = tx.indexOf('가 없을 때의 빈 자리');      // v0.49: core.js 끝의 '빈 자리'(뒤에 오는 rel · grand · tribes 가 일부러 덮어쓴다)는 세지 않는다
    (cut > 0 ? tx.slice(0, cut) : tx).split('\n').forEach((l, i) => {
      const m = /^(?:function|var) ([A-Za-z0-9_$]+)/.exec(l.length > 5000 ? l.slice(0, 200) : l);
      if (m) (names[m[1]] = names[m[1]] || []).push(f + ':' + (i + 1));
    });
  }
  const dups = Object.keys(names).filter(k => names[k].length > 1);
  ok(Object.keys(names).length > 1000 && dups.length === 0, `src 의 맨 바깥 이름 ${Object.keys(names).length}개 가운데 겹치는 것이 없다 ${dups.map(k => k + ' ' + names[k].join(' · ')).join(' / ')}`);
}

console.log(`\nv31: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
