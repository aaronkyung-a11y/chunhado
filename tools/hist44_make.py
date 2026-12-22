#!/usr/bin/env python3
"""v0.44(100) 역사의 갈림길 — 받은 그림(art/raw44/<이름>.png)을 화면에 놓을 그림으로: python3 tools/hist44_make.py
   종이의 누른 기를 빼고(네 귀퉁이의 빛깔을 흰색으로) · 가장자리를 흰색으로 흐리고(화면에서 곱하기로 종이에 스민다) · 1200×800 WebP → hist/<이름>-<지문>.webp 와 차림표 build/v044/histart.js"""
import os, glob, hashlib, json, sys
import numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, Q = 1200, 800, 80
os.makedirs(os.path.join(R, 'hist'), exist_ok=True)
for p in glob.glob(os.path.join(R, 'hist', '*.webp')): os.remove(p)
y, x = np.mgrid[0:H, 0:W].astype(np.float32); dx = np.minimum(x, W - 1 - x) / (W * 0.055); dy = np.minimum(y, H - 1 - y) / (H * 0.075); M = np.clip(np.minimum(dx, dy), 0, 1); M = M * M * (3 - 2 * M); M = cv2.GaussianBlur(M, (0, 0), 9)[..., None]
out = {}
for k in [o['k'] for o in json.load(open(os.path.join(R, 'art', 'hist44', 'prompts.json'), encoding='utf-8'))]:
    p = os.path.join(R, 'art', 'raw44', k + '.png')
    if not os.path.exists(p): print('없음', k); continue
    im = cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); s = 60
    c = np.concatenate([im[:s, :s].reshape(-1, 3), im[:s, -s:].reshape(-1, 3), im[-s:, :s].reshape(-1, 3), im[-s:, -s:].reshape(-1, 3)]); paper = np.percentile(c, 70, axis=0); paper = np.maximum(paper, 200)
    im = np.clip(im / paper * 255, 0, 255); im = 255 - (255 - im) * M
    ok, b = cv2.imencode('.webp', im.astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, Q]); b = b.tobytes(); n = '%s-%s.webp' % (k, hashlib.sha256(b).hexdigest()[:8])
    open(os.path.join(R, 'hist', n), 'wb').write(b); out[k] = n; print(n, len(b), [int(v) for v in paper])
open(os.path.join(R, 'build', 'v044', 'histart.js'), 'w', encoding='utf-8').write('/* 만들어진 것 — tools/hist44_make.py */\nvar HIST_ART={"dir":"hist/","f":' + json.dumps(out, separators=(',', ':')) + '};\n')
print(len(out), '장', sum(os.path.getsize(p) for p in glob.glob(os.path.join(R, 'hist', '*.webp'))))
