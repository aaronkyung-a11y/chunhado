// v0.38 — 규칙 시험.   node tests/v38.js      (SRC=<소스 폴더> 로 다른 곳의 소스를 볼 수 있다)
//   A 시설 올리기의 값과 조건(53)   B AI 의 올리기   C 길목(towerChoke)   D AI 의 군자금   E 성 앞의 진   F 들판의 망루 · 진   G 걷기   H 알림   I AI 끼리 5년   J 가족의 나이(명부)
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
  var B0 = facCities(ME)[0]; G.factions[ME].ap = 900; G.factions[FOE].ap = 900;
  function fac(b, t, lv, at) { var p = at !== undefined ? b.plots[at] : (b.plots.filter(function (x) { return !x.fac; })[0] || b.plots[b.plots.length - 1]); p.fac = { t: t, lv: lv || 1, done: true, hp: FAC_HP }; return b.plots.indexOf(p); }
  function idle(b) { return idleOfficers(b).filter(function (o) { return !isLord(o); }); }
  function field(n) { for (var r = 20; r < H - 20; r++) for (var c = 20; c < W - 20; c++) { var good = true; for (var dr = -n; dr <= n && good; dr++) for (var dc = -n; dc <= n && good; dc++) { var k = K(c + dc, r + dr); if (terr(c + dc, r + dr) !== 'p' || ZONE[k] >= 0 || BAT[k] !== undefined || PAT[k] || UAT[k] || RDB[k]) good = false; } if (good) return [c, r]; } return null; }
  var _used = {};
  function mkU(f, type, c, r, troops, gold) {
    var b = facBases(f)[0], o = G.officers.filter(function (x) { return x.f === f && x.st === 'active' && x.unit === null && !isLord(x) && !_used[x.id]; })[0]; _used[o.id] = 1;
    var u = { id: G.nextUnit++, f: f, c: c, r: r, type: type, off: [o.id], troops: troops || 5000, max: troops || 5000, morale: 80, food: 5000, gold: gold || 0, cargo: null, status: null, stT: 0, done: false, moved: false, mp: 0, home: b.id, ox: -1, oy: -1, omp: 0, born: -9, ai: null, dest: -1 };
    o.unit = u.id; u.mp = uMaxMp(u); addUnit(u); return u;
  }
  function works(f, t) { return worksOf(f, t).length; }
`;

// v0.39(61): 레벨 올리기의 값은 0.37 의 것으로 돌아갔다("지나치게 어렵다. 이전으로 돌려라") — 지금의 값은 tests/v39.js 가 본다.
//   A · B 는 0.38 의 값을 넣어, 갈래마다의 값 · 정치 조건을 주는 틀(UP_K · upCost · upBuild · upPol)이 살아 있는지를 본다
const K38 = `
  UP_K = { cost: { def: [0, 1500, 4000], market: [0, 3000, 8000], farm: [0, 3000, 8000] }, build: { def: [0, 1000, 2000], market: [0, 2000, 4000], farm: [0, 2000, 4000] }, pol: { def: [0, 0, 0], market: [0, 70, 85], farm: [0, 70, 85] }, aiKeep: 5000 };
`;
console.log('A 시설 올리기의 값과 조건(53 — 0.38 의 값을 넣어 틀을 본다)');
{
  const a = run(mk(), PRE + K38 + `
    var out = { K: UP_K, old: [typeof UP_COST, typeof UP_BUILD] }; B0.plots.forEach(function (p) { p.fac = null; });
    var m = fac(B0, 'market', 1, 0), fa = fac(B0, 'farm', 1, 1), bk = fac(B0, 'barracks', 1, 2), ws = fac(B0, 'workshop', 1, 3);
    out.cost = [upCost('market', 1), upCost('market', 2), upCost('farm', 1), upCost('farm', 2), upCost('barracks', 1), upCost('barracks', 2), upCost('smithy', 1), upCost('stable', 2)];
    out.build = [upBuild('market', 1), upBuild('market', 2), upBuild('farm', 1), upBuild('barracks', 1), upBuild('barracks', 2)];
    out.pol = [upPol('market', 1), upPol('market', 2), upPol('farm', 1), upPol('farm', 2), upPol('barracks', 1), upPol('barracks', 2)];
    var os = idle(B0); os.forEach(function (o, i) { o.pol = 50 + i; }); var lord = off(G.factions[ME].lord); lord.pol = 40;
    B0.gold = 2999; out.poor = upgradeErr(B0, m); B0.gold = 50000;
    out.nofit = upgradeErr(B0, m); out.bkOk = upgradeErr(B0, bk); out.nolv = upgradeErr(B0, ws);
    os[0].pol = 69; out.p69 = upgradeErr(B0, m); os[0].pol = 70; out.p70 = upgradeErr(B0, m);
    var g0 = B0.gold, r1 = cmdUpgrade(B0, m, [os[1].id]); out.low = [r1.ok, r1.msg, B0.gold === g0];                  // 정치가 모자란 사람만으로는 못 맡는다
    var r2 = cmdUpgrade(B0, m, [os[1].id, os[0].id]); out.mix = [r2.ok, g0 - B0.gold, r2.lv, r2.turns, B0.plots[m].fac.up.need, B0.plots[m].fac.up.rate, !!os[0].job, !!os[1].job];      // 한 사람이 되면 된다
    var t = 0; while (B0.plots[m].fac.up && t < 80) { phaseStart(ME); t++; } out.done = [t, B0.plots[m].fac.lv, os[0].job === null];
    os.forEach(function (o) { o.acted = false; }); os[0].pol = 84; out.p84 = upgradeErr(B0, m); os[0].pol = 85; out.p85 = upgradeErr(B0, m);
    var g1 = B0.gold, r3 = cmdUpgrade(B0, m, [os[0].id]); out.lv3 = [r3.ok, g1 - B0.gold, B0.plots[m].fac.up.need, r3.turns];
    os.forEach(function (o) { o.acted = false; o.job = null; }); os[2].pol = 30; var g2 = B0.gold, r4 = cmdUpgrade(B0, bk, [os[2].id]); out.bk = [r4.ok, g2 - B0.gold, B0.plots[bk].fac.up.need];      // 병영: 정치를 따지지 않는다
    B0.plots[bk].fac.up = null; B0.plots[bk].fac.lv = 2; os[2].acted = false; os[2].job = null; var g3 = B0.gold, r5 = cmdUpgrade(B0, bk, [os[2].id]); out.bk3 = [r5.ok, g3 - B0.gold, B0.plots[bk].fac.up.need];
    // 0.37 에서 올리던 중인 시설(need 500)은 그대로 끝난다
    B0.plots[fa].fac.up = { prog: 400, need: 500, rate: 100, by: [], t0: G.turn - 3 }; phaseStart(ME); out.oldUp = [B0.plots[fa].fac.lv, !B0.plots[fa].fac.up];
    return out;`);
  ok(a.old[0] === 'undefined' && a.old[1] === 'undefined', '옛 표(UP_COST · UP_BUILD)는 없다 — 모두 UP_K 를 본다');
  ok(JSON.stringify(a.cost) === '[3000,8000,3000,8000,1500,4000,1500,4000]', `금: 시장 · 농장 3,000 / 8,000 · 그 밖 1,500 / 4,000 (0.37: 400 / 800) ${a.cost}`);
  ok(JSON.stringify(a.build) === '[2000,4000,2000,1000,2000]', `공사량: 시장 · 농장 2,000 / 4,000 · 그 밖 1,000 / 2,000 (0.37: 500 / 800) ${a.build}`);
  ok(JSON.stringify(a.pol) === '[70,85,70,85,0,0]', `정치: 시장 · 농장 70 / 85 · 그 밖은 따지지 않는다 ${a.pol}`);
  ok(/금이 부족합니다 \(3,000 필요\)/.test(a.poor), `금이 모자라면 — "${a.poor}"`);
  ok(/정치 70 이상인 쉬는 무장/.test(a.nofit) && a.bkOk === '' && /레벨이 없습니다/.test(a.nolv), `정치 70 이 되는 쉬는 무장이 없으면 시장은 못 올린다 — "${a.nofit}" (병영은 된다)`);
  ok(/정치 70/.test(a.p69) && a.p70 === '', '정치 69 는 안 되고 70 은 된다');
  ok(a.low[0] === false && /정치 70 이상인 무장이 한 사람은/.test(a.low[1]) && a.low[2], `정치가 모자란 사람만 고르면 — "${a.low[1]}" (금은 그대로)`);
  ok(a.mix[0] && a.mix[1] === 3000 && a.mix[2] === 2 && a.mix[4] === 2000 && a.mix[6] && a.mix[7], `한 사람만 되면 된다: 금 3,000 · 공사량 2,000 · 약 ${a.mix[3] * 10}일(빠르기 ${a.mix[5]}) · 둘 다 묶인다`);
  ok(a.done[1] === 2 && a.done[2] && a.done[0] === a.mix[3] && a.done[0] >= 12, `${a.done[0]}턴(${a.done[0] * 10}일) 뒤 Lv2 — 0.37 에서는 같은 두 사람이 ${Math.ceil(500 / a.mix[5])}턴`);
  ok(/정치 85/.test(a.p84) && a.p85 === '', 'Lv3 은 정치 85 — 84 는 안 된다');
  ok(a.lv3[0] && a.lv3[1] === 8000 && a.lv3[2] === 4000, `Lv2 → Lv3: 금 8,000 · 공사량 4,000 · 약 ${a.lv3[3] * 10}일(한 사람)`);
  ok(a.bk[0] && a.bk[1] === 1500 && a.bk[2] === 1000 && a.bk3[0] && a.bk3[1] === 4000 && a.bk3[2] === 2000, '병영: 정치 30 인 사람도 맡는다 — 금 1,500 / 4,000 · 공사량 1,000 / 2,000');
  ok(a.oldUp[0] === 2 && a.oldUp[1], '0.37 에서 올리던 시설(공사량 500)은 그 값대로 끝난다');
}

console.log('B AI 의 올리기(0.38 의 값을 넣어)');
{
  const b = run(mk(), PRE + K38 + `
    var out = {}, eb = facCities(FOE)[0], n = eb.plots.length;
    function reset(gold, pol) { eb.plots.forEach(function (p, i) { p.fac = { t: i === 0 ? 'barracks' : (i % 2 ? 'farm' : 'market'), lv: 1, done: true, hp: FAC_HP }; }); eb.gold = gold; eb.order = 90; eb.troops = draftCap(eb); G.factions[FOE].ap = 900;
      baseOfficers(eb).forEach(function (o) { o.acted = false; o.job = null; o.pol = pol; }); }
    function ups() { return eb.plots.filter(function (p) { return p.fac && p.fac.up; }).map(function (p) { return p.fac.t; }); }
    reset(3000 + UP_K.aiKeep - 1, 90); aiInternal(FOE); out.short = ups();                    // 시장 값 + 남길 금에 1 모자란다 → 병영(1,500)은 된다
    reset(1500 + UP_K.aiKeep - 1, 90); aiInternal(FOE); out.none = ups();
    reset(3000 + UP_K.aiKeep, 90); aiInternal(FOE); out.rich = ups(); out.who = eb.plots.filter(function (p) { return p.fac.up; }).map(function (p) { return off(p.fac.up.by[0]).pol; });
    reset(30000, 60); aiInternal(FOE); out.nopol = ups();                                       // 정치가 되는 사람이 없다 → 병영만
    reset(30000, 90); eb.plots[1].fac = null; aiInternal(FOE); out.hole = !!eb.plots[1].fac;       // 빈 부지가 있으면 먼저 짓는다(0.36 부터 그대로)
    out.keep = UP_K.aiKeep;
    return out;`);
  ok(JSON.stringify(b.short) === '["barracks"]' && b.none.length === 0, `AI 는 값을 치르고도 금 ${b.keep} 이 남을 때만 올린다(시장 값에 못 미치면 병영, 그것도 안 되면 그만둔다) ${JSON.stringify(b.short)} ${JSON.stringify(b.none)}`);
  ok(b.rich.length === 1 && (b.rich[0] === 'market' || b.rich[0] === 'farm') && b.who[0] >= 70, `금이 되면 시장 · 농장부터 한 채, 정치 70 이 넘는 사람에게 [${b.rich}] 정치 ${b.who}`);
  ok(JSON.stringify(b.nopol) === '["barracks"]', `정치가 되는 사람이 없으면 시장 · 농장은 올리지 못한다 ${JSON.stringify(b.nopol)}`);
  ok(b.hole, '빈 부지가 있으면 먼저 거기에 짓는다');
}

console.log('C 길목(towerChoke)');
{
  const c = run(mk(), PRE + `
    var out = { open: 0, choke: 0, bad: [], two: [0, 0] }, F0 = field(3); out.plain = towerChoke(F0[0], F0[1]);
    function pass(q) { var t = terr(q[0], q[1]); return t !== 'm' && t !== 's' && t !== 'x'; }
    for (var r = 2; r < H - 2; r++) for (var cc = 2; cc < W - 2; cc++) { if (!pass([cc, r])) continue;
      var ns = nbrs(cc, r).filter(pass), ch = towerChoke(cc, r);
      // 다른 길로 세어 본다: 둘레의 다닐 수 있는 칸에서 이웃끼리만 건너 모두 닿는가
      var comp = 0, seen = {}; ns.forEach(function (s, i) { if (seen[i]) return; comp++; var st = [i]; seen[i] = 1; while (st.length) { var a = ns[st.pop()]; ns.forEach(function (t2, j) { if (!seen[j] && hdist(a[0], a[1], t2[0], t2[1]) === 1) { seen[j] = 1; st.push(j); } }); } });
      var want = ns.length === 0 ? true : comp > 1; if (want !== ch) out.bad.push([cc, r]);
      if (ch) out.choke++; else out.open++;
      if (ns.length === 2) { if (hdist(ns[0][0], ns[0][1], ns[1][0], ns[1][1]) === 1) out.two[0] += ch ? 0 : 1; else out.two[1] += ch ? 1 : 0; } }
    // 망루가 선 칸은 막힌 칸으로 센다
    var nb = nbrs(F0[0], F0[1]); workAdd('tower', FOE, nb[0][0], nb[0][1]); workAdd('tower', FOE, nb[3][0], nb[3][1]); out.withTowers = [towerChoke(F0[0], F0[1]), hdist(nb[0][0], nb[0][1], nb[3][0], nb[3][1])];
    return out;`);
  ok(c.plain === false, '넓은 평지의 칸은 길목이 아니다');
  ok(c.bad.length === 0 && c.choke > 50 && c.open > 1000, `온 지도의 땅 ${c.open + c.choke}칸: 길목 ${c.choke}칸 — 따로 센 것과 모두 같다(어긋난 칸 ${c.bad.length})`);
  ok(c.two[0] > 0 && c.two[1] > 0, `둘레에 다닐 칸이 둘뿐일 때: 둘이 붙어 있으면 길목이 아니고(${c.two[0]}칸) 떨어져 있으면 길목(${c.two[1]}칸)`);
  ok(c.withTowers[0] === true && c.withTowers[1] > 1, '맞은편 두 칸에 망루가 서면 그 사이 칸은 길목이 된다');
}

console.log('D AI 의 군자금');
{
  const d = run(mk(), PRE + `
    var out = { K: AI_WAR.gold }, eb = facCities(FOE)[0]; eb.troops = 30000; eb.food = 90000; eb.w.spear = 30000; eb.w.halberd = 30000; eb.w.bow = 30000;
    function dep(gold, mode, scope) { eb.gold = gold; var os = idleOfficers(eb).filter(function (o) { return !isLord(o); }); var g0 = eb.gold; if (scope) AISCOPE = { id: 1, lead: -1 };
      var u = null; try { u = aiDeploy(eb, os[0], [], 3000, 9, { mode: mode, target: B0.id, home: eb.id }, B0, 'spear'); } catch (e) { out.err = String(e); } AISCOPE = null;
      var r = u ? [u.gold, g0 - eb.gold] : null; if (u) { cmdEnterForTest(u, eb); } return r; }
    function cmdEnterForTest(u, b) { b.troops += u.troops; b.food += u.food; b.gold += u.gold; u.off.forEach(function (id) { var o = off(id); o.unit = null; o.acted = false; }); removeUnit(u); }
    out.rich = dep(5000, 'attack'); out.mid = dep(1400, 'attack'); out.edge = dep(1299, 'attack'); out.poor = dep(900, 'attack');
    out.def = dep(5000, 'defend'); out.gar = dep(5000, 'garrison');
    return out;`);
  ok(d.rich && d.rich[0] === 700 && d.rich[1] === 700, `금이 넉넉한 성(5,000)에서 싸우러 나가면 군자금 700(진 + 망루)을 싣는다 ${JSON.stringify(d.rich)}`);
  ok(d.mid && d.mid[0] === 300 && d.edge && d.edge[0] === 0 && d.poor && d.poor[0] === 0, `금 1,400 이면 300(진), 1,299 · 900 이면 싣지 않는다 — 싣고도 1,000 은 남긴다 ${JSON.stringify([d.mid, d.edge, d.poor])}`);
  ok(d.def && d.def[0] === 700 && d.gar && d.gar[0] === 0, `지키러 나가는 부대도 싣고, 주둔하러 옮기는 부대는 싣지 않는다 ${JSON.stringify([d.def, d.gar])}`);
}

console.log('E 성 앞의 진');
{
  const e = run(mk(), PRE + `
    var out = {}; B0.troops = 6000; B0.dur = B0.maxDur; B0.order = 90;
    function spot() { return nbrs(B0.c, B0.r).filter(function (n) { var k = K(n[0], n[1]), t = terr(n[0], n[1]); return !UAT[k] && BAT[k] === undefined && !PAT[k] && !WAT[k] && t !== 'm' && t !== 's' && t !== 'x' && t !== 'w'; })[0]; }
    function siege(gold, p, fix) { G.works = []; reindex(); var s = spot(), u = mkU(FOE, 'spear', s[0], s[1], 6000, gold); u.ai = { mode: 'attack', target: B0.id }; AI_WAR.campP = p; B0.troops = 6000; B0.dur = B0.maxDur; if (fix) fix(u);
      var d0 = B0.dur, t0 = B0.troops; aiUnitAct(u); var r = { camp: works(FOE, 'camp'), at: G.works[0] ? [G.works[0].c === u.c && G.works[0].r === u.r, G.works[0].f === FOE] : null, gold: u.gold, done: u.done, hit: B0.dur < d0 || B0.troops < t0, flag: u.ai.camp || 0 };
      u.done = false; d0 = B0.dur; t0 = B0.troops; aiUnitAct(u); r.next = { camp: works(FOE, 'camp'), hit: B0.dur < d0 || B0.troops < t0, gold: u.gold, alive: !!UMAP[u.id] };
      if (UMAP[u.id]) { u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); } return r; }
    out.a = siege(700, 100);                                           // 진을 친다 → 다음 턴에 친다
    out.b = siege(700, 0);                                             // 주사위가 아니라고 하면 바로 친다(그 뒤로도 치지 않는다)
    out.c = siege(200, 100);                                           // 금이 모자란다
    out.d = siege(700, 100, function (u) { B0.dur = Math.floor(B0.maxDur * 0.3); });      // 곧 떨어질 성
    out.e = siege(700, 100, function (u) { B0.troops = 500; });                            // 수비가 거의 없는 성
    out.f = siege(700, 100, function (u) { u.corps = 1; });                                // 군단의 부대
    var s2 = spot(), u2 = mkU(FOE, 'spear', s2[0], s2[1], 6000, 700); u2.ai = { mode: 'attack', target: B0.id }; workAdd('camp', FOE, u2.c, u2.r); out.g = [aiCampSiege(u2, B0), u2.gold];      // 이미 제 진 안
    out.def = [WAR_K.campDef, WAR_K.campMorale];
    return out;`);
  ok(e.a.camp === 1 && e.a.at && e.a.at[0] && e.a.at[1] && e.a.gold === 400 && e.a.done && !e.a.hit && e.a.flag === 1, `성 앞에 이르면 먼저 진을 친다(금 −300 · 그 턴은 치지 않는다) ${JSON.stringify(e.a)}`);
  ok(e.a.next.camp === 1 && e.a.next.hit && e.a.next.gold === 400, '다음 턴에는 성을 친다 — 진은 한 번만');
  ok(e.b.camp === 0 && e.b.hit && e.b.flag === 1 && e.b.next.camp === 0 && e.b.next.hit, '치지 않기로 정해지면(확률) 바로 성을 치고, 그 출진에서는 다시 따지지 않는다');
  ok(e.c.camp === 0 && e.c.hit, '금이 300 에 못 미치면 치지 않는다');
  ok(e.d.camp === 0 && e.d.hit && e.e.camp === 0, `곧 떨어질 성(내구 30%)이나 수비가 800 에 못 미치는 성 앞에서는 치지 않는다`);
  ok(e.f.camp === 0, '내 군단의 부대는 진을 치지 않는다');
  ok(e.g[0] === false && e.g[1] === 700, '이미 제 진 안에 있으면 또 치지 않는다');
}

console.log('F 들판의 망루 · 진');
{
  const f = run(mk(), PRE + `
    var out = {}, F0 = field(5); AI_WAR.towerP = 100; AI_WAR.campP = 100;
    function clear() { G.units.slice().forEach(function (u) { if (hdist(u.c, u.r, F0[0], F0[1]) <= 9) { u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); } }); G.works = []; reindex(); _used = {}; }
    function go(gold, mode, dist, fix) { clear(); var u = mkU(FOE, 'spear', F0[0], F0[1], 5000, gold), x = dist ? mkU(ME, 'spear', F0[0] + dist, F0[1], 5000) : null; u.ai = { mode: mode, home: facBases(FOE)[0].id }; if (fix) fix(u);
      var r = aiFieldWork(u, mode), tw = worksOf(FOE, 'tower')[0], cp = worksOf(FOE, 'camp')[0];
      return { r: r, tower: tw ? [hdist(tw.c, tw.r, u.c, u.r), x ? hdist(tw.c, tw.r, x.c, x.r) < hdist(u.c, u.r, x.c, x.r) : null, tw.hp] : null, camp: cp ? [cp.c === u.c && cp.r === u.r] : null, gold: u.gold, done: u.done }; }
    out.a = go(700, 'attack', 3);                                      // 적이 3칸: 망루
    out.b = go(700, 'attack', 5);                                      // 적이 5칸(towerNear 4 밖): 아무것도
    out.c = go(700, 'attack', 0);                                      // 적이 없다
    out.d = go(700, 'return', 3);                                      // 돌아가는 부대
    out.e = go(300, 'attack', 3);                                      // 금 300: 망루는 못 세운다(공격하러 가는 부대는 진도 치지 않는다)
    out.f = go(300, 'defend', 2);                                      // 지키는 부대 · 적이 2칸 · 금 300: 진
    out.g = go(300, 'defend', 3);                                      // 적이 3칸이면 진은 아직
    out.h = go(700, 'defend', 2);                                      // 금이 되면 망루가 먼저
    out.i = go(700, 'attack', 3, function (u) { workAdd('tower', FOE, u.c - 2, u.r); });                 // 제 망루가 2칸 안에 있다 → 또 세우지 않는다
    out.j = go(700, 'attack', 3, function (u) { for (var i = 0; i < WAR_K.towerMax; i++) workAdd('tower', FOE, 2 + i * 2, 2); });      // 이미 다섯
    out.k = go(700, 'attack', 3, function (u) { u.corps = 1; });
    out.l = go(700, 'attack', 3, function (u) { u.done = true; });
    AI_WAR.towerP = 0; out.m = go(700, 'attack', 3);                    // 확률 0
    out.K = [AI_WAR.towerNear, AI_WAR.towerGap, WAR_K.towerMax];
    return out;`);
  ok(f.a.r && f.a.tower && f.a.tower[0] === 1 && f.a.tower[1] === true && f.a.tower[2] === 600 && f.a.gold === 300 && f.a.done, `적 부대가 3칸 앞: 옆 칸(적 쪽)에 망루를 세운다(금 −400 · 행동 끝) ${JSON.stringify(f.a)}`);
  ok(!f.b.r && !f.b.tower && !f.c.r && !f.d.r && f.b.gold === 700, `적이 ${f.K[0]}칸 밖이거나 없거나, 돌아가는 부대면 세우지 않는다`);
  ok(!f.e.r && !f.e.tower && !f.e.camp, '금 300 으로는 망루를 못 세운다 — 치러 가는 부대는 들판에 진도 치지 않는다');
  ok(f.f.r && f.f.camp && f.f.camp[0] && f.f.gold === 0 && !f.g.r, '지키러 나간 부대: 적이 2칸 안에 오면 선 자리에 진을 친다(3칸이면 아직)');
  ok(f.h.r && f.h.tower && !f.h.camp && f.h.gold === 300, '금이 되면 망루가 먼저다');
  ok(!f.i.r && !f.j.r, `제 망루가 ${f.K[1]}칸 안에 있거나 이미 ${f.K[2]}개면 세우지 않는다`);
  ok(!f.k.r && !f.l.r && !f.m.r, '내 군단의 부대 · 이미 행동을 마친 부대 · 확률 0 — 세우지 않는다');
}

console.log('G 쓰지 않는 것 걷기');
{
  const g = run(mk(), PRE + `
    var out = {}, F0 = field(5); G.works = []; reindex();
    G.units.slice().forEach(function (u) { if (hdist(u.c, u.r, F0[0], F0[1]) <= 12) { u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); } });
    var cp = workAdd('camp', FOE, F0[0], F0[1]), u = mkU(FOE, 'spear', F0[0] + 1, F0[1], 3000);
    var log = []; for (var i = 0; i < 5; i++) { aiWorksTidy(FOE); log.push(works(FOE, 'camp')); } out.kept = log;                     // 제 부대가 곁에 있으면 그대로
    placeUnit(u, F0[0] + 4, F0[1]); log = []; for (i = 0; i < 4; i++) { aiWorksTidy(FOE); log.push(works(FOE, 'camp')); } out.gone = log;   // 떠나면 tidyCamp 턴 뒤
    var tw = workAdd('tower', FOE, F0[0], F0[1] + 2), farFoe = !G.bases.some(function (b) { return b.owner >= 0 && b.owner !== FOE && hdist(b.c, b.r, tw.c, tw.r) <= AI_WAR.tidyFar; }); out.far = farFoe;
    var x = mkU(ME, 'spear', F0[0] + 6, F0[1] + 2, 3000); log = []; for (i = 0; i < AI_WAR.tidyTower + 3; i++) { aiWorksTidy(FOE); log.push(works(FOE, 'tower')); } out.near = log[log.length - 1];      // 적 부대가 tidyFar 안
    x.off.forEach(function (id) { off(id).unit = null; }); removeUnit(x); log = []; for (i = 0; i < AI_WAR.tidyTower + 1; i++) { aiWorksTidy(FOE); log.push(works(FOE, 'tower')); } out.tw = [log[AI_WAR.tidyTower - 2], log[AI_WAR.tidyTower - 1]];
    // 내 것은 건드리지 않는다: 내 차례에는 걷는 일이 없다(aiPhaseStepper 만 부른다)
    var mine = workAdd('camp', ME, F0[0] - 3, F0[1]); for (i = 0; i < 6; i++) aiWorksTidy(FOE); out.mine = works(ME, 'camp');
    out.K = [AI_WAR.tidyCamp, AI_WAR.tidyTower, AI_WAR.tidyFar];
    return out;`);
  ok(g.kept.join() === '1,1,1,1,1', '제 부대가 곁(한 칸)에 있는 진은 그대로 둔다');
  ok(g.gone.join() === '1,1,0,0', `부대가 떠난 진은 ${g.K[0]}턴 뒤에 걷는다 [${g.gone}]`);
  ok(g.far && g.near === 1, `적 부대가 ${g.K[2]}칸 안에 있는 망루는 그대로 둔다`);
  ok(g.tw[0] === 1 && g.tw[1] === 0, `적이 멀어진 망루는 ${g.K[1]}턴 뒤에 걷는다`);
  ok(g.mine === 1, '다른 세력(나)의 진은 건드리지 않는다');
}

console.log('H 가까이에서 지으면 알린다');
{
  const h = run(mk(), PRE + `
    var out = {}, F0 = field(5); AI_WAR.towerP = 100; G.works = []; reindex();
    G.units.slice().forEach(function (u) { if (hdist(u.c, u.r, F0[0], F0[1]) <= 12) { u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); } });
    var u = mkU(FOE, 'spear', F0[0], F0[1], 5000, 700), x = mkU(ME, 'spear', F0[0] + 3, F0[1], 5000); u.ai = { mode: 'attack' };
    EVQ.length = 0; var n0 = G.log.length; aiFieldWork(u, 'attack'); var e = EVQ.filter(function (q) { return q.t === 'work'; })[0];
    out.ev = e ? [e.f === FOE, e.kind, typeof e.c, e.n] : null; out.log = G.log.slice(n0).map(function (l) { return l.t; });
    // 지켜보기만 하는 판(AI 끼리)에서는 알리지 않는다
    G.works = []; reindex(); u.done = false; u.gold = 700; G.aiOnly = true; EVQ.length = 0; n0 = G.log.length; aiFieldWork(u, 'attack'); out.quiet = [EVQ.filter(function (q) { return q.t === 'work'; }).length, G.log.length - n0, works(FOE, 'tower')];
    return out;`);
  ok(h.ev && h.ev[0] && h.ev[1] === 'tower' && /대$/.test(h.ev[3]) && h.log.some(l => /망루를 세움/.test(l)), `내 부대의 여섯 칸 안에서 세우면 사건(work)과 기록이 남는다 — "${h.log[0]}"`);
  ok(h.quiet[0] === 0 && h.quiet[1] === 0 && h.quiet[2] === 1, 'AI 끼리만 도는 판에서는 알리지 않는다(세우기는 한다)');
}

console.log('I AI 끼리 5년');
{
  const t0 = Date.now();
  const i = run(mk(), `
    newGame(0, 4321); G.aiOnly = true; var out = { camp: 0, tower: 0, choke: 0, maxTw: 0, maxWorks: 0, maxGold: 0, bad: [], corps: 0 };
    var _cw = cmdWar; cmdWar = function (u, k) { var sp = k === 'tower' ? towerSpot(u) : null, ch = sp ? towerChoke(sp[0], sp[1]) : false; var r = _cw(u, k); if (r.ok) { out[k] = (out[k] || 0) + 1; if (ch) out.choke++; if (u.corps) out.corps++; } return r; };
    for (var t = 0; t < 180 && !G.over; t++) { endTurn();
      var per = {}; (G.works || []).forEach(function (w) { if (w.t === 'tower') per[w.f] = (per[w.f] || 0) + 1; if (!G.factions[w.f] || !G.factions[w.f].alive) out.bad.push('dead owner ' + w.f); var tt = terr(w.c, w.r); if (tt === 'm' || tt === 's' || tt === 'x') out.bad.push('terrain'); if (w.t === 'tower' && UAT[K(w.c, w.r)]) out.bad.push('unit on tower'); });
      Object.keys(per).forEach(function (f) { out.maxTw = Math.max(out.maxTw, per[f]); }); out.maxWorks = Math.max(out.maxWorks, (G.works || []).length);
      G.units.forEach(function (u) { if (u.type !== 'trans') out.maxGold = Math.max(out.maxGold, u.gold || 0); if ((u.gold || 0) < 0) out.bad.push('neg gold'); }); }
    out.turns = t; out.alive = G.factions.filter(function (F) { return F.alive; }).length; out.left = (G.works || []).length;
    return out;`);
  console.log('   진 ' + i.camp + ' · 망루 ' + i.tower + ' (180턴) · 한때 가장 많이 남아 있던 것 ' + i.maxWorks + ' · 끝에 남은 것 ' + i.left + ' · 남은 세력 ' + i.alive + '  (' + Math.round((Date.now() - t0) / 1000) + '초)');
  ok(i.camp > 0 && i.tower > 0, `AI 끼리 5년: 진 ${i.camp}번 · 망루 ${i.tower}번을 지었다`);
  ok(i.maxTw <= 5 && i.choke === 0 && i.bad.length === 0, `망루는 세력마다 다섯을 넘지 않고(가장 많을 때 ${i.maxTw}), 길목에는 세우지 않았다 ${i.bad.slice(0, 3)}`);
  ok(i.maxWorks <= 60 && i.maxGold <= 800, `쌓이지 않는다: 지도에 한때 가장 많이 ${i.maxWorks}개 · 싸우는 부대가 실은 금은 많아야 ${i.maxGold}`);
}

console.log('J 가족의 나이(명부)');
{
  const j = run(mk(), `
    var out = { bad: [], sib: [], n: 0, fa: 0 }, by = {}; ROSTER.forEach(function (o) { by[o.n] = o; });
    function chk(par, kid, why, gap) { var p = by[par], c = by[kid]; if (!p || !c) return; out.n++; if (c.by - p.by < gap) out.bad.push(why + ' ' + par + '(' + p.by + ') → ' + kid + '(' + c.by + ')'); }
    ROSTER.forEach(function (o) { if (o.fa) { out.fa++; chk(o.fa, o.n, 'fa', 15); } });
    // 열전의 모든 문장에서 부모 · 자식을 읽는다: "X의 어머니 · 아버지" / "X의 아들 · 딸 · 장남 …" / "X와 Y의 아버지"
    ROSTER.forEach(function (o) { var bio = BIOS[o.n] || '', m, re = /([가-힣]{2,4})(?:[과와] ([가-힣]{2,4}))?의 (어머니|모친|생모|아버지|부친|아들|딸|장남|차남|삼남|맏아들|맏딸|둘째 아들|셋째 아들|넷째 아들|막내아들|양자|양아들)(?=\\.|$|이다|다\\.|로[, ]|이자|이며|으로|였다|이었다)/g;      // 그 사람이 누구의 무엇이라고 말하는 꼴만("유비의 아들을 구했다"는 아니다)
      while ((m = re.exec(bio))) { [m[1], m[2]].forEach(function (x) { if (!x || !by[x] || x === o.n) return; if (/어머니|모친|생모|아버지|부친/.test(m[3])) chk(o.n, x, m[3], 15); else chk(x, o.n, m[3], /양/.test(m[3]) ? 8 : 15); }); } });
    // 형제: "X의 형 · 동생 · 아우 · 맏형"
    ROSTER.forEach(function (o) { var bio = BIOS[o.n] || '', m, re = /([가-힣]{2,4})의 (맏형|큰형|형|동생|아우|언니|오빠|누나|여동생|남동생|누이동생)(?=[^가-힣]|으로|로|이자|이며|이다)/g;
      while ((m = re.exec(bio))) { var x = by[m[1]]; if (!x || x.n === o.n) continue; var d = o.by - x.by, older = /형|언니|오빠|누나/.test(m[2]); if (older ? d > 0 : d < 0) out.sib.push(o.n + '(' + o.by + ') — ' + m[1] + '(' + x.by + ')의 ' + m[2]); } });
    out.seven = ['서모', '노씨', '교현', '신의', '하후덕', '미부인', '오씨'].map(function (n) { return [n, by[n].by, by[n].dy, by[n].hd]; });
    out.gap = [by['서서'].by - by['서모'].by, by['장로'].by - by['노씨'].by, by['대교'].by - by['교현'].by, by['신의'].by - by['신탐'].by, by['하후상'].by - by['하후덕'].by, by['미부인'].by - by['미축'].by, by['오씨'].by - by['오의'].by];
    // 판마다: 207년 판의 서모는 신야의 재야 · 58세, 219년 뒤의 판에서는 세상을 떠난 사람
    out.sc = {}; ['207', '219', '234'].forEach(function (id) { newGame(0, 5, id); var o = G.officers.filter(function (x) { return x.n === '서모'; })[0], n2 = G.officers.filter(function (x) { return x.n === '노씨'; })[0], q = G.officers.filter(function (x) { return x.n === '교현'; })[0];
      out.sc[id] = [o.st, ageOf(o), o.by, o.dy, n2.st, q.st, G.year]; });
    // 옛 저장: 판에 적힌 옛 값을 새 값으로(수명의 해는 아직 오지 않았을 때만)
    newGame(0, 5, '207'); var a = G.officers.filter(function (x) { return x.n === '서모'; })[0], b = G.officers.filter(function (x) { return x.n === '교현'; })[0], c = G.officers.filter(function (x) { return x.n === '신의'; })[0];
    a.by = 184; a.dy = 244; b.by = 174; b.dy = 238; c.by = 183; delete G.r38; var sv = serialize(); deserialize(sv);
    a = G.officers.filter(function (x) { return x.n === '서모'; })[0]; b = G.officers.filter(function (x) { return x.n === '교현'; })[0]; c = G.officers.filter(function (x) { return x.n === '신의'; })[0];
    out.mig = [a.by, a.dy, b.by, b.dy, c.by, G.r38, G.log.filter(function (l) { return /명부의 나이를 바로잡았습니다/.test(l.t); }).map(function (l) { return l.t; })[0] || ''];
    var sv2 = serialize(); deserialize(sv2); out.again = G.log.filter(function (l) { return /명부의 나이를 바로잡았습니다/.test(l.t); }).length;
    newGame(0, 5, '207'); a = G.officers.filter(function (x) { return x.n === '서모'; })[0]; a.by = 184; a.dy = 244; G.year = 230; delete G.r38; deserialize(serialize()); a = G.officers.filter(function (x) { return x.n === '서모'; })[0]; out.late = [a.by, a.dy, a.st];
    // 노씨가 혼자 맡던 두 성(227년의 소패 · 234년의 홍농)은 다른 사람이 맡는다
    out.fill = [['227', '소패'], ['234', '홍농']].map(function (q) { newGame(0, 5, q[0]); var b = G.bases[baseByName(q[1])]; return [facName(b.owner), baseOfficers(b).map(function (o) { return o.n; })]; });
    return out;`);
  ok(JSON.stringify(j.fill) === JSON.stringify([['조예', ['하후무']], ['조예', ['조범']]]), `노씨가 혼자 맡던 227년의 소패 · 234년의 홍농에는 하후무 · 조범이 있다 ${JSON.stringify(j.fill)}`);
  ok(j.bad.length === 0 && j.n >= 100 && j.fa === 57, `부모는 자식보다 열다섯 살은 위다 — 아버지(fa) ${j.fa}쌍과 열전에서 읽은 것까지 ${j.n}쌍 ${j.bad.slice(0, 3)}`);
  ok(j.sib.length === 0, `형은 동생보다 먼저 태어났다 ${j.sib.slice(0, 3)}`);
  ok(JSON.stringify(j.seven) === JSON.stringify([['서모', 150, 210, 210], ['노씨', 140, 216, 216], ['교현', 150, 214, 214], ['신의', 185, 251, 251], ['하후덕', 180, 240, 219], ['미부인', 168, 228, 208], ['오씨', 168, 245, 245]]), `고친 일곱 사람 ${JSON.stringify(j.seven)}`);
  ok(j.gap[0] === 25 && j.gap[1] === 20 && j.gap[2] === 30 && j.gap[3] === 1 && j.gap[4] === 2 && j.gap[5] === 3 && j.gap[6] === 3, `서모는 서서보다 25살 · 노씨는 장로보다 20살 · 교현은 대교보다 30살 위 ${j.gap}`);
  ok(j.sc['207'][0] !== 'dead' && j.sc['207'][1] === 58 && j.sc['207'][2] === 150 && j.sc['207'][3] === 210, `207년 판의 서모: 58세(150년생), 210년까지 ${JSON.stringify(j.sc['207'])}`);
  ok(j.sc['219'][0] === 'dead' && j.sc['219'][4] === 'dead' && j.sc['219'][5] === 'dead' && j.sc['234'][0] === 'dead' && j.sc['207'][4] !== 'dead' && j.sc['207'][5] !== 'dead', '219년 뒤의 판에서는 서모 · 노씨 · 교현이 세상을 떠난 사람이다(207년 판에서는 살아 있다)');
  ok(j.mig[0] === 150 && j.mig[1] === 210 && j.mig[2] === 150 && j.mig[3] === 214 && j.mig[4] === 185 && j.mig[5] === 1 && /서모 150년생/.test(j.mig[6]) && j.again === 1, `옛 저장을 열면 그 판의 값도 고친다(한 번만) — "${j.mig[6]}"`);
  ok(j.late[0] === 150 && j.late[1] === 244 && j.late[2] !== 'dead', '새 수명의 해(210)가 이미 지난 판(230년)에서는 나이만 고치고 수명은 그대로 둔다(열자마자 세상을 떠나지 않게)');
}

console.log('\nv38: ' + pass + ' pass, ' + fail + ' fail');
process.exit(fail ? 1 : 0);
