# -*- coding: utf-8 -*-
"""v0.30: README 고치기(한 번만 돈다) — python3 build/v030/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.29**(움직임과 위임 묶음: ", "**현재 v0.30**(규칙 묶음 ①: 난이도 쉬움 · 보통 · 어려움 · 새 계략 진정 · 복병 · 이간 · 관직과 태수 임명 · 군단장의 지력 · 통솔 · 기병 전법과 땅 — `build/v030/` / 0.29: 움직임과 위임 묶음 — ")
NEW = """## 규칙 묶음 ① (v0.30)
- **난이도**(`src/data.js` 의 `DIFF` · `DIFF_ORDER`): `G.diff`(없으면 보통). `diffOf()` · `diffAI(f)`(플레이어가 있는 판의 다른 세력에만 건다 — `G.aiOnly` 에는 걸지 않는다) · `diffText(k)`(고르는 화면의 글). 거는 곳: `goldIncome` · `foodIncome`(inc) · `draftAmount` 와 `aiInternal` 의 징병 한도(draft) · `aiNeed(f, T, def, mul)`(need — `aiOffense` 가 쓴다) · `recruitTerms`(recruit) · `ployChance`(ploy). `newGame(f, seed, scen, life, diff)`. 재는 법은 CHANGELOG 의 v0.30 1번(내 자리도 AI 가 두게 하고 `diffAI` 만 바꿔 돌린다).
- **계략**(`PLOYS` 4 진정 `calm` · 5 복병 `ambush` · 6 이간 `discord` — 앞의 넷은 제자리. 숫자는 `PLOY_K`, 적 부대를 고르는 계략의 자리는 `PLOY_FOE`): `ployTargets` · `ployChance`(`ploy.base` · `ploy.mul`) · `unitPloy0`(진정은 여기서 끝난다) · `applyPloy`(복병 · 이간) · `calmList(u)` · `discordVictim(tu)`. 화면은 `targetActions`(복병은 숲 · 구릉에 섰을 때만, 이간은 대상 곁에 제 편이 있을 때만 줄에 넣는다) · 부대 창의 `calm` 단추 · `resultMsg` · `fx.js` 의 계략 갈래. AI 는 `aiUnitAct` 의 '새 계략' 갈래.
- **관직 · 작위**: `RANKS`(품계 13) · `RANK_STEP` · `RANK_CAP` · `rankOf(o)` · `rankName` · `rankNext` · `TITLES` · `titleOf(f)`. `cmdCap` 은 `rankOf(o) × RANK_CAP` 을 더한다(0.29 의 값과 같다).
- **태수**: `b.gov`(임명한 무장 id — 없으면 자동) · `govAuto(b)` · `baseGov(b)` · `govPicked(b)` · `govK(b, 'pol' | 'ldr')`(`GOV_K`) · `cmdGov(b, id)`(id −1 = 자동으로). 거는 곳: `goldIncome` · `foodIncome` · `baseDefVal` · `cmdDraft` 의 치안. 화면은 거점 창의 `.note.govn` 줄(직할 거점은 [인재] 탭 — 창 맨 위에 두면 명령 단추가 밀려 내려간다, `tests/d44.py`)과 `gov` 단추(→ `pickOfficers`).
- **군단장**: `corpsLeadAp(L)`(매력 ÷ 5 + 지력 몫 — `corpsRegen`) · `corpsLeadMor(L)`(통솔 몫 — `aiDeploy` 가 군단의 부대에 더한다). 숫자는 `CORPS_LEAD`.
- **기병 전법과 땅**: 전법의 `noRiver`(0.29 까지 `noForest`) — `tacticTargets`. `tacticTerrK(u, d)`(평지끼리 피해 × `TERR_K.cavTacPlain`) · `tacticTerrP(u, d)`(성공률 — 숲 `cavTacForest`, 평지끼리 `cavTacOpen`).
- **만드는 차례**: `bash build/v030/apply.sh` → `tools/build.py`(네 판). 시험은 `node tests/v30.js` · `python3 tests/d47.py`.
- **옛 판의 자리**: 아티팩트에는 0.27 부터 남기고, 0.24 ~ 0.26 의 스냅샷 · 소스 묶음과 그 판들의 그림 묶음(`data/por-…` · `data/scn-…` — `build/oldpacks/` 에 다시 만든 것)은 저장소에 둔다(`tools/deploy_repo.py` 의 `ARCHIVE` · `OLDPACKS`).

"""
rep("## 움직임과 위임 묶음 (v0.29)\n", NEW + "## 움직임과 위임 묶음 (v0.29)\n")
rep("(120까지 — **v0.29 부터 30 + 도시 × 12, 160까지**: `CORPS_AP`)", "(120까지 — **v0.29 부터 30 + 도시 × 12, 160까지**: `CORPS_AP` · **v0.30 부터 군단장의 지력 몫이 더해진다**: `corpsLeadAp`)")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
