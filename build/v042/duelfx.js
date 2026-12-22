/* 삼국지 천하도 — 대결의 무대(v0.42): 말을 탄 두 장수가 마주 달려와 싸우고(일기토), 두 사람이 마주 서서 다툰다(설전).
   (12-18 17:07) "일기토와 설전 그래픽의 완성도를 높이고 실제로 싸우는 애니메이션이 들어가면 좋겠다."
   규칙은 core.js(duelStep …), 화면의 틀과 단추는 duel.js, 여기는 그림판(canvas) 하나에 배경 · 두 사람 · 먼지 · 불꽃 · 먹을 그린다.

   그림은 duel/ 폴더의 낱장 묶음(webp) — 겨루는 두 사람의 것만 그때 받는다. 차림표는 src/duelart.js 의 DUEL_ART(tools/duel42_make.py 가 만든다):
     DUEL_ART = { dir, ver, bg: { duel, talk }, sets: { spear: { src, h(사람과 말의 키, 화소), tint(1 = 붉은빛을 세력의 빛으로), clips: { run: { ms, hit, loop, f: [[x, y, w, h, 발에서 왼쪽, 발에서 위], …] }, … } } } }
     f 의 뒤 두 값은 기준점(두 발의 가운데)에서 그림의 왼쪽 위까지의 거리다. hit 는 그 동작이 닿는 칸.
   그림을 받지 못하면(인터넷이 끊김) 초상 카드가 같은 움직임으로 싸운다.

   dfxOpen(host, S)  무대를 연다 · dfxRound(R, K, T, cb) 한 합을 그린다(cb.hit = 부딪치는 순간 · cb.end = 다 끝난 뒤) · dfxFinish(S) 끝난 뒤의 자세 · dfxClose() */
var DFX = null, DFX_IMG = {}, DFX_CALM = false;
try { DFX_CALM = matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { /* */ }
var DFX_K = { stand: 0.2, meet: 0.41, tall: 0.42, wait: 2600 };      // stand 떨어져 선 자리(폭의 몫) · meet 맞붙을 때 가운데에서 떨어진 거리(키의 몫) · tall 키(폭의 몫) · wait 그림을 기다리는 가장 긴 시간(ms)

/* 그림 한 장: 한 번만 받는다. st 0 받는 중 · 1 받음 · -1 못 받음 */
function dfxImg(name) {
  var c = DFX_IMG[name]; if (c && c.st >= 0) { c.at = Date.now(); return c; }
  c = DFX_IMG[name] = { st: 0, im: new Image(), at: Date.now() };
  c.im.onload = function () { c.st = 1; }; c.im.onerror = function () { c.st = -1; };
  c.im.src = DUEL_ART.dir + name; return c;
}
/* 곧 겨룰 것 같으면 미리 받아 둔다(데이터 아끼기를 켠 폰에서는 받지 않는다) */
function dfxWarm(a, b, kind) {
  try { if (navigator.connection && navigator.connection.saveData) return; } catch (e) { /* */ }
  [a, b].forEach(function (o) { var s = DUEL_ART.sets[dfxSkin(o, kind)]; if (s) dfxImg(s.src); }); dfxImg(DUEL_ART.bg[kind]);
}
function dfxPrune() { var ks = Object.keys(DFX_IMG).sort(function (x, y) { return DFX_IMG[y].at - DFX_IMG[x].at; }); ks.slice(5).forEach(function (k) { delete DFX_IMG[k]; }); }      // 그림은 다섯 장까지만 들고 있는다
function dfxFem(o) { return typeof voiceKind0 === 'function' && voiceKind0(o) === 'lady'; }
/* 누가 어떤 모습인가: 관우 · 장비 · 여포 · 조운은 제 모습, 나머지는 성별 · 성미 · 이름 번호로 네 갈래 */
function dfxSkin(o, kind) {
  var S = DUEL_ART.sets;
  if (kind === 'talk') return dfxFem(o) ? 'tlady' : ((isLord(o) && o.war >= 60) || o.war > o.int + 8 ? 'tlord' : 'sage');
  if (S[o.por]) return o.por;
  if (dfxFem(o)) return 'lady';
  if ((isLord(o) && o.war < 90) || o.int >= o.war) return 'sword';
  return o.id % 2 ? 'spear' : 'glaive';
}
/* 붉은 깃 · 띠를 세력의 빛으로: 받은 그림을 그림판에 옮기며 한 번만 물들인다(파일로 연 판에서는 화소를 읽을 수 없다 — 그때는 붉은 그대로) */
function dfxTint(im, col) {
  var cv = document.createElement('canvas'); cv.width = im.naturalWidth; cv.height = im.naturalHeight;
  var x = cv.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0);
  try {
    var n = parseInt(col.slice(1), 16), R = n >> 16, Gg = n >> 8 & 255, B = n & 255, step = 256;
    for (var y = 0; y < cv.height; y += step) {
      var h = Math.min(step, cv.height - y), d = x.getImageData(0, y, cv.width, h), p = d.data, i, L;
      for (i = 0; i < p.length; i += 4) if (p[i + 3] > 8 && p[i] > 88 && p[i] - p[i + 1] > 46 && p[i] - p[i + 2] > 46) {
        L = (p[i] * 0.5 + p[i + 1] * 0.32 + p[i + 2] * 0.18) / 138; var q = 26 * L; p[i] = Math.min(255, R * 0.86 * L + q); p[i + 1] = Math.min(255, Gg * 0.86 * L + q); p[i + 2] = Math.min(255, B * 0.86 * L + q);      // 밝기는 그림의 것, 빛깔은 세력의 것(먹빛을 조금 섞는다)
      }
      x.putImageData(d, 0, y);
    }
  } catch (e) { /* */ }
  return cv;
}
function dfxActor(side, o, kind) {
  var skin = dfxSkin(o, kind), set = DUEL_ART.sets[skin] || DUEL_ART.sets[kind === 'talk' ? 'sage' : 'spear'], A = { side: side, o: o, skin: skin, set: set, src: null, dir: side === 'a' ? 1 : -1, x: side === 'a' ? -0.25 : 1.25, clip: 'idle', ft: 0, spd: 1, rev: false, hold: false, after: null, flash: 0, lift: 0, tilt: 0, alpha: 1, seed: side === 'a' ? 0 : 1.7, card: null, col: o.f >= 0 && G.factions[o.f] ? G.factions[o.f].color : '#b3261e' };
  A.img = dfxImg(set.src);
  return A;
}
function dfxOpen(host, S) {
  dfxClose();
  var cv = document.createElement('canvas'); cv.id = 'duCv'; cv.setAttribute('aria-hidden', 'true'); host.insertBefore(cv, host.firstChild);
  var kind = S.kind === 'talk' ? 'talk' : 'duel';
  DFX = { cv: cv, x: cv.getContext('2d'), host: host, kind: kind, W: 0, H: 0, dpr: 1, t: 0, last: 0, ts: 1, a: dfxActor('a', off(S.a.id), kind), d: dfxActor('d', off(S.d.id), kind), bg: dfxImg(DUEL_ART.bg[kind]), cam: { x: 0.5, z: 1 }, shake: 0, parts: [], arcs: [], words: [], tw: [], cut: null, flags: null, raf: 0, begun: false, born: Date.now(), gen: 0, freeze: 0, white: 0, top: 'a', font: 'serif' };
  dfxSize(); DFX.raf = requestAnimationFrame(dfxTick);
}
function dfxClose() { if (!DFX) return; cancelAnimationFrame(DFX.raf); if (DFX.cv.parentNode) DFX.cv.parentNode.removeChild(DFX.cv); DFX = null; dfxPrune(); }
/* 그림이 다 왔는가(못 받는 것이 정해져도 '왔다') */
function dfxReady() { if (!DFX) return true; if (Date.now() - DFX.born > DFX_K.wait) return true; return [DFX.a.img, DFX.d.img, DFX.bg].every(function (c) { return c.st !== 0; }); }
function dfxSize() {
  var D = DFX, r = D.host.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2.5), W = Math.max(40, Math.round(r.width)), H = Math.max(40, Math.round(r.height));
  if (W === D.W && H === D.H && dpr === D.dpr) return;
  D.W = W; D.H = H; D.dpr = dpr; D.cv.width = Math.round(W * dpr); D.cv.height = Math.round(H * dpr);
}
function dfxTall() { var D = DFX; return Math.min(D.H * 0.6, D.W * DFX_K.tall) * (D.kind === 'talk' ? 1.18 : 1); }      // 사람과 말의 키(화면 화소)
function dfxClip(A) { return A.set.clips[A.clip] || A.set.clips.idle; }
function dfxDur(A, name) { var c = A.set.clips[name] || A.set.clips.idle; return c.f.length * c.ms; }
function dfxClipAt(A, name, i) { return i * (A.set.clips[name] || A.set.clips.idle).ms; }
function dfxHitAt(A, name) { var c = A.set.clips[name] || A.set.clips.idle; return (c.hit === undefined ? Math.floor(c.f.length * 0.6) : c.hit) * c.ms; }      // 그 동작이 시작해서 닿을 때까지(ms)
function dfxPlay(A, name, o) { o = o || {}; A.clip = A.set.clips[name] ? name : 'idle'; A.ft = o.from || 0; A.spd = o.spd || 1; A.rev = !!o.rev; A.hold = !!o.hold; A.after = o.after || null; }
function dfxTween(obj, k, to, ms, ease) { var D = DFX; D.tw = D.tw.filter(function (t) { return !(t.o === obj && t.k === k); }); D.tw.push({ o: obj, k: k, a: obj[k], b: to, t: 0, d: Math.max(1, ms), e: ease || 'io' }); }
var DFX_EASE = { io: function (p) { return p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2; }, in: function (p) { return p * p; }, out: function (p) { return 1 - (1 - p) * (1 - p); }, back: function (p) { return 1 + 2.2 * Math.pow(p - 1, 3) + 1.2 * Math.pow(p - 1, 2); } };

/* ---------- 한 칸 ---------- */
function dfxTick(now) {
  var D = DFX; if (!D) return;
  D.raf = requestAnimationFrame(dfxTick);
  var dt = Math.min(60, D.last ? now - D.last : 16); D.last = now;
  dfxSize();
  if (D.freeze > 0) { D.freeze -= dt; dt = 0; }                        // 부딪치는 순간 잠깐 멎는다
  D.t += dt;
  D.tw = D.tw.filter(function (t) { t.t += dt; var p = Math.min(1, t.t / t.d); t.o[t.k] = t.a + (t.b - t.a) * DFX_EASE[t.e](p); return p < 1; });
  ['a', 'd'].forEach(function (s) {
    var A = D[s], c = dfxClip(A), n = c.f.length; A.ft += dt * A.spd; A.flash = Math.max(0, A.flash - dt / 260);
    if (!c.loop && A.ft >= n * c.ms) { A.ft = n * c.ms - 1; if (!A.hold) { var f = A.after; A.after = null; if (f) f(); else dfxPlay(A, 'idle'); } }
    if (A.clip === 'run' && dt && D.kind === 'duel') { A.dust = (A.dust || 0) + dt; if (A.dust > 70) { A.dust = 0; dfxDust(A, 1); } }
  });
  D.shake = Math.max(0, D.shake - dt / 320);
  dfxDraw();
}
function dfxCamX(v) { return DFX.W / 2 + (v - DFX.cam.x) * DFX.W * DFX.cam.z; }
function dfxGround() { return DFX.H * (DFX.kind === 'talk' ? 0.9 : 0.86); }
function dfxDraw() {
  var D = DFX, x = D.x, W = D.W, H = D.H, sx = 0, sy = 0;
  x.setTransform(D.dpr, 0, 0, D.dpr, 0, 0); x.clearRect(0, 0, W, H);
  if (D.shake > 0 && !DFX_CALM) { sx = Math.sin(D.t * 0.11) * 7 * D.shake; sy = Math.cos(D.t * 0.13) * 4 * D.shake; }
  x.save(); x.translate(sx, sy);
  dfxBack(x, W, H);
  // 먼저 맞는 쪽을, 그 위에 치는 쪽을 그린다
  var first = D.top === 'a' ? 'd' : 'a'; dfxShadow(x, D[first]); dfxShadow(x, D[first === 'a' ? 'd' : 'a']);
  dfxParts(x, 0); dfxMan(x, D[first]); dfxMan(x, D[first === 'a' ? 'd' : 'a']); dfxParts(x, 1); dfxArcs(x); dfxWords(x);
  x.restore();
  if (D.cut) dfxCutDraw(x, W, H);
  if (D.white > 0) { x.fillStyle = 'rgba(255,253,246,' + Math.min(0.85, D.white) + ')'; x.fillRect(0, 0, W, H); D.white -= 0.07; }
}
function dfxBack(x, W, H) {
  var D = DFX, im = D.bg.im, g = dfxGround();
  x.fillStyle = '#f1ebdc'; x.fillRect(-12, -12, W + 24, H + 24);
  if (D.bg.st === 1) {
    var z = 1 + (D.cam.z - 1) * 0.55, h = H * 1.16 * z, w = h * im.naturalWidth / im.naturalHeight; if (w < W * 1.3) { w = W * 1.3; h = w * im.naturalHeight / im.naturalWidth; }
    var px = W / 2 - w * (0.5 + (D.cam.x - 0.5) * 0.4), py = g - h * (D.kind === 'talk' ? 0.86 : 0.8);
    x.drawImage(im, px, Math.min(0, py), w, h);
  }
  if (D.kind === 'duel') dfxFlags(x, W, H);
  var gr = x.createLinearGradient(0, H * 0.8, 0, H); gr.addColorStop(0, 'rgba(27,26,24,0)'); gr.addColorStop(1, 'rgba(27,26,24,.16)'); x.fillStyle = gr; x.fillRect(-12, H * 0.8, W + 24, H * 0.2 + 12);
}
/* 양쪽 진영의 깃발(세력의 빛) */
function dfxFlags(x, W, H) {
  var D = DFX, base = dfxGround() - H * 0.24, z = D.cam.z;
  [['a', 0.02, 1], ['a', 0.13, 0.8], ['a', 0.215, 0.62], ['d', 0.98, 1], ['d', 0.87, 0.8], ['d', 0.785, 0.62]].forEach(function (f, k) {
    var X = W / 2 + (f[1] - 0.5 - (D.cam.x - 0.5) * 0.7) * W * (1 + (z - 1) * 0.7), s = H * 0.21 * f[2] * (1 + (z - 1) * 0.6), b = base + (f[2] - 0.6) * H * 0.1, dir = f[0] === 'a' ? 1 : -1, i, n = 9, fw = s * 0.52, fh = s * 0.4;
    x.strokeStyle = 'rgba(27,26,24,.75)'; x.lineWidth = Math.max(1, s * 0.022); x.beginPath(); x.moveTo(X, b); x.lineTo(X, b - s); x.stroke();
    function wy(q) { return Math.sin(D.t * 0.005 + q * 4.2 + k * 1.9) * s * 0.035 * (0.25 + q); }
    x.beginPath(); for (i = 0; i <= n; i++) x.lineTo(X + dir * fw * i / n, b - s * 0.97 + wy(i / n)); for (i = n; i >= 0; i--) x.lineTo(X + dir * fw * (i / n - (i === n ? 0.08 : 0)), b - s * 0.97 + fh * (1 - 0.12 * i / n) + wy(i / n + 0.15)); x.closePath();
    x.globalAlpha = 0.34 + 0.4 * f[2]; x.fillStyle = D[f[0]].col; x.fill(); x.globalAlpha = 0.6; x.strokeStyle = '#1b1a18'; x.lineWidth = Math.max(0.8, s * 0.014); x.stroke(); x.globalAlpha = 1;
  });
}
function dfxShadow(x, A) {
  var t = dfxTall() * DFX.cam.z, X = dfxCamX(A.x), g = dfxGround(), wide = DFX.kind === 'talk' ? 0.3 : 0.5;
  x.save(); x.translate(X, g); x.scale(1, 0.13); var r = t * wide, gr = x.createRadialGradient(0, 0, r * 0.1, 0, 0, r); gr.addColorStop(0, 'rgba(27,26,24,' + 0.42 * A.alpha + ')'); gr.addColorStop(1, 'rgba(27,26,24,0)'); x.fillStyle = gr; x.beginPath(); x.arc(0, 0, r, 0, 7); x.fill(); x.restore();
}
function dfxMan(x, A) {
  var D = DFX, t = dfxTall() * D.cam.z, X = dfxCamX(A.x), g = dfxGround() + (D.cam.z - 1) * D.H * 0.06 + (D.kind === 'duel' ? (D.top === A.side ? t * 0.035 : -t * 0.02) : 0), c = dfxClip(A), n = c.f.length, i = Math.floor(A.ft / c.ms);
  i = c.loop ? ((i % n) + n) % n : Math.min(n - 1, i); if (A.rev) i = n - 1 - i;
  if (A.img.st === 1 && !A.src) A.src = A.set.tint ? dfxTint(A.img.im, A.col) : A.img.im;
  x.save(); x.globalAlpha = A.alpha; x.translate(X, g - A.lift * t); x.scale(A.dir, 1); if (A.tilt) x.rotate(A.tilt);
  if (A.src) {
    var f = c.f[i], k = t / A.set.h, br = A.clip === 'idle' ? 1 + Math.sin(D.t * 0.0032 + A.seed) * 0.007 : 1;
    x.scale(k, k * br); x.drawImage(A.src, f[0], f[1], f[2], f[3], f[4], f[5], f[2], f[3]);
    if (A.flash > 0) { x.globalCompositeOperation = 'source-atop'; x.globalCompositeOperation = 'lighter'; x.globalAlpha = A.flash * 0.55; x.drawImage(A.src, f[0], f[1], f[2], f[3], f[4], f[5], f[2], f[3]); }
  } else dfxCard(x, A, t, i / Math.max(1, n - 1));
  x.restore();
}
/* 그림을 받지 못했을 때: 초상 카드가 대신 싸운다 */
function dfxCard(x, A, t, p) {
  var u = sceneUrl(A.o.por) || POR_URL[A.o.por] || '', h = t * 1.25, w = h * 0.75, dx = 0, dy = 0, r = 0;
  if (!A.card || A.card.u !== u) { A.card = { u: u, im: new Image() }; if (u) A.card.im.src = u; }
  if (A.clip === 'run') { dy = -Math.abs(Math.sin(DFX.t * 0.014)) * t * 0.09; r = Math.sin(DFX.t * 0.014) * 0.05; }
  else if (A.clip === 'atk' || A.clip === 'say1') { dx = Math.sin(p * Math.PI) * t * 0.34; r = Math.sin(p * Math.PI) * 0.16; }
  else if (A.clip === 'sp' || A.clip === 'say2') { dy = -Math.sin(p * Math.PI) * t * 0.22; r = (p < 0.5 ? -p : p - 1) * 0.6 + (p > 0.6 ? 0.2 : 0); }
  else if (A.clip === 'hit') { dx = -Math.sin(p * Math.PI) * t * 0.2; r = -Math.sin(p * Math.PI) * 0.22; }
  else if (A.clip === 'fall') { r = -p * 1.35; dy = p * t * 0.08; }
  x.translate(dx, dy); x.rotate(r); x.fillStyle = '#fffdf6'; x.fillRect(-w / 2, -h, w, h);
  if (A.card.im.complete && A.card.im.naturalWidth) { x.save(); x.scale(A.dir, 1); var iw = A.card.im.naturalWidth, ih = A.card.im.naturalHeight, sh = Math.min(ih, iw / 0.75); x.drawImage(A.card.im, 0, 0, iw, sh, -w / 2, -h, w, h); x.restore(); }
  x.lineWidth = 2; x.strokeStyle = '#1b1a18'; x.strokeRect(-w / 2, -h, w, h); x.fillStyle = A.col; x.fillRect(-w / 2, -5, w, 5);
}
/* ---------- 먼지 · 불꽃 · 먹방울 · 칼자국 · 글자 ---------- */
function dfxDust(A, n) { var D = DFX, t = dfxTall(); for (var i = 0; i < n; i++) D.parts.push({ k: 'dust', x: A.x - A.dir * (0.05 + Math.random() * 0.3) * t / D.W, y: -Math.random() * 3, vx: -A.dir * (0.01 + Math.random() * 0.03) / 1000, vy: -(6 + Math.random() * 16) / 1000, r: t * (0.05 + Math.random() * 0.07), life: 520 + Math.random() * 380, t: 0, z: 0 }); }
function dfxSpark(px, up, n, ink) {                                    // px 폭의 몫 · up 땅에서 위로(키의 몫)
  var D = DFX, t = dfxTall(); if (DFX_CALM) n = Math.ceil(n / 3);
  for (var i = 0; i < n; i++) { var a = Math.random() * 6.283, v = 0.4 + Math.random() * 1.2; D.parts.push({ k: ink ? 'ink' : 'spark', x: px, y: -up * t, vx: Math.cos(a) * v * (ink ? 0.32 : 0.55) / 1000, vy: Math.sin(a) * v * (ink ? 150 : 230) / 1000, g: ink ? 0.00055 : 0.0002, r: ink ? 1.4 + Math.random() * t * 0.03 : 1 + Math.random() * 1.6, life: ink ? 380 + Math.random() * 260 : 170 + Math.random() * 220, t: 0, z: 1 }); }
}
function dfxParts(x, z) {
  var D = DFX, dt = D.freeze > 0 ? 0 : 16, g = dfxGround();
  D.parts = D.parts.filter(function (p) {
    if (p.z !== z) return true;
    p.t += dt; if (p.t >= p.life) return false;
    p.x += p.vx * dt; p.vy += (p.g || 0) * dt; p.y += p.vy * dt;
    var X = dfxCamX(p.x), Y = g + p.y * D.cam.z, q = 1 - p.t / p.life;
    if (p.k === 'dust') { var r = p.r * (1.6 - q) * D.cam.z, gr = x.createRadialGradient(X, Y, 0, X, Y, r); gr.addColorStop(0, 'rgba(150,140,118,' + 0.42 * q + ')'); gr.addColorStop(1, 'rgba(150,140,118,0)'); x.fillStyle = gr; x.beginPath(); x.arc(X, Y, r, 0, 7); x.fill(); }
    else if (p.k === 'spark') { x.strokeStyle = 'rgba(' + (Math.random() < 0.5 ? '179,38,30,' : '214,160,60,') + q + ')'; x.lineWidth = p.r; x.beginPath(); x.moveTo(X, Y); x.lineTo(X - p.vx * D.W * 26, Y - p.vy * 26); x.stroke(); }
    else { x.fillStyle = 'rgba(27,26,24,' + Math.min(1, q * 1.6) + ')'; x.beginPath(); x.ellipse(X, Y, p.r * (0.7 + q * 0.6), p.r * 0.8, p.vx * 900, 0, 7); x.fill(); }
    return true;
  });
}
/* 붓으로 그은 칼자국: 맞는 사람 위를 비스듬히 지난다 */
function dfxArc(px, up, dir, big, col, line) { DFX.arcs.push({ x: px, up: up, dir: dir, big: big, col: col, line: line, t: 0, d: big ? 400 : 260 }); }
function dfxArcs(x) {
  var D = DFX, t = dfxTall() * D.cam.z, g = dfxGround();
  D.arcs = D.arcs.filter(function (a) {
    a.t += D.freeze > 0 ? 5 : 16; var p = a.t / a.d; if (p >= 1) return false;
    var X = dfxCamX(a.x), Y = g - a.up * t, R = t * (a.big ? 0.5 : 0.36), sweep = Math.min(1, p / 0.42), fade = p < 0.45 ? 1 : 1 - (p - 0.45) / 0.55, i, n = 16;
    x.save(); x.translate(X, Y); x.scale(a.dir, 1);
    if (a.line) {                                                       // 창끝이 지나간 줄
      var L0 = t * 0.95, hd = -L0 * 0.72 + L0 * 1.25 * Math.min(1, p / 0.35), th0 = t * 0.03 * fade; x.rotate(-0.04);
      [['#1b1a18', 1.7, 0.7], [a.col, 1, 0.95]].forEach(function (q) { x.globalAlpha = fade * q[2]; x.fillStyle = q[0]; x.beginPath(); x.moveTo(hd - L0, 0); x.quadraticCurveTo(hd - L0 * 0.3, -th0 * q[1], hd, 0); x.quadraticCurveTo(hd - L0 * 0.3, th0 * q[1], hd - L0, 0); x.fill(); });
      x.restore(); return true;
    }
    x.rotate(-0.5);
    [[1, a.col, 1], [0.86, '#1b1a18', 0.8]].forEach(function (L) {
      x.beginPath();
      for (i = 0; i <= n; i++) { var u = i / n * sweep, th = -1 + u * 1.9; x.lineTo(Math.cos(th) * R * L[0], Math.sin(th) * R * L[0]); }
      for (i = n; i >= 0; i--) { var u2 = i / n * sweep, th2 = -1 + u2 * 1.9, th3 = Math.sin(u2 * Math.PI) * R * (a.big ? 0.17 : 0.11) * L[2]; x.lineTo(Math.cos(th2) * (R * L[0] - th3), Math.sin(th2) * (R * L[0] - th3)); }
      x.closePath(); x.globalAlpha = fade * (L[1] === '#1b1a18' ? 0.75 : 0.95); x.fillStyle = L[1]; x.fill();
    });
    x.restore(); return true;
  });
}
/* 설전의 말: 붓글씨 한 글자가 날아가 부딪친다 */
function dfxWord(ch, from, col) { var w = { ch: ch, x: from.x + from.dir * 0.09, up: from.set.mouth || 0.86, s: 0.3, a: 1, r: -0.12 * from.dir, col: col, dead: false, dir: from.dir }; DFX.words.push(w); return w; }
function dfxWords(x) {
  var D = DFX, t = dfxTall() * D.cam.z, g = dfxGround();
  D.words = D.words.filter(function (w) {
    if (w.dead) return false;
    var X = dfxCamX(w.x), Y = g - w.up * t, z = t * 0.4 * w.s;
    x.save(); x.translate(X, Y); x.rotate(w.r); x.globalAlpha = Math.max(0, w.a); x.textAlign = 'center'; x.textBaseline = 'middle';
    var gw = x.createRadialGradient(0, 0, z * 0.3, 0, 0, z * 0.8); gw.addColorStop(0, 'rgba(250,246,234,.72)'); gw.addColorStop(1, 'rgba(250,246,234,0)'); x.fillStyle = gw; x.beginPath(); x.arc(0, 0, z * 0.8, 0, 7); x.fill();
    x.font = '900 ' + Math.max(6, z) + 'px ' + D.font; x.lineWidth = Math.max(2, z * 0.09); x.strokeStyle = '#fffdf6'; x.strokeText(w.ch, 0, 0); x.fillStyle = w.col; x.fillText(w.ch, 0, 0); x.restore();
    return true;
  });
}
/* 필살: 초상이 비스듬한 띠로 가로지른다 */
function dfxCut(side, ms) { var D = DFX, A = D[side], u = sceneUrl(A.o.por) || POR_URL[A.o.por] || '', c = { side: side, t: 0, d: ms, im: new Image(), last: performance.now() }; if (u) c.im.src = u; D.cut = c; }
function dfxCutDraw(x, W, H) {
  var D = DFX, c = D.cut, now = performance.now(); c.t += now - c.last; c.last = now; var p = c.t / c.d; if (p >= 1) { D.cut = null; return; }
  var A = D[c.side], inn = Math.min(1, p / 0.16), out = p > 0.82 ? (p - 0.82) / 0.18 : 0, h = H * 0.52 * (1 - out), y = H * 0.24 + H * 0.26 * out, sk = H * 0.13 * A.dir;
  x.save(); x.fillStyle = 'rgba(27,26,24,' + 0.42 * inn * (1 - out) + ')'; x.fillRect(0, 0, W, H);
  var slide = (1 - inn) * W * -A.dir; x.translate(slide, 0);
  x.beginPath(); x.moveTo(0, y + sk / 2); x.lineTo(W, y - sk / 2); x.lineTo(W, y + h - sk / 2); x.lineTo(0, y + h + sk / 2); x.closePath(); x.save(); x.clip();
  x.fillStyle = '#f4efe3'; x.fillRect(0, y - H, W, H * 3);
  x.fillStyle = A.col; x.globalAlpha = 0.16; x.fillRect(0, y - H, W, H * 3); x.globalAlpha = 1;
  x.strokeStyle = 'rgba(27,26,24,.5)'; for (var i = 0; i < 13; i++) { var yy = y - H * 0.05 + (i * 47 % 100) / 100 * (h + H * 0.1), xx = ((i * 83 + c.t * 1.5 * A.dir) % (W * 1.6) + W * 1.6) % (W * 1.6) - W * 0.3; x.lineWidth = 1 + i % 3; x.beginPath(); x.moveTo(xx, yy); x.lineTo(xx + W * 0.34, yy - sk * 0.34); x.stroke(); }
  if (c.im.complete && c.im.naturalWidth) { var iw = c.im.naturalWidth, ih = c.im.naturalHeight, w = W * 0.74, hh = w * ih / iw, cx = W * (A.dir > 0 ? 0.42 : 0.58) + (p - 0.5) * W * 0.05 * A.dir; x.globalCompositeOperation = 'multiply'; x.drawImage(c.im, cx - w / 2, y + h * 0.5 - hh * 0.33, w, hh); x.globalCompositeOperation = 'source-over'; }
  x.restore(); x.strokeStyle = '#1b1a18'; x.lineWidth = 3; x.beginPath(); x.moveTo(-4, y + sk / 2); x.lineTo(W + 4, y - sk / 2); x.moveTo(-4, y + h + sk / 2); x.lineTo(W + 4, y + h - sk / 2); x.stroke();
  x.fillStyle = A.col; x.font = '900 ' + Math.round(Math.min(46, W * 0.12)) + 'px ' + D.font; x.textBaseline = 'middle'; x.textAlign = A.dir > 0 ? 'right' : 'left'; x.lineWidth = 6; x.strokeStyle = '#fffdf6'; var tx = A.dir > 0 ? W - 16 : 16, ty = y + h * 0.72; x.strokeText('必殺', tx, ty); x.fillText('必殺', tx, ty); x.restore();
}

/* ---------- 움직임의 차례 ---------- */
function dfxMeet() { return DFX_K.meet * dfxTall() / DFX.W; }         // 맞붙은 두 사람의, 가운데에서의 거리(폭의 몫)
function dfxAt(ms, fn) { var D0 = DFX, g = DFX.gen; setTimeout(function () { if (DFX && DFX === D0 && DFX.gen === g) fn(); }, Math.max(0, Math.round(ms))); }
/* 건너뛰기: 예약해 둔 움직임을 버리고 제자리에 세운다 */
function dfxHalt() { var D = DFX; if (!D) return; D.gen++; D.tw = []; D.cut = null; D.words = []; D.freeze = 0; D.cam.z = 1; D.cam.x = 0.5; ['a', 'd'].forEach(function (s) { D[s].x = s === 'a' ? DFX_K.stand : 1 - DFX_K.stand; D[s].tilt = 0; dfxPlay(D[s], 'idle'); }); }
/* 등장: 화면 밖에서 달려 들어온다 */
function dfxEnter(T) {
  var D = DFX, ms = 900 * T; D.begun = true; D.font = getComputedStyle(D.host).getPropertyValue('--font-display') || 'serif';
  ['a', 'd'].forEach(function (s) { var A = D[s]; if (D.kind === 'duel') { dfxPlay(A, 'run'); dfxTween(A, 'x', s === 'a' ? DFX_K.stand : 1 - DFX_K.stand, ms, 'out'); dfxAt(ms, function () { if (A.clip === 'run') dfxPlay(A, 'idle'); }); } else { A.x = s === 'a' ? -0.05 : 1.05; dfxPlay(A, 'idle'); dfxTween(A, 'x', s === 'a' ? DFX_K.stand + 0.03 : 0.97 - DFX_K.stand, ms * 0.8, 'out'); } });
  if (D.kind === 'duel' && typeof sfxMove === 'function') sfxMove('cav', ms);
  return ms;
}
/* 말에서 떨어지는 사람은 바깥쪽으로 눕는다 — 화면이 그쪽으로 옮겨 가 다 보이게 한다 */
function dfxFollow(l, ms) { if (DFX.kind !== 'duel') return; dfxTween(DFX.cam, 'x', 0.5 + (l === 'd' ? 0.4 : -0.4) * dfxTall() / DFX.W, ms, 'io'); dfxTween(DFX.cam, 'z', 0.84, ms, 'io'); }
function dfxHit(l, big, up) {                                           // l 이 맞는다
  var D = DFX, L = D[l], w = D[l === 'a' ? 'd' : 'a']; D.top = w.side; L.flash = 1; D.freeze = DFX_CALM ? 0 : (big ? 150 : 80); D.shake = big ? 1 : 0.6;
  dfxArc(L.x, up || 0.62, w.dir, big, '#b3261e', !big && w.clip !== 'sp'); dfxSpark(L.x - L.dir * -0.01, up || 0.62, big ? 34 : 18, true); dfxSpark(L.x, up || 0.62, big ? 20 : 10, false); if (big && !DFX_CALM) D.white = 0.6;
}
/* 한 합. T 는 빠르기(1 보통) · cb.hit(언제든 피해가 드러나는 순간) · cb.end */
function dfxRound(R, moves, T, cb, last) { return DFX.kind === 'talk' ? dfxTalk(R, moves, T, cb, last) : dfxFight(R, T, cb, last); }
function dfxFight(R, T, cb, last) {
  var D = DFX, a = D.a, d = D.d, m = dfxMeet(), run = 420 * T, w = R.win, l = w ? (w === 'a' ? 'd' : 'a') : null, W = w ? D[w] : null, L = l ? D[l] : null, mw = w === 'a' ? R.ma : R.md, ml = w === 'a' ? R.md : R.ma, st = DFX_K.stand, spd = 1 / T, ko = last && l, t0 = 0;
  function charge(at, ms) { dfxAt(at, function () { [a, d].forEach(function (A) { dfxPlay(A, 'run', { spd: Math.min(1.6, 1.1 * spd) }); dfxTween(A, 'x', 0.5 - A.dir * m, ms, 'in'); }); dfxTween(D.cam, 'z', DFX_CALM ? 1 : 1.13, ms * 1.1, 'in'); if (typeof sfxMove === 'function') sfxMove('cav', ms); }); }
  function part(at) {                                                    // 갈라선다: 말을 물려 제 자리로
    dfxAt(at, function () { if (!ko) dfxTween(D.cam, 'z', 1, 420 * T, 'io'); [a, d].forEach(function (A) { if (ko && A === L) return; if (ko && A === W) { dfxPlay(A, 'sp', { spd: 0.75 }); return; } dfxPlay(A, 'run', { rev: true, spd: 0.75 * spd }); dfxTween(A, 'x', A.dir > 0 ? st : 1 - st, 460 * T, 'out'); dfxAt(460 * T, function () { if (A.clip === 'run') dfxPlay(A, 'idle'); }); }); });
    dfxAt(at + (ko ? 700 : 480) * T, cb.end);
  }
  function strike(at, big) {                                             // 맞는 순간
    dfxAt(at, function () { dfxHit(l, big); cb.hit(); if (ko) { dfxPlay(L, 'fall', { hold: true, spd: Math.min(1.3, spd) }); dfxFollow(l, 700 * T); } else { dfxPlay(L, 'hit', { spd: spd }); dfxTween(L, 'x', L.x - L.dir * (big ? 0.06 : 0.035), 260 * T, 'out'); } });
    return at + (ko ? Math.min(1500, dfxDur(L, 'fall')) * Math.min(1, T * 1.2) : 420 * T);
  }
  if (R.how === 'rest') {                                                // 둘 다 막는다: 가까이 가서 겨누기만 하다 물러난다
    dfxAt(0, function () { [a, d].forEach(function (A) { dfxPlay(A, 'run', { spd: 0.7 * spd }); dfxTween(A, 'x', 0.5 - A.dir * (m + 0.09), run * 1.1, 'io'); }); });
    dfxAt(run * 1.1, function () { dfxPlay(a, 'def', { hold: true, spd: spd }); dfxPlay(d, 'def', { hold: true, spd: spd }); });
    dfxAt(run * 1.1 + 260 * T, cb.hit); return part(run * 1.1 + 620 * T);
  }
  var spW = w && mw === 'sp' || (R.how === 'clash');
  if (spW && T > 0.7) { t0 = 560; dfxCut(w || 'a', 620); dfxAt(0, function () { D.shake = 0; }); }
  charge(t0, run);
  var tc = t0 + run;                                                       // 부딪치는 때
  function spar(at, A, B, end) {                                           // A 가 치고 B 가 막는다(다치지 않는다) — end 뒤에 다음 동작
    var q = 1.45 * spd, h = dfxHitAt(A, 'atk') / q;
    dfxAt(at, function () { D.top = A.side; dfxPlay(A, 'atk', { spd: q, from: dfxClipAt(A, 'atk', 1) }); dfxTween(A, 'x', 0.5 - A.dir * m * 0.82, h, 'in'); });
    dfxAt(at + h - 150 * T, function () { dfxPlay(B, 'def', { hold: true, spd: 1.5 * spd }); });
    dfxAt(at + h, function () { dfxSpark(0.5 + A.dir * 0.03, 0.74, 16, false); D.shake = 0.32; D.freeze = DFX_CALM ? 0 : 45; dfxTween(B, 'x', 0.5 - B.dir * m * 1.12, 160 * T, 'out'); if (cb.block) cb.block(); });
    dfxAt(at + h + 190 * T, function () { dfxTween(A, 'x', 0.5 - A.dir * m, 160 * T, 'io'); dfxTween(B, 'x', 0.5 - B.dir * m, 160 * T, 'io'); });
    return at + h + end * T;
  }
  if (T > 0.7) { var f1 = R.n % 2 ? a : d, f2 = f1 === a ? d : a; tc = spar(tc, f1, f2, 250); tc = spar(tc, f2, f1, 270); }
  if (R.how === 'both') {
    var off0 = Math.max(dfxHitAt(a, 'atk'), dfxHitAt(d, 'atk')) * T; tc += off0 * 0.45;
    [a, d].forEach(function (A) { dfxAt(tc - dfxHitAt(A, 'atk') * T, function () { dfxPlay(A, 'atk', { spd: spd }); }); });
    dfxAt(tc, function () { dfxHit('a', false); dfxHit('d', false); dfxPlay(a, 'hit', { spd: spd }); dfxPlay(d, 'hit', { spd: spd }); dfxTween(a, 'x', a.x - 0.04, 260 * T, 'out'); dfxTween(d, 'x', d.x + 0.04, 260 * T, 'out'); cb.hit(); });
    if (last && R.hpA <= 0 !== R.hpD <= 0) { var dl = R.hpA <= 0 ? 'a' : 'd'; ko = true; l = dl; L = D[dl]; W = D[dl === 'a' ? 'd' : 'a']; dfxAt(tc + 60, function () { dfxPlay(L, 'fall', { hold: true, spd: Math.min(1.3, spd) }); dfxFollow(l, 700 * T); }); return part(tc + Math.min(1500, dfxDur(L, 'fall')) * Math.min(1, T * 1.2)); }
    return part(tc + 430 * T);
  }
  if (R.how === 'clash') {                                                // 필살과 필살: 맞물려 버티다가 한쪽이 밀린다
    tc += Math.max(dfxHitAt(a, 'sp'), dfxHitAt(d, 'sp')) * T * 0.7;
    [a, d].forEach(function (A) { dfxAt(tc - dfxHitAt(A, 'sp') * T, function () { dfxPlay(A, 'sp', { spd: spd, hold: true }); }); });
    dfxAt(tc, function () { D.freeze = DFX_CALM ? 0 : 200; D.shake = 0.8; dfxSpark(0.5, 0.75, 40, false); D.white = DFX_CALM ? 0 : 0.5; });
    dfxAt(tc + 260 * T, function () { dfxSpark(0.5, 0.75, 24, false); D.shake = 0.7; dfxPlay(W, 'atk', { spd: 1.5 * spd }); });
    return part(strike(tc + 260 * T + dfxHitAt(W, 'atk') * T / 1.5, true) + 60 * T);
  }
  if (mw === 'def') {                                                     // 맹공을 막고 되받아친다
    tc += dfxHitAt(L, 'atk') * T * 0.45;
    dfxAt(tc - dfxHitAt(L, 'atk') * T, function () { dfxPlay(L, 'atk', { spd: spd }); });
    dfxAt(tc - 130 * T, function () { D.top = W.side; dfxPlay(W, 'def', { hold: true, spd: 1.3 * spd }); });
    dfxAt(tc, function () { dfxSpark(W.x + W.dir * 0.07, 0.72, 22, false); D.freeze = DFX_CALM ? 0 : 70; D.shake = 0.4; if (cb.block) cb.block(); });
    dfxAt(tc + 170 * T, function () { dfxPlay(W, 'atk', { spd: 1.35 * spd }); });
    return part(strike(tc + 170 * T + dfxHitAt(W, 'atk') * T / 1.35, false));
  }
  // 맹공이 필살을 앞지르거나, 필살이 방어를 부순다
  var tc0 = tc;
  var cw = mw === 'sp' ? 'sp' : 'atk', cl = ml === 'sp' ? 'sp' : 'def', hw = dfxHitAt(W, cw) * T; tc += hw * (cw === 'sp' ? 0.95 : 0.6) + (cl === 'sp' ? 220 * T : 0);
  dfxAt(tc - hw, function () { D.top = W.side; dfxPlay(W, cw, { spd: spd }); });
  dfxAt(Math.max(tc0 - 60 * T, tc - (cl === 'sp' ? 420 : 260) * T), function () { dfxPlay(L, cl, { hold: true, spd: cl === 'sp' ? 0.9 * spd : 1.2 * spd }); });
  part(strike(tc, cw === 'sp'));
}
/* 설전 한 논: 저마다 한 글자를 내고, 가운데에서 부딪쳐 이긴 말이 상대를 친다 */
function dfxTalk(R, moves, T, cb, last) {
  var D = DFX, a = D.a, d = D.d, w = R.win, l = w ? (w === 'a' ? 'd' : 'a') : null, spd = 1 / T, wa, wd, fly = 380 * T, t1 = 260 * T, tc = t1 + 300 * T + fly;
  function say(A, m) { dfxPlay(A, m === 'tide' ? 'say2' : 'say1', { spd: spd }); dfxTween(A, 'x', A.x + A.dir * 0.03, 240 * T, 'out'); }
  say(a, R.ma); say(d, R.md); dfxTween(D.cam, 'z', DFX_CALM ? 1 : 1.12, 500 * T, 'io');
  dfxAt(t1, function () { wa = dfxWord(moves[R.ma].han, a, '#1b1a18'); wd = dfxWord(moves[R.md].han, d, '#1b1a18'); [wa, wd].forEach(function (q) { dfxTween(q, 's', 1, 240 * T, 'back'); }); });
  dfxAt(t1 + 300 * T, function () { var g2 = dfxTall() * 0.2 / D.W; dfxTween(wa, 'x', 0.5 - g2, fly, 'in'); dfxTween(wd, 'x', 0.5 + g2, fly, 'in'); });
  function burst(q) { q.dead = true; dfxSpark(q.x, q.up, 22, true); }
  function back(at) { dfxAt(at, function () { dfxTween(D.cam, 'z', 1, 400 * T, 'io'); [a, d].forEach(function (A) { dfxTween(A, 'x', A.dir > 0 ? DFX_K.stand + 0.03 : 0.97 - DFX_K.stand, 380 * T, 'io'); }); }); dfxAt(at + 400 * T, cb.end); }
  dfxAt(tc, function () {
    D.shake = 0.5; D.freeze = DFX_CALM ? 0 : 90;
    if (!w) { burst(wa); burst(wd); dfxPlay(a, 'hit', { spd: spd }); dfxPlay(d, 'hit', { spd: spd }); cb.hit(); return; }
    var qw = w === 'a' ? wa : wd, ql = w === 'a' ? wd : wa; burst(ql); qw.col = '#b3261e'; dfxTween(qw, 's', 1.55, 220 * T, 'out'); dfxTween(qw, 'x', D[l].x, 260 * T, 'in');
    dfxAt(260 * T, function () {
      dfxTween(qw, 'a', 0, 240 * T, 'in'); dfxAt(250 * T, function () { qw.dead = true; }); dfxSpark(D[l].x, 0.8, 26, true); D.shake = 0.8; D[l].flash = 1; D.freeze = DFX_CALM ? 0 : 80;
      if (last) dfxPlay(D[l], 'fall', { hold: true, spd: Math.min(1.3, spd) }); else { dfxPlay(D[l], 'hit', { spd: spd }); dfxTween(D[l], 'x', D[l].x - D[l].dir * 0.05, 240 * T, 'out'); }
      cb.hit();
    });
  });
  var ends = tc + (w ? 260 : 0) * T + (last && w ? Math.min(1300, dfxDur(D[l], 'fall')) * Math.min(1, T * 1.2) : 520 * T); if (last && w) { dfxAt(ends + 380 * T, cb.end); dfxAt(ends - 200 * T, function () { dfxPlay(D[w], 'say2', { spd: 0.9 }); }); } else back(ends);
}
/* 판이 끝난 뒤: 판정이면 이긴 쪽이 기세를 보이고, 진 쪽은 고개를 숙인다 */
function dfxFinish(S) {
  var D = DFX; if (!D || S.win === 'draw' || !S.win) return;
  var W = D[S.win], L = D[S.win === 'a' ? 'd' : 'a'];
  if (S.ko) { if (L.clip !== 'fall') { dfxPlay(L, 'fall', { hold: true, from: dfxDur(L, 'fall') - 1 }); if (D.kind === 'duel') { L.x = 0.5 - L.dir * dfxMeet(); W.x = 0.5 - W.dir * dfxMeet(); } dfxFollow(L.side, 300); } }
  else { dfxPlay(W, D.kind === 'talk' ? 'say2' : 'sp', { spd: 0.8 }); dfxPlay(L, 'hit', { spd: 0.7 }); }
}
