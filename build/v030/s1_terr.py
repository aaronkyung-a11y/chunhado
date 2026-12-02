# -*- coding: utf-8 -*-
"""v0.30 지형(41): 기병 전법 — 숲에서는 못 쓰던 것을 '쓸 수 있되 약하게'로, 강에서는 못 쓰게, 평지끼리는 더 세게.
   (11-28 16:39) "오히려 강 위에서는 말 전법이 안되는 것은 필요해보인다. 개활지에서는 좀 더 강하고.. 숲에서는 안된다기보다는 약간 약해진다?"
   0.29 까지: 축출 · 관진 · 유린은 noForest — 내가 숲에 있거나 적이 숲에 있으면 쓸 수 없었다. 강에는 전법의 제한이 없었다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""var TERR_K = { cover: 0.85, forestShot: 0.85, riverDef: 1.2, riverAtk: 0.7, cavPlain: 1.10, cavRough: 0.85 };""",
      """var TERR_K = { cover: 0.85, forestShot: 0.85, riverDef: 1.2, riverAtk: 0.7, cavPlain: 1.10, cavRough: 0.85,
  cavTacPlain: 1.10, cavTacOpen: 5, cavTacForest: -10 };      // v0.30 기병 전법: 평지에서 평지의 적에게 피해 ×cavTacPlain · 성공률 +cavTacOpen / 내가 숲이거나 적이 숲이면 성공률 cavTacForest(쓸 수는 있다) / 강 위에서, 강 위의 적에게는 못 쓴다(noRiver)""")
d.rep("""need: 'C', noForest: true, great: { push: 2 }""", """need: 'C', noRiver: true, great: { push: 2 }""")
d.rep("""need: 'B', noForest: true, great: { moraleDmg: 15 }""", """need: 'B', noRiver: true, great: { moraleDmg: 15 }""")
d.rep("""need: 'A', noForest: true, great: { confuse: 0.5 }""", """need: 'A', noRiver: true, great: { confuse: 0.5 }""")
d.rep("""  p: '이동이 쉽다. 기병이 평지의 적을 치면 +10%.', f: '이동이 느리다. 받는 피해 -15%(화살은 -15% 더). 기병은 -15%, 기병 전법 불가.', h: '이동이 느리다. 받는 피해 -15%. 기병은 -15%.',
  d: '조금 느리다.', w: '건너는 데 이동력이 많이 든다. 물 위에서는 공격 -30%, 받는 피해 +20%.',""",
      """  p: '이동이 쉽다. 기병이 평지의 적을 치면 +10%, 기병 전법은 10% 더 세고 잘 통한다(+5).', f: '이동이 느리다(기병은 더 느리다). 받는 피해 -15%(화살은 -15% 더). 기병은 -15%, 기병 전법은 덜 통한다(-10).', h: '이동이 느리다(기병은 더 느리다). 받는 피해 -15%. 기병은 -15%.',
  d: '조금 느리다.', w: '건너는 데 이동력이 많이 든다. 물 위에서는 공격 -30%, 받는 피해 +20%. 기병 전법은 쓸 수 없다.',""")
d.save()

c = F('src/core.js')
c.rep("""function tacticParts(u, d) {
  var pow = uWar(u) * 0.6 + uLeader(u).ldr * 0.4, td = terr(d.c, d.r);""",
      """/* v0.30 기병 전법과 땅: 피해에 곱하는 값(평지에서 평지의 적에게) · 성공률에 더하는 값(숲 −10, 평지끼리 +5) */
function isHorse(u) { return UNIT_TYPES[u.type].cls === 'horse'; }
function tacticTerrK(u, d) { return isHorse(u) && terr(u.c, u.r) === 'p' && terr(d.c, d.r) === 'p' ? TERR_K.cavTacPlain : 1; }
function tacticTerrP(u, d) {
  if (!isHorse(u)) return 0;
  var ta = terr(u.c, u.r), td = terr(d.c, d.r);
  return (ta === 'f' || td === 'f') ? TERR_K.cavTacForest : (ta === 'p' && td === 'p' ? TERR_K.cavTacOpen : 0);
}
function tacticParts(u, d) {
  var pow = uWar(u) * 0.6 + uLeader(u).ldr * 0.4, td = terr(d.c, d.r);""")
c.rep("""    terr: (td === 'f' || td === 'h') ? -5 : (td === 'w' ? 5 : 0),
    conf: d.status === 'confuse' ? 10 : 0,""",
      """    terr: ((td === 'f' || td === 'h') ? -5 : (td === 'w' ? 5 : 0)) + tacticTerrP(u, d),
    conf: d.status === 'confuse' ? 10 : 0,""")
c.rep("""  if (tac.noForest && terr(u.c, u.r) === 'f') return [];
  return attackTargets(u).filter(function (t) { return t.kind === 'unit' && !(tac.noForest && terr(t.c, t.r) === 'f'); });""",
      """  if (tac.noRiver && terr(u.c, u.r) === 'w') return [];      // v0.30: 기병 전법은 강 위에서, 강 위의 적에게는 못 쓴다(0.29 까지는 숲에서 못 썼다 — 이제 숲에서는 덜 통할 뿐이다)
  return attackTargets(u).filter(function (t) { return t.kind === 'unit' && !(tac.noRiver && terr(t.c, t.r) === 'w'); });""")
# 피해: 병력 비(tacticSizeK)를 곱하는 네 곳에 땅의 값도 곱한다(창의 예상 · 실제 판정 — 곁의 적은 그 적이 선 땅으로)
c.rep("""  var dealt = AD * (p * tac.mult * tacticSizeK(u, d) * kT *""", """  var dealt = AD * (p * tac.mult * tacticSizeK(u, d) * tacticTerrK(u, d) * kT *""")
c.rep("""    extra += dmgBase(u, o, 1, hdist(u.c, u.r, o.c, o.r) > 1) * tac.mult * tacticSizeK(u, o) *""", """    extra += dmgBase(u, o, 1, hdist(u.c, u.r, o.c, o.r) > 1) * tac.mult * tacticSizeK(u, o) * tacticTerrK(u, o) *""")
c.rep("""  var dmg = defMods(d, dmgUU(u, d, tac.mult * cm * tacticSizeK(u, d), ranged), 'tactic');""", """  var dmg = defMods(d, dmgUU(u, d, tac.mult * cm * tacticSizeK(u, d) * tacticTerrK(u, d), ranged), 'tactic');""")
c.rep("""    var od = defMods(o2, dmgUU(u, o2, tac.mult * cm * others[i][1] * tacticSizeK(u, o2), hdist(u.c, u.r, o2.c, o2.r) > 1), 'tactic');""",
      """    var od = defMods(o2, dmgUU(u, o2, tac.mult * cm * others[i][1] * tacticSizeK(u, o2) * tacticTerrK(u, o2), hdist(u.c, u.r, o2.c, o2.r) > 1), 'tactic');""")
c.save()

p = F('src/ui_panels.js')
p.rep("""(!inT ? (d > rg ? '사거리 밖' : '숲에서는 불가') :""", """(!inT ? (d > rg ? '사거리 밖' : '강에서는 불가') :""")
p.rep("""        '<li>병력 = 내 병력이 상대의 절반이면 −8, 두 배면 +8. 피해에도 병력 차가 들어갑니다(지금 ×' + tacticSizeK(u, d).toFixed(2) + ').</li>' +""",
      """        '<li>병력 = 내 병력이 상대의 절반이면 −8, 두 배면 +8. 피해에도 병력 차가 들어갑니다(지금 ×' + tacticSizeK(u, d).toFixed(2) + ').</li>' +
        '<li>지형 = 적이 숲·구릉에 있으면 −5, 강 위에 있으면 +5. 기병 전법은 평지에서 평지의 적에게 +' + TERR_K.cavTacOpen + '(피해도 ×' + TERR_K.cavTacPlain.toFixed(2) + '), 숲에서는 ' + TERR_K.cavTacForest + ', 강에서는 쓸 수 없습니다' + (tacticTerrK(u, d) !== 1 ? '(지금 피해 ×' + tacticTerrK(u, d).toFixed(2) + ')' : '') + '.</li>' +""")
p.save()
print('s1_terr ok')
