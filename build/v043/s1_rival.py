# -*- coding: utf-8 -*-
"""v0.43(99) 강한 경쟁자: AI 세력이 먹잇감을 정하고, 이웃한 도시들이 힘을 모아 한꺼번에 친다. 외톨이가 된 약한 세력은 큰 이웃에게 항복한다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("var DIFF_ORDER = ['easy', 'normal', 'hard'];", """var DIFF_ORDER = ['easy', 'normal', 'hard'];
/* v0.43(99) 강한 경쟁자 — AI 세력에게만
   ratio 병력이 이 배는 되는 이웃만 먹잇감으로 삼는다 · preyTurns 한 번 정하면 이만큼은 그 상대에 매달린다(그 사이 병력의 비가 drop 아래로 떨어지면 그만둔다)
   score 먹잇감의 성에 주는 과녁 점수 · need 먹잇감을 칠 때 바라는 병력의 곱
   reach 힘을 모을 수 있는 도시: 내 땅으로 이어진 길이 이 칸 수 안 · ap 여러 부대를 한꺼번에 낼 행동력(모자라면 내정을 줄이고 모은다)
   apFree · apCity · apMax 큰 세력의 행동력: 도시가 apFree 개를 넘으면 한 개마다 +apCity(위 160 → apMax) — 사람은 군단마다 행동력이 따로 있는데 AI 는 한 주머니뿐이라, 클수록 내정에 다 쓰고 나설 힘이 없었다
   rest 남의 거점을 빼앗은 뒤 이만큼은 새 싸움을 벌이지 않는다(숨 고르기 — 이미 가고 있는 부대는 그대로) · ripe 판이 열리고 이만큼 지나야 need 가 다 듣는다(처음에는 early 배)
   lone 성이 하나뿐인 세력이 싸우러 나설 때 남기는 몫 ·
   me 사람을 먹잇감으로 삼는 것은 판이 열리고 이만큼 지난 뒤부터(난이도마다) — 그때까지는 0.42 처럼 한 성씩 따로 온다
   lean 후방의 병력을 보낼 때 먹잇감과 맞닿은 성을 이 칸 수만큼 가깝게 친다
   yield* 항복: 달마다 · 도시 yieldCities 개 아래 · 병력이 yieldRatio 배 넘는 이웃에게 · yieldP % */
var RIVAL_K = { ratio: 1.1, drop: 0.85, preyTurns: 12, score: 25, need: 0.8, reach: 42, ap: 50, apFree: 6, apCity: 8, apMax: 230, yieldCities: 1, yieldRatio: 4, yieldP: 10, lean: 15, rest: 5, ripe: 72, early: 1.2, war: 12, meek: 0.75, meekMax: 7, meekTop: 9, lone: 0.35, me: { easy: 144, normal: 72, hard: 0 } };
/* 군주의 야심: 클수록 비등한 상대에게도 덤비고, 빼앗은 뒤 덜 쉰다. meek 아래면 먼저 싸움을 걸지 않는다(빈 성은 차지하고, war 턴 안에 저를 친 세력에게는 갚는다), 빈 성은 도시 meekMax 개까지, 갚는 싸움도 meekTop 개까지만 한다. 표에 없으면 AMB_DEF */
var AMB_DEF = 0.85, AMB = { '조조': 1.3, '손책': 1.3, '원소': 1.25, '손견': 1.2, '여포': 1.2, '사마의': 1.2, '유비': 1.15, '마초': 1.15, '동탁': 1.1, '공손찬': 1.1, '장각': 1.1, '조비': 1.1, '원술': 1, '조예': 1, '유선': 1, '손권': 1, '공손연': 1,
  '원담': 0.9, '원상': 0.9, '이각': 0.9, '곽사': 0.9, '공손도': 0.9, '장수': 0.9, '마등': 0.8, '공손강': 0.8, '유언': 0.75, '하진': 0.7, '정원': 0.7, '엄백호': 0.7, '장로': 0.65, '유표': 0.6, '도겸': 0.6, '유요': 0.6, '장양': 0.6, '유대': 0.6, '유기': 0.6, '공손공': 0.6, '유장': 0.55, '공융': 0.5, '왕랑': 0.5, '한복': 0.5, '유우': 0.5, '공주': 0.5, '유종': 0.4 };""")
d.rep("campP: 70, siteMax: 1,", "campP: 100, siteMax: 1,")      # 모아서 한꺼번에 치니 들에서 오래 맞서는 일이 절반으로 줄었다 — 맞서면 꼭 진을 친다
d.save()

c = F('src/core.js')
c.rep("  return Math.min(160, v);\n}", """  if (f !== G.player || G.aiOnly) return Math.min(RIVAL_K.apMax, Math.min(160, v) + RIVAL_K.apCity * Math.max(0, nc - RIVAL_K.apFree));      // v0.43(99): AI 세력은 군단이 없는 대신 도시만큼
  return Math.min(160, v);
}""")
# 달마다: 먹잇감 · 항복
c.rep("  dipMonthAI();                                                    // v0.16: AI 끼리의 협정(AI 대전에서도)\n",
      "  dipMonthAI();                                                    // v0.16: AI 끼리의 협정(AI 대전에서도)\n  rivalMonth();                                                    // v0.43(99): 먹잇감 고르기 · 외톨이의 항복\n")
c.rep("/* 달이 바뀔 때: 우호가 처음 값 쪽으로", """/* ---------- 강한 경쟁자(v0.43 — 99) ---------- */
/* AI 세력 f 의 먹잇감: 이웃한 약한 세력 가운데 하나. G.factions[f].prey = { f, until } */
function preyOf(f) {
  var a = dipAimOf(f); if (a >= 0) return a;                                    // 동맹의 청이 먼저다
  var p = G.factions[f] && G.factions[f].prey; return p && p.until > G.turn && dipFac(p.f) && !pactOn(f, p.f) ? p.f : -1;
}
function ambOf(f) { var L = G.factions[f] ? off(G.factions[f].lord) : null, v = L ? AMB[L.n] : undefined; return v === undefined ? AMB_DEF : v; }
function ambWord(f) { var a = ambOf(f); return a >= 1.1 ? '패업을 노린다' : (a >= RIVAL_K.meek ? '기회를 본다' : '지키려 한다'); }
/* f 가 x 를 먼저 쳐도 될 성미인가: 야심이 작은 군주는 저를 친 세력에게만 갚는다 */
function ambMay(f, x) { if (ambOf(f) >= RIVAL_K.meek) return true; if (facCities(f).length >= RIVAL_K.meekTop) return false; var w = G.dip ? G.dip.war[dipKey(f, x)] : undefined; return w !== undefined && G.turn - w <= RIVAL_K.war; }
function rivalPrey(f, N) {
  var F = G.factions[f], K = RIVAL_K, am = ambOf(f), pf = dipPower(f), best = -1, bs = -1e9, cur = preyOf(f), k;
  if (cur >= 0 && N[f] && N[f][cur] && pf >= dipPower(cur) * K.drop) { if (F.prey) F.prey.until = Math.max(F.prey.until, G.turn + 3); return; }      // 아직 이기고 있으면 끝까지
  for (k in N[f] || {}) {
    var x = +k; if (!dipFac(x) || pactOn(f, x) || !aiMayStrike(f, x) || !ambMay(f, x) || (x === G.player && !G.aiOnly && G.turn < (K.me[G.diff] === undefined ? K.me.normal : K.me[G.diff]))) continue;
    var rt = pf / Math.max(1, dipPower(x)); if (rt < Math.max(1, K.ratio / am)) continue;
    var s = Math.min(rt, 5) * 10 - facCities(x).length * 2 + (DIP_K.rel0 - relOf(f, x)) * 0.2;
    if (s > bs) { bs = s; best = x; }
  }
  if (best >= 0) F.prey = { f: best, until: G.turn + K.preyTurns }; else delete F.prey;
}
function rivalYield(t, N) {                                                      // 도시 하나만 남은 약한 세력이 훨씬 큰 이웃에게 항복한다(이웃이 여럿이면 우호가 가장 높은 쪽)
  var K = RIVAL_K, pt = dipPower(t), best = -1, br = -1, k;
  if (facCities(t).length > K.yieldCities || (G.peace && G.turn <= PEACE_ALL)) return false;
  for (k in N[t] || {}) { var x = +k; if (!dipFac(x) || (x === G.player && !G.aiOnly) || dipPower(x) < pt * K.yieldRatio) continue; if (relOf(t, x) > br) { br = relOf(t, x); best = x; } }
  if (best < 0 || rnd() * 100 >= K.yieldP) return false;
  facSurrender(t, best); return true;
}
function rivalMonth() {
  var N = dipNbrs(), i, n = G.factions.length, moved = false;
  for (i = 0; i < n; i++) if (dipFac(i) && (i !== G.player || G.aiOnly) && rivalYield(i, N)) moved = true;
  if (moved) N = dipNbrs();
  for (i = 0; i < n; i++) if (dipFac(i) && (i !== G.player || G.aiOnly)) rivalPrey(i, N);
}
/* 달이 바뀔 때: 우호가 처음 값 쪽으로""")
c.rep("  dipOf().war[dipKey(f, tf)] = G.turn;\n", "  dipOf().war[dipKey(f, tf)] = G.turn;\n  if (fell) G.factions[f].rest = G.turn + Math.round(RIVAL_K.rest / ambOf(f));            // v0.43(99): 숨 고르기(AI 만 읽는다)\n")
c.save()

a = F('src/ai.js')
a.rep("function aiOffense(f) {\n  var F = G.factions[f], cities = aiCities(f);\n", """/* v0.43(99) 거점 T 를 함께 칠 수 있는 도시들: T 에서 내 땅만 밟고 이어진 길이 RIVAL_K.reach 안 → { 도시 id: 길이 } */
function aiReach(f, T) {
  var dist = {}, open = [T.id], out = {}, i; dist[T.id] = 0;
  while (open.length) {
    var bi = 0; for (i = 1; i < open.length; i++) if (dist[open[i]] < dist[open[bi]]) bi = i;
    var cur = open.splice(bi, 1)[0], A = ADJ[cur];
    for (i = 0; i < A.length; i++) { var to = A[i].to, nd = dist[cur] + A[i].len; if (nd > RIVAL_K.reach || G.bases[to].owner !== f || (dist[to] !== undefined && dist[to] <= nd)) continue; if (dist[to] === undefined) open.push(to); dist[to] = nd; if (G.bases[to].kind === 'city') out[to] = nd; }
  }
  return out;
}
/* 도시 b 가 원정에 낼 수 있는 병력: 지킬 몫(25%, 적어도 2,500 — 군주가 있으면 4,000)을 뺀 것과 나설 무장 다섯의 지휘 한도 가운데 작은 쪽. 나설 형편이 아니면 0 */
function aiSpare(f, b) { return b.morale < 55 || (b.ai.cool || 0) > G.turn || enemyUnitsNear(f, b.c, b.r, 5).length ? 0 : corpsAvail(b); }
/* 먹잇감을 칠 때 바라는 병력의 곱: 판이 열렸을 때 early → ripe 턴 뒤 need */
function rivalNeed() { return RIVAL_K.need + (RIVAL_K.early - RIVAL_K.need) * clamp(1 - G.turn / RIVAL_K.ripe, 0, 1); }
/* 세력 f 가 거점 T 에 더 얹는 마음: 과녁 점수 s · 바라는 병력의 곱 k — 동맹의 청(v0.16) → 연합의 맹세 → 먹잇감 */
function aiWant(f, T, prey) {
  if (dipAimOf(f) === T.owner) return { s: DIP_K.aimScore, k: DIP_K.aimNeed };
  if (coalVsOf(f) === T.owner) return { s: COAL_K.score, k: COAL_K.need * (G.coal.press !== undefined && G.turn - G.coal.press <= COAL_K.press ? COAL_K.pressNeed : 1) };      // 누가 나서면 잇따라 나선다
  if (prey === T.owner) return { s: RIVAL_K.score, k: rivalNeed() * clamp(1 / ambOf(f), 0.85, 1.4) };
  return { s: 0, k: 1 };
}
/* 지금은 남의 거점 T 를 새로 치지 않는가: 한 곳을 빼앗고 숨을 고르는 중이거나, 먼저 싸움을 걸지 않는 군주 */
function aiHold(f, T, prey) { return (G.factions[f].rest || 0) > G.turn || (T.owner !== prey && !ambMay(f, T.owner)); }
/* AI 세력의 원정 셈: 먹잇감의 거점마다 함께 칠 도시와 그 병력 */
function aiPool(f, prey) {
  var P = {}; if (prey < 0) return P;
  facBases(prey).forEach(function (T) {
    var R = aiReach(f, T), near = ADJ[T.id].some(function (e) { return G.bases[e.to].owner === f; }), t = 0, L = {}, k; if (!near) return;
    for (k in R) { var s = aiSpare(f, G.bases[k]); if (s) { L[k] = R[k]; t += s; } }
    P[T.id] = { T: T, len: L, sum: t };
  });
  return P;
}
function aiOffense(f) {
  var F = G.factions[f], cities = aiCities(f), prey = AISCOPE ? -1 : preyOf(f), PO = AISCOPE ? {} : aiPool(f, prey), k0;
  if (!AISCOPE) F.save = 0;
""")
a.rep("    var pool = AISCOPE ? corpsPool(AISCOPE, b) : 0;                                 // 군단: 같은 군단의 다른 도시가 낼 수 있는 병력\n",
"""    var pool = AISCOPE ? corpsPool(AISCOPE, b) : 0;                                 // 군단: 같은 군단의 다른 도시가 낼 수 있는 병력
    if (!AISCOPE) for (k0 in PO) if (PO[k0].len[b.id] !== undefined && !tg.some(function (x) { return x.T.id === +k0; })) tg.push({ T: PO[k0].T, len: PO[k0].len[b.id] });      // v0.43(99): 바로 이웃이 아니어도 뒤에서 함께 나선다
""")
a.rep("    var reserve = Math.max(hasLord ? 4000 : 2500, Math.round(b.troops * 0.25));\n    var avail = b.troops - reserve;", "    var reserve = Math.max(hasLord ? 4000 : 2500, Math.round(b.troops * (!AISCOPE && cities.length === 1 ? RIVAL_K.lone : 0.25)));      // v0.43(99): 성이 하나뿐이면 더 남긴다\n    var avail = b.troops - reserve;")
a.rep("""        if (!AISCOPE && dipAimOf(f) === T.owner) { sc += DIP_K.aimScore; need *= DIP_K.aimNeed; }      // v0.16: 동맹의 청을 받아 먼저 노리는 상대
""", """        if (!AISCOPE) { var wt = aiWant(f, T, prey); sc += wt.s; need *= wt.k; }      // v0.16 동맹의 청 · v0.43(99) 연합 · 먹잇감
""")
a.rep("      if (T.owner === -1) { need = 600;", "      if (T.owner === -1 && !AISCOPE && cities.length >= RIVAL_K.meekMax && ambOf(f) < RIVAL_K.meek) continue;      // v0.43(99)\n      if (T.owner === -1) { need = 600;")
a.rep("""      var joined = AISCOPE && T.owner >= 0 && (going > 0 || AISCOPE.go === G.turn);""", """      var PT = !AISCOPE && PO[T.id], mates = PT && PT.len[b.id] !== undefined ? Math.max(0, PT.sum - aiSpare(f, b)) : 0;      // v0.43(99): 함께 나설 이웃 도시들의 병력
      var joined = (AISCOPE && T.owner >= 0 && (going > 0 || AISCOPE.go === G.turn)) || (mates > 0 && going > 0);""")
a.rep("""      if (!joined && (AISCOPE ? sendable : avail) + going + pool < need) {""", """      if (!AISCOPE && T.owner >= 0 && (avail < 1500 || (going <= 0 && aiHold(f, T, prey)))) continue;      // v0.43(99): 한 곳을 빼앗고 나면 숨을 고른다 · 야심이 작은 군주는 먼저 걸지 않는다
      if (!joined && mates && avail + going < need && avail + going + mates >= need && F.ap < RIVAL_K.ap) { F.save = G.turn; continue; }      // v0.43(99): 병력은 모였는데 행동력이 모자라다 → 다음 턴의 내정을 줄이고 모은다
      if (!joined && (AISCOPE ? sendable : avail) + going + pool + mates < need) {""")
# 군사의 '앞일'(v0.41)이 읽는 셈도 같은 마음으로
a.rep("function aiPlanOf(f, b) {\n", "function aiPlanOf(f, b, PO) {\n  var prey = preyOf(f); PO = PO || aiPool(f, prey);\n")
a.rep("  aiTargets(f, b).forEach(function (x) {\n    var T = x.T; if (T.owner < 0 || !aiMayStrike(f, T.owner)) return;", "  aiTargets(f, b).forEach(function (x) {\n    var T = x.T; if (T.owner < 0 || !aiMayStrike(f, T.owner) || aiHold(f, T, prey)) return;")
a.rep("    if (dipAimOf(f) === T.owner) { sc += DIP_K.aimScore; need *= DIP_K.aimNeed; }\n    if (avail < need * 0.75) return; ", "    var wt = aiWant(f, T, prey), PT = PO[T.id], all = avail + (PT && PT.len[b.id] !== undefined ? Math.max(0, PT.sum - aiSpare(f, b)) : 0); sc += wt.s; need *= wt.k;      // v0.43(99): 함께 나설 이웃 도시들까지\n    if (all < need * 0.75) return; ")
a.rep("best = { T: T, need: Math.round(need), avail: avail }; }", "best = { T: T, need: Math.round(need), avail: Math.min(all, Math.max(avail, Math.round(need * 1.2))) }; }")
a.rep("  var out = [];\n  G.bases.forEach(function (b) { if (b.kind !== 'city' || b.owner < 0 || b.owner === me || pactOn(b.owner, me)) return; var p = aiPlanOf(b.owner, b);", "  var out = [], PO = {};\n  G.bases.forEach(function (b) { if (b.kind !== 'city' || b.owner < 0 || b.owner === me || pactOn(b.owner, me)) return; var p = aiPlanOf(b.owner, b, PO[b.owner] || (PO[b.owner] = aiPool(b.owner, preyOf(b.owner))));")
a.rep("      aiDefense(f); aiHaul(f); aiCaptives(f); aiPoach(f); aiInternal(f); aiOffense(f); aiLogistics(f);      // aiHaul: v0.41(R4)",
"""      aiDefense(f); aiHaul(f);                                       // aiHaul: v0.41(R4)
      aiOffense(f);                                                  // v0.43(99): 내정보다 먼저 — 전에는 내정이 행동력과 무장을 다 쓴 뒤에 물어서, 큰 세력일수록 나서지 못했다
      aiCaptives(f); aiPoach(f);
      var Fk = G.factions[f], sv = Fk.save === G.turn ? Math.min(Fk.ap, RIVAL_K.ap) : 0; Fk.ap -= sv; aiInternal(f); Fk.ap += sv;
      aiLogistics(f);""")
# 전선 가운데 먹잇감과 맞닿은 성을 먼저 채운다
a.rep("    front.forEach(function (fb) { var d = hdist(b.c, b.r, fb.c, fb.r) + fb.troops / 3000; if (d < bd) { bd = d; dest = fb; } });\n    if (!dest) continue;",
      "    front.forEach(function (fb) { var d = hdist(b.c, b.r, fb.c, fb.r) + fb.troops / 3000 - (prey >= 0 && ADJ[fb.id].some(function (e) { return G.bases[e.to].owner === prey; }) ? RIVAL_K.lean : 0); if (d < bd) { bd = d; dest = fb; } });      // v0.43(99): 먹잇감과 맞닿은 성부터\n    if (!dest) continue;")
a.rep("  var front = cities.filter(function (c3) { return aiIsFront(f, c3); });\n  if (!front.length) return;\n  for (ci = 0;", "  var front = cities.filter(function (c3) { return aiIsFront(f, c3); }), prey = AISCOPE ? -1 : preyOf(f);\n  if (!front.length) return;\n  for (ci = 0;")
a.save()
print('s1 ok')
