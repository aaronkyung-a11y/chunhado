# -*- coding: utf-8 -*-
"""v0.53 새 땅: 형주와 익주 사이 · 양주 남쪽의 빈자리에 도시 여섯(부릉 · 장가 · 울림 · 여릉 · 건안 · 동야). (12-23 20:45) "가운데가 넘 텅비었어" (20:46) "여기도"
   지도(mapdata.js · map3d.js · terrain.jpg)는 tools/map53.py · bake53.py 가 만든 것. 거점은 맨 뒤에 붙으므로 옛 저장이 이어진다(baseGrow)"""
import sys, os, json, re, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT, REAL
V = os.path.dirname(os.path.abspath(__file__))
for n in ('mapdata.js', 'map3d.js', 'assets_n37.js', 'histart.js'): shutil.copy(os.path.join(V, n), os.path.join(ROOT, 'src', n))
NEW = ['부릉', '장가', '울림', '여릉', '건안', '동야']
# ---- 시대마다의 주인과 그곳을 맡는 사람(빈 성이 없게) ----
# 근거: 비시는 유비 때 장가태수, 마충은 225년부터 장가태수, 손분은 예장태수(아우 손보가 여릉태수), 여대는 여릉태수, 하제는 건안 · 동야를 평정, 장흠은 회계 서부도위, 전종은 동안태수, 육개 · 설종은 교주의 태수. 나머지는 사람이 많은 성에서
OWN = {'184': {'부릉': '유언'}, '190': {'부릉': '유언', '울림': '사섭', '동야': '왕랑'}, '194': {'부릉': '유장', '울림': '사섭', '동야': '왕랑'},
       '200': {'부릉': '유장', '울림': '사섭', '여릉': '손책', '동야': '손책'}, '207': {'부릉': '유장', '울림': '사섭', '여릉': '손권', '건안': '손권', '동야': '손권'}}
for y in ('219', '221', '227', '234'): OWN[y] = {'부릉': '유비' if y < '227' else '유선', '장가': '유비' if y < '227' else '유선', '울림': '손권', '여릉': '손권', '건안': '손권', '동야': '손권'}
MOVE = {'184': {'오란': '부릉'}, '190': {'오란': '부릉', '사일': '울림', '동습': '동야'}, '194': {'오란': '부릉', '사일': '울림', '동습': '동야'}, '200': {'오란': '부릉', '사일': '울림', '손분': '여릉', '장흠': '동야'},
        '207': {'오란': '부릉', '사무': '울림', '손분': '여릉', '하제': '건안', '장흠': '동야'}, '219': {'방희': '부릉', '비시': '장가', '사휘': '울림', '여대': '여릉', '하제': '건안', '낙통': '동야'},
        '221': {'방희': '부릉', '비시': '장가', '사휘': '울림', '유찬': '여릉', '하제': '건안', '낙통': '동야'}, '227': {'방희': '부릉', '마충': '장가', '육개': '울림', '유찬': '여릉', '하제': '건안', '낙통': '동야'},
        '234': {'왕도': '부릉', '장억': '장가', '설종': '울림', '제갈각': '여릉', '정봉': '건안', '전종': '동야'}}
c = F('src/roster.js')
c.rep('"교지","남해","창오"];', '"교지","남해","창오",' + ','.join('"%s"' % n for n in NEW) + '];')
RC = json.loads(re.search(r'var RCITY=(\[.*?\]);', c.s).group(1)); assert len(RC) == 52
ORD = re.findall(r'(?m)^\{"n":"([^"]+)"', c.s); ORD = ORD[:514]; assert ORD[-1] == '오거', ORD[-1]
L = c.s.split('\n'); i0 = [i for i, l in enumerate(L) if l.startswith('var SCENS=[')][0]; n = 0
for i in range(i0 + 1, len(L)):
    m = re.match(r'^\{"id":"(\d+)"', L[i])
    if not m: continue
    sid = m.group(1); fl, pll = L[i + 1], L[i + 3]; assert fl.startswith('"factions":') and pll.startswith('"pl":[['), sid
    fs = json.loads(fl[len('"factions":'):].rstrip(',')); fi = {f['n']: k for k, f in enumerate(fs)}
    for city, who in OWN[sid].items(): fs[fi[who]]['cities'].append(city)
    L[i + 1] = '"factions":' + json.dumps(fs, ensure_ascii=False, separators=(',', ':')) + ','
    end = ']},' if pll.endswith(']},') else ']}];'; assert pll.endswith(end), sid
    P = json.loads(pll[len('"pl":'):-len(end)] + ']'); assert len(P) == 514, len(P)
    for nm, city in MOVE[sid].items(): q = P[ORD.index(nm)]; assert q[0] == fi[OWN[sid][city]], (sid, nm, q); q[1] = RC.index(city)
    assert sorted(MOVE[sid].values()) == sorted(OWN[sid]), sid
    L[i + 3] = '"pl":' + json.dumps(P, ensure_ascii=False, separators=(',', ':'))[:-1] + end; n += 1
assert n == 9, n
c.s = '\n'.join(L); c.save()
d = F('src/data.js')
d.rep("GAME_VERSION = 'v0.52'", "GAME_VERSION = 'v0.53'")
d.rep("'교지': '계양' };", "'교지': '계양',\n  '부릉': '강주', '장가': '건녕', '울림': '창오', '여릉': '시상', '건안': '회계', '동야': '회계' };")
d.rep("var ZHOU_OF = { ", "var ZHOU_OF = { '부릉': 'yi', '장가': 'nan', '울림': 'jiao', '여릉': 'yang', '건안': 'yang', '동야': 'yang', ")
d.save()
k = F('src/core.js')
k.rep("nb = ni >= 0 && ni < n0 ? g.bases[ni] : null;", "nb = ni >= 0 && ni < i ? g.bases[ni] : null;      // v0.53: 앞서 덧붙인 성(창오)도 본다")
k.rep("ai: {}, grown: 1 };\n    var pl = MAPDATA.plots[mb.n] || [];\n", "ai: {}, grown: 1 };\n    var pl = MAPDATA.plots[mb.n] || [];\n    if (g.works && g.works.length) g.works = g.works.filter(function (w) { return !(w.c === mb.c && w.r === mb.r) && !pl.some(function (q) { return q[0] === w.c && q[1] === w.r; }); });      // v0.53: 새 성과 부지에 서 있던 진 · 망루\n")
k.rep("""  if (grownB) for (var gbi = G.bases.length - grownB; gbi < G.bases.length; gbi++) {
    var gnb = G.bases[gbi]; delete gnb.grown;
    logMsg('지도에 새 성이 더해졌습니다' + (gnb.n === '홍농' ? '(v0.20)' : '(v0.45)') + ' — ' +""", """  if (grownB) for (var gbi = G.bases.length - grownB; gbi < G.bases.length; gbi++) {
    var gnb = G.bases[gbi]; delete gnb.grown;
    logMsg('지도에 새 성이 더해졌습니다 — ' +""")
k.save()
t = F('src/tribes.js')
t.rep("at: ['운남', '건녕', '교지']", "at: ['운남', '건녕', '교지', '장가']"); t.rep("at: ['회계', '오', '시상']", "at: ['회계', '오', '시상', '건안', '여릉']")
t.save()
print('v053 s1 ok')
