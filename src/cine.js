/* 영상 (v0.19) — 제목 화면의 움직이는 그림 · 새 판의 오프닝 · 판의 끝(천하통일 / 패망).
   · 영상 파일은 HTML 옆의 video/ 폴더에서 읽는다(음악 bgm/ 과 같다): title · opening · win · lose, 저마다 .mp4(H.264) 와 .webm(VP9).
   · 파일이 없거나 틀 수 없으면 조용히 건너뛴다 — 제목 그림과 대화창은 전처럼 나온다. 글자는 영상에 넣지 않고 화면 위에 얹는다.
   · 틀지 않는 때: 메뉴에서 영상을 껐을 때(UI.video === false), 기기에서 '동작 줄이기'를 켰을 때.
   소리는 없다(무음 영상) — 음악은 전처럼 playBgm 이 튼다.
   v0.33: 긴 영상(era_<해> · end_<집안> · intro — 30초, mp4 만)은 소리가 있다. 효과음이 켜져 있으면 소리를 내어 틀고 그동안 음악을 줄인다.
          틀 수 없으면 opt.alt(예전의 짧은 영상)를 대신 튼다. 파일은 처음 틀 때 받는다(서비스 워커가 그때 받아 둔다). */
var CINE = { on: false, held: false, name: '', t: 0, fin: null, n: 0, snd: false, was: false };      // snd = 지금 소리 있는 영상이 돈다 · was = 마지막 영상이 소리를 냈다
var CINE_K = { wait: 3500, waitLong: 6000, vol: 0.9, capMs: 4200 };      // v0.33: 돌기를 기다리는 시간(ms) — 짧은 영상 · 긴 영상, 영상 소리의 크기, 큰 글을 걷는 때
function cineWait(name) { return /^war_/.test(name) ? WARF_K.wait : (cineLong(name) ? CINE_K.waitLong : CINE_K.wait); }      // v0.46: 싸움의 장면은 제때 돌지 않으면 곧 넘어간다
function cineLong(name) { return /^(era_[0-9]+|end_[a-z]+|intro)$/.test(name); }
function cineHush(v, ms) {                                    // 영상의 소리를 ms 동안 줄인다
  if (!v || v.muted) return;
  var v0 = v.volume, t0 = performance.now();
  (function st() { var t = Math.min(1, (performance.now() - t0) / ms); try { v.volume = v0 * (1 - t); } catch (e) { /* */ } if (t < 1) setTimeout(st, 30); })();
}
var CINE_FADE = { end: 900, skip: 320, lead: 0.9 };         // v0.19.1: 걷히는 시간(ms) — 저절로 끝날 때 · 눌러 건너뛸 때, 끝나기 몇 초 전부터 걷기 시작하는가
function videoOk() {
  if (UI.video === false) return false;
  try { if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return false; } catch (e) { /* */ }
  return true;
}
function vidSet(v, name, bad, snd) {                           // mp4 를 먼저, 못 트는 브라우저는 webm. 둘 다 안 되면 bad(). snd = 소리를 내어 튼다(v0.33)
  v.muted = !snd; if (!snd) v.setAttribute('muted', ''); v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('webkit-playsinline', '');
  var a = document.createElement('source'), b = document.createElement('source');
  a.src = 'video/' + name + '.mp4'; a.type = 'video/mp4'; b.src = 'video/' + name + '.webm'; b.type = 'video/webm';
  b.addEventListener('error', function () { if (bad) bad(); });
  v.appendChild(a); v.appendChild(b);
}
/* 제목 화면: 그림(#title 의 바탕) 위에 같은 그림에서 뽑은 영상을 겹쳐 돌린다. 돌기 시작하면 서서히 드러난다 */
function titleVideo(on) {
  var v = $('tVid'); if (!v) return;
  if (!on || !videoOk()) { try { v.pause(); } catch (e) { /* */ } v.classList.remove('on'); return; }
  if (v.getAttribute('data-bad')) return;
  if (!v.getAttribute('data-set')) {
    v.setAttribute('data-set', '1'); v.loop = true;
    v.addEventListener('playing', function () { v.classList.add('on'); });
    vidSet(v, 'title', function () { v.setAttribute('data-bad', '1'); v.classList.remove('on'); });
  }
  try { var p = v.play(); if (p && p.catch) p.catch(function () { /* 자동 재생이 막혔다 — 그림 그대로 */ }); } catch (e) { /* */ }
}
/* 화면을 덮는 영상 한 편.  name = opening | win | lose | era_<해> | end_<집안> | intro
   opt = { cap: 큰 글(한자), sub: 작은 글, hold: 끝난 뒤 마지막 장면을 바탕으로 남긴다(끝 화면 — 그 위에 창이 뜬다),
           sound: 소리를 내어 튼다(효과음이 켜져 있을 때), alt: 틀 수 없으면 대신 틀 영상, played: 돌기 시작하면 부른다 }
   끝나거나 · 건너뛰거나(아무 데나 누른다) · 틀 수 없으면 done(skipped) 을 꼭 한 번 부른다 */
function cinePlay(name, opt, done) {
  opt = opt || {};
  var box = $('cine'), called = false, bad = false, my = ++CINE.n, snd = !!(opt.sound && UI.sound), big = cineLong(name), capT = 0;
  function fin(skipped) {
    if (called) return; called = true; clearTimeout(CINE.t); clearTimeout(capT); CINE.fin = null;
    if (my === CINE.n) {
      if (CINE.snd) { CINE.snd = false; bgmDuck(1, 700); if (skipped && box) cineHush(box.querySelector('video'), 280); }      // v0.33: 줄였던 음악을 되돌린다(눌러 건너뛰면 영상의 소리도 뚝 끊지 않고 줄인다)
      if (opt.hold && !bad && box) { var v0 = box.querySelector('video'); if (v0) { try { v0.pause(); } catch (e) { /* */ } } box.classList.add('held'); CINE.on = false; CINE.held = true; }
      else if (bad || !box || !box.classList.contains('play')) cineHide();      // 돌지 못했다 — 걷을 것이 없다
      else cineFade(skipped ? CINE_FADE.skip : CINE_FADE.end, my);             // v0.19.1: 뚝 끊지 않고 서서히 걷는다(done 이 띄우는 다음 창이 그 아래에 먼저 선다)
    }
    if (done) done(!!skipped);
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
  CINE.was = false;
  if (!box || !videoOk()) { if (done) done(true); return; }
  cineHide(); CINE.n = my;
  CINE.on = true; CINE.held = false; CINE.name = name; CINE.fin = fin;
  box.innerHTML = '<video preload="auto" aria-hidden="true"></video><div class="cn-tx">' + (opt.cap ? '<b>' + opt.cap + '</b>' : '') + (opt.sub ? '<span>' + opt.sub + '</span>' : '') + '</div>' + (opt.war && opt.war.por ? '<div class="cn-por" style="--fc:' + opt.war.color + '"><img alt="" src="' + opt.war.por + '"><b>' + opt.war.n + '</b></div>' : '') + '<button type="button" class="cn-skip">건너뛰기 ▸</button>';
  var v = box.querySelector('video');
  box.className = opt.war ? 'on war' + (opt.war.tint ? ' tint' : '') : 'on'; if (opt.war && opt.war.filter) v.style.filter = opt.war.filter;      // v0.46
  v.addEventListener('playing', function () {
    if (called) return;
    if (!box.classList.contains('play')) {
      if (snd && !v.muted && !CINE.snd) { CINE.snd = true; CINE.was = true; bgmDuck(0, 500); }      // 소리가 난다 — 음악을 줄인다
      if (opt.played) { try { opt.played(); } catch (e0) { /* */ } }
      if (big && opt.cap) capT = setTimeout(function () { if (my === CINE.n) box.classList.add('capout'); }, CINE_K.capMs);
    }
    box.classList.add('play'); clearTimeout(CINE.t);
    CINE.t = setTimeout(function () { fin(false); }, ((v.duration && isFinite(v.duration)) ? v.duration : 10) * 1000 + 1500);      // ended 가 오지 않을 때를 대비
  });
  v.addEventListener('ended', function () { fin(false); });
  if (!opt.hold) v.addEventListener('timeupdate', function () { if (v.duration && isFinite(v.duration) && v.duration - v.currentTime <= CINE_FADE.lead) fin(false); });      // v0.19.1: 끝나기 조금 전부터 걷기 시작한다
  vidSet(v, name, fail, snd);
  if (snd) { try { v.volume = opt.war ? WARF_K.vol : CINE_K.vol; } catch (e1) { /* */ } }
  CINE.t = setTimeout(function () { if (!box.classList.contains('play')) fail(); }, cineWait(name));      // 3.5초(긴 영상은 6초) 안에 돌지 않으면 건너뛴다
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
}
function cineSkip() { if (CINE.on && CINE.fin) { CINE.fin(true); return true; } return false; }      // Esc · 휴대폰의 뒤로
/* 덮고 있던 영상을 ms 동안 투명하게 걷는다. 걷히는 동안 영상은 남은 만큼 더 돌고, 누름은 아래의 화면이 받는다 */
function cineFade(ms, my) {
  var box = $('cine'); clearTimeout(CINE.t); CINE.on = false; CINE.held = false; CINE.fin = null;
  if (!box) return;
  box.onclick = null; box.style.transitionDuration = ms + 'ms'; box.classList.add('out');
  CINE.t = setTimeout(function () { if (my === CINE.n) cineHide(); }, ms + 80);
}
function cineHide() {
  var box = $('cine'); clearTimeout(CINE.t); CINE.on = false; CINE.held = false; CINE.fin = null;
  if (CINE.snd) { CINE.snd = false; bgmDuck(1, 400); }
  if (!box) return;
  var v = box.querySelector('video'); if (v) { try { v.pause(); } catch (e) { /* */ } }
  box.onclick = null; box.className = ''; box.style.transitionDuration = ''; box.innerHTML = '';
}
