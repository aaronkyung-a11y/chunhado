# -*- coding: utf-8 -*-
"""v0.35: README 고치기(한 번만 돈다) — python3 build/v035/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.34**(손보기: ", "**현재 v0.35**(싸움: 시설 파괴 없앰 · 충차와 벽력거 · 군자금(진 · 망루 · 독려 · 징발) · 불길 · 큰 산 · 연노 · 거듦 · 계략의 모습 · 일기토 곡과 화살 소리 — `build/v035/` / 0.34: 손보기: ")
NEW = """## 싸움 (v0.35)
- **군자금**(`src/core.js`): 싸우는 부대도 금을 싣는다(`cmdDeploy` 의 `spec.gold` — 전부터 있던 수송대의 것과 같은 칸 `u.gold`. 성에 들어가면 그 성의 금). `cmdWar(u, kind)` — `camp`(진) · `tower`(망루) · `cheer`(독려) · `forage`(징발), 할 수 없는 까닭은 `warErr(u, kind)`. 값은 `WAR_K`(`src/data.js`).
  - 진 · 망루는 `G.works = [{ id, t: 'camp' | 'tower', f, c, r, hp }]`(저장에 담긴다 — 옛 저장은 `reindex` 가 빈 목록으로), 칸 찾기는 `WAT[K(c, r)]` · `workAt` · `towerAt` · `campOf(u)` · `worksOf(f, t)`. 만들고 없애는 것은 `workAdd` · `workRemove` 만.
  - 진: `defMods` 에서 받는 피해 × `WAR_K.campDef`, `phaseStart` 에서 기력 + `campMorale`. 남의 부대가 들어서면 사라진다(`unitMove` — `res.razed`).
  - 망루: `moveCost` 가 99(누구도 못 지난다 — `longPath` 는 `towerPath` 를 더해 '돌아갈 길이 없으면 다가가 부순다'), `towersFire(f)` 가 `phaseStart(f)` 에서 `towerRange` 안의 적 하나를 쏜다(사건 `t: 'tower'`). 치는 쪽은 `attackTargets` 의 `{ kind: 'work', w }` → `unitAttack0` 의 망루 갈래(반격 없음 · 충차 두 배).
  - 화면: 부대 창의 `[군자금]`(`data-a="war"` → `flowWar(u)` — 창 하나에 넷) · 출진 창 ②의 금 한 줄(`data-i="gold"`) · 지도의 그림은 `workTex(t, 세력의 빛)`(캔버스에 먹으로 그린다 — `R3.works`) · 망루가 쏘는 장면 `fxTower(e, done)`.
  - AI 는 짓지 않는다. 닿는 남의 망루는 부순다(`ai.js` — 칠 부대 · 성이 없을 때).
- **충차 · 벽력거**: `UNIT_TYPES.ram.def` 0.70 → 0.95 · `VS_TYPE.ram` 1.3 → 1.1 · `RAM_K.baseCounter` 0.5(성의 반격) · `TECH_K.trebRange` 3. 노병의 되쏘기는 `bowBack(d, u)` — 제 사거리 안이고 큰 산에 막히지 않았을 때만.
  - 돌: `fxStone(tracks, a, from, to)`(`src/fx.js`) · 소리 `trebfire` · `stonehit` · `stonewall`.
- **시설 파괴 없음**: `attackTargets` 가 시설을 내놓지 않고 `facUnder` 는 늘 null. `unitAttack0` 의 시설 갈래는 남아 있으나 닿지 않는다(불 · `sackBase` 는 그대로).
- **불길**: `FIRE_K`(`pass` 지나는 칸마다 · `passM` 기력 · `stop` 멈춘 칸 · `mp` 불 칸의 이동력 덤 · `keep` 이 피해로는 이만큼은 남는다). `unitMove` 가 길 위의 불 칸을 세어 깎고 `u.oB` · `u.oBm` 에 적어 두면 `unitUndoMove` 가 되돌린다. 사건 `move` 에 `burn` · `hot`(재생이 적는다).
- **큰 산**: `losBlocked(c1, r1, c2, r2)` — 두 칸 떨어진 두 자리의 사이 칸(둘 모두의 이웃)이 모두 `'m'` 인가. `shotBlocked(u, c, r)` 는 노병일 때만 참(벽력거 · 계략은 넘어간다). `attackTargets` · `aimInRange` · 전법의 대상이 본다.
- **모습**: 거듦 = `res.sup`(`c` · `r` 가 더해졌다) → `fx.js` 가 거드는 부대를 달려들게(쏘게) 하고 `resultFx` 가 `supLine(s)` 의 한마디와 피해를 띄운다 · 연노 = `res.rep` → 화살 무리를 한 번 더 · 이간 = 속은 부대가 `res.vc` · `res.vr` 쪽으로 달려든다 · 혼란 · 위보 = `phaseStart` 가 사건 `t: 'stat'` 을 내고 재생이 `fxDaze(e)` 와 한 줄로.
- **소리**: `tools/make_audio_v035.py` — `art/raw35/`(받은 후보) → `art/sfx35/`(다듬은 것). `build/v035/s2_sound.py` 가 다섯을 `SFX_DATA` 에 넣고 `build/v035/apply.sh` 가 `art/sfx35/duel.mp3` 를 `bgm/duel.mp3` 로 옮긴다. 고른 까닭은 `build/v035/audio.log`.
- **만드는 차례**: `bash build/v035/apply.sh` → `tools/build.py`(네 판). 시험은 `node tests/v35.js` · `python3 tests/d52.py`.

"""
rep("## 손보기 (v0.34)\n", NEW + "## 손보기 (v0.34)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
