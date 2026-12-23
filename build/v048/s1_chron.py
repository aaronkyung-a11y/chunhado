# -*- coding: utf-8 -*-
"""v0.48(101 a) 천하의 기록: chron.js 를 들이고, 메뉴 · 기록 창 · 끝 화면에 잇는다"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT
HERE = os.path.dirname(os.path.abspath(__file__))
shutil.copy(os.path.join(HERE, 'chron.js'), os.path.join(ROOT, 'src', 'chron.js'))
d = F('src/data.js'); d.rep("GAME_VERSION = 'v0.47'", "GAME_VERSION = 'v0.48'"); d.save()
c = F('src/core.js')      # 적기 시작하는 달에 두 번 적던 것을 고친다(보기만 하는 자료라 규칙과는 상관없다)
c.rep("function chrMonth() { var R = chrOf(), s = chrOwn();", "function chrMonth() { var nw = !G.chr, R = chrOf(), s = chrOwn(); if (nw) return;"); c.save()
u = F('src/ui_panels.js')
u.rep("<button class=\"cmd\" type=\"button\" data-a=\"help\"><b>도움말</b></button>", "<button class=\"cmd\" type=\"button\" data-a=\"chr\"><b>천하의 기록</b><small>지도 · 연표</small></button><button class=\"cmd\" type=\"button\" data-a=\"help\"><b>도움말</b></button>")
u.rep("      gdm: function () {", "      chr: function () { showChron(); },                            // v0.48\n      gdm: function () {")
# 기록 창: 위에 단추 하나
u.rep("    render: function () { return dlgHead(title) + '<div class=\"dlg-b\"><div class=\"rows\">' + logRows(list) + '</div></div>'; },\n    on: { j:", "    render: function () { return dlgHead(title) + '<div class=\"dlg-b\"><button class=\"btn chr-go\" type=\"button\" data-a=\"chr\">천하의 기록 — 지도로 돌려 보기 · 연표</button><div class=\"rows\">' + logRows(list) + '</div></div>'; },\n    on: { chr: function () { showChron(); }, j:")
# 끝 화면
u.rep("'일째</div><button class=\"btn pri\" type=\"button\" data-a=\"t\">처음으로</button></div>';", "'일째</div><button class=\"btn\" type=\"button\" data-a=\"chr\">천하의 기록</button><button class=\"btn pri\" type=\"button\" data-a=\"t\">처음으로</button></div>';")
u.rep("    on: { t: function () { closeDialog(); cineHide(); UI.ending = null;", "    on: { chr: function () { showChron(function () { setTimeout(function () { if (G && G.over && !MODAL) showOverDialog(win); }, 0); }); }, t: function () { closeDialog(); cineHide(); UI.ending = null;")
u.save()
s = F('src/style.css'); s.s += """
/* v0.48 천하의 기록 */
.chr-m { position: relative; border: 1.5px solid var(--ink); background: #f1ecdf; } .chr-cv { display: block; width: 100%; height: auto; max-height: 58vh; object-fit: contain; }
.chr-d { position: absolute; left: 10px; top: 8px; font: 700 15px var(--font-display); color: var(--ink); text-shadow: 0 0 6px #f7f1e2, 0 0 3px #f7f1e2, 0 0 2px #f7f1e2; } .chr-d b { font: 900 34px/1 var(--font-display); }
.chr-c { display: flex; align-items: center; gap: 12px; margin: 10px 0 4px; } .chr-c .chr-p { width: 52px; flex: none; padding-left: 0; padding-right: 0; } .chr-s { flex: 1; min-width: 0; height: 34px; accent-color: var(--seal); }
.chr-l { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 13px; color: var(--ink-2); min-height: 20px; } .chr-l span { display: inline-flex; align-items: center; gap: 4px; } .chr-l i { width: 11px; height: 11px; border: 1px solid var(--ink); border-radius: 50%; } .chr-l .me { font-weight: 800; color: var(--ink); } .chr-l .more { color: var(--dim); }
.chr-e { display: grid; } .chr-e button { display: grid; grid-template-columns: 36px 12px 1fr; align-items: baseline; gap: 6px; padding: 9px 2px; text-align: left; font: 400 14px/1.4 var(--font-body); color: var(--ink); background: none; border: 0; border-bottom: 1px solid #1b1a181a; word-break: keep-all; } .chr-e em { font-style: normal; color: var(--dim); font-size: 12.5px; font-variant-numeric: tabular-nums; } .chr-e i { width: 10px; height: 10px; border: 1px solid var(--ink); border-radius: 50%; align-self: center; }
.sec small { font-weight: 400; color: var(--dim); font-size: 12px; margin-left: 6px; } .btn.chr-go { width: 100%; margin-bottom: 10px; } .chr-img { display: block; width: 100%; border: 1px solid #1b1a1855; }
"""; s.save()
print('v048 s1 ok')
