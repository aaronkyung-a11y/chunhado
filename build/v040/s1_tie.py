# -*- coding: utf-8 -*-
"""v0.40 (63) 인연 맺기 창: 줄마다 적던 풀이를 뺀다.
   (12-11 04:08) "부부의 연을 맺거나 할 때, 부부가 됩니다. 아이가 잘 태어납니다 뭐 이런 말이 써 있는데 그건 필요없을 듯?"
   0.31 ~ 0.39: 고를 사람의 줄마다 '부부가 됩니다 — 아이가 잘 태어나고 두 사람을 닮습니다' / '의형제를 맺습니다'.
   0.40:        뺀다 — 딱지('혼인' · '의형제')가 이미 무엇을 맺는지 말한다. 그 자리에는 다른 창의 줄처럼 능력 다섯 가지가 적힌다.
                의형제를 맺을 때 함께 형제가 되는 사람이 있으면 그것만 적는다('관우 · 장비도 한 형제가 됩니다' — 줄을 고르는 데 쓰이는 말이라 남긴다).
                부부의 아이가 어떻게 태어나는지는 도움말에 그대로 있다."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
u.rep("""  return g.length ? ' — ' + g.map(function (x) { return x.n; }).join(' · ') + '도 한 형제가 됩니다' : '';""",
      """  return g.length ? g.map(function (x) { return x.n; }).join(' · ') + '도 한 형제가 됩니다' : '';""")
u.rep("""badge: x.kind === 'wed' ? '혼인' : '의형제', ds: x.kind === 'wed' ? '부부가 됩니다' + (G.life === 1 ? ' — 아이가 잘 태어나고 두 사람을 닮습니다' : '') : '의형제를 맺습니다' + tieAlso(o, x.o), rt:""",
      """badge: x.kind === 'wed' ? '혼인' : '의형제', ds: (x.kind === 'sworn' && tieAlso(o, x.o)) || undefined, rt:""")      # v0.40(63): 풀이를 뺐다 — 없으면 능력 다섯 가지(offRow 의 기본)
u.save()
print('s1 ok')
