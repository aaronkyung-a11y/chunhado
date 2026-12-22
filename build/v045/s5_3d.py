# -*- coding: utf-8 -*-
"""v0.45(95) 지도: 물에 들면 부대의 그림이 배로 바뀐다 · 나루 · 4배 조각이 열한 줄 · 호수를 지나는 길은 그리지 않는다"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
c = F('src/ui3d.js')
c.rep("du = 1 / C.nx, dv = 1 / C.ny, mu", "du = 1 / C.nx, dv = C.th ? C.th / C.H : 1 / C.ny, mu")
c.rep("th = MAP3D.WZ / C.ny, out = [], i, j;", "th = C.th ? MAP3D.WZ * C.th / C.H : MAP3D.WZ / C.ny, out = [], i, j;      // v0.45: 마지막 줄은 지도 아래로 넘친다")
c.rep("st[i * 4] = (t === 120 || t === 115 || t === 109) ? 0 : 255;", "st[i * 4] = (t === 120 || t === 109 || (t === 115 && !WTR[i])) ? 0 : 255;")
c.rep("      if (i) idx.push(base + 2 * i - 2,", "      if (i && !lakeAt((x + f[2 * i - 2]) / 2, (z + f[2 * i - 1]) / 2)) idx.push(base + 2 * i - 2,")
c.rep("function buildRoads() {", """/* v0.45: 그 자리가 호수 · 바다의 칸인가(물에 잠긴 길은 긋지 않는다) */
function lakeAt(x, z) {
  var r0 = Math.round((z - 1) / 1.5), b = -1, bd = 1e9;
  for (var r = r0 - 1; r <= r0 + 1; r++) { var c0 = Math.round((x - SQ3 / 2) / SQ3 - 0.5 * (r & 1)); for (var c = c0 - 1; c <= c0 + 1; c++) { if (!inMap(c, r)) continue; var p = hexCenter(c, r), d = (p[0] - x) * (p[0] - x) + (p[1] - z) * (p[1] - z); if (d < bd) { bd = d; b = K(c, r); } } }
  return b >= 0 && WTR[b] === 2;
}
/* 나루: 물가의 도시마다 가장 가까운 물 칸에 하나(성 쪽으로 조금 당겨 세운다) */
function buildDocks() {
  PORT.forEach(function (k, i) {
    if (k < 0) return;
    var b = MAPDATA.bases[i], p = hexCenter(k % W, (k - k % W) / W), q = hexCenter(b.c, b.r), x = p[0] + (q[0] - p[0]) * 0.22, z = p[1] + (q[1] - p[1]) * 0.22, sp = spriteObj('dock', 1.25, 1.9);
    if (q[0] < p[0]) setSprite(sp, 'dock', 1.25, true);
    sp.position.set(x, groundY(x, z), z); R3.objs.add(sp); (R3.docks = R3.docks || []).push(sp);
  });
}
function buildRoads() {""")
# 배
c.rep("var SOL_GAP = {", "var SHIP_LOOK = { ship1: { k: 0.78, per: 3000, max: 4 }, ship2: { k: 0.92, per: 6000, max: 3 }, ship3: { k: 1.0, per: 15000, max: 2 } };      // v0.45: 크기 · 병력 얼마에 한 척 · 많아도\nvar SHIP_AT = [[], [[0, 0]], [[-0.42, -0.26], [0.36, 0.04]], [[0.42, -0.30], [-0.46, -0.16], [0.12, 0.10]], [[0.46, -0.36], [-0.42, -0.28], [0.42, 0.06], [-0.44, 0.12]], [[0.44, -0.40], [-0.44, -0.34], [0.02, -0.12], [0.50, 0.08], [-0.44, 0.12]]];\nvar SOL_GAP = {")
c.rep("trans: [6, 0.045, 1, 0.05], _:", "trans: [6, 0.045, 1, 0.05], ship: [2.2, 0.03, 1, 0.045], _:")
c.rep("  var S = o.sol, type = S.type, n = S.n, G2 =", "  if (o.sol.ship) return SHIP_AT[Math.min(5, o.sol.n)].map(function (p) { return [p[0] * (o.face < 0 ? -1 : 1), p[1]]; });      // v0.45: 배의 자리\n  var S = o.sol, type = S.type, n = S.n, G2 =")
c.rep("nv = SOLDIERS[name + '_v'] ? solVehicles(type, u.troops) : 0, key = name + '|' + n + '|' + nv, i;\n", """nv = SOLDIERS[name + '_v'] ? solVehicles(type, u.troops) : 0, key, i, ship = '';
  if (solWet(o, u)) {                                                  // v0.45: 물 위에서는 배
    ship = 'ship' + (u.type === 'trans' ? '1' : shipKey(u).charAt(1)); if (SOLDIERS[ship]) { var SL = SHIP_LOOK[ship]; name = ship; type = 'ship'; nv = 0; n = clamp(Math.ceil(u.troops / SL.per), 1, SL.max); } else ship = '';
  }
  key = name + '|' + n + '|' + nv;
""")
c.rep("var S = o.sol = { key: key, type: type,", "var S = o.sol = { ship: ship, key: key, type: type,")
c.rep("  for (i = 0; i < n; i++) S.info.push([hash2(S.seed + i, 3)", "  if (ship) for (i = 0; i < n; i++) S.info.push([hash2(S.seed + i, 3) * 4, SHIP_LOOK[ship].k * (n > 1 ? 0.94 : 1) * (0.98 + 0.04 * hash2(S.seed + i, 4)), 0.97 + 0.03 * hash2(S.seed + i, 5)]);\n  else for (i = 0; i < n; i++) S.info.push([hash2(S.seed + i, 3)")
c.rep("  o.sp.userData.solTop = Math.max(SOL_H * (type === 'cav' ? 1.5 : 1.1) + back * 0.62 + 0.12, nv ? 1.0 : 0);", "  o.sp.userData.solTop = ship ? SOLDIERS[ship].ch * SOL_H / SOL_PX * SHIP_LOOK[ship].k + back * 0.5 + 0.06 : Math.max(SOL_H * (type === 'cav' ? 1.5 : 1.1) + back * 0.62 + 0.12, nv ? 1.0 : 0);")
c.rep("function solBuild(o, u) {\n", "/* 지금 그리는 자리가 물인가 — 움직이는 동안에는 지나는 칸(o.fxWet), 서 있으면 그 칸 */\nfunction solWet(o, u) { return o.fxWet !== undefined ? o.fxWet : afloat(u); }\nfunction solWetStep(o, id, k) { var w = WTR[k] > 0, u = UMAP[id]; if (!u || o.fxWet === w) return; o.fxWet = w; solBuild(o, u); solSync(o); solWalk(o, true); }\nfunction solBuild(o, u) {\n")
c.rep("  UI.busy = true; o.anim = true; o.g.visible = o.ring.visible = true; solWalk(o, true);\n", "  UI.busy = true; o.anim = true; o.g.visible = o.ring.visible = true; solWalk(o, true); solWetStep(o, vis.id, K(from[0], from[1]));\n")
c.rep("    if (i2 !== last) { last = i2; if (typeof fxDust === 'function') fxDust(a[0], a[1], a[2], 0.8);", "    if (o.fxWet !== undefined && w > 0.5) solWetStep(o, vis.id, path[i2]);      // v0.45: 물가를 넘으면 배로(뭍에 닿으면 다시 병사로)\n    if (i2 !== last) { last = i2; if (typeof fxDust === 'function' && !o.fxWet) fxDust(a[0], a[1], a[2], 0.8);")
c.rep("o.c = lc; o.r = (lastK - lc) / W; solWalk(o, false); if (o.sol) solWrite(o);\n", "o.c = lc; o.r = (lastK - lc) / W; delete o.fxWet; var uE = UMAP[vis.id]; if (uE) solBuild(o, uE); solWalk(o, false); if (o.sol) solWrite(o);\n")
c.rep("  var wsL = G.works || [], wseen = {};\n", "  if (!R3.docks && TEX.dock) buildDocks();                           // v0.45\n  var wsL = G.works || [], wseen = {};\n")
c.save()
print('s5 ok')
g = F('src/ui3d.js')
g.rep("  img(URL.createObjectURL(b64blob(TERRAIN_B64, 'image/jpeg')), function (im) {\n", """  function ground(done) {                                                // v0.45: 아티팩트 판은 바탕 그림을 따로 받는다(페이지 하나는 16MiB 까지) — 못 받으면 세 번까지 다시, 그래도 안 되면 바탕 없이 연다
    if (typeof TERRAIN_URL !== 'string') { img(URL.createObjectURL(b64blob(TERRAIN_B64, 'image/jpeg')), done); return; }
    var n = 0; R3.loading++;
    function fin(im) { if (im) done(im); R3.loading--; if (!R3.loading) { R3.ready = true; requestDraw(); } }
    (function go() { var im = new Image(); im.onload = function () { fin(im); }; im.onerror = function () { if (++n < 3) setTimeout(go, 700 * n); else fin(null); }; im.src = TERRAIN_URL + (n ? '?r=' + n : ''); })();
  }
  ground(function (im) {
""")
g.save(); print('s5b ok')
