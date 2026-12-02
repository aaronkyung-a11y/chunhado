# -*- coding: utf-8 -*-
"""v0.29: README 고치기(한 번만 돈다) — python3 build/v029/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.28.1**(0.28 의 '옛 부하는 사로잡으면 곧바로 복귀'를 뺐다",
    "**현재 v0.29**(움직임과 위임 묶음: 부대를 병사 한 명씩 그린다 — 병력만큼의 병사 · 걷는 모습 · 공격 대형 · 작은 화살 · 길을 막는 적과 알아서 싸운다 · 행군 길은 적 부대의 옆 칸을 피해 돈다 · 수송대는 남의 성 둘레를 피한다 · 불 속의 적은 비키거나 끈다 · 군단의 행동력과 내정 · 여러 부대를 짜서 한꺼번에 출진 — `build/v029/` / 0.28.1: 0.28 의 '옛 부하는 사로잡으면 곧바로 복귀'를 뺐다")
rep("`sprites.js`(지도 그림)", "`sprites.js`(지도 그림), `soldiers.js`(v0.29 — 병과마다 병사 한 명의 그림 네 장 `SOLDIERS`. `build/v029/soldiers.js` 를 `apply.sh` 가 옮겨 놓는다)")
rep("차례마다 `corpsRegen` = 20 + 도시 × 8 + 군단장 매력 ÷ 5(120까지)", "차례마다 `corpsRegen` = 20 + 도시 × 8 + 군단장 매력 ÷ 5(120까지 — **v0.29 부터 30 + 도시 × 12, 160까지**: `CORPS_AP`)")
NEW = """## 움직임과 위임 묶음 (v0.29)
- **병사 한 명씩**(`build/v029/sol_block.js` → `src/ui3d.js` 의 `var BASE_W` 앞에 끼운다): 부대 하나 = `THREE.InstancedMesh` 하나(`o.sol.mesh`. 충차 · 수송대는 수레의 묶음 `o.sol.meshV` 하나 더) — 부대의 묶음 `o.g` 의 자식이고, `tick` 이 `o.g` 의 방향을 되돌려(`quaternion.invert`) 땅에 눕힌 좌표로 쓴다. 판은 정점 셰이더(`SOL_VS`)가 화면을 보게 세운다. 카메라가 돌지 않으므로 자리를 z 가 작은 것부터 적으면(`solWrite`) 뒤에서 앞으로 그려진다.
  - 병사 수 `solCount(type, troops)` = `SOL_N[type]` 의 [곱, 적어도, 많아도] — 곱 × √(병력 ÷ 1000). 수레 `solVehicles`. 병사의 키 `SOL_H`(0.60) · 사이 `SOL_GAP` · 걷는 빠르기와 흔들림 `SOL_WALK`.
  - 자리 `solSlots(o, form)`: `'march'`(가는 쪽으로 긴 줄) · `'atk'`(`o.sol.dir` = 적 쪽 단위 벡터 — 보병은 가로줄, 노병은 얇은 줄, 기병은 쐐기). 이름표가 앞줄을 가리지 않게 `SOL_FRONT` 만큼 뒤로 물린다.
  - `solBuild(o, u)`(병과 · 병사 수가 바뀌면 다시 세운다 — `syncScene` 이 부대의 `sig` 가 바뀔 때 부른다) · `solDrop` · `solSync(o)`(옛 무리 그림 `o.sp` 의 색 · 투명도 · 크기 · 기울기와 `o.face` 를 유니폼으로 옮긴다 — `tick` 이 그릴 때마다) · `solWalk(o, on)` · `solPose(o, 칸)`(0 서기 · 1 · 2 걷기 · 3 공격) · `solForm(o, form, dir, ms)`.
  - **`o.sp` 는 보이지 않는 손잡이로 남는다**(`visible = false`). 고르기(`pickAt`)와 연출(`fx.js`)은 지금처럼 `o.sp` 의 `material.color / opacity / rotation` · `scale` · `userData.top` 을 만지면 된다. 행동을 마친 내 부대는 `o.dim` — `solSync` 가 투명도(`UNIT_DIM` 0.52) 대신 종이 빛으로 바랜다(`uWash` = `SOL_WASH` 0.5).
  - 그림: `tools/sol29_prompt.py`(`keys` · `text <key>` · `reqs <refs.tsv> <out.json>`) · 본으로 준 옛 그림 `art/ref29/` · 가져온 그림의 번호 `art/sol29_refs.tsv` · 작업 번호 `art/sol29_ids.tsv` · `tools/sol29_make.py <raw_dir> <out_dir> <out.js>`(2×2 장을 네 칸으로 자르고, 바탕을 걷고, 사람 키를 `PH` 표로 맞춘다 → `SOLDIERS = { sword … trans: { u, n: 4, cw, ch, ax, k }, ram_v · trans_v: { n: 1 } }`).
- **연출**(`src/fx.js`): `animAct` 가 치기 전에 `solForm(A, 'atk', fxDir(pa, pt), FORM_MS)` → `solPose(A, 3)`, 끝에 행군 줄로(`FORM_BACK`). 화살 `VOLLEY`(`w` 0.52 · `h` 0.11 · `many` 2.4)와 `fxVolley(…, src)` — `src.sol.pos` 의 자리에서 쏜다. `animMove` · `fxDeploy` 는 `solWalk` 를 켰다 끈다.
- **길**(`src/core.js`): `longPath(u, goalFn, maxCost, hint, opt)` — `opt.zoc`(다른 세력 부대의 옆 칸 +`PATH_K.zoc`) · `opt.shy`(협정 없는 다른 세력의 거점에서 `PATH_K.shyR` 칸 안 +`PATH_K.shy`). `marchPath` 는 `{ zoc: 1, shy: 수송대 }` 로 찾는다. `pathNear(f, path)` = 그 길이 곁을 지나는 남의 거점(없으면 null) · `transPlan(…).near`(거점 id, 없으면 −1). AI 는 수송대만 `AI_TRANS_PATH` 로 찾는다.
- **길을 막는 적**: `aimStep` 이 대상에 닿지 못했을 때 `aimBlocker(u)` 가 돌려준 부대를 친다(`out.blocker`). 무리한 싸움의 문턱은 `aimReckless(u, d)` / `AIM_RISK`.
- **불 속의 AI 부대**(`src/ai.js`): `aiOutOfFire(u, rc)`(비키거나 `PLOYS[3]` 소화) · 불난 칸에 머무는 수의 감점 `AI_FIRE_STAY`.
- **군단**: `CORPS_AP`(`src/data.js`) · `CORPS_DO`(`src/ai.js` — 순찰 · 훈련의 문턱, 탐색의 수). `aiInternal` 안에서 `AISCOPE` 가 있을 때만 다르게 돈다. 한 일을 재는 법은 CHANGELOG 의 v0.29 5번.
- **여러 부대 출진**(`src/ui_panels.js`): `DQ = { b, units, keep }` — `flowDeploy` 의 `go(more)` 가 부대를 만들고(`cmdDeploy`) `dqHide(u)` 로 그림만 숨긴 뒤 창을 다시 연다. `dqGo(b)` 가 모두 한꺼번에 내보낸다(`fxDeploy`). `closeDialog` 가 남은 것을 내보내고, `clearAnimFlags` 가 줄을 비운다. 더 짤 수 없는 까닭은 `moreBad()`.
- **만드는 차례**: `bash build/v029/apply.sh` → `tools/build.py`(네 판). 시험은 `node tests/v29.js` · `python3 tests/d46.py`.

"""
rep("## 그림과 지형 묶음 (v0.28)\n", NEW + "## 그림과 지형 묶음 (v0.28)\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
