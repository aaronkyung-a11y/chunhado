# -*- coding: utf-8 -*-
"""v0.55.1: 5001 games 로고 그림 — python3 tools/logo551_make.py
   받은 그림(art/logo551/logo5001_src.png — 1672×941, 검은 바탕에 라임색 글자) → 투명 바탕의 art/logo551/logo5001.webp.
   글자의 생김새는 받은 그림의 화소 그대로다(가장자리의 매끄러운 정도를 투명도로 옮긴다). 색은 한 가지(#e7fb1d), 바탕의 옅은 얼룩은 버린다."""
import os, cv2, numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'logo551')
im = cv2.imread(os.path.join(D, 'logo5001_src.png'))[..., :3].astype(np.float32); g = im[..., 1]
a = np.clip((g - 26) / (244 - 26), 0, 1)                      # 검은 바탕의 얼룩은 0, 글자의 안쪽은 1
n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.02).astype(np.uint8), connectivity=8)
keep = np.zeros(n, bool); keep[1:] = st[1:, 4] > 200; a *= keep[lab]      # 글자에서 떨어진 점은 버린다
ys, xs = np.where(a > 0); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); out[..., :3] = (231, 251, 29); out[..., 3] = np.round(a[y0:y1, x0:x1] * 255)
f = os.path.join(D, 'logo5001.webp'); Image.fromarray(out, 'RGBA').save(f, lossless=True, quality=100, method=6, exact=True)
bg = np.zeros(im.shape); al = np.array(Image.open(f).convert('RGBA')).astype(float); bg[y0:y1, x0:x1] = (al[..., :3] * al[..., 3:] / 255)[..., ::-1]
d = np.abs(bg - im).max(2); print('%dx%d · %d바이트 · 받은 그림과의 차이 평균 %.1f 최대 %d(바탕의 얼룩 포함)' % (x1 - x0, y1 - y0, os.path.getsize(f), d.mean(), d.max()))
