#!/usr/bin/env python3
"""v0.50(102 a) 큰 공사 · 하늘의 일 — 받은 그림(art/raw50)을 화면에 놓을 그림으로: python3 tools/grand50_make.py
   gp_* 640×640(카드에 놓는다) · sky_* 1200×800(역사의 갈림길과 같은 손질) → art/grand50/out/*.webp · 차림표 build/v050/histart.js"""
import os, glob, hashlib, json, re
import numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(R, 'art', 'grand50', 'out'); os.makedirs(OUT, exist_ok=True)
for p in glob.glob(os.path.join(OUT, '*.webp')): os.remove(p)
def mask(W, H):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); dx = np.minimum(x, W - 1 - x) / (W * 0.055); dy = np.minimum(y, H - 1 - y) / (H * 0.075); M = np.clip(np.minimum(dx, dy), 0, 1); M = M * M * (3 - 2 * M); return cv2.GaussianBlur(M, (0, 0), 9)[..., None]
A = json.loads(re.search(r'HIST_ART=(\{.*\});', open(os.path.join(R, 'build', 'v049', 'histart.js'), encoding='utf-8').read()).group(1)); tot = 0
for k in json.load(open(os.path.join(R, 'art', 'grand50', 'prompts.json'), encoding='utf-8'))['keys']:
    gp = k.startswith('gp_'); W, H, Q = (560, 560, 78) if gp else (1200, 800, 80)
    im = cv2.resize(cv2.imread(os.path.join(R, 'art', 'raw50', k + '.png')), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); s = max(20, W // 20)
    c = np.concatenate([im[:s, :s].reshape(-1, 3), im[:s, -s:].reshape(-1, 3), im[-s:, :s].reshape(-1, 3), im[-s:, -s:].reshape(-1, 3)]); paper = np.maximum(np.percentile(c, 70, axis=0), 200)
    im = np.clip(im / paper * 255, 0, 255)
    if gp: im = im * (np.array([225, 238, 245], np.float32) / 255)                          # 카드의 종이빛(곱하기를 쓰지 않는다)
    else: im = 255 - (255 - im) * mask(W, H)
    ok, b = cv2.imencode('.webp', im.astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, Q]); b = b.tobytes(); n = '%s-%s.webp' % (k, hashlib.sha256(b).hexdigest()[:8]); tot += len(b)
    open(os.path.join(OUT, n), 'wb').write(b); A['f'][k] = n; print(n, len(b), [int(v) for v in paper])
open(os.path.join(R, 'build', 'v050', 'histart.js'), 'w', encoding='utf-8').write('/* 만들어진 것 — tools/hist44_make.py · affair49_make.py · grand50_make.py */\nvar HIST_ART=' + json.dumps(A, separators=(',', ':')) + ';\n'); print(tot)
