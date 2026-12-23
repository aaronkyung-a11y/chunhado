// v0.39 — 규칙 시험.   node tests/v39.js      (SRC=<소스 폴더> 로 다른 곳의 소스를 볼 수 있다)
//   A 징병 한도의 값(57)   B 병영의 수(58)   C 다른 세력   D 그림 묶음(관은병 — 56)   E 임명의 한계(59)   F 조정이 없을 때 · 다른 세력   G 알림   H 새 판 · 옛 저장   I 레벨 올리기를 0.37 의 값으로(61)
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
function ok(c, msg) { if (c) { pass++; if (process.env.V) console.log("  ✓ " + msg); } else { fail++; console.log("  ✗ " + msg); } }
const PRE = `
  newGame(0, 11); if (G.peace) G.peace.until = 0; EVQ.length = 0;
  var ME = G.player, FOE = -1; for (var _i = 0; _i < G.factions.length; _i++) if (_i !== ME && G.factions[_i].alive && FOE < 0) FOE = _i;
  var B0 = facCities(ME)[0]; G.factions[ME].ap = 900; G.factions[FOE].ap = 900;
  function put(b, at, t, lv, done) { b.plots[at].fac = { t: t, lv: lv || 1, done: done !== false, hp: FAC_HP, prog: 0, need: 100, rate: 10 }; }
  function idle(b) { return idleOfficers(b).filter(function (o) { return !isLord(o); }); }
`;

console.log('A 징병 한도의 값(57)');
{
  const a = run(mk(), PRE + `
    var out = { K: TROOP_CAP, LV: TROOP_CAP_LV, more: TROOP_CAP_MORE, bySize: {} };
    G.bases.filter(function (b) { return b.kind === 'city'; }).forEach(function (b) { if (out.bySize[b.sz]) return; b.plots.forEach(function (p) { p.fac = null; }); put(b, 0, 'barracks', 1); var c1 = draftCap(b); b.plots[0].fac.lv = 2; var c2 = draftCap(b); b.plots[0].fac.lv = 3; out.bySize[b.sz] = [c1, c2, draftCap(b)]; });
    out.gate = G.bases.filter(function (b) { return b.kind !== 'city'; }).map(function (b) { return draftCap(b); }).filter(function (x) { return x !== 0; }).length;
    return out;`);
  ok(JSON.stringify(a.K) === '{"S":50000,"M":70000,"L":100000}' && JSON.stringify(a.LV) === '[0,1,1.25,1.5]', `값: 작은 성 50,000 · 중간 성 70,000 · 큰 성 100,000 (0.38: 30,000 · 40,000 · 50,000) · 병영 단계의 곱은 그대로 ${JSON.stringify(a.K)}`);
  ok(JSON.stringify(a.bySize.S) === '[50000,62500,75000]' && JSON.stringify(a.bySize.M) === '[70000,87500,105000]' && JSON.stringify(a.bySize.L) === '[100000,125000,150000]', `병영 하나일 때 Lv1 / Lv2 / Lv3: 작은 성 ${a.bySize.S} · 중간 성 ${a.bySize.M} · 큰 성 ${a.bySize.L}`);
  ok(a.gate === 0, '관문 · 항구에는 한도가 없다(징병하지 않는 곳 — 0)');
}

console.log('B 병영의 수(58)');
{
  const b = run(mk(), PRE + `
    var out = { sz: B0.sz, base: TROOP_CAP[B0.sz] }; B0.plots.forEach(function (p) { p.fac = null; }); B0.gold = 90000; B0.order = 95; B0.food = 9000000;
    out.none = draftCap(B0);
    put(B0, 0, 'barracks', 1); out.one = draftCap(B0);
    put(B0, 1, 'barracks', 1); out.two = draftCap(B0);
    put(B0, 2, 'barracks', 1); out.three = draftCap(B0);
    put(B0, 3, 'barracks', 1, false); out.building = draftCap(B0);                     // 짓는 중인 것은 세지 않는다
    B0.plots[3].fac.done = true; out.four = draftCap(B0);
    B0.plots[0].fac.lv = 3; out.mixed = draftCap(B0);                                  // Lv3 하나 + Lv1 셋: 단계는 가장 높은 것, 수는 넷
    B0.plots[1].fac.lv = 2; out.mixed2 = draftCap(B0);                                 // 둘째의 단계는 한도에 쓰이지 않는다
    put(B0, 4, 'market', 3); out.other = draftCap(B0);                                 // 다른 시설은 세지 않는다
    // 징병량은 가장 높은 한 곳만: 병영 넷(Lv3 하나)과 Lv3 하나만 있을 때가 같다
    var os = idle(B0); var d4 = draftAmount(B0, [os[0]]); [1, 2, 3].forEach(function (i) { B0.plots[i].fac = null; }); var d1 = draftAmount(B0, [os[0]]); out.amount = [d4, d1];
    // 한도에 닿은 성: 병영을 하나 더 지으면 다시 징병할 수 있다
    B0.plots.forEach(function (p) { p.fac = null; }); put(B0, 0, 'barracks', 1); B0.troops = draftCap(B0); var r1 = cmdDraft(B0, [os[0].id]); out.full = [r1.ok, r1.msg];
    put(B0, 1, 'barracks', 1); os[0].acted = false; var t0 = B0.troops, r2 = cmdDraft(B0, [os[0].id]); out.more = [r2.ok, B0.troops > t0, draftCap(B0)];
    // 병영을 헐면 한도가 준다(이미 있는 병력은 그대로 — 징병만 막힌다)
    cmdDemolish(B0, 1); out.demo = [draftCap(B0), B0.troops > draftCap(B0)]; os[1].acted = false; var r3 = cmdDraft(B0, [os[1].id]); out.demoDraft = r3.ok;
    out.of = [draftCapOf(B0, 1, 1), draftCapOf(B0, 1, 2), draftCapOf(B0, 3, 3), draftCapOf(B0, 0, 0)];
    return out;`);
  const X = b.base;
  ok(b.none === X && b.one === X, `병영이 없거나 하나면 바탕 값 그대로(${b.sz} ${X})`);
  ok(b.two === Math.round(X * 1.2) && b.three === Math.round(X * 1.4) && b.four === Math.round(X * 1.6), `하나 더 지을 때마다 +20%: 둘 ${b.two} · 셋 ${b.three} · 넷 ${b.four}`);
  ok(b.building === b.three, '짓는 중인 병영은 세지 않는다');
  ok(b.mixed === Math.round(X * 1.5 * 1.6) && b.mixed2 === b.mixed && b.other === b.mixed, `단계는 가장 높은 한 곳(×1.5), 수는 넷(×1.6) → ${b.mixed} — 둘째의 단계 · 다른 시설은 상관없다`);
  ok(b.amount[0] === b.amount[1] && b.amount[0] > 0, `징병량(한 번에 뽑는 수)은 병영이 넷이어도 하나일 때와 같다(${b.amount[0]})`);
  ok(b.full[0] === false && /병영의 단계와 수/.test(b.full[1]), `한도에 차면 — "${b.full[1]}"`);
  ok(b.more[0] && b.more[1] && b.more[2] === Math.round(X * 1.2), '병영을 하나 더 지으면 다시 징병할 수 있다');
  ok(b.demo[0] === X && b.demo[1] && b.demoDraft === false, '병영을 헐면 한도가 준다 — 있던 병력은 그대로고 징병만 막힌다');
  ok(b.of[0] === X && b.of[1] === Math.round(X * 1.2) && b.of[2] === Math.round(X * 1.5 * 1.4) && b.of[3] === X, 'draftCapOf(성, 단계, 수)');
}

console.log('C 다른 세력');
{
  const c = run(mk(), PRE + `
    var out = {}, eb = facCities(FOE)[0]; eb.plots.forEach(function (p) { p.fac = null; }); put(eb, 0, 'barracks', 1); eb.gold = 90000; eb.order = 95; eb.food = 9000000;
    function fill(n) { eb.troops = n; baseOfficers(eb).forEach(function (o) { o.acted = false; o.job = null; }); G.factions[FOE].ap = 900; var t0 = eb.troops; aiInternal(FOE); return eb.troops - t0; }
    out.sz = eb.sz; out.cap = draftCap(eb); out.at44 = fill(44000) > 0; out.at46 = fill(46000) <= 0; out.atCap = fill(draftCap(eb)) <= 0;
    return out;`);
  ok(c.at46 && c.atCap, `다른 세력은 전처럼 45,000 언저리(난이도의 곱)까지만 스스로 모은다 — 한도(${c.sz} ${c.cap})가 올라도 46,000 에서는 징병하지 않는다`);
}

console.log('D 그림 묶음(관은병)');
{
  const d = run(mk(['assets_n37.js']), `
    var P = PACK_n37; return { por: Object.keys(P.por).length, scn: Object.keys(P.scn).length, gy: [!!P.por.guanyinping, !!P.scn.guanyinping, (P.por.guanyinping || '').length, (P.scn.guanyinping || '').length], js: !!P.por.jushou && !!P.scn.jushou,
      it: Object.keys(P.por).filter(function (k) { return k.indexOf('it_') === 0; }).length, ev: !!P.scn.ev_oath && !!P.scn.ev_wedding, n37: Object.keys(P.por).filter(function (k) { return /^n37[mf]\\d\\d$/.test(k); }).length,
      ros: ROSTER.filter(function (o) { return o.n === '관은병'; })[0].por };`);
  ok(d.por === 64 && d.scn === 41 && d.gy[0] && d.gy[1] && d.gy[2] > 5000 && d.gy[3] > 10000 && d.ros === 'guanyinping', `그림 묶음 n37 에 다시 그린 관은병(흉상 · 장면)이 들어 있다(v0.53: 섬의 사람을 더해 64 · 41) — 흉상 ${d.por} · 장면 ${d.scn}`);
  ok(d.js && d.it === 25 && d.ev && d.n37 === 30, '0.37 의 것(저수 · 보물 25 · 맺는 자리 2 · 신무장의 초상 30)은 그대로다');
}

// ---- 임명의 한계(59) ----
const PRE59 = PRE + `
  function cities(f, n) {                                              // f 의 도시 수를 n 으로(남의 도시를 넘겨받거나 돌려준다 — 작위만 보려는 것)
    var mine = facCities(f), i;
    if (mine.length > n) { var other = -1; for (i = 0; i < G.factions.length; i++) if (i !== f && G.factions[i].alive) { other = i; break; } mine.slice(n).forEach(function (b) { b.owner = other; }); }
    else { var pool = G.bases.filter(function (b) { return b.kind === 'city' && b.owner !== f; }); for (i = 0; i < n - mine.length && i < pool.length; i++) pool[i].owner = f; }
    return facCities(f).length;
  }
  function men(f, k) { return rankPool(f).slice(0, k); }
  function news() { return EVQ.filter(function (e) { return e.t === 'news'; }).map(function (e) { return { text: e.text, hold: e.hold || 0, warn: e.warn || 0, f: e.f }; }); }
`;
console.log('E 임명의 한계 — 군주의 작위(59)');
{
  const e = run(mk(), PRE59 + `
    var out = { K: RANK_BY_TITLE, end: COURT_END, year: G.year, court0: courtOn(), caps: [], need: [] };
    [1, 2, 4, 7, 12].forEach(function (n) { cities(ME, n); out.caps.push([n, titleOf(ME), rankCap(ME), rankTitle('m', rankCap(ME)), rankTitle('c', rankCap(ME))]); });
    for (var r = 4; r <= 12; r++) out.need.push(rankNeedTitle(r));
    cities(ME, 1); var os = men(ME, 6); os.forEach(function (o) { o.merit = 5200; o.tr = 'm'; rankSet(o, 0, 'm'); });
    out.t1 = [rankErr(os[0], 4, 'm'), rankErr(os[0], 5, 'm'), rankErr(os[0], 12, 'c')];
    var a5 = cmdAppoint(os[0].id, 5, 'm'); out.app5 = [a5.ok, a5.msg, os[0].rk || 0]; var a4 = cmdAppoint(os[0].id, 4, 'm'); out.app4 = [a4.ok, os[0].rk];
    cities(ME, 2); out.t2 = [rankErr(os[1], 6, 'm'), rankErr(os[1], 7, 'm')]; var a6 = cmdAppoint(os[1].id, 6, 'm'); out.app6 = [a6.ok, os[1].rk];
    // 작위가 내려가도 앉은 사람은 그대로 — 새로 앉히는 것만 막힌다
    cities(ME, 1); out.keep = [os[1].rk, rankOf(os[1]), rankErr(os[1], 6, 'm'), rankErr(os[2], 6, 'm').indexOf('자사가 되어야') >= 0, rankErr(os[1], 6, 'c').indexOf('자사가 되어야') >= 0];
    var n1 = rankAuto(ME); out.autoKeep = [os[1].rk, rankPool(ME).filter(function (o) { return o.rk > 4 && o.id !== os[1].id; }).length, rankPool(ME).filter(function (o) { return o.rk === 4; }).length, n1];
    // 내릴 수는 있다
    var off6 = cmdAppoint(os[1].id, 0); out.off = [off6.ok, os[1].rk || 0];
    return out;`);
  ok(JSON.stringify(e.K) === '{"태수":4,"자사":6,"주목":8,"공":10,"왕":12,"황제":12}' && e.end === 220 && e.year < 220 && e.court0, `값: 태수 4 · 자사 6 · 주목 8 · 공 10 · 왕 · 황제 12 · 조정은 220년 전까지(이 판은 ${e.year}년 — 조정이 있다)`);
  ok(JSON.stringify(e.caps.map(x => x.slice(1))) === JSON.stringify([['태수', 4, '중랑장', '별가'], ['자사', 6, '편장군', '간의대부'], ['주목', 8, '정로장군', '시중'], ['공', 10, '전장군', '상서령'], ['왕', 12, '대장군', '승상']]), `도시 수 → 작위 → 임명할 수 있는 위: ${e.caps.map(x => x[0] + '곳 ' + x[1] + ' ' + x[3] + ' · ' + x[4]).join(' / ')}`);
  ok(e.need.join(',') === '태수,자사,자사,주목,주목,공,공,왕,왕', `품계 4 ~ 12 를 임명하려면: ${e.need.join(' · ')}`);
  ok(e.t1[0] === '' && /군주가 태수입니다 — 비장군은 군주가 자사가 되어야 임명할 수 있습니다/.test(e.t1[1]) && /승상은 군주가 왕이 되어야/.test(e.t1[2]), `태수: 중랑장은 된다 · 그 위는 — "${e.t1[1]}"`);
  ok(e.app5[0] === false && e.app5[2] === 0 && e.app4[0] && e.app4[1] === 4, '임명 명령도 막힌다(자리는 그대로) · 한계 안의 자리는 앉는다');
  ok(e.t2[0] === '' && /주목이 되어야/.test(e.t2[1]) && e.app6[0] && e.app6[1] === 6, '자사가 되면 편장군까지');
  ok(e.keep[0] === 6 && e.keep[1] === 6 && e.keep[2] === '' && e.keep[3] && e.keep[4], '작위가 내려가도 앉은 사람은 그대로다 — 다른 사람을 그 자리에, 그 사람을 다른 줄기의 그 자리에 새로 앉히는 것만 막힌다');
  ok(e.autoKeep[0] === 6 && e.autoKeep[1] === 0 && e.autoKeep[2] > 0, `자동 임명도 한계까지만 채운다(중랑장 ${e.autoKeep[2]}명 · 그 위로 새로 앉은 사람 없음) — 앉아 있던 편장군은 내리지 않는다`);
  ok(e.off[0] && e.off[1] === 0, '한계 위의 자리에서 내리는 것은 된다');
}

console.log('F 조정이 없을 때 · 다른 세력(59)');
{
  const f = run(mk(), PRE59 + `
    var out = {}; cities(ME, 1); var os = men(ME, 4); os.forEach(function (o) { o.merit = 5200; rankSet(o, 0, 'm'); });
    G.year = 219; out.y219 = [courtOn(), rankCap(ME)]; G.year = 220; out.y220 = [courtOn(), rankCap(ME), rankErr(os[0], 12, 'm')]; var a = cmdAppoint(os[0].id, 12, 'm'); out.app = [a.ok, os[0].rk];
    G.year = 200; rankSet(os[0], 0, 'm'); out.back = [courtOn(), rankCap(ME)];
    // 황제를 칭한 세력이 있으면 조정은 없다(누구에게나)
    G.factions[FOE].tt = '황제'; out.emp = [titleOf(FOE), courtOn(), rankCap(ME), rankCap(FOE)]; delete G.factions[FOE].tt; out.emp2 = [courtOn(), rankCap(ME)];
    cities(FOE, 20); out.emp20 = [titleOf(FOE), courtOn(), rankCap(ME)]; cities(FOE, 1);
    // 한번 사라진 조정은 돌아오지 않는다(G.court = 0)
    G.court = 0; out.sticky = [courtOn(), rankCap(ME)]; G.court = 1;
    // 다른 세력도 같은 규칙: 자동 임명
    var es = men(FOE, 8); es.forEach(function (o) { o.merit = 5200; rankSet(o, 0); });
    cities(FOE, 1); rankAuto(FOE); out.foe1 = Math.max.apply(null, rankPool(FOE).map(function (o) { return o.rk || 0; }));
    cities(FOE, 4); rankAuto(FOE); out.foe4 = Math.max.apply(null, rankPool(FOE).map(function (o) { return o.rk || 0; }));
    return out;`);
  ok(f.y219[0] && f.y219[1] === 4 && !f.y220[0] && f.y220[1] === 12 && f.y220[2] === '' && f.app[0] && f.app[1] === 12, '220년부터는 조정이 없다 — 태수도 대장군까지 임명한다');
  ok(f.back[0] && f.back[1] === 4, '(해를 되돌리면 한계가 다시 선다 — 조정이 사라졌다고 적어 두기 전에는)');
  ok(f.emp[0] === '황제' && !f.emp[1] && f.emp[2] === 12 && f.emp[3] === 12 && f.emp2[0] && f.emp2[1] === 4 && f.emp20[0] === '황제' && !f.emp20[1] && f.emp20[2] === 12, '황제를 칭한 세력이 있으면(도시 20곳 · 시대가 준 작위) 220년 전에도 조정이 없다 — 모든 세력이 끝까지');
  ok(!f.sticky[0] && f.sticky[1] === 12, '한번 사라진 조정(G.court = 0)은 돌아오지 않는다');
  ok(f.foe1 === 4 && f.foe4 === 8, `다른 세력의 자동 임명도 같은 규칙: 태수는 품계 ${f.foe1}까지 · 주목은 ${f.foe4}까지`);
}

console.log('G 작위가 오르내릴 때의 알림(59)');
{
  const g = run(mk(), PRE59 + `
    var out = { init: [G.court, G.factions.filter(function (F, i) { return F.alive && F.tl !== titleOf(i); }).length] }, L = off(G.factions[ME].lord).n; out.lord = L;
    cities(ME, 1); G.factions[ME].tl = '태수'; EVQ.length = 0; var n0 = G.log.length;
    titleTick(); out.none = [news().length, G.log.length - n0];
    cities(ME, 2); titleTick(); out.up = news(); out.upLog = G.log.slice(n0).map(function (x) { return x.text || x.t || x; }).join(' | '); out.tl = G.factions[ME].tl;
    EVQ.length = 0; titleTick(); out.once = news().length;
    cities(ME, 1); titleTick(); out.down = news(); EVQ.length = 0;
    cities(FOE, 4); G.factions[FOE].tl = '태수'; titleTick(); out.foeUp = [news().length, G.factions[FOE].tl]; EVQ.length = 0;      // 다른 세력의 작위는 알리지 않는다
    // 조정이 사라진다: 220년
    G.year = 220; titleTick(); out.end = news(); out.court = G.court; EVQ.length = 0; titleTick(); out.endOnce = news().length;
    cities(ME, 7); titleTick(); out.self = news(); EVQ.length = 0;                       // 조정이 없을 때 오르면 스스로 오른다
    cities(ME, 4); titleTick(); out.selfDown = news().length; EVQ.length = 0;            // 조정이 없을 때 내려가는 것은 알리지 않는다(한계가 없으니)
    return out;`);
  const up = g.up[0] || {}, dn = g.down[0] || {}, en = g.end[0] || {}, sf = g.self[0] || {};
  ok(g.init[0] === 1 && g.init[1] === 0, '새 판: 조정이 있다고 적고(G.court = 1) 세력마다 지금의 작위를 적어 둔다(F.tl)');
  ok(g.none[0] === 0 && g.none[1] === 0, '작위가 그대로면 아무것도 알리지 않는다');
  ok(g.up.length === 1 && up.text.indexOf('조정의 사신이 와서 ' + g.lord) >= 0 && /자사에 봉했습니다/.test(up.text) && /편장군 · 간의대부까지 임명할 수 있습니다/.test(up.text) && up.hold === 1 && g.tl === '자사' && /조정이 .* 자사에 봉했다/.test(g.upLog), `도시가 둘이 되면 — "${(up.text || '').replace(/<[^>]+>/g, '')}" (누를 때까지 멈춘다 · 기록에도)`);
  ok(g.once === 0, '한 번만 알린다');
  ok(g.down.length === 1 && /작위가 태수로 내려갔습니다/.test(dn.text) && /중랑장 · 별가까지/.test(dn.text) && /이미 앉은 사람은 그대로/.test(dn.text) && dn.warn === 1, `도시를 잃어 작위가 내려가면 — "${(dn.text || '').replace(/<[^>]+>/g, '')}"`);
  ok(g.foeUp[0] === 0 && g.foeUp[1] === '주목', '다른 세력의 작위가 오른 것은 알리지 않는다(적어만 둔다)');
  ok(g.end.length === 1 && /한 황실의 명이 더는 닿지 않습니다/.test(en.text) && /끝까지 임명할 수 있습니다/.test(en.text) && en.hold === 1 && g.court === 0 && g.endOnce === 0, `220년이 되면 한 번 — "${(en.text || '').replace(/<[^>]+>/g, '')}"`);
  ok(g.self.length === 1 && sf.text.indexOf(g.lord) >= 0 && /공에 올랐습니다/.test(sf.text) && !/조정/.test(sf.text) && g.selfDown === 0, `조정이 없을 때 오르면 — "${(sf.text || '').replace(/<[^>]+>/g, '')}" · 내려가는 것은 알리지 않는다`);

  const h = run(mk(), PRE59 + `
    var out = {}; cities(FOE, 1); G.factions[FOE].tl = titleOf(FOE); EVQ.length = 0; G.year = 200; var FL = off(G.factions[FOE].lord).n; out.fl = FL;
    cities(FOE, 20); titleTick(); out.emp = news(); out.court = G.court; out.cap = rankCap(ME); EVQ.length = 0; titleTick(); out.once = news().length;
    cities(FOE, 3); titleTick(); out.after = [courtOn(), G.court, news().length];      // 황제가 무너져도 조정은 돌아오지 않는다
    return out;`);
  const em = h.emp[0] || {};
  ok(h.emp.length === 1 && em.text.indexOf(h.fl) >= 0 && /황제를 칭했습니다/.test(em.text) && /한의 조정은 사라졌습니다/.test(em.text) && /모든 세력이 작위와 관계없이 끝까지 임명합니다/.test(em.text) && em.hold === 1 && h.court === 0 && h.cap === 12 && h.once === 0, `다른 세력이 황제를 칭하면 — "${(em.text || '').replace(/<[^>]+>/g, '')}"`);
  ok(!h.after[0] && h.after[1] === 0, '그 세력이 줄어들어도 조정은 돌아오지 않는다');

  const q = run(mk(), PRE59 + `
    var out = {}; G.aiOnly = true; cities(ME, 1); G.factions[ME].tl = '태수'; EVQ.length = 0; var n0 = G.log.length; cities(ME, 2); titleTick(); out.ai = [news().length, G.factions[ME].tl]; G.aiOnly = false;
    // 턴이 넘어갈 때 돈다(roundEnd)
    cities(ME, 4); EVQ.length = 0; roundEnd(); out.round = [G.factions[ME].tl, news().filter(function (e) { return /주목에 봉했습니다/.test(e.text); }).length];
    return out;`);
  ok(q.ai[0] === 0 && q.ai[1] === '자사', 'AI 끼리 도는 판에서는 알리지 않는다(적어만 둔다)');
  ok(q.round[0] === '주목' && q.round[1] === 1, '턴이 넘어갈 때(roundEnd) 살핀다');
}

console.log('H 새 판 · 옛 저장   I 레벨 올리기를 0.37 의 값으로(61)(59)');
{
  const h = run(mk(), `
    var out = { scen: [] };
    scenarioList().forEach(function (s) { newGame(0, 11, s.id); var bad = G.officers.filter(function (o) { return o.f >= 0 && o.st !== 'dead' && !isLord(o) && o.rk > rankCap(o.f); }).length;
      out.scen.push([s.id, G.year, courtOn(), G.court, bad, G.factions.filter(function (F, i) { return F.alive && F.tl !== titleOf(i); }).length]); });
    return out;`);
  ok(h.scen.length === 9 && h.scen.every(x => x[4] === 0 && x[5] === 0 && x[3] === (x[2] ? 1 : 0)), `아홉 시대 모두: 처음에 한계 위에 앉은 사람이 없고, 작위 · 조정을 적어 둔다 — 조정이 있는 시대 ${h.scen.filter(x => x[2]).map(x => x[0]).join(' · ')} / 없는 시대 ${h.scen.filter(x => !x[2]).map(x => x[0]).join(' · ')}`);
  ok(h.scen.filter(x => x[1] >= 220).every(x => !x[2]), '220년 뒤의 시대에는 조정이 없다');

  const s = run(mk(), PRE59 + `
    var out = {}; cities(ME, 1); var os = men(ME, 2); os.forEach(function (o) { o.merit = 5200; });
    G.court = 0; rankSet(os[0], 12, 'm'); G.court = 1;                                 // 0.38 에서 태수의 세력에 앉아 있던 대장군
    var j = JSON.parse(serialize()); delete j.court; j.factions.forEach(function (F) { delete F.tl; }); var n0 = 0;
    deserialize(JSON.stringify(j)); var o2 = off(os[0].id);
    out.old = [G.court, G.factions.filter(function (F, i) { return F.alive && F.tl !== titleOf(i); }).length, o2.rk, rankOf(o2), cmdCap(o2) > 9000];
    out.log = G.log.filter(function (x) { return /임명의 한계가 생겼습니다\\(v0\\.39\\)/.test(x.text || x.t || ''); }).map(function (x) { return x.text || x.t; });
    out.err = rankErr(off(os[1].id), 12, 'm').indexOf('왕이 되어야') >= 0;
    var s2 = serialize(); deserialize(s2); out.again = [G.court, G.factions[ME].tl, G.log.filter(function (x) { return /임명의 한계가 생겼습니다/.test(x.text || x.t || ''); }).length];
    return out;`);
  ok(s.old[0] === 1 && s.old[1] === 0 && s.old[2] === 12 && s.old[3] === 12 && s.old[4], '0.38 의 저장을 열면: 조정 · 작위를 적어 두고, 앉아 있던 대장군은 그대로다(지휘 한도도)');
  ok(s.log.length === 1 && /군주의 작위\(태수\)/.test(s.log[0]) && /중랑장 · 별가까지/.test(s.log[0]) && /이미 앉은 사람은 그대로/.test(s.log[0]) && s.err, `한 번 알린다 — "${s.log[0]}"`);
  ok(s.again[0] === 1 && s.again[1] === '태수' && s.again[2] === 1, '다시 저장하고 열면 그대로다(다시 알리지 않는다)');

  const s2 = run(mk(), `
    newGame(0, 11, '221'); var j = JSON.parse(serialize()); delete j.court; j.factions.forEach(function (F) { delete F.tl; }); deserialize(JSON.stringify(j));
    return [G.court, G.log.filter(function (x) { return /임명의 한계가 생겼습니다/.test(x.text || x.t || ''); }).length, rankCap(G.player)];`);
  ok(s2[0] === 0 && s2[1] === 0 && s2[2] === 12, '조정이 없는 시대(221년)의 옛 저장: 알리지 않는다 — 한계가 없으니');
}

// ---- 레벨 올리기를 전의 값으로(61) ----
console.log('I 레벨 올리기 — 0.37 의 값으로(61)');
{
  const u = run(mk(), PRE + `
    var out = { K: UP_K, K38: UP_K38 }; B0.plots.forEach(function (p) { p.fac = null; });
    put(B0, 0, 'market', 1); put(B0, 1, 'farm', 1); put(B0, 2, 'barracks', 1); put(B0, 3, 'smithy', 1); put(B0, 4, 'stable', 1);
    out.cost = ['market', 'farm', 'barracks', 'smithy', 'stable'].map(function (t) { return [upCost(t, 1), upCost(t, 2), upBuild(t, 1), upBuild(t, 2), upPol(t, 1), upPol(t, 2)].join('/'); });
    var os = idle(B0); os.forEach(function (o) { o.pol = 30; }); off(G.factions[ME].lord).pol = 30;      // 정치가 낮은 사람뿐이어도 된다
    B0.gold = 399; out.poor = upgradeErr(B0, 0); B0.gold = 5000; out.ok = [0, 1, 2, 3, 4].map(function (i) { return upgradeErr(B0, i); });
    var r1 = cmdUpgrade(B0, 0, [os[0].id]); out.lv2 = [r1.ok, 5000 - B0.gold, B0.plots[0].fac.up.need, r1.turns];
    var t = 0; while (B0.plots[0].fac.up && t < 40) { phaseStart(ME); t++; } out.done = [t, B0.plots[0].fac.lv];
    os[0].acted = false; var g1 = B0.gold, r2 = cmdUpgrade(B0, 0, [os[0].id]); out.lv3 = [r2.ok, g1 - B0.gold, B0.plots[0].fac.up.need];
    return out;`);
  ok(JSON.stringify(u.K) === '{"cost":{"def":[0,400,800],"market":[0,400,800],"farm":[0,400,800]},"build":{"def":[0,500,800],"market":[0,500,800],"farm":[0,500,800]},"pol":{"def":[0,0,0],"market":[0,0,0],"farm":[0,0,0]},"aiKeep":300}', '값: 모든 시설 금 400 · 800 / 공사량 500 · 800 / 정치 조건 없음 / AI 는 금 300 이 남으면 — 0.37 과 같다');
  ok(u.cost.every(x => x === '400/800/500/800/0/0'), `시장 · 농장 · 병영 · 대장간 · 마구간 모두 같은 값(${u.cost[0]})`);
  ok(/금이 부족합니다 \(400 필요\)/.test(u.poor) && u.ok.every(x => x === ''), `금 399 로는 못 올린다("${u.poor}") · 금만 되면 정치 30 인 사람뿐이어도 다섯 시설 모두 올릴 수 있다`);
  ok(u.lv2[0] && u.lv2[1] === 400 && u.lv2[2] === 500 && u.done[1] === 2 && u.done[0] === u.lv2[3], `시장 Lv1 → Lv2: 금 400 · 공사량 500 · 정치 30 인 한 사람이 ${u.done[0] * 10}일`);
  ok(u.lv3[0] && u.lv3[1] === 800 && u.lv3[2] === 800, 'Lv2 → Lv3: 금 800 · 공사량 800');

  const ai = run(mk(), PRE + `
    var out = {}, eb = facCities(FOE)[0];
    function reset(gold, pol) { eb.plots.forEach(function (p, i) { p.fac = { t: i === 0 ? 'barracks' : (i % 2 ? 'farm' : 'market'), lv: 1, done: true, hp: FAC_HP }; }); eb.gold = gold; eb.order = 90; eb.troops = 44000; eb.food = 9000000; G.factions[FOE].ap = 900;
      baseOfficers(eb).forEach(function (o) { o.acted = false; o.job = null; o.pol = pol; }); }
    function ups() { return eb.plots.filter(function (p) { return p.fac && p.fac.up; }).map(function (p) { return p.fac.t; }); }
    reset(699, 30); eb.troops = 46000; aiInternal(FOE); out.short = ups();
    reset(700, 30); eb.troops = 46000; aiInternal(FOE); out.rich = ups();
    return out;`);
  ok(ai.short.length === 0 && ai.rich.length === 1 && (ai.rich[0] === 'market' || ai.rich[0] === 'farm'), `다른 세력: 금 699 로는 올리지 않고 700(값 400 + 남길 300)이면 올린다 — 시장 · 농장부터, 정치 30 인 사람도 맡는다 [${ai.rich}]`);

  const sv = run(mk(), PRE + `
    var out = { fresh: G.up39 }; B0.plots.forEach(function (p) { p.fac = null; }); var eb = facCities(FOE)[0]; eb.plots.forEach(function (p) { p.fac = null; });
    function up(b, at, t, lv, need, prog) { put(b, at, t, lv); b.plots[at].fac.up = { prog: prog, need: need, rate: 100, by: [], t0: G.turn - 2 }; }
    up(B0, 0, 'market', 1, 2000, 300);       // 0.38 의 시장 Lv1 → 2 (금 3,000 을 냈다)
    up(B0, 1, 'barracks', 2, 2000, 600);     // 0.38 의 병영 Lv2 → 3 (금 4,000)
    up(B0, 2, 'farm', 2, 800, 100);          // 0.37 에서 시작한 농장 Lv2 → 3 (금 800) — 그대로
    up(B0, 3, 'farm', 1, 2000, 700);         // 0.38 의 농장 Lv1 → 2: 이미 한 공사(700)가 새 공사량(500)을 넘는다
    up(eb, 0, 'market', 2, 4000, 0);         // 다른 세력의 것도 맞춘다
    B0.gold = 1000; eb.gold = 1000;
    var j = JSON.parse(serialize()); delete j.up39; deserialize(JSON.stringify(j)); var b = G.bases[B0.id], e = G.bases[eb.id];
    out.need = [b.plots[0].fac.up.need, b.plots[1].fac.up.need, b.plots[2].fac.up.need, b.plots[3].fac.up.need, e.plots[0].fac.up.need]; out.prog = [b.plots[0].fac.up.prog, b.plots[3].fac.up.prog];
    out.gold = [b.gold - 1000, e.gold - 1000]; out.flag = G.up39;
    out.log = G.log.filter(function (x) { return /레벨 올리기를 전의 값으로 되돌렸습니다\\(v0\\.39\\)/.test(x.text || x.t || ''); }).map(function (x) { return x.text || x.t; });
    phaseStart(ME); out.after = [b.plots[3].fac.lv, !b.plots[3].fac.up, b.plots[0].fac.lv];
    var s2 = serialize(); deserialize(s2); out.again = [G.bases[B0.id].gold - b.gold, G.log.filter(function (x) { return /레벨 올리기를 전의 값으로/.test(x.text || x.t || ''); }).length];
    return out;`);
  ok(sv.fresh === 1, '새 판은 이미 되돌린 값이다(G.up39)');
  ok(JSON.stringify(sv.need) === '[500,800,800,500,800]' && JSON.stringify(sv.prog) === '[300,700]', `0.38 의 저장을 열면: 비싼 값으로 올리던 시설의 공사량이 새 값이 된다(시장 2,000 → 500 · 병영 2,000 → 800 · 0.37 에서 시작한 것은 그대로) — 이미 한 공사는 그대로 ${sv.need}`);
  ok(JSON.stringify(sv.gold) === JSON.stringify([2600 + 3200 + 2600, 7200]), `더 낸 금을 그 성에 돌려준다: 내 성 +${sv.gold[0]}(시장 2,600 · 병영 3,200 · 농장 2,600) · 다른 세력의 성 +${sv.gold[1]}`);
  ok(sv.log.length === 1 && /모든 시설 금 400 · 800, 정치 조건 없음/.test(sv.log[0]) && /올리던 시설 3곳/.test(sv.log[0]) && /더 낸 금 8,400/.test(sv.log[0]), `한 번 알린다 — "${sv.log[0]}"`);
  ok(sv.after[0] === 2 && sv.after[1] && sv.after[2] === 1, '이미 새 공사량을 넘긴 농장은 다음 턴에 Lv2 가 된다');
  ok(sv.again[0] === 0 && sv.again[1] === 1 && sv.flag === 1, '다시 저장하고 열면 그대로다(두 번 돌려주지 않는다)');
}

console.log('\nv39: ' + pass + ' pass, ' + fail + ' fail');
process.exit(fail ? 1 : 0);
