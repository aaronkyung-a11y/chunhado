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
var SOL_GAP = { cav: [0.40, 0.30], _: [0.25, 0.21] };                                          // 앞뒤 · 좌우 사이(지도 단위 — 칸의 반지름이 1)
var SOL_WALK = { cav: [7.5, 0.07], ram: [5, 0.02], trans: [5, 0.03], _: [6.5, 0.035] };        // 걷는 그림을 바꾸는 빠르기(초당) · 위아래로 흔들리는 크기
function solCount(type, troops) { var K0 = SOL_N[type] || SOL_N._; return clamp(Math.round(K0[0] * Math.sqrt(Math.max(0, troops) / 1000)), K0[1], K0[2]); }
function solVehicles(type, troops) { return (type === 'ram' || type === 'trans') ? (troops <= 3000 ? 1 : (troops <= 10000 ? 2 : 3)) : 0; }
var SOL_VS = [
  'attribute vec4 sInfo;',                                  // x = 걸음의 엇박(0 ~ 1) · y = 크기 · z = 밝기
  'uniform vec2 uSize; uniform float uAx; uniform float uFlip; uniform float uT; uniform float uWalk; uniform float uFrame; uniform float uN; uniform vec2 uStep; uniform float uScale; uniform float uRot;',
  'varying vec2 vUv; varying float vSh; varying float vD;',
  'void main(){',
  '  vec4 c = modelViewMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);',
  '  float ph = uT * uStep.x + sInfo.x;',
  '  float fr = uWalk > 0.5 ? 1.0 + mod(floor(ph), 2.0) : uFrame;',                                   // 걷는 동안에는 칸 1 · 2 를 번갈아
  '  float bob = uWalk > 0.5 ? abs(sin(ph * 3.14159265)) * uStep.y : 0.0;',
  '  vec2 q = vec2((position.x + 0.5 - uAx) * uFlip * uSize.x, position.y * uSize.y) * sInfo.y * uScale;',   // 발 자리가 원점. uFlip -1 = 왼쪽을 본다
  '  float cs = cos(uRot), sn = sin(uRot);',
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
      uStep: { value: new THREE.Vector2(Wk[0], Wk[1]) }, uScale: { value: 1 }, uRot: { value: 0 }, uTint: { value: new THREE.Color(1, 1, 1) }, uOpacity: { value: 1 }, uWash: { value: 0 },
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
function solBuild(o, u) {
  if (typeof SOLDIERS === 'undefined') return;
  var type = u.type, name = SOLDIERS[type] ? type : 'sword', n = solCount(type, u.troops), nv = SOLDIERS[name + '_v'] ? solVehicles(type, u.troops) : 0, key = name + '|' + n + '|' + nv, i;
  if (o.sol && o.sol.key === key) return;
  var old = o.sol, form = old ? old.form : 'march', dir = old ? old.dir : null, walk = old && !old.morphing ? old.mat.uniforms.uWalk.value : 0, frame = old ? old.mat.uniforms.uFrame.value : 0;      // 대형을 바꾸던 중이었으면(그 걸음은 옛 메시의 것) 새 메시는 곧바로 새 대형에 선다
  solDrop(o);
  if (!SOL_GEO) { SOL_GEO = new THREE.PlaneGeometry(1, 1); SOL_GEO.translate(0, 0.5, 0); }
  var S = o.sol = { key: key, type: type, name: name, n: n, nv: nv, seed: (u.id * 7919) % 100003, form: form, dir: dir, pos: null, info: [], face: 1, morph: 0 };
  var g = SOL_GEO.clone(); S.attr = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('sInfo', S.attr);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.4, 0), 2.6);
  S.mat = solMat(name, type); S.mat.uniforms.uWalk.value = walk; S.mat.uniforms.uFrame.value = frame;
  S.mesh = new THREE.InstancedMesh(g, S.mat, n); S.mesh.renderOrder = 3;
  for (i = 0; i < n; i++) S.info.push([hash2(S.seed + i, 3) * (type === 'cav' ? 1 : 0.2), 0.96 + 0.08 * hash2(S.seed + i, 4), 0.93 + 0.07 * hash2(S.seed + i, 5)]);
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
  o.sp.userData.solTop = Math.max(SOL_H * (type === 'cav' ? 1.5 : 1.1) + back * 0.62 + 0.12, nv ? 1.0 : 0);      // 머리 위의 딱지 · 고르는 네모가 병사들의 키에 맞게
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
