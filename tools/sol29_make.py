#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.29 병사 한 명씩 — 받은 그림(2 × 2 네 자세)을 오려 병과마다 가로로 이어 붙인 띠 그림으로 만든다 → src/soldiers.js
   usage: sol29_make.py <raw_dir> <out_dir> <out.js>          (raw_dir: u_sword.png … u_trans.png — tools/sol29_prompt.py 의 문구로 받은 것)
   하는 일(부대 그림과 같은 손질 — tools/make_sprites_ink.py · tools/units22.py 의 셈을 그대로 따른다):
     1) 투명 바탕으로 온 그림은 흰 종이 위에 올린다. 가장자리에서 '밝은 칸'으로 이어진 곳을 바깥으로 보고 걷어 낸다(안쪽의 흰 곳 — 방패 · 흰 옷 — 은 남는다).
     2) 남은 덩어리를 네 칸(왼쪽 위 · 오른쪽 위 · 왼쪽 아래 · 오른쪽 아래)에 나눠 담아 자세마다 오린다.
     3) 사람의 키(PH — 그림마다 눈금을 대고 잰 값)가 CELL_PH 화소가 되게 줄인다. 병과가 달라도 사람의 크기가 같다.
     4) 먹을 눌러 주고(γ 1.55) 종이 빛 테를 두른다. 창 · 극 · 노 · 기는 0.22 부터의 담채(푸른 · 붉은 · 초록 · 누른빛)를 올린다.
     5) 자세마다 발 자리(사람: 발의 가운데 · 말과 수레: 그림의 가운데)를 맞춰 같은 크기의 칸에 놓고, 칸을 가로로 잇는다.
   띠의 칸 순서: 0 서 있기 · 1 걷기 A · 2 걷기 B · 3 공격.  충차 · 수송대는 사람의 띠(0 서 있기 · 1 걷기 A · 2 걷기 B · 3 = 0 과 같다)와 수레 한 장(_v)을 따로 낸다."""
import sys, os, io, json, base64, colorsys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
RAW, OUT, OUT_JS = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
CELL_PH = int(os.environ.get('CELL_PH', '140'))                 # 사람의 키(머리 끝에서 발까지, 화소) — 3배 화면에서 가장 가까이 당겼을 때의 크기에 맞췄다
PAPER = np.array([250, 247, 239], np.float32)
WASH = 0.75
TINT = {'u_spear': (0.56, 0.74, 0.98), 'u_halberd': (1.00, 0.66, 0.58), 'u_bow': (0.62, 0.88, 0.62), 'u_cav': (1.00, 0.84, 0.46)}      # tools/units22.py 와 같은 값
ACCENT = {'u_spear': 0.60, 'u_bow': 0.36, 'u_cav': 0.12}
# 그림 속 칸의 차례(왼쪽 위, 오른쪽 위, 왼쪽 아래, 오른쪽 아래) → 띠의 칸.  'v' = 수레(따로 낸다)
ORDER = {'u_ram': ['v', 1, 2, 0], 'u_trans': ['v', 1, 2, 0]}
# 사람의 키(원본 화소, 투구 · 두건 · 삿갓의 끝에서 발까지 — 깃과 창 자루는 뺀다): 서 있는 그림에 눈금을 대고 눈으로 쟀다(자동으로 재면 극의 술 · 창 자루가 섞인다).
# 그림마다 사람이 다른 크기로 그려져 있어서 이 값으로 맞춘다. 기병은 '투구 끝에서 발굽까지'. 새 그림을 받으면 다시 잰다(환경 변수 PH_<key> 로도 줄 수 있다)
PH = {'u_sword': 378, 'u_spear': 312, 'u_halberd': 312, 'u_bow': 380, 'u_cav': 343, 'u_ram': 322, 'u_trans': 278}
CAV_K = 1.38                                                    # 말 탄 사람(투구 끝 ~ 발굽)은 걷는 사람 키의 1.38배
def load(key):
    im = Image.open(os.path.join(RAW, key + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    return np.asarray(bg.convert('RGB')).astype(np.float32)
def matte(im):
    """make_sprites_ink.py 의 부대 그림 셈: 바깥(가장자리에서 밝은 칸으로 이어진 곳)을 투명하게, 바깥으로 번진 옅은 먹은 반투명 먹으로."""
    edge = np.concatenate([im[:10].reshape(-1, 3), im[-10:].reshape(-1, 3), im[:, :10].reshape(-1, 3), im[:, -10:].reshape(-1, 3)])
    wp = np.maximum(np.percentile(edge, 60, axis=0), 215.0)
    im = np.clip(im / wp[None, None, :] * 255.0, 0, 255)
    mn = im.min(axis=2); mx = im.max(axis=2)
    light = (mn >= 232) & (mx - mn <= 26)
    core = ndi.binary_erosion(light, iterations=3, border_value=1)
    lab, n = ndi.label(core)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    outside = ndi.binary_dilation(np.isin(lab, list(border)), iterations=4) & light
    a_out = np.clip((252.0 - mn) / 26.0, 0.0, 1.0)
    alpha = np.where(outside, a_out, 1.0).astype(np.float32)
    alpha = np.minimum(alpha, ndi.gaussian_filter(alpha, 0.6) + 0.5)
    a3 = np.clip(alpha, 0.03, 1)[..., None]
    rgb = np.where(outside[..., None], np.clip((im - 255.0 * (1 - a3)) / a3, 0, 255), im)
    rgb = rgb * (PAPER / 255.0)[None, None, :]
    return rgb, alpha
def wash(rgb, al, key):
    """units22.py 의 담채: 밝은 곳일수록 물이 들고 먹선은 그대로. 붉은 깃 · 술은 그 병과의 빛으로(극병은 붉은 그대로)."""
    if key not in TINT: return rgb
    t = np.array(TINT[key], np.float32)
    mx = rgb.max(axis=2); mn = rgb.min(axis=2); sat = (mx - mn) / np.maximum(mx, 1e-3)
    red = (sat > 0.35) & (rgb[..., 0] > rgb[..., 1] * 1.3) & (rgb[..., 0] > rgb[..., 2] * 1.3) & (mx > 0.3)
    lum = rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11
    k = WASH * np.clip((lum - 0.12) / 0.5, 0, 1)
    out = rgb * (1 - k[..., None] + k[..., None] * t[None, None, :])
    if key in ACCENT:
        ys, xs = np.where(red)
        for y, x in zip(ys, xs):
            h, l, sv = colorsys.rgb_to_hls(*[float(v) for v in rgb[y, x]])
            out[y, x] = colorsys.hls_to_rgb(ACCENT[key], l * (1.05 if key == 'u_cav' else 0.9), sv)
    else: out[red] = rgb[red]
    return np.clip(out, 0, 1)
def poses(key):
    """네 칸의 그림: [(rgb, alpha, box)] — 왼쪽 위, 오른쪽 위, 왼쪽 아래, 오른쪽 아래"""
    rgb, alpha = matte(load(key)); H, W = alpha.shape
    solid = alpha > 0.5
    lab, n = ndi.label(ndi.binary_dilation(solid, iterations=6))
    out = [None] * 4
    for i in range(1, n + 1):
        m = (lab == i) & (alpha > 0.06); area = int((m & solid).sum())
        if area < 400: continue                                  # 티끌
        ys, xs = np.where(m); cy, cx = ys.mean(), xs.mean(); q = (1 if cx > W / 2 else 0) + (2 if cy > H / 2 else 0)
        box = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]
        if out[q] is None: out[q] = [m, box, area]
        else: out[q][0] |= m; b = out[q][1]; out[q][1] = [min(b[0], box[0]), min(b[1], box[1]), max(b[2], box[2]), max(b[3], box[3])]; out[q][2] += area
    assert all(o is not None for o in out), (key, [o is not None for o in out])
    res = []
    for m, box, area in out:
        x0, y0, x1, y1 = box
        a = np.where(m, alpha, 0.0)[y0:y1, x0:x1]
        res.append((rgb[y0:y1, x0:x1] / 255.0, a, box))
    return res
def finish(rgb, al, k):
    """줄이고, 먹을 누르고, 종이 빛 테를 두른다(make_sprites_ink.py 의 부대 셈 — 테의 굵기는 2배 그림 기준)"""
    h, w = al.shape; nw, nh = max(1, round(w * k)), max(1, round(h * k))
    im = Image.fromarray(np.dstack([rgb * 255.0, al * 255.0]).astype(np.uint8), 'RGBA').resize((nw, nh), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32); rgbf = arr[..., :3] / 255.0; a = arr[..., 3] / 255.0
    rgbf = np.clip(rgbf ** 1.55, 0, 1)
    pad = 4; a = np.pad(a, pad); rgbf = np.pad(rgbf, ((pad, pad), (pad, pad), (0, 0)))
    ring = np.clip(ndi.gaussian_filter(ndi.grey_dilation(a, size=(5, 5)), 1.2), 0, 1)
    oc = PAPER / 255.0
    out_a = np.maximum(a, ring * 0.88)
    rgbf = rgbf * a[..., None] + oc[None, None, :] * (1 - a[..., None])
    return rgbf, out_a, pad
def anchor(a, wide):
    """발 자리(x) — 사람: 아래 12% 줄의 무게 중심 · 말과 수레: 그림의 가운데.  y 는 그림의 맨 아래"""
    h, w = a.shape
    if wide: return w / 2.0
    band = a[int(h * 0.88):]; xs = np.arange(w)[None, :]
    s = band.sum(); return float((band * xs).sum() / s) if s > 0 else w / 2.0
def strip(cells, name):
    """cells: [(rgb, alpha, ax)] → 같은 크기의 칸에 발 자리를 맞춰 놓고 가로로 잇는다. (그림, 칸 폭, 칸 높이, 발 자리 x 비율)"""
    L = max(int(np.ceil(ax)) for _, _, ax in cells) + 2; R = max(int(np.ceil(a.shape[1] - ax)) for _, a, ax in cells) + 2
    Hh = max(a.shape[0] for _, a, _ in cells) + 2; cw, ch = L + R, Hh
    S = np.zeros((ch, cw * len(cells), 4), np.float32)
    for i, (rgb, a, ax) in enumerate(cells):
        h, w = a.shape; x0 = i * cw + L - int(round(ax)); y0 = ch - h - 1
        S[y0:y0 + h, x0:x0 + w, :3] = rgb; S[y0:y0 + h, x0:x0 + w, 3] = a
    im = Image.fromarray((np.clip(S, 0, 1) * 255.0).astype(np.uint8), 'RGBA')
    im.save(os.path.join(OUT, name + '.png'))
    bio = io.BytesIO(); im.save(bio, 'WEBP', quality=88, method=6)
    return dict(u='data:image/webp;base64,' + base64.b64encode(bio.getvalue()).decode('ascii'), n=len(cells), cw=cw, ch=ch, ax=round(L / cw, 4), k=round(1.0 / CELL_PH, 6)), len(bio.getvalue())
out = {}; log = []
for key in ['u_sword', 'u_spear', 'u_halberd', 'u_bow', 'u_cav', 'u_ram', 'u_trans']:
    ps = poses(key); order = ORDER.get(key, [0, 1, 2, 3]); name = key[2:]
    people = [i for i, o in enumerate(order) if o != 'v']
    ph = float(os.environ.get('PH_' + key, PH[key]))
    k = CELL_PH * (CAV_K if key == 'u_cav' else 1.0) / ph
    cells = [None] * 4
    for i in people:
        rgb, a, box = ps[i]; rgb = wash(rgb, a, key); f_rgb, f_a, pad = finish(rgb, a, k)
        cells[order[i]] = (f_rgb, f_a, anchor(f_a, key == 'u_cav'))
    if cells[3] is None: cells[3] = cells[0]
    out[name], nb = strip(cells, name); log.append('%-8s 사람 키 %4d화소 → 배율 %.3f · 칸 %d × %d · %d바이트' % (name, ph, k, out[name]['cw'], out[name]['ch'], nb))
    if 'v' in order:
        rgb, a, box = ps[order.index('v')]; f_rgb, f_a, pad = finish(wash(rgb, a, key), a, k)
        out[name + '_v'], nb = strip([(f_rgb, f_a, f_a.shape[1] / 2.0)], name + '_v'); log.append('%-8s 수레 · 칸 %d × %d · %d바이트' % (name + '_v', out[name + '_v']['cw'], out[name + '_v']['ch'], nb))
with open(OUT_JS, 'w', encoding='utf-8') as f: f.write('var SOLDIERS=' + json.dumps(out, separators=(',', ':')) + ';\n')
for l in log: print(l)
print('soldiers.js', os.path.getsize(OUT_JS))
