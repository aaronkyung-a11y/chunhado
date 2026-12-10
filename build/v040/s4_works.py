# -*- coding: utf-8 -*-
"""v0.40 (62) 진 · 망루의 지도 그림.
   (12-11 04:08) "망루나 진이 대충 니가 그린 걸로 들어가있는데 이걸 완성도있고 주변 배경에 어울리게 그려야지. 힉스필드를 이용해서 어울리게 그려."
   0.35 ~ 0.39: workTex() 가 그림판에 선으로 직접 그렸다(먹 선의 망루 / 목책과 천막) — 성 · 시설의 등각 수묵 그림과 따로 놀았다.
   0.40:        힉스필드에서 성 · 시설과 같은 화풍으로 그린 그림(SPRITES.camp · SPRITES.tower — tools/make_works40.py)을 쓴다.
                깃발은 인주색으로 그려 두고, 판에서 그 세력의 빛으로 물들인다(붉은 화소만 — 밝기는 그대로: 접힌 자리의 그늘이 남는다).
                그림이 아직 안 왔을 때 만든 텍스처는 오는 대로 채운다(workTexFill)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui3d.js')
a = u.s.index("/* v0.35(43) 진 · 망루의 그림: 먹으로 그린 나무 망루 / 목책과 천막, 깃발만 세력의 빛. 한 번 그려 두고 쓴다 */")
b = u.s.index("/* v0.34(1): 초상 · 장면 그림을 붙잡아 둔다.")
old = u.s[a:b]
assert old.count('function workTex(t, col)') == 1 and old.count('new THREE.CanvasTexture(cvs); WORK_TEX[key] = tex; return tex;') == 1 and len(old) < 3600, len(old)
u.s = u.s[:a] + """/* v0.40(62) 진 · 망루의 그림: 힉스필드에서 그린 등각 수묵 그림(SPRITES.camp · SPRITES.tower — 성 · 시설과 같은 화풍). 인주색 깃발만 그 세력의 빛으로 물들인다.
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
""" + u.s[b:]
u.rep("""    img(SPRITES[key].u, function (im) {
      SITE_IMG[key] = im;
""",
      """    img(SPRITES[key].u, function (im) {
      SITE_IMG[key] = im;
      if (WORK_W[key]) workTexFill(key);                                 // v0.40(62): 진 · 망루의 그림이 늦게 왔으면 지금 채운다
""")
u.rep("""    wsp.center.set(0.5, 0.06); wsp.scale.set(wk.t === 'tower' ? 1.45 : 2.0, wk.t === 'tower' ? 2.05 : 1.38, 1); wsp.position.set(p[0], p[1], p[2]); wsp.renderOrder = wk.t === 'tower' ? 2.9 : 2.4;""",
      """    var wS = SPRITES[wk.t], wW = WORK_W[wk.t];                         // v0.40(62): 그림의 크기 · 기준점은 성 · 시설처럼 SPRITES 에서
    wsp.center.set(0.5, wS.ay); wsp.scale.set(wW, wW * wS.h / wS.w, 1); wsp.position.set(p[0], p[1], p[2]); wsp.renderOrder = wk.t === 'tower' ? 2.9 : 2.4;""")
u.save()
print('s4 ok')
