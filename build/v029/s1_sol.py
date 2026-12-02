# -*- coding: utf-8 -*-
"""v0.29 병사 한 명씩(src/ui3d.js · src/fx.js): 21 이동 동작 · 29 화살 · 30 공격 대형 · 31 병력에 따른 병사 수.
   그림은 src/soldiers.js(tools/sol29_make.py). 부대의 무리 그림(o.sp)은 보이지 않는 손잡이로 남긴다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui3d.js')
SOL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sol_block.js'), encoding='utf-8').read()      # 병사를 세우는 코드(따로 둔다 — 길다)
# ---- 병사를 세우는 코드(부대 그림의 치수 표 바로 앞에) ----
u.rep("""var BASE_W = { L: 3.5, M: 3.1, S: 2.7, G: 3.0 }, FAC_W = 1.62, UNIT_W = 2.0;""", SOL + """var BASE_W = { L: 3.5, M: 3.1, S: 2.7, G: 3.0 }, FAC_W = 1.62, UNIT_W = 2.0;""")
# setSprite 는 그림을 바꿀 때마다 '그림의 위 끝'을 무리 그림의 값으로 되돌린다 → 병사들의 키로 다시 맞춘다
u.rep("""sp.userData.w = wu; sp.userData.h = wu * S.h / S.w; sp.userData.ay = S.ay;
}""", """sp.userData.w = wu; sp.userData.h = wu * S.h / S.w; sp.userData.ay = S.ay;
  if (sp.userData.solTop) sp.userData.top = sp.userData.solTop;      // v0.29
}""")
# 그림 받기: 병사의 띠 그림
u.rep("""      var f = t.clone(); f.repeat.x = -1; f.offset.x = 1; f.needsUpdate = true; TEXF[key] = f;
    });
  });""", """      var f = t.clone(); f.repeat.x = -1; f.offset.x = 1; f.needsUpdate = true; TEXF[key] = f;
    });
  });
  if (typeof SOLDIERS !== 'undefined') Object.keys(SOLDIERS).forEach(function (key) {      // v0.29: 병사 한 명씩의 띠 그림
    img(SOLDIERS[key].u, function (im) { var t = new THREE.Texture(im); t.needsUpdate = true; SOL_TEX[key] = t; });
  });""")
u.rep("""  for (k in TEX) drop(TEX[k]); for (k in TEXF) drop(TEXF[k]);""", """  for (k in TEX) drop(TEX[k]); for (k in TEXF) drop(TEXF[k]); for (k in SOL_TEX) drop(SOL_TEX[k]);""")
# syncScene: 자리를 옮기면 땅의 높낮이를 다시 맞추고, 병력 · 병과가 바뀌면 다시 세우고, 색 · 좌우를 옮긴다
u.rep("""      o.c = u.c; o.r = u.r; o.g.position.set(p[0], p[1], p[2]); o.ring.position.set(p[0], p[1] + 0.04, p[2]);
    }""", """      o.c = u.c; o.r = u.r; o.g.position.set(p[0], p[1], p[2]); o.ring.position.set(p[0], p[1] + 0.04, p[2]);
      if (o.sol) solWrite(o);
    }""")
u.rep("""      o.sig = sig; setSprite(o.sp, key, UNIT_W, o.face < 0);""", """      o.sig = sig; setSprite(o.sp, key, UNIT_W, o.face < 0); solBuild(o, u);""")
u.rep("""      o.sp.material.opacity = dim ? 0.52 : 1; o.ring.material.color.set(fcol);""", """      o.sp.material.opacity = dim ? UNIT_DIM : 1; o.dim = dim; o.ring.material.color.set(fcol);""")
u.rep("""    o.g.visible = o.ring.visible = !o.wait && ((u.id !== UI.hide) || o.anim);""", """    solSync(o);
    o.g.visible = o.ring.visible = !o.wait && ((u.id !== UI.hide) || o.anim);""")
u.rep("""    o = R3.units[id]; R3.objs.remove(o.g); R3.objs.remove(o.ring); o.sp.material.dispose();""", """    o = R3.units[id]; solDrop(o); R3.objs.remove(o.g); R3.objs.remove(o.ring); o.sp.material.dispose();""")
# tick: 병사의 메시는 카메라를 보는 묶음 안에서 땅에 눕힌 좌표를 쓴다 · 그리기 전에 연출의 값(색 · 크기 · 좌우)을 옮긴다
u.rep("""for (var id in R3.units) { var uo = R3.units[id]; uo.g.quaternion.copy(q);""", """for (var id in R3.units) { var uo = R3.units[id]; uo.g.quaternion.copy(q); if (uo.sol) { uo.sol.mesh.quaternion.copy(q).invert(); if (uo.sol.meshV) uo.sol.meshV.quaternion.copy(uo.sol.mesh.quaternion); }""")
u.rep("""      var rt0 = performance.now(); R3.renderer.render(R3.scene, R3.cam);""", """      SOL_T.value = (now % 600000) / 1000; for (var sid2 in R3.units) solSync(R3.units[sid2]);      // v0.29
      var rt0 = performance.now(); R3.renderer.render(R3.scene, R3.cam);""")
# 이동: 병사들이 걷는다(묶음 전체가 통통 튀던 것은 병사가 없을 때만)
u.rep("""  UI.busy = true; o.anim = true; o.g.visible = o.ring.visible = true;
  var dur = Math.min(1500, 150 * path.length + 120) * (slow || 1)""", """  UI.busy = true; o.anim = true; o.g.visible = o.ring.visible = true; solWalk(o, true);
  var dur = Math.min(1500, 150 * path.length + 120) * (slow || 1)""")
u.rep("""    o.g.position.set(x, y + Math.abs(Math.sin(w * Math.PI * 2)) * hop, z); o.ring.position.set(x, y + 0.04, z);""",
      """    o.g.position.set(x, y + (o.sol ? 0 : Math.abs(Math.sin(w * Math.PI * 2)) * hop), z); o.ring.position.set(x, y + 0.04, z);""")
u.rep("""    var lastK = path[path.length - 1], lc = lastK % W; o.c = lc; o.r = (lastK - lc) / W;""", """    var lastK = path[path.length - 1], lc = lastK % W; o.c = lc; o.r = (lastK - lc) / W; solWalk(o, false); if (o.sol) solWrite(o);""")
u.save()

x = F('src/fx.js')
# ---- 29 화살: 병사 크기로, 여러 발, 병사의 자리에서 ----
x.rep("""var VOLLEY = { fly0: 400, flyK: 30, gap: 260, w: 1.9, h: 0.40, stick: 620 };""", """var VOLLEY = { fly0: 400, flyK: 30, gap: 260, w: 0.52, h: 0.11, stick: 620, many: 2.4 };      // v0.29: 화살을 병사 크기로(0.28 까지 1.9 × 0.40 — 부대 폭이 2.0) · 그 대신 발 수를 2.4배""")
x.rep("""function fxVolley(tracks, a, from, to, n, color, spread) {""", """function fxVolley(tracks, a, from, to, n, color, spread, src) {      // src(v0.29) = 쏘는 부대의 그림 — 병사들의 자리에서 쏜다
  if (n > 1) n = Math.round(n * VOLLEY.many);""")
x.rep("""    var sp = null, tr = null, ox = (Math.random() - 0.5) * (spread || 0.5), oz = (Math.random() - 0.5) * (spread || 0.5), sx = (Math.random() - 0.5) * 0.5, st = a + i * (VOLLEY.gap / n) + Math.random() * 30, hk = h * (0.85 + 0.3 * Math.random());""",
      """    var sp = null, tr = null, ox = (Math.random() - 0.5) * Math.max(spread || 0.5, 0.9), oz = (Math.random() - 0.5) * Math.max(spread || 0.5, 0.7), sx = (Math.random() - 0.5) * 0.5, sz = 0, st = a + i * (VOLLEY.gap / n) + Math.random() * 30, hk = h * (0.85 + 0.3 * Math.random());
    if (src && src.sol && src.sol.pos && src.sol.n) { var sl = src.sol.pos[Math.floor(Math.random() * src.sol.n)]; if (sl) { sx = sl[0]; sz = sl[1]; } }""")
x.rep("""    function at(t) { var x = from[0] + sx + (to[0] + ox - from[0] - sx) * t, z = from[2] + (to[2] + oz - from[2]) * t; return [x, groundY(x, z) + 0.7 + Math.sin(Math.PI * t) * hk, z]; }""",
      """    function at(t) { var x = from[0] + sx + (to[0] + ox - from[0] - sx) * t, z = from[2] + sz + (to[2] + oz - from[2] - sz) * t; return [x, groundY(x, z) + 0.45 + Math.sin(Math.PI * t) * hk, z]; }""")
x.rep("""s0.position.set(p1[0], p1[1] - 0.22, p1[2]);""", """s0.position.set(p1[0], p1[1] - 0.30, p1[2]);""")
x.rep("""    if (i % 2 === 0) fxMark(tracks, st + fly - 20, 300, 'puff', FX_WASH, [to[0] + ox, to[1], to[2] + oz], 0.35, 0.9, 0, { dy: 0.2, rise: 0.25, alpha: 0.7, order: 2.6 });""",
      """    if (i % 4 === 0) fxMark(tracks, st + fly - 20, 300, 'puff', FX_WASH, [to[0] + ox, to[1], to[2] + oz], 0.3, 0.7, 0, { dy: 0.2, rise: 0.25, alpha: 0.7, order: 2.6 });""")
x.rep("""      } else hit = fxVolley(tracks, pre + 60, pa, pt, n, colA, tac === 'nansa' ? 1.9 : 0.55) - 40;""", """      } else hit = fxVolley(tracks, pre + 60, pa, pt, n, colA, tac === 'nansa' ? 1.9 : 0.55, A) - 40;""")
x.rep("""      else if (T) fxVolley(tracks, c0, pt1, ah, 4, FX_WASH, 0.5);""", """      else if (T) fxVolley(tracks, c0, pt1, ah, 4, FX_WASH, 0.5, T);""")
# ---- 30 공격 대형: 치기 전에 대형을 갖추고(보병은 가로 줄 · 기병은 쐐기 · 노병은 얇은 줄), 치는 순간 공격하는 그림으로 ----
x.rep("""    var bowLike = ranged || tac === 'hwasi' || tac === 'gwansi' || tac === 'nansa';""", """    var formT = (A && A.sol && !A.sol.nv) ? FORM_MS : 0;                                              // v0.29: 치기 전에 대형을 갖춘다(충차 · 수송대는 그대로)
    if (formT) { (function (p0) { tracks.push({ a: p0, b: p0, on: function () { solForm(A, 'atk', fxDir(pa, pt), formT - 30); } }); })(pre); pre += formT; }
    var bowLike = ranged || tac === 'hwasi' || tac === 'gwansi' || tac === 'nansa';
    if (formT) tracks.push({ a: pre + (bowLike ? 0 : 20), b: pre + (bowLike ? 0 : 20), on: function () { solPose(A, 3); } });      // 공격하는 그림(끝날 때 서 있는 그림으로 돌린다)""")
x.rep("""    for (var q = 0; q < touched.length; q++) { var o = touched[q]; o.anim = false; o.keep = false; o.c = -1; o.sig = ''; if (o.sp && !o.gone) { o.sp.material.color.setRGB(1, 1, 1); o.sp.scale.set(o.sp.userData.w, o.sp.userData.h, 1); } }""",
      """    for (var q = 0; q < touched.length; q++) { var o = touched[q]; o.anim = false; o.keep = false; o.c = -1; o.sig = ''; if (o.sp && !o.gone) { o.sp.material.color.setRGB(1, 1, 1); o.sp.scale.set(o.sp.userData.w, o.sp.userData.h, 1); } if (o.sol && !o.gone) { solPose(o, 0); if (o.sol.form !== 'march') solForm(o, 'march', null, FORM_BACK); } }""")
x.rep("""function fxLerp(p, q, t) {""", """var FORM_MS = 190, FORM_BACK = 240;                             // v0.29: 대형을 갖추는 시간 · 싸움 뒤 행군 줄로 돌아가는 시간(ms)
function fxDir(p, q) { var dx = q[0] - p[0], dz = q[2] - p[2], l = Math.sqrt(dx * dx + dz * dz) || 1; return [dx / l, dz / l]; }
function fxLerp(p, q, t) {""")
# 출진: 성에서 걸어 나온다
x.rep("""  o.anim = true; fxFace(o, p0, p1);
  var step = function (t) {""", """  o.anim = true; fxFace(o, p0, p1); solWalk(o, true);
  var step = function (t) {""")
x.rep("""  anim(430, step, function () { o.sp.scale.set(o.sp.userData.w, o.sp.userData.h, 1); o.anim = false; o.c = -1; o.sig = '';""", """  anim(430, step, function () { o.sp.scale.set(o.sp.userData.w, o.sp.userData.h, 1); solWalk(o, false); o.anim = false; o.c = -1; o.sig = '';""")
x.save()
print('s1_sol ok')
