# -*- coding: utf-8 -*-
"""v0.38 화면: (53) 레벨 올리기의 값 · 조건을 시설의 갈래마다 보여 준다 / (54) AI 가 가까이에서 진 · 망루를 지으면 보여 준다 / 도움말"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
# --- (53) 시설 창
u.rep("""(fc.lv >= 3 ? '최고 레벨' : (fc.up ? '증축 중' : '금 ' + UP_COST[fc.lv] + ' · 행 ' + AP.develop))""",
      """(fc.lv >= 3 ? '최고 레벨' : (fc.up ? '증축 중' : '금 ' + fmt(upCost(fc.t, fc.lv)) + ' · 행 ' + AP.develop))""")
u.rep("""'<p class="note">레벨 올리기 = <b>금과 시일</b>로 이 시설의 레벨 +1 (최대 3 · Lv2 금 ' + UP_COST[1] + ' · Lv3 금 ' + UP_COST[2] + '). 옆의 시설은 그대로 둡니다' + (fc.done && fc.lv < 3 && !fc.up ? ' — ' + upNote(b, pi) : '') + '</p>'""",
      """'<p class="note">레벨 올리기 = <b>금과 시일</b>로 이 시설의 레벨 +1 (최대 3 · Lv2 금 ' + fmt(upCost(fc.t, 1)) + ' · Lv3 금 ' + fmt(upCost(fc.t, 2)) + (upPol(fc.t, 1) ? ' · <b>맡는 무장의 정치 ' + upPol(fc.t, 1) + ' · ' + upPol(fc.t, 2) + ' 이상</b>' : '') + '). 옆의 시설은 그대로 둡니다' + (fc.done && fc.lv < 3 && !fc.up ? ' — ' + upNote(b, pi) : '') +
          (fc.done && fc.lv < 3 && !fc.up && upWhy ? '<br><b class="bad">' + upWhy + '</b>' : '') + '</p>'""")      # v0.38(53): 못 올리는 까닭을 그 자리에 적는다
u.rep("""          preview: function (os) { var rate = autoValue('develop', b, os), tn = Math.ceil(UP_BUILD[fc.lv] / Math.max(1, Math.round(rate))); return F.name + ' Lv' + fc.lv + ' → <b>Lv' + (fc.lv + 1) + '</b> · 금 ' + UP_COST[fc.lv] + ' · 약 <b>' + days(tn) + '</b><br><small>' + upNote(b, pi) + ' · 담당은 끝날 때까지 묶입니다</small>'; } },""",
      """          preview: function (os) { var rate = autoValue('develop', b, os), tn = Math.ceil(upBuild(fc.t, fc.lv) / Math.max(1, Math.round(rate))), np = upPol(fc.t, fc.lv), short = np && os.length && bestOf(os, 'pol') < np;      // v0.38(53)
            return F.name + ' Lv' + fc.lv + ' → <b>Lv' + (fc.lv + 1) + '</b> · 금 ' + fmt(upCost(fc.t, fc.lv)) + ' · 약 <b>' + days(tn) + '</b><br><small>' + upNote(b, pi) + ' · 담당은 끝날 때까지 묶입니다' + (np ? ' · ' + (short ? '<b class="bad">정치 ' + np + ' 이상인 무장이 한 사람은 맡아야 합니다</b>' : '정치 ' + np + ' 이상 한 사람') : '') + '</small>'; } },""")
# --- 도움말
u.rep("""<b>레벨 올리기</b>는 Lv2 금 ' + UP_COST[1] + ' · Lv3 금 ' + UP_COST[2] + ' — 담당 무장이 끝날 때까지 묶이고, 그동안에도 지금 레벨로 돌아갑니다(시설 창에 얼마가 늘어나는지 적혀 있습니다). 0.35 까지의 흡수합병은 없앴습니다.</p>'""",
      """<b>레벨 올리기</b>(v0.38 — 훨씬 어려워졌습니다)는 <b>시장 · 농장</b>이 Lv2 금 ' + fmt(upCost('market', 1)) + ' · Lv3 금 ' + fmt(upCost('market', 2)) + '에 <b>맡는 무장 가운데 한 사람의 정치가 ' + upPol('market', 1) + ' · ' + upPol('market', 2) + ' 이상</b>이어야 하고, 병영 · 대장간 · 마구간은 Lv2 금 ' + fmt(upCost('barracks', 1)) + ' · Lv3 금 ' + fmt(upCost('barracks', 2)) + '입니다. 걸리는 날도 길어졌습니다(공사량 시장 · 농장 ' + fmt(upBuild('market', 1)) + ' · ' + fmt(upBuild('market', 2)) + ', 그 밖 ' + fmt(upBuild('barracks', 1)) + ' · ' + fmt(upBuild('barracks', 2)) + ' — 짓기는 ' + FAC.market.build + ' ~ ' + FAC.workshop.build + '). 담당 무장이 끝날 때까지 묶이고, 그동안에도 지금 레벨로 돌아갑니다(시설 창에 얼마가 늘어나는지 적혀 있습니다). 0.35 까지의 흡수합병은 없앴습니다.</p>'""")
u.rep("""  '<p>진과 망루를 지으면 그 부대는 그 턴의 행동을 마칩니다. <b>성의 시설은 부대가 칠 수 없습니다</b>""",
      """  '<p><b>다른 세력도 진과 망루를 씁니다</b>(v0.38): 오래 칠 성 앞에서 진을 치고, 우리 부대가 다가가면 망루를 세웁니다. 남의 진은 그 칸에 들어서면 사라지고, 남의 망루는 쳐서 부숩니다. 가까이(여섯 칸)에서 지으면 기록에 적힙니다. 내 군단은 진 · 망루를 짓지 않습니다.</p>' +
  '<p>진과 망루를 지으면 그 부대는 그 턴의 행동을 마칩니다. <b>성의 시설은 부대가 칠 수 없습니다</b>""")
# --- (54) 가까이에서 AI 가 진 · 망루를 지으면 보여 준다
u.rep("""  if (e.t === 'tower') return (e.f === G.player || e.tf === G.player) ? 2 : (nearMine(e.tc, e.tr, 6) ? 1 : 0);      // v0.35(43)""",
      """  if (e.t === 'tower') return (e.f === G.player || e.tf === G.player) ? 2 : (nearMine(e.tc, e.tr, 6) ? 1 : 0);      // v0.35(43)
  if (e.t === 'work') return nearMine(e.c, e.r, 6) ? 1 : 0;                                                      // v0.38(54): 가까이에서 남이 지은 진 · 망루""")
u.rep("""  } else if (e.t === 'stat') {                                       // v0.35(41): 혼란 · 위보에 걸린 부대가 제 차례에 하는 일""",
      """  } else if (e.t === 'work') {                                       // v0.38(54): 다른 세력이 가까이에서 진을 치거나 망루를 세운다
    focusNear(e.c, e.r, pg(function () {
      setCaption(e.f, '<b>' + facName(e.f) + ' ' + e.n + '</b> — ' + (e.kind === 'tower' ? '망루를 세웁니다' : '진을 칩니다'), '');
      syncScene(); flashHex(e.c, e.r, '#8a5a12'); sfx('hammer');
      pwait(900, cb);
    }));
  } else if (e.t === 'stat') {                                       // v0.35(41): 혼란 · 위보에 걸린 부대가 제 차례에 하는 일""")
u.save()
print('s3 ok')
