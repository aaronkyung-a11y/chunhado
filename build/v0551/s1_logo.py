# -*- coding: utf-8 -*-
"""v0.55.1: 여는 순간의 로고를 5001 games 로 — 검은 바탕에서 서서히 나타났다가 서서히 사라진다.
   · src/index.html: #logo 안의 영상과 AaronK 벡터 그림을 빼고 로고 그림(art/logo551/logo5001.webp) 한 장을 넣는다. 스크립트는 때맞춰 치우는 일만 한다
   · src/style.css : 검은 바탕 · 나타남 → 머묾 → 사라짐 → 덮개가 걷힘(CSS 애니메이션)
   · pwa/sw.js     : 로고 영상(video/aaronk.mp4)을 미리 받지 않고, 받아 둔 것은 지운다
   · src/data.js   : 판 번호"""
import sys, os, re, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, REAL
img = base64.b64encode(open(os.path.join(REAL, 'art', 'logo551', 'logo5001.webp'), 'rb').read()).decode('ascii')

d = F('src/data.js'); d.rep("var GAME_VERSION = 'v0.55';", "var GAME_VERSION = 'v0.55.1';"); d.save()

h = F('src/index.html')
m = re.findall(r'  <div id="logo" role="img" aria-label="AaronK">.*</div></div>\n', h.s); assert len(m) == 1, len(m)
h.rep(m[0], '  <div id="logo" role="img" aria-label="5001 games"><img alt="" width="1414" height="367" src="data:image/webp;base64,' + img + '"></div>\n')
a = h.s.index('/* v0.40.1 로고: '); z = h.s.index('</script>', a)
h.s = h.s[:a] + """/* v0.55.1 로고: 여는 순간 검은 화면에 5001 games 로고가 서서히 나타났다가(0.9초) 머물고(1.4초) 서서히 사라진다(0.8초). 그 뒤 검은 덮개가 걷힌다(0.45초).
   · 끝날 때까지 누를 수도 건너뛸 수도 없다(누름을 받는 곳이 없다 — 덮개가 아래의 화면을 가릴 뿐이다). 그동안 뒤에서는 큰 스크립트들이 받아진다.
   · 움직임은 모두 CSS 애니메이션(src/style.css 의 #logo)이라, 큰 스크립트를 읽느라 페이지가 바빠도 제때 돈다. 여기서는 다 걷힌 뒤에 문서에서 뺀다.
   · 그림은 이 글 안에 들어 있어(투명 바탕의 WebP) 받을 것이 없다 — 느린 인터넷 · 인터넷이 없을 때 · 한 장짜리 판에서도 같은 모습이다. 소리는 없다.
   · 자동 조작 브라우저(시험 틀 — navigator.webdriver)에서는 띄우지 않는다: 앞선 시험들의 길을 막는다. 로고를 보는 시험(tests/d58.py)은 LOGO_ON 으로 켠다.
   (0.40.1 ~ 0.55 는 AaronK 의 붓글씨 서명 영상이었다) */
var LOGO = { mode: '', t0: Date.now(), done: false };      // mode = 'play' | 'off' 시험 틀 · t0 = 연 때
(function () {
  var box = document.getElementById('logo'); if (!box) { LOGO.done = true; return; }
  function gone() { if (box.parentNode) box.parentNode.removeChild(box); LOGO.done = true; }
  var auto = false; try { auto = !!navigator.webdriver; } catch (e0) { /* */ }
  if (window.LOGO_OFF || (auto && !window.LOGO_ON)) { LOGO.mode = 'off'; gone(); return; }
  LOGO.mode = 'play';
  box.addEventListener('animationend', function (e) { if (e.target === box) gone(); });      // 덮개가 다 걷혔다
  setTimeout(gone, 12000);                                // 애니메이션의 끝을 못 들었을 때(다른 탭에 가 있었다 …)
})();
""" + h.s[z:]
h.save()

s = F('src/style.css')
a = s.s.index('/* v0.40.1 로고 — '); e = '@keyframes lgOut { to { opacity: 0; } }\n'; z = s.s.index(e, a) + len(e)
s.s = s.s[:a] + """/* v0.55.1 로고 — 여는 순간 화면을 덮는다(맨 위). 누름을 받아 삼킬 뿐, 건너뛰는 길은 없다.
   검은 바탕에 5001 games 로고가 나타나고(0.1 ~ 1.0초) 머물고(~ 2.4초) 사라진다(~ 3.2초). 그 뒤 덮개가 걷힌다(3.3 ~ 3.75초).
   로고의 너비: 세로로 긴 휴대폰에서는 화면 너비의 78%, 가로 화면에서는 화면 높이의 110%, 큰 화면에서도 860px 까지.
   투명도만 바뀌므로 '동작 줄이기'에서도 그대로 돈다(!important — 움직임을 한꺼번에 끄는 규칙보다 앞선다) */
#logo { position: absolute; inset: 0; z-index: 90; background: #000; overflow: hidden; touch-action: none; -webkit-tap-highlight-color: transparent; animation: lgOut .45s ease 3.3s forwards !important; }
#logo img { position: absolute; inset: 0; margin: auto; width: min(78vw, 110vh, 860px); height: auto; aspect-ratio: 1414 / 367; pointer-events: none; -webkit-user-select: none; user-select: none; animation: lgShow 3.1s ease-in-out .1s both !important; }
@keyframes lgShow { 0% { opacity: 0; } 29% { opacity: 1; } 74% { opacity: 1; } 100% { opacity: 0; } }
@keyframes lgOut { to { opacity: 0; } }
""" + s.s[z:]
s.save()

w = F('pwa/sw.js')
w.rep("var VIDEO_FILES = ['aaronk', 'title', ", "var VIDEO_FILES = ['title', ")
w.rep("             ['logo402', VID, ['video/logo.mp4']]];      // logo402 = 0.40.1 의 로고 영상(0.40.2 부터 video/aaronk.mp4 를 쓴다 — 쓰지 않는 파일을 치운다)\n",
      "             ['logo402', VID, ['video/logo.mp4']],      // logo402 = 0.40.1 의 로고 영상(0.40.2 부터 video/aaronk.mp4 를 쓴다 — 쓰지 않는 파일을 치운다)\n"
      "             ['logo551', VID, ['video/aaronk.mp4']]];      // logo551 = 0.55 까지의 로고 영상(0.55.1 부터 로고는 화면 안의 그림이다)\n")
w.rep("   · 글꼴(Google Fonts): 받은 것을 저장해 두고 쓴다. */", "   · v0.55.1: 로고가 5001 games 의 그림으로 바뀌어(화면 안에 들어 있다) 로고 영상은 받지 않는다. 받아 둔 video/aaronk.mp4 는 지운다(STALE 의 logo551).\n   · 글꼴(Google Fonts): 받은 것을 저장해 두고 쓴다. */")
w.save()
print('v0.55.1 s1 ok')
