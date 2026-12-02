# -*- coding: utf-8 -*-
"""v0.28.1: 0.28 의 '옛 부하의 복귀'를 뺀다(src/core.js · src/ui_panels.js · src/style.css · src/data.js).
   (12-02 10:25) "옛 부하는 사로 잡으면 바로 복귀 라는 말은 옛 부하인데 적에게 등용된 사람에게 해당하는 건 아니지? 적에게 등용된 옛 부하는 적의 장수라고 봐야 하니까"
   0.28 은 11-28 의 말("우리편이었다가 포로로 잡혔다가 풀려나면 내 포로로 들어오나? 원래 우리 편이었으니 돌아와야지?")을 '적의 등용에 응해 넘어간 옛 부하도 다시 잡으면 곧바로 돌아온다'로 읽어 그렇게 만들었다 — 잘못 읽은 것이다.
   넘어간 사람은 그 세력의 무장이다: 사로잡으면 보통의 포로다(0.27 까지와 같다).
   등용에 응하지 않은 포로는 전부터 그랬듯 그 성을 되찾으면 구출되고(captureBase), 풀려나면 가까운 제 거점으로 돌아간다(releaseCaptive) — 손대지 않는다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

c = F('src/core.js')
# 등용할 때 붙이던 표시(떠나온 세력 exF · 넘어간 세력 exTo)를 붙이지 않는다
c.rep("""    if (t.st === 'captive' && t.f >= 0 && t.f !== b.owner && G.factions[t.f].alive) { t.exF = t.f; t.exTo = b.owner; }      // v0.28: 포로로 잡혀 넘어간다 — 떠나온 세력(exF)과 넘어간 세력(exTo)을 적어 둔다
    else if (t.exTo !== undefined && t.exTo !== b.owner) { delete t.exF; delete t.exTo; }                                  //   그 뒤 또 다른 세력으로 가면 지운다
""", "")
# 사로잡기: 0.27 까지의 셈으로(돌려주는 값 'cap' 은 부르는 쪽이 쓰므로 남긴다)
c.rep("""/* v0.28 옛 부하의 복귀: 포로로 잡혀 넘어갔던 사람(exF = 떠나온 세력, exTo = 넘어간 세력)을 옛 세력이 다시 사로잡으면 포로가 아니라 곧바로 그 세력의 무장이 된다.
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
}""", """/* v0.28.1: 0.28 의 '옛 부하의 복귀'(포로로 잡혀 적의 등용에 응해 넘어간 무장을 다시 사로잡으면 곧바로 돌아온다)를 뺐다.
   (12-02 10:25) "… 적에게 등용된 옛 부하는 적의 장수라고 봐야 하니까" — 넘어간 사람은 그 세력의 무장이고, 사로잡으면 보통의 포로다.
   등용에 응하지 않은 포로는 그 성을 되찾으면 구출되고(captureBase), 풀려나면 가까운 제 거점으로 돌아간다(releaseCaptive). */
function captureOfficer(o, byF, holdBase) {
  o.unit = null; o.st = 'captive'; o.capF = byF; o.loc = holdBase.id; o.acted = true;
  holdBase.captives.push(o.id);
  return 'cap';
}""")
# 0.28 에서 저장한 판: 붙어 있던 표시를 불러올 때 지운다
c.rep("""  G = g; reindex(); REPORT = []; EVQ = []; JOT = null;""", """  for (var xi = 0; xi < g.officers.length; xi++) { delete g.officers[xi].exF; delete g.officers[xi].exTo; }      // v0.28.1: 0.28 이 붙였던 '옛 부하' 표시(이제 쓰지 않는다)
  G = g; reindex(); REPORT = []; EVQ = []; JOT = null;""")
c.save()

p = F('src/ui_panels.js')
p.rep("""  back:     { W: ['주공! 다시 뵙게 되었소. 면목이 없소.', '몸은 저쪽에 있었으나 마음은 늘 이곳에 있었소!'], C: ['다시 뵙습니다, 주공. 면목이 없습니다.', '몸은 저쪽에 있었으나 마음은 늘 이곳에 있었습니다.'], L: ['…'] },      // v0.28: 포로로 잡혀 넘어갔던 옛 부하가 돌아왔을 때
""", "")
p.rep("""    (servedF(o).length ? '<p class="note">섬겼던 세력 — ' + servedTxt(o) + '</p>' : '') +
    (o.exF === G.player && o.f === o.exTo && o.f !== G.player && o.st !== 'dead' ? '<p class="note exb"><b>옛 부하</b> — 포로로 잡혀 넘어갔습니다. 다시 사로잡으면 포로가 되지 않고 곧바로 돌아옵니다</p>' : '');""",
      """    (servedF(o).length ? '<p class="note">섬겼던 세력 — ' + servedTxt(o) + '</p>' : '');""")
p.rep("""사로잡은 적장도 등용할 수 있습니다. 포로로 잡혀 적에게 넘어간 <b>옛 부하</b>는 다시 사로잡으면 포로가 되지 않고 곧바로 돌아옵니다(적도 마찬가지입니다). 해가 바뀌면 새 인물이 세상에 나옵니다.</p>' +""",
      """사로잡은 적장도 등용할 수 있습니다. 포로로 잡힌 내 무장은 그 성을 되찾으면 구출되고, 적의 등용에 응해 넘어간 무장은 적의 무장입니다(사로잡으면 포로가 됩니다). 해가 바뀌면 새 인물이 세상에 나옵니다.</p>' +""")
p.rep("""/* v0.28: 내 차례에 내 손으로 일으킨 큰 사건(세력의 멸망 · 옛 부하의 복귀)을 그 자리에서 보여 준다.""", """/* v0.28: 내 차례에 내 손으로 일으킨 큰 사건(세력의 멸망)을 그 자리에서 보여 준다(v0.28.1: 옛 부하의 복귀는 뺐다).""")
p.rep("""    if (e.t === 'back') { e.seen = 1; if (e.f === G.player) backTalk(e, 2300); }
    else if (e.t === 'fallen') { e.seen = 1; if (e.f !== G.player) fallenSoon(e, 900); }""", """    if (e.t === 'fallen') { e.seen = 1; if (e.f !== G.player) fallenSoon(e, 900); }""")
p.rep("""function backTalk(e, wait) {                                   // 결과 알림(공격의 결과)이 먼저 읽히게 조금 뒤에
  var g0 = G;
  setTimeout(function () { if (G !== g0 || G.over || UI.play) return; var bo = off(e.o), hb = G.bases[e.b]; sfx('good'); talk(bo, sayLine(bo, 'back'), '옛 부하 ' + josa(bo.n, '이가') + ' 돌아왔습니다' + (hb ? ' — ' + hb.n : ''), 3800); refreshSheet(); }, wait || 0);
}
""", "")
p.rep("""  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask' || e.t === 'back') return 2;""", """  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask') return 2;""")
p.rep("""  } else if (e.t === 'back') {                                             // v0.28: 옛 부하가 돌아왔다(또는 내게 넘어왔던 무장이 옛 주군에게 돌아갔다)
    focus(e.c, e.r, pg(function () {
      var bo = off(e.o), mineB = e.f === G.player;
      setCaption(e.f, mineB ? '<b>옛 부하 ' + josa(bo.n, '이가') + ' 돌아왔습니다</b>' : '<b>' + josa(bo.n, '이가') + ' 옛 주군 ' + facName(e.f) + '군으로 돌아갔습니다</b>', mineB ? '' : 'hit');
      flashHex(e.c, e.r, mineB ? '#3f6b4a' : '#b5332a'); sfx(mineB ? 'good' : 'drum');
      if (mineB) talk(bo, sayLine(bo, 'back'), '', 2400);
      requestDraw(); pwait(2200, cb);
    }));
""", "")
p.save()

s = F('src/style.css')
s.rep(""".note.exb b { color: var(--seal); }
""", "")
s.save()

d = F('src/data.js')
d.rep("var GAME_VERSION = 'v0.28';", "var GAME_VERSION = 'v0.28.1';")
d.save()
print('s1_back ok')
