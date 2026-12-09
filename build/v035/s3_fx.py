# -*- coding: utf-8 -*-
"""v0.35 싸움의 그림(src/fx.js) —
   (37) 벽력거: 화살이 아니라 큰 돌을 높이 던진다(fxStone) · 떨어진 자리에 먼지 · 화면이 흔들린다
   (36) 연노: 한 번 더 쏘는 화살 무리      (30) 거듦: 곁의 부대가 실제로 달려들어 치거나 쏜다
   (41) 이간: 속은 부대가 제 편에게 달려든다      (43) 망루: 맞으면 먼지 · 망루가 쏘는 화살(fxTower)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

x = F('src/fx.js')
x.rep("""/* 성이 넘어가는 장면: 성이 떨리고 먼지가 일며 낙관이 찍힌다 */""",
      """/* v0.35(37) 벽력거의 돌: 먹빛 덩이가 높은 포물선으로 날아간다 → 떨어지는 때(ms) */
function fxStone(tracks, a, from, to) {
  var dist = Math.sqrt((to[0] - from[0]) * (to[0] - from[0]) + (to[2] - from[2]) * (to[2] - from[2])), h = 2.4 + 0.45 * dist, fly = 520 + 70 * dist, sp = null;
  function at(t) { var px = from[0] + (to[0] - from[0]) * t, pz = from[2] + (to[2] - from[2]) * t; return [px, groundY(px, pz) + 0.6 + Math.sin(Math.PI * t) * h, pz]; }
  tracks.push({ a: a, b: a + fly, on: function () { sp = fxSprite('splat', FX_INK, 9.6); sp.scale.set(0.8, 0.8, 1); },
    step: function (u) { var p = at(u), s = 0.7 + 0.4 * Math.sin(Math.PI * u); sp.position.set(p[0], p[1], p[2]); sp.material.rotation = u * 9; sp.material.opacity = u < 0.06 ? u * 16 : 1; sp.scale.set(s, s, 1); },
    off: function () { if (sp) fxKill(sp); } });
  return a + fly;
}
/* v0.35(43) 망루가 쏜다: 망루 자리에서 화살 몇 대 → 맞은 부대가 떨린다(궤멸했으면 흩어진다) */
function fxTower(e, done) {
  var fin = function () { if (done) done(); };
  if (!R3 || !R3.ready) { fin(); return 0; }
  var pw = hexPos(e.c, e.r), pt = hexPos(e.tc, e.tr), T = R3.units[e.tid] || null, tracks = [], hit;
  pw = [pw[0], pw[1] + 0.9, pw[2]];
  tracks.push({ a: 0, b: 0, on: function () { sfx('bow'); } });
  hit = fxVolley(tracks, 40, pw, pt, 4, FX_INK, 0.5, null) - 40;
  fxMark(tracks, hit, 320, 'spark', FX_INK, pt, 0.6, 1.5, Math.random() * 6.28, {});
  tracks.push({ a: hit, b: hit, on: function () { sfx('arrowhit'); floatText(e.tc, e.tr, '-' + fmt(e.dmg), '#b5332a', 0); } });
  if (T && !T.anim) { T.anim = true; if (e.dead) fxVanish(tracks, hit + 120, T, pt); else fxHurt(tracks, hit + 20, T, pt, 0.12); }
  if (e.dead) tracks.push({ a: hit + 200, b: hit + 200, on: function () { sfx('rout'); fxStamp(e.tc, e.tr, '궤멸'); } });
  return fxTimeline(hit + (e.dead ? 760 : 460), tracks, function () { if (T) { T.anim = false; T.c = -1; T.sig = ''; if (T.sp && !T.gone) T.sp.material.color.setRGB(1, 1, 1); } requestDraw(); fin(); });
}

/* 성이 넘어가는 장면: 성이 떨리고 먼지가 일며 낙관이 찍힌다 */""")
# (37) 벽력거: 돌
x.rep("""    if (bowLike) {
      // 쏘는 공격: 몸을 젖혔다가 화살 무리""",
      """    if (ranged && res.atype === 'ram') {                       // v0.35(37): 벽력거 — 화살이 아니라 큰 돌을 높이 던진다
      if (A) tracks.push({ a: pre, b: pre + 300, step: function (u) { fxPut(A, fxLerp(pa, pt, -0.08 * Math.sin(Math.PI * u))); } });
      tracks.push({ a: pre + 40, b: pre + 40, on: function () { sfx('trebfire'); } });
      hit = fxStone(tracks, pre + 140, pa, TH);
      for (i = 0; i < 4; i++) fxMark(tracks, hit + i * 50, 640, 'puff', FX_WASH, [TH[0] + (Math.random() - 0.5) * 1.4, TH[1], TH[2] + (Math.random() - 0.5) * 0.8], 0.8, 2.2, 0, { dy: 0.25, rise: 0.6, alpha: 0.9, order: 2.6 });
      fxMark(tracks, hit, 360, 'spark', FX_INK, TH, 0.8, 2.2, Math.random() * 6.28, {});
      (function (h0) { tracks.push({ a: h0, b: h0, on: function () { fxShake(4, 260); } }); })(hit);
    } else if (bowLike) {
      // 쏘는 공격: 몸을 젖혔다가 화살 무리""")
x.rep("    if (B && !T) for (i = 0; i < 3; i++) fxMark(tracks, hit + 40 + i * 70, 620, 'puff', FX_WASH, [TH[0] + (i - 1) * 0.9, TH[1], TH[2] + 0.2], 0.7, 1.8, 0, { dy: 0.25, rise: 0.5, alpha: 0.9, order: 2.6 });",
      "    if ((B && !T) || res.tk === 'work') for (i = 0; i < 3; i++) fxMark(tracks, hit + 40 + i * 70, 620, 'puff', FX_WASH, [TH[0] + (i - 1) * 0.9, TH[1], TH[2] + 0.2], 0.7, 1.8, 0, { dy: 0.25, rise: 0.5, alpha: 0.9, order: 2.6 });      // v0.35: 망루도")
# (41) 이간: 속은 부대가 제 편에게 달려든다
x.rep("""        if (res.vc !== undefined) { var pv = hexPos(res.vc, res.vr); fxMark(tracks, hit + 180, 380, 'spark', FX_INK, pv, 0.8, 2.2, 0, { order: 9.3 }); }""",
      """        if (res.vc !== undefined) {
          var pv = hexPos(res.vc, res.vr), vu = UAT[K(res.vc, res.vr)], V = vu ? (R3.units[vu.id] || null) : null;
          if (T) { fxFace(T, pt, pv); lunge(T, pt, pv, hit + 60, 0.42); }      // v0.35(41): 속은 부대가 몸을 돌려 제 편을 친다
          fxMark(tracks, hit + 210, 380, 'spark', FX_INK, pv, 0.8, 2.2, 0, { order: 9.3 });
          tracks.push({ a: hit + 210, b: hit + 210, on: function () { sfx('hit'); } });
          if (V && V !== A && V !== T && !V.anim) { hold(V, pv); fxHurt(tracks, hit + 230, V, pv, 0.14); }
          end = Math.max(end, hit + 760);
        }""")
# (36) 연노 · (30) 거듦
x.rep("""  if (res.killed && T) { fxVanish(tracks, end - 120, T, pt1);""",
      """  if (res.rep && A && res.kind !== 'ploy') {                         // v0.35(36): 연노 — 실제로 한 번 더 쏜다(피해 숫자는 resultFx 가 이 무리가 닿을 때 띄운다)
    var r0 = hit + 380;
    tracks.push({ a: r0, b: r0, on: function () { sfx('bow'); sfx('arrows'); } });
    tracks.push({ a: r0, b: r0 + 240, step: function (u) { fxPut(A, fxLerp(pa1, pt1, -0.10 * Math.sin(Math.PI * u))); } });
    var h2 = fxVolley(tracks, r0 + 50, pa1, pt1, 6, FX_INK, 0.55, A) - 40;
    fxMark(tracks, h2, 320, 'spark', FX_INK, pt1, 0.6, 1.5, Math.random() * 6.28, {});
    tracks.push({ a: h2, b: h2, on: function () { sfx('arrowhit'); } });
    if (T && !res.killed) fxHurt(tracks, h2 + 20, T, pt1, 0.11);
    end = Math.max(end, h2 + 420);
  }
  if (res.sup && res.kind !== 'ploy') {                              // v0.35(30): 거듦 — 곁의 의형제 · 부부가 실제로 달려들어 치거나(근접) 쏜다(노병)
    var S = R3.units[res.sup.id] || null, ps = hexPos(res.sup.c, res.sup.r), s0 = Math.max(hit + 420, end - 200);
    if (S && S !== A && S !== T && !S.anim) {
      hold(S, ps); fxFace(S, ps, pt1);
      if (Math.sqrt((ps[0] - pt1[0]) * (ps[0] - pt1[0]) + (ps[2] - pt1[2]) * (ps[2] - pt1[2])) > 2.6) {
        tracks.push({ a: s0, b: s0, on: function () { sfx('bow'); } });
        var hs = fxVolley(tracks, s0 + 40, ps, pt1, 5, FX_INK, 0.55, S) - 40;
        fxMark(tracks, hs, 320, 'spark', FX_INK, pt1, 0.6, 1.5, Math.random() * 6.28, {});
        tracks.push({ a: hs, b: hs, on: function () { sfx('arrowhit'); } });
        if (T && !res.killed) fxHurt(tracks, hs + 20, T, pt1, 0.1);
        end = Math.max(end, hs + 420);
      } else {
        lunge(S, ps, pt1, s0, 0.4);
        slashAt(s0 + 150, pt1, FX_INK, 1.6, ang + 0.9);
        tracks.push({ a: s0 + 150, b: s0 + 150, on: function () { sfx('hit'); } });
        if (T && !res.killed) fxHurt(tracks, s0 + 170, T, pt1, 0.1, pt1[0] !== pt[0] || pt1[2] !== pt[2]);
        end = Math.max(end, s0 + 620);
      }
    }
  }
  if (res.killed && T) { fxVanish(tracks, end - 120, T, pt1);""")
x.save()
print('s3 ok')
