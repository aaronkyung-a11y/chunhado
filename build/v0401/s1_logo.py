# -*- coding: utf-8 -*-
"""v0.40.1: 여는 순간의 AaronK 로고 — 건너뛸 수 없다.
   · src/index.html: #logo(영상 + 같은 로고의 벡터 그림) 와, 큰 스크립트들보다 앞에서 도는 작은 스크립트(받는 동안 로고가 돈다)
   · src/style.css : 로고의 생김새
   · pwa/sw.js     : 로고 영상을 미리 받아 둔다(인터넷이 없어도 로고가 돈다)
   로고의 벡터 그림은 art/logo401/aaronk_logo.svg(회사 CI 의 경로 그대로)를 읽어 넣는다."""
import sys, os, io, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, REAL

svg = io.open(os.path.join(REAL, 'art', 'logo401', 'aaronk_logo.svg'), encoding='utf-8').read().strip()
assert svg.startswith('<svg ') and svg.endswith('</svg>') and svg.count('<path ') == 8 and '<script' not in svg.lower()
svg = svg.replace(' role="img" aria-label="AaronK"', ' aria-hidden="true" focusable="false"')

# ---- 1. 화면(index.html) ----
h = F('src/index.html')
h.rep("""  <div id="ld" role="progressbar" aria-label="불러오는 중"><div class="ld-b"><i id="ldB"></i></div><span id="ldT">불러오는 중</span></div>
</div>
""", """  <div id="ld" role="progressbar" aria-label="불러오는 중"><div class="ld-b"><i id="ldB"></i></div><span id="ldT">불러오는 중</span></div>
  <div id="logo" role="img" aria-label="AaronK"><video preload="auto" playsinline webkit-playsinline disableremoteplayback aria-hidden="true"></video><div class="lg-s">""" + svg + """</div></div>
</div>
""")
h.rep("""LD(1);
</script>
""", """LD(1);
/* v0.40.1 로고: 여는 순간부터 AaronK 로고가 화면을 덮는다. 끝날 때까지 누를 수도 건너뛸 수도 없다(누름을 받는 곳이 없다 — 덮개가 아래의 화면을 가릴 뿐이다).
   · 영상(video/logo.mp4 — 힉스필드에서 만든 붓글씨 서명 4.5초. 흰 바탕이라 종이 빛 위에 곱하기로 얹는다)이 도는 동안 뒤에서는 큰 스크립트들이 받아진다.
   · 효과음이 켜져 있으면 소리를 내어 튼다. 브라우저가 소리 있는 자동 재생을 막으면 소리 없이 다시 튼다.
   · 영상이 LOGO_K.wait 안에 돌지 않거나(파일이 없다 · 느리다 · 못 트는 기기) 메뉴에서 영상을 껐거나 기기의 '동작 줄이기'가 켜져 있으면 같은 로고의 멈춘 그림을 LOGO_K.still 동안 보여 준다.
   · 걷히는 것은 CSS 애니메이션이 한다(걷힐 때를 미리 걸어 둔다) — 큰 스크립트를 읽느라 페이지가 바빠도 제때 걷힌다.
     영상도 스크립트를 기다리지 않고 보인다(돌기 전의 영상은 투명하고 첫 장면은 흰 종이라, 가려 둘 것이 없다).
   · 자동 조작 브라우저(시험 틀 — navigator.webdriver)에서는 띄우지 않는다: 앞선 시험들의 길을 막는다. 로고를 보는 시험(tests/d58.py)은 LOGO_ON 으로 켠다. */
var LOGO_SRC = 'video/logo.mp4';
var LOGO_K = { wait: 2500, len: 4500, hold: 300, fade: 600, still: 2600, vol: 0.9 };      // ms: 영상이 돌기를 기다리는 시간 · 영상의 길이(모를 때) · 끝 장면에 머무는 시간 · 걷히는 시간 · 멈춘 그림을 보여 주는 시간
var LOGO = { mode: '', t0: Date.now(), t1: 0, done: false };      // mode = '' 기다리는 중 | 'play' 영상 | 'still' 멈춘 그림 | 'off' 시험 틀 · t0 = 연 때 · t1 = 영상(이나 멈춘 그림)이 시작된 때
(function () {
  var box = document.getElementById('logo'); if (!box) { LOGO.done = true; return; }
  function gone() { if (box.parentNode) box.parentNode.removeChild(box); LOGO.done = true; }
  var auto = false; try { auto = !!navigator.webdriver; } catch (e0) { /* */ }
  if (window.LOGO_OFF || (auto && !window.LOGO_ON)) { LOGO.mode = 'off'; gone(); return; }
  var v = box.querySelector('video'), tEnd = 0, tWait = 0;
  function finish(ms) {                                   // ms 뒤부터 걷는다
    ms = Math.max(0, ms);
    box.style.animation = 'lgOut ' + LOGO_K.fade + 'ms ease ' + ms + 'ms forwards';
    clearTimeout(tEnd); tEnd = setTimeout(function () { try { if (v) v.pause(); } catch (e) { /* */ } gone(); }, ms + LOGO_K.fade + 80);
  }
  function still() {                                      // 영상 없이: 같은 로고의 멈춘 그림
    if (LOGO.mode) return; LOGO.mode = 'still'; LOGO.t1 = Date.now(); clearTimeout(tWait);
    try { if (v) { v.pause(); v.removeAttribute('src'); v.load(); } } catch (e) { /* */ }
    box.className = 'still'; finish(LOGO_K.still);
  }
  var opt = {}; try { opt = JSON.parse(localStorage.getItem('chunhado_opts') || '{}') || {}; } catch (e1) { /* */ }
  var calm = false; try { calm = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); } catch (e2) { /* */ }
  var can = false; try { can = !!(v && v.canPlayType && v.canPlayType('video/mp4; codecs="avc1.640028"')); } catch (e3) { /* */ }
  if (opt.video === false || calm || !can) { still(); return; }
  var snd = opt.sound !== false;
  v.muted = !snd; if (!snd) v.setAttribute('muted', '');
  v.playsInline = true; try { v.volume = LOGO_K.vol; } catch (e4) { /* */ }
  function started() {                                    // 영상이 돈다 — 남은 길이만큼 뒤에 걷히도록 걸어 둔다
    if (LOGO.mode) return; LOGO.mode = 'play'; LOGO.t1 = Date.now(); LOGO.snd = !v.muted; clearTimeout(tWait); box.className = 'play';
    var d = (v.duration && isFinite(v.duration)) ? v.duration * 1000 : LOGO_K.len;
    finish(d - v.currentTime * 1000 + LOGO_K.hold);
  }
  v.addEventListener('playing', started);
  v.addEventListener('error', function () { still(); });
  tWait = setTimeout(function () { if (v.currentTime > 0 && !v.error) started(); else still(); }, LOGO_K.wait);      // 페이지가 바빠 'playing' 을 아직 못 들었을 뿐 영상은 돌고 있을 수 있다
  v.src = LOGO_SRC;
  (function go() {
    try {
      var p = v.play();
      if (p && p.catch) p.catch(function (e) {
        if (LOGO.mode) return;
        if (!v.muted && e && e.name === 'NotAllowedError') { v.muted = true; v.setAttribute('muted', ''); go(); }      // 소리 있는 자동 재생이 막혔다 — 소리 없이 다시
        else if (e && e.name === 'AbortError') { /* 다시 틀려고 끊은 것 */ }
        else still();
      });
    } catch (e) { still(); }
  })();
})();
</script>
""")
h.save()

# ---- 2. 생김새(style.css) ----
c = F('src/style.css')
assert not c.has('#logo')
c.s = c.s.rstrip('\n') + """
/* v0.40.1 로고 — 여는 순간 화면을 덮는다(맨 위). 누름을 받아 삼킬 뿐, 건너뛰는 길은 없다.
   영상은 흰 바탕에 검은 먹이라 종이 빛(#f4efe3 — 앱을 열 때의 바탕빛과 같다) 위에 곱하기로 얹는다: 흰 곳은 종이 빛 그대로, 먹만 남는다.
   로고의 너비(--lw)는 세로 화면에서 화면 너비의 78%, 가로 화면에서 화면 높이의 118%, 큰 화면에서는 560px 까지. 영상 속 로고는 영상 너비의 55% 다 */
#logo { --lw: min(78vw, 118vh, 560px); position: absolute; inset: 0; z-index: 90; background: #f4efe3; overflow: hidden; touch-action: none; -webkit-tap-highlight-color: transparent; }
#logo video, #logo .lg-s { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); pointer-events: none; }
#logo video { width: calc(var(--lw) / 0.55); max-width: none; height: auto; aspect-ratio: 16 / 9; mix-blend-mode: multiply; }      /* 돌기 전에는 투명하고 첫 장면은 흰 종이다 — 가려 두지 않는다(스크립트가 늦어도 영상은 보인다) */
#logo .lg-s { width: calc(var(--lw) * 1.0235); opacity: 0; }
#logo .lg-s svg { display: block; width: 100%; height: auto; }
#logo.still video { display: none; }
#logo.still .lg-s { animation: lgIn .8s ease .12s forwards; }
@keyframes lgIn { from { opacity: 0; transform: translate(-50%, -50%) scale(.975); } to { opacity: 1; transform: translate(-50%, -50%) scale(1); } }
@keyframes lgOut { to { opacity: 0; } }
@supports not (mix-blend-mode: multiply) { #logo { background: #fff; } }      /* 곱하기를 못 하는 브라우저: 바탕을 영상과 같은 흰빛으로 */
"""
c.save()

# ---- 3. 서비스 워커(pwa/sw.js) ----
w = F('pwa/sw.js')
w.rep("var VIDEO_FILES = ['title', 'opening', 'win', 'lose'].map(", "var VIDEO_FILES = ['logo', 'title', 'opening', 'win', 'lose'].map(")      # 로고가 맨 먼저
w.rep("""   · v0.36: 이름은 그대로 두고 내용을 바꾼 곡 · 영상은 STALE 에 적는다 — 받아 둔 옛것을 한 번만 지우고 새것을 받는다(dropStale).
""", """   · v0.36: 이름은 그대로 두고 내용을 바꾼 곡 · 영상은 STALE 에 적는다 — 받아 둔 옛것을 한 번만 지우고 새것을 받는다(dropStale).
   · v0.40.1: 여는 순간의 로고 영상(video/logo.mp4)도 미리 받아 둔다(맨 먼저). 처음 틀 때에도 받아 둔다(keepWhole).
""")
w.save()
print('s1 ok')
