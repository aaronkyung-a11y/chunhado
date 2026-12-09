# -*- coding: utf-8 -*-
"""v0.36: README 고치기(한 번만 돈다) — python3 build/v036/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.35**(싸움: ", "**현재 v0.36**(살림과 벼슬: 징병 한도 · 연구 열 가지(맡을 무장 · 시설 Lv2) · 시설 레벨 올리기 · 보수 · 포로(유지비 · 도망 · 옆 성에서 등용) · 소환 · 관직(임명 · 무관과 문관) — `build/v036/` / 0.35: 싸움: ")
NEW = """## 살림과 벼슬 (v0.36)
- **관직**(`src/data.js` · `src/core.js`): 줄기 둘 — `RANKS`(무관) · `RANKS_CIV`(문관). `RANK_FREE`(3) 품계까지는 공적대로(`rankMerit`), 그 위는 임명받은 자리 `o.rk`(임명한 세력 `o.rkF` · 줄기 `o.tr` · 더해 둔 능력의 덤 `o.rb`). 자리 수 `RANK_SEATS` · 덤 `RANK_BONUS`(무관 통솔 · 무력 / 문관 지력 · 정치 — `RANK_STAT`).
  - `rankOf(o)` 가 품계를 돌려주며 자리를 거둘 일(세력을 옮김 · 공적이 모자람)도 여기서 한다. 앉히고 내리는 것은 `rankSet(o, r, tr)` 하나뿐(덤을 능력값에 더하고 뺀다 — 보물과 같은 법). 화면 · AI 는 `cmdAppoint(oid, r, tr)` · `rankAuto(f)`(빈자리를 공적 순으로 — 내리지는 않는다) · `rankErr` · `rankSeatsLeft` · `rankPool` 을 쓴다.
  - 지휘 한도 `cmdCap`: 품계 × `RANK_CAP` 은 군주와 무관만 끝까지(문관은 `RANK_FREE` 의 몫까지). 옛 저장은 `deserialize` 가 한 번 자동 임명한다(`G.rk36`).
  - 화면: [인재] 탭의 `[관직]`(`flowRanks`) · 무장 카드의 `rankNoteHtml(o)`.
- **보수**: `PAY_K` — `payOf(o)` = base + per × 품계, `payMonth()` 가 달이 바뀔 때 `payBase(o)`(그 무장이 있는 도시 · 없으면 가장 가까운 내 도시)의 금에서 준다. 모자라면 품계 높은 순으로 주고 못 받은 사람은 충성 −`PAY_K.loy`.
- **연구**: `TECHS` 열 가지(다섯 병종 × 두 단계 — `lv` · `need` · `fac` · `flv`(시설 레벨) · `fac2`). `cmdResearch(b, id, oid)` — 맡을 무장(`techFit`: 지력이나 정치가 `TECH_K.who[lv]` 이상)이 `o.job = { tech }` 로 묶이고 `techTick` 이 풀어 준다. 2단계의 곱은 `techMul`(`charge` · `phalanx` · `heavy`) · `trebK(f)`. AI 는 `aiTechWho(b, t)` 로 맡을 사람을 고른다.
- **시설 올리기**: `cmdUpgrade(b, pi, ids)` — `fac.up = { prog, need, rate, by, t0 }`(짓기와 같은 셈 · `UP_COST` · `UP_BUILD`), 차례마다 나아가 다 차면 `lv++`. 그 시설의 공사(짓는 중 = 시설 자신 · 올리는 중 = `fac.up`)는 `facWork(f)` 로 본다(`jobOf` · `builders` · `freeBuilders` 가 모두 이것을 쓴다). 흡수합병(`cmdMerge`)은 규칙에 남아 있으나 화면 · AI 가 쓰지 않는다.
- **징병 한도**: `draftCap(b)` = `TROOP_CAP[성의 크기]` × `TROOP_CAP_LV[병영 단계]` — `cmdDraft` 만 막는다.
- **포로**: `CAPTIVE_K` — `captiveMonth()`(유지비 · 도망 — 가둔 때 `o.capT`), 옆 성의 포로는 `captiveNear(b, t)` · `captivesNear(b)`(등용 창 · `cmdRecruit`).
- **소환 · 정렬**: `flowSummon(b)`(무장 선택 표 — 오른쪽 열도 `opts.rtKey` 로 줄 세운다) · 등용 창의 열 제목(`.srt.rth`).
- **서비스 워커**(`pwa/sw.js`): 이름은 그대로 두고 내용을 바꾼 곡 · 영상은 `STALE` 에 `[표시의 이름, 묶음, 파일들]` 로 적는다 — `dropStale()` 이 받아 둔 옛것을 한 번만 지운다(SHELL 에 `__fresh/<이름>` 표시). 0.35 에서 `bgm/duel.mp3` 을 바꾸면서 빠뜨렸던 것(`bgm35`). **곡 · 영상을 같은 이름으로 바꿀 때는 꼭 여기에 한 줄을 더한다.**
- **만드는 차례**: `bash build/v036/apply.sh` → `tools/build.py`(네 판). 시험은 `node tests/v36.js` · `python3 tests/d53.py` · `python3 tests/d13.py`(서비스 워커).

"""
rep("## 싸움 (v0.35)\n", NEW + "## 싸움 (v0.35)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
