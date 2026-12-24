# -*- coding: utf-8 -*-
"""v0.54 신무장의 자리 — 규칙(core · data · bios).
   요청(12-24 21:35): "a,d 로 하고 신무장 메뉴를 메인으로 빼서 시나리오와 전혀 독립적으로 운영되어야한다."  a = 신무장이 군주로 · d = 소속 고르기
   신무장 하나에 자리(at)를 적어 둔다: lord 군주(세력을 세운다 — home 본거지 · col 세력의 색) · me 내가 고른 군주의 부하 · serve 다른 군주(to)의 부하 · free 재야. 쉬는 사람은 on: false.
   시대와는 아무 상관이 없다. 새 판을 만들 때(와 군주를 고르는 창에서) custScen 이 그 시대의 자료에 신무장을 얹은 '새 시대 자료'를 만들어 newGame 이 여느 세력 · 무장처럼 펼친다"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("var CUSTOM_K = { n: 30, sum: 400, lo: 30, hi: 100, apt: 10, age: 25, life: [60, 75] };", """var CUSTOM_K = { n: 30, sum: 400, lo: 30, hi: 100, apt: 10, age: 25, life: [60, 75], lords: 5, mates: 4, mateMax: 84, calm: 36,
  start: [[219, [18000, 3500, 34000, 2500]], [200, [14000, 2500, 24000, 2000]], [0, [10000, 1800, 18000, 1500]]] };
/* v0.54: lords 한 판에 나오는 신무장 군주의 수 · mates 부하가 이보다 적으면 둘레의 재야가 따라나서 채운다(가장 높은 능력이 mateMax 까지인 사람) · calm 새로 선 세력은 이 턴까지 다른 세력과 서로 성을 치지 않는다(내가 그 군주면 초반 보호가 이만큼)
   start 시대가 [해]부터면 [병력, 금, 병량, 군마]로 시작한다
   세력의 색(먹 · 주황 · 연두 · 하늘 · 보라 · 분홍 · 남색 · 청록 · 자주 · 금) — 고르지 않으면 그 시대의 세력들과 가장 다른 색 */
var CUSTOM_COL = ['#2b2b2b', '#dd7a22', '#8bb43a', '#5bb5d6', '#7a3fa0', '#e08aa6', '#27408b', '#0f8f7d', '#8e1f4f', '#d4a514'];""")
d.rep("var GAME_VERSION = 'v0.53'", "var GAME_VERSION = 'v0.54'")
d.save()

c = F('src/core.js')
# 색의 먹빛: 한 색에도 쓸 수 있게 뺀다
c.rep("""    var c = S.factions[i].color, v = parseInt(c.slice(1), 16), r = (v >> 16) & 255, g = (v >> 8) & 255, b = v & 255;
    r = Math.round(r * 0.80 + 104 * 0.20); g = Math.round(g * 0.80 + 98 * 0.20); b = Math.round(b * 0.80 + 88 * 0.20);
    S.factions[i].color = '#' + ((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1);
  }
  return S;
}""", """    S.factions[i].color = inkTint(S.factions[i].color);
  }
  return S;
}
function inkTint(c) {
  var v = parseInt(c.slice(1), 16), r = (v >> 16) & 255, g = (v >> 8) & 255, b = v & 255;
  r = Math.round(r * 0.80 + 104 * 0.20); g = Math.round(g * 0.80 + 98 * 0.20); b = Math.round(b * 0.80 + 88 * 0.20);
  return '#' + ((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1);
}""")
# 새 판
c.rep("function newGame(playerFaction, seed, scen, life, diff) {", "function newGame(playerFaction, seed, scen, life, diff, cust) {      // v0.54: cust = 함께 나오는 신무장들(군주 · 다른 군주의 부하 · 재야 — '내 부하'는 판이 선 뒤 customAdd 가 넣는다)\n ")
c.rep("  scenarioUse(scen);\n  G = {\n", "  seed = (seed === undefined ? (Date.now() & 0x7fffffff) : seed) | 0;\n  scenarioUse(scen); if (cust && cust.length) SCENARIO = custScen(SCENARIO, cust, seed);\n  G = {\n")
c.rep("turn: 1, seed: (seed === undefined ? (Date.now() & 0x7fffffff) : seed) | 0,", "turn: 1, seed: seed,")
c.rep("    if (sf.tt) G.factions[i].tt = sf.tt; ", "    if (sf.cust) { G.factions[i].cust = 1; G.factions[i].desc = sf.desc; }      // v0.54: 신무장이 세운 세력(시대의 자료에는 없으니 소개도 판에 적어 둔다)\n    if (sf.tt) G.factions[i].tt = sf.tt; ")
c.rep("    lifeInit(o, so);\n    if (o.f >= 0) {\n", "    lifeInit(o, so);\n    if (so.cust) { o.cust = 1; o.grown = 1; if (so.sex) o.sex = so.sex; }      // v0.54\n    if (o.f >= 0) {\n")
c.rep("  phaseStart(G.player);\n  REPORT = [];\n  return G;\n", "  phaseStart(G.player);\n  REPORT = [];\n  if (SCENARIO.cust) scenarioUse(scen);                             // v0.54: 판이 선 뒤에는 본래의 시대 자료로(세이브를 열었을 때와 같게)\n  return G;\n")
# 새로 선 세력의 한 해: 다른 AI 가 먼저 치지도, 항복을 받지도 않는다
c.rep("  if (pactOn(f, owner)) return false;                              // v0.14: 협정을 맺은 세력은 치지 않는다\n", "  if (pactOn(f, owner)) return false;                              // v0.14: 협정을 맺은 세력은 치지 않는다\n  if (custCalm(owner) || (custCalm(f) && !(owner === G.player && G.peace && G.peace.broken[f]))) return false;      // v0.54: 신무장이 막 세운 세력 — 첫 한 해는 남도 치지 않고, 저도 빈 성만 차지한다(내가 먼저 치면 내게는 되갚는다)\n")
c.rep("/* AI 세력 f 가 owner 의 거점·시설을 '먼저' 쳐도 되는가 */", "function custCalm(f) { var F = G.factions[f]; return !!F && !!F.cust && f !== G.player && G.turn <= CUSTOM_K.calm; }      // v0.54: AI 가 이끄는 신무장의 세력이 아직 첫 한 해인가\n/* AI 세력 f 가 owner 의 거점·시설을 '먼저' 쳐도 되는가 */")
c.rep("  if (facCities(t).length > K.yieldCities || ", "  if (custCalm(t) || facCities(t).length > K.yieldCities || ")
c.rep("  G.peace = { until: 1 + peaceTurns(G.player), broken: {}, v: 2 };", "  G.peace = { until: 1 + (G.factions[G.player] && G.factions[G.player].cust ? CUSTOM_K.calm : peaceTurns(G.player)), broken: {}, v: 2 };")
# 신무장 다듬기: 자리
c.rep("  o.sex = /^n37f/.test(o.por) ? 'f' : 'm';\n  return o;\n}", """  o.sex = /^n37f/.test(o.por) ? 'f' : 'm';
  o.at = /^(lord|me|serve|free)$/.test(x.at || '') ? x.at : 'me';                                                        // v0.54: 자리(0.37 ~ 0.53 에 만든 사람은 '내 부하')
  if (o.at === 'serve') { var to = typeof x.to === 'string' ? x.to.replace(/[<>&"']/g, '').slice(0, 6) : ''; if (to && to !== n) o.to = to; else o.at = 'free'; }
  if (o.at === 'lord') { var hi = typeof x.home === 'string' ? baseByName(x.home) : -1; o.home = hi >= 0 && MAPDATA.bases[hi].k !== 'gate' ? x.home : ''; o.col = CUSTOM_COL[x.col] ? +x.col : -1; }
  return o;
}
/* ---------- v0.54 신무장의 자리 ----------
   custOn(defs, S)  그 시대에 나올 신무장들(쉬는 사람 · 그 시대에 이름이 이미 있는 사람 · 겹친 이름은 뺀다)
   custScen(S, defs, seed)  시대 자료 S 에 신무장을 얹은 새 자료(S 는 건드리지 않는다). 세력은 맨 뒤에, 사람도 맨 뒤에 붙으므로 본래의 번호는 그대로다.
     군주   본거지(home)가 비어 있거나 '둘 이상을 가진 세력의 본거지가 아닌 성'이면 거기서, 아니면 가장 가까운 그런 성에서 일어선다(고르지 않았으면 빈 성 → 큰 성 → 가장 큰 세력의 성).
            성을 내준 세력의 사람들은 그 세력의 가까운 성으로 옮긴다. 부하가 mates 보다 적으면 둘레의 재야가 따라나선다
     부하   그 이름의 세력 → 뒤를 이은(또는 앞선) 집안의 세력 → 없으면 재야
     재야   판의 씨앗으로 정한 도시에 숨어 있다(탐색으로 찾는다) */
function custOn(defs, S) {
  var used = {}, out = []; S.officers.forEach(function (o) { used[o.n] = 1; });
  (defs || []).forEach(function (q) { if (!q || q.on === false || out.length >= CUSTOM_K.n) return; var x = customClean(q); if (!x || used[x.n]) return; used[x.n] = 1; out.push(x); });
  return out;
}
function custDist(a, b) { var dx = Math.sqrt(3) * (a.c - b.c + 0.5 * ((a.r & 1) - (b.r & 1))), dy = 1.5 * (a.r - b.r); return dx * dx + dy * dy; }
function custHome(S, x) {
  var own = {}, L = [], B = MAPDATA.bases, h = x.home ? B[baseByName(x.home)] : null;
  S.factions.forEach(function (f) { f.cities.forEach(function (n, j) { own[n] = { cap: j === 0, n: f.cities.length }; }); });
  B.forEach(function (b) { var o = own[b.n]; if (b.k !== 'gate' && (!o || !o.cap)) L.push({ n: b.n, d: h ? custDist(b, h) : 0, e: o ? 1 : 0, z: -(MAX_DUR[b.sz] || 0), w: o ? -o.n : 0, k: strHash(x.n + '|' + b.n) >>> 0 }); });
  L.sort(function (a, b) { return (a.d - b.d) || (a.e - b.e) || (a.z - b.z) || (a.w - b.w) || (a.k - b.k); });
  return L.length ? L[0].n : '';
}
function custColor(S, x) {
  if (x.col >= 0) return inkTint(CUSTOM_COL[x.col]);
  function rgb(c) { var v = parseInt(c.slice(1), 16); return [(v >> 16) & 255, (v >> 8) & 255, v & 255]; }
  var best = '', bd = -1; CUSTOM_COL.forEach(function (c0) {
    var c = inkTint(c0), a = rgb(c), m = 1e9; S.factions.forEach(function (f) { var b = rgb(f.color), dr = a[0] - b[0], dg = a[1] - b[1], db = a[2] - b[2]; m = Math.min(m, 2 * dr * dr + 4 * dg * dg + 3 * db * db); });
    if (m > bd) { bd = m; best = c; }
  }); return best;
}
function custFac(S, to) {                                              // 그 이름의 세력 → 같은 집안의 세력(없으면 -1)
  var i, h = houseName(to); for (i = 0; i < S.factions.length; i++) if (S.factions[i].n === to) return i;
  for (i = 0; i < S.factions.length; i++) if (!S.factions[i].cust && ((S.factions[i].house || houseName(S.factions[i].n)) === h || (S.factions[i].anc || []).indexOf(to) >= 0)) return i;
  return -1;
}
function custScen(S0, defs, seed) {
  var L = custOn(defs, S0).filter(function (x) { return x.at !== 'me'; }), K = CUSTOM_K, S, k, i;
  if (!L.length) return S0;
  S = { cust: 1, _tint: 1 }; for (k in S0) if (S[k] === undefined) S[k] = S0[k];
  S.factions = S0.factions.map(function (f) { var g = {}, q; for (q in f) g[q] = f[q]; g.cities = f.cities.slice(); return g; });
  S.officers = S0.officers.slice();
  function edit(i, v) { var g = {}, q; for (q in S.officers[i]) g[q] = S.officers[i][q]; for (q in v) g[q] = v[q]; S.officers[i] = g; }      // 본래의 자료를 건드리지 않게 베껴서 고친다
  function so(x, f, c, st) {
    var h = strHash('cust|' + x.n) >>> 0, by = S.year - K.age + 1, o = { n: x.n, ldr: x.ldr, war: x.war, int: x.int, pol: x.pol, cha: x.cha, apt: x.apt, sk: x.sk, por: x.por, f: f, c: c, y: S.year,
      by: by, dy: by + K.life[0] + h % (K.life[1] - K.life[0] + 1), dm: 1 + (h >>> 8) % 12, cust: 1 };
    if (st) o.st = st; if (x.sex === 'f') o.sex = 'f'; return o;
  }
  var lords = L.filter(function (x) { return x.at === 'lord'; }).slice(0, K.lords), add = [], cnt = {};
  lords.forEach(function (x) {
    var home = custHome(S, x), from = -1, st = K.start.filter(function (q) { return S.year >= q[0]; })[0][1]; if (!home) return;
    S.factions.forEach(function (f, i) { if (f.cities.indexOf(home) > 0) from = i; });
    if (from >= 0) {                                                   // 남의 성이면 떼어 받는다: 거기 있던 사람들은 그 세력의 가장 가까운 성으로
      var F = S.factions[from], hb = MAPDATA.bases[baseByName(home)]; F.cities.splice(F.cities.indexOf(home), 1);
      var nx = F.cities.slice().sort(function (a, b) { return custDist(MAPDATA.bases[baseByName(a)], hb) - custDist(MAPDATA.bases[baseByName(b)], hb); })[0];
      for (var i = 0; i < S.officers.length; i++) if (S.officers[i].f === from && S.officers[i].c === home) edit(i, { c: nx });
    }
    var fi = S.factions.length; cnt[fi] = 0;
    S.factions.push({ n: x.n, color: custColor(S, x), cities: [home], house: x.n, anc: [], start: st.slice(), cust: 1,
      desc: (from >= 0 ? S.factions[from].n + '에게서 ' + josa(home, '을를') + ' 얻어 따로 섰다.' : '빈 성 ' + home + '에 깃발을 올렸다.') + ' 이름 없던 사람이 천하에 뜻을 둔다.' });
    add.push(so(x, fi, home));
  });
  L.forEach(function (x) {
    if (x.at === 'lord') return;
    var f = x.at === 'serve' ? custFac(S, x.to) : -1, C;
    if (f >= 0) { add.push(so(x, f, S.factions[f].cities[0])); if (cnt[f] !== undefined) cnt[f]++; return; }
    C = MAPDATA.bases.filter(function (b) { return b.k !== 'gate'; }); add.push(so(x, -1, C[(strHash(x.n + '|' + (seed || 0)) >>> 0) % C.length].n, 'hidden'));
  });
  for (k in cnt) {                                                     // 부하가 적은 새 군주: 둘레의 재야가 따라나선다
    var hb2 = MAPDATA.bases[baseByName(S.factions[k].cities[0])], P = [];
    for (i = 0; i < S0.officers.length; i++) { var o = S.officers[i]; if (o.f < 0 && (o.st === 'hidden' || o.st === 'free') && !o.j && S.year - o.by >= 17 && o.dy > S.year + 3 && Math.max(o.ldr, o.war, o.int, o.pol, o.cha) <= K.mateMax && baseByName(o.c) >= 0) P.push({ i: i, l: o.y > S.year ? 1 : 0, d: custDist(MAPDATA.bases[baseByName(o.c)], hb2) }); }
    P.sort(function (a, b) { return (a.l - b.l) || (a.d - b.d) || (a.i - b.i); }); P.slice(0, Math.max(0, K.mates - cnt[k])).forEach(function (q) { edit(q.i, { f: +k, c: S.factions[k].cities[0], st: 'active' }); });
  }
  S.officers = S.officers.concat(add);
  return S;
}""")
c.save()

b = F('src/bios.js')
b.rep("' 이름을 떨쳤다.';\n}", "' 이름을 떨쳤다.' + (typeof G !== 'undefined' && G && o.f >= 0 && G.factions[o.f] && G.factions[o.f].cust && G.factions[o.f].n0 === o.n ? ' 스스로 깃발을 올려 한 세력의 주인이 되었다.' : '');      // v0.54\n}")
b.save()
print('v054 s1 ok')
