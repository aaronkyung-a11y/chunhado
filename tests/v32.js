// v0.32 — 7 221년 이릉대전 · 19 계절 · 날씨 · 바람(규칙).   node tests/v32.js      (OLD=<0.31 의 소스 폴더> 를 주면 E 도 본다)
//   A 221년 이릉대전: 아홉 시대 · 세력과 땅 · 시대의 작위(황제 · 왕) · 사람의 자리 · 보물의 주인 · 저장
//   B 날씨의 셈: 계절 · 씨앗과 턴으로 정해진다(난수 흐름을 쓰지 않는다) · 몫 · 이어지는 간격 · 저장하고 열어도 같다
//   C 겨울의 행군: 이동력 × 0.85 · 도착까지의 턴 수는 턴마다 그 달의 이동력으로
//   D 불과 날씨: 비 · 눈(빨리 꺼지고 번지지 않는다) · 바람(부는 쪽의 숲) · 강풍(꺼지지 않고 부는 쪽으로) · 화계의 성공률
//   E 날씨를 끄면 0.31 과 글자 하나 다르지 않다(OLD) · 켜면 달라진다 · 날씨를 켠 채 AI 끼리 4년
const fs = require('fs'), vm = require('vm'), path = require('path');
const root = process.env.SRC || path.join(__dirname, '..', 'src');
function mk(dir) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(dir || root, f), 'utf8'), ctx, { filename: f });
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
  /* 날씨를 정해 둔다(시험용): 계절은 달에서, 나머지는 준 값 */
  function setWx(o) { wxAt = function (t) { var m = turnMonth(t); return { t: t, m: m, s: seasonOf(m), rain: !!o.rain, snow: !!o.snow, dir: o.dir || 0, str: o.str || 1 }; }; }
  /* (ta 땅인 칸, 그 dir 쪽 이웃이 tb 땅)인 자리. allPlain 이면 여섯 이웃이 모두 숲이 아니어야 한다 */
  function spot(ta, tb, dir, noForestAround) {
    for (var r = 8; r < H - 8; r++) for (var c = 8; c < W - 8; c++) {
      if (terr(c, r) !== ta || !free(c, r)) continue;
      var d = wxDown(c, r, dir); if (!d || terr(d[0], d[1]) !== tb || PAT[K(d[0], d[1])] || BAT[K(d[0], d[1])] !== undefined) continue;
      if (noForestAround && nbrsAll(c, r).some(function (n) { return terr(n[0], n[1]) === 'f' && !(n[0] === d[0] && n[1] === d[1]); })) continue;
      return [[c, r], d];
    }
    return null;
  }
`;

if (!only || only === 'A') {
  console.log('A 221년 이릉대전(7)');
  const a = run(mk(), PRE + `
    var out = {};
    out.list = scenarioList().map(function (s) { return s.id + ':' + s.nf; }).join(' ');
    newGame(1, 7, '221'); G.aiOnly = false;
    function cityOf(n) { var o = offByName(n); return o ? [o.st, o.f, o.loc >= 0 ? G.bases[o.loc].n : ''] : null; }
    out.date = dateStr(); out.scen = G.scen; out.me = G.factions[G.player].name;
    out.fs = G.factions.map(function (F, i) { return F.name + ':' + facCities(i).length + ':' + titleOf(i) + ':' + (F.tt || ''); });
    out.lordAt = G.factions.map(function (F) { return G.bases[off(F.lord).loc].n; });
    out.gates = G.bases.filter(function (b) { return b.kind === 'gate'; }).map(function (b) { return b.n + ':' + b.owner; }).join(' ');
    out.who = { zgl: cityOf('제갈량'), ls: cityOf('육손'), zf: cityOf('장비'), zy: cityOf('조운'), smy: cityOf('사마의'), gy: cityOf('관우'), cc: cityOf('조조'), lm: cityOf('여몽'), hz: cityOf('황충'), md: cityOf('맹달') };
    out.cnt = G.factions.map(function (F, i) { return G.officers.filter(function (o) { return o.f === i && o.st === 'active'; }).length; });
    out.han = facCities(1).map(function (b) { return b.n; }).indexOf('한중') >= 0; out.jing = facCities(2).map(function (b) { return b.n; }).indexOf('강릉') >= 0;
    /* 보물: 옥새는 조비, 청룡언월도는 주인을 잃고 강릉에 */
    function who(id) { var h = itemHolder(itemDef(id)); return h ? h.n : (G.items[id].b >= 0 ? '@' + G.bases[G.items[id].b].n : 'fac'); }
    out.items = { seal: who('s01'), ql: who('w02'), zixiong: who('w04') };
    /* 작위의 바닥: 도시가 줄어도 시대의 작위 아래로는 가지 않는다 · 늘면 오른다 */
    var sun = 2, cs = facCities(sun); out.t0 = titleOf(sun);
    cs.slice(3).forEach(function (b) { b.owner = 0; }); out.t3 = [facCities(sun).length, titleOf(sun)];
    G.bases.forEach(function (b) { if (b.kind !== 'gate' && b.owner === 0 && facCities(sun).length < 21) b.owner = sun; }); out.t21 = [facCities(sun).length, titleOf(sun)];
    out.gong = titleOf(3);
    /* 저장 */
    var s = serialize(); deserialize(s); out.rt = G.factions.map(function (F, i) { return F.tt || ''; }).join(',') + '|' + G.scen;
    /* 194년에는 작위의 바닥이 없다 */
    newGame(0, 7); out.f194 = [G.factions.some(function (F) { return F.tt; }), titleOf(0)];
    newGame(0, 7, '227'); out.f227 = G.factions.map(function (F, i) { return titleOf(i); }).join(',');
    newGame(0, 7, '234'); out.f234 = G.factions.map(function (F, i) { return titleOf(i); }).join(',');
    /* AI 끼리 2년 */
    newGame(1, 3, '221'); G.aiOnly = true; var err = ''; try { for (var t = 0; t < 72 && !G.over; t++) endTurn(); } catch (e) { err = String(e && e.stack || e).slice(0, 300); }
    out.sim = { err: err, turn: G.turn, alive: G.factions.filter(function (F) { return F.alive; }).length, date: dateStr() };
    return out;`);
  ok(a.list === '184:10 190:20 194:19 200:9 207:9 219:4 221:4 227:4 234:4', `시대 아홉: ${a.list}`);
  ok(a.date === '221년 1월 상순' && a.scen === '221' && a.me === '유비' && a.fs.join(' ') === '조비:24:황제:황제 유비:7:황제:황제 손권:11:왕:왕 공손공:1:태수:', `221년: ${a.fs.join(' · ')}`);
  ok(a.lordAt.join() === '낙양,성도,건업,양평' && a.han && a.jing && /양평관:1/.test(a.gates) && /검각:1/.test(a.gates) && /함곡관:0/.test(a.gates), `본거지 ${a.lordAt.join(' · ')} · 한중은 유비, 강릉은 손권 · 관문 ${a.gates}`);
  ok(a.who.zgl.join() === 'active,1,성도' && a.who.ls.join() === 'active,2,강릉' && a.who.zf.join() === 'active,1,자동' && a.who.zy.join() === 'active,1,강주' && a.who.smy.join() === 'active,0,낙양' && a.who.md.join() === 'active,0,상용', `자리: 제갈량 성도 · 육손 강릉 · 장비 자동 · 조운 강주 · 사마의 낙양 · 맹달 상용`);
  ok(a.who.gy[0] === 'dead' && a.who.cc[0] === 'dead' && a.who.lm[0] === 'dead' && a.who.hz[0] === 'dead' && a.cnt.join() === '117,60,43,3', `세상을 떠난 사람(관우 · 조조 · 여몽 · 황충)은 나오지 않는다 · 무장 ${a.cnt.join(' / ')}`);
  ok(a.items.seal === '조비' && a.items.ql === '@강릉' && a.items.zixiong === '유비', `보물: 옥새 ${a.items.seal} · 청룡언월도 ${a.items.ql} · 자웅일대검 ${a.items.zixiong}`);
  ok(a.t0 === '왕' && a.t3.join() === '3,왕' && a.t21[0] >= 20 && a.t21[1] === '황제' && a.gong === '태수' && a.rt === '황제,황제,왕,|221' && !a.f194[0] && a.f194[1] === '태수' && a.f227 === '황제,황제,왕,태수' && a.f234 === '황제,황제,황제,태수' && !a.sim.err && a.sim.turn === 73,
    `작위: 손권은 도시 3곳이 되어도 왕, 20곳이면 황제 · 저장해도 남는다 · 194년에는 없다 · 227년 ${a.f227} · 234년 ${a.f234} · AI 끼리 2년(${a.sim.date}, 남은 세력 ${a.sim.alive}) ${a.sim.err}`);
}

if (!only || only === 'B') {
  console.log('B 날씨의 셈(19)');
  const b = run(mk(), PRE + `
    var out = {};
    out.on0 = WX_K.on;                                   /* node 에서는 꺼져 있다 */
    out.season = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map(seasonOf).join('');
    newGame(0, 21); WX_K.on = 1;
    out.tm = [0, 1, 2, 3, 6, 33, 35, 36].map(function (k) { return turnMonth(G.turn + k); }).join(',');
    var seed = G.seed, a1 = JSON.stringify([1, 2, 3, 50, 99].map(wxAt)), a2 = JSON.stringify([1, 2, 3, 50, 99].map(wxAt)); out.same = a1 === a2; out.noRng = G.seed === seed;
    var s = serialize(); deserialize(s); out.rt = JSON.stringify([1, 2, 3, 50, 99].map(wxAt)) === a1;
    newGame(0, 22); out.other = JSON.stringify([1, 2, 3, 50, 99].map(wxAt)) !== a1;
    /* 몫: 100년 */
    newGame(0, 23); var C = { n: [0, 0, 0, 0], rain: [0, 0, 0, 0], snow: [0, 0, 0, 0], str: [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], dir: [0, 0, 0, 0, 0, 0], bad: 0, dirBreak: 0, strBreak: 0 }, prev = null;
    for (var t = 1; t <= 3600; t++) {
      var x = wxAt(t); C.n[x.s]++; if (x.rain) C.rain[x.s]++; if (x.snow) C.snow[x.s]++; C.str[x.s][x.str]++; C.dir[x.dir]++;
      if (x.rain && x.snow) C.bad++; if (x.snow && x.s !== 3) C.bad++; if (x.rain && x.s === 3) C.bad++; if (x.str < 0 || x.str > 3 || x.dir < 0 || x.dir > 5) C.bad++;      // v0.34(17): 0 = 바람 없음
      if (prev) { if (x.dir !== prev.dir && t % WX_K.dirSpan !== 0) C.dirBreak++; if (x.str !== prev.str && t % WX_K.strSpan !== 0 && x.s === prev.s) C.strBreak++; }
      prev = x;
    }
    out.C = C; out.text = wxText({ s: 3, rain: false, snow: true, dir: 3, str: 3 });
    out.dirs = [hexDir(9, 9, 10, 9), hexDir(9, 9, 8, 9), hexDir(9, 9, 10, 8), hexDir(9, 9, 9, 8), hexDir(9, 9, 10, 10), hexDir(9, 9, 9, 10), hexDir(9, 8, 9, 7), hexDir(9, 8, 8, 7), hexDir(9, 9, 13, 9), hexDir(9, 9, 5, 9), hexDir(9, 9, 9, 9)].join('');
    out.down = [0, 1, 2, 3, 4, 5].every(function (d) { var n = wxDown(20, 21, d); return hexDir(20, 21, n[0], n[1]) === d && hexDir(n[0], n[1], 20, 21) === WIND_OPP[d]; }) && [0, 1, 2, 3, 4, 5].every(function (d) { var n = wxDown(20, 20, d); return hexDir(20, 20, n[0], n[1]) === d; });
    out.edge = wxDown(0, 0, 1) === null;
    return out;`);
  const C = b.C, pct = (x, n) => Math.round(x / n * 100);
  ok(b.on0 === 0 && b.season === '330001112223', `규칙 시험(node)에서는 꺼져 있다 · 계절: 3 ~ 5월 봄 · 6 ~ 8 여름 · 9 ~ 11 가을 · 12 ~ 2 겨울(${b.season})`);
  ok(b.tm === '1,1,1,2,3,12,12,1', `턴의 달: ${b.tm}`);
  ok(b.same && b.noRng && b.rt && b.other, '날씨는 씨앗과 턴으로 정해진다 — 다시 물어도 같고, 난수 흐름을 쓰지 않으며, 저장하고 열어도 같다(판이 다르면 다르다)');
  ok(C.bad === 0 && C.n.join() === '900,900,900,900', `100년: 비와 눈이 함께 오지 않고, 눈은 겨울에만, 겨울에는 비가 없다`);
  ok(Math.abs(pct(C.rain[0], 900) - 18) <= 5 && Math.abs(pct(C.rain[1], 900) - 32) <= 5 && Math.abs(pct(C.rain[2], 900) - 14) <= 5 && Math.abs(pct(C.snow[3], 900) - 30) <= 5, `비: 봄 ${pct(C.rain[0], 900)}% · 여름 ${pct(C.rain[1], 900)}% · 가을 ${pct(C.rain[2], 900)}% · 눈: 겨울 ${pct(C.snow[3], 900)}% (정한 값 18 · 32 · 14 · 30)`);
  ok([0, 1, 2, 3].every(s => Math.abs(pct(C.str[s][3], 900) - [15, 10, 15, 18][s]) <= 6 && Math.abs(pct(C.str[s][1], 900) - [38, 45, 38, 37][s]) <= 8 && Math.abs(pct(C.str[s][0], 900) - [12, 15, 12, 8][s]) <= 6), `강풍의 몫: 봄 ${pct(C.str[0][3], 900)}% · 여름 ${pct(C.str[1][3], 900)}% · 가을 ${pct(C.str[2][3], 900)}% · 겨울 ${pct(C.str[3][3], 900)}% (정한 값 15 · 10 · 15 · 18) · 바람 없음(v0.34): ${[0, 1, 2, 3].map(s => pct(C.str[s][0], 900)).join(' · ')}% (정한 값 12 · 15 · 12 · 8)`);
  ok(C.dir.every(n => n > 3600 / 6 * 0.6 && n < 3600 / 6 * 1.4) && C.dirBreak === 0 && C.strBreak === 0, `바람의 쪽 여섯이 고르게(${C.dir.join(' ')}) · 쪽은 30일, 세기는 20일 단위로만 바뀐다`);
  ok(b.text === '겨울 · 눈 · 남동풍(북서쪽으로) 강풍' && b.dirs === '0123452301-1'.replace('-1', '-1') && b.down && b.edge, `바람의 이름은 불어오는 쪽(북서쪽으로 부는 바람 = 남동풍) · 칸의 여섯 쪽(${b.dirs})`);
}

if (!only || only === 'C') {
  console.log('C 겨울의 행군(19)');
  const c = run(mk(), PRE + `
    var out = {}; newGame(0, 31, '194', false); G.aiOnly = false; WX_K.on = 1;
    var o = lead(0), u0 = { type: 'spear', off: [o.id] };
    function mps(t) { return ['sword', 'spear', 'bow', 'cav', 'ram', 'trans'].map(function (ty) { return uMaxMpAt({ type: ty, off: [o.id] }, t); }).join(','); }
    o.sk = '';
    out.win = mps(G.turn); out.spr = mps(G.turn + 6); out.dec = mps(G.turn + 33); out.nov = mps(G.turn + 32);
    o.sk = '강행'; out.rush = [uMaxMpAt(u0, G.turn), uMaxMpAt(u0, G.turn + 6)]; o.sk = '';
    WX_K.on = 0; out.off = mps(G.turn); WX_K.on = 1;
    /* 차례가 오면 그 달의 이동력을 받는다 */
    var b = facCities(0)[0], sp = nbrs(b.c, b.r).filter(function (n) { return free(n[0], n[1]) && moveCost({ type: 'spear', off: [o.id], f: 0 }, n[0], n[1]) < 99; })[0];
    var u = mkU(0, 'spear', sp[0], sp[1], 5000, o); phaseStart(0); out.mpNow = u.mp;
    /* 도착까지의 턴 수: 먼 곳까지의 길을 턴마다 그 달의 이동력으로 센 것과 같다 */
    var far = null, best = 0; G.bases.forEach(function (x) { var d = hdist(u.c, u.r, x.c, x.r); if (x.kind !== 'gate' && d > best && d < 40) { best = d; far = x; } });
    var gk = null; nbrs(far.c, far.r).forEach(function (n) { if (gk === null && free(n[0], n[1])) gk = K(n[0], n[1]); });
    var path = marchPath(u, gk);
    function mine(month, xun, mp0) { G.month = month; G.xun = xun; u.mp = mp0; var left = mp0, turns = 1, t = G.turn; for (var i = 0; i < path.length; i++) { var cc = path[i] % W, mc = moveCost(u, cc, (path[i] - cc) / W); if (mc > left) { turns++; t++; left = Math.round(12 * (seasonOf(turnMonth(t)) === 3 ? 0.85 : 1)); } left -= mc; } return turns; }
    out.len = path ? path.length : 0;
    var r = {}; [[1, 0, 10], [2, 2, 10], [6, 0, 12], [11, 0, 12], [11, 2, 12]].forEach(function (q) { var w = mine(q[0], q[1], q[2]); G.month = q[0]; G.xun = q[1]; u.mp = q[2]; r[q[0] + '.' + q[1]] = [marchTurns(u, path), w]; });
    out.turns = r;
    WX_K.on = 0; G.month = 1; G.xun = 0; u.mp = 12; out.turnsOff = marchTurns(u, path); G.month = 6; out.turnsOffJun = marchTurns(u, path); WX_K.on = 1;
    return out;`);
  ok(c.win === '10,10,10,14,9,15' && c.spr === '12,12,12,16,10,18' && c.dec === '10,10,10,14,9,15' && c.nov === '12,12,12,16,10,18', `겨울(12 ~ 2월)의 이동력: 보병 12 → 10 · 기병 16 → 14 · 충차 10 → 9 · 수송대 18 → 15 (봄 ${c.spr})`);
  ok(c.rush.join() === '13,15' && c.off === '12,12,12,16,10,18' && c.mpNow === 10, `강행(+3)은 곱하기 전에 더한다(겨울 ${c.rush[0]} · 봄 ${c.rush[1]}) · 날씨를 끄면 그대로 · 1월에 차례를 받은 창병의 이동력 ${c.mpNow}`);
  const T = c.turns;
  ok(c.len > 20 && Object.keys(T).every(k => T[k][0] === T[k][1]) && T['1.0'][0] > T['6.0'][0] && T['11.2'][0] >= T['6.0'][0] && c.turnsOff === c.turnsOffJun && c.turnsOff === T['6.0'][0],
    `도착까지의 턴 수(길 ${c.len}칸): 1월 상순 ${T['1.0'][0]}턴 · 2월 하순 ${T['2.2'][0]}턴 · 6월 ${T['6.0'][0]}턴 · 11월 상순 ${T['11.0'][0]}턴 · 11월 하순 ${T['11.2'][0]}턴 — 턴마다 그 달의 이동력으로 센 값과 같다 · 날씨를 끄면 달과 상관없이 ${c.turnsOff}턴`);
}

if (!only || only === 'D') {
  console.log('D 불과 날씨(19)');
  const d = run(mk(), PRE + `
    var out = {}; newGame(0, 41, '194', false); G.aiOnly = true; WX_K.on = 1;
    var P = 'p'; out.plain = TERRAIN_NAME[P];
    function burn(cell, turns) { G.fires = {}; G.fires[K(cell[0], cell[1])] = turns; }
    function at(cell) { return G.fires[K(cell[0], cell[1])] || 0; }
    function trial(sp, turns, n) { var hit = 0, other = 0, left = {}; for (var i = 0; i < n; i++) { burn(sp[0], turns); roundEnd(); if (at(sp[1])) hit++; var ks = Object.keys(G.fires).length - (at(sp[0]) ? 1 : 0) - (at(sp[1]) ? 1 : 0); if (ks > 0) other++; left[at(sp[0])] = (left[at(sp[0])] || 0) + 1; } return { hit: hit, other: other, left: left }; }
    var N = 300, dir = 4;
    var pp = spot(P, P, dir, true), pf = spot(P, 'f', dir, true), ff = spot('f', 'f', dir, false), pw = spot(P, 'w', dir, true);
    out.spots = [!!pp, !!pf, !!ff, !!pw];
    /* 1) 미풍 · 맑음: 0.31 과 같다(한 턴에 1씩 · 바람으로는 번지지 않는다) */
    setWx({ dir: dir, str: 1 }); out.calm = trial(pp, 3, N); out.calmF = trial(pf, 1, N);
    /* 2) 비 · 눈: 2씩 줄고 번지지 않는다(숲에서도) */
    setWx({ dir: dir, str: 1, rain: true }); out.rain3 = trial(pp, 3, 50); out.rain2 = trial(pp, 2, 50); out.rainF = trial(ff, 3, N);
    setWx({ dir: dir, str: 2, snow: true }); out.snowF = trial(ff, 3, N);
    /* 3) 바람(세기 2): 부는 쪽의 숲으로 40% — 평지로는 번지지 않는다 */
    setWx({ dir: dir, str: 2 }); out.w2f = trial(pf, 1, N); out.w2p = trial(pp, 3, N);
    /* 4) 강풍: 꺼지지 않고(3 → 3) 부는 쪽 칸으로 60% · 숲은 90% · 물로는 번지지 않는다 */
    setWx({ dir: dir, str: 3 }); out.g3p = trial(pp, 3, N); out.g3f = trial(pf, 1, N); out.g3w = trial(pw, 3, 100);
    var got = '', _lm = logMsg; logMsg = function (t) { if (/번졌다/.test(t)) got = t; return _lm.apply(this, arguments); };      /* 기록(G.log)은 150줄까지만 남는다 — 적히는 때에 본다 */
    var tries = 0; do { burn(pp[0], 3); roundEnd(); tries++; } while (!at(pp[1]) && tries < 40); logMsg = _lm; out.log = got;
    /* 다른 쪽으로 부는 강풍은 그 칸으로 번지지 않는다 */
    setWx({ dir: WIND_OPP[dir], str: 3 }); out.g3opp = trial(pp, 3, N);
    /* 5) 강풍 + 비: 1씩 줄고 번지지 않는다 */
    setWx({ dir: dir, str: 3, rain: true }); out.g3r = trial(pp, 3, 100);
    /* 6) 날씨를 끄면 0.31 */
    WX_K.on = 0; setWx({ dir: dir, str: 3 }); out.off = trial(pp, 3, 100); WX_K.on = 1;
    /* 7) 화계의 성공률 */
    newGame(0, 42, '194', false); G.aiOnly = false; WX_K.on = 1;
    P = 'p'; var sp2 = null; for (var r = 10; r < H - 10 && !sp2; r++) for (var c = 10; c < W - 10 && !sp2; c++) { if (terr(c, r) === P && free(c, r)) { var e = wxDown(c, r, 0); if (e && terr(e[0], e[1]) === P && free(e[0], e[1])) sp2 = [[c, r], e]; } }
    var A = lead(0, 0), B2 = G.officers.filter(function (o) { return o.f === 1 && o.st === 'active' && !isLord(o) && o.unit === null; })[0];
    A.int = 70; B2.int = 70; A.sk = ''; B2.sk = '';
    var ua = mkU(0, 'spear', sp2[0][0], sp2[0][1], 5000, A), ub = mkU(1, 'spear', sp2[1][0], sp2[1][1], 5000, B2), fire = PLOYS[0], conf = PLOYS[1];
    function pc(o, pl, tu) { setWx(o); return ployChance(ua, pl || fire, tu === null ? null : ub); }
    out.d0 = hexDir(ua.c, ua.r, ub.c, ub.r);
    out.p = { base: pc({ dir: 2, str: 3 }), rain: pc({ dir: 2, str: 1, rain: true }), snow: pc({ dir: 2, str: 1, snow: true }), tail: [1, 2, 3].map(function (s) { return pc({ dir: 0, str: s }); }), head: [1, 2, 3].map(function (s) { return pc({ dir: 1, str: s }); }),
      rainTail: pc({ dir: 0, str: 3, rain: true }), empty: pc({ dir: 0, str: 3 }, fire, null), emptyRain: pc({ dir: 0, str: 3, rain: true }, fire, null), conf: [pc({ dir: 2, str: 1 }, conf), pc({ dir: 0, str: 3, rain: true }, conf)] };
    setWx({ dir: 0, str: 2, snow: true }); out.terms = wxFireTerms(ua, ub); out.terms0 = wxFireTerms(ua, null);
    A.sk = '화신'; out.god = pc({ dir: 1, str: 3, rain: true }); A.sk = '';
    A.int = 100; B2.int = 30; out.hi = pc({ dir: 0, str: 3 }); A.int = 30; B2.int = 100; out.lo = pc({ dir: 1, str: 3, rain: true }); A.int = 70; B2.int = 70;
    WX_K.on = 0; out.pOff = [pc({ dir: 0, str: 3, rain: true }), pc({ dir: 0, str: 3, rain: true }, fire, null)]; WX_K.on = 1;
    return out;`);
  const N = 300, near = (x, p, tol) => Math.abs(x / N * 100 - p) <= tol;
  ok(d.spots.every(Boolean), `시험할 자리(평지 → 평지 · 평지 → 숲 · 숲 → 숲 · 평지 → 강)를 찾았다(${d.plain})`);
  ok(d.calm.left['2'] === N && d.calm.hit === 0 && d.calm.other === 0 && d.calmF.hit === 0, '미풍 · 맑음: 불은 한 턴에 1씩 줄고(3 → 2) 바람으로는 번지지 않는다 — 0.31 과 같다');
  ok(d.rain3.left['1'] === 50 && d.rain2.left['0'] === 50 && d.rainF.hit === 0 && d.rainF.other === 0 && d.snowF.hit === 0 && d.snowF.other === 0, '비 · 눈: 불이 2씩 줄고(3 → 1 · 2 → 꺼짐) 숲에서도 번지지 않는다');
  ok(near(d.w2f.hit, 40, 9) && d.w2p.hit === 0 && d.w2p.left['2'] === N, `바람(세기 2): 부는 쪽의 숲으로 ${Math.round(d.w2f.hit / N * 100)}%(정한 값 40) · 평지로는 번지지 않는다 · 불은 1씩 준다`);
  ok(d.g3p.left['3'] === N && near(d.g3p.hit, 60, 9) && d.g3p.other === 0 && near(d.g3f.hit, 90, 6) && d.g3w.hit === 0, `강풍: 불이 꺼지지 않고(3 → 3) 부는 쪽 칸으로 ${Math.round(d.g3p.hit / N * 100)}%(정한 값 60) · 숲은 ${Math.round(d.g3f.hit / N * 100)}%(90) · 다른 쪽 · 물로는 번지지 않는다`);
  ok(/강풍에 불이 남동쪽으로 번졌다 \(1칸\)/.test(d.log) && d.g3opp.hit === 0, `기록: "${d.log}" · 반대쪽으로 부는 강풍은 그 칸으로 번지지 않는다`);
  ok(d.g3r.left['2'] === 100 && d.g3r.hit === 0 && d.off.left['2'] === 100 && d.off.hit === 0, '강풍 + 비: 1씩 줄고 번지지 않는다 · 날씨를 끄면 강풍이어도 0.31 과 같다');
  const p = d.p;
  ok(d.d0 === 0 && p.base === 55 && p.rain === 35 && p.snow === 35 && p.tail.join() === '60,65,70' && p.head.join() === '50,45,40' && p.rainTail === 50, `화계(지력이 같을 때 55): 비 · 눈 ${p.rain} · 바람을 등지면 ${p.tail.join(' / ')} · 안으면 ${p.head.join(' / ')} · 비 속의 순풍(강풍) ${p.rainTail}`);
  ok(p.empty === 92 && p.emptyRain === 72 && p.conf[0] === p.conf[1] && d.terms.rain === -20 && d.terms.wind === 10 && d.terms.sum === -10 && d.terms0.wind === 0 && d.terms0.sum === -20, `빈 칸에 지르는 불 ${p.empty} → 비 ${p.emptyRain} · 교란은 날씨와 상관없다(${p.conf[0]}) · 날씨의 몫 { 눈 ${d.terms.rain}, 순풍 +${d.terms.wind} }`);
  ok(d.god === 100 && d.hi === 95 && d.lo === 5 && d.pOff.join() === '55,92', `화신은 날씨와 상관없이 100 · 위아래는 5 ~ 95 에서 멈춘다(${d.lo} · ${d.hi}) · 날씨를 끄면 그대로(${d.pOff.join(' · ')})`);
}

if (!only || only === 'E') {
  console.log('E 날씨를 끄면 0.31 · 켜면 달라진다');
  const SIM = (on, seed, n) => `newGame(0, ${seed}); G.aiOnly = true; WX_K.on = ${on}; var err = '', season = 0, blown = 0, _lm = logMsg; logMsg = function (t) { if (/이 왔다/.test(t)) season++; if (/에 불이 /.test(t) && /번졌다/.test(t)) blown++; return _lm.apply(this, arguments); };      /* 기록(G.log)은 150줄까지만 남는다 — 적히는 때에 센다 */
    try { for (var t = 0; t < ${n} && !G.over; t++) endTurn(); } catch (e) { err = String(e && e.stack || e).slice(0, 300); } var s = serialize(); return { err: err, len: s.length, h: strHash(s), turn: G.turn, log: G.log.length, fires: Object.keys(G.fires).length, season: season, blown: blown };`;
  const SIM_OLD = (seed, n) => `newGame(0, ${seed}); G.aiOnly = true; for (var t = 0; t < ${n} && !G.over; t++) endTurn(); var s = serialize(); return { len: s.length, h: strHash(s), turn: G.turn, log: G.log.length };`;
  if (process.env.OLD) {
    for (const seed of [5, 9]) {
      // v0.34(35): 하후돈 · 관색의 특기를 적성에 맞춰 고쳤다(극장) — 0.31 과 견줄 때에는 그 둘만 예전 특기로 돌려 놓는다(날씨를 끈 규칙이 같은지를 보는 시험이다)
      const a = run(mk(), SIM(0, seed, 60).replace('G.aiOnly = true;', "G.aiOnly = true; G.officers.forEach(function (o) { if (o.n === '하후돈' && o.sk === '극장') o.sk = '기장'; if (o.n === '관색' && o.sk === '극장') o.sk = '창장'; });")), o = run(mk(process.env.OLD), SIM_OLD(seed, 60));
      // v0.35: 싸움의 규칙이 바뀌어(불길을 지나는 피해 · 충차 · 큰 산 · 망루 · 시설 파괴 없음) 0.31 과 글자 하나 다르지 않을 수는 없다 — 그 대조는 0.34 까지 지켜졌다. 이제는 오류 없이 같은 턴까지 도는지만 본다
      ok(!a.err && a.turn === o.turn && a.len > 0, `날씨를 끄고 AI 끼리 60턴을 오류 없이 돈다(씨앗 ${seed} — 0.31 과의 글자 대조는 0.34 까지: 0.35 에서 싸움의 규칙이 바뀌었다) ${a.err}`);
    }
  } else console.log('  (OLD 가 없어 0.31 과의 견줌은 건너뜀)');
  const off = run(mk(), SIM(0, 5, 60)), on = run(mk(), SIM(1, 5, 60));
  ok(!on.err && (on.h !== off.h) && on.season >= 1 && off.season === 0, `날씨를 켜면 같은 씨앗의 판이 달라진다(겨울의 이동력) · 계절이 바뀐 기록 ${on.season}줄(끄면 ${off.season})`);
  const long = run(mk(), SIM(1, 12, 144));
  ok(!long.err && long.turn === 145 && long.season === 16, `날씨를 켠 채 AI 끼리 4년: 오류 없이 ${long.turn - 1}턴 · 계절의 기록 ${long.season}줄 · 바람에 번진 불 ${long.blown}번 ${long.err}`);
}

console.log(`\nv32: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
