# -*- coding: utf-8 -*-
"""v0.44(100) 역사의 갈림길 — 규칙: src/hist.js 를 더하고, 달이 바뀔 때 부른다"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT, REAL
shutil.copy(os.path.join(REAL, 'build', 'v044', 'hist.js'), os.path.join(ROOT, 'src', 'hist.js'))
c = F('src/core.js')
c.rep("  if (newMonth) lifeTick();                                              // v0.23: 수명\n", "  if (newMonth) lifeTick();                                              // v0.23: 수명\n  if (newMonth && typeof histMonth === 'function') histMonth();          // v0.44(100): 역사의 갈림길(src/hist.js)\n")
# 연합의 맹주: 사람이 맹주여도 그대로 둔다(떠났을 때만 바꾼다)
c.rep("    if (L.length && L.indexOf(C.lead) < 0) { C.lead = L[0]; }\n", "    if (L.length && coalMems(C).indexOf(C.lead) < 0) C.lead = L[0];\n")
c.save()
print('s1 ok')
