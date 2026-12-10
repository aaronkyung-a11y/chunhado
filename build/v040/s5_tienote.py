# -*- coding: utf-8 -*-
"""v0.40 (71) 무장 카드의 인연 줄: 같은 사이는 한 번만 말한다.
   (12-11 04:32, 조운의 카드 그림과 함께) "두 명 이상과 결혼했을 때, 배우자 신헌영 배우자 여령기 이렇게 배우자라는 말이 여러번 나올 필요없다"
   0.31 ~ 0.39: '배우자 신헌영 211년 · 배우자 여령기 211년' — 사람마다 사이를 적었다.
   0.40:        '배우자 신헌영 211년 · 여령기 211년' — 배우자 · 의형제를 한 번씩만 적고 그 뒤에 사람들을 잇는다(배우자 먼저)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
u.rep("""  return '<p class="note tin">' + L.map(function (t) { return '<b>' + (t.k === 'wed' ? '배우자' : '의형제') + '</b> ' + (t.o ? t.o.n : '?') + (t.o && t.o.st === 'dead' ? '(고인)' : '') + ' <small>' + t.y + '년</small>'; }).join(' · ') + '</p>';""",
      """  function one(t) { return (t.o ? t.o.n : '?') + (t.o && t.o.st === 'dead' ? '(고인)' : '') + ' <small>' + t.y + '년</small>'; }
  return '<p class="note tin">' + [['wed', '배우자'], ['sworn', '의형제']].map(function (g) {      // v0.40(71): 같은 사이는 한 번만 말한다 — '배우자 A · B · 의형제 C · D'
    var S = L.filter(function (t) { return (t.k === 'wed') === (g[0] === 'wed'); });
    return S.length ? '<b>' + g[1] + '</b> ' + S.map(one).join(' · ') : '';
  }).filter(function (x) { return x; }).join(' · ') + '</p>';""")
u.save()
print('s5 ok')
