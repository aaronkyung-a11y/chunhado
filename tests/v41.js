// v0.41 — 규칙 시험.   node tests/v41.js      (SRC=<소스 폴더> 로 다른 곳의 소스를 볼 수 있다 · LONG=1 이면 아홉 시대를 360턴씩, 아니면 셋을 120턴씩)
//   A 다른 시대의 세이브를 들여다봐도 지금 판이 그대로(R1)   B 병량의 셈은 하나(R3)   C 진 · 망루(67 ~ 70 · 75 · 78)   D 부장의 몫(82)   E 문관의 공적(80)
//   F 군사의 형세와 앞일(83)   G 전리품은 싸움 뒤(79)   H 죽음의 사건(91)   I AI 의 수송(R4)   J 주와 음악(88)   K 길게 돌려 어긋남이 없는가
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src');
function mk(extra) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js'].concat(extra || [])) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0;
function ok(c, msg) { if (c) { pass++; if (process.env.V) console.log('  ✓ ' + msg); } else { fail++; console.log('  ✗ ' + msg); } }
const PRE = `
  newGame(0, 11); if (G.peace) G.peace.until = 0; EVQ.length = 0; G.pacts = [];
  var ME = G.player, FOE = -1; for (var _i = 0; _i < G.factions.length; _i++) if (_i !== ME && G.factions[_i].alive && FOE < 0) FOE = _i;
  var B0 = facCities(ME)[0]; G.factions[ME].ap = 900; G.factions[FOE].ap = 900;
  function idle(b) { return idleOfficers(b).filter(function (o) { return !isLord(o); }); }
  function nbCity(b, skip) { var out = null; ADJ[b.id].forEach(function (e) { var x = G.bases[e.to]; if (!out && x.kind === 'city' && x.id !== b.id && x !== skip) out = x; }); return out; }
  function empty(b, f) { G.officers.forEach(function (o) { if (o.loc === b.id && (o.st === 'active' || o.st === 'free')) { var h = G.bases.filter(function (x) { return x.owner === o.f && x.id !== b.id; })[0]; if (h && !isLord(o)) o.loc = h.id; else if (o.f !== f) { o.st = 'free'; o.f = -1; o.loc = G.bases.filter(function (x) { return x.id !== b.id && x.kind === 'city'; })[0].id; } } }); b.owner = f; b.captives = []; delete b.gov; }
  var EO = G.officers.filter(function (o) { return o.f === FOE && o.st === 'active' && o.unit === null && !isLord(o) && !bondOf(o); });
  recruitRoll = function () { return -1; };                           // 권하면 늘 응한다
`;


// 화면 쪽 함수 하나를 떼어 규칙 문맥에서 돌린다(괄호를 세어 끝을 찾는다)
function grab(file, name) {
  const s = fs.readFileSync(path.join(root, file), 'utf8'), a = s.indexOf('function ' + name + '('); if (a < 0) throw new Error('no ' + name);
  let i = s.indexOf('{', a), d = 0; for (;; i++) { if (s[i] === '{') d++; else if (s[i] === '}') { d--; if (!d) break; } } return s.slice(a, i + 1);
}

console.log('A 다른 시대의 세이브를 들여다봐도(R1)');
{
  const c = mk(); vm.runInContext(grab('ui_panels.js', 'worldHold') + '\n' + grab('ui_panels.js', 'worldBack'), c);
  const a = run(c, `
    var ids = SCENS.map(function (s) { return s.id || s; }), sv = {}, bad = [], n = 0;
    ids.forEach(function (id) { scenarioUse(id); newGame(0, 11, id); sv[id] = serialize(); });
    ids.forEach(function (id) { scenarioUse(id); newGame(0, 11, id); var s0 = serialize(), y0 = SCENARIO.id, p0 = G.peace ? dateOfTurn(G.peace.until - 1) : '';
      ids.forEach(function (o) { if (o === id) return; n++; var w = worldHold(); try { deserialize(sv[o]); } finally { worldBack(w); } if (serialize() !== s0 || SCENARIO.id !== y0 || (G.peace ? dateOfTurn(G.peace.until - 1) : '') !== p0 || UAT !== UAT) bad.push(id + '<' + o); });
      // 깨진 세이브: 던져도 되돌아온다
      var w2 = worldHold(); try { deserialize('{"broken":'); } catch (e) { /* */ } finally { worldBack(w2); } if (serialize() !== s0 || SCENARIO.id !== y0) bad.push(id + '<broken'); });
    return { n: n, scen: ids.length, bad: bad };`);
  ok(a.scen === 9 && a.n === 72 && a.bad.length === 0, `아홉 시대 ${a.n}짝: 다른 시대의 세이브를 읽어 본 뒤에도 지금 판 · 시대 · 보호가 끝나는 날짜가 글자 하나 다르지 않다 ${a.bad.slice(0, 4)}`);
}

console.log('B 병량의 셈은 하나(R3)');
{
  const b = run(mk(), PRE + `
    var os = idle(B0), L = os[0], D = os[1], N = os[2]; [L, D, N].forEach(function (o) { o.sk = ''; }); B0.troops = 60000; B0.food = 200000; B0.gold = 9000; B0.w.spear = 60000; var out = {};
    function dep(ids, food) { var r = cmdDeploy(B0, { type: 'spear', ids: ids, troops: 4000, food: food, gold: 0 }); return r.unit; }
    function gone(u) { u.off.forEach(function (id) { off(id).unit = null; off(id).acted = false; }); removeUnit(u); }
    function eat(u) { var f = u.food; phaseStart(ME); return f - u.food; }
    var u = dep([L.id], 3000); out.none = [foodPer(u), eat(u), foodTurns(3000, u)]; gone(u);
    L.sk = '둔전'; u = dep([L.id], 3000); out.lead = [foodPer(u), eat(u), foodTurns(3000, u)]; gone(u); L.sk = '';
    D.sk = '둔전'; u = dep([L.id, D.id], 3000); out.dep = [foodPer(u), eat(u), foodTurns(3000, u)]; gone(u);
    out.pre = [foodPer({ off: [L.id, D.id] }, 4000), foodPer({ off: [L.id] }, 4000)]; out.K = FOOD_K; return out;`);
  ok(b.none[0] === 200 && b.none[1] === 200 && b.none[2] === 15, `병력 4,000: 턴마다 ${b.none[1]} — 화면의 셈과 실제로 먹은 양이 같다`);
  ok(b.lead[0] === 100 && b.lead[1] === 100 && b.dep[0] === 100 && b.dep[1] === 100, `둔전: 주장이든 부장이든 절반(${b.dep[1]}) — 화면의 셈과 같다`);
  ok(b.pre[0] === 100 && b.pre[1] === 200, '출진하기 전(부대가 아직 없을 때)에도 고른 사람으로 같은 값을 낸다');
}

console.log('C 진 · 망루(67 ~ 70 · 75 · 78)');
{
  const c = run(mk(), PRE + `
    var out = { K: WAR_K }, F0 = null, used = {}; 
    function free(c, r) { var k = K(c, r), t = terr(c, r); return c > 1 && r > 1 && c < W - 2 && r < H - 2 && 'msxw'.indexOf(t) < 0 && !UAT[k] && BAT[k] === undefined && !PAT[k] && !WAT[k]; }
    for (var cc = 8; cc < W - 8 && !F0; cc++) for (var rr = 8; rr < H - 8 && !F0; rr++) { var good = true; for (var dc = -6; dc <= 6 && good; dc++) for (var dr = -6; dr <= 6 && good; dr++) if (hdist(cc, rr, cc + dc, rr + dr) <= 5 && !free(cc + dc, rr + dr)) good = false; if (good && G.bases.every(function (b) { return hdist(cc, rr, b.c, b.r) > 8; })) F0 = [cc, rr]; }
    if (!F0) for (cc = 8; cc < W - 8 && !F0; cc++) for (rr = 8; rr < H - 8 && !F0; rr++) { good = true; for (dc = -4; dc <= 4 && good; dc++) for (dr = -4; dr <= 4 && good; dr++) if (hdist(cc, rr, cc + dc, rr + dr) <= 3 && !free(cc + dc, rr + dr)) good = false; if (good && G.bases.every(function (b) { return hdist(cc, rr, b.c, b.r) > 5; })) F0 = [cc, rr]; }
    out.F0 = F0;
    var pool = { }; function mkU(f, c, r, n, gold, sk, intel) { var o = G.officers.filter(function (x) { return x.f === f && x.st === 'active' && x.unit === null && !isLord(x) && !used[x.id]; })[0]; used[o.id] = 1; o.sk = sk || ''; if (intel) o.int = intel;
      var u = { id: G.nextU ? G.nextU++ : 90000 + Object.keys(used).length, f: f, type: 'spear', off: [o.id], troops: n, morale: 80, food: 9000, gold: gold || 0, c: c, r: r, ox: -1, oy: -1, mp: 20, done: false, moved: false, status: null, stT: 0, dest: -1, born: -9, home: facBases(f)[0].id }; o.unit = u.id; addUnit(u); return u; }
    // 짓는 날: 지력의 네 갈래 · 축성
    out.need = [['', 95], ['', 80], ['', 65], ['', 30], ['축성', 30]].map(function (x) { var u = mkU(ME, F0[0], F0[1], 3000, 900, x[0], x[1]), n = workNeed(u); u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); return n; });
    // 성에서 세 칸
    var city = B0, near = nbrs(city.c, city.r).filter(function (q) { return free(q[0], q[1]); })[0], un = mkU(ME, near[0], near[1], 3000, 900, '축성'); out.near = [warErr(un, 'camp'), warErr(un, 'tower')]; removeUnit(un); off(un.off[0]).unit = null;
    // 진: 스무 날 걸리는 공사
    var u = mkU(ME, F0[0], F0[1], 4000, 900, '', 65), r = cmdWar(u, 'camp'), w = G.works[G.works.length - 1]; out.camp = [r.ok, r.left, w.left, w.hp, workFull('camp'), !!campOf(u), u.done];
    // 떠나면 멈추고, 한 칸 안이면 나아간다
    placeUnit(u, F0[0] + 3, F0[1]); phaseStart(ME); out.away = w.left; placeUnit(u, F0[0] + 1, F0[1]); phaseStart(ME); out.near1 = w.left; EVQ.length = 0; phaseStart(ME); out.fin = [w.left === undefined, w.hp, EVQ.filter(function (e) { return e.t === 'work' && e.fin; }).length]; placeUnit(u, F0[0], F0[1]); out.inn = !!campOf(u);
    // 남은 들어서지 못한다 · 빈 진을 쳐서 부순다 · 안에 부대가 있으면 그 부대를 친다
    var e = mkU(FOE, F0[0] + 1, F0[1], 9000, 0, '', 50); out.shut = [moveCost(e, F0[0], F0[1]), attackTargets(e).filter(function (t) { return t.kind === 'work'; }).length];
    placeUnit(u, F0[0] - 2, F0[1]); var tg = attackTargets(e).filter(function (t) { return t.kind === 'work'; }); out.empty = [tg.length, workShut(K(F0[0], F0[1]), FOE), workShut(K(F0[0], F0[1]), ME)];
    var h0 = w.hp, n = 0; while (G.works.indexOf(w) >= 0 && n < 20) { e.done = false; unitAttack(e, { kind: 'work', w: w, c: w.c, r: w.r }); n++; } out.broke = [n, h0, G.works.indexOf(w), !!WAT[K(F0[0], F0[1])]];
    // 망루: 사거리 안의 적을 모두 · 개수의 한도 없음 · 제 망루끼리 네 칸
    var t = workAdd('tower', ME, F0[0], F0[1]), e2 = mkU(FOE, F0[0], F0[1] + 2, 5000, 0, '', 50), e3 = mkU(FOE, F0[0] - 1, F0[1] + 1, 5000, 0, '', 50), a0 = [e.troops, e2.troops, e3.troops], u0 = u.troops; EVQ.length = 0; towersFire(ME); var ev1 = EVQ.filter(function (x) { return x.t === 'tower'; });
    out.all = [a0[0] - e.troops, a0[1] - e2.troops, a0[2] - e3.troops, u0 - u.troops, ev1.length, ev1[0] ? ev1[0].hits.length : 0];
    t.left = 2; a0 = e2.troops; towersFire(ME); out.siteNoFire = a0 - e2.troops; delete t.left;
    var u5 = mkU(ME, F0[0], F0[1] - 1, 3000, 900, '축성'); out.gap = warErr(u5, 'tower'); for (var q = 0; q < 9; q++) workAdd('tower', ME, 3 + q * 2, 3); out.many = worksOf(ME, 'tower').length;
    // 허물기 · 남의 것은 못 허문다
    var fw = workAdd('camp', FOE, F0[0] + 2, F0[1] + 1); out.drop = [cmdWorkDrop(t.id).ok, G.works.indexOf(t), cmdWorkDrop(fw.id).ok];
    // 저장
    var ws = workAdd('tower', FOE, F0[0] + 2, F0[1] - 2, 2), s = serialize(); deserialize(s); var w9 = G.works.filter(function (x) { return x.id === ws.id; })[0]; out.save = [w9 && w9.left, w9 && w9.hp];
    // 세력이 무너지면 그 자리에서
    var nf = worksOf(FOE).length; facSurrender(FOE, ME); out.fall = [nf, worksOf(FOE).length, G.factions[FOE].alive];
    return out;`);
  const K = c.K;
  ok(c.need.join() === '0,1,2,3,0', `짓는 날: 지력 95 · 80 · 65 · 30 → ${c.need.slice(0, 4).map(x => x * 10 + '일').join(' · ')}, 축성이면 바로`);
  ok(/너무 가깝/.test(c.near[0]) && c.near[1] !== '', `성 바로 앞에는 못 짓는다 — "${c.near[0]}" / "${c.near[1]}"`);
  ok(c.camp[0] && c.camp[1] === 2 && c.camp[2] === 2 && c.camp[3] === Math.round(K.campHp * K.siteHp) && !c.camp[5] && c.camp[6], `공사장: 내구 ${c.camp[3]}/${c.camp[4]} · 짓는 중에는 진이 아니다`);
  ok(c.away === 2 && c.near1 === 1 && c.fin[0] && c.fin[1] === K.campHp && c.fin[2] === 1 && c.inn, '부대가 떠나면 멈추고, 한 칸 안에 있는 턴마다 하루치 나아가 완성된다(내구가 차고 알림이 한 번)');
  ok(c.shut[0] === 99 && c.empty[1] === true && c.empty[2] === false, '남의 진에는 들어설 수 없다(제 편은 드나든다)');
  ok(c.empty[0] === 1 && c.broke[0] >= 1 && c.broke[2] === -1 && c.broke[3] === false, `빈 진을 ${c.broke[0]}번 쳐서 부순다(내구 ${c.broke[1]})`);
  ok(c.all.slice(0, 3).every(x => x >= K.towerDmg[0] && x <= K.towerDmg[1]) && c.all[3] === 0 && c.all[4] === 1 && c.all[5] === 3, `망루 하나가 사거리 안의 적 셋을 한꺼번에 쏜다(−${c.all.slice(0, 3).join(' · −')}) — 우리 부대는 맞지 않는다`);
  ok(c.siteNoFire === 0, '짓는 중인 망루는 쏘지 않는다');
  ok(/망루끼리/.test(c.gap) && c.many === 10, `망루끼리의 거리 — "${c.gap}" · 개수의 한도는 없다(${c.many}개)`);
  ok(c.drop[0] && c.drop[1] === -1 && !c.drop[2], '내 것은 허물 수 있고 남의 것은 못 허문다');
  ok(c.save[0] === 2 && c.save[1] === Math.round(K.towerHp * K.siteHp), '저장하고 열어도 남은 날과 내구가 그대로다');
  ok(c.fall[0] >= 2 && c.fall[1] === 0 && !c.fall[2], `세력이 무너지면 그 진 · 망루 ${c.fall[0]}개가 그 자리에서 사라진다`);
}

console.log('D 부장의 몫(82)');
{
  const d = run(mk(), PRE + `
    var os = idle(B0).slice(0, 3); os.forEach(function (o) { o.sk = ''; o.apt = 'BBBBB'; }); os[0].war = 90; os[1].war = 98; os[2].war = 40; os[0].ldr = 70; os[1].ldr = 60; os[2].ldr = 92; os[0].int = 40; os[1].int = 50; os[2].int = 88;
    function U(ids) { return { f: ME, type: 'spear', off: ids, troops: 4000, morale: 100, c: B0.c, r: B0.r }; }
    var one = U([os[0].id]), all = U(os.map(function (o) { return o.id; })); return { one: [uAtk(one), uDef(one), uInt(one)], all: [uAtk(all), uDef(all), uInt(all)], K: DEPUTY_K };`);
  const want = [(90 * .5 + 98 * .5) / 90, (70 * .5 + 92 * .5) / 70];
  ok(d.K === 0.5 && Math.abs(d.all[0] / d.one[0] - want[0]) < 1e-6 && Math.abs(d.all[1] / d.one[1] - want[1]) < 1e-6 && d.all[2] === 88, `부장의 몫 0.5: 공격 ×${(d.all[0] / d.one[0]).toFixed(3)} · 방어 ×${(d.all[1] / d.one[1]).toFixed(3)} · 지력은 가장 높은 88`);
}

console.log('E 문관의 공적(80)');
{
  const e = run(mk(), PRE + `
    var out = { K: MERIT_K }, os = idle(B0), m = os.filter(function (o) { return trackOf(o) === 'm'; })[0], c = os.filter(function (o) { return trackOf(o) === 'c'; })[0], m0 = m.merit, c0 = c.merit; markActed([m, c], 20); out.act = [m.merit - m0, c.merit - c0];
    // 공사에 묶여 있는 턴마다
    B0.gold = 9000; var c2 = os.filter(function (o) { return o !== m && o !== c; })[0], pi = 0; for (pi = 0; pi < B0.plots.length; pi++) if (!B0.plots[pi].fac && !UAT[K(B0.plots[pi].c, B0.plots[pi].r)]) break; var r = cmdDevelop(B0, pi, 'market', [c2.id]), a = c2.merit, n = 0, bound = 0; out.ok = r.ok; while (jobOf(c2) && n < 20) { bound++; phaseStart(ME); n++; } out.job = [bound, c2.merit - a];
    // 달마다: 태수 · 군사
    var city = facCities(ME)[0], A = facAdv(ME), gv = facCities(FOE).filter(function (b) { var g = baseGov(b); return g && !isLord(g); })[0], g = gv ? baseGov(gv) : null, a0 = A ? A.merit : 0, g0 = g ? g.merit : 0, same = g && facAdv(FOE) === g; meritMonth(); out.month = [A ? A.merit - a0 : -1, A && baseGov(facBases(ME)[0]) === A, g ? g.merit - g0 : -1, same]; return out;`);
  ok(e.act[0] === 20 && e.act[1] === Math.round(20 * e.K.civ), `같은 명령에 무관 +${e.act[0]} · 문관 +${e.act[1]}`);
  ok(e.ok && e.job[0] >= 1 && e.job[1] === e.job[0] * e.K.job, `공사에 묶인 ${e.job[0]}턴 동안 +${e.job[1]}`);
  ok(e.month[0] >= e.K.adv, `달마다 군사 +${e.month[0]}` + (e.month[2] >= 0 ? ` · 태수 +${e.month[2]}` : ''));
}

console.log('F 군사의 형세와 앞일(83)');
{
  const f = run(mk(), `
    var out = { deep: {}, low: 0, bad: [], pred: 0, hit: 0, rng: 0 }, names = ['194', '200', '207', '221'];
    names.forEach(function (id) { scenarioUse(id); newGame(0, 7, id); if (G.peace) G.peace.until = 0; G.aiOnly = true;
      for (var t = 0; t < 45 && !G.over; t++) { endTurn(); EVQ.length = 0; REPORT.length = 0; if (t % 9 !== 8 || !G.factions[G.player].alive) continue; G.aiOnly = false; var A = facAdv(G.player); if (A) { var i0 = A.int, s0 = serialize();
        A.int = 97; var L = counsel(G.player).list; L.forEach(function (c) { if (c.deep) { out.deep[c.kind] = (out.deep[c.kind] || 0) + 1; if (c.w > 70) out.bad.push('urgent ' + c.kind); } });
        var gr = L.filter(function (c) { return c.kind === 'grand'; })[0], pl = L.filter(function (c) { return c.kind === 'plan'; })[0]; if (gr && pl && gr.x.at === pl.x.T) out.bad.push('같은 성을 두고 두 말');
        A.int = 85; counsel(G.player).list.forEach(function (c) { if (c.deep) out.low++; }); A.int = i0; if (serialize() !== s0) out.rng++; } G.aiOnly = true; } });
    // 앞일이 맞는가: 준비가 된 예측 뒤 여섯 턴 안에 그 세력이 그 거점으로 군을 내는가
    scenarioUse('194'); newGame(0, 123, '194'); G.aiOnly = true; var P = [], seen = {};
    for (t = 0; t < 110 && !G.over; t++) { if (t > 12) G.factions.forEach(function (F, me) { if (!F.alive || me % 3) return; var x = aiForesee(me)[0]; if (!x || x.avail < x.need) return; var k = me + ':' + x.f + ':' + x.T; if (seen[k] && t - seen[k] < 6) return; seen[k] = t; P.push({ x: x, t: t }); });
      endTurn(); EVQ.length = 0; REPORT.length = 0; G.units.forEach(function (u) { if (!u.ai || u.ai.mode !== 'attack') return; P.forEach(function (p) { if (p.x.f === u.f && t - p.t <= 5 && u.ai.target === p.x.T) p.ok = 1; }); }); }
    out.pred = P.length; out.hit = P.filter(function (p) { return p.ok; }).length; return out;`);
  ok(Object.keys(f.deep).length >= 5 && f.deep.grand && f.deep.threat, `지력 97: 형세 · 앞일 · 여러 수 ${JSON.stringify(f.deep)}`);
  ok(f.low === 0, '지력 85 의 군사는 그런 말을 하지 않는다');
  ok(f.bad.length === 0 && f.rng === 0, `서로 어긋나는 말이 없고, 묻는 것만으로 판이 바뀌지 않는다 ${f.bad}`);
  ok(f.pred >= 20 && f.hit / f.pred >= 0.6, `앞일: 준비가 된 예측 ${f.pred}건 가운데 ${f.hit}건이 60일 안에 그대로 일어났다(${Math.round(100 * f.hit / f.pred)}%)`);
}

console.log('G 전리품은 싸움 장면 뒤(79)');
{
  const c = mk(); vm.runInContext(grab('ui_panels.js', 'orderEvs'), c);
  const g = run(c, `
    function o(L) { return orderEvs(L).map(function (e) { return e.t + (e.loot ? '*' : ''); }).join(); }
    var loot = function () { return { t: 'news', loot: 1 }; };
    return [ o([loot(), { t: 'dead' }, { t: 'act', res: {} }]), o([loot(), loot(), { t: 'fall', b: 3 }, { t: 'act', res: { fell: 1, tbase: 3 } }, { t: 'news' }]), o([loot(), { t: 'tower' }, { t: 'act', res: {} }]), o([{ t: 'act', res: {} }, loot()]), o([{ t: 'news' }, { t: 'act', res: {} }]) ];`);
  ok(g[0] === 'dead,act,news*', `부대를 무너뜨린 공격 → 전리품 (${g[0]})`);
  ok(g[1] === 'act,fall,news*,news*,news', `성이 떨어졌으면 공격 → 함락 → 전리품 (${g[1]})`);
  ok(g[2] === 'tower,news*,act' && g[3] === 'act,news*' && g[4] === 'news,act', '망루가 무너뜨린 것 · 이미 뒤에 있는 것 · 전리품이 아닌 소식은 제자리');
}

console.log('H 죽음의 사건(91)');
{
  const h = run(mk(), PRE + `
    var out = {}, o = idle(B0)[0], L2 = off(G.factions[FOE].lord), nn = EO[0]; EVQ.length = 0; officerDies(o); out.mine = EVQ.filter(function (e) { return e.t === 'died'; }).map(function (e) { return [e.f === ME, e.id === o.id, e.word, e.age > 0]; });
    EVQ.length = 0; officerDies(nn); out.other = EVQ.filter(function (e) { return e.t === 'died'; }).length; EVQ.length = 0; officerDies(L2); out.lord = EVQ.filter(function (e) { return e.t === 'died'; }).map(function (e) { return [e.lord, e.heir >= 0 && off(e.heir).n !== L2.n]; }); return out;`);
  ok(h.mine.length === 1 && h.mine[0][0] && h.mine[0][1] && h.mine[0][3], `내 무장이 떠나면 초상을 띄울 사건이 남는다(${h.mine[0] && h.mine[0][2]})`);
  ok(h.other === 0, '남의 무장(군주가 아닌)은 알리지 않는다'); ok(h.lord.length === 1 && h.lord[0][0] === 1 && h.lord[0][1], '남의 군주가 떠나면 뒤를 이은 사람과 함께 알린다');
}

console.log('I AI 의 수송(R4)');
{
  const ai = fs.readFileSync(path.join(root, 'ai.js'), 'utf8');
  ok(!/dest\.gold \+=|dest\.food \+=/.test(ai), 'ai.js 에 금 · 병량을 그 자리에서 옮기는 줄이 없다');
  const i = run(mk(), `scenarioUse('207'); newGame(0, 5, '207'); G.aiOnly = true; var out = { tr: 0, jump: [], arrived: 0 }, seen = {}, F = null;
    var ah = aiHaul, n = 0; aiHaul = function (f) { var before = G.bases.map(function (b) { return b.gold + b.food; }), k = G.units.length; ah(f); G.bases.forEach(function (b, q) { if (b.gold + b.food > before[q]) out.jump.push(b.n); }); n += G.units.length - k; };
    for (var t = 0; t < 90 && !G.over; t++) { endTurn(); EVQ.length = 0; REPORT.length = 0; } out.tr = n; return out;`);
  ok(i.tr > 0 && i.jump.length === 0, `207년 90턴: 물자 수송대 ${i.tr}번 — 떠나는 순간 받는 성의 금 · 병량이 늘어난 일은 없다`);
}

console.log('J 주와 음악 · 음성(88)');
{
  const j = run(mk(), `var miss = {}, n = 0; SCENS.forEach(function (s) { var id = s.id || s; scenarioUse(id); newGame(0, 3, id); G.bases.forEach(function (b) { if (b.kind !== 'city') return; n++; if (!ZHOU_OF[b.n]) miss[b.n] = 1; }); }); return { miss: Object.keys(miss), n: n, z: Object.keys(ZHOU) };`);
  ok(j.miss.length === 0 && j.z.length === 14, `모든 도시에 주가 있다(${j.n}곳 · 주 ${j.z.length})`);
  const u3 = fs.readFileSync(path.join(root, 'ui3d.js'), 'utf8'), sw = fs.readFileSync(path.join(base, 'pwa', 'sw.js'), 'utf8');
  ok(j.z.filter(z => z !== 'jiao').every(z => fs.existsSync(path.join(base, 'bgm', 'z_' + z + '.mp3')) && u3.includes(' ' + z + ': [') && sw.includes("'z_" + z + "'")), '주마다 곡 파일이 있고, 고르는 표와 미리 받는 목록에도 들어 있다(v0.45: 교주는 남중의 곡을 함께 쓴다)');
  const vp = path.join(base, 'voice', 'voice41.json');
  if (fs.existsSync(vp)) { const V = JSON.parse(fs.readFileSync(vp, 'utf8')), ks = Object.keys(V.D), kinds = ['elder', 'youth', 'wily', 'young', 'tyrant', 'dame', 'wild'], sits = ['deploy', 'attack', 'tactic', 'great', 'hurt', 'rout', 'fall', 'retreat', 'duel', 'ploy', 'order', 'join'];
    ok(kinds.every(k => sits.every(s => V.D[k + '_' + s + '_1'] && V.D[k + '_' + s + '_2'])) && ks.every(k => V.T[k] && V.T[k][0] && V.T[k][1]), `새 음성 ${ks.length}줄: 갈래 일곱 × 상황 열둘 × 둘이 모두 있고 뜻풀이가 붙어 있다`); }
  else ok(false, 'voice/voice41.json 이 없다');
}

console.log('K 길게 돌려 어긋남이 없는가');
{
  const long = !!process.env.LONG, ids = long ? null : ['190', '207', '234'], T = long ? 360 : 120, t0 = Date.now();
  const k = run(mk(), `
    var out = { n: 0, bad: {}, turns: 0 }, ids = ${JSON.stringify(ids)} || SCENS.map(function (s) { return s.id || s; }); function bad(x) { out.bad[x] = (out.bad[x] || 0) + 1; }
    ids.forEach(function (id) { scenarioUse(id); newGame(0, 77, id); G.aiOnly = true; out.n++;
      for (var t = 0; t < ${T} && !G.over; t++) { endTurn(); EVQ.length = 0; REPORT.length = 0; out.turns++;
        var at = {}; G.units.forEach(function (u) { var q = K(u.c, u.r); if (at[q]) bad('겹친 부대'); at[q] = 1; if (UAT[q] !== u) bad('UAT'); if (u.troops <= 0) bad('병력 0'); if (u.food < 0 || (u.gold || 0) < 0) bad('부대의 음수'); if (!G.factions[u.f].alive) bad('무너진 세력의 부대'); if (WAT[q] && workShut(q, u.f)) bad('남의 진 · 망루 위의 부대'); u.off.forEach(function (i) { if (off(i).unit !== u.id || off(i).f !== u.f) bad('무장의 소속'); }); });
        G.bases.forEach(function (b) { if (b.gold < 0 || b.food < 0 || b.troops < 0 || b.dur < 0) bad('거점의 음수'); b.captives.forEach(function (i) { if (off(i).st !== 'captive' || off(i).loc !== b.id) bad('포로의 자리'); }); });
        (G.works || []).forEach(function (w) { if (!G.factions[w.f].alive) bad('무너진 세력의 진 · 망루'); if (w.hp <= 0 || w.hp > workFull(w.t)) bad('내구'); if (w.left !== undefined && !(w.left > 0)) bad('남은 날'); if (BAT[K(w.c, w.r)] !== undefined) bad('거점 위의 진 · 망루'); }); 
        G.officers.forEach(function (o) { if (o.st === 'active' && o.f >= 0 && o.unit === null && G.bases[o.loc].owner !== o.f) bad('남의 성에 있는 무장'); }); } });
    return out;`);
  ok(Object.keys(k.bad).length === 0, `시대 ${k.n}곳 · ${k.turns}턴을 AI 끼리: 겹친 부대 · 음수 · 소속 · 무너진 세력의 것 — 어긋남 ${JSON.stringify(k.bad)} (${Math.round((Date.now() - t0) / 1000)}초)`);
}

console.log(`\nv41: ${pass} pass, ${fail} fail`); process.exit(fail ? 1 : 0);
