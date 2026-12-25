# -*- coding: utf-8 -*-
"""v0.55 신무장의 생년과 수군 — 규칙(core · data).
   요청(12-25 07:25): "신무장은 무조건 25세로 나오는게 아니라, 생년을 정해서 어느 시대에 시작하느냐에 따라 나이가 결정되게끔 해줘." · "신무장 수군에 관련된 능력은?"(정할 수 없었다 — 모두 C)
   · by 생년(서기). 시대의 해 − 생년 + 1 이 나이다. 열다섯이 안 되었으면(아직 태어나지 않았어도) 숨어 있다가 장성하는 해에 정한 곳으로 온다. 수명이 다한 뒤의 시대에는 나오지 않는다
   · nav 수군 적성(C · B · A · S). 적성 점수는 여섯을 더해 센다"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js')
d.rep("var CUSTOM_K = { n: 30, sum: 400, lo: 30, hi: 100, apt: 10, age: 25, life: [60, 75],", "var CUSTOM_K = { n: 30, sum: 400, lo: 30, hi: 100, apt: 12, by: 170, byLo: 120, byHi: 225, adult: 15, life: [60, 75],")
d.rep("/* v0.54: lords 한 판에", "/* v0.55: by 처음 놓이는 생년(194년에 25세) · byLo ~ byHi 고를 수 있는 생년 · adult 이 나이부터 나온다 · apt 적성 점수(수군까지 여섯의 합 — 0.54 까지는 다섯에 10)\n   v0.54: lords 한 판에")
d.rep("var GAME_VERSION = 'v0.54'", "var GAME_VERSION = 'v0.55'")
d.save()

c = F('src/core.js')
c.rep("  o.sex = /^n37f/.test(o.por) ? 'f' : 'm';\n  o.at = ", """  o.sex = /^n37f/.test(o.por) ? 'f' : 'm';
  p = 'CBAS'.indexOf(x.nav || 'C'); if (p < 0) p = 0; if (pts + p > K.apt) p = Math.max(0, K.apt - pts); o.nav = 'CBAS'.charAt(p);      // v0.55 수군 적성
  var by = Math.round(+x.by); o.by = by >= K.byLo && by <= K.byHi ? by : K.by;                                          // v0.55 생년(적어 두지 않은 옛 정의는 170년)
  o.at = """)
c.rep("function custOn(defs, S) {\n  var used = {}, out = []; S.officers.forEach(function (o) { used[o.n] = 1; });", """/* v0.55 나이: custAge(x, 해) 세는나이(0 이하면 아직 태어나지 않았다) · custDy(x) 수명이 다하는 해 · custPhase(x, 해) 'ok' 나온다 · 'kid' 아직 어리다(장성하면 온다) · 'dead' 이미 세상을 떠났다 */
function custAge(x, y) { return y - x.by + 1; }
function custDy(x) { return x.by + CUSTOM_K.life[0] + (strHash('cust|' + x.n) >>> 0) % (CUSTOM_K.life[1] - CUSTOM_K.life[0] + 1); }
function custPhase(x, y) { return y >= custDy(x) ? 'dead' : (custAge(x, y) < CUSTOM_K.adult ? 'kid' : 'ok'); }
function custOn(defs, S) {
  var used = {}, out = []; S.officers.forEach(function (o) { used[o.n] = 1; });""")
c.rep("var x = customClean(q); if (!x || used[x.n]) return; used[x.n] = 1; out.push(x); });\n  return out;", "var x = customClean(q); if (!x || used[x.n] || custPhase(x, S.year) === 'dead') return; used[x.n] = 1; out.push(x); });\n  return out;")
c.rep("  function so(x, f, c, st) {\n    var h = strHash('cust|' + x.n) >>> 0, by = S.year - K.age + 1, o = {", "  function so(x, f, c, st) {\n    var h = strHash('cust|' + x.n) >>> 0, kid = custPhase(x, S.year) === 'kid', o = {")
c.rep("por: x.por, f: f, c: c, y: S.year,\n      by: by, dy: by + K.life[0] + h % (K.life[1] - K.life[0] + 1), dm: 1 + (h >>> 8) % 12, cust: 1 };\n    if (st) o.st = st;", """por: x.por, nav: x.nav, f: f, c: c, y: S.year,
      by: x.by, dy: custDy(x), dm: 1 + (h >>> 8) % 12, cust: 1 };
    if (kid) { o.st = 'hidden'; o.y = x.by + K.adult - 1; if (f >= 0) o.j = S.factions[f].n; o.f = -1; }      // v0.55: 아직 어리다 — 숨어 있다가 장성하는 해에 섬길 군주에게(없으면 그 도시의 재야로)
    if (st) o.st = st;""")
c.rep("  var lords = L.filter(function (x) { return x.at === 'lord'; }).slice(0, K.lords), add = [], cnt = {};", "  L.forEach(function (x) { if (x.at === 'lord' && custPhase(x, S.year) === 'kid') x.at = 'free'; });      // v0.55: 어린 군주는 세력을 세우지 못한다 — 장성하면 재야로 나온다\n  var lords = L.filter(function (x) { return x.at === 'lord'; }).slice(0, K.lords), add = [], cnt = {};")
c.rep("if (f >= 0) { add.push(so(x, f, S.factions[f].cities[0])); if (cnt[f] !== undefined) cnt[f]++; return; }", "if (f >= 0) { add.push(so(x, f, S.factions[f].cities[0])); if (cnt[f] !== undefined && custPhase(x, S.year) === 'ok') cnt[f]++; return; }")
c.rep("if (so.cust) { o.cust = 1; o.grown = 1; if (so.sex) o.sex = so.sex; }      // v0.54", "if (so.cust) { o.cust = 1; o.grown = 1; if (so.sex) o.sex = so.sex; if (so.nav) o.nav = so.nav; }      // v0.54 · v0.55 수군")
c.rep("      desc: (from >= 0 ? S.factions[from].n", "      desc: custAge(x, S.year) + '세. ' + (from >= 0 ? S.factions[from].n")
# 내 부하
c.rep("    var x = customClean(defs[i]); if (!x || used[x.n]) continue;\n    var h = strHash('cust|' + x.n) >>> 0, by = G.year - CUSTOM_K.age + 1;", "    var x = customClean(defs[i]); if (!x || used[x.n]) continue;\n    var ph = custPhase(x, G.year), h = strHash('cust|' + x.n) >>> 0; if (ph === 'dead') continue;      // v0.55")
c.rep("j: null, capF: -1, dest: -1, eta: 0, pf: me, by: by, dy: by + CUSTOM_K.life[0] + h % (CUSTOM_K.life[1] - CUSTOM_K.life[0] + 1), dm: 1 + (h >>> 8) % 12, cust: 1, grown: 1 };\n    if (x.sex === 'f') o.sex = 'f';\n    G.officers.push(o); used[o.n] = 1; n++;", """j: null, capF: -1, dest: -1, eta: 0, pf: me, by: x.by, dy: custDy(x), dm: 1 + (h >>> 8) % 12, nav: x.nav, cust: 1, grown: 1 };
    if (x.sex === 'f') o.sex = 'f';
    if (ph === 'kid') { o.st = 'hidden'; o.f = -1; o.y = x.by + CUSTOM_K.adult - 1; o.j = G.factions[me].n0 || facName(me); o.loy = 0; o.merit = 0; kid++; } else n++;      // v0.55: 장성하는 해에 우리 군에 온다
    G.officers.push(o); used[o.n] = 1;""")
c.rep("used = {}, n = 0, i;\n  if (!hb || hb.owner !== me) return 0;", "used = {}, n = 0, kid = 0, i;\n  if (!hb || hb.owner !== me) return 0;")
c.rep("i < defs.length && n < CUSTOM_K.n; i++", "i < defs.length && n + kid < CUSTOM_K.n; i++")
c.save()
print('v055 s1 ok')
