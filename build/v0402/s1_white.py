# -*- coding: utf-8 -*-
"""v0.40.2: 로고 화면의 바탕을 흰색으로 · 영상이 화면을 통째로 덮는다 — 영상의 흰 네모가 종이 빛 바탕 위에 그대로 보이던 것(아이폰).
   · 0.40.1 은 흰 바탕의 가로 영상을 종이 빛(#f4efe3) 위에 곱하기(mix-blend-mode)로 얹었다. 크롬은 그렇게 그리지만 아이폰의 브라우저는 영상에 곱하기를 하지 않는다 —
     영상의 흰 네모(그것도 255,255,248 로)가 종이 빛 위에 띠처럼 그대로 보였다.
   · 0.40.2: ① 로고 화면의 바탕은 흰색(#fff). 다른 게임에도 같은 로고를 흰 바탕 그대로 쓴다.
             ② 영상은 화면을 통째로 덮는다(세로 1080×1920 의 새 파일 video/aaronk.mp4 를 object-fit: cover 로) — 영상이 도는 동안 화면의 모든 화소가 영상이라,
                기기가 영상의 흰색을 어떻게 그리든 바탕과 어긋나는 경계가 생길 수 없다. 합성(곱하기 · 가리개)에 기대지 않는다.
             ③ 영상의 흰 바탕은 규격의 흰색 그대로 적었다(tools/logo401_make.py)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

# ---- 1. 화면(index.html): 새 파일 · 풀이 ----
h = F('src/index.html')
h.rep("""   · 영상(video/logo.mp4 — 힉스필드에서 만든 붓글씨 서명 4.5초. 흰 바탕이라 종이 빛 위에 곱하기로 얹는다)이 도는 동안 뒤에서는 큰 스크립트들이 받아진다.
""", """   · 영상(video/aaronk.mp4 — 힉스필드에서 만든 붓글씨 서명 4.5초. 흰 바탕에 검은 먹)이 도는 동안 뒤에서는 큰 스크립트들이 받아진다.
   · v0.40.2: 로고 화면의 바탕은 흰색이고, 영상(세로 1080×1920)이 화면을 통째로 덮는다 — 화면의 모든 화소가 영상이라 바탕과 어긋나는 경계가 없다
     (0.40.1 의 '가로 영상을 종이 빛 위에 곱하기'는 아이폰에서 되지 않아 영상의 흰 네모가 보였다). 다른 게임에도 이 로고는 흰 바탕 그대로 쓴다.
""")
h.rep("var LOGO_SRC = 'video/logo.mp4';", "var LOGO_SRC = 'video/aaronk.mp4';")
h.rep("""     영상도 스크립트를 기다리지 않고 보인다(돌기 전의 영상은 투명하고 첫 장면은 흰 종이라, 가려 둘 것이 없다).
""", """     영상도 스크립트를 기다리지 않고 보인다(돌기 전의 영상은 투명하고 첫 장면은 흰 종이라, 가려 둘 것이 없다 — 바탕도 흰색이다).
""")
h.save()

# ---- 2. 생김새(style.css): 0.40.1 의 로고 토막을 통째로 바꾼다 ----
c = F('src/style.css')
i = c.s.index('/* v0.40.1 로고 — 여는 순간 화면을 덮는다(맨 위).'); assert c.s.count('/* v0.40.1 로고 — ') == 1
tail = c.s[i:]; assert tail.count('#logo') == 9 and tail.rstrip().endswith('/* 곱하기를 못 하는 브라우저: 바탕을 영상과 같은 흰빛으로 */'), tail.count('#logo')
c.s = c.s[:i] + """/* v0.40.1 로고 — 여는 순간 화면을 덮는다(맨 위). 누름을 받아 삼킬 뿐, 건너뛰는 길은 없다.
   v0.40.2: 바탕은 흰색(#fff)이고 영상(세로 1080×1920 · 흰 바탕에 검은 먹)이 화면을 통째로 덮는다(object-fit: cover — 넘치는 쪽은 잘린다).
   영상이 도는 동안 화면의 모든 화소가 영상이므로, 기기가 영상의 흰색을 어떻게 그리든 바탕과 어긋나는 경계가 없다
   (0.40.1 은 가로 영상을 종이 빛 위에 곱하기로 얹었는데 아이폰의 브라우저는 영상에 곱하기를 하지 않아 영상의 흰 네모가 띠처럼 보였다).
   영상 속 로고의 너비는 영상 높이의 36% = 영상 너비의 64% — 세로로 긴 휴대폰에서는 화면 높이의 36%(19.5:9 면 화면 너비의 78%), 그 밖의 화면에서는 화면 너비의 64%.
   멈춘 그림(.lg-s)도 같은 크기다(--lw) */
#logo { --lw: max(64vw, 36vh); position: absolute; inset: 0; z-index: 90; background: #fff; overflow: hidden; touch-action: none; -webkit-tap-highlight-color: transparent; }
#logo video { position: absolute; left: -2px; top: -2px; width: calc(100% + 4px); height: calc(100% + 4px); max-width: none; object-fit: cover; object-position: center; pointer-events: none; }      /* 2px 씩 넘치게 — 가장자리에 바탕이 한 줄도 비치지 않게. 돌기 전에는 투명하고 첫 장면은 흰 종이다(스크립트가 늦어도 영상은 보인다) */
#logo .lg-s { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); pointer-events: none; width: calc(var(--lw) * 1.0235); opacity: 0; }
#logo .lg-s svg { display: block; width: 100%; height: auto; }
#logo.still video { display: none; }
#logo.still .lg-s { animation: lgIn .8s ease .12s forwards; }
@keyframes lgIn { from { opacity: 0; transform: translate(-50%, -50%) scale(.975); } to { opacity: 1; transform: translate(-50%, -50%) scale(1); } }
@keyframes lgOut { to { opacity: 0; } }
"""
c.save()

# ---- 3. 서비스 워커(pwa/sw.js): 새 파일을 미리 받고, 받아 둔 0.40.1 의 영상은 지운다 ----
w = F('pwa/sw.js')
w.rep("var VIDEO_FILES = ['logo', 'title', 'opening', 'win', 'lose'].map(", "var VIDEO_FILES = ['aaronk', 'title', 'opening', 'win', 'lose'].map(")
w.rep("""   · v0.40.1: 여는 순간의 로고 영상(video/logo.mp4)도 미리 받아 둔다(맨 먼저). 처음 틀 때에도 받아 둔다(keepWhole).
""", """   · v0.40.1: 여는 순간의 로고 영상도 미리 받아 둔다(맨 먼저). 처음 틀 때에도 받아 둔다(keepWhole).
   · v0.40.2: 로고 영상의 파일이 video/aaronk.mp4 로 바뀌었다(화면을 통째로 덮는 세로 영상). 받아 둔 0.40.1 의 video/logo.mp4 는 지운다(STALE 의 logo402).
""")
w.rep("""             ['vid37', VID, ['video/era_190.mp4', 'video/era_207.mp4', 'video/era_221.mp4', 'video/era_234.mp4']]];      // vid37 = 0.37 에서 장면을 고친 시대 영상 네 편
""", """             ['vid37', VID, ['video/era_190.mp4', 'video/era_207.mp4', 'video/era_221.mp4', 'video/era_234.mp4']],      // vid37 = 0.37 에서 장면을 고친 시대 영상 네 편
             ['logo402', VID, ['video/logo.mp4']]];      // logo402 = 0.40.1 의 로고 영상(0.40.2 부터 video/aaronk.mp4 를 쓴다 — 쓰지 않는 파일을 치운다)
""")
w.save()
print('s1 ok')
