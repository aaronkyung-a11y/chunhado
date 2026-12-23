/* 큰 공사와 하늘의 일 (v0.50, 102 a). DOM 없음.
   ① 큰 공사 — 도시마다 한 번에 하나, 많아야 셋(도읍은 따로). 금과 병량을 크게 들이고 무장 한 사람이 끝날 때까지 맡는다.
      b.gp = { 갈래: 마친 턴 } · b.gw = { k, left, by, t0 } — 도시의 것이라 성을 빼앗으면 함께 넘어간다(짓던 것은 흩어진다. 도읍은 세력의 것이라 함락되면 사라진다).
   ② 하늘의 일 — 가뭄 · 홍수 · 메뚜기 · 역병 · 풍년. 달마다 많아야 하나, 한 주(州)나 물가의 몇 성에. b.sky = { k, u(끝나는 턴), m(수확에 곱하는 값) }.
      내 성이 들면 어떻게 할지 묻는다(역사의 갈림길과 같은 창). AI 는 형편대로 고른다. */
var GRAND_K = { on: typeof document !== 'undefined' ? 1 : 0, max: 3, up: 0.2, upMax: 5, stat: 70, food: 1.4, gold: 1.3, dur: 1.5, def: 1.1, keep: 0.5, study: 0.75, school: 2, schoolAge: 28, schoolCap: 92, capAp: 20, capCities: 8, aiFrom: 36, aiGold: 1.4, aiP: 30, halt: 4, fallLoy: 6, fallMor: 12 };
var GRANDS = [
  { id: 'canal', n: '수로', h: '渠', st: 'pol', gold: 6000, food: 8000, turns: 18, ds: '병량 수확 +40%. 가뭄과 홍수의 피해가 절반', done: '물길이 열려 마른 밭까지 물이 닿는다' },
  { id: 'market', n: '큰 저자', h: '市', st: 'pol', gold: 8000, food: 4000, turns: 18, ds: '달마다 금 수입 +30%', done: '사방의 장사꾼이 이 저자로 모여든다' },
  { id: 'store', n: '상평창', h: '倉', st: 'pol', gold: 5000, food: 10000, turns: 12, ds: '주둔 병사가 먹는 병량 절반. 재해가 들어도 치안이 내려가지 않는다', done: '창고마다 곡식이 천장에 닿는다' },
  { id: 'wall', n: '큰 성벽', h: '城', st: 'ldr', gold: 8000, food: 8000, turns: 18, ds: '최대 내구 +50%, 성의 방어 +10%', done: '성벽이 한 길 높아지고 해자가 깊어졌다' },
  { id: 'school', n: '태학', h: '學', st: 'int', gold: 9000, food: 3000, turns: 24, ds: '해마다 이 성의 젊은 무장 한 사람의 능력 +2. 여기서 하는 연구가 빨라진다(기간 −25%)', done: '글 읽는 소리가 새벽부터 담을 넘는다' },
  { id: 'capital', n: '도읍', h: '都', st: 'pol', gold: 20000, food: 20000, turns: 36, ds: '턴마다 행동력 +20. 우리 도시들의 치안이 저절로 내려가지 않고, 분기마다 신하들의 충성 +1', done: '종묘와 궁문이 서고, 이곳이 우리의 도읍이 되었다' }
];
function gpDef(k) { for (var i = 0; i < GRANDS.length; i++) if (GRANDS[i].id === k) return GRANDS[i]; return null; }
function gpHas(b, k) { return !!b && (k === 'capital' ? b.owner >= 0 && b.capF === b.owner : !!(b.gp && b.gp[k])); }      // 도읍은 세력의 것: 주인이 바뀌면 도읍이 아니다
function upkeepOf(b) { return Math.ceil(b.troops / (gpHas(b, 'store') ? 60 / GRAND_K.keep : 60)); }      // 열흘에 먹는 병량(셈은 여기 한 곳)
function gpCount(b) { var n = b.gp ? Object.keys(b.gp).length : 0; if (b.gw && b.gw.k !== 'capital') n++; return n; }
function capOf(f) { for (var i = 0; i < G.bases.length; i++) if (G.bases[i].owner === f && gpHas(G.bases[i], 'capital')) return G.bases[i]; return null; }
function gpDone(f) { var n = 0; facCities(f).forEach(function (b) { if (b.gp) n += Object.keys(b.gp).length; if (b.gw) n++; if (gpHas(b, 'capital')) n++; }); return n; }
function gpCost(f, d) { var k = Math.min(GRAND_K.upMax, 1 + GRAND_K.up * gpDone(f)); return { gold: Math.round(d.gold * k / 100) * 100, food: Math.round(d.food * k / 100) * 100 }; }      // 벌일수록 비싸진다
function gpTurns(d, o) { return Math.max(3, Math.round(d.turns * (1 + (85 - (o ? o[d.st] : 85)) / 75))); }
function gpFit(o, d) { return !!o && !isLord(o) && o[d.st] >= GRAND_K.stat; }
function gpFoe(b) { return enemyNear(b, GRAND_K.halt); }
function enemyNear(b, r) { for (var i = 0; i < G.units.length; i++) { var u = G.units[i]; if (u.f !== b.owner && u.type !== 'trans' && hdist(u.c, u.r, b.c, b.r) <= r && !pactOn(b.owner, u.f)) return true; } return false; }
function gpErr(b, k) {                                           // 벌일 수 없는 까닭(없으면 '')
  var d = gpDef(k), f = b ? b.owner : -1; if (!d || f < 0 || b.kind !== 'city') return '도시에서만 벌입니다'; if (gpHas(b, k)) return '이미 있습니다'; if (b.gw) return '다른 공사를 하고 있습니다';
  if (k === 'capital') { if (b.sz !== 'L') return '큰 도시에만 세웁니다'; if (capOf(f)) return '도읍은 하나입니다'; if (G.bases.some(function (q) { return q.owner === f && q.gw && q.gw.k === 'capital'; })) return '다른 성에 도읍을 세우고 있습니다'; if (facCities(f).length < GRAND_K.capCities) return '도시 ' + GRAND_K.capCities + '개부터'; }
  else if (gpCount(b) >= GRAND_K.max) return '한 성에 셋까지입니다';
  var c = gpCost(f, d); if (b.gold < c.gold) return '금이 모자랍니다'; if (b.food < c.food) return '병량이 모자랍니다'; if (gpFoe(b)) return '적이 가까이 있습니다'; return '';
}
function cmdGrand(b, k, oid) {
  var why = gpErr(b, k); if (why) return ERR(why); var d = gpDef(k), f = b.owner, os = getIdle(b, [oid]); if (!os || os.length !== 1) return ERR('맡을 무장을 고르세요'); var o = os[0], c = gpCost(f, d); if (!gpFit(o, d)) return ERR('맡을 만한 무장이 아닙니다');
  if (!needAP(f, AP.develop)) return ERR('행동력이 부족합니다'); b.gold -= c.gold; b.food -= c.food; useAP(f, AP.develop);
  var t = gpTurns(d, o); b.gw = { k: k, left: t, by: o.id, t0: G.turn, n: t, f: f }; o.job = { gp: k, b: b.id }; markActed([o], 30);
  logMsg(facName(f) + '군이 ' + b.n + '에서 ' + d.n + ' 공사를 벌였다', b.c, b.r, f, f === G.player ? 1 : 0); return { ok: true, turns: t, who: o.n };
}
function gpTick(f) {                                             // 세력의 차례가 올 때마다 하루치(열흘) 나아간다. 적이 곁에 있으면 멈춘다. 맡은 이가 떠나면 더디게 이어진다
  if (!GRAND_K.on) return; facCities(f).forEach(function (b) {
    var w = b.gw; if (w && w.f !== f) { b.gw = w = null; } if (!w || gpFoe(b)) return; var o = w.by >= 0 ? off(w.by) : null; if (!o || !o.job || o.job.gp !== w.k || !jobOf(o)) { w.by = -1; if (G.turn % 2) return; }
    if (--w.left > 0) return; gpFinish(b);
  });
}
function gpFinish(b) {
  var w = b.gw, d = gpDef(w.k), o = w.by >= 0 ? off(w.by) : null, f = b.owner; b.gw = null; if (d.id === 'capital') b.capF = f; else { if (!b.gp) b.gp = {}; b.gp[d.id] = G.turn; } if (o && o.job && o.job.gp === d.id) { o.job = null; o.acted = false; o.merit += 120; }
  if (d.id === 'wall') { var m = Math.round(MAX_DUR[b.sz] * GRAND_K.dur); b.dur += m - b.maxDur; b.maxDur = m; } if (d.id === 'capital' && typeof chrEv === 'function') chrEv('cap', b.id, f);
  logMsg(facName(f) + '군 ' + b.n + '의 ' + josa(d.n, '이가') + ' 섰다', b.c, b.r, f, f === G.player ? 2 : (d.id === 'capital' ? 1 : 0));
  if (f === G.player && !G.aiOnly) ev({ t: 'news', hold: 1, f: f, c: b.c, r: b.r, gp: d.id, text: '<b>' + b.n + '의 ' + josa(d.n, '이가') + ' 다 되었습니다</b> — ' + d.done + '. ' + d.ds });
}
function gpFall(b, old) {                                        // 성이 떨어졌다: 짓던 것은 흩어지고, 도읍이었으면 그 세력이 흔들린다
  if (b.gw) { var o = b.gw.by >= 0 ? off(b.gw.by) : null; if (o && o.job && o.job.gp) o.job = null; b.gw = null; }
  if (b.capF === old && old >= 0) { delete b.capF; if (dipFac(old)) { facOfficers(old).forEach(function (o) { if (!isLord(o) && !bondOf(o)) o.loy = clamp(o.loy - GRAND_K.fallLoy, 10, 100); }); facUnits(old).forEach(function (u) { u.morale = clamp(u.morale - GRAND_K.fallMor, 0, 100); }); logMsg(facName(old) + '군의 도읍 ' + josa(b.n, '이가') + ' 떨어졌다', b.c, b.r, old, 2); } }
}
function gpYear() {                                              // 태학: 해마다 한 사람
  if (!GRAND_K.on) return; G.bases.forEach(function (b) { if (b.owner < 0 || !gpHas(b, 'school')) return; var L = baseOfficers(b).filter(function (o) { var a = ageOf(o); return o.by && a >= 12 && a <= GRAND_K.schoolAge; }), o = L.length ? L[Math.floor(rnd() * L.length)] : null; if (!o) return;
    var k = [['int', '지력'], ['pol', '정치'], ['ldr', '통솔'], ['war', '무력']].sort(function (x, y) { return o[y[0]] - o[x[0]]; }).filter(function (q) { return o[q[0]] < GRAND_K.schoolCap; })[0]; if (!k) return; o[k[0]] = Math.min(GRAND_K.schoolCap, o[k[0]] + GRAND_K.school);
    if (b.owner === G.player) logMsg(b.n + ' 태학 — ' + o.n + '의 ' + k[1] + ' +' + GRAND_K.school, b.c, b.r, b.owner, 1); }); }
function gpQuarter() { if (!GRAND_K.on) return; for (var f = 0; f < G.factions.length; f++) if (dipFac(f) && capOf(f)) facOfficers(f).forEach(function (o) { if (!isLord(o) && o.loy < 100) o.loy++; }); }
/* AI: 넉넉하고 조용한 성에서 하나씩. 도읍 → 앞쪽 성은 성벽 → 뒤쪽은 수로 · 저자 · 상평창 · 태학 */
function aiGrand(f) {
  if (!GRAND_K.on || G.turn < GRAND_K.aiFrom || G.xun !== 0 || rnd() * 100 >= GRAND_K.aiP || G.factions[f].ap < AP.develop + 20) return 0; var cs = aiCities(f), run = facCities(f).filter(function (b) { return b.gw; }).length; if (cs.length < 3 || run >= (cs.length >= 12 ? 2 : 1)) return 0;
  var L = []; cs.forEach(function (b) { if (b.gw || enemyNear(b, 8) || idleOfficers(b).length < 3) return; var fr = aiIsFront(f, b); (fr ? ['capital', 'wall', 'canal'] : ['capital', 'canal', 'market', 'store', 'school']).forEach(function (k, i) { if (gpErr(b, k)) return; var d = gpDef(k), c = gpCost(f, d); if (b.gold < c.gold * GRAND_K.aiGold || b.food < c.food * GRAND_K.aiGold) return; var os = idleOfficers(b).filter(function (o) { return gpFit(o, d); }).sort(function (x, y) { return y[d.st] - x[d.st]; }); if (os.length) L.push({ b: b, k: k, o: os[0], s: (k === 'capital' ? 100 : 10 - i) + rnd() * 5 + Math.min(4, b.gold / 20000) }); }); });
  if (!L.length) return 0; L.sort(function (x, y) { return y.s - x.s || x.b.id - y.b.id; }); return cmdGrand(L[0].b, L[0].k, L[0].o.id).ok ? 1 : 0;
}
/* ---------- 하늘의 일 ---------- */
var SKY_K = { on: typeof document !== 'undefined' ? 1 : 0, from: 15, gap: 24, dry: 0.4, dryC: 0.7, loc: 0.6, good: 1.6, goodShare: 1.3, dryOrd: 10, floOrd: 8, locOrd: 8, plaOrd: 6, goodOrd: 8, floFood: 0.25, floDur: 0.2, locFood: 0.2, plaMen: 0.1, plaMor: 15, spread: 35, relief: 0.12, tax: 0.5 };
var SKY = { dry: { n: '가뭄', h: '旱', bad: 1, p: { 5: 8, 6: 16, 7: 12 } }, flood: { n: '홍수', h: '水', bad: 1, p: { 6: 12, 7: 18, 8: 10 } }, locust: { n: '메뚜기', h: '蝗', bad: 1, p: { 8: 12, 9: 9 } }, plague: { n: '역병', h: '疫', bad: 1, p: { 11: 8, 12: 11, 1: 11, 2: 8 } }, good: { n: '풍년', h: '豊', bad: 0, p: { 7: 18, 8: 24 } } };
function skyOf(b) { return b && b.sky && b.sky.u >= G.turn ? b.sky : null; }
function skyFood(b) { var s = skyOf(b); return s ? s.m : 1; }
function skyGold(b) { return b.tax && b.tax >= G.turn ? SKY_K.tax : 1; }
function skyHarvest() { var m = (10 - G.month + 12) % 12; return G.turn - G.xun + (m || 12) * 3; }      // 다가오는 10월 상순의 턴
function skyWater(b) { return isPort(b); }
function skySpots(k) {                                           // 그 일이 들 곳: [거점 …]
  var cs = G.bases.filter(function (b) { return b.kind === 'city' && b.owner >= 0 && !skyOf(b) && !(b.skyT > G.turn - SKY_K.gap && SKY[k].bad); }), L = k === 'flood' ? cs.filter(skyWater) : cs, c = L.length ? L[Math.floor(rnd() * L.length)] : null; if (!c) return [];
  if (k === 'plague') return [c]; if (k === 'flood') return L.filter(function (b) { return b === c || (ZHOU_OF[b.n] === ZHOU_OF[c.n] && hdist(b.c, b.r, c.c, c.r) <= 26); }).sort(function (x, y) { return hdist(x.c, x.r, c.c, c.r) - hdist(y.c, y.r, c.c, c.r); }).slice(0, 3);
  return L.filter(function (b) { return ZHOU_OF[b.n] === ZHOU_OF[c.n]; }); }
function skyOrd(b, d) { if (gpHas(b, 'store')) return 0; var v = Math.min(b.order, d); b.order -= v; return v; }
/* 한 성에 드는 일. how: 'open' 창고를 연다 · 'tax' 세금을 덜어 준다 · 'dike' 둑 · 'med' 약 · 'shut' 성문을 닫는다 · 'share' 나눈다 · '' 버틴다 → 잃은 것 { f, m, o } */
function skyHit(b, k, how) {
  var r = { f: 0, m: 0, o: 0, d: 0 }, K = SKY_K, cn = gpHas(b, 'canal'), v; b.skyT = G.turn; b.sky = { k: k, u: skyHarvest(), m: 1 };
  if (k === 'dry') { b.sky.m = cn ? K.dryC : K.dry; if (how !== 'open') r.o = skyOrd(b, how === 'tax' ? K.dryOrd / 2 : K.dryOrd); }
  else if (k === 'locust') { b.sky.m = K.loc; r.f = Math.round(b.food * K.locFood); if (how !== 'open') r.o = skyOrd(b, how === 'tax' ? K.locOrd / 2 : K.locOrd); }
  else if (k === 'flood') { b.sky.u = G.turn + 8; v = cn ? 0.5 : 1; if (how === 'dike') v *= 0.3; r.f = Math.round(b.food * K.floFood * v); r.d = Math.round(b.dur * K.floDur * v); b.dur -= r.d; if (how !== 'dike') r.o = skyOrd(b, K.floOrd); }
  else if (k === 'plague') { b.sky.u = G.turn + 5; r.m = Math.round(b.troops * K.plaMen * (how === 'med' ? 0.5 : 1)); b.troops -= r.m; b.morale = clamp(b.morale - K.plaMor * (how === 'med' ? 0.5 : 1), 10, 100); b.morale = Math.round(b.morale); if (how !== 'med') r.o = skyOrd(b, K.plaOrd); if (!how) b.sky.sp = 1; }
  else if (k === 'good') { b.sky.m = how === 'share' ? K.goodShare : K.good; b.order = Math.min(100, b.order + (how === 'share' ? 18 : K.goodOrd)); }
  b.food = Math.max(0, b.food - r.f); return r;
}
function skyRelief(b) { return Math.max(500, Math.round(b.food * SKY_K.relief / 100) * 100); }
function skyPay(b, how) { if (how === 'open') { b.food = Math.max(0, b.food - skyRelief(b)); b.order = Math.min(100, b.order + 5); } else if (how === 'tax' || how === 'shut') b.tax = G.turn + 8; else if (how === 'dike') { b.gold = Math.max(0, b.gold - 1000); b.dike = G.turn + 180; } else if (how === 'med') b.gold = Math.max(0, b.gold - 800); }
function skyAi(b, k) { return k === 'good' ? '' : k === 'flood' ? (b.gold > 4000 ? 'dike' : '') : k === 'plague' ? (b.gold > 3000 ? 'med' : '') : (b.food > 12000 ? 'open' : (b.gold > 5000 ? 'tax' : '')); }
function skyNames(L) { var n = L.map(function (i) { return G.bases[i].n; }); return n.length > 4 ? n.slice(0, 3).join(' · ') + ' 등 ' + n.length + '성' : n.join(' · '); }
function skyMine(x) { return x.L.filter(function (i) { return G.bases[i].owner === G.player; }); }
function skyDo(x, how) {                                         // 고른 대로 내 성들에 → 잃은 것의 글
  var s = { f: 0, m: 0, o: 0, d: 0 }, L = skyMine(x), e = [], n = L.length; L.forEach(function (i) { var b = G.bases[i]; skyPay(b, how); var r = skyHit(b, x.k, how); s.f += r.f; s.m += r.m; s.o += r.o; s.d += r.d; });
  if (x.k === 'dry') e.push('10월 수확까지 병량 ×' + (L.every(function (i) { return gpHas(G.bases[i], 'canal'); }) ? SKY_K.dryC : SKY_K.dry)); if (x.k === 'locust') e.push('10월 수확까지 병량 ×' + SKY_K.loc); if (x.k === 'good') e.push('10월 수확까지 병량 ×' + (how === 'share' ? SKY_K.goodShare : SKY_K.good));
  if (s.f) e.push('병량 −' + nf(s.f)); if (s.d) e.push('내구 −' + nf(s.d)); if (s.m) e.push('병사 ' + nf(s.m) + '명을 잃었다'); if (s.o) e.push('치안 −' + Math.round(s.o / n) + (n > 1 ? '(성마다)' : '')); if (how === 'tax' || how === 'shut') e.push('90일 동안 금 수입 절반'); return e;
}
function skyBad(id, k, h, pic, n, text, say, opts) { return { id: id, pic: pic, n: n, h: h, rep: 1, sky: k, who: function () { return null; }, text: text, say: say, opts: opts }; }
function skyLet(x, t, s, r) { return { k: 'no', t: t, s: s, ai: 10, go: function () { return { t: r, e: skyDo(x, '') }; } }; }
function skyAdv() { var a = facAdv(G.player), L = off(G.factions[G.player].lord); return a ? a.n : L.n; }
function skyFoodOpts(x, r1) {
  var L = skyMine(x), sum = 0; L.forEach(function (i) { sum += skyRelief(G.bases[i]); }); return [
    { k: 'open', t: '창고를 열어 나누어 준다', s: '병량 −' + nf(sum) + ' · 치안이 내려가지 않고 +5', ai: 50, go: function () { return { t: r1, e: skyDo(x, 'open').concat(['나누어 준 병량 −' + nf(sum), '치안 +5']) }; } },
    { k: 'tax', t: '세금을 덜어 준다', s: '90일 동안 금 수입 절반 · 치안은 조금만 내려간다', ai: 30, go: function () { return { t: '거두는 관리들이 빈 수레로 돌아왔다. 백성들은 떠나지 않고 밭을 갈아엎었다.', e: skyDo(x, 'tax') }; } },
    skyLet(x, '아끼고 버틴다', '치안이 내려간다', '성문 밖에 사람들이 모였다가 흩어졌다. 몇 마을은 다시 불이 켜지지 않았다.')]; }
var SKYEV = [
  skyBad('sky_dry', 'dry', '大旱', 'sky_dry', '큰 가뭄', function (x) { return '석 달째 비가 없다. ' + skyNames(skyMine(x)) + '의 논이 거북 등처럼 갈라졌다. 올가을 거둘 것이 많지 않다.'; }, function () { return [skyAdv(), '하늘을 탓하기 전에 창고를 먼저 보셔야 합니다.']; }, function (x) { return skyFoodOpts(x, '창고 앞에 줄이 늘어섰다. 한 노인이 됫박을 받아 들고 성루를 향해 절했다.'); }),
  skyBad('sky_loc', 'locust', '蝗災', 'sky_loc', '메뚜기 떼', function (x) { return '누런 구름이 땅으로 내려앉았다. ' + skyNames(skyMine(x)) + '의 들에 푸른 것이 남지 않았고, 창고의 곡식까지 축났다.'; }, function () { return [skyAdv(), '사람이 막을 수 있는 것은 메뚜기가 아니라 그다음에 오는 굶주림입니다.']; }, function (x) { return skyFoodOpts(x, '남은 곡식을 성 안팎에 나누었다. 겨울을 날 만큼은 아니어도 떠나는 사람은 없었다.'); }),
  skyBad('sky_flood', 'flood', '洪水', 'sky_flood', '큰물', function (x) { return '사흘 밤낮 내린 비에 강이 넘쳤다. ' + skyNames(skyMine(x)) + '의 성벽 아래까지 물이 찼고, 곡식 창고의 바닥이 젖는다.'; }, function () { return [skyAdv(), '물은 기다려 주지 않습니다. 지금 사람을 풀어야 합니다.']; }, function (x) { var n = skyMine(x).length, r = n * 1000, ok = skyMine(x).every(function (i) { return G.bases[i].gold >= 1000; }), out = [];
    if (ok) out.push({ k: 'dike', t: '사람을 풀어 둑을 쌓는다', s: '금 −' + nf(r) + ' · 피해가 크게 줄고 다섯 해 동안 물이 넘지 않는다', ai: 60, go: function () { return { t: '군사와 백성이 한 줄로 서서 흙 가마니를 날랐다. 새벽에 물이 둑 아래에서 멈추었다.', e: ['금 −' + nf(r)].concat(skyDo(x, 'dike')) }; } });
    out.push(skyLet(x, '물이 빠지기를 기다린다', '병량과 내구를 잃고 치안이 내려간다', '물이 빠진 자리에 뻘이 한 자나 쌓였다.')); return out; }),
  skyBad('sky_pla', 'plague', '疫病', 'sky_pla', '번지는 병', function (x) { return skyNames(skyMine(x)) + '의 군영에서 열병이 돈다. 아침마다 일어나지 못하는 자가 늘고, 우물가에 사람이 없다.'; }, function () { return [skyAdv(), '곁의 성으로 번지기 전에 손을 써야 합니다.']; }, function (x) { var b = G.bases[skyMine(x)[0]], out = [];
    if (b.gold >= 800) out.push({ k: 'med', t: '의원과 약을 보낸다', s: '금 −800 · 잃는 병사가 절반 · 번지지 않는다', ai: 60, go: function () { return { t: '약 달이는 연기가 성 위로 오래 올랐다. 보름이 지나자 우물가에 다시 사람이 모였다.', e: ['금 −800'].concat(skyDo(x, 'med')) }; } });
    out.push({ k: 'shut', t: '성문을 닫아건다', s: '90일 동안 금 수입 절반 · 번지지 않는다', ai: 30, go: function () { return { t: '성문에 빗장이 걸렸다. 병은 성벽을 넘지 못했으나 장사꾼도 넘지 못했다.', e: skyDo(x, 'shut') }; } });
    out.push(skyLet(x, '지나가기를 기다린다', '병사를 잃고 곁의 성으로 번질 수 있다', '수레가 밤마다 성문을 나갔다.')); return out; }),
  skyBad('sky_good', 'good', '豊年', 'sky_good', '풍년', function (x) { return '비가 때맞추어 오고 바람이 순했다. ' + skyNames(skyMine(x)) + '의 들이 누렇게 물결친다. 노인들도 이런 해는 드물다 한다.'; }, function () { return [skyAdv(), '좋은 해에 쌓은 것이 나쁜 해를 넘기게 합니다.']; }, function (x) { return [
    { k: 'keep', t: '창고를 채운다', s: '10월 수확까지 병량 +60% · 치안 +8', ai: 60, go: function () { return { t: '달구지가 밤낮으로 성문을 드나들었다. 창고지기가 새 자물쇠를 샀다.', e: skyDo(x, 'keep').concat(['치안 +8']) }; } },
    { k: 'share', t: '백성과 나눈다', s: '10월 수확까지 병량 +30% · 치안 +18', ai: 40, go: function () { return { t: '마을마다 북소리가 났다. 아이들이 떡을 들고 성벽 아래를 뛰어다녔다.', e: skyDo(x, 'share').concat(['치안 +18']) }; } }]; })
];
var SKYEV_OF = { dry: 'sky_dry', locust: 'sky_loc', flood: 'sky_flood', plague: 'sky_pla', good: 'sky_good' };
function skyMonth() {
  if (!SKY_K.on || G.over) return; var i, b; G.bases.forEach(function (q) { if (q.sky && q.sky.u < G.turn) { if (q.sky.sp) skySpread(q); q.sky = null; } }); if (G.turn < SKY_K.from) return;
  var H = histOf(), keys = Object.keys(SKY), k = null, v = rnd() * 100, last = G.skyL && G.skyL[0] === 'dry' && G.turn - G.skyL[1] < 12; for (i = 0; i < keys.length && !k; i++) { var p = SKY[keys[i]].p[G.month] || 0; if (keys[i] === 'locust' && last) p *= 3; v -= p; if (v < 0 && p) k = keys[i]; }
  if (!k) return; var L = skySpots(k).filter(function (q) { return !(k === 'flood' && q.dike > G.turn); }); if (!L.length) return; var mine = !G.aiOnly && L.some(function (q) { return q.owner === G.player; }); if (mine && H.ask) return;
  G.skyL = [k, G.turn]; var x = { f: G.player, k: k, L: L.map(function (q) { return q.id; }) }; L.forEach(function (q) { if (mine && q.owner === G.player) return; var how = skyAi(q, k); skyPay(q, how); skyHit(q, k, how); });
  var c = L[0]; logMsg(SKY[k].n + ' — ' + (k === 'plague' || k === 'flood' ? skyNames(x.L) : ZHOU[ZHOU_OF[c.n]] + ' ' + skyNames(x.L)), c.c, c.r, -1, mine ? 2 : 0); if (mine) H.ask = { id: SKYEV_OF[k], x: x, turn: G.turn };
}
function skySpread(b) { var L = ADJ[b.id].map(function (e) { return G.bases[e.to]; }).filter(function (q) { return q.kind === 'city' && q.owner >= 0 && !skyOf(q) && !(q.skyT > G.turn - SKY_K.gap); }); if (!L.length || rnd() * 100 >= SKY_K.spread) return; var q = L[Math.floor(rnd() * L.length)], r = skyHit(q, 'plague', skyAi(q, 'plague')); logMsg('역병이 ' + b.n + '에서 ' + q.n + '까지 번졌다 — 병사 ' + nf(r.m) + '명을 잃었다', q.c, q.r, q.owner, q.owner === G.player ? 2 : 0); }
