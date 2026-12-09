# -*- coding: utf-8 -*-
"""v0.34: README 고치기(한 번만 돈다) — python3 build/v034/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.33**(소리와 영상: ", "**현재 v0.34**(손보기: 창의 깜빡임 · [외교]의 자리 · 풍향계와 바람 없음 · 누를 때까지 멈추는 장면 · 못 받은 음악 다시 받기 · 군단 창의 지도 고르기 · 낱말 줄바꿈 · 의견 보내기 · 링크 미리보기 — `build/v034/` / 0.33: 소리와 영상: ")
rep("- **서비스 워커**(`pwa/sw.js`): 새 음악과 긴 영상은 미리 받지 않는다(합쳐 약 66MB).", "- **서비스 워커**(`pwa/sw.js`): 긴 영상은 미리 받지 않는다(v0.34 부터 음악은 16곡을 모두 미리 받는다 — 아래 '손보기').")
NEW = """## 손보기 (v0.34)
- **창을 다시 그리기**(`src/ui_panels.js`): `showSheet` · `refreshSheet` · `paintDialog` · `refreshDialog` 가 마지막에 그린 글을 `el._h` 에 들고 있다가, 달라진 것이 없으면 다시 그리지 않는다. `delegate`(단추 누름)는 `_h` 를 지운다 — 누른 뒤에는 언제나 다시 그린다. '아래에 더 있습니다' 표시(`moreScan`)는 붙이기 전에 재서 켠 채로 붙인다(스며드는 전환 없이).
  - 초상 붙잡아 두기(`src/ui3d.js`): `imgKeep(u, dec)` — `porTag` · `sceneTag` 가 부른다. `gameWarm()` 은 판에 들어설 때(`startGame`) 이 판의 초상을 24장씩 받아 두고 `fontWarm()` 을 부른다.
- **이름표 글꼴**: `fontWarm()` 이 거점 · 무장 · 세력 이름의 글자를 `document.fonts.load` 로 받고, 받으면 `labelsRedraw()`(이름표의 지문을 지워 다시 그리게 한다). `document.fonts` 의 `loadingdone` 에도 같은 것을 건다.
- **[외교]**: 거점 창의 탭 줄 끝(`.tabs .tdip` — `data-a="dip"`, 탭이 아니라 외교 창을 여는 단추). 청해 온 제안이 있으면 `.new`.
- **바람**(`src/core.js` 의 `wxAt`): 세기 0 = 바람 없음 — `WX_K.calmP`(계절마다 %)만큼을 미풍의 몫에서 떼어 낸다. 화면(`wxArrow`)은 풍향계: 살(`<g transform="rotate(각도)">`) + 깃(세기만큼) · 바람이 없으면 점선 고리. `data-w`(세기의 이름) · `data-ang`(각도)은 시험이 읽는다.
- **누를 때까지 멈추는 장면**: `pwaitTap(cb)` — `pwait` 와 달리 시간으로는 넘어가지 않는다(`P.wake` 는 뜬 지 0.6초 뒤부터 받는다 · `#play.hold`). 소식 사건(`t: 'news'`)에 `hold: 1` 이 있으면 이것을 쓴다(지금은 연구를 마쳤을 때 — `techTick`). 멸망 화면은 `showFallen(e, then, 0)`.
- **음악**(`src/ui3d.js`): `BGM.dead[곡]` = 못 받은 때 · `BGM.fails[곡]` = 잇달아 못 받은 횟수. `bgmDead(f)` 는 `bgmGap(f)`(40초 × 2^(횟수−1), 가장 길게 16배)가 지나면 풀린다. `bgmLive(장면)` = 지금 틀어 볼 수 있는 곡. `BGM_FALL`(공성 · 일기토 → 전투, 긴장 → 평시)의 곡을 먼저 대신 틀고, 그것도 없으면 `synStart`(코드로 내는 음악 — `BGM.fell` 에 장면을 적는다). 그동안 `bgmProbe(장면)` 이 소리 없이 받아 보고 받아지면 바꾼다(`bgmRetryLater`).
  - 싸움곡: `battleBgm(siege)` — 이미 전투 · 공성 곡이 흐르고 있으면(`BGM.want`) 그 곡을 그대로 둔다.
  - `pwa/sw.js` 의 `BGM_FILES` 는 16곡 모두(전에 받던 여덟 곡이 앞).
- **군단 창의 작은 지도**(`smapHtml(o)`): `o.fit`(지도에 넣을 거점 — 내 거점이 아니어도) · `o.pick = { a, ids }`(누를 수 있는 거점 — 보이지 않는 동그라미 `.sm-hit` 에 `data-a` · `data-v`. 반지름은 가장 가까운 이웃과의 거리의 반, 2.4k ~ 7k) · `o.tgt`(지금 고른 곳 — 붉은 고리).
- **밀려나는 부대**(`src/fx.js`): `fxHurt(tracks, a, o, home, amp, still)` — `still` 이면 물들이기만 하고 자리는 건드리지 않는다(자리는 밀려나는 길이 옮긴다).
- **병기의 이름**: `wpName(f, k)`(`src/core.js`) — `k === 'ram'` 이면 `typeName(f, 'ram')`(벽력거를 연구했으면 '벽력거'). 화면에서는 `ramN(f)`.
- **낱말 줄바꿈**(`src/style.css`): `word-break: keep-all`. 끊기면 안 되는 짝은 `<span class="nb">`. `nbDots('A · B')` 는 마디마다 묶는다. `pcG` 의 가늠말도 `.nb`.
- **의견 보내기**: `FEEDBACK_URL`(`src/data.js` — 구글 설문) · `feedbackUrl()` 이 판 번호(`entry.734589774`)와 판 정보(`entry.1506956025` — 시대 · 세력 · 게임 속 날짜 · 난이도 · 여는 곳)를 붙인다. 메뉴의 `a.fbk`(새 창 — 아티팩트에서는 `window.open` 이 막혀 있어 `<a>`).
- **링크 미리보기**: `tools/build.py` 의 `PWA_HEAD`(og · twitter · canonical · JSON-LD — 앱판에만) · `ART_HEAD`(아티팩트 판의 `<link rel="artifact-thumbnail" href="thumb.png">` — 첫 8KB 안). 그림은 `python3 tools/make_og.py` → `pwa/icons/og.png` · `thumb.png`(1200 × 630).
- **특기**: 하후돈 · 관색 → 극장(`src/roster.js`). 옛 저장은 `deserialize` 가 고친다.
- **만드는 차례**: `bash build/v034/apply.sh` → `python3 build/v034/tool_build_og.py`(한 번) → `tools/build.py`(네 판). 시험은 `node tests/v34.js` · `python3 tests/d51.py`.

"""
rep("## 소리와 영상 (v0.33)\n", NEW + "## 소리와 영상 (v0.33)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
