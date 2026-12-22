#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.45 가까이 당겼을 때의 바탕 그림(4배 조각): 새로 구운 자리(남쪽 · 호수)만 업스케일한 그림으로 바꾸고, 손대지 않은 조각은 0.26 의 파일을 그대로 쓴다.
usage: map45_tiles.py <새 terrain.png(옆에 .w.npy)> <업스케일한 조각 폴더(t<i>_<j>.png)> <옛 tiles 폴더> <새 tiles 폴더> <tiles.json>"""
import sys, os, json, math, hashlib, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS = None
NEW, UP, OLD, OUT, META = sys.argv[1:6]; K = 4; TW, TH, M = 768, 870, 48; GM, Q = 32, 80; tw, th = 1536, 1305
base = np.asarray(Image.open(NEW).convert('RGB')); H, W, _ = base.shape; w = np.load(NEW + '.w.npy').astype(np.float32)
nj = int(math.ceil(H / TH)); HP = nj * TH; full = np.pad(base, ((0, HP - H), (0, 0), (0, 0)), mode='reflect'); wp = np.pad(w, ((0, HP - H), (0, 0)), constant_values=1.0); pad = np.pad(full, ((M, M), (M, M), (0, 0)), mode='reflect')
GX, GY = 8, int(math.ceil(H * K / th)); os.makedirs(OUT, exist_ok=True); PC = {}
def feather(n, m): v = np.ones(n, np.float32); r = (np.arange(m, dtype=np.float32) + 0.5) / m; v[:m] = r; v[-m:] = r[::-1]; return v
pw, ph = (TW + 2 * M) * K, (TH + 2 * M) * K; WT = np.outer(feather(ph, 2 * M * K), feather(pw, 2 * M * K))
def piece(i, j):
    if (i, j) in PC: return PC[(i, j)]
    p = os.path.join(UP, 't%d_%d.png' % (i, j))
    if not os.path.exists(p): PC[(i, j)] = None; return None
    up = np.asarray(Image.open(p).convert('RGB').resize((pw, ph), Image.LANCZOS), dtype=np.float32)
    ref = np.asarray(Image.fromarray(pad[j * TH:j * TH + TH + 2 * M, i * TW:i * TW + TW + 2 * M]).resize((pw, ph), Image.BICUBIC), dtype=np.float32); d = (ref - up)[::4, ::4]      # 낮은 주파수는 원본의 것으로(1/4 크기에서 번지게 한다)
    for c in range(3): up[:, :, c] += np.asarray(Image.fromarray(ndi.gaussian_filter(d[:, :, c], 10)).resize((pw, ph), Image.BILINEAR))
    if len(PC) > 7: PC.pop(next(iter(PC)))
    PC[(i, j)] = np.clip(up + 0.5, 0, 255).astype(np.uint8); return PC[(i, j)]
h = hashlib.sha256(); tot = same = 0
for j in range(GY):
    for i in range(GX):
        n = '%d_%d.webp' % (i, j); x0, y0 = i * tw - GM, j * th - GM; X, Y = tw + 2 * GM, th + 2 * GM; o = os.path.join(OLD, n)
        gx = np.clip((np.arange(X) + x0 + 0.5) / K - 0.5, 0, W - 1); gy = np.clip((np.arange(Y) + y0 + 0.5) / K - 0.5, 0, HP - 1); ww = ndi.map_coordinates(wp, np.meshgrid(gy, gx, indexing='ij'), order=1, mode='nearest')
        if os.path.exists(o) and ww.max() < 0.004: shutil.copyfile(o, os.path.join(OUT, n)); same += 1
        else:
            acc = np.zeros((Y, X, 3), np.float32); ws = np.zeros((Y, X), np.float32)
            for pj in range(nj):
                for pi in range(4):
                    px, py = (pi * TW - M) * K, (pj * TH - M) * K; ax0, ay0, ax1, ay1 = max(x0, px, 0), max(y0, py, 0), min(x0 + X, px + pw, W * K), min(y0 + Y, py + ph)
                    if ax1 <= ax0 or ay1 <= ay0: continue
                    P = piece(pi, pj)
                    if P is None: continue
                    v = WT[ay0 - py:ay1 - py, ax0 - px:ax1 - px]; acc[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0] += P[ay0 - py:ay1 - py, ax0 - px:ax1 - px] * v[:, :, None]; ws[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0] += v
            ok = ws > 1e-4; acc[ok] /= ws[ok][:, None]
            if os.path.exists(o):
                oldt = np.asarray(Image.open(o).convert('RGB'), dtype=np.float32); a = np.where(ok, np.clip(ww * 1.02, 0, 1), 0)[:, :, None]; im = oldt * (1 - a) + acc * a
            else: im = acc; 
            if x0 < 0: im[:, :GM] = im[:, GM:2 * GM][:, ::-1]                       # 지도의 바깥 가장자리: 거울처럼
            if x0 + X > W * K: im[:, -GM:] = im[:, -2 * GM:-GM][:, ::-1]
            if y0 < 0 and not os.path.exists(o): im[:GM] = im[GM:2 * GM][::-1]
            Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)).save(os.path.join(OUT, n), 'WEBP', quality=Q, method=5)
        b = open(os.path.join(OUT, n), 'rb').read(); h.update(b); tot += len(b); print(n, len(b), 'same' if ww.max() < 0.004 and os.path.exists(o) else 'new', flush=True)
json.dump(dict(nx=GX, ny=GY, w=tw + 2 * GM, h=th + 2 * GM, m=GM, W=W * K, H=H * K, th=th, k=K, hash=h.hexdigest()[:8], bytes=tot), open(META, 'w')); print('조각', GX * GY, '그대로', same, '바이트', tot)
