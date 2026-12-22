# -*- coding: utf-8 -*-
"""v0.43(99) 연합: 한 세력이 너무 커지면 이웃들이 격문을 돌려 손을 잡고 그 세력을 먼저 친다. 사람이 커져도, AI 가 커져도 같다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("var PACT_NAME = { truce: '정전', ally: '동맹' };", """var PACT_NAME = { truce: '정전', ally: '동맹', coal: '연합' };
/* v0.43(99) 연합 — 도시가 cities(난이도마다. AI 끼리는 ai) 개 이상이고 둘째 세력보다 lead 배 많은 세력이 있으면, 달마다 p % 로 그 이웃(과 이웃의 이웃)들이 맹세를 맺는다
   rel 그 세력과 우호가 이 아래인 세력만 · foe 맹주와의 우호가 이 아래면(원수) 함께하지 않는다 · min 적어도 이만큼 모여야 · max 많아야 이만큼(바로 이웃한 세력부터, 힘 × 야심의 차례로 — 첫째가 맹주) · turns 기한 · cool 흩어진 뒤 다시 모일 때까지
   score · need 연합이 노리는 성의 과녁 점수 · 바라는 병력의 곱 · press 한 세력이 나서면 이 턴 안에는 다른 세력도 나서기 쉽다(need × pressNeed)
   exit 그 세력의 도시가 처음의 이 몫 아래로 줄면 할 일을 다 했다고 흩어진다 · terms 연합에 든 세력에게 정전을 청할 때 확률에 더하는 값 */
var COAL_K = { cities: { easy: 14, normal: 11, hard: 9 }, ai: 16, lead: 1.2, rel: 70, foe: 25, min: 2, max: 6, p: 40, turns: 24, cool: 30, score: 40, need: 0.8, press: 3, pressNeed: 0.85, exit: 0.7, terms: -20 };""")
d.save()

c = F('src/core.js')
c.rep("function rivalMonth() {\n  var N = dipNbrs(), i, n = G.factions.length, moved = false;\n", """/* ---------- 연합 ----------
   G.coal = { vs 겨누는 세력, lead 맹주, mem [세력…], from, until, n0 맺을 때 그 세력의 도시 수, press 누가 마지막으로 나선 턴 } · G.coalCd 다시 모일 수 있는 턴 */
function coalNow() { var C = G.coal; return C && G.turn < C.until && dipFac(C.vs) ? C : null; }
function coalMems(C) { C = C || coalNow(); return C ? C.mem.filter(function (m) { return dipFac(m) && !pactOn(m, C.vs); }) : []; }
function coalVsOf(f) { var C = coalNow(); return C && C.mem.indexOf(f) >= 0 && !pactOn(f, C.vs) ? C.vs : -1; }      // f 가 연합에 들어 겨누는 세력(-1 = 들지 않았다)
function coalName(C) { return '반(反) ' + facName(C.vs) + ' 연합'; }
function coalMark(f) { return f === G.player && !G.aiOnly ? COAL_K.cities[G.diff] || COAL_K.cities.normal : COAL_K.ai; }
/* 연합이 겨눌 만한 세력(없으면 -1): 도시가 가장 많고, 문턱을 넘었고, 둘째보다 lead 배 많다 */
function coalTop() {
  var L = G.factions.filter(function (F) { return F.alive; }).map(function (F) { return { f: F.id, n: facCities(F.id).length }; }).sort(function (a, b) { return b.n - a.n || a.f - b.f; });
  return L.length > COAL_K.min && L[0].n >= coalMark(L[0].f) && L[0].n >= L[1].n * COAL_K.lead ? L[0].f : -1;
}
/* 함께할 세력들: 겨눈 세력의 이웃과 그 이웃의 이웃 가운데 그 세력과 협정이 없고 우호가 높지 않은 AI 세력 */
function coalWho(vs, N) {
  var S = {}, k, j, out = [];
  for (k in N[vs] || {}) { S[k] = 1; for (j in N[k] || {}) S[j] = 1; }
  for (k in S) { var x = +k; if (x !== vs && dipFac(x) && (x !== G.player || G.aiOnly) && !pactOn(x, vs) && relOf(x, vs) < COAL_K.rel) out.push(x); }
  function pull(x) { return dipPower(x) * ambOf(x); }                              // 앞에 설 만한 세력: 힘 × 야심
  out.sort(function (a, b) { return pull(b) - pull(a); });
  out = out.filter(function (x) { return x === out[0] || relOf(x, out[0]) >= COAL_K.foe; });
  if (out.length > COAL_K.max) { var nr = out.filter(function (x) { return N[vs][x]; }); out = nr.concat(out.filter(function (x) { return nr.indexOf(x) < 0; })).slice(0, COAL_K.max).sort(function (a, b) { return pull(b) - pull(a); }); }
  return out;
}
function coalBind(C, a, b) { var D = dipOf(), k = dipKey(a, b), p = pactOf(a, b); if (a !== b && !(p && p.until >= C.until)) D.pact[k] = { t: p && p.t === 'ally' ? 'ally' : 'truce', until: C.until, by: C.lead, coal: 1 }; }
function coalMake(vs, mem) {
  var C = { vs: vs, lead: mem[0], mem: mem.slice(), from: G.turn, until: G.turn + COAL_K.turns, n0: facCities(vs).length }, i, j;
  G.coal = C;
  for (i = 0; i < mem.length; i++) for (j = i + 1; j < mem.length; j++) coalBind(C, mem[i], mem[j]);
  var c = facCities(C.lead)[0] || facBases(C.lead)[0];
  logMsg(josa(facName(C.lead), '이가') + ' 격문을 돌려 ' + coalName(C) + '이 섰다 — ' + mem.map(facName).join(' · '), c ? c.c : undefined, c ? c.r : undefined, vs === G.player ? G.player : C.lead, vs === G.player ? 3 : 2);
  ev({ t: 'coal', on: 1, vs: vs, lead: C.lead, mem: mem.slice(), turns: COAL_K.turns });
  return C;
}
function coalEnd(why) {
  var C = G.coal; if (!C) return; var D = dipOf(), k;
  for (k in D.pact) if (D.pact[k].coal) D.pact[k].until = Math.min(D.pact[k].until, G.turn + 3);                // 맹세가 풀려도 한 달은 서로 치지 않는다
  G.coal = null; G.coalCd = G.turn + COAL_K.cool;
  if (dipFac(C.vs)) { var c = facCities(C.vs)[0] || facBases(C.vs)[0]; logMsg(coalName(C) + '이 흩어졌다 — ' + why, c ? c.c : undefined, c ? c.r : undefined, C.vs === G.player || C.mem.indexOf(G.player) >= 0 ? G.player : C.vs, 2); }
  ev({ t: 'coal', on: 0, vs: C.vs, lead: C.lead, mem: C.mem, why: why });
}
/* 플레이어가 부름에 응한다: 든 세력들과 기한까지 서로 치지 않는다 */
function coalJoin(f) { var C = coalNow(); if (!C || C.mem.indexOf(f) >= 0) return false; C.mem.push(f); C.mem.forEach(function (m) { coalBind(C, f, m); }); logMsg(facName(f) + '군이 ' + coalName(C) + '에 들었다', undefined, undefined, f, 2); return true; }
function coalMonth(N) {
  var C = G.coal, me = !G.aiOnly && dipFac(G.player) ? G.player : -1;
  if (C) {
    if (!dipFac(C.vs)) { coalEnd(facName(C.vs) + '의 세력이 사라졌다'); return; }
    var L = coalMems(C).filter(function (m) { return m !== me; });
    if (L.length && L.indexOf(C.lead) < 0) { C.lead = L[0]; }
    if (L.length < COAL_K.min) coalEnd('함께하는 세력이 남지 않았다');
    else if (facCities(C.vs).length <= C.n0 * COAL_K.exit) coalEnd(facName(C.vs) + '군의 기세가 꺾였다');
    else if (G.turn >= C.until) coalEnd('기한이 다했다');
    return;
  }
  if ((G.coalCd || 0) > G.turn || (G.peace && G.turn <= PEACE_ALL)) return;
  var vs = coalTop(); if (vs < 0 || (vs === me && G.peace && G.turn < G.peace.until + PEACE_RAMP)) return;
  var W = coalWho(vs, N); if (W.length < COAL_K.min || rnd() * 100 >= COAL_K.p) return;
  C = coalMake(vs, W);
  if (me >= 0 && vs !== me && !pactOn(me, vs) && (dipNear(me, vs, N) || W.some(function (m) { return dipNear(me, m, N); }))) G.dip.offers.push({ from: C.lead, kind: 'coal', turn: G.turn });      // 나에게도 격문이 온다
}
function rivalMonth() {
  var N = dipNbrs(), i, n = G.factions.length, moved = false;
""")
c.rep("  if (moved) N = dipNbrs();\n", "  if (moved) N = dipNbrs();\n  coalMonth(N);\n")
c.rep("  var a = dipAimOf(f); if (a >= 0) return a;                                    // 동맹의 청이 먼저다\n",
      "  var a = dipAimOf(f); if (a >= 0) return a;                                    // 동맹의 청이 먼저다\n  a = coalVsOf(f); if (a >= 0) return a;                                        // 그다음은 연합의 맹세\n")
# 정전의 셈 · 제안
c.rep("busy: dipBusy(t, f) ? K.busy : 0 };\n  x.p = clamp(x.rel + x.base + x.envoy + x.pow + x.busy, 0, K.askHi);", "busy: dipBusy(t, f) ? K.busy : 0, coal: coalVsOf(t) === f ? COAL_K.terms : 0 };      // coal(v0.43): 우리를 겨눈 연합에 든 세력은 덜 응한다\n  x.p = clamp(x.rel + x.base + x.envoy + x.pow + x.busy + x.coal, 0, K.askHi);")
c.rep("  var p = pactOf(f, t);\n  if (kind === 'truce' && p)", "  if (kind === 'coal') { var C0 = coalNow(); return !C0 || C0.lead !== f || C0.vs === t || C0.mem.indexOf(t) >= 0 ? '이미 지나간 격문입니다' : (pactOn(t, C0.vs) ? '그 세력과 협정을 맺고 있습니다' : ''); }      // v0.43(99)\n  var p = pactOf(f, t);\n  if (kind === 'truce' && p)")
c.rep("  if (yes) { dipSign(from, G.player, kind); return { ok: true, success: true, kind: kind }; }", "  if (kind === 'coal') { if (yes) coalJoin(G.player); else relAdd(from, G.player, -DIP_K.refuse); return { ok: true, success: !!yes, kind: kind }; }      // v0.43(99)\n  if (yes) { dipSign(from, G.player, kind); return { ok: true, success: true, kind: kind }; }")
# 연합에 든 세력이 겨누던 세력과 협정을 맺으면 빠진다
c.rep("function dipSign(f, t, kind) {\n  var D = dipOf(), K = DIP_K;\n", "function dipSign(f, t, kind) {\n  var D = dipOf(), K = DIP_K, out = coalVsOf(f) === t ? f : (coalVsOf(t) === f ? t : -1);\n")
c.rep("  relAdd(f, t, kind === 'ally' ? K.okRelAlly : K.okRelTruce);\n", "  relAdd(f, t, kind === 'ally' ? K.okRelAlly : K.okRelTruce);\n  if (out >= 0) logMsg(facName(out) + '군이 ' + coalName(G.coal) + '에서 빠졌다', undefined, undefined, G.coal.vs === G.player || out === G.player ? G.player : out, 2);      // v0.43(99)\n")
c.save()

a = F('src/ai.js')
a.rep("      if (AISCOPE) AISCOPE.go = G.turn;\n", "      if (AISCOPE) AISCOPE.go = G.turn;\n      else if (coalVsOf(f) === Tb.owner) G.coal.press = G.turn;\n")
a.save()
print('s2 ok')
