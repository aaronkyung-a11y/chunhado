# -*- coding: utf-8 -*-
"""v0.47(99) 첫걸음: guide.js 를 들이고, STATUS 창 · 새 판의 창 · 메뉴 · 화면의 고리에 잇는다"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT
HERE = os.path.dirname(os.path.abspath(__file__))
shutil.copy(os.path.join(HERE, 'guide.js'), os.path.join(ROOT, 'src', 'guide.js'))
d = F('src/data.js'); d.rep("GAME_VERSION = 'v0.46'", "GAME_VERSION = 'v0.47'"); d.save()
i = F('src/index.html'); i.rep('  <div id="endq" role="status"></div>', '  <div id="endq" role="status"></div>\n  <div id="coach" aria-hidden="true"><b></b></div>'); i.save()
u = F('src/ui_panels.js')
u.rep("hist: UI.histPick !== false, diff:", "hist: UI.histPick !== false, guide: UI.guidePick !== undefined ? UI.guidePick : (!lsGet('chunhado_first') && !hasSave()), diff:")      # 처음 하는 기기에서만 켜 둔다
u.rep("      corpsnew: function () { showCorpsNew(); },\n      peace: function () { showPeaceInfo(); }\n    },\n    render: function () {\n      if (!G) return '';", "      corpsnew: function () { showCorpsNew(); }, gdgo: function () { guideGo(); }, gdx: function () { guideStop(); },      // v0.47\n      peace: function () { showPeaceInfo(); }\n    },\n    render: function () {\n      if (!G) return '';")
u.rep("      h += '<div class=\"sh-body\"><div class=\"hm-advp' + (A ? '' : ' none') + '\">'", "      var gdH = guideCard();                                         // v0.47: 첫걸음을 떼는 동안에는 군사의 조언 자리에 지금 할 걸음이 선다\n      h += '<div class=\"sh-body\">' + gdH + '<div class=\"hm-advp' + (A ? '' : ' none') + (gdH ? ' gdhide' : '') + '\">'")
u.rep("      hist: function () { st.hist = !st.hist; UI.histPick = st.hist; sfx('ui'); refreshDialog(); },", "      hist: function () { st.hist = !st.hist; UI.histPick = st.hist; sfx('ui'); refreshDialog(); },\n      guide: function () { st.guide = !st.guide; UI.guidePick = st.guide; sfx('ui'); refreshDialog(); },      // v0.47")
u.rep("if (!st.hist) G.histOff = 1; customAdd(", "if (!st.hist) G.histOff = 1; if (st.guide) guideStart(); customAdd(")
u.rep("'때와 사람이 맞으면 삼국지의 큰 사건이 찾아와 갈림길을 묻습니다' : '역사 속 사건이 일어나지 않습니다') + '</span></button>';      // v0.44(100)", "'때와 사람이 맞으면 삼국지의 큰 사건이 찾아와 갈림길을 묻습니다' : '역사 속 사건이 일어나지 않습니다') + '</span></button>';      // v0.44(100)\n      h += '<button type=\"button\" class=\"lifeb' + (st.guide ? ' on' : '') + '\" data-a=\"guide\" aria-pressed=\"' + (st.guide ? 'true' : 'false') + '\"><b>첫걸음 ' + (st.guide ? '켬' : '끔') + '</b><span>' + (st.guide ? '군사가 하나씩 시키고 누를 곳을 짚어 줍니다' : '안내 없이 시작합니다') + '</span></button>';      // v0.47(99)")
u.rep("data-a=\"help\"><b>도움말</b></button>", "data-a=\"help\"><b>도움말</b></button><button class=\"cmd\" type=\"button\" data-a=\"gdm\"><b>첫걸음 ' + (guideOf() ? '켜짐' : '꺼짐') + '</b><small>' + (guideOf() ? (G.guide.i + 1) + ' / ' + GUIDE.length : '처음 하는 분께') + '</small></button>")
u.rep("      vid: function () {", "      gdm: function () { if (guideOf()) { G.guide.off = 1; guideHide(); saveGame(); refreshDialog(); refreshSheet(); toast('첫걸음을 접었습니다'); return; } if (G.guide && G.guide.i < GUIDE.length) { delete G.guide.off; G.guide.c = {}; G.guide.t = G.turn; } else guideStart(); closeDialog(); clearSel(); HOME.open = true; showHome(); saveGame(); toast('첫걸음을 시작합니다'); },      // v0.47\n      vid: function () {")
u.save()
s = F('src/style.css'); s.s += """
/* v0.47 첫걸음 */
.gd { position: relative; margin: 2px 0 10px; padding: 10px 12px 12px; border: 1.5px solid var(--seal); background: #fbf6ea; }
.gd-h { display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--dim); } .gd-h b { font: 900 14px var(--font-display); color: var(--seal); } .gd-h i { font-style: normal; font-variant-numeric: tabular-nums; }
.gd-p { flex: 1; height: 4px; background: #1b1a1818; } .gd-p i { display: block; height: 100%; background: var(--seal); }
.gd-h button { padding: 6px 8px; margin: -6px 0; font: 600 12px var(--font-body); color: var(--dim); background: none; border: 0; text-decoration: underline; }
.gd-t { margin-top: 6px; font: 900 19px/1.3 var(--font-display); } .gd p { margin: 4px 0 10px; font-size: 13.5px; line-height: 1.5; color: var(--ink-2); word-break: keep-all; } .gd .gd-go { width: 100%; }
.hm-advp.gdhide { display: none; }
#coach { position: absolute; z-index: 45; pointer-events: none; display: none; border: 3px solid var(--seal); border-radius: 6px; box-shadow: 0 0 0 3px #f4efe3cc, 0 0 18px #b5332a88; animation: coach 1.1s ease-in-out infinite alternate; }
#coach.on { display: block; } #coach.map { border-radius: 50%; }
#coach b { position: absolute; bottom: calc(100% + 9px); transform: translateX(-50%); padding: 5px 10px; font: 700 13px var(--font-body); color: #f4efe3; background: #b5332a; white-space: nowrap; border-radius: 3px; } #coach b::after { content: ''; position: absolute; left: 50%; top: 100%; margin-left: -6px; border: 6px solid transparent; border-top-color: #b5332a; }
#coach b.dn { bottom: auto; top: calc(100% + 9px); } #coach b.dn::after { top: auto; bottom: 100%; border-top-color: transparent; border-bottom-color: #b5332a; }
@keyframes coach { from { opacity: .72; } to { opacity: 1; box-shadow: 0 0 0 6px #f4efe399, 0 0 26px #b5332abb; } }
@media (prefers-reduced-motion: reduce) { #coach { animation: none; } }
"""; s.save()
print('v047 s1 ok')
