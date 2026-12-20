# -*- coding: utf-8 -*-
"""v0.40.2: README 고치기(한 번만 돈다) — python3 build/v0402/readme.py
   '여는 순간의 로고' 토막에서 0.40.2 에 달라진 줄(파일 · 생김새 · 흰 바탕 · 다른 게임에 쓸 때 · 서비스 워커 · 만드는 차례)을 통째로 바꾼다."""
import io, os, re
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
def line(start, new):                               # start 로 시작하는 줄(하나뿐)을 new 로
    global s
    m = re.findall(r'^' + re.escape(start) + r'.*$', s, re.M); assert len(m) == 1, (len(m), start)
    s = s.replace(m[0], new)
rep("**현재 v0.40.1**(여는 순간의 AaronK 로고 영상 — 건너뛸 수 없다 — `build/v0401/` / 0.40: ",
    "**현재 v0.40.2**(로고 화면의 바탕을 흰색으로 · 로고 영상이 화면을 통째로 덮는다 — `build/v0402/` / 0.40.1: 여는 순간의 AaronK 로고 영상 — 건너뛸 수 없다 — `build/v0401/` / 0.40: ")
rep("## 여는 순간의 로고 (v0.40.1)\n", "## 여는 순간의 로고 (v0.40.1 · 흰 바탕은 v0.40.2)\n")
line("- **무엇**: 게임을 열면 AaronK 의 서명 로고가 붓으로 써지는 영상(`video/logo.mp4`",
     "- **무엇**: 게임을 열면 흰 바탕에 AaronK 의 서명 로고가 붓으로 써지는 영상(`video/aaronk.mp4` — 세로 1080 × 1920 · 4.5초 · 소리 있음)이 화면을 통째로 덮는다. 끝날 때까지 누를 수도 건너뛸 수도 없다. 그 뒤에서는 큰 스크립트들이 받아진다(로고가 걷히면 제목 화면 — 아직 받는 중이면 불러오는 막대가 보인다).")
line("- **생김새**(`src/style.css` 의 끝): 바탕은 종이 빛 `#f4efe3`",
     "- **생김새**(`src/style.css` 의 끝 — v0.40.2): 바탕은 **흰색**(`#fff`)이고, 영상이 화면을 통째로 덮는다(`object-fit: cover` — 넘치는 쪽은 잘린다. 2px 씩 넘치게 놓아 가장자리에 바탕이 한 줄도 비치지 않는다). **영상이 도는 동안 화면의 모든 화소가 영상**이라, 기기가 영상의 흰색을 어떻게 그리든 바탕과 어긋나는 경계가 생길 수 없다. 합성(`mix-blend-mode`) · 가리개에 기대지 않는다.\n"
     "  - 왜: 0.40.1 은 가로 영상을 종이 빛(`#f4efe3`) 위에 곱하기로 얹었다. 크롬은 그렇게 그리지만 **아이폰의 브라우저는 영상에 곱하기를 하지 않는다** — 영상의 흰 네모가 종이 빛 위에 띠처럼 보였다(그 띠의 빛은 255, 255, 248 — 0.40.1 이 흰 바탕을 규격 밖의 밝기로 적은 탓으로 본다).\n"
     "  - 로고의 크기: 영상 속 로고의 너비는 영상 높이의 36% = 영상 너비의 64%. 세로로 긴 휴대폰에서는 영상의 높이가 화면 높이에 맞아 로고가 화면 높이의 36%(19.5 : 9 면 화면 너비의 78%), 그 밖의 화면(가로 · 태블릿 · 컴퓨터)에서는 영상의 너비가 화면 너비에 맞아 64%. 멈춘 그림도 같은 크기다(`--lw: max(64vw, 36vh)`).")
line("  - 흰 바탕의 밝기는 규격의 흰색(Y 235)보다 높게(255) 적는다",
     "  - v0.40.2: 판이 트는 파일은 본의 장면을 0.655배로 줄여 **1080 × 1920 흰 바탕의 한가운데**에 놓은 세로 영상이다(H.264 레벨 4.0 에 드는 가장 큰 세로 크기 — 1080p 까지만 트는 기기에서도 돈다). 흰 바탕은 **규격의 흰색 그대로**(Y 235 · U 128 · V 128) 적는다 — 0.40.1 은 255 로 높여 적었는데 아이폰이 그것을 255, 255, 248 로 그렸다. 기록은 `build/v0402/video.log`.")
line("- **다른 게임에 쓸 때**: 본(`aaronk_logo_master.mp4`)은 흰 바탕 · 검은 먹이다.",
     "- **다른 게임에 쓸 때**: **로고의 바탕은 어느 게임에서나 흰색으로 통일한다**(v0.40.2 — 12-20 의 요청). `video/aaronk.mp4` 와 이 판의 `#logo`(화면 · 스크립트 · 생김새)를 그대로 옮기면 된다 — 흰 바탕 위에 화면을 통째로 덮는 영상이라 게임의 바탕빛과 상관없이 같은 모습이다. `art/logo401/aaronk_logo_master.mp4` 는 가로 1920 × 1080 의 본(다른 크기로 다시 짤 때 쓴다).")
line("- **서비스 워커**(`pwa/sw.js`): `VIDEO_FILES` 의 맨 앞에 `logo`",
     "- **서비스 워커**(`pwa/sw.js`): `VIDEO_FILES` 의 맨 앞에 `aaronk` — 미리 받아 두어 인터넷이 없어도 로고가 돈다. 받아 둔 0.40.1 의 `video/logo.mp4` 는 지운다(`STALE` 의 `logo402`). **스냅샷**(`tools/snap_split.py`): `LOGO_SRC` 의 `video/` 를 `../video/` 로 바꾼다(0.40.1 의 스냅샷은 `video/logo.mp4` 를 쓰므로 아티팩트에는 그 파일도 남겨 둔다).")
line("- **만드는 차례**: `python3 tools/logo401_make.py`(원본이 있을 때) → `bash build/v0401/apply.sh`",
     "- **만드는 차례**: `python3 tools/logo401_make.py`(원본이 있을 때) → `bash build/v0402/apply.sh`(0.40.1 은 `build/v0401/apply.sh`) → `tools/build.py`(네 판). 시험은 `python3 tests/d58.py`(바탕의 화소를 재는 A3 포함).")
rep("④ 4.5초로 맞추고 소리를 조금 키워 `video/logo.mp4` 와 `art/logo401/aaronk_logo_master.mp4`(화질을 높게 둔 본 — 다른 게임에도 쓴다)를 쓴다. 기록은 `build/v0401/video.log`.",
    "④ 4.5초로 맞추고 소리를 조금 키워 `art/logo401/aaronk_logo_master.mp4`(가로 1920 × 1080 의 본)와 `video/aaronk.mp4`(판이 트는 세로 영상 — 아래)를 쓴다. 기록은 `build/v0402/video.log`(0.40.1 때의 것은 `build/v0401/video.log`).")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
