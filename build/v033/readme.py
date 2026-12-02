# -*- coding: utf-8 -*-
"""v0.33: README 고치기(한 번만 돈다) — python3 build/v033/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.32**(시대와 날씨: ", "**현재 v0.33**(소리와 영상: 시대마다 다른 오프닝 영상 아홉 편 · 집안마다 다른 끝 — 영상 여섯 편과 글 · 첫 오프닝 · 음악 여덟 곡(일기토 · 공성 포함) — `build/v033/` / 0.32: 시대와 날씨: ")
rep("- `bgm/` — 음악 8곡(v0.7, HTML 옆에 두면 재생 — 없으면 코드로 만든 음악).", "- `bgm/` — 음악 16곡(v0.7 의 8곡 + v0.33 의 8곡. HTML 옆에 두면 재생 — 없으면 코드로 만든 음악). `video/` — 영상(v0.19 의 짧은 네 편은 mp4 · webm, v0.33 의 긴 열여섯 편은 mp4 만).")
rep("아티팩트에는 v0.24부터, v0.1~v0.23은 깃허브 저장소의 `versions/`에 — 아티팩트 한 판의 크기 한도 256MiB 때문에 v0.13 · v0.15 · v0.19 · v0.28에서 차례로 옮겼다. 옛 소스 묶음 `dev/sources-v0.1~0.23.txt`도 저장소에",
    "아티팩트에는 v0.31부터, v0.1~v0.30은 깃허브 저장소의 `versions/`에 — 아티팩트 한 판의 크기 한도 256MiB 때문에 v0.13 · v0.15 · v0.19 · v0.28 · v0.30 · v0.33에서 차례로 옮겼다. 옛 소스 묶음 `dev/sources-v0.1~0.30.txt`도 저장소에")
rep("- **옛 판의 자리**: 아티팩트에는 0.27 부터 남기고, 0.24 ~ 0.26 의 스냅샷",
    "- **옛 판의 자리**: 아티팩트에는 0.31 부터 남기고(0.33 에서 영상 · 음악이 들어갈 자리를 내느라 0.27 ~ 0.30 을 더 옮겼다 — 그 판들이 쓰는 그림 묶음 넷도 `build/oldpacks/` 에 두고 `OLDPACKS` 에 넣었다), 0.24 ~ 0.30 의 스냅샷")
NEW = """## 소리와 영상 (v0.33)
- **긴 영상 열여섯 편**(`video/` — 540 × 960 · H.264 + AAC · 30초 안팎 · 한 편 1.6 ~ 4.4MB · mp4 만): 시대 `era_<해>`(아홉) · 끝 `end_cao · liu · sun · yuan · dong · lu`(여섯) · 첫 오프닝 `intro`.
  - 트는 곳(`src/cine.js` 의 `cinePlay(name, opt, done)`): `opt.sound`(효과음 `UI.sound` 가 켜져 있으면 소리를 내어 튼다 — 막히면(NotAllowedError) 소리 없이 다시) · `opt.alt`(틀 수 없으면 대신 틀 예전 영상 — 소리 없이) · `opt.played`(돌기 시작하면 부른다). `cineLong(name)` 이면 기다리는 시간이 6초(`CINE_K.waitLong`), 큰 글은 4.2초 뒤에 걷힌다(`#cine.capout`). 소리가 나는 동안 `CINE.snd`, 마지막 영상이 소리를 냈으면 `CINE.was`.
  - 새 판: `cinePlay('era_' + S.year, { …, sound: true, alt: 'opening' })`. 끝: `showGameOver` — `endVid()`(= `ENDINGS[facHouse(G.player)].vid`)가 있으면 그 영상(`alt: 'win'`), 없으면 `win`. 끝 창의 글은 `endOf()` 의 `t`, 없으면 `ENDING_COMMON`(`{n}` = 세력 이름). 자료는 `src/data.js` 의 `ENDINGS`(열네 집안 — 영상은 여섯).
  - 첫 오프닝: `introDue()`(영상이 켜져 있고 `localStorage` 의 `chunhado_intro` 가 없다) → `introPlay(done)`. [새 게임]의 누름과 도움말 '영상'의 단추(`data-a="intro"`)가 부른다. 돌기 시작해야 봤다고 적는다.
- **영상을 만든 차례**: 문구 `tools/vid33_prompt.py`(→ `art/vid33/prompts.json` — 첫 장면 그림 · 영상 · 고쳐 찍은 세 장면) → 첫 장면 그림(게임 초상 `art/ref33/` 을 참조로) → 영상(30초 · 소리) → 받은 원본은 `art/raw33/`(720 × 1280 · 열아홉 파일 226MB — 저장소에는 없다. 만든 계정의 생성 기록에 남아 있다) → **`python3 tools/vid33_make.py`** 가 ① 갈아 끼울 장면을 잇고(`SEG`) ② 색 다듬기 표를 입히고 ③ 소리 크기를 -18 LUFS 로 맞추고 ④ 540 × 960 · crf 27 로 줄여 `video/` 에 쓴다(기록 `build/v033/video.log`).
  - **색 다듬기 표**(`tools/vid33_lut.py` → `build/v033/lut/<색>.cube`): 포인트색의 색상 창 밖은 밝기만 남긴 회색으로(채도 0.10 아래의 종이 빛은 그대로). 붉은 표는 이웃한 주황 불꽃을 붉은 쪽으로 돌려 붙인다. 편마다 어느 표인지는 `vid33_make.py` 의 `ACC`. 관도(200)편(0.27 에서 만든 것)에도 입혔다.
- **음악 열여섯 곡**(`src/ui3d.js` 의 `BGM_TRACKS`): 평시 `field1 ~ 5` · 긴장 `tense` · `tense2` · 전투 `battle1 ~ 4` · 일기토 `duel` · 공성 `siege` · 제목 · 승리 · 패배. 장면에 들 때마다 그 갈래의 다음 곡.
  - 일기토: `duelOpen` 이 `playBgm('duel')`, `duClose` 가 `playBgm(bgmForState())`. 공성: `battleBgm(siege)`(`UI.battleKind`) — 내가 성을 치거나(`res.tbase >= 0`) 내 성이 맞을 때, 그리고 `bgmForState()` 에서 적이 내 성 두 칸 안에 있을 때. 곡 파일이 없으면 만든 전투 음악.
  - **줄이기**: `bgmDuck(k, ms)` — 소리 있는 영상이 도는 동안 0, 끝나면 1. 곡의 바탕 크기(`a._b` — `bgmFade` 가 움직인다) × `BGM.duck` 으로 나눠 셈해, 곡을 바꾸는 흐름과 부딪히지 않는다.
  - 만든 차례: 문구 `tools/bgm33_prompt.py` → 원본 `art/raw33/bgm/` → `python3 tools/bgm33_make.py`(갈래마다 옛 곡의 소리 크기에 맞추고 112kbps 로 — 기록 `build/v033/bgm.log`).
- **서비스 워커**(`pwa/sw.js`): 새 음악과 긴 영상은 미리 받지 않는다(합쳐 약 66MB). `keepWhole(e, c, url, r, type)` — 처음 틀 때 온 답이 파일 전체(200 이거나 206 `bytes 0-끝/전체`)이면 복사해 받아 두고, 다음부터는 구간 요청에도 잘라서 답한다.
- **만드는 차례**: `bash build/v033/apply.sh` → `tools/build.py`(네 판 — `video/` 는 `--pwa` 와 `--split` 이, `bgm/` 은 `--pwa` 가 같이 놓는다. 아티팩트에는 `bgm/` 폴더를 그대로 올린다). 시험은 `node tests/v33.js` · `python3 tests/d50.py`(영상이 실제로 돈다 — 시험 틀의 크롬은 H.264 를 튼다).

"""
rep("## 시대와 날씨 (v0.32)\n", NEW + "## 시대와 날씨 (v0.32)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
