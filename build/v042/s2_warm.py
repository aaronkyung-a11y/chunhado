# -*- coding: utf-8 -*-
"""v0.42(92) 대결의 그림을 미리 받아 둔다 — 일기토를 걸 수 있는 적을 골랐을 때 · 일기토 · 설전을 받을지 묻는 창이 뜰 때. 도움말에 한 줄."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
u = F('src/ui_panels.js')
u.rep("chW = uLeader(u).war + ' : ' + uLeader(t.u).war;      // 일기토 신청(v0.13)\n", "chW = uLeader(u).war + ' : ' + uLeader(t.u).war;      // 일기토 신청(v0.13)\n    if (chOk && u.morale >= DUEL_K.ask) dfxWarm(uLeader(u), uLeader(t.u), 'duel');      // v0.42: 걸 수 있으면 두 사람의 그림을 미리 받아 둔다\n")
u.rep("la = uLeader(a), ld = uLeader(d), an = uName(a), dn = uName(d), K = DUEL_K;\n", "la = uLeader(a), ld = uLeader(d), an = uName(a), dn = uName(d), K = DUEL_K;\n  dfxWarm(la, ld, 'duel');\n")
u.rep("la = uTalker(a), ld = uTalker(d), an = uName(a), dn = uName(d), K = TALK_K;\n", "la = uTalker(a), ld = uTalker(d), an = uName(a), dn = uName(d), K = TALK_K;\n  dfxWarm(la, ld, 'talk');\n")
u.rep("AI끼리의 일기토와 내 군단의 일기토는 같은 규칙으로 저절로", "지켜보는 일기토는 [건너뛰기]로 결과만 볼 수 있습니다. AI끼리의 일기토와 내 군단의 일기토는 같은 규칙으로 저절로")
u.save()
print('s2 ok')
