# -*- coding: utf-8 -*-
"""v0.35(37) 벽력거가 세 칸 밖에서 치게 되면서: 노병의 되쏘기는 제 사거리(두 칸) 안에서만, 그리고 큰 산 너머로는 못 한다.
   0.34 까지는 '멀리서 맞아도 노병은 되쏜다'였고 벽력거의 사거리가 두 칸이라 문제가 없었다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
c = F('src/core.js')
c.rep("function shotBlocked(u, c, r) { return u.type === 'bow' && losBlocked(u.c, u.r, c, r); }",
      "function shotBlocked(u, c, r) { return u.type === 'bow' && losBlocked(u.c, u.r, c, r); }\nfunction bowBack(d, u) { return d.type === 'bow' && hdist(d.c, d.r, u.c, u.r) <= uRange(d) && !shotBlocked(d, u.c, u.r); }      // 맞은 노병 d 가 u 에게 되쏠 수 있는가")
c.rep("(!ranged || d.type === 'bow')) {", "(!ranged || bowBack(d, u))) {", 2)
c.rep("(ranged ? (bow ? 0.4 : 0)", "(ranged ? (bowBack(d, u) ? 0.4 : 0)", 2)
c.save()
print('s1b ok')
