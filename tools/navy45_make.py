#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.45 배 세 척과 나루의 그림: 흰 바탕을 가장자리에서 이어진 데만 지우고(안쪽의 흰 데는 남긴다) 줄여서 싣는다.
   배 → build/v045/ships.json(src/soldiers.js 의 SOLDIERS 에 ship1 ~ ship3 으로 더한다) · 나루 → build/v045/dock.json(SPRITES.dock)
   usage: python3 tools/navy45_make.py      (받은 그림: art/raw45/ship/*.png — 문구는 art/navy45/prompts.json)"""
import os, io, json, base64
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); D = os.path.join(ROOT, 'art/raw45/ship')
def cut(n):
    a = np.asarray(Image.open(os.path.join(D, n + '.png')).convert('RGB'), dtype=np.float32); lum = a.min(2)
    lab, k = ndi.label(lum > 236); edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}; bg = np.isin(lab, list(edge))
    # 노 사이 · 난간 사이처럼 갇힌 흰 자리: 넓고 아주 흰 것만 바탕으로 본다
    for i, s in enumerate(ndi.find_objects(lab), 1):
        if i in edge or s is None: continue
        m = lab[s] == i; n_ = int(m.sum())
        if n_ > 160 and lum[s][m].mean() > 250.5: bg[s] |= m
    al = 1 - bg.astype(np.float32); soft = ndi.gaussian_filter(al, 0.8); near = ndi.binary_dilation(bg, iterations=2)
    al = np.where(near, np.minimum(soft, np.clip((252 - lum) / 60, 0, 1) * 1.0), al); al[bg & (soft < 0.35)] = 0
    rgb = a.copy(); w = near & (al > 0.02); f = np.maximum(al, 0.25)[..., None]; rgb = np.where(w[..., None], np.clip((a - 255 * (1 - f)) / f, 0, 255), rgb)      # 가장자리에 섞인 흰빛을 뺀다
    ys, xs = np.where(al > 0.1); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8)[y0:y1, x0:x1], 'RGBA')
def shrink(im, w):                                            # 투명한 데의 빛깔이 번지지 않게 곱해서 줄인다
    a = np.asarray(im, dtype=np.float32); p = a[..., :3] * a[..., 3:] / 255; h = int(round(im.height * w / im.width))
    q = np.dstack([np.asarray(Image.fromarray(p[..., c]).resize((w, h), Image.LANCZOS)) for c in range(3)]); al = np.asarray(Image.fromarray(a[..., 3]).resize((w, h), Image.LANCZOS)).clip(0, 255)
    return Image.fromarray(np.dstack([np.clip(q / np.maximum(al, 1)[..., None] * 255, 0, 255), al]).astype(np.uint8), 'RGBA')
def uri(im, q): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, alpha_quality=90); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), len(b.getvalue())
S = {}
for n, w in (('ship1', 330), ('ship2', 390), ('ship3', 470)):
    im = shrink(cut(n), w); u, z = uri(im, 86); S[n] = dict(u=u, n=1, cw=im.width, ch=im.height, ax=0.5, k=0.007143); print(n, im.size, z); im.save(os.path.join(D, n + '_cut.png'))
json.dump(S, open(os.path.join(ROOT, 'build/v045/ships.json'), 'w'), separators=(',', ':'))
im = shrink(cut('dock'), 420); u, z = uri(im, 86); json.dump(dict(u=u, w=im.width, h=im.height, ay=0.3), open(os.path.join(ROOT, 'build/v045/dock.json'), 'w'), separators=(',', ':')); im.save(os.path.join(D, 'dock_cut.png')); print('dock', im.size, z)
