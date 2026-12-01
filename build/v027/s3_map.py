# -*- coding: utf-8 -*-
"""v0.27 s3 — 지도 쪽(src/ui3d.js · 한 줄은 fx/ui_panels 와 맞물린다)
 22① 멈춰 있을 때 기기 해상도로 · 22②의 짝(공사장 그림의 선 굵기) · 22③ 이름표 그림을 기기 비율에 맞춰
 24 몰린 부대 알아보기(이름표 단계 · 줄인 병력 · 내 것/남의 것 모양 · 둘레 흐리게 · 한 글자 상태 딱지 · 성 이름표 줄이기 · 겹친 곳 차례로 · 길게 눌러 목록)
 28 행군 길은 황토 점선  · 14 이번 턴에 가는 데까지 실선 + 막힌 칸  · 5 이름표를 눌러도 고른다
 12 떠나는 순간 풀린 상태 · '불길' 딱지를 먼저 걷는다  · 35 출진 장면 전에는 새 부대를 세우지 않는다"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

f = F('src/ui3d.js')

# ---------- 22① 화소 비율 ----------
f.rep("""  DPR = Math.min(window.devicePixelRatio || 1, 2);
  CW = cv.clientWidth; CH = cv.clientHeight;
  R3.renderer.setPixelRatio(DPR); R3.renderer.setSize(CW, CH, false); if (R3.tmat && R3.tmat.uniforms.pxr) R3.tmat.uniforms.pxr.value = DPR;
""", """  var dpr0 = window.devicePixelRatio || 1, lq0 = LQ;
  DPR = Math.min(dpr0, 2); PXR.lo = DPR; PXR.hi = UI.sharp === false ? DPR : Math.max(DPR, Math.min(dpr0, 3));      // v0.27: 멈춰 있을 때는 기기 비율까지(3 까지)
  LQ = PXR.hi > 2.2 ? 1.5 : 1;                                   // 이름표 그림도 그 비율에 맞춘다
  if (LQ !== lq0) { R3.bases.forEach(function (o) { if (o) o.sig = ''; }); for (var uid in R3.units) R3.units[uid].sig = ''; UI.dirty = true; }
  CW = cv.clientWidth; CH = cv.clientHeight;
  PXR.cur = 0; pxrSet(PXR.on && PXR.hi > PXR.lo);
""")
f.rep("""function pxPerUnit(depth) { return CH / (K3 * depth); }
""", """function pxPerUnit(depth) { return CH / (K3 * depth); }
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
""")
f.rep("""    if (UI.render) {
      UI.render = false; applyCam();
""", """    var mvg = hot || UI.floats.length > 0 || cam.x !== PXR.cx || cam.y !== PXR.cy || cam.z !== PXR.cz || pinch !== null;      // v0.27: 움직이는 중인가(끌기 · 확대 · 연출)
    if (!mvg) for (var pk0 in PT) if (PT[pk0].moved && !PT[pk0].held) { mvg = true; break; }
    PXR.cx = cam.x; PXR.cy = cam.y; PXR.cz = cam.z;
    if (mvg) { PXR.t = now; if (PXR.on) pxrSet(false); } else if (!PXR.on && PXR.hi > PXR.lo && now - PXR.t > 250) pxrSet(true);
    if (UI.render) {
      UI.render = false; applyCam(); DIAG.n++;
""")
f.rep("""function tick(now) {
  var i, hot = false;
""", """var DIAG = { n: 0, t: 0, fps: 0, ms: 0 };                       // v0.27 화면 진단: 지난 1초에 그린 장 수 · 한 장 그리는 데 든 시간
function tick(now) {
  var i, hot = false;
  if (now - DIAG.t >= 1000) { DIAG.fps = Math.round(DIAG.n * 1000 / Math.max(1, now - DIAG.t)); DIAG.n = 0; DIAG.t = now; }
""")
f.rep("""      R3.renderer.render(R3.scene, R3.cam);
      spotDraw();
""", """      var rt0 = performance.now(); R3.renderer.render(R3.scene, R3.cam); DIAG.ms = DIAG.ms * 0.8 + (performance.now() - rt0) * 0.2;
      spotDraw();
""")

# ---------- 22③ 이름표 그림의 배율 ----------
f.rep("""  L.cv.width = w + ox; L.cv.height = h + oy; L.w = w + ox; L.h = h + oy; L.ax = (ox + w / 2) / (w + ox); L.ay = h / (h + oy);
  x = L.cv.getContext('2d'); x.save(); x.translate(ox, oy);
""", """  L.cv.width = Math.ceil((w + ox) * LQ); L.cv.height = Math.ceil((h + oy) * LQ); L.w = w + ox; L.h = h + oy; L.ax = (ox + w / 2) / (w + ox); L.ay = h / (h + oy);
  x = L.cv.getContext('2d'); x.setTransform(LQ, 0, 0, LQ, 0, 0); x.save(); x.translate(ox, oy);      // v0.27: 치수는 그대로 두고 그림만 LQ 배로 촘촘히
""")
f.rep("""  L.cv.width = w; L.cv.height = bh + 6 + tail; L.w = w; L.h = bh + 6 + tail;
  x = L.cv.getContext('2d'); x.font = '800 ' + px + 'px ' + FONT_B;""", """  L.cv.width = Math.ceil(w * LQ); L.cv.height = Math.ceil((bh + 6 + tail) * LQ); L.w = w; L.h = bh + 6 + tail;
  x = L.cv.getContext('2d'); x.setTransform(LQ, 0, 0, LQ, 0, 0); x.font = '800 ' + px + 'px ' + FONT_B;""")

# ---------- 24⑦ 내 부대는 둥근 판 · 남의 부대는 모난 판 ----------
f.rep("function drawLabel(L, lines, bg, border, badge, badgeBg, face, bar) {", "function drawLabel(L, lines, bg, border, badge, badgeBg, face, bar, shape) {      // shape(v0.27): 'own' 둥근 판 + 종이 빛 테 · 'foe' 모난 판 · 없으면 전처럼(거점)")
f.rep("""  rr(x, 3, 3, bw - 6, h - 6, 3); x.fillStyle = bg; x.fill();
  x.lineWidth = sel ? 4 : 1.6; x.strokeStyle = sel ? SEAL : border; x.stroke();
""", """  var rad = shape === 'own' ? Math.min(12, (h - 6) / 2) : (shape === 'foe' ? 0.6 : 3);
  rr(x, 3, 3, bw - 6, h - 6, rad); x.fillStyle = bg; x.fill();
  x.lineWidth = sel ? 4 : (shape === 'own' ? 2.6 : 1.6); x.strokeStyle = sel ? SEAL : (shape === 'own' ? '#fbf6ea' : border); x.stroke();
  if (shape === 'own' && !sel) { rr(x, 1.5, 1.5, bw - 3, h - 3, rad + 1.3); x.lineWidth = 1; x.strokeStyle = 'rgba(27,26,24,0.9)'; x.stroke(); }
""")

# ---------- 24⑤ 한 글자 상태 딱지 ----------
f.rep("""function statusSegs(u) {
  var segs = [], n = statusLeft(u);
  if (u.status) segs.push({ t: statusName(u.status) + (n > 0 ? ' ' + n * 10 + '일' : ''), bg: ST_COL[u.status] || ST_COL.confuse });      // 남은 날수(1턴 = 10일)
  if (unitOnFire(u)) segs.push({ t: '불길', bg: ST_COL.fire });
  return segs;
}""", """function statusSegs(u, brief) {                                // brief(v0.27): 멀리서는 한 글자(혼 · 위 · 불) — 몰려 있을 때 이웃을 덜 가린다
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
}""")

# ---------- 22② 의 짝: 공사장 그림(비계 · 깃발)은 그림 크기에 맞춰 긋는다 ----------
f.rep("""  x.putImageData(d, 0, 0);
  if (x1 - x0 < 40 || y1 - y0 < 40) return c;
""", """  x.putImageData(d, 0, 0);
  var q27 = Math.max(1, w / 240); x0 /= q27; x1 /= q27; y0 /= q27; y1 /= q27;      // v0.27: 그림이 2배가 되어도 비계의 굵기 · 간격은 그림에 견주어 같게(아래 치수는 240 폭 기준)
  if (x1 - x0 < 40 || y1 - y0 < 40) return c;
  x.save(); x.scale(q27, q27);
""")
f.rep("""  for (i = 0; i < 3; i++) line([lx + i * 3.2 - 10, ly + i * 2.4 - 3], [lx + i * 3.2 + 10, ly + i * 2.4 - 13], 2.6, '#b0844e', true);
  return c;
""", """  for (i = 0; i < 3; i++) line([lx + i * 3.2 - 10, ly + i * 2.4 - 3], [lx + i * 3.2 + 10, ly + i * 2.4 - 13], 2.6, '#b0844e', true);
  x.restore();
  return c;
""")

# ---------- syncScene: 거점 ----------
f.rep("""      o.g.position.set(p[0], p[1], p[2]); o.g.add(o.sp); o.g.add(o.lab.sp); o.lab.sp.position.set(0, o.sp.userData.top * 0.74, 0); R3.objs.add(o.g);
    }
""", """      o.g.position.set(p[0], p[1], p[2]); o.g.add(o.sp); o.g.add(o.lab.sp); o.lab.sp.position.set(0, o.sp.userData.top * 0.74, 0); o.lab.sp.renderOrder = 6.2; R3.objs.add(o.g);      // v0.27: 성의 이름표는 부대 이름표 위에
    }
""")
f.rep("""    var cpL = mineB ? baseCorps(b) : null;                                 // 군단에 맡긴 거점: 쉬는 무장 수 대신 군단 번호 딱지
    sig = b.owner + '|' + (b.owner >= 0 ? Math.round(b.troops / 100) : '') + '|' + (mineB && !cpL ? (idleN[b.id] || 0) : '') + '|' + (UI.sel && UI.sel.kind === 'base' && UI.sel.id === b.id) + '|' + (cpL ? cpL.n : '') + '|' + Math.round(40 * b.dur / Math.max(1, b.maxDur));
    if (sig !== o.sig) {
      o.sig = sig;
      var ls = [{ t: b.n, px: 15, font: FONT_D, bold: 900 }];
      if (b.owner >= 0) ls.push({ t: fmt(b.troops), px: 10.5, color: '#f6efdf' });
""", """    var cpL = mineB ? baseCorps(b) : null;                                 // 군단에 맡긴 거점: 쉬는 무장 수 대신 군단 번호 딱지
    var selB = !!(UI.sel && UI.sel.kind === 'base' && UI.sel.id === b.id), crowd = selB ? 0 : baseCrowd(b);      // v0.27: 이름표 자리에 부대가 서 있으면 이름만 · 작게
    sig = b.owner + '|' + (b.owner >= 0 ? Math.round(b.troops / 100) : '') + '|' + (mineB && !cpL ? (idleN[b.id] || 0) : '') + '|' + selB + '|' + (cpL ? cpL.n : '') + '|' + Math.round(40 * b.dur / Math.max(1, b.maxDur)) + '|' + crowd;
    if (sig !== o.sig) {
      o.sig = sig; o.labK = crowd ? 0.84 : 1;
      var ls = [{ t: b.n, px: 15, font: FONT_D, bold: 900 }];
      if (b.owner >= 0 && !crowd) ls.push({ t: fmt(b.troops), px: 10.5, color: '#f6efdf' });
""")

# ---------- syncScene: 부대 ----------
f.rep("""  // 부대
  var seen = {};
""", """  // 부대
  var seen = {}, selU0 = (UI.sel && UI.sel.kind === 'unit') ? UMAP[UI.sel.id] : null, focK = {};      // v0.27: 고른 부대의 둘레(3칸)에서는 그 부대와 대상만 또렷하게
  if (selU0) { if (UI.target && UI.target.kind === 'unit' && UI.target.u) focK[UI.target.u.id] = 1; (UI.atk || []).forEach(function (t) { if (t.kind === 'unit' && t.u) focK[t.u.id] = 1; }); }
""")
f.rep("""      o.ring.renderOrder = 1; R3.objs.add(o.ring); R3.objs.add(o.g);
    }
    if (o.keep) { if (o.anim) continue; o.keep = false; }                 // v0.22: 붙잡아 둔 부대 — 자리 · 이름표 · 빛깔을 고치지 않는다
""", """      o.ring.renderOrder = 1; R3.objs.add(o.ring); R3.objs.add(o.g);
      var dh = R3.dhold ? R3.dhold[u.id] : null;                           // v0.27: 출진 장면을 기다리는 부대 — 장면이 나올 때까지 나갈 칸에 숨겨 둔다(먼저 서 있지 않게)
      if (dh) { o.anim = true; o.held = true; o.wait = true; fxPut(o, hexPos(dh[0], dh[1])); }
    }
    if (o.keep) { if (o.anim) continue; o.keep = false; }                 // v0.22: 붙잡아 둔 부대 — 자리 · 이름표 · 빛깔을 고치지 않는다
""")
f.rep("""    var showName = isSel || R3.nameZoom, fim = (isSel || R3.faceZoom) ? porImg(L.por) : null;
    var segs = statusSegs(u);
    var cpU = unitCorps(u);
    sig = (cpU ? cpU.n : '') + '|' + u.f + '|' + u.type + '|' + Math.round(u.troops / 10) + '|' + (u.f === G.player && u.done) + '|' + segs.map(function (g) { return g.t; }).join('+') + '|' + isSel + '|' + o.face + '|' + L.n + '|' + (u.dest >= 0) + '|' + showName + '|' + (fim ? 1 : 0);
    if (sig !== o.sig) {
      o.sig = sig; setSprite(o.sp, key, UNIT_W, o.face < 0);
      var dim = u.f === G.player && u.done;
      o.sp.material.color.setHex(u.status ? (ST_TINT[u.status] || 0xffffff) : 0xffffff); o.sp.material.opacity = dim ? 0.52 : 1; o.ring.material.color.set(fcol); o.ring.material.opacity = dim ? 0.4 : 0.78;
      // 상태: 머리 위 딱지 + 소용돌이. 혼란이면 tick 에서 좌우로 비틀거리게 한다
      o.stOn = segs.length > 0; o.stK = u.status || '';
      if (!o.stK) o.sp.material.rotation = 0;
      if (o.stOn) { drawChips(o.st, segs); o.stY = o.sp.userData.top * 0.97; o.st.sp.position.set(0.06, o.stY, 0); }
      o.sw.visible = !!o.stK;
      if (o.stK) { o.sw.material.color.set(ST_COL[o.stK] || ST_COL.confuse); o.sw.scale.set(1.18, 1.18, 1); o.sw.position.set(0.02, o.sp.userData.top * 0.72, 0); }
      o.lab.sp.position.set(0, -0.16, 0);
      var mark = cpU ? corpsMark(cpU) + ' ' : ((!u.status && u.dest >= 0) ? '▸ ' : ''), lns = [{ t: mark + fmt(u.troops), px: 12, bold: 800, color: '#fbf6ea' }];      // 상태는 머리 위 딱지가 알린다(0.8까지는 여기에 '혼란 ' 글자를 붙였다)
      if (showName) lns.unshift({ t: L.n, px: 10.5, font: FONT_D, bold: 900, color: '#fbf6ea' });
      drawLabel(o.lab, lns, dim ? mixHex(fcol, '#8d877b', 0.6) : shade(fcol, 0.84), isSel ? SEAL : INK, undefined, undefined, fim ? { img: fim, ring: isSel ? SEAL : fcol, dim: dim } : null);      // v0.18: 얼굴 · 이름 · 병력이 한 덩어리
      o.lab.sp.center.set(o.lab.ax, o.lab.ay); o.fcOn = false; o.hasFace = !!fim;
      R3.labelK = 0;
    }
""", """    /* v0.27 이름표의 단계 — 멀리 볼수록 덜 적는다(몰려 있어도 서로 덜 가리게):
         고른 부대  얼굴 · 이름 · 병력(끝자리까지)      가까이(1.15~)  얼굴 · 이름 · 줄인 병력(7.6만)
         중간(0.6~)  얼굴 · 줄인 병력                    멀리(~0.6)     한 자리 병력(7만)만 */
    var showName = isSel || R3.nameZoom, fim = (isSel || R3.faceZoom) ? porImg(L.por) : null, mineU = u.f === G.player;
    var segs = statusSegs(u, !showName);
    var cpU = unitCorps(u);
    var foc = (!selU0 || isSel || focK[u.id] || hdist(u.c, u.r, selU0.c, selU0.r) > 3) ? 1 : 0, starve = mineU && u.food <= 0;
    sig = (cpU ? cpU.n : '') + '|' + u.f + '|' + u.type + '|' + Math.round(u.troops / 10) + '|' + (mineU && u.done) + '|' + segs.map(function (g) { return g.t; }).join('+') + '|' + isSel + '|' + o.face + '|' + L.n + '|' + (u.dest >= 0) + '|' + showName + '|' + (fim ? 1 : 0) + '|' + (R3.faceZoom ? 1 : 0) + '|' + (starve ? 1 : 0) + '|' + (mineU && u.type === 'trans' && showName ? Math.round((u.gold || 0) / 100) + '/' + Math.round(u.food / 100) : '');
    if (sig !== o.sig) {
      o.sig = sig; setSprite(o.sp, key, UNIT_W, o.face < 0);
      var dim = mineU && u.done;
      o.sp.material.opacity = dim ? 0.52 : 1; o.ring.material.color.set(fcol); o.ring.material.opacity = dim ? 0.4 : 0.78;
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
""")
f.rep("""function syncScene() {
  if (!G || !R3.ready) return;
  if (!UI.busy && !UI.play && holdsAny()) holdsFree();           // v0.22: 아무 연출도 없는데 붙잡아 둔 것이 남아 있으면(놓친 것) 푼다
""", """/* v0.27 성의 이름표가 놓이는 자리(성의 위쪽 두 줄)에 부대가 서 있는가 — 있으면 이름표를 이름만 · 작게 */
function baseCrowd(b) {
  var o = b.r & 1, c = b.c, r = b.r, hs = [[c + o - 1, r - 1], [c + o, r - 1], [c - 1, r - 2], [c, r - 2], [c + 1, r - 2]];
  for (var i = 0; i < hs.length; i++) if (hs[i][1] >= 0 && hs[i][0] >= 0 && hs[i][0] < W && UAT[K(hs[i][0], hs[i][1])]) return 1;
  return 0;
}
function syncScene() {
  if (!G || !R3.ready) return;
  if (!UI.busy && !UI.play && holdsAny()) holdsFree();           // v0.22: 아무 연출도 없는데 붙잡아 둔 것이 남아 있으면(놓친 것) 푼다
  if (!UI.play && R3.dhold) R3.dhold = null;                     // v0.27: 재생이 끝났으면 출진 대기도 없다
""")
# 이름표 크기(성: 줄인 것은 더 작게) · 얼굴이 붙는 확대
f.rep("labelSize(bo.lab, lk * (cam.z < 0.3 ? 0.82 : 1)); }", "labelSize(bo.lab, lk * (cam.z < 0.3 ? 0.82 : 1) * (bo.labK || 1)); }")
f.rep("var fzm = cam.z >= 0.5; if (fzm !== R3.faceZoom)", "var fzm = cam.z >= 0.6; if (fzm !== R3.faceZoom)")

# ---------- 28 · 14 행군 길 ----------
f.rep("""  var mpv = UI.mpath && UI.mpath.path ? UI.mpath.path : null;      // v0.18: 고른 부대가 행군(또는 공격 명령) 중이면 갈 길을 보여 준다
  if (mpv) for (i = 0; i < mpv.length; i++) ovPut(mpv[i], [47, 79, 111], 96);
  var su = selUnit();
  if (su && UI.rc && !UI.busy) {
    for (var ks in UI.rc.stop) { k = +ks; if (BAT[k] !== undefined) ovPut(k, [176, 124, 34], 170); else ovPut(k, [47, 79, 111], 122); }
""", """  var su = selUnit();
  if (su && UI.rc && !UI.busy) {
    for (var ks in UI.rc.stop) { k = +ks; if (BAT[k] !== undefined) ovPut(k, [176, 124, 34], 170); else ovPut(k, [47, 79, 111], 122); }
  }
  /* v0.18: 고른 부대가 행군(또는 공격 명령) 중이면 갈 길을 보여 준다.
     v0.27: 이동 가능 칸(파랑) · 빈 부지와 들어갈 성(황토)과 가려지게 보랏빛으로 — 이번 턴에 실제로 가는 데까지는 실선(투명도 104), 그 뒤는 점선(100). 다른 부대가 선 칸(막힌 곳)은 붉게. 셰이더가 이 두 값을 알아본다 */
  var mpv = UI.mpath && UI.mpath.path ? UI.mpath.path : null, mnow = mpv && UI.mpath.now >= 0 ? UI.mpath.now : -1, mblk = mpv && UI.mpath.blk >= 0 ? UI.mpath.blk : -1;
  if (mpv) for (i = 0; i < mpv.length; i++) ovPut(mpv[i], i === mblk ? [181, 51, 42] : [112, 74, 138], i <= mnow ? 104 : 100);
  pmarkSync();
  if (su && UI.rc && !UI.busy) {
""")
f.rep("""  '  vec2 dd = abs(p - vec2(SQ3 * (xr + zr * 0.5), 1.5 * zr));',""", """  '  vec2 pc = p - vec2(SQ3 * (xr + zr * 0.5), 1.5 * zr); vec2 dd = abs(pc);',""")
f.rep("""  '      float edge = 1.0 - smoothstep(0.03, 0.06 + aa * 2.0, e);',
  '      col = mix(col, ov.rgb, ov.a * (0.34 + 0.66 * edge));',""", """  '      float edge = 1.0 - smoothstep(0.03, 0.06 + aa * 2.0, e); float a255 = ov.a * 255.0;',
  '      if (abs(a255 - 100.0) < 1.5) col = mix(col, ov.rgb, 0.15 + 0.70 * edge * step(0.5, fract(atan(pc.y, pc.x) * 1.9098593)));',   // v0.27 행군 길(다음 턴부터): 옅은 바탕 + 점선 테두리(한 바퀴에 열두 토막)
  '      else if (abs(a255 - 104.0) < 1.5) col = mix(col, ov.rgb, 0.26 + 0.62 * edge);',                                              // 행군 길(이번 턴에 가는 데까지): 실선
  '      else col = mix(col, ov.rgb, ov.a * (0.34 + 0.66 * edge));',""")
# 막힌 칸의 글씨(지도 위 DOM 딱지 하나)
f.rep("""function marksClear() {""", """var PMARK = { k: -1, el: null, p: null };                       // v0.27: 행군 길이 막힌 칸에 붙는 딱지
function pmarkSync() {
  var M = UI.mpath, want = (M && M.path && M.blk >= 0) ? M.path[M.blk] : -1;
  if (PMARK.k === want) return;
  if (PMARK.el) { PMARK.el.remove(); PMARK.el = null; }
  PMARK.k = want;
  if (want < 0) return;
  var c = want % W, el = document.createElement('div'); el.className = 'mk blk'; el.textContent = M.blkT || '길이 막힘'; el.style.opacity = 0;
  $('fx').appendChild(el); PMARK.el = el; PMARK.p = hexPos(c, (want - c) / W); UI.render = true;
}
function marksClear() {""")
f.rep("""  requestAnimationFrame(tick);
}
""", """  if (PMARK.el) { var pm = w2s(PMARK.p[0], PMARK.p[1] + 0.05, PMARK.p[2]); if (!pm) PMARK.el.style.opacity = 0; else { PMARK.el.style.opacity = 1; PMARK.el.style.transform = 'translate(-50%,-50%) translate(' + pm[0].toFixed(1) + 'px,' + (pm[1] - 30).toFixed(1) + 'px)'; } }
  requestAnimationFrame(tick);
}
""")

# ---------- 12 떠나는 순간의 상태 표시 ----------
f.rep("""  sfxMove(mtype, dur);
""", """  sfxMove(mtype, dur);
  /* v0.27: 떠나는 순간 상태 표시를 먼저 고친다 — '불길' 딱지는 칸의 것이라 따라가지 않고, 혼란은 풀려야 움직일 수 있으므로 걷는다(위보로 물러나는 부대만 딱지를 단 채 간다).
     0.26 까지는 연출이 끝날 때까지 떠나기 전의 딱지 · 소용돌이 · 비틀거림을 단 채로 움직였다 */
  if (o.stOn || o.stK) {
    var uSt = UMAP[vis.id], wasK = o.stK, rum = !!(uSt && uSt.status === 'rumor');
    stApply(o, rum ? statusSegs(uSt, !R3.nameZoom).filter(function (g) { return g.bg !== ST_COL.fire; }) : [], rum ? 'rumor' : '');
    if (wasK && !rum) floatText(from[0], from[1], statusName(wasK) + ' 풀림', ST_COL[wasK] || INK, 0, false, -18);
  }
""")

# ---------- 5 · 24④ 고르기: 이름표 · 겹친 곳 차례로 · 길게 누르기 ----------
a = f.s.index('function pickAt(sx, sy) {'); b = f.s.index('function initInput() {')
f.s = f.s[:a] + """/* 화면의 한 점에서 고를 칸.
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
""" + f.s[b:]
f.rep("""    PT[e.pointerId] = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now(), moved: false };
    var a = ptList();
""", """    PT[e.pointerId] = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now(), moved: false };
    var a = ptList();
    clearTimeout(holdT);                                         // v0.27: 길게 누르면(0.55초) 그 둘레의 부대 · 거점 목록
    if (a.length === 1) { var hid = e.pointerId; holdT = setTimeout(function () {
      var hp = PT[hid]; if (!hp || hp.moved || ptList().length !== 1 || !R3 || !R3.ready || !G || UI.play || UI.busy || typeof onHold !== 'function') return;
      var hr = cv.getBoundingClientRect(); if (onHold(hp.x - hr.left, hp.y - hr.top)) { hp.moved = true; hp.held = true; }
    }, 550); }
""")
f.rep("""function initInput() {
""", """var holdT = 0;
function initInput() {
""")
f.save()

# ---------- 35 출진 대기(재생 쪽) · 14 행군 길의 '이번 턴' · 길게 누른 목록 ----------
p = F('src/ui_panels.js')
p.rep("""      for (i = 0; i < show.length; i++) holdEv(show[i]);         // 보여 줄 때까지 그림을 지금 모습 그대로 둔다(v0.22: 보여 주지 않을 것은 붙잡지 않는다 — 풀어 줄 장면이 없다)
""", """      for (i = 0; i < show.length; i++) holdEv(show[i]);         // 보여 줄 때까지 그림을 지금 모습 그대로 둔다(v0.22: 보여 주지 않을 것은 붙잡지 않는다 — 풀어 줄 장면이 없다)
      for (i = 0; i < show.length; i++) if (show[i].t === 'deploy' && R3 && !R3.units[show[i].id]) { R3.dhold = R3.dhold || {}; R3.dhold[show[i].id] = [show[i].c, show[i].r]; }      // v0.27: 출진 장면 전에 다른 장면(모아 둔 이동)이 먼저 나와도 새 부대가 미리 서 있지 않게 — syncScene 이 숨긴 채로 만든다
""")
p.rep("""function clearAnimFlags() { if (!R3) return; for (var id in R3.units) {""", """function clearAnimFlags() { if (!R3) return; R3.dhold = null; for (var id in R3.units) {""")
p.rep("""function mpathOf(u) { UI.mpath = (u && u.f === G.player && UMAP[u.id] && u.dest >= 0) ? { id: u.id, path: marchPath(u, u.dest) } : null; if (UI.mpath && !UI.mpath.path) UI.mpath = null; }
""", """function mpathOf(u) {
  UI.mpath = (u && u.f === G.player && UMAP[u.id] && u.dest >= 0) ? { id: u.id, path: marchPath(u, u.dest), now: -1, blk: -1, blkT: '' } : null;
  if (UI.mpath && !UI.mpath.path) UI.mpath = null;
  if (UI.mpath) marchSpan(u, UI.mpath);
}
/* v0.27: 길(M.path)에서 이번 턴에 실제로 가는 데(M.now — unitMarch 와 같은 셈: 이동 범위 안에서 멈출 수 있는 가장 먼 칸)와 다른 세력의 부대가 서 있는 첫 칸(M.blk).
   0.26 까지는 길 전체를 한 가지로 칠해, 적 곁(ZOC)에서 멈추거나 적이 막고 선 길도 그대로 갈 수 있는 것처럼 보였다 */
function marchSpan(u, M) {
  var p = M.path, i;
  for (i = 0; i < p.length; i++) { var ou = UAT[p[i]]; if (ou && ou.f !== u.f) { M.blk = i; M.blkT = pactOn(u.f, ou.f) ? '길이 막힘' : '적에게 막힘'; break; } }
  if (u.done) return;
  var rc = (UI.rc && UI.sel && UI.sel.kind === 'unit' && UI.sel.id === u.id) ? UI.rc : unitReach(u);
  for (i = 0; i < p.length; i++) if (rc.stop[p[i]] && (BAT[p[i]] === undefined ? !G.fires[p[i]] : i === p.length - 1)) M.now = i;
}
/* v0.27: 지도를 길게 눌렀다 — 그 둘레(2칸)에 부대 · 거점이 둘 넘게 있으면 목록으로. 고르면 그리로 간다. 돌려주는 값: 목록을 띄웠는가 */
function onHold(sx, sy) {
  if (MODAL || UI.busy || UI.play || !G || G.over || typeof pickNear !== 'function') return false;
  var N = pickNear(sx, sy); if (N.units.length + N.bases.length < 2) return false;
  showDialog({
    render: function () {
      var h = dlgHead('이 둘레의 부대 · 거점') + '<div class="dlg-b"><div class="rows">';
      N.bases.forEach(function (b) { h += '<button class="row" type="button" data-a="hb" data-v="' + b.id + '">' + thumb(b.kind === 'gate' ? 'gate' : 'city_' + b.sz) + '<span class="mid"><span class="nm">' + b.n + ' <em>' + SIZE_NAME[b.sz] + '</em>' + (b.owner >= 0 && b.owner !== G.player ? ' ' + facChip(b.owner) : '') + '</span><span class="ds">' + (b.owner < 0 ? '주인 없음' : (b.owner === G.player ? '내 거점' : facName(b.owner) + '군')) + '</span></span><span class="rt"><b>' + fmt(b.troops) + '</b></span></button>'; });
      N.units.forEach(function (u) { h += unitRow(u); });
      return h + '</div></div>';
    },
    on: {
      hb: function (el) { var b = G.bases[+el.getAttribute('data-v')]; closeDialog(); if (b) gotoBase(b); },
      u: function (el) { var u = UMAP[+el.getAttribute('data-v')]; closeDialog(); if (u) gotoUnit(u); }
    }
  });
  return true;
}
""")
p.save()

c = F('src/style.css')
c.s += """
/* v0.27 행군 길이 막힌 칸의 딱지 · 길게 눌러 본 목록 */
.mk.blk { padding: 2px 7px 3px; background: var(--seal); color: #fbf6ea; font: 800 11px var(--font-body); border-radius: 3px; box-shadow: 0 0 0 1.5px #f4efe3, 0 2px 6px #1b1a1855; }
"""
c.save()
print('s3 ok')
