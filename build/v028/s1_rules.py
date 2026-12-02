# -*- coding: utf-8 -*-
"""v0.28 규칙(src/core.js): 47 옛 부하의 복귀 · 40 세력이 멸망한 까닭을 사건에 적는다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

c = F('src/core.js')

# ---- 47. 옛 부하: 포로로 잡혀 있다가 그 세력의 등용에 응해 넘어간 무장은, 옛 세력이 다시 사로잡으면 포로가 되지 않고 곧바로 돌아온다 ----
#   (11-28 16:39) "우리편이었다가 포로로 잡혔다가 풀려나면 내 포로로 들어오나? 원래 우리 편이었으니 돌아와야지?"
#   풀려나면 돌아오는 것은 전부터 그랬다(releaseCaptive). 빠져 있던 것: 포로인 채 상대의 등용에 응해 '상대 무장'이 된 사람 — 다시 잡으면 내 포로가 되어 또 등용을 권해야 했다.
c.rep("""    t.st = 'active'; t.f = b.owner; t.capF = -1; t.unit = null; t.acted = true; t.loy = 70 + ri(0, 15);""",
      """    if (t.st === 'captive' && t.f >= 0 && t.f !== b.owner && G.factions[t.f].alive) { t.exF = t.f; t.exTo = b.owner; }      // v0.28: 포로로 잡혀 넘어간다 — 떠나온 세력(exF)과 넘어간 세력(exTo)을 적어 둔다
    else if (t.exTo !== undefined && t.exTo !== b.owner) { delete t.exF; delete t.exTo; }                                  //   그 뒤 또 다른 세력으로 가면 지운다
    t.st = 'active'; t.f = b.owner; t.capF = -1; t.unit = null; t.acted = true; t.loy = 70 + ri(0, 15);""")
c.rep("""function captureOfficer(o, byF, holdBase) {
  o.unit = null; o.st = 'captive'; o.capF = byF; o.loc = holdBase.id; o.acted = true;
  holdBase.captives.push(o.id);
}""",
      """/* v0.28 옛 부하의 복귀: 포로로 잡혀 넘어갔던 사람(exF = 떠나온 세력, exTo = 넘어간 세력)을 옛 세력이 다시 사로잡으면 포로가 아니라 곧바로 그 세력의 무장이 된다.
   넘어간 세력을 아직 섬기고 있을 때만이다(그 뒤 다른 세력으로 갔거나 재야가 됐으면 보통의 포로). 군주는 해당이 없다. 어느 세력에나 같은 규칙이다. */
function comesBack(o, byF) { return o.exF !== undefined && o.exF === byF && o.f === o.exTo && byF >= 0 && !!G.factions[byF] && G.factions[byF].alive && !isLord(o); }
function captureOfficer(o, byF, holdBase) {
  if (comesBack(o, byF)) {
    var was = o.f;
    if (was >= 0 && G.factions[was].adv === o.id) G.factions[was].adv = -1;
    o.unit = null; o.job = null; o.st = 'active'; o.f = byF; o.capF = -1; o.loc = holdBase.id; o.acted = true; o.loy = Math.max(o.loy || 0, 80);
    delete o.exF; delete o.exTo; delete o.ask;
    if (bondOf(o)) o.loy = 100;
    pastNote(o);
    logMsg(josa(o.n, '이가') + ' 옛 주군 ' + facName(byF) + '군으로 돌아옴 (' + holdBase.n + ')', holdBase.c, holdBase.r, byF, (byF === G.player || was === G.player) ? 2 : 0);
    if (!G.aiOnly && (byF === G.player || was === G.player)) ev({ t: 'back', o: o.id, f: byF, from: was, c: holdBase.c, r: holdBase.r, b: holdBase.id });
    return 'back';
  }
  o.unit = null; o.st = 'captive'; o.capF = byF; o.loc = holdBase.id; o.acted = true;
  holdBase.captives.push(o.id);
  return 'cap';
}""")
c.rep("""      captureOfficer(o, byF, hold);
      logMsg(o.n + ' 사로잡힘 (' + facName(byF) + ')', u.c, u.r, o.f, (u.f === G.player || byF === G.player) ? 2 : 0);""",
      """      if (captureOfficer(o, byF, hold) === 'cap') logMsg(o.n + ' 사로잡힘 (' + facName(byF) + ')', u.c, u.r, o.f, (u.f === G.player || byF === G.player) ? 2 : 0);""")

# ---- 40. 세력 멸망: 누가 · 어디서 무너뜨렸는지, 무장들이 어떻게 됐는지를 사건에 적는다(화면이 그것으로 멸망 장면을 그린다) ----
c.rep("""function checkFaction(f) {
  if (f < 0) return;
  var F = G.factions[f];
  if (!F.alive) return;
  if (facBases(f).length > 0) return;
  F.alive = false;
  var us = facUnits(f), i;
  for (i = 0; i < us.length; i++) {
    var u = us[i], nc = nearestCity(u.c, u.r);
    for (var j = 0; j < u.off.length; j++) { var o = off(u.off[j]); o.unit = null; o.f = -1; o.st = 'free'; o.loc = nc.id; }
    removeUnit(u);
  }
  for (i = 0; i < G.officers.length; i++) {
    var p = G.officers[i];
    if (p.f === f && (p.st === 'active' || p.st === 'travel')) { p.f = -1; p.st = 'free'; p.unit = null; p.loc = cityOf(p.loc); }
    else if (p.f === f && p.st === 'captive') { p.f = -1; }
    if (p.st === 'captive' && p.capF === f) { releaseCaptive(p); }
  }
  logMsg(F.name + ' 세력이 멸망했다', undefined, undefined, f, 3);
  ev({ t: 'fallen', f: f });""",
      """function checkFaction(f, byF, bid) {                  // v0.28: byF = 무너뜨린 세력(없으면 -1 — 뒤를 이을 사람이 없어 사라짐), bid = 마지막 거점
  if (f < 0) return;
  var F = G.factions[f];
  if (!F.alive) return;
  if (facBases(f).length > 0) return;
  F.alive = false;
  var us = facUnits(f), i, nFree = 0, nCap = 0, nCapBy = 0;
  for (i = 0; i < us.length; i++) {
    var u = us[i], nc = nearestCity(u.c, u.r);
    for (var j = 0; j < u.off.length; j++) { var o = off(u.off[j]); o.unit = null; o.f = -1; o.st = 'free'; o.loc = nc.id; nFree++; }
    removeUnit(u);
  }
  for (i = 0; i < G.officers.length; i++) {
    var p = G.officers[i];
    if (p.f === f && (p.st === 'active' || p.st === 'travel')) { p.f = -1; p.st = 'free'; p.unit = null; p.loc = cityOf(p.loc); nFree++; }
    else if (p.f === f && p.st === 'captive') { p.f = -1; nCap++; if (byF !== undefined && byF >= 0 && p.capF === byF) nCapBy++; }
    if (p.st === 'captive' && p.capF === f) { releaseCaptive(p); }
  }
  logMsg(F.name + ' 세력이 멸망했다', undefined, undefined, f, 3);
  ev({ t: 'fallen', f: f, by: byF === undefined ? -1 : byF, b: bid === undefined ? -1 : bid, free: nFree, cap: nCap, capBy: nCapBy });      // free = 재야로 흩어진 무장 · cap = 사로잡힌 채 주인을 잃은 무장(그 가운데 capBy 명은 무너뜨린 세력이 잡고 있다)""")
c.rep("""  removeUnit(u);
  checkFaction(f);""", """  removeUnit(u);
  checkFaction(f, byF, -1);""")
c.rep("""  enterBase(u, b);
  checkFaction(old);""", """  enterBase(u, b);
  checkFaction(old, u.f, b.id);""")
c.rep("""        b.owner = -1; b.troops = 0; if (b.corps) b.corps = 0; b.dur = Math.max(b.dur, Math.round(b.maxDur * 0.3));
        checkFaction(old);""", """        b.owner = -1; b.troops = 0; if (b.corps) b.corps = 0; b.dur = Math.max(b.dur, Math.round(b.maxDur * 0.3));
        checkFaction(old, u.f, b.id);""")
c.save()

d = F('src/data.js')
d.rep("var GAME_VERSION = 'v0.27';", "var GAME_VERSION = 'v0.28';")
d.save()
print('s1_rules ok')
