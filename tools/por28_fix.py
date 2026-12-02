#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.28 초상 색 보정 — 먹은 무채색으로, 살빛은 '흰 종이 + 옅은 음영'으로, 포인트색은 하나만 남긴다.
   왜: (11-26 08:30) "초상화가 점점 색이 너무 많이 들어가고 있어. 포인트 컬러를 사용하는 반식에 수묵화처럼 그려야 하니까 맨 처음에 조조, 조운 등 주요 인물을 그린 풍을 놓치지 않았으면 해"
       (08:38 — 회색으로 뺀 첫 시험을 보고) "얼굴 색을 회색으로 빼니까 너무 다들 어두워보이는데? 조운이나 조조는 얼굴에 음영만 들어가고 흰색이어서 좀 더 밝잖아?"
       (08:41 — 둘째 시험을 보고) "이 방식이 좋고 …"
   하는 일(그림을 다시 그리지 않는다 — 원본 그림의 색만 고친다):
     scan  <out.tsv>             세 묶음(주요 인물 art/raw18m · 개별 art/raw26 · 공용 art/raw24)의 그림마다 색을 잰다
                                  h0 = 포인트색의 색상 · skin = 얼굴 둘레의 살빛 양 · c2 = 포인트색이 아닌 색의 양 · dface / dall = 고치면 얼굴 / 그림 전체가 얼마나 바뀌는가(0~255)
     fix   <scan.tsv> <out_dir>  고칠 그림을 고쳐 <out_dir>/<묶음>/<key>.png 로, 그대로 둘 그림은 원본을 그대로 옮긴다(파일이 같다)
                                  개별 · 공용은 모두 고친다. 주요 인물은 살빛이 끼었거나(skin ≥ SKIN_T) 둘째 색이 있는 것(c2 ≥ C2_T)만. KEEP 에 적은 사람은 그대로 둔다.
   고치는 법은 tools/inkfix_trial.py 의 inkfix2(사용자가 본 것)와 같은 셈이고, 포인트색을 찾는 법만 넓혔다(accent_hue — 탁한 포인트색이 잿빛이 되지 않게)."""
import sys, os, io, shutil
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inkfix_trial import inkfix2 as _inkfix_trial
def accent_hue(im):
    """포인트색의 색상(0~360) — 없으면 None.
       시험판(inkfix_trial.py)은 채도 0.5 가 넘는 점이 200개 넘을 때만 포인트색이 있다고 보았다. 그러면 탁한 포인트색(올리브빛 옷 · 자주 띠 · 짙은 녹색 — 채도 0.25~0.5)의
       그림 223장이 '색 없음'이 되어 통째로 잿빛이 된다(방희 · 유비 · 관우 …). 그래서 넓혀 잰다: 살빛 · 갈색 먹의 색상대(12~50°)는 채도 0.42 넘는 점만,
       그 밖은 0.22 넘는 점을 모아, 그런 점이 그림의 0.3% 를 넘으면 채도로 무게를 준 색상 막대그림의 가장 높은 곳을 포인트색으로 삼는다."""
    a = np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(2); mn = a.min(2); d = np.maximum(mx - mn, 1e-6)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    band = (h >= 12) & (h <= 50)
    cand = np.where(band, s > 0.42, s > 0.22) & (mx > 0.22) & (mx < 0.98)
    if cand.sum() < 0.003 * cand.size: return None
    hist = np.bincount((h[cand] // 10).astype(int) % 36, weights=s[cand], minlength=36)
    k = np.convolve(np.concatenate([hist[-2:], hist, hist[:2]]), [1, 2, 3, 2, 1], 'same')[2:-2]
    return (int(k.argmax()) + 0.5) * 10
def inkfix2(im, face=None, tone=0.9, K=0.60, KF=0.85):
    """inkfix_trial.inkfix2 와 같은 셈 — 포인트색만 accent_hue() 로 잰다(그림의 다른 셈은 한 글자도 다르지 않게, 시험판의 함수를 그대로 부른다)."""
    import inkfix_trial as T
    h0 = accent_hue(im)
    a = np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0
    H, W = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(2); mn = a.min(2); d = np.maximum(mx - mn, 1e-6)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    cw = np.clip((s - 0.06) / 0.16, 0, 1)
    g0 = lum * (1 - cw) + mx * cw
    dsk = np.abs(((h - 26 + 180) % 360) - 180)
    sk = np.clip((18 - dsk) / 8, 0, 1) * np.clip((s - 0.08) / 0.10, 0, 1) * np.clip((mx - 0.42) / 0.20, 0, 1)
    fe = np.zeros((H, W), np.float32)
    if face and face[2] > 0 and face[3] > 0:
        fx, fy, fw, fh = face; cx, cy = fx + fw / 2, fy + fh / 2
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        q = np.sqrt(((xx - cx) / (fw * 0.75)) ** 2 + ((yy - cy) / (fh * 0.85)) ** 2)
        fe = np.clip((1.6 - q) / 0.5, 0, 1)
    kk = K + (KF - K) * fe
    g1 = 1 - (1 - g0) * (1 - sk * kk)
    g1 = 1 - (1 - g1) * (1 - 0.35 * fe * np.clip((g1 - 0.35) / 0.25, 0, 1))
    if h0 is None: w = np.zeros_like(s)
    else:
        dh = np.abs(((h - h0 + 180) % 360) - 180)
        wh = np.clip((46 - dh) / 18, 0, 1)
        band = (h >= 12) & (h <= 50)
        ws = np.where(band, np.clip((s - 0.34) / 0.26, 0, 1), np.clip((s - 0.13) / 0.17, 0, 1)); ws = ws * ws * (3 - 2 * ws)
        w = wh * ws * (1 - sk * np.clip((0.62 - s) / 0.2, 0, 1) * (0.6 + 0.4 * fe))
    col = lum[..., None] + (a - lum[..., None]) * tone
    out = g1[..., None] * (1 - w[..., None]) + col * w[..., None]
    return Image.fromarray((np.clip(np.nan_to_num(out), 0, 1) * 255 + 0.5).astype(np.uint8)), h0
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SETS = [('main', 'art/raw18m', ['art/por18_faces_all.tsv', 'art/por7_focus.tsv', 'art/por0221_focus.tsv']), ('p253', 'art/raw26', ['art/por26_faces.tsv']), ('pool', 'art/raw24', ['art/por24_faces.tsv'])]
SKIN_T = float(os.environ.get('SKIN_T', '0.05')); C2_T = float(os.environ.get('C2_T', '0.02'))      # 주요 인물: 얼굴 둘레의 5% 넘게 살빛이 끼었거나, 포인트색이 아닌 색이 그림의 2% 를 넘는 것만 고친다(조조 0.001 · 조운 0.014 · 장비 0.033 — 처음 그린 그림들은 이 아래다)
KEEP = set(os.environ.get('KEEP', '').split(',')) - {''}
FORCE = set(os.environ.get('FORCE', '').split(',')) - {''}                             # 재 본 값과 상관없이 고칠 사람(다시 그린 그림 — 재 본 값은 옛 그림의 것이다)
RAWS = dict(x.split('=') for x in os.environ.get('RAWS', '').split(',') if x)          # 묶음=원본 폴더(다시 그린 그림을 섞은 폴더를 줄 때)
FACES_ADD = [x for x in os.environ.get('FACES', '').split(',') if x]                  # 다시 그린 그림의 얼굴 상자(뒤에 읽어 덮는다)
def faces_of(files):
    d = {}
    for f in files + FACES_ADD:
        p = os.path.join(ROOT, f)
        if not os.path.exists(p): continue
        for ln in open(p, encoding='utf-8'):
            q = ln.rstrip('\n').split('\t')
            if len(q) < 5: continue
            try: d[q[0]] = tuple(float(v) for v in q[1:5])
            except ValueError: pass
    return d
def measure(im, face):
    a = np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0
    H, W = a.shape[:2]; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(2); mn = a.min(2); d = np.maximum(mx - mn, 1e-6)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    out, h0 = inkfix2(im, face)
    o = np.asarray(out, dtype=np.float32) / 255.0
    df = np.abs(o - a).mean(2) * 255
    fe = np.zeros((H, W), bool)
    if face and face[2] > 0 and face[3] > 0:
        fx, fy, fw, fh = face; cx, cy = fx + fw / 2, fy + fh / 2
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        fe = (((xx - cx) / (fw * 0.75)) ** 2 + ((yy - cy) / (fh * 0.85)) ** 2) < 1.0
    dsk = np.abs(((h - 26 + 180) % 360) - 180)
    sk = (dsk < 18) & (s > 0.12) & (mx > 0.5)
    chroma = (s > 0.22) & (mx > 0.25) & (mx < 0.98)
    if h0 is None: c2 = chroma.mean()
    else: c2 = (chroma & (np.abs(((h - h0 + 180) % 360) - 180) > 50)).mean()
    return out, dict(h0=-1 if h0 is None else h0, skin=float(sk[fe].mean()) if fe.any() else -1, c2=float(c2), dface=float(df[fe].mean()) if fe.any() else -1, dall=float(df.mean()))
cmd = sys.argv[1]
if cmd == 'scan':
    rows = []
    for name, raw, ff in SETS:
        raw = RAWS.get(name, raw); F = faces_of(ff)
        for fn in sorted(os.listdir(os.path.join(ROOT, raw))):
            if not fn.endswith('.png'): continue
            k = fn[:-4]; im = Image.open(os.path.join(ROOT, raw, fn)).convert('RGB')
            _, m = measure(im, F.get(k))
            rows.append('%s\t%s\t%.0f\t%.3f\t%.4f\t%.2f\t%.2f\t%d' % (name, k, m['h0'], m['skin'], m['c2'], m['dface'], m['dall'], 1 if k in F else 0))
    io.open(sys.argv[2], 'w', encoding='utf-8', newline='\n').write('set\tkey\th0\tskin\tc2\tdface\tdall\tface\n' + '\n'.join(rows) + '\n')
    print('scan', len(rows))
elif cmd == 'fix':
    scan = {}
    for ln in list(open(sys.argv[2], encoding='utf-8'))[1:]:
        q = ln.rstrip('\n').split('\t'); scan[(q[0], q[1])] = q
    OUT = sys.argv[3]; n = {}
    for name, raw, ff in SETS:
        raw = RAWS.get(name, raw); F = faces_of(ff); os.makedirs(os.path.join(OUT, name), exist_ok=True); n[name] = [0, 0]
        for fn in sorted(os.listdir(os.path.join(ROOT, raw))):
            if not fn.endswith('.png'): continue
            k = fn[:-4]; src = os.path.join(ROOT, raw, fn); dst = os.path.join(OUT, name, fn); q = scan.get((name, k))
            do = k not in KEEP and (k in FORCE or name != 'main' or (q is not None and (float(q[3]) >= SKIN_T or float(q[4]) >= C2_T)))
            if do:
                out, _ = inkfix2(Image.open(src).convert('RGB'), F.get(k)); out.save(dst, optimize=False, compress_level=3); n[name][0] += 1
            else: shutil.copyfile(src, dst); n[name][1] += 1
    print('fix', ' · '.join('%s 고침 %d 그대로 %d' % (k, v[0], v[1]) for k, v in n.items()))
