# -*- coding: utf-8 -*-
"""v0.31: README 고치기(한 번만 돈다) — python3 build/v031/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.30**(규칙 묶음 ①: ", "**현재 v0.31**(규칙 묶음 ②: 보물과 명마 25가지 · 결혼과 의형제(곁에서 거듦 · 부부의 아이) · 싸움터의 설전 · 걸어오는 설전 · 붙잡기 · 항복 권고 · 기술 연구 여섯 가지와 상위 병종 — `build/v031/` / 0.30: 규칙 묶음 ① — ")
NEW = """## 규칙 묶음 ② (v0.31)
- **보물과 명마**(`src/data.js` 의 `ITEMS` 25 · `ITEM_KIND` · `ITEM_STATS` · `ITEM_K`): `G.items[id] = { o: 가진 무장 | -1, f: 보물고의 세력 | -1, b: 숨은 도시 | -1 }`. `itemsInit()`(새 판 · 옛 저장을 열 때 — 시대의 해로 `itemOwner0`) · `itemsOf(o)` · `itemsOfFac(f)` · `itemsHiddenAt(b)` · `itemBonus(o, stat)` · `itemHas(o, kind)`. 능력에는 **넣고 뺄 때 바로 더하고 뺀다**(`itemFx` — 그래서 능력이 100 을 넘는다. 아이가 닮는 능력은 덤을 뺀 값). 옮기는 곳: `itemsSeize`(`captureOfficer`) · `itemsLeave`(`officerDies` · 처형) · `itemsInherit`(`succeed`) · `itemsFall`(`checkFaction`) · `cmdSearch` 의 보물 갈래 · `cmdItemGive(f, iid, oid)` · `cmdItemTake(f, iid)`. 명마: `destroyUnit` · `captureBase` 의 사로잡기에서 `itemHas(o, 'horse')` 를 뺀다. AI 는 `aiItems(f)`. 화면은 `flowItems` · `flowItemGive` · `flowItemTake` · 무장 카드의 `offActs(o)` · `itemNote(o)`.
- **결혼과 의형제**(`TIE_K` · `TIE_NAME`): `G.ties = [{ k: 'sworn' | 'wed', a, b, y }]`. `tieErr(f, a, b, kind)` · `tieCands(o)` · `cmdTie(f, aid, bid, kind)` · `tieMate(o)`(같은 세력에 있는 짝) · `swornHas` · `spouseOf` · `wifeOf`. 충성은 `loyNat`(짝이 같은 세력에 있으면 100) · 등용은 `recruitTerms`(p 0). 군주와 맺으면 `bondUnder` 가 역사의 인연과 같이 본다. **곁에서 거듦**: `unitsTie(u, s)`(두 부대 사이의 인연) → `tieSupport(u, d)`(거들 부대) → `unitAttack0` 의 `res.sup`(`TIE_K.sup` 배 · 반격 없음) — 역사의 의형제 · 부부(`BONDS`)도 `tieClose` 로 함께 본다. `attackExpect` 의 `sup`. 아이: `makeKid(o, used, mom)` · `birthTick` 의 `TIE_K.wedP`. AI 는 `aiTies(f)`(해가 바뀔 때). 화면은 `flowTie(o)`.
- **설전의 쓸모**(`TALK_K` · `YIELD_K`):
  - 싸움터: `uTalker(u)` · `debateTargets(u)` · `debateChance(u, t)` · `unitDebate0(u, t)`(받을지 → `debateBattle` → `debateFinish`) · 화면은 `targetActions` 의 `debate` · `talkOutHtml` · `resultMsg`.
  - 걸어오는 설전: `aiWantsTalk(u, t)` · `aiDebate(u, t)` → 내 부대면 `G.talks` 에 쌓아 두고(`talkAsks`) 내 차례에 `talkAskAnswer(aid, did, yes)` — 화면 `flowTalkAsk`. 답하지 않으면 `talkAsksLapse`.
  - 붙잡기: `cmdRecruit` 의 남의 무장 갈래에서 `recruitJoin(b, o, t, far)` 을 떼어 내고, 내 무장이 넘어가게 된 때(`poachGuard(t)` 가 있으면) `poachHold` 로 `G.holds` 에 둔다 → `poachTalkNew(tid)` · `poachAnswer(tid, S)` · `poachLapse`. 화면 `flowPoachHold`.
  - 항복 권고: `yieldCan(f, t)`(빈 글이면 된다) · `yieldTerms` · `yieldChance` · `cmdYield(b, id, t, S)` · **`facSurrender(t, f)`**(거점 · 부대 · 무장 · 포로 · 보물고를 넘긴다). 화면은 외교 창의 `yield` 단추(조건이 설 때만) · `flowYield` · `flowYieldTalk` · `showFallen` 의 항복 글.
  - 시험 도구(`tests/browser.py`)는 `TALK_K.aiAsk` · `TALK_K.hold` 를 0 으로 두고 연다(환경 변수 `AI_TALK` · `HOLD`).
- **기술 연구**(`TECHS` 6 · `TECH_K`): `G.factions[f].tech = { done: { id: 마친 턴 }, cur: { id, left, b, t0 } | null }`(`techOf(f)`). `techHas(f, id)` · `techTop(f, type)`(그 병종의 가장 높은 연구 — 이름 `typeName(f, type)` · `uTypeName(u)`, 병사 그림 `sol`) · `techErr(f, id, b)` · `cmdResearch(b, id)` · `techTick(f)`(`phaseStart`) · `techMul(a, d)`(`dmgBase`) · `uRange(u)`(벽력거 2) · 연노의 한 번 더는 `unitAttack0` 의 `res.rep`. AI 는 `aiTech(f)`(`TECH_K.aiFrom` 턴부터 · 하나를 마치면 `aiGap` 턴을 쉰다 — 재 본 값은 CHANGELOG 의 v0.31 4번, 재는 도구는 `build/v031/measure.js`). 화면은 `flowTech(b)` · `solBuild`(`src/ui3d.js` — `SOLDIERS[techTop().sol]`).
- **병사 그림**: `src/soldiers.js` 의 열쇠 16(0.29 의 아홉 + `bow1` · `bow2` · `cav1` · `spear1` · `halberd1` · `ram1` · `ram1_v`). `tools/sol31_prompt.py` → `art/raw31/`(저장소에는 없다) → `tools/sol31_make.py` → `build/v031/soldiers.js` → `build/v031/s8_sol.py`.
- **이름의 겹침**: 규칙(`core.js` · `ai.js` · `data.js`)과 화면(`ui_panels.js` · `ui3d.js` …)은 브라우저에서 한 이름터를 쓴다 — 맨 위 이름이 두 파일에 겹치면 뒤의 것이 앞의 것을 덮는다(node 의 규칙 시험은 화면 파일을 읽지 않아 모른다). `tests/v31.js` 의 E 가 `src/*.js` 를 훑어 겹친 이름이 없는지 본다.
- **만드는 차례**: `bash build/v031/apply.sh` → `tools/build.py`(네 판). 시험은 `node tests/v31.js` · `python3 tests/d48.py`.

"""
rep("## 규칙 묶음 ① (v0.30)\n", NEW + "## 규칙 묶음 ① (v0.30)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
