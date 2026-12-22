#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.42 일기토 · 설전의 움직이는 그림: 한 빛깔 바탕에서 찍은 영상(art/raw42/vid/<이름>_a|b|c|t.mp4) → 바탕을 빼고, 쓸 칸만 골라, 한 장의 묶음(webp)과 차림표로 만든다.
   usage: tools/duel42_make.py sheet <이름_a> [처음 끝 걸음]   칸 번호를 적은 훑어보기 그림(/tmp/sheet_<이름>.jpg) — 여기서 쓸 칸을 고른다
          tools/duel42_make.py pack [이름 …]                   art/duel42/clips.json 대로 duel/<이름>-<지문>.webp 와 src/duelart.js(→ build/v042/duelart.js)를 만든다
   clips.json: { 이름: { "h": 키(화소 — 영상의 처음 칸에서 말굽 ~ 투구), "tint": 1|0, "mouth": 입 높이(설전), "clips": { run: { "v": "a", "f": [칸 번호…], "ms": 칸마다의 시간, "hit": 닿는 칸(번호의 자리), "loop": 1, "k": 크기 맞춤, "dx": , "dy": } } } }"""
import sys, os, json, subprocess, hashlib, glob
import numpy as np
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
VID = os.path.join(R, 'art', 'raw42', 'vid'); CONF = os.path.join(R, 'art', 'duel42', 'clips.json'); OUT = os.path.join(R, 'duel')
SCALE = 0.76                                           # 영상의 화소 → 묶음의 화소
_C = {}
def frames(n):
    if len(_C) > 1 and n not in _C: _C.clear()                        # 한 편이 270MB 다 — 두 편까지만 들고 있는다
    if n in _C: return _C[n]
    p = os.path.join(VID, n + '.mp4'); w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p]).decode().strip().split(',')[:2])
    b = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']); a = np.frombuffer(b, np.uint8).reshape(-1, h, w, 3); _C[n] = a; return a
def key(rgb, blue=False):
    """바탕(초록이나 파랑)을 뺀다: 그 빛깔이 다른 둘보다 얼마나 센가 → 투명도, 남은 물은 걷어 낸다"""
    import cv2
    a = rgb.astype(np.float32); c = 2 if blue else 1; o = [i for i in range(3) if i != c]
    ex = a[..., c] - np.maximum(a[..., o[0]], a[..., o[1]])
    bgx = np.median(np.concatenate([ex[:12].ravel(), ex[:, :12].ravel()]))                          # 이 영상의 바탕이 얼마나 센가
    lo, hi = 0.16 * bgx, 0.66 * bgx
    al = 1 - np.clip((ex - lo) / (hi - lo), 0, 1)
    # 바탕빛 물 빼기: 먹 · 흰 말은 잿빛으로, 붉은 술의 가장자리(붉음 + 초록 = 누름)는 붉음 쪽으로
    p, q = a[..., o[0]], a[..., o[1]]; lim = (p + q) / 2 + 3
    if not blue: r_, b_ = a[..., 0], a[..., 2]; lim = np.where(r_ - b_ > 60, b_ + 0.24 * (r_ - b_), lim)
    out = a.copy(); out[..., c] = np.minimum(a[..., c], lim)
    # 바탕이 섞인 만큼 되돌린다(가장자리가 바탕 때문에 어둡거나 밝지 않게)
    al8 = (al * 255).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats((al8 > 60).astype(np.uint8), connectivity=8)          # 먼지 · 떨어진 얼룩을 치운다: 큰 덩어리에서 멀거나 아주 작은 것
    if n > 1:
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); keep = np.zeros(n, bool); keep[big] = True
        for i in range(1, n):
            if i == big: continue
            m = lab == i if st[i, cv2.CC_STAT_AREA] > 260 else None
            if m is not None:
                g = out[m]; dark = g.max(axis=1).mean(); sat = (g.max(axis=1) - g.min(axis=1)).mean()
                keep[i] = (dark < 150 or sat > 60) and al[m].mean() > 0.62                          # 짙은 것(떨어진 창 · 띠)만 남긴다. 흐린 것은 먼지다
            elif st[i, cv2.CC_STAT_AREA] > 24:
                m = lab == i; keep[i] = out[m].max(axis=1).mean() < 120 and al[m].mean() > 0.6
        km = cv2.dilate(keep[lab].astype(np.uint8), np.ones((5, 5), np.uint8)); al = al * km
    al[al < 0.05] = 0
    return np.dstack([np.clip(out, 0, 255), al * 255]).astype(np.uint8)
def sheet(n, a=0, b=9999, step=2):
    F = frames(n); ids = list(range(a, min(b, len(F)), step)); cw = 300; ch = round(cw * F.shape[1] / F.shape[2]); cols = 7; o = Image.new('RGB', (cw * cols, ch * ((len(ids) + cols - 1) // cols)))
    d = ImageDraw.Draw(o)
    for k, i in enumerate(ids): x, y = (k % cols) * cw, (k // cols) * ch; o.paste(Image.fromarray(F[i]).resize((cw, ch)), (x, y)); d.text((x + 6, y + 4), str(i), fill='white', stroke_width=2, stroke_fill='black')
    p = '/tmp/sheet_%s.jpg' % n; o.save(p, quality=82); print(p, len(F), F.shape)
def align(v):
    """영상이 시작 그림을 당겨 잡는 일이 있다(크기 · 자리가 다르다): 처음 칸과 시작 그림을 맞대어 (배율, 가로, 세로) — 시작 그림의 좌표 = 배율 × 영상의 좌표 + 옮김"""
    import cv2
    n = v.split('_')[0]; ref = Image.open(os.path.join(R, 'art', 'raw42', 'start', n + '.png')).convert('L').resize((1280, 720), Image.LANCZOS); ref = np.asarray(ref); f0 = cv2.cvtColor(frames(v)[0], cv2.COLOR_RGB2GRAY)
    d = cv2.SIFT_create(4000); k1, e1 = d.detectAndCompute(f0, None); k2, e2 = d.detectAndCompute(ref, None); m = [a for a, b in cv2.BFMatcher().knnMatch(e1, e2, k=2) if a.distance < 0.72 * b.distance]
    M, inl = cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in m]), np.float32([k2[a.trainIdx].pt for a in m]), method=cv2.RANSAC, ransacReprojThreshold=2.5)
    k = float(np.hypot(M[0, 0], M[1, 0])); return k, float(M[0, 2]), float(M[1, 2]), int(inl.sum()), len(m)
def ref_box(n):
    """시작 그림(1280 × 720 로 줄인 것)에서 기준점: 두 발의 가운데 · 바닥 · 키"""
    im = np.asarray(Image.open(os.path.join(R, 'art', 'raw42', 'start', n + '.png')).convert('RGB').resize((1280, 720), Image.LANCZOS)); al = key(im, n == 'guanyu')[..., 3] > 128; ys, xs = np.where(al)
    y1 = ys.max(); feet = np.where(al[y1 - 26:y1 + 1].any(axis=0))[0]; return float((feet.min() + feet.max()) / 2), float(y1), float(ys.min())
def pack(ns):
    C = json.load(open(CONF, encoding='utf-8')); os.makedirs(OUT, exist_ok=True); sets = {}
    for n, c in C.items():
        if ns and n not in ns and os.path.exists(os.path.join(R, 'art', 'duel42', n + '.json')): sets[n] = json.load(open(os.path.join(R, 'art', 'duel42', n + '.json'))); continue
        blue = n == 'guanyu'; ax, ay, top = ref_box(n); AL = {}
        items = []; H = c.get('h') or (ay - top)
        for cl, q in c['clips'].items():
            v = n + '_' + q['v']; F = frames(v)
            if v not in AL: AL[v] = align(v); print('  ', v, '맞댐', [round(z, 3) for z in AL[v]])
            zk, tx, ty = AL[v][:3]; zk *= q.get('k', 1.0); k = zk * SCALE
            for i in q['f']:
                im = Image.fromarray(key(F[i], blue), 'RGBA')
                bb = im.getchannel('A').point(lambda v: 255 if v > 14 else 0).getbbox(); im = im.crop(bb); pm = np.asarray(im).astype(np.float32); pm[..., :3] *= pm[..., 3:] / 255
                w, h = max(1, round(im.width * k)), max(1, round(im.height * k)); import cv2
                s = cv2.resize(pm, (w, h), interpolation=cv2.INTER_AREA); al = np.maximum(s[..., 3:], 1); s[..., :3] = np.clip(s[..., :3] * 255 / al, 0, 255); im = Image.fromarray(s.astype(np.uint8), 'RGBA')
                items.append([cl, im, round((bb[0] * zk + tx + q.get('dx', 0) - ax) * SCALE), round((bb[1] * zk + ty + q.get('dy', 0) - ay) * SCALE)])
        # 선반 쌓기: 키 큰 것부터
        order = sorted(range(len(items)), key=lambda i: -items[i][1].height); W = 2048; x = y = rh = 0; pos = {}
        for i in order:
            w, h = items[i][1].size
            if x + w > W: x = 0; y += rh + 2; rh = 0
            pos[i] = (x, y); x += w + 2; rh = max(rh, h)
        o = Image.new('RGBA', (W, y + rh), (0, 0, 0, 0)); clips = {}
        for i, (cl, im, dx, dy) in enumerate(items): o.paste(im, pos[i]); clips.setdefault(cl, []).append([pos[i][0], pos[i][1], im.width, im.height, dx, dy])
        import io; b = io.BytesIO(); o.save(b, 'WEBP', quality=c.get('q', 74), alpha_quality=80, method=5); b = b.getvalue(); fn = '%s-%s.webp' % (n, hashlib.sha256(b).hexdigest()[:8])
        for old in glob.glob(os.path.join(OUT, n + '-*.webp')): os.remove(old)
        open(os.path.join(OUT, fn), 'wb').write(b)
        S = {'src': fn, 'h': round(H * SCALE), 'tint': c.get('tint', 1), 'clips': {}}
        if 'mouth' in c: S['mouth'] = c['mouth']
        for cl, q in c['clips'].items(): S['clips'][cl] = dict({'ms': q['ms'], 'f': clips[cl]}, **{kk: q[kk] for kk in ('hit', 'loop') if kk in q})
        json.dump(S, open(os.path.join(R, 'art', 'duel42', n + '.json'), 'w')); sets[n] = S; print(n, fn, o.size, len(b) // 1024, 'KB', len(items), '칸')
    bg = {}
    for k, src in (('duel', 'bg_field'), ('talk', 'bg_hall')):
        have = glob.glob(os.path.join(OUT, k + '-*.webp'))
        if have and ns: bg[k] = os.path.basename(have[0]); continue
        im = Image.open(os.path.join(R, 'art', 'raw42', 'key', src + '.png')).convert('RGB'); im = im.resize((1800, round(1800 * im.height / im.width)), Image.LANCZOS)
        import io; b = io.BytesIO(); im.save(b, 'WEBP', quality=72, method=6); b = b.getvalue(); fn = '%s-%s.webp' % (k, hashlib.sha256(b).hexdigest()[:8])
        for old in have: os.remove(old)
        open(os.path.join(OUT, fn), 'wb').write(b); bg[k] = fn; print(k, fn, im.size, len(b) // 1024, 'KB')
    js = '/* 대결의 움직이는 그림 차림표(v0.42) — tools/duel42_make.py 가 만든다. 손으로 고치지 않는다. 그림은 duel/ 의 webp. 꼴은 src/duelfx.js 의 머리말 */\nvar DUEL_ART=' + json.dumps({'dir': 'duel/', 'bg': bg, 'sets': sets}, separators=(',', ':')) + ';\n'
    open(os.path.join(R, 'build', 'v042', 'duelart.js'), 'w', encoding='utf-8').write(js); print('duelart.js', len(js), '· 모두', sum(os.path.getsize(p) for p in glob.glob(OUT + '/*')) // 1024, 'KB')
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'sheet': sheet(sys.argv[2], *[int(v) for v in sys.argv[3:6]])
    else: pack(sys.argv[2:])
