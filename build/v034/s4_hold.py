# -*- coding: utf-8 -*-
"""v0.34 (18) 연구를 마쳤다는 장면은 누를 때까지 멈춰 있는다 · (19) 'OO군 멸망' 화면도 저절로 넘기지 않는다(남의 일이어도)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

c = F('src/core.js')
c.rep("if (f === G.player && !G.aiOnly) ev({ t: 'news', f: f, c: b ? b.c : 0, r: b ? b.r : 0, text: '<b>' + t.n + ' 연구를 마쳤습니다</b>",
      "if (f === G.player && !G.aiOnly) ev({ t: 'news', hold: 1, f: f, c: b ? b.c : 0, r: b ? b.r : 0, text: '<b>' + t.n + ' 연구를 마쳤습니다</b>")      # hold(v0.34): 누를 때까지 멈춰 있는 소식
c.save()

u = F('src/ui_panels.js')
u.rep("function playNudge() {",
      """/* v0.34(18): 누를 때까지 멈춰 있는 장면 — 시간이 지나도 넘어가지 않는다([건너뛰기]는 그대로 넘긴다).
   뜬 직후 0.6초 동안의 누름은 받지 않는다(앞 장면을 넘기던 손가락이 이 장면까지 넘기지 않게) */
var PL_HINT = '화면을 누르면 다음 장면';
function pwaitTap(cb) {
  var P = UI.play; if (!P) return;
  if (P.skip) { cb(); return; }
  var t0 = performance.now(), pl = $('play'), hint = pl ? pl.querySelector('.pl-hint') : null;
  var f = pg(function () { P.wake = null; P.hold = false; if (pl) pl.classList.remove('hold'); if (hint) hint.textContent = PL_HINT; cb(); });
  P.hold = true; if (pl) pl.classList.add('hold'); if (hint) hint.textContent = '화면을 누르면 넘어갑니다';
  P.wake = function () { if (!P.skip && performance.now() - t0 < 600) return; f(); };
}
function playNudge() {""")
u.rep("      flashHex(e.c, e.r, '#b5332a'); sfx('drum');\n      requestDraw(); pwait(1900, cb);",
      "      flashHex(e.c, e.r, '#b5332a'); sfx('drum');\n      requestDraw(); if (e.hold) pwaitTap(cb); else pwait(1900, cb);      // v0.34(18): 연구를 마쳤다는 소식은 누를 때까지")
u.rep("    else showFallen(e, pg(cb), e.by === G.player ? 0 : 3400);              // v0.28: 멸망 화면 — 내 군단이 무너뜨렸으면 누를 때까지, 남의 일이면 잠깐",
      "    else showFallen(e, pg(cb), 0);                                         // v0.28: 멸망 화면 · v0.34(19): 남의 일이어도 누를 때까지 멈춰 있는다(전에는 3.4초 뒤에 저절로 넘어갔다)")
u.rep("  UI.play = null; clearTimeout(P.timer);\n  clearAnimFlags();", "  UI.play = null; clearTimeout(P.timer);\n  if (P.hold) { var plh = $('play'); plh.classList.remove('hold'); var hh = plh.querySelector('.pl-hint'); if (hh) hh.textContent = PL_HINT; }\n  clearAnimFlags();")
u.save()

s = F('src/style.css')
s.rep(".pl-hint { flex: 1; color: var(--dim); font-size: 12.5px; }",
      ".pl-hint { flex: 1; color: var(--dim); font-size: 12.5px; }\n#play.hold .pl-hint { color: var(--seal); font-weight: 800; animation: plhold 1.4s ease-in-out infinite; }      /* v0.34(18): 멈춰 있는 장면 */\n@keyframes plhold { 0%, 100% { opacity: 1; } 50% { opacity: .45; } }\n@media (prefers-reduced-motion: reduce) { #play.hold .pl-hint { animation: none; } }")
s.save()
print('s4 ok')
