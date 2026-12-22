# -*- coding: utf-8 -*-
"""v0.45(95 · 103) 지도: 남쪽 66줄 · 호수 · 물목이 든 mapdata.js · map3d.js(tools/map45.py · bake45.py 가 만든 것)와 배 · 나루의 그림, 교주 여섯 사람의 초상 묶음을 놓는다"""
import sys, os, shutil, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT, REAL
V = os.path.join(REAL, 'build', 'v045')
for n in ('mapdata.js', 'map3d.js', 'assets_n37.js'): shutil.copy(os.path.join(V, n), os.path.join(ROOT, 'src', n))
c = F('src/soldiers.js'); S = json.load(open(os.path.join(V, 'ships.json'))); i = c.s.rindex('}'); assert '"ship1"' not in c.s
c.s = c.s[:i] + ',' + ','.join('"%s":%s' % (k, json.dumps(v, separators=(',', ':'))) for k, v in S.items()) + c.s[i:]; c.save()
c = F('src/sprites.js'); i = c.s.rindex('}'); assert '"dock"' not in c.s
c.s = c.s[:i] + ',"dock":' + json.dumps(json.load(open(os.path.join(V, 'dock.json'))), separators=(',', ':')) + c.s[i:]; c.save()
print('s1 ok')
