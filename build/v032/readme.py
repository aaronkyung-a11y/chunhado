# -*- coding: utf-8 -*-
"""v0.32: README 고치기(한 번만 돈다) — python3 build/v032/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.31**(규칙 묶음 ②: ", "**현재 v0.32**(시대와 날씨: 시대 고르기 화면 — 큰 제목 + 세력 판도 지도 · 221년 이릉대전 · 계절 · 날씨 · 바람 · 구름이 덮였다 걷히는 전환 — `build/v032/` / 0.31: 규칙 묶음 ② — ")
NEW = """## 시대와 날씨 (v0.32)
- **221년 이릉대전**: `tools/hist23.py` 의 `SCEN`(아홉 시대)에 221 을 더했다. `titles`(그 시대에 이미 가진 작위)는 `tools/roster23.py` 가 세력의 `tt` 로 넣고, `newGame` 이 `G.factions[i].tt` 로 옮긴다 — `titleOf(f)` 는 도시 수로 매긴 작위가 `tt` 보다 낮아지지 않게 한다. 명부는 0.25 와 같은 법(`POOL=1 P253=art/por25_scenes.tsv python3 tools/roster23.py`)으로 다시 만들고, `build/v032/s1_scen.py` 가 '무장 508명 · 앞선 여덟 시대가 0.31 과 같다'를 확인한다.
- **계절 · 날씨 · 바람**(`src/data.js` 의 `WX_K` · `SEASONS` · `WIND_TO` · `WIND_NAME` · `WIND_OPP` · `WIND_ANG` · `WIND_STR`):
  - `seasonOf(month)` · `turnMonth(t)` · **`wxAt(t)`** → `{ s 계절, rain, snow, dir 바람이 부는 쪽(0 ~ 5 — 칸의 여섯 이웃과 같은 차례), str 세기(1 ~ 3) }` · `wxNow()` · `wxText(x)`. `wxRoll(key, e)` 가 판의 씨앗(`G.seed0`)과 턴으로 정한다 — **난수 흐름(`G.seed`)을 쓰지 않고 저장할 것도 없다.** 그래서 다음 턴의 날씨를 미리 보인다.
  - 거는 곳: `uMaxMpAt(u, t)`(겨울 × `snowMp` — `uMaxMp` · `marchTurns` 가 쓴다) · `roundEnd` 의 불(비 · 눈이면 `rainBurn` 씩 줄고 번지지 않는다 · 세기 2 면 `wxDown` 쪽의 숲으로 · 강풍이면 줄지 않고 그 칸으로) · `ployChance` 의 화계(`wxFireTerms(u, tu)` → `{ rain, wind, sum }`) · `hexDir(c1, r1, c2, r2)`.
  - **`WX_K.on`**: 브라우저에서 1, node 에서 0(`typeof document`). 0 이면 0.31 과 똑같이 돈다(난수 흐름까지) — `tests/v32.js` 의 E 가 0.31 의 소스(`build/logs/v032/src031`)와 견준다. 규칙 시험은 날씨 없이 돌고, 날씨를 켠 것은 v32 · d49 와 `WX=1` 로 도는 sim · fuzz · zonecheck 하나씩. 화면 시험 도구(`tests/browser.py`)는 `WX_K.on` · `WIPE_K.on` 을 0 으로 두고 연다(환경 변수 `WX` · `WIPE`).
  - 화면(`src/ui_panels.js`): `wxPaint()`(`refreshHud` 가 부른다 — 표 `#wx` · 계절의 빛 `#wxtint` · 비와 눈 `#wxfx`) · `showWx()`(창) · `wxEffects(x)` · `wxFireNote(u, tu)`(화계 단추) · `wxCap()`(새 턴의 자막).
- **구름 전환**(`WIPE_K` · `#wipe`): `cloudWipe(opt, mid, done)` — 덮고(`inMs`) → `mid()` → 글(`opt.big` · `sub`)을 보이고(`holdMs` — 덮인 모습이 그려진 뒤부터 센다) → 걷힌다(`outMs`) → `done()`. `opt.covered` 는 덮인 채 시작. `wipeEnd()` 는 곧바로 끝낸다(누르면 부른다). 부르는 곳: `presentRound`(계절이 바뀌는 턴 — `seasonTurn()` · `seasonOpt()`) · `finishPlayback`(재생을 끄거나 건너뛴 턴) · `startGame(noWipe)` → `enterWipe(big, sub)` · `showFallen` → `showFallen0` · `succShow` → `succShow0`. 구름 그림은 `tools/cloud32.py` 가 셈으로 그린 `build/v032/cloud.webp`(CSS 의 `--cloud`).
- **시대 고르기 화면**: `showFactionSelect` 의 카드(`.era-card`) · `eraMapHtml(S, sel)`(SVG — 도시 `circle[stroke]` · 관문 `rect` · 누르는 자리 `.em-hit[data-a=f]`) · 세력의 표 `.elg`. `cityCount()` 는 글에 적는 도시의 수(43).
- **CSS 의 이름**: 상태를 나타내는 클래스는 앞가지를 붙인다(`wp-cap` · `wx-f1`). 맨몸의 `.cap` · `.a` 가 옛 규칙에 있어 겹쳤다(구름이 10px 모자랐다).
- **만드는 차례**: `bash build/v032/apply.sh` → `tools/build.py`(네 판). 시험은 `OLD=build/logs/v032/src031 node tests/v32.js` · `python3 tests/d49.py`.

"""
rep("## 규칙 묶음 ② (v0.31)\n", NEW + "## 규칙 묶음 ② (v0.31)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
