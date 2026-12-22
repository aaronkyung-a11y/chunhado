# -*- coding: utf-8 -*-
"""v0.45(95) 수군 — 규칙: 배로 다니는 물 · 배 세 가지 · 수군 적성 · 물 위의 싸움 · 배의 전법 · 만들기와 나루 · AI.
   (12-21 19:53) "수군과 배를 설정할 수 있어야하고 지도를 넓혀야 수군이 의미있을 것 같다." · (20:41) "일단 a'" """
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, REAL
N = json.load(open(os.path.join(REAL, 'build', 'v045', 'nav.json'), encoding='utf-8'))
# ================= data.js =================
d = F('src/data.js')
d.rep("var APT_MUL = { C: 0.85, B: 0.95, A: 1.05, S: 1.15 };\nvar APT_RANK = { C: 0, B: 1, A: 2, S: 3 };\n", "var APT_MUL = { D: 0.72, C: 0.85, B: 0.95, A: 1.05, S: 1.15 };      // v0.45: D 는 수군 적성에만 있다\nvar APT_RANK = { D: -1, C: 0, B: 1, A: 2, S: 3 };\n")
d.rep("horse: '군마', ram: '충차' };", "horse: '군마', ram: '충차', s2: '몽충', s3: '누선' };")
d.rep("var TACTIC_RATE = { C: 55, B: 63, A: 71, S: 80 };", "var TACTIC_RATE = { D: 47, C: 55, B: 63, A: 71, S: 80 };")
d.rep("  ]\n};\n/* 옛 이름 → id", """  ],
  /* v0.45 배의 전법: 병과가 무엇이든 배를 탄 동안에는 이 셋을 쓴다(적성도 수군 적성). ship = 이 배들만 */
  ship: [
    { id: 'hwaseon',   name: '화선', han: '火船', tag: '불붙은 배를 보냄', cost: 15, mult: 0.85, fire: true, need: 'C', great: { fireT: 3, moraleDmg: 15 }, fx: '적의 배에 불(20일). 곁에 붙은 배로 옮겨 붙기 쉽다', gfx: '불이 30일 타고 적 기력 -15', desc: '마른 짚과 기름을 실은 배를 적진에 보낸다. 물 위의 불은 곁의 배로 잘 옮겨 붙는다.' },
    { id: 'chunggak',  name: '충각', han: '衝角', tag: '들이받아 밀어냄', cost: 15, mult: 1.3, push: 1, confuse: 0.2, need: 'B', ship: ['s2', 's3'], great: { push: 2, confuse: 0.45 }, fx: '적의 배를 한 칸 밀어내고 흔든다. 뒤가 막혀 있으면 피해 +20%', gfx: '두 칸 밀어내고 더 크게 흔든다', desc: '뱃머리로 적의 옆구리를 들이받는다. 몽충과 누선만 쓸 수 있다.' },
    { id: 'jeophyeon', name: '접현', han: '接舷', tag: '건너가 배를 빼앗음', cost: 20, mult: 1.2, board: 0.25, moraleDmg: 10, need: 'A', great: { board: 0.4, moraleDmg: 20 }, fx: '준 피해의 25%만큼 병사를 얻고 적 기력 -10. 적을 무너뜨리면 그 배를 빼앗는다', gfx: '40%를 얻고 적 기력 -20', desc: '갈고리를 걸고 적의 배로 건너가 싸운다.' }
  ]
};
/* 옛 이름 → id""")
d.rep("var COST = { draft: 200, patrol: 60, produce: 200, ram: 400, ramInv: 200,", "var COST = { draft: 200, patrol: 60, produce: 200, ram: 400, ramInv: 200, s2: 400, s3: 800,")
d.rep("desc: '충차 생산', noLv: true }", "desc: '충차 생산 · 물가의 도시에서는 배(몽충 · 누선)도 만든다', noLv: true }")
d.rep("w: '건너는 데 이동력이 많이 든다. 물 위에서는 공격 -30%, 받는 피해 +20%. 기병 전법은 쓸 수 없다.'", "w: '배를 타고 다닌다. 배에 오르고 내리는 데 이동력이 들지만, 타고 나면 큰길의 두 배로 빠르다. 물 위에서는 병과가 아니라 배와 수군 적성으로 싸운다.'")
d.rep("s: '지나갈 수 없다.'", "s: '배로 다닌다. 바다는 뭍에서 여섯 칸 안까지만 나갈 수 있다.'")
d.rep("var APT_IDX = {", """/* ---------- 수군(v0.45 — 95) ----------
   coast 바다는 뭍에서 이만큼의 칸까지 · step 물에서 물로 한 칸 · in/inRoad 배에 오르기(나루) · out/outRoad 내리기 · heavy 누선 · 기병 · 충차는 물에서 한 칸에 이만큼 더
   portR 물이 이 안이면 나루가 있는 도시 · portMin 그 물이 이만큼은 이어져야(못은 아니다) · toLand 배에서 뭍의 적을 · tower 누선이 뭍의 적을 · fromLand 뭍에서 물 위의 적을(맞붙어) · trans 수송대의 배
   fire 물 위의 불에 입는 피해의 곱 · spread 곁의 배로 옮겨 붙을 확률(%) · fireP 배에 지르는 화계의 성공률 덧셈 · aiRoute AI 가 큰 배를 태우는 물길의 길이(칸) */
var NAVY_K = { coast: 6, step: 1, 'in': 5, inRoad: 2, out: 2, outRoad: 1, heavy: 1, portR: 2, portMin: 30, toLand: 0.75, tower: 0.95, fromLand: 0.8, trans: 0.5, fire: 1.5, spread: 35, fireP: 10, aiRoute: 5, aiFar: 30, counter: 1.15 };
var SHIPS = {
  s1: { name: '주가', han: '走舸', atk: 0.80, def: 0.80, range: 1, siege: 0.4, vsBase: 0.6, beats: 's2', desc: '작고 빠른 배. 어느 부대나 물에 들면 저절로 탄다' },
  s2: { name: '몽충', han: '蒙衝', atk: 1.02, def: 1.00, range: 1, siege: 0.6, vsBase: 0.7, beats: 's3', desc: '소가죽을 씌운 빠른 싸움배. 들이받아 누선의 배허리를 뚫는다' },
  s3: { name: '누선', han: '樓船', atk: 1.12, def: 1.22, range: 2, siege: 1.2, vsBase: 1.0, beats: 's1', desc: '삼층 누각의 큰 배. 느리지만 두 칸 밖까지 쏘고 성도 친다' }
};
/* 수군 적성: 여기 없는 이름은 C. 자료가 있는 사람(강동 · 형주의 수군)은 이름으로, 나머지는 어디서 살았는가로 매겼다 — 강가의 사람 B · 북쪽 뭍의 사람 D */
var NAVY_APT = {}; [['S', '@S@'], ['A', '@A@'], ['B', '@B@'], ['D', '@D@']].forEach(function (x) { x[1].split(' ').forEach(function (n) { NAVY_APT[n] = x[0]; }); });
var APT_IDX = {""".replace('@S@', ' '.join(N['S'])).replace('@A@', ' '.join(N['A'])).replace('@B@', ' '.join(N['B'])).replace('@D@', ' '.join(N['D'])))
d.save()

# ================= core.js =================
c = F('src/core.js')
c.rep("function walled(k1, k2) {", """/* ---------- 배로 다니는 물(v0.45) ---------- WTR: 1 = 강 · 2 = 호수와 바닷가(뭍에서 NAVY_K.coast 칸 안). MC 의 물 칸은 '물에서 물로' 드는 값이고, 오르내리는 몫은 navX 가 더한다 */
var WTR = new Uint8Array(NHEX), WCOMP = new Int32Array(NHEX), WSIZE = [0];
(function () {
  var k, i, q = [], h = 0, D = new Int16Array(NHEX);
  for (k = 0; k < NHEX; k++) if (TCH[k] === 119) WTR[k] = 1; else if (TCH[k] !== 115) q.push(k);      // w 강 · s 바다와 호수
  while (h < q.length) { k = q[h++]; if (D[k] >= NAVY_K.coast) continue; for (i = 0; i < 6; i++) { var n = NBR[k * 6 + i]; if (n >= 0 && TCH[n] === 115 && !WTR[n]) { WTR[n] = 2; D[n] = D[k] + 1; q.push(n); } } }
  for (k = 0; k < NHEX; k++) {
    if (WTR[k]) for (i = 0; i < 3; i++) MC[i][k] = NAVY_K.step;
    if (!WTR[k] || WCOMP[k]) continue;
    var id = WSIZE.length, st = [k], sz = 0; WCOMP[k] = id;
    while (st.length) { var p = st.pop(); sz++; for (i = 0; i < 6; i++) { var m = NBR[p * 6 + i]; if (m >= 0 && WTR[m] && !WCOMP[m]) { WCOMP[m] = id; st.push(m); } } }
    WSIZE.push(sz);
  }
})();
function wet(c, r) { return WTR[r * W + c] > 0; }
function afloat(u) { return WTR[u.r * W + u.c] > 0; }                            // 배를 타고 있는가
function shipKey(u) { return SHIPS[u.ship] ? u.ship : 's1'; }
function shipOf(u) { return SHIPS[shipKey(u)]; }
function waterName(k) { return TCH[k] === 119 ? (WNAME[k] || '강') : (WNAME[k] || (WTR[k] ? '바닷가' : '먼바다')); }
var WNAME = {}; (function () { for (var n in (MAPDATA.wn || {})) MAPDATA.wn[n].forEach(function (k) { WNAME[k] = n; }); })();
/* k0 에서 옆 칸 k1 로 갈 때 MC 에 더 드는 이동력: 배에 오르기 · 내리기 · 무거운 배와 말 · 수레 */
function navX(u, k0, k1) {
  if (WTR[k1]) return (WTR[k0] ? 0 : (RDB[k1] ? NAVY_K.inRoad : NAVY_K['in'])) + (u.ship === 's3' || clsIdx(u) ? NAVY_K.heavy : 0);
  return WTR[k0] ? (RDB[k1] || BAT[k1] !== undefined ? NAVY_K.outRoad : NAVY_K.out) : 0;
}
function walled(k1, k2) {""")
# 나루: 도시마다 가까운 물
c.rep("/* 성역(城域): 성 둘레 ZONE_R 칸.", """/* 나루(v0.45): 도시마다 NAVY_K.portR 칸 안의 가장 가까운 물 칸(이어진 물이 NAVY_K.portMin 칸 넘는 것) — 없으면 -1. DOCK = 나루 그림이 서는 칸 */
var PORT = MAPDATA.bases.map(function (b) {
  if (b.k !== 'city') return -1;
  var best = -1, bd = 1e9;
  for (var r = Math.max(0, b.r - NAVY_K.portR); r <= Math.min(H - 1, b.r + NAVY_K.portR); r++) for (var cc = Math.max(0, b.c - NAVY_K.portR - 1); cc <= Math.min(W - 1, b.c + NAVY_K.portR + 1); cc++) {
    var k = r * W + cc, dd = hdist(cc, r, b.c, b.r); if (dd < 1 || dd > NAVY_K.portR || !WTR[k] || WSIZE[WCOMP[k]] < NAVY_K.portMin) continue;
    dd += (r < b.r ? 0.2 : 0) + Math.abs(cc - b.c) * 0.01; if (dd < bd) { bd = dd; best = k; }
  }
  return best;
});
function isPort(b) { return b.kind === 'city' && PORT[b.id] >= 0; }
function sameWater(a, b) { return PORT[a.id] >= 0 && PORT[b.id] >= 0 && WCOMP[PORT[a.id]] === WCOMP[PORT[b.id]]; }
function shipN(b, k) { return (b.w && b.w[k]) || 0; }
/* 성역(城域): 성 둘레 ZONE_R 칸.""")
c.rep("    ADJ[e[0]].push({ to: e[1], len: e[2] });\n    ADJ[e[1]].push({ to: e[0], len: e[2] });\n", "    ADJ[e[0]].push(e[3] ? { to: e[1], len: e[2], sea: 1 } : { to: e[1], len: e[2] });      // v0.45: sea = 뱃길(길을 그리지 않는다)\n    ADJ[e[1]].push(e[3] ? { to: e[0], len: e[2], sea: 1 } : { to: e[0], len: e[2] });\n")
# 이동
c.rep("function pathFromReach(rc, u, c, r) {", "/* v0.45: 길(칸들의 목록)에서 i 번째 칸에 드는 이동력 — 배에 오르고 내리는 몫까지 */\nfunction stepCost(u, path, i) { var k = path[i], c = k % W, mc = moveCost(u, c, (k - c) / W); return mc >= 99 ? mc : mc + navX(u, i ? path[i - 1] : K(u.c, u.r), k); }\nfunction pathFromReach(rc, u, c, r) {")
c.rep("      if (mc >= 99) continue;\n      if (G.fires[nk] && !fireProof) mc += FIRE_K.mp;", "      if (mc >= 99) continue;\n      mc += navX(u, k, nk);                                            // v0.45: 배에 오르고 내리기\n      if (G.fires[nk] && !fireProof) mc += FIRE_K.mp;")
c.rep("pc = MOVE_COST.p[ci], minStep = ROAD_COST[ci];", "pc = MOVE_COST.p[ci], minStep = ci || u.ship === 's3' ? ROAD_COST[ci] : NAVY_K.step;")
c.rep("      if (dapa && !RDB[nk] && (TCH[nk] === 102 || TCH[nk] === 104)) mc = pc;\n", "      if (dapa && !RDB[nk] && (TCH[nk] === 102 || TCH[nk] === 104)) mc = pc;\n      if (WTR[nk] || WTR[k]) mc += navX(u, k, nk);                     // v0.45\n")
c.rep("    var c = path[i] % W, mc = moveCost(u, c, (path[i] - c) / W);\n    if (mc > left)", "    var mc = stepCost(u, path, i);\n    if (mc > left)")
c.rep("var TACTIC_CRIT = { C: 4,", "var TACTIC_CRIT = { D: 2, C: 4,")
# 길 찾기: 목적지마다 '여기서 거기까지 드는 값'의 지도를 한 번 그려 두고 길잡이로 쓴다
c.rep("function longPath(u, goalFn, maxCost, hint, opt) {", """/* v0.45: 칸마다 목적지(거점, 또는 그 둘레 rg 칸)까지 드는 가장 적은 이동력 — 부대 · 불 · 망루를 빼고 땅만 본 값이라 실제보다 크지 않다. longPath 가 어림값으로 쓴다.
   병과 · 무거운 배 · 답파마다 따로이고, 최근에 쓴 FLD_K.max 장만 들고 있는다. 갈 수 없는 칸은 65535 */
var FLD_K = { max: 48, n: 0 }, FLD = [], BKD = new Uint8Array(NHEX);                       // BKD: 거점 칸 — 1 지나갈 수 없는 성 · 2 관문
MAPDATA.bases.forEach(function (b) { BKD[K(b.c, b.r)] = b.k === 'gate' || b.kind === 'gate' ? 2 : 1; });
function costField(gk, rg, ci, heavy, dapa) {
  var key = ((gk * 8 + rg) * 3 + ci) * 4 + (heavy ? 2 : 0) + (dapa ? 1 : 0), i, j, e;
  for (i = 0; i < FLD.length; i++) if (FLD[i].key === key) { e = FLD[i]; if (i) { FLD.splice(i, 1); FLD.unshift(e); } return e.a; }
  e = FLD.length >= FLD_K.max ? FLD.pop() : { a: new Uint16Array(NHEX) }; e.key = key; FLD.unshift(e); FLD_K.n++;
  var a = e.a, M = MC[ci], pc = MOVE_COST.p[ci], hv = heavy ? NAVY_K.heavy : 0, B = [], n = 0, d = 0, gc = gk % W, gr = (gk - gc) / W, nb = NBR, wt = WTR, rb = RDB, tch = TCH, bk = BKD, kIn = NAVY_K['in'], kInR = NAVY_K.inRoad, kOut = NAVY_K.out, kOutR = NAVY_K.outRoad;
  a.fill(65535); for (i = 0; i < 64; i++) B.push([]);
  if (!rg) { a[gk] = 0; B[0].push(gk); n = 1; }
  else for (i = gc - rg - 1; i <= gc + rg + 1; i++) for (j = gr - rg; j <= gr + rg; j++) if (inMap(i, j) && hdist(i, j, gc, gr) <= rg && BAT[K(i, j)] === undefined && M[K(i, j)] < 99) { a[K(i, j)] = 0; B[0].push(K(i, j)); n++; }
  for (; n > 0; d++) for (var q = B[d & 63]; q.length;) {
    var k = q.pop(), bi = bk[k]; n--;
    if (a[k] !== d || (d && bi === 1)) continue;             // 거점은 지나갈 수 없다(관문은 지난다고 본다)
    var mc = dapa && !rb[k] && (tch[k] === 102 || tch[k] === 104) ? pc : M[k], w = wt[k], y = w ? (rb[k] ? kInR : kIn) : (rb[k] || bi ? kOutR : kOut), v0 = d + mc + (w ? hv : 0), v1 = v0 + y, k6 = k * 6;
    for (i = 0; i < 6; i++) {
      var p = nb[k6 + i]; if (p < 0 || M[p] >= 99) continue;
      var v = !w === !wt[p] ? v0 : v1;
      if (v < a[p]) { a[p] = v; B[v & 63].push(p); n++; }
    }
  }
  return a;
}
function longPath(u, goalFn, maxCost, hint, opt) {""")
c.rep("  function heur(k) { if (hc < 0) return 0;", "  var fld = hint && (!slack || BAT[K(hc, hr)] !== undefined) ? costField(K(hc, hr), slack, ci, u.ship === 's3' || ci, dapa) : null;      // v0.45\n  if (fld && fld[start] === 65535) return null;\n  function heur(k) { if (fld) return fld[k]; if (hc < 0) return 0;")
# 능력 · 적성 · 사거리
c.rep("function uAtk(u) { var L = uLeader(u); return (L.war * (1 - DEPUTY_K) + uWar(u) * DEPUTY_K) * UNIT_TYPES[u.type].atk * APT_MUL[uApt(u)]; }", """function navApt(o) { return (o && (o.nav || NAVY_APT[o.n])) || 'C'; }                 // v0.45 수군 적성(o.nav: 손으로 준 것이 있으면 그것)
function uNav(u) { var best = 'D', ms = uMembers(u); for (var i = 0; i < ms.length; i++) { var a = navApt(ms[i]); if (APT_RANK[a] > APT_RANK[best]) best = a; } return best; }
function uBody(u, k) { return afloat(u) ? shipOf(u)[k] * (u.type === 'trans' ? NAVY_K.trans : 1) : UNIT_TYPES[u.type][k]; }      // 물 위에서는 병과가 아니라 배의 값
function uAtk(u) { var L = uLeader(u); return (L.war * (1 - DEPUTY_K) + uWar(u) * DEPUTY_K) * uBody(u, 'atk') * APT_MUL[uApt(u)]; }""")
c.rep("bestOf(uMembers(u), 'ldr') * DEPUTY_K) * UNIT_TYPES[u.type].def * APT_MUL[uApt(u)]; }", "bestOf(uMembers(u), 'ldr') * DEPUTY_K) * uBody(u, 'def') * APT_MUL[uApt(u)]; }")
c.rep("function uApt(u) {\n", "function uApt(u) {\n  if (afloat(u)) return uNav(u);                                       // v0.45: 배를 탄 동안에는 수군 적성\n")
c.rep("function uRange(u) { return ", "function uRange(u) { if (afloat(u)) return Math.max(u.type === 'bow' ? 2 : 1, shipOf(u).range); return ")
c.rep("function shotBlocked(u, c, r) { return u.type === 'bow' && losBlocked(u.c, u.r, c, r); }", "function shotBlocked(u, c, r) { return (u.type === 'bow' || afloat(u)) && losBlocked(u.c, u.r, c, r); }")
c.rep("function bowBack(d, u) { return d.type === 'bow' && ", "function bowBack(d, u) { return (d.type === 'bow' || (afloat(d) && shipOf(d).range > 1)) && ")
# 싸움
c.rep("  else if (td === 'w') out.push({ k: '강 위의 적', m: T.riverDef });\n", "")
c.rep("  if (ta === 'w') out.push({ k: '강 위에서', m: T.riverAtk });\n", "  navMods(a, d, ranged, out);                                    // v0.45: 배와 배 · 배와 뭍\n")
c.rep("function terrMods(a, d, ranged) {", """/* v0.45 물 위의 싸움: 배끼리는 물고 물린다(몽충 → 누선 → 주가 → 몽충) · 배에서 뭍의 적을 치기는 어렵다(누선은 덜하다) · 뭍에서 물 위의 적은 쏘는 수밖에 없다 */
function navMods(a, d, ranged, out) {
  var fa = afloat(a), fd = afloat(d); if (!fa && !fd) return;
  if (fa && fd) { var sa = shipOf(a), kd = shipKey(d); if (sa.beats === kd && shipKey(a) !== kd) out.push({ k: josa(sa.name, '이가') + ' ' + josa(SHIPS[kd].name, '을를') + ' 침', m: NAVY_K.counter }); }
  else if (fa) out.push({ k: '배에서 뭍으로', m: shipKey(a) === 's3' ? NAVY_K.tower : NAVY_K.toLand });
  else if (!ranged) out.push({ k: '뭍에서 물 위의 적을', m: NAVY_K.fromLand });
}
function navMul(a, d, ranged) { var ms = [], x = 1; navMods(a, d, ranged, ms); for (var i = 0; i < ms.length; i++) x *= ms[i].m; return x; }
/* 병과의 물고 물림은 둘 다 뭍에 있을 때만 */
function typeMul(a, d, ranged) {
  if (afloat(a) || afloat(d)) return d.type === 'trans' ? VS_TYPE.trans : 1;
  var x = (COMPAT[a.type] && COMPAT[a.type][d.type]) || 1;
  if (VS_TYPE[d.type] && (!ranged || d.type === 'trans' || d.type === 'ram')) x *= VS_TYPE[d.type];
  return x;
}
function terrMods(a, d, ranged) {""")
c.rep("""  var c = (COMPAT[a.type] && COMPAT[a.type][d.type]) || 1;
  if (VS_TYPE[d.type] && (!ranged || d.type === 'trans' || d.type === 'ram')) c *= VS_TYPE[d.type];
  x *= c;
  x *= terrMul(a, d, ranged); """, """  x *= typeMul(a, d, ranged);
  x *= terrMul(a, d, ranged); """)
c.rep("  var m = 1;\n  if (a.type === 'bow' && techHas(a.f, 'xbow')) m *= TECH_K.xbow;\n", "  var m = 1;\n  if (afloat(a) || afloat(d)) return a.type === 'bow' && techHas(a.f, 'xbow') ? TECH_K.xbow : 1;      // v0.45: 물 위에서는 쇠뇌의 연구만 듣는다\n  if (a.type === 'bow' && techHas(a.f, 'xbow')) m *= TECH_K.xbow;\n")
c.rep("troopFactor(a.troops) * T.vsBase * (0.92 + rnd() * 0.16);\n  if (terr(a.c, a.r) === 'w') x *= TERR_K.riverAtk;\n", "troopFactor(a.troops) * uBody(a, 'vsBase') * (0.92 + rnd() * 0.16);\n")
c.rep("troopFactor(a.troops) * T.siege;\n  if (uHas(a, '공성')) x *= 1.5;", "troopFactor(a.troops) * uBody(a, 'siege');\n  if (uHas(a, '공성')) x *= 1.5;")
c.s = c.s.replace("function dmgUB(a, b) {\n  var T = UNIT_TYPES[a.type];\n", "function dmgUB(a, b) {\n").replace("function durDmgUB(a) {\n  var T = UNIT_TYPES[a.type];\n", "function durDmgUB(a) {\n")
# 불
c.rep("  var t = terr(c, r);\n  if (t === 'w' || t === 's' || t === 'm' || t === 'x') return false;\n  if (BAT[K(c, r)] !== undefined) return false;\n", "  var t = terr(c, r);\n  if (wet(c, r)) { if (!UAT[K(c, r)]) return false; }                  // v0.45: 물 위에서는 배가 탄다(배가 없으면 붙을 것이 없다)\n  else if (t === 's' || t === 'm' || t === 'x') return false;\n  if (BAT[K(c, r)] !== undefined) return false;\n")
c.rep("      if (t === 'w' || t === 's' || t === 'm' || t === 'x' || BAT[k] !== undefined) continue;\n", "      if (WTR[k] ? !ou : (t === 's' || t === 'm' || t === 'x' || BAT[k] !== undefined)) continue;      // v0.45: 배에는 불을 지를 수 있다\n")
c.rep("  if (ploy.id === 'fire' && uHas(u, '화공')) p += 20;\n", "  if (ploy.id === 'fire' && uHas(u, '화공')) p += 20;\n  if (ploy.id === 'fire' && afloat(tu)) p += NAVY_K.fireP;             // v0.45: 배는 잘 탄다\n")
c.rep("      var fd = ri(250, 400);\n", "      var fd = Math.round(ri(250, 400) * (afloat(u) ? NAVY_K.fire : 1));\n")
c.rep("""    if (G.fires[k] >= 2 && !wet) {
      var ns = nbrs(c, r);
""", """    if (WTR[k]) {                                                      // v0.45: 배의 불 — 곁의 배로 옮겨 붙고, 배가 떠났거나 가라앉았으면 꺼진다
      if (!UAT[k]) { delete G.fires[k]; continue; }
      if (G.fires[k] >= 2 && !wet) nbrs(c, r).forEach(function (n) { var nk2 = K(n[0], n[1]); if (WTR[nk2] && UAT[nk2] && !G.fires[nk2] && chance(NAVY_K.spread)) G.fires[nk2] = 2; });
    } else if (G.fires[k] >= 2 && !wet) {
      var ns = nbrs(c, r);
""")
# 자리 · 밀려나기 · 다가가기
c.rep("  if (t === 'm' || t === 's' || t === 'x') return false;\n  if (UAT[k] || BAT[k] !== undefined || workShut(k, u.f)) return false;", "  if (t === 'm' || t === 'x' || (t === 's' && !WTR[k])) return false;\n  if (UAT[k] || BAT[k] !== undefined || workShut(k, u.f)) return false;")
c.rep("  var ns = nbrs(b.c, b.r), best = null, bs = 1e9;\n  for (var i = 0; i < ns.length; i++) {\n    var c = ns[i][0], r = ns[i][1], k = K(c, r), t = terr(c, r);\n    if (t === 'm' || t === 's' || t === 'x') continue;", "  var ns = nbrs(b.c, b.r), best = null, bs = 1e9;\n  for (var i = 0; i < ns.length; i++) {\n    var c = ns[i][0], r = ns[i][1], k = K(c, r), t = terr(c, r);\n    if (t === 'm' || t === 'x' || (t === 's' && !WTR[k])) continue;")
c.rep("var tt = terr(c, r), v = (d === rg ? 30 : 0) + (tt === 'f' || tt === 'h' ? 12 : 0) - (tt === 'w' ? 60 : 0) - hdist(u.c, u.r, c, r) * 2;", "var tt = terr(c, r), v = (d === rg ? 30 : 0) + (tt === 'f' || tt === 'h' ? 12 : 0) - (WTR[k] && !wet(t.c, t.r) ? 60 : 0) - hdist(u.c, u.r, c, r) * 2;")
c.rep("t === 'x' || t === 'w' || UAT[k]", "t === 'x' || WTR[k] || UAT[k]")
c.rep("if (terr(u.c, u.r) === 'w' || PAT[k]", "if (wet(u.c, u.r) || PAT[k]")
# 전법
c.rep("  var list = TACTICS[u.type] || [], apt = uApt(u), out = [];\n  for (var i = 0; i < list.length; i++) if (APT_RANK[apt] >= APT_RANK[list[i].need]) out.push(list[i]);\n", "  var sea = afloat(u), list = TACTICS[sea && u.type !== 'trans' ? 'ship' : u.type] || [], apt = uApt(u), out = [];\n  for (var i = 0; i < list.length; i++) if (APT_RANK[apt] >= APT_RANK[list[i].need] && !(list[i].ship && list[i].ship.indexOf(shipKey(u)) < 0)) out.push(list[i]);\n")
c.rep("  if (u.type === 'spear' && (uHas(u, '창장')", "  if (afloat(u)) return m;                                             // v0.45: 병과의 특기는 뭍에서만\n  if (u.type === 'spear' && (uHas(u, '창장')")
c.rep("    terr: ((td === 'f' || td === 'h') ? -5 : (td === 'w' ? 5 : 0)) + tacticTerrP(u, d),", "    terr: ((td === 'f' || td === 'h') ? -5 : (afloat(d) && !afloat(u) ? 5 : 0)) + tacticTerrP(u, d),")
c.rep("  if (tac.noRiver && terr(u.c, u.r) === 'w') return [];", "  if (tac.noRiver && afloat(u)) return [];")
c.rep("!(tac.noRiver && terr(t.c, t.r) === 'w'); });", "!(tac.noRiver && wet(t.c, t.r)); });")
c.rep("  var dead = hurtUnit(d, dmg, u.f, u);\n  afterHit(u, d, dmg);\n  res.killed = dead;\n", """  var dship = afloat(d) ? shipKey(d) : '', dead = hurtUnit(d, dmg, u.f, u);
  afterHit(u, d, dmg);
  res.killed = dead;
  if (e.board) {                                                       // v0.45 접현: 적병을 얻고, 무너뜨리면 배를 빼앗는다
    var got = Math.min(u.max - u.troops, Math.round(dmg * e.board / 10) * 10); if (got > 0) { u.troops += got; res.gain = got; }
    if (dead && dship && dship !== 's1' && (shipKey(u) === 's1' || dship === 's3')) { u.ship = dship; res.prize = dship; logMsg(uName(u) + ' — 적의 ' + josa(SHIPS[dship].name, '을를') + ' 빼앗음', u.c, u.r, u.f, 1); }
  }
""")
# 만들기 · 싣기 · 돌려놓기
c.rep("  var need = kind === 'ram' ? 'workshop' : (kind === 'horse' ? 'stable' : 'smithy');\n", "  var ship = !!SHIPS[kind] && kind !== 's1', need = kind === 'ram' || ship ? 'workshop' : (kind === 'horse' ? 'stable' : 'smithy');\n  if (ship && !isPort(b)) return ERR('나루가 있는 도시에서만 배를 만듭니다');\n")
c.rep("  var cost = kind === 'ram' ? (anyHas(os, '발명') ? COST.ramInv : COST.ram) : COST.produce;\n", "  var cost = ship ? shipCost(kind, os) : (kind === 'ram' ? (anyHas(os, '발명') ? COST.ramInv : COST.ram) : COST.produce);\n")
c.rep("  var n = kind === 'ram' ? 1 : produceAmount(b, kind, os);\n  b.w[kind] += n;", "  var n = kind === 'ram' || ship ? 1 : produceAmount(b, kind, os);\n  b.w[kind] = (b.w[kind] || 0) + n;")
c.rep("function cmdProduce(b, kind, ids) {", "function shipCost(kind, os) { return Math.round(COST[kind] * (anyHas(os || [], '발명') ? 0.5 : 1)); }      // v0.45\nfunction cmdProduce(b, kind, ids) {")
c.rep("if (ctx && ctx.kind === 'ram') v = anyHas", "if (ctx && (ctx.kind === 'ram' || SHIPS[ctx.kind])) v = anyHas")
c.rep("  var food = Math.floor(spec.food || 0), gold = Math.floor(spec.gold || 0);\n  if (food > b.food)", "  if (spec.ship && spec.ship !== 's1' && (!SHIPS[spec.ship] || shipN(b, spec.ship) < 1)) return ERR(josa(SHIPS[spec.ship] ? SHIPS[spec.ship].name : '배', '이가') + ' 없습니다');      // v0.45\n  var food = Math.floor(spec.food || 0), gold = Math.floor(spec.gold || 0);\n  if (food > b.food)")
c.rep("  u.mp = uMaxMp(u);\n  if (spec.dest !== undefined", "  if (spec.ship && spec.ship !== 's1') { u.ship = spec.ship; b.w[spec.ship]--; }      // v0.45: 싣고 가는 배(물에 들면 탄다)\n  u.mp = uMaxMp(u);\n  if (spec.dest !== undefined")
c.rep("  if (wp === 'ram') b.w.ram += 1; else if (wp) b.w[wp] += u.troops;\n  if (u.cargo)", "  if (wp === 'ram') b.w.ram += 1; else if (wp) b.w[wp] += u.troops;\n  if (u.ship && u.ship !== 's1') b.w[u.ship] = shipN(b, u.ship) + 1;      // v0.45: 배도 돌려놓는다\n  if (u.cargo)")
c.save()

# ================= ai.js =================
a = F('src/ai.js')
a.rep("""  var c = (COMPAT[a.type] && COMPAT[a.type][d.type]) || 1;
  if (VS_TYPE[d.type] && (!ranged || d.type === 'trans' || d.type === 'ram')) c *= VS_TYPE[d.type];
  x *= c;
  var td = terr(d.c, d.r);
  if (td === 'f' || td === 'h') x *= 0.85; else if (td === 'w') x *= 1.2;
""", """  x *= typeMul(a, d, ranged) * navMul(a, d, ranged);                   // v0.45: 배와 배 · 배와 뭍
  var td = terr(d.c, d.r);
  if (td === 'f' || td === 'h') x *= 0.85;
""")
a.rep("  var best = null, bv = 0, rg = uRange(u);\n", "  var best = null, bv = 0, rg = uRange(u), uc0 = u.c, ur0 = u.r, wet0 = afloat(u);\n")
a.rep("        var d = hdist(c, r, e.c, e.r);\n        if (d < 1 || d > rg) continue;\n        var ranged = d > 1;\n        var dmg = estUU(u, e, 1.2, ranged);\n        var v = dmg + (dmg >= e.troops ? 600 : 0) + (e.type === 'trans' ? 300 : 0);\n        if (!ranged && e.status !== 'confuse') v -= estUU(e, u, 0.55, false) * 0.6;\n",
"""        var d = hdist(c, r, e.c, e.r), wk = wet(c, r), rgk = rg;
        if (d < 1 || d > 2) continue;
        if (wk !== wet0) { u.c = c; u.r = r; rgk = uRange(u); }                             // v0.45: 배에 오르거나 내려서 칠 때는 그 자리의 힘으로 잰다
        var ranged = d > 1, dmg = 0, v = -1e9;
        if (d <= rgk) { dmg = estUU(u, e, 1.2, ranged); v = dmg + (dmg >= e.troops ? 600 : 0) + (e.type === 'trans' ? 300 : 0); if (!ranged && e.status !== 'confuse') v -= estUU(e, u, 0.55, false) * 0.6; }
        u.c = uc0; u.r = ur0;
        if (d > rgk) continue;
""")
a.rep("        if (terr(c, r) === 'w') v -= 200;\n", "        if (wk && !afloat(e)) v -= 120;                                                     // v0.45: 뭍의 적을 치러 물에 들지는 않는다\n")
a.rep("(terr(c, r) === 'w' ? -150 : 0) + (db > 1 ? 60 : 0)", "(wet(c, r) ? (u.ship === 's3' ? 0 : -150) : 0) + (db > 1 ? 60 : 0)")
a.rep("        if (db < 1 || db > rg) continue;\n", "        if (db < 1 || db > (wet(c, r) === wet0 ? rg : (wet(c, r) ? Math.max(u.type === 'bow' ? 2 : 1, shipOf(u).range) : (u.type === 'bow' ? 2 : 1)))) continue;      // v0.45\n")
# 배를 태운다 · 배를 만든다
a.rep("  var res = cmdDeploy(b, { type: type, ids: [leader.id].concat(subs.map(function (o) { return o.id; })), troops: troops, food: food, gold: wg, toward: toward });\n", "  var res = cmdDeploy(b, { type: type, ids: [leader.id].concat(subs.map(function (o) { return o.id; })), troops: troops, food: food, gold: wg, toward: toward, ship: type === 'trans' ? undefined : aiShip(b, type, leader, toward) });\n")
a.rep("function aiDeploy(b, leader, subs, troops, turns, ai, toward, forceType) {", """/* v0.45: 가는 길에 물이 NAVY_K.aiRoute 칸 넘게 있고 성에 배가 있으면 태운다(누선 먼저 — 수군 적성이 D 면 태우지 않는다) */
function aiShip(b, type, leader, toward) {
  if (!toward || !(shipN(b, 's2') || shipN(b, 's3')) || navApt(leader) === 'D') return undefined;
  var sp = deploySpot(b, toward), gk = K(toward.c, toward.r); if (!sp) return undefined;
  var tmp = { id: -1, f: b.owner, c: sp[0], r: sp[1], type: type, off: [leader.id], troops: 1000, done: false, mp: 0 }, path = longPath(tmp, function (k) { return k === gk; }, 3000, [toward.c, toward.r, 0]), n = 0;
  if (path) path.forEach(function (k) { if (WTR[k]) n++; });
  if (n < NAVY_K.aiRoute) return undefined;
  return shipN(b, 's2') && (n >= NAVY_K.aiFar || !shipN(b, 's3')) ? 's2' : 's3';                   // 먼 뱃길은 빠른 몽충, 가까운 싸움은 누선
}
/* 배를 갖춰 둘 도시인가: 나루가 있고, 같은 물에 닿은 다른 세력의 나루 도시가 이웃에 있다 */
function aiNaval(f, b) { return isPort(b) && ADJ[b.id].some(function (e) { var x = G.bases[e.to]; return x.owner >= 0 && x.owner !== f && sameWater(b, x) && !pactOn(f, x.owner); }); }
function aiDeploy(b, leader, subs, troops, turns, ai, toward, forceType) {""")
a.rep("        else if (DIR !== 'dev' && hasFac(b, 'workshop') && b.w.ram < 1 && b.gold >= COST.ram + 200) cmdProduce(b, 'ram', [os[0].id]);\n", "        else if (DIR !== 'dev' && hasFac(b, 'workshop') && shipN(b, 's2') + shipN(b, 's3') < 2 && b.gold >= COST.s2 + 300 && aiNaval(f, b)) cmdProduce(b, !shipN(b, 's3') && b.gold >= COST.s3 + 700 ? 's3' : 's2', [os[0].id]);      // v0.45\n        else if (DIR !== 'dev' && hasFac(b, 'workshop') && b.w.ram < 1 && b.gold >= COST.ram + 200) cmdProduce(b, 'ram', [os[0].id]);\n")
a.save()
print('s2 ok')
