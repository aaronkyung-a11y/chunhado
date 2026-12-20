# -*- coding: utf-8 -*-
"""v0.40.1: README 고치기(한 번만 돈다) — python3 build/v0401/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.40**(", "**현재 v0.40.1**(여는 순간의 AaronK 로고 영상 — 건너뛸 수 없다 — `build/v0401/` / 0.40: ")
NEW = """## 여는 순간의 로고 (v0.40.1)
- **무엇**: 게임을 열면 AaronK 의 서명 로고가 붓으로 써지는 영상(`video/logo.mp4` — 1920 × 1080 · 4.5초 · 소리 있음)이 화면을 덮는다. 끝날 때까지 누를 수도 건너뛸 수도 없다. 그 뒤에서는 큰 스크립트들이 받아진다(로고가 걷히면 제목 화면 — 아직 받는 중이면 불러오는 막대가 보인다).
- **화면**(`src/index.html`): `#logo`(= `<video>` + `.lg-s` 안의 로고 벡터 그림)가 `#app` 의 맨 끝에, 그것을 다루는 스크립트가 `LD(1);` 바로 뒤(큰 스크립트들보다 앞)에 있다. `LOGO_SRC` · `LOGO_K`(`wait` 영상이 돌기를 기다리는 시간 2.5초 · `hold` 끝 장면에 머무는 시간 · `fade` 걷히는 시간 · `still` 멈춘 그림을 보여 주는 시간) · `LOGO`(`mode` = `play` | `still` | `off`, `done`).
  - 걷히는 때는 영상이 돌기 시작할 때 CSS 애니메이션(`lgOut`)의 지연으로 미리 걸어 둔다 — 큰 스크립트를 읽느라 페이지가 바빠도 제때 걷힌다. 그 뒤에 `#logo` 를 문서에서 뺀다.
  - **건너뛸 수 없다**는 것은 `#logo` 에 누름 · 글쇠를 받는 곳이 하나도 없다는 뜻이다(덮개가 아래의 화면을 가린다 — `z-index: 90`, 가장 위). 건너뛰는 단추 · Esc(`cineSkip`) · 휴대폰의 뒤로는 로고와 이어져 있지 않다.
  - **소리**: 효과음이 켜져 있으면(`chunhado_opts` 의 `sound`) 소리를 내어 튼다. 브라우저가 소리 있는 자동 재생을 막으면(`NotAllowedError`) 소리 없이 다시 튼다.
  - **멈춘 그림**: 메뉴에서 영상을 껐을 때 · 기기의 '동작 줄이기' · 영상이 2.5초 안에 돌지 않을 때(파일이 없는 한 장짜리 판 · 느린 인터넷 · H.264 를 못 트는 기기)는 같은 로고의 벡터 그림을 2.6초 보여 준다. 이것도 건너뛸 수 없다.
  - **시험 틀**: 자동 조작 브라우저(`navigator.webdriver`)에서는 로고를 띄우지 않는다(앞선 시험들의 길을 막는다). 로고를 보는 시험은 `window.LOGO_ON = true` 를 먼저 넣는다. `window.LOGO_OFF = true` 는 어디서나 끈다(페이지가 뜨기 전에 넣어야 하므로 게임 안에서는 쓸 수 없다).
- **생김새**(`src/style.css` 의 끝): 바탕은 종이 빛 `#f4efe3`(앱을 열 때의 바탕빛 — `manifest.webmanifest` 의 `background_color` 와 같다). 영상은 흰 바탕에 검은 먹이라 `mix-blend-mode: multiply` 로 얹는다 — 흰 곳은 종이 빛 그대로다. 로고의 너비 `--lw` = `min(78vw, 118vh, 560px)`, 영상 속 로고는 영상 너비의 55% 라 영상의 너비는 `--lw / 0.55`(세로 화면에서는 영상의 양옆 흰 곳이 화면 밖으로 나간다).
- **로고의 그림**: 회사 CI 의 벡터(`에런케이 CI.ai`)에서 경로 여덟 개를 그대로 꺼낸 `art/logo401/aaronk_logo.svg`(빛 `#231916`). `build/v0401/s1_logo.py` 가 그것을 `src/index.html` 에 넣는다. `art/logo401/frame_end.png` 는 그것을 1920 × 1080 흰 바탕 한가운데에 너비 55% 로 그린 것(영상의 끝 장면), `frame_start.png` 는 흰 종이(첫 장면).
- **영상을 만든 차례**: 힉스필드(기본 영상 모델 · 첫 장면과 끝 장면을 주고 5초 · 1080p · 소리 — 문구는 `art/logo401/prompts.json`) → 받은 원본 `art/logo401/raw/brush.mp4`(저장소에는 없다) → **`python3 tools/logo401_make.py`** 가 ① 끝 장면의 글씨가 CI 와 겹치게 통째로 조금 옮기고(ECC 로 잰 아핀 변환) ② 바탕을 완전한 흰색으로 누르고 ③ 다 써진 뒤(3.30 ~ 3.62초) CI 그대로의 그림으로 넘어가 끝까지 CI 를 보여 주고 ④ 4.5초로 맞추고 소리를 조금 키워 `video/logo.mp4` 와 `art/logo401/aaronk_logo_master.mp4`(화질을 높게 둔 본 — 다른 게임에도 쓴다)를 쓴다. 기록은 `build/v0401/video.log`.
  - 흰 바탕의 밝기는 규격의 흰색(Y 235)보다 높게(255) 적는다 — 어느 기기에서 풀어도 꼭 255, 255, 255 가 되어, 곱했을 때 영상의 네모가 비치지 않는다.
- **다른 게임에 쓸 때**: 본(`aaronk_logo_master.mp4`)은 흰 바탕 · 검은 먹이다. 밝은 바탕의 게임은 이 판처럼 곱하기로, 어두운 바탕의 게임은 `filter: invert(1)` + `mix-blend-mode: screen` 으로 얹으면 흰 먹이 된다.
- **서비스 워커**(`pwa/sw.js`): `VIDEO_FILES` 의 맨 앞에 `logo` — 미리 받아 두어 인터넷이 없어도 로고가 돈다. **스냅샷**(`tools/snap_split.py`): `LOGO_SRC` 를 `../video/logo.mp4` 로 바꾼다.
- **만드는 차례**: `python3 tools/logo401_make.py`(원본이 있을 때) → `bash build/v0401/apply.sh` → `tools/build.py`(네 판). 시험은 `python3 tests/d58.py`.

"""
rep("## 진 · 망루의 그림 · 소환 · 옆 성 등용 (v0.40)\n", NEW + "## 진 · 망루의 그림 · 소환 · 옆 성 등용 (v0.40)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
