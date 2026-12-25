// v0.37 — 사람과 그림의 규칙.   node tests/v37.js      (SRC=<소스 폴더> 로 다른 곳의 소스를 볼 수 있다)
//   A 의형제는 셋까지 한 무리(12)   B 혼인은 수를 묶지 않는다(12)   C 아이의 장성(27)   D 아이 · 신무장의 열전(51)   E 신무장(14)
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
  newGame(0, 11); G.aiOnly = false; if (G.peace) G.peace.until = 0; EVQ.length = 0;
  var ME = G.player, L0 = off(G.factions[ME].lord), HB = G.bases[L0.loc]; HB.gold = 90000; G.factions[ME].ap = 900;
  function nm(a) { return a.map(function (x) { return x.n; }); }
  /* 서로 혈연이 아니고 아직 의형제가 없는 우리 남자 무장 n 명을 본거지에 모은다 */
  function loners(n) { var out = []; G.officers.forEach(function (o) { if (out.length < n && o.f === ME && o.st === 'active' && !isLord(o) && !isWoman(o) && swornGroup(o).length === 1 && !spouseOf(o) && !kinOf(o, L0) && !out.some(function (x) { return kinOf(x, o); })) out.push(o); }); out.forEach(function (o) { o.loc = HB.id; o.unit = null; o.merit = 2000; o.loy = 70; o.by = G.year - 30; }); return out; }
  /* 한 턴을 넘기며 그사이의 사건을 모은다(endTurn 은 걸음마다 사건을 비운다 — 화면은 turnStepper 로 걸음마다 읽는다) */
  function turnEv() { EVQ.length = 0; var next = turnStepper(), got = [], more; do { more = next(); EVQ.forEach(function (e) { got.push(e); }); EVQ.length = 0; } while (more); return got; }
  function women(n) { var out = G.officers.filter(function (o) { return isWoman(o) && o.st !== 'dead' && !spouseOf(o) && !kinOf(o, L0); }).slice(0, n); out.forEach(function (w) { w.f = ME; w.st = 'active'; w.loc = HB.id; w.unit = null; w.by = G.year - 20; w.loy = 70; w.merit = 2000; }); return out; }
`;

console.log('A 의형제는 셋까지 한 무리(12)');
{
  const a = run(mk(), PRE + `
    var out = { K: TIE_K.sworn }, P = loners(5), g0 = HB.gold;
    var r1 = cmdTie(ME, P[0].id, P[1].id, 'sworn'); out.r1 = [r1.ok, r1.also.length, HB.gold - g0, P[0].loy, P[1].loy, G.ties.length];
    out.again = tieErr(ME, P[0], P[1], 'sworn');
    out.pre = [swornGroup(P[0]).length, swornHas(P[0]), swornFull(P[0]), swornHas(P[2])];
    var r2 = cmdTie(ME, P[2].id, P[1].id, 'sworn'); out.r2 = [r2.ok, nm(r2.also.map(off)), G.ties.length, tieClose(P[0], P[2]), P[2].loy];
    out.grp = [nm(swornGroup(P[0])).sort().join(), nm(swornGroup(P[2])).sort().join(), swornFull(P[1])];
    out.fourth = tieErr(ME, P[0], P[3], 'sworn'); out.fourth2 = tieErr(ME, P[3], P[2], 'sworn');
    var r3 = cmdTie(ME, P[3].id, P[4].id, 'sworn'); out.r3 = r3.ok; out.merge = tieErr(ME, P[3], P[0], 'sworn');      /* 둘 + 셋 = 다섯 — 안 된다 */
    /* 거듦: 무리 안의 누구와도 */
    out.sup = [tieClose(P[0], P[1]), tieClose(P[1], P[2]), tieClose(P[0], P[2]), tieClose(P[0], P[3])];
    /* 공적 기준은 그대로 */
    var Q = loners(2); Q[0].merit = TIE_K.merit - 1; out.low = tieErr(ME, Q[0], Q[1], 'sworn'); out.lordOk = tieErr(ME, L0, Q[1], 'sworn');
    /* 역사의 의형제: 유비 · 관우 · 장비는 이미 셋이다 */
    var yb = offByName('유비'), gy = offByName('관우'), jf = offByName('장비');
    out.hist = yb && gy && jf ? [nm(swornGroup(gy)).sort().join(), swornFull(yb), swornFull(jf)] : null;
    if (gy) { gy.f = ME; gy.st = 'active'; gy.loc = HB.id; gy.unit = null; gy.merit = 3000; out.histNo = tieErr(ME, gy, Q[1], 'sworn'); }
    /* 혈연 · 부부가 끼면 안 된다: P[3] · P[4] 무리에 P[4] 의 아내를 넣으려 한다 */
    var W = women(1)[0]; cmdTie(ME, P[4].id, W.id, 'wed'); out.wedIn = tieErr(ME, P[3], W, 'sworn');
    /* 저장 */
    var s = serialize(); deserialize(s); out.rt = [G.ties.length, swornGroup(off(P[0].id)).length, swornFull(off(P[3].id))];
    return out;`);
  ok(a.K === 3 && a.r1[0] && a.r1[1] === 0 && a.r1[2] === -1000 && a.r1[3] === 100 && a.r1[4] === 100 && a.r1[5] === 1 && /이미 의형제/.test(a.again), '둘이 맺는다(금 1,000 · 충성 100) — 전과 같다');
  ok(a.pre.join() === '2,true,false,false', '둘인 무리는 아직 차지 않았다');
  ok(a.r2[0] && a.r2[1].length === 1 && a.r2[2] === 3 && a.r2[3] === '의형제' && a.r2[4] === 100 && a.grp[0] === a.grp[1] && a.grp[0].split(',').length === 3 && a.grp[2], `셋째가 한 사람과 맺으면 나머지 한 사람(${a.r2[1]})과도 형제가 된다 — 셋이 서로 의형제`);
  ok(/3명까지 한 무리/.test(a.fourth) && /3명까지 한 무리/.test(a.fourth2), `넷째는 들어오지 못한다: ${a.fourth}`);
  ok(a.r3 && /3명까지 한 무리/.test(a.merge), '두 무리를 합쳐 셋이 넘으면 맺지 못한다(둘 + 셋)');
  ok(a.sup.join() === '의형제,의형제,의형제,', '무리 안에서는 누구와도 곁에서 거든다 · 무리 밖과는 아니다');
  ok(/공적이 모자랍니다/.test(a.low) && a.lordOk === '', `공적 기준(1,200 · 군주는 따지지 않는다)은 그대로다: ${a.low}`);
  ok(a.hist === null || (a.hist[0].split(',').length === 3 && a.hist[1] && a.hist[2] && /3명까지 한 무리/.test(a.histNo)), `역사의 세 의형제(${a.hist && a.hist[0]})에는 더 들어가지 못한다`);
  ok(/부부입니다/.test(a.wedIn), `무리의 누군가와 부부인 사람은 그 무리에 들지 않는다: ${a.wedIn}`);
  ok(a.rt.join() === a.rt[0] + ',3,false' && a.rt[0] >= 5, '저장하고 불러와도 그대로다');
}

console.log('B 혼인은 수를 묶지 않는다(12)');
{
  const b = run(mk(), PRE + `
    var out = {}, P = loners(2), W = women(3), m = P[0];
    var w1 = cmdTie(ME, m.id, W[0].id, 'wed'), w2 = cmdTie(ME, m.id, W[1].id, 'wed'); out.two = [w1.ok, w2.ok, nm(wivesOf(m)).join()];
    out.wifeHas = tieErr(ME, P[1], W[0], 'wed');                       /* 아내에게는 남편이 한 사람 */
    out.same = tieErr(ME, m, W[0], 'wed');
    var y0 = G.year, seen = {}; for (var y = 0; y < 4; y++) { G.year = y0 + y; seen[wifeOf(m).n] = 1; } G.year = y0; out.turn = Object.keys(seen).length;
    W[0].by = G.year - 60; out.old = nm(wivesOf(m)).join();           /* 나이가 넘은 아내는 아이를 낳지 않는다 */
    /* 남편이 세상을 떠나면 다시 맺을 수 있다 */
    m.st = 'dead'; m.f = -1; m.died = G.year; out.widow = tieErr(ME, P[1], W[1], 'wed');
    /* AI 는 전처럼 한 사람에 한 번 */
    var src = aiTies.toString(); out.ai = /solo/.test(src) && /lone/.test(src);
    return out;`);
  ok(b.two[0] && b.two[1] && b.two[2].split(',').length === 2, `한 사람이 두 아내를 맞을 수 있다(${b.two[2]})`);
  ok(/이미 배우자가 있습니다/.test(b.wifeHas) && /이미 부부/.test(b.same), `아내에게는 남편이 한 사람이다: ${b.wifeHas}`);
  ok(b.turn === 2 && b.old.split(',').length === 1, '아이를 낳는 아내는 해마다 돌아가며 고른다 · 나이가 넘은 아내는 빼고');
  ok(b.widow === '', '남편이 세상을 떠난 뒤에는 다시 맺을 수 있다');
  ok(b.ai, 'AI 는 전처럼 배우자 · 의형제가 없는 사람끼리만 맺는다');
}

console.log('C 아이의 장성(27)');
{
  const c = run(mk(), PRE + `
    var out = {}, P = loners(1), used = {}; G.officers.forEach(function (o) { used[o.n] = 1; });
    G.life = 1;
    var k1 = makeKid(P[0], used, null); used[k1.n] = 1; k1.y = G.year + 1; G.officers.push(k1);                          /* 내 무장의 아이 */
    var k2 = makeKid(L0, used, null); used[k2.n] = 1; k2.y = G.year + 1; G.officers.push(k2);                            /* 군주의 아이 */
    var fo = G.officers.filter(function (o) { return o.f >= 0 && o.f !== ME && o.st === 'active' && !isLord(o) && !isWoman(o) && o.by; })[0];
    var k3 = makeKid(fo, used, null); k3.y = G.year + 1; G.officers.push(k3);                                            /* 남의 아이 */
    out.bp = [k1.bp === cityOf(P[0].loc), k1.st];
    G.month = 12; G.xun = 2; var evs = turnEv().filter(function (e) { return e.t === 'grown'; });
    out.year = G.month === 1 && G.xun === 0; out.st = [k1.st, k1.f === ME, k2.st, k2.f === ME, k3.st, k3.f === fo.f];
    out.ev = evs.map(function (e) { return e.id; }).sort().join() === [k1.id, k2.id].sort().join(); out.evF = evs.every(function (e) { return e.f === ME && typeof e.c === 'number'; });
    out.log = G.log.some(function (l) { return (l.t || l.text || '').indexOf(k1.n) >= 0 && /장성하여/.test(l.t || l.text || ''); });
    /* 지켜보는 판에서는 알리지 않는다 */
    var k4 = makeKid(P[0], used, null); k4.y = G.year + 1; G.officers.push(k4); G.aiOnly = true; G.month = 12; G.xun = 2;
    out.watch = [k4.st, turnEv().filter(function (e) { return e.t === 'grown'; }).length]; out.watch[0] = k4.st;
    return out;`);
  ok(c.bp[0] && c.bp[1] === 'hidden', '태어난 곳(bp)이 적힌다');
  ok(c.year && c.st.join() === 'active,true,active,true,active,true', '해가 바뀌어 장성하면 아버지가 섬기는 세력으로 온다');
  ok(c.ev && c.evF && c.log, '내 세력의 아이가 장성하면 사건(grown)이 생긴다 — 남의 아이는 기록뿐');
  ok(c.watch[0] === 'active' && c.watch[1] === 0, '지켜보는 판에서는 사건을 만들지 않는다');
}

console.log('D 아이 · 신무장의 열전(51 · 14)');
{
  const d = run(mk(), PRE + `
    var out = {}, P = loners(1), used = {}; G.officers.forEach(function (o) { used[o.n] = 1; });
    var W = women(1)[0], k = makeKid(P[0], used, W); G.officers.push(k);
    out.bio = bioOf(k); out.same = bioOf(k) === bioOf(k); out.par = [P[0].n, W.n, k.by, G.bases[k.bp].n, k.sex === 'f'];
    /* 능력마다의 이야기 */
    var ks = ['war', 'ldr', 'int', 'pol', 'cha']; out.tops = ks.map(function (q) { var x = JSON.parse(JSON.stringify(k)); ks.forEach(function (z) { x[z] = 60; }); x[q] = 90; x.apt = 'BBBBB'; x.sk = ''; return bioOf(x); });
    var x2 = JSON.parse(JSON.stringify(k)); x2.apt = 'BBBSB'; out.apt = bioOf(x2); x2.apt = 'BBBBB'; x2.sk = '언변'; out.sk = bioOf(x2);
    var flaw = 0, N = 0; for (var i = 0; i < 40; i++) { var x3 = JSON.parse(JSON.stringify(k)); x3.n = k.n + i; ks.forEach(function (z) { x3[z] = 70; }); x3.war = 30; x3.int = 90; N++; if (/다만 몸이 약해/.test(bioOf(x3))) flaw++; } out.flaw = [flaw, N];
    var x4 = JSON.parse(JSON.stringify(k)); delete x4.bp; delete x4.mom; out.old = bioOf(x4);                              /* 옛 저장의 아이: 태어난 곳 · 어머니가 없다 */
    out.hist = bioOf(offByName('조조')).length > 10 && bioOf(offByName('조조')).indexOf('태어났다. ') < 0;
    customAdd([{ n: '홍길동', ldr: 60, war: 95, int: 60, pol: 50, cha: 60, apt: 'SABBC', sk: '', por: 'n37m01' }]); out.cust = bioOf(offByName('홍길동'));
    return out;`);
  ok(d.bio.indexOf(d.par[2] + '년 ' + d.par[3] + '에서 ') === 0 && d.bio.indexOf(d.par[0]) > 0 && d.bio.indexOf(d.par[1]) > 0 && d.bio.indexOf(d.par[4] ? '딸로 태어났다' : '아들로 태어났다') > 0 && d.same, `태어난 해 · 곳 · 부모로 시작한다: ${d.bio}`);
  ok(!/이 판에서|가상의 인물|사서에 없는/.test(d.bio), "'이 판에서 · 가상의 인물' 이라는 말이 없다");
  ok(new Set(d.tops).size === 5 && /무예|창|말타기/.test(d.tops[0]) && /진을 치고|병서|몰이꾼/.test(d.tops[1]) && /글재주|바둑|꾀/.test(d.tops[2]) && /셈|다툼|글씨/.test(d.tops[3]) && /벗|웃는 낯|도량/.test(d.tops[4]), '가장 뛰어난 능력마다 다른 이야기를 한다');
  ok(/말을 다루는 솜씨는 타고났다/.test(d.apt) && /언변의 재주/.test(d.sk), '적성 S · 특기가 있으면 한 구절이 붙는다');
  ok(d.flaw[0] > 5 && d.flaw[0] < 35, `가장 모자란 능력이 45 아래면 흠 한 구절이 가끔 붙는다(${d.flaw[0]} / ${d.flaw[1]})`);
  ok(/^\d+년 .+의 (아들|딸)로 태어났다\. /.test(d.old) && d.old.indexOf('에서 ') < 0 || /^\d+년 [^ ]+의 (아들|딸)로/.test(d.old), `옛 저장의 아이(태어난 곳이 없다)도 글이 된다: ${d.old}`);
  ok(d.hist, '사서의 사람은 전의 열전 그대로다');
  ok(/사서에는 이름이 전하지 않으나 무예로 이름을 떨쳤다/.test(d.cust), `직접 만든 무장의 열전: ${d.cust}`);
}

console.log('E 신무장(14)');
{
  const e = run(mk(), PRE + `
    var out = { K: CUSTOM_K, pors: CUSTOM_POR.length, p0: CUSTOM_POR[0], p29: CUSTOM_POR[29] };
    out.c1 = customClean({ n: ' 홍 길동 ', ldr: 100, war: 100, int: 100, pol: 100, cha: 100, apt: 'SSSSS', sk: '돌관', por: 'n37m03' });
    out.c2 = customClean({ n: '춘향', ldr: 1, war: 20, int: 90, pol: 90, cha: 999, apt: 'XYZ', sk: '없는특기', por: 'caocao' });
    out.bad = [customClean({ n: '' }), customClean({ n: '다섯글자임' }), customClean({ n: '<b>' }), customClean(null), customClean({ ldr: 50 })];
    out.sks = customSkills().length;
    var n0 = G.officers.length, defs = [{ n: '홍길동', ldr: 90, war: 90, int: 70, pol: 60, cha: 60, apt: 'SABBC', sk: '돌관', por: 'n37m03' }, { n: L0.n, ldr: 50, war: 50, int: 50, pol: 50, cha: 50 }, { n: '춘향', ldr: 40, war: 40, int: 90, pol: 90, cha: 99, apt: 'CCBAS', por: 'n37f02' }, { n: '홍길동', ldr: 50, war: 50, int: 50, pol: 50, cha: 50 }];
    out.n = customAdd(defs); var a = G.officers[n0], b = G.officers[n0 + 1];
    out.a = { n: a.n, f: a.f === ME, st: a.st, loc: a.loc === HB.id, loy: a.loy, age: ageOf(a), life: a.dy - a.by, cust: a.cust, id: a.id === n0, merit: a.merit, por: a.por, woman: isWoman(a), sk: a.sk, idle: idleOfficers(HB).indexOf(a) >= 0, cap: cmdCap(a) };
    out.b = { n: b.n, woman: isWoman(b), por: b.por };
    out.log = G.log.some(function (l) { return /직접 만든 무장 2명/.test(l.t || l.text || ''); });
    /* 쓸 수 있다: 출진 · 저장 · 달이 넘어감 */
    HB.troops = 30000; HB.food = 90000; var dep = cmdDeploy(HB, { type: 'sword', ids: [a.id], troops: 2000, food: 4000 }); out.dep = dep.ok;
    var s = serialize(); deserialize(s); out.rt = [G.officers.length - n0, G.officers[n0].n, G.officers[n0].cust, G.officers[n0].unit !== null];
    for (var t = 0; t < 6; t++) endTurn(); out.alive = [G.officers[n0].st, G.officers[n0 + 1].st, G.officers[n0 + 1].f === ME];
    /* 서른 명까지 */
    newGame(0, 11); G.aiOnly = false; var many = []; for (var i = 0; i < 40; i++) many.push({ n: '가' + String.fromCharCode(0xAC00 + i * 28), ldr: 50, war: 50, int: 50, pol: 50, cha: 50 }); var m0 = G.officers.length; out.max = [customAdd(many), G.officers.length - m0];
    /* 지켜보는 판 · 빈 목록 */
    newGame(0, 11); G.aiOnly = true; out.watch = customAdd(defs); G.aiOnly = false; out.none = [customAdd([]), customAdd(null)];
    return out;`);
  ok(e.K.sum === 400 && e.K.n === 30 && e.pors === 30 && e.p0 === 'n37m01' && e.p29 === 'n37f10' && e.sks > 40, `신무장의 틀: 능력의 합 ${e.K.sum} · ${e.K.lo} ~ ${e.K.hi} · 적성 점수 ${e.K.apt} · 초상 ${e.pors}장 · 특기 ${e.sks}가지`);
  ok(e.c1.n === '홍길동' && e.c1.ldr + e.c1.war + e.c1.int + e.c1.pol + e.c1.cha === 400 && e.c1.ldr === 100 && e.c1.cha === 30 && e.c1.apt === 'SSSSC' && e.c1.nav === 'C' && e.c1.sk === '돌관' && e.c1.sex === 'm', `넘치는 값은 깎는다: 능력 ${[e.c1.ldr, e.c1.war, e.c1.int, e.c1.pol, e.c1.cha]} · 적성 ${e.c1.apt}`);
  ok(e.c2.ldr === 30 && e.c2.war === 30 && e.c2.cha === 100 && e.c2.apt === 'BBBBB' && e.c2.sk === '' && e.c2.por === 'n37m01', '모자라거나 틀린 값은 기본으로 돌린다(능력 30 · 적성 B · 특기 없음 · 첫 초상)');
  ok(e.bad.every(x => x === null), '이름이 없거나 네 글자가 넘거나 못 쓰는 글자가 있으면 받지 않는다');
  ok(e.n === 2 && e.a.n === '홍길동' && e.a.f && e.a.st === 'active' && e.a.loc && e.a.loy === 95 && e.a.age === 25 && e.a.life >= 60 && e.a.life <= 75 && e.a.cust === 1 && e.a.id && e.a.por === 'n37m03' && !e.a.woman && e.a.sk === '돌관' && e.a.idle && e.log, `새 판에 넣는다: 군주의 성에서 우리 무장으로(25세 · 충성 95 · 공적 ${e.a.merit}) — 이름이 겹치는 사람(군주 · 두 번째 홍길동)은 빼고 ${e.n}명`);
  ok(e.b.n === '춘향' && e.b.woman && e.b.por === 'n37f02', '여자 초상을 고르면 여자 무장이다');
  ok(e.dep && e.rt.join() === '2,홍길동,1,true' && e.alive.join() === 'active,active,true', '출진하고, 저장하고, 턴을 넘겨도 다른 무장과 같이 돈다');
  ok(e.max[0] === 30 && e.max[1] === 30, '한 판에 서른 명까지');
  ok(e.watch === 0 && e.none.join() === '0,0', '지켜보는 판 · 빈 목록에는 넣지 않는다');
}

console.log(`\nv37: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
