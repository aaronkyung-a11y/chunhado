/* ===== 천하도 — 3D 지도(three.js)·입력·연출·소리 ===== */
var SQ3 = Math.sqrt(3);
var FONT_D = '"Noto Serif KR","Nanum Myeongjo","AppleMyungjo","Batang",serif';
var FONT_B = '"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",system-ui,sans-serif';
var FOV = 32, K3 = 2 * Math.tan(FOV / 2 * Math.PI / 180), Z_MIN = 0.14, Z_MAX = 2.3, FOGC = 0xefe9db;
var INK = '#1b1a18', PAPER = '#f4efe3', SEAL = '#b5332a', NEUTRAL = '#8d877b';
var cv, DPR = 1, CW = 0, CH = 0;
var cam = { x: 200, y: 160, z: 1 };                 // x·y = 바라보는 지면(월드 x·z), z = 확대
var UI = { sel: null, rc: null, atk: null, target: null, march: null, busy: false, anims: [], floats: [], dirty: true, render: true, sound: true, music: true, hide: -1, play: null, pspeed: 1, pct: false };      // pct(v0.18): 확률을 숫자로 보는가 — 기본은 말
var POR_URL = {}, POR_IMG = {}, SCENE_URL = {}, HMAP = null, R3 = null, TEX = {}, TEXF = {};

function $(id) { return document.getElementById(id); }
/* v0.41(93) 백만부터는 줄여 적는다: 1,647,695 → 164.7만 · 12,612,601 → 1,261만 · 312,000,000 → 3.12억(아래 자리는 버린다) */
function fmtB(n) {
  n = Math.round(n); var a = Math.abs(n), sg = n < 0 ? '−' : '';
  if (a < 1000000) return fmt(n);
  if (a < 10000000) return sg + (Math.floor(a / 1000) / 10).toFixed(1).replace(/\.0$/, '') + '만';
  if (a < 100000000) return sg + Math.floor(a / 10000).toLocaleString('en-US') + '만';
  return sg + (Math.floor(a / 1000000) / 100).toFixed(2).replace(/\.?0+$/, '') + '억';
}
function fmt(n) { return Math.round(n).toLocaleString('en-US'); }
function requestDraw() { UI.dirty = true; }
function b64blob(b64, type) {
  var bin = atob(b64), n = bin.length, a = new Uint8Array(n);
  for (var i = 0; i < n; i++) a[i] = bin.charCodeAt(i);
  return new Blob([a], { type: type });
}
function rgbOf(hex) { var v = parseInt(hex.slice(1), 16); return [(v >> 16) & 255, (v >> 8) & 255, v & 255]; }

/* ---------- 좌표·높이 ---------- */
function hexCenter(c, r) { return [SQ3 * (c + 0.5 * (r & 1)) + SQ3 / 2, 1.5 * r + 1]; }
function worldToHex(wx, wz) {
  var r0 = Math.round((wz - 1) / 1.5), best = null, bd = 1e9;
  for (var r = r0 - 1; r <= r0 + 1; r++) {
    if (r < 0 || r >= H) continue;
    var c0 = Math.round((wx - SQ3 / 2) / SQ3 - 0.5 * (r & 1));
    for (var c = c0 - 1; c <= c0 + 1; c++) {
      if (c < 0 || c >= W) continue;
      var p = hexCenter(c, r), d = (p[0] - wx) * (p[0] - wx) + (p[1] - wz) * (p[1] - wz);
      if (d < bd) { bd = d; best = [c, r]; }
    }
  }
  return best;
}
function decodeHeights() {
  var bin = atob(MAP3D.hm), n = MAP3D.GX * MAP3D.GZ, k = (MAP3D.hmax - MAP3D.hmin) / 65535;
  HMAP = new Float32Array(n);
  for (var i = 0; i < n; i++) HMAP[i] = MAP3D.hmin + (bin.charCodeAt(2 * i) | (bin.charCodeAt(2 * i + 1) << 8)) * k;
}
function groundY(x, z) {
  var GX = MAP3D.GX, gx = clamp(x / MAP3D.WX * (GX - 1), 0, GX - 1.001), gz = clamp(z / MAP3D.WZ * (MAP3D.GZ - 1), 0, MAP3D.GZ - 1.001);
  var ix = Math.floor(gx), iz = Math.floor(gz), fx = gx - ix, fz = gz - iz, i = iz * GX + ix;
  return (HMAP[i] * (1 - fx) + HMAP[i + 1] * fx) * (1 - fz) + (HMAP[i + GX] * (1 - fx) + HMAP[i + GX + 1] * fx) * fz;
}
function hexPos(c, r) { var p = hexCenter(c, r); return [p[0], groundY(p[0], p[1]), p[1]]; }
/* 지도 밖: 그림이 뚝 끊기지 않게, 끝에서 APRON 만큼은 안쪽 땅을 거울처럼 비춰 이어 그리고 종이로 풀어 낸다(칸·부대는 없다. 지도 단위 — 한 칸의 폭이 약 1.7) */
var APRON = 13;
function outDist(x, z) { var dx = Math.max(-x, x - MAP3D.WX, 0), dz = Math.max(-z, z - MAP3D.WZ, 0); return Math.sqrt(dx * dx + dz * dz); }
function apronY(x, z) {
  var od = outDist(x, z); if (od <= 0) return groundY(x, z);
  var mx = x < 0 ? -x : x > MAP3D.WX ? 2 * MAP3D.WX - x : x, mz = z < 0 ? -z : z > MAP3D.WZ ? 2 * MAP3D.WZ - z : z;
  var t = clamp(od / APRON, 0, 1), base = MAP3D.hmin - 0.05;
  return base + (groundY(mx, mz) - base) * (1 - t * t * (3 - 2 * t));     // 바깥으로 갈수록 바닥(여백의 높이)으로 잦아든다
}

/* ---------- 카메라 ---------- */
function camDist() { return 62 / cam.z; }
function pitchAt(z) { var t = clamp(Math.log(z / Z_MIN) / Math.log(Z_MAX / Z_MIN), 0, 1); return (68 - 27 * t) * Math.PI / 180; }
function camPitch() { var t = clamp(Math.log(cam.z / Z_MIN) / Math.log(Z_MAX / Z_MIN), 0, 1); return (68 - 27 * t) * Math.PI / 180; }
/* 지도 끝이 화면 안으로 들어오는 한도 — 가려지지 않은 지도 영역의 1/5(적어도 손가락 한 마디)까지. 확대와 아래 창 높이에 따라 달라진다 */
function camLimits() {
  if (CW < 60 || CH < 60) return { x0: 6, x1: MAP3D.WX - 6, y0: 8, y1: MAP3D.WZ - 3 };
  var D = camDist(), p = camPitch(), sa = safeArea(), h = Math.max(1, sa.bottom - sa.top);
  var hw = D * K3 * (CW / CH) / 2, mx = hw * (1 - 2 * clamp(70 / CW, 0.2, 0.45));     // 바라보는 깊이에서 화면 반폭(지도 단위)
  var iy = Math.max(0.2 * h, Math.min(60, 0.45 * h));
  function north(y) { var a = Math.atan((0.5 - y / CH) * K3); return D * (Math.sin(p) / Math.tan(Math.max(0.08, p - a)) - Math.cos(p)); }   // 화면의 y 줄에 놓인 땅이 바라보는 점보다 얼마나 북쪽인가
  return { x0: mx, x1: MAP3D.WX - mx, y0: north(sa.top + iy), y1: MAP3D.WZ + north(sa.bottom - iy) };
}
function clampCam() {
  cam.z = clamp(cam.z, Z_MIN, Z_MAX);
  var L = camLimits();
  cam.x = L.x0 > L.x1 ? MAP3D.WX / 2 : clamp(cam.x, L.x0, L.x1);
  cam.y = L.y0 > L.y1 ? (L.y0 + L.y1) / 2 : clamp(cam.y, L.y0, L.y1);
  UI.render = true;
}
/* 아래 창 높이가 바뀌어 한도가 달라졌으면 부드럽게 제자리로(끌거나 다른 움직임이 있을 때는 건드리지 않는다) */
var _settleT = 0;
function settleCam() {
  if (!R3 || !R3.ready || UI.anims.length || ptList().length) return;
  var x0 = cam.x, y0 = cam.y; clampCam(); var x1 = cam.x, y1 = cam.y;
  if (Math.abs(x1 - x0) + Math.abs(y1 - y0) < 0.02) return;
  cam.x = x0; cam.y = y0;
  anim(240, function (t) { var e = t * (2 - t); cam.x = x0 + (x1 - x0) * e; cam.y = y0 + (y1 - y0) * e; UI.render = true; });
}
function settleSoon() { clearTimeout(_settleT); _settleT = setTimeout(settleCam, 90); }
function applyCam() {
  var D = camDist(), p = camPitch(), ty = groundY(cam.x, cam.y), c = R3.cam;
  c.position.set(cam.x, ty + D * Math.sin(p), cam.y + D * Math.cos(p));
  c.lookAt(cam.x, ty, cam.y);
  c.near = Math.max(0.5, D * 0.08); c.far = D * 5 + 120; c.updateProjectionMatrix(); c.updateMatrixWorld();
  var fn = D * 1.15, ff = D * 3.3;
  R3.scene.fog.near = fn; R3.scene.fog.far = ff;
  R3.tmat.uniforms.fogNear.value = fn; R3.tmat.uniforms.fogFar.value = ff;
  if (R3.pitch !== p) { R3.pitch = p; R3.billboard = true; }
}
var _v = null;
function w2s(x, y, z) {
  _v.set(x, y, z).applyMatrix4(R3.cam.matrixWorldInverse);
  var depth = -_v.z; if (depth <= 0.1) return null;
  _v.applyMatrix4(R3.cam.projectionMatrix);
  return [(_v.x * 0.5 + 0.5) * CW, (0.5 - _v.y * 0.5) * CH, depth];
}
function screenRay(sx, sy) {
  var o = R3.cam.position, d = new THREE.Vector3(sx / CW * 2 - 1, 1 - sy / CH * 2, 0.5).unproject(R3.cam).sub(o).normalize();
  return { o: o, d: d };
}
function planeHit(sx, sy, y0) {
  var ry = screenRay(sx, sy); if (ry.d.y > -0.02) return null;
  var t = (y0 - ry.o.y) / ry.d.y; return [ry.o.x + ry.d.x * t, ry.o.z + ry.d.z * t];
}
function pickGround(sx, sy) {
  var ry = screenRay(sx, sy), o = ry.o, d = ry.d; if (d.y > -0.02) return null;
  var t = Math.max(0, (o.y - MAP3D.hmax - 0.5) / -d.y), step = 0.35, prev = t;
  for (var i = 0; i < 900; i++) {
    var x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t;
    if (y <= groundY(x, z)) {
      var a = prev, b = t;
      for (var j = 0; j < 12; j++) { var m = (a + b) / 2; if (o.y + d.y * m <= groundY(o.x + d.x * m, o.z + d.z * m)) b = m; else a = m; }
      return [o.x + d.x * b, o.z + d.z * b];
    }
    if (y < MAP3D.hmin - 1) break;
    prev = t; t += step;
  }
  return null;
}
function pxPerUnit(depth) { return CH / (K3 * depth); }
/* v0.27 멈춰 있을 때만 기기 해상도로: 0.26 까지는 화소 비율을 2 에서 막아, 화면이 3배인 전화기에서는 그린 것을 1.5배 늘려 보였다(흐리다).
   움직이는 동안(끌기 · 확대 · 연출)은 전처럼 2 까지만 그리고, 0.25초 멈추면 기기 비율(3 까지)로 다시 그린다. 불길 · 상태 딱지의 흔들림은 높은 비율에서도 그대로 돈다.
   UI.sharp === false 면 끈다(화면 진단에서). LQ = 이름표 그림을 그릴 때의 배율(설계 치수 대비) */
var PXR = { lo: 1, hi: 1, cur: 0, on: false, t: 0, cx: 0, cy: 0, cz: 0, n: 0 }, LQ = 1;
function pxrSet(hi) {
  var v = hi ? PXR.hi : PXR.lo; PXR.on = !!hi;
  if (PXR.cur === v || !R3) return;
  PXR.cur = v; PXR.n++;
  R3.renderer.setPixelRatio(v); R3.renderer.setSize(CW, CH, false);
  if (R3.tmat && R3.tmat.uniforms.pxr) R3.tmat.uniforms.pxr.value = v;
  UI.render = true;
}
function resize() {
  if (!R3) return;
  var dpr0 = window.devicePixelRatio || 1, lq0 = LQ;
  DPR = Math.min(dpr0, 2); PXR.lo = DPR; PXR.hi = UI.sharp === false ? DPR : Math.max(DPR, Math.min(dpr0, 3));      // v0.27: 멈춰 있을 때는 기기 비율까지(3 까지)
  LQ = PXR.hi > 2.2 ? 1.5 : 1;                                   // 이름표 그림도 그 비율에 맞춘다
  if (LQ !== lq0) { R3.bases.forEach(function (o) { if (o) o.sig = ''; }); for (var uid in R3.units) R3.units[uid].sig = ''; UI.dirty = true; }
  CW = cv.clientWidth; CH = cv.clientHeight;
  PXR.cur = 0; pxrSet(PXR.on && PXR.hi > PXR.lo);
  R3.cam.aspect = CW / Math.max(1, CH);
  R3.labelK = 0; clampCam(); requestDraw();
}
/* 상단 HUD와 아래 창(STATUS 창·버튼 줄·재생 줄)에 가려지지 않는 지도 영역 */
function safeArea() {
  var hud = $('hud'), top = (hud ? hud.offsetHeight : 64) + 6, cover = 0, sh = $('sheet'), bar = $('bar'), pl = $('play');
  var md = $('modal'), dl = md && md.classList.contains('see') ? md.querySelector('.dlg') : null;
  if (dl && dl.offsetHeight) cover = dl.offsetHeight;                         // 지도를 보여 주는 창(건설 자리 고르기)
  else if (pl && pl.offsetHeight) cover = pl.offsetHeight;
  else cover = (bar ? bar.offsetHeight : 0) + (sh ? sh.offsetHeight : 0);
  var bottom = Math.max(top + 90, CH - cover - 6);
  return { top: top, bottom: bottom, fy: (top + bottom) / 2 / Math.max(1, CH) };
}
var camTok = 0;
function jumpTo(c, r, z, fy, dur) {
  var p = hexCenter(c, r), z1 = clamp(z || cam.z, Z_MIN, Z_MAX), x0 = cam.x, y0 = cam.y, z0 = cam.z, tok = camTok;
  var D = 62 / z1, pt = (68 - 27 * clamp(Math.log(z1 / Z_MIN) / Math.log(Z_MAX / Z_MIN), 0, 1)) * Math.PI / 180;
  if (!fy) fy = safeArea().fy;
  var ty = p[1] + (0.5 - fy) * D * K3 / Math.sin(pt);
  anim(dur || 260, function (t) { if (tok !== camTok) return; var e = t * (2 - t); cam.x = x0 + (p[0] - x0) * e; cam.y = y0 + (ty - y0) * e; cam.z = z0 + (z1 - z0) * e; clampCam(); });
}
function onScreen(c, r, pad) {
  var sa = safeArea(), p = hexPos(c, r), s = w2s(p[0], p[1], p[2]); pad = pad || 0;
  return !!s && s[0] >= 44 + pad && s[0] <= CW - 44 - pad && s[1] >= sa.top + 44 + pad && s[1] <= sa.bottom - 14 - pad;
}
function ensureVisible(c, r) { if (!onScreen(c, r, 0)) jumpTo(c, r, Math.max(cam.z, 0.8)); }
function flyTo(wx, wz, z, fy, dur) {
  var z1 = clamp(z || cam.z, Z_MIN, Z_MAX), x0 = cam.x, y0 = cam.y, z0 = cam.z, D = 62 / z1, pt = pitchAt(z1), tok = ++camTok;
  if (!fy) fy = safeArea().fy;
  var ty = wz + (0.5 - fy) * D * K3 / Math.sin(pt);
  anim(dur || 260, function (t) { if (tok !== camTok) return; var e = t * (2 - t); cam.x = x0 + (wx - x0) * e; cam.y = y0 + (ty - y0) * e; cam.z = z0 + (z1 - z0) * e; clampCam(); });
}
/* 여러 칸이 한눈에 들어오게: 화면의 [top, bottom] 사이에 모두 들어오는 가장 가까운 거리로 옮긴다(zCap 보다 더 다가가지는 않는다) */
function frameHexes(list, top, bottom, zCap) {
  var x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, i;
  for (i = 0; i < list.length; i++) { var p = hexCenter(list[i][0], list[i][1]); x0 = Math.min(x0, p[0] - 1.05); x1 = Math.max(x1, p[0] + 1.05); y0 = Math.min(y0, p[1] - 1.5); y1 = Math.max(y1, p[1] + 1.25); }
  var h = Math.max(80, bottom - top), z = Z_MAX;
  for (i = 0; i < 70; i++) {                                                  // 다 들어오는 가장 가까운 거리
    var ppu = CH / (K3 * 62 / z);
    if ((x1 - x0) * ppu <= CW - 16 && (y1 - y0) * ppu * Math.sin(pitchAt(z)) <= h - 8) break;
    z *= 0.96;
  }
  flyTo((x0 + x1) / 2, (y0 + y1) / 2, clamp(Math.min(z, zCap || Z_MAX), Z_MIN, Z_MAX), (top + bottom) / 2 / Math.max(1, CH), 300);
}

/* ---------- v0.26 가까이 당겼을 때의 바탕 그림 ----------
   바탕 그림(3072 × 2610)은 한 칸에 14점쯤이라 가까이 당기면 뭉개진다. 4배로 키운 그림(12288 × 10440)을 8 × 8 조각으로 잘라 두고(tools/map4.py),
   가까이 당긴 곳의 조각만 받아 와 그 자리에 겹친다(한 번에 넷까지 · 받아 둔 것은 여섯까지). 조각이 없는 판(한 파일짜리)이거나 못 받으면 예전 그대로다.
   window.HITILE = { base, nx, ny, w, h, m, W, H } 는 판을 만들 때 넣는다(tools/build.py): base = 조각이 있는 곳, w · h = 조각 한 장의 크기, m = 사방의 겹침, W · H = 큰 그림의 크기. */
var HI_Z = 0.8, HI_SLOTS = 4, HI_KEEP = 6;      // v0.28: 넉넉한 기기(WebGL2 · 텍스처 자리 16 이상 · 기억 장치 4GB 이상)에서는 init3d 가 8장 · 10장 · 확대 0.65 부터로 올린다(hi8)
var HT = { on: false, C: null, slot: [], tex: {}, bad: {}, busy: 0, last: 0, cx: -1, cy: -1, cz: -1, loaded: 0, fail: 0 };
function hiInit() {
  var C = window.HITILE, U = R3.tmat.uniforms, i;
  if (!C || !C.base || !U.hiK || location.protocol === 'file:') return;      /* 파일로 연 판(file://)에서는 조각을 청하지 않는다 — 다른 출처로 막혀 받을 수 없다(오류만 남는다) */
  HT.C = C; HT.on = true; HT.slot = [];
  for (i = 0; i < HI_SLOTS; i++) HT.slot.push({ key: '', k: 0, to: 0 });
  U.hiF.value.set(C.m / 2 / C.w, C.m / 2 / C.h);                    // 가장자리 16점에 걸쳐 스민다(겹침 32점의 절반 — 이웃 조각과 맞닿는 곳에서는 두 조각이 다 온전하다)
}
function hiRect(key, v) { var C = HT.C, a = key.split('_'), du = 1 / C.nx, dv = C.th ? C.th / C.H : 1 / C.ny, mu = C.m / C.W, mv = C.m / C.H; return v.set(+a[0] * du - mu, +a[1] * dv - mv, 1 / (du + 2 * mu), 1 / (dv + 2 * mv)); }
function hiWant() {                                                  // 지금 보이는 땅에 걸친 조각 가운데 화면 가운데에 가까운 넷
  if (cam.z < HI_Z || CW < 60 || CH < 60) return [];
  var C = HT.C, D = camDist(), hw = D * K3 * (CW / CH) / 2 * 1.15, hd = D * K3 / 2 / Math.max(0.4, Math.sin(camPitch()));
  var x0 = cam.x - hw, x1 = cam.x + hw, y0 = cam.y - hd * 1.5, y1 = cam.y + hd * 0.9, tw = MAP3D.WX / C.nx, th = C.th ? MAP3D.WZ * C.th / C.H : MAP3D.WZ / C.ny, out = [], i, j;      // v0.45: 마지막 줄은 지도 아래로 넘친다
  for (j = Math.max(0, Math.floor(y0 / th)); j <= Math.min(C.ny - 1, Math.floor(y1 / th)); j++)
    for (i = Math.max(0, Math.floor(x0 / tw)); i <= Math.min(C.nx - 1, Math.floor(x1 / tw)); i++) {
      var dx = (i + 0.5) * tw - cam.x, dy = (j + 0.5) * th - (cam.y - hd * 0.2);
      out.push({ key: i + '_' + j, d: dx * dx + dy * dy });
    }
  out.sort(function (a, b) { return a.d - b.d; });
  return out.slice(0, HI_SLOTS).map(function (o) { return o.key; });
}
function hiLoad(key, now) {
  if (HT.tex[key] || HT.busy >= 2 || (HT.bad[key] && now - HT.bad[key] < 20000)) return;
  var im = new Image(); HT.busy++; HT.tex[key] = { t: null, at: now };
  im.onload = function () {
    HT.busy--;
    var t = new THREE.Texture(im), mm = !!R3.renderer.capabilities.isWebGL2;
    t.flipY = false; t.generateMipmaps = mm; t.minFilter = mm ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter;
    t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = Math.min(4, R3.renderer.capabilities.getMaxAnisotropy()); t.needsUpdate = true;
    if (HT.tex[key]) { HT.tex[key].t = t; HT.loaded++; } else t.dispose();
    HT.last = 0; UI.render = true;
  };
  im.onerror = function () { HT.busy--; delete HT.tex[key]; HT.bad[key] = performance.now(); if (++HT.fail >= HI_SLOTS + 2 && !HT.loaded) HT.on = false; };      /* v0.28: 조각 8장이면 열 번(한 바퀴를 다 못 받고, 20초 뒤 다시 청한 것도 못 받았을 때) */      /* 한 장도 못 받은 채 여섯 번 실패하면 이 판에서는 그만둔다(조각을 못 받는 곳) */
  im.crossOrigin = 'anonymous';      /* 다른 출처로 취급되는 곳에서는 깨끗이 실패하게 — 더럽혀진 그림을 WebGL 에 올리다 멈추지 않도록 */
  im.src = HT.C.base + key + '.webp';
}
function hiTick(now) {
  var U = R3.tmat.uniforms, moved = cam.x !== HT.cx || cam.y !== HT.cy || cam.z !== HT.cz, i, s, fading = false;
  if (moved || now - HT.last > 400) {
    HT.cx = cam.x; HT.cy = cam.y; HT.cz = cam.z; HT.last = now;
    var want = hiWant(), free = [], k;
    for (i = 0; i < HI_SLOTS; i++) { s = HT.slot[i]; if (s.key && want.indexOf(s.key) < 0) { s.key = ''; s.k = 0; s.to = 0; U['hiT' + i].value = R3.blankTex; UI.render = true; } if (!s.key) free.push(i); }
    for (k = 0; k < want.length; k++) {
      var key = want[k], e = HT.tex[key], has = false;
      for (i = 0; i < HI_SLOTS; i++) if (HT.slot[i].key === key) has = true;
      if (e) e.at = now;
      if (has) continue;
      if (e && e.t && free.length) { i = free.shift(); s = HT.slot[i]; s.key = key; s.k = 0; s.to = 1; U['hiT' + i].value = e.t; hiRect(key, U['hiR' + i].value); }
      else if (!e) hiLoad(key, now);
    }
    var old = Object.keys(HT.tex).filter(function (q) { return HT.tex[q].t && want.indexOf(q) < 0; }).sort(function (a, b) { return HT.tex[a].at - HT.tex[b].at; });      // 오래 안 쓴 것부터 버린다
    while (old.length && Object.keys(HT.tex).length > HI_KEEP) { var q = old.shift(); HT.tex[q].t.dispose(); delete HT.tex[q]; }
  }
  for (i = 0; i < HI_SLOTS; i++) { s = HT.slot[i]; if (s.k < s.to) { s.k = Math.min(s.to, s.k + 0.08); fading = true; } (i < 4 ? U.hiK : U.hiK2).value.setComponent(i & 3, s.k); }
  if (fading) UI.render = true;
}

/* ---------- 장면 만들기 ---------- */
var TERRAIN_VS = 'varying vec2 vUv; varying vec2 vW; varying float vD;\nvoid main(){ vUv = uv; vW = position.xz; vec4 mv = modelViewMatrix * vec4(position, 1.0); vD = -mv.z; gl_Position = projectionMatrix * mv; }';
var TERRAIN_FS = [
  'uniform sampler2D map; uniform sampler2D detail; uniform sampler2D hexOv; uniform sampler2D hexSt;',
  'uniform vec2 hexN; uniform vec3 fogColor; uniform float fogNear; uniform float fogFar; uniform float gridK; uniform vec3 tint; uniform vec3 edge;',
  'varying vec2 vUv; varying vec2 vW; varying float vD;',
  'const float SQ3 = 1.7320508;',
  '#ifdef MAGFIX',                                                                                       // v0.11: 그림이 늘어나 보일 때의 손질(위 풀이)
  'uniform vec2 mapN; uniform float pxr;',
  'vec4 cubicW(float v){ vec4 n = vec4(1.0, 2.0, 3.0, 4.0) - v; vec4 s = n * n * n; float x = s.x; float y = s.y - 4.0 * s.x; float z = s.z - 4.0 * s.y + 6.0 * s.x; float w = 6.0 - x - y - z; return vec4(x, y, z, w) * (1.0 / 6.0); }',
  'vec3 texBic(sampler2D t, vec2 uv){ vec2 inv = 1.0 / mapN; uv = uv * mapN - 0.5; vec2 f = fract(uv); uv -= f; vec4 xc = cubicW(f.x), yc = cubicW(f.y); vec4 c = uv.xxyy + vec2(-0.5, 1.5).xyxy; vec4 s = vec4(xc.xz + xc.yw, yc.xz + yc.yw); vec4 o = c + vec4(xc.yw, yc.yw) / s; o *= inv.xxyy;',
  '  vec3 s0 = texture2DLodEXT(t, o.xz, 0.0).rgb, s1 = texture2DLodEXT(t, o.yz, 0.0).rgb, s2 = texture2DLodEXT(t, o.xw, 0.0).rgb, s3 = texture2DLodEXT(t, o.yw, 0.0).rgb; float sx = s.x / (s.x + s.y), sy = s.z / (s.z + s.w); return mix(mix(s3, s2, sx), mix(s1, s0, sx), sy); }',
  'float nz(vec2 uv, float k, float wpx, float ch){ vec4 s = texture2DLodEXT(detail, uv, max(0.0, log2(wpx * k * 256.0))); return mix(s.r, s.g, ch); }',   // 잡음: 화면 한 점에 잡음 한 점이 되는 축소본을 읽는다
  '#endif',
  '#ifdef HITILE',                                                                                       // v0.26: 가까이 당겼을 때 그 자리만 받아 오는 4배 바탕 그림(조각 넷까지 — 아래 hiTick)
  'uniform sampler2D hiT0; uniform sampler2D hiT1; uniform sampler2D hiT2; uniform sampler2D hiT3; uniform vec4 hiR0; uniform vec4 hiR1; uniform vec4 hiR2; uniform vec4 hiR3; uniform vec4 hiK; uniform vec2 hiF;',
  '#ifdef HITILE8',                                                                                      // v0.28: 조각 넷 더
  'uniform sampler2D hiT4; uniform sampler2D hiT5; uniform sampler2D hiT6; uniform sampler2D hiT7; uniform vec4 hiR4; uniform vec4 hiR5; uniform vec4 hiR6; uniform vec4 hiR7; uniform vec4 hiK2;',
  '#endif',
  'vec4 hiS(sampler2D t, vec4 r, vec2 uv, float k){ vec2 q = (uv - r.xy) * r.zw; vec2 e = min(q, 1.0 - q) / hiF; return vec4(texture2D(t, clamp(q, 0.0, 1.0)).rgb, k * clamp(min(e.x, e.y), 0.0, 1.0)); }',   // 조각의 빛깔 + 얼마나 겹칠지(조각 밖 0 · 가장자리에서 스민다)
  '#endif',
  'void main(){',
  '  float od = length(max(max(-vW, vW - edge.xy), 0.0)), inMap = 1.0 - smoothstep(0.0, 0.05, od), et = od / edge.z;',   // 지도 밖으로 나간 거리(안이면 0)
  '  float ew = (texture2D(detail, vW * 0.011 + 0.13).r - 0.5) * 2.0 + (texture2D(detail, vW * 0.047 + 0.61).g - 0.5) * 0.9;',
  '  float eo = et + ew * min(1.0, et * 3.0);',                                                           // 그림이 얼마나 풀렸나 — 잡음 때문에 곳에 따라 더 멀리까지 이어진다(끝이 들쭉날쭉)
  '  vec3 col = texture2D(map, 1.0 - abs(1.0 - abs(vUv)), clamp(eo * 13.0, 0.0, 7.0)).rgb;',              // 밖은 안쪽을 거울처럼 비추되 풀릴수록 번지게(흐리게)
  '  float mg = 0.0;',
  '#ifdef MAGFIX',
  '  vec2 muv = 1.0 - abs(1.0 - abs(vUv));',
  '  float magK = (1.0 - smoothstep(0.28, 0.45, length(fwidth(muv * mapN)) * pxr)) * step(eo, 0.0);',     // 그림이 얼마나 늘어나 보이나: 화면 한 점(CSS)에 그림 몇 점인가 — 0.45 아래부터 서서히, 0.28 아래면 온전히(확대 1.25 ~ 2.1 사이). 지도 안에서만
  '  float wpx = max(length(dFdx(vW)), length(dFdy(vW)));',
  '  if (magK > 0.0) {',
  '    vec2 wn = vec2(nz(vW * 3.1 + 0.27, 3.1, wpx, 0.0) + nz(vW * 9.7 + 0.53, 9.7, wpx, 1.0) * 0.6, nz(vW * 3.7 + 0.71, 3.7, wpx, 1.0) + nz(vW * 8.9 + 0.19, 8.9, wpx, 0.0) * 0.6) - 0.8;',
  '    col = mix(col, texBic(map, muv + wn * (1.2 * magK) / mapN), magK);',                                // 둥글게 메우고, 읽는 자리를 종이 결만큼 흔든다(번짐)
  '    mg = magK * (0.06 * (nz(vW * 4.3 + 0.11, 4.3, wpx, 0.0) - 0.5) + 0.045 * (nz(vW * 11.7 + 0.71, 11.7, wpx, 1.0) - 0.5));',   // 고운 종이 결
  '  }',
  '#endif',
  '#ifdef HITILE',
  '  vec2 tuv = clamp(vUv, 0.0, 1.0); float hin = step(eo, 0.0);',                                        // 지도 안에서만
  '  vec4 h0 = hiS(hiT0, hiR0, tuv, hiK.x), h1 = hiS(hiT1, hiR1, tuv, hiK.y), h2 = hiS(hiT2, hiR2, tuv, hiK.z), h3 = hiS(hiT3, hiR3, tuv, hiK.w);',
  '  col = mix(col, h0.rgb, h0.a * hin); col = mix(col, h1.rgb, h1.a * hin); col = mix(col, h2.rgb, h2.a * hin); col = mix(col, h3.rgb, h3.a * hin);',
  '  mg *= 1.0 - 0.7 * hin * max(max(h0.a, h1.a), max(h2.a, h3.a));',
  '#ifdef HITILE8',
  '  vec4 h4 = hiS(hiT4, hiR4, tuv, hiK2.x), h5 = hiS(hiT5, hiR5, tuv, hiK2.y), h6 = hiS(hiT6, hiR6, tuv, hiK2.z), h7 = hiS(hiT7, hiR7, tuv, hiK2.w);',
  '  col = mix(col, h4.rgb, h4.a * hin); col = mix(col, h5.rgb, h5.a * hin); col = mix(col, h6.rgb, h6.a * hin); col = mix(col, h7.rgb, h7.a * hin);',
  '  mg *= 1.0 - 0.7 * hin * max(max(h4.a, h5.a), max(h6.a, h7.a));',
  '#endif',                                     // 조각에는 종이 결이 이미 있다 — 덧입히는 결을 줄인다
  '#endif',
  '  float dn = texture2D(detail, vW * 0.21).r, dn2 = texture2D(detail, vW * 1.17 + 0.37).g;',
  '  float nearK = 1.0 - smoothstep(25.0, 120.0, vD);',
  '  col *= 0.955 + 0.09 * dn + nearK * 0.10 * (dn2 - 0.5) + mg;',
  '  col *= tint;',
  '  vec2 p = vec2(vW.x - SQ3 * 0.5, vW.y - 1.0);',
  '  float rf = p.y / 1.5, qf = p.x / SQ3 - rf * 0.5;',
  '  float xr = floor(qf + 0.5), zr = floor(rf + 0.5), yr = floor(-qf - rf + 0.5);',
  '  float dx = abs(xr - qf), dz = abs(zr - rf), dy = abs(yr + qf + rf);',
  '  if (dx > dy && dx > dz) xr = -yr - zr; else if (dy <= dz) zr = -xr - yr;',
  '  vec2 pc = p - vec2(SQ3 * (xr + zr * 0.5), 1.5 * zr); vec2 dd = abs(pc);',
  '  float e = SQ3 * 0.5 - max(dd.x, dd.x * 0.5 + dd.y * 0.8660254);',
  '  vec2 huv = (vec2(xr + (zr - mod(zr, 2.0)) * 0.5, zr) + 0.5) / hexN;',
  '  vec4 ov = texture2D(hexOv, huv); float pass = texture2D(hexSt, huv).r;',
  '  float aa = fwidth(e) + 0.0006;',
  '  float line = 1.0 - smoothstep(0.0, aa * 1.5, e - 0.008);',
  '  float gk = gridK * pass * inMap * (1.0 - smoothstep(0.03, 0.10, aa));',                           // 칸 줄은 지도 끝에서 멈춘다
  '  col = mix(col, vec3(0.105, 0.10, 0.094), line * gk * 0.21);',
  '  if (ov.a > 0.004) {',
  '    if (ov.a < 0.30) {',                                      // 담채: 세력권·성역. 칸 테두리 없이 번지듯
  '      col = mix(col, col * mix(vec3(1.0), ov.rgb, 0.85), ov.a * 2.6);',
  '    } else if (inMap > 0.5) {',                               // 이동·공격 범위: 칸 가장자리를 짙게
  '      float edge = 1.0 - smoothstep(0.03, 0.06 + aa * 2.0, e); float a255 = ov.a * 255.0;',
  '      if (abs(a255 - 100.0) < 1.5) col = mix(col, ov.rgb, 0.15 + 0.70 * edge * step(0.5, fract(atan(pc.y, pc.x) * 1.9098593)));',   // v0.27 행군 길(다음 턴부터): 옅은 바탕 + 점선 테두리(한 바퀴에 열두 토막)
  '      else if (abs(a255 - 104.0) < 1.5) col = mix(col, ov.rgb, 0.26 + 0.62 * edge);',                                              // 행군 길(이번 턴에 가는 데까지): 실선
  '      else col = mix(col, ov.rgb, ov.a * (0.34 + 0.66 * edge));',
  '    }',
  '  }',
  '  col = mix(fogColor, col, (1.0 - smoothstep(0.0, 0.70, eo)) * (1.0 - smoothstep(0.72, 1.0, et)));',  // 지도 밖: 먹이 종이로 스며들 듯 풀린다
  '  col = mix(col, fogColor, smoothstep(fogNear, fogFar, vD));',
  '  gl_FragColor = vec4(col, 1.0);',
  '}'].join('\n');

/* ---------- 코드로 그린 그림을 텍스처로(v0.22) ----------
   0.21 까지는 그림판(canvas)을 그대로 텍스처의 원본으로 두었다(THREE.CanvasTexture). 텍스처는 WebGL 문맥이 새로 만들어질 때마다(앱을 벗어났다 돌아오면 흔하다)
   원본에서 다시 올라가는데, 그 사이에 브라우저가 그림판의 내용을 비웠으면 빈 그림이 올라간다 — 코드로 그린 것(공사장 · 불길 · 화살 · 붓 고리 · 먹점)만 사라지고
   사진으로 넣은 그림(성 · 시설 · 부대)은 남는다. 이제는 그리자마자 화소를 읽어 텍스처가 스스로 지닌다(THREE.DataTexture). 그림판에는 더 기대지 않는다. */
function cv2d(c) { return c.getContext('2d', { willReadFrequently: true }); }      // 곧바로 화소를 읽을 그림판(처음 한 번 이렇게 열어 두면 뒤의 getContext('2d') 도 같은 것을 돌려준다)
function cvPixels(c) {                                       // 그림판의 화소. 위아래를 뒤집는다(텍스처의 첫 줄 = 그림의 맨 아랫줄). 읽지 못하면 null
  var w = c.width, h = c.height, d;
  try { d = c.getContext('2d').getImageData(0, 0, w, h).data; } catch (e) { return null; }
  var row = w * 4, out = new Uint8Array(row * h);
  for (var y = 0; y < h; y++) out.set(d.subarray((h - 1 - y) * row, (h - y) * row), y * row);
  return { data: out, width: w, height: h };
}
function texMipOk(w, h) { return !!(R3 && R3.renderer && R3.renderer.capabilities.isWebGL2) || ((w & (w - 1)) === 0 && (h & (h - 1)) === 0); }
function cvTex(c, mip) {                                     // 그림판 → 텍스처. mip === false 면 축소본을 만들지 않는다
  var im = cvPixels(c);
  if (!im) return new THREE.CanvasTexture(c);                // 화소를 읽지 못하면(드물다) 전처럼
  var t = new THREE.DataTexture(im.data, im.width, im.height, THREE.RGBAFormat), mm = mip !== false && texMipOk(im.width, im.height);
  t.magFilter = THREE.LinearFilter; t.minFilter = mm ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.generateMipmaps = mm; t.needsUpdate = true;
  return t;
}
function cvTexPut(t, c) {                                    // 다시 그린 그림판을 이미 있는 텍스처에 담는다(이름표). 크기가 바뀌므로 먼저 버리고 새로 올린다
  var im = t.isDataTexture ? cvPixels(c) : null;
  t.dispose(); if (im) t.image = im; t.needsUpdate = true;
}
/* WebGL 문맥이 새로 만들어진 바로 그때: 끊긴 문맥에서 만든 것들에 걸려 있던 '버릴 때' 연락처를 뗀다 — three 는 새 문맥에서 쓸 때 새로 건다.
   그대로 두면 버릴 때마다(이름표를 다시 그릴 때 · 붓 자국을 지울 때) 옛 문맥의 것을 지우려다 경고가 쌓인다. three 의 복구 처리가 먼저 돈 뒤, 아무것도 다시 올리기 전에 부른다. */
function glStale() {
  if (!R3) return;
  var k;
  function drop(o) { if (o && o._listeners && o._listeners.dispose) o._listeners.dispose.length = 0; }
  R3.scene.traverse(function (o) { var m = o.material; if (m) { drop(m); drop(m.map); if (m.uniforms) for (var u in m.uniforms) { var v = m.uniforms[u].value; if (v && v.isTexture) drop(v); } } drop(o.geometry); });
  for (k in TEX) drop(TEX[k]); for (k in TEXF) drop(TEXF[k]); for (k in SOL_TEX) drop(SOL_TEX[k]);
  if (typeof FX !== 'undefined') for (k in FX.tex) drop(FX.tex[k]);
  drop(R3.flame); drop(R3.zoneTex); drop(R3.dotTex); drop(R3.stTex); drop(R3.ovTex); drop(R3.treeTex); drop(R3.roadTex);
}
/* 화면으로 돌아왔을 때 · WebGL 문맥이 복구됐을 때: 코드로 그린 텍스처를 모두 다시 올리고, 이름표를 다시 그리고, 화면을 새로 그린다 */
function sceneRefresh() {
  if (!R3 || !R3.ready) return;
  var k, i;
  function up(t) { if (t && t.isTexture) t.needsUpdate = true; }
  if (typeof FX !== 'undefined') for (k in FX.tex) up(FX.tex[k]);
  for (k in WORK_TEX) up(WORK_TEX[k]);
  for (k in TEX) if (k.indexOf('@') > 0) up(TEX[k]);
  up(R3.flame); up(R3.zoneTex); up(R3.dotTex); up(R3.stTex); up(R3.ovTex); up(R3.treeTex); up(R3.roadTex); up(R3.tmat.uniforms.detail.value);
  for (i = 0; i < R3.bases.length; i++) if (R3.bases[i]) R3.bases[i].sig = '';
  for (k in R3.units) R3.units[k].sig = '';
  R3.labelK = 0; R3.refreshN = (R3.refreshN || 0) + 1; UI.dirty = true; UI.render = true;
  if (typeof MINI !== 'undefined') MINI.t = 0;
}

function noiseTexture() {
  var n = 256, c = document.createElement('canvas'); c.width = c.height = n;
  var x = cv2d(c), im = x.createImageData(n, n), d = im.data, s = 12345;
  function rnd() { s = (s * 1664525 + 1013904223) | 0; return ((s >>> 8) & 0xffff) / 65535; }
  function layer(cell) {                             // 이음매 없는 값 잡음
    var g = n / cell, a = new Float32Array(g * g), out = new Float32Array(n * n), i, j;
    for (i = 0; i < g * g; i++) a[i] = rnd();
    for (j = 0; j < n; j++) for (i = 0; i < n; i++) {
      var fx = i / cell, fy = j / cell, x0 = Math.floor(fx), y0 = Math.floor(fy), tx = fx - x0, ty = fy - y0;
      tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty);
      var x1 = (x0 + 1) % g, y1 = (y0 + 1) % g;
      out[j * n + i] = (a[y0 * g + x0] * (1 - tx) + a[y0 * g + x1] * tx) * (1 - ty) + (a[y1 * g + x0] * (1 - tx) + a[y1 * g + x1] * tx) * ty;
    }
    return out;
  }
  var A = [layer(32), layer(16), layer(8), layer(4)], B = [layer(16), layer(8), layer(4), layer(2)];
  for (var k = 0; k < n * n; k++) {
    d[k * 4] = 255 * (A[0][k] * 0.45 + A[1][k] * 0.28 + A[2][k] * 0.17 + A[3][k] * 0.10);
    d[k * 4 + 1] = 255 * (B[0][k] * 0.35 + B[1][k] * 0.30 + B[2][k] * 0.20 + B[3][k] * 0.15);
    d[k * 4 + 2] = 128; d[k * 4 + 3] = 255;
  }
  x.putImageData(im, 0, 0);
  var t = cvTex(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
function init3d() {
  cv = $('map'); decodeHeights(); _v = new THREE.Vector3();
  var renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.setClearColor(FOGC, 1);
  cv.addEventListener('webglcontextrestored', function () { try { glStale(); sceneRefresh(); } catch (e) { /* */ } }, false);      // v0.22: 문맥이 새로 만들어졌다 — 다시 올리고 다시 그린다(three 의 복구 처리는 이보다 먼저 걸려 있어 먼저 돈다)
  var scene = new THREE.Scene(); scene.fog = new THREE.Fog(FOGC, 60, 200);
  var camera = new THREE.PerspectiveCamera(FOV, 1, 1, 800);
  R3 = { renderer: renderer, scene: scene, cam: camera, bases: [], units: {}, facs: {}, fires: {}, works: {}, bhold: {}, fhold: {}, whold: {}, labelK: 0, pitch: -1, billboard: true, ready: false, loading: 0, labelCache: {} };
  // 헥스 자료 텍스처
  var st = new Uint8Array(NHEX * 4), i;
  for (i = 0; i < NHEX; i++) { var t = TCH[i]; st[i * 4] = (t === 120 || t === 109 || (t === 115 && !WTR[i])) ? 0 : 255; st[i * 4 + 3] = 255; }
  R3.stTex = new THREE.DataTexture(st, W, H); R3.stTex.magFilter = R3.stTex.minFilter = THREE.NearestFilter; R3.stTex.needsUpdate = true;
  R3.ovData = new Uint8Array(NHEX * 4);
  R3.ovTex = new THREE.DataTexture(R3.ovData, W, H); R3.ovTex.magFilter = R3.ovTex.minFilter = THREE.NearestFilter; R3.ovTex.needsUpdate = true;
  var blank = new THREE.DataTexture(new Uint8Array([120, 130, 100, 255]), 1, 1); blank.needsUpdate = true;
  R3.tmat = new THREE.ShaderMaterial({
    uniforms: { map: { value: blank }, detail: { value: noiseTexture() }, hexOv: { value: R3.ovTex }, hexSt: { value: R3.stTex }, hexN: { value: new THREE.Vector2(W, H) },
      fogColor: { value: new THREE.Color(FOGC) }, fogNear: { value: 60 }, fogFar: { value: 200 }, gridK: { value: 1 }, tint: { value: new THREE.Vector3(1, 1, 1) }, edge: { value: new THREE.Vector3(MAP3D.WX, MAP3D.WZ, APRON) },
      mapN: { value: new THREE.Vector2(1, 1) }, pxr: { value: DPR || 1 },
      hiT0: { value: blank }, hiT1: { value: blank }, hiT2: { value: blank }, hiT3: { value: blank }, hiK: { value: new THREE.Vector4(0, 0, 0, 0) },
      hiT4: { value: blank }, hiT5: { value: blank }, hiT6: { value: blank }, hiT7: { value: blank }, hiK2: { value: new THREE.Vector4(0, 0, 0, 0) },
      hiR4: { value: new THREE.Vector4(0, 0, 1, 1) }, hiR5: { value: new THREE.Vector4(0, 0, 1, 1) }, hiR6: { value: new THREE.Vector4(0, 0, 1, 1) }, hiR7: { value: new THREE.Vector4(0, 0, 1, 1) }, hiF: { value: new THREE.Vector2(0.01, 0.01) },
      hiR0: { value: new THREE.Vector4(0, 0, 1, 1) }, hiR1: { value: new THREE.Vector4(0, 0, 1, 1) }, hiR2: { value: new THREE.Vector4(0, 0, 1, 1) }, hiR3: { value: new THREE.Vector4(0, 0, 1, 1) } },
    vertexShader: TERRAIN_VS, fragmentShader: TERRAIN_FS, extensions: { derivatives: true, shaderTextureLOD: true }
  });
  R3.magfix = !!(renderer.capabilities.isWebGL2 || renderer.extensions.has('EXT_shader_texture_lod'));      // v0.11: 확대했을 때의 손질을 켤 수 있는 기기인가
  if (R3.magfix) R3.tmat.defines = { MAGFIX: 1 };
  R3.blankTex = blank;
  if (window.HITILE && window.HITILE.base) {
    R3.tmat.defines = R3.tmat.defines || {}; R3.tmat.defines.HITILE = 1;
    var gl8 = renderer.getContext(), units8 = 0; try { units8 = gl8.getParameter(gl8.MAX_TEXTURE_IMAGE_UNITS) || 0; } catch (e8) { /* */ }
    R3.hi8 = !!renderer.capabilities.isWebGL2 && units8 >= 16 && !(navigator.deviceMemory && navigator.deviceMemory < 4);      // v0.28: 넉넉한 기기에서는 조각 8장
    if (R3.hi8) { HI_SLOTS = 8; HI_KEEP = 10; HI_Z = 0.65; R3.tmat.defines.HITILE8 = 1; }
    hiInit();
  }      // v0.26: 4배 조각이 있는 판에서만
  buildTerrain(); buildRoads(); buildTrees(); buildWalls();
  R3.objs = new THREE.Group(); scene.add(R3.objs);
  R3.flame = flameTexture();
}
function buildTerrain() {
  var GX = MAP3D.GX, GZ = MAP3D.GZ, NX = 8, NZ = 8, sx = MAP3D.WX / (GX - 1), sz = MAP3D.WZ / (GZ - 1);
  var ax = Math.ceil(APRON / sx), az = Math.ceil(APRON / sz), X0 = -ax, XN = GX - 1 + 2 * ax, Z0 = -az, ZN = GZ - 1 + 2 * az;   // 지도 밖 띠까지
  for (var cz = 0; cz < NZ; cz++) for (var cx = 0; cx < NX; cx++) {
    var x0 = X0 + Math.floor(cx * XN / NX), x1 = X0 + Math.floor((cx + 1) * XN / NX), z0 = Z0 + Math.floor(cz * ZN / NZ), z1 = Z0 + Math.floor((cz + 1) * ZN / NZ);
    var nx = x1 - x0 + 1, nz = z1 - z0 + 1, pos = new Float32Array(nx * nz * 3), uv = new Float32Array(nx * nz * 2), idx = new Uint16Array((nx - 1) * (nz - 1) * 6), p = 0, q = 0, k = 0, i, j;
    for (j = 0; j < nz; j++) for (i = 0; i < nx; i++) {
      var gx = x0 + i, gz = z0 + j;
      pos[p++] = gx * sx; pos[p++] = (gx >= 0 && gx < GX && gz >= 0 && gz < GZ) ? HMAP[gz * GX + gx] : apronY(gx * sx, gz * sz); pos[p++] = gz * sz;
      uv[q++] = gx / (GX - 1); uv[q++] = gz / (GZ - 1);
    }
    for (j = 0; j < nz - 1; j++) for (i = 0; i < nx - 1; i++) { var a = j * nx + i, b = a + 1, c = a + nx, d = c + 1; idx[k++] = a; idx[k++] = c; idx[k++] = b; idx[k++] = b; idx[k++] = c; idx[k++] = d; }
    var g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.computeBoundingSphere();
    var m = new THREE.Mesh(g, R3.tmat); m.matrixAutoUpdate = false; R3.scene.add(m);
  }
  var skirt = new THREE.Mesh(new THREE.PlaneGeometry(MAP3D.WX + 900, MAP3D.WZ + 900), new THREE.MeshBasicMaterial({ color: 0xefe9db }));
  skirt.rotation.x = -Math.PI / 2; skirt.position.set(MAP3D.WX / 2, MAP3D.hmin - 0.08, MAP3D.WZ / 2); R3.scene.add(skirt);
}
function roadBrush() {                                    // 붓 자국 한 토막(256 × 32, 가로로 이어 붙는다): 가운데는 짙고 가장자리는 갈라진다(비백)
  var w = 256, h = 32, c = document.createElement('canvas'); c.width = w; c.height = h;
  var x = cv2d(c), im = x.createImageData(w, h), d = im.data, i, j, seed = 911;
  function rn() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }
  for (j = 0; j < h; j++) {
    var e = 1 - Math.abs(j - 15.5) / 15.5, p = clamp(e / 0.5, 0, 1); p = p * p * (3 - 2 * p);      // 가로 줄의 짙기: 가운데 1, 가장자리 0
    var on = true, left = 10 + rn() * 40, al = 0.8 + 0.2 * rn();
    for (i = 0; i < w; i++) {
      if (--left <= 0) { on = !on; left = on ? 14 + rn() * (30 + 90 * p) : (1 - p) * (5 + rn() * 22) + (rn() < 0.08 ? 6 : 0); al = 0.74 + 0.26 * rn(); }
      var a = (on ? al : 0.16) * p, o = (j * w + i) * 4;
      d[o] = d[o + 1] = d[o + 2] = 255; d[o + 3] = Math.round(255 * a);
    }
  }
  x.putImageData(im, 0, 0);
  var t = cvTex(c); t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true;
  return t;
}
/* v0.45: 그 자리가 호수 · 바다의 칸인가(물에 잠긴 길은 긋지 않는다) */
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
function buildRoads() {
  var pos = [], uvs = [], idx = [], n = 0, w = 0.088;
  MAP3D.roads.forEach(function (f, fi) {
    var m = f.length / 2, base = n, run = hash2(fi, 3) * 5;
    for (var i = 0; i < m; i++) {
      var x = f[2 * i], z = f[2 * i + 1], a = Math.max(0, i - 1), b = Math.min(m - 1, i + 1);
      var tx = f[2 * b] - f[2 * a], tz = f[2 * b + 1] - f[2 * a + 1], L = Math.sqrt(tx * tx + tz * tz) || 1, px = -tz / L * w, pz = tx / L * w;
      var y = Math.max(groundY(x + px, z + pz), groundY(x - px, z - pz), groundY(x, z)) + 0.03;
      if (i) { var dx0 = x - f[2 * i - 2], dz0 = z - f[2 * i - 1]; run += Math.sqrt(dx0 * dx0 + dz0 * dz0); }
      uvs.push(run * 0.62, 0, run * 0.62, 1);
      pos.push(x + px, y, z + pz, x - px, y, z - pz); n += 2;
      if (i && !lakeAt((x + f[2 * i - 2]) / 2, (z + f[2 * i - 1]) / 2)) idx.push(base + 2 * i - 2, base + 2 * i - 1, base + 2 * i, base + 2 * i - 1, base + 2 * i + 1, base + 2 * i);
    }
  });
  var g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setIndex(n > 65535 ? new THREE.BufferAttribute(new Uint32Array(idx), 1) : new THREE.BufferAttribute(new Uint16Array(idx), 1));
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uvs), 2));
  R3.roadTex = roadBrush();
  var mat = new THREE.MeshBasicMaterial({ color: 0x2b2722, map: R3.roadTex, transparent: true, opacity: 0.66, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  var mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.renderOrder = 0; R3.scene.add(mesh);
}
function buildWalls() {                                          // v0.21 관문의 능선(MAPDATA.walls): 막힌 변을 따라 먹선 한 줄, 가운데에 짧은 빗금
  var ws = MAPDATA.walls || []; if (!ws.length) return;
  var pos = [], idx = [], n = 0, w = 0.075;
  function quad(ax, az, bx, bz, hw) {
    var tx = bx - ax, tz = bz - az, L = Math.sqrt(tx * tx + tz * tz) || 1, px = -tz / L * hw, pz = tx / L * hw;
    var ya = Math.max(groundY(ax, az), groundY(ax + px, az + pz), groundY(ax - px, az - pz)) + 0.05, yb = Math.max(groundY(bx, bz), groundY(bx + px, bz + pz), groundY(bx - px, bz - pz)) + 0.05;
    pos.push(ax + px, ya, az + pz, ax - px, ya, az - pz, bx + px, yb, bz + pz, bx - px, yb, bz - pz);
    idx.push(n, n + 1, n + 2, n + 1, n + 3, n + 2); n += 4;
  }
  ws.forEach(function (e, i) {
    var a = hexCenter(e[0], e[1]), b = hexCenter(e[2], e[3]), mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, dx = b[0] - a[0], dz = b[1] - a[1], L = Math.sqrt(dx * dx + dz * dz) || 1;
    var ux = dx / L, uz = dz / L, px = -uz, pz = ux, j = (hash2(e[0] * 7 + e[2], e[1] * 5 + e[3]) - 0.5) * 0.10;
    var cx = mx + ux * j, cz = mz + uz * j;                         // 가운데를 조금 흔들어 꺾인 선으로
    quad(mx + px * 0.5, mz + pz * 0.5, cx, cz, w); quad(cx, cz, mx - px * 0.5, mz - pz * 0.5, w);
    var sgn = (i % 2) ? 1 : -1; quad(cx, cz, cx + ux * 0.24 * sgn + px * 0.10, cz + uz * 0.24 * sgn + pz * 0.10, w * 0.62);      // 빗금
  });
  var g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(idx), 1));
  var mat = new THREE.MeshBasicMaterial({ color: 0x1b1a18, transparent: true, opacity: 0.74, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  var mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.renderOrder = 0; R3.scene.add(mesh);
}
function hash2(a, b) { var n = (a * 374761393 + b * 668265263) | 0; n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; }
/* v0.28 나무: 원뿔 대신 붓으로 그린 나무 네 가지(소나무 · 활엽수 · 전나무 · 잡목 — 코드로 그린 그림)를 카메라를 보는 판으로 세운다.
   (11-29 13:08) "숲도 수묵화 스타일이 살아있게 다만 색이 달라서 알아볼 수 있게" → 먹으로 친 줄기 · 잎 덩이에 옅은 청록 담채.
   종이에 먹을 올리듯 곱해서 그린다(MultiplyBlending): 차례에 상관없이 같은 결과라 정렬이 필요 없고, 깊이를 쓰지 않아 부대 · 성의 그림을 가리지 않는다.
   (11-28 16:39) "숲이라고 나로는데 실제로 숲으로 표현이 안되는 곳이 있다" → 원인을 아직 못 찾았다(41 에서 다시 본다).
   길이 지나는 숲 칸에는 0.27 까지 한 그루도 세우지 않았지만, 이 지도에는 그런 칸이 0개라(지도 자료로 셈) 그것이 원인은 아니다.
   아래의 길 갈래(길에서 먼 모서리 쪽에 둘)는 그래서 지금은 쓰이지 않는다 — 지형을 고쳐 그런 칸이 생길 때를 위한 것. */
var TREE_VS = [
  'attribute vec4 tInfo;',                                  // x, y = 그림 넷 가운데 어느 것(왼쪽 아래 구석) · z = 종이로 풀리는 정도(지도 밖) · w = 먹의 짙기
  'uniform vec2 tSize;',
  'varying vec2 vUv; varying vec2 vInk; varying float vD;',
  'void main(){',
  '  vec4 c = modelViewMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);',
  '  float s = length(instanceMatrix[0].xyz);',
  '  c.xy += vec2(position.x * tSize.x, position.y * tSize.y) * s;',
  '  vUv = tInfo.xy + uv * 0.5; vInk = vec2(1.0 - tInfo.z, tInfo.w); vD = -c.z;',
  '  gl_Position = projectionMatrix * c;',
  '}'].join('\n');
var TREE_FS = [
  'uniform sampler2D map; uniform float fogNear; uniform float fogFar; uniform float season;',
  'varying vec2 vUv; varying vec2 vInk; varying float vD;',
  'void main(){',
  '  vec4 t = texture2D(map, vUv);',
  '  float a = t.a * vInk.x * vInk.y * (1.0 - smoothstep(fogNear, fogFar, vD));',
  '  if (a < 0.004) discard;',
  '  vec3 ink = mix(t.rgb, vec3(dot(t.rgb, vec3(0.3333))), season);',     // 겨울에는 담채를 걷는다(먹만 남는다)
  '  gl_FragColor = vec4(mix(vec3(1.0), ink, a), 1.0);',
  '}'].join('\n');
function treeAtlas() {                                      // 512 × 512 에 네 그루(256 × 256 씩): [0,0] 소나무 · [1,0] 활엽수 · [0,1] 전나무 · [1,1] 잡목. 밑동이 칸의 아래 끝에 닿는다
  var S = 256, c = document.createElement('canvas'); c.width = c.height = S * 2;
  var x = cv2d(c), seed = 20281, INK = '27,26,24', LEAF = '32,54,48', WASH = '74,128,116';
  function rn() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }
  function dab(cx, cy, rx, ry, rot, col, al) {                // 붓을 눌러 찍은 점(가운데가 짙고 가장자리가 번진다)
    x.save(); x.translate(cx, cy); x.rotate(rot); x.scale(rx, ry);
    var g = x.createRadialGradient(0, 0, 0, 0, 0, 1); g.addColorStop(0, 'rgba(' + col + ',' + al.toFixed(3) + ')'); g.addColorStop(0.55, 'rgba(' + col + ',' + (al * 0.86).toFixed(3) + ')'); g.addColorStop(1, 'rgba(' + col + ',0)');
    x.fillStyle = g; x.beginPath(); x.arc(0, 0, 1, 0, 6.2832); x.fill(); x.restore();
  }
  function line(ax, ay, bx, by, w0, w1, col, al) {            // 붓 한 획(굵기가 바뀐다)
    var n = Math.max(2, Math.ceil(Math.sqrt((bx - ax) * (bx - ax) + (by - ay) * (by - ay)) / 5)), i;
    x.strokeStyle = 'rgba(' + col + ',' + al + ')'; x.lineCap = 'round';
    for (i = 0; i < n; i++) { var t0 = i / n, t1 = (i + 1) / n; x.lineWidth = w0 + (w1 - w0) * t0; x.beginPath(); x.moveTo(ax + (bx - ax) * t0, ay + (by - ay) * t0); x.lineTo(ax + (bx - ax) * t1, ay + (by - ay) * t1); x.stroke(); }
  }
  function cell(i, j, fn) { x.save(); x.translate(i * S, j * S); x.beginPath(); x.rect(0, 0, S, S); x.clip(); fn(); x.restore(); }
  var k, m;
  cell(0, 0, function () {                                    // 소나무: 굽은 줄기 + 층층이 누운 솔잎 덩이
    dab(128, 122, 94, 76, 0, WASH, 0.30);
    line(126, 250, 122, 172, 12, 8, INK, 0.92); line(122, 172, 134, 98, 8, 5, INK, 0.9); line(134, 98, 128, 46, 5, 3, INK, 0.86);
    line(124, 152, 84, 134, 4, 2, INK, 0.8); line(130, 120, 172, 106, 4, 2, INK, 0.8);
    var L = [[128, 62, 54], [116, 102, 76], [140, 140, 88], [118, 178, 72]];
    for (k = 0; k < L.length; k++) for (m = 0; m < 9; m++) dab(L[k][0] + (rn() - 0.5) * L[k][2] * 1.5, L[k][1] + (rn() - 0.5) * 20, 16 + rn() * 14, 7 + rn() * 5, (rn() - 0.5) * 0.5, LEAF, 0.62 + rn() * 0.3);
  });
  cell(1, 0, function () {                                    // 활엽수: 줄기 + 둥근 잎 덩이(미점)
    dab(128, 112, 100, 90, 0, WASH, 0.32);
    line(128, 250, 126, 174, 13, 9, INK, 0.92); line(126, 174, 102, 128, 7, 4, INK, 0.86); line(126, 174, 152, 122, 7, 4, INK, 0.86);
    for (m = 0; m < 34; m++) { var a = rn() * 6.283, d = Math.sqrt(rn()) * 78; dab(128 + Math.cos(a) * d * 1.05, 106 + Math.sin(a) * d * 0.86, 13 + rn() * 12, 10 + rn() * 9, rn() * 3, LEAF, 0.5 + rn() * 0.4); }
  });
  cell(0, 1, function () {                                    // 전나무: 곧은 줄기 + 위로 좁아지는 가지
    dab(128, 134, 72, 102, 0, WASH, 0.28);
    line(128, 250, 128, 32, 9, 3, INK, 0.9);
    for (k = 0; k < 7; k++) { var yy = 64 + k * 26, ww = 18 + k * 11; line(128, yy - 10, 128 - ww, yy + 8, 7, 2, LEAF, 0.82); line(128, yy - 10, 128 + ww, yy + 8, 7, 2, LEAF, 0.82); dab(128, yy + 2, ww * 0.9, 9, 0, LEAF, 0.45); }
  });
  cell(1, 1, function () {                                    // 잡목: 낮은 나무 둘
    dab(126, 164, 106, 64, 0, WASH, 0.30);
    line(88, 250, 84, 194, 9, 6, INK, 0.9); line(170, 250, 174, 180, 8, 5, INK, 0.9);
    for (m = 0; m < 16; m++) { dab(84 + (rn() - 0.5) * 84, 164 + (rn() - 0.5) * 58, 12 + rn() * 10, 9 + rn() * 8, rn() * 3, LEAF, 0.5 + rn() * 0.4); dab(174 + (rn() - 0.5) * 70, 146 + (rn() - 0.5) * 60, 11 + rn() * 9, 9 + rn() * 7, rn() * 3, LEAF, 0.5 + rn() * 0.4); }
  });
  return cvTex(c);
}
function buildTrees() {
  var NB = 8, buckets = [], outer = [], TW = 3.6, i, j, k, nRoad = 0;
  for (i = 0; i < NB * NB; i++) buckets.push([]);
  for (k = 0; k < NHEX; k++) {
    if (TCH[k] !== 102 || PAT[k]) continue;
    var c = k % W, r = (k - c) / W, p = hexCenter(c, r), road = !!RDB[k], nt = road ? 2 : 4, south = r / H;
    if (road) nRoad++;
    for (j = 0; j < nt; j++) {
      var a, d;
      if (road) { a = (Math.floor(hash2(k, j * 7 + 1) * 3) * 2 + j) * 1.0472 + 0.5236; d = 0.74; }      // 모서리 쪽(30° + 60° × n): 길은 칸의 가운데에서 변의 가운데로 지난다
      else { a = hash2(k, j * 7 + 1) * 6.283; d = 0.18 + 0.56 * Math.sqrt(hash2(k, j * 7 + 2)); }
      var x = p[0] + Math.cos(a) * d, z = p[1] + Math.sin(a) * d;
      var sc = 0.78 + 0.5 * hash2(k, j * 7 + 3), rt = hash2(k, j * 7 + 4), hv = hash2(k, j * 7 + 6);
      var kind = hv < 0.36 - 0.22 * south ? 0 : (hv < 0.62 - 0.34 * south ? 2 : (hv < 0.88 ? 1 : 3));      // 북쪽은 소나무 · 전나무, 남쪽은 활엽수가 많다
      buckets[Math.min(NB - 1, Math.floor(z / MAP3D.WZ * NB)) * NB + Math.min(NB - 1, Math.floor(x / MAP3D.WX * NB))].push([x, groundY(x, z), z, sc, rt, kind, 0]);
      var xs = x < TW ? -x : MAP3D.WX - x < TW ? 2 * MAP3D.WX - x : null, zs = z < TW ? -z : MAP3D.WZ - z < TW ? 2 * MAP3D.WZ - z : null, mir = [];
      if (xs !== null) mir.push([xs, z]); if (zs !== null) mir.push([x, zs]); if (xs !== null && zs !== null) mir.push([xs, zs]);
      for (var mi = 0; mi < mir.length; mi++) {                 // 지도 밖의 나무: 멀수록 드물고 종이로 풀린다
        var X = mir[mi][0], Z = mir[mi][1], tt = outDist(X, Z) / TW;
        if (tt >= 1 || hash2(k, j * 7 + 5 + mi) < 0.25 + tt * 0.8) continue;
        outer.push([X, apronY(X, Z), Z, sc * (1 - 0.45 * tt), rt, kind, 0.3 + 0.6 * tt]);
      }
    }
  }
  var quad = new THREE.PlaneGeometry(1, 1); quad.translate(0, 0.5, 0);
  R3.treeTex = treeAtlas();
  R3.treeMat = new THREE.ShaderMaterial({ uniforms: { map: { value: R3.treeTex }, tSize: { value: new THREE.Vector2(1.06, 1.06) }, fogNear: R3.tmat.uniforms.fogNear, fogFar: R3.tmat.uniforms.fogFar, season: { value: 0 } },
    vertexShader: TREE_VS, fragmentShader: TREE_FS, transparent: true, depthWrite: false, blending: THREE.MultiplyBlending });
  var m4 = new THREE.Matrix4();
  R3.trees = []; R3.treeN = 0; R3.treeRoad = nRoad;
  function put(B, cull) {
    if (!B.length) return;
    var g = quad.clone(), info = new Float32Array(B.length * 4), mesh = new THREE.InstancedMesh(g, R3.treeMat, B.length), minx = 1e9, maxx = -1e9, minz = 1e9, maxz = -1e9;
    for (var q = 0; q < B.length; q++) {
      var e = B[q];
      m4.makeScale(e[3], e[3], e[3]); m4.setPosition(e[0], e[1] - 0.02, e[2]); mesh.setMatrixAt(q, m4);
      info[q * 4] = (e[5] & 1) * 0.5; info[q * 4 + 1] = (e[5] < 2 ? 1 : 0) * 0.5; info[q * 4 + 2] = e[6]; info[q * 4 + 3] = 0.72 + 0.28 * e[4];
      minx = Math.min(minx, e[0]); maxx = Math.max(maxx, e[0]); minz = Math.min(minz, e[2]); maxz = Math.max(maxz, e[2]);
    }
    g.setAttribute('tInfo', new THREE.InstancedBufferAttribute(info, 4));
    if (cull) g.boundingSphere = new THREE.Sphere(new THREE.Vector3((minx + maxx) / 2, 1, (minz + maxz) / 2), Math.sqrt((maxx - minx) * (maxx - minx) + (maxz - minz) * (maxz - minz)) / 2 + 3); else mesh.frustumCulled = false;
    mesh.instanceMatrix.needsUpdate = true; mesh.matrixAutoUpdate = false; mesh.renderOrder = 0.6; R3.scene.add(mesh); R3.trees.push(mesh); R3.treeN += B.length;
  }
  for (i = 0; i < buckets.length; i++) put(buckets[i], true);
  put(outer, false);
}
function flameTexture() {                                  // v0.28: 붓으로 친 불길. 96 × 144(0.27 까지 64 × 96 의 둥근 번짐 하나)
  var c = document.createElement('canvas'); c.width = 96; c.height = 144;
  var x = cv2d(c), i;
  function tongue(cx, top, w, base, lean, c0, c1, c2) {          // 불의 혀 하나: 밑은 넓고 끝은 한쪽으로 휘며 풀린다
    var g = x.createLinearGradient(0, base, 0, top); g.addColorStop(0, c0); g.addColorStop(0.5, c1); g.addColorStop(1, c2);
    var hh = base - top;
    x.fillStyle = g; x.beginPath(); x.moveTo(cx + lean, top);
    x.bezierCurveTo(cx + w * 0.75 + lean * 0.5, top + hh * 0.40, cx + w * 1.05, base - hh * 0.10, cx, base);
    x.bezierCurveTo(cx - w * 1.05, base - hh * 0.10, cx - w * 0.60 + lean * 0.4, top + hh * 0.52, cx - w * 0.10 + lean * 0.8, top + hh * 0.24);
    x.closePath(); x.fill();
  }
  tongue(48, 2, 36, 140, 8, 'rgba(172,40,28,0.94)', 'rgba(216,84,36,0.92)', 'rgba(230,120,46,0)');
  tongue(27, 46, 20, 140, -7, 'rgba(178,44,30,0.92)', 'rgba(224,98,40,0.9)', 'rgba(236,132,52,0)');
  tongue(70, 58, 18, 140, 7, 'rgba(178,44,30,0.92)', 'rgba(224,98,40,0.9)', 'rgba(236,132,52,0)');
  tongue(48, 36, 23, 138, 5, 'rgba(238,128,48,0.98)', 'rgba(248,176,74,0.98)', 'rgba(252,212,120,0)');
  tongue(48, 78, 12, 136, 3, 'rgba(254,214,126,1)', 'rgba(255,232,170,1)', 'rgba(255,240,200,0)');
  x.strokeStyle = 'rgba(27,26,24,0.42)'; x.lineCap = 'round';
  for (i = 0; i < 7; i++) { x.lineWidth = 1.6 + (i % 3) * 0.7; x.beginPath(); x.moveTo(14 + i * 11, 141 - (i % 2) * 2); x.lineTo(20 + i * 11, 136 - (i % 3) * 3); x.stroke(); }      // 밑동의 마른 먹(그을음)
  return cvTex(c);
}
function loadAssets() {
  var k;
  for (k in PORTRAITS) POR_URL[k] = URL.createObjectURL(b64blob(PORTRAITS[k], 'image/webp'));
  if (typeof PIC_POR !== 'undefined') for (k in PIC_POR) POR_URL[k] = 'res/' + PIC_POR[k] + '.webp';      // v0.55 앱판: 초상은 따로 된 파일 — 보일 때 받는다
  window.POR_BUILT = true;                                               // v0.24: 뒤늦게 오는 그림 묶음(아티팩트 판)은 이 뒤로는 제 손으로 주소를 만든다(tools/build.py 의 받아 오기)
  if (typeof TITLE_IMG === 'string' && TITLE_IMG) $('title').style.backgroundImage = 'url(' + TITLE_IMG + ')';      // v0.18: 만든 판에서는 CSS 에 들어 있다(첫 화면부터 그려지게 — tools/build.py)
  if (typeof HANJI_IMG === 'string') document.documentElement.style.setProperty('--hanji', 'url(' + HANJI_IMG + ')');
  function img(src, done, n) {                                           // v0.55: 따로 된 파일이면 못 받았을 때 다시 받는다(0.7 · 1.4 · 2.8 … 5초 뒤에)
    var im = new Image(); if (!n) R3.loading++;
    im.onload = function () { done(im); R3.loading--; if (!R3.loading) { R3.ready = true; requestDraw(); } };
    im.onerror = function () { if (/^res\//.test(src)) setTimeout(function () { img(src, done, (n || 0) + 1); }, Math.min(5000, 700 * Math.pow(2, n || 0))); else R3.loading--; };
    im.src = src;
  }
  function ground(done) {                                                // v0.45: 아티팩트 판은 바탕 그림을 따로 받는다(페이지 하나는 16MiB 까지) — 못 받으면 세 번까지 다시, 그래도 안 되면 바탕 없이 연다
    if (typeof TERRAIN_URL !== 'string') { img(URL.createObjectURL(b64blob(TERRAIN_B64, 'image/jpeg')), done); return; }
    if (/^res\//.test(TERRAIN_URL)) { img(TERRAIN_URL, done); return; }      // v0.55 앱판
    var n = 0; R3.loading++;
    function fin(im) { if (im) done(im); R3.loading--; if (!R3.loading) { R3.ready = true; requestDraw(); } }
    (function go() { var im = new Image(); im.onload = function () { fin(im); }; im.onerror = function () { if (++n < 3) setTimeout(go, 700 * n); else fin(null); }; im.src = TERRAIN_URL + (n ? '?r=' + n : ''); })();
  }
  ground(function (im) {
    var t = new THREE.Texture(im); t.flipY = false; t.anisotropy = Math.min(8, R3.renderer.capabilities.getMaxAnisotropy()); t.needsUpdate = true;
    R3.tmat.uniforms.map.value = t; R3.tmat.uniforms.mapN.value.set(im.width, im.height);
  });
  Object.keys(SPRITES).forEach(function (key) {
    img(SPRITES[key].u, function (im) {
      SITE_IMG[key] = im;
      if (WORK_W[key]) workTexFill(key);                                 // v0.40(62): 진 · 망루의 그림이 늦게 왔으면 지금 채운다
      var t = new THREE.Texture(im); t.needsUpdate = true; TEX[key] = t;
      var f = t.clone(); f.repeat.x = -1; f.offset.x = 1; f.needsUpdate = true; TEXF[key] = f;
    });
  });
  if (typeof SOLDIERS !== 'undefined') Object.keys(SOLDIERS).forEach(function (key) {      // v0.29: 병사 한 명씩의 띠 그림
    img(SOLDIERS[key].u, function (im) { var t = new THREE.Texture(im); t.needsUpdate = true; SOL_TEX[key] = t; });
  });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(labelsRedraw);
  if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', function () { clearTimeout(FONT_W.t); FONT_W.t = setTimeout(labelsRedraw, 80); });      // v0.34(48): 나중에 받은 글꼴 조각도
}

/* v0.40(62) 진 · 망루의 그림: 힉스필드에서 그린 등각 수묵 그림(SPRITES.camp · SPRITES.tower — 성 · 시설과 같은 화풍). 인주색 깃발만 그 세력의 빛으로 물들인다.
   (0.35 ~ 0.39 는 그림판에 선으로 직접 그린 것이었다.) 세력의 빛마다 한 번 만들어 두고 쓴다. 그림이 아직 안 왔으면 빈 그림으로 만들어 두었다가 오는 대로 채운다(workTexFill) */
var WORK_TEX = {}, WORK_CV = {}, WORK_W = { camp: 2.0, tower: 1.15 }, WORK_FLAG = { sat: 0.30, span: 0.25, lum: 215, hue: 1.25, min: 70 };      // WORK_W: 지도에서의 너비(칸의 단위) · WORK_FLAG: 깃발(붉은 화소)을 가리는 값
function workPaint(cvs, t, col) {                                    // 그림을 그리고 깃발을 col 로 물들인다 → 그렸는가
  var im = SITE_IMG[t], S = SPRITES[t]; if (!im || !S) return false;
  var x = cv2d(cvs), d; x.clearRect(0, 0, S.w, S.h); x.drawImage(im, 0, 0, S.w, S.h);
  try { d = x.getImageData(0, 0, S.w, S.h); } catch (e) { return true; }      // 화소를 못 읽으면(드물다) 인주색 깃발 그대로
  var p = d.data, cr = parseInt(col.slice(1, 3), 16), cg = parseInt(col.slice(3, 5), 16), cb = parseInt(col.slice(5, 7), 16), K = WORK_FLAG, i, r, g, bl, w, v;
  if (isNaN(cr + cg + cb)) return true;
  for (i = 0; i < p.length; i += 4) {
    if (!p[i + 3]) continue; r = p[i]; g = p[i + 1]; bl = p[i + 2];
    if (r <= K.min || r <= Math.max(g, bl) * K.hue) continue;        // 붉지 않다(먹 · 종이)
    w = ((r - Math.min(g, bl)) / r - K.sat) / K.span; if (w <= 0) continue; if (w > 1) w = 1;      // 얼마나 붉은가 — 가장자리는 섞는다
    v = Math.min(1.12, r / K.lum);                                   // 밝기는 그대로(접힌 자리의 그늘)
    p[i] = Math.min(255, r * (1 - w) + cr * v * w); p[i + 1] = Math.min(255, g * (1 - w) + cg * v * w); p[i + 2] = Math.min(255, bl * (1 - w) + cb * v * w);
  }
  x.putImageData(d, 0, 0); return true;
}
function workTex(t, col) {
  var key = t + '|' + col; if (WORK_TEX[key]) return WORK_TEX[key];
  var S = SPRITES[t], cvs = document.createElement('canvas'); cvs.width = S.w; cvs.height = S.h;
  WORK_CV[key] = { t: t, col: col, cvs: cvs, ok: workPaint(cvs, t, col) };
  return (WORK_TEX[key] = cvTex(cvs));
}
function workTexFill(t) {                                            // 그림(t)이 이제 왔다: 비워 둔 텍스처를 채운다
  for (var k in WORK_CV) { var W = WORK_CV[k]; if (W.t === t && !W.ok && workPaint(W.cvs, t, W.col)) { W.ok = true; cvTexPut(WORK_TEX[k], W.cvs); requestDraw(); } }
}
/* v0.34(1): 초상 · 장면 그림을 붙잡아 둔다. 창을 다시 그리면 새 요소가 같은 그림(blob 주소의 배경 그림)을 다시 찾는데, 그 그림을 쓰던 요소가 모두 사라진 뒤면
   브라우저가 그림을 다시 불러오느라 한두 장면 비었다가 뜬다(깜빡임 — 메모리가 빠듯한 휴대폰에서). 그림 객체를 하나씩 들고 있으면 다시 불러오지 않는다.
   dec = 큰 그림(장면)은 미리 풀어 둔다 */
var IMG_KEEP = {}, WARM = { g: null, t: 0 };
function imgKeep(u, dec) {
  if (!u) return;
  var im = IMG_KEEP[u];
  if (!im) { im = IMG_KEEP[u] = new Image(); im.decoding = 'async'; im.src = u; }
  if (dec && !im.dec && im.decode) { im.dec = 1; try { im.decode().catch(function () { /* */ }); } catch (e) { /* */ } }
}
/* v0.41(72): 그림 u 를 풀어 둔 뒤에 cb(이미 풀었으면 곧바로 · 늦어도 ms 뒤에는) */
function porReady(u, ms, cb) {
  if (!u) { cb(); return; }
  imgKeep(u); var im = IMG_KEEP[u];
  if (im.ok41 || !im.decode) { cb(); return; }
  var fired = false, go = function () { if (fired) return; fired = true; clearTimeout(t); cb(); }, t = setTimeout(go, ms || 160);
  im.decode().then(function () { im.ok41 = 1; go(); }, go);
}
/* v0.34(48): 이름표의 글자(거점 · 무장 · 세력 이름)에 쓰는 글꼴 조각을 미리 받고, 받고 나면 이름표를 다시 그린다.
   구글 글꼴은 한글을 백여 묶음으로 나눠 준다 — 이름표를 그릴 때 아직 받지 못한 묶음의 글자(강릉의 '릉')는 기기의 글꼴로 그려지고, 뒤에 받아도 다시 그리지 않았다 */
var FONT_W = { t: 0 };
function labelsRedraw() {
  if (typeof R3 === 'undefined' || !R3 || !R3.bases) return;
  R3.labelCache = {}; R3.bases.forEach(function (o) { o.sig = ''; }); for (var id in R3.units) R3.units[id].sig = ''; requestDraw();
}
function fontWarm() {
  if (!G || typeof document === 'undefined' || !document.fonts || !document.fonts.load) return;
  var seen = {}, txt = '';
  function add(s) { s = T_(String(s || '')); for (var i = 0; i < s.length; i++) if (!seen[s[i]]) { seen[s[i]] = 1; txt += s[i]; } }
  G.bases.forEach(function (b) { add(b.n); }); G.officers.forEach(function (o) { add(o.n); }); G.factions.forEach(function (f) { add(f.name); });
  add('0123456789,여기군'); var fnt = JA_ ? 'px "Noto Serif JP"' : 'px "Noto Serif KR"';
  try {
    Promise.all([document.fonts.load('900 15' + fnt, txt), document.fonts.load('600 15' + fnt, txt)]).then(labelsRedraw, function () { /* 인터넷이 없으면 기기의 글꼴 그대로 */ });
  } catch (e) { /* */ }
}
/* 판에 들어설 때: 이 판에 나오는 무장의 초상을 조금씩 받아 두고(한 번에 24장), 이름표에 쓰는 글자의 글꼴을 미리 받는다(48) */
function gameWarm() {
  if (!G || WARM.g === G) return;
  WARM.g = G; clearTimeout(WARM.t);
  var os = G.officers, i = 0, g0 = G;
  if (typeof PIC_POR !== 'undefined' && !window.INAPP) os = os.filter(function (o) { return (o.f >= 0 && o.f === G.player) || isLord(o) || o.unit !== null; });      // v0.55: 브라우저에서 열었으면 우리 무장 · 군주 · 나와 있는 부대만(나머지는 보일 때)
  (function step() {
    if (G !== g0) return;
    for (var n = 0; n < 24 && i < os.length; i++) { var o = os[i]; if (o.st !== 'dead' && POR_URL[o.por] && !IMG_KEEP[POR_URL[o.por]]) { imgKeep(POR_URL[o.por]); n++; } }
    if (i < os.length) WARM.t = setTimeout(step, 120);
  })();
  fontWarm();
}
/* 장면 초상(3:4): 처음 볼 때만 주소를 만든다. 장면이 없는 키는 '' */
function sceneUrl(key) {
  if (SCENE_URL[key] === undefined) SCENE_URL[key] = typeof PIC_SCN !== 'undefined' ? (PIC_SCN[key] ? 'res/' + PIC_SCN[key] + '.webp' : '') : (typeof SCENES !== 'undefined' && SCENES[key]) ? URL.createObjectURL(b64blob(SCENES[key], 'image/webp')) : '';
  return SCENE_URL[key];
}
/* 초상 그림 객체: 처음 쓸 때 불러오고, 다 불러오면 부대 이름표를 다시 그린다 */
function porImg(key) {
  var im = POR_IMG[key];
  if (im === undefined) {
    if (!POR_URL[key]) { POR_IMG[key] = null; return null; }
    im = POR_IMG[key] = new Image();
    im.onload = function () { im.ok = true; if (R3) { for (var id in R3.units) R3.units[id].sig = ''; } requestDraw(); };
    im.onerror = function () { setTimeout(function () { if (POR_IMG[key] === im) { delete POR_IMG[key]; if (R3) { for (var id in R3.units) R3.units[id].sig = ''; } requestDraw(); } }, 4000); };      // v0.55: 못 받았으면 조금 뒤에 다시
    im.src = POR_URL[key];
  }
  return im && im.ok ? im : null;
}

/* ---------- 이름표 ---------- */
function rr(x, X, Y, w, h, r) { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + w, Y, X + w, Y + h, r); x.arcTo(X + w, Y + h, X, Y + h, r); x.arcTo(X, Y + h, X, Y, r); x.arcTo(X, Y, X + w, Y, r); x.closePath(); }
function mkLabel() {
  var c = document.createElement('canvas'); c.width = 8; c.height = 8; cv2d(c);
  var t = cvTex(c, false);
  var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthTest: false, depthWrite: false, sizeAttenuation: false }));
  sp.center.set(0.5, 0); sp.renderOrder = 6;
  return { sp: sp, cv: c, tex: t, w: 8, h: 8 };
}
function labelSize(L, k) { L.sp.scale.set(L.w / 2 / CH * K3 * k, L.h / 2 / CH * K3 * k, 1); }
/* lines: [{t, px, font, color, bold}], 판 색 bg, 테두리 색 */
function corpsMark(cp) { return cp.n >= 1 && cp.n <= 20 ? String.fromCharCode(0x245F + cp.n) : String(cp.n); }      // ① ② ③ …
function drawLabel(L, lines, bg, border, badge, badgeBg, face, bar, shape) {      // shape(v0.27): 'own' 둥근 판 + 종이 빛 테 · 'foe' 모난 판 · 없으면 전처럼(거점)
  var x = L.cv.getContext('2d'), i, w = 0, h = 10, S = 2, BH = bar ? 13 : 0;      // v0.20: bar = { v: 0~1 } 이면 판 아래에 막대(성의 내구)
  for (i = 0; i < lines.length; i++) { x.font = (lines[i].bold || 700) + ' ' + lines[i].px * S + 'px ' + (lines[i].font || FONT_B); lines[i].w = x.measureText(lines[i].t).width; w = Math.max(w, lines[i].w); h += lines[i].px * S * 1.18; }
  var MK = L.marks && L.marks.length && !face ? L.marks : null, mw = MK ? 24 * MK.length : 0;      // v0.50: 이름 왼쪽의 작은 도장
  w = Math.ceil(w + 22 * S / 2 + (badge ? 30 : 8)) + mw; h = Math.ceil(h) + BH;
  // v0.18: 얼굴 딱지 — 판 밖으로 왼쪽 ox · 위 oy 만큼 나와 모서리에 걸친다. 글씨는 얼굴에 가리지 않게 오른쪽으로 조금 민다
  var FD = face ? FACE_D : 0, ox = face ? Math.round(FD * 0.40) : 0, oy = face ? Math.round(FD * 0.46) : 0, tsh = face ? Math.round(FD * 0.13) : 0;
  if (face) w += tsh * 2;
  L.cv.width = Math.ceil((w + ox) * LQ); L.cv.height = Math.ceil((h + oy) * LQ); L.w = w + ox; L.h = h + oy; L.ax = (ox + w / 2) / (w + ox); L.ay = h / (h + oy);
  x = L.cv.getContext('2d'); x.setTransform(LQ, 0, 0, LQ, 0, 0); x.save(); x.translate(ox, oy);      // v0.27: 치수는 그대로 두고 그림만 LQ 배로 촘촘히
  var bw = w - (badge ? 22 : 0), sel = border === SEAL, tcx = bw / 2 + tsh + mw / 2;
  // 석채(石彩) 빛 판에 종이 빛 글씨, 가는 먹선. 고른 것은 인주색 겹테
  var rad = shape === 'own' ? Math.min(12, (h - 6) / 2) : (shape === 'foe' ? 0.6 : 3);
  rr(x, 3, 3, bw - 6, h - 6, rad); x.fillStyle = bg; x.fill();
  x.lineWidth = sel ? 4 : (shape === 'own' ? 2.6 : 1.6); x.strokeStyle = sel ? SEAL : (shape === 'own' ? '#fbf6ea' : border); x.stroke();
  if (shape === 'own' && !sel) { rr(x, 1.5, 1.5, bw - 3, h - 3, rad + 1.3); x.lineWidth = 1; x.strokeStyle = 'rgba(27,26,24,0.9)'; x.stroke(); }
  if (sel) { rr(x, 6.5, 6.5, bw - 13, h - 13, 1.5); x.lineWidth = 1.2; x.strokeStyle = 'rgba(251,246,234,0.75)'; x.stroke(); }
  var y = 5;
  x.textAlign = 'center'; x.textBaseline = 'top';
  for (i = 0; i < lines.length; i++) {
    var ln = lines[i]; x.font = (ln.bold || 700) + ' ' + ln.px * S + 'px ' + (ln.font || FONT_B);
    x.fillStyle = 'rgba(20,18,16,0.38)'; x.fillText(ln.t, tcx + 1, y + 1.5);
    x.fillStyle = ln.color || '#fbf6ea'; x.fillText(ln.t, tcx, y); y += ln.px * S * 1.18;
  }
  if (MK) for (i = 0; i < MK.length; i++) { rr(x, 8 + i * 24, 8, 22, 22, 3); x.fillStyle = MK[i][1]; x.fill(); x.lineWidth = 1.2; x.strokeStyle = 'rgba(251,246,234,0.85)'; x.stroke(); x.font = '900 16px ' + FONT_D; x.fillStyle = '#fbf6ea'; x.textBaseline = 'middle'; x.fillText(MK[i][0], 19 + i * 24, 19.5); x.textBaseline = 'top'; }
  if (bar) {                                                    // 내구 막대: 먹빛 홈에 남은 만큼
    var bx0 = 9, bwid = bw - 18, by0 = h - BH - 2, bv = clamp(bar.v, 0, 1);
    rr(x, bx0, by0, bwid, 8, 2.5); x.fillStyle = 'rgba(20,18,16,0.62)'; x.fill();
    if (bv > 0) { rr(x, bx0 + 1, by0 + 1, Math.max(3, (bwid - 2) * bv), 6, 2); x.fillStyle = bv < 0.3 ? '#e2574a' : (bv < 0.6 ? '#e6b63c' : '#f4efe3'); x.fill(); }
    x.lineWidth = 1; x.strokeStyle = 'rgba(251,246,234,0.55)'; rr(x, bx0, by0, bwid, 8, 2.5); x.stroke();
  }
  if (badge) { rr(x, w - 31, 3, 28, 28, 4); x.fillStyle = badgeBg || SEAL; x.fill(); x.lineWidth = 1.5; x.strokeStyle = '#fbf6ea'; x.stroke(); x.fillStyle = '#fbf6ea'; x.font = '800 19px ' + FONT_B; x.textBaseline = 'middle'; x.fillText(badge, w - 17, 18); }
  x.restore();
  if (face) { x.globalAlpha = face.dim ? 0.78 : 1; faceAt(x, face.img, face.ring, 0, 0, FD); x.globalAlpha = 1; }
  cvTexPut(L.tex, L.cv);
}
/* 상태 딱지(부대 머리 위): segs = [{t, bg}] 를 옆으로 나란히. 종이 빛 테두리를 둘러 어떤 땅 위에서도 읽힌다 */
var ST_COL = { confuse: '#2f4f6f', rumor: '#8a5a12', fire: '#b5332a' }, ST_TINT = { confuse: 0xaebdd2, rumor: 0xdccda4 };
function drawChips(L, segs) {
  var x = L.cv.getContext('2d'), S = 2, px = 12.5 * S, pad = 6.5 * S, gap = 2.5 * S, bh = Math.ceil(px * 1.5), w = 6, i, tail = 9;
  x.font = '800 ' + px + 'px ' + FONT_B;
  for (i = 0; i < segs.length; i++) { segs[i].w = Math.ceil(x.measureText(segs[i].t).width + pad * 2); w += segs[i].w + (i ? gap : 0); }
  L.cv.width = Math.ceil(w * LQ); L.cv.height = Math.ceil((bh + 6 + tail) * LQ); L.w = w; L.h = bh + 6 + tail;
  x = L.cv.getContext('2d'); x.setTransform(LQ, 0, 0, LQ, 0, 0); x.font = '800 ' + px + 'px ' + FONT_B; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round';
  // 꼬리(가운데 아래 세모) — 어느 부대의 딱지인지 가리킨다
  x.beginPath(); x.moveTo(w / 2 - 9, bh + 1); x.lineTo(w / 2, bh + 3 + tail); x.lineTo(w / 2 + 9, bh + 1); x.closePath(); x.fillStyle = segs[0].bg; x.fill(); x.lineWidth = 2.4; x.strokeStyle = '#fbf6ea'; x.stroke();
  var X = 3;
  for (i = 0; i < segs.length; i++) {
    rr(x, X, 3, segs[i].w, bh, 6); x.fillStyle = segs[i].bg; x.fill(); x.lineWidth = 2.4; x.strokeStyle = '#fbf6ea'; x.stroke();
    x.fillStyle = 'rgba(20,18,16,0.4)'; x.fillText(segs[i].t, X + segs[i].w / 2 + 1, 3 + bh / 2 + 2.5);
    x.fillStyle = '#fbf6ea'; x.fillText(segs[i].t, X + segs[i].w / 2, 3 + bh / 2 + 1);
    X += segs[i].w + gap;
  }
  x.beginPath(); x.moveTo(w / 2 - 7.5, bh + 1.5); x.lineTo(w / 2, bh + tail); x.lineTo(w / 2 + 7.5, bh + 1.5); x.closePath(); x.fillStyle = segs[0].bg; x.fill();   // 테두리 선을 덮어 판과 꼬리를 잇는다
  cvTexPut(L.tex, L.cv);
}
/* 부대의 상태 딱지에 적을 것 */
function statusSegs(u, brief) {                                // brief(v0.27): 멀리서는 한 글자(혼 · 위 · 불) — 몰려 있을 때 이웃을 덜 가린다
  var segs = [], n = statusLeft(u);
  if (u.status) segs.push({ t: brief ? statusName(u.status).charAt(0) : statusName(u.status) + (n > 0 ? ' ' + n * 10 + '일' : ''), bg: ST_COL[u.status] || ST_COL.confuse });      // 남은 날수(1턴 = 10일)
  if (unitOnFire(u)) segs.push({ t: brief ? '불' : '불길', bg: ST_COL.fire });
  return segs;
}
/* 부대 그림에 상태를 입힌다(딱지 · 소용돌이 · 빛깔). syncScene 과, 떠나는 순간의 animMove 가 함께 쓴다 */
function stApply(o, segs, stK) {
  o.stOn = segs.length > 0; o.stK = stK || '';
  o.sp.material.color.setHex(o.stK ? (ST_TINT[o.stK] || 0xffffff) : 0xffffff);
  if (!o.stK) o.sp.material.rotation = 0;
  if (o.stOn) { drawChips(o.st, segs); o.stY = o.sp.userData.top * 0.97; o.st.sp.position.set(0.06, o.stY, 0); }
  o.st.sp.visible = o.stOn && cam.z >= 0.26;
  o.sw.visible = !!o.stK;
  if (o.stK) { o.sw.material.color.set(ST_COL[o.stK] || ST_COL.confuse); o.sw.scale.set(1.18, 1.18, 1); o.sw.position.set(0.02, o.sp.userData.top * 0.72, 0); }
}
/* 병력을 줄여 적는다(v0.27 이름표): 76,296 → 7.6만 · 8,540 → 8.5천(아래 자리는 버린다). short 면 가장 가까운 한 자리로(76,296 → 8만 · 8,540 → 9천 · 9,600 → 1만) */
function fmtK(n, short) {
  n = Math.max(0, Math.round(n));
  if (short) return n >= 9500 ? Math.round(n / 10000) + '만' : (n >= 950 ? Math.round(n / 1000) + '천' : String(n));
  if (n >= 10000) { var m = Math.floor(n / 1000) / 10; return (m >= 100 ? Math.floor(m) : (m % 1 ? m.toFixed(1) : m)) + '만'; }
  if (n >= 1000) { var k = Math.floor(n / 100) / 10; return (k % 1 ? k.toFixed(1) : k) + '천'; }
  return String(n);
}
/* 주장 얼굴 딱지(둥근 초상). 테두리는 세력 색. v0.18: 이름·병력 판의 왼쪽 위 모서리에 붙여 한 덩어리로 그린다(drawLabel 의 face) */
var FACE_D = 60;
function faceAt(x, img, ring, X, Y, S) {                     // (X, Y) 에서 한 변 S 인 네모 안에
  x.save(); x.beginPath(); x.arc(X + S / 2, Y + S / 2, S / 2 - 4, 0, 6.3); x.clip(); x.fillStyle = '#f6f1e6'; x.fillRect(X, Y, S, S);
  x.globalCompositeOperation = 'multiply';
  try { var iw = img.naturalWidth, ih = img.naturalHeight; x.drawImage(img, iw * 0.25, ih * 0.13, iw * 0.50, ih * 0.50, X + 3, Y + 3, S - 6, S - 6);    /* v0.5 흉상: 얼굴 중심이 가로 50%·세로 41% */ } catch (e) { /* 바탕만 */ }
  x.restore();
  x.beginPath(); x.arc(X + S / 2, Y + S / 2, S / 2 - 4, 0, 6.3); x.lineWidth = 5; x.strokeStyle = ring; x.stroke();
  x.beginPath(); x.arc(X + S / 2, Y + S / 2, S / 2 - 1.3, 0, 6.3); x.lineWidth = 1.4; x.strokeStyle = 'rgba(27,26,24,0.9)'; x.stroke();
}
function drawFace(L, img, ring) {
  var S = FACE_D; L.cv.width = L.cv.height = S; L.w = L.h = S;
  faceAt(L.cv.getContext('2d'), img, ring, 0, 0, S);
  cvTexPut(L.tex, L.cv);
}
function mixHex(a, b, t) { var x = rgbOf(a), y = rgbOf(b); return 'rgb(' + Math.round(x[0] + (y[0] - x[0]) * t) + ',' + Math.round(x[1] + (y[1] - x[1]) * t) + ',' + Math.round(x[2] + (y[2] - x[2]) * t) + ')'; }
/* 붓으로 한 번에 두른 고리(성역 표시): 굵기가 변하고 한쪽이 트여 있다 */
function ensoTexture() {
  var n = 256, c = document.createElement('canvas'); c.width = c.height = n;
  var x = cv2d(c), i, s = 91;
  function rnd() { s = (s * 1664525 + 1013904223) | 0; return ((s >>> 8) & 0xffff) / 65535; }
  x.translate(n / 2, n / 2);
  for (var pass = 0; pass < 3; pass++) {
    var a0 = 0.5 + rnd() * 0.3, a1 = a0 + 5.45 + rnd() * 0.4, steps = 220;
    for (i = 0; i < steps; i++) {
      var t = i / (steps - 1), a = a0 + (a1 - a0) * t, r = 112 + Math.sin(a * 3.1 + pass) * 1.6 + (rnd() - 0.5) * 1.4;
      var wd = (2.2 + 4.6 * Math.sin(Math.PI * Math.pow(t, 0.8))) * (pass ? 0.55 : 1), al = (0.34 + 0.4 * Math.sin(Math.PI * t)) * (pass ? 0.5 : 1) * (0.6 + 0.4 * rnd());
      x.fillStyle = 'rgba(255,255,255,' + al.toFixed(3) + ')';
      x.beginPath(); x.arc(Math.cos(a) * (r - pass * 3.5), Math.sin(a) * (r - pass * 3.5), wd, 0, 6.3); x.fill();
    }
  }
  return cvTex(c);
}
/* 부대 발밑의 먹점: 가운데가 짙고 가장자리가 번진 점 */
function inkDotTexture() {
  var n = 96, c = document.createElement('canvas'); c.width = c.height = n;
  var x = cv2d(c), g = x.createRadialGradient(n / 2, n / 2, 4, n / 2, n / 2, n / 2);
  g.addColorStop(0, 'rgba(255,255,255,0.95)'); g.addColorStop(0.62, 'rgba(255,255,255,0.86)'); g.addColorStop(0.84, 'rgba(255,255,255,0.42)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, n, n);
  return cvTex(c);
}
function shade(hex, k) { var c = rgbOf(hex); return 'rgb(' + Math.round(c[0] * k) + ',' + Math.round(c[1] * k) + ',' + Math.round(c[2] * k) + ')'; }

/* ---------- 공사장(v0.10.1) ----------
   짓는 중인 시설은 완성된 그림 대신 '밑그림 + 비계'로 보인다: 그 시설의 그림을 먹빛만 옅게 남기고(밑그림), 그 위에 대나무 비계 · 통나무 더미 · 붉은 깃발을 덧그린다.
   공사가 나아갈수록(셋으로 나눈 단계 0·1·2) 밑그림이 짙어진다. 처음 쓸 때 만들어 TEX['시설@단계'] 에 넣어 둔다(SPRITES 에도 같은 크기로 올린다 — setSprite 가 그대로 쓴다). */
var SITE_IMG = {}, SITE_URL = {}, SITE_INK = [0.66, 0.76, 0.86], SITE_A = [0.96, 0.98, 1];      // v0.20: 먹을 짙게(멀리서도 보이게 — 전에는 0.42~0.68 · 0.84~0.95)
function siteStage(fc) { return clamp(Math.floor(3 * (fc.prog || 0) / Math.max(1, fc.need || 1)), 0, 2); }
function siteCanvas(key, st) {
  var im = SITE_IMG[key], S = SPRITES[key]; if (!im || !S) return null;
  var w = S.w, h = S.h, c = document.createElement('canvas'), i; c.width = w; c.height = h;
  var x = cv2d(c); x.drawImage(im, 0, 0, w, h);
  var d, x0 = w, x1 = 0, y0 = h, y1 = 0, keep = st === 3, k = keep ? 1 : SITE_INK[st], al = keep ? 1 : SITE_A[st];      // v0.41(85): st 3 = 증축 — 건물 그림은 그대로 두고 비계와 깃발만 얹는다
  try { d = x.getImageData(0, 0, w, h); } catch (e) { return null; }
  var p = d.data;
  for (i = 0; i < p.length; i += 4) {
    var a = p[i + 3];
    if (a > 60) { var px = (i >> 2) % w, py = ((i >> 2) / w) | 0; if (px < x0) x0 = px; if (px > x1) x1 = px; if (py < y0) y0 = py; if (py > y1) y1 = py; }
    if (keep) continue;
    var g = 255 - (255 - (p[i] * 0.3 + p[i + 1] * 0.59 + p[i + 2] * 0.11)) * k;
    p[i] = g; p[i + 1] = g * 0.985; p[i + 2] = g * 0.95; p[i + 3] = a * al;
  }
  x.putImageData(d, 0, 0);
  var q27 = Math.max(1, w / 240); x0 /= q27; x1 /= q27; y0 /= q27; y1 /= q27;      // v0.27: 그림이 2배가 되어도 비계의 굵기 · 간격은 그림에 견주어 같게(아래 치수는 240 폭 기준)
  if (x1 - x0 < 40 || y1 - y0 < 40) return c;
  x.save(); x.scale(q27, q27);
  var seed = 7; for (i = 0; i < key.length; i++) seed = (Math.imul(seed, 31) + key.charCodeAt(i)) | 0;
  function rnd() { seed = (seed + 0x6D2B79F5) | 0; var t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  // 비계: 바닥의 마름모(왼쪽 L · 앞 F · 오른쪽 R · 뒤 B) 위에 세운 틀. 앞의 두 면은 또렷하게, 뒤는 옅게
  var cx = (x0 + x1) / 2, A = (x1 - x0) * 0.385, B = A * 0.5, base = y1 - B - (y1 - y0) * 0.11, H = Math.min(Math.max((base - B) - (y0 + 16), 34), A * 1.05);
  var L = [cx - A, base], F = [cx, base + B], R = [cx + A, base], K = [cx, base - B], POLE = '#9c6c34', EDGE = 'rgba(58,40,24,0.94)', BACK = 'rgba(150,112,64,0.5)';
  function up(P, hh) { return [P[0], P[1] - hh]; }
  function mid(P, Q) { return [(P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2]; }
  function line(P, Q, wd, col, edge) {                               // 손으로 그은 듯 조금 흔들리는 선(먹 테두리 + 대나무 빛)
    var n = 6, pts = [], j;
    for (j = 0; j <= n; j++) { var t = j / n, in_ = (j > 0 && j < n) ? 1.2 : 0; pts.push([P[0] + (Q[0] - P[0]) * t + (rnd() - 0.5) * in_, P[1] + (Q[1] - P[1]) * t + (rnd() - 0.5) * in_]); }
    function path() { x.beginPath(); x.moveTo(pts[0][0], pts[0][1]); for (j = 1; j <= n; j++) x.lineTo(pts[j][0], pts[j][1]); }
    x.lineCap = 'round'; x.lineJoin = 'round';
    if (edge) { path(); x.strokeStyle = EDGE; x.lineWidth = wd + 1.3; x.stroke(); }
    path(); x.strokeStyle = col; x.lineWidth = wd; x.stroke();
  }
  line(K, up(K, H), 1.4, BACK); line(up(L, H), up(K, H), 1.4, BACK); line(up(K, H), up(R, H), 1.4, BACK);
  [0.36, 0.70].forEach(function (q) { line(up(L, H * q), up(K, H * q), 1.1, BACK); line(up(K, H * q), up(R, H * q), 1.1, BACK); });
  [L, mid(L, F), F, mid(F, R), R].forEach(function (P) { line([P[0], P[1] + 2], up(P, H + 5), 3.2, POLE, true); });
  [0.36, 0.70, 1].forEach(function (q) { line(up(L, H * q), up(F, H * q), 2.6, POLE, true); line(up(F, H * q), up(R, H * q), 2.6, POLE, true); });
  line(L, up(mid(L, F), H * 0.36), 1.3, POLE, true); line(up(mid(L, F), H * 0.36), up(F, H * 0.70), 1.3, POLE, true);
  line(R, up(mid(F, R), H * 0.36), 1.3, POLE, true); line(up(mid(F, R), H * 0.36), up(F, H * 0.70), 1.3, POLE, true);
  var ft = up(R, H + 22);                                             // 붉은 깃발: 오른쪽 기둥 꼭대기
  line(up(R, H + 5), ft, 1.0, EDGE);
  x.beginPath(); x.moveTo(ft[0], ft[1]); x.lineTo(ft[0] - 22, ft[1] + 7); x.lineTo(ft[0], ft[1] + 14); x.closePath(); x.fillStyle = '#ba342a'; x.fill(); x.lineWidth = 1; x.strokeStyle = 'rgba(58,40,24,0.9)'; x.stroke();
  var lx = cx - A * 0.72, ly = base + B * 0.78;                       // 통나무 더미: 왼쪽 앞 바닥
  for (i = 0; i < 3; i++) line([lx + i * 3.2 - 10, ly + i * 2.4 - 3], [lx + i * 3.2 + 10, ly + i * 2.4 - 13], 2.6, '#b0844e', true);
  x.restore();
  return c;
}
/* 짓는 중인 시설에 쓸 그림의 키('market@1'). 만들 수 없으면(그림이 아직 없다) '' — 그때는 전처럼 완성된 그림을 옅게 쓴다 */
function siteTexKey(t, st) {
  var k = t + '@' + st;
  if (TEX[k]) return k;
  if (TEX[k] === null) return '';
  var c = siteCanvas(t, st);
  if (!c) { if (SITE_IMG[t]) TEX[k] = null; return ''; }
  var tx = cvTex(c); TEX[k] = tx; SPRITES[k] = { w: SPRITES[t].w, h: SPRITES[t].h, ay: SPRITES[t].ay };      // v0.22: 화소를 지닌 텍스처(그림판에 기대지 않는다)
  return k;
}
/* 목록과 창의 작은 그림에 쓸 주소(가운데 단계). 없으면 '' */
function siteUrl(t) {
  if (SITE_URL[t] === undefined) {
    var c = siteCanvas(t, 1); if (!c) return SITE_IMG[t] ? (SITE_URL[t] = '') : '';
    try { SITE_URL[t] = URL.createObjectURL(b64blob(c.toDataURL('image/png').split(',')[1], 'image/png')); } catch (e) { SITE_URL[t] = ''; }
  }
  return SITE_URL[t];
}

/* ---------- 물체 ---------- */
/* ---------- v0.29 병사 한 명씩 ----------
   (11-27 08:30) "수송대나 부대가 움직일 때 좀 더 자연스럽게 움직일 수는 없을까 지금은 그냥 멈춘 상태로 미끄러지듯이 이동하는데"
   (11-28 01:51) "… 병사들이 공격할 때 대형을 갖추는 모습같은게 있으면 좋겠어."
   (11-28 08:44) "부대 숫자에 따라서 표시되는 병사 수가 다르면 좋겠어." · (11-30 21:22) "군대 규모에 따라서 병사 숫자가 달라서 규모를 느낄 수 있게 하자"
   0.28 까지: 부대 = 아홉 명쯤이 그려진 그림 한 장(o.sp). 병력이 1천이든 7만이든 같은 그림이고, 움직일 때도 그 그림이 통째로 미끄러졌다.
   이제: 병과마다 병사 한 명의 그림 네 장(SOLDIERS — 0 서기 · 1 · 2 걷기 · 3 공격)을 병력만큼 세운다. 한 부대 = InstancedMesh 하나(o.sol.mesh), 충차 · 수송대는 수레의 것(o.sol.meshV)이 하나 더.
   판은 정점 셰이더에서 화면을 보게 세운다(나무와 같은 법). 카메라는 늘 남쪽에서 북쪽을 보므로(돌지 않는다) 자리를 z 가 작은 것부터 그리면 뒤의 병사가 먼저 그려진다.
   o.sp(무리 그림)는 보이지 않는 손잡이로 남는다 — 고르기(pickAt)와 연출(색 · 투명도 · 크기 · 비틀거림 · 좌우)은 지금처럼 o.sp 를 만지고, solSync 가 그 값을 병사들에게 옮긴다. */
var SOL_WASH = 0.5, UNIT_DIM = 0.52;                              // 행동을 마친 내 부대: 병사는 종이 빛으로 절반 바래고(SOL_WASH), 묶음 그림 o.sp 는 0.52 로 비친다(UNIT_DIM — 0.28 까지의 값)
var SOL_H = 0.60, SOL_PX = 140, SOL_FRONT = 0.10, SOL_TEX = {}, SOL_T = { value: 0 }, SOL_GEO = null, _solM = null, _solO = [];
var SOL_N = { cav: [2.6, 2, 24], ram: [2.2, 2, 16], trans: [2.0, 2, 14], _: [3.8, 2, 36] };      // 병사 수 = 곱 × √(병력 ÷ 1000) — [곱, 적어도, 많아도]. 1천 4명 · 1만 12명 · 7만 32명(기병은 3 · 8 · 22기)
var SHIP_LOOK = { ship1: { k: 0.78, per: 3000, max: 4 }, ship2: { k: 0.92, per: 6000, max: 3 }, ship3: { k: 1.0, per: 15000, max: 2 } };      // v0.45: 크기 · 병력 얼마에 한 척 · 많아도
var SHIP_AT = [[], [[0, 0]], [[-0.42, -0.26], [0.36, 0.04]], [[0.42, -0.30], [-0.46, -0.16], [0.12, 0.10]], [[0.46, -0.36], [-0.42, -0.28], [0.42, 0.06], [-0.44, 0.12]], [[0.44, -0.40], [-0.44, -0.34], [0.02, -0.12], [0.50, 0.08], [-0.44, 0.12]]];
var SOL_GAP = { cav: [0.40, 0.30], _: [0.25, 0.21] };                                          // 앞뒤 · 좌우 사이(지도 단위 — 칸의 반지름이 1)
var SOL_WALK = { cav: [7.5, 0.07], ram: [5, 0.03], trans: [6, 0.045, 1, 0.05], ship: [2.2, 0.03, 1, 0.045], _: [6.6, 0.055, 1, 0.075] };        // 걷는 그림을 바꾸는 빠르기(초당) · 위아래로 흔들리는 크기 · v0.41(87): 1 = 선 그림을 사이에 넣는 네 박자 · 좌우로 기우는 각(라디안)
function solCount(type, troops) { var K0 = SOL_N[type] || SOL_N._; return clamp(Math.round(K0[0] * Math.sqrt(Math.max(0, troops) / 1000)), K0[1], K0[2]); }
function solVehicles(type, troops) { return (type === 'ram' || type === 'trans') ? (troops <= 3000 ? 1 : (troops <= 10000 ? 2 : 3)) : 0; }
var SOL_VS = [
  'attribute vec4 sInfo;',                                  // x = 걸음의 엇박(0 ~ 1) · y = 크기 · z = 밝기
  'uniform vec2 uSize; uniform float uAx; uniform float uFlip; uniform float uT; uniform float uWalk; uniform float uFrame; uniform float uN; uniform vec2 uStep; uniform float uScale; uniform float uRot; uniform vec2 uGait;',
  'varying vec2 vUv; varying float vSh; varying float vD;',
  'void main(){',
  '  vec4 c = modelViewMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);',
  '  float ph = uT * uStep.x + sInfo.x;',
  '  float fr = uWalk > 0.5 ? 1.0 + mod(floor(ph), 2.0) : uFrame;',                                   // 걷는 동안에는 칸 1 · 2 를 번갈아
  '  float bob = uWalk > 0.5 ? abs(sin(ph * 3.14159265)) * uStep.y : 0.0;',
  '  float lean = 0.0;',
  '  if (uWalk > 0.5 && uGait.x > 0.5) { float m = mod(floor(ph), 4.0); fr = m < 0.5 ? 1.0 : (m > 1.5 && m < 2.5 ? 2.0 : 0.0); bob = (0.5 - 0.5 * cos((ph - 0.5) * 3.14159265)) * uStep.y; lean = sin((ph - 0.5) * 1.5707963) * uGait.y - 0.03 * uFlip; }',
  '  vec2 q = vec2((position.x + 0.5 - uAx) * uFlip * uSize.x, position.y * uSize.y) * sInfo.y * uScale;',   // 발 자리가 원점. uFlip -1 = 왼쪽을 본다
  '  float cs = cos(uRot + lean), sn = sin(uRot + lean);',
  '  c.xy += vec2(q.x * cs - q.y * sn, q.x * sn + q.y * cs) + vec2(0.0, bob);',
  '  vUv = vec2((min(fr, uN - 1.0) + uv.x) / uN, uv.y); vSh = sInfo.z; vD = -c.z;',
  '  gl_Position = projectionMatrix * c;',
  '}'].join('\n');
var SOL_FS = [
  'uniform sampler2D map; uniform vec3 uTint; uniform float uOpacity; uniform float uWash; uniform vec3 fogCol; uniform float fogNear; uniform float fogFar;',
  'varying vec2 vUv; varying float vSh; varying float vD;',
  'void main(){',
  '  vec4 t = texture2D(map, vUv);',
  '  float a = t.a * uOpacity; if (a < 0.01) discard;',
  '  gl_FragColor = vec4(mix(mix(t.rgb * uTint * vSh, fogCol, uWash), fogCol, smoothstep(fogNear, fogFar, vD)), a);',      // uWash: 행동을 마친 부대 — 비치게 하지 않고 종이 빛으로 바랜다(겹쳐 선 병사들이 서로 비쳐 흐려지지 않게)
  '}'].join('\n');
function solMat(name, type) {
  var S = SOLDIERS[name], Wk = SOL_WALK[type] || SOL_WALK._, k = SOL_H / SOL_PX;
  return new THREE.ShaderMaterial({ uniforms: { map: { value: SOL_TEX[name] }, uSize: { value: new THREE.Vector2(S.cw * k, S.ch * k) }, uAx: { value: S.ax }, uFlip: { value: 1 }, uT: SOL_T, uWalk: { value: 0 }, uFrame: { value: 0 }, uN: { value: S.n },
      uStep: { value: new THREE.Vector2(Wk[0], Wk[1]) }, uGait: { value: new THREE.Vector2(Wk[2] || 0, Wk[3] || 0) }, uScale: { value: 1 }, uRot: { value: 0 }, uTint: { value: new THREE.Color(1, 1, 1) }, uOpacity: { value: 1 }, uWash: { value: 0 },
      fogCol: { value: new THREE.Color(FOGC) }, fogNear: R3.tmat.uniforms.fogNear, fogFar: R3.tmat.uniforms.fogFar },
    vertexShader: SOL_VS, fragmentShader: SOL_FS, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide });
}
/* 병사들의 자리 [x, z] — 부대의 가운데가 원점(지도 단위). form: 'march'(가는 쪽으로 길게 선 줄) · 'atk'(적을 보고 선 대형 — S.dir = 적 쪽 단위 벡터) */
function solSlots(o, form) {
  var out = solSlots0(o, form), mz = -9, i;
  for (i = 0; i < out.length; i++) mz = Math.max(mz, out[i][1]);
  if (mz > SOL_FRONT) for (i = 0; i < out.length; i++) out[i][1] += SOL_FRONT - mz;      // 이름표(가운데 바로 아래)가 앞줄을 가리지 않게 대형을 뒤로 물린다
  return out;
}
function solSlots0(o, form) {
  if (o.sol.ship) return SHIP_AT[Math.min(5, o.sol.n)].map(function (p) { return [p[0] * (o.face < 0 ? -1 : 1), p[1]]; });      // v0.45: 배의 자리
  var S = o.sol, type = S.type, n = S.n, G2 = SOL_GAP[type] || SOL_GAP._, loose = clamp(1.6 - n / 40, 1, 1.5), dx = G2[0] * loose, dz = G2[1] * loose, out = [], i, face = o.face < 0 ? -1 : 1;
  function jit(i2, a) { return (hash2(S.seed + i2 * 13, a) - 0.5) * 0.06; }
  if (S.nv) {                                                // 충차 · 수송대: 사람은 수레의 뒤와 앞쪽(카메라 쪽) 옆에 두 줄로 — 수레를 먼저 그리므로 수레 뒤(먼 쪽)에는 세우지 않는다
    var Rk = Math.ceil(n / 2);
    for (i = 0; i < n; i++) out.push([(((Rk - 1) / 2 - Math.floor(i / 2)) * 0.26 - 0.1) * face + jit(i, 1), 0.24 + (i % 2) * 0.2 + jit(i, 2)]);
    S.dz = SOL_FRONT - 0.47;                                 // 수레도 같은 만큼 뒤로(사람의 앞줄 0.44 + 흔들림)
    return out;
  }
  if (form === 'atk' && S.dir) {
    var ux = S.dir[0], uz = S.dir[1], px = -uz, pz = ux;
    if (type === 'cav') {                                    // 쐐기: 앞에서부터 1 · 2 · 3 … 기
      var row = 0, inRow = 0, rows = Math.ceil((Math.sqrt(8 * n + 1) - 1) / 2), tip = (rows - 1) * 0.5 * dx * 0.8;
      for (i = 0; i < n; i++) {
        var cnt = Math.min(row + 1, n - (row * (row + 1)) / 2), d = tip - row * dx * 0.8, s = (inRow - (cnt - 1) / 2) * dz * 1.15;
        out.push([ux * d + px * s + jit(i, 1), uz * d + pz * s + jit(i, 2)]);
        if (++inRow >= row + 1) { row++; inRow = 0; }
      }
    } else {                                                 // 가로 줄: 적을 보고 옆으로 늘어선다(노병은 세 줄까지 얇게, 그 밖은 네 줄까지)
      var R = type === 'bow' ? (n <= 8 ? 1 : (n <= 22 ? 2 : 3)) : (n <= 6 ? 1 : (n <= 16 ? 2 : (n <= 27 ? 3 : 4))), F = Math.ceil(n / R), gs = Math.min(dz * 0.95, 1.5 / Math.max(1, F - 1));
      for (i = 0; i < n; i++) {
        var rk = Math.floor(i / F), cntR = Math.min(F, n - rk * F), d2 = ((R - 1) / 2 - rk) * dx * 0.95, s2 = ((i - rk * F) - (cntR - 1) / 2) * gs + ((rk & 1) && cntR === F ? gs * 0.5 : 0);
        out.push([ux * d2 + px * s2 + jit(i, 1), uz * d2 + pz * s2 + jit(i, 2)]);
      }
    }
    return out;
  }
  var F2 = clamp(Math.ceil(Math.sqrt(n * 0.6)), 1, 6), R2 = Math.ceil(n / F2);      // 행군: 가는 쪽(±x)으로 길게
  for (i = 0; i < n; i++) {
    var rk2 = Math.floor(i / F2), c2 = Math.min(F2, n - rk2 * F2), x = ((R2 - 1) / 2 - rk2) * dx, z = ((i - rk2 * F2) - (c2 - 1) / 2) * dz + ((rk2 & 1) && c2 === F2 ? dz * 0.4 : 0);
    out.push([x * face + jit(i, 1), z + jit(i, 2)]);
  }
  return out;
}
function solVSlots(o) {                                      // 수레의 자리: 가는 쪽으로 한 줄
  var S = o.sol, out = [], face = o.face < 0 ? -1 : 1, gap = S.type === 'ram' ? 0.72 : 0.66;
  for (var i = 0; i < S.nv; i++) out.push([(((S.nv - 1) / 2 - i) * gap + 0.12) * face, -0.14 + (S.dz || 0)]);
  return out;
}
/* 자리를 그릴 차례(뒤 → 앞)로 적는다. 땅의 높낮이도 여기서 맞춘다 */
function solWrite(o) {
  var S = o.sol; if (!S) return;
  var n = S.n, P = S.pos, i, ord = _solO, cx = o.g.position.x, cz = o.g.position.z, y0 = groundY(cx, cz), A = S.attr.array;
  ord.length = 0; for (i = 0; i < n; i++) ord.push(i);
  ord.sort(function (a, b) { return (P[a][1] - P[b][1]) || (a - b); });
  if (!_solM) _solM = new THREE.Matrix4();
  for (i = 0; i < n; i++) {
    var j = ord[i], p = P[j], inf = S.info[j];
    _solM.makeTranslation(p[0], clamp(groundY(cx + p[0], cz + p[1]) - y0, -0.3, 0.3), p[1]); S.mesh.setMatrixAt(i, _solM);
    A[i * 4] = inf[0]; A[i * 4 + 1] = inf[1]; A[i * 4 + 2] = inf[2]; A[i * 4 + 3] = 0;
  }
  S.mesh.instanceMatrix.needsUpdate = true; S.attr.needsUpdate = true;
  if (S.meshV) {
    var V = solVSlots(o);
    for (i = 0; i < S.nv; i++) { _solM.makeTranslation(V[i][0], clamp(groundY(cx + V[i][0], cz + V[i][1]) - y0, -0.3, 0.3), V[i][1]); S.meshV.setMatrixAt(i, _solM); }
    S.meshV.instanceMatrix.needsUpdate = true;
  }
  S.face = o.face < 0 ? -1 : 1; S.wx = cx; S.wz = cz;
}
function solDrop(o) {
  var S = o.sol; if (!S) return;
  o.g.remove(S.mesh); S.mesh.geometry.dispose(); S.mat.dispose();
  if (S.meshV) { o.g.remove(S.meshV); S.meshV.geometry.dispose(); S.matV.dispose(); }
  o.sol = null;
}
/* 부대의 병사들을 세운다(병과 · 병사 수가 그대로면 아무것도 하지 않는다) */
/* 지금 그리는 자리가 물인가 — 움직이는 동안에는 지나는 칸(o.fxWet), 서 있으면 그 칸 */
function solWet(o, u) { return o.fxWet !== undefined ? o.fxWet : afloat(u); }
function solWetStep(o, id, k) { var w = WTR[k] > 0, u = UMAP[id]; if (!u || o.fxWet === w) return; o.fxWet = w; solBuild(o, u); solSync(o); solWalk(o, true); }
function solBuild(o, u) {
  if (typeof SOLDIERS === 'undefined') return;
  var type = u.type, tkS = typeof techTop === 'function' ? techTop(u.f, type) : null /* v0.31: 기술 연구로 바뀐 병종의 그림 */, name = (tkS && SOLDIERS[tkS.sol]) ? tkS.sol : (SOLDIERS[type] ? type : 'sword'), n = solCount(type, u.troops), nv = SOLDIERS[name + '_v'] ? solVehicles(type, u.troops) : 0, key, i, ship = '';
  if (solWet(o, u)) {                                                  // v0.45: 물 위에서는 배
    ship = 'ship' + (u.type === 'trans' ? '1' : shipKey(u).charAt(1)); if (SOLDIERS[ship]) { var SL = SHIP_LOOK[ship]; name = ship; type = 'ship'; nv = 0; n = clamp(Math.ceil(u.troops / SL.per), 1, SL.max); } else ship = '';
  }
  key = name + '|' + n + '|' + nv;
  if (o.sol && o.sol.key === key) return;
  var old = o.sol, form = old ? old.form : 'march', dir = old ? old.dir : null, walk = old && !old.morphing ? old.mat.uniforms.uWalk.value : 0, frame = old ? old.mat.uniforms.uFrame.value : 0;      // 대형을 바꾸던 중이었으면(그 걸음은 옛 메시의 것) 새 메시는 곧바로 새 대형에 선다
  solDrop(o);
  if (!SOL_GEO) { SOL_GEO = new THREE.PlaneGeometry(1, 1); SOL_GEO.translate(0, 0.5, 0); }
  var S = o.sol = { ship: ship, key: key, type: type, name: name, n: n, nv: nv, seed: (u.id * 7919) % 100003, form: form, dir: dir, pos: null, info: [], face: 1, morph: 0 };
  var g = SOL_GEO.clone(); S.attr = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('sInfo', S.attr);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.4, 0), 2.6);
  S.mat = solMat(name, type); S.mat.uniforms.uWalk.value = walk; S.mat.uniforms.uFrame.value = frame;
  S.mesh = new THREE.InstancedMesh(g, S.mat, n); S.mesh.renderOrder = 3;
  if (ship) for (i = 0; i < n; i++) S.info.push([hash2(S.seed + i, 3) * 4, SHIP_LOOK[ship].k * (n > 1 ? 0.94 : 1) * (0.98 + 0.04 * hash2(S.seed + i, 4)), 0.97 + 0.03 * hash2(S.seed + i, 5)]);
  else for (i = 0; i < n; i++) S.info.push([hash2(S.seed + i, 3) * (type === 'cav' ? 1 : 0.2), 0.96 + 0.08 * hash2(S.seed + i, 4), 0.93 + 0.07 * hash2(S.seed + i, 5)]);
  if (nv) {
    var gv = SOL_GEO.clone(), av = new Float32Array(nv * 4); for (i = 0; i < nv; i++) { av[i * 4] = hash2(S.seed + i, 7); av[i * 4 + 1] = 1; av[i * 4 + 2] = 1; }
    gv.setAttribute('sInfo', new THREE.InstancedBufferAttribute(av, 4)); gv.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.4, 0), 2.6);
    S.matV = solMat(name + '_v', type); S.matV.uniforms.uWalk.value = walk;
    S.meshV = new THREE.InstancedMesh(gv, S.matV, nv); S.meshV.renderOrder = 3; S.meshV.position.set(0, 0, -0.03);      // 묶음(o.g)은 카메라를 본다 — 그 안의 -z 는 카메라에서 먼 쪽: 수레가 사람보다 먼저 그려진다
    o.g.add(S.meshV);
  }
  o.g.add(S.mesh);
  S.pos = solSlots(o, form); solWrite(o);
  var back = 0; for (i = 0; i < n; i++) back = Math.max(back, -S.pos[i][1]);
  o.sp.visible = false;
  o.sp.userData.solTop = ship ? SOLDIERS[ship].ch * SOL_H / SOL_PX * SHIP_LOOK[ship].k + back * 0.5 + 0.06 : Math.max(SOL_H * (type === 'cav' ? 1.5 : 1.1) + back * 0.62 + 0.12, nv ? 1.0 : 0);      // 머리 위의 딱지 · 고르는 네모가 병사들의 키에 맞게
  o.sp.userData.top = o.sp.userData.solTop;
  R3.billboard = true;                                       // 새 메시의 방향(땅에 눕힌 좌표)을 다음 그림에서 맞춘다
}
/* o.sp 에 적힌 값(색 · 투명도 · 크기 · 비틀거림)과 좌우를 병사들에게 옮긴다. 좌우가 바뀌었으면 행군 줄을 뒤집는다 */
function solSync(o) {
  var S = o.sol; if (!S) return;
  var m = o.sp.material, ud = o.sp.userData, sc = ud.w ? o.sp.scale.x / ud.w : 1, f = o.face < 0 ? -1 : 1, U = S.mat.uniforms, op = m.opacity, wash = 0;
  if (o.dim) { wash = SOL_WASH; op = Math.min(1, op / UNIT_DIM); }      // 행동을 마친 부대: o.sp 의 투명도(UNIT_DIM)를 바랜 빛으로 바꿔 옮긴다. 사라지는 연출(투명도 → 0)은 그대로 비친다
  U.uTint.value.copy(m.color); U.uOpacity.value = op; U.uWash.value = wash; U.uRot.value = m.rotation; U.uScale.value = sc; U.uFlip.value = f;
  if (S.matV) { U = S.matV.uniforms; U.uTint.value.copy(m.color); U.uOpacity.value = op; U.uWash.value = wash; U.uRot.value = m.rotation; U.uScale.value = sc; U.uFlip.value = f; }
  if (f !== S.face && !S.morphing) { if (S.form === 'march' || S.nv) S.pos = solSlots(o, S.form); solWrite(o); }
}
function solWalk(o, on) { var S = o && o.sol; if (!S) return; S.mat.uniforms.uWalk.value = on ? 1 : 0; if (S.matV) S.matV.uniforms.uWalk.value = on ? 1 : 0; }
function solPose(o, frame) { var S = o && o.sol; if (S) S.mat.uniforms.uFrame.value = frame; }
/* 대형을 바꾼다: dur 밀리초 동안 걸어서 새 자리로(0 이면 곧바로) */
function solForm(o, form, dir, dur) {
  var S = o && o.sol; if (!S) return;
  S.form = form; S.dir = dir || null;
  var to = solSlots(o, form), n = S.n, from = S.pos.map(function (p) { return [p[0], p[1]]; }), id = ++S.morph;
  if (!dur) { S.pos = to; S.morphing = false; solWrite(o); return; }
  S.morphing = true; solWalk(o, true);
  anim(dur, function (t) {
    if (o.sol !== S || S.morph !== id) return;
    var e = t * t * (3 - 2 * t);
    for (var i = 0; i < n; i++) S.pos[i] = [from[i][0] + (to[i][0] - from[i][0]) * e, from[i][1] + (to[i][1] - from[i][1]) * e];
    solWrite(o);
  }, function () { if (o.sol === S && S.morph === id) { S.morphing = false; solWalk(o, false); } });
}
var BASE_W = { L: 3.5, M: 3.1, S: 2.7, G: 3.0 }, FAC_W = 1.62, UNIT_W = 2.0;
function spriteObj(key, wu, order) {
  var S = SPRITES[key], sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: TEX[key], transparent: true, depthTest: false, depthWrite: false }));
  sp.center.set(0.5, S.ay); sp.scale.set(wu, wu * S.h / S.w, 1); sp.renderOrder = order;
  sp.userData = { key: key, top: wu * S.h / S.w * (1 - S.ay), w: wu, h: wu * S.h / S.w, ay: S.ay };
  return sp;
}
function setSprite(sp, key, wu, flip) {
  var S = SPRITES[key]; sp.material.map = flip ? TEXF[key] : TEX[key]; sp.material.needsUpdate = true;
  sp.center.set(0.5, S.ay); sp.scale.set(wu, wu * S.h / S.w, 1);
  sp.userData.key = key; sp.userData.top = wu * S.h / S.w * (1 - S.ay); sp.userData.w = wu; sp.userData.h = wu * S.h / S.w; sp.userData.ay = S.ay;
  if (sp.userData.solTop) sp.userData.top = sp.userData.solTop;      // v0.29
}
/* ---------- 붙잡아 두기(v0.22) ----------
   규칙 쪽 상태는 명령을 내린 순간 끝까지 가 있다. 그 결과(함락 · 궤멸 · 밀려남 · 줄어든 병력)를 그림에 곧바로 옮기면 치기도 전에 성의 빛깔이 바뀌고 부대가 사라진다.
   그래서 연출에 얽힌 부대 · 거점 · 불은 연출이 끝날 때까지 지금 모습 그대로 둔다.
     부대 o.keep        자리 · 이름표 · 빛깔을 고치지 않는다(o.anim 과 함께 선다 — anim 이 풀리면 keep 도 풀린다). 규칙 쪽에서 사라져도 지우지 않는다
     거점 R3.bhold[id]  = 그때의 주인. 이름표 · 성역의 붓 고리 · 시설 · 세력권 · 미니맵을 고치지 않는다
     불   R3.fhold[칸]  그 칸의 불길을 아직 세우지 않는다
   푸는 곳: animAct 의 끝 · fxFall · clearAnimFlags · (아무 연출도 없는데 남았으면) syncScene */
function keepUnit(id) { var o = (R3 && R3.units) ? R3.units[id] : null; if (o) { o.anim = true; o.keep = true; } return o; }
function keepBase(id, owner) { if (R3 && R3.bhold && id >= 0 && R3.bhold[id] === undefined) R3.bhold[id] = owner; }
/* v0.41(77) 진 · 망루를 붙잡는다: 1 = 아직 보이지 않는다(짓는 장면 앞) · 2 = 아직 공사장이다(완성 장면 앞). 장면이 나오면 workFree */
function workHold(e) { if (R3 && R3.whold && e.id) R3.whold[e.id] = e.fin ? 2 : 1; }
function workFree(id) { if (R3 && R3.whold && R3.whold[id]) { delete R3.whold[id]; requestDraw(); } }
function freeBase(id) { if (!R3 || !R3.bhold || R3.bhold[id] === undefined) return; delete R3.bhold[id]; if (R3.bases[id]) R3.bases[id].sig = ''; requestDraw(); }
function ownerShown(b) { var h = (R3 && R3.bhold) ? R3.bhold[b.id] : undefined; return h === undefined ? b.owner : h; }      // 지도에 보이는 주인(붙잡아 둔 동안은 옛 주인)
function keepAct(res, all) {                                 // 행동 하나(공격 · 전법 · 계략)에 얽힌 그림을 붙잡는다. all = 이 행동으로 사라진 부대는 모두(내가 직접 내린 명령 — 함락으로 멸망한 세력의 부대까지)
  if (!R3 || !R3.ready || !res || res.aid === undefined || res.kind === 'challenge') return;
  if (all) for (var gid in R3.units) if (!UMAP[gid]) keepUnit(gid);
  keepUnit(res.aid); if (res.tid >= 0) keepUnit(res.tid);
  if (res.extra) for (var i = 0; i < res.extra.length; i++) if (res.extra[i].id !== undefined) keepUnit(res.extra[i].id);
  if (res.tbase >= 0 && (res.tk === 'base' || res.tk === 'fac')) keepBase(res.tbase, res.tf);
  if (res.c !== undefined && (res.fire || (res.kind === 'ploy' && res.success && res.ploy === '화공'))) R3.fhold[K(res.c, res.r)] = 1;
}
function freeAct(res) {                                      // 그 행동의 연출이 끝났다(함락한 거점은 함락 장면이 푼다)
  if (!R3 || !res) return;
  if (res.tbase >= 0 && !res.fell) freeBase(res.tbase);
  if (res.c !== undefined && R3.fhold[K(res.c, res.r)]) { delete R3.fhold[K(res.c, res.r)]; requestDraw(); }
}
function holdsFree() {                                       // 남은 것을 모두 푼다
  if (!R3) return;
  var k, n = 0;
  for (k in R3.bhold) { delete R3.bhold[k]; if (R3.bases[k]) R3.bases[k].sig = ''; n++; }
  for (k in R3.fhold) { delete R3.fhold[k]; n++; }
  for (k in R3.whold) { delete R3.whold[k]; n++; }
  for (k in R3.units) { var o = R3.units[k]; if (o.keep) { o.keep = false; if (o.anim) { o.anim = false; o.c = -1; o.sig = ''; } n++; } }
  if (n) requestDraw();
}
function holdsAny() { var k; if (!R3) return false; for (k in R3.bhold) return true; for (k in R3.fhold) return true; for (k in R3.whold) return true; for (k in R3.units) if (R3.units[k].keep) return true; return false; }
/* v0.27 성의 이름표가 놓이는 자리(성의 위쪽 두 줄)에 부대가 서 있는가 — 있으면 이름표를 이름만 · 작게 */
function baseCrowd(b) {
  var o = b.r & 1, c = b.c, r = b.r, hs = [[c + o - 1, r - 1], [c + o, r - 1], [c - 1, r - 2], [c, r - 2], [c + 1, r - 2]];
  for (var i = 0; i < hs.length; i++) if (hs[i][1] >= 0 && hs[i][0] >= 0 && hs[i][0] < W && UAT[K(hs[i][0], hs[i][1])]) return 1;
  return 0;
}
function syncScene() {
  if (!G || !R3.ready) return;
  if (!UI.busy && !UI.play && holdsAny()) holdsFree();           // v0.22: 아무 연출도 없는데 붙잡아 둔 것이 남아 있으면(놓친 것) 푼다
  if (!UI.play && R3.dhold) R3.dhold = null;                     // v0.27: 재생이 끝났으면 출진 대기도 없다
  var i, j, b, o, p, sig, idleN = {};
  for (i = 0; i < G.officers.length; i++) { var of = G.officers[i]; if (of.st === 'active' && of.f === G.player && of.unit === null && !of.acted) idleN[of.loc] = (idleN[of.loc] || 0) + 1; }
  // 거점
  for (i = 0; i < G.bases.length; i++) {
    b = G.bases[i]; o = R3.bases[i];
    if (!o) {
      p = hexPos(b.c, b.r); o = R3.bases[i] = { g: new THREE.Group(), sig: '' };
      o.sp = spriteObj(b.kind === 'gate' ? 'gate' : 'city_' + b.sz, BASE_W[b.sz], 2); o.lab = mkLabel();
      o.g.position.set(p[0], p[1], p[2]); o.g.add(o.sp); o.g.add(o.lab.sp); o.lab.sp.position.set(0, o.sp.userData.top * 0.74, 0); o.lab.sp.renderOrder = 6.2; R3.objs.add(o.g);      // v0.27: 성의 이름표는 부대 이름표 위에
    }
    if (R3.bhold[i] !== undefined) continue;                              // v0.22: 연출이 끝날 때까지 지금 모습 그대로(이름표 · 붓 고리 · 시설)
    var mineB = b.owner === G.player, col = b.owner >= 0 ? G.factions[b.owner].color : NEUTRAL;
    o.lab.sp.visible = !(SPOT.on && SPOT.v && SPOT.v.b === b);
    if (b.kind === 'city' && !o.zone) {                                 // 성역(성 둘레 ZONE_R 칸)을 붓으로 두른 고리
      var zr = (ZONE_R + 0.5) * SQ3 * 0.94;
      o.zone = new THREE.Mesh(R3.zoneGeo || (R3.zoneGeo = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2)), new THREE.MeshBasicMaterial({ map: R3.zoneTex || (R3.zoneTex = ensoTexture()), transparent: true, opacity: 0.6, depthTest: false, depthWrite: false }));
      o.zone.scale.set(zr, 1, zr * 0.93); o.zone.rotation.y = hash2(i, 77) * 6.283; o.zone.position.set(o.g.position.x, o.g.position.y + 0.06, o.g.position.z); o.zone.renderOrder = 0.5; R3.objs.add(o.zone);
    }
    if (o.zone && o.zcol !== col) { o.zcol = col; o.zone.material.color.set(shade(col, 0.82)); }
    var cpL = mineB ? baseCorps(b) : null;                                 // 군단에 맡긴 거점: 쉬는 무장 수 대신 군단 번호 딱지
    var selB = !!(UI.sel && UI.sel.kind === 'base' && UI.sel.id === b.id), crowd = selB ? 0 : baseCrowd(b);      // v0.27: 이름표 자리에 부대가 서 있으면 이름만 · 작게
    sig = b.owner + '|' + (b.owner >= 0 ? Math.round(b.troops / 100) : '') + '|' + (mineB && !cpL ? (idleN[b.id] || 0) : '') + '|' + selB + '|' + (cpL ? cpL.n : '') + '|' + Math.round(40 * b.dur / Math.max(1, b.maxDur)) + '|' + crowd + '|' + (gpHas(b, 'capital') ? 1 : 0) + (skyOf(b) ? b.sky.k : '');
    if (sig !== o.sig) {
      o.sig = sig; o.labK = crowd ? 0.84 : 1;
      var ls = [{ t: b.n, px: 15, font: FONT_D, bold: 900 }], sk5 = skyOf(b); o.lab.marks = (gpHas(b, 'capital') ? [['都', '#8a6a1f']] : []).concat(sk5 ? [[SKY[sk5.k].h, SKY[sk5.k].bad ? '#7d2219' : '#4d6b2c']] : []);      // v0.50
      if (b.owner >= 0) ls.push({ t: fmt(b.troops), px: crowd ? 9.5 : 10.5, color: '#f6efdf' });      // v0.34(23): 부대가 곁에 서 있어도 병력은 적는다(성을 칠 때 성의 병력이 보이지 않았다)
      drawLabel(o.lab, ls, shade(col, 0.86), (UI.sel && UI.sel.kind === 'base' && UI.sel.id === b.id) ? SEAL : INK, cpL ? corpsMark(cpL) : (mineB && idleN[b.id] ? idleN[b.id] : 0), cpL ? INK : null, null, { v: b.dur / Math.max(1, b.maxDur) });
      R3.labelK = 0;
    }
    // 시설
    for (j = 0; j < b.plots.length; j++) {
      var pl = b.plots[j], fk = i + ':' + j, fo = R3.facs[fk], fc = pl.fac;
      if (!fc) { if (fo) { R3.objs.remove(fo.sp); fo.sp.material.dispose(); delete R3.facs[fk]; } continue;      }
      var sk = fc.done ? (fc.up ? siteTexKey(fc.t, 3) : '') : siteTexKey(fc.t, siteStage(fc)), onU = UAT[K(pl.c, pl.r)] ? 1 : 0, fs = fc.t + fc.lv + (fc.done ? 'd' + sk : 'c' + sk) + (onU ? 'u' : '');      // 짓는 중: 공사장 그림(단계가 오르면 바뀐다)
      if (!fo) { p = hexPos(pl.c, pl.r); fo = R3.facs[fk] = { sp: spriteObj(fc.t, FAC_W, 2), sig: '' }; fo.sp.position.set(p[0], p[1], p[2]); R3.objs.add(fo.sp); }
      if (fo.sig !== fs) { fo.sig = fs; setSprite(fo.sp, sk || fc.t, FAC_W * (0.94 + 0.10 * ((facHasLv(fc.t) ? fc.lv : 1) - 1))); fo.sp.material.opacity = ((fc.done || sk) ? 1 : 0.5) * (onU ? 0.38 : 1); }      // v0.12: 부대가 올라선 시설은 흐리게
    }
  }
  // 이민족의 진영(v0.51)
  if (TRIBE_K.on) { if (!R3.tribes) R3.tribes = TRIBES.map(function (D) { var p = hexPos(D.xy[0], D.xy[1]), q = { g: new THREE.Group(), sig: '' }; q.sp = spriteObj('camp', WORK_W.camp * SQ3 * 1.25, 2); q.sp.material.map = workTex('camp', D.c); q.lab = mkLabel(); q.g.position.set(p[0], p[1], p[2]); q.g.add(q.sp); q.g.add(q.lab.sp); q.lab.sp.position.set(0, (q.sp.userData.top || 2) * 0.8, 0); q.lab.sp.renderOrder = 6.1; R3.objs.add(q.g); R3.billboard = true; return q; });
    R3.tribes.forEach(function (q, i) { var D = TRIBES[i], T = G.tr && G.tr[D.id], s2 = T ? T.sub + '|' + (T.x ? T.x.st : '') : ''; if (q.sig === 's' + s2) return; q.sig = 's' + s2; q.lab.marks = [[D.h, D.c]]; drawLabel(q.lab, [{ t: D.n, px: 14, font: FONT_D, bold: 900 }], T && T.sub >= 0 ? shade(G.factions[T.sub].color, 0.86) : '#4a443b', INK, 0, null, null, null); R3.labelK = 0; }); }
  // 부대
  var seen = {}, selU0 = (UI.sel && UI.sel.kind === 'unit') ? UMAP[UI.sel.id] : null, focK = {};      // v0.27: 고른 부대의 둘레(3칸)에서는 그 부대와 대상만 또렷하게
  if (selU0) { if (UI.target && UI.target.kind === 'unit' && UI.target.u) focK[UI.target.u.id] = 1; (UI.atk || []).forEach(function (t) { if (t.kind === 'unit' && t.u) focK[t.u.id] = 1; }); }
  for (i = 0; i < G.units.length; i++) {
    var u = G.units[i]; seen[u.id] = 1; o = R3.units[u.id];
    var fcol = G.factions[u.f].color, key = 'u_' + u.type, L = uLeader(u), isSel = UI.sel && UI.sel.kind === 'unit' && UI.sel.id === u.id;
    if (!o) {
      o = R3.units[u.id] = { g: new THREE.Group(), sig: '', anim: false, face: 1, c: -1, r: -1 };
      o.sp = spriteObj(key, UNIT_W, 3); o.lab = mkLabel(); o.g.add(o.sp); o.g.add(o.lab.sp);
      o.fc = mkLabel(); o.fc.sp.center.set(0.5, 0.5); o.fc.sp.renderOrder = 7; o.fc.sp.visible = false; o.fcOn = false; o.g.add(o.fc.sp);
      o.st = mkLabel(); o.st.sp.renderOrder = 8; o.st.sp.visible = false; o.stOn = false; o.stK = ''; o.ph = (u.id * 1.7) % 6.283; o.g.add(o.st.sp);      // 상태 딱지
      o.sw = new THREE.Sprite(new THREE.SpriteMaterial({ map: fxTex('swirl'), color: 0x2f4f6f, transparent: true, opacity: 0.9, depthTest: false, depthWrite: false }));   // 머리 위 소용돌이
      o.sw.renderOrder = 5; o.sw.visible = false; o.g.add(o.sw);
      o.ring = new THREE.Mesh(R3.ringGeo || (R3.ringGeo = new THREE.CircleGeometry(1.0, 24).rotateX(-Math.PI / 2)), new THREE.MeshBasicMaterial({ color: fcol, map: R3.dotTex || (R3.dotTex = inkDotTexture()), transparent: true, opacity: 0.78, depthTest: false, depthWrite: false }));
      o.ring.renderOrder = 1; R3.objs.add(o.ring); R3.objs.add(o.g);
      var dh = R3.dhold ? R3.dhold[u.id] : null;                           // v0.27: 출진 장면을 기다리는 부대 — 장면이 나올 때까지 나갈 칸에 숨겨 둔다(먼저 서 있지 않게)
      if (dh) { o.anim = true; o.held = true; o.wait = true; fxPut(o, hexPos(dh[0], dh[1])); }
    }
    if (o.keep) { if (o.anim) continue; o.keep = false; }                 // v0.22: 붙잡아 둔 부대 — 자리 · 이름표 · 빛깔을 고치지 않는다
    if (!o.anim && (o.c !== u.c || o.r !== u.r)) {
      p = hexPos(u.c, u.r);
      if (o.c >= 0) { var px0 = hexCenter(o.c, o.r)[0]; if (Math.abs(p[0] - px0) > 0.2) o.face = p[0] < px0 ? -1 : 1; }
      o.c = u.c; o.r = u.r; o.g.position.set(p[0], p[1], p[2]); o.ring.position.set(p[0], p[1] + 0.04, p[2]);
      if (o.sol) solWrite(o);
    }
    /* v0.27 이름표의 단계 — 멀리 볼수록 덜 적는다(몰려 있어도 서로 덜 가리게):
         고른 부대  얼굴 · 이름 · 병력(끝자리까지)      가까이(1.15~)  얼굴 · 이름 · 줄인 병력(7.6만)
         중간(0.6~)  얼굴 · 줄인 병력                    멀리(~0.6)     한 자리 병력(7만)만 */
    var showName = isSel || R3.nameZoom, fim = (isSel || R3.faceZoom) ? porImg(L.por) : null, mineU = u.f === G.player;
    var segs = statusSegs(u, !showName);
    var cpU = unitCorps(u);
    var foc = (!selU0 || isSel || focK[u.id] || hdist(u.c, u.r, selU0.c, selU0.r) > 3) ? 1 : 0, starve = mineU && u.food <= 0;
    sig = (cpU ? cpU.n : '') + '|' + u.f + '|' + u.type + '|' + Math.round(u.troops / 10) + '|' + (mineU && u.done) + '|' + segs.map(function (g) { return g.t; }).join('+') + '|' + isSel + '|' + o.face + '|' + L.n + '|' + (u.dest >= 0) + '|' + showName + '|' + (fim ? 1 : 0) + '|' + (R3.faceZoom ? 1 : 0) + '|' + (starve ? 1 : 0) + '|' + (mineU && u.type === 'trans' && showName ? Math.round((u.gold || 0) / 100) + '/' + Math.round(u.food / 100) : '');
    if (sig !== o.sig) {
      o.sig = sig; setSprite(o.sp, key, UNIT_W, o.face < 0); solBuild(o, u);
      var dim = mineU && u.done;
      o.sp.material.opacity = dim ? UNIT_DIM : 1; o.dim = dim; o.ring.material.color.set(fcol); o.ring.material.opacity = dim ? 0.4 : 0.78;
      // 상태: 머리 위 딱지 + 소용돌이. 혼란이면 tick 에서 좌우로 비틀거리게 한다
      stApply(o, segs, u.status || '');
      o.lab.sp.position.set(0, -0.16, 0);
      var mark = cpU ? corpsMark(cpU) + ' ' : ((!u.status && u.dest >= 0) ? '▸ ' : ''), lns = [{ t: mark + (isSel ? fmt(u.troops) : fmtK(u.troops, !R3.faceZoom)), px: 12, bold: 800, color: starve ? '#ffc2b8' : '#fbf6ea' }];      // 상태는 머리 위 딱지가 알린다(0.8까지는 여기에 '혼란 ' 글자를 붙였다)
      if (showName) lns.unshift({ t: L.n, px: 10.5, font: FONT_D, bold: 900, color: '#fbf6ea' });
      if (showName && mineU && u.type === 'trans') lns.push({ t: '금 ' + fmtK(u.gold || 0) + ' · 병량 ' + fmtK(u.food), px: 9, bold: 700, color: u.food <= 0 ? '#ffc2b8' : '#f6efdf' });      // v0.27: 수송대가 싣고 가는 것
      drawLabel(o.lab, lns, dim ? mixHex(fcol, '#8d877b', 0.6) : shade(fcol, 0.84), isSel ? SEAL : INK, undefined, undefined, fim ? { img: fim, ring: isSel ? SEAL : fcol, dim: dim } : null, null, mineU ? 'own' : 'foe');      // v0.18: 얼굴 · 이름 · 병력이 한 덩어리
      o.lab.sp.center.set(o.lab.ax, o.lab.ay); o.fcOn = false; o.hasFace = !!fim;
      R3.labelK = 0;
    }
    o.lab.sp.material.opacity = foc ? 1 : 0.6; o.lab.sp.renderOrder = isSel ? 6.6 : (focK[u.id] ? 6.4 : 6); o.st.sp.material.opacity = foc ? 1 : 0.6;
    solSync(o);
    o.g.visible = o.ring.visible = !o.wait && ((u.id !== UI.hide) || o.anim);      // v0.22.1: 출진 장면을 기다리는 부대(o.wait)는 보이지 않는다
  }
  for (var id in R3.units) {
    if (seen[id] || R3.units[id].anim) continue;
    o = R3.units[id]; solDrop(o); R3.objs.remove(o.g); R3.objs.remove(o.ring); o.sp.material.dispose(); o.lab.tex.dispose(); o.lab.sp.material.dispose(); o.fc.tex.dispose(); o.fc.sp.material.dispose(); o.st.tex.dispose(); o.st.sp.material.dispose(); o.sw.material.dispose(); o.ring.material.dispose(); delete R3.units[id];
  }
  // 불
  for (var fk2 in G.fires) {
    if (R3.fires[fk2] || R3.fhold[fk2]) continue;                           // v0.22: 불화살 · 화공이 닿기 전에는 불길을 세우지 않는다
    var kk = +fk2, fc2 = kk % W; p = hexPos(fc2, (kk - fc2) / W);
    var fg = new THREE.Group(); fg.position.set(p[0], p[1], p[2]);
    for (j = 0; j < 5; j++) { var fsprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: R3.flame, transparent: true, depthTest: false, depthWrite: false })); fsprite.center.set(0.5, 0.08); fsprite.position.set((j - 2) * 0.33, 0, (j % 2) * 0.24 - 0.1); fsprite.renderOrder = 4; fsprite.userData.k = j === 2 ? 1.25 : (j % 2 ? 1 : 0.8); fg.add(fsprite); }      // v0.20: 불꽃 다섯(가운데가 크다)
    for (j = 0; j < 2; j++) { var smoke = new THREE.Sprite(new THREE.SpriteMaterial({ map: fxTex('puff'), color: 0x4a4640, transparent: true, opacity: 0, depthTest: false, depthWrite: false })); smoke.renderOrder = 3.9; smoke.userData.smoke = j + 1; fg.add(smoke); }      // 연기 둘이 번갈아 오른다
    R3.objs.add(fg); R3.fires[fk2] = fg;
  }
  for (fk2 in R3.fires) if (!G.fires[fk2]) { R3.objs.remove(R3.fires[fk2]); delete R3.fires[fk2]; }
  // v0.35(43): 진 · 망루
  if (!R3.docks && TEX.dock) buildDocks();                           // v0.45
  var wsL = G.works || [], wseen = {};
  for (j = 0; j < wsL.length; j++) {
    var wk = wsL[j], wo = R3.works[wk.id], wh = R3.whold[wk.id], wsk = (wk.left > 0 || wh === 2) ? siteTexKey(wk.t, wk.left > 1 ? 0 : 1) : '', wsig = wk.f + '|' + wk.t + '|' + wk.c + '|' + wk.r + '|' + wsk;
    if (wh === 1) continue;                                            // v0.41(77): 짓는 장면이 아직 나오지 않았다
    wseen[wk.id] = 1;
    if (wo && wo.sig === wsig) continue;
    if (wo) R3.objs.remove(wo.sp);
    p = hexPos(wk.c, wk.r);
    var wsp = new THREE.Sprite(new THREE.SpriteMaterial({ map: wsk ? TEX[wsk] : workTex(wk.t, G.factions[wk.f] ? G.factions[wk.f].color : '#8d877b'), transparent: true, depthTest: false, depthWrite: false }));
    var wS = SPRITES[wk.t], wW = WORK_W[wk.t];                         // v0.40(62): 그림의 크기 · 기준점은 성 · 시설처럼 SPRITES 에서
    wsp.center.set(0.5, wS.ay); wsp.scale.set(wW, wW * wS.h / wS.w, 1); wsp.position.set(p[0], p[1], p[2]); wsp.renderOrder = wk.t === 'tower' ? 2.9 : 2.4;
    R3.objs.add(wsp); R3.works[wk.id] = { sp: wsp, sig: wsig };
  }
  for (var wid in R3.works) if (!wseen[wid]) { R3.objs.remove(R3.works[wid].sp); R3.works[wid].sp.material.dispose(); delete R3.works[wid]; }
  // 철
  var m = G.month, tn = R3.tmat.uniforms.tint.value;
  if (m >= 3 && m <= 5) tn.set(0.995, 1.0, 0.985); else if (m >= 6 && m <= 8) tn.set(0.985, 1.0, 0.975); else if (m >= 9 && m <= 11) tn.set(1.0, 0.985, 0.95); else tn.set(0.99, 0.995, 1.01);
  if (R3.treeMat) R3.treeMat.uniforms.season.value = (m >= 3 && m <= 8) ? 0 : (m >= 9 && m <= 11 ? 0.4 : 0.9);      // v0.28: 나무의 청록 담채 — 봄 · 여름은 그대로, 가을은 옅게, 겨울은 먹만
  rebuildOverlay(); R3.billboard = true; drawMini();
}
function ovPut(k, c, a) { var d = R3.ovData, i = k * 4; d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = a; }
function rebuildOverlay() {
  var d = R3.ovData, i, j, k; d.fill(0);
  for (i = 0; i < G.bases.length; i++) {                       // 세력권
    var b = G.bases[i], ow = ownerShown(b); if (ow < 0) continue;      // v0.22: 붙잡아 둔 거점은 옛 주인의 빛깔로
    var col = rgbOf(G.factions[ow].color), rad = b.kind === 'gate' ? 1 : ZONE_R;
    for (var r = Math.max(0, b.r - rad); r <= Math.min(H - 1, b.r + rad); r++) for (var c = Math.max(0, b.c - rad - 1); c <= Math.min(W - 1, b.c + rad + 1); c++) {
      if (hdist(c, r, b.c, b.r) > rad) continue; k = r * W + c; var t = TCH[k];
      if (t !== 120 && t !== 115 && t !== 109) ovPut(k, col, 44);
    }
    if (ow === G.player && b.owner === G.player && b.kind === 'city') for (j = 0; j < b.plots.length; j++) if (!b.plots[j].fac) ovPut(K(b.plots[j].c, b.plots[j].r), [176, 124, 34], 88);
  }
  var su = selUnit();
  if (su && UI.rc && !UI.busy) {
    for (var ks in UI.rc.stop) { k = +ks; if (BAT[k] !== undefined) ovPut(k, [176, 124, 34], 170); else ovPut(k, [47, 79, 111], 122); }
  }
  /* v0.18: 고른 부대가 행군(또는 공격 명령) 중이면 갈 길을 보여 준다.
     v0.27: 이동 가능 칸(파랑) · 빈 부지와 들어갈 성(황토)과 가려지게 보랏빛으로 — 이번 턴에 실제로 가는 데까지는 실선(투명도 104), 그 뒤는 점선(100). 다른 부대가 선 칸(막힌 곳)은 붉게. 셰이더가 이 두 값을 알아본다 */
  var mpv = UI.mpath && UI.mpath.path ? UI.mpath.path : null, mnow = mpv && UI.mpath.now >= 0 ? UI.mpath.now : -1, mblk = mpv && UI.mpath.blk >= 0 ? UI.mpath.blk : -1;
  if (mpv) for (i = 0; i < mpv.length; i++) ovPut(mpv[i], i === mblk ? [181, 51, 42] : [112, 74, 138], i <= mnow ? 104 : 100);
  pmarkSync();
  if (su && UI.rc && !UI.busy) {
    var ats = UI.atk || [];
    for (i = 0; i < ats.length; i++) ovPut(K(ats[i].c, ats[i].r), [181, 51, 42], 172);
  }
  if (UI.sel && UI.sel.kind === 'unit' && UMAP[UI.sel.id]) ovPut(K(UMAP[UI.sel.id].c, UMAP[UI.sel.id].r), [27, 26, 24], 96);
  if (UI.sel && UI.sel.kind === 'base') ovPut(K(G.bases[UI.sel.id].c, G.bases[UI.sel.id].r), [176, 124, 34], 150);
  if (UI.target) ovPut(K(UI.target.c, UI.target.r), [181, 51, 42], 225);
  var pkL = (typeof MODAL !== 'undefined' && MODAL && MODAL.pick) ? MODAL.pick.list() : null;      // v0.20: 지도에서 고르는 칸(나갈 자리 · 보낼 성)
  if (pkL) for (i = 0; i < pkL.length; i++) ovPut(K(pkL[i].c, pkL[i].r), pkL[i].on ? [181, 51, 42] : [212, 160, 44], pkL[i].on ? 205 : 160);
  if (SPOT.on && SPOT.v) for (i = 0; i < SPOT.v.lots.length; i++) {            // 건설 자리
    var sl = SPOT.v.lots[i];
    if (sl.i === SPOT.v.pi) ovPut(K(sl.c, sl.r), [181, 51, 42], 138); else if (sl.ok) ovPut(K(sl.c, sl.r), [212, 160, 44], 120);
  }
  R3.ovTex.needsUpdate = true;
}

document.addEventListener('click', function (e) { var t = document.getElementById('talk'); if (t && t.classList.contains('on') && t.contains(e.target)) talkHide(); });      // 대화창: 누르면 닫힌다

/* ---------- 건설 자리 비추기 ----------
   건설을 고른 동안에는 지도를 어둡게 덮고 지을 수 있는 빈 부지만 뚫어 밝게 보인다(고른 자리는 붉은 테두리와 '여기').
   무엇을 비출지는 buildView()(ui_panels.js)가 그때그때 정한다 — 창을 여닫는 곳마다 상태를 맞추지 않아도 된다.
   덮개는 지도 위에 얹은 2D 캔버스(#spot)다: 땅·부대·성·이름표가 한꺼번에 어두워지고 3D 재질은 건드리지 않는다. */
var SPOT = { cv: null, x: null, a: 0, on: false, sig: '', v: null, tok: 0, shown: false, area: '' }, SPOT_DARK = 0.66;
function hexRing(c, r, k) {                                    // 칸의 테두리(화면 좌표 12점: 모서리와 변의 가운데 — 땅의 굴곡을 따라간다)
  var p = hexCenter(c, r), out = [];
  for (var i = 0; i < 12; i++) {
    var a = (30 + 30 * i) * Math.PI / 180, rad = (i % 2 ? SQ3 / 2 : 1) * k, x = p[0] + Math.cos(a) * rad, z = p[1] + Math.sin(a) * rad, q = w2s(x, groundY(x, z), z);
    if (!q) return null;
    out.push(q);
  }
  return out;
}
function ringPath(x, pts) { x.beginPath(); x.moveTo(pts[0][0], pts[0][1]); for (var i = 1; i < pts.length; i++) x.lineTo(pts[i][0], pts[i][1]); x.closePath(); }
function spotCheck() {
  var v = (typeof buildView === 'function') ? buildView() : null, sig = v ? v.sig : '';
  if (sig === SPOT.sig) return;
  var was = SPOT.on, prev = SPOT.v;
  SPOT.sig = sig; SPOT.on = !!v;
  if (v) SPOT.v = v;
  if (was !== SPOT.on) {
    var tok = ++SPOT.tok, a0 = SPOT.a, a1 = v ? 1 : 0;
    anim(v ? 220 : 170, function (t) { if (tok !== SPOT.tok) return; SPOT.a = a0 + (a1 - a0) * t; UI.render = true; }, function () { if (tok === SPOT.tok && !SPOT.on) SPOT.v = null; });
    $('app').classList.toggle('building', SPOT.on);
    if (SPOT.on && typeof talkHide === 'function') talkHide();       // 건설 자리를 볼 때는 앞서 뜬 대화창이 칸을 가리지 않게
  }
  UI.dirty = true;
  if (v) spotCam(v, !was || !prev || prev.b !== v.b, was && prev ? prev.pi : -2);
}
function spotCam(v, fresh, prevPi) {
  var sa = safeArea(), top = sa.top + 2, bottom = sa.bottom - 2, i, area = Math.round(top / 10) + '/' + Math.round(bottom / 10);
  if (fresh || area !== SPOT.area) {                           // 처음 보거나 보이는 영역이 달라졌다(시설 탭 ↔ 고르는 창): 성과 부지 전체가 들어오게
    SPOT.area = area;
    var pts = [[v.b.c, v.b.r]];
    for (i = 0; i < v.b.plots.length; i++) pts.push([v.b.plots[i].c, v.b.plots[i].r]);
    frameHexes(pts, top, bottom, 1.7);
    return;
  }
  if (v.pi < 0 || v.pi === prevPi) return;                     // 같은 영역에서 자리만 바꿨다: 그 칸이 화면 밖일 때만 옮긴다
  var L = null; for (i = 0; i < v.lots.length; i++) if (v.lots[i].i === v.pi) L = v.lots[i];
  if (!L) return;
  var p = hexPos(L.c, L.r), q = w2s(p[0], p[1], p[2]);
  if (!q || q[0] < 30 || q[0] > CW - 30 || q[1] < top + 46 || q[1] > bottom - 24) flyTo(p[0], p[2], Math.max(cam.z, 0.9), (top + bottom + 16) / 2 / Math.max(1, CH), 280);
}
function spotDraw() {
  if (!SPOT.cv) { SPOT.cv = $('spot'); if (!SPOT.cv) return; SPOT.x = SPOT.cv.getContext('2d'); }
  var cvs = SPOT.cv, x = SPOT.x, v = SPOT.v, i;
  if (!v || SPOT.a < 0.004) { if (SPOT.shown) { SPOT.shown = false; cvs.classList.remove('on'); } return; }
  if (!SPOT.shown) { SPOT.shown = true; cvs.classList.add('on'); }
  var pw = Math.round(CW * DPR), ph = Math.round(CH * DPR);
  if (cvs.width !== pw || cvs.height !== ph) { cvs.width = pw; cvs.height = ph; }
  x.setTransform(DPR, 0, 0, DPR, 0, 0); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.setLineDash([]);
  x.clearRect(0, 0, CW, CH);
  x.fillStyle = 'rgba(20,18,16,' + (SPOT_DARK * SPOT.a).toFixed(3) + ')'; x.fillRect(0, 0, CW, CH);
  var rings = [];
  for (i = 0; i < v.lots.length; i++) rings.push(hexRing(v.lots[i].c, v.lots[i].r, 1));
  var selF = null, selR = null, selQ = null, selU = 0;                                // 고른 시설(시설 창이 떠 있을 때)
  if (v.fi >= 0) for (i = 0; i < v.facs.length; i++) if (v.facs[i].i === v.fi) {
    var sp0 = hexPos(v.facs[i].c, v.facs[i].r), sq0 = w2s(sp0[0], sp0[1], sp0[2]);
    if (sq0 && isFinite(sq0[0] + sq0[1] + pxPerUnit(sq0[2]))) { selF = v.facs[i]; selR = hexRing(selF.c, selF.r, 1); selQ = sq0; selU = pxPerUnit(sq0[2]); }
  }
  x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000';
  for (i = 0; i < v.lots.length; i++) if (rings[i] && v.lots[i].ok) { ringPath(x, rings[i]); x.fill(); }      // 지을 수 있는 칸만 뚫는다
  if (selF) {                                                                          // 고른 시설은 건물 전체가 환하게(칸보다 조금 넓게, 가장자리는 번지게)
    var gy = selQ[1] - selU * 0.22, gr = selU * 1.34, gg = x.createRadialGradient(selQ[0], gy, gr * 0.5, selQ[0], gy, gr);
    gg.addColorStop(0, 'rgba(0,0,0,1)'); gg.addColorStop(0.7, 'rgba(0,0,0,0.92)'); gg.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = gg; x.beginPath(); x.arc(selQ[0], gy, gr, 0, 6.2832); x.fill(); x.fillStyle = '#000';
  }
  x.globalCompositeOperation = 'source-over'; x.globalAlpha = SPOT.a; x.lineJoin = 'round'; x.textAlign = 'center'; x.textBaseline = 'middle';
  var facLabels = function () { for (i = 0; i < v.facs.length; i++) {      // 이미 지은 시설: 어둠 속에서도 옆에 무엇이 있는지 번호와 이름으로(빈 부지의 테두리보다 나중에 그린다 — 아래에서 부른다)
    var fp = hexPos(v.facs[i].c, v.facs[i].r), fq = w2s(fp[0], fp[1], fp[2]); if (!fq) continue;
    var fpu = pxPerUnit(fq[2]); if (fpu < 15) continue;
    var fpx = clamp(Math.round(fpu * 0.40), 10, 13), fa = v.facs[i], fon = fa === selF, fly = fq[1] + fpu * (fa.done ? 0.16 : 0.42), fnm = fa.done ? fa.n : fa.n + ' · ' + fa.left;      // v0.20: 짓는 중인 시설의 이름표는 건물의 발치로 내리고(비계를 가리지 않게) 남은 날수를 같은 줄에 적는다(전에는 한 줄 더 — 아래 칸을 덮었다)
    x.font = '700 ' + fpx + 'px ' + FONT_B;
    var ftw = x.measureText(fnm).width, fbr = clamp(fpx * 0.6, 6, 7.8), ftx = fq[0] + fbr + 1.5, fbx = ftx - ftw / 2 - fbr - 2.5;      // 번호 딱지 + 이름: 둘을 합친 것이 칸의 가운데에 오게
    if (fon) { rr(x, fbx - fbr - 4, fly - fpx / 2 - 4.5, ftx + ftw / 2 + 6 - (fbx - fbr - 4), fpx + 9, 3); x.fillStyle = SEAL; x.fill(); x.lineWidth = 1.4; x.strokeStyle = PAPER; x.stroke(); }      // 고른 시설: 이름표가 붉은 딱지가 된다
    x.lineWidth = 3; x.strokeStyle = 'rgba(20,18,16,0.78)';
    x.fillStyle = fon ? '#fff' : (fa.done ? 'rgba(244,239,227,0.96)' : 'rgba(244,239,227,0.8)');
    if (!fon) x.strokeText(fnm, ftx, fly);
    x.fillText(fnm, ftx, fly);
    x.beginPath(); x.arc(fbx, fly, fbr, 0, 6.2832); x.fillStyle = fon ? PAPER : 'rgba(244,239,227,0.95)'; x.fill(); x.lineWidth = 1; x.strokeStyle = fon ? PAPER : INK; x.stroke();      // 번호 딱지(빈 부지의 번호와 같은 차례 — 시설 탭의 줄 앞에도 같은 번호가 있다)
    x.fillStyle = fon ? SEAL : INK; x.font = '900 ' + Math.round(fbr * (fa.no > 9 ? 1.12 : 1.36)) + 'px ' + FONT_D; x.fillText(String(fa.no), fbx, fly + fbr * 0.08);
  } };
  var ord = []; for (i = 0; i < v.lots.length; i++) if (v.lots[i].i !== v.pi) ord.push(i);
  for (i = 0; i < v.lots.length; i++) if (v.lots[i].i === v.pi) ord.push(i);       // 고른 칸은 맨 나중에(옆 칸의 테두리가 '여기' 표를 덮지 않게)
  for (var oi = 0; oi < ord.length; oi++) {
    var L = v.lots[ord[oi]], R = rings[ord[oi]]; if (!R) continue;
    var sel = L.i === v.pi, p = hexPos(L.c, L.r), q = w2s(p[0], p[1], p[2]); if (!q) continue;
    var ppu = pxPerUnit(q[2]);
    ringPath(x, R);
    if (!L.ok) { x.setLineDash([5, 4]); x.lineWidth = 1.4; x.strokeStyle = 'rgba(244,239,227,0.62)'; x.stroke(); x.setLineDash([]); continue; }   // 빈 부지이지만 지금은 못 짓는다
    if (sel) { x.lineWidth = 6.4; x.strokeStyle = PAPER; x.stroke(); x.lineWidth = 3.8; x.strokeStyle = SEAL; x.stroke(); }
    else { x.lineWidth = 2.6; x.strokeStyle = '#e6b63c'; x.stroke(); }
    var rad = clamp(ppu * 0.40, 6.5, 13.5);
    x.beginPath(); x.arc(q[0], q[1], rad, 0, 6.2832); x.fillStyle = sel ? SEAL : PAPER; x.fill(); x.lineWidth = 1.2; x.strokeStyle = sel ? PAPER : INK; x.stroke();
    x.fillStyle = sel ? '#fff' : INK; x.font = '900 ' + Math.round(rad * 1.3) + 'px ' + FONT_D; x.fillText(String(L.n), q[0], q[1] + rad * 0.08);
    if (sel) {                                                 // '여기' 표
      var ty = 1e9; for (var j = 0; j < R.length; j++) ty = Math.min(ty, R[j][1]);
      x.font = '800 12px ' + FONT_B;
      var tw = x.measureText('여기').width + 16, bx = q[0] - tw / 2, by = ty - 31;
      rr(x, bx, by, tw, 22, 3); x.fillStyle = SEAL; x.fill(); x.lineWidth = 1.2; x.strokeStyle = PAPER; x.stroke();
      x.beginPath(); x.moveTo(q[0] - 5.5, by + 21.4); x.lineTo(q[0], by + 28); x.lineTo(q[0] + 5.5, by + 21.4); x.closePath(); x.fillStyle = SEAL; x.fill();
      x.fillStyle = '#fff'; x.fillText('여기', q[0], by + 11.5);
    }
  }
  if (selF && selR) { ringPath(x, selR); x.lineWidth = 6.4; x.strokeStyle = PAPER; x.stroke(); x.lineWidth = 3.8; x.strokeStyle = SEAL; x.stroke(); }      // 고른 시설: 붉은 테두리(이름표는 facLabels 가 붉은 딱지로 그린다 — 위의 칸을 가리는 '여기' 표는 달지 않는다)
  x.textAlign = 'center'; x.textBaseline = 'middle'; facLabels();
  x.globalAlpha = 1;
}

/* ---------- 연출 ---------- */
/* v0.20 지도 위의 붙박이 딱지: 고를 칸마다 글을 띄운다(나갈 자리 · 보낼 성). 화면이 움직이면 따라간다(tick) */
var PMARK = { k: -1, el: null, p: null };                       // v0.27: 행군 길이 막힌 칸에 붙는 딱지
function pmarkSync() {
  var M = UI.mpath, want = (M && M.path && M.blk >= 0) ? M.path[M.blk] : -1;
  if (PMARK.k === want) return;
  if (PMARK.el) { PMARK.el.remove(); PMARK.el = null; }
  PMARK.k = want;
  if (want < 0) return;
  var c = want % W, el = document.createElement('div'); el.className = 'mk blk'; el.textContent = M.blkT || '길이 막힘'; el.style.opacity = 0;
  $('fx').appendChild(el); PMARK.el = el; PMARK.p = hexPos(c, (want - c) / W); UI.render = true;
}
function marksClear() { var ms = UI.marks || []; for (var i = 0; i < ms.length; i++) ms[i].el.remove(); UI.marks = []; }
function marksSet(list) {
  marksClear();
  for (var i = 0; i < list.length; i++) {
    var m = list[i], el = document.createElement('div'); el.className = 'mk ' + (m.cls || ''); el.innerHTML = m.html; el.style.opacity = 0;
    $('fx').appendChild(el); UI.marks.push({ p: hexPos(m.c, m.r), el: el, dy: m.dy || 0 });
  }
  UI.render = true;
}
function anim(dur, step, done) { UI.anims.push({ t0: performance.now(), dur: dur, step: step, done: done }); UI.render = true; }
function floatText(c, r, text, color, delay, big, dy) {
  var el = document.createElement('div'); el.className = 'flt' + (big ? ' big' : ''); el.textContent = text; el.style.color = color || INK; el.style.opacity = 0;
  $('fx').appendChild(el);
  UI.floats.push({ p: hexPos(c, r), el: el, t0: performance.now() + (delay || 0), dur: 1350, dy: dy || 0 }); UI.render = true;
}
function flashHex(c, r, color) {
  var el = document.createElement('div'); el.className = 'ring'; el.style.borderColor = color || INK; el.style.opacity = 0;
  $('fx').appendChild(el);
  UI.floats.push({ p: hexPos(c, r), el: el, t0: performance.now(), dur: 360, ring: true }); UI.render = true;
}
function unitVis(u) { var L = uLeader(u); return { id: u.id, color: G.factions[u.f].color, por: L.por, type: u.type, ratio: u.troops / Math.max(1, u.max), name: L.n }; }
/* 부대 이동 연출 */
function animMove(vis, from, path, done, slow) {
  var pts = [hexPos(from[0], from[1])], i, o = R3.units[vis.id];
  for (i = 0; i < path.length; i++) { var k = path[i], c = k % W; pts.push(hexPos(c, (k - c) / W)); }
  if (!o || !path.length) { if (o) { o.anim = false; o.sig = ''; } UI.hide = -1; if (done) done(); return; }
  UI.busy = true; o.anim = true; o.g.visible = o.ring.visible = true; solWalk(o, true); solWetStep(o, vis.id, K(from[0], from[1]));
  var dur = Math.min(1500, 150 * path.length + 120) * (slow || 1), last = -1, hop = vis.type === 'cav' ? 0.16 : (vis.type === 'ram' || vis.type === 'trans' ? 0.04 : 0.10);
  var mtype = vis.type;
  if (!vis.type) { var uu = UMAP[vis.id]; if (uu) { mtype = uu.type; hop = uu.type === 'cav' ? 0.16 : (uu.type === 'ram' || uu.type === 'trans' ? 0.04 : 0.10); } }
  sfxMove(mtype, dur);
  /* v0.27: 떠나는 순간 상태 표시를 먼저 고친다 — '불길' 딱지는 칸의 것이라 따라가지 않고, 혼란은 풀려야 움직일 수 있으므로 걷는다(허보로 물러나는 부대만 딱지를 단 채 간다).
     0.26 까지는 연출이 끝날 때까지 떠나기 전의 딱지 · 소용돌이 · 비틀거림을 단 채로 움직였다 */
  if (o.stOn || o.stK) {
    var uSt = UMAP[vis.id], wasK = o.stK, rum = !!(uSt && uSt.status === 'rumor');
    stApply(o, rum ? statusSegs(uSt, !R3.nameZoom).filter(function (g) { return g.bg !== ST_COL.fire; }) : [], rum ? 'rumor' : '');
    if (wasK && !rum) floatText(from[0], from[1], statusName(wasK) + ' 풀림', ST_COL[wasK] || INK, 0, false, -18);
  }
  anim(dur, function (t) {
    var f = t * (pts.length - 1), i2 = Math.min(pts.length - 2, Math.floor(f)), w = f - i2, a = pts[i2], b = pts[i2 + 1];
    var x = a[0] + (b[0] - a[0]) * w, z = a[2] + (b[2] - a[2]) * w, y = groundY(x, z);
    o.g.position.set(x, y + (o.sol ? 0 : Math.abs(Math.sin(w * Math.PI * 2)) * hop), z); o.ring.position.set(x, y + 0.04, z);
    if (o.fxWet !== undefined && w > 0.5) solWetStep(o, vis.id, path[i2]);      // v0.45: 물가를 넘으면 배로(뭍에 닿으면 다시 병사로)
    if (i2 !== last) { last = i2; if (typeof fxDust === 'function' && !o.fxWet) fxDust(a[0], a[1], a[2], 0.8); var nf_ = Math.abs(b[0] - a[0]) > 0.2 ? (b[0] < a[0] ? -1 : 1) : o.face; if (nf_ !== o.face) { o.face = nf_; setSprite(o.sp, o.sp.userData.key, UNIT_W, nf_ < 0); } }
  }, function () {
    var lastK = path[path.length - 1], lc = lastK % W; o.c = lc; o.r = (lastK - lc) / W; delete o.fxWet; var uE = UMAP[vis.id]; if (uE) solBuild(o, uE); solWalk(o, false); if (o.sol) solWrite(o);
    o.anim = false; o.sig = ''; UI.hide = -1; UI.busy = !!UI.play; requestDraw(); if (done) done();
  });
}

/* ---------- 미니맵 ---------- */
var MINI = { img: null, t: 0 };
function drawMini() {
  var m = $('mini'); if (!m || !G) return;
  var w = m.width, h = m.height, x = m.getContext('2d'), i;
  if (!MINI.img) { MINI.img = new Image(); MINI.img.onload = drawMini; MINI.img.src = MAP3D.mini; }
  if (MINI.img.complete && MINI.img.naturalWidth) x.drawImage(MINI.img, 0, 0, w, h); else { x.fillStyle = '#efe9db'; x.fillRect(0, 0, w, h); }
  var sx = w / MAP3D.WX, sz = h / MAP3D.WZ;
  for (i = 0; i < G.bases.length; i++) {
    var b = G.bases[i], p = hexCenter(b.c, b.r), bow = ownerShown(b), mine = bow === G.player, s = (b.kind === 'gate' ? 3 : 5) + (mine ? 1.5 : 0);
    if (mine) { x.strokeStyle = 'rgba(255,255,255,0.9)'; x.lineWidth = 3.2; x.strokeRect(p[0] * sx - s / 2, p[1] * sz - s / 2, s, s); }      // v0.27: 내 것은 세력의 색 그대로, 조금 크게 · 흰 띠
    x.fillStyle = bow >= 0 ? G.factions[bow].color : '#a8a295'; x.fillRect(p[0] * sx - s / 2, p[1] * sz - s / 2, s, s);
    x.strokeStyle = mine ? '#1b1a18' : 'rgba(27,26,24,0.8)'; x.lineWidth = mine ? 1.3 : 1; x.strokeRect(p[0] * sx - s / 2, p[1] * sz - s / 2, s, s);
  }
  if (!R3 || !CW) return;
  var ty = groundY(cam.x, cam.y), cs = [planeHit(0, CH * 0.12, ty), planeHit(CW, CH * 0.12, ty), planeHit(CW, CH, ty), planeHit(0, CH, ty)];
  if (cs[0] && cs[1] && cs[2] && cs[3]) {
    x.beginPath(); for (i = 0; i < 4; i++) { if (i) x.lineTo(cs[i][0] * sx, cs[i][1] * sz); else x.moveTo(cs[i][0] * sx, cs[i][1] * sz); }
    x.closePath(); x.lineWidth = 1.6; x.strokeStyle = SEAL; x.stroke();
  }
}
function miniGo(e) {
  var m = $('mini'), rc = m.getBoundingClientRect();
  cam.x = (e.clientX - rc.left) / rc.width * MAP3D.WX; cam.y = (e.clientY - rc.top) / rc.height * MAP3D.WZ + camDist() * 0.12; clampCam();
}

/* ---------- 매 프레임 ---------- */
var DIAG = { n: 0, t: 0, fps: 0, ms: 0 };                       // v0.27 화면 진단: 지난 1초에 그린 장 수 · 한 장 그리는 데 든 시간
function tick(now) {
  var i, hot = false;
  if (now - DIAG.t >= 1000) { DIAG.fps = Math.round(DIAG.n * 1000 / Math.max(1, now - DIAG.t)); DIAG.n = 0; DIAG.t = now; }
  for (i = UI.anims.length - 1; i >= 0; i--) {
    var a = UI.anims[i], t = clamp((now - a.t0) / a.dur, 0, 1);
    a.step(t); hot = true;
    if (t >= 1) { UI.anims.splice(i, 1); if (a.done) a.done(); }
  }
  if (R3 && R3.ready) {
    spotCheck();
    if (HT.on && G && $('title').classList.contains('off')) hiTick(now);      // v0.26: 판이 열려 있을 때만(제목 화면에서는 받지 않는다)
    var nzm = cam.z >= 1.15; if (nzm !== R3.nameZoom) { R3.nameZoom = nzm; UI.dirty = true; }
    var fzm = cam.z >= 0.6; if (fzm !== R3.faceZoom) { R3.faceZoom = fzm; UI.dirty = true; }
    if (UI.dirty) { UI.dirty = false; syncScene(); UI.render = true; }
    var nf = 0; for (var fk in R3.fires) { nf++; var fg = R3.fires[fk]; for (i = 0; i < fg.children.length; i++) {
        var fch = fg.children[i];
        if (fch.userData.smoke) { var su = ((now / 1700) + fch.userData.smoke * 0.5 + (+fk) * 0.37) % 1; fch.position.set(0.25 * Math.sin(su * 5 + fch.userData.smoke), 1.5 + 1.9 * su, -0.05); fch.scale.set(1.1 + 1.5 * su, 0.9 + 1.2 * su, 1); fch.material.opacity = 0.42 * Math.sin(Math.PI * su); continue; }
        var s = (0.9 + 0.22 * Math.sin(now / 90 + i * 2.1 + (+fk))) * (fch.userData.k || 1); fch.scale.set(1.0 * s, 1.6 * s + 0.2 * Math.sin(now / 57 + i), 1);
      } }
    var nst = 0;
    for (var sid in R3.units) {
      var so = R3.units[sid]; if (!so.stK) continue;
      nst++;
      so.sw.material.rotation = -now / 380 + so.ph;                                                    // 소용돌이가 돈다
      if (so.stK === 'confuse') so.sp.material.rotation = 0.075 * Math.sin(now / 250 + so.ph);          // 혼란: 비틀거린다
      so.st.sp.position.y = so.stY + 0.05 * Math.sin(now / 320 + so.ph);                               // 딱지가 살짝 오르내린다
    }
    if (hot || UI.floats.length || ((nf || nst) && now - (R3.fireT || 0) > 50)) { UI.render = true; R3.fireT = now; }   // 불·상태 표시는 초당 20번만 다시 그린다
    var mvg = hot || UI.floats.length > 0 || cam.x !== PXR.cx || cam.y !== PXR.cy || cam.z !== PXR.cz || pinch !== null;      // v0.27: 움직이는 중인가(끌기 · 확대 · 연출)
    if (!mvg) for (var pk0 in PT) if (PT[pk0].moved && !PT[pk0].held) { mvg = true; break; }
    PXR.cx = cam.x; PXR.cy = cam.y; PXR.cz = cam.z;
    if (mvg) { PXR.t = now; if (PXR.on) pxrSet(false); } else if (!PXR.on && PXR.hi > PXR.lo && now - PXR.t > 250) pxrSet(true);
    if (UI.render) {
      UI.render = false; applyCam(); DIAG.n++;
      var lk = clamp(0.72 + 0.26 * cam.z, 0.66, 1.12);
      if (R3.labelK !== lk || R3.billboard) {
        R3.labelK = lk; R3.billboard = false;
        var q = R3.cam.quaternion, showU = cam.z >= 0.26, showF = cam.z >= 0.3;
        for (i = 0; i < R3.bases.length; i++) { var bo = R3.bases[i]; if (!bo) continue; bo.g.quaternion.copy(q); labelSize(bo.lab, lk * (cam.z < 0.3 ? 0.82 : 1) * (bo.labK || 1)); }
        for (var id in R3.units) { var uo = R3.units[id]; uo.g.quaternion.copy(q); if (uo.sol) { uo.sol.mesh.quaternion.copy(q).invert(); if (uo.sol.meshV) uo.sol.meshV.quaternion.copy(uo.sol.mesh.quaternion); } labelSize(uo.lab, lk * 0.82); uo.lab.sp.visible = showU; labelSize(uo.fc, lk * 0.92); uo.fc.sp.visible = showU && uo.fcOn; labelSize(uo.st, lk * 0.84); uo.st.sp.visible = showU && uo.stOn; }
        for (var k2 in R3.facs) R3.facs[k2].sp.visible = showF;
        if (R3.tribes) R3.tribes.forEach(function (tq) { tq.g.quaternion.copy(q); labelSize(tq.lab, lk * (cam.z < 0.3 ? 0.76 : 0.92)); });      // v0.51
        for (var f2 in R3.fires) R3.fires[f2].quaternion.copy(q);
      }
      SOL_T.value = (now % 600000) / 1000; for (var sid2 in R3.units) solSync(R3.units[sid2]);      // v0.29
      var rt0 = performance.now(); R3.renderer.render(R3.scene, R3.cam); DIAG.ms = DIAG.ms * 0.8 + (performance.now() - rt0) * 0.2;
      spotDraw();
      if (now - MINI.t > 120) { MINI.t = now; drawMini(); }
    }
    for (i = UI.floats.length - 1; i >= 0; i--) {
      var f = UI.floats[i], ft = (now - f.t0) / f.dur;
      if (ft < 0) continue;
      if (ft >= 1) { f.el.remove(); UI.floats.splice(i, 1); continue; }
      var sp = w2s(f.p[0], f.p[1] + (f.ring ? 0 : 0.9), f.p[2]);
      if (!sp) { f.el.style.opacity = 0; continue; }
      if (f.ring) { var rs = pxPerUnit(sp[2]) * (0.6 + ft * 1.3); f.el.style.cssText += ';width:' + rs + 'px;height:' + rs * 0.62 + 'px;opacity:' + (1 - ft) + ';transform:translate(' + (sp[0] - rs / 2) + 'px,' + (sp[1] - rs * 0.31) + 'px)'; }
      else if (f.stamp) { var ss = ft < 0.12 ? 2.5 - 1.5 * (ft / 0.12) : 1; f.el.style.opacity = ft < 0.05 ? ft / 0.05 : (ft < 0.78 ? 1 : (1 - ft) / 0.22); f.el.style.transform = 'translate(-50%,-50%) translate(' + sp[0] + 'px,' + (sp[1] - 22) + 'px) rotate(-5deg) scale(' + ss.toFixed(3) + ')'; }
      else { var pop = ft < 0.1 ? 0.6 + 4 * ft : 1; f.el.style.opacity = ft < 0.72 ? 1 : (1 - ft) / 0.28; f.el.style.transform = 'translate(-50%,-100%) translate(' + sp[0] + 'px,' + (sp[1] - ft * 34 + (f.dy || 0)) + 'px) scale(' + pop.toFixed(3) + ')'; }
    }
  }
  if (UI.marks && UI.marks.length) for (i = 0; i < UI.marks.length; i++) {
    var mk = UI.marks[i], ms = w2s(mk.p[0], mk.p[1] + 0.05, mk.p[2]);
    if (!ms) { mk.el.style.opacity = 0; continue; }
    mk.el.style.opacity = 1; mk.el.style.transform = 'translate(-50%,-50%) translate(' + ms[0].toFixed(1) + 'px,' + (ms[1] + mk.dy).toFixed(1) + 'px)';
  }
  if (PMARK.el) { var pm = w2s(PMARK.p[0], PMARK.p[1] + 0.05, PMARK.p[2]); if (!pm) PMARK.el.style.opacity = 0; else { PMARK.el.style.opacity = 1; PMARK.el.style.transform = 'translate(-50%,-50%) translate(' + pm[0].toFixed(1) + 'px,' + (pm[1] - 30).toFixed(1) + 'px)'; } }
  requestAnimationFrame(tick);
}

/* ---------- 입력 ---------- */
var PT = {}, pinch = null, tapOK = false;
function ptList() { var a = []; for (var k in PT) a.push(PT[k]); return a; }
/* 화면의 한 점에서 고를 칸.
   v0.27: ① 이름표(성 · 부대)를 눌러도 그 주인을 고른다 — 그려진 네모 안이면 그림보다 먼저(보이는 것을 누른다)
          ② 같은 자리를 다시 누르면 거기 겹쳐 있는 다음 것(성 · 부대)으로 넘어간다 — 몰려 있을 때 뒤에 가린 부대를 고를 수 있게 */
var PICK = { x: -99, y: -99, t: 0, seen: {} }, _lv = null;
function pickAt(sx, sy) {
  var g = pickGround(sx, sy), gh = g ? worldToHex(g[0], g[1]) : null, su = selUnit();
  if (gh && su) { var gk = K(gh[0], gh[1]); if ((UI.rc && UI.rc.stop[gk]) || (UI.atk || []).some(function (t) { return K(t.c, t.r) === gk; })) return gh; }
  if (gh && typeof MODAL !== 'undefined' && MODAL && MODAL.pick && MODAL.pick.has(gh[0], gh[1])) return gh;      // v0.20: 고르는 칸은 성의 그림에 가려 있어도 그 칸으로 집는다
  if (gh && SPOT.on && SPOT.v) { var gp = plotAt(gh[0], gh[1]); if (gp && gp.base === SPOT.v.b) return gh; }      // 건설 자리를 보는 중(v0.10.1): 그 거점의 부지는 성의 그림에 가려 있어도 부지로 집는다
  var cands = [];
  function put(c, r, d) { var k = K(c, r); for (var q = 0; q < cands.length; q++) if (cands[q].k === k) { if (d < cands[q].d) cands[q].d = d; return; } cands.push({ k: k, c: c, r: r, d: d }); }
  function test(c, r, sp, pri) {
    var p = hexPos(c, r), s = w2s(p[0], p[1], p[2]); if (!s) return;
    var ppu = pxPerUnit(s[2]), ud = sp.userData, hw = ud.w * ppu * 0.40, top = s[1] - ud.top * ppu * 0.86, bot = s[1] + ud.h * ud.ay * ppu * 0.8;
    if (sx < s[0] - hw || sx > s[0] + hw || sy < top || sy > bot) return;
    put(c, r, Math.abs(sx - s[0]) + Math.abs(sy - (top + bot) / 2) - pri * 40);
  }
  function lab(c, r, L, pri) {                                  // 이름표의 네모(화면에 그려진 그대로, 가장자리 3점은 뺀다)
    if (!L || !L.sp.visible || L.w < 12) return;
    if (!_lv) _lv = new THREE.Vector3();
    L.sp.getWorldPosition(_lv); var s = w2s(_lv.x, _lv.y, _lv.z); if (!s) return;
    var w = L.sp.scale.x * CH / K3, h = L.sp.scale.y * CH / K3, x0 = s[0] - w * L.sp.center.x, y1 = s[1] + h * L.sp.center.y;
    if (sx < x0 + 3 || sx > x0 + w - 3 || sy > y1 - 3 || sy < y1 - h + 3) return;
    put(c, r, (Math.abs(sx - (x0 + w / 2)) + Math.abs(sy - (y1 - h / 2))) * 0.5 - pri * 40 - 30);
  }
  var i, id, o, u;
  for (id in R3.units) { o = R3.units[id]; u = UMAP[id]; if (u && o.g.visible) { test(u.c, u.r, o.sp, 1); lab(u.c, u.r, o.lab, 1); } }
  for (i = 0; i < G.bases.length; i++) if (R3.bases[i]) { test(G.bases[i].c, G.bases[i].r, R3.bases[i].sp, 0.5); lab(G.bases[i].c, G.bases[i].r, R3.bases[i].lab, 0.5); }
  if (!cands.length) { PICK.x = -99; return gh; }
  cands.sort(function (p1, p2) { return p1.d - p2.d; });
  var nowT = performance.now(), again = cands.length > 1 && Math.hypot(sx - PICK.x, sy - PICK.y) < 18 && nowT - PICK.t < 6000, pick = cands[0];
  if (!again) PICK.seen = {};
  else { for (i = 0; i < cands.length; i++) if (!PICK.seen[cands[i].k]) break; if (i >= cands.length) { PICK.seen = {}; i = 0; } pick = cands[i]; }
  PICK.seen[pick.k] = 1; PICK.x = sx; PICK.y = sy; PICK.t = nowT;
  return [pick.c, pick.r];
}
/* 그 점의 둘레(2칸)에 있는 부대 · 거점 — 길게 눌렀을 때 목록으로 보여 줄 것 */
function pickNear(sx, sy) {
  var g = pickGround(sx, sy), gh = g ? worldToHex(g[0], g[1]) : null, out = { units: [], bases: [], c: -1, r: -1 }, i;
  if (!gh || !G) return out;
  out.c = gh[0]; out.r = gh[1];
  for (i = 0; i < G.units.length; i++) { var u = G.units[i], o = R3.units[u.id]; if (o && o.g.visible && hdist(u.c, u.r, gh[0], gh[1]) <= 2) out.units.push(u); }
  for (i = 0; i < G.bases.length; i++) if (hdist(G.bases[i].c, G.bases[i].r, gh[0], gh[1]) <= 2) out.bases.push(G.bases[i]);
  out.units.sort(function (p1, p2) { return hdist(p1.c, p1.r, gh[0], gh[1]) - hdist(p2.c, p2.r, gh[0], gh[1]) || p2.troops - p1.troops; });
  return out;
}
var holdT = 0;
function initInput() {
  if (typeof ResizeObserver === 'function') { var ro = new ResizeObserver(settleSoon); ['sheet', 'bar', 'play', 'hud'].forEach(function (id) { if ($(id)) ro.observe($(id)); }); }
  cv.addEventListener('pointerdown', function (e) {
    audioInit(); bgmKick();
    try { cv.setPointerCapture(e.pointerId); } catch (er) { /* */ }
    PT[e.pointerId] = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now(), moved: false };
    var a = ptList();
    clearTimeout(holdT);                                         // v0.27: 길게 누르면(0.55초) 그 둘레의 부대 · 거점 목록
    if (a.length === 1) { var hid = e.pointerId; holdT = setTimeout(function () {
      var hp = PT[hid]; if (!hp || hp.moved || ptList().length !== 1 || !R3 || !R3.ready || !G || UI.play || UI.busy || typeof onHold !== 'function') return;
      var hr = cv.getBoundingClientRect(); if (onHold(hp.x - hr.left, hp.y - hr.top)) { hp.moved = true; hp.held = true; }
    }, 550); }
    if (a.length === 2) { pinch = { d: Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) || 1, z: cam.z }; a[0].moved = a[1].moved = true; }
  });
  cv.addEventListener('pointermove', function (e) {
    var p = PT[e.pointerId]; if (!p || !R3) return;
    var rect = cv.getBoundingClientRect(), ox = p.x - rect.left, oy = p.y - rect.top, nx = e.clientX - rect.left, ny = e.clientY - rect.top;
    p.x = e.clientX; p.y = e.clientY;
    var a = ptList();
    if (a.length >= 2 && pinch) {
      var d = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) || 1, mx = (a[0].x + a[1].x) / 2 - rect.left, my = (a[0].y + a[1].y) / 2 - rect.top, ty = groundY(cam.x, cam.y);
      var before = planeHit(mx, my, ty);
      cam.z = clamp(pinch.z * d / pinch.d, Z_MIN, Z_MAX); applyCam();
      var after = planeHit(mx, my, ty);
      if (before && after) { cam.x += before[0] - after[0]; cam.y += before[1] - after[1]; }
      clampCam(); return;
    }
    if (!p.moved && Math.hypot(e.clientX - p.sx, e.clientY - p.sy) > 8) p.moved = true;
    if (p.moved) {
      var ty2 = groundY(cam.x, cam.y), h0 = planeHit(ox, oy, ty2), h1 = planeHit(nx, ny, ty2);
      if (h0 && h1) { cam.x += h0[0] - h1[0]; cam.y += h0[1] - h1[1]; clampCam(); }
    }
  });
  function up(e) {
    var p = PT[e.pointerId]; if (!p) return;
    delete PT[e.pointerId];
    if (ptList().length < 2) pinch = null;
    tapOK = (e.type === 'pointerup' && !p.moved && performance.now() - p.t < 700 && ptList().length === 0);
  }
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('click', function (e) {             // 탭은 click 에서(유령 클릭이 새 창을 누르지 않게)
    bgmKick();
    if (!tapOK || !R3 || !R3.ready || !G) return;
    tapOK = false;
    if (UI.play) { playNudge(); return; }                 // 재생 중에는 화면을 누르면 다음 장면으로
    var rect = cv.getBoundingClientRect(), h = pickAt(e.clientX - rect.left, e.clientY - rect.top);
    if (h) onTap(h[0], h[1]);
  });
  cv.addEventListener('wheel', function (e) {
    e.preventDefault(); if (!R3) return;
    var rect = cv.getBoundingClientRect(), mx = e.clientX - rect.left, my = e.clientY - rect.top, ty = groundY(cam.x, cam.y), before = planeHit(mx, my, ty);
    cam.z = clamp(cam.z * (e.deltaY < 0 ? 1.15 : 1 / 1.15), Z_MIN, Z_MAX); applyCam();
    var after = planeHit(mx, my, ty);
    if (before && after) { cam.x += before[0] - after[0]; cam.y += before[1] - after[1]; }
    clampCam();
  }, { passive: false });
  var mini = $('mini'), md = false;
  mini.addEventListener('pointerdown', function (e) { md = true; try { mini.setPointerCapture(e.pointerId); } catch (er) { /* */ } miniGo(e); });
  mini.addEventListener('pointermove', function (e) { if (md) miniGo(e); });
  mini.addEventListener('pointerup', function () { md = false; }); mini.addEventListener('pointercancel', function () { md = false; });
  window.addEventListener('resize', resize);
}

/* ---------- 소리 ----------
   효과음은 녹음된 소리다(src/sfxdata.js 의 SFX_DATA — 짧은 mp3 를 base64 로 담은 것). 처음 누를 때 풀어 둔다.
   아직 풀리지 않았거나 풀지 못한 소리만 예전의 만든 소리(잡음 + 사인파)로 대신한다. */
var AC = null, NOISE = null;
var SND = { buf: {}, off: {}, last: {}, bus: null, loaded: false, mv: null };
/* 장면 → 낼 소리들 [표본, 크기, 음높이 흔들림, 늦춤(초)]. gap = 같은 장면 소리를 다시 낼 수 있는 가장 짧은 간격(ms). syn = 표본이 없을 때 대신할 만든 소리 */
var CUES = {
  ui:       { s: [['tick', 0.5, 0.06]], gap: 50, syn: 'ui' },
  page:     { s: [['page', 0.55, 0.05]], gap: 150, syn: 'ui' },
  step:     { s: [['stomp', 0.5, 0.08]], gap: 60, syn: 'step' },
  hit:      { s: [['slash', 0.8, 0.06]], gap: 70, syn: 'hit' },
  counter:  { s: [['slash', 0.5, 0.05]], gap: 70, syn: 'hit' },
  arrowhit: { s: [['arrowhit2', 0.8, 0.06]], gap: 90, syn: 'hit' },                              // 화살 여러 대가 방패 · 갑옷 · 땅에 박힌다 + 짧은 신음(v0.35 — 0.12 ~ 0.34: 나무를 두드리는 thock)
  arrowbig: { s: [['arrowland2', 0.9, 0.05]], gap: 140, syn: 'big' },                            // 쏘는 전법 · 크게 맞음: 살 무리가 쏟아져 박힌다(v0.35)
  arrowgreat: { s: [['arrowland2', 1.0, 0.04], ['arrowhit2', 0.5, 0.04, 0.18], ['gong', 0.3, 0, 0.1]], gap: 200, syn: 'big' },
  arrowfail: { s: [['thock', 0.32, 0.14], ['thock', 0.24, 0.14, 0.11]], gap: 120, syn: 'fail' },      // 빗나간 살 몇 대(땅에 박히는 소리 — 작게)
  trebfire: { s: [['trebfire', 1.0, 0.05]], gap: 200, syn: 'step' },                              // v0.35(37): 벽력거를 쏜다
  stonehit: { s: [['stonehit', 1.0, 0.04]], gap: 200, syn: 'big' },                               // 큰 돌이 부대 곁에 떨어진다
  stonewall: { s: [['stonewall', 0.95, 0.04]], gap: 200, syn: 'big' },                            // 큰 돌이 성벽 · 망루에 맞는다
  siege:    { s: [['crush', 0.6, 0.05], ['thud', 0.7, 0.05, 0.03]], gap: 120, syn: 'hit' },
  big:      { s: [['crush', 0.95, 0.04], ['clang', 0.55, 0.05, 0.03]], gap: 120, syn: 'big' },
  great:    { s: [['crush', 1.0, 0.03], ['clang', 0.75, 0.04, 0.02], ['gong', 0.3, 0, 0.06]], gap: 200, syn: 'big' },
  fail:     { s: [['clang', 0.5, 0.05], ['thud', 0.55, 0.05, 0.03]], gap: 120, syn: 'fail' },
  miss:     { s: [['thud', 0.6, 0.05]], gap: 120, syn: 'fail' },
  fire:     { s: [['fire', 0.8, 0.04]], gap: 300, syn: 'fire' },
  douse:    { s: [['douse', 0.8, 0.03]], gap: 300, syn: 'fire' },
  wind:     { s: [['wind', 0.7, 0.04]], gap: 300, syn: 'fail' },
  drum:     { s: [['drum', 0.85, 0.03]], gap: 150, syn: 'drum' },
  drums:    { s: [['drums', 0.9, 0.02]], gap: 400, syn: 'drum' },
  horn:     { s: [['horn', 0.7, 0.01]], gap: 800, syn: 'drum' },
  deploy:   { s: [['drums', 0.85, 0.02], ['horn', 0.42, 0.01, 0.9]], gap: 600, syn: 'drum' },      // v0.18: 북 "둥 — 둥 — 둥둥둥"의 마지막 센 박에 뿔나팔
  gong:     { s: [['gong', 0.8, 0.01]], gap: 500, syn: 'drum' },
  fall:     { s: [['fall', 0.95, 0]], gap: 3500, syn: 'fall' },          // 함락 장면이 곧바로 한 번 더 불러도 겹치지 않게
  cheerlate: { s: [['cheer', 0.6, 0.02, 1.0]], gap: 3500, syn: '' },
  cheer:    { s: [['cheer', 0.7, 0.02]], gap: 800, syn: 'drum' },
  rout:     { s: [['rout', 0.7, 0.03]], gap: 500, syn: 'big' },
  coin:     { s: [['coin', 0.7, 0.03]], gap: 200, syn: 'ui' },
  hammer:   { s: [['hammer', 0.8, 0.03]], gap: 300, syn: 'drum' },
  patrol:   { s: [['patrol', 0.85, 0]], gap: 700, syn: 'ui' },                                   // v0.25: 순찰 — 순라군의 발걸음 셋(음높이를 흔들지 않는다). 0.22.1 의 딱따기(셈으로 만든 맑은 두 음)는 "땡 — 똥"처럼 들려서 뺐다
  duel:     { s: [['duel', 0.95, 0.02]], gap: 800, syn: 'big' },
  shout:    { s: [['shout', 0.6, 0.05], ['shout', 0.2, 0.05, 0.32]], gap: 250, syn: '' },      // v0.27: 한 박 늦게 작은 메아리 — 함성이 뚝 끊기지 않고 잦아든다
  bow:      { s: [['bow', 0.8, 0.08]], gap: 60, syn: 'ui' },                                       // v0.12: 새로 만든 소리(시위 울림 + 바람 가르는 소리)
  arrows:   { s: [['arrows', 0.8, 0.04]], gap: 200, syn: 'step' },
  charge:   { s: [['cavalry', 0.85, 0.03]], gap: 500, syn: 'step' }
};
function acMake() {
  if (AC) return AC;
  try {
    AC = new (window.AudioContext || window.webkitAudioContext)();
    var n = AC.sampleRate, b = AC.createBuffer(1, n, AC.sampleRate), d = b.getChannelData(0);
    for (var i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    NOISE = b;
  } catch (e) { AC = null; }
  return AC;
}
function audioInit() { if (!UI.sound || !acMake()) return; sndLoad(); }
function sndBus() {                                           // 여러 소리가 겹쳐도 찢어지지 않게 한데 모아 누른다
  if (!SND.bus) {
    var g = AC.createGain(); g.gain.value = 0.9;
    try {
      var c = AC.createDynamicsCompressor();
      c.threshold.value = -10; c.knee.value = 8; c.ratio.value = 6; c.attack.value = 0.003; c.release.value = 0.2;
      g.connect(c); c.connect(AC.destination);
    } catch (e) { g.connect(AC.destination); }
    SND.bus = g;
  }
  return SND.bus;
}
function sndLoad() {
  if (SND.loaded || typeof SFX_DATA === 'undefined' || !AC) return;
  SND.loaded = true;
  Object.keys(SFX_DATA).forEach(function (k) {
    try {
      var bin = atob(SFX_DATA[k]), u8 = new Uint8Array(bin.length), i;
      for (i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
      var ok = function (b) {
        // mp3 를 풀면 앞에 짧은 무음이 붙는다 → 소리가 시작되는 곳부터 틀어 누른 순간과 맞춘다(최대 60ms)
        var d = b.getChannelData(0), lim = Math.min(d.length, Math.floor(b.sampleRate * 0.06)), j = 0;
        while (j < lim && Math.abs(d[j]) < 0.02) j++;
        SND.off[k] = j >= lim ? 0 : Math.max(0, j / b.sampleRate - 0.002);
        SND.buf[k] = b;
      }, bad = function () { /* 이 소리는 만든 소리로 대신한다 */ };
      var pr = AC.decodeAudioData(u8.buffer, ok, bad);
      if (pr && pr.catch) pr.catch(bad);
    } catch (e) { /* */ }
  });
}
/* v0.27(38) 소리의 끝: 녹음이 끝나기 직전까지 크게 울리다 뚝 끊기는 소리들 — 끝의 이만큼(초)을 서서히 줄인다.
   잰 것(끝 0.2초 앞의 크기, 가장 큰 소리 대비): 함성 −24dB · 말발굽 −27dB · 수레 −30dB · 망치 −29dB … 끝 0.06초에만 급히 줄어든다(tools 로 잰 값은 CHANGELOG) */
var SND_FADE = { shout: 0.55, cavalry: 0.45, cheer: 0.6, duel: 0.45, fall: 0.6, rout: 0.4, drums: 0.3, horn: 0.4, douse: 0.3, coin: 0.25, hammer: 0.2, patrol: 0.2, fire: 0.35, wind: 0.35, crush: 0.25, stomp: 0.07, tick: 0.04 };
function sndPlay(name, vol, jit, delay) {
  var b = SND.buf[name]; if (!b) return null;
  var s = AC.createBufferSource(); s.buffer = b;
  if (jit) s.playbackRate.value = 1 + (Math.random() * 2 - 1) * jit;
  var g = AC.createGain(), t0 = AC.currentTime + (delay || 0), off = SND.off[name] || 0, fd = SND_FADE[name] || 0, len = (b.duration - off) / s.playbackRate.value;
  g.gain.value = vol;
  if (fd && len > fd * 1.3) { g.gain.setValueAtTime(vol, t0); g.gain.setValueAtTime(vol, t0 + len - fd); g.gain.linearRampToValueAtTime(0.0001, t0 + len); }
  s.connect(g); g.connect(sndBus());
  s.start(t0, off);
  return { s: s, g: g };
}
function nz(t, dur, type, freq, q, vol) {
  var s = AC.createBufferSource(); s.buffer = NOISE; s.loop = true;
  var f = AC.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q;
  var g = AC.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
  s.connect(f); f.connect(g); g.connect(AC.destination); s.start(t, Math.random() * 0.5); s.stop(t + dur + 0.02);
}
function thump(t, f0, f1, dur, vol) {
  var o = AC.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur);
  var g = AC.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
  o.connect(g); g.connect(AC.destination); o.start(t); o.stop(t + dur + 0.02);
}
/* v0.21 뜯는 현 한 음(성공 · 실패의 가벼운 소리): 빠르게 서고 길게 스러지는 음 + 옅은 배음 */
function pluckFx(t, freq, dur, vol) {                      // v0.29: 음악 쪽의 pluck(t, hz, vol, pan)와 이름이 겹쳐 있었다
  var out = (typeof sndBus === 'function') ? sndBus() : AC.destination;
  [[1, 1, 'triangle'], [2, 0.28, 'sine'], [3, 0.10, 'sine']].forEach(function (h) {
    var o = AC.createOscillator(); o.type = h[2]; o.frequency.setValueAtTime(freq * h[0], t);
    var g = AC.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol * h[1], t + 0.008); g.gain.exponentialRampToValueAtTime(0.0008, t + dur / h[0]);
    o.connect(g); g.connect(out); o.start(t); o.stop(t + dur / h[0] + 0.03);
  });
}
function sfxSyn(kind) {                                       // 만든 소리(대신 쓰는 것)
  var t = AC.currentTime;
  if (kind === 'step') nz(t, 0.06, 'lowpass', 420, 0.7, 0.10);
  else if (kind === 'ui') nz(t, 0.035, 'bandpass', 1900, 1.2, 0.06);
  else if (kind === 'hit') { nz(t, 0.16, 'bandpass', 1100, 0.9, 0.34); nz(t + 0.03, 0.22, 'lowpass', 300, 0.7, 0.3); thump(t, 120, 48, 0.18, 0.5); }
  else if (kind === 'big') { nz(t, 0.3, 'bandpass', 800, 0.7, 0.45); thump(t, 110, 38, 0.4, 0.8); nz(t + 0.08, 0.5, 'lowpass', 220, 0.6, 0.4); }
  else if (kind === 'fire') { nz(t, 0.7, 'bandpass', 2600, 0.6, 0.16); nz(t, 0.9, 'lowpass', 500, 0.5, 0.18); }
  else if (kind === 'drum') { thump(t, 95, 42, 0.5, 0.8); nz(t, 0.12, 'lowpass', 260, 0.7, 0.25); }
  else if (kind === 'fall') { thump(t, 95, 40, 0.5, 0.8); thump(t + 0.28, 95, 40, 0.6, 0.8); nz(t, 0.9, 'lowpass', 350, 0.6, 0.3); }
  else if (kind === 'fail') nz(t, 0.2, 'lowpass', 240, 0.8, 0.2);
  else if (kind === 'good') { pluckFx(t, 783.99, 0.55, 0.16); pluckFx(t + 0.12, 1174.66, 0.85, 0.18); }                     // 솔 → 레: 맑게 올라간다
  else if (kind === 'bad') { pluckFx(t, 293.66, 0.42, 0.17); pluckFx(t + 0.15, 220.0, 0.70, 0.17); nz(t, 0.09, 'lowpass', 280, 0.7, 0.07); }   // 레 → 라: 낮게 내려간다
}
function sfx(kind) {
  if (!AC || !UI.sound) return;
  try {
    if (AC.state === 'suspended') AC.resume();
    var q = CUES[kind];
    if (!q) { sfxSyn(kind); return; }
    var now = performance.now();
    if (now - (SND.last[kind] || 0) < q.gap) return;
    SND.last[kind] = now;
    var n = 0;
    for (var i = 0; i < q.s.length; i++) if (sndPlay(q.s[i][0], q.s[i][1], q.s[i][2], q.s[i][3])) n++;
    if (!n && q.syn) sfxSyn(q.syn);
  } catch (e) { /* 소리는 없어도 된다 */ }
}
/* 부대가 움직이는 동안의 소리: 보병은 발소리, 기병은 말발굽, 충차·수송대는 수레. ms 뒤에 잦아든다 */
function sfxMoveStop(quick) {
  var m = SND.mv; SND.mv = null;
  if (!m || !AC) return;
  try { var t = AC.currentTime, fd = quick ? 0.12 : 0.3; m.g.gain.cancelScheduledValues(t); m.g.gain.setValueAtTime(Math.max(0.0001, m.g.gain.value), t); m.g.gain.exponentialRampToValueAtTime(0.0001, t + fd); m.s.stop(t + fd + 0.05); } catch (e) { /* */ }      // v0.27: 끊을 때도 조금 더 길게 잦아든다(0.05 · 0.14초 → 0.12 · 0.3초)
}
function sfxMove(type, ms) {
  if (!AC || !UI.sound) return;
  try {
    if (AC.state === 'suspended') AC.resume();
    sfxMoveStop(true);
    var name = type === 'cav' ? 'gallop' : (type === 'ram' || type === 'trans' ? 'cart' : 'march'), b = SND.buf[name];
    if (!b) { sfxSyn('step'); return; }
    /* v0.27(38): 한두 칸만 가도 소리가 '틱' 하고 끊기지 않게 — 적어도 0.9초는 울리고, 끝은 0.5초에 걸쳐 잦아든다.
       0.26 까지: 이동 시간(한 칸 0.27초)만큼만 나고 끝 0.22초에 꺼져서, 한 칸 이동은 0.1초 남짓만 제 크기로 들렸다 */
    var s = AC.createBufferSource(), g = AC.createGain(), t = AC.currentTime, dur = Math.max(0.9, ms / 1000), off = SND.off[name] || 0, vol = name === 'cart' ? 0.55 : 0.5;
    s.buffer = b; s.playbackRate.value = 1 + (Math.random() * 2 - 1) * 0.04;
    if (dur > b.duration - off - 0.3) { s.loop = true; s.loopStart = off + 0.05; s.loopEnd = Math.max(off + 0.4, b.duration - 0.45); }   // 길게 가면 가운데 토막을 되풀이
    g.gain.setValueAtTime(vol, t); g.gain.setValueAtTime(vol, t + Math.max(0.05, dur - 0.2)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur + 0.3);
    s.connect(g); g.connect(sndBus()); s.start(t, off); s.stop(t + dur + 0.35);
    var m = { s: s, g: g }; SND.mv = m;
    s.onended = function () { if (SND.mv === m) SND.mv = null; };
  } catch (e) { /* */ }
}

/* ---------- 배경 음악 ----------
   1) 같이 놓인 bgm/<곡>.mp3 를 튼다. 장면(제목·평시·긴장·전투·승리·패배)마다 곡이 정해져 있고, 여러 곡이면 차례로 돌아간다.
   2) 파일이 없거나 틀 수 없으면 코드로 만든 음악을 튼다: 뜯는 현(Karplus–Strong), 피리, 북, 낮게 깔리는 현. 오음 음계. */
var BGM_TRACKS = { title: ['title'], field: ['field1', 'field2', 'field3', 'field4', 'field5'], tense: ['tense', 'tense2'], battle: ['battle1', 'battle2', 'battle3', 'battle4'],
  duel: ['duel'], siege: ['siege'], victory: ['victory'], defeat: ['defeat'] };      // v0.33(10): 평시 +3 · 긴장 +1 · 전투 +2 · 일기토 · 공성
/* v0.41(88) 평시 음악은 주마다: 그 주의 곡 → 두루 쓰는 곡 → 그 주의 곡 → 두루 쓰는 곡. 이름 = 'field@' + 주 */
var BGM_Z = { si: ['field4', 'field3'], yu: ['field1', 'field5'], yan: ['field2', 'field5'], ji: ['field3', 'field1'], you: ['field4', 'field2'], bing: ['field2', 'field4'], qing: ['field5', 'field1'], xu: ['field2', 'field3'],
  liang: ['field5', 'field4'], yi: ['field4', 'field1'], nan: ['field5', 'field2'], jing: ['field3', 'field2'], yang: ['field1', 'field5'] };
for (var _bz in BGM_Z) BGM_TRACKS['field@' + _bz] = ['z_' + _bz, BGM_Z[_bz][0], 'z_' + _bz, BGM_Z[_bz][1]];
var BGM = { el: null, name: '', want: '', vol: 0.5, dead: {}, fails: {}, tok: 0, mode: '', idx: {}, file: '', duck: 1, dk: 0, fell: '', probe: null, rt: 0 };
/* v0.34(20): 받지 못한 곡 — dead[곡] = 못 받은 때(ms) · fails[곡] = 잇달아 못 받은 횟수. BGM_RETRY 가 지나면 다시 받아 본다(전에는 그 판 내내 버렸다).
   거듭 못 받으면 틈을 두 배씩 늘린다(40초 → 80초 … 가장 길게 약 11분) — 곡 파일이 아예 없는 판(파일 하나로 여는 판)에서 쉬지 않고 묻지 않게.
   BGM_FALL: 그 장면의 곡을 하나도 못 틀 때 먼저 대신 트는 장면의 곡(그것도 없으면 코드로 내는 대신 음악) */
var BGM_RETRY = 40000, BGM_FALL = { siege: 'battle', duel: 'battle', tense: 'field' };
for (_bz in BGM_Z) BGM_FALL['field@' + _bz] = 'field';
function bgmGap(f) { return BGM_RETRY * Math.min(16, Math.pow(2, Math.max(0, (BGM.fails[f] || 1) - 1))); }
function bgmDead(f) { var t = BGM.dead[f]; return !!t && Date.now() - t < bgmGap(f); }
function bgmFail(f) { BGM.dead[f] = Date.now(); BGM.fails[f] = (BGM.fails[f] || 0) + 1; }
function bgmLive(name) { return (BGM_TRACKS[name] || [name]).filter(function (f) { return !bgmDead(f); }); }
/* 대신 음악으로 버티는 동안: 틈이 지나면 곡을 소리 없이 받아 보고, 받아지면 그 곡으로 바꾼다(받아 보는 동안 대신 음악은 끊지 않는다) */
function bgmProbe(name) {
  if (BGM.probe || typeof Audio === 'undefined') return;
  var fs = bgmLive(name); if (!fs.length) return;
  var f = fs[0], p = new Audio(), tok = BGM.tok, to = 0;
  var done = function (ok) {
    if (BGM.probe !== p) return;
    BGM.probe = null; clearTimeout(to); p.oncanplay = null; p.onerror = null;
    try { p.removeAttribute('src'); p.load(); } catch (e) { /* */ }
    if (tok !== BGM.tok || BGM.name !== name || BGM.mode !== 'syn') return;
    if (ok) { BGM.fails[f] = 0; BGM.name = ''; playBgm(name); } else { bgmFail(f); bgmRetryLater(name, tok); }
  };
  BGM.probe = p; p.preload = 'auto'; p.muted = true;
  p.oncanplay = function () { done(true); }; p.onerror = function () { done(false); };
  to = setTimeout(function () { done(false); }, 12000);
  p.src = 'bgm/' + f + '.mp3';
}
function bgmRetryLater(name, tok) {
  clearTimeout(BGM.rt);
  var f0 = (BGM_TRACKS[name] || [name])[0];
  BGM.rt = setTimeout(function () { if (tok === BGM.tok && BGM.name === name && BGM.mode === 'syn' && UI.music) bgmProbe(name); }, bgmGap(f0) + 800);
}      // duck = 영상의 소리에 자리를 내주는 몫(0 ~ 1)
var SYN = { g: null, timer: 0, t: 0, step: 0, style: null, name: '', bufs: {}, pad: null, last: 5, hold: 0 };
var SCALE_MAJ = [0, 2, 4, 7, 9], SCALE_MIN = [0, 3, 5, 7, 10];
var SYN_STYLE = {
  title:   { bpm: 56,  base: 293.66, pad: 73.42, sc: SCALE_MAJ, gain: 2.8 },
  field:   { bpm: 66,  base: 329.63, pad: 82.41, sc: SCALE_MAJ, gain: 3.0 },
  battle:  { bpm: 112, base: 293.66, pad: 73.42, sc: SCALE_MIN, gain: 1.5 },
  victory: { bpm: 80,  base: 392.00, pad: 98.00, sc: SCALE_MAJ, gain: 2.6 },
  defeat:  { bpm: 46,  base: 261.63, pad: 65.41, sc: SCALE_MIN, gain: 3.0 }
};
function synBus(ctx) {                      // 음악 버스: 음량 → 컴프레서 → 출력
  var g = ctx.createGain(), c = ctx.createDynamicsCompressor();
  c.threshold.value = -15; c.knee.value = 8; c.ratio.value = 4; c.attack.value = 0.008; c.release.value = 0.25;
  g.connect(c); c.connect(ctx.destination);
  return g;
}
function noteHz(st, deg) { var o = Math.floor(deg / 5), d = ((deg % 5) + 5) % 5; return st.base * Math.pow(2, o + st.sc[d] / 12); }
function ksBuf(hz) {
  var key = Math.round(hz * 4); if (SYN.bufs[key]) return SYN.bufs[key];
  var sr = AC.sampleRate, n = Math.floor(sr * 2.4), b = AC.createBuffer(1, n, sr), d = b.getChannelData(0), N = Math.max(2, Math.round(sr / hz)), ring = new Float32Array(N), i, k = 0, lp = 0;
  var damp = hz > 600 ? 0.9925 : (hz > 250 ? 0.995 : 0.9968);
  for (i = 0; i < N; i++) { lp += ((Math.random() * 2 - 1) - lp) * 0.5; ring[i] = lp; }           // 둥글린 초기 잡음 → 부드러운 음색
  for (i = 0; i < n; i++) { var j = k + 1 === N ? 0 : k + 1, y = ring[k]; d[i] = y; ring[k] = (y + ring[j]) * 0.5 * damp; k = j; }
  for (i = 0; i < 3000 && i < n; i++) d[n - 1 - i] *= i / 3000;
  return (SYN.bufs[key] = b);
}
function synOut(node, pan) {
  if (pan && AC.createStereoPanner) { var p = AC.createStereoPanner(); p.pan.value = pan; node.connect(p); p.connect(SYN.g); } else node.connect(SYN.g);
}
function pluck(t, hz, vol, pan) {
  var s = AC.createBufferSource(); s.buffer = ksBuf(hz);
  var g = AC.createGain(); g.gain.value = vol; s.connect(g); synOut(g, pan); s.start(t);
}
function flute(t, hz, dur, vol) {
  var o = AC.createOscillator(); o.type = 'triangle'; o.frequency.setValueAtTime(hz, t);
  var l = AC.createOscillator(); l.frequency.value = 5.1;
  var lg = AC.createGain(); lg.gain.setValueAtTime(0, t); lg.gain.linearRampToValueAtTime(hz * 0.007, t + dur * 0.6); l.connect(lg); lg.connect(o.frequency);
  var f = AC.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = hz * 2.4;
  var g = AC.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + 0.14); g.gain.setValueAtTime(vol, t + dur * 0.72); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(f); f.connect(g); synOut(g, 0.15); o.start(t); l.start(t); o.stop(t + dur + 0.05); l.stop(t + dur + 0.05);
  var s = AC.createBufferSource(); s.buffer = NOISE; s.loop = true;                               // 숨소리
  var bf = AC.createBiquadFilter(); bf.type = 'bandpass'; bf.frequency.value = hz * 2; bf.Q.value = 2;
  var bg = AC.createGain(); bg.gain.setValueAtTime(0.0001, t); bg.gain.linearRampToValueAtTime(vol * 0.10, t + 0.1); bg.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  s.connect(bf); bf.connect(bg); synOut(bg, 0.15); s.start(t); s.stop(t + dur + 0.05);
}
function drum(t, vol, low) {
  var o = AC.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(low ? 88 : 135, t); o.frequency.exponentialRampToValueAtTime(low ? 38 : 62, t + 0.26);
  var g = AC.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + (low ? 0.55 : 0.28));
  o.connect(g); g.connect(SYN.g); o.start(t); o.stop(t + 0.62);
  var s = AC.createBufferSource(); s.buffer = NOISE; var f = AC.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = low ? 320 : 1100;
  var g2 = AC.createGain(); g2.gain.setValueAtTime(vol * 0.45, t); g2.gain.exponentialRampToValueAtTime(0.001, t + 0.11);
  s.connect(f); f.connect(g2); g2.connect(SYN.g); s.start(t, Math.random() * 0.5); s.stop(t + 0.14);
}
function padOn(hz, level) {
  var out = AC.createGain(); out.gain.value = 0.0001;
  var f = AC.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 380; f.Q.value = 0.4;
  var os = [hz, hz * 1.004, hz * 1.5, hz * 2.006].map(function (h, i) { var o = AC.createOscillator(); o.type = 'sawtooth'; o.frequency.value = h; var g = AC.createGain(); g.gain.value = i < 2 ? 0.5 : 0.2; o.connect(g); g.connect(f); o.start(); return o; });
  f.connect(out); out.connect(SYN.g); out.gain.exponentialRampToValueAtTime(level, AC.currentTime + 3.5);
  return { out: out, os: os };
}
function padOff(p) {
  var t = AC.currentTime;
  try { p.out.gain.cancelScheduledValues(t); p.out.gain.setValueAtTime(Math.max(0.0001, p.out.gain.value), t); p.out.gain.exponentialRampToValueAtTime(0.0001, t + 1.2); p.os.forEach(function (o) { o.stop(t + 1.3); }); } catch (e) { /* */ }
}
function rint(n) { return Math.floor(Math.random() * n); }
function walk(lo, hi) { SYN.last = clamp(SYN.last + [-2, -1, -1, 0, 1, 1, 2][rint(7)], lo, hi); return SYN.last; }
function synStep(name, s, t, st) {
  var b16 = s % 16, b32 = s % 32;
  if (name === 'battle') {
    var pat = [1, 0, 2, 2, 1, 0, 2, 1][s % 8];
    if (pat === 1) drum(t, 0.62, true); else if (pat === 2) drum(t, 0.26, false);
    if (s % 8 === 0) pluck(t, noteHz(st, -5) / 2, 0.20, -0.2); else if (s % 8 === 4) pluck(t, noteHz(st, -3) / 2, 0.15, -0.2);      // v0.34(20): 낮은 현은 마디의 첫머리와 가운데에만(걸음마다 '댕댕댕댕' 울리던 것)
    if (b32 === 30 || b32 === 31) { pluck(t, noteHz(st, 5 + (b32 - 30) * 2), 0.20, 0.3); pluck(t + 60 / st.bpm / 4, noteHz(st, 6 + (b32 - 30) * 2), 0.18, 0.3); }
    else if (Math.random() < (s % 2 ? 0.22 : 0.42)) pluck(t, noteHz(st, walk(2, 11)), 0.24, 0.25);
    if (b32 === 0) flute(t, noteHz(st, [5, 7, 4, 8][Math.floor(s / 32) % 4]), 60 / st.bpm * 6, 0.07);
    return;
  }
  if (name === 'title' || name === 'defeat') {
    if (b16 === 0) pluck(t, noteHz(st, -5) / 2, 0.30, -0.15);
    if (b16 === 8 && name === 'title') pluck(t, noteHz(st, -2) / 2, 0.22, -0.15);
    if (s >= SYN.hold && s % 2 === 0 && Math.random() < 0.72) { var beats = [2, 3, 3, 4, 6][rint(5)], dg = name === 'defeat' ? walk(-2, 5) : walk(0, 8); flute(t, noteHz(st, dg), 60 / st.bpm * beats * 0.95, 0.085); SYN.hold = s + beats * 2; }
    if (s % 2 === 1 && Math.random() < 0.22) pluck(t, noteHz(st, [0, 2, 4, 5, 7][rint(5)]), 0.14, 0.3);
    if (b32 === 0 && name === 'title') drum(t, 0.22, true);
    return;
  }
  // 평시·승리: 뜯는 현의 가락
  if (name === 'victory' && s < 10) { pluck(t, noteHz(st, s), 0.26, 0.2); if (s === 0) drum(t, 0.5, true); return; }
  if (b16 === 0) pluck(t, noteHz(st, -5) / 2, 0.30, -0.2);
  else if (b16 === 8) pluck(t, noteHz(st, -2) / 2, 0.24, -0.2);
  else if (b16 === 12 && Math.random() < 0.5) pluck(t, noteHz(st, -3) / 2, 0.18, -0.2);
  if (b32 === 28) { SYN.last = [0, 5, 2][rint(3)]; pluck(t, noteHz(st, SYN.last), 0.26, 0.25); }      // 구절 끝은 으뜸음 쪽으로
  else if (b32 < 28 && Math.random() < (s % 2 ? 0.34 : 0.64)) {
    var d2 = walk(0, 10); pluck(t, noteHz(st, d2), 0.24 - d2 * 0.006, 0.25);
    if (Math.random() < 0.16) pluck(t + 0.02, noteHz(st, d2 - 2), 0.12, 0.35);
  }
  if (b32 === 16 && Math.random() < 0.6) flute(t, noteHz(st, [5, 4, 7, 2][rint(4)]), 60 / st.bpm * 5, 0.05);
  if (b32 === 0) drum(t, 0.16, true);
}
function synTick() {
  if (!AC || !SYN.style || AC.state !== 'running') return;
  var sp = 60 / SYN.style.bpm / 2;
  if (SYN.t < AC.currentTime) SYN.t = AC.currentTime + 0.05;
  while (SYN.t < AC.currentTime + 0.4) { try { synStep(SYN.name, SYN.step, SYN.t, SYN.style); } catch (e) { /* */ } SYN.step++; SYN.t += sp; }
}
function synStart(name) {
  if (!acMake()) return;
  try { if (AC.state === 'suspended') AC.resume(); } catch (e) { /* */ }
  synStop();
  if (!SYN.g) SYN.g = synBus(AC);
  SYN.style = SYN_STYLE[name] || SYN_STYLE.field;
  var t = AC.currentTime; SYN.g.gain.cancelScheduledValues(t); SYN.g.gain.setValueAtTime(0.0001, t + 0.05); SYN.g.gain.exponentialRampToValueAtTime(Math.max(0.0001, BGM.vol * BGM.duck * SYN.style.gain), t + 1.6); SYN.name = name; SYN.step = 0; SYN.hold = 0; SYN.t = t + 0.2; SYN.last = 5;
  SYN.pad = padOn(SYN.style.pad, name === 'battle' ? 0.07 : 0.05);
  SYN.timer = setInterval(synTick, 110);
  BGM.mode = 'syn';
}
function synStop() {
  if (SYN.timer) { clearInterval(SYN.timer); SYN.timer = 0; }
  if (SYN.pad) { padOff(SYN.pad); SYN.pad = null; }
  SYN.style = null;
}
function bgmEl() {
  if (!BGM.el) { BGM.el = new Audio(); BGM.el.preload = 'auto'; }
  return BGM.el;
}
function bgmSet(a, base) { a._b = base; try { a.volume = clamp(base * BGM.duck, 0, 1); } catch (e) { /* */ } }      // v0.33: 곡의 바탕 크기(_b) × 줄임(BGM.duck)
function bgmFade(a, to, ms, end, tok) {
  var from = a._b === undefined ? a.volume : a._b, t0 = performance.now();
  (function step() {
    if (tok !== BGM.tok) return;
    var t = clamp((performance.now() - t0) / ms, 0, 1);
    bgmSet(a, from + (to - from) * t);
    if (t < 1) setTimeout(step, 40); else if (end) end();
  })();
}
/* v0.33: 소리 있는 영상이 도는 동안 음악을 줄인다(k = 0) · 끝나면 되돌린다(k = 1). 곡을 바꾸는 흐름과는 따로 간다 */
function bgmDuck(k, ms) {
  var from = BGM.duck, t0 = performance.now(), id = ++BGM.dk;
  (function step() {
    if (id !== BGM.dk) return;
    var t = clamp((performance.now() - t0) / (ms || 400), 0, 1), a = BGM.el;
    BGM.duck = from + (k - from) * t;
    if (a && a._b !== undefined) bgmSet(a, a._b);
    if (SYN.g && AC && SYN.style) { try { SYN.g.gain.setTargetAtTime(Math.max(0.0001, BGM.vol * BGM.duck * SYN.style.gain), AC.currentTime, 0.05); } catch (e) { /* */ } }
    if (t < 1) setTimeout(step, 40);
  })();
}
function playBgm(name, once) {
  BGM.want = name;
  if (!UI.music) { stopBgm(); return; }
  if (BGM.name === name) { if (BGM.mode === 'syn' && BGM.fell === name) bgmProbe(name); return; }      // v0.34(20): 대신 음악으로 버티던 중이면 곡을 다시 받아 본다
  var a0 = BGM.el, was = BGM.mode === 'file' && a0 && !a0.paused;
  stopBgm(was);                                            // 틀던 곡이 있으면 끊지 않고 잦아들게 한 뒤 바꾼다
  var tok = BGM.tok; BGM.name = name;
  if (was) bgmFade(a0, 0, 320, function () { bgmTrack(name, once, true, tok); }, tok);
  else bgmTrack(name, once, true, tok);
}
/* 장면의 다음 곡을 튼다. 못 트는 곡은 건너뛰고, 다 못 틀면 만든 음악 */
function bgmTrack(name, once, fadeIn, tok) {
  if (tok !== BGM.tok) return;
  var list = bgmLive(name), src = name;
  if (!list.length && BGM_FALL[name]) { src = BGM_FALL[name]; list = bgmLive(src); }      // v0.34(20): 공성 · 일기토의 곡을 못 틀면 받아 둔 전투곡부터
  BGM.fell = '';
  if (!list.length) {                                       // 틀 곡이 하나도 없다 → 코드로 내는 대신 음악. 틈이 지나면 다시 받아 본다
    BGM.fell = name; synStart(SYN_STYLE[name] ? name : (name === 'duel' || name === 'siege' ? 'battle' : 'field')); bgmRetryLater(name, tok); return;
  }
  var i = (BGM.idx[src] || 0) % list.length, file = list[i], a = bgmEl();
  BGM.idx[src] = i + 1; BGM.file = file;
  var next = function () { if (tok === BGM.tok && !bgmDead(file)) { bgmFail(file); bgmTrack(name, once, fadeIn, tok); } };
  a.loop = !once && list.length === 1;
  a.onerror = next;                                         // 파일이 없다 → 다음 곡, 없으면 만든 음악
  a.onended = function () { if (tok === BGM.tok && !once) bgmTrack(name, once, false, tok); };
  a.src = 'bgm/' + file + '.mp3';
  bgmSet(a, fadeIn ? 0 : BGM.vol);
  var p = a.play();
  if (p && p.then) p.then(function () { if (tok === BGM.tok) { BGM.mode = 'file'; BGM.fails[file] = 0; if (fadeIn) bgmFade(a, BGM.vol, 900, null, tok); } })
    .catch(function (e) { if (tok !== BGM.tok) return; if (e && e.name === 'NotAllowedError') { BGM.name = ''; BGM.idx[src] = i; } else if (!e || e.name !== 'AbortError') next(); });
}
function stopBgm(keep) {
  BGM.tok++; BGM.name = ''; BGM.mode = ''; BGM.fell = ''; clearTimeout(BGM.rt);
  var a = BGM.el; if (a) { a.onerror = null; a.onended = null; if (!keep) { try { a.pause(); } catch (e) { /* */ } } }
  if (SYN.g && AC) { var t = AC.currentTime; try { SYN.g.gain.cancelScheduledValues(t); SYN.g.gain.setValueAtTime(Math.max(0.0001, SYN.g.gain.value), t); SYN.g.gain.exponentialRampToValueAtTime(0.0001, t + 0.5); } catch (e) { /* */ } }
  synStop();
}
function bgmKick() { if (UI.music && BGM.want && !BGM.name) playBgm(BGM.want); }   // 첫 조작 뒤에야 소리를 낼 수 있다
document.addEventListener('visibilitychange', function () {
  if (!document.hidden) { try { sceneRefresh(); } catch (e0) { /* */ } }      // v0.22: 돌아왔다 — 코드로 그린 그림을 다시 올린다
  try { if (document.hidden) { if (AC && AC.state === 'running') AC.suspend(); if (BGM.el && BGM.mode === 'file') BGM.el.pause(); } else { if (AC && (UI.sound || UI.music)) AC.resume(); if (BGM.el && BGM.mode === 'file' && UI.music) BGM.el.play(); } } catch (e) { /* */ }
});
