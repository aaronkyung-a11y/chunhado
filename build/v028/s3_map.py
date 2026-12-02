# -*- coding: utf-8 -*-
"""v0.28 지도(src/ui3d.js): 52 · 22④ 붓으로 그린 나무(원뿔을 바꾼다) · 붓으로 친 불꽃 · 마른 붓의 길 · 22⑥ 가까이 볼 때의 조각 8장(WebGL2)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui3d.js')

# ---- 22⑥ 가까이 당겼을 때의 조각: WebGL2 이고 텍스처 자리가 16 이상이면 8장까지(0.27 까지 4장 — 확대 0.8 ~ 1.4 에서 화면 위아래 끝이 흐린 바탕 그대로였다) ----
u.rep("""var HI_Z = 0.8, HI_SLOTS = 4, HI_KEEP = 6;""",
      """var HI_Z = 0.8, HI_SLOTS = 4, HI_KEEP = 6;      // v0.28: 넉넉한 기기(WebGL2 · 텍스처 자리 16 이상 · 기억 장치 4GB 이상)에서는 init3d 가 8장 · 10장 · 확대 0.65 부터로 올린다(hi8)""")
u.rep("""  'uniform sampler2D hiT0; uniform sampler2D hiT1; uniform sampler2D hiT2; uniform sampler2D hiT3; uniform vec4 hiR0; uniform vec4 hiR1; uniform vec4 hiR2; uniform vec4 hiR3; uniform vec4 hiK; uniform vec2 hiF;',""",
      """  'uniform sampler2D hiT0; uniform sampler2D hiT1; uniform sampler2D hiT2; uniform sampler2D hiT3; uniform vec4 hiR0; uniform vec4 hiR1; uniform vec4 hiR2; uniform vec4 hiR3; uniform vec4 hiK; uniform vec2 hiF;',
  '#ifdef HITILE8',                                                                                      // v0.28: 조각 넷 더
  'uniform sampler2D hiT4; uniform sampler2D hiT5; uniform sampler2D hiT6; uniform sampler2D hiT7; uniform vec4 hiR4; uniform vec4 hiR5; uniform vec4 hiR6; uniform vec4 hiR7; uniform vec4 hiK2;',
  '#endif',""")
u.rep("""  '  mg *= 1.0 - 0.7 * hin * max(max(h0.a, h1.a), max(h2.a, h3.a));',""",
      """  '  mg *= 1.0 - 0.7 * hin * max(max(h0.a, h1.a), max(h2.a, h3.a));',
  '#ifdef HITILE8',
  '  vec4 h4 = hiS(hiT4, hiR4, tuv, hiK2.x), h5 = hiS(hiT5, hiR5, tuv, hiK2.y), h6 = hiS(hiT6, hiR6, tuv, hiK2.z), h7 = hiS(hiT7, hiR7, tuv, hiK2.w);',
  '  col = mix(col, h4.rgb, h4.a * hin); col = mix(col, h5.rgb, h5.a * hin); col = mix(col, h6.rgb, h6.a * hin); col = mix(col, h7.rgb, h7.a * hin);',
  '  mg *= 1.0 - 0.7 * hin * max(max(h4.a, h5.a), max(h6.a, h7.a));',
  '#endif',""")
u.rep("""      hiT0: { value: blank }, hiT1: { value: blank }, hiT2: { value: blank }, hiT3: { value: blank }, hiK: { value: new THREE.Vector4(0, 0, 0, 0) },""",
      """      hiT0: { value: blank }, hiT1: { value: blank }, hiT2: { value: blank }, hiT3: { value: blank }, hiK: { value: new THREE.Vector4(0, 0, 0, 0) },
      hiT4: { value: blank }, hiT5: { value: blank }, hiT6: { value: blank }, hiT7: { value: blank }, hiK2: { value: new THREE.Vector4(0, 0, 0, 0) },
      hiR4: { value: new THREE.Vector4(0, 0, 1, 1) }, hiR5: { value: new THREE.Vector4(0, 0, 1, 1) }, hiR6: { value: new THREE.Vector4(0, 0, 1, 1) }, hiR7: { value: new THREE.Vector4(0, 0, 1, 1) },""")
u.rep("""  if (window.HITILE && window.HITILE.base) { R3.tmat.defines = R3.tmat.defines || {}; R3.tmat.defines.HITILE = 1; hiInit(); }""",
      """  if (window.HITILE && window.HITILE.base) {
    R3.tmat.defines = R3.tmat.defines || {}; R3.tmat.defines.HITILE = 1;
    var gl8 = renderer.getContext(), units8 = 0; try { units8 = gl8.getParameter(gl8.MAX_TEXTURE_IMAGE_UNITS) || 0; } catch (e8) { /* */ }
    R3.hi8 = !!renderer.capabilities.isWebGL2 && units8 >= 16 && !(navigator.deviceMemory && navigator.deviceMemory < 4);      // v0.28: 넉넉한 기기에서는 조각 8장
    if (R3.hi8) { HI_SLOTS = 8; HI_KEEP = 10; HI_Z = 0.65; R3.tmat.defines.HITILE8 = 1; }
    hiInit();
  }""")
u.rep("""U.hiK.value.setComponent(i, s.k); }""", """(i < 4 ? U.hiK : U.hiK2).value.setComponent(i & 3, s.k); }""")
u.rep("""if (++HT.fail >= 6 && !HT.loaded) HT.on = false; };""", """if (++HT.fail >= HI_SLOTS + 2 && !HT.loaded) HT.on = false; };      /* v0.28: 조각 8장이면 열 번(한 바퀴를 다 못 받고, 20초 뒤 다시 청한 것도 못 받았을 때) */""")

# ---- 22④ 길: 마른 붓으로 그은 선(가장자리가 들쭉날쭉하고 군데군데 갈라진다 — 0.27 까지는 폭이 고른 반투명 띠) ----
u.rep("""function buildRoads() {
  var pos = [], idx = [], n = 0, w = 0.062;
  MAP3D.roads.forEach(function (f) {
    var m = f.length / 2, base = n;
    for (var i = 0; i < m; i++) {
      var x = f[2 * i], z = f[2 * i + 1], a = Math.max(0, i - 1), b = Math.min(m - 1, i + 1);
      var tx = f[2 * b] - f[2 * a], tz = f[2 * b + 1] - f[2 * a + 1], L = Math.sqrt(tx * tx + tz * tz) || 1, px = -tz / L * w, pz = tx / L * w;
      var y = Math.max(groundY(x + px, z + pz), groundY(x - px, z - pz), groundY(x, z)) + 0.03;
      pos.push(x + px, y, z + pz, x - px, y, z - pz); n += 2;""",
      """function roadBrush() {                                    // 붓 자국 한 토막(256 × 32, 가로로 이어 붙는다): 가운데는 짙고 가장자리는 갈라진다(비백)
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
      pos.push(x + px, y, z + pz, x - px, y, z - pz); n += 2;""")
u.rep("""  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setIndex(n > 65535 ? new THREE.BufferAttribute(new Uint32Array(idx), 1) : new THREE.BufferAttribute(new Uint16Array(idx), 1));
  var mat = new THREE.MeshBasicMaterial({ color: 0x2b2722, transparent: true, opacity: 0.46, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });""",
      """  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setIndex(n > 65535 ? new THREE.BufferAttribute(new Uint32Array(idx), 1) : new THREE.BufferAttribute(new Uint16Array(idx), 1));
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uvs), 2));
  R3.roadTex = roadBrush();
  var mat = new THREE.MeshBasicMaterial({ color: 0x2b2722, map: R3.roadTex, transparent: true, opacity: 0.66, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });""")

# ---- 52 · 22④ 나무: 원뿔을 붓으로 그린 나무로 ----
a = "function buildTrees() {"; b = "\nfunction flameTexture() {"
assert u.s.count(a) == 1 and u.s.count(b) == 1
i0 = u.s.index(a); i1 = u.s.index(b)
assert 'ConeGeometry' in u.s[i0:i1]
NEW_TREES = r"""/* v0.28 나무: 원뿔 대신 붓으로 그린 나무 네 가지(소나무 · 활엽수 · 전나무 · 잡목 — 코드로 그린 그림)를 카메라를 보는 판으로 세운다.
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
}"""
u.s = u.s[:i0] + NEW_TREES + u.s[i1:]

# ---- 22④ 불꽃: 붓으로 친 불길(혀 다섯 겹 — 짙은 주홍에서 옅은 노랑으로, 끝은 풀린다) + 밑동의 그을음 ----
u.rep("""function flameTexture() {
  var c = document.createElement('canvas'); c.width = 64; c.height = 96;
  var x = cv2d(c), g = x.createRadialGradient(32, 66, 2, 32, 60, 34);
  g.addColorStop(0, 'rgba(255,226,150,0.98)'); g.addColorStop(0.32, 'rgba(236,120,44,0.95)'); g.addColorStop(0.72, 'rgba(190,52,36,0.78)'); g.addColorStop(1, 'rgba(120,24,18,0)');
  x.fillStyle = g; x.beginPath(); x.moveTo(32, 2); x.bezierCurveTo(60, 44, 58, 92, 32, 94); x.bezierCurveTo(6, 92, 4, 44, 32, 2); x.fill();
  return cvTex(c);
}""",
      """function flameTexture() {                                  // v0.28: 붓으로 친 불길. 96 × 144(0.27 까지 64 × 96 의 둥근 번짐 하나)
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
}""")

# 문맥이 끊겼다 이어질 때 다시 올릴 것에 나무 · 길의 그림을 더한다
u.rep("""  drop(R3.flame); drop(R3.zoneTex); drop(R3.dotTex); drop(R3.stTex); drop(R3.ovTex);""",
      """  drop(R3.flame); drop(R3.zoneTex); drop(R3.dotTex); drop(R3.stTex); drop(R3.ovTex); drop(R3.treeTex); drop(R3.roadTex);""")
u.rep("""  up(R3.flame); up(R3.zoneTex); up(R3.dotTex); up(R3.stTex); up(R3.ovTex); up(R3.tmat.uniforms.detail.value);""",
      """  up(R3.flame); up(R3.zoneTex); up(R3.dotTex); up(R3.stTex); up(R3.ovTex); up(R3.treeTex); up(R3.roadTex); up(R3.tmat.uniforms.detail.value);""")
# 철: 겨울에는 나무의 담채를 걷는다
u.rep("""  if (m >= 3 && m <= 5) tn.set(0.995, 1.0, 0.985); else if (m >= 6 && m <= 8) tn.set(0.985, 1.0, 0.975); else if (m >= 9 && m <= 11) tn.set(1.0, 0.985, 0.95); else tn.set(0.99, 0.995, 1.01);""",
      """  if (m >= 3 && m <= 5) tn.set(0.995, 1.0, 0.985); else if (m >= 6 && m <= 8) tn.set(0.985, 1.0, 0.975); else if (m >= 9 && m <= 11) tn.set(1.0, 0.985, 0.95); else tn.set(0.99, 0.995, 1.01);
  if (R3.treeMat) R3.treeMat.uniforms.season.value = (m >= 3 && m <= 8) ? 0 : (m >= 9 && m <= 11 ? 0.4 : 0.9);      // v0.28: 나무의 청록 담채 — 봄 · 여름은 그대로, 가을은 옅게, 겨울은 먹만""")
u.save()
print('s3_map ok')
