# -*- coding: utf-8 -*-
"""v0.31 기술 연구와 상위 병종(32) — 규칙.
   (11-28 08:44) "기술 연구를 통해서 강노, 연노, 기갑병 등 업그레이드 된 병사를 운용할 수 있다면 좋겠어. 생긴 것도 좀 다르게"
   세력마다 한 번에 하나씩 연구한다(금 · 행동력 · 일수 — 그 시설이 있는 도시에서 시작한다). 마치면 그 세력의 그 병종이 모두 바뀐다(이름 · 모습 · 능력).
     강노(노병 사격 +10%) → 연노(쏜 뒤 35% 로 한 번 더, 0.5배) · 기갑(기병이 받는 피해 −10%) · 장창(창병이 기병에게 +10%, 기병에게 받는 피해 −10%)
     큰방패(극병이 화살에 받는 피해 −25%) · 벽력거(충차의 사거리 2 — 두 칸 밖에서 칠 때 내구 피해 0.6배)
   AI 세력도 연구한다(금이 넉넉할 때, 정해진 차례로)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""/* 인연: 군주와 깊은 사이인 무장(군주 이름 → { 무장 이름: 사이 }). 그 군주를 모시는 동안 충성이 100 에서 내려가지 않는다.""",
      """/* v0.31 기술 연구. type = 바뀌는 병종 · lv = 그 병종의 몇째 단계 · need = 먼저 마쳐야 하는 연구 · fac = 시작하는 도시에 있어야 하는 시설 · gold · turns = 드는 금 · 걸리는 턴 · unit = 마친 뒤의 병종 이름 · sol = 병사 그림(soldiers.js 의 열쇠) */
var TECHS = [
  { id: 'xbow',   n: '강노',   type: 'bow',     lv: 1, fac: 'smithy',   gold: 2000, turns: 12, unit: '강노병', sol: 'bow1',     desc: '노병의 피해 +10%' },
  { id: 'rep',    n: '연노',   type: 'bow',     lv: 2, need: 'xbow', fac: 'smithy', gold: 3500, turns: 18, unit: '연노병', sol: 'bow2', desc: '노병이 쏜 뒤 35% 확률로 한 번 더 쏜다(0.5배)' },
  { id: 'armor',  n: '기갑',   type: 'cav',     lv: 1, fac: 'stable',   gold: 2500, turns: 15, unit: '철기병', sol: 'cav1',     desc: '기병이 받는 피해 -10%' },
  { id: 'pike',   n: '장창',   type: 'spear',   lv: 1, fac: 'smithy',   gold: 2000, turns: 12, unit: '장창병', sol: 'spear1',   desc: '창병이 기병에게 주는 피해 +10%, 기병에게 받는 피해 -10%' },
  { id: 'shield', n: '큰방패', type: 'halberd', lv: 1, fac: 'smithy',   gold: 2000, turns: 12, unit: '대순병', sol: 'halberd1', desc: '극병이 노병에게 받는 피해 -25%' },
  { id: 'treb',   n: '벽력거', type: 'ram',     lv: 1, fac: 'workshop', gold: 3500, turns: 18, unit: '벽력거', sol: 'ram1',     desc: '충차가 두 칸 밖에서 친다(반격을 받지 않는다). 두 칸 밖에서 칠 때 성의 내구 피해는 0.6배' }
];
/* 곱과 확률: xbow 노병의 피해 · rep 한 번 더 쏠 확률(%) · repMul 그 피해 · armor 기병이 받는 피해 · pikeAtk · pikeDef 창병 대 기병 · shield 극병이 노병에게 받는 피해 · trebRange 사거리 · trebMul 두 칸 밖에서 칠 때 내구 피해
   AI: aiFrom 턴부터, 그 시설이 있는 도시의 금이 값의 aiGold 배 이상일 때 aiOrder 의 차례로 — 하나를 마치면 aiGap 턴을 쉰 뒤에 다음 것을 시작한다
       (쉬지 않으면 모든 세력이 123턴에 여섯 가지를 다 마친다 — 재 본 값. 쉬면 가장 빠른 세력이 213턴) */
var TECH_K = { xbow: 1.10, rep: 35, repMul: 0.5, armor: 0.90, pikeAtk: 1.10, pikeDef: 0.90, shield: 0.75, trebRange: 2, trebMul: 0.6,
  aiFrom: 36, aiGold: 2, aiGap: 18, aiOrder: ['xbow', 'armor', 'pike', 'shield', 'rep', 'treb'] };

/* 인연: 군주와 깊은 사이인 무장(군주 이름 → { 무장 이름: 사이 }). 그 군주를 모시는 동안 충성이 100 에서 내려가지 않는다.""")
d.save()

c = F('src/core.js')
c.rep("""/* ---------- 부대 능력 ---------- */
function uMembers(u) { return u.off.map(off); }""",
      """/* ====================== 기술 연구(v0.31) ======================
   세력 F.tech = { done: { 연구 id: 마친 턴 }, cur: { id, left(남은 턴), b(시작한 도시), t0 } | null } — 옛 저장에는 없다(없으면 아무것도 연구하지 않은 것) */
function techOf(f) { var F = G.factions[f]; if (!F) return { done: {}, cur: null }; return F.tech || (F.tech = { done: {}, cur: null }); }
function techDef(id) { for (var i = 0; i < TECHS.length; i++) if (TECHS[i].id === id) return TECHS[i]; return null; }
function techHas(f, id) { var F = f >= 0 ? G.factions[f] : null; return !!(F && F.tech && F.tech.done[id]); }
function techTop(f, type) {                                           // 그 세력이 그 병종에서 마친 가장 높은 단계의 연구(없으면 null)
  var best = null; for (var i = 0; i < TECHS.length; i++) { var t = TECHS[i]; if (t.type === type && techHas(f, t.id) && (!best || t.lv > best.lv)) best = t; }
  return best;
}
function typeName(f, type) { var t = techTop(f, type); return t ? t.unit : UNIT_TYPES[type].name; }      // 세력 f 의 그 병종 이름(연구에 따라 강노병 · 철기병 …)
function uTypeName(u) { return typeName(u.f, u.type); }
function techMul(a, d) {                                              // 치는 쪽 · 맞는 쪽 세력의 연구에 따른 피해의 곱
  var m = 1;
  if (a.type === 'bow' && techHas(a.f, 'xbow')) m *= TECH_K.xbow;
  if (d.type === 'cav' && techHas(d.f, 'armor')) m *= TECH_K.armor;
  if (a.type === 'spear' && d.type === 'cav' && techHas(a.f, 'pike')) m *= TECH_K.pikeAtk;
  if (a.type === 'cav' && d.type === 'spear' && techHas(d.f, 'pike')) m *= TECH_K.pikeDef;
  if (a.type === 'bow' && d.type === 'halberd' && techHas(d.f, 'shield')) m *= TECH_K.shield;
  return m;
}
function techErr(f, id, b) {                                          // 지금 b 에서 id 를 연구할 수 없는 까닭('' = 할 수 있다)
  var t = techDef(id), T = techOf(f); if (!t) return '알 수 없는 연구입니다';
  if (T.done[id]) return '이미 마친 연구입니다';
  if (T.cur) return T.cur.id === id ? '연구하고 있습니다' : '다른 연구(' + techDef(T.cur.id).n + ')가 끝나야 합니다';
  if (t.need && !T.done[t.need]) return '먼저 ' + josa(techDef(t.need).n, '을를') + ' 연구해야 합니다';
  if (!b || b.owner !== f || b.kind !== 'city') return '도시에서 시작합니다';
  if (!hasFac(b, t.fac)) return josa(FAC[t.fac].name, '이가') + ' 있는 도시에서 시작합니다';
  if (b.gold < t.gold) return '금이 부족합니다 (' + t.gold + ' 필요)';
  return '';
}
function cmdResearch(b, id) {
  var f = b ? b.owner : -1, why = techErr(f, id, b); if (why) return ERR(why);
  if (!needAP(f, AP.develop)) return ERR('행동력이 부족합니다');
  var t = techDef(id); b.gold -= t.gold; useAP(f, AP.develop);
  techOf(f).cur = { id: id, left: t.turns, b: b.id, t0: G.turn };
  return { ok: true, id: id, turns: t.turns };
}
function techTick(f) {                                                // 세력의 차례가 올 때마다: 연구가 하루치 나아간다
  var F = G.factions[f], T = F && F.tech; if (!T || !T.cur) return null;
  if (--T.cur.left > 0) return null;
  var t = techDef(T.cur.id), b = G.bases[T.cur.b]; T.done[t.id] = G.turn; T.cur = null;
  logMsg(facName(f) + '군이 ' + josa(t.n, '을를') + ' 연구해 냈다 — ' + UNIT_TYPES[t.type].name + ' → ' + t.unit, b ? b.c : undefined, b ? b.r : undefined, f, f === G.player ? 2 : 0);
  if (f === G.player && !G.aiOnly) ev({ t: 'news', f: f, c: b ? b.c : 0, r: b ? b.r : 0, text: '<b>' + t.n + ' 연구를 마쳤습니다</b> — 우리 ' + josa(UNIT_TYPES[t.type].name, '이가') + ' 이제 <b>' + t.unit + '</b>입니다. ' + t.desc });
  return t;
}

/* ---------- 부대 능력 ---------- */
function uMembers(u) { return u.off.map(off); }""")
c.rep("""  x *= terrMul(a, d, ranged);                                  // v0.15: 지형 · 높낮이 · 병과""",
      """  x *= terrMul(a, d, ranged);                                  // v0.15: 지형 · 높낮이 · 병과
  x *= techMul(a, d);                                          // v0.31: 기술 연구""")
c.rep("""function uRange(u) { return UNIT_TYPES[u.type].range; }""",
      """function uRange(u) { return (u.type === 'ram' && techHas(u.f, 'treb')) ? TECH_K.trebRange : UNIT_TYPES[u.type].range; }      // v0.31: 벽력거""")
c.rep("""    var b = t.b, td = dmgUB(u, b), dd = durDmgUB(u), ranged2 = hdist(u.c, u.r, b.c, b.r) > 1;""",
      """    var b = t.b, td = dmgUB(u, b), dd = durDmgUB(u), ranged2 = hdist(u.c, u.r, b.c, b.r) > 1;
    if (ranged2 && u.type === 'ram') dd = Math.round(dd * TECH_K.trebMul);      // v0.31: 벽력거가 두 칸 밖에서 칠 때""")
# 연노: 쏜 뒤 한 번 더
c.rep("""    if (!ranged) tryDuel(u, d, res);
    return res;""",
      """    if (!res.killed && alive(u) && u.type === 'bow' && techHas(u.f, 'rep') && chance(TECH_K.rep)) {      // v0.31: 연노 — 한 번 더 쏜다
      var d3 = defMods(d, dmgUU(u, d, TECH_K.repMul, ranged), 'normal');
      res.rep = d3; res.killed = hurtUnit(d, d3, u.f, u); afterHit(u, d, d3);
    }
    if (!ranged) tryDuel(u, d, res);
    return res;""")
c.rep("""((critNormal(u, d) ? 1.3 : 1) + (uHas(u, '연전') ? 0.4 : 0)) + supD,""",
      """((critNormal(u, d) ? 1.3 : 1) + (uHas(u, '연전') ? 0.4 : 0) + ((u.type === 'bow' && techHas(u.f, 'rep')) ? TECH_K.rep / 100 * TECH_K.repMul : 0)) + supD,""")
# 차례가 올 때 연구가 나아간다
c.rep("""  F.ap = Math.min(255, F.ap + apRegen(f));
  for (i = 0; i < G.officers.length; i++) {""",
      """  F.ap = Math.min(255, F.ap + apRegen(f));
  techTick(f);                                                     // v0.31: 기술 연구
  for (i = 0; i < G.officers.length; i++) {""")
c.save()

a = F('src/ai.js')
a.rep("""function aiPoachScore(o) {""",
      """/* v0.31: 기술 연구 — aiFrom 턴부터, 정해진 차례로, 그 시설이 있는 도시의 금이 값의 aiGold 배 이상일 때. 하나를 마치면 aiGap 턴을 쉰다 */
function aiTech(f) {
  var T = techOf(f); if (T.cur || G.turn < TECH_K.aiFrom || G.factions[f].ap < AP.develop + 20) return 0;
  var last = 0, k; for (k in T.done) if (T.done[k] > last) last = T.done[k];
  if (last && G.turn < last + TECH_K.aiGap) return 0;
  for (var i = 0; i < TECH_K.aiOrder.length; i++) {
    var t = techDef(TECH_K.aiOrder[i]); if (T.done[t.id] || (t.need && !T.done[t.need])) continue;
    var bs = aiCities(f).filter(function (b) { return hasFac(b, t.fac) && b.gold >= t.gold * TECH_K.aiGold; });
    if (!bs.length) continue;
    bs.sort(function (x, y) { return y.gold - x.gold || x.id - y.id; });
    return cmdResearch(bs[0], t.id).ok ? 1 : 0;
  }
  return 0;
}
function aiPoachScore(o) {""")
a.rep("""      aiItems(f); aiTies(f);                                       // v0.31 보물 · 의형제와 혼인""",
      """      aiItems(f); aiTies(f); aiTech(f);                            // v0.31 보물 · 의형제와 혼인 · 기술 연구""")
a.save()
print('s4_tech ok')
