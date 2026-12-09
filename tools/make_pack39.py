#!/usr/bin/env python3
"""v0.39 그림 묶음 n37 을 다시 묶는다 — 0.37 의 묶음(art/pack37/assets_n37.js)에 다시 그린 관은병(art/fix39/raw/guanyinping_a.png → 열쇠 guanyinping)을 더한다.
   0.37 의 묶음은 그대로 두고(그 판을 다시 만들 수 있게) art/pack39/assets_n37.js 에 쓴다 — build/v039/apply.sh 가 src/ 로 옮긴다.
   자르는 법은 다른 초상과 같다(tools/make_pack24.py · 얼굴 상자는 tools/facebox.py). 그 도구는 src/assets_<이름>.js 에 쓰므로 임시 이름(n39tmp)으로 돌리고 곧바로 치운다.
   usage: python3 tools/make_pack39.py            (다시 돌려도 같은 파일이 나온다)"""
import sys, os, io, re, json, shutil, subprocess
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TMP = os.path.join(ROOT, 'art', 'pack39'); RAW = os.path.join(TMP, 'raw'); OUT = os.path.join(TMP, 'out')
if os.path.isdir(TMP): shutil.rmtree(TMP)
os.makedirs(RAW); os.makedirs(OUT)
shutil.copy(os.path.join(ROOT, 'art/fix39/raw/guanyinping_a.png'), os.path.join(RAW, 'guanyinping.png'))
faces = os.path.join(TMP, 'faces.tsv')
r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/facebox.py'), RAW, faces], capture_output=True, text=True, cwd=ROOT); assert r.returncode == 0, r.stderr[-600:]
tmpjs = os.path.join(ROOT, 'src', 'assets_n39tmp.js'); assert not os.path.exists(tmpjs)
try:
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/make_pack24.py'), 'n39tmp', RAW, faces, OUT], capture_output=True, text=True, cwd=ROOT); assert r.returncode == 0, (r.stdout[-400:], r.stderr[-800:])
    s = io.open(tmpjs, encoding='utf-8').read()
finally:
    if os.path.exists(tmpjs): os.remove(tmpjs)
m = re.match(r'^var PACK_n39tmp=(\{.*\});\s*$', s, re.S); new = json.loads(m.group(1))
assert list(new['por']) == ['guanyinping'] and list(new['scn']) == ['guanyinping'], (list(new['por']), list(new['scn']))
old = io.open(os.path.join(ROOT, 'art', 'pack37', 'assets_n37.js'), encoding='utf-8').read()
m = re.match(r'^var PACK_n37=(\{.*\});\s*$', old, re.S); o = json.loads(m.group(1))
assert len(o['por']) == 56 and len(o['scn']) == 33 and 'guanyinping' not in o['por']
o['por']['guanyinping'] = new['por']['guanyinping']; o['scn']['guanyinping'] = new['scn']['guanyinping']
p = os.path.join(TMP, 'assets_n37.js')
io.open(p, 'w', encoding='utf-8', newline='\n').write('var PACK_n37={"por":%s,\n"scn":%s};\n' % (json.dumps(o['por'], separators=(',', ':')), json.dumps(o['scn'], separators=(',', ':'))))
print('n37(v0.39): 흉상 %d · 장면 %d (관은병 흉상 %d바이트 · 장면 %d바이트) → %s %d바이트' % (len(o['por']), len(o['scn']), len(new['por']['guanyinping']), len(new['scn']['guanyinping']), p, os.path.getsize(p)))
