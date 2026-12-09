# -*- coding: utf-8 -*-
"""v0.39: README 고치기(한 번만 돈다) — python3 build/v039/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.38**(", "**현재 v0.39**(레벨 올리기를 0.37 의 값으로 되돌림 · 군주의 작위가 임명의 위를 정함 · [태수] · [관직] 단추를 명령 줄로 · 징병 한도 50,000 · 70,000 · 100,000 · 병영을 하나 더 지을 때마다 +20% · 관은병을 다시 그림 — `build/v039/` / 0.38: ")
NEW = """## 징병 한도 · 병영의 수 (v0.39)
- **한도**(`src/core.js`): `draftCap(b)` = `draftCapOf(b, 가장 높은 병영의 단계, 다 지은 병영의 수)` = `TROOP_CAP[성의 크기]` × `TROOP_CAP_LV[단계]` × (1 + `TROOP_CAP_MORE` × (수 − 1)). 수는 `facCount(b, 'barracks')`(다 지은 것만). 징병량 `draftAmount` 는 전처럼 `bestFacLv` 한 곳만 본다.
- **화면**(`src/ui_panels.js`): `lotEffect` 의 병영 카드(늘어나는 한도) · `upNote`(올린 뒤의 실제 한도) · `flowDraft` 의 알림 · 도움말.
- **그림**: 다시 그린 관은병은 `tools/make_pack39.py` 가 0.37 의 묶음(`art/pack37/assets_n37.js`)에 더해 `art/pack39/assets_n37.js` 로 쓴다(`build/v039/apply.sh` 가 `src/` 로 옮긴다). 아티팩트에서는 묶음 파일의 이름(지문)이 바뀐다 — 옛 이름의 파일은 0.37 · 0.38 의 스냅샷이 쓰므로 그대로 둔다.
- **만드는 차례**: `python3 tools/make_pack39.py` → `bash build/v039/apply.sh` → `tools/build.py`(네 판). 시험은 `node tests/v39.js` · `python3 tests/d56.py`.

## 임명의 한계 · 단추 자리 · 레벨 올리기 되돌림 (v0.39)
- **임명의 한계**(`src/data.js` `RANK_BY_TITLE` · `COURT_END`, `src/core.js`): `courtOn()` = 조정이 있는가(`COURT_END` 년 전 · 황제를 칭한 세력 없음 · `G.court !== 0`), `rankCap(f)` = 그 세력이 지금 임명할 수 있는 가장 높은 품계(조정이 없으면 끝까지), `rankNeedTitle(r)` = 그 품계에 필요한 작위. `rankErr` · `rankAuto` 가 이것을 본다(앉아 있는 사람은 내리지 않는다). `titleTick()` 이 턴마다(`roundEnd`) 작위가 오르내린 것 · 조정이 사라진 것을 알린다 — 알린 작위는 `F.tl`, 조정은 `G.court`(1 있음 · 0 없음 — 한번 0 이 되면 돌아오지 않는다). 옛 저장은 `titleInit()`.
- **단추**(`src/ui_panels.js` 거점 창의 [인재] 탭): 명령 줄에 `cmd('gov', '태수', …)` · `cmd('ranks', '관직', …)`. 태수를 적은 줄(`.note.govn`)에는 단추가 없다.
- **레벨 올리기**(`UP_K`): 값은 0.37 의 것(모든 시설 금 400 · 800 / 공사량 500 · 800 / 정치 조건 없음 / AI 는 금 300 이 남으면). 갈래마다 값을 주는 틀(`upCost` · `upBuild` · `upPol`)은 남겼다 — `tests/v38.js` 의 A · B 와 `tests/d55.py` 의 53 은 0.38 의 값을 넣어 그 틀을 본다. `UP_K38` · `upFix39()` 는 0.38 의 저장에서 비싼 값으로 올리던 시설의 공사량을 줄이고 더 낸 금을 돌려주는 데만 쓴다(`G.up39`).

"""
rep("## 레벨 올리기 · AI 의 진과 망루 (v0.38)\n", NEW + "## 레벨 올리기 · AI 의 진과 망루 (v0.38)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
