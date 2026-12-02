# -*- coding: utf-8 -*-
"""v0.33(11 · 44 · 46) 영상 틀: 긴 영상(시대 era_<해> · 끝 end_<집안> · 첫 오프닝 intro — 30초, 소리 있음, mp4 만)을 틀 수 있게 한다.
   · opt.sound — 효과음이 켜져 있으면 소리를 내어 튼다. 브라우저가 소리 있는 재생을 막으면(NotAllowedError) 소리 없이 다시 튼다.
     소리가 나는 동안 배경 음악은 줄였다가(bgmDuck 0) 영상이 끝나면 되돌린다.
   · opt.alt — 그 영상을 틀 수 없으면(파일이 없다 · 인터넷이 없다 · H.264 를 못 튼다) 대신 틀 영상. 예전 오프닝 · 승리 영상이 그 자리를 맡는다.
   · opt.played — 돌기 시작했을 때 한 번 부른다(첫 오프닝을 '봤다'고 적는 데 쓴다).
   · 긴 영상은 처음 틀 때 받으므로 기다리는 시간을 3.5초에서 6초로 늘리고, 큰 글(한자)은 4.2초 뒤에 걷는다(끝 화면에서는 다시 보인다)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
c = F('src/cine.js')
c.rep("""   소리는 없다(무음 영상) — 음악은 전처럼 playBgm 이 튼다. */
var CINE = { on: false, held: false, name: '', t: 0, fin: null, n: 0 };""",
"""   소리는 없다(무음 영상) — 음악은 전처럼 playBgm 이 튼다.
   v0.33: 긴 영상(era_<해> · end_<집안> · intro — 30초, mp4 만)은 소리가 있다. 효과음이 켜져 있으면 소리를 내어 틀고 그동안 음악을 줄인다.
          틀 수 없으면 opt.alt(예전의 짧은 영상)를 대신 튼다. 파일은 처음 틀 때 받는다(서비스 워커가 그때 받아 둔다). */
var CINE = { on: false, held: false, name: '', t: 0, fin: null, n: 0, snd: false };
var CINE_K = { wait: 3500, waitLong: 6000, vol: 0.9, capMs: 4200 };      // v0.33: 돌기를 기다리는 시간(ms) — 짧은 영상 · 긴 영상, 영상 소리의 크기, 큰 글을 걷는 때
function cineLong(name) { return /^(era_[0-9]+|end_[a-z]+|intro)$/.test(name); }
function cineHush(v, ms) {                                    // 영상의 소리를 ms 동안 줄인다
  if (!v || v.muted) return;
  var v0 = v.volume, t0 = performance.now();
  (function st() { var t = Math.min(1, (performance.now() - t0) / ms); try { v.volume = v0 * (1 - t); } catch (e) { /* */ } if (t < 1) setTimeout(st, 30); })();
}""")
c.rep("""function vidSet(v, name, bad) {                                // mp4 를 먼저, 못 트는 브라우저는 webm. 둘 다 안 되면 bad()
  v.muted = true; v.setAttribute('muted', ''); v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('webkit-playsinline', '');""",
"""function vidSet(v, name, bad, snd) {                           // mp4 를 먼저, 못 트는 브라우저는 webm. 둘 다 안 되면 bad(). snd = 소리를 내어 튼다(v0.33)
  v.muted = !snd; if (!snd) v.setAttribute('muted', ''); v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('webkit-playsinline', '');""")
c.rep("""/* 화면을 덮는 영상 한 편.  name = opening | win | lose
   opt = { cap: 큰 글(한자), sub: 작은 글, hold: 끝난 뒤 마지막 장면을 바탕으로 남긴다(끝 화면 — 그 위에 창이 뜬다) }""",
"""/* 화면을 덮는 영상 한 편.  name = opening | win | lose | era_<해> | end_<집안> | intro
   opt = { cap: 큰 글(한자), sub: 작은 글, hold: 끝난 뒤 마지막 장면을 바탕으로 남긴다(끝 화면 — 그 위에 창이 뜬다),
           sound: 소리를 내어 튼다(효과음이 켜져 있을 때), alt: 틀 수 없으면 대신 틀 영상, played: 돌기 시작하면 부른다 }""")
c.rep("""  var box = $('cine'), called = false, bad = false, my = ++CINE.n;
  function fin(skipped) {
    if (called) return; called = true; clearTimeout(CINE.t); CINE.fin = null;
    if (my === CINE.n) {""",
"""  var box = $('cine'), called = false, bad = false, my = ++CINE.n, snd = !!(opt.sound && UI.sound), big = cineLong(name), capT = 0;
  function fin(skipped) {
    if (called) return; called = true; clearTimeout(CINE.t); clearTimeout(capT); CINE.fin = null;
    if (my === CINE.n) {
      if (CINE.snd) { CINE.snd = false; bgmDuck(1, 700); if (skipped && box) cineHush(box.querySelector('video'), 280); }      // v0.33: 줄였던 음악을 되돌린다(눌러 건너뛰면 영상의 소리도 뚝 끊지 않고 줄인다)""")
c.rep("""    if (done) done(!!skipped);
  }
  if (!box || !videoOk()) { if (done) done(true); return; }""",
"""    if (done) done(!!skipped);
  }
  function fail() {                                            // v0.33: 돌지 못했다 — 대신 틀 것이 있으면 그것을(소리 없이), 없으면 건너뛴다
    if (called) return;
    if (opt.alt && my === CINE.n) {
      called = true; clearTimeout(CINE.t); clearTimeout(capT); CINE.fin = null;
      var o2 = {}, k; for (k in opt) if (k !== 'alt' && k !== 'sound' && k !== 'played') o2[k] = opt[k];
      cinePlay(opt.alt, o2, done); return;
    }
    bad = true; fin(true);
  }
  if (!box || !videoOk()) { if (done) done(true); return; }""")
c.rep("""  v.addEventListener('playing', function () {
    box.classList.add('play'); clearTimeout(CINE.t);""",
"""  v.addEventListener('playing', function () {
    if (called) return;
    if (!box.classList.contains('play')) {
      if (snd && !v.muted && !CINE.snd) { CINE.snd = true; bgmDuck(0, 500); }      // 소리가 난다 — 음악을 줄인다
      if (opt.played) { try { opt.played(); } catch (e0) { /* */ } }
      if (big && opt.cap) capT = setTimeout(function () { if (my === CINE.n) box.classList.add('capout'); }, CINE_K.capMs);
    }
    box.classList.add('play'); clearTimeout(CINE.t);""")
c.rep("""  vidSet(v, name, function () { bad = true; fin(true); });
  CINE.t = setTimeout(function () { if (!box.classList.contains('play')) { bad = true; fin(true); } }, 3500);                      // 3.5초 안에 돌지 않으면 건너뛴다
  box.onclick = function () { if (!CINE.held) fin(true); };
  try { var p = v.play(); if (p && p.catch) p.catch(function () { bad = true; fin(true); }); } catch (e) { bad = true; fin(true); }
}""",
"""  vidSet(v, name, fail, snd);
  if (snd) { try { v.volume = CINE_K.vol; } catch (e1) { /* */ } }
  CINE.t = setTimeout(function () { if (!box.classList.contains('play')) fail(); }, big ? CINE_K.waitLong : CINE_K.wait);      // 3.5초(긴 영상은 6초) 안에 돌지 않으면 건너뛴다
  box.onclick = function () { if (!CINE.held) fin(true); };
  (function go() {
    try {
      var p = v.play();
      if (p && p.catch) p.catch(function (e) {
        if (called || my !== CINE.n) return;
        if (snd && !v.muted && e && e.name === 'NotAllowedError') { v.muted = true; v.setAttribute('muted', ''); go(); }      // 소리 있는 재생이 막혔다 — 소리 없이 다시
        else fail();
      });
    } catch (e) { fail(); }
  })();
}""")
c.rep("""function cineHide() {
  var box = $('cine'); clearTimeout(CINE.t); CINE.on = false; CINE.held = false; CINE.fin = null;
  if (!box) return;""",
"""function cineHide() {
  var box = $('cine'); clearTimeout(CINE.t); CINE.on = false; CINE.held = false; CINE.fin = null;
  if (CINE.snd) { CINE.snd = false; bgmDuck(1, 400); }
  if (!box) return;""")
c.save()
s = F('src/style.css')
s.rep("""#cine.held .cn-tx { top: 7%; }""",
"""#cine.held .cn-tx { top: 7%; }
#cine.capout .cn-tx { opacity: 0; transition: opacity 1.2s ease; }      /* v0.33: 긴 영상 — 큰 글은 조금 보이고 걷힌다 */
#cine.held.capout .cn-tx { opacity: 1; }                               /* 끝 화면에서는 다시 보인다 */""")
s.save()
print('s1_cine ok')
