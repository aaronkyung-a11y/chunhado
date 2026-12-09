#!/usr/bin/env python3
"""v0.37 그림 묶음 n37 — src/assets_n37.js (var PACK_n37={"por":{…},"scn":{…}};)
   ① 신무장의 초상 30장(art/por37/raw — n37m01 ~ 20 · n37f01 ~ 10)과 다시 그린 저수(art/fix37/raw/jushou_a.png → 열쇠 jushou: 묶음이 src/assets.js 뒤에 실려 옛 그림을 덮는다)
      — 자르는 법은 tools/make_pack24.py 그대로(얼굴 상자는 tools/facebox.py)
   ② 보물 25가지(art/item37/raw/<id>.png — 1:1) → 흉상 칸에 'it_<id>'(256² webp)
   ③ 맺는 자리의 장면 둘(art/fix37/raw/oath.png · wedding.png — 4:3) → 장면 칸에 'ev_oath' · 'ev_wedding'(720 × 540 webp)
   쓰는 곳은 art/pack37/assets_n37.js 다(build/v037/apply.sh 가 src/ 로 옮긴다 — 0.37 을 만들기 전에는 src/ 에 두지 않는다: tools/build.py 는 src/ 에 있는 묶음을 모두 싣는다).
   usage: python3 tools/make_pack37.py            (다시 돌려도 같은 파일이 나온다)"""
import sys, os, io, re, json, shutil, subprocess, base64
from PIL import Image
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TMP = os.path.join(ROOT, 'art', 'pack37'); RAW = os.path.join(TMP, 'raw'); OUT = os.path.join(TMP, 'out')
if os.path.isdir(TMP): shutil.rmtree(TMP)
os.makedirs(RAW); os.makedirs(OUT)
n = 0
for f in sorted(os.listdir(os.path.join(ROOT, 'art/por37/raw'))):
    if re.match(r'^n37[mf]\d\d\.png$', f): shutil.copy(os.path.join(ROOT, 'art/por37/raw', f), os.path.join(RAW, f)); n += 1
assert n == 30, n
shutil.copy(os.path.join(ROOT, 'art/fix37/raw/jushou_a.png'), os.path.join(RAW, 'jushou.png'))
faces = os.path.join(TMP, 'faces.tsv')
r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/facebox.py'), RAW, faces], capture_output=True, text=True, cwd=ROOT); assert r.returncode == 0, r.stderr[-600:]
env = dict(os.environ); focus = os.path.join(ROOT, 'art', 'por37_focus.tsv')
if os.path.exists(focus): env['FOCUS'] = focus                       # 손으로 고친 얼굴 상자(있으면)
r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/make_pack24.py'), 'n37', RAW, faces, OUT], capture_output=True, text=True, cwd=ROOT, env=env); assert r.returncode == 0, (r.stdout[-400:], r.stderr[-800:])
print(r.stdout.strip()[-400:])
p0 = os.path.join(ROOT, 'src', 'assets_n37.js'); s = io.open(p0, encoding='utf-8').read(); os.remove(p0)      # make_pack24 는 src/ 에 쓴다 — 곧바로 치운다
p = os.path.join(TMP, 'assets_n37.js')
m = re.match(r'^var PACK_n37=(\{.*\});\s*$', s, re.S); o = json.loads(m.group(1))
assert len(o['por']) == 31 and len(o['scn']) == 31, (len(o['por']), len(o['scn']))
def webp(im, q):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); return base64.b64encode(b.getvalue()).decode('ascii')
items = sorted(f[:-4] for f in os.listdir(os.path.join(ROOT, 'art/item37/raw')) if f.endswith('.png'))
assert len(items) == 25, items
isz = 0
for k in items:
    im = Image.open(os.path.join(ROOT, 'art/item37/raw', k + '.png')).convert('RGB'); w, h = im.size; d = min(w, h)
    im = im.crop(((w - d) // 2, (h - d) // 2, (w - d) // 2 + d, (h - d) // 2 + d)).resize((256, 256), Image.LANCZOS)
    o['por']['it_' + k] = webp(im, 80); isz += len(o['por']['it_' + k])
esz = 0
for k, f in (('ev_oath', 'oath.png'), ('ev_wedding', 'wedding.png')):
    im = Image.open(os.path.join(ROOT, 'art/fix37/raw', f)).convert('RGB'); w, h = im.size; tw = min(w, int(round(h * 4 / 3))); th = int(round(tw * 3 / 4))
    im = im.crop(((w - tw) // 2, (h - th) // 2, (w - tw) // 2 + tw, (h - th) // 2 + th)).resize((720, 540), Image.LANCZOS)
    o['scn'][k] = webp(im, 76); esz += len(o['scn'][k])
io.open(p, 'w', encoding='utf-8', newline='\n').write('var PACK_n37={"por":%s,\n"scn":%s};\n' % (json.dumps(o['por'], separators=(',', ':')), json.dumps(o['scn'], separators=(',', ':'))))
print('n37: 흉상 %d(초상 31 + 보물 %d — 보물 %d바이트) · 장면 %d(초상 31 + 맺는 자리 2 — %d바이트) → %s %d바이트' % (len(o['por']), len(items), isz, len(o['scn']), esz, p, os.path.getsize(p)))
