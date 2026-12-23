#!/usr/bin/env python3
"""v0.53 이주의 숨은 장면 — 받은 그림(art/raw53)을 화면에 놓을 그림으로: python3 tools/isle53_make.py
   is_* 1200×800(역사의 갈림길과 같은 손질 · 한 가지 빛깔만 남기고 나머지는 먹빛으로) → art/isle53/out/*.webp · 차림표 build/v053/histart.js"""
import os, glob, hashlib, json, re
import numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(R, 'art', 'isle53', 'out'); os.makedirs(OUT, exist_ok=True)
for p in glob.glob(os.path.join(OUT, '*.webp')): os.remove(p)
def mask(W, H):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); dx = np.minimum(x, W - 1 - x) / (W * 0.055); dy = np.minimum(y, H - 1 - y) / (H * 0.075); M = np.clip(np.minimum(dx, dy), 0, 1); M = M * M * (3 - 2 * M); return cv2.GaussianBlur(M, (0, 0), 9)[..., None]
A = json.loads(re.search(r'HIST_ART=(\{.*\});', open(os.path.join(R, 'build', 'v051', 'histart.js'), encoding='utf-8').read()).group(1)); tot = 0; W, H, Q = 1200, 800, 80
KEEP = {'is_land': (34, 88, 26), 'is_man': (172, 10, 90)}      # 남길 빛깔의 색상 범위(OpenCV 0~180)와 가장 낮은 채도
for k, (h0, h1, s0) in KEEP.items():
    im = cv2.resize(cv2.imread(os.path.join(R, 'art', 'raw53', k + '.png')), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); s = W // 20
    c = np.concatenate([im[:s, :s].reshape(-1, 3), im[:s, -s:].reshape(-1, 3), im[-s:, :s].reshape(-1, 3), im[-s:, -s:].reshape(-1, 3)]); paper = np.maximum(np.percentile(c, 70, axis=0), 200)
    im = np.clip(im / paper * 255, 0, 255); hsv = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2HSV); hh, ss = hsv[..., 0], hsv[..., 1]
    m = ((hh >= h0) & (hh <= h1) if h0 < h1 else (hh >= h0) | (hh <= h1)) & (ss >= s0); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.2)[..., None]
    g = im.mean(2, keepdims=True) * np.array([0.985, 0.995, 1.0], np.float32); im = im * m + (g * 0.86 + im * 0.14) * (1 - m)      # 나머지는 먹빛으로(조금은 남긴다)
    im = 255 - (255 - im) * mask(W, H); ok, b = cv2.imencode('.webp', np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, Q]); b = b.tobytes(); n = '%s-%s.webp' % (k, hashlib.sha256(b).hexdigest()[:8]); tot += len(b)
    open(os.path.join(OUT, n), 'wb').write(b); A['f'][k] = n; print(n, len(b), [int(v) for v in paper])
open(os.path.join(R, 'build', 'v053', 'histart.js'), 'w', encoding='utf-8').write('/* 만들어진 것 — tools/hist44_make.py · affair49_make.py · grand50_make.py · tribe51_make.py · isle53_make.py */\nvar HIST_ART=' + json.dumps(A, separators=(',', ':')) + ';\n'); print(tot)
