#!/usr/bin/env python3
"""v0.51(102 b) 이민족 — 받은 그림(art/raw51)을 화면에 놓을 그림으로: python3 tools/tribe51_make.py
   tr_(nan · qiang · huan · yue) 560×560(카드) · 나머지 1200×800(역사의 갈림길과 같은 손질) → art/tribe51/out/*.webp · 차림표 build/v051/histart.js"""
import os, glob, hashlib, json, re
import numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(R, 'art', 'tribe51', 'out'); os.makedirs(OUT, exist_ok=True)
for p in glob.glob(os.path.join(OUT, '*.webp')): os.remove(p)
def mask(W, H):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); dx = np.minimum(x, W - 1 - x) / (W * 0.055); dy = np.minimum(y, H - 1 - y) / (H * 0.075); M = np.clip(np.minimum(dx, dy), 0, 1); M = M * M * (3 - 2 * M); return cv2.GaussianBlur(M, (0, 0), 9)[..., None]
A = json.loads(re.search(r'HIST_ART=(\{.*\});', open(os.path.join(R, 'build', 'v050', 'histart.js'), encoding='utf-8').read()).group(1)); tot = 0
for k in json.load(open(os.path.join(R, 'art', 'tribe51', 'prompts.json'), encoding='utf-8'))['keys']:
    gp = k in ("tr_nan", "tr_qiang", "tr_huan", "tr_yue"); W, H, Q = (560, 560, 78) if gp else (1200, 800, 80)
    im = cv2.resize(cv2.imread(os.path.join(R, 'art', 'raw51', k + '.png')), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); s = max(20, W // 20)
    c = np.concatenate([im[:s, :s].reshape(-1, 3), im[:s, -s:].reshape(-1, 3), im[-s:, :s].reshape(-1, 3), im[-s:, -s:].reshape(-1, 3)]); paper = np.maximum(np.percentile(c, 70, axis=0), 200)
    im = np.clip(im / paper * 255, 0, 255)
    if gp: im = im * (np.array([225, 238, 245], np.float32) / 255)                          # 카드의 종이빛(곱하기를 쓰지 않는다)
    else: im = 255 - (255 - im) * mask(W, H)
    ok, b = cv2.imencode('.webp', im.astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, Q]); b = b.tobytes(); n = '%s-%s.webp' % (k, hashlib.sha256(b).hexdigest()[:8]); tot += len(b)
    open(os.path.join(OUT, n), 'wb').write(b); A['f'][k] = n; print(n, len(b), [int(v) for v in paper])
open(os.path.join(R, 'build', 'v051', 'histart.js'), 'w', encoding='utf-8').write('/* 만들어진 것 — tools/hist44_make.py · affair49_make.py · grand50_make.py · tribe51_make.py */\nvar HIST_ART=' + json.dumps(A, separators=(',', ':')) + ';\n'); print(tot)
