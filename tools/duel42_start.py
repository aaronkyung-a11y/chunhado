#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.42 일기토 · 설전의 움직임: 바탕이 한 빛깔인 그림(art/raw42/key/*.png)을 넓은 16:9 판에 작게 옮겨 놓는다 — 무기를 휘둘러도 화면 밖으로 잘리지 않게 자리를 비워 둔다.
   usage: tools/duel42_start.py [이름 …]   → art/raw42/start/<이름>.png (2560 × 1440)"""
import sys, os
import numpy as np
from PIL import Image
W, H = 2560, 1440
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'raw42')
def mask(a, bg):                                         # 바탕과 다른 화소
    return (np.abs(a.astype(np.int16) - bg).max(axis=2) > 70)
def main(ns):
    for n in ns:
        im = Image.open(os.path.join(R, 'key', n + '_a.png')).convert('RGB'); a = np.asarray(im)
        bg = np.median(np.concatenate([a[:20].reshape(-1, 3), a[-20:].reshape(-1, 3), a[:, :20].reshape(-1, 3), a[:, -20:].reshape(-1, 3)]), axis=0)
        ys, xs = np.where(mask(a, bg)); y0, y1 = np.percentile(ys, 0.02), ys.max(); talk = n.startswith('t') or n == 'sage'
        # 키: 말 탄 사람은 말굽에서 투구 끝까지 0.54, 선 사람은 0.66
        k = (0.66 if talk else 0.54) * H / (y1 - y0); s = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        px = (xs.min() + xs.max()) / 2 * k; fx = 0.46 * W if not talk else 0.42 * W; fy = 0.88 * H if not talk else 0.9 * H
        o = Image.new('RGB', (W, H), tuple(int(v) for v in bg)); ox, oy = round(fx - px), round(fy - y1 * k)
        # 그림의 가장자리 띠(바탕의 얼룩)가 남지 않게, 바탕 화소는 새 바탕으로 바꾼다: 사람 둘레만 오려 얹는다
        m = Image.fromarray((mask(np.asarray(s), bg) * 255).astype('uint8')); from PIL import ImageFilter
        m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3)); o.paste(s, (ox, oy), m); o.save(os.path.join(R, 'start', n + '.png')); print(n, [int(v) for v in bg], round(k, 3), ox, oy)
if __name__ == '__main__': main(sys.argv[1:] or sorted(f[:-6] for f in os.listdir(os.path.join(R, 'key')) if f.endswith('_a.png')))
