# -*- coding: utf-8 -*-
"""v0.41(코드 리뷰 R5): '아래에 더 있다'는 둥근 화살표가 창의 내용 위에 떠서 단추와 글을 가리던 것(출진 창의 병량 단추 · 등용 창 · 무장 카드).
   굴러가는 몸통 '안'에 붙박이로 띄우던 것을 몸통 '바로 아래'의 얇은 띠(26px)로 옮긴다 — 자리를 따로 차지하므로 아무것도 덮지 않는다. 끝까지 내리면 띠는 사라진다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
u = F('src/ui_panels.js'); s = F('src/style.css')
u.rep("""   굴러가는 몸통(.dlg-b · .sh-body)의 맨 끝에 높이 0 인 붙박이(sticky) 토막을 넣는다 — 아래에 더 있을 때만 몸통의 아래 끝에 보인다. */""",
"""   v0.41: 굴러가는 몸통(.dlg-b · .sh-body)의 바로 아래(형제 자리)에 얇은 띠를 둔다 — 아래에 더 있을 때만 보이고, 제 자리를 차지하므로 내용을 덮지 않는다.
   (0.40 까지는 몸통 안에 붙박이로 떠 있어 단추와 글을 가렸다) */""")
u.rep("""  var h = body.querySelector(':scope > .morehint'); if (!h) return;
  h.classList.toggle('on',""", """  var h = moreOf(body); if (!h) return;
  h.classList.toggle('on',""")
u.rep("function moreSet(body) {", "function moreOf(body) { var n = body.nextElementSibling; return n && n.classList.contains('morehint') ? n : null; }\nfunction moreSet(body) {")
u.rep("    if (!body.querySelector(':scope > .morehint')) {", "    if (!moreOf(body)) {")
u.rep("      body.appendChild(h);\n    }\n    if (!body._more)", "      body.parentNode.insertBefore(h, body.nextSibling);\n    }\n    if (!body._more)")
u.rep("      h.firstChild.addEventListener('click',", "      h.addEventListener('click',")      # 띠 전체를 누를 수 있게
import re
i = s.s.index(".dlg-b { --mhx: 14px; --mhb: 12px; }"); j = s.s.index("@media (prefers-reduced-motion: reduce) { .morehint.on i { animation: none; } }")
s.s = s.s[:i] + """.morehint { display: none; position: relative; flex: none; height: 26px; align-items: center; justify-content: center; cursor: pointer; }
.morehint.on { display: flex; }
.morehint::before { content: ''; position: absolute; left: 0; right: 0; bottom: 100%; height: 16px; pointer-events: none; background: linear-gradient(to bottom, #f4efe300, #f4efe3); }
.morehint i { position: relative; width: 78px; height: 21px; border-radius: 11px; background: #1b1a18e0; font-size: 0; cursor: pointer; animation: mhbob 1.6s ease-in-out infinite; }
.morehint i::before, .morehint i::after { content: ''; position: absolute; left: 50%; width: 9px; height: 9px; margin-left: -6px; border: solid var(--paper); border-width: 0 2.6px 2.6px 0; transform: rotate(45deg); }
.morehint i::before { top: 1px; opacity: .55; }
.morehint i::after { top: 6px; }
@keyframes mhbob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(2px); } }
""" + s.s[j:]
i = s.s.index("/* ── v0.20 아래에 더 있다는 표시: 글 대신 큰 화살표 ── */"); j = s.s.index(".morehint::before { height: 66px; }") + len(".morehint::before { height: 66px; }")
s.s = s.s[:i] + s.s[j:].lstrip('\n')
s.rep('@keyframes mhbob { 0%, 100% { transform: translate(-50%, 0); } 50% { transform: translate(-50%, 6px); } }\n', '')
assert s.s.count('.morehint') == 9 and s.s.count('@keyframes mhbob') == 1, s.s.count('.morehint')
u.save(); s.save()
print('s3 ok')
