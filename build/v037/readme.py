# -*- coding: utf-8 -*-
"""v0.37: README 고치기(한 번만 돈다) — python3 build/v037/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.36**(살림과 벼슬: ", "**현재 v0.37**(사람과 그림: 의형제는 셋까지 한 무리 · 맺는 자리의 말과 그림 · 신무장 · 아이의 장성 알림과 열전 · 보물 그림 · 저수 · 영상 네 편의 장면 다시 찍기 — `build/v037/` / 0.36: 살림과 벼슬: ")
NEW = """## 사람과 그림 (v0.37)
- **의형제의 무리**(`src/core.js`): `swornDirect(o)` · `swornGroup(o)`(직접 맺은 사이 + 역사의 의형제를 따라 모은 무리 — 세상을 떠난 사람도 남는다) · `swornFull(o)`. `tieErr` 는 두 무리의 합이 `TIE_K.sworn`(3)을 넘는가 · 무리 사이에 혈연 · 부부가 있는가를 보고, `cmdTie` 는 두 무리의 모든 짝을 `G.ties` 에 넣는다(`res.also` = 함께 형제가 된 사람들).
- **혼인**: 아내에게 살아 있는 남편이 있을 때만 막는다(`spouseOf(신부)`). 아이를 낳는 아내는 `wivesOf(o)` 가운데 `wifeOf(o)` 가 해마다 돌아가며 고른다.
- **맺는 자리**(`src/ui_panels.js`): `tieScene(a, b, kind, also)` — 말은 `TIE_LINES`(말투 `toneOf` 마다 둘씩) · `tieLines` 가 차례(형 · 신랑이 먼저)를 정한다. 그림은 장면 칸의 `ev_oath` · `ev_wedding`.
- **신무장**: 정의는 기기의 `localStorage['chunhado_custom']`(`customLoad` · `customSave`), 틀은 `CUSTOM_K` · `CUSTOM_POR`. `customClean(x)` 가 값을 다듬고 `customAdd(defs)` 가 새 판의 `G.officers` 끝에 넣는다(`o.cust = 1` — 이 판에서 태어난 아이 `o.kid` 와 같은 자리). 화면은 새 판 창의 `[신무장]` → `flowCustom` · `flowCustomEdit`.
- **아이**: 장성하면 사건 `{ t: 'grown', id }`(내 세력 · 지켜보는 판이 아닐 때) → `presentEvent` 가 `grownNote` · `grownLine`(`GROWN_LINES`)으로 알리고 누를 때까지 멈춘다. 태어난 곳은 `o.bp`. 열전은 `src/bios.js` 의 `kidBio(o)`(`KID_BIO` · `KID_FLAW` · `KID_APT`) · 신무장은 `custBio(o)`.
- **그림 묶음 n37**(`src/assets_n37.js` — `tools/make_pack37.py`): 흉상 칸에 신무장의 초상 30 + `jushou`(다시 그린 저수 — `src/assets.js` 의 옛 그림을 덮는다) + 보물 `it_<id>` 25, 장면 칸에 초상 31 + `ev_oath` · `ev_wedding`. 보물 그림은 `itemPic(it, cls)` · `itemCard(it, head)`.
- **영상**: `tools/vid37_prompt.py`(문구) → 받은 장면 `art/vid37/fix_*.mp4` → `tools/vid37_make.py`(갈아 끼우는 자리는 그 파일의 머리말 · 기록은 `build/v037/video.log`). 원본과 새 장면은 저장소에 올리지 않는다(`video/` 의 줄인 파일만). 이름이 그대로라 `pwa/sw.js` 의 `STALE` 에 `vid37` 한 줄을 더했다(받아 둔 옛 영상을 한 번 지운다).
- **나눠 받는 판(아티팩트)의 그림 순위**(`tools/build.py`): `scnPut(o, pri)` — 바탕 `data/scenes.json` 은 0, 그림 묶음은 `PACKS` 의 차례대로 1, 2, 3. 순위가 낮은 것이 늦게 와도 높은 것을 덮지 못한다(초상은 `PORP`). 묶음이 바탕의 그림을 덮을 때(저수) 받아 오는 차례에 따라 옛 그림이 남던 것을 막는다.
- **만드는 차례**: `python3 tools/make_pack37.py` → `bash build/v037/apply.sh` → `tools/build.py`(네 판). 시험은 `node tests/v37.js` · `python3 tests/d54.py`.

"""
rep("## 살림과 벼슬 (v0.36)\n", NEW + "## 살림과 벼슬 (v0.36)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
