# -*- coding: utf-8 -*-
"""v0.39 (60) [인재] 탭: [임명](태수) · [관직] 단추의 자리.
   (12-09 20:19) "a 로 하고.. 임명이랑 관직 버튼 위치가 좀 이상하다"
   0.30 ~ 0.38: [임명]은 태수를 적은 줄의 오른쪽 끝에, [관직]은 '무장' 제목 줄의 오른쪽 끝에 작은 단추로 있었다 — 명령 단추들과 따로 놀고, 무엇을 임명하는지도 단추만 보아서는 알 수 없었다.
   0.39:        둘 다 명령 단추 줄로. 태수 단추에는 지금의 태수, 관직 단추에는 지금 임명할 수 있는 위(59)를 적는다.
                태수를 바꿀 수 없는 성(군주가 머문다 · 무장이 하나뿐)에서는 단추가 흐리고, 누르면 까닭을 말한다.
                처음에는 세 칸 세 줄(탐색 · 등용 · 포상 / 보물 · 이동 · 소환 / 태수 · 관직)로 만들었는데, 폰에서 찍어 보니 셋째 줄이 거점 창의 아래 그림자(더 있음 표시 — 54px)와
                둥근 화살표에 가려졌다(창의 높이는 화면의 52%). 그래서 [인재] 탭만 네 칸 두 줄로 했다: 탐색 · 등용 · 포상 · 보물 / 이동 · 소환 · 태수 · 관직 (포로가 있으면 셋째 줄에 포로 — 0.36 부터 그 자리였다)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
u.rep("""        h += '<div class="cmds">' + (city ? cmd('search', '탐색', '행 ' + AP.search) : '') + cmd('recruit', '등용',""",
      """        h += '<div class="cmds c4">' + (city ? cmd('search', '탐색', '행 ' + AP.search) : '') + cmd('recruit', '등용',""")      # 네 칸
u.rep("""(city && gov.cha >= GOV_K.chaOrder ? ' · 징병 때 치안 −' + (10 - GOV_K.orderCut) : '') + (mine && !baseCorps(b) && !isLord(gov) && baseOfficers(b).length > 1 ? '<button class="btn auto" type="button" data-a="gov">임명</button>' : '') + '</p>';""",
      """(city && gov.cha >= GOV_K.chaOrder ? ' · 징병 때 치안 −' + (10 - GOV_K.orderCut) : '') + '</p>';      // v0.39(60): [임명] 단추는 명령 줄의 [태수]로 옮겼다""")
u.rep("""          cmd('move', '이동', '행 ' + AP.move) + cmd('summon', '소환', '다른 성에서', false, !summonList(b).length) + (cp ? cmd('captive', '포로', cp + '명') : '') + '</div>' + govLine +
          '<div class="sec rks">무장<button class="btn auto" type="button" data-a="ranks">관직</button></div><div class="rows">';      // v0.36: 소환(38) · 관직(50)""",
      """          cmd('move', '이동', '행 ' + AP.move) + cmd('summon', '소환', '다른 성에서', false, !summonList(b).length) +
          cmd('gov', '태수', !gov ? '무장 없음' : isLord(gov) ? '군주가 다스림' : gov.n + (govPicked(b) ? ' · 임명' : ' · 자동'), false, !gov || isLord(gov) || baseOfficers(b).length < 2) +      // v0.39(60): 태수 · 관직을 명령 줄로
          cmd('ranks', '관직', courtOn() && rankCap(G.player) < RANKS.length - 1 ? RANKS[rankCap(G.player)] + '까지' : '무관 · 문관') + (cp ? cmd('captive', '포로', cp + '명') : '') + '</div>' + govLine +
          '<div class="sec">무장</div><div class="rows">';      // v0.36: 소환(38) · 관직(50)""")
u.rep("""      if (baseOfficers(b).some(isLord)) return toast('군주가 머무는 성은 군주가 다스립니다', 2200);
""",
      """      if (baseOfficers(b).some(isLord)) return toast('군주가 머무는 성은 군주가 다스립니다', 2200);
      if (baseOfficers(b).length < 2) return toast(baseOfficers(b).length ? '태수를 맡길 다른 무장이 없습니다 — 이 성에는 ' + baseOfficers(b)[0].n + '뿐입니다' : '이 성에는 무장이 없습니다', 2400);      // v0.39(60)
""")
u.save()

s = F('src/style.css')
s.rep(""".sec.rks { display: flex; align-items: center; justify-content: space-between; }
.sec.rks .btn.auto { height: 28px; padding: 0 10px; font-size: 12.5px; }
""", "")
s.rep(""".note.govn .btn { margin-left: auto; height: 30px; padding: 0 12px; }
""", "")
s.rep(""".cmd.off { opacity: .4; }
""", """.cmd.off { opacity: .4; }
/* v0.39(60): [인재] 탭은 네 칸 두 줄 — 여덟 단추가 거점 창의 아래 그림자에 가리지 않게 */
.cmds.c4 { grid-template-columns: repeat(4, 1fr); gap: 6px; }
.cmds.c4 .cmd { min-height: 48px; padding: 5px 2px; min-width: 0; }
.cmds.c4 .cmd b { font-size: 15.5px; letter-spacing: .04em; }
.cmds.c4 .cmd small { font-size: 10.5px; line-height: 1.25; text-align: center; word-break: keep-all; }
""")
s.save()
print('s4 ok')
