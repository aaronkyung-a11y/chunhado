#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.53 지도: 남쪽 안쪽에 비어 있던 두 자리(형주와 익주 사이 · 양주의 남쪽)를 다닐 수 있는 땅으로 — 도시 여섯과 길, 산줄기와 숲, 감강 · 민강 · 오강.
   (12-23 20:45) "가운데가 넘 텅비었어" · (20:46) "여기도"
 - 바뀌는 칸은 변경(x)이던 칸과, 새 물길이 지나는 몇 칸 · 새 길이 넘는 산뿐이다. 거점은 맨 뒤에 붙인다(옛 저장이 이어진다).
 - 이 땅은 고도 자료(8비트)로는 거의 평지로 나온다. 실제로는 산이 많은 곳이라 이름난 산줄기를 어림해 놓고(RIDGE) 자료의 높낮이와 섞는다.
 - 북쪽의 하투(河套)와 막북은 그대로 변경이다. 그림만 모래땅으로 다시 칠한다(bake53.py).
usage: map53.py <geo_dir> <0.45 mapdata.js> <map45.json> <새 mapdata.js> <그림을 굽는 데 쓸 json> [그려 볼 png]"""
import sys, os, json, math, heapq
from collections import deque, Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import CITY_LL, GATE_LL, lcc_fwd, lcc_inv
GEO, SRC, J45, OUT_JS, OUT_JSON = sys.argv[1:6]; DBG = sys.argv[6] if len(sys.argv) > 6 else ''
Image.MAX_IMAGE_PIXELS = None; SQ3 = math.sqrt(3); W = 220; MARG = 9.5; VOID_DIST = 13; H1 = 282
# 이름 · 북위 · 동경 · 크기. 현대 지명 기준의 근사(약 0.1°, 기억에 의존 — 잰 값이 아니다)
NEW = [('부릉', 29.30, 108.17, 'S'),      # 涪陵 — 펑수이
       ('장가', 26.70, 107.50, 'S'),      # 牂牁 且蘭 — 푸취안
       ('울림', 23.12, 109.60, 'S'),      # 鬱林 布山 — 구이핑
       ('여릉', 27.05, 114.95, 'M'),      # 廬陵 — 지안
       ('건안', 27.03, 118.32, 'S'),      # 建安 — 젠어우
       ('동야', 26.08, 119.30, 'S')]      # 東冶(候官) — 푸저우
ROADS = [('강주', '부릉'), ('부릉', '무릉'), ('부릉', '장가'), ('건녕', '장가'), ('장가', '영릉'), ('장가', '울림'), ('울림', '창오'), ('울림', '교지'), ('영릉', '울림'),
         ('시상', '여릉'), ('장사', '여릉'), ('계양', '여릉'), ('여릉', '남해'), ('여릉', '건안'), ('시상', '건안'), ('회계', '건안'), ('건안', '동야')]
SEA = [('회계', '동야'), ('남해', '동야')]
# 산줄기(북위, 동경 …, 굵기): 이 땅의 이름난 줄기를 어림해 놓았다
RIDGE = [(1.25, [(28.7, 118.7), (27.75, 117.75), (26.9, 116.95), (25.9, 116.3), (25.1, 115.75)]),                      # 무이산
         (0.85, [(27.7, 119.35), (26.9, 118.95), (26.3, 118.75)]), (0.95, [(26.0, 118.0), (25.4, 117.4), (24.8, 116.7)]),       # 취봉 · 대운산
         (0.9, [(28.7, 120.5), (28.0, 120.0), (27.4, 119.7)]), (0.8, [(29.4, 118.4), (29.0, 117.8)]),                         # 괄창 · 회옥산
         (1.1, [(28.3, 114.25), (27.3, 114.05), (26.4, 113.95), (25.5, 114.1)]),                                         # 나소산
         (0.9, [(24.95, 114.7), (24.35, 115.5), (23.8, 116.0)]),                                                       # 구련산
         (1.2, [(29.7, 109.5), (28.8, 109.0), (28.0, 108.75), (27.5, 108.45)]),                                          # 무릉산
         (1.15, [(28.95, 107.75), (28.4, 107.0), (27.9, 106.2), (27.35, 105.5)]),                                         # 대루산
         (1.0, [(26.35, 108.6), (26.1, 107.6), (25.95, 106.6), (26.2, 105.5)]),                                          # 묘령
         (1.15, [(28.4, 111.0), (27.4, 110.4), (26.6, 110.0), (25.9, 109.7)]),                                           # 설봉산
         (1.0, [(26.0, 110.45), (25.3, 110.75)]), (1.0, [(25.1, 107.3), (24.4, 107.0), (23.8, 107.4)]), (0.95, [(24.7, 110.2), (24.1, 110.0), (23.6, 109.95)]), (0.9, [(25.3, 108.7), (24.7, 108.6)])]
s = open(SRC, encoding='utf-8').read(); i0 = s.index('var MAPDATA=') + 12; D, _ = json.JSONDecoder().raw_decode(s[i0:]); H0 = 216; assert (D['W'], D['H']) == (W, H1) and len(D['bases']) == 53, '0.45 의 지도가 아니다'
L = dict(CITY_LL); L.update(GATE_LL); L.pop('홍농', None); ll = np.array([v[:2] for v in L.values()]); bx, by = lcc_fwd(ll[:, 0], ll[:, 1])
HW = (bx.max() - bx.min()) / (W - 2 * MARG); RS = HW * SQ3 / 2; U = HW / SQ3; X0 = bx.min() - MARG * HW; Y0 = by.max() + MARG * RS
assert int(math.ceil((by.max() - by.min()) / RS + 2 * MARG)) == H0
H = H1; WX, WZ = SQ3 * (W + 0.5), 1.5 * H + 0.5
def center(c, r): return (SQ3 * (c + 0.5 * (r & 1)) + SQ3 / 2, 1.5 * r + 1.0)
def ll2w(la, lo): x, y = lcc_fwd(la, lo); return (np.asarray(x) - X0) / U, (Y0 - np.asarray(y)) / U
def w2ll(wx, wz): return lcc_inv(X0 + np.asarray(wx) * U, Y0 - np.asarray(wz) * U)
def inmap(c, r): return 0 <= c < W and 0 <= r < H
def w2hex(wx, wz):
    r0 = int(round((wz - 1.0) / 1.5)); best = None; bd = 1e18
    for r in (r0 - 1, r0, r0 + 1):
        c0 = int(round((wx - SQ3 / 2) / SQ3 - 0.5 * (r & 1)))
        for c in (c0 - 1, c0, c0 + 1):
            x, z = center(c, r); d = (x - wx) ** 2 + (z - wz) ** 2
            if d < bd: bd = d; best = (c, r)
    return best
NB = ([(1, 0), (-1, 0), (0, -1), (-1, -1), (0, 1), (-1, 1)], [(1, 0), (-1, 0), (1, -1), (0, -1), (1, 1), (0, 1)])
def nbrs(c, r): return [(c + a, r + b) for a, b in NB[r & 1] if inmap(c + a, r + b)]
def cube(c, r): return c - ((r - (r & 1)) >> 1), r
def dist(a, b): ax, az = cube(*a); bx_, bz = cube(*b); dx = ax - bx_; dz = az - bz; return max(abs(dx), abs(dz), abs(dx + dz))
def ring(c, r, n): return [(cc, rr) for rr in range(r - n, r + n + 1) for cc in range(c - n - 1, c + n + 2) if inmap(cc, rr) and dist((c, r), (cc, rr)) == n]
K = lambda c, r: r * W + c
# ---------- 고도 · 육지(mapgen2 와 같은 셈) ----------
dem = np.asarray(Image.open(os.path.join(GEO, 'elev_bump_4k.jpg')).convert('L'), dtype=np.float32); BOX = (92.0, 16.0, 130.0, 47.0); PPD = 80
def dem_at(la, lo): return ndi.map_coordinates(dem, [(90.0 - np.asarray(la)) / 180.0 * dem.shape[0] - 0.5, (np.asarray(lo) + 180.0) / 360.0 * dem.shape[1] - 0.5], order=1, mode='nearest')
def rast(fs, pick=None):
    im = Image.new('L', (int((BOX[2] - BOX[0]) * PPD), int((BOX[3] - BOX[1]) * PPD)), 0); d = ImageDraw.Draw(im)
    for f in fs:
        g = f['geometry']
        if not g or (pick and not pick(f['properties'])): continue
        for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
            for k, rg in enumerate(poly):
                a = np.asarray(rg, dtype=np.float64)
                if a[:, 0].max() < BOX[0] or a[:, 0].min() > BOX[2] or a[:, 1].max() < BOX[1] or a[:, 1].min() > BOX[3]: continue
                d.polygon([((x - BOX[0]) * PPD, (BOX[3] - y) * PPD) for x, y in a[:, :2]], fill=(255 if k == 0 else 0))
    return np.asarray(im, dtype=np.float32) / 255.0
def samp(R, la, lo): return ndi.map_coordinates(R, [(BOX[3] - np.asarray(la)) * PPD - 0.5, (np.asarray(lo) - BOX[0]) * PPD - 0.5], order=1, mode='nearest')
land = rast(json.load(open(os.path.join(GEO, 'land10.geojson')))['features']); lake = rast(json.load(open(os.path.join(GEO, 'lakes10.geojson')))['features'], lambda p: p.get('name') in {'Dongting Hu', 'Poyang Hu', 'Tai Hu', 'Chao Hu', 'Qinghai Hu'})
GS = 0.5; gx = np.arange(0, WX + GS, GS); gz = np.arange(0, WZ + GS, GS); GXX, GZZ = np.meshgrid(gx, gz); LAT, LON = w2ll(GXX, GZZ)
E = ndi.gaussian_filter(dem_at(LAT, LON), 0.7); LANDF = samp(land, LAT, LON) * (1 - samp(lake, LAT, LON)); REL = ndi.maximum_filter(E, size=7) - ndi.minimum_filter(E, size=7)
def gs(A, x, z): return ndi.map_coordinates(A, [np.asarray(z) / GS, np.asarray(x) / GS], order=1, mode='nearest')
cc, rr = np.meshgrid(np.arange(W), np.arange(H)); CX = SQ3 * (cc + 0.5 * (rr & 1)) + SQ3 / 2; CZ = 1.5 * rr + 1.0
hlat, hlon = w2ll(CX, CZ); hE = gs(E, CX, CZ); hREL = gs(REL, CX, CZ); hL = gs(LANDF, CX, CZ) * 0.4
for k in range(6): a = math.radians(60 * k); hL += gs(LANDF, CX + 0.6 * math.cos(a), CZ + 0.6 * math.sin(a)) * 0.1
RAW = {}
for r in range(H):
    for c in range(W): RAW[(c, r)] = 's' if hL[r, c] < 0.5 else ('m' if hREL[r, c] >= 26 or (hE[r, c] >= 95 and hREL[r, c] >= 15.6) else ('h' if hREL[r, c] >= 9 else 'p'))
J = json.load(open(J45, encoding='utf-8')); old = {(c, r): D['t'][K(c, r)] for r in range(H) for c in range(W)}; T = dict(old); TR45 = J['traw']
def comp(st, ok):
    q = deque(st); seen = set(st)
    while q:
        for v in nbrs(*q.popleft()):
            if v not in seen and ok(v): seen.add(v); q.append(v)
    return seen
# ---------- 채울 땅: 지도의 가장자리에 닿지 않는 변경 ----------
C, seen = set(), set()
for h in sorted(T):
    if T[h] != 'x' or h in seen: continue
    L_ = comp([h], lambda v: T[v] == 'x'); seen |= L_
    if not any(c in (0, W - 1) or r in (0, H - 1) for c, r in L_): C |= L_; print('채울 땅', len(L_), min(L_), max(L_))
B = [dict(b) for b in D['bases']]; BH = {(b['c'], b['r']): i for i, b in enumerate(B)}; PLO = {tuple(p) for v in D['plots'].values() for p in v}
KEEP = {v for b in B for v in [(b['c'], b['r'])] + ring(b['c'], b['r'], 1)} | PLO
def vnoise(x, y, s_, seed):
    def rnd(i, j): n = (i * 374761393 + j * 668265263 + seed * 2147483647) & 0xffffffff; n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0
    x /= s_; y /= s_; i, j = int(math.floor(x)), int(math.floor(y)); fx, fy = x - i, y - j; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    a = rnd(i, j) * (1 - fx) + rnd(i + 1, j) * fx; b = rnd(i, j + 1) * (1 - fx) + rnd(i + 1, j + 1) * fx; return a * (1 - fy) + b * fy
ROAD = {(c, r) for r in range(H) for c in range(W) if D['road'][K(c, r)] == '1'}; PL = {tuple(p) for v in D['plots'].values() for p in v}; COST = {'p': 1.0, 'h': 1.7, 'm': 5.0, 'w': 5.0, 'f': 1.3, 'd': 1.2}
def dev(h, a, b):
    (x0, y0), (x1, y1), (x2, y2) = center(*h), center(*a), center(*b); L_ = math.hypot(x2 - x1, y2 - y1) or 1.0
    t = max(0.0, min(1.0, ((x0 - x1) * (x2 - x1) + (y0 - y1) * (y2 - y1)) / (L_ * L_))); return math.hypot(x0 - (x1 + t * (x2 - x1)), y0 - (y1 + t * (y2 - y1))) / SQ3
def astar(a, b):
    pq = [(0, a)]; g = {a: 0}; pv = {}
    while pq:
        f, u = heapq.heappop(pq)
        if u == b: break
        if f - dist(u, b) * 0.6 > g[u] + 1e-9: continue
        for v in nbrs(*u):
            if (v in BH and v != b) or v in PL or T[v] in 'sx': continue
            t = T[v]; q = COST[t]
            if t != 'w': x, z = center(*v); q *= 0.7 + 0.9 * vnoise(x, z, 11.0, 23) + 0.35 * vnoise(x, z, 4.0, 5)
            if v in ROAD: q = min(q, 0.55) if t != 'w' else 2.5
            q += 0.06 * max(0.0, dev(v, a, b) - 3.0); ng = g[u] + q
            if v not in g or ng < g[v] - 1e-9: g[v] = ng; pv[v] = u; heapq.heappush(pq, (ng + dist(v, b) * 0.6, v))
    p = [b]
    while p[-1] != a: p.append(pv[p[-1]])
    return p[::-1]
# ---------- 산과 언덕 ----------
def segd(x, z, P):
    best = 1e9
    for (x1, z1), (x2, z2) in zip(P, P[1:]):
        L2 = (x2 - x1) ** 2 + (z2 - z1) ** 2 or 1.0; t = max(0.0, min(1.0, ((x - x1) * (x2 - x1) + (z - z1) * (z2 - z1)) / L2)); best = min(best, math.hypot(x - (x1 + t * (x2 - x1)), z - (z1 + t * (z2 - z1))))
    return best / SQ3
RG = [(k, [tuple(float(q) for q in ll2w(*p)) for p in P]) for k, P in RIDGE]; V = {}
for h in C:
    x, z = center(*h); x2, z2 = x + (vnoise(x, z, 6.0, 71) - 0.5) * 7, z + (vnoise(x, z, 6.0, 72) - 0.5) * 7; s_ = 0.0
    for k, P in RG: d_ = segd(x2, z2, P); s_ = max(s_, k * math.exp(-(d_ / 3.1) ** 2))
    V[h] = 0.62 * s_ + 0.30 * min(1.0, float(hREL[h[1], h[0]]) / 24.0) + 0.42 * (vnoise(x, z, 5.0, 73) - 0.5) + 0.30 * (vnoise(x, z, 2.4, 74) - 0.5) + 0.10
for h in C: T[h] = 'm' if V[h] > 0.60 else ('h' if V[h] > 0.30 else 'p')
for h in sorted(C):                                              # 홀로 선 산 한 칸은 언덕으로
    if T[h] == 'm' and sum(T[v] == 'm' for v in nbrs(*h)) < 2: T[h] = 'h'
# ---------- 물길: 감강(파양호 → 여릉) · 민강(건안 → 동야 → 바다) · 오강(부릉 → 장강) ----------
def dens(p, st=0.25):
    out = [p[0]]
    for i in range(1, len(p)):
        (x0, z0), (x1, z1) = p[i - 1], p[i]; n = max(1, int(math.hypot(x1 - x0, z1 - z0) / st)); out += [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n) for k in range(1, n + 1)]
    return out
RIV = []; WNEW = {}
def cut(name, pts, pick, label):
    """물줄기에서 pick 이 참인 토막을 큰 강으로"""
    P = dens([tuple(q) for q in pts]); seg = []; 
    for p in P + [None]:
        if p is not None and pick(p): seg.append(p); continue
        if len(seg) > 6:
            RIV.append(dict(name=name, major=True, pts=[[round(a, 2), round(b, 2)] for a, b in seg[::3] + [seg[-1]]]))
            for q in seg:
                h = w2hex(*q)
                if inmap(*h) and T[h] not in 'sw' and h not in KEEP: WNEW[h] = label
        seg = []
def wh(n): la, lo = [(a, b) for m, a, b, _ in NEW if m == n][0]; return tuple(float(q) for q in ll2w(la, lo))
yl, ja, dy, fl = wh('여릉'), wh('건안'), wh('동야'), wh('부릉')
for rv in J['rivers']:
    n, P = rv['name'], rv['pts']; xs = [p[0] for p in P]
    if n == 'Gan': cut(n, P, lambda p: p[1] < yl[1] + 2.0 and p[1] > 200, '감강')
    if n == 'Min' and max(xs) > 250: cut(n, P, lambda p: p[1] > ja[1] - 1.5, '민강')
    if n == 'Wu': cut(n, P, lambda p: p[1] < fl[1] + 2.0 and p[0] < fl[0] + 14, '오강')
for h in WNEW: T[h] = 'w'
print('새 물길', Counter(WNEW.values()))
# ---------- 거점 ----------
for n, la, lo, sz in NEW:
    h = w2hex(*wh(n)); 
    if T[h] in 'sw' or h in PLO: h = sorted((dist(h, v) * 10 + abs(v[1] - h[1]), v) for k in (1, 2, 3) for v in ring(h[0], h[1], k) if T[v] not in 'sw' and v not in PLO)[0][1]
    BH[h] = len(B); B.append(dict(n=n, k='city', c=h[0], r=h[1], sz=sz)); T[h] = 'p'
    for k in (1, 2, 3, 4):
        for v in ring(h[0], h[1], k):
            if v not in C: continue
            if T[v] == 'm': T[v] = 'p' if k <= 2 else 'h'
            elif T[v] == 'h' and k <= 2: T[v] = 'p'
    wd = min([dist(h, v) for v in T if T[v] in 'sw' and dist(h, v) < 12] or [99]); print(n, h, '물까지', wd)
BI = {b['n']: i for i, b in enumerate(B)}
# ---------- 길 ----------
E1 = [list(e) for e in D['edges']]; PATHS = []; NR = set()
for a, b in ROADS:
    A, C_ = B[BI[a]], B[BI[b]]; p = astar((A['c'], A['r']), (C_['c'], C_['r'])); E1.append([BI[a], BI[b], len(p) - 1]); PATHS.append(p); print('길', a, b, len(p) - 1)
    for h in p[1:-1]:
        if h not in ROAD: NR.add(h)
        ROAD.add(h)
        if T[h] == 'm': T[h] = 'h'
for h in list(NR):
    for v in nbrs(*h):
        if T[v] == 'm' and v in C: T[v] = 'h'
# ---------- 부지 ----------
NP = {'L': 16, 'M': 13, 'S': 10}; PLOT = {n: [list(p) for p in v] for n, v in D['plots'].items()}; claimed = set(PLO)
for n, la, lo, sz in NEW:
    b = B[BI[n]]; ch = (b['c'], b['r']); sel = []
    pool = [h for k in (2, 3, 4) for h in ring(ch[0], ch[1], k) if h not in ROAD and h not in BH and h not in claimed and T[h] not in 'swmx']
    while len(sel) < NP[sz]: pool.sort(key=lambda h: (0 if any(v in sel for v in nbrs(*h)) else 1, dist(h, ch), {'p': 0, 'h': 1}.get(T[h], 2), h[1], h[0])); sel.append(pool.pop(0))
    for h in sel: claimed.add(h); T[h] = 'p'
    PLOT[n] = [list(h) for h in sel]
# ---------- 물목: 민강을 바다와 건안까지 잇는다 ----------
def dig(nm, src, goal):                                         # map45.py 의 셈: 산 · 거점 둘레 · 부지를 피해 가장 가까운 물길을 판다
    kp = KEEP | claimed | {v for b in B for v in [(b['c'], b['r'])] + ring(b['c'], b['r'], 1)}; pq = [(0, h) for h in sorted(src)]; dd = {h: 0 for h in src}; pv = {}; heapq.heapify(pq)
    while pq:
        k, u = heapq.heappop(pq)
        if k > dd[u]: continue
        if goal(u):
            n = 0; path = []
            while u is not None:
                path.append(u)
                if T[u] not in 'sw': WNEW[u] = nm; T[u] = 'w'; n += 1
                u = pv.get(u)
            RIV.append(dict(name=nm, major=True, pts=[[round(q, 2) for q in center(*h)] for h in path])); print('물목', nm, n); return
        for v in nbrs(*u):
            if v in kp or T[v] in 'mx': continue
            q = 0.2 if T[v] in 'sw' else (1.0 if T[v] in 'pf' else 1.5)
            if v in ROAD: q += 1.0
            if k + q < dd.get(v, 1e9): dd[v] = k + q; pv[v] = u; heapq.heappush(pq, (k + q, v))
    raise SystemExit('물길을 못 냄: ' + nm)
mj = comp([h for h in WNEW if WNEW[h] == '민강' and T[h] == 'w'], lambda v: T[v] == 'w')
sea = comp([(219, 200)], lambda v: T[v] == 's')
dig('민강', mj, lambda h: h in sea)
bj = B[BI['건안']]; dig('민강', mj, lambda h: 1 < dist(h, (bj['c'], bj['r'])) <= 2)
og = comp([h for h in WNEW if WNEW[h] == '오강'], lambda v: T[v] == 'w'); gg = comp([h for h in WNEW if WNEW[h] == '감강'], lambda v: T[v] in 'sw'); print('오강이 닿은 물', len(og), '감강이 닿은 물', len(gg))
# ---------- 숲 ----------
bhx = list(BH)
for h in sorted(C):
    if T[h] not in 'ph' or h in ROAD or h in claimed or h in BH: continue
    x, z = center(*h); n = 0.6 * vnoise(x, z, 8.0, 7) + 0.4 * vnoise(x, z, 3.4, 11)
    if n > (0.56 if T[h] == 'p' else 0.55) and all(dist(h, b) > 1 for b in bhx if abs(b[0] - h[0]) < 3): T[h] = 'f'
# ---------- 이어짐: 산에 갇힌 빈터는 산으로 ----------
R = comp([(B[0]['c'], B[0]['r'])], lambda v: T[v] not in 'msx'); bad = [b['n'] for b in B if (b['c'], b['r']) not in R]; assert not bad, bad
isl = [h for h in C if T[h] in 'phf' and h not in R]; shore = 0
for h in isl:
    L_ = comp([h], lambda v: T[v] in 'phf')
    if not any(T[v] == 's' for q in L_ for v in nbrs(*q)): T[h] = 'm'
    else: shore += 1
print('갇힌 칸', len(isl), '가운데 바닷가의 섬', shore)
# ---------- 이주(대만)로 가는 뱃길: 동야 앞바다와 섬 앞바다 사이의 먼바다를 세 칸 너비로 ----------
D_ = {h: 0 for h in T if T[h] not in 'sw'}; q = deque(D_)
while q:
    u = q.popleft()
    if D_[u] >= 6: continue
    for v in nbrs(*u):
        if T[v] == 's' and v not in D_: D_[v] = D_[u] + 1; q.append(v)
ISL = comp([(205, 230)], lambda v: T[v] not in 's'); assert 200 < len(ISL) < 700 and not any(h in BH for h in ISL), len(ISL)
near = comp([h for h in ISL], lambda v: T[v] == 's' and v in D_); port = (B[BI['동야']]['c'], B[BI['동야']]['r'])
main = comp([min((h for h in D_ if T[h] == 's' and h not in near), key=lambda h: dist(h, port))], lambda v: T[v] == 's' and v in D_ and v not in near)
pq = deque(sorted(main)); pv = {h: None for h in main}; end = None
while pq and end is None:
    u = pq.popleft()
    for v in nbrs(*u):
        if T[v] == 's' and v not in pv:
            pv[v] = u; pq.append(v)
            if v in near: end = v; break
lane = set(); u = end
while u is not None: lane |= {u} | {v for v in nbrs(*u) if T[v] == 's'}; u = pv[u]
lane = sorted(h for h in lane if h not in D_); print('이주로 가는 뱃길', len(lane), '칸, 섬', len(ISL), '칸', '섬에 닿는 곳', end)
wn = {k: list(v) for k, v in D['wn'].items()}
for h, n in sorted(WNEW.items(), key=lambda q: K(*q[0])):
    if T[h] == 'w': wn.setdefault(n, []).append(K(*h))
for a, b in SEA: E1.append([BI[a], BI[b], dist((B[BI[a]]['c'], B[BI[a]]['r']), (B[BI[b]]['c'], B[BI[b]]['r'])), 1])
WET45 = {h for h in T if D['wn'] and T[h] == 's'}
tstr = ''.join(T[(c, r)] for r in range(H) for c in range(W)); lakes = {k for v in D['wn'].values() for k in v}
rstr = ''.join('1' if (c, r) in ROAD and not (T[(c, r)] == 's' and K(c, r) in lakes) else '0' for r in range(H) for c in range(W))
out = dict(D, t=tstr, road=rstr, bases=B, edges=E1, plots=PLOT, wn=wn, wx=[K(*h) for h in lane], isle=K(205, 230))
open(OUT_JS, 'w', encoding='utf-8').write('var MAPDATA=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
chg = [h for h in sorted(T, key=lambda h: K(*h)) if T[h] != old[h]]; lost = [h for h in chg if h not in C]
traw = ''.join(T[(c, r)] if T[(c, r)] != 'x' else TR45[K(c, r)] for r in range(H) for c in range(W))
LOOP = [(37.6, 105.9), (38.8, 106.5), (40.2, 106.7), (40.95, 107.4), (40.9, 109.6), (40.6, 111.3), (39.3, 111.5), (38.2, 111.0), (36.9, 110.8), (35.9, 110.5), (35.6, 109.6), (36.3, 108.2), (36.8, 107.2)]      # 하투(오르도스)의 모래땅 — 갈 수 없는 것은 그대로, 그림만
Q_ = [tuple(float(q) for q in ll2w(*p)) for p in LOOP]
def inside(p, Q):
    x, y = p; k = False
    for i in range(len(Q)):
        (x1, y1), (x2, y2) = Q[i], Q[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: k = not k
    return k
SAND = [h for h in sorted(T) if T[h] == 'x' and inside(center(*h), Q_)]; print('모래땅으로 칠할 칸', len(SAND))
json.dump(dict(out, traw=traw, paths=[[list(h) for h in p] for p in PATHS], rivers=J['rivers'] + RIV, chan=J['chan'], lake=J['lake'], changed=[list(h) for h in chg], filled=[list(h) for h in sorted(C)], sand=[list(h) for h in SAND], grid=J['grid']), open(OUT_JSON, 'w', encoding='utf-8'), ensure_ascii=False)
print('칸', Counter(tstr)); print('채운 땅', Counter(T[h] for h in C)); print('본디 열려 있던 칸 가운데 바뀐 것', len(lost), Counter((old[h], T[h]) for h in lost))
if DBG:
    SC = 5; im = Image.new('RGB', (int(WX * SC), int(WZ * SC)), (20, 30, 60)); d = ImageDraw.Draw(im); COL = {'p': (222, 222, 180), 'h': (190, 170, 115), 'm': (120, 95, 75), 'w': (60, 120, 220), 's': (90, 150, 200), 'f': (110, 160, 105), 'd': (225, 205, 150), 'x': (70, 70, 70)}
    def poly(c, r, k=1.0): x, z = center(c, r); return [((x + k * math.cos(math.radians(60 * i - 30))) * SC, (z + k * math.sin(math.radians(60 * i - 30))) * SC) for i in range(6)]
    for r in range(H):
        for c in range(W):
            d.polygon(poly(c, r), fill=COL[tstr[K(c, r)]])
            if rstr[K(c, r)] == '1': d.polygon(poly(c, r, 0.45), fill=(150, 40, 20))
    for h in lane: d.polygon(poly(*h, k=0.5), fill=(255, 255, 255))
    for v in PLOT.values():
        for h in v: d.polygon(poly(*h, k=0.6), fill=(255, 255, 255))
    for b in B: x, z = center(b['c'], b['r']); d.ellipse([x * SC - 6, z * SC - 6, x * SC + 6, z * SC + 6], fill=(255, 230, 0) if b['k'] == 'city' else (255, 60, 60), outline=(0, 0, 0))
    im.save(DBG)
