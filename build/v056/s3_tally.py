# -*- coding: utf-8 -*-
"""v0.56 방문 집계(12-26 21:27 "이 게임에 GoatCounter 집계를 넣어 줘"): 첫 화면 열림 · 게임 시작 · 한 판 완료 · 다시 온 기기 · 앱 설치."""
import os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, wr, REAL
wr('src/tally.js', io.open(os.path.join(REAL, 'build/v056/tally.js'), encoding='utf-8').read())
u = F('src/ui_panels.js')
u.rep("startGame(); else { showTitle(); BGM.want = 'title'; }", "startGame(); else { showTitle(); BGM.want = 'title'; }\n  TALLY('open');                                              // v0.56 방문 집계(src/tally.js)")
u.rep("function startGame(noWipe) {\n", "function startGame(noWipe) {\n  TALLY('go');\n")
u.rep("  UI.ending = G;\n  dropSave();\n", "  UI.ending = G; TALLY('done');\n  dropSave();\n")
# 이 게임에는 '출처' 화면이 없다 — 설정(메뉴)의 맨 아래에 적는다
u.rep("'개 · 이 기기에만 남습니다(다른 기기로는 공유 → 세이브 파일 보내기)</p></div>';",
      "'개 · 이 기기에만 남습니다(다른 기기로는 공유 → 세이브 파일 보내기)</p><details class=\"more tly\"><summary>방문 집계 — 무엇을 세는가</summary><p class=\"note\">앱 주소에서 열면 몇 명이 하는지 알려고 첫 화면 열림, 게임 시작, 한 판 완료, 다른 날 다시 온 기기, 앱 설치를 GoatCounter로 셉니다. 들어온 경로, 브라우저와 기기 종류, 나라, 언어, 화면 크기가 합계로 남습니다. 쿠키를 쓰지 않고, 이름과 연락처, 게임 기록은 보내지 않습니다.</p></details></div>';")
u.save()
