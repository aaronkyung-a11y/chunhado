#!/usr/bin/env python3
"""v0.45 그림 묶음 n37 에 교주의 여섯 사람(사섭 · 사일 · 사유 · 사무 · 사휘 · 오거)을 더한다 — 만드는 법은 tools/make_pack39.py 와 같다(자르기 make_pack24).
   usage: python3 tools/make_pack45.py      → build/v045/assets_n37.js(build/v045/apply.sh 가 src/ 로 옮긴다)"""
import sys, os, io, re, json, shutil, subprocess
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); TMP = os.path.join(ROOT, 'art', 'raw45', 'pack'); RAW = os.path.join(TMP, 'raw'); OUT = os.path.join(TMP, 'out'); KS = ['shixie', 'shiyil', 'shiwei', 'shiwu', 'shihui', 'wuju']
if os.path.isdir(TMP): shutil.rmtree(TMP)
os.makedirs(RAW); os.makedirs(OUT)
for k in KS: shutil.copy(os.path.join(ROOT, 'art/raw45/por', k + '.png'), os.path.join(RAW, k + '.png'))
faces = os.path.join(ROOT, 'art', 'navy45', 'faces.tsv')      # 얼굴 상자: 이번에는 눈으로 재어 적었다(facebox.py 가 쓰는 모델을 받을 수 없었다)
tmpjs = os.path.join(ROOT, 'src', 'assets_n45tmp.js'); assert not os.path.exists(tmpjs)
prev = os.path.join(ROOT, 'build', 'assets.v023.js'); made = not os.path.exists(prev)      # 자르는 도구가 제목 그림을 베껴 오는 옛 파일 — 없으면 지금 것으로 잠깐 대신한다(결과에는 들어가지 않는다)
if made: shutil.copy(os.path.join(ROOT, 'build', 'assets.v043.js'), prev)
try:
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/make_pack24.py'), 'n45tmp', RAW, faces, OUT], capture_output=True, text=True, cwd=ROOT); assert r.returncode == 0, (r.stdout[-400:], r.stderr[-800:]); s = io.open(tmpjs, encoding='utf-8').read()
finally:
    if made: os.remove(prev)
    if os.path.exists(tmpjs): os.remove(tmpjs)
new = json.loads(re.match(r'^var PACK_n45tmp=(\{.*\});\s*$', s, re.S).group(1)); assert sorted(new['por']) == sorted(KS), list(new['por'])
o = json.loads(re.match(r'^var PACK_n37=(\{.*\});\s*$', io.open(os.path.join(ROOT, 'build', 'assets_n37.v044.js'), encoding='utf-8').read(), re.S).group(1)); n0 = len(o['por'])
for k in KS: assert k not in o['por']; o['por'][k] = new['por'][k]; o['scn'][k] = new['scn'][k]
p = os.path.join(ROOT, 'build', 'v045', 'assets_n37.js'); io.open(p, 'w', encoding='utf-8', newline='\n').write('var PACK_n37={"por":%s,\n"scn":%s};\n' % (json.dumps(o['por'], separators=(',', ':')), json.dumps(o['scn'], separators=(',', ':')))); print('n37(v0.45): 흉상 %d → %d' % (n0, len(o['por'])), os.path.getsize(p), '바이트')
