/* ===== 천하도 — 규칙 엔진 (DOM 없음) ===== */
var W = MAPDATA.W, H = MAPDATA.H;
var G = null;                 // 게임 상태 (저장 대상)
var UMAP = {}, UAT = {};      // 런타임 색인: 부대 id→부대, 헥스→부대
var WAT = {};                 // v0.35(43): 헥스→들판의 진 · 망루(G.works)
var BAT = {}, PAT = {};       // 정적 색인: 헥스→거점 id, 헥스→{b, i}
var ADJ = [];                 // 거점 그래프
var REPORT = [];              // 이번 턴 전황 보고 (저장 안 함)
var EVQ = [];                 // 화면 연출용 이벤트 (저장 안 함)

function K(c, r) { return r * W + c; }
function inMap(c, r) { return c >= 0 && r >= 0 && c < W && r < H; }
function terr(c, r) { return MAPDATA.t.charAt(r * W + c); }
function isRoad(c, r) { return MAPDATA.road.charAt(r * W + c) === '1'; }
var NB_EVEN = [[1, 0], [-1, 0], [0, -1], [-1, -1], [0, 1], [-1, 1]];
var NB_ODD = [[1, 0], [-1, 0], [1, -1], [0, -1], [1, 1], [0, 1]];
function nbrs(c, r) {
  var d = (r & 1) ? NB_ODD : NB_EVEN, out = [], k6 = (r * W + c) * 6;
  for (var i = 0; i < 6; i++) { var cc = c + d[i][0], rr = r + d[i][1]; if (inMap(cc, rr) && !WALLB[k6 + i]) out.push([cc, rr]); }      // v0.21: 능선 너머는 이웃이 아니다
  return out;
}
/* v0.22: 능선을 따지지 않는 이웃 — 한 성의 부지끼리의 '옆'(합병 · 조폐 · 곡창). 걷거나 치는 데에는 쓰지 않는다 */
function nbrsAll(c, r) {
  var d = (r & 1) ? NB_ODD : NB_EVEN, out = [];
  for (var i = 0; i < 6; i++) { var cc = c + d[i][0], rr = r + d[i][1]; if (inMap(cc, rr)) out.push([cc, rr]); }
  return out;
}
function cubeX(c, r) { return c - ((r - (r & 1)) >> 1); }
function hdist(c1, r1, c2, r2) {
  var dx = cubeX(c1, r1) - cubeX(c2, r2), dz = r1 - r2;
  return Math.max(Math.abs(dx), Math.abs(dz), Math.abs(dx + dz));
}
function stepDir(c, r, dx, dz) { var x = cubeX(c, r) + dx, z = r + dz; return [x + ((z - (z & 1)) >> 1), z]; }
function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
/* ---------- 지형 표(빠른 경로 탐색용) ---------- */
var NHEX = W * H, NBR = new Int32Array(NHEX * 6), WALLB = new Uint8Array(NHEX * 6), WALLS = {}, TCH = new Uint8Array(NHEX), RDB = new Uint8Array(NHEX), ELV = new Uint8Array(NHEX);      // ELV: 칸의 높이 단계(v0.15)
var MC = [new Uint8Array(NHEX), new Uint8Array(NHEX), new Uint8Array(NHEX)];
(function () {
  for (var r = 0; r < H; r++) for (var c = 0; c < W; c++) {
    var k = r * W + c, t = MAPDATA.t.charAt(k), rd = MAPDATA.road.charAt(k) === '1', d = (r & 1) ? NB_ODD : NB_EVEN;
    TCH[k] = t.charCodeAt(0); RDB[k] = rd ? 1 : 0; ELV[k] = MAPDATA.e ? (parseInt(MAPDATA.e.charAt(k), 36) || 0) : 0;
    for (var i = 0; i < 6; i++) { var cc = c + d[i][0], rr = r + d[i][1]; NBR[k * 6 + i] = (cc >= 0 && rr >= 0 && cc < W && rr < H) ? rr * W + cc : -1; }
    for (var ci = 0; ci < 3; ci++) MC[ci][k] = (t === 'm' || t === 's' || t === 'x') ? 99 : (t === 'w' ? (rd ? 4 : 8) : (rd ? ROAD_COST[ci] : MOVE_COST[t][ci]));
  }
  /* v0.21 능선: [c1, r1, c2, r2, 관문] — 두 칸 사이의 변을 막는다(양쪽 다) */
  (MAPDATA.walls || []).forEach(function (w) {
    var a = w[1] * W + w[0], b = w[3] * W + w[2];
    [[a, b], [b, a]].forEach(function (p) {
      for (var i = 0; i < 6; i++) if (NBR[p[0] * 6 + i] === p[1]) { NBR[p[0] * 6 + i] = -1; WALLB[p[0] * 6 + i] = 1; }
      WALLS[p[0] * 65536 + p[1]] = 1;
    });
  });
})();
/* ---------- 배로 다니는 물(v0.45) ---------- WTR: 1 = 강 · 2 = 호수와 바닷가(뭍에서 NAVY_K.coast 칸 안). MC 의 물 칸은 '물에서 물로' 드는 값이고, 오르내리는 몫은 navX 가 더한다 */
var WTR = new Uint8Array(NHEX), WCOMP = new Int32Array(NHEX), WSIZE = [0];
(function () {
  var k, i, q = [], h = 0, D = new Int16Array(NHEX);
  for (k = 0; k < NHEX; k++) if (TCH[k] === 119) WTR[k] = 1; else if (TCH[k] !== 115) q.push(k);      // w 강 · s 바다와 호수
  while (h < q.length) { k = q[h++]; if (D[k] >= NAVY_K.coast) continue; for (i = 0; i < 6; i++) { var n = NBR[k * 6 + i]; if (n >= 0 && TCH[n] === 115 && !WTR[n]) { WTR[n] = 2; D[n] = D[k] + 1; q.push(n); } } }
  (MAPDATA.wx || []).forEach(function (x) { if (TCH[x] === 115 && !WTR[x]) WTR[x] = 2; });      // v0.53: 이주로 건너가는 먼바다의 뱃길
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
function walled(k1, k2) { return WALLS[k1 * 65536 + k2] === 1; }                 // 두 칸 사이에 능선이 있는가
/* 지나갈 수 있는 관문인가 — 제 세력의 관문만(v0.21) */
function gateOpen(f, k) { var bi = BAT[k]; if (bi === undefined) return false; var b = G.bases[bi]; return b.kind === 'gate' && b.owner === f; }
function clsIdx(u) { var cls = UNIT_TYPES[u.type].cls; return cls === 'horse' ? 1 : (cls === 'siege' ? 2 : 0); }
/* 조사: josa('관우', '이가') → '관우가' */
function josa(w, pair) {
  if (typeof JA_ !== 'undefined' && JA_) return w + (JOSA_JA[pair] || pair.charAt(1));      // v0.56
  var c = w.charCodeAt(w.length - 1), bat = (c >= 0xAC00 && c <= 0xD7A3) ? ((c - 0xAC00) % 28 !== 0) : (c >= 48 && c <= 57 ? '013678'.indexOf(w.charAt(w.length - 1)) >= 0 : false);
  return w + (bat ? pair.charAt(0) : pair.charAt(1));
}
function nf(n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

/* ---------- 난수 ---------- */
function rnd() {
  G.seed = (G.seed + 0x6D2B79F5) | 0;
  var t = G.seed;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
function ri(a, b) { return a + Math.floor(rnd() * (b - a + 1)); }
/* ---------- 미리 정해 둔 결과(v0.9) ----------
   등용과 계략의 성패는 '때(턴 또는 달) · 대상(· 계략 종류)'으로 미리 정해져 있다: 성공률이 p 일 때 주사위(0~100) < p 이면 성공.
   같은 턴에 같은 대상이면 몇 번을 물어도, 창을 다시 열어도, 저장을 다시 불러도 같다 — 그래서 군사가 하기 전에 말할 수 있다.
   G.rnd 흐름(G.seed)과는 따로 논다. */
function strHash(s) { var h = 2166136261 | 0; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h | 0; }
function omenRoll(key, monthly) {                                  // 0 이상 100 미만. monthly = 턴이 아니라 달마다 한 번 정해지는 것(그 달에는 같다)
  var e = monthly ? 0x40000 + G.year * 12 + G.month : (G.turn | 0);
  var t = (G.seed0 | 0) ^ Math.imul(e + 0x7F4A7C15, 0x9E3779B1) ^ strHash(key);
  t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); t = Math.imul(t ^ (t >>> 13), 0x5bd1e995 | 1);
  return ((t ^ (t >>> 15)) >>> 0) / 4294967296 * 100;
}
/* ---------- v0.32 계절 · 날씨 · 바람 ---------- */
function wxOn() { return !!WX_K.on; }
function seasonOf(m) { return (m === 12 || m <= 2) ? 3 : (m <= 5 ? 0 : (m <= 8 ? 1 : 2)); }
function turnMonth(t) { var x = (G.month - 1) * 3 + G.xun + (t - G.turn); return ((Math.floor(x / 3) % 12) + 12) % 12 + 1; }      // 턴 t 의 달(지금 날짜에서 센다)
function wxRoll(key, e) {                                             // omenRoll 과 같은 섞기 — 턴 대신 e 를 넣는다(0 이상 100 미만)
  var t = (G.seed0 | 0) ^ Math.imul((e | 0) + 0x7F4A7C15, 0x9E3779B1) ^ strHash(key);
  t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); t = Math.imul(t ^ (t >>> 13), 0x5bd1e995 | 1);
  return ((t ^ (t >>> 15)) >>> 0) / 4294967296 * 100;
}
/* 턴 t 의 날씨 → { t, m 달, s 계절, rain, snow, dir 바람이 부는 쪽(0 ~ 5), str 세기(0 없음 · 1 ~ 3) } */
function wxAt(t) {
  var m = turnMonth(t), s = seasonOf(m), o = { t: t, m: m, s: s, rain: false, snow: false, dir: 0, str: 1 };
  o.dir = Math.min(5, Math.floor(wxRoll('wd', Math.floor(t / WX_K.dirSpan)) / 100 * 6));
  var r = wxRoll('ws', Math.floor(t / WX_K.strSpan)), P = WX_K.windP[s]; o.str = r < WX_K.calmP[s] ? 0 : (r < P[0] ? 1 : (r < P[0] + P[1] ? 2 : 3));      // v0.34(17): 0 = 바람 없음(미풍의 몫에서 떼어 낸다)
  var pr = wxRoll('wr', t); if (s === 3) o.snow = pr < WX_K.snowP; else o.rain = pr < WX_K.rainP[s];
  return o;
}
function wxNow() { return wxAt(G.turn); }
function wxText(x) { return SEASONS[x.s] + ' · ' + (x.snow ? '눈' : (x.rain ? '비' : '맑음')) + ' · ' + (x.str ? WIND_NAME[x.dir] + '(' + WIND_TO[x.dir] + '쪽으로) ' + WIND_STR[x.str] : WIND_STR[0]); }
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
/* 화공의 성공률에 날씨가 더하는 값 → { rain, wind, sum }. tu 가 없으면(빈 칸에 지르는 불) 비 · 눈만 본다 */
function wxFireTerms(u, tu) {
  var o = { rain: 0, wind: 0, sum: 0 }; if (!wxOn()) return o;
  var x = wxNow();
  if (x.rain || x.snow) o.rain = -WX_K.rainFire;
  if (tu) { var dr = hexDir(u.c, u.r, tu.c, tu.r); if (dr === x.dir) o.wind = x.str * WX_K.windFire; else if (dr >= 0 && dr === WIND_OPP[x.dir]) o.wind = -x.str * WX_K.windFire; }
  o.sum = o.rain + o.wind;
  return o;
}
/* 등용의 주사위: 대상에만 건다. 달마다 한 번(v0.21: 재야 · 포로도 — 0.20 까지는 턴마다였다) */
function recruitRoll(t) { return omenRoll('r' + t.id, true); }
function recruitRollA(t) { return omenRoll('a|r' + t.id, true); }            // 군사의 조언이 맞는가
function ployKey(ploy, t) { return 'p' + ploy.id + (t.u ? 'u' + t.u.id : 'k' + K(t.c, t.r)); }   // 계략: 종류 + 대상 부대(부대가 없으면 칸). 턴마다
function ployRoll(ploy, t) { return omenRoll(ployKey(ploy, t)); }
function ployRollA(ploy, t) { return omenRoll('a|' + ployKey(ploy, t)); }
function chance(p) { return rnd() * 100 < p; }
function pick(arr) { return arr[Math.floor(rnd() * arr.length)]; }

/* ---------- 정적 색인 ---------- */
(function () {
  var i, j, b;
  for (i = 0; i < MAPDATA.bases.length; i++) {
    b = MAPDATA.bases[i];
    BAT[K(b.c, b.r)] = i;
    ADJ.push([]);
    var pl = MAPDATA.plots[b.n] || [];
    for (j = 0; j < pl.length; j++) PAT[K(pl[j][0], pl[j][1])] = { b: i, i: j };
  }
  for (i = 0; i < MAPDATA.edges.length; i++) {
    var e = MAPDATA.edges[i];
    ADJ[e[0]].push(e[3] ? { to: e[1], len: e[2], sea: 1 } : { to: e[1], len: e[2] });      // v0.45: sea = 뱃길(길을 그리지 않는다)
    ADJ[e[1]].push(e[3] ? { to: e[0], len: e[2], sea: 1 } : { to: e[0], len: e[2] });
  }
})();
/* 나루(v0.45): 도시마다 NAVY_K.portR 칸 안의 가장 가까운 물 칸(이어진 물이 NAVY_K.portMin 칸 넘는 것) — 없으면 -1. DOCK = 나루 그림이 서는 칸 */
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
/* 성역(城域): 성 둘레 ZONE_R 칸. 값 = 그 성의 번호, 성역 밖은 -1. 관문에는 성역이 없다.
   v0.8부터 이동을 막지 않는다(0.5~0.7에서는 경계를 넘으면 그 턴 이동이 끝났다) — 이름·고리 표시·긴장한 음악의 기준으로만 쓴다. */
var ZONE = new Int16Array(NHEX);
(function () {
  var i, c, r;
  for (i = 0; i < NHEX; i++) ZONE[i] = -1;
  for (i = 0; i < MAPDATA.bases.length; i++) {
    var b = MAPDATA.bases[i];
    if (b.k !== 'city') continue;
    for (r = Math.max(0, b.r - ZONE_R); r <= Math.min(H - 1, b.r + ZONE_R); r++) for (c = Math.max(0, b.c - ZONE_R - 1); c <= Math.min(W - 1, b.c + ZONE_R + 1); c++) {
      if (hdist(c, r, b.c, b.r) > ZONE_R) continue;
      var k = r * W + c;
      if (ZONE[k] < 0 || hdist(c, r, b.c, b.r) < hdist(c, r, MAPDATA.bases[ZONE[k]].c, MAPDATA.bases[ZONE[k]].r)) ZONE[k] = i;
    }
  }
})();
function zoneAt(c, r) { return ZONE[r * W + c]; }
function baseByName(n) { for (var i = 0; i < MAPDATA.bases.length; i++) if (MAPDATA.bases[i].n === n) return i; return -1; }

/* ---------- 접근자 ---------- */
function off(id) { return G.officers[id]; }
function fac(id) { return G.factions[id]; }
function unitAt(c, r) { return UAT[K(c, r)] || null; }
function baseAt(c, r) { var i = BAT[K(c, r)]; return i === undefined ? null : G.bases[i]; }
function plotAt(c, r) { var p = PAT[K(c, r)]; return p ? { base: G.bases[p.b], i: p.i, plot: G.bases[p.b].plots[p.i] } : null; }
function facAt(c, r) { var p = PAT[K(c, r)]; if (!p) return null; return G.bases[p.b].plots[p.i].fac; }
function reindex() {
  UMAP = {}; UAT = {};
  for (var i = 0; i < G.units.length; i++) { var u = G.units[i]; UMAP[u.id] = u; UAT[K(u.c, u.r)] = u; }
  WAT = {}; if (!G.works) G.works = [];                              // v0.35(43) — 옛 저장에는 없다
  for (i = 0; i < G.works.length; i++) WAT[K(G.works[i].c, G.works[i].r)] = G.works[i];
}
/* ====================== 군자금(v0.35 — 43) ======================
   싸우는 부대도 출진할 때 금을 싣는다(u.gold). 그 금으로 들판에서 —
     진(camp)   부대가 선 칸에 친다. 그 세력의 부대가 안에 있으면 받는 피해 ×campDef, 차례마다 기력 +campMorale. 남의 부대는 들어서지 못하고, 쳐서 부순다(내구 campHp). 지은 부대는 그 턴의 행동을 마친다
     망루(tower) 옆의 빈 땅에 세운다(가장 가까운 적 쪽). 차례마다 towerRange 칸 안의 적 부대를 모두 쏜다. 누구도 지나지 못하고, 적이 쳐서 부순다(내구 towerHp)
     v0.41: 둘 다 성에서 baseGap 칸은 떨어져야 하고(망루끼리는 towerGap), 짓는 데 날이 걸린다(workNeed) — w.left = 남은 턴. 공사는 제 부대가 한 칸 안에 있는 턴에만 나아간다(workTick)
     독려(cheer) 금을 풀어 기력 +cheerM(턴에 한 번 · 행동을 쓰지 않는다)      징발(forage) 금으로 병량을 산다(금 1 = 병량 forageK · 턴에 한 번 · 행동을 쓰지 않는다)
   G.works = [{ id, t: 'camp' | 'tower', f, c, r, hp, born, left }] */
function workAt(c, r) { return WAT[K(c, r)] || null; }
function towerAt(k) { var w = WAT[k]; return w && w.t === 'tower' ? w : null; }
function campOf(u) { var w = WAT[K(u.c, u.r)]; return w && w.t === 'camp' && w.f === u.f && !(w.left > 0) ? w : null; }      // 짓는 중인 진은 아직 진이 아니다
function workFull(t) { return t === 'tower' ? WAR_K.towerHp : WAR_K.campHp; }
function workShut(k, f) { var w = WAT[k]; return !!w && (w.t === 'tower' || (w.f !== f && !pactOn(f, w.f))); }      // 그 칸을 지날 수 없는가: 망루는 누구도, 진은 남(협정을 맺지 않은)만
/* 이 부대가 지으면 며칠(턴): 토목이면 바로. 아니면 부대에서 가장 높은 지력으로 — 90 이상은 바로, 75 이상 10일, 60 이상 20일, 그 아래 30일 */
function workNeed(u) { if (uHas(u, '토목')) return 0; var q = uInt(u); for (var i = 0; i < WAR_K.build.length; i++) if (q >= WAR_K.build[i][0]) return WAR_K.build[i][1]; return 3; }
function workBaseGap(c, r) { for (var i = 0; i < G.bases.length; i++) if (hdist(c, r, G.bases[i].c, G.bases[i].r) < WAR_K.baseGap) return G.bases[i]; return null; }      // 너무 가까운 성(없으면 null)
function workName(w) { return w.t === 'tower' ? '망루' : '진'; }
function workAdd(t, f, c, r, left) {
  if (!G.works) G.works = [];
  G.nextWork = (G.nextWork || 0) + 1;
  var w = { id: G.nextWork, t: t, f: f, c: c, r: r, hp: Math.round(workFull(t) * (left > 0 ? WAR_K.siteHp : 1)), born: G.turn };
  if (left > 0) w.left = left;
  G.works.push(w); WAT[K(c, r)] = w; return w;
}
function workRemove(w) { var i = G.works.indexOf(w); if (i >= 0) G.works.splice(i, 1); if (WAT[K(w.c, w.r)] === w) delete WAT[K(w.c, w.r)]; }
/* 세력 f 의 차례가 시작될 때: 제 부대가 한 칸 안에서 지키는 공사가 하루치(한 턴) 나아간다. 다 되면 내구가 차고 제 일을 시작한다 */
function workTick(f) {
  worksOf(f).forEach(function (w) {
    if (!(w.left > 0)) return;
    var by = null; for (var i = 0; i < G.units.length && !by; i++) { var x = G.units[i]; if (x.f === f && hdist(x.c, x.r, w.c, w.r) <= 1) by = x; }
    if (!by) return;
    w.left--;
    if (w.left > 0) return;
    delete w.left; w.hp = Math.min(workFull(w.t), w.hp + Math.round(workFull(w.t) * (1 - WAR_K.siteHp)));
    if (f === G.player && !G.aiOnly) { logMsg(josa(workName(w), '이가') + ' 완성되었다', w.c, w.r, f, 1); ev({ t: 'work', id: w.id, f: f, kind: w.t, c: w.c, r: w.r, n: uName(by), fin: 1 }); }
  });
}
function worksClear(f) { if (!G.works) return; worksOf(f).forEach(workRemove); }      // v0.41(78): 세력이 무너진 그 자리에서
/* 내 진 · 망루를 허문다(돌려받는 금은 없다) */
function cmdWorkDrop(id) {
  var w = (G.works || []).filter(function (x) { return x.id === id; })[0]; if (!w || w.f !== G.player) return ERR('내 진 · 망루가 아닙니다');
  workRemove(w); logMsg(josa(workName(w), '을를') + ' 허묾', w.c, w.r, w.f, 1); return { ok: true, w: w };
}
function worksOf(f, t) { return (G.works || []).filter(function (w) { return w.f === f && (!t || w.t === t); }); }
/* 망루를 세울 자리: 옆의 빈 땅(산 · 물 · 거점 · 시설 터 · 부대 · 다른 진 · 망루가 없는 칸) 가운데 가장 가까운 적(부대 · 거점) 쪽. v0.41: 성에서 baseGap 칸, 제 망루에서 towerGap 칸은 떨어져야 한다 */
function towerSpot(u) {
  var ns = nbrs(u.c, u.r), best = null, bd = 1e9, foes = [], mine = worksOf(u.f, 'tower');
  G.units.forEach(function (x) { if (x.f !== u.f && !pactOn(u.f, x.f) && hdist(u.c, u.r, x.c, x.r) <= 10) foes.push(x); });
  G.bases.forEach(function (b) { if (b.owner >= 0 && b.owner !== u.f && !pactOn(u.f, b.owner) && hdist(u.c, u.r, b.c, b.r) <= 10) foes.push(b); });
  for (var i = 0; i < ns.length; i++) {
    var c = ns[i][0], r = ns[i][1], k = K(c, r), t = terr(c, r);
    if (t === 'm' || t === 's' || t === 'x' || WTR[k] || UAT[k] || BAT[k] !== undefined || PAT[k] || WAT[k]) continue;
    if (workBaseGap(c, r) || mine.some(function (w) { return hdist(c, r, w.c, w.r) < WAR_K.towerGap; })) continue;
    var dd = 1e6 + i; foes.forEach(function (x) { dd = Math.min(dd, hdist(c, r, x.c, x.r) * 10 + i * 0.01); });
    if (dd < bd) { bd = dd; best = [c, r]; }
  }
  return best;
}
/* v0.38(54) 그 칸에 망루를 세우면 길이 끊기는가(길목): 둘레의 다닐 수 있는 칸들이 그 칸 없이도 서로 이어져 있지 않으면 길목이다 — AI 는 거기에 세우지 않는다(제 군사의 길까지 막힌다) */
function towerChoke(c, r) {
  var ns = nbrs(c, r).filter(function (q) { var t = terr(q[0], q[1]); return t !== 'm' && t !== 's' && t !== 'x' && !towerAt(K(q[0], q[1])); });
  if (ns.length < 2) return ns.length === 0;
  var seen = [0], q = [0], i;
  while (q.length) { var a = ns[q.pop()]; for (i = 0; i < ns.length; i++) if (seen.indexOf(i) < 0 && hdist(a[0], a[1], ns[i][0], ns[i][1]) === 1) { seen.push(i); q.push(i); } }
  return seen.length < ns.length;
}
function warErr(u, kind) {                                            // 지금 이 부대가 그 일을 할 수 없는 까닭('' = 할 수 있다)
  if (!u || !UMAP[u.id]) return '부대가 없습니다';
  if (u.type === 'trans') return '수송대는 할 수 없습니다';
  if (u.status) return '명령을 내릴 수 없습니다';
  var cost = WAR_K[kind]; if (cost === undefined) return '알 수 없는 일입니다';
  if ((u.gold || 0) < cost) return '군자금이 부족합니다 (금 ' + cost + ' 필요)';
  var k = K(u.c, u.r);
  if (kind === 'camp' || kind === 'tower') {
    if (u.done) return '이미 행동을 마쳤습니다';
    if (kind === 'camp') { if (WAT[k]) return '이미 ' + josa(workName(WAT[k]), '이가') + ' 있습니다'; if (wet(u.c, u.r) || PAT[k] || BAT[k] !== undefined) return '여기에는 진을 칠 수 없습니다'; var gb = workBaseGap(u.c, u.r); if (gb) return gb.n + '에 너무 가깝습니다 — 성에서 ' + WAR_K.baseGap + '칸은 떨어져야 합니다'; }
    else if (!towerSpot(u)) {                                       // 까닭을 가려 말한다
      var gt = workBaseGap(u.c, u.r); if (gt && hdist(u.c, u.r, gt.c, gt.r) < WAR_K.baseGap - 1) return gt.n + '에 너무 가깝습니다 — 성에서 ' + WAR_K.baseGap + '칸은 떨어져야 합니다';
      if (worksOf(u.f, 'tower').some(function (w) { return hdist(u.c, u.r, w.c, w.r) < WAR_K.towerGap; })) return '우리 망루가 가깝습니다 — 망루끼리는 ' + WAR_K.towerGap + '칸을 띄웁니다';
      return '옆에 망루를 세울 자리가 없습니다(성에서 ' + WAR_K.baseGap + '칸 · 빈 땅)';
    }
  } else if (kind === 'cheer') { if (u.cheerT === G.turn) return '이번 턴에는 이미 독려했습니다'; if (u.morale >= 100) return '기력이 가득합니다'; }
  else if (kind === 'forage') { if (u.forageT === G.turn) return '이번 턴에는 이미 징발했습니다'; }
  return '';
}
function cmdWar(u, kind) {
  var why = warErr(u, kind); if (why) return ERR(why);
  var res = { ok: true, kind: kind, c: u.c, r: u.r, cost: WAR_K[kind] };
  u.gold -= WAR_K[kind];
  if (kind === 'camp' || kind === 'tower') {
    var sp = kind === 'tower' ? towerSpot(u) : [u.c, u.r]; res.left = workNeed(u); res.c = sp[0]; res.r = sp[1];
    res.id = workAdd(kind, u.f, sp[0], sp[1], res.left).id; u.done = true; u.ox = -1;
    if (u.f === G.player) logMsg(uName(u) + ' — ' + (kind === 'camp' ? (res.left ? '진을 치기 시작' : '진을 침') : (res.left ? '망루를 세우기 시작' : '망루를 세움')) + ' (금 −' + WAR_K[kind] + (res.left ? ' · ' + res.left * 10 + '일' : '') + ')', sp[0], sp[1], u.f, 1);
  }
  else if (kind === 'cheer') { var m0 = u.morale; u.morale = Math.min(100, u.morale + WAR_K.cheerM); u.cheerT = G.turn; res.n = u.morale - m0; }
  else { res.n = WAR_K.forage * WAR_K.forageK; u.food += res.n; u.forageT = G.turn; }
  return res;
}
/* 세력 f 의 차례가 시작될 때: f 의 망루마다 사거리 안의 적 부대를 모두 쏜다(v0.41 — 전에는 가장 가까운 하나) */
function towersFire(f) {
  if (!G.works || !G.works.length) return;
  G.works.slice().forEach(function (w) { if (!G.factions[w.f] || !G.factions[w.f].alive) workRemove(w); });      // 옛 저장에 남은, 이미 무너진 세력의 것
  worksOf(f, 'tower').forEach(function (w) {
    if (w.left > 0) return;
    var L = G.units.filter(function (x) { return x.f !== f && !pactOn(f, x.f) && hdist(w.c, w.r, x.c, x.r) <= WAR_K.towerRange; });
    L.sort(function (x, y) { return hdist(w.c, w.r, x.c, x.r) - hdist(w.c, w.r, y.c, y.r) || x.troops - y.troops || x.id - y.id; });
    var hits = [], tfs = {};
    L.forEach(function (x) {
      if (!UMAP[x.id]) return;
      var dmg = ri(WAR_K.towerDmg[0], WAR_K.towerDmg[1]), h = { tf: x.f, tc: x.c, tr: x.r, tid: x.id, dmg: dmg, name: uName(x) };
      h.dead = !!hurtUnit(x, dmg, f, null); hits.push(h); tfs[h.tf] = 1;
      if (f === G.player || h.tf === G.player) logMsg(facName(f) + '군의 망루가 ' + josa(h.name, '을를') + ' 쏨 (병력 -' + nf(dmg) + ')' + (h.dead ? ' — 궤멸' : ''), h.tc, h.tr, h.tf === G.player ? h.tf : f, 1);
    });
    if (!hits.length) return;
    var h0 = hits.filter(function (h) { return h.tf === G.player; })[0] || hits[0];      // 화면은 내 부대가 맞은 것을 앞에
    ev({ t: 'tower', f: f, tf: h0.tf, c: w.c, r: w.r, tc: h0.tc, tr: h0.tr, tid: h0.tid, dmg: h0.dmg, dead: h0.dead, name: h0.name, hits: hits });
  });
}
/* v0.35(45): 두 칸 떨어진 곳을 쏠 때 그 사이가 큰 산으로 막혔는가 — 사이의 칸(둘 모두의 이웃)이 하나면 그 칸이, 둘이면 둘 다 산('m')일 때 막힌 것 */
function losBlocked(c1, r1, c2, r2) {
  if (hdist(c1, r1, c2, r2) !== 2) return false;
  var a = nbrs(c1, r1), n = 0, m = 0;
  for (var i = 0; i < a.length; i++) if (hdist(a[i][0], a[i][1], c2, r2) === 1) { n++; if (terr(a[i][0], a[i][1]) === 'm') m++; }
  return n > 0 && m === n;
}
function shotBlocked(u, c, r) { return (u.type === 'bow' || afloat(u)) && losBlocked(u.c, u.r, c, r); }
function bowBack(d, u) { return (d.type === 'bow' || (afloat(d) && shipOf(d).range > 1)) && hdist(d.c, d.r, u.c, u.r) <= uRange(d) && !shotBlocked(d, u.c, u.r); }      // 맞은 노병 d 가 u 에게 되쏠 수 있는가      // 노병만 — 벽력거는 넘겨 던지고 계략은 넘어간다
function facName(f) { return f < 0 ? '재야' : G.factions[f].name; }
function isLord(o) { return o.f >= 0 && G.factions[o.f].lord === o.id; }
/* ---------- 군사(軍師, v0.9) ----------
   세력마다 한 사람. 군주는 될 수 없다. 출진해 있거나 다른 거점으로 가는 중이어도 군사다. 사로잡히거나 죽거나 떠나면 자리가 비고, 그 세력의 차례가 올 때 지력이 가장 높은 무장으로 채운다. */
function advOk(o, f) { return !!o && o.f === f && (o.st === 'active' || o.st === 'travel') && G.factions[f].lord !== o.id; }
function facAdv(f) { var F = G.factions[f]; if (!F || F.adv === undefined || F.adv < 0) return null; var o = off(F.adv); return advOk(o, f) ? o : null; }
function advCandidates(f) { return G.officers.filter(function (o) { return advOk(o, f); }).sort(function (a, b) { return b.int - a.int || a.id - b.id; }); }
function autoAdvisor(f) { var c = advCandidates(f); G.factions[f].adv = c.length ? c[0].id : -1; return c.length ? c[0] : null; }
function setAdvisor(f, id) { var o = off(id); if (!advOk(o, f)) return ERR('군사로 삼을 수 없는 무장입니다'); G.factions[f].adv = o.id; return { ok: true }; }
/* 조언이 맞을 확률(%): 군사의 지력 그대로. 상대가 더 똑똑하면 그 차이 × k 만큼 깎인다(상대의 지력이 없는 일은 tInt = 0) */
function adviceAcc(A, tInt) { return clamp(Math.round(A.int - Math.max(0, (tInt || 0) - A.int) * ADVISE.k), ADVISE.min, 100); }
/* 조언: { adv, acc, says } — says = "통한다"고 말하는가. 군사가 없으면 null.
   roll = 그 일의 주사위(recruitRoll·ployRoll), rollA = '조언이 맞는가'의 주사위(recruitRollA·ployRollA), p = 성공률, tInt = 상대의 지력.
   실제 결과(roll < p)를 acc% 의 확률로 바르게, 나머지는 거꾸로 말한다. '맞는가'도 대상에만 걸려 있어, 군사를 바꿔 물어도 새 정보가 생기지 않는다 */
function advise(f, roll, rollA, p, tInt) { return adviseBy(facAdv(f), roll, rollA, p, tInt); }
function adviseBy(A, roll, rollA, p, tInt) {                       // v0.20: 조언하는 이를 정해서(싸움터에서는 부대의 참모)
  if (!A) return null;
  var real = roll < p, acc = adviceAcc(A, tInt);
  return { adv: A, acc: acc, says: rollA < acc ? real : !real };
}
/* v0.20 부대의 참모: 싸움터에서 헤아리는 사람 — 부장 가운데 지력과 통솔이 높은 쪽(지력을 조금 더 친다). 부장이 없으면 주장 자신.
   staffRead = 어느 수가 가장 나은지 바르게 짚을 확률(%) · staffErr = 예상 피해가 벌어지는 폭(0 ~ 0.4) */
var STAFF = { readK: 1.15, readMin: 50, errAt: 88, errMax: 0.4 };
function uStaff(u) {
  var best = null, bv = -1;
  for (var i = 1; i < u.off.length; i++) { var o = off(u.off[i]); if (!o) continue; var v = o.int * 1.2 + o.ldr; if (v > bv) { bv = v; best = o; } }
  return best || uLeader(u);
}
function staffRead(o) { return clamp(Math.round((o.ldr * 0.6 + o.int * 0.4) * STAFF.readK), STAFF.readMin, 100); }
function staffErr(o) { return clamp((STAFF.errAt - o.ldr) / 100, 0, STAFF.errMax); }
function dateStr() { return G.year + '년 ' + G.month + '월 ' + ['상순', '중순', '하순'][G.xun]; }
function dateOfTurn(t, y0) { var m = Math.floor((t - 1) / 3); return ((y0 || SCENARIO.year || 194) + Math.floor(m / 12)) + '년 ' + (m % 12 + 1) + '월 ' + ['상순', '중순', '하순'][(t - 1) % 3]; }   // 턴 번호 → 날짜(1턴 = 194년 1월 상순)
/* ---------- 초반 보호 ---------- */
function peaceFor(troops) {               // 시작 병력 → 보호 턴 수
  for (var i = 0; i < PEACE_PLAYER.length; i++) if (troops < PEACE_PLAYER[i][0]) return PEACE_PLAYER[i][1];
  return PEACE_ALL;
}
function peaceTurns(f) {                 // 세력 f 로 시작하면 몇 턴 보호받는가(지금 가진 병력으로 — 새 판을 만들 때 부른다)
  var t = 0; G.bases.forEach(function (b) { if (b.owner === f) t += b.troops; });
  return peaceFor(t);
}
/* 시나리오에서 세력 i 가 처음 가진 병력(성 + 관문) — newGame 과 같은 셈. 판을 만들기 전(군주 고르기)에 쓴다 */
function startTroops(i, S) {                 // v0.23: S = 들여다볼 시대(없으면 지금 판의 시대)
  S = S || SCENARIO;
  var sf = S.factions[i], st = sf.start || START[sf.n] || [10000, 1500, 15000, 1000], t = 0, j;
  for (j = 0; j < sf.cities.length; j++) t += Math.round(st[0] * (j === 0 ? 1 : (sf.mul || 0.55)) / 100) * 100;
  for (var gn in S.gates) if (S.gates[gn] === i && baseByName(gn) >= 0) t += 2000;
  return t;
}
/* ================= 외교(v0.14) =================
   G.dip = { rel: { 'a-b': 우호도 }, pact: { 'a-b': { t: 'truce' | 'ally', until: 턴, by: 청한 세력 } }, cd: { 'f:t': 다시 청할 수 있는 턴 }, gift: { 'f:t': 선물한 턴 },
             war: { 'a-b': 마지막으로 서로 친 턴 }, offers: [{ from, kind, turn }] (AI 가 플레이어에게 청해 온 것 — 그 턴에만 살아 있다) } */
function dipInit() { return { rel: {}, pact: {}, cd: {}, gift: {}, war: {}, offers: [], v: 1 }; }
function dipOf() { if (!G.dip) G.dip = dipInit(); return G.dip; }
function dipKey(a, b) { return a < b ? a + '-' + b : b + '-' + a; }
function dipFac(f) { return f >= 0 && !!G.factions[f] && G.factions[f].alive; }
function relOf(a, b) { if (!G.dip) return DIP_K.rel0; var v = G.dip.rel[dipKey(a, b)]; return v === undefined ? DIP_K.rel0 : v; }
function relAdd(a, b, d) { if (a === b || !dipFac(a) || !dipFac(b)) return relOf(a, b); var D = dipOf(), v = clamp(Math.round(relOf(a, b) + d), 0, 100); D.rel[dipKey(a, b)] = v; return v; }
function relWord(v) { return v >= 80 ? '친밀' : (v >= 60 ? '우호' : (v >= 40 ? '보통' : (v >= 20 ? '냉담' : '적대'))); }
/* 두 세력 사이에 살아 있는 협정(없으면 null) */
function pactOf(a, b) {
  if (!G.dip || a === b || a < 0 || b < 0) return null;
  var p = G.dip.pact[dipKey(a, b)];
  return p && G.turn < p.until && dipFac(a) && dipFac(b) ? p : null;
}
function pactOn(a, b) { return !!pactOf(a, b); }
function pactLeft(a, b) { var p = pactOf(a, b); return p ? p.until - G.turn : 0; }
/* 세력의 힘: 거점과 부대의 병력을 모두 더한 것 */
function dipPower(f) {
  var t = 0, i;
  for (i = 0; i < G.bases.length; i++) if (G.bases[i].owner === f) t += G.bases[i].troops;
  for (i = 0; i < G.units.length; i++) if (G.units[i].f === f) t += G.units[i].troops;
  return t;
}
/* 세력 t 가 except 말고 다른 세력과 싸우는 중인가(warTurns 턴 안에 서로 쳤다) */
function dipBusy(t, except) {
  if (!G.dip) return false;
  for (var i = 0; i < G.factions.length; i++) {
    if (i === t || i === except || !dipFac(i)) continue;
    var w = G.dip.war[dipKey(t, i)];
    if (w !== undefined && G.turn - w <= DIP_K.warTurns) return true;
  }
  return false;
}
/* 세력 f 가 (사신 o 를 보내) t 에게 kind 를 청할 때 받아들일 확률(%)과 그 내역 */
function dipTerms(f, t, kind, o) {
  var K = DIP_K, rel = relOf(f, t), pf = dipPower(f), pt = dipPower(t);
  var stat = o ? (kind === 'ally' ? o.cha : o.pol) : 70;
  var rt = Math.max(1, pf) / Math.max(1, pt), pow = rt >= 1 ? Math.min((rt - 1) * K.powK, K.powHi) : -Math.min((1 / rt - 1) * K.powK, K.powLo);      // 우리가 두 배면 +powK, 저쪽이 두 배면 −powK
  var x = { rel: rel, base: kind === 'ally' ? K.allyBase : K.truceBase, envoy: Math.round((stat - 70) * K.envoyK), pow: Math.round(pow), busy: dipBusy(t, f) ? K.busy : 0, coal: coalVsOf(t) === f ? COAL_K.terms : 0 };      // coal(v0.43): 우리를 겨눈 연합에 든 세력은 덜 응한다
  x.p = clamp(x.rel + x.base + x.envoy + x.pow + x.busy + x.coal, 0, K.askHi);
  if (kind === 'ally' && rel < K.allyRel) { x.p = 0; x.low = true; }
  return x;
}
function dipChance(f, t, kind, o) { return dipTerms(f, t, kind, o).p; }
function dipCool(f, t) { var D = G.dip, v = D ? D.cd[f + ':' + t] : 0; return v && v > G.turn ? v - G.turn : 0; }
/* 지금 f 가 t 에게 kind 를 청할 수 있는가 → '' 이면 된다, 아니면 안 되는 까닭 */
function dipCan(f, t, kind) {
  if (f === t || !dipFac(f) || !dipFac(t)) return '상대할 세력이 아닙니다';
  if (kind === 'coal') { var C0 = coalNow(); return !C0 || C0.lead !== f || C0.vs === t || C0.mem.indexOf(t) >= 0 ? '이미 지나간 격문입니다' : (pactOn(t, C0.vs) ? '그 세력과 협정을 맺고 있습니다' : ''); }      // v0.43(99)
  var p = pactOf(f, t);
  if (kind === 'truce' && p) return p.t === 'ally' ? '이미 동맹입니다' : '이미 정전 중입니다';
  if (kind === 'ally' && p && p.t === 'ally') return '이미 동맹입니다';
  if (kind === 'ally' && relOf(f, t) < DIP_K.allyRel) return '우호가 ' + DIP_K.allyRel + ' 이상이어야 동맹을 청할 수 있습니다';
  var c = dipCool(f, t);
  if (c) return dipDays(c) + ' 뒤에 다시 청할 수 있습니다';
  return '';
}
function dipDays(n) { return n * 10 + '일'; }
/* 저쪽에서 말로 맞설 사람: 군사 → 지력이 가장 높은 무장 → 군주 */
function dipSpeaker(t) {
  var a = facAdv(t); if (a) return a;
  var os = facOfficers(t), best = null;
  for (var i = 0; i < os.length; i++) if (!best || os[i].int > best.int) best = os[i];
  return best || off(G.factions[t].lord);
}
/* 협정을 맺는다(규칙 안에서만 부른다) */
function dipSign(f, t, kind) {
  var D = dipOf(), K = DIP_K, out = coalVsOf(f) === t ? f : (coalVsOf(t) === f ? t : -1);
  D.pact[dipKey(f, t)] = { t: kind, until: G.turn + (kind === 'ally' ? K.allyTurns : K.truceTurns), by: f };
  relAdd(f, t, kind === 'ally' ? K.okRelAlly : K.okRelTruce);
  if (out >= 0) logMsg(facName(out) + '군이 ' + coalName(G.coal) + '에서 빠졌다', undefined, undefined, G.coal.vs === G.player || out === G.player ? G.player : out, 2);      // v0.43(99)
  var c = facCities(t)[0] || facBases(t)[0];
  var mine = !G.aiOnly && (f === G.player || t === G.player);
  logMsg(facName(f) + '군과 ' + facName(t) + '군이 ' + (kind === 'ally' ? '동맹을 맺었다' : '정전하기로 했다') + ' — ' + dipDays(D.pact[dipKey(f, t)].until - G.turn), c ? c.c : undefined, c ? c.r : undefined, mine ? G.player : f, mine ? 2 : 1);
}
/* 친선: 금을 보내 우호를 올린다 */
function cmdGift(b, id, t) {
  var f = b.owner, K = DIP_K, os = getIdle(b, [id]); if (!os) return ERR('보낼 무장을 고르세요');
  if (f === t || !dipFac(t)) return ERR('상대할 세력이 아닙니다');
  var D = dipOf();
  if (D.gift[f + ':' + t] === G.turn) return ERR('이번 턴에는 이미 선물을 보냈습니다');
  if (relOf(f, t) >= 100) return ERR('우호가 이미 가장 높습니다');
  if (b.gold < K.giftGold) return ERR('금이 부족합니다(금 ' + K.giftGold + ')');
  if (!needAP(f, AP.gift)) return ERR('행동력이 부족합니다');
  useAP(f, AP.gift); b.gold -= K.giftGold; markActed(os, 10);
  var add = K.giftBase + Math.round(os[0].pol / K.giftPol), r0 = relOf(f, t), r1 = relAdd(f, t, add);
  D.gift[f + ':' + t] = G.turn;
  logMsg(os[0].n + ', ' + facName(t) + '군에 선물 — 우호 ' + r0 + ' → ' + r1, b.c, b.r, f, 0);
  return { ok: true, add: r1 - r0, rel: r1, o: os[0].id };
}
/* 설전으로 담판을 지을 수 있는가 · 그 판을 만든다(등용의 설전과 같은 꼴) */
function dipTalkOk(b, o, t, kind) { var p = dipChance(b.owner, t, kind, o); return !dipCan(b.owner, t, kind) && p >= DIP_K.talkMin && p < 100; }
function dipTalkNew(b, o, t, kind) {
  var p = dipChance(b.owner, t, kind, o), S = duelNew('talk', o, dipSpeaker(t), { hpD: Math.round(DUEL_K.hp * (1 + (DIP_K.talkHp - p) / 100)) });
  S.db = b.id; S.do = o.id; S.dt = t; S.dk = kind; S.dp = p;
  return S;
}
/* 정전 · 동맹을 청한다. S = 끝난 설전(있으면 그 승패가 주사위를 대신한다) */
function cmdTreaty(b, id, t, kind, S) {
  var f = b.owner, K = DIP_K, os = getIdle(b, [id]); if (!os) return ERR('보낼 무장을 고르세요');
  if (kind !== 'truce' && kind !== 'ally') return ERR('알 수 없는 제안입니다');
  var why = dipCan(f, t, kind); if (why) return ERR(why);
  if (S && (S.kind !== 'talk' || !S.over || S.used || S.db !== b.id || S.do !== id || S.dt !== t || S.dk !== kind)) return ERR('설전의 결과가 맞지 않습니다');
  if (!needAP(f, AP.treaty)) return ERR('행동력이 부족합니다');
  useAP(f, AP.treaty); markActed(os, 20);
  var p = dipChance(f, t, kind, os[0]), ok = S ? S.win === 'a' : rnd() * 100 < p;
  if (S) S.used = true;
  if (ok) { dipSign(f, t, kind); os[0].merit += 80; return { ok: true, success: true, p: p, kind: kind, o: os[0].id, until: dipOf().pact[dipKey(f, t)].until }; }
  var D = dipOf(); D.cd[f + ':' + t] = G.turn + K.cool; relAdd(f, t, -K.refuse);
  logMsg(facName(t) + '군이 ' + PACT_NAME[kind] + ' 제안을 물리쳤다', b.c, b.r, f, 0);
  return { ok: true, success: false, p: p, kind: kind, o: os[0].id, cool: K.cool };
}
/* 협정을 깬다(행동력 · 사신 없이 바로). 그 세력과의 우호가 크게 내리고, 다른 세력들도 믿지 않게 된다 */
function cmdBreak(f, t) {
  var p = pactOf(f, t); if (!p) return ERR('맺은 협정이 없습니다');
  var D = dipOf(), K = DIP_K, kind = p.t;
  delete D.pact[dipKey(f, t)];
  relAdd(f, t, -K.breakRel);
  for (var i = 0; i < G.factions.length; i++) if (i !== f && i !== t && dipFac(i)) relAdd(f, i, -K.breakOthers);
  D.cd[f + ':' + t] = G.turn + K.breakCool; D.cd[t + ':' + f] = G.turn + K.breakCool;
  var c = facCities(t)[0] || facBases(t)[0];
  logMsg(facName(f) + '군이 ' + facName(t) + '군과의 ' + PACT_NAME[kind] + '을 깼다', c ? c.c : undefined, c ? c.r : undefined, f === G.player || t === G.player ? G.player : f, 2);
  return { ok: true, kind: kind };
}
/* AI 가 플레이어에게 청해 온 것에 답한다 */
function dipOffers() { var D = G.dip; return D ? D.offers.filter(function (x) { return x.turn === G.turn && dipFac(x.from) && !dipCan(x.from, G.player, x.kind); }) : []; }
function dipAnswer(from, kind, yes) {
  var D = dipOf(), i = -1;
  for (var j = 0; j < D.offers.length; j++) if (D.offers[j].from === from && D.offers[j].kind === kind && D.offers[j].turn === G.turn) i = j;
  if (i < 0) return ERR('그런 제안이 없습니다');
  D.offers.splice(i, 1);
  if (dipCan(from, G.player, kind)) return ERR('지금은 맺을 수 없습니다');
  if (kind === 'coal') { if (yes) coalJoin(G.player); else relAdd(from, G.player, -DIP_K.refuse); return { ok: true, success: !!yes, kind: kind }; }      // v0.43(99)
  if (yes) { dipSign(from, G.player, kind); return { ok: true, success: true, kind: kind }; }
  D.cd[from + ':' + G.player] = G.turn + DIP_K.cool; relAdd(from, G.player, -DIP_K.refuse);
  return { ok: true, success: false, kind: kind };
}
/* 서로 쳤을 때: 우호가 내려가고, 싸우는 중이라고 적어 둔다 */
function dipHit(f, tf, fell) {
  if (f === tf || !dipFac(f) || tf < 0 || !G.factions[tf]) return;
  dipOf().war[dipKey(f, tf)] = G.turn;
  if (fell) G.factions[f].rest = G.turn + Math.round(RIVAL_K.rest / ambOf(f));            // v0.43(99): 숨 고르기(AI 만 읽는다)
  if (dipFac(tf)) relAdd(f, tf, -(DIP_K.hitRel + (fell ? DIP_K.fallRel : 0)));
}
/* ---------- 출병 요청 · AI 끼리의 협정(v0.16) ---------- */
/* 세력마다 이웃한 세력(거점이 길로 이어진) */
function dipNbrs() {
  var N = {}, i, j;
  for (i = 0; i < G.bases.length; i++) {
    var b = G.bases[i]; if (b.owner < 0) continue;
    for (j = 0; j < ADJ[i].length; j++) { var o = G.bases[ADJ[i][j].to].owner; if (o >= 0 && o !== b.owner) { if (!N[b.owner]) N[b.owner] = {}; N[b.owner][o] = 1; } }
  }
  return N;
}
function dipNear(a, b, N) { N = N || dipNbrs(); return !!(N[a] && N[a][b]); }
/* 세력 f 가 두려워할 큰 적: 이웃한 세력 가운데 병력이 threat 배 이상인 가장 센 세력(없으면 -1) */
function dipThreat(f, N) {
  N = N || dipNbrs(); var pf = dipPower(f), best = -1, bp = 0;
  for (var k in N[f] || {}) { var x = +k; if (!dipFac(x)) continue; var px = dipPower(x); if (px >= pf * DIP_K.threat && px > bp) { bp = px; best = x; } }
  return best;
}
/* 세력 f 가 지금 먼저 노리기로 한 상대(출병 요청을 받아들인 것). 없으면 -1 */
function dipAimOf(f) { var D = G.dip, a = D && D.aim ? D.aim[f] : null; return a && a.until > G.turn && dipFac(a.f) && !pactOn(f, a.f) ? a.f : -1; }
function dipAimLeft(f) { var D = G.dip, a = D && D.aim ? D.aim[f] : null; return dipAimOf(f) >= 0 ? a.until - G.turn : 0; }
/* f 가 동맹 t 에게 x 를 쳐 달라고 청할 수 있는가 → '' 이면 된다 */
function aimCan(f, t, x) {
  var p = pactOf(f, t);
  if (!p || p.t !== 'ally') return '동맹을 맺은 세력에게만 청할 수 있습니다';
  if (x === f || x === t || !dipFac(x)) return '칠 상대가 아닙니다';
  if (pactOn(t, x)) return facName(t) + '군이 그 세력과 협정을 맺고 있습니다';
  if (pactOn(f, x)) return '우리가 그 세력과 협정을 맺고 있습니다';
  if (!dipNear(t, x)) return facName(t) + '군의 거점과 이웃해 있지 않습니다';
  if (dipAimOf(t) >= 0) return '이미 ' + facName(dipAimOf(t)) + '군을 치기로 했습니다 (' + dipDays(dipAimLeft(t)) + ' 남음)';
  var D = G.dip, c = D && D.cd[f + ':' + t + ':aim']; if (c && c > G.turn) return dipDays(c - G.turn) + ' 뒤에 다시 청할 수 있습니다';
  return '';
}
function aimTerms(f, t, x, o) {
  var K = DIP_K, rel = relOf(f, t), pt = dipPower(t), px = dipPower(x), rt = Math.max(1, pt) / Math.max(1, px);
  var pow = rt >= 1 ? Math.min((rt - 1) * K.powK, K.powHi) : -Math.min((1 / rt - 1) * K.powK, K.powLo), w = G.dip ? G.dip.war[dipKey(t, x)] : undefined;
  var q = { rel: rel, base: K.aimBase, envoy: Math.round(((o ? o.cha : 70) - 70) * K.envoyK), pow: Math.round(pow), war: w !== undefined && G.turn - w <= K.warTurns ? K.aimWar : 0 };
  q.p = clamp(q.rel + q.base + q.envoy + q.pow + q.war, 0, K.askHi);
  return q;
}
function cmdAim(b, id, t, x) {
  var f = b.owner, K = DIP_K, os = getIdle(b, [id]); if (!os) return ERR('보낼 무장을 고르세요');
  var why = aimCan(f, t, x); if (why) return ERR(why);
  if (!needAP(f, AP.treaty)) return ERR('행동력이 부족합니다');
  useAP(f, AP.treaty); markActed(os, 20);
  var D = dipOf(), p = aimTerms(f, t, x, os[0]).p, ok = rnd() * 100 < p;
  if (!ok) { D.cd[f + ':' + t + ':aim'] = G.turn + K.aimCool; relAdd(f, t, -K.aimRefuse); logMsg(facName(t) + '군이 출병 요청을 물리쳤다', b.c, b.r, f, 0); return { ok: true, success: false, p: p, o: os[0].id }; }
  if (!D.aim) D.aim = {};
  D.aim[t] = { f: x, until: G.turn + K.aimTurns, by: f };
  relAdd(t, x, -K.aimRel); os[0].merit += 60;
  var c = facCities(x)[0] || facBases(x)[0];
  logMsg(facName(t) + '군이 우리의 청을 받아들여 ' + facName(x) + '군을 치기로 했다 — ' + dipDays(K.aimTurns), c ? c.c : undefined, c ? c.r : undefined, f, 2);
  return { ok: true, success: true, p: p, o: os[0].id, until: D.aim[t].until };
}
/* 달이 바뀔 때: AI 끼리 — 같은 큰 적을 둔 이웃끼리 손을 잡는다 */
function dipMonthAI() {
  var D = dipOf(), K = DIP_K, N = dipNbrs(), th = {}, i, j, n = G.factions.length;
  for (var k in D.pact) { var p0 = D.pact[k]; if (p0.until <= G.turn) delete D.pact[k]; }               // 끝난 협정은 치운다
  for (i = 0; i < n; i++) if (dipFac(i)) th[i] = dipThreat(i, N);
  for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) {
    if (!dipFac(i) || !dipFac(j)) continue;
    if (!G.aiOnly && (i === G.player || j === G.player)) continue;
    var x = th[i]; if (x < 0 || x !== th[j] || x === i || x === j || !dipNear(i, j, N)) continue;
    if (pactOn(i, x) || pactOn(j, x)) continue;
    var p = pactOf(i, j);
    if (!p) { if (K.aiPact > 0 && rnd() * 100 < K.aiPact) dipSign(i, j, 'truce'); }
    else if (p.t === 'truce' && K.aiPactUp > 0 && rnd() * 100 < K.aiPactUp) dipSign(i, j, 'ally');
  }
}
/* ---------- 강한 경쟁자(v0.43 — 99) ---------- */
/* AI 세력 f 의 먹잇감: 이웃한 약한 세력 가운데 하나. G.factions[f].prey = { f, until } */
function preyOf(f) {
  var a = dipAimOf(f); if (a >= 0) return a;                                    // 동맹의 청이 먼저다
  a = coalVsOf(f); if (a >= 0) return a;                                        // 그다음은 연합의 맹세
  var p = G.factions[f] && G.factions[f].prey; return p && p.until > G.turn && dipFac(p.f) && !pactOn(f, p.f) ? p.f : -1;
}
function ambOf(f) { var L = G.factions[f] ? off(G.factions[f].lord) : null, v = L ? AMB[L.n] : undefined; return v === undefined ? AMB_DEF : v; }
function ambWord(f) { var a = ambOf(f); return a >= 1.1 ? '패업을 노린다' : (a >= RIVAL_K.meek ? '기회를 본다' : '지키려 한다'); }
/* f 가 x 를 먼저 쳐도 될 성미인가: 야심이 작은 군주는 저를 친 세력에게만 갚는다 */
function ambMay(f, x) { if (ambOf(f) >= RIVAL_K.meek) return true; if (facCities(f).length >= RIVAL_K.meekTop) return false; var w = G.dip ? G.dip.war[dipKey(f, x)] : undefined; return w !== undefined && G.turn - w <= RIVAL_K.war; }
function rivalPrey(f, N) {
  var F = G.factions[f], K = RIVAL_K, am = ambOf(f), pf = dipPower(f), best = -1, bs = -1e9, cur = preyOf(f), k;
  if (cur >= 0 && N[f] && N[f][cur] && pf >= dipPower(cur) * K.drop) { if (F.prey) F.prey.until = Math.max(F.prey.until, G.turn + 3); return; }      // 아직 이기고 있으면 끝까지
  for (k in N[f] || {}) {
    var x = +k; if (!dipFac(x) || pactOn(f, x) || !aiMayStrike(f, x) || !ambMay(f, x) || (x === G.player && !G.aiOnly && G.turn < (K.me[G.diff] === undefined ? K.me.normal : K.me[G.diff]))) continue;
    var rt = pf / Math.max(1, dipPower(x)); if (rt < Math.max(1, K.ratio / am)) continue;
    var s = Math.min(rt, 5) * 10 - facCities(x).length * 2 + (DIP_K.rel0 - relOf(f, x)) * 0.2;
    if (s > bs) { bs = s; best = x; }
  }
  if (best >= 0) F.prey = { f: best, until: G.turn + K.preyTurns }; else delete F.prey;
}
function rivalYield(t, N) {                                                      // 도시 하나만 남은 약한 세력이 훨씬 큰 이웃에게 항복한다(이웃이 여럿이면 우호가 가장 높은 쪽)
  var K = RIVAL_K, pt = dipPower(t), best = -1, br = -1, k;
  if (custCalm(t) || facCities(t).length > K.yieldCities || (G.peace && G.turn <= PEACE_ALL)) return false;
  for (k in N[t] || {}) { var x = +k; if (!dipFac(x) || (x === G.player && !G.aiOnly) || dipPower(x) < pt * K.yieldRatio) continue; if (relOf(t, x) > br) { br = relOf(t, x); best = x; } }
  if (best < 0 || rnd() * 100 >= K.yieldP) return false;
  facSurrender(t, best); return true;
}
/* ---------- 연합 ----------
   G.coal = { vs 겨누는 세력, lead 맹주, mem [세력…], from, until, n0 맺을 때 그 세력의 도시 수, press 누가 마지막으로 나선 턴 } · G.coalCd 다시 모일 수 있는 턴 */
function coalNow() { var C = G.coal; return C && G.turn < C.until && dipFac(C.vs) ? C : null; }
function coalMems(C) { C = C || coalNow(); return C ? C.mem.filter(function (m) { return dipFac(m) && !pactOn(m, C.vs); }) : []; }
function coalVsOf(f) { var C = coalNow(); return C && C.mem.indexOf(f) >= 0 && !pactOn(f, C.vs) ? C.vs : -1; }      // f 가 연합에 들어 겨누는 세력(-1 = 들지 않았다)
function coalName(C) { return '반(反) ' + facName(C.vs) + ' 연합'; }
function coalMark(f) { return f === G.player && !G.aiOnly ? COAL_K.cities[G.diff] || COAL_K.cities.normal : COAL_K.ai; }
/* 연합이 겨눌 만한 세력(없으면 -1): 도시가 가장 많고, 문턱을 넘었고, 둘째보다 lead 배 많다 */
function coalTop() {
  var L = G.factions.filter(function (F) { return F.alive; }).map(function (F) { return { f: F.id, n: facCities(F.id).length }; }).sort(function (a, b) { return b.n - a.n || a.f - b.f; });
  return L.length > COAL_K.min && L[0].n >= coalMark(L[0].f) && L[0].n >= L[1].n * COAL_K.lead ? L[0].f : -1;
}
/* 함께할 세력들: 겨눈 세력의 이웃과 그 이웃의 이웃 가운데 그 세력과 협정이 없고 우호가 높지 않은 AI 세력 */
function coalWho(vs, N) {
  var S = {}, k, j, out = [];
  for (k in N[vs] || {}) { S[k] = 1; for (j in N[k] || {}) S[j] = 1; }
  for (k in S) { var x = +k; if (x !== vs && dipFac(x) && (x !== G.player || G.aiOnly) && !pactOn(x, vs) && relOf(x, vs) < COAL_K.rel) out.push(x); }
  function pull(x) { return dipPower(x) * ambOf(x); }                              // 앞에 설 만한 세력: 힘 × 야심
  out.sort(function (a, b) { return pull(b) - pull(a); });
  out = out.filter(function (x) { return x === out[0] || relOf(x, out[0]) >= COAL_K.foe; });
  if (out.length > COAL_K.max) { var nr = out.filter(function (x) { return N[vs][x]; }); out = nr.concat(out.filter(function (x) { return nr.indexOf(x) < 0; })).slice(0, COAL_K.max).sort(function (a, b) { return pull(b) - pull(a); }); }
  return out;
}
function coalBind(C, a, b) { var D = dipOf(), k = dipKey(a, b), p = pactOf(a, b); if (a !== b && !(p && p.until >= C.until)) D.pact[k] = { t: p && p.t === 'ally' ? 'ally' : 'truce', until: C.until, by: C.lead, coal: 1 }; }
function coalMake(vs, mem) {
  var C = { vs: vs, lead: mem[0], mem: mem.slice(), from: G.turn, until: G.turn + COAL_K.turns, n0: facCities(vs).length }, i, j;
  G.coal = C;
  for (i = 0; i < mem.length; i++) for (j = i + 1; j < mem.length; j++) coalBind(C, mem[i], mem[j]);
  var c = facCities(C.lead)[0] || facBases(C.lead)[0];
  logMsg(josa(facName(C.lead), '이가') + ' 격문을 돌려 ' + coalName(C) + '이 섰다 — ' + mem.map(facName).join(' · '), c ? c.c : undefined, c ? c.r : undefined, vs === G.player ? G.player : C.lead, vs === G.player ? 3 : 2);
  ev({ t: 'coal', on: 1, vs: vs, lead: C.lead, mem: mem.slice(), turns: COAL_K.turns }); chrEv('coal', vs, C.lead, mem.length);
  return C;
}
function coalEnd(why) {
  var C = G.coal; if (!C) return; var D = dipOf(), k;
  for (k in D.pact) if (D.pact[k].coal) D.pact[k].until = Math.min(D.pact[k].until, G.turn + 3);                // 맹세가 풀려도 한 달은 서로 치지 않는다
  G.coal = null; G.coalCd = G.turn + COAL_K.cool;
  if (dipFac(C.vs)) { var c = facCities(C.vs)[0] || facBases(C.vs)[0]; logMsg(coalName(C) + '이 흩어졌다 — ' + why, c ? c.c : undefined, c ? c.r : undefined, C.vs === G.player || C.mem.indexOf(G.player) >= 0 ? G.player : C.vs, 2); }
  ev({ t: 'coal', on: 0, vs: C.vs, lead: C.lead, mem: C.mem, why: why });
}
/* 플레이어가 부름에 응한다: 든 세력들과 기한까지 서로 치지 않는다 */
function coalJoin(f) { var C = coalNow(); if (!C || C.mem.indexOf(f) >= 0) return false; C.mem.push(f); C.mem.forEach(function (m) { coalBind(C, f, m); }); logMsg(facName(f) + '군이 ' + coalName(C) + '에 들었다', undefined, undefined, f, 2); return true; }
function coalMonth(N) {
  var C = G.coal, me = !G.aiOnly && dipFac(G.player) ? G.player : -1;
  if (C) {
    if (!dipFac(C.vs)) { coalEnd(facName(C.vs) + '의 세력이 사라졌다'); return; }
    var L = coalMems(C).filter(function (m) { return m !== me; });
    if (L.length && coalMems(C).indexOf(C.lead) < 0) C.lead = L[0];
    if (L.length < COAL_K.min) coalEnd('함께하는 세력이 남지 않았다');
    else if (facCities(C.vs).length <= C.n0 * COAL_K.exit) coalEnd(facName(C.vs) + '군의 기세가 꺾였다');
    else if (G.turn >= C.until) coalEnd('기한이 다했다');
    return;
  }
  if ((G.coalCd || 0) > G.turn || (G.peace && G.turn <= PEACE_ALL)) return;
  var vs = coalTop(); if (vs < 0 || (vs === me && G.peace && G.turn < G.peace.until + PEACE_RAMP)) return;
  var W = coalWho(vs, N); if (W.length < COAL_K.min || rnd() * 100 >= COAL_K.p) return;
  C = coalMake(vs, W);
  if (me >= 0 && vs !== me && !pactOn(me, vs) && (dipNear(me, vs, N) || W.some(function (m) { return dipNear(me, m, N); }))) G.dip.offers.push({ from: C.lead, kind: 'coal', turn: G.turn });      // 나에게도 격문이 온다
}
/* ---------- 천하의 기록(v0.44 — 101a) ---------- */
function chrOwn() { return G.bases.map(function (b) { return b.owner < 0 ? '.' : String.fromCharCode(48 + b.owner); }).join(''); }
function chrOf() { if (!G.chr) G.chr = { t0: G.turn, y: G.year, m: G.month, own: [chrOwn()], last: '', fac: {}, ev: [] }; if (!G.chr.last) G.chr.last = chrOwn(); return G.chr; }
function chrEv(k) { if (G.over && k !== 'end') return; var R = chrOf(), a = [G.turn].concat([].slice.call(arguments)); R.ev.push(a); if (R.ev.length > 900) R.ev.splice(0, R.ev.length - 900); }      // 갈래: fall 함락 · dead 멸망 · yield 항복 · lord 군주가 바뀜 · coal 연합 · hist 갈림길 · emp 황제
function chrMonth() { var nw = !G.chr, R = chrOf(), s = chrOwn(); if (nw) return; G.factions.forEach(function (F) { if (F.alive) R.fac[F.id] = [F.name, F.color]; }); R.own.push(s === R.last ? 0 : s); R.last = s; }
function rivalMonth() {
  var N = dipNbrs(), i, n = G.factions.length, moved = false;
  for (i = 0; i < n; i++) if (dipFac(i) && (i !== G.player || G.aiOnly) && rivalYield(i, N)) moved = true;
  if (moved) N = dipNbrs();
  coalMonth(N);
  for (i = 0; i < n; i++) if (dipFac(i) && (i !== G.player || G.aiOnly)) rivalPrey(i, N);
}
/* 달이 바뀔 때: 우호가 처음 값 쪽으로 한 칸 돌아가고(협정 중인 사이는 그대로), 끝난 협정을 알리고, AI 가 플레이어에게 청해 온다 */
function dipMonth() {
  var D = dipOf(), K = DIP_K, k, i;
  for (k in D.rel) { var ab = k.split('-'), a = +ab[0], b = +ab[1]; if (!dipFac(a) || !dipFac(b)) { delete D.rel[k]; continue; } if (pactOf(a, b)) continue; if (D.rel[k] > K.rel0) D.rel[k] = Math.max(K.rel0, D.rel[k] - K.drift); else if (D.rel[k] < K.rel0) D.rel[k] = Math.min(K.rel0, D.rel[k] + K.drift); }
  D.offers = [];
  dipMonthAI();                                                    // v0.16: AI 끼리의 협정(AI 대전에서도)
  rivalMonth();                                                    // v0.43(99): 먹잇감 고르기 · 외톨이의 항복
  if (G.aiOnly || !dipFac(G.player)) return;
  var me = G.player, pm = dipPower(me);
  function offer(from, kind) { D.offers.push({ from: from, kind: kind, turn: G.turn }); var c = facCities(from)[0] || facBases(from)[0]; logMsg(facName(from) + '군이 ' + PACT_NAME[kind] + '을 청해 왔습니다', c ? c.c : undefined, c ? c.r : undefined, me, 2); }
  for (i = 0; i < G.factions.length; i++) {
    if (i === me || !dipFac(i)) continue;
    var rel = relOf(i, me), p = pactOf(i, me);
    if (dipCool(i, me) || (G.peace && G.turn < G.peace.until && !G.peace.broken[i])) continue;       // 초반 보호가 살아 있는 동안은 청해 올 까닭이 없다
    if (!(p && p.t === 'ally') && rel >= K.aiAllyRel) { if (rnd() * 100 < K.aiAsk) offer(i, 'ally'); continue; }
    if (!p && rel >= K.aiTruceRel && (dipPower(i) < pm * K.aiWeak || dipBusy(i, me))) { if (rnd() * 100 < K.aiAsk) offer(i, 'truce'); }
  }
}
/* 턴이 바뀔 때: 플레이어의 협정이 곧 끝나거나 끝났으면 알린다 */
function dipTurn() {
  var D = G.dip; if (!D || G.aiOnly || !dipFac(G.player)) return;
  for (var k in D.pact) {
    var ab = k.split('-'), a = +ab[0], b = +ab[1], p = D.pact[k], o = a === G.player ? b : (b === G.player ? a : -1);
    if (o < 0 || !dipFac(o)) continue;
    var c = facCities(o)[0] || facBases(o)[0];
    if (p.until - G.turn === 3) logMsg(facName(o) + '군과의 ' + PACT_NAME[p.t] + '이 30일 뒤에 끝납니다', c ? c.c : undefined, c ? c.r : undefined, G.player, 1);
    else if (p.until === G.turn) { logMsg(facName(o) + '군과의 ' + PACT_NAME[p.t] + '이 끝났습니다', c ? c.c : undefined, c ? c.r : undefined, G.player, 2); delete D.pact[k]; }
  }
}
/* 지금 플레이어가 세력 o 의 거점·시설을 치면 초반 보호가 깨지는가 */
function peaceWouldBreak(o) { return !!G.peace && o >= 0 && o !== G.player && G.turn < G.peace.until && !G.peace.broken[o]; }
/* 플레이어가 먼저 쳐서 보호가 풀린 세력(살아 있는 것만) */
function peaceBroken() { var out = []; if (G.peace) for (var k in G.peace.broken) if (G.peace.broken[k] && G.factions[+k] && G.factions[+k].alive) out.push(+k); return out; }
function peaceLeft() { return G.peace ? Math.max(0, G.peace.until - G.turn) : 0; }      // 플레이어의 보호가 몇 턴 남았나
function custCalm(f) { var F = G.factions[f]; return !!F && !!F.cust && f !== G.player && G.turn <= CUSTOM_K.calm; }      // v0.54: AI 가 이끄는 신무장의 세력이 아직 첫 한 해인가
/* AI 세력 f 가 owner 의 거점·시설을 '먼저' 쳐도 되는가 */
function aiMayStrike(f, owner) {
  if (owner < 0 || owner === f) return true;
  if (pactOn(f, owner)) return false;                              // v0.14: 협정을 맺은 세력은 치지 않는다
  if (custCalm(owner) || (custCalm(f) && !(owner === G.player && G.peace && G.peace.broken[f]))) return false;      // v0.54: 신무장이 막 세운 세력 — 첫 한 해는 남도 치지 않고, 저도 빈 성만 차지한다(내가 먼저 치면 내게는 되갚는다)
  var P = G.peace;
  if (!P) return true;                                             // 옛 저장: 보호 없음
  if (owner === G.player) return G.turn >= P.until || !!P.broken[f];
  if (f === G.player) return !G.aiOnly || G.turn > PEACE_ALL;      // AI 대전에서 플레이어 자리를 AI 가 둘 때는 다른 AI 와 같다. 사람이 두는 판에서 이 물음이 오는 것은 내 군단의 부대뿐 — 명을 받아 치는 것이다
  return G.turn > PEACE_ALL;                                       // AI 끼리: 처음 PEACE_ALL 턴은 쉰다
}
/* AI 가 플레이어의 거점을 칠 때 필요한 병력 우위(배): 보호가 막 끝났을 때 2.0, PEACE_RAMP 턴 뒤 1.25. 플레이어가 먼저 친 세력은 1.25 */
function aiNeedMul(f, owner) {
  var P = G.peace;
  if (!P || owner !== G.player || P.broken[f]) return 1.25;
  return 1.25 + 0.75 * clamp(1 - (G.turn - P.until) / PEACE_RAMP, 0, 1);
}
/* 완충 기간(보호가 끝난 뒤 PEACE_RAMP 턴)인가 — 이때는 한 번에 한 세력만 플레이어를 치러 온다. 플레이어가 먼저 친 세력에게는 해당 없음 */
function peaceRamp(f) { var P = G.peace; return !!P && !P.broken[f] && G.turn < P.until + PEACE_RAMP; }
/* 세력 f 말고 다른 AI 세력이 지금 플레이어의 거점을 치러 가고 있는가 */
function othersOnPlayer(f) {
  for (var i = 0; i < G.units.length; i++) { var u = G.units[i]; if (u.f !== f && u.f !== G.player && u.ai && u.ai.mode === 'attack' && u.ai.target >= 0 && G.bases[u.ai.target].owner === G.player) return true; }
  return false;
}

function baseOfficers(b) {
  var out = [];
  if (b.owner < 0) return out;
  for (var i = 0; i < G.officers.length; i++) { var o = G.officers[i]; if (o.st === 'active' && o.f === b.owner && o.loc === b.id && o.unit === null) out.push(o); }
  return out;
}
function idleOfficers(b) { return baseOfficers(b).filter(function (o) { return !o.acted; }); }
/* ---------- 공사 담당 ----------
   시설을 짓는 무장은 완공될 때까지 그 일에 묶인다: 다른 명령도 출진도 이동도 못 한다(o.acted 가 턴이 바뀌어도 풀리지 않는다).
   o.job = { b: 거점, i: 부지 }, 시설 쪽에는 fac.by = [무장 id…], fac.t0 = 착공한 턴.
   완공·공사 중단(철거)·파괴·함락으로 풀린다. 시설이 어떻게 없어졌든 jobOf 가 그 자리에서 알아채고 풀어 준다. */
function facWork(f) { return f ? (f.done ? (f.up || null) : f) : null; }      // v0.36(16): 그 시설에서 벌어지고 있는 공사 — 짓는 중이면 시설 자신, 올리는 중이면 f.up, 없으면 null
function jobOf(o) {
  var j = o.job; if (!j) return null;
  if (j.tech) {                                                       // v0.36(9): 연구를 맡았다 — 그 연구가 끝나거나, 그 도시를 떠나게 되면 풀린다(연구는 이어진다)
    var TF = o.f >= 0 ? G.factions[o.f] : null, cur = TF && TF.tech ? TF.tech.cur : null;
    if (!cur || cur.id !== j.tech || cur.by !== o.id || o.st !== 'active' || o.unit !== null || o.loc !== cur.b) { o.job = null; return null; }
    return { tech: techDef(cur.id), left: cur.left, b: G.bases[cur.b] };
  }
  if (j.tr) {                                                         // v0.51: 이민족 토벌에 나갔다
    var tx = G.tr && G.tr[j.tr] ? G.tr[j.tr].x : null; if (!tx || tx.o.indexOf(o.id) < 0 || o.st !== 'active' || o.unit !== null || o.f !== tx.f) { o.job = null; return null; }
    return { tr: trDef(j.tr), left: Math.max(1, tx.t - G.turn + (tx.st === 'go' ? TRIBE_K.exBack : 0)), b: G.bases[tx.b] };
  }
  if (j.gp) {                                                         // v0.50: 큰 공사를 맡았다
    var gb = G.bases[j.b], gw = gb && gb.gw; if (!gw || gw.k !== j.gp || gw.by !== o.id || o.st !== 'active' || o.unit !== null || o.loc !== j.b || o.f !== gb.owner) { o.job = null; return null; }
    return { gp: gpDef(j.gp), left: gw.left, b: gb };
  }
  var b = G.bases[j.b], p = b && b.plots[j.i], f = p && p.fac, wk = facWork(f);
  if (!wk || !wk.by || wk.by.indexOf(o.id) < 0 || o.st !== 'active' || o.unit !== null || o.loc !== j.b || o.f !== b.owner) { o.job = null; return null; }
  return { b: b, i: j.i, fac: f, up: f.done ? wk : null, left: Math.max(1, Math.ceil((wk.need - wk.prog) / wk.rate)) };
}
function builders(f) {                          // 지금 이 공사를 맡고 있는 무장들
  var out = [], wk = facWork(f);
  if (wk && wk.by) for (var i = 0; i < wk.by.length; i++) { var o = off(wk.by[i]), j = o && jobOf(o); if (j && j.fac === f) out.push(o); }
  return out;
}
function freeBuilders(f, rest) {                // 담당 무장을 풀어 준다. rest = 이번 턴은 이미 일한 것으로 둔다(행동 완료 유지)
  var wk = facWork(f); if (!wk || !wk.by) return;
  for (var i = 0; i < wk.by.length; i++) { var o = off(wk.by[i]); if (o && o.job && !o.job.tech && !o.job.gp && !o.job.tr && G.bases[o.job.b] && G.bases[o.job.b].plots[o.job.i] && G.bases[o.job.b].plots[o.job.i].fac === f) { o.job = null; if (!rest) o.acted = false; } }
  wk.by = [];
}
function freeOfficers(b) { return G.officers.filter(function (o) { return o.st === 'free' && o.loc === b.id; }); }
function hiddenOfficers(b) { return G.officers.filter(function (o) { return o.st === 'hidden' && o.loc === b.id && o.y <= G.year && !o.j; }); }
function baseCaptives(b) { return b.captives.map(off); }
function facBases(f) { return G.bases.filter(function (b) { return b.owner === f; }); }
function facCities(f) { return G.bases.filter(function (b) { return b.owner === f && b.kind === 'city'; }); }
function facUnits(f) { return G.units.filter(function (u) { return u.f === f; }); }
function facOfficers(f) { return G.officers.filter(function (o) { return o.f === f && (o.st === 'active' || o.st === 'travel'); }); }
function hasFac(b, type) { for (var i = 0; i < b.plots.length; i++) { var f = b.plots[i].fac; if (f && f.done && f.t === type) return f; } return null; }
function bestFacLv(b, type) { var lv = 0; for (var i = 0; i < b.plots.length; i++) { var f = b.plots[i].fac; if (f && f.done && f.t === type && f.lv > lv) lv = f.lv; } return lv; }
function baseHasSkill(b, sk) { var os = baseOfficers(b); for (var i = 0; i < os.length; i++) if (os[i].sk === sk) return true; return false; }
function anyHas(os, sk) { for (var i = 0; i < os.length; i++) if (os[i].sk === sk) return true; return false; }
function bestOf(os, stat) { var m = 0; for (var i = 0; i < os.length; i++) if (os[i][stat] > m) m = os[i][stat]; return m; }
function sumOthers(os, stat) { var s = 0, m = 0; for (var i = 0; i < os.length; i++) { s += os[i][stat]; if (os[i][stat] > m) m = os[i][stat]; } return s - m; }

/* v0.30 관직(공적으로 오른다) · 작위(군주 — 도시 수) */
function rankMerit(o) { return Math.min(RANKS.length - 1, Math.max(0, Math.floor((o.merit || 0) / RANK_STEP))); }      // 공적으로 오를 수 있는 가장 높은 품계(0.35 까지의 rankOf)
/* v0.36(50): 품계 = RANK_FREE 까지는 공적대로, 그 위는 임명받은 자리(o.rk — 임명한 세력 o.rkF, 줄기 o.tr, 더해 둔 능력의 덤 o.rb). 군주는 공적대로(자리를 차지하지 않는다).
   세력을 옮겼거나 공적이 모자라게 된 사람의 자리는 여기서 거둔다 */
function rankOf(o) {
  if (isLord(o)) return rankMerit(o);
  if (o.rk && (o.rkF !== o.f || o.st === 'dead' || o.st === 'free' || rankMerit(o) < o.rk)) rankSet(o, 0);
  return Math.max(Math.min(RANK_FREE, rankMerit(o)), o.rk || 0);
}
function trackNat(o) {                                                // 타고난 줄기: 통솔 · 무력의 큰 쪽이 지력 · 정치의 큰 쪽보다 낮지 않으면 무관(관직의 덤은 빼고 본다)
  function v(k) { return o[k] - ((o.rb && o.tr && RANK_STAT[o.tr].indexOf(k) >= 0) ? o.rb : 0); }
  return Math.max(v('ldr'), v('war')) >= Math.max(v('int'), v('pol')) ? 'm' : 'c';
}
function trackOf(o) { return o.tr || trackNat(o); }
function rankTitle(tr, r) { return (tr === 'c' ? RANKS_CIV : RANKS)[r]; }
function rankName(o) { return rankTitle(trackOf(o), rankOf(o)); }
function rankBonus(o, k) { return (o.rb && o.tr && RANK_STAT[o.tr].indexOf(k) >= 0) ? o.rb : 0; }      // 관직이 더해 준 값(능력값에 이미 들어 있다)
function rankSet(o, r, tr) {                                          // 자리에 앉히고(r > RANK_FREE) 내린다(r = 0) — 능력의 덤을 되돌리고 새로 더한다
  var k;
  if (o.rb && o.tr) for (k = 0; k < RANK_STAT[o.tr].length; k++) o[RANK_STAT[o.tr][k]] -= o.rb;
  delete o.rb; delete o.rk; delete o.rkF;
  if (!(r > RANK_FREE)) { if (tr) o.tr = tr; return; }
  o.tr = tr || trackOf(o); o.rk = r; o.rkF = o.f; o.rb = RANK_BONUS[r];
  if (o.rb) for (k = 0; k < RANK_STAT[o.tr].length; k++) o[RANK_STAT[o.tr][k]] += o.rb;
}
function rankHolders(f, tr, r) { return G.officers.filter(function (o) { return o.f === f && o.st !== 'dead' && o.rk === r && o.rkF === f && o.tr === tr && !isLord(o); }); }
function rankSeatsLeft(f, tr, r) { return RANK_SEATS[r] ? RANK_SEATS[r] - rankHolders(f, tr, r).length : 99; }
function rankPool(f) { return G.officers.filter(function (o) { return o.f === f && (o.st === 'active' || o.st === 'travel') && !isLord(o); }); }      // 임명할 수 있는 사람들
function rankErr(o, r, tr) {                                          // o 를 tr 줄기의 r 품계에 앉힐 수 없는 까닭('' = 된다)
  if (!o || o.f < 0 || isLord(o) || (o.st !== 'active' && o.st !== 'travel')) return '임명할 수 없는 사람입니다';
  if (tr !== 'm' && tr !== 'c') return '무관 · 문관 가운데 고르세요';
  if (!(r > RANK_FREE) || r >= RANKS.length) return '임명하는 자리가 아닙니다';
  if (r > rankCap(o.f) && !(o.rk === r && o.tr === tr)) return '군주가 ' + titleOf(o.f) + '입니다 — ' + josa(rankTitle(tr, r), '은는') + ' 군주가 ' + josa(rankNeedTitle(r), '이가') + ' 되어야 임명할 수 있습니다';      // v0.39(59)
  if (rankMerit(o) < r) return '공적이 모자랍니다 (' + nf(r * RANK_STEP) + ' 필요 · 지금 ' + nf(o.merit || 0) + ')';
  if (!(o.rk === r && o.tr === tr) && rankSeatsLeft(o.f, tr, r) <= 0) return rankTitle(tr, r) + ' 자리가 찼습니다 (' + RANK_SEATS[r] + '자리)';
  return '';
}
function cmdAppoint(oid, r, tr) {                                     // 임명(r > RANK_FREE) · 해임(r = 0). 행동력은 들지 않는다
  var o = off(oid); if (!o || o.f < 0) return ERR('대상이 없습니다');
  if (!r) { var was = o.rk ? rankTitle(o.tr, o.rk) : ''; rankSet(o, 0); return { ok: true, off: true, was: was, name: rankName(o) }; }
  var why = rankErr(o, r, tr); if (why) return ERR(why);
  rankSet(o, r, tr); return { ok: true, name: rankTitle(tr, r), bonus: RANK_BONUS[r] };
}
/* 자동 임명: 빈 자리를, 줄기마다(타고난 줄기 — 이미 줄기를 정해 준 사람은 그 줄기), 높은 자리부터 공적이 높은 사람으로 채운다. 앉아 있는 사람을 내리지는 않는다(올리기만 한다) → 바뀐 사람 수 */
function rankAuto(f) {
  var pool = rankPool(f), n = 0;
  ['m', 'c'].forEach(function (tr) {
    for (var r = rankCap(f); r > RANK_FREE; r--) {                  // v0.39(59): 군주의 작위가 허락하는 자리까지
      var left = rankSeatsLeft(f, tr, r); if (left <= 0) continue;
      var cand = pool.filter(function (o) { return trackOf(o) === tr && rankOf(o) < r && rankMerit(o) >= r; }).sort(function (x, y) { return (y.merit || 0) - (x.merit || 0) || x.id - y.id; });
      for (var i = 0; i < left && i < cand.length; i++) { rankSet(cand[i], r, tr); n++; }
    }
  });
  return n;
}
function rankNext(o) {                                                // 다음 품계와 거기까지 모자란 공적(자리를 받아야 하는 품계면 seat: true)
  var r = rankOf(o); if (r >= RANKS.length - 1) return null;
  return { name: rankTitle(trackOf(o), r + 1), need: Math.max(0, (r + 1) * RANK_STEP - (o.merit || 0)), seat: r + 1 > RANK_FREE };
}
/* v0.36 보수(15) */
function payOf(o) { return (!o || o.f < 0 || isLord(o)) ? 0 : PAY_K.base + PAY_K.per * rankOf(o); }
function payBase(o) {                                                 // 그 무장의 보수가 나가는 도시(없으면 null)
  var b = (o.st === 'active' && o.unit === null) ? G.bases[o.loc] : null;
  if (b && b.owner === o.f && b.kind === 'city') return b;
  var p = offAt(o), best = null, bd = 1e9;
  for (var i = 0; i < G.bases.length; i++) { var x = G.bases[i]; if (x.owner !== o.f || x.kind !== 'city') continue; var dd = p ? hdist(p.c, p.r, x.c, x.r) : 0; if (dd < bd) { bd = dd; best = x; } }
  return best;
}
function payMonth() {                                                 // 달이 바뀔 때: 세력마다 보수를 준다 → 내 세력에서 못 받은 사람 수
  var by = {}, i, miss = 0;
  for (i = 0; i < G.officers.length; i++) {
    var o = G.officers[i]; if (o.f < 0 || (o.st !== 'active' && o.st !== 'travel') || isLord(o) || !G.factions[o.f] || !G.factions[o.f].alive) continue;
    var b = payBase(o); if (!b) continue;
    (by[b.id] || (by[b.id] = [])).push(o);
  }
  for (var bid in by) {
    var pb = G.bases[bid], L = by[bid].sort(function (x, y) { return rankOf(y) - rankOf(x) || (y.merit || 0) - (x.merit || 0) || x.id - y.id; }), unpaid = [];
    for (i = 0; i < L.length; i++) { var pay = payOf(L[i]); if (pb.gold >= pay) pb.gold -= pay; else { unpaid.push(L[i]); if (L[i].loy < 100 || !bondOf(L[i])) L[i].loy = Math.max(0, L[i].loy - PAY_K.loy); } }
    if (unpaid.length && pb.owner === G.player && !G.aiOnly) { miss += unpaid.length; logMsg(pb.n + ' — 금이 모자라 ' + unpaid.length + '명의 보수를 주지 못했다 (충성 −' + PAY_K.loy + ': ' + unpaid.slice(0, 4).map(function (x) { return x.n; }).join(' · ') + (unpaid.length > 4 ? ' …' : '') + ')', pb.c, pb.r, pb.owner, 2); }
  }
  return miss;
}
/* v0.36 포로(39): 달이 바뀔 때 — 유지비를 내고, 아주 드물게 달아난다 */
function captiveMonth() {
  for (var i = 0; i < G.bases.length; i++) {
    var b = G.bases[i]; if (b.owner < 0 || !b.captives || !b.captives.length) continue;
    var cost = b.captives.length * CAPTIVE_K.keep, broke = b.gold < cost;
    b.gold = Math.max(0, b.gold - cost);
    b.captives.slice().forEach(function (id) {
      var t = off(id); if (!t || t.st !== 'captive') return;
      if (t.capT === undefined) t.capT = G.turn;                      // 옛 저장: 지금부터 센다
      var months = Math.floor((G.turn - t.capT) / 3), p = broke ? CAPTIVE_K.broke : Math.min(CAPTIVE_K.hi, months * CAPTIVE_K.per);
      if (!(rnd() * 100 < p)) return;
      var hadF = t.f, holder = b.owner; releaseCaptive(t);
      var back = t.f >= 0 && t.st === 'active', txt = '<b>' + b.n + '의 포로 ' + josa(t.n, '이가') + ' 달아났습니다</b>' + (back ? ' — ' + facName(t.f) + '군으로 돌아갔습니다' : ' — 자취를 감췄습니다') + (broke ? ' (금이 떨어져 옥을 지키지 못했습니다)' : '');
      logMsg(b.n + '의 포로 ' + josa(t.n, '이가') + ' 달아났다' + (back ? ' (' + facName(t.f) + '군으로)' : ''), b.c, b.r, holder, holder === G.player ? 2 : 0);
      if (!G.aiOnly && holder === G.player) ev({ t: 'news', hold: 1, warn: 1, f: holder, c: b.c, r: b.r, text: txt });
      else if (!G.aiOnly && hadF === G.player && back) ev({ t: 'news', hold: 1, f: G.player, c: b.c, r: b.r, text: '<b>' + josa(t.n, '이가') + ' ' + facName(holder) + '군의 옥(' + b.n + ')에서 빠져나와 돌아왔습니다!</b>' });
    });
  }
}
function captiveNear(b, t) { return !!t && t.st === 'captive' && t.capF === b.owner && G.bases[t.loc] && G.bases[t.loc].owner === b.owner && (t.loc === b.id || isNeighbor(b, t.loc)); }      // 이 성이나 길로 이어진 옆 성에 가둔 포로
function captivesNear(b) { var out = []; ADJ[b.id].forEach(function (e) { var nb = G.bases[e.to]; if (nb.owner === b.owner && nb.id !== b.id) nb.captives.forEach(function (id) { var t = off(id); if (t && t.capF === b.owner && out.indexOf(t) < 0) out.push(t); }); }); return out; }
/* v0.36 징병 한도(2) */
function facCount(b, type) { var n = 0; for (var i = 0; i < b.plots.length; i++) { var f = b.plots[i].fac; if (f && f.done && f.t === type) n++; } return n; }      // 다 지은 그 시설의 수
/* v0.39(58): 성의 크기 × 가장 높은 병영의 단계 × (1 + TROOP_CAP_MORE × (다 지은 병영의 수 − 1)) — 병영을 더 지으면 한도가 는다(징병량은 가장 높은 한 곳만 센다) */
function draftCapOf(b, lv, n) { return Math.round(TROOP_CAP[b.sz] * TROOP_CAP_LV[Math.max(1, lv)] * (1 + TROOP_CAP_MORE * Math.max(0, n - 1))); }
function draftCap(b) { return b.kind === 'city' ? draftCapOf(b, bestFacLv(b, 'barracks'), facCount(b, 'barracks')) : 0; }
function titleOf(f) {                                                 // v0.32: 시대가 준 작위(F.tt — 221년의 조비 · 유비는 황제, 손권은 왕)보다 낮아지지 않는다
  var n = facCities(f).length, F = G.factions[f], k = TITLES.length - 1, i;
  for (i = 0; i < TITLES.length; i++) if (n >= TITLES[i][0]) { k = i; break; }
  if (F && F.tt) for (i = 0; i < k; i++) if (TITLES[i][1] === F.tt) { k = i; break; }
  return TITLES[k][1];
}
/* v0.39(59) 조정과 임명의 한계 */
function courtOn() {                                                  // 조정이 있는가: COURT_END 년 전이고, 황제를 칭한 세력이 없다. 한번 사라진 조정(G.court = 0)은 돌아오지 않는다
  if (G.court === 0 || G.year >= COURT_END) return false;
  for (var i = 0; i < G.factions.length; i++) if (G.factions[i].alive && titleOf(i) === '황제') return false;
  return true;
}
function rankCap(f) { var v = courtOn() ? RANK_BY_TITLE[titleOf(f)] : undefined; return v === undefined ? RANKS.length - 1 : Math.min(RANKS.length - 1, v); }      // 그 세력이 지금 임명할 수 있는 가장 높은 품계
function rankNeedTitle(r) { for (var i = TITLES.length - 1; i >= 0; i--) if (RANK_BY_TITLE[TITLES[i][1]] >= r) return TITLES[i][1]; return TITLES[0][1]; }      // r 품계를 임명하려면 군주가 적어도 이 작위
function titleIdx(t) { for (var i = 0; i < TITLES.length; i++) if (TITLES[i][1] === t) return i; return TITLES.length - 1; }      // 0 = 황제 … 5 = 태수
function titleInit() {                                                // 알린 작위(F.tl) · 조정이 있는가(G.court)를 지금 값으로 — 새 판 · 옛 저장
  for (var i = 0; i < G.factions.length; i++) if (G.factions[i].alive && G.factions[i].tl === undefined) G.factions[i].tl = titleOf(i);
  if (G.court === undefined) G.court = courtOn() ? 1 : 0;
}
/* 턴마다: 작위가 오르내린 것 · 조정이 사라진 것을 알린다(내 세력의 것 — 황제를 칭한 것은 누구의 것이든) */
function titleTick() {
  var pl = G.player, say = !G.aiOnly && G.factions[pl] && G.factions[pl].alive, was = G.court, emp = -1, i, F, t;
  var cap = say ? (facCities(pl)[0] || facBases(pl)[0]) : null, pc = cap ? cap.c : 0, pr = cap ? cap.r : 0;
  function lordN(f) { var L = off(G.factions[f].lord); return L ? L.n : G.factions[f].name; }
  function ro(w) { return w + (josa(w, 'YN').slice(-1) === 'Y' ? '으로' : '로'); }
  for (i = 0; i < G.factions.length; i++) {
    F = G.factions[i]; if (!F.alive) continue; t = titleOf(i);
    if (F.tl === undefined) { F.tl = t; continue; }
    if (t === F.tl) continue;
    var up = titleIdx(t) < titleIdx(F.tl); F.tl = t;
    if (up && t === '황제') { emp = i; continue; }                 // 아래에서 조정이 사라진 것과 함께 알린다
    if (i !== pl || !say) continue;
    var on = courtOn(), rc = rankCap(pl), lim = rankTitle('m', rc) + ' · ' + rankTitle('c', rc);
    if (up) {
      var txt = on ? '<b>조정의 사신이 와서 ' + josa(lordN(pl), '을를') + ' ' + t + '에 봉했습니다</b> — 이제 ' + lim + '까지 임명할 수 있습니다' : '<b>' + josa(lordN(pl), '이가') + ' ' + t + '에 올랐습니다</b>';
      logMsg(on ? '조정이 ' + josa(lordN(pl), '을를') + ' ' + t + '에 봉했다 — ' + lim + '까지 임명할 수 있다' : josa(lordN(pl), '이가') + ' ' + t + '에 올랐다', pc, pr, pl, 2);
      ev({ t: 'news', hold: on ? 1 : 0, f: pl, c: pc, r: pr, text: txt });
    } else if (on) {
      logMsg('작위가 ' + ro(t) + ' 내려갔다 — 새로 임명할 수 있는 자리는 ' + lim + '까지(이미 앉은 사람은 그대로)', pc, pr, pl, 2);
      ev({ t: 'news', f: pl, c: pc, r: pr, warn: 1, text: '<b>작위가 ' + ro(t) + ' 내려갔습니다</b> — 새로 임명할 수 있는 자리는 ' + lim + '까지입니다(이미 앉은 사람은 그대로)' });
    }
  }
  var now = courtOn() ? 1 : 0;
  if (was === undefined) { G.court = now; return; }
  if (emp >= 0 && say) {
    var ec = facCities(emp)[0] || facBases(emp)[0] || cap;
    logMsg(josa(lordN(emp), '이가') + ' 황제를 칭했다' + (was && !now ? ' — 조정이 사라져 누구나 작위와 관계없이 임명한다' : ''), ec ? ec.c : pc, ec ? ec.r : pr, pl, 2);
    ev({ t: 'news', hold: 1, f: emp, c: ec ? ec.c : pc, r: ec ? ec.r : pr, warn: emp !== pl ? 1 : 0, text: '<b>' + josa(lordN(emp), '이가') + ' 황제를 칭했습니다</b>' + (was && !now ? ' — 한의 조정은 사라졌습니다. 이제 모든 세력이 작위와 관계없이 끝까지 임명합니다' : '') });
  } else if (was && !now && say) {
    logMsg('한 황실의 명이 더는 닿지 않는다 — 이제 작위와 관계없이 끝까지 임명한다', pc, pr, pl, 2);
    ev({ t: 'news', hold: 1, f: pl, c: pc, r: pr, text: '<b>한 황실의 명이 더는 닿지 않습니다</b> — 이제 작위와 관계없이 끝까지 임명할 수 있습니다' });
  }
  G.court = now;
}
function cmdCap(o) {
  var v = 4000 + (o.ldr >= 90 ? 2000 : o.ldr >= 80 ? 1000 : o.ldr >= 70 ? 500 : 0);
  if (isLord(o)) v += 3000;
  v += ((isLord(o) || trackOf(o) === 'm') ? rankOf(o) : Math.min(RANK_FREE, rankOf(o))) * RANK_CAP;      // v0.30: 품계 × 500 · v0.36: 임명받는 자리의 몫은 무관만
  return v;
}
/* v0.30 태수: 군주가 그 성에 있으면 군주가 다스린다. 임명한 사람(b.gov)이 그 성에 있으면 그 사람, 아니면 그 성에서 통솔 + 정치가 가장 높은 사람(0.29 까지의 표시와 같다). 아무도 없으면 null */
function govAuto(b) { var g = null; baseOfficers(b).forEach(function (o) { if (!g || (isLord(o) ? 1000 : 0) + o.ldr + o.pol > (isLord(g) ? 1000 : 0) + g.ldr + g.pol) g = o; }); return g; }
function baseGov(b) {
  var a = govAuto(b); if (!a || isLord(a)) return a;
  if (b.gov !== undefined && b.gov !== null && b.gov >= 0) { var o = off(b.gov); if (o && o.f === b.owner && o.st === 'active' && o.unit === null && o.loc === b.id) return o; }
  return a;
}
function govPicked(b) { var g = baseGov(b); return !!g && !isLord(g) && b.gov === g.id; }      // 임명한 태수가 지금 다스리고 있는가(아니면 자동)
function govK(b, stat) { var g = b.owner >= 0 ? baseGov(b) : null; return g ? 1 + clamp((g[stat] - 70) * GOV_K.k, GOV_K.lo, GOV_K.hi) : 1; }
function cmdGov(b, id) {
  if (b.owner !== G.player) return ERR('내 거점이 아닙니다');
  if (id < 0) { delete b.gov; return { ok: true, auto: true }; }
  var o = off(id);
  if (!o || o.f !== b.owner || o.st !== 'active' || o.unit !== null || o.loc !== b.id) return ERR('그 성에 있는 무장을 고르세요');
  if (baseOfficers(b).some(isLord)) return ERR('군주가 머무는 성은 군주가 다스립니다');
  b.gov = id; return { ok: true };
}

/* ====================== 보물과 명마(v0.31) ======================
   G.items[id] = { o 가진 무장(없으면 −1), f 보물고의 세력(없으면 −1), b 숨어 있는 도시(없으면 −1) } — 셋 가운데 하나만 0 이상이다.
   능력의 덤은 무장의 능력값(o.war …)에 그대로 더하고 뺀다: itemPut · itemDrop 만이 그 일을 한다. */
function itemsAll() { return G.items || (G.items = {}); }
function itemDef(id) { for (var i = 0; i < ITEMS.length; i++) if (ITEMS[i].id === id) return ITEMS[i]; return null; }
function itemsOf(o) { var out = [], I = G.items; if (!o || !I) return out; for (var i = 0; i < ITEMS.length; i++) { var r = I[ITEMS[i].id]; if (r && r.o === o.id) out.push(ITEMS[i]); } return out; }
function itemsOfFac(f) { var out = [], I = G.items; if (!I || f < 0) return out; for (var i = 0; i < ITEMS.length; i++) { var r = I[ITEMS[i].id]; if (r && r.o < 0 && r.f === f) out.push(ITEMS[i]); } return out; }
function itemsHiddenAt(b) { var out = [], I = G.items; if (!I || !b) return out; for (var i = 0; i < ITEMS.length; i++) { var r = I[ITEMS[i].id]; if (r && r.o < 0 && r.f < 0 && r.b === b.id) out.push(ITEMS[i]); } return out; }
function itemHas(o, kind) { var L = itemsOf(o); for (var i = 0; i < L.length; i++) if (L[i].k === kind) return true; return false; }
function itemBonus(o, k) { var v = 0, L = itemsOf(o); for (var i = 0; i < L.length; i++) v += L[i][k] || 0; return v; }      // 보물이 더해 준 값(능력값에 이미 들어 있다)
function itemHolder(it) { var r = G.items && G.items[it.id]; return (r && r.o >= 0) ? off(r.o) : null; }
function itemFx(it) {                                                // 효과 한 줄
  if (it.k === 'h') return '사로잡히지 않음';
  var s = []; for (var i = 0; i < ITEM_STATS.length; i++) if (it[ITEM_STATS[i][0]]) s.push(ITEM_STATS[i][1] + ' +' + it[ITEM_STATS[i][0]]);
  return s.join(' · ');
}
function itemDrop(it) {                                              // 가진 사람에게서 뗀다(능력을 되돌린다)
  var r = itemsAll()[it.id]; if (!r || r.o < 0) return;
  var o = off(r.o); if (o) for (var i = 0; i < ITEM_STATS.length; i++) { var k = ITEM_STATS[i][0]; if (it[k]) o[k] -= it[k]; }
  r.o = -1;
}
function itemPut(it, o) {                                            // 무장에게 쥐여 준다
  var r = itemsAll()[it.id] || (G.items[it.id] = { o: -1, f: -1, b: -1 });
  itemDrop(it); r.o = o.id; r.f = -1; r.b = -1;
  for (var i = 0; i < ITEM_STATS.length; i++) { var k = ITEM_STATS[i][0]; if (it[k]) o[k] += it[k]; }
}
function itemToFac(it, f) { var r = itemsAll()[it.id] || (G.items[it.id] = { o: -1, f: -1, b: -1 }); itemDrop(it); r.f = f; r.b = -1; }
function itemHide(it, bid) {                                          // 도시에 숨긴다(관문이면 가까운 도시)
  var r = itemsAll()[it.id] || (G.items[it.id] = { o: -1, f: -1, b: -1 }); itemDrop(it); r.f = -1;
  var b = G.bases[bid]; if (!b) { bid = baseByName(it.at); b = G.bases[bid]; }
  r.b = (b && b.kind === 'city') ? b.id : (b ? nearestCity(b.c, b.r).id : 0);
}
function itemOwner0(it) {                                             // 시대의 해에 그 물건을 쥐고 있던 사람(그 판에 살아 있을 때) — 없으면 null
  var y = SCENARIO.year, who = null;
  for (var i = 0; i < it.own.length; i++) if (it.own[i][0] <= y) who = it.own[i][1];
  var o = who ? offByName(who) : null;
  return (o && o.st !== 'dead' && !itemHas(o, it.k)) ? o : null;
}
function itemsInit() {                                                // 아직 없는 것만 만든다(새 판 · 옛 저장 · 뒤에 물건이 늘었을 때) → 만든 수
  var I = itemsAll(), n = 0;
  for (var i = 0; i < ITEMS.length; i++) {
    var it = ITEMS[i]; if (I[it.id]) continue;
    var o = itemOwner0(it);
    I[it.id] = { o: -1, f: -1, b: -1 }; n++;
    if (o) itemPut(it, o); else itemHide(it, baseByName(it.at));
  }
  return n;
}
/* 사로잡혔다: 가진 것을 잡은 세력이 거둔다 */
function itemsSeize(o, byF) {
  var L = itemsOf(o); if (!L.length) return;
  var p = offAt(o), names = L.map(function (x) { return x.n; }).join(' · ');
  for (var i = 0; i < L.length; i++) { if (byF >= 0 && G.factions[byF] && G.factions[byF].alive) itemToFac(L[i], byF); else itemHide(L[i], o.loc); }
  if (byF === G.player && !G.aiOnly) { logMsg('전리품 — ' + o.n + '의 ' + names + ' (보물고로)', p.c, p.r, G.player, 2); ev({ t: 'news', loot: 1, f: G.player, c: p.c, r: p.r, text: '<b>전리품</b> — 사로잡은 ' + o.n + '에게서 <b>' + names + '</b>' + josa(names, '을를').slice(names.length) + ' 거두었습니다. 보물고에서 하사할 수 있습니다' }); }
  else if (o.f === G.player && !G.aiOnly) logMsg(josa(o.n, '이가') + ' 사로잡혀 ' + josa(names, '을를') + ' 빼앗겼다', p.c, p.r, G.player, 2);
}
/* 세상을 떠났다(또는 베였다): f 가 살아 있는 세력이면 그 보물고로, 아니면 머물던 도시에 숨는다 */
function itemsLeave(o, f) {
  var L = itemsOf(o); if (!L.length) return;
  var live = f >= 0 && G.factions[f] && G.factions[f].alive, loc = cityOf(o.loc >= 0 ? o.loc : 0);
  for (var i = 0; i < L.length; i++) { if (live) itemToFac(L[i], f); else itemHide(L[i], loc); }
  if (live && f === G.player && !G.aiOnly) logMsg(o.n + '의 ' + L.map(function (x) { return x.n; }).join(' · ') + ' — 보물고로 들어왔다', undefined, undefined, G.player, 1);
}
/* 군주가 세상을 떠났다: 뒤를 잇는 사람이 물려받는다(같은 갈래를 이미 가졌으면 보물고로). 이을 사람이 없으면 그 도시에 숨는다 */
function itemsInherit(old, h, f) {
  var L = itemsOf(old); if (!L.length) return;
  var loc = cityOf(old.loc >= 0 ? old.loc : 0);
  for (var i = 0; i < L.length; i++) { itemDrop(L[i]); if (!h) itemHide(L[i], loc); else if (itemHas(h, L[i].k)) itemToFac(L[i], f); else itemPut(L[i], h); }
}
/* 세력이 사라졌다: 보물고의 것은 무너뜨린 세력이 거둔다(없으면 마지막 거점의 도시에 숨는다) */
function itemsFall(f, byF, bid) {
  var L = itemsOfFac(f); if (!L.length) return;
  var win = byF !== undefined && byF >= 0 && G.factions[byF] && G.factions[byF].alive;
  for (var i = 0; i < L.length; i++) { if (win) itemToFac(L[i], byF); else itemHide(L[i], (bid !== undefined && bid >= 0) ? bid : baseByName(L[i].at)); }
  if (win && byF === G.player && !G.aiOnly) logMsg(facName(f) + '군의 보물고 — ' + L.map(function (x) { return x.n; }).join(' · ') + josa(L[L.length - 1].n, '을를').slice(L[L.length - 1].n.length) + ' 거두었다', undefined, undefined, G.player, 2);
}
/* 하사 · 회수(행동력 AP.reward). 하사하면 충성 +give, 회수하면 −take(군주 · 인연이 있는 사람은 그대로) */
function itemGiveErr(f, it, o) {
  var r = it && G.items && G.items[it.id];
  if (!r || r.o >= 0 || r.f !== f) return '보물고에 없는 물건입니다';
  if (!o || o.f !== f || !(o.st === 'active' || o.st === 'travel')) return '우리 무장을 고르세요';
  if (itemHas(o, it.k)) return '이미 ' + josa(ITEM_KIND[it.k], '을를') + ' 가지고 있습니다';
  return '';
}
function cmdItemGive(f, iid, oid) {
  var it = itemDef(iid), o = off(oid), why = itemGiveErr(f, it, o); if (why) return ERR(why);
  if (!needAP(f, AP.reward)) return ERR('행동력이 부족합니다');
  useAP(f, AP.reward);
  var l0 = o.loy; itemPut(it, o);
  if (!isLord(o)) o.loy = Math.min(100, o.loy + ITEM_K.give);
  return { ok: true, loy: o.loy - l0, o: o.id, it: it.id };
}
function cmdItemTake(f, iid) {
  var it = itemDef(iid), o = it ? itemHolder(it) : null;
  if (!o || o.f !== f || !(o.st === 'active' || o.st === 'travel')) return ERR('우리 무장이 가진 물건이 아닙니다');
  if (!needAP(f, AP.reward)) return ERR('행동력이 부족합니다');
  useAP(f, AP.reward);
  var l0 = o.loy; itemToFac(it, f);
  if (!isLord(o) && !bondOf(o)) o.loy = Math.max(0, o.loy - ITEM_K.take);
  return { ok: true, loy: o.loy - l0, o: o.id, it: it.id };
}
/* 보물고의 물건 it 을 누구에게 주면 좋은가(AI · 추천): 무기 = 무력, 서책 = 그 책이 올리는 능력, 명마 · 옥새 = 군주 먼저(명마는 그다음 통솔 + 무력) — 그 갈래를 아직 갖지 않은 사람 가운데 */
function itemBestFor(f, it) {
  var F = G.factions[f], L = F ? off(F.lord) : null, key = it.k === 'w' ? 'war' : (it.int ? 'int' : (it.ldr ? 'ldr' : (it.pol ? 'pol' : 'cha'))), best = null, bv = -1;
  if ((it.k === 'h' || it.k === 's') && L && L.st === 'active' && !itemHas(L, it.k)) return L;
  if (it.k === 's') return null;
  for (var i = 0; i < G.officers.length; i++) {
    var o = G.officers[i]; if (o.f !== f || o.st !== 'active' || itemHas(o, it.k)) continue;
    var v = it.k === 'h' ? o.ldr + o.war : o[key];
    if (v > bv) { bv = v; best = o; }
  }
  return best;
}

/* ====================== 결혼과 의형제(v0.31) ======================
   G.ties = [{ k: 'sworn' | 'wed', a, b(무장 id), y(맺은 해) }] — 직접 맺은 사이. 역사의 사이(BONDS)는 그대로 따로 있다. */
function tiesAll() { return G.ties || (G.ties = []); }
function tieDyn(a, b) {                                               // 두 사람이 직접 맺은 사이('sworn' | 'wed') — 없으면 null
  if (!a || !b || !G.ties) return null;
  for (var i = 0; i < G.ties.length; i++) { var t = G.ties[i]; if ((t.a === a.id && t.b === b.id) || (t.a === b.id && t.b === a.id)) return t.k; }
  return null;
}
function tieDynName(a, b) { var k = tieDyn(a, b); return k ? TIE_NAME[k] : null; }
function tiesOfOff(o) {                                               // 그 사람이 맺은 사이들 [{ k, o(상대), y }]
  var out = []; if (!o || !G.ties) return out;
  for (var i = 0; i < G.ties.length; i++) { var t = G.ties[i]; if (t.a === o.id) out.push({ k: t.k, o: off(t.b), y: t.y }); else if (t.b === o.id) out.push({ k: t.k, o: off(t.a), y: t.y }); }
  return out;
}
function tieMate(o) {                                                 // 같은 세력을 섬기는, 살아 있는 의형제 · 배우자(직접 맺은 사이) — 없으면 null
  if (!o || o.f < 0 || !G.ties || !G.ties.length) return null;
  var L = tiesOfOff(o);
  for (var i = 0; i < L.length; i++) { var p = L[i].o; if (p && p.st !== 'dead' && p.st !== 'hidden' && p.f === o.f) return p; }
  return null;
}
function tieHist(a, b) {                                              // 역사의 의형제 · 부부: 둘이 직접, 또는 같은 사람의 의형제끼리(관우와 장비)
  var d = bondDirect(a, b); if (d === '의형제' || d === '부부') return d;
  for (var L in BONDS) if (BONDS[L][a.n] === '의형제' && BONDS[L][b.n] === '의형제') return '의형제';
  return null;
}
function tieClose(a, b) { return (a && b && a !== b) ? (tieDynName(a, b) || tieHist(a, b)) : null; }      // 곁에서 거드는 사이(직접 맺었거나 역사의)
/* v0.37(12) 의형제는 TIE_K.sworn(셋)까지 한 무리다 — 무리 안에서는 모두가 서로 의형제(도원결의). 세상을 떠난 사람도 무리에 남는다(맹세는 하나다) */
function swornDirect(o) {                                             // o 와 직접 맺었거나 역사에서 의형제인 사람들
  var out = [], L = tiesOfOff(o), i, k, q;
  function add(x) { if (x && x !== o && out.indexOf(x) < 0) out.push(x); }
  for (i = 0; i < L.length; i++) if (L[i].k === 'sworn') add(L[i].o);
  var m = BONDS[o.n]; if (m) for (k in m) if (m[k] === '의형제') add(offByName(k));
  for (k in BONDS) if (BONDS[k][o.n] === '의형제') { add(offByName(k)); for (q in BONDS[k]) if (BONDS[k][q] === '의형제') add(offByName(q)); }
  return out;
}
function swornGroup(o) {                                              // o 가 든 무리(o 부터)
  var g = [o], i = 0, j, d2;
  while (i < g.length) { d2 = swornDirect(g[i++]); for (j = 0; j < d2.length; j++) if (g.indexOf(d2[j]) < 0) g.push(d2[j]); }
  return g;
}
function swornHas(o) {                                                // 의형제가 이미 있는가(역사의 의형제 포함 — 이름만 전하는 사람이어도)
  if (swornGroup(o).length > 1) return true;
  var m = BONDS[o.n], k; if (m) for (k in m) if (m[k] === '의형제') return true;
  for (k in BONDS) if (BONDS[k][o.n] === '의형제') return true;
  return false;
}
function swornFull(o) { return swornGroup(o).length >= TIE_K.sworn; }   // 무리가 다 찼는가
function spouseOf(o) {                                                // 살아 있는 배우자(직접 맺은 사람 먼저, 다음은 역사의 부부)
  var L = tiesOfOff(o), i, k, p;
  for (i = 0; i < L.length; i++) if (L[i].k === 'wed' && L[i].o && L[i].o.st !== 'dead') return L[i].o;
  var m = BONDS[o.n]; if (m) for (k in m) if (m[k] === '부부') { p = offByName(k); if (p && p.st !== 'dead') return p; }
  for (k in BONDS) if (BONDS[k][o.n] === '부부') { p = offByName(k); if (p && p.st !== 'dead') return p; }
  return null;
}
function wivesOf(o) {                                                 // 아이를 낳을 수 있는 아내들: 직접 맺은 배우자가 같은 세력에서 벼슬하고 있고 나이가 wifeMax 이하
  var L = tiesOfOff(o), out = [];
  for (var i = 0; i < L.length; i++) { var p = L[i].o; if (L[i].k === 'wed' && p && isWoman(p) && p.f === o.f && (p.st === 'active' || p.st === 'travel') && (!p.by || ageOf(p) <= TIE_K.wifeMax)) out.push(p); }
  return out;
}
function wifeOf(o) { var W = wivesOf(o); return W.length ? W[(G.year + o.id) % W.length] : null; }      // v0.37(12): 아내가 여럿이면 해마다 돌아가며(한 해에 아이는 한 번만 굴린다)
function tieErr(f, a, b, kind) {                                      // 맺을 수 없는 까닭('' = 맺을 수 있다)
  if (!a || !b || a === b) return '두 사람을 고르세요';
  if (kind !== 'sworn' && kind !== 'wed') return '알 수 없는 인연입니다';
  if (a.f !== f || b.f !== f || a.st !== 'active' || b.st !== 'active' || a.unit !== null || b.unit !== null) return '성에 머무는 우리 무장끼리만 맺을 수 있습니다';
  if (a.loc !== b.loc) return '두 사람이 같은 성에 있어야 합니다';
  var now = tieClose(a, b); if (now) return '이미 ' + now + ' 사이입니다';
  if (kinOf(a, b)) return '혈연 사이에는 맺지 않습니다';
  if (kind === 'sworn') {
    var ga = swornGroup(a), gb = swornGroup(b), gi, gj;                // v0.37(12): 두 사람의 무리를 합쳐 TIE_K.sworn 명까지
    if (ga.length + gb.length > TIE_K.sworn) { var big = ga.length >= gb.length ? ga : gb; return '의형제는 ' + TIE_K.sworn + '명까지 한 무리입니다 (' + big.map(function (x) { return x.n; }).join(' · ') + ')'; }
    for (gi = 0; gi < ga.length; gi++) for (gj = 0; gj < gb.length; gj++) {
      if (kinOf(ga[gi], gb[gj])) return josa(ga[gi].n, '과와') + ' ' + josa(gb[gj].n, '은는') + ' 혈연입니다';
      if (tieClose(ga[gi], gb[gj]) === '부부') return josa(ga[gi].n, '과와') + ' ' + josa(gb[gj].n, '은는') + ' 부부입니다';
    }
    var low = (!isLord(a) && a.merit < TIE_K.merit) ? a : ((!isLord(b) && b.merit < TIE_K.merit) ? b : null);
    if (low) return low.n + '의 공적이 모자랍니다 (' + TIE_K.merit + ' 이상)';
  } else {
    if (isWoman(a) === isWoman(b)) return '혼인은 남녀 사이에 맺습니다';
    var bride = isWoman(a) ? a : b;                                    // v0.37(12): 혼인의 수는 묶지 않는다 — 다만 아내에게는 살아 있는 남편이 한 사람이다
    if (spouseOf(bride)) return bride.n + '에게는 이미 배우자가 있습니다';
    var young = (a.by && ageOf(a) < TIE_K.age) ? a : ((b.by && ageOf(b) < TIE_K.age) ? b : null);
    if (young) return josa(young.n, '은는') + ' 아직 어립니다';
  }
  return '';
}
/* o 와 지금 맺을 수 있는 사람들(같은 성) → [{ o, kind }] — 한 사람과 둘 다 되면 혼인을 먼저 */
function tieCands(o) {
  var out = []; if (!o || o.f < 0 || o.st !== 'active' || o.unit !== null) return out;
  var os = baseOfficers(G.bases[o.loc]);
  for (var i = 0; i < os.length; i++) {
    var p = os[i]; if (p === o || p.f !== o.f) continue;
    if (!tieErr(o.f, o, p, 'wed')) out.push({ o: p, kind: 'wed' });
    if (!tieErr(o.f, o, p, 'sworn')) out.push({ o: p, kind: 'sworn' });
  }
  return out;
}
function cmdTie(f, aid, bid, kind) {
  var a = off(aid), b = off(bid), why = tieErr(f, a, b, kind); if (why) return ERR(why);
  var hb = G.bases[a.loc];
  if (!hb || hb.owner !== f) return ERR('성에 머무는 우리 무장끼리만 맺을 수 있습니다');
  if (hb.gold < TIE_K.gold) return ERR('금이 부족합니다 (' + TIE_K.gold + ' 필요)');
  if (!needAP(f, TIE_K.ap)) return ERR('행동력이 부족합니다');
  hb.gold -= TIE_K.gold; useAP(f, TIE_K.ap);
  var also = [];
  if (kind === 'sworn') {                                              // v0.37(12): 두 사람의 무리가 하나가 된다 — 서로 모두 의형제
    var ga = swornGroup(a), gb = swornGroup(b), gi, gj;
    for (gi = 0; gi < ga.length; gi++) for (gj = 0; gj < gb.length; gj++) if (!tieClose(ga[gi], gb[gj])) tiesAll().push({ k: 'sworn', a: ga[gi].id, b: gb[gj].id, y: G.year });
    ga.concat(gb).forEach(function (x) { if (x !== a && x !== b) { also.push(x.id); if (x.f === f && !isLord(x) && x.st !== 'dead') x.loy = 100; } });
  } else tiesAll().push({ k: kind, a: a.id, b: b.id, y: G.year });
  if (!isLord(a)) a.loy = 100;
  if (!isLord(b)) b.loy = 100;
  logMsg(facName(f) + '군의 ' + josa(a.n, '과와') + ' ' + josa(b.n, '이가') + ' ' + (kind === 'wed' ? '혼인했다' : '의형제를 맺었다') + (also.length ? ' (' + also.map(function (id) { return off(id).n; }).join(' · ') + '도 한 형제가 되었다)' : ''), hb.c, hb.r, f, f === G.player ? 1 : 0);
  return { ok: true, kind: kind, a: a.id, b: b.id, also: also };
}
/* 곁에서 거듦: u 가 d 를 칠 때, d 를 칠 수 있는 자리(제 사거리 안)에 있는 우리 부대 가운데 u 의 무장과 의형제 · 부부인 무장이 든 부대 하나(여럿이면 병력이 많은 쪽). 혼란 · 허보에 걸린 부대와 수송대는 거들지 못한다 */
function unitsTie(u, s) {
  var A = uMembers(u), B = uMembers(s);
  for (var i = 0; i < A.length; i++) for (var j = 0; j < B.length; j++) { var t = tieClose(A[i], B[j]); if (t) return { label: t, of: A[i], who: B[j] }; }
  return null;
}
function tieSupport(u, d) {
  var best = null;
  for (var i = 0; i < G.units.length; i++) {
    var s = G.units[i];
    if (s === u || s.f !== u.f || s.status || s.type === 'trans' || hdist(s.c, s.r, d.c, d.r) > uRange(s)) continue;
    var t = unitsTie(u, s); if (!t) continue;
    if (!best || s.troops > best.u.troops) best = { u: s, label: t.label, of: t.of, who: t.who };
  }
  return best;
}

/* ====================== 기술 연구(v0.31) ======================
   세력 F.tech = { done: { 연구 id: 마친 턴 }, cur: { id, left(남은 턴), b(시작한 도시), t0 } | null } — 옛 저장에는 없다(없으면 아무것도 연구하지 않은 것) */
function techOf(f) { var F = G.factions[f]; if (!F) return { done: {}, cur: null }; return F.tech || (F.tech = { done: {}, cur: null }); }
function trebK(f) { return techHas(f, 'treb2') ? TECH_K.trebMul2 : TECH_K.trebMul; }
function techDef(id) { for (var i = 0; i < TECHS.length; i++) if (TECHS[i].id === id) return TECHS[i]; return null; }
function techSeen(f) { var F = G.factions[f]; return F && F.tech ? F.tech : { done: {}, cur: null }; }      // v0.41: 보기만 한다(판에 빈 칸을 만들지 않는다 — 조언이나 창이 판을 바꾸면 저장한 것과 달라진다)
function techHas(f, id) { var F = f >= 0 ? G.factions[f] : null; return !!(F && F.tech && F.tech.done[id]); }
function techTop(f, type) {                                           // 그 세력이 그 병종에서 마친 가장 높은 단계의 연구(없으면 null)
  var best = null; for (var i = 0; i < TECHS.length; i++) { var t = TECHS[i]; if (t.type === type && techHas(f, t.id) && (!best || t.lv > best.lv)) best = t; }
  return best;
}
function typeName(f, type) { var t = techTop(f, type); return t ? t.unit : UNIT_TYPES[type].name; }      // 세력 f 의 그 병종 이름(연구에 따라 강노병 · 철기병 …)
function uTypeName(u) { return typeName(u.f, u.type); }
function wpName(f, k) { return k === 'ram' ? typeName(f >= 0 ? f : G.player, 'ram') : WEAPON_NAMES[k]; }      // v0.34(34): 병기의 이름 — 벽력거를 연구한 세력의 충차는 '벽력거'
function techMul(a, d) {                                              // 치는 쪽 · 맞는 쪽 세력의 연구에 따른 피해의 곱
  var m = 1;
  if (afloat(a) || afloat(d)) return a.type === 'bow' && techHas(a.f, 'xbow') ? TECH_K.xbow : 1;      // v0.45: 물 위에서는 쇠뇌의 연구만 듣는다
  if (a.type === 'bow' && techHas(a.f, 'xbow')) m *= TECH_K.xbow;
  if (d.type === 'cav' && techHas(d.f, 'armor')) m *= TECH_K.armor;
  if (a.type === 'spear' && d.type === 'cav' && techHas(a.f, 'pike')) m *= TECH_K.pikeAtk;
  if (a.type === 'cav' && d.type === 'spear' && techHas(d.f, 'pike')) m *= TECH_K.pikeDef;
  if (a.type === 'bow' && d.type === 'halberd' && techHas(d.f, 'shield')) m *= TECH_K.shield;
  if (a.type === 'spear' && techHas(a.f, 'phalanx')) m *= TECH_K.phalanx;      // v0.36(8): 2단계
  if (a.type === 'cav' && techHas(a.f, 'charge')) m *= TECH_K.charge;
  if (d.type === 'halberd' && techHas(d.f, 'heavy')) m *= TECH_K.heavy;
  return m;
}
function techErr(f, id, b) {                                          // 지금 b 에서 id 를 연구할 수 없는 까닭('' = 할 수 있다)
  var t = techDef(id), T = techSeen(f); if (!t) return '알 수 없는 연구입니다';
  if (T.done[id]) return '이미 마친 연구입니다';
  if (T.cur) return T.cur.id === id ? '연구하고 있습니다' : '다른 연구(' + techDef(T.cur.id).n + ')가 끝나야 합니다';
  if (t.need && !T.done[t.need]) return '먼저 ' + josa(techDef(t.need).n, '을를') + ' 연구해야 합니다';
  if (!b || b.owner !== f || b.kind !== 'city') return '도시에서 시작합니다';
  if (!hasFac(b, t.fac)) return josa(FAC[t.fac].name, '이가') + ' 있는 도시에서 시작합니다';
  if (t.flv) {                                                        // v0.36(9): 2단계는 시설이 Lv2 이상(레벨이 없는 공방은 그 도시의 대장간을 본다)
    var lf = t.fac2 || t.fac;
    if (bestFacLv(b, lf) < t.flv) return FAC[lf].name + ' Lv' + t.flv + ' 이상이 있는 도시에서 시작합니다' + (t.fac2 ? ' (' + FAC[t.fac].name + '도 함께)' : '');
  }
  if (b.gold < t.gold) return '금이 부족합니다 (' + nf(t.gold) + ' 필요)';
  return '';
}
function techWho(t) { return TECH_K.who[t.lv] || 0; }                 // 맡을 무장의 지력이나 정치가 이만큼은 되어야 한다
function techFit(o, t) { return !!o && Math.max(o.int, o.pol) >= techWho(t); }
function cmdResearch(b, id, oid) {
  var f = b ? b.owner : -1, why = techErr(f, id, b); if (why) return ERR(why);
  var t = techDef(id), os = getIdle(b, [oid]); if (!os || os.length !== 1) return ERR('맡을 무장을 고르세요');
  if (!techFit(os[0], t)) return ERR('지력이나 정치가 ' + techWho(t) + ' 이상인 무장이 맡아야 합니다');
  if (!needAP(f, AP.develop)) return ERR('행동력이 부족합니다');
  b.gold -= t.gold; useAP(f, AP.develop);
  var tn = gpHas(b, 'school') ? Math.max(1, Math.round(t.turns * GRAND_K.study)) : t.turns;      // v0.50: 태학
  techOf(f).cur = { id: id, left: tn, b: b.id, t0: G.turn, by: os[0].id };
  os[0].job = { tech: id }; markActed(os, 30);                        // 끝날 때까지 이 일에 묶인다
  return { ok: true, id: id, turns: tn, who: os[0].n };
}
function techTick(f) {                                                // 세력의 차례가 올 때마다: 연구가 하루치 나아간다
  var F = G.factions[f], T = F && F.tech; if (!T || !T.cur) return null;
  if (--T.cur.left > 0) return null;
  var t = techDef(T.cur.id), b = G.bases[T.cur.b], who = T.cur.by >= 0 ? off(T.cur.by) : null; T.done[t.id] = G.turn; T.cur = null;
  if (who && who.job && who.job.tech === t.id) { who.job = null; who.acted = false; who.merit += 60; }      // v0.36(9): 맡았던 무장이 풀려난다
  logMsg(facName(f) + '군이 ' + josa(t.n, '을를') + ' 연구해 냈다 — ' + UNIT_TYPES[t.type].name + ' → ' + t.unit, b ? b.c : undefined, b ? b.r : undefined, f, f === G.player ? 2 : 0);
  if (f === G.player && !G.aiOnly) ev({ t: 'news', hold: 1, f: f, c: b ? b.c : 0, r: b ? b.r : 0, text: '<b>' + t.n + ' 연구를 마쳤습니다</b> — 우리 ' + josa(UNIT_TYPES[t.type].name, '이가') + ' 이제 <b>' + t.unit + '</b>입니다. ' + t.desc });
  return t;
}

/* ---------- 부대 능력 ---------- */
function uMembers(u) { return u.off.map(off); }
/* 충성과 인연 */
function bondWith(o, f) {                 // 무장 o 와 세력 f 의 군주 사이(없으면 null)
  if (!o || f === undefined || f < 0 || !G.factions[f] || G.factions[f].lord === o.id) return null;
  var F = G.factions[f];
  return bondUnder(o, off(F.lord), F.past, F.pastD);
}
/* v0.23: 군주 L 아래에서 무장 o 의 인연. past = 앞선 군주들의 이름(오래된 것부터), pastD = 그들의 아버지 이름.
   ① 군주와 직접(BONDS) ② 거꾸로(내가 모시던 일가가 군주가 되었다 — 심복은 빼고) ③ 군주의 자식 · 형제 · 아버지 ④ 선대의 인연 — 새 군주가 그 선대와 한집안일 때만 이어진다(혈연 · 부부 → 혈연, 인척 → 인척, 의형제 · 심복 → 세신) */
function bondUnder(o, L, past, pastD) {
  if (!o || !L || o.id === L.id) return null;
  var m = BONDS[L.n]; if (m && m[o.n]) return m[o.n];
  var dt = tieDynName(o, L); if (dt) return dt;                        // v0.31: 군주와 직접 맺은 의형제 · 부부
  var n = BONDS[o.n]; if (n && n[L.n] && n[L.n] !== '심복') return n[L.n];      // 거꾸로: 혈연 · 의형제 · 부부 · 인척은 서로의 사이다(심복은 아니다 — 주인이 옛 신하의 심복이 되지는 않는다)
  if ((o.dad && (o.dad === L.n || o.dad === L.dad)) || (L.dad && L.dad === o.n)) return '혈연';
  for (var i = (past ? past.length : 0) - 1; i >= 0; i--) {
    var P = past[i], pm = BONDS[P], t = (pm && pm[o.n]) || (o.dad === P ? '혈연' : null);
    if (!t || !famName(P, pastD ? pastD[i] : '', L)) continue;
    if (t === '의형제' && pm && pm[L.n] === '의형제') return '의형제';      // 같은 맹세의 형제(관우가 뒤를 이으면 장비는 여전히 의형제)
    return (t === '혈연' || t === '부부') ? '혈연' : (t === '인척' ? '인척' : '세신');
  }
  return null;
}
function famName(P, Pdad, L) {             // 앞선 군주 P(이름)와 지금 군주 L 이 한집안인가(혈연 · 의형제 · 부부)
  var m = BONDS[P], n = BONDS[L.n], t = (m && m[L.n]) || (n && n[P]) || null;
  if (t === '혈연' || t === '의형제' || t === '부부') return true;
  var po = offByName(P); if (po && tieDyn(po, L)) return true;         // v0.31: 선대와 직접 맺은 의형제 · 부부도 한집안이다
  if (L.dad && (L.dad === P || L.dad === Pdad)) return true;
  for (var Q in BONDS) if (BONDS[Q][P] === '혈연' && BONDS[Q][L.n] === '혈연') return true;
  return false;
}
function kinOf(a, b) {                     // 두 사람이 혈연인가
  if (!a || !b || a === b) return false;
  if ((a.dad && (a.dad === b.n || a.dad === b.dad)) || (b.dad && b.dad === a.n)) return true;
  var m = BONDS[a.n], n = BONDS[b.n];
  if ((m && m[b.n] === '혈연') || (n && n[a.n] === '혈연')) return true;
  for (var Q in BONDS) { var q = BONDS[Q]; if ((q[a.n] === '혈연' || (a.dad && q[a.dad] === '혈연')) && (q[b.n] === '혈연' || (b.dad && q[b.dad] === '혈연'))) return true; }      // 같은 어른의 혈연(아버지가 그 혈연이어도)
  return false;
}
function bondOf(o) { return o ? bondWith(o, o.f) : null; }       // 지금 모시는 군주와의 사이
function loyNat(o) {                      // 충성이 자리 잡는 값: 인연이 있으면 100, 아니면 사람됨(이름에서 뽑은 86~93)과 군주의 매력(-2~+6)에 따라 80~98
  if (bondOf(o) || tieMate(o)) return 100;                             // v0.31: 같은 세력에 의형제 · 배우자가 있어도
  var L = (o.f >= 0 && G.factions[o.f]) ? off(G.factions[o.f].lord) : null;
  var h = (o.n.charCodeAt(0) * 7 + o.n.charCodeAt(o.n.length - 1) * 13) % 8;
  return clamp(Math.round(86 + h + ((L ? L.cha : 70) - 70) / 5), 80, 98);
}
function uLeader(u) { return off(u.off[0]); }
function uHas(u, sk) { for (var i = 0; i < u.off.length; i++) if (off(u.off[i]).sk === sk) return true; return false; }
function uInt(u) { return bestOf(uMembers(u), 'int'); }
function uWar(u) { return bestOf(uMembers(u), 'war'); }
function uApt(u) {
  if (afloat(u)) return uNav(u);                                       // v0.45: 배를 탄 동안에는 수군 적성
  var idx = APT_IDX[u.type];
  if (idx === undefined) return 'B';
  var best = 'C', ms = uMembers(u);
  for (var i = 0; i < ms.length; i++) { var a = ms[i].apt.charAt(idx); if (APT_RANK[a] > APT_RANK[best]) best = a; }
  return best;
}
function navApt(o) { return (o && (o.nav || NAVY_APT[o.n])) || 'C'; }                 // v0.45 수군 적성(o.nav: 손으로 준 것이 있으면 그것)
function uNav(u) { var best = 'D', ms = uMembers(u); for (var i = 0; i < ms.length; i++) { var a = navApt(ms[i]); if (APT_RANK[a] > APT_RANK[best]) best = a; } return best; }
function uBody(u, k) { return afloat(u) ? shipOf(u)[k] * (u.type === 'trans' ? NAVY_K.trans : 1) : UNIT_TYPES[u.type][k]; }      // 물 위에서는 병과가 아니라 배의 값
function uAtk(u) { var L = uLeader(u); return (L.war * (1 - DEPUTY_K) + uWar(u) * DEPUTY_K) * uBody(u, 'atk') * APT_MUL[uApt(u)] * rlUnitK(u); }
function uDef(u) { var L = uLeader(u); return (L.ldr * (1 - DEPUTY_K) + bestOf(uMembers(u), 'ldr') * DEPUTY_K) * uBody(u, 'def') * APT_MUL[uApt(u)] * rlUnitK(u); }
/* v0.41 병량의 셈은 여기 한 곳: 부대(또는 { off: [무장 번호들], troops } 꼴)가 열흘에 먹는 병량. 절량은 주장 · 부장 누구에게 있어도 듣는다(uHas) */
function foodPer(u, troops) { return Math.ceil((troops === undefined ? u.troops : troops) / (uHas(u, '절량') ? FOOD_K.save : FOOD_K.per)); }
function foodTurns(food, u, troops) { var p = foodPer(u, troops); return p > 0 ? Math.floor(food / p) : 0; }      // 그 병량으로 몇 턴
function uMaxMpAt(u, t) {                                             // v0.32: 턴 t 의 이동력 — 겨울(12 ~ 2월)에는 × snowMp
  var mp = UNIT_TYPES[u.type].mp; if (uHas(u, '경장')) mp += 3;
  if (WX_K.on && seasonOf(turnMonth(t)) === 3) mp = Math.max(1, Math.round(mp * WX_K.snowMp));
  return mp;
}
function uMaxMp(u) { return uMaxMpAt(u, G.turn); }
function uRange(u) { if (afloat(u)) return Math.max(u.type === 'bow' ? 2 : 1, shipOf(u).range); return (u.type === 'ram' && techHas(u.f, 'treb')) ? TECH_K.trebRange : UNIT_TYPES[u.type].range; }      // v0.31: 벽력거
function uName(u) { return uLeader(u).n + '대'; }
function troopFactor(t) { return clamp(0.35 + 0.65 * Math.sqrt(Math.max(0, t) / 5000), 0.35, 1.25); }

function moveCost(u, c, r) {
  var k = r * W + c, ci = clsIdx(u), v = MC[ci][k];
  if (WAT[k] && workShut(k, u.f)) return 99;                        // v0.35(43): 망루가 선 칸은 누구도 지나지 못한다 · v0.41: 남의 진도 쳐서 부수기 전에는
  if (v < 99 && !RDB[k] && (TCH[k] === 102 || TCH[k] === 104) && uHas(u, '험로')) return MOVE_COST.p[ci];
  return v;
}
function enemyAdjacent(f, c, r) {
  var ns = nbrs(c, r);
  for (var i = 0; i < ns.length; i++) { var o = UAT[K(ns[i][0], ns[i][1])]; if (o && o.f !== f) return true; }
  return false;
}

/* ---------- 우선순위 큐 ---------- */
function Heap() { this.a = []; }
Heap.prototype.push = function (p, v) {
  var a = this.a, i = a.length; a.push([p, v]);
  while (i > 0) { var j = (i - 1) >> 1; if (a[j][0] <= a[i][0]) break; var t = a[j]; a[j] = a[i]; a[i] = t; i = j; }
};
Heap.prototype.pop = function () {
  var a = this.a, top = a[0], last = a.pop();
  if (a.length) {
    a[0] = last; var i = 0, n = a.length;
    for (;;) { var l = i * 2 + 1, r = l + 1, m = i; if (l < n && a[l][0] < a[m][0]) m = l; if (r < n && a[r][0] < a[m][0]) m = r; if (m === i) break; var t = a[m]; a[m] = a[i]; a[i] = t; i = m; }
  }
  return top;
};

/* v0.8: 성역의 경계에서 멈추는 규칙을 없앴다(0.5~0.7: 경계를 넘으면 그 턴 이동 끝, 막 들어선 성역의 성은 그 턴에 못 침).
   성역은 이름(○○ 성역)과 고리 표시로만 남는다. 급습을 막는 장치는 하나 — 출진한 그 턴에는 거점과 시설을 칠 수 없다(부대끼리는 싸울 수 있다). */
function justOut(u) { return u.born !== undefined && u.born === G.turn; }
/* 이번 턴 이동 가능 범위. 반환: { cost:{key:cost}, prev:{key:key}, stop:{key:true} } */
function unitReach(u) {
  var cost = {}, prev = {}, stop = {}, start = K(u.c, u.r), h = new Heap();
  var ignoreZoc = uHas(u, '돌관'), fireProof = uHas(u, '염제');
  cost[start] = 0; h.push(0, start);
  while (h.a.length) {
    var top = h.pop(), d = top[0], k = top[1];
    if (d > cost[k]) continue;
    var c = k % W, r = (k - c) / W;
    if (k !== start) {
      if (BAT[k] !== undefined) { if (!gateOpen(u.f, k)) continue; }   // 거점에 들어가면 이동 끝 — v0.21: 내 관문은 지나간다
      else if (!ignoreZoc && enemyAdjacent(u.f, c, r)) continue;       // ZOC: 멈춤
    }
    var ns = nbrs(c, r);
    for (var i = 0; i < 6 && i < ns.length; i++) {
      var cc = ns[i][0], rr = ns[i][1], nk = K(cc, rr);
      var mc = moveCost(u, cc, rr);
      if (mc >= 99) continue;
      mc += navX(u, k, nk);                                            // v0.45: 배에 오르고 내리기
      if (G.fires[nk] && !fireProof) mc += FIRE_K.mp;                  // v0.35(44): 불 칸은 더 든다 — 돌아갈 수 있으면 돌아간다
      var nd = d + mc;
      if (nd > u.mp) continue;
      var ou = UAT[nk];
      if (ou && ou.f !== u.f) continue;                                // 적 부대
      var bi = BAT[nk];
      if (bi !== undefined) { var b = G.bases[bi]; if (b.owner !== u.f && b.owner !== -1) continue; }
      if (cost[nk] === undefined || nd < cost[nk]) {
        cost[nk] = nd; prev[nk] = k;
        if (!ou) stop[nk] = true;
        h.push(nd, nk);
      }
    }
  }
  delete stop[start];
  return { cost: cost, prev: prev, stop: stop };
}
/* v0.45: 길(칸들의 목록)에서 i 번째 칸에 드는 이동력 — 배에 오르고 내리는 몫까지 */
function stepCost(u, path, i) { var k = path[i], c = k % W, mc = moveCost(u, c, (k - c) / W); return mc >= 99 ? mc : mc + navX(u, i ? path[i - 1] : K(u.c, u.r), k); }
function pathFromReach(rc, u, c, r) {
  var path = [], k = K(c, r), start = K(u.c, u.r);
  while (k !== start) { path.push(k); k = rc.prev[k]; if (k === undefined) return null; }
  path.reverse();
  return path;
}

/* 장거리 경로 (AI·행군·허보용). goal(key)→bool. hint=[c, r, 여유] 를 주면 A*로 좁혀 찾는다. 적 부대는 비싼 통과로 본다. */
var LP_COST = new Float32Array(NHEX), LP_PREV = new Int32Array(NHEX), LP_STAMP = new Uint32Array(NHEX), LP_GEN = 0, LP_ZOC = new Uint32Array(NHEX), LP_SHY = new Uint32Array(NHEX);
/* v0.29 길의 값(opt 를 준 길 찾기에만 — 내 행군 · 공격 명령 · 수송대):
     zoc  적 부대의 바로 옆 칸 +6 — 그 칸에 들어서면 그 턴의 이동이 끝나므로(ZOC), 조금 돌더라도 피하는 편이 빠르다. 0.28 까지는 이 값이 없어 적 옆을 스치는 길을 고집했다
     shy  협정을 맺지 않은 다른 세력의 거점에서 2칸 안 +40 — 수송대만. 0.28 까지는 가장 짧은 길이면 남의 성 바로 옆으로도 지나갔다 */
var PATH_K = { zoc: 6, shy: 40, shyR: 2 };
function shyBase(f, b) { return b.owner >= 0 && b.owner !== f && !pactOn(f, b.owner); }
/* 길이 협정 없는 다른 세력의 거점 둘레(2칸 안)를 지나는가 → 가장 먼저 만나는 그 거점, 없으면 null */
function pathNear(f, path) {
  for (var i = 0; i < path.length; i++) {
    var k = path[i], pc0 = k % W, pr0 = (k - pc0) / W;
    for (var j = 0; j < G.bases.length; j++) { var b = G.bases[j]; if (shyBase(f, b) && hdist(pc0, pr0, b.c, b.r) <= PATH_K.shyR) return b; }
  }
  return null;
}
/* v0.45: 칸마다 목적지(거점, 또는 그 둘레 rg 칸)까지 드는 가장 적은 이동력 — 부대 · 불 · 망루를 빼고 땅만 본 값이라 실제보다 크지 않다. longPath 가 어림값으로 쓴다.
   병과 · 무거운 배 · 험로마다 따로이고, 최근에 쓴 FLD_K.max 장만 들고 있는다. 갈 수 없는 칸은 65535 */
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
function longPath(u, goalFn, maxCost, hint, opt) {
  var start = K(u.c, u.r), h = new Heap(), found = -1, ci = clsIdx(u), dapa = uHas(u, '험로'), mcT = MC[ci], pc = MOVE_COST.p[ci], minStep = ci || u.ship === 's3' ? ROAD_COST[ci] : NAVY_K.step;
  var hc = hint ? hint[0] : -1, hr = hint ? hint[1] : 0, slack = hint ? (hint[2] || 0) : 0;
  var fld = hint && (!slack || BAT[K(hc, hr)] !== undefined) ? costField(K(hc, hr), slack, ci, u.ship === 's3' || ci, dapa) : null;      // v0.45
  if (fld && fld[start] === 65535) return null;
  function heur(k) { if (fld) return fld[k]; if (hc < 0) return 0; var c = k % W, d = hdist(c, (k - c) / W, hc, hr) - slack; return d > 0 ? d * minStep : 0; }
  maxCost = maxCost || 900;
  LP_GEN++;
  var zoc = !!(opt && opt.zoc) && !uHas(u, '돌관'), shy = !!(opt && opt.shy), zi, zj;
  if (zoc) for (zi = 0; zi < G.units.length; zi++) { var zu = G.units[zi]; if (zu.f === u.f) continue; var zk = K(zu.c, zu.r); for (zj = 0; zj < 6; zj++) { var zn = NBR[zk * 6 + zj]; if (zn >= 0) LP_ZOC[zn] = LP_GEN; } }
  if (shy) for (zi = 0; zi < G.bases.length; zi++) {
    var zb = G.bases[zi]; if (!shyBase(u.f, zb)) continue;
    for (var zc = zb.c - PATH_K.shyR - 1; zc <= zb.c + PATH_K.shyR + 1; zc++) for (var zr = zb.r - PATH_K.shyR; zr <= zb.r + PATH_K.shyR; zr++) if (inMap(zc, zr) && hdist(zc, zr, zb.c, zb.r) <= PATH_K.shyR) LP_SHY[K(zc, zr)] = LP_GEN;
  }
  LP_COST[start] = 0; LP_STAMP[start] = LP_GEN; LP_PREV[start] = -1; h.push(heur(start), start);
  while (h.a.length) {
    var top = h.pop(), k = top[1], d = LP_COST[k];
    if (top[0] > d + heur(k) + 1e-4) continue;
    if (k !== start && goalFn(k)) { found = k; break; }
    if (d > maxCost) break;
    if (k !== start && BAT[k] !== undefined && !gateOpen(u.f, k)) continue;      // v0.21: 내 관문은 지나간다
    for (var i = 0; i < 6; i++) {
      var nk = NBR[k * 6 + i];
      if (nk < 0) continue;
      var mc = mcT[nk];
      if (mc >= 99) continue;
      if (WAT[nk] && workShut(nk, u.f)) mc += WAR_K.towerPath;      // v0.35(43): 망루(v0.41: 남의 진도) — 돌아갈 길이 있으면 돌아가고, 없으면 그 앞까지 가서 부순다
      if (dapa && !RDB[nk] && (TCH[nk] === 102 || TCH[nk] === 104)) mc = pc;
      if (WTR[nk] || WTR[k]) mc += navX(u, k, nk);                     // v0.45
      var bi = BAT[nk];
      if (bi !== undefined) { var b = G.bases[bi]; if (b.owner !== u.f && b.owner !== -1 && !goalFn(nk)) continue; }
      var ou = UAT[nk];
      if (ou) mc += (ou.f === u.f ? 3 : 25);
      if (G.fires[nk]) mc += 6;
      if (zoc && LP_ZOC[nk] === LP_GEN) mc += PATH_K.zoc;
      if (shy && LP_SHY[nk] === LP_GEN) mc += PATH_K.shy;
      var nd = d + mc;
      if (LP_STAMP[nk] !== LP_GEN || nd < LP_COST[nk]) { LP_STAMP[nk] = LP_GEN; LP_COST[nk] = nd; LP_PREV[nk] = k; h.push(nd + heur(nk), nk); }
    }
  }
  if (found < 0) return null;
  var path = [], kk = found;
  while (kk !== start) { path.push(kk); kk = LP_PREV[kk]; }
  path.reverse();
  return path;
}

/* ---------- 기록 ---------- */
function logMsg(text, c, r, f, imp) {
  var e = { d: dateStr(), t: text, c: c, r: r, f: f === undefined ? -1 : f, imp: imp || 0 };
  G.log.push(e);
  if (G.log.length > 150) G.log.shift();
  REPORT.push(e);
}
var DEADQ = [], DEADL = [];                                                    // v0.46: 막 무너진 부대들 — 다음 'act' 사건에 붙는다(전투의 장면이 읽는다. 규칙은 보지 않는다)
function ev(o) { if (o.t === 'act' && DEADQ.length) { o.dead = DEADL = DEADQ; DEADQ = []; } EVQ.push(o); if (o.t === 'move' || o.t === 'deploy') DEADQ = []; }

/* 세력 색을 석채(石彩) 빛으로: 원래 색에 먹빛을 조금 섞어 가라앉힌다(수묵 지도 위의 포인트색) */
function scenTint(S) {
  if (S._tint) return S;
  S._tint = 1;
  for (var i = 0; i < S.factions.length; i++) {
    S.factions[i].color = inkTint(S.factions[i].color);
  }
  return S;
}
function inkTint(c) {
  var v = parseInt(c.slice(1), 16), r = (v >> 16) & 255, g = (v >> 8) & 255, b = v & 255;
  r = Math.round(r * 0.80 + 104 * 0.20); g = Math.round(g * 0.80 + 98 * 0.20); b = Math.round(b * 0.80 + 88 * 0.20);
  return '#' + ((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1);
}
scenTint(SCENARIO);
/* ---------- 시대(v0.23) ---------- 명부(roster.js)의 scenarioMake(id) 가 시대 하나를 예전의 SCENARIO 꼴로 펼친다.
   SCENARIO 는 '지금 판의 시대'다: 새 판을 만들 때(newGame)와 저장을 열 때(deserialize) scenarioUse 로 바꾼다. 들여다보기만 할 때는 scenarioPeek. */
function scenarioPeek(id) { return scenTint(scenarioMake(id || '194')); }
function scenarioUse(id) { SCENARIO = scenarioPeek(id); return SCENARIO; }
function scenarioList() { return SCENS.map(function (s) { return { id: s.id, year: s.year, name: s.name, han: s.han, sub: s.sub, nf: s.factions.length }; }); }
function facHouse(f) { var F = G.factions[f]; return F ? (F.house || houseName(F.n0 || F.name)) : ''; }      // 세력의 집안(처음 일으킨 사람의 이름) — 군주가 바뀌어도 그대로다
function offByName(n) { for (var i = 0; i < G.officers.length; i++) if (G.officers[i].n === n) return G.officers[i]; return null; }
/* v0.38: 가족의 나이가 말이 안 되던 일곱 사람 — 옛 저장에 적힌 값을 명부의 새 값으로 [옛 태어난 해, 새 해, 옛 수명의 해, 새 해].
   수명의 해는 새 해가 아직 오지 않았을 때만 당긴다(이미 지난 해로 당기면 열자마자 세상을 떠난다 — 그런 판에서는 그대로 둔다) */
var ROSTER_FIX38 = { '서모': [184, 150, 244, 210], '노씨': [169, 140, 235, 216], '교현': [174, 150, 238, 214], '신의': [183, 185], '하후덕': [190, 180, 250, 240], '미부인': [164, 168, 224, 228], '오씨': [163, 168] };
function rosterFix38() {
  var out = [];
  G.officers.forEach(function (o) { var x = ROSTER_FIX38[o.n]; if (!x || o.kid || o.cust || o.by !== x[0]) return; o.by = x[1]; if (x[3] && o.dy === x[2] && x[3] > G.year) o.dy = x[3]; out.push(o.n + ' ' + x[1] + '년생'); });
  return out;
}
function lifeInit(o, so) { o.by = so.by; o.dy = so.dy; o.dm = so.dm || 6; if (so.e) o.e = so.e; if (so.fa) o.dad = so.fa; }      // 생몰년(태어난 해 · 수명이 다하는 해와 달 · 추정 표시) · 아버지
/* ---------- 게임 생성 ---------- */
function diffOf() { return (G && DIFF[G.diff]) || DIFF.normal; }
function diffAI(f) { return !!G && !G.aiOnly && f >= 0 && f !== G.player; }      // 난이도가 걸리는 세력: 플레이어가 있는 판의 다른 세력
function diffText(k) {                                           // 고르는 화면 · 메뉴에 적는 숫자
  var D = DIFF[k] || DIFF.normal, pc = function (x) { return (x >= 1 ? '+' : '−') + Math.round(Math.abs(x - 1) * 100) + '%'; };
  if (D.inc === 1 && D.draft === 1 && D.need === 1 && !D.recruit && !D.ploy) return '지금까지의 판과 같습니다.';
  return '상대 세력의 수입 ' + pc(D.inc) + ' · 징병 ' + pc(D.draft) + ' · ' + (D.need > 1 ? '병력을 ' + Math.round((D.need - 1) * 100) + '% 더 모아야 치러 나섭니다' : '병력을 ' + Math.round((1 - D.need) * 100) + '% 덜 모으고도 치러 나섭니다') +
    (D.recruit || D.ploy ? ' · 내 등용 +' + D.recruit + '%p · 계략 +' + D.ploy + '%p' : '') + '. 전투의 셈은 같고, 나만 따로 노리지는 않습니다.';
}
function newGame(playerFaction, seed, scen, life, diff, cust) {      // v0.54: cust = 함께 나오는 신무장들(군주 · 다른 군주의 부하 · 재야 — '내 부하'는 판이 선 뒤 customAdd 가 넣는다)
       // v0.23: scen = 시대(없으면 194년 군웅할거) · life = false 면 수명을 끈 판 · v0.30: diff = 난이도(없으면 보통)
  var i, j;
  seed = (seed === undefined ? (Date.now() & 0x7fffffff) : seed) | 0;
  scenarioUse(scen); if (cust && cust.length) SCENARIO = custScen(SCENARIO, cust, seed);
  G = {
    ver: 2, scen: SCENARIO.id, life: (life === false || life === 0) ? 0 : 1, year: SCENARIO.year, month: SCENARIO.month || 1, xun: 0, turn: 1, seed: seed,
    player: playerFaction, factions: [], officers: [], bases: [], units: [], fires: {}, nextUnit: 1, log: [], over: null, aiOnly: false, corps: [], nextCorps: 1
  };
  G.diff = DIFF[diff] ? diff : 'normal';
  G.seed0 = G.seed;                                                // 판마다 고정된 씨앗(G.seed 는 난수를 뽑을 때마다 바뀐다) — 미리 정해 두는 결과(omenRoll)에 쓴다
  for (i = 0; i < SCENARIO.factions.length; i++) {
    var sf = SCENARIO.factions[i];
    G.factions.push({ id: i, name: sf.n, color: sf.color, lord: -1, ap: 80, alive: true, adv: -1, n0: sf.n, house: sf.house || sf.n, past: (sf.anc || []).slice(), heir: -1 });      // v0.23: n0 처음 이름 · house 집안 · past 앞선 군주들 · heir 정해 둔 후계
    if (sf.cust) { G.factions[i].cust = 1; G.factions[i].desc = sf.desc; }      // v0.54: 신무장이 세운 세력(시대의 자료에는 없으니 소개도 판에 적어 둔다)
    if (sf.tt) G.factions[i].tt = sf.tt;                                  // v0.32: 시대가 준 작위(없으면 두지 않는다)
  }
  for (i = 0; i < MAPDATA.bases.length; i++) {
    var mb = MAPDATA.bases[i];
    var b = { id: i, n: mb.n, kind: mb.k, c: mb.c, r: mb.r, sz: mb.sz, owner: -1, gold: 0, food: 0, troops: 0, morale: 60, order: 60,
      dur: MAX_DUR[mb.sz], maxDur: MAX_DUR[mb.sz], w: { spear: 0, halberd: 0, bow: 0, horse: 0, ram: 0 }, plots: [], captives: [], ai: {} };
    var pl = MAPDATA.plots[mb.n] || [];
    for (j = 0; j < pl.length; j++) b.plots.push({ c: pl[j][0], r: pl[j][1], fac: null });
    G.bases.push(b);
  }
  function addFac(b, idx, t) { if (b.plots[idx]) b.plots[idx].fac = { t: t, lv: 1, done: true, prog: 0, need: 0, rate: 0, hp: FAC_HP }; }
  for (i = 0; i < SCENARIO.factions.length; i++) {
    var sf2 = SCENARIO.factions[i], st = sf2.start || START[sf2.n] || [10000, 1500, 15000, 1000], m2 = sf2.mul ? sf2.mul + 0.05 : 0.6;      // v0.23: 시대마다 제 형편(큰 세력은 성마다의 몫이 작다)
    for (j = 0; j < sf2.cities.length; j++) {
      var cb = G.bases[baseByName(sf2.cities[j])], cap = j === 0, m = cap ? 1 : (sf2.mul || 0.55);
      cb.owner = i; cb.troops = Math.round(st[0] * m / 100) * 100; cb.gold = Math.round(st[1] * (cap ? 1 : m2));
      cb.food = Math.round(st[2] * (cap ? 1 : m2)); cb.morale = 70; cb.order = 75;
      cb.w.spear = Math.round(st[0] * 0.4 * m / 100) * 100; cb.w.halberd = Math.round(st[0] * 0.25 * m / 100) * 100;
      cb.w.bow = Math.round(st[0] * 0.25 * m / 100) * 100; cb.w.horse = Math.round(st[3] * m / 100) * 100;
      addFac(cb, 0, 'market'); addFac(cb, 1, 'farm'); addFac(cb, 2, 'barracks');
      if (cap) addFac(cb, 3, 'smithy');
    }
  }
  for (var gn in SCENARIO.gates) {
    var gb = G.bases[baseByName(gn)];
    if (!gb) continue;
    gb.owner = SCENARIO.gates[gn];
    if (gb.owner >= 0) { gb.troops = 2000; gb.morale = 70; gb.food = 0; }
  }
  for (i = 0; i < SCENARIO.officers.length; i++) {
    var so = SCENARIO.officers[i];
    var o = { id: i, n: so.n, ldr: so.ldr, war: so.war, int: so.int, pol: so.pol, cha: so.cha, apt: so.apt, sk: so.sk || '', por: so.por,
      f: so.f, st: so.st || 'active', loc: baseByName(so.c), unit: null, loy: 100, merit: 0, acted: false, y: so.y || 0, j: so.j || null, capF: -1, dest: -1, eta: 0, pf: so.f };
    lifeInit(o, so);
    if (so.cust) { o.cust = 1; o.grown = 1; if (so.sex) o.sex = so.sex; if (so.nav) o.nav = so.nav; }      // v0.54 · v0.55 수군
    if (o.f >= 0) {
      if (SCENARIO.factions[o.f].n === o.n) { G.factions[o.f].lord = i; o.merit = 2000; }
      else { o.merit = Math.max(0, (o.ldr + o.war - 120) * 20); }
    }
    G.officers.push(o);
  }
  itemsInit();                                                     // v0.31: 보물과 명마 — 충성을 매기기 전에 나눈다(옥새를 쥔 군주의 매력 +5 가 처음 충성에도 들도록. 뒤에 두면 그 세력의 무장은 '자리 잡는 값'보다 1 낮게 시작한다 — tests/loy8.js 가 잡았다)
  for (i = 0; i < G.officers.length; i++) { var lo = G.officers[i]; if (lo.f >= 0 && G.factions[lo.f].lord !== lo.id) lo.loy = loyNat(lo); }   // 군주가 정해진 뒤에 매긴다
  G.peace = { until: 1 + (G.factions[G.player] && G.factions[G.player].cust ? CUSTOM_K.calm : peaceTurns(G.player)), broken: {}, v: 2 };      // 초반 보호: until 턴부터 AI 가 플레이어의 거점을 칠 수 있다. v = 기간 표의 판(2 = v0.9.1 의 18/12/9턴)
  for (i = 0; i < G.factions.length; i++) autoAdvisor(i);          // 군사: 처음에는 지력이 가장 높은 무장(군주 제외)
  for (i = 0; i < G.factions.length; i++) rankAuto(i); G.rk36 = 1;    // v0.36(50): 관직 — 처음의 공적대로 자리를 채운다
  titleInit();                                                          // v0.39(59): 처음의 작위 · 조정
  G.r38 = 1;                                                            // v0.38: 명부의 나이는 이미 새 값이다
  G.up39 = 1;                                                           // v0.39(61): 레벨 올리기는 이미 되돌린 값이다
  reindex();
  REPORT = []; EVQ = [];
  phaseStart(G.player);
  REPORT = [];
  if (SCENARIO.cust) scenarioUse(scen);                             // v0.54: 판이 선 뒤에는 본래의 시대 자료로(세이브를 열었을 때와 같게)
  return G;
}

/* ---------- 수입 ---------- */
function adjFacCount(b, pi, type) {
  var p = b.plots[pi], n = 0, ns = nbrsAll(p.c, p.r);      // v0.22: 부지끼리의 옆은 능선과 상관없다
  for (var i = 0; i < ns.length; i++) { var q = PAT[K(ns[i][0], ns[i][1])]; if (q && q.b === b.id) { var f = b.plots[q.i].fac; if (f && f.done && f.t === type) n++; } }
  return n;
}
function goldIncome(b) {
  if (b.kind !== 'city' || b.owner < 0) return 0;
  var v = BASE_GOLD[b.sz];
  for (var i = 0; i < b.plots.length; i++) { var f = b.plots[i].fac; if (f && f.done && f.t === 'market') v += MARKET_INC[f.lv] * (1 + 0.5 * Math.min(2, adjFacCount(b, i, 'mint'))); }
  v *= 0.5 + 0.5 * b.order / 100;
  if (baseHasSkill(b, '상재')) v *= 1.2;
  if (gpHas(b, 'market')) v *= GRAND_K.gold; v *= skyGold(b);         // v0.50
  v *= govK(b, 'pol');                                               // v0.30 태수의 정치
  if (diffAI(b.owner)) v *= diffOf().inc;                           // v0.30 난이도
  return Math.round(v);
}
function foodIncome(b) {
  if (b.kind !== 'city' || b.owner < 0) return 0;
  var v = BASE_FOOD[b.sz];
  for (var i = 0; i < b.plots.length; i++) { var f = b.plots[i].fac; if (f && f.done && f.t === 'farm') v += FARM_INC[f.lv] * (1 + 0.5 * Math.min(2, adjFacCount(b, i, 'granary'))); }
  v *= 0.5 + 0.5 * b.order / 100;
  if (baseHasSkill(b, '농정')) v *= 1.2;
  if (gpHas(b, 'canal')) v *= GRAND_K.food; v *= skyFood(b);          // v0.50
  v *= govK(b, 'pol');                                               // v0.30 태수의 정치
  if (diffAI(b.owner)) v *= diffOf().inc;                           // v0.30 난이도
  return Math.round(v);
}
function apRegen(f) {
  var nc = facCities(f).length;
  if (f === G.player && !G.aiOnly && G.corps && G.corps.length) nc = directBases(f).filter(function (b) { return b.kind === 'city'; }).length;      // 군단에 맡긴 도시는 군단의 행동력으로 센다
  var L = off(G.factions[f].lord), v = 50 + 8 * nc + Math.floor(L.cha / 5);
  var os = facOfficers(f);
  if (anyHas(os, '경륜')) v += 10;
  if (anyHas(os, '치세')) v += 15;
  var cp = capOf(f) ? GRAND_K.capAp : 0;                             // v0.50: 도읍(상한 위에 더한다)
  if (f !== G.player || G.aiOnly) return Math.min(RIVAL_K.apMax, Math.min(160, v) + RIVAL_K.apCity * Math.max(0, nc - RIVAL_K.apFree) + cp);      // v0.43(99): AI 세력은 군단이 없는 대신 도시만큼
  return Math.min(160, v) + cp;
}

/* ---------- 턴 진행 ---------- */
function phaseStart(f) {
  if (f === G.player && G.peace && !G.aiOnly) {                    // 보호가 끝나 가는 것을 미리 알린다
    var pl = G.peace.until - G.turn, cap = facCities(f)[0] || facBases(f)[0];
    if (pl === 3 && cap) { logMsg('초반 보호가 30일 남았습니다', cap.c, cap.r, f, 2); ev({ t: 'news', f: f, c: cap.c, r: cap.r, warn: 1, text: '<b>초반 보호가 30일 남았습니다</b>' }); }
    if (pl === 0 && cap) { logMsg('초반 보호가 끝났습니다', cap.c, cap.r, f, 2); ev({ t: 'news', f: f, c: cap.c, r: cap.r, warn: 1, text: '<b>초반 보호가 끝났습니다</b>' }); }
  }
  var F = G.factions[f], i;
  if (!F.alive) return;
  workTick(f);                                                      // v0.41(67): 진 · 망루의 공사
  towersFire(f);                                                    // v0.35(43)
  if (f === G.player && !G.aiOnly) corpsFix();
  if (!facAdv(f)) {                                                // 군사 자리가 비었으면 채운다
    var hadAdv = F.adv !== undefined && F.adv >= 0, na = autoAdvisor(f);
    if (f === G.player && !G.aiOnly && na && G.turn > 1) logMsg((hadAdv ? '군사 자리가 비어 ' : '') + josa(na.n, '을를') + ' 군사로 삼았다 (지력 ' + na.int + ')', undefined, undefined, f, 1);
  }
  F.ap = Math.min(255, F.ap + apRegen(f));
  techTick(f);                                                     // v0.31: 기술 연구
  gpTick(f);                                                       // v0.50: 큰 공사
  for (i = 0; i < G.officers.length; i++) {
    var o = G.officers[i];
    if (o.f !== f) continue;
    if (o.st === 'active' && jobOf(o)) o.merit += MERIT_K.job;       // v0.41(80): 묶여 있는 턴마다
    if (o.st === 'active') o.acted = !!jobOf(o) || (f === G.player && poachHeld(o));      // 공사를 맡은 무장은 완공될 때까지 쉬지 못한다 · v0.31: 남의 등용에 응하려는 무장도(답할 때까지)
    else if (o.st === 'travel') {
      o.eta--;
      if (o.eta <= 0) {
        var db = G.bases[o.dest];
        if (!db || db.owner !== f) { var nb = nearestOwnBase(f, G.bases[o.loc].c, G.bases[o.loc].r); db = nb; }
        if (db) { o.st = 'active'; o.loc = db.id; o.acted = false; }
        else { o.st = 'free'; o.f = -1; o.loc = cityOf(o.loc); }
      }
    }
  }
  var bs = facBases(f);
  for (i = 0; i < bs.length; i++) {
    var b = bs[i];
    for (var j = 0; j < b.plots.length; j++) {
      var fc = b.plots[j].fac;
      if (fc && fc.done && fc.hp < FAC_HP && !G.fires[K(b.plots[j].c, b.plots[j].r)]) fc.hp = Math.min(FAC_HP, fc.hp + 100);
      if (fc && fc.done && fc.up) {                                  // v0.36(16): 올리는 공사
        fc.up.prog += fc.up.rate;
        if (fc.up.prog >= fc.up.need) {
          var whoU = builders(fc).map(function (x) { return x.n; });
          freeBuilders(fc, false); delete fc.up; fc.lv = Math.min(3, fc.lv + 1);
          if (f === G.player) logMsg(b.n + '의 ' + FAC[fc.t].name + ' Lv' + fc.lv + '로 증축 완료' + (whoU.length ? ' — ' + whoU.join('·') + ' 복귀' : ''), b.plots[j].c, b.plots[j].r, f, 1);
        }
      }
      if (fc && !fc.done) {
        fc.prog += fc.rate;
        if (fc.prog >= fc.need) {
          var who = builders(fc).map(function (x) { return x.n; });
          freeBuilders(fc, false); fc.done = true; fc.hp = FAC_HP;
          if (f === G.player) logMsg(b.n + '에 ' + FAC[fc.t].name + ' 완공' + (who.length ? ' — ' + who.join('·') + ' 복귀' : ''), b.plots[j].c, b.plots[j].r, f, 1);
        }
      }
    }
  }
  var us = facUnits(f);
  for (i = 0; i < us.length; i++) {
    var u = us[i];
    if (!UMAP[u.id]) continue;
    u.mp = uMaxMp(u); u.done = false; u.moved = false; u.ox = -1;
    // 군량
    var need = foodPer(u);
    if (u.food >= need) u.food -= need;
    else {
      u.food = 0;
      var loss = Math.max(100, Math.round(u.troops * 0.12));
      u.troops -= loss; u.morale = Math.max(0, u.morale - 15);
      if (f === G.player) logMsg(uName(u) + ' 병량이 떨어져 병사 ' + nf(loss) + '명 이탈', u.c, u.r, f, 2);
      if (u.troops <= 0) { destroyUnit(u, -1); continue; }
    }
    // 불
    if (G.fires[K(u.c, u.r)] && !uHas(u, '염제')) {
      var fd = Math.round(ri(250, 400) * (afloat(u) ? NAVY_K.fire : 1));
      u.morale = Math.max(0, u.morale - 5);
      if (f === G.player) logMsg(uName(u) + ' 불길에 ' + nf(fd) + '명 피해', u.c, u.r, f, 1);
      if (hurtUnit(u, fd, -1)) continue;
    }
    if (campOf(u) && !u.status && u.morale < 100) u.morale = Math.min(100, u.morale + WAR_K.campMorale);      // v0.35(43): 진 안에서 쉰다
    // 상태
    if (u.status) {
      if (u.stT <= 0) { if (f === G.player && !G.aiOnly) logMsg(uName(u) + ' ' + statusName(u.status) + '에서 벗어남', u.c, u.r, f, 1); u.status = null; }
      else {
        u.stT--;
        if (u.status === 'rumor') autoRetreat(u);
        if (UMAP[u.id]) {
          u.done = true; u.stSkip = G.turn;                         // 이 턴을 건너뛴다(화면이 '이번 턴 포함 N턴'을 셀 수 있게 적어 둔다)
          if (f === G.player && !G.aiOnly) logMsg(uName(u) + ' ' + statusName(u.status) + (u.status === 'rumor' ? ' — 명령을 듣지 않고 물러남' : ' — 움직이지 못함') + (u.stT > 0 ? ' (이번 턴 포함 ' + (u.stT + 1) * 10 + '일)' : ' (다음 턴에 풀림)'), u.c, u.r, f, 1);
          if (!G.aiOnly) ev({ t: 'stat', id: u.id, f: f, c: u.c, r: u.r, st: u.status, n: uName(u), left: u.stT });      // v0.35(41): 재생에서 그 몸짓과 한 줄로 보인다
        }
      }
    }
  }
}

/* v0.21 성의 내구: 맞지 않은 지 DUR_HEAL.wait 턴이 지나면 턴마다 최대 내구의 DUR_HEAL.pct % 씩 돌아온다(0.20 까지: 싸우는 중에도 턴마다 20).
   durHealAt(b, turn) = 그 턴으로 넘어갈 때 돌아올 양(화면에서는 turn = G.turn + 1 로 다음 턴의 것을 본다) */
function durHealAt(b, turn) {
  if (b.owner < 0 || b.dur >= b.maxDur) return 0;
  if (b.hitT !== undefined && turn - b.hitT < DUR_HEAL.wait) return 0;
  return Math.min(b.maxDur - b.dur, Math.max(1, Math.round(b.maxDur * DUR_HEAL.pct / 100)));
}
function durHeal(b) { var n = durHealAt(b, G.turn); if (n) b.dur += n; return n; }
function roundEnd() {
  var k, i;
  // 불: 번짐·소멸
  var keys = Object.keys(G.fires);
  var wx = (WX_K.on && keys.length) ? wxNow() : null, wet = !!(wx && (wx.rain || wx.snow)), gale = !!(wx && wx.str >= 3), blown = 0, bc = -1, br = -1;      // v0.32 날씨
  var dec = wx ? (gale ? (wet ? 1 : 0) : (wet ? WX_K.rainBurn : 1)) : 1;
  for (i = 0; i < keys.length; i++) {
    k = +keys[i];
    var c = k % W, r = (k - c) / W;
    var pf = PAT[k];
    if (pf) { var fc = G.bases[pf.b].plots[pf.i].fac; if (fc) { fc.hp -= 200; if (fc.hp <= 0) { G.bases[pf.b].plots[pf.i].fac = null; logMsg(G.bases[pf.b].n + '의 ' + FAC[fc.t].name + ' 소실', c, r, G.bases[pf.b].owner, 1); } } }
    if (WTR[k]) {                                                      // v0.45: 배의 불 — 곁의 배로 옮겨 붙고, 배가 떠났거나 가라앉았으면 꺼진다
      if (!UAT[k]) { delete G.fires[k]; continue; }
      if (G.fires[k] >= 2 && !wet) nbrs(c, r).forEach(function (n) { var nk2 = K(n[0], n[1]); if (WTR[nk2] && UAT[nk2] && !G.fires[nk2] && chance(NAVY_K.spread)) G.fires[nk2] = 2; });
    } else if (G.fires[k] >= 2 && !wet) {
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
  if (blown) logMsg(WIND_NAME[wx.dir] + (gale ? ' 강풍' : '') + '에 불이 ' + WIND_TO[wx.dir] + '쪽으로 번졌다 (' + blown + '칸)', bc, br, -1, 0);
  pastSweep();                                                        // 섬겼던 세력을 적어 둔다(v0.11)
  // 날짜
  G.turn++; G.xun++;
  if (G.xun > 2) { G.xun = 0; G.month++; if (G.month > 12) { G.month = 1; G.year++; } }
  if (WX_K.on && G.xun === 0 && G.month % 3 === 0) logMsg(SEASONS[seasonOf(G.month)] + '이 왔다' + (G.month === 12 ? ' — 눈길에 행군이 느려진다(이동력 ×' + WX_K.snowMp + ')' : (G.month === 3 ? ' — 눈이 녹아 행군이 풀린다' : '')), undefined, undefined, -1, 0);      // v0.32
  var newMonth = G.xun === 0, newQuarter = newMonth && (G.month === 1 || G.month === 4 || G.month === 7 || G.month === 10), newYear = newMonth && G.month === 1;
  dipTurn(); if (newMonth) dipMonth(); else if (G.dip) G.dip.offers = [];      // v0.14: 외교
  var pg = 0, pfood = 0;
  for (i = 0; i < G.bases.length; i++) {
    var b = G.bases[i];
    if (b.owner < 0 || b.kind !== 'city') continue;
    if (newMonth) { var gi = goldIncome(b); b.gold += gi; if (b.owner === G.player) pg += gi; if (b.order > 50 && !(GRAND_K.on && capOf(b.owner))) b.order--; }      // v0.50: 도읍이 있으면 저절로 내려가지 않는다
    if (newQuarter) { var fi = foodIncome(b); b.food += fi; if (b.owner === G.player) pfood += fi; }
    var need = upkeepOf(b);                                            // v0.50: 상평창
    if (b.food >= need) b.food -= need;
    else if (b.troops > 0) {
      b.food = 0; var loss = Math.round(b.troops * 0.05); b.troops -= loss; b.order = Math.max(0, b.order - 3);
      if (b.owner === G.player) logMsg(b.n + ' 병량이 바닥나 병사 ' + nf(loss) + '명 이탈', b.c, b.r, b.owner, 2);
    }
    durHeal(b);
  }
  for (i = 0; i < G.bases.length; i++) { var gb = G.bases[i]; if (gb.kind === 'gate' && gb.owner >= 0) durHeal(gb); }
  titleTick();                                                        // v0.39(59): 작위가 오르내린 것 · 조정이 사라진 것
  if (newMonth) {                                                     // v0.36: 보수(15) · 포로(39) · 자동 임명(50)
    payMonth(); meritMonth(); captiveMonth(); chrMonth();
    for (i = 0; i < G.factions.length; i++) if (G.factions[i].alive && (i !== G.player || G.aiOnly || G.factions[i].rankAuto !== 0)) rankAuto(i);
  }
  if (newMonth && pg) logMsg('금 수입 +' + nf(pg), undefined, undefined, G.player, 1);
  if (newQuarter && pfood) logMsg('병량 수확 +' + nf(pfood), undefined, undefined, G.player, 1);
  if (newQuarter) {
    for (i = 0; i < G.officers.length; i++) {
      var o = G.officers[i];
      if (o.st !== 'active' || o.f < 0 || isLord(o)) continue;
      var nat = loyNat(o);
      if (nat >= 100) o.loy = 100;                                       // 인연: 내려가지 않는다
      else if (o.loy > nat) { if (chance(30)) o.loy--; }                 // 포상으로 올린 몫은 천천히 빠진다
      else if (o.loy < nat) o.loy = Math.min(nat, o.loy + 2);            // 새로 온 무장은 분기마다 2씩 자리를 잡는다
      if (o.loy < 50 && o.unit === null && chance(8)) {
        logMsg(josa(o.n, '이가') + ' ' + facName(o.f) + ' 진영을 떠났다', G.bases[o.loc].c, G.bases[o.loc].r, o.f, 1);
        o.f = -1; o.st = 'free'; o.loc = cityOf(o.loc);
      }
    }
  }
  if (newYear) {
    for (i = 0; i < G.officers.length; i++) {
      var h = G.officers[i];
      if (h.st !== 'hidden' || h.y > G.year) continue;
      var lf = -1, dd = h.dad ? offByName(h.dad) : null;
      if (dd && dd.f >= 0 && (dd.st === 'active' || dd.st === 'travel') && G.factions[dd.f].alive) lf = dd.f;      // v0.23: 아버지가 섬기는 세력으로 간다
      if (lf < 0 && !h.j) continue;                                      // 따라갈 곳이 없다: 그 도시에서 탐색으로 찾는다
      if (lf < 0) for (var q = 0; q < G.factions.length; q++) if (G.factions[q].alive && facHouse(q) === houseName(h.j)) lf = q;      // v0.23: 이름이 아니라 집안으로 찾는다(군주가 바뀌어도 간다)
      if (lf >= 0) {
        var L = off(G.factions[lf].lord), lb = (L.unit === null) ? G.bases[L.loc] : nearestOwnBase(lf, UMAP[L.unit].c, UMAP[L.unit].r);
        if (lb && lb.owner === lf) {
          if (h.dad && h.bp === undefined && h.kid) h.bp = h.loc;        // (옛 저장의 아이: 숨어 있던 곳이 태어난 곳이다)
          h.st = 'active'; h.f = lf; h.loc = lb.id; h.loy = 95; h.j = null; if (bondOf(h)) h.loy = 100; logMsg(josa(h.n, '이가') + ' 장성하여 ' + facName(lf) + ' 진영에 가담', lb.c, lb.r, lf, 1);
          if (h.dad && lf === G.player && !G.aiOnly) ev({ t: 'grown', f: lf, c: lb.c, r: lb.r, id: h.id });      // v0.37(27): 내 세력의 아이가 장성했다 — 누를 때까지 멈추고 그 아이가 한마디 한다
          continue;
        }
      }
      h.j = null;
    }
  }
  if (newYear) birthTick();                                              // v0.23: 아이
  if (newYear) gpYear(); if (newQuarter) gpQuarter();                    // v0.50: 태학 · 도읍
  if (newMonth) lifeTick();                                              // v0.23: 수명
  if (newMonth && typeof histMonth === 'function') histMonth();          // v0.44(100): 역사의 갈림길(src/hist.js)
  isleTurn(newMonth);                                                    // v0.53: 이주(src/isle.js)
  trTurn(); if (newMonth) trMonth();                                     // v0.51: 이민족(src/tribes.js)
  if (newMonth) skyMonth();                                              // v0.50: 가뭄 · 홍수 · 메뚜기 · 역병 · 풍년(src/grand.js)
  if (newMonth) rlMonth();                                               // v0.49(101 c): 무장 사이의 일(src/rel.js)
}

/* 턴 진행을 잘게 쪼갠 실행기. 부를 때마다 한 단계 나아가고 {kind} 를 돌려준다(끝나면 null).
   kind: 'phase' 세력 차례 시작 · 'step' 그 세력의 한 행동 · 'round' 날짜가 넘어감 · 'start' 내 차례 시작.
   화면은 단계 사이사이에 EVQ(사건)를 읽어 보여 준다. endTurn() 은 이것을 끝까지 돌린 것과 같다. */
function turnStepper() {
  if (!G.aiOnly) { duelAsksLapse(); talkAsksLapse(); poachLapse(); }      // v0.16: 답하지 않은 일기토 신청 · v0.31: 설전 · 붙잡지 않은 무장
  var f = -1, st = null, stage = 0;
  var cps = (!G.aiOnly && G.corps && G.corps.length) ? G.corps.slice() : [], ci = 0, cur = null;      // 군단(v0.10): 내 차례의 끝에, 다른 세력보다 먼저
  if (cps.length) stage = -1;
  var aims = G.aiOnly ? [] : G.units.filter(function (u) { return u.f === G.player && u.aim && !u.corps; }).map(function (u) { return u.id; }), ai0 = 0;      // v0.18: 공격 명령을 받은 내 부대 — 행군 다음, 군단보다 먼저
  return function () {
    if (G.over) { JOT = null; return null; }
    while (ai0 < aims.length) { var au = UMAP[aims[ai0++]]; if (au && au.aim && !au.corps) { aimStep(au); if (G.over) { JOT = null; return null; } return { kind: 'aim', f: G.player, id: au.id }; } }
    if (stage === -1) {
      if (st) { if (st()) return { kind: 'step', f: G.player, corps: cur.id }; st = null; corpsEnd(cur); if (G.over) return null; }
      while (ci < cps.length) {
        cur = cps[ci++];
        if (!corpsStart(cur)) continue;
        st = corpsStepper(cur);
        return { kind: 'corps', f: G.player, corps: cur.id };
      }
      stage = 0;
    }
    if (stage === 0) {
      if (st) { if (st()) return { kind: 'step', f: f }; st = null; if (G.over) return null; }
      for (f = f + 1; f < G.factions.length; f++) {
        if ((f === G.player && !G.aiOnly) || !G.factions[f].alive) continue;
        phaseStart(f); st = aiPhaseStepper(f);
        return { kind: 'phase', f: f };
      }
      stage = 1; roundEnd();
      return { kind: 'round' };
    }
    if (stage === 1) { stage = 2; if (!G.aiOnly) phaseStart(G.player); checkVictory(); return { kind: 'start' }; }
    return null;
  };
}
function marchList(f) {
  return facUnits(f).filter(function (u) { return UMAP[u.id] && !u.done && u.dest >= 0 && !u.aim; })      /* v0.18: 공격 명령을 받은 부대는 제 차례(aimStep)에 움직인다 */.sort(function (a, b) { return a.id - b.id; });
}
function endTurn() {
  if (G.over) return;
  REPORT = []; EVQ = [];
  if (!G.aiOnly) marchList(G.player).forEach(function (u) { if (UMAP[u.id]) unitMarch(u); });
  var next = turnStepper();
  while (next()) { EVQ.length = 0; }
}

/* ---------- 거점·세력 ---------- */
function nearestOwnBase(f, c, r, exceptId) {
  var best = null, bd = 1e9;
  for (var i = 0; i < G.bases.length; i++) { var b = G.bases[i]; if (b.owner !== f || b.id === exceptId) continue; var d = hdist(c, r, b.c, b.r) + (b.kind === 'gate' ? 3 : 0); if (d < bd) { bd = d; best = b; } }
  return best;
}
function nearestCity(c, r) {
  var best = null, bd = 1e9;
  for (var i = 0; i < G.bases.length; i++) { var b = G.bases[i]; if (b.kind !== 'city') continue; var d = hdist(c, r, b.c, b.r); if (d < bd) { bd = d; best = b; } }
  return best;
}
function checkFaction(f, byF, bid) {                  // v0.28: byF = 무너뜨린 세력(없으면 -1 — 뒤를 이을 사람이 없어 사라짐), bid = 마지막 거점
  if (f < 0) return;
  var F = G.factions[f];
  if (!F.alive) return;
  if (facBases(f).length > 0) return;
  F.alive = false; worksClear(f);                                    // v0.41(78): 진 · 망루도 그 자리에서 사라진다
  itemsFall(f, byF, bid);                                            // v0.31: 보물고
  var us = facUnits(f), i, nFree = 0, nCap = 0, nCapBy = 0;
  for (i = 0; i < us.length; i++) {
    var u = us[i], nc = nearestCity(u.c, u.r);
    for (var j = 0; j < u.off.length; j++) { var o = off(u.off[j]); o.unit = null; o.f = -1; o.st = 'free'; o.loc = nc.id; nFree++; }
    removeUnit(u);
  }
  for (i = 0; i < G.officers.length; i++) {
    var p = G.officers[i];
    if (p.f === f && (p.st === 'active' || p.st === 'travel')) { p.f = -1; p.st = 'free'; p.unit = null; p.loc = cityOf(p.loc); nFree++; }
    else if (p.f === f && p.st === 'captive') { p.f = -1; nCap++; if (byF !== undefined && byF >= 0 && p.capF === byF) nCapBy++; }
    if (p.st === 'captive' && p.capF === f) { releaseCaptive(p); }
  }
  logMsg(F.name + ' 세력이 멸망했다', undefined, undefined, f, 3);
  chrEv('dead', f, byF === undefined ? -1 : byF, G.factions[f].name);
  ev({ t: 'fallen', f: f, by: byF === undefined ? -1 : byF, b: bid === undefined ? -1 : bid, free: nFree, cap: nCap, capBy: nCapBy });      // free = 재야로 흩어진 무장 · cap = 사로잡힌 채 주인을 잃은 무장(그 가운데 capBy 명은 무너뜨린 세력이 잡고 있다)
  checkVictory();
}
function checkVictory() {
  if (G.over) return;
  if (!G.factions[G.player].alive && !G.aiOnly) { G.over = 'lose'; return; }
  var alive = G.factions.filter(function (x) { return x.alive; });
  if (alive.length === 1 && alive[0].id === G.player) { G.over = 'win'; return; }
  var cities = G.bases.filter(function (b) { return b.kind === 'city'; });
  if (!G.aiOnly && cities.every(function (b) { return b.owner === G.player; })) G.over = 'win';
}

function cityOf(baseId) { var b = G.bases[baseId]; return b.kind === 'city' ? baseId : nearestCity(b.c, b.r).id; }
function nearestOwnCity(f, c, r) {
  var best = null, bd = 1e9;
  for (var i = 0; i < G.bases.length; i++) { var b = G.bases[i]; if (b.owner !== f || b.kind !== 'city') continue; var d = hdist(c, r, b.c, b.r); if (d < bd) { bd = d; best = b; } }
  return best;
}
function releaseCaptive(o) {
  var hb = G.bases[o.loc];
  var idx = hb.captives.indexOf(o.id);
  if (idx >= 0) hb.captives.splice(idx, 1);
  o.capF = -1;
  if (o.f >= 0 && G.factions[o.f].alive) {
    var nb = nearestOwnBase(o.f, hb.c, hb.r);
    if (nb) { o.st = 'active'; o.loc = nb.id; o.acted = true; o.unit = null; return; }
  }
  o.f = -1; o.st = 'free';
  if (hb.kind !== 'city') o.loc = nearestCity(hb.c, hb.r).id;
}
/* v0.28.1: 0.28 의 '옛 부하의 복귀'(포로로 잡혀 적의 등용에 응해 넘어간 무장을 다시 사로잡으면 곧바로 돌아온다)를 뺐다.
   (12-02 10:25) "… 적에게 등용된 옛 부하는 적의 장수라고 봐야 하니까" — 넘어간 사람은 그 세력의 무장이고, 사로잡으면 보통의 포로다.
   등용에 응하지 않은 포로는 그 성을 되찾으면 구출되고(captureBase), 풀려나면 가까운 제 거점으로 돌아간다(releaseCaptive). */
function captureOfficer(o, byF, holdBase) {
  itemsSeize(o, byF);                                                // v0.31: 가진 보물은 잡은 세력이 거둔다
  o.unit = null; o.st = 'captive'; o.capF = byF; o.loc = holdBase.id; o.acted = true; o.capT = G.turn;      // capT(v0.36): 갇힌 때
  holdBase.captives.push(o.id);
  return 'cap';
}
function fleeOfficer(o, c, r, exceptBase) {
  var nb = nearestOwnBase(o.f, c, r, exceptBase);
  o.unit = null;
  if (nb) { o.st = 'active'; o.loc = nb.id; o.acted = true; }
  else { o.st = 'free'; o.f = -1; var nc = nearestCity(c, r); o.loc = nc.id; }
}

function addUnit(u) { G.units.push(u); UMAP[u.id] = u; UAT[K(u.c, u.r)] = u; }
function removeUnit(u) {
  var i = G.units.indexOf(u);
  if (i >= 0) G.units.splice(i, 1);
  delete UMAP[u.id];
  if (UAT[K(u.c, u.r)] === u) delete UAT[K(u.c, u.r)];
}
function placeUnit(u, c, r) {
  if (UAT[K(u.c, u.r)] === u) delete UAT[K(u.c, u.r)];
  u.c = c; u.r = r; UAT[K(c, r)] = u;
  if (ISLE_K.on && u.f === G.player && !G.aiOnly) isleStep(u);          // v0.53
}
/* v0.46: 무너진 부대 — 누구의, 얼마나 큰, 누가 무너뜨렸는가(곁에 붙은 이긴 쪽의 부대 가운데 가장 큰 것) */
function deadNote(u, byF) {
  var k = null, i, v, R = 3;
  if (byF >= 0) for (i = 0; i < G.units.length; i++) { v = G.units[i]; if (v.f !== byF || v.type === 'trans' || hdist(v.c, v.r, u.c, u.r) > R) continue; if (!k || hdist(v.c, v.r, u.c, u.r) < hdist(k.c, k.r, u.c, u.r) || (hdist(v.c, v.r, u.c, u.r) === hdist(k.c, k.r, u.c, u.r) && v.troops > k.troops)) k = v; }
  return { f: u.f, n: uLeader(u).n, o: u.off[0], max: u.max, trans: u.type === 'trans', wet: afloat(u), burn: !!G.fires[K(u.c, u.r)] && !k, by: byF === undefined || byF === null ? -1 : byF, ko: k ? k.off[0] : -1, kn: k ? k.off.length : 0, kt: k ? k.type : '', kw: k ? afloat(k) : false };
}
function destroyUnit(u, byF) {
  var hold = byF >= 0 ? (nearestOwnCity(byF, u.c, u.r) || nearestOwnBase(byF, u.c, u.r)) : null;
  var capP = 25;
  for (var i = 0; i < u.off.length; i++) {
    var o = off(u.off[i]);
    if (hold && !isLord(o) && !itemHas(o, 'h') && chance(capP * (u._capMul || 1))) {      // v0.31: 명마를 가진 사람은 사로잡히지 않는다
      if (captureOfficer(o, byF, hold) === 'cap') logMsg(o.n + ' 사로잡힘 (' + facName(byF) + ')', u.c, u.r, o.f, (u.f === G.player || byF === G.player) ? 2 : 0);
    } else fleeOfficer(o, u.c, u.r);
  }
  logMsg(facName(u.f) + '의 ' + uName(u) + ' 궤멸', u.c, u.r, u.f, (u.f === G.player || byF === G.player) ? 2 : 0);
  ev({ t: 'dead', c: u.c, r: u.r });
  if (DEADQ.length < 24) DEADQ.push(deadNote(u, byF));
  var f = u.f;
  removeUnit(u);
  checkFaction(f, byF, -1);
}
/* 병력 피해. 궤멸하면 true */
function hurtUnit(u, dmg, byF, byUnit) {
  u.troops -= dmg;
  if (u.troops <= 0) {
    u.troops = 0;
    u._capMul = (byUnit && uHas(byUnit, '생포')) ? 2 : 1;
    if (byUnit) { addMerit(byUnit, 150); rlUnit(byUnit, REL_K.win); }      // v0.49: 함께 이긴 사이
    destroyUnit(u, byF);
    return true;
  }
  return false;
}
function addMerit(u, v) { for (var i = 0; i < u.off.length; i++) off(u.off[i]).merit += v; }

/* v0.18.1: 짐을 내리면 돌아가기로 한 수송대(u.back)가 돌아갈 거점 — 떠나온 거점(u.home)이 아직 제 것이고, 지금 들어가는 곳(b)이 아닐 때. 아니면 null(머문다) */
function transHome(u, b) { if (!u || u.type !== 'trans' || !u.back) return null; var hb = G.bases[u.home]; return (hb && hb.owner === u.f && (!b || hb.id !== b.id)) ? hb : null; }
function transSetBack(u, on) { if (!u || u.type !== 'trans') return false; if (on) u.back = true; else delete u.back; return true; }
/* v0.21 수송을 마친 뒤 머물지 · 돌아갈지 — 출발할 때가 아니라 '수송이 끝났을 때' 묻는다.
   G.tdone = [{ k: 'trans', b(들어간 거점), home(떠나온 거점), offs(호송 무장들), turn }] — 내 수송대(직할)가 걸어서 우리 거점에 들어갔을 때 쌓인다(떠나온 거점이 다른 우리 거점일 때만).
   화면이 맨 앞의 것부터 묻고 cmdTransAsk(돌아가는가)로 답한다. 답하지 않은 채 두 턴이 지난 것은 버린다(머문 것으로 본다). */
function transAskPush(u, b) {
  if (G.aiOnly || u.f !== G.player || u.type !== 'trans' || u.corps || u.back) return false;
  var hb = G.bases[u.home]; if (!hb || hb.owner !== u.f || hb.id === b.id) return false;
  G.tdone = (G.tdone || []).filter(function (a) { return G.turn - a.turn < 2; });
  G.tdone.push({ k: 'trans', b: b.id, home: hb.id, offs: u.off.slice(), turn: G.turn });
  return true;
}
function transAskInfo(a) {                                   // 아직 물을 수 있는가 → { b, home, os(그 거점에 머물러 있는 호송 무장), turns } 또는 null
  if (!a || a.k !== 'trans') return null;
  var b = G.bases[a.b], hb = G.bases[a.home];
  if (!b || !hb || b.owner !== G.player || hb.owner !== G.player) return null;
  var os = a.offs.map(off).filter(function (o) { return o && o.f === G.player && o.st === 'active' && o.unit === null && o.loc === b.id; });
  return os.length ? { b: b, home: hb, os: os, turns: travelTurns(b, hb) } : null;
}
function cmdTransAsk(back) {
  var a = G.tdone && G.tdone.shift(), v = transAskInfo(a);
  if (!v) return ERR('물을 것이 없습니다');
  if (!back) return { ok: true, stay: v.b.id, n: v.os.length };
  v.os.forEach(function (o) { o.st = 'travel'; o.dest = v.home.id; o.eta = v.turns; o.acted = true; });
  return { ok: true, back: { to: v.home.id, turns: v.turns }, n: v.os.length };
}
/* 수송의 어림: 거점 b 에서 무장 offId 가 이끄는 수송대가 칸 gk 까지 → { spot: 나갈 칸, turns, goal } 또는 null(길이 없다).
   best = 나갈 수 있는 칸을 모두 견줘 가장 빨리 닿는 쪽(아니면 곧은 거리로 가까운 쪽 하나만 본다 — 목록에 날수를 적을 때) */
function transPlan(b, offId, gk, best, as) {      // as(v0.41) = { type, off } — 수송대가 아니라 그 부대로 나갈 때의 어림(출진 창)
  var gc = gk % W, gr = (gk - gc) / W, sp = best ? deploySpots(b) : [deploySpot(b, { c: gc, r: gr })], out = null;
  for (var i = 0; i < sp.length; i++) {
    if (!sp[i]) continue;
    var fu = { c: sp[i][0], r: sp[i][1], f: b.owner, type: as ? as.type : 'trans', off: as ? as.off : [offId], done: false, mp: 0 }; fu.mp = uMaxMp(fu);
    var here = K(sp[i][0], sp[i][1]) === gk, path = here ? [] : marchPath(fu, gk);
    if (!path) continue;
    var t = here ? 0 : marchTurns(fu, path), nb0 = here ? null : pathNear(b.owner, path), sc = t * 1000 + path.length + (nb0 ? 100000 : 0);      // v0.29: 남의 성 둘레를 지나지 않는 쪽이 먼저
    if (!out || sc < out.sc) out = { spot: sp[i], turns: t, goal: gk, sc: sc, near: nb0 ? nb0.id : -1 };
  }
  return out;
}
/* viaMove = 걸어서 아군 거점에 들어간 것(unitMove). 그때만 돌아가는 수송대의 무장이 길을 떠난다 → { to: 거점, turns } (빈 거점을 차지한 때는 머문다) */
function enterBase(u, b, viaMove) {
  var nt = b.troops + u.troops;
  b.morale = nt > 0 ? Math.round((b.troops * b.morale + u.troops * u.morale) / nt) : u.morale;
  b.troops = nt; b.food += u.food; b.gold += u.gold;
  var wp = UNIT_TYPES[u.type].weapon;
  if (wp === 'ram') b.w.ram += 1; else if (wp) b.w[wp] += u.troops;
  if (u.ship && u.ship !== 's1') b.w[u.ship] = shipN(b, u.ship) + 1;      // v0.45: 배도 돌려놓는다
  if (u.cargo) for (var k in u.cargo) b.w[k] += u.cargo[k];
  var hb = viaMove ? transHome(u, b) : null, bt = hb ? travelTurns(b, hb) : 0;
  for (var i = 0; i < u.off.length; i++) { var o = off(u.off[i]); o.unit = null; o.loc = b.id; o.acted = true; if (hb) { o.st = 'travel'; o.dest = hb.id; o.eta = bt; } }
  removeUnit(u);
  return hb ? { to: hb.id, turns: bt } : null;
}
/* v0.22: 함락하면 시설의 일부가 부서진다 — 전부는 아니다.
   다 지은 시설 n 곳 가운데 round(n × SACK.rate) 곳(적어도 SACK.min 곳)이 사라져 빈 부지가 된다. 다만 SACK.keep 곳은 반드시 남는다(n 이 keep 이하면 하나도 부서지지 않는다).
   어느 것인지는 그 턴 · 그 거점 · 그 부지로 정해지는 주사위(omenRoll)의 작은 차례 — 판의 난수(rnd)는 쓰지 않는다. 돌려주는 값: 부서진 시설의 종류들 */
var SACK = { rate: 0.3, min: 1, keep: 2 };
function sackCount(n) { return Math.max(0, Math.min(Math.max(SACK.min, Math.round(n * SACK.rate)), n - SACK.keep)); }
function sackBase(b) {
  var done = [], lost = [], i;
  for (i = 0; i < b.plots.length; i++) { var f = b.plots[i].fac; if (f && f.done) done.push([omenRoll('sack|' + b.id + '|' + i), i]); }
  var k = sackCount(done.length);
  done.sort(function (x, y) { return x[0] - y[0] || x[1] - y[1]; });
  for (i = 0; i < k; i++) { var pi = done[i][1]; lost.push(b.plots[pi].fac.t); b.plots[pi].fac = null; }
  return lost;
}
function sackText(lost) {                                    // '시장 2 · 농장'
  var n = {}, out = [];
  lost.forEach(function (t) { n[t] = (n[t] || 0) + 1; });
  FAC_ORDER.forEach(function (t) { if (n[t]) out.push(FAC[t].name + (n[t] > 1 ? ' ' + n[t] : '')); });
  return out.join(' · ');
}
function captureBase(b, u) {
  var old = b.owner, i, lost = [];
  for (i = 0; i < b.plots.length; i++) { var uf = b.plots[i].fac; if (uf && !uf.done) { freeBuilders(uf, true); b.plots[i].fac = null; } }   // 짓다 만 시설은 버려진다
  if (old >= 0) {
    var os = baseOfficers(b), otherBases = facBases(old).length > 1;
    for (i = 0; i < os.length; i++) {
      var o = os[i];
      if (isLord(o)) { if (otherBases) fleeOfficer(o, b.c, b.r, b.id); else captureOfficer(o, u.f, b); }
      else if ((chance(uHas(u, '생포') ? 60 : 40) && !itemHas(o, 'h')) || !otherBases) { captureOfficer(o, u.f, b); }      // v0.31: 명마(달아날 제 거점이 있을 때)
      else fleeOfficer(o, b.c, b.r, b.id);
    }
    for (i = 0; i < G.officers.length; i++) { var t = G.officers[i]; if (t.st === 'travel' && t.f === old && t.loc === b.id) t.loc = (nearestOwnBase(old, b.c, b.r, b.id) || b).id; }
    var held = b.captives.slice();
    for (i = 0; i < held.length; i++) {
      var cp = off(held[i]);
      if (cp.capF !== old) continue;
      if (cp.f === u.f) { b.captives.splice(b.captives.indexOf(cp.id), 1); cp.st = 'active'; cp.capF = -1; cp.loc = b.id; cp.acted = true; logMsg(cp.n + ' 구출', b.c, b.r, u.f, 1); }
      else releaseCaptive(cp);
    }
  }
  logMsg(old >= 0 ? josa(facName(u.f) + '군', '이가') + ' ' + josa(b.n, '을를') + (b.kind === 'gate' ? ' 점령' : ' 함락') + ' (' + facName(old) + '군의 땅)' : josa(facName(u.f) + '군', '이가') + ' 주인 없는 ' + josa(b.n, '을를') + ' 차지', b.c, b.r, old >= 0 ? old : u.f, old === G.player || u.f === G.player ? 3 : 2);
  if (old >= 0) {                                              // v0.22: 싸움에 시설의 일부가 부서진다
    lost = sackBase(b);
    if (lost.length) logMsg(b.n + '의 시설 ' + lost.length + '곳이 싸움에 부서졌다 (' + sackText(lost) + ')', b.c, b.r, old, old === G.player || u.f === G.player ? 2 : 0);
  }
  if (b.kind === 'city' && old >= 0) chrEv('fall', b.id, u.f, old);
  ev({ t: 'fall', b: b.id, by: u.f, old: old, lost: lost.length, ut: u.type, uo: u.off[0] }); if (old >= 0) rlUnit(u, REL_K.take); gpFall(b, old);      // v0.49 · v0.50
  b.owner = u.f; b.troops = 0;
  if (b.corps || u.corps) b.corps = (u.f === G.player && !G.aiOnly && u.corps && corpsById(u.corps)) ? u.corps : 0;      // 군단의 부대가 차지한 거점은 그 군단에 든다
  b.dur = Math.max(b.dur, Math.round(b.maxDur * 0.3));
  if (b.kind === 'city') b.order = Math.max(20, b.order - 25);
  addMerit(u, 300);
  enterBase(u, b);
  checkFaction(old, u.f, b.id);
  checkVictory();
  return lost;
}

/* ---------- 군단(v0.10) ----------
   플레이어가 제 거점을 묶어 군단장에게 맡긴다. 맡긴 거점과 거기서 나간 부대는 군단장이 방침대로 움직인다(ai.js 의 corpsStepper).
     G.corps = [{ id, n(번호: 제n군단), lead(군단장 무장 id, 비면 -1), dir, target(거점 id, 없으면 -1), ap, t0(만든 턴), note(지난 차례의 보고) }]
     거점 b.corps · 부대 u.corps = 군단 id (직할이면 0 이거나 없다)
   방침 dir: 'dev' 내정 · 'arm' 군비 · 'atk' 공격(target = 칠 거점) · 'sup' 지원(target = 병력·물자를 보낼 내 거점)
   군단은 제 행동력(ap)을 따로 가진다. 직할의 행동력은 직할 도시만 센다(apRegen). AI 세력에는 군단이 없다. */
function corpsAll() { return G.corps || (G.corps = []); }
function corpsById(id) { var cs = G.corps || [], i; if (!id) return null; for (i = 0; i < cs.length; i++) if (cs[i].id === id) return cs[i]; return null; }
function corpsName(cp) { return '제' + cp.n + '군단'; }
function corpsBases(cp) { return G.bases.filter(function (b) { return b.owner === G.player && b.corps === cp.id; }); }
function corpsCities(cp) { return G.bases.filter(function (b) { return b.owner === G.player && b.corps === cp.id && b.kind === 'city'; }); }
function corpsUnits(cp) { return G.units.filter(function (u) { return u.f === G.player && u.corps === cp.id; }); }
function baseCorps(b) { return (b && b.owner === G.player && b.corps) ? corpsById(b.corps) : null; }       // 그 거점을 맡은 군단(직할이면 null)
function unitCorps(u) { return (u && u.f === G.player && u.corps) ? corpsById(u.corps) : null; }
function directBases(f) { return G.bases.filter(function (b) { return b.owner === f && !(f === G.player && b.corps && corpsById(b.corps)); }); }
function directUnits(f) { return G.units.filter(function (u) { return u.f === f && !(f === G.player && u.corps && corpsById(u.corps)); }); }
function corpsTroops(cp) { var t = 0; corpsBases(cp).forEach(function (b) { t += b.troops; }); corpsUnits(cp).forEach(function (u) { t += u.troops; }); return t; }
function corpsOfficers(cp) {
  return G.officers.filter(function (o) {
    if (o.f !== G.player) return false;
    if (o.unit !== null && o.unit !== undefined) { var u = UMAP[o.unit]; return !!u && u.corps === cp.id; }
    return o.st === 'active' && !!G.bases[o.loc] && G.bases[o.loc].owner === G.player && G.bases[o.loc].corps === cp.id;
  });
}
/* 군단장이 될 수 있는가: 군주가 아니고, 그 군단의 거점에 있거나 그 군단의 부대에 있다 */
function corpsLeadOk(cp, o) {
  if (!o || o.f !== G.player || isLord(o)) return false;
  if (o.unit !== null && o.unit !== undefined) { var u = UMAP[o.unit]; return !!u && u.corps === cp.id; }
  return o.st === 'active' && !!G.bases[o.loc] && G.bases[o.loc].owner === G.player && G.bases[o.loc].corps === cp.id;
}
function corpsLead(cp) { var o = (cp.lead !== undefined && cp.lead >= 0) ? off(cp.lead) : null; return corpsLeadOk(cp, o) ? o : null; }
function corpsLeadScore(o) { return o.ldr + o.int * 0.6 + o.cha * 0.6 + o.war * 0.3; }
function corpsLeadCands(cp) { return G.officers.filter(function (o) { return corpsLeadOk(cp, o); }).sort(function (a, b) { return corpsLeadScore(b) - corpsLeadScore(a) || a.id - b.id; }); }
function corpsLeadAp(L) { return L ? Math.floor(L.cha / 5) + Math.floor(Math.max(0, L.int - CORPS_LEAD.intFrom) / CORPS_LEAD.intDiv) : 0; }      // v0.30: 매력 ÷ 5 + (지력 − 60) ÷ 5
function corpsLeadMor(L) { return L ? clamp(Math.floor((L.ldr - CORPS_LEAD.ldrFrom) / CORPS_LEAD.ldrDiv), 0, CORPS_LEAD.morMax) : 0; }            // v0.30: 군단이 내는 부대의 기력 +(통솔 − 70) ÷ 5, 6 까지
function corpsRegen(cp) { var L = corpsLead(cp); return Math.min(CORPS_AP.max, CORPS_AP.base + CORPS_AP.city * corpsCities(cp).length + corpsLeadAp(L)); }
/* 방침을 말로: "공격 → 여남" */
function corpsDirText(cp) {
  var T = (cp.target !== undefined && cp.target >= 0) ? G.bases[cp.target] : null;
  return CORPS_DIR[cp.dir] + ((cp.dir === 'atk' || cp.dir === 'sup') && T ? ' → ' + T.n : '');
}
/* v0.18 출격: 군단이 성 밖으로 부대를 내어 싸워도 되는가. 공격 방침은 늘 · 내정 방침은 나가지 않는다 · 군비 · 지원은 cp.hold(출격 금지)를 따른다 */
function corpsSortie(cp) { return !!cp && (cp.dir === 'atk' || (cp.dir !== 'dev' && !cp.hold)); }
function corpsHolds(u) { var cp = (u && u.f === G.player && u.corps) ? corpsById(u.corps) : null; return !!cp && !corpsSortie(cp); }      // 이 부대의 군단은 싸우러 나가지 않는가
function corpsRecall(cp) {                                 // 나가 있는 싸움 부대를 불러들인다(수송대는 가던 길을 간다)
  if (corpsSortie(cp)) return 0;
  var n = 0;
  corpsUnits(cp).forEach(function (u) { if (u.type !== 'trans' && u.ai && (u.ai.mode === 'defend' || u.ai.mode === 'attack')) { u.ai = { mode: 'return', home: u.home }; n++; } });
  return n;
}
function corpsSetHold(cp, on) { if (!cp) return ERR('없는 군단'); cp.hold = !!on; return { ok: true, back: corpsRecall(cp) }; }
function corpsDirOk(cp, dir, target) {
  if (!CORPS_DIR[dir]) return '없는 방침';
  if (dir === 'atk') { var T = G.bases[target]; if (!T || T.owner === G.player) return '칠 거점을 고르세요'; }
  if (dir === 'sup') { var D = G.bases[target]; if (!D || D.owner !== G.player) return '보낼 거점을 고르세요'; if (D.corps === cp.id) return '같은 군단의 거점에는 보낼 수 없습니다'; }
  return '';
}
function corpsSetDir(cp, dir, target) {
  var why = corpsDirOk(cp, dir, target); if (why) return ERR(why);
  cp.dir = dir; cp.target = (dir === 'atk' || dir === 'sup') ? target : -1;
  corpsUnits(cp).forEach(function (u) {                              // 이미 나가 있는 부대도 새 방침을 따른다(수송대는 가던 길을 간다)
    if (u.type === 'trans') return;
    if (dir === 'atk') u.ai = { mode: 'attack', target: cp.target, home: u.home };
    else if (u.ai && u.ai.mode === 'attack') u.ai = { mode: 'return', home: u.home };
  });
  corpsRecall(cp);                                                   // v0.18: 나가 싸우지 않는 방침이면 막으러 나간 부대도 불러들인다
  return { ok: true };
}
function corpsSetLead(cp, id) {
  var o = off(id); if (!corpsLeadOk(cp, o)) return ERR('그 군단의 거점이나 부대에 있는 무장만 군단장이 될 수 있습니다(군주 제외)');
  cp.lead = o.id; return { ok: true };
}
/* 새 군단: 직할 거점들을 묶는다. 군단장을 주지 않으면 가장 알맞은 사람이 맡는다. 방침을 주지 않으면 군비 */
function corpsCreate(baseIds, leadId, dir, target) {
  if (G.aiOnly) return ERR('AI 대전에는 군단이 없습니다');
  var cs = corpsAll(), i, bs = [];
  if (cs.length >= CORPS_MAX) return ERR('군단은 ' + CORPS_MAX + '개까지 둘 수 있습니다');
  if (!baseIds || !baseIds.length) return ERR('맡길 거점을 고르세요');
  for (i = 0; i < baseIds.length; i++) { var b = G.bases[baseIds[i]]; if (!b || b.owner !== G.player) return ERR('내 거점만 맡길 수 있습니다'); if (baseCorps(b)) return ERR(b.n + '은(는) 이미 군단에 맡겼습니다'); bs.push(b); }
  var n = 1, used = {}; cs.forEach(function (c) { used[c.n] = 1; }); while (used[n]) n++;
  G.nextCorps = (G.nextCorps || 1);
  var cp = { id: G.nextCorps++, n: n, lead: -1, dir: 'arm', target: -1, ap: 0, t0: G.turn, note: null };
  cs.push(cp); cs.sort(function (x, y) { return x.n - y.n; });
  bs.forEach(function (b2) { b2.corps = cp.id; });
  var c2 = corpsLeadCands(cp);
  if (!c2.length) { corpsDisband(cp); return ERR('군단장을 맡을 무장이 없습니다 — 군주 말고 무장이 있는 거점을 넣으세요'); }
  cp.lead = (leadId !== undefined && leadId >= 0 && corpsLeadOk(cp, off(leadId))) ? leadId : c2[0].id;
  if (dir && dir !== 'arm') { var r = corpsSetDir(cp, dir, target); if (!r.ok) { corpsDisband(cp); return r; } }
  return { ok: true, corps: cp };
}
/* 거점을 군단에 넣는다(직할이든 다른 군단의 것이든) */
function corpsAssign(cp, baseId) {
  var b = G.bases[baseId];
  if (!b || b.owner !== G.player) return ERR('내 거점만 맡길 수 있습니다');
  if (b.corps === cp.id) return ERR('이미 이 군단의 거점입니다');
  var old = baseCorps(b);
  b.corps = cp.id;
  if (cp.dir === 'sup' && cp.target === b.id) { cp.dir = 'arm'; cp.target = -1; }      // 보내던 곳이 제 거점이 되었다
  if (old) corpsFix();
  return { ok: true };
}
/* 거점을 직할로 되돌린다. 거점이 남지 않은 군단은 해산된다 */
function corpsRelease(baseId) {
  var b = G.bases[baseId], cp = baseCorps(b);
  if (!cp) return ERR('직할 거점입니다');
  b.corps = 0;
  corpsFix();
  return { ok: true, gone: !corpsById(cp.id) };
}
function corpsTakeUnit(u) { if (!unitCorps(u)) return ERR('직할 부대입니다'); u.corps = 0; u.ai = null; return { ok: true }; }      // 부대를 직할로
function corpsDisband(cp) {
  G.bases.forEach(function (b) { if (b.corps === cp.id) b.corps = 0; });
  G.units.forEach(function (u) { if (u.corps === cp.id) { u.corps = 0; if (u.f === G.player) u.ai = null; } });
  var cs = corpsAll(), i = cs.indexOf(cp); if (i >= 0) cs.splice(i, 1);
  return { ok: true };
}
/* 뒤처리: 잃은 거점의 표시 지우기 · 거점이 없는 군단 해산 · 빈 군단장 자리 채우기 · 이룬(또는 어긋난) 방침 돌리기. 바뀐 것은 기록에 남긴다 */
function corpsFix() {
  if (!G.corps || !G.corps.length) return;
  var i, cs = G.corps.slice();
  G.bases.forEach(function (b) { if (b.corps && (b.owner !== G.player || !corpsById(b.corps))) b.corps = 0; });
  for (i = 0; i < cs.length; i++) {
    var cp = cs[i], bs = corpsBases(cp), nm = corpsName(cp), cap = bs[0];
    if (!bs.length) {
      var us = corpsUnits(cp);
      corpsDisband(cp);
      logMsg(nm + ' 해산 — 맡은 거점이 없습니다' + (us.length ? ' (부대 ' + us.length + '개는 직할로)' : ''), us.length ? us[0].c : undefined, us.length ? us[0].r : undefined, G.player, 2);
      continue;
    }
    if (!corpsLead(cp)) {
      var had = cp.lead !== undefined && cp.lead >= 0 ? off(cp.lead) : null, c2 = corpsLeadCands(cp);
      cp.lead = c2.length ? c2[0].id : -1;
      if (c2.length) logMsg(nm + ' — ' + (had ? josa(had.n, '이가') + ' 자리를 비워 ' : '') + josa(c2[0].n, '이가') + ' 군단장을 맡았다', cap.c, cap.r, G.player, 1);
      else if (had) logMsg(nm + ' — 군단장 자리가 비었습니다(맡을 무장이 없습니다)', cap.c, cap.r, G.player, 2);
    }
    var T = (cp.target !== undefined && cp.target >= 0) ? G.bases[cp.target] : null;
    if (cp.dir === 'atk' && (!T || T.owner === G.player)) {
      if (T) { logMsg(nm + ' — ' + josa(T.n, '을를') + ' 손에 넣어 방침을 군비로 돌렸다', T.c, T.r, G.player, 2); ev({ t: 'news', f: G.player, c: T.c, r: T.r, text: '<b>' + nm + '</b> — ' + josa(T.n, '을를') + ' 손에 넣었습니다. 방침을 <b>군비</b>로 돌립니다' }); }
      corpsSetDir(cp, 'arm', -1);
    } else if (cp.dir === 'sup' && (!T || T.owner !== G.player || T.corps === cp.id)) {
      logMsg(nm + ' — 보낼 거점이 없어져 방침을 군비로 돌렸다', cap.c, cap.r, G.player, 2);
      corpsSetDir(cp, 'arm', -1);
    }
  }
  G.units.forEach(function (u) { if (u.corps && (u.f !== G.player || !corpsById(u.corps))) { u.corps = 0; if (u.f === G.player) u.ai = null; } });
}
/* 군단의 차례: 시작(행동력을 채우고 한 일을 적을 준비) → ai.js 의 corpsStepper → 끝(한 일을 한 줄로 기록) */
var JOT = null;                                                   // 군단의 차례를 돌리는 동안만 배열: 그 군단이 한 일
function jot(k, b, n, x) { if (JOT) JOT.push({ k: k, b: b ? b.id : -1, n: n || 0, x: x }); }
function corpsStart(cp) {
  corpsFix();
  if (!corpsById(cp.id)) return false;
  cp.ap = Math.min(CORPS_AP.cap, (cp.ap || 0) + corpsRegen(cp));
  JOT = [];
  return true;
}
function corpsNoteText(J) {
  var d = { draft: 0, patrol: 0, train: 0, search: 0, reward: 0, trade: 0, fights: 0, sieges: 0 }, prod = {}, built = [], merged = [], upped = [], joined = [], out = [], sent = 0, sentN = 0, sup = 0, supN = 0, moved = 0, shyAt = '', i;
  for (i = 0; i < J.length; i++) {
    var e = J[i];
    if (e.k === 'draft') d.draft += e.n;
    else if (e.k === 'patrol') d.patrol++;
    else if (e.k === 'train') d.train++;
    else if (e.k === 'produce') prod[e.x] = (prod[e.x] || 0) + e.n;
    else if (e.k === 'develop') built.push(FAC[e.x].name);
    else if (e.k === 'merge') merged.push(FAC[e.x].name + ' Lv' + e.n);
    else if (e.k === 'upgrade') upped.push(FAC[e.x].name + ' Lv' + e.n);      // v0.36(16)
    else if (e.k === 'search') d.search++;
    else if (e.k === 'recruit') { if (e.n) joined.push(off(e.x).n); }
    else if (e.k === 'reward') d.reward++;
    else if (e.k === 'trade') d.trade++;
    else if (e.k === 'move') moved += e.n;
    else if (e.k === 'deploy') { if (e.x === 'trans') { sup++; supN += e.n; } else { sent++; sentN += e.n; } }
    else if (e.k === 'act') d.fights++;
    else if (e.k === 'siege') d.sieges++;
    else if (e.k === 'shy') shyAt = G.bases[e.n] ? G.bases[e.n].n : '남의 성';
  }
  if (shyAt) out.push('수송 미룸 — ' + shyAt + ' 옆을 지나야 합니다');      // v0.29(57)
  if (sent) out.push(sent + '부대 출진(' + nf(sentN) + '명)');
  if (d.sieges) out.push('성 공격 ' + d.sieges + '회');
  if (d.fights) out.push('싸움 ' + d.fights + '회');
  if (sup) out.push('수송 ' + sup + '대(' + nf(supN) + '명)');
  if (d.draft) out.push('징병 +' + nf(d.draft));
  for (var k in prod) out.push(WEAPON_NAMES[k] + ' +' + nf(prod[k]));
  if (built.length) out.push(built.join('·') + ' 착공');
  if (merged.length) out.push(merged.join('·') + ' 합병');
  if (upped.length) out.push(upped.join('·') + ' 증축');
  if (joined.length) out.push(joined.join('·') + ' 등용');
  if (d.train) out.push('훈련' + (d.train > 1 ? ' ' + d.train : ''));
  if (d.patrol) out.push('순찰' + (d.patrol > 1 ? ' ' + d.patrol : ''));
  if (d.search) out.push('탐색' + (d.search > 1 ? ' ' + d.search : ''));
  if (d.reward) out.push('포상 ' + d.reward);
  if (d.trade) out.push('거래' + (d.trade > 1 ? ' ' + d.trade : ''));
  if (moved) out.push('무장 ' + moved + '명 이동');
  return out.join(' · ');
}
function corpsEnd(cp) {
  var J = JOT || []; JOT = null;
  if (!corpsById(cp.id)) return;
  corpsFix();
  if (!corpsById(cp.id)) return;
  var txt = corpsNoteText(J), L = corpsLead(cp), cap = corpsBases(cp)[0];
  cp.note = { t: G.turn, s: txt, n: J.length };
  var e = { d: dateStr(), t: corpsName(cp) + ' (' + (L ? L.n + ' · ' : '') + corpsDirText(cp) + ') — ' + (txt || '한 일 없음 (행동력 ' + cp.ap + ')'), c: cap ? cap.c : undefined, r: cap ? cap.r : undefined, f: G.player, imp: 1, corps: cp.id };
  G.log.push(e); if (G.log.length > 150) G.log.shift(); REPORT.push(e);
}

/* ---------- 내정 명령 ---------- */
function ERR(m) { return { ok: false, msg: m }; }
function needAP(f, n) { return G.factions[f].ap >= n; }
function useAP(f, n) { G.factions[f].ap -= n; }
function getIdle(b, ids) {
  var os = [];
  for (var i = 0; i < ids.length; i++) { var o = off(ids[i]); if (!o || o.st !== 'active' || o.f !== b.owner || o.loc !== b.id || o.unit !== null || o.acted) return null; os.push(o); }
  return os;
}
function markActed(os, merit) { for (var i = 0; i < os.length; i++) { os[i].acted = true; os[i].merit += Math.round((merit || 0) * (merit && trackOf(os[i]) === 'c' ? MERIT_K.civ : 1)); } }      // v0.41(80): 문관은 1.25배
/* v0.41(80) 달이 바뀔 때: 자리를 맡은 사람의 공적 — 태수 · 군사 · 군단장(겹치면 모두) */
function meritMonth() {
  G.bases.forEach(function (b) { if (b.owner < 0 || b.kind !== 'city') return; var o = baseGov(b); if (o && !isLord(o)) o.merit += MERIT_K.gov; });
  G.factions.forEach(function (F, i) { if (!F.alive) return; var A = facAdv(i); if (A && !isLord(A)) A.merit += MERIT_K.adv; });
  corpsAll().forEach(function (cp) { var L = corpsLead(cp); if (L && !isLord(L)) L.merit += MERIT_K.corps; });
}

function cmdDevelop(b, pi, type, ids) {
  var p = b.plots[pi], F = FAC[type];
  if (!p || p.fac) return ERR('빈 부지가 아닙니다');
  if (!F) return ERR('없는 시설');
  var os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('담당 무장을 고르세요');
  if (b.gold < F.cost) return ERR('금이 부족합니다 (' + F.cost + ' 필요)');
  if (!needAP(b.owner, AP.develop)) return ERR('행동력이 부족합니다');
  if (UAT[K(p.c, p.r)]) return ERR('부대가 있는 칸에는 지을 수 없습니다');
  b.gold -= F.cost; useAP(b.owner, AP.develop);
  var rate = 60 + Math.round((bestOf(os, 'pol') + sumOthers(os, 'pol') * 0.5) * 0.6);
  if (anyHas(os, '토목')) rate *= 2;
  p.fac = { t: type, lv: 1, done: false, prog: 0, need: F.build, rate: rate, hp: 300, by: os.map(function (o) { return o.id; }), t0: G.turn };
  jot('develop', b, 0, type);
  for (var i = 0; i < os.length; i++) os[i].job = { b: b.id, i: pi };
  markActed(os, 30);
  return { ok: true, turns: Math.ceil(F.build / rate) };
}
/* v0.18: 레벨이 있는 시설인가 — 공방 · 조폐 · 곡창은 레벨이 효과에 쓰이지 않으므로 레벨이 없다(적지 않고, 합치지도 못한다) */
function facHasLv(t) { return !(FAC[t] && FAC[t].noLv); }
function mergeCandidates(b, pi) {
  var p = b.plots[pi], f = p.fac, out = [];
  if (!f || !f.done || f.up || f.lv >= 3 || !facHasLv(f.t)) return out;
  var ns = nbrsAll(p.c, p.r);                                // v0.22: 부지끼리의 옆은 능선과 상관없다(0.21 에서는 능선이 부지 사이를 지나 합병이 막혔다)
  for (var i = 0; i < ns.length; i++) { var q = PAT[K(ns[i][0], ns[i][1])]; if (q && q.b === b.id) { var g = b.plots[q.i].fac; if (g && g.done && !g.up && g.t === f.t && g.lv <= f.lv) out.push(q.i); } }
  return out;
}
function cmdMerge(b, pi, pj, ids) {
  var cands = mergeCandidates(b, pi);
  if (cands.indexOf(pj) < 0) return ERR('흡수할 수 있는 같은 종류의 인접 시설이 없습니다');
  var f = b.plots[pi].fac, cost = COST.merge * f.lv;
  var os = getIdle(b, ids); if (!os || os.length !== 1) return ERR('담당 무장을 고르세요');
  if (b.gold < cost) return ERR('금이 부족합니다 (' + cost + ' 필요)');
  if (!needAP(b.owner, AP.merge)) return ERR('행동력이 부족합니다');
  b.gold -= cost; useAP(b.owner, AP.merge);
  f.lv++; b.plots[pj].fac = null;
  markActed(os, 30); jot('merge', b, f.lv, f.t);
  return { ok: true, lv: f.lv };
}
/* v0.39(61): 0.38 의 값(UP_K38)으로 올리던 시설을 새 값에 맞춘다 — 공사량을 줄이고(이미 한 만큼은 그대로), 더 낸 금을 그 성에 돌려준다 → 내 세력의 { n: 시설 수, gold: 돌려받은 금 } */
function upFix39() {
  var out = { n: 0, gold: 0 };
  G.bases.forEach(function (b) {
    (b.plots || []).forEach(function (p) {
      var f = p.fac; if (!f || !f.up) return;
      var ob = (UP_K38.build[f.t] || UP_K38.build.def)[f.lv], oc = (UP_K38.cost[f.t] || UP_K38.cost.def)[f.lv], nb = upBuild(f.t, f.lv);
      if (f.up.need !== ob || !(nb < ob)) return;                    // 0.37 에서 시작한 것(공사량 500 · 800)은 그대로
      f.up.need = nb; var back = Math.max(0, oc - upCost(f.t, f.lv));
      if (b.owner >= 0) { b.gold += back; if (b.owner === G.player) { out.n++; out.gold += back; } }
    });
  });
  return out;
}
/* v0.36(16) 시설 올리기: 옆의 시설을 삼키지 않는다. 금 · 공사량(짓기와 같은 셈) — 올리는 동안에도 지금 레벨로 돌아간다.
   v0.38(53): 값은 시설의 갈래 · 레벨마다(UP_K), 시장 · 농장은 맡는 무장 가운데 한 사람의 정치가 upPol 이상이어야 한다 */
function upCost(t, lv) { return (UP_K.cost[t] || UP_K.cost.def)[lv] || 0; }
function upBuild(t, lv) { return (UP_K.build[t] || UP_K.build.def)[lv] || 0; }
function upPol(t, lv) { return (UP_K.pol[t] || UP_K.pol.def)[lv] || 0; }
function upFit(b, t, lv) { var np = upPol(t, lv); return idleOfficers(b).filter(function (o) { return o.pol >= np; }); }      // 그 일을 이끌 만한(정치가 되는) 쉬는 무장
function upgradeErr(b, pi) {
  var p = b.plots[pi], f = p && p.fac;
  if (!f || !f.done) return '다 지은 시설이 아닙니다';
  if (!facHasLv(f.t)) return FAC[f.t].name + '에는 레벨이 없습니다';
  if (f.lv >= 3) return '가장 높은 레벨입니다';
  if (f.up) return '이미 올리고 있습니다';
  if (b.gold < upCost(f.t, f.lv)) return '금이 부족합니다 (' + nf(upCost(f.t, f.lv)) + ' 필요)';
  if (upPol(f.t, f.lv) && !upFit(b, f.t, f.lv).length) return '정치 ' + upPol(f.t, f.lv) + ' 이상인 쉬는 무장이 있어야 합니다';
  return '';
}
function cmdUpgrade(b, pi, ids) {
  var why = upgradeErr(b, pi); if (why) return ERR(why);
  var f = b.plots[pi].fac, os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('담당 무장을 고르세요');
  if (bestOf(os, 'pol') < upPol(f.t, f.lv)) return ERR('정치 ' + upPol(f.t, f.lv) + ' 이상인 무장이 한 사람은 맡아야 합니다');
  if (!needAP(b.owner, AP.develop)) return ERR('행동력이 부족합니다');
  b.gold -= upCost(f.t, f.lv); useAP(b.owner, AP.develop);
  var rate = 60 + Math.round((bestOf(os, 'pol') + sumOthers(os, 'pol') * 0.5) * 0.6);
  if (anyHas(os, '토목')) rate *= 2;
  f.up = { prog: 0, need: upBuild(f.t, f.lv), rate: rate, by: os.map(function (o) { return o.id; }), t0: G.turn };
  jot('upgrade', b, f.lv + 1, f.t);
  for (var i = 0; i < os.length; i++) os[i].job = { b: b.id, i: pi };
  markActed(os, 30);
  return { ok: true, lv: f.lv + 1, turns: Math.ceil(f.up.need / rate) };
}
function cmdDemolish(b, pi) {
  if (!b.plots[pi] || !b.plots[pi].fac) return ERR('시설이 없습니다');
  var f = b.plots[pi].fac, freed = builders(f).map(function (o) { return o.id; });
  if (f.done && f.up) freeBuilders(f, f.up.t0 === G.turn);
  if (!f.done) freeBuilders(f, f.t0 === G.turn);
  b.plots[pi].fac = null;
  return { ok: true, freed: freed };
}

function draftAmount(b, os) {
  var lv = bestFacLv(b, 'barracks');
  var v = (1200 + bestOf(os, 'cha') * 18 + sumOthers(os, 'cha') * 4) * LV_MUL[lv] * (0.4 + 0.6 * b.order / 100);
  if (anyHas(os, '모병')) v *= 1.5;
  if (diffAI(b.owner)) v *= diffOf().draft;                         // v0.30 난이도
  return Math.round(v / 10) * 10;
}
function cmdDraft(b, ids) {
  if (b.kind !== 'city') return ERR('도시에서만 가능합니다');
  if (!hasFac(b, 'barracks')) return ERR('병영이 필요합니다');
  var os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('담당 무장을 고르세요');
  if (b.gold < COST.draft) return ERR('금이 부족합니다 (' + COST.draft + ' 필요)');
  if (b.order < 20) return ERR('치안이 너무 낮습니다');
  if (!needAP(b.owner, AP.draft)) return ERR('행동력이 부족합니다');
  var cap = draftCap(b); if (b.troops >= cap) return ERR('병력이 이 성의 한도에 찼습니다 (' + nf(cap) + ' — 성의 크기 · 병영의 단계와 수)');      // v0.36(2)
  var n = Math.min(draftAmount(b, os), cap - b.troops);
  b.gold -= COST.draft; useAP(b.owner, AP.draft); jot('draft', b, n);
  b.morale = Math.round((b.troops * b.morale + n * 35) / Math.max(1, b.troops + n));
  b.troops += n;
  var gv0 = baseGov(b);
  b.order = Math.max(0, b.order - Math.max(0, (anyHas(os, '덕치') ? 5 : 10) - (gv0 && gv0.cha >= GOV_K.chaOrder ? GOV_K.orderCut : 0)));      // v0.30 태수의 매력
  markActed(os, 30);
  return { ok: true, n: n };
}
function cmdPatrol(b, ids) {
  if (b.kind !== 'city') return ERR('도시에서만 가능합니다');
  var os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('담당 무장을 고르세요');
  if (b.gold < COST.patrol) return ERR('금이 부족합니다 (' + COST.patrol + ' 필요)');
  if (!needAP(b.owner, AP.patrol)) return ERR('행동력이 부족합니다');
  var best = Math.max(bestOf(os, 'war'), bestOf(os, 'ldr'));
  var v = Math.round(5 + best / 9 + (os.length - 1) * 2);
  if (anyHas(os, '기강')) v *= 2;
  b.gold -= COST.patrol; useAP(b.owner, AP.patrol); jot('patrol', b, v);
  var before = b.order; b.order = Math.min(100, b.order + v);
  markActed(os, 20);
  return { ok: true, n: b.order - before };
}
function cmdTrain(b, ids) {
  var os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('담당 무장을 고르세요');
  if (!needAP(b.owner, AP.train)) return ERR('행동력이 부족합니다');
  if (b.troops <= 0) return ERR('병력이 없습니다');
  var v = Math.round(8 + bestOf(os, 'ldr') / 8 + (os.length - 1) * 2);
  useAP(b.owner, AP.train); jot('train', b, v);
  var before = b.morale; b.morale = Math.min(100, b.morale + v);
  markActed(os, 20);
  return { ok: true, n: b.morale - before };
}
function produceAmount(b, kind, os) {
  var lv = bestFacLv(b, kind === 'horse' ? 'stable' : 'smithy');
  var v = (900 + bestOf(os, 'int') * 14 + sumOthers(os, 'int') * 3) * LV_MUL[lv];
  if (kind === 'horse') { v *= 0.8; if (anyHas(os, '마정')) v *= 1.5; }
  else if (anyHas(os, '야장')) v *= 1.5;
  return Math.round(v / 10) * 10;
}
function shipCost(kind, os) { return Math.round(COST[kind] * (anyHas(os || [], '장인') ? 0.5 : 1)); }      // v0.45
function cmdProduce(b, kind, ids) {
  var os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('담당 무장을 고르세요');
  var ship = !!SHIPS[kind] && kind !== 's1', need = kind === 'ram' || ship ? 'workshop' : (kind === 'horse' ? 'stable' : 'smithy');
  if (ship && !isPort(b)) return ERR('나루가 있는 도시에서만 배를 만듭니다');
  if (!hasFac(b, need)) return ERR(josa(FAC[need].name, '이가') + ' 필요합니다');
  var cost = ship ? shipCost(kind, os) : (kind === 'ram' ? (anyHas(os, '장인') ? COST.ramInv : COST.ram) : COST.produce);
  if (b.gold < cost) return ERR('금이 부족합니다 (' + cost + ' 필요)');
  if (!needAP(b.owner, AP.produce)) return ERR('행동력이 부족합니다');
  b.gold -= cost; useAP(b.owner, AP.produce);
  var n = kind === 'ram' || ship ? 1 : produceAmount(b, kind, os);
  b.w[kind] = (b.w[kind] || 0) + n; jot('produce', b, n, kind);
  markActed(os, 30);
  return { ok: true, n: n };
}
function cmdTrade(b, dir, gold) {
  if (!hasFac(b, 'market')) return ERR('시장이 필요합니다');
  if (!needAP(b.owner, AP.trade)) return ERR('행동력이 부족합니다');
  gold = Math.floor(gold);
  if (gold <= 0) return ERR('수량을 정하세요');
  if (dir === 'buy') { if (b.gold < gold) return ERR('금이 부족합니다'); b.gold -= gold; b.food += gold * 4; useAP(b.owner, AP.trade); jot('trade', b, gold, dir); return { ok: true, n: gold * 4 }; }
  if (b.food < gold * 6) return ERR('병량이 부족합니다');
  b.food -= gold * 6; b.gold += gold; useAP(b.owner, AP.trade); jot('trade', b, gold, dir);
  return { ok: true, n: gold };
}
/* 탐색(v0.11): 숨은 인재를 찾아낼 확률(%)과 그 주사위. 주사위는 거점 · 턴 · 그 턴의 몇 번째 탐색인가로 정해진다(누가 가도 같은 주사위 — 성공률만 다르다) */
function searchSkill(o) { return (25 + o.pol * 0.35 + o.cha * 0.15) * (o.sk === '안목' ? 2 : 1); }
function searchChance(b, o) { return hiddenOfficers(b).length ? Math.min(100, searchSkill(o)) : 0; }
function searchKey(b) { return 's' + b.id + ':' + (b.sT === G.turn ? (b.sN || 0) : 0); }
function searchRoll(b) { return omenRoll(searchKey(b)); }
function searchRollA(b) { return omenRoll('a|' + searchKey(b)); }                // 군사의 조언이 맞는가
function cmdSearch(b, id) {
  if (b.kind !== 'city') return ERR('도시에서만 가능합니다');
  var os = getIdle(b, [id]); if (!os) return ERR('담당 무장을 고르세요');
  if (!needAP(b.owner, AP.search)) return ERR('행동력이 부족합니다');
  useAP(b.owner, AP.search); jot('search', b);
  var o = os[0]; markActed(os, 15);
  var key = searchKey(b), hid = hiddenOfficers(b), p = searchChance(b, o);       // v0.11: 미리 정해 둔 결과(군사가 미리 말해 줄 수 있다)
  b.sN = (b.sT === G.turn ? (b.sN || 0) : 0) + 1; b.sT = G.turn;                 // 같은 턴에 다시 찾으면 주사위가 새로 정해진다
  if (hid.length && omenRoll(key) < p) { var h = hid[Math.min(hid.length - 1, Math.floor(omenRoll('w|' + key) / 100 * hid.length))]; h.st = 'free'; return { ok: true, found: h.id }; }
  var hi = itemsHiddenAt(b);                                         // v0.31: 숨은 보물
  if (hi.length && omenRoll('i|' + key) < ITEM_K.find * (o.sk === '안목' ? 2 : 1)) { var it = hi[Math.min(hi.length - 1, Math.floor(omenRoll('j|' + key) / 100 * hi.length))]; itemToFac(it, b.owner); return { ok: true, item: it.id }; }
  if (omenRoll('g|' + key) < 35) { var g = (5 + Math.floor(omenRoll('q|' + key) / 100 * 16)) * 10; b.gold += g; return { ok: true, gold: g }; }
  return { ok: true };
}
/* 다른 세력의 무장 가운데 거점 b 에서 등용을 권할 수 있는 사람: b 와 길로 바로 이어진 이웃 거점에 머무는 무장(군주 제외, 출진·이동 중 제외) */
function isNeighbor(b, id) { var a = ADJ[b.id]; for (var i = 0; i < a.length; i++) if (a[i].to === id) return true; return false; }
function canPoach(b, t) { return !!t && t.st === 'active' && t.unit === null && t.f >= 0 && t.f !== b.owner && !isLord(t) && G.bases[t.loc].owner === t.f && isNeighbor(b, t.loc) && !pactOn(b.owner, t.f); }      // v0.14: 협정을 맺은 세력의 무장에게는 권하지 않는다
function poachTargets(b) {
  var out = [], seen = {};
  if (b.owner < 0) return out;
  ADJ[b.id].forEach(function (e) {
    var nb = G.bases[e.to]; if (seen[nb.id] || nb.owner < 0 || nb.owner === b.owner) return; seen[nb.id] = 1;
    baseOfficers(nb).forEach(function (o) { if (!isLord(o)) out.push(o); });
  });
  return out;
}
/* 무장 o 를 이웃 세력이 데려갈 위험: 이웃 거점에 있는 다른 세력 무장 가운데 가장 잘 권하는 사람과 그 성공률 { p, by, base }. 위험이 없으면 null */
function poachRisk(o) {
  if (!o || o.st !== 'active' || o.unit !== null || o.f < 0 || isLord(o) || bondOf(o) || tieMate(o)) return null;
  if (facOfficers(o.f).length <= POACH_AI.spare) return null;          // AI 는 무장이 몇 안 되는 세력의 무장에게는 권하지 않는다
  var best = null;
  ADJ[o.loc].forEach(function (e) {
    var nb = G.bases[e.to]; if (nb.owner < 0 || nb.owner === o.f) return;
    baseOfficers(nb).forEach(function (r) { var q = recruitChance(nb, r, o); if (q > 0 && (!best || q > best.p)) best = { p: q, by: r, base: nb }; });
  });
  return best;
}
/* 등용을 권한 뒤 다시 권할 수 있을 때까지 남은 턴(0 이면 권할 수 있다). 재야·포로는 한 턴에 한 번, 다른 세력의 무장은 한 달에 한 번(다음 달 상순부터 다시) */
function askWait(t) { return (t.ask !== undefined && t.ask > G.turn) ? t.ask - G.turn : 0; }
/* ---------- 옛 관계(v0.11) ----------
   o.pf = 마지막으로 섬긴 세력(지금 섬기고 있으면 그 세력, 섬긴 적이 없으면 -1), o.past = 그 앞에 섬겼던 세력들(없으면 필드가 없다).
   세력이 바뀌는 곳이 여럿이라(등용 · 장성 · 멸망 · 이탈 …) 그때마다 적지 않고 pastSweep() 이 훑어서 적는다 — 턴이 넘어갈 때와 등용 직후.
   '누가 누구의 옛 주군인가'는 세력으로 본다 — v0.23 부터 군주가 수명으로 바뀔 수 있다: 그때는 뒤를 이은 사람이 그 세력의 '주군'이다. */
function homeF(o) { var so = SCENARIO.officers[o.id]; return (so && so.f >= 0) ? so.f : -1; }             // 시나리오가 시작될 때 섬기던 세력
function pastInit(o) {                                                  // 옛 저장(v0.10.1 까지)에는 없다: 시나리오의 세력에서 지금 세력으로 한 번 옮긴 것으로 본다
  var h = homeF(o);
  o.pf = o.f >= 0 ? o.f : h;
  if (h >= 0 && h !== o.pf) o.past = [h];
}
function pastNote(o) {
  if (o.pf === undefined) { pastInit(o); return; }
  if (o.f < 0 || o.f === o.pf) return;                                  // 재야 · 주인 잃은 포로: 마지막 세력을 그대로 둔다
  if (o.pf >= 0) { if (!o.past) o.past = []; var k = o.past.indexOf(o.pf); if (k >= 0) o.past.splice(k, 1); o.past.push(o.pf); }
  o.pf = o.f;
  if (o.past) { var k2 = o.past.indexOf(o.f); if (k2 >= 0) o.past.splice(k2, 1); }      // 예전에 섬기던 세력으로 돌아왔다: 옛 세력 목록에서는 뺀다
}
function pastSweep() { for (var i = 0; i < G.officers.length; i++) pastNote(G.officers[i]); }
function lastF(o) { return o.pf === undefined ? (o.f >= 0 ? o.f : homeF(o)) : o.pf; }
function servedF(o) {                                                   // 섬겼던 세력들 — 지금 섬기는 세력은 뺀다(재야 · 주인 잃은 포로라면 마지막 세력도 든다)
  var pf = lastF(o), out = o.past ? o.past.slice() : [], k;
  if (o.pf === undefined) { var h = homeF(o); if (h >= 0 && out.indexOf(h) < 0) out.push(h); }
  if (pf >= 0 && out.indexOf(pf) < 0) out.push(pf);
  if (o.f >= 0) { k = out.indexOf(o.f); if (k >= 0) out.splice(k, 1); }
  return out;
}
function fallenOf(t) { var lf = lastF(t); return t.f < 0 && lf >= 0 && !!G.factions[lf] && !G.factions[lf].alive && G.factions[lf].lord !== t.id; }   // 멸망한 세력 출신(그 군주 자신은 아니다)
function lordOfAny(o, fs) { for (var i = 0; i < fs.length; i++) if (G.factions[fs[i]] && G.factions[fs[i]].lord === o.id) return true; return false; }
function bondDirect(a, b) { var m = BONDS[a.n], n = BONDS[b.n]; return (m && m[b.n]) || (n && n[a.n]) || null; }
function bondShared(a, b) { for (var L in BONDS) if (BONDS[L][a.n] && BONDS[L][b.n]) return L; return null; }
/* 보내는 무장 o 와 대상 t 의 옛 사이(가장 큰 것 하나) → { k, v, label, short } 또는 null. f = 권하는 세력(o 가 지금 섬기는 세력)
   같은 주군과의 인연(kin)은 그 주군이 권하는 세력의 군주가 아닐 때만 센다 — 그때는 '우리 군주와 인연'으로 이미 세었다 */
function tieOf(o, t, f) {
  if (f === undefined) f = o.f;
  var FL = (f >= 0 && G.factions[f]) ? off(G.factions[f].lord) : null;
  var d = bondDirect(o, t) || tieDynName(o, t); if (d) return { k: 'bond', v: TIES.bond, label: (FL && FL.id === o.id ? '군주가 직접 설득' : '보내는 무장과 ' + d), short: d };
  var st = servedF(t), so = servedF(o), i;
  if (lordOfAny(o, st)) return { k: 'lord', v: TIES.lord, label: '옛 주군의 설득', short: '옛 주군' };
  var sh = bondShared(o, t); if (sh && !(FL && FL.n === sh)) return { k: 'kin', v: TIES.kin, label: josa(sh, '과와') + ' 맺은 인연', short: '인연' };
  if (lordOfAny(t, so)) return { k: 'vassal', v: TIES.vassal, label: '옛 신하의 설득', short: '옛 신하' };
  for (i = 0; i < so.length; i++) if (st.indexOf(so[i]) >= 0) return { k: 'mate', v: TIES.mate, label: '옛 동료의 설득', short: '옛 동료' };
  return null;
}
/* 세력 f 가 t 의 주군(지금 · 예전)을 참수했는가 → { lord, bond } 또는 null */
function grudgeOf(f, t) {
  var fs = servedF(t); if (t.f >= 0) fs.push(t.f);
  for (var i = 0; i < fs.length; i++) { var F = G.factions[fs[i]], L = F ? off(F.lord) : null; if (L && L.id !== t.id && L.st === 'dead' && L.exBy === f) return { lord: L, bond: (BONDS[L.n] && BONDS[L.n][t.n]) || null }; }
  return null;
}
/* 등용 성공률과 그 까닭 { p, why: [[글, 값]…], tie, no: 응하지 않는 까닭 } — recruitChance 는 p 만 돌려준다 */
function recruitTerms(b, o, t) {
  var L = off(G.factions[b.owner].lord), why = [], tie = tieOf(o, t, b.owner), home = servedF(t).indexOf(b.owner) >= 0, gr = grudgeOf(b.owner, t), mine = bondWith(t, b.owner), k;
  if (t.st === 'active') {                                              // 다른 세력의 무장(v0.9)
    if (bondOf(t)) return { p: 0, why: why, tie: tie, no: '주군과 ' + bondOf(t) };
    var tm = tieMate(t); if (tm) return { p: 0, why: why, tie: tie, no: tm.n + '의 ' + tieDynName(t, tm) };      // v0.31: 같은 세력의 의형제 · 배우자를 두고 떠나지 않는다                       //   제 주군과 인연이 있으면 응하지 않는다
    if (t.loy >= 100) return { p: 0, why: why, tie: tie, no: '충성 100' };                               //   v0.21: 충성 100 은 누가 권해도 응하지 않는다
    if (t.loy >= POACH.wall && !mine && !(tie && tie.k === 'bond')) return { p: 0, why: why, tie: tie, no: '충성 ' + POACH.wall + ' 이상' };   //   충성이 아주 높아도 응하지 않는다(인연이 있는 사람이 가면 다르다)
    var q = POACH.base + (o.cha - 50) * POACH.cha + (o.pol - 50) * POACH.pol + (L.cha - off(G.factions[t.f].lord).cha) * POACH.lord - (t.loy - POACH.loy0) * POACH.loyK;
    if (o.sk === '언변') { q += POACH.talker; why.push(['언변', POACH.talker]); }
    if (mine) { q += POACH.bond; why.push(['우리 군주와 ' + mine, POACH.bond]); }
    if (tie) { k = Math.round(tie.v * TIES.poach); q += k; why.push([tie.label, k]); }
    if (home) { k = Math.round(TIES.home * TIES.poach); q += k; why.push(['예전에 섬긴 세력', k]); }
    if (gr) { q += TIES.grudge; why.push([gr.lord.n + ' 참수의 원한', TIES.grudge]); }
    var rq = rlAsk(o, t, L, tie, TIES.poach); if (rq.v) { q += rq.v; why = why.concat(rq.w); }      // v0.49
    if (b.owner === G.player && !G.aiOnly && diffOf().recruit) { q += diffOf().recruit; why.push(['난이도 ' + diffOf().name, diffOf().recruit]); }      // v0.30
    q = clamp(Math.round(q), 0, POACH.max);
    if (gr && gr.bond) q = Math.min(q, TIES.grudgeCap);
    return { p: q, why: why, tie: tie };
  }
  var p = RECRUIT.base + (o.cha - 50) * RECRUIT.cha + (o.pol - 50) * RECRUIT.pol;
  p += (L.cha - 70) * RECRUIT.lord;
  if (o.sk === '언변') { p += 20; why.push(['언변', 20]); }
  if (mine) { p += 30; why.push(['우리 군주와 ' + mine, 30]); }           // 내 군주와 인연이 있는 사람
  var dead = fallenOf(t);
  if (t.st === 'captive') {
    if (dead) why.push(['멸망한 세력 출신', RECRUIT.cap + TIES.fallen]);            //   돌아갈 곳이 없다: 포로라서 깎이던 15 가 없고, 거기에 더한다
    else { p -= RECRUIT.cap; if (t.f >= 0 && G.factions[t.f].alive) p -= (t.loy - 60) * RECRUIT.capLoy; }
  } else if (dead) why.push(['멸망한 세력 출신', TIES.fallen]);
  if (dead) p += TIES.fallen;
  if (tie) { p += tie.v; why.push([tie.label, tie.v]); }
  if (home) { p += TIES.home; why.push(['예전에 섬긴 세력', TIES.home]); }
  if (gr) { p += TIES.grudge; why.push([gr.lord.n + ' 참수의 원한', TIES.grudge]); }
  var rp = rlAsk(o, t, L, tie, 1); if (rp.v) { p += rp.v; why = why.concat(rp.w); }      // v0.49
  if (b.owner === G.player && !G.aiOnly && diffOf().recruit) { p += diffOf().recruit; why.push(['난이도 ' + diffOf().name, diffOf().recruit]); }      // v0.30
  p = clamp(Math.round(p), RECRUIT.min, RECRUIT.max);
  if (t.st === 'captive' && t.f >= 0 && G.factions[t.f].alive && (bondOf(t) || tieMate(t))) p = Math.min(p, 5);   // 주군과 인연이 있는 포로는 주군의 세력이 살아 있는 한 거의 응하지 않는다
  if (gr && gr.bond) p = Math.min(p, TIES.grudgeCap);                    // 인연이 있던 주군을 벤 세력에는 거의 응하지 않는다
  return { p: p, why: why, tie: tie };
}
function recruitChance(b, o, t) { return recruitTerms(b, o, t).p; }
/* 등용에 응한 무장 t 가 b 의 세력으로 넘어온다(v0.31: cmdRecruit 에서 떼어 냈다 — 붙잡지 못한 빼가기도 같은 일을 한다) → 떠나온 세력(재야 · 포로였으면 −1) */
function recruitJoin(b, o, t, far) {
  var from = far ? t.f : -1, fb = far ? G.bases[t.loc] : null, src = G.bases[t.loc] || b;      // src(v0.40 — 66): 지금 있는 곳(옆 성의 옥 · 옆 거점)
  if (t.st === 'captive') { var hb0 = G.bases[t.loc] || b, i = hb0.captives.indexOf(t.id); if (i >= 0) hb0.captives.splice(i, 1); }      // v0.36(39): 옆 성에 가둔 포로면 그 성의 옥에서 나온다 — v0.40(66): 그리고 등용을 권한 성으로 온다
  if (far) {                                                          // 맡던 공사·군사 자리를 두고 이쪽으로 넘어온다
    t.job = null; t.loc = b.id; if (G.factions[from].adv === t.id) G.factions[from].adv = -1;
    for (var qi = 0; qi < G.officers.length; qi++) { var q = G.officers[qi]; if (q.f === from && q !== t && (q.st === 'active' || q.st === 'travel') && G.factions[from].lord !== q.id && q.loy < 100) q.loy = Math.min(100, q.loy + POACH.tighten); }   // 남은 무장들이 마음을 다잡는다(주군의 단속)
  }
  t.st = 'active'; t.f = b.owner; t.capF = -1; t.unit = null; t.acted = true; t.loy = 70 + ri(0, 15); t.merit = Math.round(t.merit * 0.5); if (bondOf(t)) t.loy = 100;
  if (src.id !== b.id) { t.st = 'travel'; t.dest = b.id; t.eta = travelTurns(src, b); if (src.owner !== b.owner) t.loc = b.id; }      // v0.40(66): 옆 성에서 온다 — 무장 이동과 같은 날수. 남의 거점에서 떠난 사람은 떠난 곳을 적어 두지 않는다(loc 은 늘 제 세력의 거점)
  pastNote(t);                                                        // 섬겼던 세력을 적어 둔다(v0.11)
  o.merit += far ? 100 : 60;
  if (far) {
    logMsg(facName(b.owner) + '군 ' + josa(o.n, '이가') + ' ' + facName(from) + '군의 ' + josa(t.n, '을를') + ' 등용 (' + fb.n + ' → ' + b.n + (t.st === 'travel' ? ' · ' + t.eta * 10 + '일 뒤 도착' : '') + ')', b.c, b.r, from === G.player ? G.player : b.owner, from === G.player ? 2 : 1);
    if (from === G.player && !G.aiOnly) ev({ t: 'news', f: b.owner, c: fb.c, r: fb.r, warn: 1, text: '<b>' + fb.n + '의 ' + josa(t.n, '이가') + ' ' + facName(b.owner) + '군의 등용에 응해 떠났습니다</b> — 남은 무장들의 충성 +' + POACH.tighten });
  }
  return from;
}
function cmdRecruit(b, id, tid, S) {
  var os = getIdle(b, [id]); if (!os) return ERR('담당 무장을 고르세요');
  var t = off(tid), far = canPoach(b, t);
  if (!t || !(far || (t.loc === b.id && t.st === 'free') || captiveNear(b, t))) return ERR('등용할 수 없는 대상입니다');      // v0.36(39): 길로 이어진 옆 성의 포로도
  if (askWait(t)) return ERR('이번 달에는 이미 권했습니다 — 다음 달에 다시 권할 수 있습니다');
  if (S && (S.kind !== 'talk' || !S.over || S.used || S.rb !== b.id || S.ro !== id || S.rt !== tid)) return ERR('설전의 결과가 맞지 않습니다');
  if (!needAP(b.owner, AP.recruit)) return ERR('행동력이 부족합니다');
  useAP(b.owner, AP.recruit);
  var o = os[0]; markActed(os, 15);
  var p = recruitChance(b, o, t), okR = S ? S.win === 'a' : recruitRoll(t) < p;      // 미리 정해 둔 결과(군사가 미리 말해 줄 수 있다). 설전을 벌였으면 그 승패(v0.13)
  if (S) S.used = true;
  t.ask = G.turn + 3 - G.xun;                                           // 다음 달 상순부터 다시(v0.21: 재야 · 포로도 한 달에 한 번)
  if (okR) {
    if (TALK_K.hold && far && !S && t.f === G.player && !G.aiOnly && b.owner !== G.player && poachGuard(t)) {      // v0.31: 내 무장이 넘어가려 한다 — 내 차례에 설전으로 붙잡을 수 있다
      poachHold(b, o, t, p); jot('recruit', b, 0, t.id);
      return { ok: true, joined: false, held: true, p: p, far: far };
    }
    var from = recruitJoin(b, o, t, far);
    jot('recruit', b, 1, t.id);
    return { ok: true, joined: true, p: p, far: far, from: from, eta: t.st === 'travel' ? t.eta : 0 };      // eta(v0.40 — 66): 옆 성에서 오는 데 걸리는 턴(그 성에 있던 사람은 0)
  }
  if (far) {                                                            // 거절: 마음을 다잡는다
    var l0 = t.loy; t.loy = Math.min(100, t.loy + POACH.up);
    if (t.f === G.player && !G.aiOnly) logMsg(facName(b.owner) + '군 ' + josa(o.n, '이가') + ' 우리 ' + t.n + '에게 등용을 권했으나 거절 (충성 ' + l0 + ' → ' + t.loy + ')', G.bases[t.loc].c, G.bases[t.loc].r, G.player, 1);
  }
  jot('recruit', b, 0, t.id);
  return { ok: true, joined: false, p: p, far: far };
}
function cmdReward(b, tid) {
  var t = off(tid);
  if (!t || t.f !== b.owner || t.st !== 'active' || t.loc !== b.id) return ERR('대상이 없습니다');
  if (b.gold < COST.reward) return ERR('금이 부족합니다 (' + COST.reward + ' 필요)');
  if (!needAP(b.owner, AP.reward)) return ERR('행동력이 부족합니다');
  if (t.loy >= 100) return ERR('이미 충성도가 최고입니다');
  b.gold -= COST.reward; useAP(b.owner, AP.reward); jot('reward', b, 1, t.id);
  var before = t.loy; t.loy = Math.min(100, t.loy + ri(8, 12));
  return { ok: true, n: t.loy - before };
}
function travelTurns(a, b) { return Math.max(1, Math.round(hdist(a.c, a.r, b.c, b.r) / 10)); }
function cmdMoveOfficers(b, ids, destId) {
  var d = G.bases[destId];
  if (!d || d.owner !== b.owner || d.id === b.id) return ERR('갈 수 없는 곳입니다');
  var os = getIdle(b, ids); if (!os || !os.length) return ERR('무장을 고르세요');
  if (!needAP(b.owner, AP.move)) return ERR('행동력이 부족합니다');
  useAP(b.owner, AP.move); jot('move', b, os.length, destId);
  var t = travelTurns(b, d);
  for (var i = 0; i < os.length; i++) { os[i].st = 'travel'; os[i].dest = d.id; os[i].eta = t; os[i].acted = true; }
  return { ok: true, turns: t };
}
function cmdCaptive(b, tid, action) {
  var t = off(tid);
  if (!t || t.st !== 'captive' || t.loc !== b.id || t.capF !== b.owner) return ERR('대상이 없습니다');
  if (action === 'release') { releaseCaptive(t); return { ok: true }; }
  if (action === 'execute') { var i = b.captives.indexOf(t.id); if (i >= 0) b.captives.splice(i, 1); itemsLeave(t, b.owner); t.st = 'dead'; t.f = -1; t.capF = -1; t.exBy = b.owner; t.died = G.year; rlMourn(t, b.owner); return { ok: true }; }      // exBy: 누가 베었는가(v0.11 — 그 신하였던 무장들이 원한을 품는다)
  return ERR('?');
}

/* ---------- 출진 ---------- */
function deploySpot(b, toward) {
  var ns = nbrs(b.c, b.r), best = null, bs = 1e9;
  for (var i = 0; i < ns.length; i++) {
    var c = ns[i][0], r = ns[i][1], k = K(c, r), t = terr(c, r);
    if (t === 'm' || t === 'x' || (t === 's' && !WTR[k])) continue;
    if (UAT[k] || BAT[k] !== undefined || workShut(k, b.owner)) continue;
    var pf = PAT[k], onFac = pf && G.bases[pf.b].plots[pf.i].fac ? 1 : 0;                      // v0.12: 시설 칸으로도 나갈 수 있다(빈 땅이 먼저)
    var s = (t === 'w' ? 10 : 0) + (isRoad(c, r) ? 0 : 2) + (G.fires[k] ? 20 : 0) + onFac * 4;
    if (toward) s = hdist(c, r, toward.c, toward.r) + (t === 'w' ? 3 : 0) + (G.fires[k] ? 20 : 0) + onFac * 0.5;
    if (s < bs) { bs = s; best = [c, r]; }
  }
  return best;
}
/* 성 밖으로 나갈 수 있는 칸들(둘레 여섯 칸 가운데 산 · 바다 · 부대가 선 칸을 뺀 것). v0.12: 출진할 때 이 가운데서 고를 수 있다 */
function deploySpots(b) {
  var ns = nbrs(b.c, b.r), out = [];
  for (var i = 0; i < ns.length; i++) {
    var c = ns[i][0], r = ns[i][1], k = K(c, r), t = terr(c, r);
    if (t === 'm' || t === 's' || t === 'x' || UAT[k] || BAT[k] !== undefined || workShut(k, b.owner)) continue;
    out.push([c, r]);
  }
  return out;
}
/* spec: { type, ids, troops, food, gold, cargo, toward, at }   at = [c, r] 나갈 칸을 직접 고른 것(v0.12) */
function cmdDeploy(b, spec) {
  var T = UNIT_TYPES[spec.type];
  if (!T) return ERR('병과를 고르세요');
  var os = getIdle(b, spec.ids); if (!os || !os.length || os.length > 3) return ERR('무장을 고르세요 (1~3명)');
  var troops = Math.floor(spec.troops);
  if (troops < 100) return ERR('병력은 100명 이상이어야 합니다');
  if (troops > b.troops) return ERR('도시 병력이 부족합니다');
  if (spec.type !== 'trans' && troops > cmdCap(os[0])) return ERR('주장의 지휘 한도(' + cmdCap(os[0]) + ')를 넘습니다');
  if (T.weapon === 'ram') { if (b.w.ram < 1) return ERR(josa(wpName(b.owner, 'ram'), '이가') + ' 없습니다'); }
  else if (T.weapon && b.w[T.weapon] < troops) return ERR(josa(WEAPON_NAMES[T.weapon], '이가') + ' 부족합니다 (' + b.w[T.weapon] + ')');
  if (spec.ship && spec.ship !== 's1' && (!SHIPS[spec.ship] || shipN(b, spec.ship) < 1)) return ERR(josa(SHIPS[spec.ship] ? SHIPS[spec.ship].name : '배', '이가') + ' 없습니다');      // v0.45
  var food = Math.floor(spec.food || 0), gold = Math.floor(spec.gold || 0);
  if (food > b.food) return ERR('병량이 부족합니다');
  if (gold > b.gold) return ERR('금이 부족합니다');
  var cargo = null, k;
  if (spec.cargo) { cargo = { spear: 0, halberd: 0, bow: 0, horse: 0, ram: 0 }; for (k in cargo) { cargo[k] = Math.floor(spec.cargo[k] || 0); if (cargo[k] > b.w[k]) return ERR(wpName(b.owner, k) + ' 재고가 부족합니다'); } }
  if (!needAP(b.owner, AP.deploy)) return ERR('행동력이 부족합니다');
  var spot = null;
  if (spec.at) {
    var sps = deploySpots(b);
    for (var si = 0; si < sps.length; si++) if (sps[si][0] === spec.at[0] && sps[si][1] === spec.at[1]) spot = sps[si];
    if (!spot) return ERR('그 칸으로는 나갈 수 없습니다');
  } else spot = deploySpot(b, spec.toward);
  if (!spot) return ERR('성 밖에 나갈 자리가 없습니다');
  useAP(b.owner, AP.deploy);
  b.troops -= troops; b.food -= food; b.gold -= gold;
  if (T.weapon === 'ram') b.w.ram -= 1; else if (T.weapon) b.w[T.weapon] -= troops;
  if (cargo) for (k in cargo) b.w[k] -= cargo[k];
  var u = { id: G.nextUnit++, f: b.owner, c: spot[0], r: spot[1], type: spec.type, off: os.map(function (o) { return o.id; }), troops: troops, max: troops,
    morale: b.morale, food: food, gold: gold, cargo: cargo, status: null, stT: 0, done: false, moved: false, mp: 0, home: b.id, ox: -1, oy: -1, omp: 0, born: G.turn, ai: null, dest: -1 };
  for (var i = 0; i < os.length; i++) { os[i].unit = u.id; os[i].acted = true; }
  if (spec.type === 'trans' && spec.back) u.back = true;       // v0.18.1: 짐을 내리면 돌아온다
  if (spec.ship && spec.ship !== 's1') { u.ship = spec.ship; b.w[spec.ship]--; }      // v0.45: 싣고 가는 배(물에 들면 탄다)
  u.mp = uMaxMp(u);
  if (spec.dest !== undefined && spec.dest >= 0) u.dest = spec.dest;
  addUnit(u); jot('deploy', b, troops, spec.type);
  ev({ t: 'deploy', id: u.id, f: u.f, n: uName(u), base: b.id, c: u.c, r: u.r });
  return { ok: true, unit: u };
}

/* ---------- 부대 이동 ---------- */
function unitMove(u, c, r, rc) {
  if (u.done) return ERR('이미 행동을 마쳤습니다');
  rc = rc || unitReach(u);
  var k = K(c, r);
  if (!rc.stop[k]) return ERR('갈 수 없는 곳입니다');
  var path = pathFromReach(rc, u, c, r);
  if (!path) return ERR('경로가 없습니다');
  var from = [u.c, u.r];
  u.ox = u.c; u.oy = u.r; u.omp = u.mp;
  /* v0.35(44) 불길: 지나가는 불 칸마다 약한 피해(병력 · 기력), 불 칸에 멈추면 조금 더. 이 피해로는 FIRE_K.keep 명 아래로 줄지 않는다 — 이동을 취소하면 되돌아온다(u.oB · u.oBm) */
  var burnT = 0, burnM = 0, hot = [];
  if (!uHas(u, '염제')) for (var pi = 0; pi < path.length; pi++) if (G.fires[path[pi]]) { var lastP = pi === path.length - 1; burnT += lastP ? FIRE_K.stop : FIRE_K.pass; if (!lastP) burnM += FIRE_K.passM; hot.push(path[pi]); }
  burnT = Math.min(burnT, Math.max(0, u.troops - FIRE_K.keep)); burnM = Math.min(burnM, u.morale);
  u.oB = burnT; u.oBm = burnM; u.troops -= burnT; u.morale -= burnM;
  var b = baseAt(c, r);
  if (b) {
    u.mp = 0; u.moved = true;
    ev({ t: 'move', id: u.id, f: u.f, n: uName(u), from: from, path: path, c: c, r: r, into: b.id });
    if (b.owner === u.f) { var ask = transAskPush(u, b), bk = enterBase(u, b, true), er = { ok: true, path: path, from: from, entered: b.id }; if (bk) er.back = bk; if (ask) er.ask = true; return er; }
    if (b.owner === -1) { placeUnit(u, c, r); captureBase(b, u); return { ok: true, path: path, from: from, captured: b.id }; }
    return ERR('적의 거점입니다');
  }
  placeUnit(u, c, r);
  u.mp = Math.max(0, u.mp - rc.cost[k]);
  u.moved = true;
  var res = { ok: true, path: path, from: from };
  ev({ t: 'move', id: u.id, f: u.f, n: uName(u), from: from, path: path, c: c, r: r, burn: burnT, hot: hot });
  if (burnT || burnM) { res.burn = burnT; res.burnM = burnM; res.hot = hot; }
  return res;
}
function unitUndoMove(u) {
  if (u.done || u.ox < 0 || !UMAP[u.id]) return false;
  if (UAT[K(u.ox, u.oy)]) return false;
  placeUnit(u, u.ox, u.oy); u.mp = u.omp; u.moved = false; u.ox = -1;
  if (u.oB) u.troops += u.oB; if (u.oBm) u.morale = Math.min(100, u.morale + u.oBm); u.oB = 0; u.oBm = 0;      // v0.35(44): 불길에 입은 피해도 되돌린다
  return true;
}
function unitWait(u) { u.done = true; u.ox = -1; return { ok: true }; }
/* ---------- 보급(v0.11): 수송대가 옆 칸의 아군 부대에 병량과 병력을 넘긴다 ----------
   병력은 받는 주장의 지휘 한도까지, 수송대에는 100명을 남긴다. 창·극·노·기병에게는 수송대에 실은 그 무기만큼만(무기도 함께 넘어간다).
   보급한 수송대는 그 턴의 행동을 마친다. 받는 부대의 행동은 쓰지 않는다. */
function supplyTargets(t) {                                  // 수송대 t 가 보급할 수 있는 부대
  var out = []; if (!t || t.type !== 'trans') return out;
  nbrs(t.c, t.r).forEach(function (n) { var u = UAT[K(n[0], n[1])]; if (u && u.f === t.f && u.type !== 'trans') out.push(u); });
  return out;
}
function supplySources(u) {                                  // 부대 u 옆에서 보급해 줄 수 있는 수송대(아직 행동하지 않은)
  var out = []; if (!u || u.type === 'trans') return out;
  nbrs(u.c, u.r).forEach(function (n) { var t = UAT[K(n[0], n[1])]; if (t && t.f === u.f && t.type === 'trans' && !t.done && !t.status) out.push(t); });
  return out;
}
function supplyMax(t, u) {                                   // 넘길 수 있는 한도 { food, troops, why: 병력이 그만큼인 까닭 }
  var wp = UNIT_TYPES[u.type].weapon, room = Math.max(0, cmdCap(uLeader(u)) - u.troops), spare = Math.max(0, t.troops - 100), m = Math.min(room, spare);
  var why = room <= spare ? '지휘 한도 ' + nf(cmdCap(uLeader(u))) : '수송대에 100명은 남깁니다';
  if (wp && wp !== 'ram') { var have = (t.cargo && t.cargo[wp]) || 0; if (have < m) { m = have; why = '실은 ' + WEAPON_NAMES[wp] + ' ' + nf(have); } }
  return { food: Math.max(0, Math.floor(t.food)), troops: Math.floor(m / 100) * 100, why: why };
}
function cmdSupply(t, u, give) {
  if (!t || !u || t.type !== 'trans' || u.type === 'trans' || t.f !== u.f) return ERR('보급할 수 없는 대상입니다');
  if (t.done) return ERR('수송대가 이미 행동을 마쳤습니다');
  if (t.status) return ERR('수송대가 명령을 들을 수 없습니다');
  if (hdist(t.c, t.r, u.c, u.r) !== 1 || walled(K(t.c, t.r), K(u.c, u.r))) return ERR('옆 칸의 부대에만 보급할 수 있습니다');
  var food = Math.max(0, Math.floor(give.food || 0)), troops = Math.max(0, Math.floor((give.troops || 0) / 100) * 100), mx = supplyMax(t, u);
  if (food > mx.food) return ERR('수송대의 병량이 모자랍니다');
  if (troops > mx.troops) return ERR('병력은 ' + nf(mx.troops) + '명까지 넘길 수 있습니다 (' + mx.why + ')');
  if (!food && !troops) return ERR('넘길 것을 정하세요');
  t.food -= food; u.food += food;
  if (troops) {
    var wp = UNIT_TYPES[u.type].weapon;
    if (wp && wp !== 'ram') t.cargo[wp] -= troops;                       // 무기도 함께 넘어간다
    u.morale = Math.round((u.troops * u.morale + troops * t.morale) / (u.troops + troops));
    u.troops += troops; t.troops -= troops; if (!(u.max >= u.troops)) u.max = u.troops;
  }
  t.done = true; t.ox = -1;
  var sr = { ok: true, food: food, troops: troops }, hb = transHome(t, null);
  if (hb) { t.dest = K(hb.c, hb.r); if (t.aim) delete t.aim; sr.home = hb.id; }      // v0.18.1: 돌아가기로 한 수송대는 보급을 마치면 떠나온 거점으로 행군한다
  return sr;
}

function autoRetreat(u) {
  var nb = nearestOwnBase(u.f, u.c, u.r);
  if (!nb) return;
  var gk = K(nb.c, nb.r);
  var path = longPath(u, function (k) { return k === gk; }, 0, [nb.c, nb.r, 0]);
  if (!path) return;
  var rc = unitReach(u), best = -1;
  for (var i = 0; i < path.length; i++) if (rc.stop[path[i]] && (BAT[path[i]] === undefined || i === path.length - 1)) best = path[i];
  if (best >= 0) { var c = best % W, r = (best - c) / W; unitMove(u, c, r, rc); }
}

/* ---------- 행군(목적지 지정 이동) ---------- */
function marchPath(u, gk) { var gc = gk % W; return longPath(u, function (k) { return k === gk; }, 3000, [gc, (gk - gc) / W, 0], { zoc: 1, shy: u.type === 'trans' }); }      // v0.29: 적 부대 옆을 피하고, 수송대는 남의 성 둘레도 피한다
function marchTurns(u, path) {
  var left = u.done ? 0 : u.mp, turns = 1, t = G.turn;                   // v0.32: 턴마다 그 달의 이동력으로(겨울에 걸치면 더 걸린다)
  for (var i = 0; i < path.length; i++) {
    var mc = stepCost(u, path, i);
    if (mc > left) { turns++; t++; left = uMaxMpAt(u, t); }
    left -= mc;
  }
  return turns;
}
function unitMarch(u) {
  if (u.done || u.dest === undefined || u.dest === null || u.dest < 0) return null;
  if (K(u.c, u.r) === u.dest) { u.dest = -1; return null; }
  var path = marchPath(u, u.dest);
  if (!path) { u.dest = -1; return { ok: false, lost: true }; }
  var rc = unitReach(u), best = -1;
  for (var i = 0; i < path.length; i++) if (rc.stop[path[i]] && (BAT[path[i]] === undefined ? !G.fires[path[i]] : i === path.length - 1)) best = path[i];
  if (best < 0) {
    // 목적지가 바로 옆의 적 거점이면 도착한 것으로 본다(들어갈 수는 없으니 공격은 직접 명령)
    var dc0 = u.dest % W, dr0 = (u.dest - dc0) / W, db0 = baseAt(dc0, dr0);
    if (db0 && db0.owner >= 0 && db0.owner !== u.f && hdist(u.c, u.r, dc0, dr0) <= 1) { u.dest = -1; return { ok: false, front: db0.id }; }
    return null;
  }
  var c = best % W, r = (best - c) / W, dk = u.dest, res = unitMove(u, c, r, rc);
  if (res.ok && (best === dk || res.entered !== undefined || res.captured !== undefined || res.dead)) u.dest = -1;
  else if (res.ok && UMAP[u.id]) {                         // 적 거점 바로 앞에 닿았으면 행군은 여기까지
    var dc1 = dk % W, dr1 = (dk - dc1) / W, db1 = baseAt(dc1, dr1);
    if (db1 && db1.owner >= 0 && db1.owner !== u.f && hdist(u.c, u.r, dc1, dr1) <= 1) { u.dest = -1; res.front = db1.id; }
  }
  return res;
}

/* ---------- v0.18 공격 명령: 적(부대 · 거점)을 찍어 두면 닿을 때까지 턴마다 다가가고, 닿으면 알아서 친다 ----------
   u.aim = { k: 'base' | 'unit', id, n(부대일 때 그 이름) }. 내 차례가 끝날 때(행군하는 부대가 움직인 뒤, 군단보다 먼저) 한 부대씩 aimStep.
   치는 수는 '주는 피해 − 받는 반격'의 기대값이 가장 큰 것(bestStrike). 계략 · 일기토는 걸지 않는다. 출진한 턴에는 거점을 치지 못한다(규칙 그대로).
   대상이 사라지거나(궤멸 · 입성) 내 것이 되거나 협정을 맺으면 명령은 끝난다. 내가 직접 움직이거나 쳐도 명령은 남는다(거두는 것은 aimClear) */
function bestStrike(u, d) {                                // { tac(전법 또는 null = 보통 공격), v(그 수의 기대값) } — 전법은 보통 공격보다 5% 넘게 나을 때만
  var N = attackExpect(u, d), best = null, bv = (N.dealt - N.recv) * 1.05, tl = tacticList(u);
  for (var i = 0; i < tl.length; i++) {
    var tac = tl[i];
    if (u.morale < tac.cost || !tacticTargets(u, tac).some(function (x) { return x.u === d; })) continue;
    var X = tacticExpect(u, d, tac), v = X.dealt - X.recv;
    if (v > bv) { bv = v; best = tac; }
  }
  return { tac: best, v: best ? bv : N.dealt - N.recv };
}
function aimTarget(u) {
  var a = u.aim; if (!a) return null;
  if (a.k === 'base') { var b = G.bases[a.id]; return (b && b.owner >= 0 && b.owner !== u.f && !pactOn(u.f, b.owner)) ? { kind: 'base', b: b, c: b.c, r: b.r } : null; }
  var d = UMAP[a.id]; return (d && d.f !== u.f && !pactOn(u.f, d.f)) ? { kind: 'unit', u: d, c: d.c, r: d.r } : null;
}
function aimName(u) { var a = u.aim; if (!a) return ''; if (a.k === 'base') return G.bases[a.id] ? G.bases[a.id].n : ''; var d = UMAP[a.id]; return d ? uName(d) : (a.n || ''); }
function aimSet(u, t) {                                    // t = { kind: 'base', b } | { kind: 'unit', u }
  var of = t.kind === 'base' ? t.b.owner : (t.kind === 'unit' ? t.u.f : -1);
  if (of < 0 || of === u.f) return ERR('적이 아닙니다');
  var pk = pactOf(u.f, of); if (pk) return ERR(facName(of) + '군과 ' + PACT_NAME[pk.t] + ' 중 — 칠 수 없습니다');
  u.aim = t.kind === 'base' ? { k: 'base', id: t.b.id } : { k: 'unit', id: t.u.id, n: uName(t.u) };
  aimDest(u);
  return { ok: true };
}
function aimClear(u) { if (u.aim) { delete u.aim; u.dest = -1; } }
function aimInRange(u, t) { var d = hdist(u.c, u.r, t.c, t.r); return d >= 1 && d <= uRange(u) && !(d === 2 && shotBlocked(u, t.c, t.r)); }      // v0.35(45)
/* 다가갈 곳(u.dest): 거점이면 그 칸(행군이 성 앞에서 멈춘다), 부대면 그 둘레의 빈 칸 가운데 나와 가까운 곳. 없으면 -1 */
function aimDest(u) {
  var t = aimTarget(u); if (!t) return -1;
  if (t.kind === 'base') { u.dest = K(t.c, t.r); return u.dest; }
  var ns = nbrs(t.c, t.r), best = -1, bd = 1e9, ci = clsIdx(u);
  for (var i = 0; i < ns.length; i++) {
    var c = ns[i][0], r = ns[i][1]; if (!inMap(c, r)) continue;
    var k = K(c, r); if (MC[ci][k] >= 99 || BAT[k] !== undefined || (UAT[k] && UAT[k] !== u)) continue;
    var dd = hdist(u.c, u.r, c, r); if (dd < bd) { bd = dd; best = k; }
  }
  u.dest = best; return best;
}
/* 이번 턴에 닿을 수 있으면 칠 자리로 간다(멀리서 쏘는 부대는 사거리 끝에, 숲 · 구릉을 좋아하고 물은 피한다). 못 닿으면 대상 쪽으로 한 구간 행군한다.
   돌려주는 값은 unitMove 의 결과(움직이지 않았으면 null) */
function aimApproach(u) {
  var t = aimTarget(u); if (!t || u.done || u.status || aimInRange(u, t)) return null;
  var rc = unitReach(u), rg = uRange(u), best = -1, bv = -1e9, k;
  for (k in rc.stop) {
    k = +k; if (BAT[k] !== undefined || G.fires[k]) continue;
    var c = k % W, r = (k - c) / W, d = hdist(c, r, t.c, t.r);
    if (d < 1 || d > rg) continue;
    var tt = terr(c, r), v = (d === rg ? 30 : 0) + (tt === 'f' || tt === 'h' ? 12 : 0) - (WTR[k] && !wet(t.c, t.r) ? 60 : 0) - hdist(u.c, u.r, c, r) * 2;
    if (v > bv) { bv = v; best = k; }
  }
  if (best >= 0) { var bc = best % W, res = unitMove(u, bc, (best - bc) / W, rc); if (res.ok && UMAP[u.id]) u.dest = -1; return res.ok ? res : null; }
  if (aimDest(u) < 0) return null;
  var m = unitMarch(u);                                    // 한 구간. 적 거점 앞에 닿으면 dest 가 풀린다(명령은 남는다)
  return m && m.ok ? m : null;
}
/* v0.29 길을 막는 적: 공격 명령의 대상에 닿지 못했을 때 칠 적 부대.
   막혔다고 보는 때: 갈 길(앞으로 여덟 칸)에 다른 세력의 부대가 서 있거나, 적 부대 바로 옆에 서 있어 더 나아가지 못한다(ZOC). 멀어서 못 닿은 것뿐이면 아무도 치지 않는다.
   고르는 법: 사거리 안의 적 가운데 길 위에 선 것이 먼저, 그다음 바로 옆의 것 — 여럿이면 병력이 적은 쪽. 협정을 맺은 세력은 치지 않는다.
   무리한 싸움은 걸지 않는다(aimReckless) — 받을 피해가 내 병력의 1/3 이상이거나, 줄 피해의 두 배를 넘으면서 내 병력의 2할을 넘을 때(그런 싸움은 직접 명령한다). */
var AIM_RISK = { lose: 1 / 3, trade: 2, tradeLose: 0.2 };
function aimReckless(u, d) { var N = attackExpect(u, d); return N.recv >= u.troops * AIM_RISK.lose || (N.recv > N.dealt * AIM_RISK.trade && N.recv > u.troops * AIM_RISK.tradeLose); }
function aimBlocker(u) {
  var rg = uRange(u), path = u.dest >= 0 ? marchPath(u, u.dest) : null, onPath = {}, blocked = false, i, best = null, bs = 0;
  if (path) for (i = 0; i < Math.min(path.length, 8); i++) { onPath[path[i]] = 1; var pu = UAT[path[i]]; if (pu && pu.f !== u.f) blocked = true; }
  if (!blocked && !(!uHas(u, '돌관') && enemyAdjacent(u.f, u.c, u.r))) return null;
  for (i = 0; i < G.units.length; i++) {
    var d = G.units[i]; if (d.f === u.f || pactOn(u.f, d.f)) continue;
    var dist = hdist(u.c, u.r, d.c, d.r); if (dist < 1 || dist > rg) continue;
    var on = onPath[K(d.c, d.r)] ? 1 : 0; if (!on && dist > 1) continue;
    if (aimReckless(u, d)) continue;
    var sc = on * 1000000 + 500000 - d.troops;
    if (best === null || sc > bs) { best = d; bs = sc; }
  }
  return best;
}
/* 한 부대의 공격 명령을 한 번 수행한다: 다가가고, 닿으면 친다. { moved(unitMove 의 결과), res(친 결과), end('gone' = 대상이 없어짐 · 'done' = 해냄) } */
function aimStep(u) {
  if (!alive(u) || !u.aim) return null;
  var out = {}, me = uName(u), nm = aimName(u), t = aimTarget(u);
  if (!t) { aimClear(u); out.end = 'gone'; logMsg(me + ' — ' + (nm ? josa(nm, '을를') : '대상을') + ' 칠 수 없게 되어 공격 명령을 거둠', u.c, u.r, u.f, 1); return out; }
  if (u.done || u.status) return out;
  if (!aimInRange(u, t)) { var mv = aimApproach(u); if (mv) out.moved = mv; if (!alive(u)) return out; t = aimTarget(u); if (!t) { aimClear(u); out.end = 'gone'; return out; } }
  if (!aimInRange(u, t)) {                                 // v0.29(15): 닿지 못했다 — 길을 막는 적이 있으면 그 부대를 친다(명령은 남는다. 뚫리면 다음 턴에 다시 대상으로 간다)
    var bl = (!u.done && !u.status) ? aimBlocker(u) : null;
    if (bl) {
      var bs0 = bestStrike(u, bl), tg0 = { kind: 'unit', u: bl, c: bl.c, r: bl.r }, bn = uName(bl);
      logMsg(me + ' — 길을 막는 ' + josa(bn, '을를') + ' 침', u.c, u.r, u.f, 1);
      out.res = bs0.tac ? unitTactic(u, bs0.tac, tg0) : unitAttack(u, tg0); out.blocker = bn;
    }
    return out;
  }
  if (u.done) return out;
  if (t.kind === 'base') { if (justOut(u)) return out; out.res = unitAttack(u, { kind: 'base', b: t.b, c: t.c, r: t.r }); }
  else { var bs = bestStrike(u, t.u), tg = { kind: 'unit', u: t.u, c: t.c, r: t.r }; out.res = bs.tac ? unitTactic(u, bs.tac, tg) : unitAttack(u, tg); }
  if (alive(u) && u.aim && !aimTarget(u)) { aimClear(u); out.end = 'done'; logMsg(me + ' — ' + (nm ? josa(nm, '을를') : '대상을') + ' 쳐서 공격 명령을 마침', u.c, u.r, u.f, 1); }
  return out;
}

/* 출진 전에 목적지까지 걸릴 턴 수를 재 본다: 실제로 나가게 될 성 밖 칸에서 출발하는 임시 부대로 잰다.
   돌려주는 값은 '출진한 턴을 포함해 몇 턴째에 닿는가'. 길이 없으면 0 */
function deployEta(b, type, ids, destKey) {
  if (!ids.length) return 0;
  var dc = destKey % W, dr = (destKey - dc) / W, spot = deploySpot(b, { c: dc, r: dr });
  if (!spot) return 0;
  if (K(spot[0], spot[1]) === destKey) return 1;
  var tmp = { id: -1, f: b.owner, c: spot[0], r: spot[1], type: type, off: ids, troops: 1000, done: false, mp: 0 };
  tmp.mp = uMaxMp(tmp);
  var path = marchPath(tmp, destKey);
  return path ? marchTurns(tmp, path) : 0;
}

/* ---------- 자동 추천: 그 일을 가장 잘하는 무장 ---------- */
function statSum(o) { return o.ldr + o.war + o.int + o.pol + o.cha; }
function autoValue(kind, b, os, ctx) {
  var v = 0, i, t = 0;
  for (i = 0; i < os.length; i++) t += statSum(os[i]);
  if (kind === 'develop') { v = 60 + Math.round((bestOf(os, 'pol') + sumOthers(os, 'pol') * 0.5) * 0.6); if (anyHas(os, '토목')) v *= 2; }
  else if (kind === 'draft') v = draftAmount(b, os) + (anyHas(os, '덕치') ? 150 : 0);
  else if (kind === 'patrol') { v = Math.round(5 + Math.max(bestOf(os, 'war'), bestOf(os, 'ldr')) / 9 + (os.length - 1) * 2); if (anyHas(os, '기강')) v *= 2; v *= 10; }
  else if (kind === 'train') v = Math.round(8 + bestOf(os, 'ldr') / 8 + (os.length - 1) * 2) * 10;
  else if (kind === 'produce') { if (ctx && (ctx.kind === 'ram' || SHIPS[ctx.kind])) v = anyHas(os, '장인') ? 1000 : (os.length > 1 ? -1 : 0); else v = produceAmount(b, ctx.kind, os); }
  else if (kind === 'search') v = (25 + os[0].pol * 0.35 + os[0].cha * 0.15) * (os[0].sk === '안목' ? 2 : 1) * 10;
  else if (kind === 'recruit') v = recruitChance(b, os[0], ctx.target) * 10;
  else if (kind === 'merge') v = 0;
  return v - t * 0.001;                       // 같은 효과면 능력이 낮은 무장을 쓴다
}
function autoPick(kind, b, ctx, max, cands) {
  cands = cands || idleOfficers(b); max = max || 1;
  var chosen = [], cur = -1e9;
  while (chosen.length < max) {
    var bi = -1, bv = cur + (chosen.length ? 0.5 : 0);   // 덧붙여도 이득이 없으면 더 넣지 않는다
    for (var i = 0; i < cands.length; i++) {
      if (chosen.indexOf(cands[i]) >= 0) continue;
      var v = autoValue(kind, b, chosen.concat([cands[i]]), ctx);
      if (v > bv) { bv = v; bi = i; }
    }
    if (bi < 0) break;
    chosen.push(cands[bi]); cur = bv;
  }
  return chosen.map(function (o) { return o.id; });
}
/* 출진 편성 추천: 병과에 맞는 주장 + 도움이 되는 부장 */
function teamScore(type, os, want) {
  var L = os[0], idx = APT_IDX[type], apt = 'B', i;
  if (type === 'trans') return 300 - (L.war * 0.55 + L.ldr * 0.45) - (isLord(L) ? 100 : 0);
  if (idx !== undefined) { apt = 'C'; for (i = 0; i < os.length; i++) { var a = os[i].apt.charAt(idx); if (APT_RANK[a] > APT_RANK[apt]) apt = a; } }
  var atk = L.war * (1 - DEPUTY_K) + bestOf(os, 'war') * DEPUTY_K, def = L.ldr * (1 - DEPUTY_K) + bestOf(os, 'ldr') * DEPUTY_K;
  var v = (atk + def) * APT_MUL[apt] * (0.55 + 0.45 * Math.min(1, cmdCap(L) / Math.max(1000, want)));
  v += bestOf(os, 'int') * 0.12;
  for (i = 0; i < os.length; i++) if (os[i].sk && AUTO_WAR_SKILLS.indexOf(os[i].sk) >= 0) v += 6;
  if (isLord(L)) v *= 0.93;
  return v;
}
var AUTO_WAR_SKILLS = ['돌관', '만부', '쌍절', '맹위', '창술', '극술', '궁술', '기마', '맹진', '명궁', '호통', '연격', '강골', '견수', '결사', '전광', '귀순', '경장', '험로', '생포', '파성', '천기', '권모', '원모', '혜안', '평심', '선견', '응수', '파급', '숙려', '염제', '열화', '절량'];
function autoTeam(b, type, want) {
  var cands = idleOfficers(b), best = null, bv = -1e9, i;
  for (i = 0; i < cands.length; i++) { var v = teamScore(type, [cands[i]], want); if (v > bv) { bv = v; best = cands[i]; } }
  if (!best) return [];
  var team = [best];
  if (type === 'trans') return [best.id];
  while (team.length < 3) {
    var bi = null, gain = bv * 1.012;                 // 1.2% 넘게 좋아질 때만 부장을 붙인다
    for (i = 0; i < cands.length; i++) {
      if (team.indexOf(cands[i]) >= 0 || isLord(cands[i])) continue;
      var v2 = teamScore(type, team.concat([cands[i]]), want) - statSum(cands[i]) * 0.002;
      if (v2 > gain) { gain = v2; bi = cands[i]; }
    }
    if (!bi) break;
    team.push(bi); bv = teamScore(type, team, want);
  }
  return team.map(function (o) { return o.id; });
}

/* ---------- 전투 ---------- */
/* 주사위를 뺀 피해(v0.9.1) — dmgUU 가 여기에 0.92~1.08 을 곱한다. 창의 '예상'과 전법의 기대값(tacticExpect)이 이 값을 쓴다 */
/* ---------- 지형이 싸움에 미치는 것(v0.15) ----------
   치는 부대 a 가 맞는 부대 d 에게 주는 피해에 곱해지는 값들. ranged = 두 칸 밖에서 쏘는가. 화면도 이것으로 내역을 적는다 */
function elevOf(c, r) { return ELV[r * W + c]; }
function elevDiff(a, d) { return clamp(ELV[a.r * W + a.c] - ELV[d.r * W + d.c], -ELEV_K.max, ELEV_K.max); }
/* v0.45 물 위의 싸움: 배끼리는 물고 물린다(몽충 → 누선 → 주가 → 몽충) · 배에서 뭍의 적을 치기는 어렵다(누선은 덜하다) · 뭍에서 물 위의 적은 쏘는 수밖에 없다 */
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
function terrMods(a, d, ranged) {
  var out = [], td = terr(d.c, d.r), ta = terr(a.c, a.r), T = TERR_K;
  if (td === 'f' || td === 'h') out.push({ k: TERRAIN_NAME[td] + '의 적', m: T.cover });
  if (ranged && td === 'f') out.push({ k: '숲 속으로 쏨', m: T.forestShot });
  navMods(a, d, ranged, out);                                    // v0.45: 배와 배 · 배와 뭍
  if (UNIT_TYPES[a.type].cls === 'horse' && !ranged) {
    if (ta === 'f' || ta === 'h' || td === 'f' || td === 'h') out.push({ k: '기병 · 험한 땅', m: T.cavRough });
    else if (ta === 'p' && td === 'p') out.push({ k: '기병 · 평지', m: T.cavPlain });
  }
  var dh = elevDiff(a, d);
  if (dh) out.push({ k: dh > 0 ? '높은 곳에서' : '낮은 곳에서', m: 1 + ELEV_K.step * dh, dh: dh });
  if (rlFace(a, d)) out.push({ k: '원수를 만남', m: REL_K.rage, rl: 1 });      // v0.49
  return out;
}
function terrMul(a, d, ranged) { var ms = terrMods(a, d, ranged), x = 1; for (var i = 0; i < ms.length; i++) x *= ms[i].m; return x; }
/* 옛 저장: 못 가는 칸(넓어진 산)에 서 있는 부대를 가장 가까운 갈 수 있는 빈 칸으로 옮긴다 → 옮긴 부대들 */
function terrainFix() {
  var moved = [];
  for (var i = 0; i < G.units.length; i++) {
    var u = G.units[i], k0 = u.r * W + u.c;
    if (MC[0][k0] < 99) continue;
    var seen = {}, q = [[u.c, u.r]], hit = null, n = 0; seen[k0] = 1;
    while (q.length && !hit && n < 4000) {
      var p = q.shift(), ns = nbrs(p[0], p[1]); n++;
      for (var j = 0; j < ns.length && !hit; j++) { var nk = ns[j][1] * W + ns[j][0]; if (seen[nk]) continue; seen[nk] = 1; if (MC[0][nk] < 99 && !UAT[nk] && BAT[nk] === undefined) hit = ns[j]; else q.push(ns[j]); }
    }
    if (hit) { placeUnit(u, hit[0], hit[1]); moved.push(u); }
  }
  return moved;
}

function dmgBase(a, d, mult, ranged) {
  var x = 620 * Math.pow(uAtk(a) / Math.max(10, uDef(d)), 0.9) * troopFactor(a.troops) * mult;
  x *= typeMul(a, d, ranged);
  x *= terrMul(a, d, ranged);                                  // v0.15: 지형 · 높낮이 · 병과
  x *= techMul(a, d);                                          // v0.31: 기술 연구
  if (d.status === 'confuse') x *= 1.25;
  return x;
}
function dmgUU(a, d, mult, ranged) {
  var x = dmgBase(a, d, mult, ranged);
  x *= 0.92 + rnd() * 0.16;
  return Math.max(30, Math.round(x));
}
function baseDefVal(b) {
  var os = baseOfficers(b), l = Math.max(50, bestOf(os, 'ldr'));
  return l * (b.kind === 'gate' ? 1.6 : 1.3) * (0.7 + 0.3 * b.dur / b.maxDur) * govK(b, 'ldr') * (gpHas(b, 'wall') ? GRAND_K.def : 1);      // v0.30 태수의 통솔
}
function dmgUB(a, b) {
  var x = 620 * Math.pow(uAtk(a) / baseDefVal(b), 0.9) * troopFactor(a.troops) * uBody(a, 'vsBase') * (0.92 + rnd() * 0.16);
  return Math.max(20, Math.round(x));
}
function durDmgUB(a) {
  var x = (uAtk(a) * 1.2 + 40) * troopFactor(a.troops) * uBody(a, 'siege');
  if (uHas(a, '파성')) x *= 1.5;
  return Math.round(x);
}
function dmgBU(b, u) {
  var os = baseOfficers(b), w = Math.max(50, bestOf(os, 'war'));
  var x = 620 * Math.pow(w / Math.max(10, uDef(u)), 0.9) * troopFactor(b.troops) * 0.5 * (0.92 + rnd() * 0.16);
  if (uHas(u, '강골')) x *= 0.65;
  return Math.max(20, Math.round(x));
}
function defMods(d, dmg, kind) {
  if (campOf(d)) dmg *= WAR_K.campDef;                              // v0.35(43): 진 안의 부대
  if (kind === 'normal' && uHas(d, '강골')) dmg *= 0.65;
  if (kind === 'tactic' && uHas(d, '견수')) dmg *= 0.7;
  if (uHas(d, '결사') && d.troops <= d.max * 0.3) dmg *= 0.5;
  return Math.round(dmg);
}
function afterHit(a, d, dealt) {
  addMerit(a, Math.round(dealt / 25));
  if (uHas(a, '귀순') && UMAP[a.id]) a.troops = Math.min(a.max, a.troops + Math.round(dealt * 0.1));
  if (uHas(a, '호통') && UMAP[d.id]) d.morale = Math.max(0, d.morale - 10);
}
function alive(u) { return !!UMAP[u.id]; }
function setStatus(u, st, turns) { if (!alive(u)) return; u.status = st; u.stT = turns; u.stSkip = -1; }
/* 상태 이상(혼란·허보)으로 잃는 차례 수 — 지금부터 셈. 지금 건너뛰고 있는 차례가 있으면 그것까지 넣는다. 0 이면 '다음 차례에 풀린다'(그때까지는 아직 걸려 있다) */
function statusLeft(u) { return u.status ? (u.stT || 0) + (u.stSkip === G.turn ? 1 : 0) : 0; }
function statusName(st) { return st === 'confuse' ? '혼란' : (st === 'rumor' ? '허보' : ''); }
function unitOnFire(u) { return !!G.fires[K(u.c, u.r)]; }
function setFire(c, r, turns) {
  var t = terr(c, r);
  if (wet(c, r)) { if (!UAT[K(c, r)]) return false; }                  // v0.45: 물 위에서는 배가 탄다(배가 없으면 붙을 것이 없다)
  else if (t === 's' || t === 'm' || t === 'x') return false;
  if (BAT[K(c, r)] !== undefined) return false;
  G.fires[K(c, r)] = Math.max(G.fires[K(c, r)] || 0, turns);
  return true;
}

/* 일기토: 근접전에서 낮은 확률로 벌어지는 자동 판정 */
/* ====================== 대결(v0.13): 일기토 · 설전 ======================
   판 S = { kind, a, d(두 사람: id · n · st 능력 · rd 읽는 능력 · hp · max · mom 기세 · last 지난 수), round, max, over, win('a' | 'd' | 'draw'), ko, log[합의 기록], plan, hint }
   규칙은 여기서 끝난다 — 화면(src/duel.js)은 수를 고르게 하고 결과를 그려 보일 뿐이다. 숫자는 data.js 의 DUEL_K · DUEL_KIND */
var DUEL_DEFER = false;                                            // 켜져 있으면 싸움터의 일기토를 여기서 끝내지 않고 판만 만들어 돌려준다(res.duelS) — 사람이 수를 고른다
function duelSide(o, K, hp) { return { id: o.id, n: o.n, st: Math.max(1, o[K.stat]), rd: o[K.read], hp: hp, max: hp, mom: 0, last: null }; }
function duelNew(kind, A, D, opt) {
  var K = DUEL_KIND[kind], o = opt || {};
  return { kind: kind, a: duelSide(A, K, o.hpA || DUEL_K.hp), d: duelSide(D, K, o.hpD || DUEL_K.hp), round: 0, max: o.rounds || DUEL_K.rounds, over: false, win: null, ko: false, log: [], plan: null, hint: null };
}
function duelOther(side) { return side === 'a' ? 'd' : 'a'; }
/* AI 가 수를 고를 때의 무게. 일기토는 성미(무력이 지력보다 높을수록 거칠다)와 형세, 설전은 고르게 — 둘 다 상대가 지난 합에 낸 수를 이기는 수에 조금 더 건다 */
function duelWeights(S, side) {
  var K = DUEL_KIND[S.kind], me = S[side], op = S[duelOther(side)], o = off(me.id), w = {}, i, ids = K.order;
  if (S.kind === 'duel') {
    var bold = clamp((o.war - o.int) / 40, -1, 1);
    w.atk = 40 + 10 * bold; w.sp = 30 + 10 * bold; w.def = 30 - 20 * bold;
    if (me.hp < me.max * 0.35) w.sp += 20;                           // 몰리면 크게 건다
    if (me.mom >= 2) w.atk += 10;                                   // 기세를 탔으면 몰아친다
  } else for (i = 0; i < ids.length; i++) w[ids[i]] = 34;
  for (i = 0; i < ids.length; i++) {
    if (op.last && K.moves[ids[i]].beats === op.last) w[ids[i]] += 15;
    if (me.last === ids[i]) w[ids[i]] -= 8;                          // 같은 수를 거듭 내지는 않으려 한다
    if (w[ids[i]] < 5) w[ids[i]] = 5;
  }
  return w;
}
function duelPick(S, side) {
  var w = duelWeights(S, side), ids = DUEL_KIND[S.kind].order, tot = 0, i;
  for (i = 0; i < ids.length; i++) tot += w[ids[i]];
  var x = rnd() * tot;
  for (i = 0; i < ids.length; i++) { x -= w[ids[i]]; if (x < 0) return ids[i]; }
  return ids[ids.length - 1];
}
/* side 가 상대의 기색을 맞게 읽을 확률(%) */
function duelRead(S, side) { var me = S[side], op = S[duelOther(side)]; return Math.round(clamp(DUEL_K.readBase + (me.rd - op.rd) * DUEL_K.readK, DUEL_K.readLo, DUEL_K.readHi)); }
/* 다음 합을 준비한다: 사람이 두지 않는 쪽의 수를 미리 정하고(S.plan), 사람(human = 'a' | 'd' | null)에게 보일 기색(S.hint = { move, p })을 만든다 */
function duelPlan(S, human) {
  if (S.over) return null;
  S.plan = { a: human === 'a' ? null : duelPick(S, 'a'), d: human === 'd' ? null : duelPick(S, 'd') };
  S.hint = null;
  if (human) {
    var real = S.plan[duelOther(human)], p = duelRead(S, human), show = real;
    if (!(rnd() * 100 < p)) { var others = DUEL_KIND[S.kind].order.filter(function (m) { return m !== real; }); show = others[Math.floor(rnd() * others.length)]; }
    S.hint = { move: show, p: p };
  }
  return S.plan;
}
function duelDmg(from, to, mult) { return Math.max(1, Math.round(DUEL_K.base * Math.pow(from.st / to.st, DUEL_K.pow) * mult * (1 + DUEL_K.mom * from.mom) * (0.88 + rnd() * 0.24))); }
/* 한 합을 치른다. ma · md = 두 사람의 수. 돌려주는 값 = 그 합의 기록 { n, ma, md, win('a' | 'd' | null), how, toA, toD(받은 피해), heal, hpA, hpD } */
function duelStep(S, ma, md) {
  if (S.over) return null;
  var K = DUEL_KIND[S.kind], A = S.a, D = S.d, MA = K.moves[ma], MD = K.moves[md];
  if (!MA || !MD) return null;
  var R = { n: S.round + 1, ma: ma, md: md, win: null, how: '', toA: 0, toD: 0, heal: 0 };
  if (ma === md) {
    var T = MA.tie; R.how = T[0];
    if (T[0] === 'both') { R.toD = duelDmg(A, D, T[1]); R.toA = duelDmg(D, A, T[1]); }
    else if (T[0] === 'rest') { R.heal = T[1]; A.hp = Math.min(A.max, A.hp + T[1]); D.hp = Math.min(D.max, D.hp + T[1]); }
    else { var pa = Math.pow(A.st, 3) / (Math.pow(A.st, 3) + Math.pow(D.st, 3)); if (rnd() < pa) { R.win = 'a'; R.toD = duelDmg(A, D, T[1]); } else { R.win = 'd'; R.toA = duelDmg(D, A, T[1]); } }
  } else if (MA.beats === md) { R.win = 'a'; R.how = 'beat'; R.toD = duelDmg(A, D, MA.mult * (MD.lose || 1)); }
  else { R.win = 'd'; R.how = 'beat'; R.toA = duelDmg(D, A, MD.mult * (MA.lose || 1)); }
  A.hp -= R.toA; D.hp -= R.toD;
  if (R.win === 'a') { A.mom = Math.min(DUEL_K.momMax, A.mom + 1); D.mom = 0; } else if (R.win === 'd') { D.mom = Math.min(DUEL_K.momMax, D.mom + 1); A.mom = 0; }
  A.last = ma; D.last = md; S.round++; S.plan = null; S.hint = null;
  if (A.hp <= 0 || D.hp <= 0) {                                      // 쓰러졌다. 둘 다 쓰러지면 덜 깎인 쪽이 이긴다
    S.over = true; S.ko = true;
    S.win = A.hp <= 0 && D.hp <= 0 ? (A.hp === D.hp ? 'draw' : (A.hp > D.hp ? 'a' : 'd')) : (A.hp <= 0 ? 'd' : 'a');
    if (S.win === 'draw') S.ko = false;
    if (A.hp < 0) A.hp = 0; if (D.hp < 0) D.hp = 0;
  } else if (S.round >= S.max) {                                     // 판정: 남은 힘의 비율
    var ra = A.hp / A.max * 100, rd = D.hp / D.max * 100;
    S.over = true; S.win = Math.abs(ra - rd) < DUEL_K.drawGap ? 'draw' : (ra > rd ? 'a' : 'd');
  }
  R.hpA = A.hp; R.hpD = D.hp; S.log.push(R);
  return R;
}
function duelAuto(S) { var n = 0; while (!S.over && n++ < 99) { var p = duelPlan(S, null); duelStep(S, p.a, p.d); } return S; }

/* ---------- 싸움터의 일기토 ---------- */
function duelBattleOk(a, d) { return alive(a) && alive(d) && hdist(a.c, a.r, d.c, d.r) === 1 && a.f !== d.f; }
function tryDuel(a, d, res) {
  if (!duelBattleOk(a, d)) return;
  var la = uLeader(a), ld = uLeader(d);
  if (la.war < DUEL_K.minWar || ld.war < DUEL_K.minWar || !chance(DUEL_K.rate)) return;
  duelBattle(a, d, res);
}
/* 두 부대의 주장이 일기토를 벌인다. DUEL_DEFER 가 켜져 있으면 판만 만들어 res.duelS 로 돌려준다(끝나면 화면이 duelFinish 를 부른다) */
function duelBattle(a, d, res) {
  var S = duelNew('duel', uLeader(a), uLeader(d));
  S.ua = a.id; S.ud = d.id;
  if (DUEL_DEFER) { res.duelS = S; return S; }
  duelAuto(S); duelFinish(S, res);
  res.duelRec = duelRecOf(S);                                        // 화면이 처음부터 다시 그려 보일 수 있게(저장되지 않는다)
  return S;
}
function duelRecOf(S) { return { kind: S.kind, a: { id: S.a.id, st: S.a.st, max: S.a.max }, d: { id: S.d.id, st: S.d.st, max: S.d.max }, log: S.log, win: S.win, ko: S.ko, max: S.max }; }
/* 끝난 일기토의 결과를 부대에 입힌다(한 번만). res 가 있으면 res.duel 에 요약을 붙이고, 부대가 무너졌으면 res.killed · res.selfDead 도 */
function duelFinish(S, res) {
  if (!S || !S.over || S.done || S.kind !== 'duel') return null;
  S.done = true;
  var a = UMAP[S.ua], d = UMAP[S.ud], la = off(S.a.id), ld = off(S.d.id), out = { a: la.n, d: ld.n, win: S.win === 'a', draw: S.win === 'draw', ko: S.ko, rounds: S.round, loss: 0 };
  if (res) res.duel = out;
  if (!a || !d) return out;                                          // 그사이 부대가 사라졌다(일어나지 않아야 하지만 멈추지는 않는다)
  if (S.win === 'draw') {
    la.merit += DUEL_K.drawMerit; ld.merit += DUEL_K.drawMerit; rlAdd(la, ld, REL_K.duel);      // v0.49: 맞수
    logMsg('일기토! ' + la.n + ' 대 ' + ld.n + ' — ' + S.round + '합을 겨루고 비김', d.c, d.r, -1, (a.f === G.player || d.f === G.player) ? 2 : 0);
    return out;
  }
  var Wn = S.win === 'a' ? a : d, Ls = S.win === 'a' ? d : a, wl = S.win === 'a' ? la : ld;
  out.loss = Math.round(Ls.troops * (S.ko ? DUEL_K.koLoss : DUEL_K.loss));
  Ls.morale = Math.max(0, Ls.morale - (S.ko ? DUEL_K.koMor : DUEL_K.morLose)); Wn.morale = Math.min(100, Wn.morale + DUEL_K.morWin);
  wl.merit += DUEL_K.merit;
  logMsg('일기토! ' + la.n + ' 대 ' + ld.n + ' — ' + wl.n + (S.ko ? ' 승(' + S.round + '합 만에 쓰러뜨림)' : ' 승'), d.c, d.r, -1, (a.f === G.player || d.f === G.player) ? 2 : 0);
  var dead = hurtUnit(Ls, out.loss, Wn.f, Wn);
  if (dead) { if (res) { if (Ls === a) res.selfDead = true; else res.killed = true; } }
  else if (S.ko && !uHas(Ls, '혜안') && !uHas(Ls, '평심')) { setStatus(Ls, 'confuse', DUEL_K.koTurns); out.confused = true; }
  return out;
}
/* ---------- 일기토 신청(v0.13) ---------- */
function challengeTargets(u) {
  var out = [], ns = nbrs(u.c, u.r);
  for (var i = 0; i < ns.length; i++) { var o = UAT[K(ns[i][0], ns[i][1])]; if (o && o.f !== u.f && !o.status && !pactOn(u.f, o.f)) out.push({ kind: 'unit', u: o, c: o.c, r: o.r }); }
  return out;
}
function challengeChance(u, d) {                                    // 상대가 응할 확률(%)
  var la = uLeader(u), ld = uLeader(d), bold = ld.war >= 85 && ld.int < 70;
  return Math.round(clamp(DUEL_K.accBase + (ld.war - la.war) * DUEL_K.accK + (bold ? DUEL_K.accBold : 0), 5, 95));
}
function challengeRoll(u, d) { return omenRoll('duel|' + u.id + '|' + d.id); }      // 미리 정해 둔 결과(턴마다): 같은 턴에 다시 물어도 같다
/* ---------- AI 가 걸어오는 일기토(v0.16) ---------- */
function duelAskOk(x) { var a = UMAP[x.a], d = UMAP[x.d]; return !!a && !!d && duelBattleOk(a, d) && !a.status && !d.status && d.f === G.player; }
function duelAsks() { return G.asks ? G.asks.filter(duelAskOk) : []; }
function aiWantsDuel(u, d) {
  if (!duelBattleOk(u, d) || d.status || u.status || u.morale < DUEL_K.ask + DUEL_K.aiMorale || pactOn(u.f, d.f)) return false;
  var la = uLeader(u), ld = uLeader(d);
  return la.war >= DUEL_K.aiMinWar && la.war - ld.war >= DUEL_K.aiLead && ld.war >= DUEL_K.minWar;
}
/* AI 부대 u 가 d 에게 일기토를 건다 → 행동을 썼으면 true */
function aiChallenge(u, d) {
  if (d.f === G.player && !G.aiOnly) {
    if (!G.asks) G.asks = [];
    for (var i = 0; i < G.asks.length; i++) if (G.asks[i].d === d.id || G.asks[i].a === u.id) return false;      // 한 부대에는 한 번에 하나만
    u.morale -= DUEL_K.ask; u.done = true; u.ox = -1;
    G.asks.push({ a: u.id, d: d.id, turn: G.turn });
    logMsg(facName(u.f) + '군 ' + josa(uLeader(u).n, '이가') + ' ' + uLeader(d).n + '에게 일기토를 걸어왔다', d.c, d.r, G.player, 2);
    ev({ t: 'ask', f: u.f, id: u.id, c: u.c, r: u.r, tc: d.c, tr: d.r, name: uName(u), tname: uName(d), tf: d.f });
    return true;
  }
  var r = unitChallenge(u, { kind: 'unit', u: d, c: d.c, r: d.r });
  return !!(r && r.ok);
}
/* 걸어온 일기토에 답한다. yes → 겨룰 판(res.duelS)을 돌려준다 — 화면이 겨루고 duelFinish(S, res) 로 맺는다. no → 내 부대의 기력이 내린다 */
function duelAskAnswer(aid, did, yes) {
  var L = G.asks || [], i = -1;
  for (var j = 0; j < L.length; j++) if (L[j].a === aid && L[j].d === did) i = j;
  if (i < 0) return ERR('그런 신청이 없습니다');
  var x = L[i]; L.splice(i, 1);
  if (!duelAskOk(x)) return ERR('이제는 겨룰 수 없습니다 — 두 부대가 떨어졌거나 흩어졌습니다');
  var a = UMAP[aid], d = UMAP[did];
  if (!yes) {
    d.morale = Math.max(0, d.morale - DUEL_K.refuse);
    logMsg(josa(uLeader(d).n, '이가') + ' ' + uLeader(a).n + '의 일기토를 받지 않음 (기력 -' + DUEL_K.refuse + ')', d.c, d.r, G.player, 0);
    return { ok: true, accepted: false, mor: DUEL_K.refuse };
  }
  var res = { ok: true, kind: 'challenge', accepted: true, asked: true, c: d.c, r: d.r, ac: a.c, ar: a.r, tname: uName(d) };
  var keep = DUEL_DEFER; DUEL_DEFER = true; duelBattle(a, d, res); DUEL_DEFER = keep;
  return res;
}
/* 차례를 넘길 때: 답하지 않은 신청은 응하지 않은 것으로 친다 */
function duelAsksLapse() {
  if (!G.asks || !G.asks.length) return 0;
  var L = duelAsks(), n = 0;
  for (var i = 0; i < L.length; i++) { var r = duelAskAnswer(L[i].a, L[i].d, false); if (r.ok) n++; }
  G.asks = [];
  return n;
}
function unitChallenge0(u, t) {
  if (u.done) return ERR('이미 행동을 마쳤습니다');
  if (u.status) return ERR('명령을 내릴 수 없는 부대입니다');
  var d = t && t.u;
  if (!d || !duelBattleOk(u, d)) return ERR('옆에 붙은 적 부대에만 걸 수 있습니다');
  if (d.status) return ERR('어지러운 부대는 응할 수 없습니다');
  if (u.morale < DUEL_K.ask) return ERR('기력이 부족합니다 (' + DUEL_K.ask + ' 필요)');
  var p = challengeChance(u, d), yes = challengeRoll(u, d) < p;
  u.morale -= DUEL_K.ask; u.done = true; u.ox = -1;
  var res = { ok: true, kind: 'challenge', c: d.c, r: d.r, ac: u.c, ar: u.r, tname: uName(d), p: p, accepted: yes };
  if (!yes) { d.morale = Math.max(0, d.morale - DUEL_K.refuse); res.mor = DUEL_K.refuse; logMsg(uLeader(u).n + '의 일기토 신청을 ' + josa(uLeader(d).n, '이가') + ' 받지 않음', d.c, d.r, -1, 0); return res; }
  duelBattle(u, d, res);
  return res;
}
/* ---------- 싸움터의 설전(v0.31) ---------- */
function uTalker(u) { var ms = uMembers(u), b = ms[0]; for (var i = 1; i < ms.length; i++) if (ms[i].int > b.int) b = ms[i]; return b; }      // 부대에서 말로 나설 사람(지력 으뜸)
function debateTargets(u) { return challengeTargets(u); }
function debateChance(u, d) { return Math.round(clamp(TALK_K.accBase + (uTalker(d).int - uTalker(u).int) * TALK_K.accK, 5, 95)); }      // 상대가 응할 확률(%)
function debateRoll(u, d) { return omenRoll('talk|' + u.id + '|' + d.id); }
/* 두 부대의 말 잘하는 사람이 겨룬다. DUEL_DEFER 가 켜져 있으면 판만 만들어 res.duelS 로 돌려준다(끝나면 화면이 debateFinish 를 부른다) */
function debateBattle(a, d, res) {
  var S = duelNew('talk', uTalker(a), uTalker(d));
  S.ua = a.id; S.ud = d.id; S.bt = 1;                                  // bt: 싸움터의 설전
  if (DUEL_DEFER) { res.duelS = S; return S; }
  duelAuto(S); debateFinish(S, res);
  res.duelRec = duelRecOf(S);
  return S;
}
/* 끝난 설전의 결과를 부대에 입힌다(한 번만) → res.duel = { a, d, win, draw, ko, talk: 1, mor(진 부대가 잃은 기력), confused } */
function debateFinish(S, res) {
  if (!S || !S.over || S.done || S.kind !== 'talk' || !S.bt) return null;
  S.done = true;
  var a = UMAP[S.ua], d = UMAP[S.ud], la = off(S.a.id), ld = off(S.d.id), out = { a: la.n, d: ld.n, win: S.win === 'a', draw: S.win === 'draw', ko: S.ko, rounds: S.round, talk: 1, mor: 0, loss: 0 };
  if (res) res.duel = out;
  if (!a || !d) return out;
  var mine = (a.f === G.player || d.f === G.player) ? 2 : 0;
  if (S.win === 'draw') {
    la.merit += TALK_K.drawMerit; ld.merit += TALK_K.drawMerit; rlAdd(la, ld, REL_K.duel);
    logMsg('설전! ' + la.n + ' 대 ' + ld.n + ' — ' + S.round + '논을 겨루고 비김', d.c, d.r, -1, mine);
    return out;
  }
  var Wn = S.win === 'a' ? a : d, Ls = S.win === 'a' ? d : a, wl = S.win === 'a' ? la : ld;
  out.mor = S.ko ? TALK_K.koMor : TALK_K.morLose;
  Ls.morale = Math.max(0, Ls.morale - out.mor); Wn.morale = Math.min(100, Wn.morale + TALK_K.morWin);
  wl.merit += TALK_K.merit;
  logMsg('설전! ' + la.n + ' 대 ' + ld.n + ' — ' + wl.n + (S.ko ? ' 승(말문을 막음)' : ' 승'), d.c, d.r, -1, mine);
  if (!uHas(Ls, '혜안') && !uHas(Ls, '평심') && (S.ko || chance(TALK_K.conf))) { setStatus(Ls, 'confuse', TALK_K.confTurns); out.confused = true; }
  return out;
}
function unitDebate0(u, t) {
  if (u.done) return ERR('이미 행동을 마쳤습니다');
  if (u.status) return ERR('명령을 내릴 수 없는 부대입니다');
  var d = t && t.u;
  if (!d || !duelBattleOk(u, d)) return ERR('옆에 붙은 적 부대에만 걸 수 있습니다');
  if (d.status) return ERR('어지러운 부대는 응할 수 없습니다');
  if (u.morale < TALK_K.ask) return ERR('기력이 부족합니다 (' + TALK_K.ask + ' 필요)');
  var p = debateChance(u, d), yes = debateRoll(u, d) < p;
  u.morale -= TALK_K.ask; u.done = true; u.ox = -1;
  var res = { ok: true, kind: 'debate', c: d.c, r: d.r, ac: u.c, ar: u.r, tname: uName(d), p: p, accepted: yes };
  if (!yes) { d.morale = Math.max(0, d.morale - TALK_K.refuse); res.mor = TALK_K.refuse; logMsg(uTalker(u).n + '의 설전을 ' + josa(uTalker(d).n, '이가') + ' 받지 않음', d.c, d.r, -1, 0); return res; }
  debateBattle(u, d, res);
  return res;
}
function unitDebate(u, t) { var pe = pactErr(u, t); if (pe) return pe; var f = u.f, n = uName(u), ac = u.c, ar = u.r, tf = actTargetF(t); return actEv(u, t, unitDebate0(u, t), f, n, ac, ar, tf, -1); }
/* AI 가 거는 설전. 내 부대에 걸면 내 차례에 답한다(G.talks) */
function talkAskOk(x) { var a = UMAP[x.a], d = UMAP[x.d]; return !!a && !!d && duelBattleOk(a, d) && !a.status && !d.status && d.f === G.player; }
function talkAsks() { return G.talks ? G.talks.filter(talkAskOk) : []; }
function aiWantsTalk(u, d) {
  if (!duelBattleOk(u, d) || d.status || u.status || u.morale < TALK_K.ask + TALK_K.aiMorale || pactOn(u.f, d.f)) return false;
  var la = uTalker(u), ld = uTalker(d);
  return la.int >= TALK_K.aiMinInt && la.int - ld.int >= TALK_K.aiLead;
}
function aiDebate(u, d) {
  if (d.f === G.player && !G.aiOnly) {
    var i, A = G.asks || [];
    if (!G.talks) G.talks = [];
    for (i = 0; i < G.talks.length; i++) if (G.talks[i].d === d.id || G.talks[i].a === u.id) return false;      // 한 부대에는 한 번에 하나만
    for (i = 0; i < A.length; i++) if (A[i].d === d.id || A[i].a === u.id) return false;                          // 일기토 신청이 걸려 있어도
    u.morale -= TALK_K.ask; u.done = true; u.ox = -1;
    G.talks.push({ a: u.id, d: d.id, turn: G.turn });
    logMsg(facName(u.f) + '군 ' + josa(uTalker(u).n, '이가') + ' ' + uTalker(d).n + '에게 설전을 걸어왔다', d.c, d.r, G.player, 2);
    ev({ t: 'ask', f: u.f, id: u.id, c: u.c, r: u.r, tc: d.c, tr: d.r, name: uName(u), tname: uName(d), tf: d.f, talk: 1 });
    return true;
  }
  var r = unitDebate(u, { kind: 'unit', u: d, c: d.c, r: d.r });
  return !!(r && r.ok);
}
/* 걸어온 설전에 답한다. yes → 겨룰 판(res.duelS) — 화면이 겨루고 debateFinish(S, res) 로 맺는다. no → 내 부대의 기력이 내린다 */
function talkAskAnswer(aid, did, yes) {
  var L = G.talks || [], i = -1;
  for (var j = 0; j < L.length; j++) if (L[j].a === aid && L[j].d === did) i = j;
  if (i < 0) return ERR('그런 신청이 없습니다');
  var x = L[i]; L.splice(i, 1);
  if (!talkAskOk(x)) return ERR('이제는 겨룰 수 없습니다 — 두 부대가 떨어졌거나 흩어졌습니다');
  var a = UMAP[aid], d = UMAP[did];
  if (!yes) {
    d.morale = Math.max(0, d.morale - TALK_K.refuse);
    logMsg(josa(uTalker(d).n, '이가') + ' ' + uTalker(a).n + '의 설전을 받지 않음 (기력 -' + TALK_K.refuse + ')', d.c, d.r, G.player, 0);
    return { ok: true, accepted: false, mor: TALK_K.refuse };
  }
  var res = { ok: true, kind: 'debate', accepted: true, asked: true, c: d.c, r: d.r, ac: a.c, ar: a.r, tname: uName(d) };
  var keep = DUEL_DEFER; DUEL_DEFER = true; debateBattle(a, d, res); DUEL_DEFER = keep;
  return res;
}
function talkAsksLapse() {
  if (!G.talks || !G.talks.length) return 0;
  var L = talkAsks(), n = 0;
  for (var i = 0; i < L.length; i++) { var r = talkAskAnswer(L[i].a, L[i].d, false); if (r.ok) n++; }
  G.talks = [];
  return n;
}
/* ---------- 빼가기 막기(v0.31) ----------
   G.holds = [{ b(권한 쪽의 거점), o(권하러 온 무장), t(넘어가려는 내 무장), f(권한 세력), p(그때의 등용 확률), turn }] */
function poachGuard(t) {                                              // 붙잡으러 나설 사람: 군사 → 그 성에 머무는 무장 가운데 지력 으뜸 — 없으면 null
  var a = facAdv(t.f); if (a && a !== t) return a;
  var os = baseOfficers(G.bases[t.loc]), best = null;
  for (var i = 0; i < os.length; i++) { var o = os[i]; if (o === t || o.f !== t.f) continue; if (!best || o.int > best.int) best = o; }
  return best;
}
function poachHoldOk(x) {
  var t = off(x.t), o = off(x.o), b = G.bases[x.b];
  return !!t && !!o && !!b && t.f === G.player && t.st === 'active' && t.unit === null && b.owner === x.f && o.f === x.f && (o.st === 'active' || o.st === 'travel') && !!poachGuard(t);
}
function poachHolds() { return G.holds ? G.holds.filter(poachHoldOk) : []; }
function poachHeld(o) { var L = G.holds; if (!L || !o) return false; for (var i = 0; i < L.length; i++) if (L[i].t === o.id) return true; return false; }
function poachHold(b, o, t, p) {
  (G.holds || (G.holds = [])).push({ b: b.id, o: o.id, t: t.id, f: b.owner, p: p, turn: G.turn });
  t.acted = true;
  var hb = G.bases[t.loc], g = poachGuard(t);
  logMsg(facName(b.owner) + '군 ' + josa(o.n, '이가') + ' 우리 ' + josa(t.n, '을를') + ' 데려가려 한다 — 내 차례에 ' + josa(g.n, '이가') + ' 설전으로 붙잡을 수 있다', hb.c, hb.r, G.player, 2);
  ev({ t: 'news', f: b.owner, c: hb.c, r: hb.r, warn: 1, text: '<b>' + hb.n + '의 ' + josa(t.n, '이가') + ' ' + facName(b.owner) + '군의 등용에 응하려 합니다</b>' });
}
function poachTalkNew(tid) {                                          // 붙잡는 설전의 판: 내 쪽(a) = 붙잡으러 나선 사람, 저쪽(d) = 권하러 온 사람
  var L = G.holds || [], x = null; for (var i = 0; i < L.length; i++) if (L[i].t === tid) x = L[i];
  if (!x || !poachHoldOk(x)) return null;
  var S = duelNew('talk', poachGuard(off(tid)), off(x.o), { hpD: Math.round(DUEL_K.hp * (1 + (x.p - TALK_K.holdHp) / 100)) });
  S.hold = tid; S.hp0 = x.p;
  return S;
}
/* 답한다. S = 끝난 설전(붙잡으러 나섰을 때) — 이기면 남는다. S 가 없으면 보내 준다 → { ok, stay, gone(그사이 없던 일이 되었다) } */
function poachAnswer(tid, S) {
  var L = G.holds || [], i = -1;
  for (var j = 0; j < L.length; j++) if (L[j].t === tid) i = j;
  if (i < 0) return ERR('그런 일이 없습니다');
  if (S && (S.kind !== 'talk' || !S.over || S.used || S.hold !== tid)) return ERR('설전의 결과가 맞지 않습니다');
  var x = L[i], live = poachHoldOk(x), t = off(x.t), o = off(x.o), b = G.bases[x.b];
  L.splice(i, 1);
  if (!live) return { ok: true, stay: true, gone: true };
  if (S) {
    S.used = true;
    if (S.win === 'a') {
      var g = off(S.a.id), l0 = t.loy, hb = G.bases[t.loc];
      t.loy = Math.min(100, t.loy + TALK_K.holdLoy); g.merit += TALK_K.holdMerit;
      logMsg(josa(g.n, '이가') + ' ' + facName(x.f) + '군 ' + o.n + '의 말을 꺾고 ' + josa(t.n, '을를') + ' 붙잡았다 (충성 ' + l0 + ' → ' + t.loy + ')', hb.c, hb.r, G.player, 1);
      return { ok: true, stay: true, loy: t.loy, by: g.id };
    }
  }
  recruitJoin(b, o, t, true);
  return { ok: true, stay: false, to: x.f };
}
function poachLapse() {                                               // 차례를 넘길 때: 답하지 않은 것은 보내 준 것으로 친다
  if (!G.holds || !G.holds.length) return 0;
  var L = G.holds.slice(), n = 0;
  for (var i = 0; i < L.length; i++) { var r = poachAnswer(L[i].t, null); if (r.ok && !r.stay) n++; }
  G.holds = [];
  return n;
}
/* ---------- 항복 권고(v0.31) ---------- */
function facTouch(f, t) {                                             // f 의 거점과 t 의 거점이 길로 바로 이어져 있는가
  for (var i = 0; i < G.bases.length; i++) { var b = G.bases[i]; if (b.owner !== f) continue; var a = ADJ[b.id]; for (var j = 0; j < a.length; j++) if (G.bases[a[j].to].owner === t) return true; }
  return false;
}
function yieldCool(f, t) { var D = G.dip, v = D ? D.cd['y' + f + ':' + t] : 0; return v && v > G.turn ? v - G.turn : 0; }
function yieldCan(f, t) {                                             // '' 이면 권할 수 있다
  if (f === t || !dipFac(f) || !dipFac(t)) return '상대할 세력이 아닙니다';
  if (facCities(t).length > YIELD_K.cities) return '도시가 ' + YIELD_K.cities + '개만 남은 세력에게 권할 수 있습니다';
  if (!facTouch(f, t)) return '우리 거점과 길로 이어진 세력이어야 합니다';
  var rt = dipPower(f) / Math.max(1, dipPower(t));
  if (rt < YIELD_K.ratio) return '우리 병력이 저쪽의 ' + YIELD_K.ratio + '배는 되어야 합니다 (지금 ' + (Math.floor(rt * 10) / 10) + '배)';
  var cd = yieldCool(f, t); if (cd) return dipDays(cd) + ' 뒤에 다시 권할 수 있습니다';
  return '';
}
function yieldTerms(f, t, o) {
  var K = YIELD_K, rt = dipPower(f) / Math.max(1, dipPower(t));
  var x = { base: K.base, pow: Math.round(clamp((rt - K.ratio) * K.perRatio, 0, K.powHi)), envoy: o ? Math.round((o.cha - 70) * K.envoyK) : 0, ratio: Math.floor(rt * 10) / 10 };
  x.p = clamp(x.base + x.pow + x.envoy, 0, K.hi);
  return x;
}
function yieldChance(f, t, o) { return yieldTerms(f, t, o).p; }
function yieldTalkOk(b, o, t) { var p = yieldChance(b.owner, t, o); return !yieldCan(b.owner, t) && p >= YIELD_K.talkMin && p < 100; }
function yieldTalkNew(b, o, t) {
  var p = yieldChance(b.owner, t, o), S = duelNew('talk', o, dipSpeaker(t), { hpD: Math.round(DUEL_K.hp * (1 + (YIELD_K.talkHp - p) / 100)) });
  S.yb = b.id; S.yo = o.id; S.yt = t; S.yp = p;
  return S;
}
/* 세력 t 가 f 에게 항복한다: 거점 · 부대 · 무장 · 잡아 둔 포로 · 보물고가 모두 f 의 것이 된다(군주도 f 의 무장이 된다) → { bases, offs } */
function facSurrender(t, f) {
  var T = G.factions[t], i, nb = 0, no = 0;
  for (i = 0; i < G.bases.length; i++) { var b = G.bases[i]; if (b.owner !== t) continue; b.owner = f; if (b.corps) b.corps = 0; nb++; }
  for (i = 0; i < G.units.length; i++) { var u = G.units[i]; if (u.f === t) { u.f = f; if (u.corps) u.corps = 0; delete u.aim; } }
  for (i = 0; i < G.officers.length; i++) {
    var p = G.officers[i];
    if (p.st === 'captive' && p.capF === t) p.capF = f;                                   // t 가 잡아 두었던 포로는 f 가 넘겨받는다
    if (p.f !== t) continue;
    if (p.st === 'active' || p.st === 'travel') { p.f = f; p.loy = YIELD_K.loy; pastNote(p); if (bondOf(p)) p.loy = 100; no++; }
    else if (p.st === 'captive') {
      if (p.capF === f) { var hb = G.bases[p.loc], ci = hb.captives.indexOf(p.id); if (ci >= 0) hb.captives.splice(ci, 1); p.st = 'active'; p.capF = -1; p.f = f; p.loy = YIELD_K.loy; p.acted = true; pastNote(p); no++; }      // f 가 잡고 있던 t 의 무장은 풀려나 f 를 섬긴다
      else p.f = -1;
    }
  }
  T.alive = false; T.adv = -1; worksClear(t);
  itemsFall(t, f, -1);
  var c = facCities(f)[0] || facBases(f)[0];
  logMsg(facName(t) + '군이 ' + facName(f) + '군에 항복했다 — 거점 ' + nb + '곳 · 무장 ' + no + '명', c ? c.c : undefined, c ? c.r : undefined, t, 3);
  chrEv('yield', t, f, G.factions[t].name);
  ev({ t: 'fallen', f: t, by: f, b: -1, free: 0, cap: 0, capBy: 0, yield: 1, bases: nb, offs: no });
  reindex();
  checkVictory();
  return { bases: nb, offs: no };
}
/* 항복을 권한다. S = 끝난 설전(있으면 그 승패가 주사위를 대신한다) */
function cmdYield(b, id, t, S) {
  var f = b.owner, os = getIdle(b, [id]); if (!os) return ERR('보낼 무장을 고르세요');
  var why = yieldCan(f, t); if (why) return ERR(why);
  if (S && (S.kind !== 'talk' || !S.over || S.used || S.yb !== b.id || S.yo !== id || S.yt !== t)) return ERR('설전의 결과가 맞지 않습니다');
  if (!needAP(f, AP.treaty)) return ERR('행동력이 부족합니다');
  useAP(f, AP.treaty); markActed(os, 20);
  var p = yieldChance(f, t, os[0]), ok = S ? S.win === 'a' : rnd() * 100 < p;
  if (S) S.used = true;
  if (ok) { var got = facSurrender(t, f); os[0].merit += YIELD_K.merit; return { ok: true, success: true, p: p, o: os[0].id, bases: got.bases, offs: got.offs }; }
  dipOf().cd['y' + f + ':' + t] = G.turn + YIELD_K.cool; relAdd(f, t, -YIELD_K.refuse);
  logMsg(facName(t) + '군이 항복 권고를 물리쳤다', b.c, b.r, f, 0);
  return { ok: true, success: false, p: p, o: os[0].id, cool: YIELD_K.cool };
}
function pactErr(u, t, ploy) { var tf = actTargetF(t), hf = actHoldF(t, ploy); return (tf >= 0 && tf !== u.f && pactOn(u.f, tf)) || (hf >= 0 && hf !== u.f && pactOn(u.f, hf)) ? ERR('협정을 맺은 세력은 칠 수 없습니다 — 치려면 먼저 협정을 깨야 합니다') : null; }
function unitChallenge(u, t) { var pe = pactErr(u, t); if (pe) return pe; var f = u.f, n = uName(u), ac = u.c, ar = u.r, tf = actTargetF(t); return actEv(u, t, unitChallenge0(u, t), f, n, ac, ar, tf, -1); }
/* ---------- 설전으로 등용(v0.13) ---------- */
function talkRecruitOk(b, o, t) { var p = recruitChance(b, o, t); return p >= DUEL_K.talkMin && p < 100; }
function talkRecruitNew(b, o, t) {
  var p = recruitChance(b, o, t), S = duelNew('talk', o, t, { hpD: Math.round(DUEL_K.hp * (1 + (DUEL_K.talkHp - p) / 100)) });
  S.rb = b.id; S.ro = o.id; S.rt = t.id; S.rp = p;
  return S;
}

/* 공격 가능한 대상 (현재 위치 기준) */
function attackTargets(u) {
  var out = [], rg = uRange(u), c, r;
  for (c = Math.max(0, u.c - rg - 1); c <= Math.min(W - 1, u.c + rg + 1); c++) for (r = Math.max(0, u.r - rg); r <= Math.min(H - 1, u.r + rg); r++) {
    var d = hdist(u.c, u.r, c, r);
    if (d < 1 || d > rg) continue;
    var k = K(c, r), ou = UAT[k];
    if (d === 1 && walled(K(u.c, u.r), k)) continue;                   // v0.21: 능선 너머 바로 옆 칸은 칠 수 없다(계략은 넘어간다)
    if (d === 2 && shotBlocked(u, c, r)) continue;                     // v0.35(45): 큰 산 너머로 노병은 쏘지 못한다
    var wk = WAT[k];
    if (wk && (wk.t === 'tower' || !ou)) { if (wk.f !== u.f && !pactOn(u.f, wk.f)) out.push({ kind: 'work', w: wk, c: c, r: r, d: d }); continue; }      // v0.35(43): 남의 망루 · v0.41: 빈 진도(안에 부대가 있으면 그 부대를 친다)
    if (ou && ou.f !== u.f) { if (!pactOn(u.f, ou.f)) out.push({ kind: 'unit', u: ou, c: c, r: r, d: d }); continue; }      // v0.14: 협정을 맺은 세력은 칠 수 없다
    var bi = BAT[k];
    if (bi !== undefined) { var b = G.bases[bi]; if (b.owner >= 0 && b.owner !== u.f && !justOut(u) && !pactOn(u.f, b.owner)) out.push({ kind: 'base', b: b, c: c, r: r, d: d }); continue; }
  }
  return out;                                                        // v0.35(24): 부대는 시설을 치지 못한다(0.34 까지: 옆 칸 · 올라선 칸의 남의 시설)
}
/* 부대가 올라서 있는 남의 시설(없으면 null) — v0.12 부터 시설 칸에 설 수 있다 */
function facUnder(u) {
  return null;                                                      // v0.35(24): 시설 파괴를 없앴다 — 올라서 있어도 칠 수 없다
  var pf = PAT[K(u.c, u.r)]; if (!pf) return null;
  var pb = G.bases[pf.b]; if (!pb.plots[pf.i].fac || pb.owner < 0 || pb.owner === u.f || pactOn(u.f, pb.owner)) return null;
  return { kind: 'fac', b: pb, i: pf.i, c: u.c, r: u.r, d: 0 };
}
function critNormal(a, d) { return (uHas(a, '돌관') || uHas(a, '맹위') || uHas(a, '만부')) && uWar(a) > uWar(d); }

function unitAttack0(u, t) {
  if (u.done) return ERR('이미 행동을 마쳤습니다');
  if ((t.kind === 'base' || t.kind === 'fac') && justOut(u)) return ERR('출진한 턴에는 거점과 시설을 칠 수 없습니다');
  var res = { ok: true, kind: t.kind, c: t.c, r: t.r, ac: u.c, ar: u.r };
  u.done = true; u.ox = -1;
  if (t.kind === 'unit') {
    var d = t.u, ranged = hdist(u.c, u.r, d.c, d.r) > 1;
    var crit = critNormal(u, d);
    var dmg = defMods(d, dmgUU(u, d, crit ? 1.3 : 1, ranged), 'normal');
    res.crit = crit; res.dmg = dmg; res.tname = uName(d);
    var dead = hurtUnit(d, dmg, u.f, u);
    afterHit(u, d, dmg);
    res.killed = dead;
    if (!dead) {                                                       // v0.31: 의형제 · 부부의 부대가 곁에서 거든다(반격 없음)
      var sp = tieSupport(u, d);
      if (sp) {
        var sd = defMods(d, dmgUU(sp.u, d, TIE_K.sup, hdist(sp.u.c, sp.u.r, d.c, d.r) > 1), 'normal');
        res.sup = { id: sp.u.id, name: uName(sp.u), who: sp.who.n, of: sp.of.n, label: sp.label, dmg: sd, c: sp.u.c, r: sp.u.r };
        dead = hurtUnit(d, sd, u.f, sp.u); if (alive(sp.u)) afterHit(sp.u, d, sd);
        res.killed = dead;
      }
    }
    if (!dead && d.status !== 'confuse' && d.status !== 'rumor' && (!ranged || bowBack(d, u))) {
      if (!(uHas(u, '전광') && chance(50))) {
        var cm = ranged ? 0.4 : 0.55; if (d.type === 'bow' && !ranged) cm *= 0.6;
        var cd = defMods(u, dmgUU(d, u, cm, ranged), 'normal');
        res.counter = cd;
        if (hurtUnit(u, cd, d.f, d)) { res.selfDead = true; return res; }
      }
    }
    if (!dead && alive(u) && uHas(u, '연격') && chance(50)) {
      var d2 = defMods(d, dmgUU(u, d, 0.8, ranged), 'normal');
      res.dmg2 = d2; res.killed = hurtUnit(d, d2, u.f, u); afterHit(u, d, d2);
    }
    if (!res.killed && alive(u) && u.type === 'bow' && techHas(u.f, 'rep') && chance(TECH_K.rep)) {      // v0.31: 연노 — 한 번 더 쏜다
      var d3 = defMods(d, dmgUU(u, d, TECH_K.repMul, ranged), 'normal');
      res.rep = d3; res.killed = hurtUnit(d, d3, u.f, u); afterHit(u, d, d3);
    }
    if (!ranged) tryDuel(u, d, res);
    return res;
  }
  if (t.kind === 'base') {
    var b = t.b, td = dmgUB(u, b), dd = durDmgUB(u), ranged2 = hdist(u.c, u.r, b.c, b.r) > 1;
    if (ranged2 && u.type === 'ram') dd = Math.round(dd * trebK(u.f));      // v0.31: 벽력거가 떨어져서 칠 때 · v0.36: 대벽력거는 0.9배
    td = Math.min(td, b.troops);
    b.troops -= td; b.dur = Math.max(0, b.dur - dd); b.hitT = G.turn;                 // v0.21: 맞은 턴(내구의 회복이 멈춘다)
    res.dmg = td; res.dur = dd; res.tname = b.n;
    addMerit(u, Math.round((td + dd) / 25));
    if (b.owner === G.player) logMsg(b.n + ' 피습! ' + facName(u.f) + ' ' + uName(u) + ' (병력 -' + nf(td) + ', 내구 -' + nf(dd) + ')', b.c, b.r, b.owner, 2);
    if (b.troops <= 0 || b.dur <= 0) {
      res.fell = true;
      if (!ranged2) { var lostC = captureBase(b, u); if (lostC && lostC.length) res.sacked = lostC; }
      else {   // 원거리로 무너뜨리면 빈 거점이 된다
        var old = b.owner, os = baseOfficers(b), i;
        var lostR = sackBase(b);                               // v0.22: 멀리서 무너뜨려도 시설의 일부가 부서진다
        if (lostR.length) { res.sacked = lostR; logMsg(b.n + '의 시설 ' + lostR.length + '곳이 싸움에 부서졌다 (' + sackText(lostR) + ')', b.c, b.r, old, old === G.player || u.f === G.player ? 2 : 0); }
        for (i = 0; i < os.length; i++) fleeOfficer(os[i], b.c, b.r, b.id);
        var held = b.captives.slice(); for (i = 0; i < held.length; i++) releaseCaptive(off(held[i]));
        logMsg(b.n + ' 수비대 궤멸 — 빈 거점이 되었다', b.c, b.r, old, 2);
        b.owner = -1; b.troops = 0; if (b.corps) b.corps = 0; b.dur = Math.max(b.dur, Math.round(b.maxDur * 0.3));
        checkFaction(old, u.f, b.id);
      }
      return res;
    }
    if (!ranged2 && b.troops > 0) { var cb = dmgBU(b, u); if (u.type === 'ram') cb = Math.round(cb * RAM_K.baseCounter);      /* v0.35(31): 충차에는 성의 반격이 절반 */ res.counter = cb; if (hurtUnit(u, cb, b.owner, null)) res.selfDead = true; }
    return res;
  }
  if (t.kind === 'work') {                                          // v0.35(43): 망루(v0.41: 진도)를 친다(반격 없음 · 충차는 두 배)
    var wd = Math.round(uAtk(u) * 2.2 * troopFactor(u.troops) * (u.type === 'ram' ? 2 : 1)), wk = t.w;
    wk.hp -= wd; res.dmg = wd; res.tname = workName(wk); res.work = wk.id; res.whp = Math.max(0, wk.hp);
    addMerit(u, Math.round(wd / 25));
    if (wk.hp <= 0) { workRemove(wk); res.destroyed = true; logMsg(facName(wk.f) + '군의 ' + josa(workName(wk), '이가') + ' 무너짐 — ' + uName(u), t.c, t.r, wk.f === G.player ? wk.f : u.f, 1); }
    return res;
  }
  if (t.kind === 'fac') {
    var fc = t.b.plots[t.i].fac;
    if (!fc) return res;
    var fd = Math.round(uAtk(u) * 2.2 * troopFactor(u.troops));
    fc.hp -= fd; res.dmg = fd; res.tname = FAC[fc.t].name;
    if (fc.hp <= 0) { t.b.plots[t.i].fac = null; res.destroyed = true; u.gold += 100; logMsg(t.b.n + '의 ' + FAC[fc.t].name + ' 파괴됨', t.c, t.r, t.b.owner, 1); }
    return res;
  }
  return res;
}

/* 전법 */
function tacticList(u) {
  var sea = afloat(u), list = TACTICS[sea && u.type !== 'trans' ? 'ship' : u.type] || [], apt = uApt(u), out = [];
  for (var i = 0; i < list.length; i++) if (APT_RANK[apt] >= APT_RANK[list[i].need] && !(list[i].ship && list[i].ship.indexOf(shipKey(u)) < 0)) out.push(list[i]);
  return out;
}
function tacticCrit(u, d) {                    // 성공한 전법이 반드시 대성공이 되는가 → 그때의 배수(아니면 0). 여럿이 겹치면 큰 쪽
  var c = TACTIC_K.crit, g = TACTIC_K.critGod, m = 0;
  if (critNormal(u, d)) m = uHas(u, '만부') ? g : c;            // v0.9.3: 보통 공격이 치명타가 되는 조건(돌관·맹위·만부 + 상대보다 무력이 높다)이면 전법도. 만부는 피해 +10%
  if (afloat(u)) return m;                                             // v0.45: 병과의 특기는 뭍에서만
  if (u.type === 'spear' && (uHas(u, '창술') || uHas(u, '쌍절'))) m = Math.max(m, c);
  if (u.type === 'halberd' && (uHas(u, '극술') || uHas(u, '쌍절'))) m = Math.max(m, c);
  if (u.type === 'bow') { if (uHas(u, '명궁')) m = Math.max(m, g); else if (uHas(u, '궁술')) m = Math.max(m, c); }
  if (u.type === 'cav') { if (uHas(u, '맹진')) m = Math.max(m, g); else if (uHas(u, '기마')) m = Math.max(m, c); }
  return m;
}
/* 전법의 성공·대성공 확률(%) — v0.8: 상대와 병력까지 본다. 대성공은 성공 안에 들어 있다.
   성공 = 적성(TACTIC_RATE)
        + 무장: (내 부대 최고 무력×0.6 + 내 주장 통솔×0.4 − 적 부대 최고 통솔) × 0.8      [−30 ~ +15]   (v0.8~0.9: × 0.6 [−24 ~ +12])
        + 병력: log2(내 병력 ÷ 적 병력) × 8                                              [−16 ~ +8]   (절반이면 −8, 두 배면 +8)
        + 적의 병과 적성: C +3 · B 0 · A −3 · S −6
        + 적이 선 곳: 숲·구릉 −5, 강 +5   + 적이 혼란 중 +10   + 맞는 특기(창술·기마…, 무력이 낮은 적을 치는 돌관·맹위·만부) +5
        → 10 ~ 95
   대성공 = 적성 + 무력 + (내 무력 − 상대 통솔). 맞는 특기가 있으면 성공한 전법은 모두 대성공 */
var TACTIC_CRIT = { D: 2, C: 4, B: 8, A: 12, S: 18 };
function uLdr(u) { return bestOf(uMembers(u), 'ldr'); }
/* v0.30 기병 전법과 땅: 피해에 곱하는 값(평지에서 평지의 적에게) · 성공률에 더하는 값(숲 −10, 평지끼리 +5) */
function isHorse(u) { return UNIT_TYPES[u.type].cls === 'horse'; }
function tacticTerrK(u, d) { return isHorse(u) && terr(u.c, u.r) === 'p' && terr(d.c, d.r) === 'p' ? TERR_K.cavTacPlain : 1; }
function tacticTerrP(u, d) {
  if (!isHorse(u)) return 0;
  var ta = terr(u.c, u.r), td = terr(d.c, d.r);
  return (ta === 'f' || td === 'f') ? TERR_K.cavTacForest : (ta === 'p' && td === 'p' ? TERR_K.cavTacOpen : 0);
}
function tacticParts(u, d) {
  var pow = uWar(u) * 0.6 + uLeader(u).ldr * 0.4, td = terr(d.c, d.r);
  return { apt: TACTIC_RATE[uApt(u)],
    stat: Math.round(clamp((pow - uLdr(d)) * TACTIC_K.stat, TACTIC_K.statLo, TACTIC_K.statHi)),
    troops: Math.round(clamp(Math.log(Math.max(1, u.troops) / Math.max(1, d.troops)) / Math.LN2 * 8, -16, 8)),
    dapt: -3 * (APT_RANK[uApt(d)] - 1),
    terr: ((td === 'f' || td === 'h') ? -5 : (afloat(d) && !afloat(u) ? 5 : 0)) + tacticTerrP(u, d),
    conf: d.status === 'confuse' ? 10 : 0,
    skill: tacticCrit(u, d) ? 5 : 0 };
}
function tacticOdds(u, d) {
  var forced = tacticCrit(u, d), P = tacticParts(u, d);
  var ok = Math.round(clamp(P.apt + P.stat + P.troops + P.dapt + P.terr + P.conf + P.skill, 10, 95));
  if (forced) return { ok: ok, crit: ok, mult: forced, sure: true, parts: P };
  var w = uWar(u);
  var cr = Math.round(clamp(TACTIC_CRIT[uApt(u)] + clamp((w - 70) * 0.5, -4, 15) + clamp((w - uLdr(d)) * 0.15, -6, 6), 2, 45));
  return { ok: ok, crit: Math.min(cr, ok), mult: TACTIC_K.crit, sure: false, parts: P };
}
/* 전법 피해에 얹는 병력 비: 큰 부대를 작은 부대가 전법 한 번으로 무너뜨리지 못한다(¼ 병력이면 ×0.75, 두 배 넘어도 ×1.1 까지) */
function tacticSizeK(u, d) { return clamp(Math.pow(Math.max(1, u.troops) / Math.max(1, d.troops), 0.25), 0.75, 1.1); }
/* 대성공이면 전법의 효과 자체가 세진다(TACTICS 의 great 가 덮어쓴다) */
function tacticEff(tac, crit) {
  if (!crit || !tac.great) return tac;
  var o = {}, k;
  for (k in tac) o[k] = tac[k];
  for (k in tac.great) o[k] = tac.great[k];
  return o;
}
/* 전법으로 혼란시킬 확률(%): 맞는 쪽의 지력·통솔이 높을수록 낮다. confuse 가 1 이상이면 반드시 */
function confuseOdds(e, d) {
  if (!e.confuse) return 0;
  if (e.confuse >= 1) return 100;
  return Math.round(clamp(e.confuse * 100 + (70 - (uInt(d) + uLdr(d)) / 2) * 0.6, 5, 95));
}
function tacticTargets(u, tac) {
  if (u.morale < tac.cost) return [];
  if (tac.noRiver && afloat(u)) return [];      // v0.30: 기병 전법은 강 위에서, 강 위의 적에게는 못 쓴다(0.29 까지는 숲에서 못 썼다 — 이제 숲에서는 덜 통할 뿐이다)
  return attackTargets(u).filter(function (t) { return t.kind === 'unit' && !(tac.noRiver && wet(t.c, t.r)); });
}
function canPushInto(c, r, u) {
  if (!inMap(c, r)) return false;
  var t = terr(c, r), k = K(c, r);
  if (t === 'm' || t === 'x' || (t === 's' && !WTR[k])) return false;
  if (UAT[k] || BAT[k] !== undefined || workShut(k, u.f)) return false;      // v0.41: 남의 진으로도 밀려 들어가지 않는다
  return true;                                                     // v0.12: 시설 칸으로도 밀려난다
}
function behindHex(u, d) {
  var dist = hdist(u.c, u.r, d.c, d.r), dx = cubeX(d.c, d.r) - cubeX(u.c, u.r), dz = d.r - u.r;
  if (dist === 1) return stepDir(d.c, d.r, dx, dz);
  if (dx % 2 === 0 && dz % 2 === 0) return stepDir(d.c, d.r, dx / 2, dz / 2);
  var ns = nbrs(d.c, d.r), best = null, bd = 0;
  for (var i = 0; i < ns.length; i++) { var q = hdist(u.c, u.r, ns[i][0], ns[i][1]); if (q > bd) { bd = q; best = ns[i]; } }
  return best;
}
/* 전법에 함께 맞는 적들: [부대, 피해 비율] — 밀어내기 전의 자리로 잡는다. e = 이번에 적용되는 효과(대성공이면 강화된 것) */
function tacticOthers(u, d, tac, e) {
  var others = [], i, ns, q;
  if (tac.arc) { ns = nbrs(u.c, u.r); for (i = 0; i < ns.length; i++) { q = UAT[K(ns[i][0], ns[i][1])]; if (q && q.f !== u.f && q !== d && hdist(q.c, q.r, d.c, d.r) === 1) others.push([q, e.side || 0.8]); } }
  if (tac.all) { ns = nbrs(u.c, u.r); for (i = 0; i < ns.length; i++) { q = UAT[K(ns[i][0], ns[i][1])]; if (q && q.f !== u.f && q !== d) others.push([q, 1.0]); } }
  if (tac.pierce) { var bh = behindHex(u, d); if (bh && inMap(bh[0], bh[1])) { q = UAT[K(bh[0], bh[1])]; if (q && q.f !== u.f) others.push([q, e.side || 0.8]); } }
  if (tac.splash) { ns = nbrs(d.c, d.r); for (i = 0; i < ns.length; i++) { q = UAT[K(ns[i][0], ns[i][1])]; if (q && q.f !== u.f && q !== d) others.push([q, e.side || 0.6]); } }
  return others;
}
/* v0.18 견인: 지금 자리에서 d 를 끌어당길 수 있는가 — unitTactic0 의 조건과 같다 */
function pullRoom(u, d) {
  if (hdist(u.c, u.r, d.c, d.r) !== 1) return false;
  var dx = cubeX(d.c, d.r) - cubeX(u.c, u.r), dz = d.r - u.r, bk = stepDir(u.c, u.r, -dx, -dz);
  return canPushInto(bk[0], bk[1], u) && moveCost(u, bk[0], bk[1]) < 99 && !G.fires[K(bk[0], bk[1])] && moveCost(d, u.c, u.r) < 99;
}
/* 적 뒤로 n 칸까지 가운데 밀어낼 수 있는 칸 수 */
function pushRoom(u, d, n) {
  var dx = cubeX(d.c, d.r) - cubeX(u.c, u.r), dz = d.r - u.r, c = d.c, r = d.r, room = 0;
  for (var i = 0; i < n; i++) { var nx = stepDir(c, r, dx, dz); if (!canPushInto(nx[0], nx[1], d)) break; c = nx[0]; r = nx[1]; room++; }
  return room;
}
/* 보통 공격 한 번의 기대값(주사위 없이): 주는 피해 · 받는 반격. 맞은 뒤 줄어든 병력으로 반격이 약해지는 몫과 일기토는 넣지 않는다 */
function attackExpect(u, d) {
  var ranged = hdist(u.c, u.r, d.c, d.r) > 1, quiet = d.status === 'confuse' || d.status === 'rumor', bow = d.type === 'bow';
  var cN = quiet ? 0 : (ranged ? (bowBack(d, u) ? 0.4 : 0) : 0.55 * (bow ? 0.6 : 1));
  var sp = tieSupport(u, d), supD = sp ? dmgBase(sp.u, d, 1, hdist(sp.u.c, sp.u.r, d.c, d.r) > 1) * TIE_K.sup * (uHas(d, '강골') ? 0.65 : 1) : 0;      // v0.31: 곁에서 거드는 몫
  return { dealt: dmgBase(u, d, 1, ranged) * (uHas(d, '강골') ? 0.65 : 1) * ((critNormal(u, d) ? 1.3 : 1) + (uHas(u, '연격') ? 0.4 : 0) + ((u.type === 'bow' && techHas(u.f, 'rep')) ? TECH_K.rep / 100 * TECH_K.repMul : 0)) + supD, sup: sp ? { name: uName(sp.u), who: sp.who.n, label: sp.label, dmg: supD } : null,
    recv: dmgBase(d, u, 1, ranged) * (uHas(u, '강골') ? 0.65 : 1) * cN * (uHas(u, '전광') ? 0.5 : 1) };
}
/* 전법 한 번의 기대값(v0.9.1): 성공·대성공·실패를 확률대로 섞은 '주는 피해 · 받는 반격', 그리고 같은 자리에서 보통 공격을 했을 때의 값.
   넣은 것: 전법 배수 · 병력 비 · 대성공 배수 · 막힌 적을 밀 때의 +20% · 함께 맞는 적(extra) · 실패 때의 피해와 반격 · 반격을 받지 않는 경우(견인·관진, 멀리서 쏜 전법, 밀려나 떨어진 적, 혼란·허보 중인 적, 이 전법으로 혼란에 빠진 적) · 강골·견수
   넣지 않은 것: 맞은 뒤 줄어든 병력으로 반격이 약해지는 몫, 일기토, 혼란·기력 깎기 같은 효과의 값어치 */
function tacticExpect(u, d, tac) {
  var ranged = hdist(u.c, u.r, d.c, d.r) > 1, quiet = d.status === 'confuse' || d.status === 'rumor', bow = d.type === 'bow';
  var od = tacticOdds(u, d), p = od.ok / 100, g = od.ok > 0 ? od.crit / od.ok : 0;            // g = 성공 가운데 대성공의 몫
  var kN = uHas(d, '강골') ? 0.65 : 1, kT = uHas(d, '견수') ? 0.7 : 1;
  var e1 = tacticEff(tac, true), n0 = !ranged && tac.push ? tac.push : 0, n1 = !ranged && e1.push ? e1.push : 0;
  var room = (n0 || n1) ? pushRoom(u, d, Math.max(n0, n1)) : 0;
  var s0 = n0 && room < n0 ? 1.2 : 1, s1 = n1 && room < n1 ? 1.2 : 1;                          // 뒤가 막혀 있으면 +20%
  var AD = dmgBase(u, d, 1, ranged);
  var dealt = AD * (p * tac.mult * tacticSizeK(u, d) * tacticTerrK(u, d) * kT * ((1 - g) * s0 + g * od.mult * s1) + (1 - p) * TACTIC_K.failDmg * kN);
  var os0 = tacticOthers(u, d, tac, tac), os1 = tacticOthers(u, d, tac, e1), extra = 0, i;
  for (i = 0; i < os0.length; i++) {
    var o = os0[i][0];
    extra += dmgBase(u, o, 1, hdist(u.c, u.r, o.c, o.r) > 1) * tac.mult * tacticSizeK(u, o) * tacticTerrK(u, o) * (uHas(o, '견수') ? 0.7 : 1) * ((1 - g) * os0[i][1] + g * od.mult * os1[i][1]);
  }
  extra *= p;
  var away = n0 > 0 && !tac.follow && room >= 1;                                               // 밀려나 한 칸 떨어진 적은 반격하지 못한다
  var cOk = (quiet || tac.noCounter || ranged || away) ? 0 : TACTIC_K.okCounter * (bow ? 0.6 : 1);
  cOk *= (1 - g) * (1 - confuseOdds(tac, d) / 100) + g * (1 - confuseOdds(e1, d) / 100);         // 이 전법으로 혼란에 빠진 적은 반격하지 못한다(난진·유린)
  var cFl = quiet ? 0 : (ranged ? (bowBack(d, u) ? 0.4 : 0) : TACTIC_K.failCounter * (bow ? 0.6 : 1));
  var N = attackExpect(u, d);
  return { ok: od.ok, crit: od.crit, dealt: dealt + extra, extra: extra, others: os0.length, recv: dmgBase(d, u, 1, ranged) * (uHas(u, '강골') ? 0.65 : 1) * (p * cOk + (1 - p) * cFl), nDealt: N.dealt, nRecv: N.recv };
}
function unitTactic0(u, tac, t) {
  if (u.done) return ERR('이미 행동을 마쳤습니다');
  if (u.morale < tac.cost) return ERR('기력이 부족합니다');
  var d = t.u, ranged = hdist(u.c, u.r, d.c, d.r) > 1;
  var res = { ok: true, kind: 'tactic', tac: tac.name, tacId: tac.id, c: d.c, r: d.r, ac: u.c, ar: u.r, tname: uName(d), extra: [] };
  u.done = true; u.ox = -1; u.morale -= tac.cost;
  var od = tacticOdds(u, d), roll = rnd() * 100;
  res.pOk = od.ok; res.pCrit = od.crit;
  if (roll >= od.ok) {                                         // 실패: 피해는 보통 공격의 TACTIC_K.failDmg, 반격은 보통 공격보다 크게 받는다(원거리는 노병에게만)
    res.fail = true;
    var fdm = defMods(d, dmgUU(u, d, TACTIC_K.failDmg, ranged), 'normal');
    res.dmg = fdm; res.killed = hurtUnit(d, fdm, u.f, u);
    if (!res.killed && d.status !== 'confuse' && d.status !== 'rumor' && (!ranged || bowBack(d, u))) {
      var fc = defMods(u, dmgUU(d, u, ranged ? 0.4 : (d.type === 'bow' ? TACTIC_K.failCounter * 0.6 : TACTIC_K.failCounter), ranged), 'normal');
      res.counter = fc; if (hurtUnit(u, fc, d.f, d)) res.selfDead = true;
    }
    return res;
  }
  var crit = roll < od.crit ? od.mult : 0, e = tacticEff(tac, !!crit);      // e = 이번에 적용되는 효과(대성공이면 강화된 것)
  res.crit = !!crit;
  var cm = crit || 1;
  var dmg = defMods(d, dmgUU(u, d, tac.mult * cm * tacticSizeK(u, d) * tacticTerrK(u, d), ranged), 'tactic');
  var oc = d.c, or_ = d.r, dx = cubeX(d.c, d.r) - cubeX(u.c, u.r), dz = d.r - u.r;
  // 부가 대상(먼저 목록을 잡아 둔다)
  var others = tacticOthers(u, d, tac, e), i;
  // 밀어내기
  if (e.push && !ranged) {
    for (i = 0; i < e.push; i++) {
      var nx = stepDir(d.c, d.r, dx, dz);
      if (canPushInto(nx[0], nx[1], d)) {
        var pc = d.c, pr = d.r;
        placeUnit(d, nx[0], nx[1]);
        res.pushed = (res.pushed || 0) + 1;
        if (tac.follow && !workShut(K(pc, pr), u.f)) placeUnit(u, pc, pr);      // v0.41: 적이 제 진 안에 있었으면 따라 들어가지 못한다
      } else { dmg = Math.round(dmg * 1.2); res.slam = true; break; }
    }
  }
  // v0.18 견인(牽引): 한 칸 물러서며 적을 내가 섰던 자리로 끌어당긴다. 내 뒤가 막혔거나(산·물목·부대·거점) 불타고 있으면 끌지 못한다 — 피해와 '반격 없음'은 그대로
  if (e.pull && !ranged) {
    var bk = stepDir(u.c, u.r, -dx, -dz), uc0 = u.c, ur0 = u.r;
    if (canPushInto(bk[0], bk[1], u) && moveCost(u, bk[0], bk[1]) < 99 && !G.fires[K(bk[0], bk[1])] && moveCost(d, uc0, ur0) < 99) { placeUnit(u, bk[0], bk[1]); placeUnit(d, uc0, ur0); res.pulled = true; }
    else res.noPull = true;
  }
  res.dmg = dmg; res.tc = d.c; res.tr = d.r;
  var dship = afloat(d) ? shipKey(d) : '', dead = hurtUnit(d, dmg, u.f, u);
  afterHit(u, d, dmg);
  res.killed = dead;
  if (e.board) {                                                       // v0.45 접현: 적병을 얻고, 무너뜨리면 배를 빼앗는다
    var got = Math.min(u.max - u.troops, Math.round(dmg * e.board / 10) * 10); if (got > 0) { u.troops += got; res.gain = got; }
    if (dead && dship && dship !== 's1' && (shipKey(u) === 's1' || dship === 's3')) { u.ship = dship; res.prize = dship; logMsg(uName(u) + ' — 적의 ' + josa(SHIPS[dship].name, '을를') + ' 빼앗음', u.c, u.r, u.f, 1); }
  }
  if (!dead) {
    if (e.moraleDmg) { var md = Math.min(d.morale, e.moraleDmg); d.morale -= md; if (md) res.mor = md; }
    var cp = confuseOdds(e, d);
    if (cp) { res.pConf = cp; if (cp >= 100 || chance(cp)) { setStatus(d, 'confuse', 1); res.confused = true; res.st = 'confuse'; res.stN = 1; } }
  }
  if (tac.fire) { if (setFire(oc, or_, e.fireT || 2)) res.fire = true; }
  if (tac.pass && !ranged) {
    var bx = stepDir(oc, or_, dx, dz);
    if (canPushInto(bx[0], bx[1], u) && moveCost(u, bx[0], bx[1]) < 99) { placeUnit(u, bx[0], bx[1]); res.passed = true; }
  }
  for (i = 0; i < others.length; i++) {
    var o2 = others[i][0];
    if (!alive(o2) || !alive(u)) continue;
    var od = defMods(o2, dmgUU(u, o2, tac.mult * cm * others[i][1] * tacticSizeK(u, o2) * tacticTerrK(u, o2), hdist(u.c, u.r, o2.c, o2.r) > 1), 'tactic');
    var ex = { c: o2.c, r: o2.r, dmg: od, id: o2.id };       // v0.22: id · dead — 화면이 그 부대의 그림을 붙잡아 두었다가 맞는 모습 · 흩어지는 모습을 보인다
    res.extra.push(ex);
    var dead2 = hurtUnit(o2, od, u.f, u); afterHit(u, o2, od);
    if (dead2) ex.dead = true;
    if (!dead2 && e.moraleAll) { var m2 = Math.min(o2.morale, e.moraleAll); o2.morale -= m2; if (m2) ex.mor = m2; }
  }
  res.uc = u.c; res.ur = u.r;
  if (!dead && !tac.noCounter && !ranged && alive(u) && d.status !== 'confuse' && d.status !== 'rumor' && hdist(u.c, u.r, d.c, d.r) === 1) {
    var cd = defMods(u, dmgUU(d, u, d.type === 'bow' ? TACTIC_K.okCounter * 0.6 : TACTIC_K.okCounter, false), 'normal');
    res.counter = cd;
    if (hurtUnit(u, cd, d.f, d)) res.selfDead = true;
  }
  if (!ranged) tryDuel(u, d, res);
  return res;
}

/* 계략 */
function ployRange(u) { return uHas(u, '원모') ? 2 : 1; }
function ployTargets(u, ploy) {
  var out = [], rg = ployRange(u), c, r;
  if (u.morale < ploy.cost) return out;
  if (ploy.id === 'douse') { var any = G.fires[K(u.c, u.r)]; nbrs(u.c, u.r).forEach(function (n) { if (G.fires[K(n[0], n[1])]) any = true; }); return any ? [{ c: u.c, r: u.r }] : []; }
  if (ploy.id === 'calm') return calmList(u).length ? [{ c: u.c, r: u.r }] : [];      // v0.30: 곁에 혼란 · 허보에 걸린 아군이 있을 때
  if (ploy.id === 'ambush') {                                        // v0.30: 숲 · 구릉에 선 부대만, 곁(한 칸)의 적 부대
    var ta0 = terr(u.c, u.r); if (ta0 !== 'f' && ta0 !== 'h') return out;
    nbrs(u.c, u.r).forEach(function (n) { var q = UAT[K(n[0], n[1])]; if (q && q.f !== u.f && !pactOn(u.f, q.f)) out.push({ c: q.c, r: q.r, u: q }); });
    return out;
  }
  for (c = Math.max(0, u.c - rg - 1); c <= Math.min(W - 1, u.c + rg + 1); c++) for (r = Math.max(0, u.r - rg); r <= Math.min(H - 1, u.r + rg); r++) {
    var d = hdist(u.c, u.r, c, r);
    if (d < 1 || d > rg) continue;
    var k = K(c, r), ou = UAT[k];
    if (ploy.id === 'fire') {
      var t = terr(c, r);
      if (WTR[k] ? !ou : (t === 's' || t === 'm' || t === 'x' || BAT[k] !== undefined)) continue;      // v0.45: 배에는 불을 지를 수 있다
      if (ou && (ou.f === u.f || pactOn(u.f, ou.f))) continue;
      var pf = PAT[k], enemyFac = pf && G.bases[pf.b].plots[pf.i].fac && G.bases[pf.b].owner !== u.f && !pactOn(u.f, G.bases[pf.b].owner);
      if (!ou && !enemyFac) continue;
      out.push({ c: c, r: r, u: ou || null });
    } else if (ploy.id === 'discord') { if (ou && ou.f !== u.f && !ou.status && !pactOn(u.f, ou.f) && discordVictim(ou)) out.push({ c: c, r: r, u: ou }); }      // v0.30: 곁에 제 편이 선 적 부대
    else if (ou && ou.f !== u.f && !ou.status && !pactOn(u.f, ou.f)) out.push({ c: c, r: r, u: ou });
  }
  return out;
}
/* v0.30 수습: 곁에 선, 혼란 · 허보에 걸린 아군 부대들 */
function calmList(u) { var out = []; nbrs(u.c, u.r).forEach(function (n) { var q = UAT[K(n[0], n[1])]; if (q && q.f === u.f && q.status) out.push(q); }); return out; }
/* v0.30 이간: 속은 부대 tu 가 칠 제 편 — 곁에 선 같은 세력의 부대 가운데 병력이 가장 많은 쪽(없으면 null) */
function discordVictim(tu) { var best = null; nbrs(tu.c, tu.r).forEach(function (n) { var q = UAT[K(n[0], n[1])]; if (q && q !== tu && q.f === tu.f && (!best || q.troops > best.troops)) best = q; }); return best; }
function ployChance(u, ploy, tu) {
  var it = uInt(u), base = ploy.base || (ploy.id === 'fire' ? 55 : (ploy.id === 'confuse' ? 45 : 40)), mul = ploy.mul || (ploy.id === 'fire' ? 1.2 : 1.5);
  if (ploy.id === 'douse') return 100;
  if (ploy.id === 'calm') return clamp(Math.round(PLOY_K.calmBase + (it - 60) * PLOY_K.calmInt), 20, 95);      // v0.30: 상대가 없는 계략 — 내 지력만 본다
  if (!tu) return ploy.id === 'fire' ? clamp(92 + wxFireTerms(u, null).sum, 5, 95) : 92;      // v0.32: 빈 칸에 지르는 불도 비 · 눈에는 약하다
  var ti = uInt(tu);
  if (uHas(tu, '혜안')) return 0;
  if (ploy.id !== 'fire' && uHas(tu, '평심')) return 0;
  if (uHas(tu, '선견') && ti > it) return 0;
  if (ploy.id === 'fire' && uHas(u, '염제')) return 100;
  if (uHas(u, '천기') && it > ti) return 100;
  var p = base + (it - ti) * mul;
  if (u.f === G.player && !G.aiOnly) p += diffOf().ploy;             // v0.30 난이도(쉬움)
  if (uHas(u, '권모')) p += 20;
  if (ploy.id === 'fire' && uHas(u, '열화')) p += 20;
  if (ploy.id === 'fire' && afloat(tu)) p += NAVY_K.fireP;             // v0.45: 배는 잘 탄다
  if (ploy.id === 'fire') p += wxFireTerms(u, tu).sum;                 // v0.32 날씨: 비 · 눈 − · 바람을 등지면 + · 안으면 −
  return clamp(Math.round(p), 5, 95);
}
function fireDamage(u) {
  var v = 250 + uInt(u) * 3;
  if (uHas(u, '열화')) v *= 1.5;
  if (uHas(u, '염제')) v *= 2;
  if (uHas(u, '숙려')) v *= 1.5;
  return Math.round(v * (0.9 + rnd() * 0.2));
}
function applyPloy(u, ploy, c, r, tu, res) {
  var ext = uHas(u, '숙려') ? 1 : 0;
  if (ploy.id === 'fire') {
    setFire(c, r, 3 + ext);
    if (tu && alive(tu) && !uHas(tu, '염제')) { var fd = fireDamage(u); res.dmg = (res.dmg || 0) + fd; tu.morale = Math.max(0, tu.morale - 5); res.killed = hurtUnit(tu, fd, u.f, u) || res.killed; }
    var pf = PAT[K(c, r)]; if (pf) { var fc = G.bases[pf.b].plots[pf.i].fac; if (fc) { fc.hp -= 300; if (fc.hp <= 0) G.bases[pf.b].plots[pf.i].fac = null; } }
  } else if (ploy.id === 'ambush') {                                  // v0.30 매복: 통상 공격의 ambush 배, 반격 없음, ambushConf% 로 혼란(10일)
    if (tu && alive(tu)) {
      var ad = defMods(tu, dmgUU(u, tu, PLOY_K.ambush, false), 'normal'); res.dmg = (res.dmg || 0) + ad; res.killed = hurtUnit(tu, ad, u.f, u) || res.killed;
      if (!res.killed && !tu.status && !uHas(tu, '혜안') && !uHas(tu, '평심') && chance(PLOY_K.ambushConf)) { setStatus(tu, 'confuse', 1); res.st = 'confuse'; res.stN = 1; }
    }
  } else if (ploy.id === 'discord') {                                 // v0.30 이간: 속은 부대가 곁의 제 편을 친다(통상 공격의 discord 배, 반격 없음). 둘 다 기력을 잃는다
    var vq = tu && alive(tu) ? discordVictim(tu) : null;
    if (vq) {
      var dd = defMods(vq, dmgUU(tu, vq, PLOY_K.discord, false), 'normal'); res.dmg = (res.dmg || 0) + dd; res.victim = uName(vq); res.vc = vq.c; res.vr = vq.r;
      tu.morale = Math.max(0, tu.morale - PLOY_K.discordMor); vq.morale = Math.max(0, vq.morale - PLOY_K.discordMor);
      res.killed = hurtUnit(vq, dd, u.f, u) || res.killed;
    }
  } else if (tu && alive(tu)) { setStatus(tu, ploy.id, 2 + ext); res.st = ploy.id; res.stN = 2 + ext; }
}
function unitPloy0(u, ploy, t) {
  if (u.done) return ERR('이미 행동을 마쳤습니다');
  if (u.morale < ploy.cost) return ERR('기력이 부족합니다');
  u.done = true; u.ox = -1; u.morale -= ploy.cost;
  var res = { ok: true, kind: 'ploy', ploy: ploy.name, c: t.c, r: t.r, ac: u.c, ar: u.r };
  if (ploy.id === 'douse') { delete G.fires[K(u.c, u.r)]; nbrs(u.c, u.r).forEach(function (n) { delete G.fires[K(n[0], n[1])]; }); res.success = true; return res; }
  if (ploy.id === 'calm') {                                          // v0.30 수습: 한 번의 판정으로 곁의 아군을 모두 푼다
    res.p = ployChance(u, ploy, null); res.calmed = [];
    if (ployRoll(ploy, t) < res.p) { res.success = true; calmList(u).forEach(function (q) { res.calmed.push(uName(q)); q.status = null; q.stT = 0; }); addMerit(u, 20); }
    else res.success = false;
    return res;
  }
  var tu = t.u || null, p = ployChance(u, ploy, tu);
  res.p = p;
  if (ployRoll(ploy, t) < p) {                                          // v0.9: 미리 정해 둔 결과(같은 턴·같은 계략·같은 대상이면 같다)
    res.success = true;
    applyPloy(u, ploy, t.c, t.r, tu, res);
    addMerit(u, 30);
    if (uHas(u, '파급') && alive(u) && !ploy.foe) {                 // v0.30: 매복 · 이간은 번지지 않는다
      var ns = nbrs(t.c, t.r);
      for (var i = 0; i < ns.length; i++) { var q = UAT[K(ns[i][0], ns[i][1])]; if (q && q.f !== u.f && !q.status) { applyPloy(u, ploy, q.c, q.r, q, res); res.chain = true; break; } }
    }
  } else {
    res.success = false;
    if (tu && uHas(tu, '응수') && alive(u)) {
      res.reflected = true;
      if (ploy.id === 'fire') { setFire(u.c, u.r, 2); if (!uHas(u, '염제')) { var rd = fireDamage(tu); res.selfDmg = rd; if (hurtUnit(u, rd, tu.f, tu)) res.selfDead = true; } }
      else if (!uHas(u, '혜안') && !uHas(u, '평심')) { var rs = ploy.id === 'rumor' ? 'rumor' : 'confuse'; setStatus(u, rs, 2); res.selfSt = rs; res.selfStN = 2; }      // v0.30: 매복 · 이간이 되돌아오면 혼란
    }
  }
  return res;
}

/* ---------- 저장 ---------- */
/* 행동 + 연출용 사건 기록. tf = 맞은 쪽 세력(행동 전 기준) */
function actTargetF(t) { return t && t.u ? t.u.f : (t && t.w ? t.w.f : (t && t.b ? t.b.owner : -1)); }      // v0.35: 망루(t.w)
/* 이 행동이 건드리는 거점·시설의 주인(없으면 -1) — 행동 '전'에 잰다. 화공은 그 칸에 남의 시설이 있으면 시설을 친 것으로 본다 */
function actHoldF(t, ploy) {
  if (!t) return -1;
  if (t.kind === 'base' || t.kind === 'fac') return t.b ? t.b.owner : -1;
  if (ploy && ploy.id === 'fire') { var p = PAT[K(t.c, t.r)]; if (p && G.bases[p.b].plots[p.i].fac) return G.bases[p.b].owner; }
  return -1;
}
function actEv(u, t, res, f, name, ac, ar, tf, hf) {
  if (res && res.ok && G.peace && f === G.player && hf !== undefined && hf >= 0 && hf !== f && !G.peace.broken[hf]) {   // 플레이어가 남의 거점·시설을 먼저 치면 그 세력에 대한 보호가 풀린다
    G.peace.broken[hf] = true;
    if (G.turn < G.peace.until) {                                  // 보호 기간 안에 깼을 때만 화면에 알리고 기록한다
      res.brokePeace = hf;
      logMsg(facName(hf) + '군과의 보호가 풀렸다 — 우리가 먼저 ' + (t.kind === 'base' ? josa(t.b.n, '을를') : '시설을') + ' 침', t.c, t.r, f, 2);
    }
  }
  if (res && res.ok) {
    // 화면 연출에 쓰는 정보: 공격한 부대·맞은 부대의 번호와 병과, 행동 뒤의 자리
    res.aid = u.id; res.atype = u.type; res.af = f; res.ac0 = ac; res.ar0 = ar;
    res.alead = u.off[0]; res.tlead = t && t.u ? t.u.off[0] : -1;
    var df = tf !== undefined && tf >= 0 ? tf : (hf !== undefined ? hf : -1); if (df >= 0 && df !== f) dipHit(f, df, !!res.fell);      // v0.14: 치면 우호가 내려간다(시설을 태운 것도)      // v0.13: 두 부대의 대장(화면의 음성이 쓴다)
    res.ac1 = u.c; res.ar1 = u.r; res.aAlive = !!UMAP[u.id];
    res.tk = t ? t.kind : ''; res.tid = t && t.u ? t.u.id : -1; res.tbase = t && t.b ? t.b.id : -1; res.tf = tf;
    if (t && t.u) { res.tc1 = t.u.c; res.tr1 = t.u.r; res.tAlive = !!UMAP[t.u.id]; res.ttype = t.u.type; }
    ev({ t: 'act', f: f, name: name, ac: ac, ar: ar, tc: t && t.c, tr: t && t.r, tf: tf, res: res });
  }
  return res;
}
function unitAttack(u, t) { var pe = pactErr(u, t); if (pe) return pe; var f = u.f, n = uName(u), ac = u.c, ar = u.r, tf = actTargetF(t), hf = actHoldF(t, null); return actEv(u, t, unitAttack0(u, t), f, n, ac, ar, tf, hf); }
function unitTactic(u, tac, t) { var pe = pactErr(u, t); if (pe) return pe; var f = u.f, n = uName(u), ac = u.c, ar = u.r, tf = actTargetF(t); return actEv(u, t, unitTactic0(u, tac, t), f, n, ac, ar, tf, -1); }
function unitPloy(u, ploy, t) { var pe = pactErr(u, t, ploy); if (pe) return pe; var f = u.f, n = uName(u), ac = u.c, ar = u.r, tf = actTargetF(t), hf = actHoldF(t, ploy); return actEv(u, t, unitPloy0(u, ploy, t), f, n, ac, ar, tf, hf); }

/* ---------- 군사의 헌책(v0.11) ----------
   평소의 조언: 직접 다스리는 거점마다 '할 만한 일'을 후보로 뽑고(counselRaw), 군사의 지력으로 거른다(counsel).
   후보 { kind, b, w(급한 정도), d(알아채기 어려운 정도), x(그 일의 사실들) }. 말은 화면 쪽(counselText)에서 만든다. */
function bestBy(os, f) { var b = null, bv = -1e18; for (var i = 0; i < os.length; i++) { var v = f(os[i]); if (v > bv) { bv = v; b = os[i]; } } return b; }
function nbrThreat(b) {                                    // 길로 이어진 이웃 거점 가운데 다른 세력의 가장 큰 병력 { nb, troops } (없으면 null)
  var best = null;
  ADJ[b.id].forEach(function (e) { var nb = G.bases[e.to]; if (nb.owner >= 0 && nb.owner !== b.owner && (!best || nb.troops > best.troops)) best = { nb: nb.id, troops: nb.troops }; });
  return best;
}
function facGainAt(b, pi, t) { var p = b.plots[pi], g0 = goldIncome(b), f0 = foodIncome(b); p.fac = { t: t, lv: 1, done: true }; var g1 = goldIncome(b), f1 = foodIncome(b); p.fac = null; return { gold: g1 - g0, food: f1 - f0 }; }
function cityFoodTurns(b) { var need = upkeepOf(b); return need > 0 ? Math.floor(b.food / need) : 999; }
/* 무엇을 어디에 지을까: 급한 것(병영이 없다 · 병량 수입이 소비에 못 미친다)이 먼저, 아니면 수입이 가장 크게 느는 자리 → { t, pi, gain, why } 또는 null */
function buildPick(b, thr) {
  var em = [], i;
  for (i = 0; i < b.plots.length; i++) if (!b.plots[i].fac && !UAT[K(b.plots[i].c, b.plots[i].r)]) em.push(i);
  if (!em.length) return null;
  function bestPlot(t) { var bi = em[0], bv = -1e9; em.forEach(function (pi) { var g = facGainAt(b, pi, t), v = g.gold * 3 + g.food / 5; if (v > bv) { bv = v; bi = pi; } }); return { t: t, pi: bi, gain: facGainAt(b, bi, t), v: bv }; }
  function has(t) { for (var j = 0; j < b.plots.length; j++) if (b.plots[j].fac && b.plots[j].fac.t === t) return true; return false; }      // 짓는 중인 것도 센다
  var upkeep = upkeepOf(b) * 9, fi = foodIncome(b), r;
  if (!has('barracks') && thr && b.gold >= FAC.barracks.cost) { r = bestPlot('barracks'); r.why = 'nobarracks'; return r; }
  if (fi < upkeep && b.gold >= FAC.farm.cost) { r = bestPlot('farm'); r.why = 'food'; r.fi = fi; r.upkeep = upkeep; return r; }
  var cands = [];
  ['market', 'farm', 'mint', 'granary'].forEach(function (t) { if (b.gold >= FAC[t].cost) cands.push(bestPlot(t)); });
  cands.sort(function (x, y) { return y.v - x.v; });
  if (cands.length && cands[0].v > 0) { cands[0].why = 'income'; return cands[0]; }
  return null;
}
/* v0.41(83) 형세 · 앞일 · 여러 수. 지력이 COUNSEL.deep 에 못 미치는 군사는 말하지 않는다(counsel 이 거른다) */
function foodOutTurn(b) {                                               // 이대로면 몇 턴 뒤에 병량이 바닥나는가(36턴 안에 바닥나지 않으면 −1): 턴마다 먹고, 분기마다 들어온다
  var need = upkeepOf(b), fd = b.food, x = G.xun, m = G.month, inc = foodIncome(b), t;
  for (t = 1; t <= 36; t++) { fd -= need; if (fd < 0) return t; if (++x > 2) { x = 0; if (++m > 12) m = 1; if (m === 1 || m === 4 || m === 7 || m === 10) fd += inc; } }
  return -1;
}
var CDEEP = { k: '', v: [] };
function counselDeep(f) {                                               // 같은 턴에 병력 · 물자가 그대로면 앞서 헤아린 것을 돌려준다(STATUS 창을 그릴 때마다 묻는다)
  var k = [G.seed0, G.turn, f, G.factions[f].ap, G.units.length], t = 0; G.bases.forEach(function (b) { t += b.troops * 3 + b.gold + b.food + (b.owner + 2) * 7919 * (b.id + 1); }); k = k.concat(t, JSON.stringify(G.dip ? G.dip.pact : 0)).join('|');
  if (CDEEP.k !== k) { CDEEP.v = counselDeep0(f); CDEEP.k = k; }
  return CDEEP.v.map(function (c) { var x = {}, q; for (q in c.x) x[q] = c.x[q]; return { kind: c.kind, b: c.b, w: c.w, d: c.d, deep: 1, x: x }; });
}
function counselDeep0(f) {
  var out = [], F = G.factions[f], bs = directBases(f), all = facBases(f), i;
  if (!bs.length) return out;
  function add(kind, b, w, x) { out.push({ kind: kind, b: b.id, w: w, d: COUNSEL.deep, x: x, deep: 1 }); }
  // 앞일 1: 누가 어디를 노리는가
  var fs = typeof aiForesee === 'function' ? aiForesee(f).filter(function (x) { return !enemyUnitsNear(f, G.bases[x.T].c, G.bases[x.T].r, 4).length; }) : [];
  if (fs.length) { var t0 = fs[0], same = fs.filter(function (x) { return x.T === t0.T; }); add('threat', G.bases[t0.T], 69, { f: t0.f, from: t0.from, T: t0.T, avail: same.filter(function (x) { return x.f === t0.f; }).reduce(function (s, x) { return s + x.avail; }, 0), ready: t0.avail >= t0.need, mine: G.bases[t0.T].troops }); }
  // 앞일 2: 병량이 바닥날 날(코앞의 것은 buyfood 가 말한다)
  var fm = null; bs.forEach(function (b) { if (b.kind !== 'city' || cityFoodTurns(b) < 9) return; var t = foodOutTurn(b); if (t > 0 && (!fm || t < fm.t)) fm = { b: b, t: t }; });
  if (fm) { var src = null; all.forEach(function (q) { if (q.id === fm.b.id || q.kind !== 'city') return; var spare = q.food - upkeepOf(q) * 27; if (spare >= 5000 && (!src || hdist(q.c, q.r, fm.b.c, fm.b.r) < hdist(src.c, src.r, fm.b.c, fm.b.r))) src = q; }); add('famine', fm.b, 66, { t: fm.t, src: src ? src.id : -1 }); }
  // 형세: 길로 맞닿은 세력들
  var nbF = {}; all.forEach(function (b) { ADJ[b.id].forEach(function (e) { var q = G.bases[e.to]; if (q.owner < 0 || q.owner === f) return; var N = nbF[q.owner] || (nbF[q.owner] = { f: q.owner, soft: null, at: b }); if (q.kind === 'city' && (!N.soft || q.troops < N.soft.troops)) { N.soft = q; N.at = b; } }); });
  function power(k) { var t = 0; G.bases.forEach(function (b) { if (b.owner === k) t += b.troops; }); G.units.forEach(function (x) { if (x.f === k) t += x.troops; }); return t; }
  var L = Object.keys(nbF).map(function (k) { var N = nbF[k]; N.pw = power(N.f); N.pact = pactOn(f, N.f); return N; }).sort(function (x, y) { return y.pw - x.pw; }), mine = power(f), big = null, prey = null;
  L.forEach(function (N) { if (!N.pact && !big && N.pw > mine * 1.1) big = N; });
  L.slice().reverse().forEach(function (N) { if (!N.pact && !prey && N.soft && N !== big && N.pw < mine * 0.8) prey = N; });
  if (big && prey && !dipCan(f, big.f, 'truce')) add('grand', bs[0], 64, { big: big.f, bigPw: big.pw, prey: prey.f, at: prey.soft.id, def: prey.soft.troops, mine: mine });
  else if (prey && !big && L.length >= 2) add('grand', prey.at, 56, { big: -1, prey: prey.f, at: prey.soft.id, def: prey.soft.troops, mine: mine });
  // v0.43(99) 우리를 겨눈 연합: 가장 떼어 내기 쉬운 세력
  var CO = coalNow();
  if (CO && CO.vs === f) { var pe = coalMems(CO).filter(function (m) { return !dipCan(f, m, 'truce'); }).map(function (m) { return { f: m, p: dipChance(f, m, 'truce', null) }; }).sort(function (x, y) { return y.p - x.p || x.f - y.f; })[0]; if (pe) add('coal', bs[0], 69, { f: pe.f, lead: CO.lead, n: coalMems(CO).length, rel: relOf(f, pe.f) }); }
  // 여러 수: 지금은 못 치는 가장 약한 이웃 성
  var pl = null; bs.forEach(function (b) {
    if (b.kind !== 'city' || b.troops < 4000) return;
    ADJ[b.id].forEach(function (e) { var T = G.bases[e.to]; if (T.kind !== 'city' || T.owner < 0 || T.owner === f || pactOn(f, T.owner) || (big && T.owner === big.f) || peaceWouldBreak(T.owner)) return;
      var need = Math.round(T.troops * 1.5 + 2000), gap = need - b.troops; if (gap <= 0 || gap > 12000) return; if (!pl || gap < pl.gap) pl = { b: b, T: T, gap: gap, need: need }; });
  });
  if (pl && !out.some(function (o) { return o.kind === 'grand' && o.x.big >= 0 && o.x.at === pl.T.id; })) { out = out.filter(function (o) { return !(o.kind === 'grand' && o.x.at === pl.T.id); }); add('plan', pl.b, 58, { nb: undefined, T: pl.T.id, gap: Math.ceil(pl.gap / 100) * 100, def: pl.T.troops, ram: pl.b.w.ram < 1, mor: pl.b.morale < 80, winter: G.month >= 10 || G.month <= 1 }); }      // 형세의 말과 어긋나지 않게: 같은 성을 두고 '치십시오'와 '때가 아닙니다'를 함께 말하지 않는다
  // 후방에 노는 병력
  var rear = null, front = null; bs.forEach(function (b) { var th = nbrThreat(b); if (!th && b.kind === 'city' && b.troops >= 8000 && (!rear || b.troops > rear.troops)) rear = b; if (th && b.troops < th.troops * 0.8 && (!front || th.troops - b.troops > front.g)) front = { b: b, g: th.troops - b.troops, th: th }; });
  if (rear && front) add('shift', rear, 60, { to: front.b.id, n: rear.troops - 3000, nb: undefined, foe: front.th.nb, foeN: front.th.troops, has: front.b.troops });
  // 주력에 맞는 연구
  if (!techSeen(f).cur) {
    var w = { spear: 0, halberd: 0, bow: 0, cav: 0 }; all.forEach(function (b) { w.spear += b.w.spear; w.halberd += b.w.halberd; w.bow += b.w.bow; w.cav += b.w.horse * 1.2; }); facUnits(f).forEach(function (x) { if (w[x.type] !== undefined) w[x.type] += x.troops; });
    var ty = Object.keys(w).sort(function (x, y) { return w[y] - w[x]; }), got = null;
    ty.slice(0, 2).forEach(function (k) { if (got) return; TECHS.forEach(function (t) { if (got || t.type !== k) return; bs.forEach(function (b) { if (!got && b.gold >= t.gold && !techErr(f, t.id, b)) got = { t: t, b: b, k: k, n: w[k] }; }); }); });
    if (got) add('tech', got.b, 47, { id: got.t.id, type: got.k, n: Math.round(got.n) });
  }
  return out;
}
function counselRaw(f) {
  var F = G.factions[f], out = [], pl = (f === G.player && !G.aiOnly) ? peaceLeft() : 0;
  directBases(f).forEach(function (b) {
    var idle = idleOfficers(b); if (!idle.length) return;
    var city = b.kind === 'city', thr = nbrThreat(b);
    function add(kind, w, d, x) { out.push({ kind: kind, b: b.id, w: w, d: d, x: x || {} }); }
    function best(t) { var o = bestBy(idle, function (q) { return recruitChance(b, q, t) * 1000 - q.id; }); return { t: t.id, o: o.id, p: recruitChance(b, o, t) }; }
    // 훈련
    if (b.morale < 70 && b.troops >= 2000 && F.ap >= AP.train) add('train', 28 + (70 - b.morale) * 0.8 + (thr && !pl && thr.troops > b.troops * 0.7 ? 15 : 0), 30, { morale: b.morale });
    // 이웃의 주인 없는 거점 · 허술한 거점
    if (b.troops >= 3000 && F.ap >= AP.deploy) {
      var vac = null, weak = null;
      ADJ[b.id].forEach(function (e) { var nb = G.bases[e.to]; if (nb.owner < 0) { if (!vac) vac = nb; } else if (nb.owner !== f && nb.troops * 1.5 + 2000 < b.troops && (!weak || nb.troops < weak.troops)) weak = nb; });
      if (vac) add('vacant', 60, 55, { nb: vac.id });
      if (weak) { var brk = f === G.player && !G.aiOnly && peaceWouldBreak(weak.owner); add('strike', 42 + Math.min(15, (b.troops - weak.troops * 1.5 - 2000) / 1000) - (brk ? 14 : 0), 75, { nb: weak.id, def: weak.troops, troops: b.troops, brk: brk }); }
    }
    if (!city) return;
    // 순찰
    if (b.gold >= COST.patrol && F.ap >= AP.patrol) {
      if (b.order < 60) add('patrol', 62 + (60 - b.order) * 0.6, 10, { order: b.order, by: bestBy(idle, function (o) { return Math.max(o.war, o.ldr) + (o.sk === '기강' ? 40 : 0); }).id });
      else if (b.order < 80 && b.gold >= 300) add('patrol2', 22, 45, { order: b.order });
    }
    // 등용: 이 거점의 재야 · 포로, 이웃 세력의 무장(누가 응할지는 군사가 가린다)
    if (F.ap >= AP.recruit) {
      var ts = freeOfficers(b).concat(baseCaptives(b).filter(function (o) { return o.capF === f; })).filter(function (t) { return !askWait(t); });
      if (ts.length) add('recruit', 60, 30, { ts: ts.map(best) });
      var far = poachTargets(b).filter(function (t) { return !askWait(t); }).map(best).filter(function (x) { return x.p >= COUNSEL.poachMin; });
      if (far.length) add('poach', 64, 50, { ts: far });
    }
    // 탐색: 숨은 인재가 있는지(x.hid)는 군사가 헤아린다
    if (F.ap >= AP.search) { var so = bestBy(idle, searchSkill); add('search', 50, 60, { hid: hiddenOfficers(b).length > 0, o: so.id, p: searchChance(b, so) }); }
    // 포상
    if (b.gold >= COST.reward && F.ap >= AP.reward) { var lo = null; baseOfficers(b).forEach(function (o) { if (!isLord(o) && !bondOf(o) && o.loy < 80 && (!lo || o.loy < lo.loy)) lo = o; }); if (lo) add('reward', 40 + (80 - lo.loy) * 1.5, 35, { t: lo.id, loy: lo.loy }); }
    // 징병: 이웃 세력의 병력이 우리보다 많을 때만(병량이 한 분기를 못 버티면 권하지 않는다)
    if (hasFac(b, 'barracks') && b.gold >= COST.draft && b.order >= 30 && F.ap >= AP.draft && thr && b.troops < thr.troops * 0.8 && cityFoodTurns(b) >= 9) {
      var soon = pl <= 9;
      add('draft', soon ? 58 + Math.min(20, (thr.troops - b.troops) / 1000 * 2) : 30, 40, { nb: thr.nb, thr: thr.troops, troops: b.troops, soon: soon, pl: pl, order: b.order });
    }
    // 건설: 무엇을 어디에
    var bp = F.ap >= AP.develop ? buildPick(b, thr) : null;
    if (bp) add('build', (bp.why === 'income' ? 34 : 48) + (b.gold >= FAC[bp.t].cost * 3 ? 10 : 0), 50, { t: bp.t, pi: bp.pi, gain: bp.gain, why: bp.why, fi: bp.fi, upkeep: bp.upkeep, empty: b.plots.filter(function (q) { return !q.fac; }).length });
    // 무기
    if (hasFac(b, 'smithy') && b.gold >= COST.produce && F.ap >= AP.produce) { var arms = b.w.spear + b.w.halberd + b.w.bow; if (b.troops >= 3000 && arms < b.troops * 0.6) add('produce', 30, 45, { arms: arms, troops: b.troops }); }
    // 거래
    if (hasFac(b, 'market') && F.ap >= AP.trade) {
      var ft = cityFoodTurns(b);
      if (ft < 9 && b.gold >= 300) add('buyfood', 66, 30, { ft: ft });
      else if (b.gold < 150 && ft > 40) add('sellfood', 32, 55, { gold: b.gold });
    }
  });
  if (f === G.player && !G.aiOnly) counselDeep(f).forEach(function (x) { out.push(x); });      // v0.41(83)
  var seenNb = {};                                                       // 같은 이웃 거점(빈 곳 · 허술한 곳)은 병력이 가장 많은 우리 거점에서 한 번만
  out.forEach(function (c) { if (c.kind !== 'vacant' && c.kind !== 'strike') return; var k = c.kind + c.x.nb, o = seenNb[k]; if (!o || G.bases[c.b].troops > G.bases[o.b].troops) seenNb[k] = c; });
  return out.filter(function (c) { return (c.kind !== 'vacant' && c.kind !== 'strike') || seenNb[c.kind + c.x.nb] === c; });
}
/* 군사의 눈으로 거른 헌책 { adv, lvl(말의 자세함 0~2), list(급한 것부터) } — 군사가 없으면 뻔한 일(d ≤ 40)만 */
function counsel(f) {
  var A = facAdv(f), raw = counselRaw(f), out = [];
  var acc0 = A ? adviceAcc(A, 0) : 0, amp = A ? COUNSEL.noise * (100 - A.int) / 50 : 0, lvl = !A ? 1 : (A.int >= COUNSEL.detail ? 2 : (A.int >= COUNSEL.some ? 1 : 0));
  raw.forEach(function (c) {
    var key = c.kind + ':' + c.b, b = G.bases[c.b];
    if (!A) { if (c.d > 40) return; if (c.kind === 'recruit') { c.x.pick = c.x.ts[0]; c.x.says = null; } }
    else {
      if (c.kind === 'recruit' || c.kind === 'poach') {                  // 응할 사람을 군사가 가려낸다(맞힐 확률 = 적중률)
        var yes = [], no = [];
        c.x.ts.forEach(function (x) { var t = off(x.t), a = advise(f, recruitRoll(t), recruitRollA(t), x.p, t.int); x.says = !!(a && a.says); (x.says ? yes : no).push(x); });
        yes.sort(function (p1, p2) { return statSum(off(p2.t)) - statSum(off(p1.t)) || p1.t - p2.t; });
        if (c.kind === 'poach') { if (!yes.length) return; c.x.pick = yes[0]; c.x.says = true; }
        else if (yes.length) { c.x.pick = yes[0]; c.x.says = true; c.w = 72 + Math.min(15, statSum(off(yes[0].t)) / 30); }
        else { c.x.pick = no[0]; c.x.says = false; c.w = 18; }
        if (lvl === 0 && c.kind === 'recruit') c.w = 55;                 // 지력이 낮으면 누가 응할지 가리지 못한다
      }
      if (c.kind === 'search') {                                         // 숨은 인재가 있는지: 적중률만큼 바르게 안다(달마다 정해진다)
        var knows = omenRoll('adv|hid' + c.b, true) < acc0, belief = knows ? c.x.hid : !c.x.hid;
        if (!belief) return;
        var sa = advise(f, searchRoll(b), searchRollA(b), c.x.p, 0);
        c.x.says = !!(sa && sa.says); c.w = lvl === 0 ? 40 : (c.x.says ? 68 : 26);
      }
      if (c.deep && A.int < COUNSEL.deep) return;                        // v0.41(83): 형세 · 앞일은 지력 90 부터
      if (c.kind === 'threat') {                                         // 적의 속내: 적중률만큼 맞히고, 아니면 그 세력과 맞닿은 다른 곳을 짚는다
        if (omenRoll('adv|fore' + c.x.f, true) >= acc0) { var alt = facBases(f).filter(function (q) { return q.id !== c.x.T && ADJ[q.id].some(function (e) { return G.bases[e.to].owner === c.x.f; }); })[0]; if (!alt) return; c.x.T = alt.id; c.x.mine = alt.troops; c.b = alt.id; b = alt; key = 'threat:' + alt.id; }
        c.x.sharp = A.int >= COUNSEL.sharp;
      }
      if (c.d > A.int && omenRoll('adv|see|' + key, true) < (c.d - A.int) * COUNSEL.seeK) return;      // 놓쳤다
    }
    c.key = key; c.lvl = lvl;
    c.ws = c.w + (A ? (omenRoll('adv|w|' + key) / 100 - 0.5) * amp : 0);
    out.push(c);
  });
  out.sort(function (a, b2) { return b2.ws - a.ws || a.b - b2.b || (a.kind < b2.kind ? -1 : 1); });
  return { adv: A, lvl: lvl, list: out };
}

/* ================= 수명 · 후계(v0.23) =================
   무장마다 by(태어난 해) · dy(수명이 다하는 해) · dm(그 달)이 있다 — 명부(roster.js)에서 온다. 병사 · 자연사한 사람은 역사의 그 해, 처형 · 전사한 사람은 더 오래 산다.
   달이 바뀔 때(roundEnd) lifeTick 이 본다: LIFE.warn 달 앞서 병석에 눕고(알림), 때가 되면 숨을 거둔다. 출진 · 이동 중이면 거점에 돌아올 때까지 버틴다.
   군주가 죽으면 succeed — 뒤를 이을 사람이 없으면 세력이 무너진다(거점은 주인 없는 땅이 된다). 판의 난수(rnd)는 쓰지 않는다(omenRoll). */
function ageOf(o) { return o && o.by ? ((o.st === 'dead' && o.died ? o.died : G.year) - o.by + 1) : 0; }      // 세는나이(태어난 해가 한 살)
function lifeDue(o, ahead) { return !!o.dy && G.year * 12 + G.month + (ahead || 0) >= o.dy * 12 + (o.dm || 6); }
function offAt(o) {                        // 무장이 있는 곳 { c, r }
  if (o.unit !== null && o.unit !== undefined && UMAP[o.unit]) return { c: UMAP[o.unit].c, r: UMAP[o.unit].r };
  var b = G.bases[o.st === 'travel' && o.dest >= 0 ? o.dest : o.loc] || G.bases[0];
  return { c: b.c, r: b.r };
}
function lifeTick() {
  if (G.life !== 1) return;
  for (var i = 0; i < G.officers.length; i++) {
    var o = G.officers[i];
    if (o.st === 'dead' || !o.dy) continue;
    if (o.st === 'hidden') { if (lifeDue(o)) { itemsLeave(o, -1); o.st = 'dead'; o.died = G.year; } continue; }      // 세상에 나오기 전에 떠났다
    if (!lifeDue(o, LIFE.warn)) continue;
    if (!lifeDue(o)) {
      if (!o.sick) {
        o.sick = 1;
        if (o.f >= 0 && o.st !== 'captive') {
          var p = offAt(o), lord = isLord(o);
          logMsg(josa(o.n, '이가') + ' 병석에 누웠다(' + ageOf(o) + '세)', p.c, p.r, o.f, (o.f === G.player ? 1 : 0) + (lord ? 1 : 0));      // 남의 무장은 알리지 않는다(군주만 '천하의 움직임'에)
          if (o.f === G.player && !G.aiOnly) ev({ t: 'news', f: o.f, c: p.c, r: p.r, warn: 1, text: '<b>' + josa(o.n, '이가') + ' 병석에 누웠습니다</b> (' + ageOf(o) + '세)' + (lord ? ' — 후계를 정해 두십시오' : '') });
        }
      }
      continue;
    }
    if (o.unit !== null || o.st === 'travel') continue;
    officerDies(o);
  }
}
function deathWord(o) { return ageOf(o) >= 70 ? '노환으로 별세' : '병사'; }
function officerDies(o) {
  var f = o.f, F = f >= 0 ? G.factions[f] : null, cap = o.st === 'captive', p = offAt(o), age = ageOf(o), word = deathWord(o);
  if (cap) { var hb = G.bases[o.loc], ci = hb ? hb.captives.indexOf(o.id) : -1; if (ci >= 0) hb.captives.splice(ci, 1); }
  if (F && F.alive && F.lord === o.id) { succeed(f, o, age, word); return; }
  itemsLeave(o, cap ? -1 : f);                                       // v0.31: 가진 보물은 제 세력의 보물고로
  o.st = 'dead'; o.died = G.year; o.unit = null; o.capF = -1; o.f = -1; o.job = null; delete o.sick;
  if (!F || !F.alive) return;
  logMsg(o.n + ' ' + word + ' (향년 ' + age + '세)', p.c, p.r, f, f === G.player ? 2 : 0);
  if (f === G.player && !G.aiOnly) ev({ t: 'died', f: f, c: p.c, r: p.r, id: o.id, word: word, age: age, cap: cap ? 1 : 0, at: G.bases[o.loc] ? G.bases[o.loc].n : '' });      // v0.41(91): 초상과 함께
  if (F.heir === o.id) F.heir = -1;
  if (F.adv === o.id) autoAdvisor(f);
  if (f === G.player) corpsFix();
}
function isWoman(o) { return SCENARIO.women.indexOf(o.n) >= 0 || o.sex === 'f'; }
function heirOk(o, f) { return !!o && o.f === f && (o.st === 'active' || o.st === 'travel') && G.factions[f].lord !== o.id; }
function heirOf(f) { var F = G.factions[f], o = (F && F.heir !== undefined && F.heir >= 0) ? off(F.heir) : null; return heirOk(o, f) ? o : null; }      // 정해 둔 후계(없으면 null)
function heirClass(o, L, F) {              // 0 정해 둔 후계 · 1 아들 · 2 형제 · 3 그 밖의 혈연(남) · 4 혈연(여) · 5 남 · 6 남(여)
  if (F.heir === o.id) return 0;
  var w = isWoman(o);
  if (o.dad && o.dad === L.n && !w) return 1;
  if (o.dad && L.dad && o.dad === L.dad && !w) return 2;
  return kinOf(o, L) ? (w ? 4 : 3) : (w ? 6 : 5);
}
function heirScore(o) { return o.cha * 2 + o.ldr + o.pol; }      // 혈연이 없을 때: 매력을 가장 크게, 통솔 · 정치를 함께 본다
function heirRank(f) {                     // 뒤를 이을 차례대로
  var F = G.factions[f], L = off(F.lord), cl = {};
  var os = G.officers.filter(function (o) { return heirOk(o, f); });
  os.forEach(function (o) { cl[o.id] = heirClass(o, L, F); });
  os.sort(function (a, b) { var x = cl[a.id], y = cl[b.id]; return x - y || ((x === 1 || x === 2) ? (a.by || 999) - (b.by || 999) : ((x === 3 || x === 4) ? b.cha - a.cha : heirScore(b) - heirScore(a))) || a.id - b.id; });
  return os;
}
function heirNext(f) { var r = heirRank(f); return r.length ? r[0] : null; }
function cmdHeir(id) {                     // 후계를 정한다(같은 사람을 다시 고르면 푼다). 행동력을 쓰지 않는다
  var f = G.player, F = G.factions[f], o = id >= 0 ? off(id) : null;
  if (id < 0 || F.heir === id) { F.heir = -1; return { ok: true, off: true }; }
  if (!heirOk(o, f)) return ERR('후계로 세울 수 없습니다');
  F.heir = id;
  return { ok: true };
}
/* h 가 뒤를 이으면 무장들이 어떻게 되는가 → { kin: 군주의 혈연인가, house: 한집안인가(혈연 · 의형제 · 부부 — 선대의 인연이 이어진다), rel: 군주와의 사이,
   keep: 인연이 이어지는 사람 수, fam: [일가인데 인연이 끊기는 사람], vas: [심복인데 끊기는 사람], n: 인연이 없는 사람 수, p: 그들이 흔들릴 확률(%, 공적이 새 군주보다 낮은 사람 기준) } */
function heirForecast(f, h) {
  var F = G.factions[f], L = off(F.lord), past = (F.past || []).concat([L.n]), pastD = (F.pastD || []).slice(), out = { keep: 0, fam: [], vas: [], n: 0, kin: kinOf(h, L), house: famName(L.n, L.dad || '', h), rel: bondOf(h) || '' };
  while (pastD.length < past.length - 1) pastD.unshift('');
  pastD.push(L.dad || '');
  G.officers.forEach(function (o) {
    if (!heirOk(o, f) || o.id === h.id) return;
    var ob = bondOf(o), nb = bondUnder(o, h, past, pastD);
    if (nb) out.keep++;
    else if (ob) (ob === '심복' || ob === '세신' ? out.vas : out.fam).push(o);
    else out.n++;
  });
  out.p = clamp(Math.round(HEIR.base + (L.cha - h.cha) * HEIR.cha - (F.heir === h.id ? HEIR.named : 0)), HEIR.min, HEIR.max);
  return out;
}
function succeed(f, old, age, word) {
  var F = G.factions[f], h = heirNext(f), p = offAt(old), named = !!h && F.heir === h.id, i;
  var os = G.officers.filter(function (o) { return o.f === f && o.id !== old.id && (o.st === 'active' || o.st === 'travel' || o.st === 'captive'); }), ob = {};
  os.forEach(function (o) { ob[o.id] = bondOf(o); });                    // 선대와의 인연(바꾸기 전에 적어 둔다)
  itemsInherit(old, h, f);                                           // v0.31: 보물은 뒤를 잇는 사람에게
  old.st = 'dead'; old.died = G.year; old.unit = null; old.capF = -1; old.f = -1; old.job = null; delete old.sick;
  if (!h) {
    logMsg(old.n + ' ' + word + ' (향년 ' + age + '세) — 뒤를 이을 사람이 없다', p.c, p.r, f, f === G.player ? 3 : 1);
    if (!G.aiOnly) ev({ t: 'died', f: f, c: p.c, r: p.r, id: old.id, word: word, age: age, lord: 1, heir: -1 });
    factionCollapse(f);
    return null;
  }
  var kin = kinOf(h, old), house = famName(old.n, old.dad || '', h), hm = h.merit, rows = [], keep = 0;
  function span(key, a) { return a[0] + omenRoll(key + '|v') / 100 * (a[1] - a[0]); }
  F.past = (F.past || []).concat([old.n]); F.pastD = (F.pastD || []).concat([old.dad || '']);
  while (F.pastD.length < F.past.length) F.pastD.unshift('');
  chrEv('lord', f, old.n, h.n, word);
  F.lord = h.id; F.name = h.n; F.heir = -1;
  h.loy = 100; h.merit = Math.max(h.merit, 2000);
  if (!facAdv(f)) autoAdvisor(f);
  for (i = 0; i < os.length; i++) {
    var o = os[i]; if (o.id === h.id) continue;
    var was = ob[o.id], now = bondOf(o), key = 'succ|' + f + '|' + o.id + '|' + old.id, d = 0, why = '';
    if (now) { if (o.loy < 100) { rows.push([o.id, o.loy, 100, now]); } o.loy = 100; keep++; continue; }
    if (was) {
      var fam = !(was === '심복' || was === '세신');
      if (fam || omenRoll(key + '|p') < HEIR.bondP) { d = -span(key, fam ? HEIR.kin : HEIR.bond); why = josa(old.n, '과와') + ' ' + was; }
    } else {
      var pr = clamp(HEIR.base + (old.cha - h.cha) * HEIR.cha + (o.merit > hm ? HEIR.merit : 0) - (named ? HEIR.named : 0), HEIR.min, HEIR.max);
      if (omenRoll(key + '|p') < pr) { d = -span(key, HEIR.drop); why = o.merit > hm ? '공적이 더 높다' : ''; }
      else if (h.cha - old.cha >= HEIR.upAt && omenRoll(key + '|u') < HEIR.upP) { d = span(key, HEIR.up); why = '새 주군의 덕'; }
    }
    d = Math.round(d);
    if (d) { var l0 = o.loy; o.loy = clamp(o.loy + d, 10, 100); if (o.loy !== l0) rows.push([o.id, l0, o.loy, why]); }
  }
  var down = rows.filter(function (r) { return r[2] < r[1]; }).length;
  logMsg(old.n + ' ' + word + ' (향년 ' + age + '세) — ' + josa(h.n, '이가') + ' 뒤를 이었다' + (house ? '' : ' (한집안이 아니다)') + (down ? ' · 충성이 흔들린 무장 ' + down + '명' : ''), p.c, p.r, f, f === G.player ? 3 : 1);
  if (!G.aiOnly) ev({ t: 'died', f: f, c: p.c, r: p.r, id: old.id, word: word, age: age, lord: 1, heir: h.id });      // v0.41(91)
  if (f === G.player) { G.succ = { turn: G.turn, old: old.id, heir: h.id, kin: kin, house: house, named: named, keep: keep, rows: rows }; corpsFix(); }      // 내 차례가 오면 화면이 알린다(ui_panels.js 의 succShow)
  return h;
}
function factionCollapse(f) {              // 뒤를 이을 사람이 없다: 거점은 주인 없는 땅이 되고 세력은 사라진다
  for (var i = 0; i < G.bases.length; i++) {
    var b = G.bases[i], j; if (b.owner !== f) continue;
    for (j = 0; j < b.plots.length; j++) { var uf = b.plots[j].fac; if (uf && !uf.done) { freeBuilders(uf, true); b.plots[j].fac = null; } }
    var held = b.captives.slice();
    for (j = 0; j < held.length; j++) { var cp = off(held[j]); if (cp && cp.capF === f) releaseCaptive(cp); }
    b.owner = -1; b.troops = 0; if (b.corps) b.corps = 0;
  }
  checkFaction(f);
}
/* 수명을 켜고 끈다(이 판). 켤 때 이미 수명이 지나 있는 사람은 한꺼번에 떠나지 않도록 1 ~ LIFE.old 년에 걸쳐 흩는다 */
function lifeSet(on) {
  if (on) {
    G.officers.forEach(function (o) { if (o.dy && o.st !== 'dead' && o.st !== 'hidden' && lifeDue(o)) { o.dy = G.year + 1 + (strHash(o.n) >>> 0) % LIFE.old; o.late = 1; } });
    G.life = 1;
  } else { G.life = 0; G.officers.forEach(function (o) { if (o.sick) delete o.sick; }); }
  return G.life === 1;
}
/* ================= 아이(v0.23) =================
   해가 바뀔 때(roundEnd) birthTick: ① 명부의 아이가 태어나는 해면 알린다 ② 벼슬하는 남자 무장에게서 가상의 아이가 태어난다(BIRTH). 판의 난수(rnd)는 쓰지 않는다(omenRoll · strHash). */
function surnameOf(n) { return (n.length >= 3 && SURN2.indexOf(n.slice(0, 2)) >= 0) ? n.slice(0, 2) : n.charAt(0); }
function kidsOf(o) { return G.officers.filter(function (k) { return k.dad === o.n; }); }
function kidName(o, used, girl) {           // v0.24: girl = 딸의 이름
  var L = girl ? GIRL_NAMES : KID_NAMES, sur = surnameOf(o.n), N = L.length, h = strHash('kid|' + o.id + '|' + G.year + '|' + (G.seed0 | 0)) >>> 0, i, nm;
  for (i = 0; i < N; i++) { nm = sur + L[(h + i) % N]; if (!used[nm]) return nm; }
  for (i = 0; i < N * 4; i++) { nm = sur + L[(h + i) % N] + L[((h >>> 9) + i * 3) % N]; if (!used[nm]) return nm; }
  return null;
}
/* v0.24 공용 초상 고르기: 가장 뛰어난 능력의 갈래에서 아직 덜 쓰인 그림을 준다. 그 갈래의 그림이 모두 쓰였으면 둘째로 뛰어난 능력의 갈래에 남은 그림을 먼저 쓴다.
   죽은 사람이 쓰던 그림은 다시 돈다. 같은 만큼 쓰인 그림 사이에서는 이름으로 정해지는 차례(판의 난수는 쓰지 않는다) */
function porCat(o) { var ks = POOL.key, c = 0, i; for (i = 1; i < ks.length; i++) if (o[ks[i]] > o[ks[c]]) c = i; return c; }
function poolPick(o) {
  var s = isWoman(o) ? 'gf' : 'gm', ks = POOL.key, c1 = porCat(o), c2 = -1, use = {}, best = null, i, r, j;
  for (i = 0; i < ks.length; i++) if (i !== c1 && (c2 < 0 || o[ks[i]] > o[ks[c2]])) c2 = i;
  for (i = 0; i < G.officers.length; i++) { var p = G.officers[i]; if (p !== o && p.kid && p.st !== 'dead' && p.por) use[p.por] = (use[p.por] || 0) + 1; }      // 아이들끼리만 센다(명부의 사람이 쓰는 것은 세지 않는다)
  for (r = 0; r < 2; r++) {
    var c = r ? c2 : c1;
    for (j = 1; j <= POOL.n[c]; j++) {
      var key = s + (c + 1) + (j < 10 ? '0' : '') + j, score = (use[key] || 0) * 2 + r, h = strHash(o.n + '|' + key) >>> 0;
      if (!best || score < best[0] || (score === best[0] && h < best[1])) best = [score, h, key];
    }
  }
  return best[2];
}
function makeKid(o, used, mom) {             // v0.31: mom = 어머니(직접 맺은 배우자) — 있으면 두 사람의 능력을 함께 닮는다
  var key = 'kid|' + o.id + '|' + G.year;
  function roll(k) { return omenRoll(key + '|' + k) / 100; }
  var girl = roll('sex') * (BIRTH.boy + BIRTH.girl) >= BIRTH.boy, nm = kidName(o, used, girl); if (!nm) return null;      // v0.24: 성비
  function own(p, k) { return p[k] - itemBonus(p, k); }                  // 보물의 덤은 물려주지 않는다
  function stat(k) { return clamp(Math.round((mom ? (own(o, k) + own(mom, k)) / 2 : own(o, k)) * BIRTH.inh + 60 * (1 - BIRTH.inh) + (roll(k) * 2 - 1) * BIRTH.vr), 20, 97); }
  var L = 'CBAS', apt = '', i, r, x;
  for (i = 0; i < 5; i++) { x = L.indexOf(o.apt.charAt(i)); r = roll('a' + i); if (r < 0.25) x = Math.max(0, x - 1); else if (r > 0.9) x = Math.min(3, x + 1); apt += L.charAt(x); }
  var k = { id: G.officers.length, n: nm, ldr: stat('ldr'), war: stat('war'), int: stat('int'), pol: stat('pol'), cha: stat('cha'), apt: apt, sk: '', por: '', f: -1, st: 'hidden', loc: cityOf(o.loc), unit: null, loy: 100, merit: 0, acted: false,
    y: G.year + BIRTH.grow, j: facHouse(o.f), capF: -1, dest: -1, eta: 0, pf: -1, by: G.year, dy: 0, dm: 1 + Math.floor(roll('dm') * 12), dad: o.n, kid: 1 };
  k.bp = k.loc;                                                          // v0.37(51): 태어난 곳(열전에 적는다)
  r = roll('sk') * 100;
  if (o.sk && r < BIRTH.skP) k.sk = o.sk; else if (mom && mom.sk && r < BIRTH.skP + TIE_K.momSk) k.sk = mom.sk; else if (r >= 100 - BIRTH.skR) k.sk = BIRTH.sk[Math.floor(roll('sk2') * BIRTH.sk.length)];
  if (mom) k.mom = mom.n;
  if (girl) k.sex = 'f';
  k.por = poolPick(k);                                                   // v0.24: 능력에 맞는 공용 초상
  k.dy = k.by + BIRTH.life[0] + Math.floor(roll('life') * (BIRTH.life[1] - BIRTH.life[0] + 1));
  return k;
}
function birthNote(fa, k) {
  var p = offAt(fa), mine = fa.f === G.player, w = isWoman(k) ? '딸' : '아들';
  var par = k.mom ? josa(fa.n, '과와') + ' ' + k.mom : fa.n;                 // v0.31: 부부의 아이는 두 사람의 이름으로
  logMsg(par + '에게 ' + w + ' ' + josa(k.n, '이가') + ' 태어났다', p.c, p.r, fa.f, mine ? 1 : 0);
  if (mine && !G.aiOnly) ev({ t: 'news', f: fa.f, c: p.c, r: p.r, text: '<b>' + par + '에게 ' + w + ' ' + josa(k.n, '이가') + ' 태어났습니다</b> — ' + k.y + '년에 장성합니다' });
}
function birthTick() {
  var n0 = G.officers.length, used = null, i, made = 0;
  for (i = 0; i < n0; i++) {
    var o = G.officers[i];
    if (o.st === 'hidden' && o.dad && !o.kid && o.by === G.year) { var fa = offByName(o.dad); if (fa && fa.st !== 'dead' && fa.f >= 0) birthNote(fa, o); continue; }      // ① 명부의 아이
    if (G.life !== 1 || o.f < 0 || !(o.st === 'active' || o.st === 'travel') || !o.by || o.sick || o.n.length > 3 || isWoman(o) || BIRTH.skip.indexOf(o.n) >= 0) continue;      // ② 가상의 아이: 수명을 켠 판에서만
    var age = ageOf(o); if (age < BIRTH.min || age > BIRTH.max) continue;
    var wife = wifeOf(o);                                                // v0.31: 직접 맺은 부부에게는 아이가 훨씬 잘 태어난다
    if (omenRoll('birth|' + o.id + '|' + G.year) >= (wife ? TIE_K.wedP : (isLord(o) ? BIRTH.lord : BIRTH.p))) continue;
    if (kidsOf(o).length >= BIRTH.kids) continue;
    if (!used) { used = {}; for (var j = 0; j < G.officers.length; j++) used[G.officers[j].n] = 1; }
    var k = makeKid(o, used, wife); if (!k) continue;
    used[k.n] = 1; G.officers.push(k); birthNote(o, k); made++;
  }
  return made;
}
/* v0.37(14) 신무장: 직접 만든 무장들(defs — 화면이 기기에 적어 둔 것)을 새 판에 넣는다. 내 군주가 있는 성에서 내 세력의 무장으로 시작한다 → 넣은 수.
   값은 여기서 다시 고른다(범위 · 합 · 적성 · 특기 · 초상). 명부나 이 판의 누구와 이름이 같으면 넣지 않는다(이름으로 찾는 것이 많다) */
function customClean(x) {                                             // 정의 하나를 규칙에 맞게 다듬는다(안 되면 null)
  if (!x || typeof x.n !== 'string') return null;
  var n = x.n.replace(/\s+/g, ''), K = CUSTOM_K, ks = ['ldr', 'war', 'int', 'pol', 'cha'], o = { n: n }, sum = 0, i, pts = 0;
  if (!n.length || n.length > 4 || /[<>&"']/.test(n)) return null;
  for (i = 0; i < 5; i++) { var v = Math.round(+x[ks[i]]); if (!(v >= K.lo)) v = K.lo; if (v > K.hi) v = K.hi; o[ks[i]] = v; sum += v; }
  for (i = 4; sum > K.sum && i >= 0; i--) { var cut = Math.min(sum - K.sum, o[ks[i]] - K.lo); o[ks[i]] -= cut; sum -= cut; }      // 합이 넘치면 뒤의 능력부터 깎는다
  var apt = /^[SABC]{5}$/.test(x.apt || '') ? x.apt : 'BBBBB', a2 = '';
  for (i = 0; i < 5; i++) { var p = 'CBAS'.indexOf(apt.charAt(i)); if (pts + p > K.apt) p = Math.max(0, K.apt - pts); pts += p; a2 += 'CBAS'.charAt(p); }
  o.apt = a2; var sk2 = skNow(x.sk); o.sk = (sk2 && customSkills().indexOf(sk2) >= 0) ? sk2 : '';
  o.por = CUSTOM_POR.indexOf(x.por) >= 0 ? x.por : CUSTOM_POR[0];
  o.sex = /^n37f/.test(o.por) ? 'f' : 'm';
  p = 'CBAS'.indexOf(x.nav || 'C'); if (p < 0) p = 0; if (pts + p > K.apt) p = Math.max(0, K.apt - pts); o.nav = 'CBAS'.charAt(p);      // v0.55 수군 적성
  var by = Math.round(+x.by); o.by = by >= K.byLo && by <= K.byHi ? by : K.by;                                          // v0.55 생년(적어 두지 않은 옛 정의는 170년)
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
/* v0.55 나이: custAge(x, 해) 세는나이(0 이하면 아직 태어나지 않았다) · custDy(x) 수명이 다하는 해 · custPhase(x, 해) 'ok' 나온다 · 'kid' 아직 어리다(장성하면 온다) · 'dead' 이미 세상을 떠났다 */
function custAge(x, y) { return y - x.by + 1; }
function custDy(x) { return x.by + CUSTOM_K.life[0] + (strHash('cust|' + x.n) >>> 0) % (CUSTOM_K.life[1] - CUSTOM_K.life[0] + 1); }
function custPhase(x, y) { return y >= custDy(x) ? 'dead' : (custAge(x, y) < CUSTOM_K.adult ? 'kid' : 'ok'); }
function custOn(defs, S) {
  var used = {}, out = []; S.officers.forEach(function (o) { used[o.n] = 1; });
  (defs || []).forEach(function (q) { if (!q || q.on === false || out.length >= CUSTOM_K.n) return; var x = customClean(q); if (!x || used[x.n] || custPhase(x, S.year) === 'dead') return; used[x.n] = 1; out.push(x); });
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
    var h = strHash('cust|' + x.n) >>> 0, kid = custPhase(x, S.year) === 'kid', o = { n: x.n, ldr: x.ldr, war: x.war, int: x.int, pol: x.pol, cha: x.cha, apt: x.apt, sk: x.sk, por: x.por, nav: x.nav, f: f, c: c, y: S.year,
      by: x.by, dy: custDy(x), dm: 1 + (h >>> 8) % 12, cust: 1 };
    if (kid) { o.st = 'hidden'; o.y = x.by + K.adult - 1; if (f >= 0) o.j = S.factions[f].n; o.f = -1; }      // v0.55: 아직 어리다 — 숨어 있다가 장성하는 해에 섬길 군주에게(없으면 그 도시의 재야로)
    if (st) o.st = st; if (x.sex === 'f') o.sex = 'f'; return o;
  }
  L.forEach(function (x) { if (x.at === 'lord' && custPhase(x, S.year) === 'kid') x.at = 'free'; });      // v0.55: 어린 군주는 세력을 세우지 못한다 — 장성하면 재야로 나온다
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
      desc: custAge(x, S.year) + '세. ' + (from >= 0 ? S.factions[from].n + '에게서 ' + josa(home, '을를') + ' 얻어 따로 섰다.' : '빈 성 ' + home + '에 깃발을 올렸다.') + ' 이름 없던 사람이 천하에 뜻을 둔다.' });
    add.push(so(x, fi, home));
  });
  L.forEach(function (x) {
    if (x.at === 'lord') return;
    var f = x.at === 'serve' ? custFac(S, x.to) : -1, C;
    if (f >= 0) { add.push(so(x, f, S.factions[f].cities[0])); if (cnt[f] !== undefined && custPhase(x, S.year) === 'ok') cnt[f]++; return; }
    C = MAPDATA.bases.filter(function (b) { return b.k !== 'gate'; }); add.push(so(x, -1, C[(strHash(x.n + '|' + (seed || 0)) >>> 0) % C.length].n, 'hidden'));
  });
  for (k in cnt) {                                                     // 부하가 적은 새 군주: 둘레의 재야가 따라나선다
    var hb2 = MAPDATA.bases[baseByName(S.factions[k].cities[0])], P = [];
    for (i = 0; i < S0.officers.length; i++) { var o = S.officers[i]; if (o.f < 0 && (o.st === 'hidden' || o.st === 'free') && !o.j && S.year - o.by >= 17 && o.dy > S.year + 3 && Math.max(o.ldr, o.war, o.int, o.pol, o.cha) <= K.mateMax && baseByName(o.c) >= 0) P.push({ i: i, l: o.y > S.year ? 1 : 0, d: custDist(MAPDATA.bases[baseByName(o.c)], hb2) }); }
    P.sort(function (a, b) { return (a.l - b.l) || (a.d - b.d) || (a.i - b.i); }); P.slice(0, Math.max(0, K.mates - cnt[k])).forEach(function (q) { edit(q.i, { f: +k, c: S.factions[k].cities[0], st: 'active' }); });
  }
  S.officers = S.officers.concat(add);
  return S;
}
function customSkills() { var out = [], k; for (k in SKILL_TAG) out.push(k); return out; }
function customAdd(defs) {
  if (!G || G.aiOnly || !defs || !defs.length) return 0;
  var me = G.player, L = off(G.factions[me].lord), hb = (L.unit === null) ? G.bases[L.loc] : nearestOwnBase(me, UMAP[L.unit].c, UMAP[L.unit].r), used = {}, n = 0, kid = 0, i;
  if (!hb || hb.owner !== me) return 0;
  for (i = 0; i < G.officers.length; i++) used[G.officers[i].n] = 1;
  for (i = 0; i < defs.length && n + kid < CUSTOM_K.n; i++) {
    var x = customClean(defs[i]); if (!x || used[x.n]) continue;
    var ph = custPhase(x, G.year), h = strHash('cust|' + x.n) >>> 0; if (ph === 'dead') continue;      // v0.55
    var o = { id: G.officers.length, n: x.n, ldr: x.ldr, war: x.war, int: x.int, pol: x.pol, cha: x.cha, apt: x.apt, sk: x.sk, por: x.por, f: me, st: 'active', loc: hb.id, unit: null, loy: 95, merit: Math.max(0, (x.ldr + x.war - 120) * 20), acted: false,
      y: G.year, j: null, capF: -1, dest: -1, eta: 0, pf: me, by: x.by, dy: custDy(x), dm: 1 + (h >>> 8) % 12, nav: x.nav, cust: 1, grown: 1 };
    if (x.sex === 'f') o.sex = 'f';
    if (ph === 'kid') { o.st = 'hidden'; o.f = -1; o.y = x.by + CUSTOM_K.adult - 1; o.j = G.factions[me].n0 || facName(me); o.loy = 0; o.merit = 0; kid++; } else n++;      // v0.55: 장성하는 해에 우리 군에 온다
    G.officers.push(o); used[o.n] = 1;
  }
  if (n) logMsg('직접 만든 무장 ' + n + '명이 ' + hb.n + '에서 우리 군에 가담했다', hb.c, hb.r, me, 1);
  return n;
}
function serialize() { return JSON.stringify(G); }
/* v0.17: 무장이 늘었다. 옛 저장에는 앞쪽 사람들만 있으므로(번호는 그대로다) 명부의 뒤쪽을 덧붙인다 → 더한 수.
   · 194년에 세력에 있던 사람: 그 세력이 살아 있으면 그 세력에(본래의 도시를 아직 쥐고 있으면 거기, 아니면 군주가 있는 거점 · 그 세력의 첫 거점). 망했으면 그 도시의 재야로.
   · 재야 · 뒷날 나오는 사람: 새 판과 똑같이 숨은 채로(등장 연도가 되면 탐색으로 찾거나, 정해진 군주에게 간다). */
function rosterGrow(g) {
  var n0 = g.officers.length, i, n = 0;
  if (n0 >= SCENARIO.officers.length) return 0;
  for (i = 0; i < n0; i++) if (!SCENARIO.officers[i] || SCENARIO.officers[i].n !== g.officers[i].n) return 0;       // 다른 명부로 만든 저장이면 건드리지 않는다
  for (i = n0; i < SCENARIO.officers.length; i++) { growOfficer(g, SCENARIO.officers[i]); n++; }
  return n;
}
/* 명부의 한 사람을 저장본의 맨 뒤에 더한다(v0.45: 번호는 지금의 사람 수 — 아이나 신무장이 뒤에 있어도 된다) */
function growOfficer(g, so) {
    var loc = baseByName(so.c), b = g.bases[loc];
    var o = { id: g.officers.length, n: so.n, ldr: so.ldr, war: so.war, int: so.int, pol: so.pol, cha: so.cha, apt: so.apt, sk: so.sk || '', por: so.por,
      f: -1, st: (so.st === 'dead' || so.st === 'free') ? so.st : 'hidden', loc: loc, unit: null, loy: 100, merit: 0, acted: false, y: so.y || 0, j: so.j || null, capF: -1, dest: -1, eta: 0, pf: so.f, grown: 1 };      // v0.23: 그 시대에 이미 죽은 사람 · 재야
    lifeInit(o, so);
    var F = so.f >= 0 ? g.factions[so.f] : null;
    if (F && F.alive && SCENARIO.factions[so.f] && (F.n0 || F.name) === SCENARIO.factions[so.f].n) {
      var home = (b && b.owner === so.f) ? b : null, L = g.officers[F.lord], k;
      if (!home && L && L.unit === null && g.bases[L.loc] && g.bases[L.loc].owner === so.f) home = g.bases[L.loc];
      if (!home) for (k = 0; k < g.bases.length && !home; k++) if (g.bases[k].owner === so.f && g.bases[k].kind === 'city') home = g.bases[k];
      if (!home) for (k = 0; k < g.bases.length && !home; k++) if (g.bases[k].owner === so.f) home = g.bases[k];
      if (home) { o.f = so.f; o.st = 'active'; o.loc = home.id; o.merit = Math.max(0, (o.ldr + o.war - 120) * 20); }
    }
    g.officers.push(o);
    return o;
}
/* v0.45(103): 교주. 그 시대에 사섭의 세력이 있는데(명부의 맨 뒤) 저장본에는 없으면 붙인다. 이미 그가 떠난 해(226)가 지났으면 망한 세력으로 */
var SOUTH_P = ['사섭', '사일', '사유', '사무', '사휘', '오거'];
function southFac(g) {
  var L = SCENARIO.factions, n = L.length, sf = L[n - 1], i; if (sf.n !== '사섭' || g.factions.length !== n - 1) return 0;
  for (i = 0; i < n - 1; i++) if ((g.factions[i].n0 || g.factions[i].name) !== L[i].n) return 0;
  g.factions.push({ id: n - 1, name: sf.n, color: sf.color, lord: -1, ap: 80, alive: g.year < 226, adv: -1, n0: sf.n, house: sf.house || sf.n, past: [], heir: -1, south: 1 });
  return 1;
}
function southPeople(g) {                                                 // 사람: 이름이 없는 것만
  var have = {}, n = 0; g.officers.forEach(function (o) { have[o.n] = 1; });
  SCENARIO.officers.forEach(function (so) { if (SOUTH_P.indexOf(so.n) < 0 || have[so.n]) return; var o = growOfficer(g, so); if (o.st !== 'dead' && so.dy <= g.year) { o.st = 'dead'; o.f = -1; } n++; });
  g.factions.forEach(function (F) {
    if (!F.south) return; delete F.south;
    var L = g.officers.filter(function (o) { return o.n === '사섭'; })[0]; if (L && L.f === F.id) { F.lord = L.id; L.merit = 2000; } else F.alive = false;
    if (!F.alive) { g.bases.forEach(function (b) { if (b.owner === F.id) { b.owner = -1; b.troops = 0; } }); g.officers.forEach(function (o) { if (o.f === F.id) { o.f = -1; if (o.st === 'active') o.st = 'free'; } }); }
  });
  return n;
}
/* v0.20: 거점이 늘었다(홍농). 옛 저장에는 없다 — 뒤에 덧붙인다(앞선 거점의 번호와 자리는 그대로다).
   주인은 BASE_GROW 가 가리키는 성(장안)을 쥔 세력 — 그 세력이 없으면 빈 성이다. 새 성이 서는 칸에 부대가 있으면 옆 칸으로 비킨다. */
function baseGrow(g) {
  var n0 = g.bases.length, i, j, n = 0;
  if (n0 >= MAPDATA.bases.length || n0 < BASES_OLD) return 0;
  for (i = 0; i < n0; i++) if (!g.bases[i] || g.bases[i].n !== MAPDATA.bases[i].n) return 0;       // 다른 지도로 만든 저장이면 건드리지 않는다
  for (i = n0; i < MAPDATA.bases.length; i++) {
    var mb = MAPDATA.bases[i], ni = BASE_GROW[mb.n] ? baseByName(BASE_GROW[mb.n]) : -1, nb = ni >= 0 && ni < i ? g.bases[ni] : null;      // v0.53: 앞서 덧붙인 성(창오)도 본다
    var own = (nb && nb.owner >= 0 && g.factions[nb.owner] && g.factions[nb.owner].alive !== false) ? nb.owner : -1, sF = g.factions[g.factions.length - 1], has;
    if (sF.south && sF.alive && SCENARIO.factions[sF.id].cities.indexOf(mb.n) >= 0) own = sF.id;      // v0.45: 사섭의 땅
    has = own >= 0 && mb.k === 'city';
    var b = { id: i, n: mb.n, kind: mb.k, c: mb.c, r: mb.r, sz: mb.sz, owner: own, gold: has ? 600 : 0, food: has ? 6000 : 0, troops: has ? 4000 : 0, morale: 60, order: 60,
      dur: MAX_DUR[mb.sz], maxDur: MAX_DUR[mb.sz], w: { spear: has ? 1600 : 0, halberd: has ? 1000 : 0, bow: has ? 1000 : 0, horse: 0, ram: 0 }, plots: [], captives: [], ai: {}, grown: 1 };
    var pl = MAPDATA.plots[mb.n] || [];
    if (g.works && g.works.length) g.works = g.works.filter(function (w) { return !(w.c === mb.c && w.r === mb.r) && !pl.some(function (q) { return q[0] === w.c && q[1] === w.r; }); });      // v0.53: 새 성과 부지에 서 있던 진 · 망루
    for (j = 0; j < pl.length; j++) b.plots.push({ c: pl[j][0], r: pl[j][1], fac: null });
    if (has) ['market', 'farm', 'barracks'].forEach(function (t, k) { if (b.plots[k]) b.plots[k].fac = { t: t, lv: 1, done: true, prog: 0, need: 0, rate: 0, hp: FAC_HP }; });
    g.bases.push(b); n++;
    var us = g.units || [], occ = {}, q, moved;
    for (j = 0; j < us.length; j++) occ[K(us[j].c, us[j].r)] = 1;
    for (j = 0; j < us.length; j++) {
      if (us[j].c !== mb.c || us[j].r !== mb.r) continue;
      var ring = [[mb.c, mb.r]], seen = {}, step; moved = false; seen[K(mb.c, mb.r)] = 1;
      for (step = 0; step < 6 && !moved; step++) {
        var next = [];
        for (q = 0; q < ring.length && !moved; q++) {
          var ns = nbrs(ring[q][0], ring[q][1]);
          for (var z = 0; z < ns.length && !moved; z++) {
            var hk = K(ns[z][0], ns[z][1]), tc = TCH[hk];
            if (seen[hk]) continue; seen[hk] = 1;
            if (tc === 120 || tc === 115 || tc === 109) continue;
            if (!occ[hk] && BAT[hk] === undefined) { delete occ[K(us[j].c, us[j].r)]; us[j].c = ns[z][0]; us[j].r = ns[z][1]; occ[hk] = 1; moved = true; }
            else next.push(ns[z]);
          }
        }
        ring = next;
      }
    }
  }
  return n;
}
function deserialize(s) {
  var g = JSON.parse(s);
  if (!g || g.ver !== 2) return false;
  if (!g.scen) g.scen = '194';                                           // v0.23: 시대(옛 저장은 모두 194년 군웅할거)
  scenarioUse(g.scen);
  southFac(g);                                                           // v0.45: 교주의 세력(거점보다 먼저)
  var grownB = baseGrow(g);                                              // v0.20: 거점이 늘었다(홍농)
  // 초상은 저장본이 아니라 지금 판의 명부를 따른다(예전 저장을 열어도 새로 그린 초상이 나오게)
  for (var i = 0; i < g.officers.length; i++) { var so = SCENARIO.officers[i]; if (so && so.n === g.officers[i].n) g.officers[i].por = so.por; }
  // 세력 색도 지금 판의 색(석채 빛)을 따른다
  for (var j = 0; j < g.factions.length; j++) { var sf = SCENARIO.factions[j]; if (sf && sf.n === (g.factions[j].n0 || g.factions[j].name)) g.factions[j].color = sf.color; }
  // v0.8: 부지가 늘었다(6·8·10 → 10·13·16). 옛 저장에는 앞쪽 부지만 있으므로 뒤에 덧붙인다(앞쪽은 자리·순서가 그대로다)
  for (var bi = 0; bi < g.bases.length; bi++) {
    var gb = g.bases[bi], mb = MAPDATA.bases[bi], pl = (mb && mb.n === gb.n && MAPDATA.plots[gb.n]) || [];
    if (!gb.plots) gb.plots = [];
    for (var pj = gb.plots.length; pj < pl.length; pj++) gb.plots.push({ c: pl[pj][0], r: pl[pj][1], fac: null });
  }
  // v0.8.1: 초반 보호. 0.8까지의 저장에는 없다 — 그 세력의 시작 병력으로 기간을 정해 붙인다(아직 그 기간 안이면 보호받는다. 누구를 먼저 쳤는지는 알 수 없어 비워 둔다)
  if (!g.peace && SCENARIO.factions[g.player]) g.peace = { until: 1 + peaceFor(startTroops(g.player)), broken: {}, v: 2 };
  // v0.9.1: 보호 기간이 짧아졌다(36/24/12턴 → 18/12/9턴). 0.8.1~0.9 에서 시작한 판은 옛 끝이 저장되어 있다 — 새 기간으로 당기되, 불러온 때부터 적어도 30일은 남긴다
  var peaceCut = 0;
  if (g.peace && !g.peace.v) {
    var nu = SCENARIO.factions[g.player] ? 1 + peaceFor(startTroops(g.player)) : g.peace.until;
    if (nu < g.peace.until && g.turn < g.peace.until) { peaceCut = g.peace.until; g.peace.until = Math.max(nu, Math.min(g.peace.until, g.turn + 3)); if (g.peace.until === peaceCut) peaceCut = 0; }
    g.peace.v = 2;
  }
  if (g.seed0 === undefined) g.seed0 = (g.seed ^ 0x2545F491) | 0;        // v0.9: 미리 정해 두는 결과의 고정 씨앗(옛 저장에는 없다 — 열 때 한 번 정해 저장본에 남는다)
  if (!g.corps) { g.corps = []; g.nextCorps = 1; }                         // v0.10: 군단(옛 저장에는 없다)
  for (var fb = 0; fb < g.bases.length; fb++) (g.bases[fb].plots || []).forEach(function (pq) { if (pq.fac && !facHasLv(pq.fac.t) && pq.fac.lv !== 1) pq.fac.lv = 1; });      // v0.18: 레벨이 없는 시설(공방 · 조폐 · 곡창)
  var grown = rosterGrow(g); grown += southPeople(g);                                             // v0.17: 무장이 늘었다 — 옛 저장에 새 무장을 덧붙인다
  g.officers.forEach(function (o) { if (o.sk) o.sk = skNow(o.sk); });        // v0.52: 특기의 새 이름
  g.officers.forEach(function (o) { if ((o.n === '하후돈' && o.sk === '기마') || (o.n === '관색' && o.sk === '창술')) o.sk = '극술'; });      // v0.34(35): 특기를 적성에 맞췄다
  // v0.23: 집안 · 후계 · 수명(옛 저장에는 없다). 이미 수명이 지난 사람은 한꺼번에 떠나지 않도록 1 ~ LIFE.old 년에 걸쳐 흩는다
  for (var hf = 0; hf < g.factions.length; hf++) {
    var HF = g.factions[hf], hs = SCENARIO.factions[hf];
    if (HF.n0 === undefined) HF.n0 = HF.name;
    if (!HF.house) HF.house = (hs && hs.n === HF.n0 && hs.house) || houseName(HF.n0);
    if (!HF.past) HF.past = ((hs && hs.n === HF.n0 && hs.anc) || []).slice();
    if (HF.heir === undefined) HF.heir = -1;
  }
  var lifeNew = g.life === undefined;
  for (var li = 0; li < g.officers.length; li++) {
    var lo = g.officers[li], ls = SCENARIO.officers[li];
    if (!ls || ls.n !== lo.n) continue;
    if (lo.by === undefined) {
      lifeInit(lo, ls);
      if (lifeNew && lo.st !== 'dead' && lo.st !== 'hidden' && lo.dy <= g.year) { lo.dy = g.year + 1 + (strHash(lo.n) >>> 0) % LIFE.old; lo.late = 1; }
    }
  }
  if (lifeNew) g.life = 1;
  for (var xi = 0; xi < g.officers.length; xi++) { delete g.officers[xi].exF; delete g.officers[xi].exTo; }      // v0.28.1: 0.28 이 붙였던 '옛 부하' 표시(이제 쓰지 않는다)
  G = g; reindex(); REPORT = []; EVQ = []; JOT = null;
  if (grown) {
    var gj = 0, galive = 0; for (var gi = G.officers.length - grown; gi < G.officers.length; gi++) { var gn = G.officers[gi]; delete gn.grown; if (gn.st !== 'dead') galive++; if (gn.f >= 0) { gn.loy = loyNat(gn); if (gn.f === G.player) gj++; } }
    var gcap = facCities(G.player)[0] || facBases(G.player)[0];
    if (galive) logMsg('무장이 늘었습니다 — 천하에 ' + galive + '명이 더해졌습니다' + (gj ? ' · 우리 세력에 ' + gj + '명' : ''), gcap ? gcap.c : undefined, gcap ? gcap.r : undefined, G.player, 1);
  }
  G.officers.forEach(function (ko) { if (ko.kid && /^g[mc]\d$/.test(ko.por || '')) ko.por = poolPick(ko); });      // v0.24: 0.23 에서 태어난 아이(옛 공용 초상 열 장)도 새 공용 초상으로
  if (lifeNew) { var lcap = facCities(G.player)[0] || facBases(G.player)[0]; logMsg('수명이 생겼습니다(v0.23) — 무장이 제 수명에 세상을 떠나고 아이가 태어납니다. 메뉴에서 끌 수 있습니다', lcap ? lcap.c : undefined, lcap ? lcap.r : undefined, G.player, 1); }
  if (grownB) for (var gbi = G.bases.length - grownB; gbi < G.bases.length; gbi++) {
    var gnb = G.bases[gbi]; delete gnb.grown;
    logMsg('지도에 새 성이 더해졌습니다 — ' + gnb.n + (gnb.owner >= 0 ? ' · ' + facName(gnb.owner) + '군의 성' : ' · 빈 성'), gnb.c, gnb.r, G.player, 1);
  }
  var tfix = terrainFix();                                               // v0.15: 산이 넓어졌다 — 못 가는 칸에 서 있던 부대를 옮긴다
  for (var ti = 0; ti < tfix.length; ti++) if (tfix[ti].f === G.player) logMsg(uName(tfix[ti]) + ' — 지형이 바뀌어(v0.15) 옆의 갈 수 있는 칸으로 옮겼습니다', tfix[ti].c, tfix[ti].r, G.player, 1);
  corpsFix();
  pastSweep();                                                           // v0.11: 섬겼던 세력(옛 저장에는 없다 — 시나리오의 세력으로 미루어 채운다)
  if (peaceCut) { var pcap = facCities(G.player)[0] || facBases(G.player)[0]; if (pcap) logMsg('초반 보호 기간이 짧아졌습니다(v0.9.1) — 이 판의 보호는 ' + dateOfTurn(G.peace.until - 1) + '까지입니다(전에는 ' + dateOfTurn(peaceCut - 1) + '까지)', pcap.c, pcap.r, G.player, 2); REPORT = []; }
  if (!G.rk36) {                                                     // v0.36(50): 관직(옛 저장에는 없다 — 공적대로 자리를 채운다. 자리가 모자라 내려앉는 사람이 있을 수 있다)
    G.rk36 = 1; var rkN = 0; for (var rf = 0; rf < G.factions.length; rf++) if (G.factions[rf].alive) { var rn = rankAuto(rf); if (rf === G.player) rkN = rn; }
    var rcap = facCities(G.player)[0] || facBases(G.player)[0];
    logMsg('관직이 바뀌었습니다(v0.36) — 높은 자리는 수가 정해져 있고 [인재] 탭의 [관직]에서 임명합니다' + (rkN ? ' · 공적대로 ' + rkN + '명을 앉혔습니다' : '') + ' · 달마다 보수가 나갑니다', rcap ? rcap.c : undefined, rcap ? rcap.r : undefined, G.player, 2);
  }
  if (!G.up39) {                                                     // v0.39(61): 레벨 올리기를 0.37 의 값으로 되돌렸다 — 0.38 의 비싼 값으로 올리던 시설은 공사량을 줄이고 더 낸 금을 돌려준다
    G.up39 = 1; var u39 = upFix39(), u39b = facCities(G.player)[0] || facBases(G.player)[0];
    logMsg('레벨 올리기를 전의 값으로 되돌렸습니다(v0.39) — 모든 시설 금 ' + nf(upCost('market', 1)) + ' · ' + nf(upCost('market', 2)) + ', 정치 조건 없음' + (u39.n ? ' · 올리던 시설 ' + u39.n + '곳의 공사를 줄이고 더 낸 금 ' + nf(u39.gold) + '을 돌려받았습니다' : ''), u39b ? u39b.c : undefined, u39b ? u39b.r : undefined, G.player, 2);
  }
  if (G.court === undefined) {                                       // v0.39(59): 임명의 한계(옛 저장에는 없다 — 이미 앉은 사람은 그대로 두고, 지금의 작위 · 조정을 적어 둔다)
    titleInit();
    if (courtOn() && G.factions[G.player] && G.factions[G.player].alive && rankCap(G.player) < RANKS.length - 1) {
      var c39 = facCities(G.player)[0] || facBases(G.player)[0], k39 = rankCap(G.player);
      logMsg('임명의 한계가 생겼습니다(v0.39) — 조정이 있는 동안은 군주의 작위(' + titleOf(G.player) + ')가 임명할 수 있는 자리의 위를 정합니다: 지금은 ' + rankTitle('m', k39) + ' · ' + rankTitle('c', k39) + '까지. 이미 앉은 사람은 그대로입니다', c39 ? c39.c : undefined, c39 ? c39.r : undefined, G.player, 2);
    }
  }
  if (!G.r38) {                                                      // v0.38: 명부에서 고친 일곱 사람의 나이를 이 판에도 맞춘다
    G.r38 = 1; var r38 = rosterFix38(), r38b = facCities(G.player)[0] || facBases(G.player)[0];
    if (r38.length) logMsg('명부의 나이를 바로잡았습니다(v0.38) — ' + r38.join(' · '), r38b ? r38b.c : undefined, r38b ? r38b.r : undefined, G.player, 1);
  }
  var hadItems = !!G.items; itemsInit();                                 // v0.31: 보물과 명마(옛 저장에는 없다 — 새 판과 같은 법으로 나눈다. 뒤에 물건이 늘면 그것만 더한다)
  if (!hadItems) {
    var icap = facCities(G.player)[0] || facBases(G.player)[0], imine = ITEMS.filter(function (x) { var ih = itemHolder(x); return ih && ih.f === G.player; }).length;
    logMsg('보물과 명마가 생겼습니다(v0.31) — 천하에 ' + ITEMS.length + '가지' + (imine ? ' · 우리 무장이 가진 것 ' + imine + '가지' : '') + '. 주인 없는 것은 탐색으로 찾습니다', icap ? icap.c : undefined, icap ? icap.r : undefined, G.player, 1);
  }
  for (var fi = 0; fi < G.factions.length; fi++) if (G.factions[fi].adv === undefined) { G.factions[fi].adv = -1; if (G.factions[fi].alive) autoAdvisor(fi); }   // v0.9: 군사
  for (var oi = 0; oi < G.officers.length; oi++) { var go = G.officers[oi]; if (go.f >= 0 && go.st !== 'hidden' && bondOf(go)) go.loy = 100; }   // v0.8: 인연이 있는 무장
  return true;
}

/* v0.49: rel.js 가 없을 때의 빈 자리(규칙 시험은 core.js 까지만 올리기도 한다) — 뒤에 오는 rel.js 가 덮어쓴다 */
var REL_K = { win: 0, take: 0, duel: 0, rage: 1 }, AFFAIR = [];
function rlUnitK() { return 1; } function rlFace() { return false; } function rlUnit() { } function rlAdd() { return ''; } function rlMourn() { } function rlAsk() { return { v: 0, w: [] }; } function rlMonth() { }
/* v0.50: grand.js 가 없을 때의 빈 자리 */
var GRAND_K = { on: 0, capAp: 0, gold: 1, food: 1, def: 1, study: 1 }, SKYEV = [];
function gpHas() { return false; } function capOf() { return null; } function upkeepOf(b) { return Math.ceil(b.troops / 60); } function skyGold() { return 1; } function skyFood() { return 1; } function gpDef() { return null; } function gpTick() { } function gpFall() { } function gpYear() { } function gpQuarter() { } function skyMonth() { } function aiGrand() { return 0; }
/* v0.51: tribes.js 가 없을 때의 빈 자리 */
var TRIBE_K = { on: 0 }, TRIBEV = [];
function trDef() { return null; } function trTurn() { } function trMonth() { } function trThen() { }
/* v0.53: isle.js 가 없을 때의 빈 자리 */
var ISLE_K = { on: 0 }, ISLEV = [];
function isleStep() { } function isleTurn() { }
