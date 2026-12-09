# -*- coding: utf-8 -*-
"""v0.36 더한 것: 무장 선택 표의 오른쪽 열도 눌러 줄 세울 수 있다(opts.rtKey) — 소환 창의 '걸리는 날'(38)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
u.rep("""    if (sortK) L.sort(function (a, b) { return (b[sortK] - a[sortK]) * -sortDir; }); else L.sort(function (a, b) { return opts.key(b) - opts.key(a); });
    return L;""",
"""    if (sortK === '_rt') L.sort(function (a, b) { return (opts.rtKey(a) - opts.rtKey(b)) * -sortDir || opts.key(b) - opts.key(a); });      // v0.36(38): 오른쪽 열(걸리는 날) — 처음 누르면 작은 것부터
    else if (sortK) L.sort(function (a, b) { return (b[sortK] - a[sortK]) * -sortDir; }); else L.sort(function (a, b) { return opts.key(b) - opts.key(a); });
    return L;""")
u.rep("""      h += '<span class="c-x">' + (opts.rtHead || '특기') + '</span></div>';""",
"""      h += opts.rtKey ? '<button type="button" class="c-x c-xs' + (sortK === '_rt' ? ' on' : '') + '" data-a="sort" data-v="_rt">' + (opts.rtHead || '') + (sortK === '_rt' ? (sortDir < 0 ? '▴' : '▾') : '') + '</button></div>' : '<span class="c-x">' + (opts.rtHead || '특기') + '</span></div>';""")
u.rep("""ok: '소환', rtHead: '있는 곳',""", """ok: '소환', rtHead: '곳 · 날', rtKey: function (o) { return travelTurns(G.bases[o.loc], b); },""")
u.save()

s = F('src/style.css')
s.rep(""".th-row button.hi, .th-row button.on { color: var(--seal) !important; }""",
""".th-row button.hi, .th-row button.on { color: var(--seal) !important; }
.th-row button.c-xs { text-align: right; font-size: 12px; white-space: nowrap; overflow: hidden; }      /* v0.36(38): 누르는 오른쪽 열 제목 */""")
s.save()
print('s3 ok')
