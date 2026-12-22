// v0.40 — 규칙 시험.   node tests/v40.js      (SRC=<소스 폴더> 로 다른 곳의 소스를 볼 수 있다)
//   A 옆 성의 포로를 등용하면 등용한 성으로 온다(66)   B 옆 거점에서 빼 온 무장도 날수를 들여 온다(66)   C 내 무장이 빼앗길 때 · 가는 길에 성을 잃을 때   D 지도 그림(진 · 망루 — 62)
//   (소환 · 인연 맺기 창 · 지도의 그림은 화면 시험 tests/d57.py 가 본다)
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

console.log('A 옆 성의 포로(66)');
{
  const a = run(mk(), PRE + `
    var out = { ver: GAME_VERSION }, nb = nbCity(B0); empty(nb, ME); out.days = travelTurns(nb, B0);
    captureOfficer(EO[0], ME, nb); captureOfficer(EO[1], ME, B0); EO[0].ask = 0; EO[1].ask = 0;
    out.near = [captiveNear(B0, EO[0]), nb.captives.indexOf(EO[0].id) >= 0];
    var me = idle(B0)[0], m0 = EO[0].merit, r = cmdRecruit(B0, me.id, EO[0].id);
    out.r = [r.ok, r.joined, r.far, r.eta]; out.t = [EO[0].f === ME, EO[0].st, EO[0].loc === nb.id, EO[0].dest === B0.id, EO[0].eta, EO[0].acted, nb.captives.length, EO[0].capF];
    out.lists = [baseOfficers(nb).indexOf(EO[0]) >= 0, baseOfficers(B0).indexOf(EO[0]) >= 0, facOfficers(ME).indexOf(EO[0]) >= 0, idleOfficers(nb).indexOf(EO[0]) >= 0];
    // 그 성에 가둔 포로는 전처럼 바로 합류한다
    var me2 = idle(B0)[0], r2 = cmdRecruit(B0, me2.id, EO[1].id); out.here = [r2.ok, r2.joined, r2.eta, EO[1].st, EO[1].loc === B0.id, EO[1].dest === undefined || EO[1].dest < 0 || EO[1].st !== 'travel'];
    // 날이 지나면 등용한 성에 닿는다
    out.walk = []; for (var i = 0; i < out.days + 1 && EO[0].st === 'travel'; i++) { phaseStart(ME); out.walk.push([EO[0].st, EO[0].eta]); }
    out.end = [EO[0].st, EO[0].loc === B0.id, EO[0].acted, baseOfficers(B0).indexOf(EO[0]) >= 0];
    return out;`);
  ok(parseFloat(a.ver.slice(1)) >= 0.40, `판 번호 ${a.ver}`);      // v0.40.1: 뒤의 판에서도 돈다
  ok(a.near[0] && a.near[1], '길로 이어진 옆 성의 옥에 가둔 포로는 등용 대상이다(0.36 부터)');
  ok(a.r[0] && a.r[1] && !a.r[2] && a.r[3] === a.days && a.days >= 1, `등용하면 결과에 오는 날수가 담긴다(${a.days * 10}일 — 무장 이동과 같은 셈)`);
  ok(a.t[0] && a.t[1] === 'travel' && a.t[2] && a.t[3] && a.t[4] === a.days && a.t[5] && a.t[6] === 0 && a.t[7] === -1, '옆 성의 옥에서 나와 등용을 권한 성으로 떠난다(이동 중 · 가는 곳 = 등용한 성) — 0.39 까지는 가둔 성의 무장이 되었다');
  ok(!a.lists[0] && !a.lists[1] && a.lists[2] && !a.lists[3], '오는 동안은 어느 성의 무장 목록에도 없다(세력의 무장이기는 하다) — 일하지 못한다');
  ok(a.here[0] && a.here[1] && a.here[2] === 0 && a.here[3] === 'active' && a.here[4], '그 성에 가둔 포로는 전처럼 바로 합류한다(날수 0)');
  ok(a.walk.length === a.days && a.end[0] === 'active' && a.end[1] && a.end[2] === false && a.end[3], `${a.days * 10}일 뒤 등용한 성에 닿아 그 성의 무장이 된다(닿은 턴부터 일한다)`);
}

console.log('B 옆 거점에서 빼 온 다른 세력의 무장(66)');
{
  const b = run(mk(), PRE + `
    var out = {}, nb = nbCity(B0); empty(nb, FOE); var t = EO[0], t2 = EO[1]; t.loc = nb.id; t.loy = 40; t.ask = 0; t.job = null; t.acted = false; out.days = travelTurns(nb, B0);
    out.can = canPoach(B0, t); var me = idle(B0)[0], n0 = G.log.length, r = cmdRecruit(B0, me.id, t.id);
    out.r = [r.ok, r.joined, r.far, r.eta, r.from === FOE]; out.t = [t.f === ME, t.st, t.loc === B0.id, t.dest === B0.id, t.eta, t.acted, G.bases[t.loc].owner === ME];
    out.log = G.log.slice(n0).map(function (l) { return l.t; }).filter(function (x) { return /등용/.test(x); });
    out.lists = [baseOfficers(nb).indexOf(t) >= 0, baseOfficers(B0).indexOf(t) >= 0, idleOfficers(B0).indexOf(t) >= 0];
    out.walk = 0; while (t.st === 'travel' && out.walk < 20) { phaseStart(ME); out.walk++; }
    out.end = [t.st, t.loc === B0.id, t.acted, idleOfficers(B0).indexOf(t) >= 0];
    // 그 성의 재야 무장은 전처럼 바로
    var fr = G.officers.filter(function (o) { return o.st === 'free'; })[0]; fr.loc = B0.id; fr.ask = 0; var me2 = idle(B0)[0], r2 = cmdRecruit(B0, me2.id, fr.id); out.free = [r2.ok, r2.joined, r2.eta, fr.st, fr.loc === B0.id];
    return out;`);
  ok(b.can && b.r[0] && b.r[1] && b.r[2] && b.r[3] === b.days && b.r[4], `옆 거점의 다른 세력 무장이 응하면 오는 날수가 담긴다(${b.days * 10}일)`);
  ok(b.t[0] && b.t[1] === 'travel' && b.t[2] && b.t[3] && b.t[4] === b.days && b.t[5] && b.t[6], '우리 무장이 되어 등용을 권한 성으로 온다(이동 중) — 0.39 까지는 그 자리에서 와 있었다');
  ok(b.log.length === 1 && new RegExp('· ' + b.days * 10 + '일 뒤 도착\\)').test(b.log[0]), `기록에 오는 날이 적힌다 — "${b.log[0]}"`);
  ok(!b.lists[0] && !b.lists[1] && !b.lists[2], '오는 동안은 떠나온 거점에도, 우리 성에도 없다');
  ok(b.walk === b.days && b.end[0] === 'active' && b.end[1] && b.end[2] === false && b.end[3], `${b.days * 10}일 뒤 닿아 그 성의 쉬는 무장이 된다`);
  ok(b.free[0] && b.free[1] && b.free[2] === 0 && b.free[3] === 'active' && b.free[4], '그 성에 머무는 재야 무장은 전처럼 바로 합류한다');
}

console.log('C 내 무장이 빼앗길 때 · 가는 길에 성을 잃을 때(66)');
{
  const c = run(mk(), PRE + `
    var out = {}, nb = nbCity(B0); empty(nb, FOE); var by = EO[0]; by.loc = nb.id; by.acted = false; by.job = null;
    var mine = idle(B0).filter(function (o) { return !bondOf(o); })[0]; mine.loy = 30; mine.ask = 0; TALK_K.hold = 0;      // 붙잡는 설전 없이 본다
    var r = cmdRecruit(nb, by.id, mine.id); out.days = travelTurns(B0, nb);
    out.r = [r.ok, r.joined, r.far, r.eta]; out.t = [mine.f === FOE, mine.st, mine.loc === nb.id, mine.dest === nb.id, mine.eta, baseOfficers(B0).indexOf(mine) >= 0];
    out.walk = 0; while (mine.st === 'travel' && out.walk < 20) { phaseStart(FOE); out.walk++; } out.end = [mine.st, mine.loc === nb.id];
    // 오는 길에 등용한 성을 잃으면: 가장 가까운 우리 거점으로(전부터 있던 무장 이동의 규칙)
    var nb2 = nbCity(B0, nb); empty(nb2, ME); var far = G.bases.filter(function (x) { return x.owner === ME && x.id !== B0.id && x.id !== nb2.id; })[0];
    captureOfficer(EO[2], ME, nb2); EO[2].ask = 0; var me = idle(B0)[0]; var r2 = cmdRecruit(B0, me.id, EO[2].id); out.r2 = [r2.ok, r2.joined, EO[2].st, EO[2].dest === B0.id];
    B0.owner = FOE; var n = 0; while (EO[2].st === 'travel' && n < 20) { phaseStart(ME); n++; } out.lost = [EO[2].st, EO[2].f === ME, G.bases[EO[2].loc].owner === ME, EO[2].loc !== B0.id];
    return out;`);
  ok(c.r[0] && c.r[1] && c.r[2] && c.r[3] === c.days && c.t[0] && c.t[1] === 'travel' && c.t[2] && c.t[3] && c.t[4] === c.days && !c.t[5], `다른 세력이 내 무장을 빼 가도 같은 규칙: 그 무장은 ${c.days * 10}일을 들여 간다(내 성의 목록에서는 바로 빠진다)`);
  ok(c.walk === c.days && c.end[0] === 'active' && c.end[1], '날이 지나면 그 세력의 거점에 닿는다');
  ok(c.r2[0] && c.r2[1] && c.r2[2] === 'travel' && c.r2[3] && c.lost[0] === 'active' && c.lost[1] && c.lost[2] && c.lost[3], '오는 길에 등용한 성을 잃으면 가장 가까운 우리 거점에 닿는다');
}

console.log('D 지도 그림 — 진 · 망루(62)');
{
  const s = fs.readFileSync(path.join(root, 'sprites.js'), 'utf8'), S = JSON.parse(s.replace(/^var SPRITES\s*=\s*/, '').replace(/;\s*$/, ''));
  const keys = Object.keys(S), c = S.camp, t = S.tower;
  ok(keys.length === 22 && keys.indexOf('camp') >= 0 && keys.indexOf('tower') >= 0 && keys.slice(0, 19).join(',') === 'city_L,city_M,city_S,gate,market,farm,barracks,smithy,stable,workshop,mint,granary,u_sword,u_spear,u_halberd,u_bow,u_cav,u_ram,u_trans', `지도 그림 22장 = 전의 19장 + 진 · 망루 + 나루(v0.45)`);
  ok(c && /^data:image\/webp;base64,/.test(c.u) && c.w === 520 && c.h > 300 && c.h < 440 && c.ay > 0.25 && c.ay < 0.45, `진: ${c.w}×${c.h} · 기준점 ${c.ay}(땅의 가운데) — 옆으로 넓은 그림`);
  ok(t && /^data:image\/webp;base64,/.test(t.u) && t.h === 600 && t.w > 260 && t.w < 400 && t.ay > 0.05 && t.ay < 0.2, `망루: ${t.w}×${t.h} · 기준점 ${t.ay}(발치) — 위로 긴 그림`);
  ok(c.u.length > 40000 && t.u.length > 30000, `그림의 크기(base64): 진 ${c.u.length.toLocaleString()}자 · 망루 ${t.u.length.toLocaleString()}자 — 선으로 그린 것이 아니라 그림이다`);
  const u3 = fs.readFileSync(path.join(root, 'ui3d.js'), 'utf8');
  ok(/WORK_W = \{ camp: 2\.0, tower: 1\.15 \}/.test(u3) && !/q\.lineTo\(36, 48\)/.test(u3) && /function workPaint\(cvs, t, col\)/.test(u3) && /if \(WORK_W\[key\]\) workTexFill\(key\);/.test(u3), '판의 코드: 그림판에 선으로 그리던 것(0.35)은 없어지고, 그림을 써서 깃발만 세력의 빛으로 물들인다');
}

console.log(`\nv40: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
