# -*- coding: utf-8 -*-
"""v0.41 규칙: 80 문관의 공적 · R4 AI 의 간이 수송(순간 이동) → 진짜 수송대 · 87 보병의 걸음"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js'); c = F('src/core.js'); a = F('src/ai.js'); g = F('src/ui3d.js')

# ---------------------------------------------------------------- 80 문관의 공적
d.rep("var RANK_STEP = 400,", """/* v0.41(80) "문관은 공적 올라기가 어려워보이는데": 싸움은 칠 때마다 공적이 오르는데, 내정은 일을 맡는 순간 한 번뿐이었다(공사 · 연구에 묶여 있는 동안은 0).
   job 공사 · 연구에 묶여 있는 턴마다 · gov 태수(자동으로 다스리는 사람도) · adv 군사 · corps 군단장 — 달마다 · civ 문관이 내정 · 외교 · 탐색으로 얻는 공적의 배수 */
var MERIT_K = { job: 8, gov: 15, adv: 30, corps: 30, civ: 1.25 };
var RANK_STEP = 400,""")
c.rep("function markActed(os, merit) { for (var i = 0; i < os.length; i++) { os[i].acted = true; os[i].merit += merit || 0; } }",
      "function markActed(os, merit) { for (var i = 0; i < os.length; i++) { os[i].acted = true; os[i].merit += Math.round((merit || 0) * (merit && trackOf(os[i]) === 'c' ? MERIT_K.civ : 1)); } }      // v0.41(80): 문관은 1.25배\n/* v0.41(80) 달이 바뀔 때: 자리를 맡은 사람의 공적 — 태수 · 군사 · 군단장(겹치면 모두) */\nfunction meritMonth() {\n  G.bases.forEach(function (b) { if (b.owner < 0 || b.kind !== 'city') return; var o = baseGov(b); if (o && !isLord(o)) o.merit += MERIT_K.gov; });\n  G.factions.forEach(function (F, i) { if (!F.alive) return; var A = facAdv(i); if (A && !isLord(A)) A.merit += MERIT_K.adv; });\n  corpsAll().forEach(function (cp) { var L = corpsLead(cp); if (L && !isLord(L)) L.merit += MERIT_K.corps; });\n}")
c.rep("    payMonth(); captiveMonth();\n", "    payMonth(); meritMonth(); captiveMonth();\n")
c.rep("    if (o.st === 'active') o.acted = !!jobOf(o) ||", "    if (o.st === 'active' && jobOf(o)) o.merit += MERIT_K.job;       // v0.41(80): 묶여 있는 턴마다\n    if (o.st === 'active') o.acted = !!jobOf(o) ||")

# ---------------------------------------------------------------- R4
i = a.s.index("    } else if (!AISCOPE && F.ap >= 10 && (b.gold > 2500 || b.food > 30000)) {"); j = a.s.index("    }", i + 10)
assert 'dest.gold += g2' in a.s[i:j]
a.s = a.s[:i] + a.s[j:]      # 간이 수송의 가지를 걷는다(앞 가지의 닫는 괄호는 뒤의 '    }' 가 맡는다)
a.rep("function aiLogistics(f) {", """/* v0.41(R4) 후방의 남는 금 · 병량도 수송대가 싣고 간다. v0.40 까지는 길 · 거리 · 부대와 관계없이 그 자리에서 전선으로 옮겨졌다(간이 수송 — 194년 판 360턴에 239번 · 금 55만 · 병량 170만, 측정).
   이제는 가는 길에 칠 수 있다. 내정에 무장을 다 쓰기 전에 부른다(세 턴에 한 번 · 한 성에서 한 번에 하나 · 성을 지킬 사람은 남긴다) */
function aiHaul(f) {
  if (AISCOPE || (G.turn + f) % 3 !== 0) return;
  var F = G.factions[f], cities = aiCities(f), front; if (cities.length < 2) return;
  front = cities.filter(function (c3) { return aiIsFront(f, c3); }); if (!front.length) return;
  cities.forEach(function (b) {
    if (front.indexOf(b) >= 0 || F.ap < AP.deploy + 10 || !(b.gold > 2500 || b.food > 30000) || b.troops < AI_WAR.haulKeep + AI_WAR.haul) return;
    if (facUnits(f).some(function (x) { return x.type === 'trans' && x.home === b.id; })) return;
    var idle = idleOfficers(b).filter(function (o) { return !isLord(o); }), dest = null, bd = 1e9; if (!idle.length || baseOfficers(b).length < 2) return;
    front.forEach(function (fb) { var d = hdist(b.c, b.r, fb.c, fb.r) + fb.troops / 3000; if (d < bd) { bd = d; dest = fb; } });
    idle.sort(function (x, y) { return aiMilScore(x) + x.pol * 0.5 - aiMilScore(y) - y.pol * 0.5; });      // 싸움에도 내정에도 덜 아쉬운 사람
    var big = b.troops >= 6000, n2 = big ? Math.min(b.troops - 3000, 12000) : AI_WAR.haul, k6 = big ? 0.6 : 0, g2 =      // 병력도 넉넉하면 함께 보낸다(뒤의 aiLogistics 까지 가면 쉬는 무장이 남아 있지 않다)
      Math.max(0, Math.floor((b.gold - 1200) * 0.7)), f2 = Math.max(0, Math.floor((b.food - 15000) * 0.6)), need2 = foodPer({ off: [idle[0].id] }, n2) * 12;
    var r2 = cmdDeploy(b, { type: 'trans', ids: [idle[0].id], troops: n2, food: Math.min(b.food, Math.max(f2, need2)), gold: g2, cargo: { spear: Math.floor(b.w.spear * k6), halberd: Math.floor(b.w.halberd * k6), bow: Math.floor(b.w.bow * k6), horse: Math.floor(b.w.horse * k6), ram: 0 }, toward: dest });
    if (r2.ok) r2.unit.ai = { mode: 'supply', target: dest.id, home: b.id };
  });
}
function aiLogistics(f) {""")
a.rep("      aiDefense(f); aiCaptives(f); aiPoach(f); aiInternal(f); aiOffense(f); aiLogistics(f);", "      aiDefense(f); aiHaul(f); aiCaptives(f); aiPoach(f); aiInternal(f); aiOffense(f); aiLogistics(f);      // aiHaul: v0.41(R4)")
d.rep("campP: 70, siteMax: 1,", "campP: 70, siteMax: 1, haul: 600, haulKeep: 1500,")
d.rep("cheer 성을 칠 때 기력이 이 아래면 독려한다(v0.41)\n", "cheer 성을 칠 때 기력이 이 아래면 독려한다(v0.41) · haul 물자만 나르는 수송대의 호위 병력 · haulKeep 그때 성에 남길 병력(v0.41)\n")

# ---------------------------------------------------------------- 87 보병의 걸음: 까닭 — 기병의 걷는 그림 두 칸은 다리가 크게 다른데(모음 · 뻗음) 보병의 두 칸은 다리의 꼴이 거의 같았다.
# 선 그림(칸 0 — 두 발을 모은 꼴)을 사이에 넣어 뻗음 → 모음 → 뻗음 → 모음으로 걷고, 모을 때 몸이 솟고 걸음마다 좌우로 기운다
g.rep("ram: [5, 0.02], trans: [5, 0.03], _: [6.5, 0.035] };        // 걷는 그림을 바꾸는 빠르기(초당) · 위아래로 흔들리는 크기", "ram: [5, 0.03], trans: [6, 0.045, 1, 0.05], _: [6.6, 0.055, 1, 0.075] };        // 걷는 그림을 바꾸는 빠르기(초당) · 위아래로 흔들리는 크기 · v0.41(87): 1 = 선 그림을 사이에 넣는 네 박자 · 좌우로 기우는 각(라디안)")
g.rep("uniform float uScale; uniform float uRot;',\n  'varying vec2 vUv; varying float vSh; varying float vD;',\n  'void main(){',\n  '  vec4 c =", "uniform float uScale; uniform float uRot; uniform vec2 uGait;',\n  'varying vec2 vUv; varying float vSh; varying float vD;',\n  'void main(){',\n  '  vec4 c =")
g.rep("  '  vec2 q = vec2((position.x + 0.5 - uAx)", "  '  float lean = 0.0;',\n  '  if (uWalk > 0.5 && uGait.x > 0.5) { float m = mod(floor(ph), 4.0); fr = m < 0.5 ? 1.0 : (m > 1.5 && m < 2.5 ? 2.0 : 0.0); bob = (0.5 - 0.5 * cos((ph - 0.5) * 3.14159265)) * uStep.y; lean = sin((ph - 0.5) * 1.5707963) * uGait.y - 0.03 * uFlip; }',\n  '  vec2 q = vec2((position.x + 0.5 - uAx)")
g.rep("  '  float cs = cos(uRot), sn = sin(uRot);',", "  '  float cs = cos(uRot + lean), sn = sin(uRot + lean);',")
g.rep("uScale: { value: 1 }, uRot: { value: 0 }, uTint:", "uGait: { value: new THREE.Vector2(Wk[2] || 0, Wk[3] || 0) }, uScale: { value: 1 }, uRot: { value: 0 }, uTint:")

for x in (d, c, a, g): x.save()
print('s6 ok')
