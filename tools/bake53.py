#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.53 바탕 그림 · 높이맵: 새로 연 땅(여섯 도시의 둘레)과 하투의 모래땅만 새로 굽고, 나머지는 지금 그림의 화소를 그대로 둔다(bake45.py 를 고친 것).
   굽는 셈은 bake3d_ink.py 그대로(글을 읽어 몇 군데만 바꿔 돌린다): 호수를 바다처럼 비우고, 물목은 큰 강처럼 긋는다.
usage: bake53.py <geo_dir> <map53.json> <지금 terrain.jpg> <지금 map3d.js> <지금 mapdata.js> <새 terrain.png> <새 map3d.js> <새 mapdata.js(높이 단계를 적는다)>"""
import sys, os, json, math, base64, io, re
import numpy as np
GEO, MJ, T_OLD, M3_OLD, MD_OLD, T_NEW, M3_NEW, MD_NEW = sys.argv[1:9]
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, 'bake3d_ink.py'), encoding='utf-8').read()
def rep(a, b, n=1):
    global src
    assert src.count(a) == n, (src.count(a), a[:70]); src = src.replace(a, b)
tmpj = os.path.join(os.path.dirname(os.path.abspath(MJ)), '_bake53_map3d.js')
rep("Ms = ndi.gaussian_filter((_land < 0.5).astype(f32), PPU * 0.12); del _land", """_lk = Image.new('L', (TEXW, TEXH), 0); _ld = ImageDraw.Draw(_lk)
for _c, _r in M['lake']: _ld.polygon(hexpoly(_c, _r, 1.16), fill=255)
_lkm = ndi.gaussian_filter(np.asarray(_lk, dtype=f32) / 255.0, PPU * 0.85) + (vnoise(PPU * 2.2, 445) - 0.5) * 0.50 + (vnoise(PPU * 0.5, 446) - 0.5) * 0.16      # 호수의 물가를 붓질처럼 흐트린다
Ms = ndi.gaussian_filter(((_land < 0.5) | (_lkm > 0.5)).astype(f32), PPU * 0.12); del _land, _lkm""")
rep("major = ndi.gaussian_filter(np.asarray(ov.resize((TEXW, TEXH), Image.LANCZOS), dtype=f32) / 255.0, 1.2)", """_wat = {(c, r) for r in range(H) for c in range(W) if M['traw'][r * W + c] in 'ws'}
_chs = [h for h, _ in M['chan']]; _rp = []
for rv in M['rivers']:
    if rv['major']:
        for (xa, za), (xb, zb) in zip(rv['pts'], rv['pts'][1:]):
            _k = max(1, int(math.hypot(xb - xa, zb - za) / 0.3)); _rp += [(xa + (xb - xa) * t / _k, za + (zb - za) * t / _k) for t in range(_k + 1)]
_rp = np.array(_rp)
for (_c, _r), _n in M['chan']:
    x0, z0 = center(_c, _r); od.ellipse([(x0 - 0.46) * PPU * SS, (z0 - 0.46) * PPU * SS, (x0 + 0.46) * PPU * SS, (z0 + 0.46) * PPU * SS], fill=255)
    for a, b in ([(1, 0), (-1, 0), (1, -1), (0, -1), (1, 1), (0, 1)] if _r & 1 else [(1, 0), (-1, 0), (0, -1), (-1, -1), (0, 1), (-1, 1)]):
        if (_c + a, _r + b) in _wat and M['traw'][(_r + b) * W + _c + a] == 'w' and [_c + a, _r + b] not in _chs:      # 원래의 강과 만나는 자리: 강줄기의 가장 가까운 점까지 잇는다
            x1, z1 = center(_c + a, _r + b); q = _rp[np.argmin(((_rp - np.array([x1, z1])) ** 2).sum(1))]
            if (q[0] - x1) ** 2 + (q[1] - z1) ** 2 < 5: od.line([(x1 * PPU * SS, z1 * PPU * SS), (q[0] * PPU * SS, q[1] * PPU * SS)], fill=255, width=int(PPU * 0.95 * SS)); od.ellipse([(x1 - 0.46) * PPU * SS, (z1 - 0.46) * PPU * SS, (x1 + 0.46) * PPU * SS, (z1 + 0.46) * PPU * SS], fill=255)
        if (_c + a, _r + b) in _wat: x1, z1 = center(_c + a, _r + b); od.line([(x0 * PPU * SS, z0 * PPU * SS), (x1 * PPU * SS, z1 * PPU * SS)], fill=255, width=int(PPU * 0.95 * SS))
major = ndi.gaussian_filter(np.asarray(ov.resize((TEXW, TEXH), Image.LANCZOS), dtype=f32) / 255.0, 1.2) * (1 - np.clip(Ms * 1.5 - 0.25, 0, 1))""")
rep("vk = np.clip(Mvoid * 1.15, 0, 1)[..., None] * 0.72\n", """_sd = Image.new('L', (TEXW, TEXH), 0); _sdd = ImageDraw.Draw(_sd)      # 하투: 모래 언덕의 결을 긋고 덜 바래게
for _c, _r in M['sand']: _sdd.polygon(hexpoly(_c, _r, 1.05), fill=255)
SD = ndi.gaussian_filter(np.asarray(_sd, dtype=f32) / 255.0, PPU * 1.8); _v3 = vnoise(PPU * 9.0, 501)
_ph = (yy * 1.0 + xx * 0.45) / (PPU * 0.62) + 9.0 * _v3 + 1.1 * vnoise(PPU * 2.6, 503)
_dn = np.clip((np.sin(_ph) - 0.72) / 0.28, 0, 1) ** 1.4 * np.clip((vnoise(PPU * 3.0, 502) - 0.38) / 0.3, 0, 1) * (0.45 + 0.75 * dry); _sl = np.clip(np.sin(_ph + 0.9), 0, 1) * 0.10 * (0.4 + 0.8 * _v3)
_ot = np.clip(SD * (0.16 + 0.20 * blot2), 0, 0.5)[..., None]; col = col * (1 - _ot) + (col * C(226, 196, 142)[None, None, :] / PAPER[None, None, :]) * _ot
_ds = np.clip(SD * (0.34 * _dn + 0.8 * _sl), 0, 0.5)[..., None]; col = col * (1 - _ds) + C(96, 74, 50)[None, None, :] * _ds
vk = (np.clip(Mvoid * 1.15, 0, 1) * (0.72 - 0.60 * np.clip(SD * 1.3, 0, 1)))[..., None]
""")
rep("img.save(OUT_TEX, quality=84, optimize=True, subsampling=1)", "img.save(OUT_TEX)")
rep("print('texture bytes', os.path.getsize(OUT_TEX))", "")
argv = sys.argv; sys.argv = ['bake3d_ink.py', GEO, MJ, T_NEW + '.raw.png', tmpj, '3072']; g = {'__name__': '__main__', '__file__': os.path.join(here, 'bake3d_ink.py')}; exec(compile(src, 'bake3d_ink.py', 'exec'), g); sys.argv = argv
# 0.20 의 덧칠(쪽빛 물 · 높이 겹)을 같은 셈으로: terrain20.py 의 물 가림판만 위에서 만든 것(호수 · 물목이 든 것)으로 바꾼다
src = open(os.path.join(here, 'terrain20.py'), encoding='utf-8').read()
i = src.index("_lm = np.load("); j = src.index("sm = np.clip(Ms * 1.5"); src = src[:i] + "Ms = _MS\n" + src[j:]
i = src.index("ov = Image.new("); j = src.index("ov = Image.new(", i + 5); src = src[:i] + "major = _MAJ\n" + src[j:]
rep("img.save(OUT, quality=85, optimize=True, subsampling=1)", "img.save(OUT)")
mj2 = os.path.join(os.path.dirname(os.path.abspath(MJ)), '_bake53_t.json'); Mx = json.load(open(MJ, encoding='utf-8')); json.dump(Mx, open(mj2, 'w', encoding='utf-8'), ensure_ascii=False)
sys.argv = ['terrain20.py', T_NEW + '.raw.png', mj2, tmpj, T_NEW + '.raw2.png']; exec(compile(src, 'terrain20.py', 'exec'), {'__name__': '__main__', '__file__': os.path.join(here, 'terrain20.py'), '_MS': g['Ms'], '_MAJ': g['major']}); sys.argv = argv; os.remove(mj2)
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
M = g['M']; W, H = M['W'], M['H']; PPU = g['PPU']; TW, TH = g['TEXW'], g['TEXH']; hexpoly, center = g['hexpoly'], g['center']; H0 = 282
def jsv(p, name): s = open(p, encoding='utf-8').read(); i = s.index('var %s=' % name) + len(name) + 5; return json.JSONDecoder().raw_decode(s[i:])[0]
old = np.asarray(Image.open(T_OLD).convert('RGB'), dtype=np.float32); new = np.asarray(Image.open(T_NEW + '.raw2.png').convert('RGB'), dtype=np.float32); h0 = old.shape[0]; assert old.shape[1] == TW, old.shape
# 새 그림을 쓸 자리: 바뀐 칸의 둘레 두 칸 + 아래쪽
wm = Image.new('L', (TW, TH), 0); d = ImageDraw.Draw(wm)
for c, r in M['changed'] + M['filled']: d.polygon(hexpoly(c, r, 2.4), fill=255)
for c, r in M['sand']: d.polygon(hexpoly(c, r, 3.2), fill=255)
w = np.clip(ndi.gaussian_filter(np.asarray(wm, dtype=np.float32) / 255.0, PPU * 0.75) * 1.25 - 0.12, 0, 1)
out = new.copy(); a = w[:h0, :, None]; out[:h0] = old * (1 - a) + new[:h0] * a
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(T_NEW); np.save(T_NEW + '.w.npy', w.astype(np.float16)); d0 = np.abs(new - old).mean(2)[w < 0.001]; print('바탕 그림', out.shape, '새로 구운 화소의 비율', round(float(a.mean()), 3), '· 새로 굽지 않은 곳의 차이(평균)', round(float(d0.mean()), 3))
# 높이맵
A, B = jsv(M3_OLD, 'MAP3D'), jsv(tmpj, 'MAP3D')
def hm(J): return (J['hmin'] + np.frombuffer(base64.b64decode(J['hm']), dtype='<u2').astype(np.float64) * (J['hmax'] - J['hmin']) / 65535).reshape(J['GZ'], J['GX'])
HA, HB = hm(A), hm(B); GX, GZ = B['GX'], B['GZ']; zz, xx = np.mgrid[0:GZ, 0:GX].astype(np.float64); wz = zz / (GZ - 1) * B['WZ']; wx = xx / (GX - 1) * B['WX']
HO = ndi.map_coordinates(HA, [np.clip(wz / A['WZ'] * (A['GZ'] - 1), 0, A['GZ'] - 1), np.clip(wx / A['WX'] * (A['GX'] - 1), 0, A['GX'] - 1)], order=1, mode='nearest'); wg = ndi.map_coordinates(w, [np.clip(wz * PPU, 0, TH - 1), np.clip(wx * PPU, 0, TW - 1)], order=1, mode='nearest')
HN = HO * (1 - wg) + HB * wg; lo, hi = float(HN.min()), float(HN.max()); q = np.round((HN - lo) / (hi - lo) * 65535).astype('<u2'); mini = Image.open(T_NEW).convert('RGB').resize((220, int(round(220 * TH / TW))), Image.LANCZOS); mb = io.BytesIO(); mini.save(mb, 'JPEG', quality=72)
J = dict(A, WZ=B['WZ'], GZ=GZ, hmin=round(lo, 4), hmax=round(hi, 4), hm=base64.b64encode(q.tobytes()).decode(), roads=A['roads'] + B['roads'], mini='data:image/jpeg;base64,' + base64.b64encode(mb.getvalue()).decode()); open(M3_NEW, 'w', encoding='utf-8').write('var MAP3D=' + json.dumps(J, separators=(',', ':')) + ';\n'); os.remove(tmpj)
print('높이맵 %dx%d  %.2f..%.2f  옛 자리의 차이(그대로여야 할 곳) %.4f' % (GX, GZ, lo, hi, float(np.abs(HN - HO)[wg < 0.001].max())))
# 높이 단계(terrain15.py 의 셈): 바뀐 칸 · 새 줄만 다시 적는다
D, O = jsv(MD_NEW, 'MAPDATA'), jsv(MD_OLD, 'MAPDATA'); B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
def gy(x, z): return ndi.map_coordinates(HN, [np.clip(np.asarray(z) / J['WZ'] * (GZ - 1), 0, GZ - 1), np.clip(np.asarray(x) / J['WX'] * (GX - 1), 0, GX - 1)], order=1, mode='nearest')
S3 = math.sqrt(3); cc, rr = np.meshgrid(np.arange(W), np.arange(H)); X = S3 * (cc + 0.5 * (rr & 1)) + S3 / 2; Z = 1.5 * rr + 1; av = gy(X, Z)
for k in range(6): t = k * math.pi / 3 + math.pi / 6; av = av + gy(X + 0.8 * math.cos(t), Z + 0.8 * math.sin(t))
lv = np.clip(np.round(av / 7 / 0.1), 0, 35).astype(int); chg = {tuple(h) for h in M['changed']}; near = np.asarray(gy(X, Z)) * 0; e = []
wh = ndi.map_coordinates(w, [np.clip(Z * PPU, 0, TH - 1), np.clip(X * PPU, 0, TW - 1)], order=1, mode='nearest'); same = 0
for r in range(H):
    for c in range(W):
        k = r * W + c
        if r < H0 and (c, r) not in chg and wh[r, c] < 0.5: e.append(O['e'][k])
        else: e.append(B36[lv[r, c]])
D['e'] = ''.join(e); open(MD_NEW, 'w', encoding='utf-8').write('var MAPDATA=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';\n'); print('높이 단계를 새로 적은 옛 칸', sum(1 for k in range(W * H0) if e[k] != O['e'][k]))
