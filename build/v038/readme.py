# -*- coding: utf-8 -*-
"""v0.38: README 고치기(한 번만 돈다) — python3 build/v038/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.37**(사람과 그림: ", "**현재 v0.38**(시설 레벨 올리기를 훨씬 어렵게 — 시장 · 농장은 금 3,000 / 8,000 · 정치 70 / 85 · AI 세력도 진 · 망루를 쓴다 — `build/v038/` / 0.37: 사람과 그림: ")
NEW = """## 레벨 올리기 · AI 의 진과 망루 (v0.38)
- **시설 올리기의 값**(`src/data.js` 의 `UP_K`): 시설의 갈래마다 `[0, Lv1→2, Lv2→3]` — `cost`(금) · `build`(공사량) · `pol`(맡는 무장 가운데 가장 높은 정치). `market` · `farm` 이 따로 있고 나머지는 `def`. 0.36 ~ 0.37 의 `UP_COST` · `UP_BUILD` 는 없앴다.
  - `src/core.js`: `upCost(t, lv)` · `upBuild(t, lv)` · `upPol(t, lv)` · `upFit(b, t, lv)`(그 일을 이끌 만한 쉬는 무장). `upgradeErr` 가 금과 "정치가 되는 쉬는 무장이 있는가"를 보고, `cmdUpgrade` 가 고른 사람들의 가장 높은 정치를 본다. 올리던 중인 시설은 `fac.up.need` 에 적힌 옛 값대로 끝난다.
  - AI(`src/ai.js` 의 `aiInternal`): 값을 치르고도 `UP_K.aiKeep` 이 남을 때만, 정치가 되는 사람에게 맡긴다.
- **AI 의 진 · 망루**(`src/ai.js` — 값은 `src/data.js` 의 `AI_WAR`):
  - `aiDeploy` 가 싸우러 나가는 부대(공격 · 방어)에 군자금을 싣는다(`AI_WAR.gold` — [싣고도 성에 남을 금, 싣는 금]). 내 군단(`AISCOPE`) · 수송대는 싣지 않는다.
  - `aiCampSiege(u, T)`: 성을 칠 자리에 이르렀을 때 치기 전에 한 번(`u.ai.camp`) — 내구가 `campDur` 넘게 남고 수비 800 이상인 성. `aiFieldWork(u, mode)`: 그 턴에 칠 것이 없을 때 — 적 부대가 `towerNear` 안이면 망루(제 망루의 `towerGap` 안 · 길목 `towerChoke(c, r)` · 다섯 개가 찼으면 아니다), 지키는 부대는 적이 두 칸 안이면 진.
  - `aiWorksTidy(f)`: AI 세력의 차례가 시작될 때 쓰지 않는 것을 걷는다(`w.idle` 을 센다 — 진 `tidyCamp` 턴, 망루 `tidyTower` 턴).
  - `aiWorkNote(u, res, kind)`: 내 부대 · 거점의 여섯 칸 안이면 기록 + 사건 `{ t: 'work', f, kind, c, r, n }` → `presentEvent` 가 그 칸을 비추고 `syncScene()`.
  - `towerChoke(c, r)`(`src/core.js`): 둘레의 다닐 수 있는 칸들이 그 칸 없이 서로 이어지지 않으면 길목.
- **명부의 나이**(`build/v038/s4_roster.py`): 가족의 나이가 어긋나던 일곱 사람(서모 · 노씨 · 교현 · 신의 · 하후덕 · 미부인 · 오씨)의 `by`(세 사람은 `hd` · `dy` 와 219년 뒤 네 판의 자리 `pl` 도)를 `src/roster.js` 에서 바로 고친다. 명부를 만드는 도구(`tools/hist23.py` — 해를 모르는 사람은 등장하는 해 − 16쯤)는 고치지 않았으므로, **도구를 다시 돌리면 이 고침을 다시 입혀야 한다**(시험 `tests/v38.js` 의 J 가 잡아 준다). 옛 저장은 `rosterFix38()`(`ROSTER_FIX38` · `G.r38`)이 처음 열 때 맞춘다.
- **만드는 차례**: `bash build/v038/apply.sh` → `tools/build.py`(네 판). 시험은 `node tests/v38.js` · `python3 tests/d55.py`.

"""
rep("## 사람과 그림 (v0.37)\n", NEW + "## 사람과 그림 (v0.37)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
