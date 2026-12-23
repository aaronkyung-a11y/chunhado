#!/usr/bin/env python3
"""v0.49(101 c) 무장 사이의 일 — 받은 그림(art/raw49/<이름>.png)을 화면에 놓을 그림으로: python3 tools/affair49_make.py
   hist44_make.py 와 같은 손질(종이의 누른 기를 빼고 가장자리를 흐린다) → art/affair49/out/*.webp · 차림표 build/v049/histart.js(역사의 갈림길 것에 더한다)"""
import os, glob, hashlib, json, re
import numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, Q = 1200, 800, 80
OUT = os.path.join(R, 'art', 'affair49', 'out'); os.makedirs(OUT, exist_ok=True)
for p in glob.glob(os.path.join(OUT, '*.webp')): os.remove(p)
y, x = np.mgrid[0:H, 0:W].astype(np.float32); dx = np.minimum(x, W - 1 - x) / (W * 0.055); dy = np.minimum(y, H - 1 - y) / (H * 0.075); M = np.clip(np.minimum(dx, dy), 0, 1); M = M * M * (3 - 2 * M); M = cv2.GaussianBlur(M, (0, 0), 9)[..., None]
A = json.loads(re.search(r'HIST_ART=(\{.*\});', open(os.path.join(R, 'build', 'v044', 'histart.js'), encoding='utf-8').read()).group(1))
for k in json.load(open(os.path.join(R, 'art', 'affair49', 'prompts.json'), encoding='utf-8'))['keys']:
    im = cv2.resize(cv2.imread(os.path.join(R, 'art', 'raw49', k + '.png')), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); s = 60
    c = np.concatenate([im[:s, :s].reshape(-1, 3), im[:s, -s:].reshape(-1, 3), im[-s:, :s].reshape(-1, 3), im[-s:, -s:].reshape(-1, 3)]); paper = np.maximum(np.percentile(c, 70, axis=0), 200)
    im = np.clip(im / paper * 255, 0, 255); im = 255 - (255 - im) * M
    ok, b = cv2.imencode('.webp', im.astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, Q]); b = b.tobytes(); n = '%s-%s.webp' % (k, hashlib.sha256(b).hexdigest()[:8])
    open(os.path.join(OUT, n), 'wb').write(b); A['f'][k] = n; print(n, len(b), [int(v) for v in paper])
open(os.path.join(R, 'build', 'v049', 'histart.js'), 'w', encoding='utf-8').write('/* 만들어진 것 — tools/hist44_make.py · affair49_make.py */\nvar HIST_ART=' + json.dumps(A, separators=(',', ':')) + ';\n')
