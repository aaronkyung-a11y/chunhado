# -*- coding: utf-8 -*-
"""v0.32 (19) 계절 · 날씨 · 바람 — 규칙.
   · 계절은 달로 정해진다(봄 3 ~ 5 · 여름 6 ~ 8 · 가을 9 ~ 11 · 겨울 12 ~ 2).
   · 날씨(비 · 눈)와 바람(부는 쪽 6 · 세기 3)은 '판의 씨앗과 턴'으로 정해진다 — 난수 흐름을 쓰지 않고(저장할 것도 없다) 다음 턴의 날씨를 미리 알 수 있다.
   · 겨울: 이동력 × 0.85.  비 · 눈: 불이 한 턴에 2씩 줄고 번지지 않는다 · 화계 −20.  바람: 등지면 화계 + 세기 × 5, 안고 쏘면 −.
     강풍: 불이 줄지 않고(비 · 눈이면 1) 바람 부는 쪽 칸으로 번진다(60% · 숲 90%). 바람(세기 2): 바람 부는 쪽의 숲으로 40%.
   · WX_K.on 이 0 이면 0.31 과 글자 하나 다르지 않게 돈다(난수 흐름도 같다) — 규칙 시험(node)은 0, 브라우저는 1."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""/* 인연: 군주와 깊은 사이인 무장(군주 이름""",
      """/* v0.32 계절 · 날씨 · 바람.
   계절 0 봄(3 ~ 5월) · 1 여름(6 ~ 8) · 2 가을(9 ~ 11) · 3 겨울(12 ~ 2).  바람이 '부는 쪽'은 칸의 여섯 이웃과 같은 차례(0 동 · 1 서 · 2 북동 · 3 북서 · 4 남동 · 5 남서), 이름은 불어오는 쪽으로 부른다(동쪽으로 부는 바람 = 서풍).
   on: 켬(브라우저에서는 1, 규칙 시험(node)에서는 0 — 0 이면 0.31 과 똑같이 돈다. 날씨를 켠 시험은 tests/v32.js 와 WX=1 로 도는 sim · fuzz · zonecheck)
   snowMp 겨울의 이동력 곱 · rainP 계절마다 비 올 확률(%) · snowP 겨울에 눈 올 확률 · windP 계절마다 세기 1 · 2 · 3 의 몫(%) · dirSpan · strSpan 바람의 쪽 · 세기가 바뀌는 간격(턴)
   rainFire 비 · 눈일 때 화계 성공률에서 빼는 값 · windFire 바람을 등졌을 때 세기마다 더하는 값(안고 쏘면 뺀다) · rainBurn 비 · 눈일 때 불이 한 턴에 주는 수명
   windSpread 바람(세기 2)이 부는 쪽의 숲으로 번질 확률 · galeSpread · galeForest 강풍이 부는 쪽 칸(숲)으로 번질 확률 */
var SEASONS = ['봄', '여름', '가을', '겨울'];
var WIND_TO = ['동', '서', '북동', '북서', '남동', '남서'];
var WIND_NAME = ['서풍', '동풍', '남서풍', '남동풍', '북서풍', '북동풍'];
var WIND_OPP = [1, 0, 5, 4, 3, 2];
var WIND_ANG = [0, 180, -60, -120, 60, 120];                       // 화면에서의 각도(동 = 0, 시계 방향이 +)
var WIND_STR = ['', '미풍', '바람', '강풍'];
var WX_K = { on: typeof document !== 'undefined' ? 1 : 0, snowMp: 0.85, rainP: [18, 32, 14, 0], snowP: 30, windP: [[50, 35, 15], [60, 30, 10], [50, 35, 15], [45, 37, 18]],
  dirSpan: 3, strSpan: 2, rainFire: 20, windFire: 5, rainBurn: 2, windSpread: 40, galeSpread: 60, galeForest: 90 };

/* 인연: 군주와 깊은 사이인 무장(군주 이름""")
d.save()

c = F('src/core.js')
# 1) 날씨의 셈
c.rep("""/* 등용의 주사위: 대상에만 건다.""",
      """/* ---------- v0.32 계절 · 날씨 · 바람 ---------- */
function wxOn() { return !!WX_K.on; }
function seasonOf(m) { return (m === 12 || m <= 2) ? 3 : (m <= 5 ? 0 : (m <= 8 ? 1 : 2)); }
function turnMonth(t) { var x = (G.month - 1) * 3 + G.xun + (t - G.turn); return ((Math.floor(x / 3) % 12) + 12) % 12 + 1; }      // 턴 t 의 달(지금 날짜에서 센다)
function wxRoll(key, e) {                                             // omenRoll 과 같은 섞기 — 턴 대신 e 를 넣는다(0 이상 100 미만)
  var t = (G.seed0 | 0) ^ Math.imul((e | 0) + 0x7F4A7C15, 0x9E3779B1) ^ strHash(key);
  t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); t = Math.imul(t ^ (t >>> 13), 0x5bd1e995 | 1);
  return ((t ^ (t >>> 15)) >>> 0) / 4294967296 * 100;
}
/* 턴 t 의 날씨 → { t, m 달, s 계절, rain, snow, dir 바람이 부는 쪽(0 ~ 5), str 세기(1 ~ 3) } */
function wxAt(t) {
  var m = turnMonth(t), s = seasonOf(m), o = { t: t, m: m, s: s, rain: false, snow: false, dir: 0, str: 1 };
  o.dir = Math.min(5, Math.floor(wxRoll('wd', Math.floor(t / WX_K.dirSpan)) / 100 * 6));
  var r = wxRoll('ws', Math.floor(t / WX_K.strSpan)), P = WX_K.windP[s]; o.str = r < P[0] ? 1 : (r < P[0] + P[1] ? 2 : 3);
  var pr = wxRoll('wr', t); if (s === 3) o.snow = pr < WX_K.snowP; else o.rain = pr < WX_K.rainP[s];
  return o;
}
function wxNow() { return wxAt(G.turn); }
function wxText(x) { return SEASONS[x.s] + ' · ' + (x.snow ? '눈' : (x.rain ? '비' : '맑음')) + ' · ' + WIND_NAME[x.dir] + '(' + WIND_TO[x.dir] + '쪽으로) ' + WIND_STR[x.str]; }
/* 칸 (c1, r1) 에서 (c2, r2) 를 보는 쪽(0 ~ 5). 이웃이면 그 자리, 아니면 가장 가까운 쪽. 같은 칸이면 -1 */
function hexDir(c1, r1, c2, r2) {
  var d = (r1 & 1) ? NB_ODD : NB_EVEN, i;
  for (i = 0; i < 6; i++) if (c1 + d[i][0] === c2 && r1 + d[i][1] === r2) return i;
  var x = (c2 + 0.5 * (r2 & 1)) - (c1 + 0.5 * (r1 & 1)), y = (r2 - r1) * 0.8660254; if (!x && !y) return -1;
  var a = Math.atan2(y, x) * 180 / Math.PI, best = 0, bd = 999;
  for (i = 0; i < 6; i++) { var dd = Math.abs(((a - WIND_ANG[i] + 540) % 360) - 180); if (dd < bd) { bd = dd; best = i; } }
  return best;
}
function wxDown(c, r, dir) { var d = (r & 1) ? NB_ODD : NB_EVEN, cc = c + d[dir][0], rr = r + d[dir][1]; return inMap(cc, rr) ? [cc, rr] : null; }      // 바람 부는 쪽의 이웃 칸
/* 화계의 성공률에 날씨가 더하는 값 → { rain, wind, sum }. tu 가 없으면(빈 칸에 지르는 불) 비 · 눈만 본다 */
function wxFireTerms(u, tu) {
  var o = { rain: 0, wind: 0, sum: 0 }; if (!wxOn()) return o;
  var x = wxNow();
  if (x.rain || x.snow) o.rain = -WX_K.rainFire;
  if (tu) { var dr = hexDir(u.c, u.r, tu.c, tu.r); if (dr === x.dir) o.wind = x.str * WX_K.windFire; else if (dr >= 0 && dr === WIND_OPP[x.dir]) o.wind = -x.str * WX_K.windFire; }
  o.sum = o.rain + o.wind;
  return o;
}
/* 등용의 주사위: 대상에만 건다.""")

# 2) 겨울의 이동력 — 행군 일수의 셈도 그 턴의 달로
c.rep("""function uMaxMp(u) { var mp = UNIT_TYPES[u.type].mp; if (uHas(u, '강행')) mp += 3; return mp; }""",
      """function uMaxMpAt(u, t) {                                             // v0.32: 턴 t 의 이동력 — 겨울(12 ~ 2월)에는 × snowMp
  var mp = UNIT_TYPES[u.type].mp; if (uHas(u, '강행')) mp += 3;
  if (WX_K.on && seasonOf(turnMonth(t)) === 3) mp = Math.max(1, Math.round(mp * WX_K.snowMp));
  return mp;
}
function uMaxMp(u) { return uMaxMpAt(u, G.turn); }""")
c.rep("""  var full = uMaxMp(u), left = u.done ? 0 : u.mp, turns = 1;
  for (var i = 0; i < path.length; i++) {
    var c = path[i] % W, mc = moveCost(u, c, (path[i] - c) / W);
    if (mc > left) { turns++; left = full; }
    left -= mc;
  }
  return turns;""",
      """  var left = u.done ? 0 : u.mp, turns = 1, t = G.turn;                   // v0.32: 턴마다 그 달의 이동력으로(겨울에 걸치면 더 걸린다)
  for (var i = 0; i < path.length; i++) {
    var c = path[i] % W, mc = moveCost(u, c, (path[i] - c) / W);
    if (mc > left) { turns++; t++; left = uMaxMpAt(u, t); }
    left -= mc;
  }
  return turns;""")

# 3) 불: 비 · 눈이면 빨리 꺼지고 번지지 않는다 · 강풍이면 꺼지지 않고 바람 부는 쪽으로 번진다
c.rep("""  var keys = Object.keys(G.fires);
  for (i = 0; i < keys.length; i++) {
    k = +keys[i];
    var c = k % W, r = (k - c) / W;""",
      """  var keys = Object.keys(G.fires);
  var wx = (WX_K.on && keys.length) ? wxNow() : null, wet = !!(wx && (wx.rain || wx.snow)), gale = !!(wx && wx.str >= 3), blown = 0, bc = -1, br = -1;      // v0.32 날씨
  var dec = wx ? (gale ? (wet ? 1 : 0) : (wet ? WX_K.rainBurn : 1)) : 1;
  for (i = 0; i < keys.length; i++) {
    k = +keys[i];
    var c = k % W, r = (k - c) / W;""")
c.rep("""    if (G.fires[k] >= 2) {
      var ns = nbrs(c, r);
      for (var j = 0; j < ns.length; j++) { var nk = K(ns[j][0], ns[j][1]); if (!G.fires[nk] && terr(ns[j][0], ns[j][1]) === 'f' && chance(20)) G.fires[nk] = 2; }
    }
    G.fires[k]--;
    if (G.fires[k] <= 0) delete G.fires[k];
  }""",
      """    if (G.fires[k] >= 2 && !wet) {
      var ns = nbrs(c, r);
      for (var j = 0; j < ns.length; j++) { var nk = K(ns[j][0], ns[j][1]); if (!G.fires[nk] && terr(ns[j][0], ns[j][1]) === 'f' && chance(20)) G.fires[nk] = 2; }
    }
    if (wx && wx.str >= 2 && !wet) {                                   // v0.32: 바람 부는 쪽으로 번진다(강풍: 어느 땅이든 · 바람: 숲만)
      var dn = wxDown(c, r, wx.dir);
      if (dn && !G.fires[K(dn[0], dn[1])]) {
        var isF = terr(dn[0], dn[1]) === 'f', pp = gale ? (isF ? WX_K.galeForest : WX_K.galeSpread) : (isF ? WX_K.windSpread : 0);
        if (pp && chance(pp) && setFire(dn[0], dn[1], 2)) { blown++; bc = dn[0]; br = dn[1]; }
      }
    }
    G.fires[k] -= dec;
    if (G.fires[k] <= 0) delete G.fires[k];
  }
  if (blown) logMsg(WIND_NAME[wx.dir] + (gale ? ' 강풍' : '') + '에 불이 ' + WIND_TO[wx.dir] + '쪽으로 번졌다 (' + blown + '칸)', bc, br, -1, 0);""")

# 4) 계절이 바뀌면 기록에 한 줄
c.rep("""  if (G.xun > 2) { G.xun = 0; G.month++; if (G.month > 12) { G.month = 1; G.year++; } }""",
      """  if (G.xun > 2) { G.xun = 0; G.month++; if (G.month > 12) { G.month = 1; G.year++; } }
  if (WX_K.on && G.xun === 0 && G.month % 3 === 0) logMsg(SEASONS[seasonOf(G.month)] + '이 왔다' + (G.month === 12 ? ' — 눈길에 행군이 느려진다(이동력 ×' + WX_K.snowMp + ')' : (G.month === 3 ? ' — 눈이 녹아 행군이 풀린다' : '')), undefined, undefined, -1, 0);      // v0.32""")

# 5) 화계의 성공률
c.rep("""  if (!tu) return 92;
  var ti = uInt(tu);""",
      """  if (!tu) return ploy.id === 'fire' ? clamp(92 + wxFireTerms(u, null).sum, 5, 95) : 92;      // v0.32: 빈 칸에 지르는 불도 비 · 눈에는 약하다
  var ti = uInt(tu);""")
c.rep("""  if (ploy.id === 'fire' && uHas(u, '화공')) p += 20;
  return clamp(Math.round(p), 5, 95);""",
      """  if (ploy.id === 'fire' && uHas(u, '화공')) p += 20;
  if (ploy.id === 'fire') p += wxFireTerms(u, tu).sum;                 // v0.32 날씨: 비 · 눈 − · 바람을 등지면 + · 안으면 −
  return clamp(Math.round(p), 5, 95);""")
c.save()
print('s2_wx ok')
