# -*- coding: utf-8 -*-
"""v0.40: README 고치기(한 번만 돈다) — python3 build/v040/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.39**(", "**현재 v0.40**(진 · 망루를 힉스필드 그림으로 · 인연 맺기 창과 카드의 인연 줄 · 소환 창의 군주 줄 · 군단의 무장도 소환 · 옆 성에서 등용하면 등용한 성으로(날수) — `build/v040/` / 0.39: ")
NEW = """## 진 · 망루의 그림 · 소환 · 옆 성 등용 (v0.40)
- **진 · 망루의 그림**: `SPRITES.camp` · `SPRITES.tower`(`src/sprites.js` — 성 · 시설 · 부대의 19장 뒤에). 원본은 힉스필드에서 그린 `art/work40/raw/camp_a.png` · `tower_a.png`(투명 PNG), `tools/make_works40.py` 가 성 · 시설과 같은 법(`tools/make_sprites_ink.py` 의 건물 갈래 · 먹은 `WORK_GAMMA` 1.55 로 눌러)으로 다듬어 0.39 의 `sprites.js` 에 더한다(`build/v040/sprites40.js` → `apply.sh` 가 `src/` 로).
  - 판(`src/ui3d.js`): `workTex(t, col)` 이 그림을 그림판에 그리고 `workPaint` 가 붉은 화소(깃발)만 세력의 빛으로 물들인다(`WORK_FLAG`). 세력의 빛마다 한 번 만든다(`WORK_TEX` · `WORK_CV`). 그림이 늦게 오면 `workTexFill` 이 채운다. 지도에서의 너비는 `WORK_W`, 기준점은 `SPRITES[..].ay`.
- **소환**(`src/ui_panels.js`): `summonList(b)` 는 군단에 맡긴 성의 쉬는 무장도 낸다. `summonTag(o)` = 이름 옆의 딱지(군주 · 군단장 · 태수) — `pickOfficers` 의 `tag` 로 넘긴다(오른쪽 칸 `rt` 에 딱지를 넣지 않는다: 줄이 커진다).
- **옆 성 등용**(`src/core.js` `recruitJoin`): 등용된 사람이 다른 거점에 있었으면(`src.id !== b.id`) `st = 'travel'` · `dest = b.id` · `eta = travelTurns(src, b)`. 남의 거점에서 온 사람의 `loc` 은 등용한 거점(늘 제 세력의 거점을 가리키게). `cmdRecruit` 의 결과에 `eta`.
- **인연**: 인연 맺기 창의 줄 풀이는 `tieAlso`(함께 형제가 되는 사람)뿐, 카드의 인연 줄(`tieNote`)은 배우자 · 의형제를 한 번씩만 적는다.
- **만드는 차례**: `python3 tools/make_works40.py` → `bash build/v040/apply.sh` → `tools/build.py`(네 판). 시험은 `node tests/v40.js` · `python3 tests/d57.py`.

"""
rep("## 징병 한도 · 병영의 수 (v0.39)\n", NEW + "## 징병 한도 · 병영의 수 (v0.39)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
