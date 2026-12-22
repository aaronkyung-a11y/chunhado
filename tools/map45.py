#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.45 지도: ① 남쪽으로 66줄을 더한다(216 → 282 — 뇌주와 해남도 사이의 물목까지) — 교지 · 남해 · 창오와 그 길, 서강 · 홍하  ② 호수를 연다(운몽택 · 동정호 · 파양호 · 소호 · 태호)와 물목.
   (12-21 20:41) "일단 a'" · (12-23 00:32) "교지는 왜 없지?"
 - 칸 번호는 r*W + c 라서 아래로 줄을 더해도 옛 칸의 번호는 그대로다(옛 저장이 이어진다). 거점은 맨 뒤에 붙인다.
 - 지형은 0.2 의 생성기(mapgen2.py)와 같은 자료 · 같은 셈이다: 고도 그림 → 평지 · 구릉 · 산, Natural Earth 의 해안 · 강, 길은 A*, 길에서 13칸 넘게 먼 땅은 변경.
 - 옛 칸은 호수 · 물목이 된 칸과, 변경이었다가 새 길 가까이 들어와 열린 칸만 바뀐다.
usage: map45.py <geo_dir> <옛 mapdata.js> <새 mapdata.js> <그림을 굽는 데 쓸 json> [그려 볼 png]"""
import sys, os, json, math, heapq
from collections import deque, Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import CITY_LL, GATE_LL, lcc_fwd, lcc_inv
GEO, SRC, OUT_JS, OUT_JSON = sys.argv[1:5]; DBG = sys.argv[5] if len(sys.argv) > 5 else ''
Image.MAX_IMAGE_PIXELS = None; SQ3 = math.sqrt(3); W = 220; MARG = 9.5; VOID_DIST = 13; H1 = 282
NEW = [('창오', 23.48, 111.30, 'S'), ('남해', 23.13, 113.26, 'M'), ('교지', 21.12, 105.95, 'M')]      # 蒼梧 廣信(우저우) · 南海 番禺(광저우) · 交趾 龍編(박닌). 현대 지명 기준의 근사(약 0.1°)
ROADS = [('영릉', '창오'), ('계양', '남해'), ('창오', '남해'), ('창오', '교지'), ('건녕', '교지')]
SEA = [('회계', '남해'), ('남해', '교지')]      # 바닷길(길을 그리지는 않는다 — 이웃 거점으로만 잇는다)
s = open(SRC, encoding='utf-8').read(); i0 = s.index('var MAPDATA=') + 12; D, _ = json.JSONDecoder().raw_decode(s[i0:]); H0 = D['H']; assert (D['W'], H0) == (W, 216), '옛 지도가 아니다'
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
old = {(c, r): D['t'][K(c, r)] for r in range(H0) for c in range(W)}
chk = Counter((old[h] == 's') == (RAW[h] == 's') for h in old if h[1] > 150); print('바다 · 뭍이 옛 지도와 같은 칸(아래쪽)', chk)
T = {h: (old[h] if h in old and old[h] != 'x' else RAW[h]) for h in RAW}
# ---------- 강 ----------
HUANG = [(113.55, 34.95), (114.15, 35.12), (114.55, 35.58), (115.02, 35.90), (115.55, 36.20), (116.10, 36.62), (116.70, 37.03), (117.35, 37.42), (117.95, 37.72), (118.55, 37.95), (119.0, 38.1)]
MAJ = {'Huang', 'Chang Jiang', 'Yangtze', 'Han', 'Huai', 'Wei'}; MAJ_S = {'Xi', 'Xun', 'Quan', 'Yu', 'Hong'}      # 남쪽에서 새로 큰 강으로 치는 것: 서강(심강 · 욱강)과 홍하
MINOR = {'Jinsha', 'Yuan', 'Gan', 'Min', 'Jialing', 'Wu', 'Xiang', 'Fen', 'Luan', 'Liao', 'Zhang', 'Qin', 'Jing', 'Tuo', 'Hai', 'Yongding', 'Sanggan', 'Hudi', 'Ying', 'Dan', 'Fuchun', 'Dadu', 'Yalong', 'Daling', 'Yi', 'Xi', 'Hongshui', 'Nanpan', 'Bei', 'Dong', 'You', 'Yu', 'Xun', 'Quan', 'Hong', 'Zuo', 'Yong', 'Liu', 'Da', 'Mei'}
RIV = []
def dens(p, st=0.25):
    out = [p[0]]
    for i in range(1, len(p)):
        (x0, z0), (x1, z1) = p[i - 1], p[i]; n = max(1, int(math.hypot(x1 - x0, z1 - z0) / st)); out += [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n) for k in range(1, n + 1)]
    return out
def addr(nm, mj, a):
    a = np.asarray(a, dtype=np.float64); x, z = ll2w(a[:, 1], a[:, 0]); seg = []
    for p in list(zip(x.tolist(), z.tolist())) + [(1e9, 0)]:
        if -4 <= p[0] <= WX + 4 and -4 <= p[1] <= WZ + 4: seg.append(p)
        else:
            if len(seg) > 1: RIV.append(dict(name=nm, major=mj, pts=seg))
            seg = []
for f in json.load(open(os.path.join(GEO, 'rivers10.geojson')))['features']:
    g = f['geometry']; nm = f['properties'].get('name')
    if not g or (nm not in MAJ and nm not in MINOR): continue
    for line in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
        a = [(q[0], q[1]) for q in line if BOX[0] <= q[0] <= BOX[2] and BOX[1] <= q[1] <= BOX[3]]
        if len(a) < 2: continue
        if nm == 'Huang':
            a = [q for q in a if q[0] <= 113.55]
            if len(a) < 2: continue
            if abs(a[-1][0] - 113.55) < 0.6: a = a + HUANG[1:]
            elif abs(a[0][0] - 113.55) < 0.6: a = HUANG[::-1][:-1] + a
        south = nm in MAJ_S and max(q[1] for q in a) < 24.2 and min(q[0] for q in a) > 104.4 if nm != 'Hong' else False
        if nm == 'Hong':                                      # 홍하는 하류(북위 21.6 아래)만 큰 강으로
            lo = [q for q in a if q[1] <= 21.75 and q[0] > 104.6]; hi = [q for q in a if q[1] > 21.7 or q[0] <= 104.65]
            if len(lo) > 1: addr(nm, True, lo)
            if len(hi) > 1: addr(nm, False, hi)
            continue
        addr(nm, nm in MAJ or south, a)
NEWW = set()
for rv in RIV:
    if not rv['major']: continue
    for x, z in dens(rv['pts']):
        h = w2hex(x, z)
        if inmap(*h) and T[h] != 's' and (h[1] >= H0 or old[h] == 'x'): T[h] = 'w'; NEWW.add(h)
print('큰 강', Counter(r['name'] for r in RIV if r['major']), '새 강 칸', len(NEWW))
# ---------- 거점 ----------
B = [dict(b) for b in D['bases']]; BH = {(b['c'], b['r']): i for i, b in enumerate(B)}
for n, la, lo, sz in NEW:
    h = w2hex(*[float(q) for q in ll2w(la, lo)])
    if T[h] in 'sw': h = sorted((dist(h, v) * 10 + abs(v[1] - h[1]), v) for k in (1, 2, 3) for v in ring(h[0], h[1], k) if T[v] not in 'sw')[0][1]
    BH[h] = len(B); B.append(dict(n=n, k='city', c=h[0], r=h[1], sz=sz)); T[h] = 'p'; print(n, h)
    for k in (1, 2, 3):
        for v in ring(h[0], h[1], k):
            if T[v] == 'm': T[v] = 'p' if k == 1 else 'h'
            elif T[v] == 'h' and k == 1: T[v] = 'p'
BI = {b['n']: i for i, b in enumerate(B)}
# ---------- 길 ----------
def vnoise(x, y, s_, seed):
    def rnd(i, j): n = (i * 374761393 + j * 668265263 + seed * 2147483647) & 0xffffffff; n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0
    x /= s_; y /= s_; i, j = int(math.floor(x)), int(math.floor(y)); fx, fy = x - i, y - j; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    a = rnd(i, j) * (1 - fx) + rnd(i + 1, j) * fx; b = rnd(i, j + 1) * (1 - fx) + rnd(i + 1, j + 1) * fx; return a * (1 - fy) + b * fy
ROAD = {(c, r) for r in range(H0) for c in range(W) if D['road'][K(c, r)] == '1'}; PL = {tuple(p) for v in D['plots'].values() for p in v}; COST = {'p': 1.0, 'h': 1.7, 'm': 5.0, 'w': 5.0, 'f': 1.3, 'd': 1.2}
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
            if (v in BH and v != b) or v in PL or T[v] == 's': continue
            t = T[v]; q = COST[t]
            if t != 'w': x, z = center(*v); q *= 0.7 + 0.9 * vnoise(x, z, 11.0, 23) + 0.35 * vnoise(x, z, 4.0, 5)
            if v in ROAD: q = min(q, 0.55) if t != 'w' else 2.5
            q += 0.06 * max(0.0, dev(v, a, b) - 3.0); ng = g[u] + q
            if v not in g or ng < g[v] - 1e-9: g[v] = ng; pv[v] = u; heapq.heappush(pq, (ng + dist(v, b) * 0.6, v))
    p = [b]
    while p[-1] != a: p.append(pv[p[-1]])
    return p[::-1]
E1 = [list(e) for e in D['edges']]; PATHS = []; NR = set()
for a, b in ROADS:
    A, C = B[BI[a]], B[BI[b]]; p = astar((A['c'], A['r']), (C['c'], C['r'])); E1.append([BI[a], BI[b], len(p) - 1]); PATHS.append(p); print('길', a, b, len(p) - 1)
    for h in p[1:-1]:
        if h not in ROAD: NR.add(h)
        ROAD.add(h)
        if T[h] == 'm': T[h] = 'h'
for h in list(NR):
    for v in nbrs(*h):
        if T[v] == 'm' and (v[1] >= H0 or old[v] == 'x'): T[v] = 'h'
# ---------- 부지 ----------
NP = {'L': 16, 'M': 13, 'S': 10}; PLOT = {n: [list(p) for p in v] for n, v in D['plots'].items()}; claimed = set(PL)
for n, la, lo, sz in NEW:
    b = B[BI[n]]; ch = (b['c'], b['r']); sel = []
    pool = [h for k in (2, 3, 4) for h in ring(ch[0], ch[1], k) if h not in ROAD and h not in BH and h not in claimed and T[h] not in 'swm']
    while len(sel) < NP[sz]: pool.sort(key=lambda h: (0 if any(v in sel for v in nbrs(*h)) else 1, dist(h, ch), {'p': 0, 'h': 1}.get(T[h], 2), hREL[h[1], h[0]], h[1], h[0])); sel.append(pool.pop(0))
    for h in sel: claimed.add(h); T[h] = 'p'
    PLOT[n] = [list(h) for h in sel]
# ---------- 호수와 물목(옛 땅) ----------
LAKES = {'운몽택': [(30.33, 112.62), (30.62, 113.15), (30.58, 113.85), (30.28, 113.95), (29.98, 113.55), (29.88, 112.95), (30.08, 112.55)],
         '동정호': [(29.55, 113.12), (29.45, 112.55), (29.05, 112.3), (28.68, 112.62), (28.75, 112.95), (29.2, 113.08)],
         '파양호': [(29.72, 116.2), (29.55, 116.0), (29.1, 115.98), (28.66, 116.15), (28.72, 116.72), (29.15, 116.7), (29.5, 116.45)],
         '소호': [(31.72, 117.3), (31.76, 117.75), (31.45, 117.9), (31.36, 117.38)], '태호': [(31.52, 119.95), (31.52, 120.42), (31.2, 120.55), (30.92, 120.3), (30.92, 119.92), (31.2, 119.85)]}
def inside(p, Q):
    x, y = p; k = False
    for i in range(len(Q)):
        (x1, y1), (x2, y2) = Q[i], Q[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: k = not k
    return k
KEEP = {v for b in B for v in [(b['c'], b['r'])] + ring(b['c'], b['r'], 1)} | claimed; WN = {}
for n, P in LAKES.items():
    Q = [tuple(float(q) for q in ll2w(*p)) for p in P]
    for r in range(int(min(q[1] for q in Q) / 1.5) - 2, int(max(q[1] for q in Q) / 1.5) + 3):
        for c in range(int(min(q[0] for q in Q) / SQ3) - 2, int(max(q[0] for q in Q) / SQ3) + 3):
            if inside(center(c, r), Q) and T[(c, r)] not in 'sx' and (c, r) not in KEEP: WN[(c, r)] = n
for h in WN: T[h] = 's'
def comp(st, ok):
    q = deque(st); seen = set(st)
    while q:
        for v in nbrs(*q.popleft()):
            if v not in seen and ok(v): seen.add(v); q.append(v)
    return seen
sea = comp([max((h for h in T if T[h] == 's' and h[0] == W - 1), key=lambda h: h[1])], lambda v: T[v] == 's')
for h in sorted(T):                                             # 옛 지도에 이미 있던 안쪽 물(동정 · 파양 · 태호 · 소호 · 청해)에 이름을
    if T[h] == 's' and h not in sea and h not in WN:
        best = min(LAKES, key=lambda n: min(math.hypot(center(*h)[0] - float(ll2w(*p)[0]), center(*h)[1] - float(ll2w(*p)[1])) for p in LAKES[n])); d_ = min(math.hypot(center(*h)[0] - float(ll2w(*p)[0]), center(*h)[1] - float(ll2w(*p)[1])) for p in LAKES[best]); WN[h] = best if d_ < 14 else '호수'
CH = {}
def dig(nm, src, goal):                                         # 가장 가까운 물길을 판다(산 · 거점 둘레 · 부지는 피한다)
    pq = [(0, h) for h in sorted(src)]; dd = {h: 0 for h in src}; pv = {}; heapq.heapify(pq)
    while pq:
        k, u = heapq.heappop(pq)
        if k > dd[u]: continue
        if goal(u):
            while u is not None:
                if T[u] not in 'sw': CH.setdefault(u, nm)
                u = pv.get(u)
            return
        for v in nbrs(*u):
            if v in KEEP or T[v] in 'mx': continue
            q = 0.2 if T[v] in 'sw' or v in CH else (1.0 if T[v] == 'p' else 1.6)
            if v in ROAD: q += 0.5
            if k + q < dd.get(v, 1e9): dd[v] = k + q; pv[v] = u; heapq.heappush(pq, (k + q, v))
    raise SystemExit('물길을 못 냄: ' + nm)
def comps(ch): 
    seen = set(); out = []
    for h in sorted(T):
        if T[h] == ch and h not in seen: L_ = comp([h], lambda v: T[v] == ch); seen |= L_; out.append(L_)
    return sorted(out, key=len, reverse=True)
rv = comps('w'); yz = next(L_ for L_ in rv if any(dist(h, (BC['c'], BC['r'])) <= 3 for h in L_ for BC in [B[BI['강릉']]])); huai = next(L_ for L_ in rv if any(dist(h, (B[BI['수춘']]['c'], B[BI['수춘']]['r'])) <= 4 for h in L_))
def lk(n): return {h for h in WN if WN[h] == n}
def core(n): return max((comp([h], lambda v: WN.get(v) == n) for h in sorted(lk(n))[::7]), key=len)
def by(n, k=2): b = B[BI[n]]; return {h for h in ring(b['c'], b['r'], k) if h not in KEEP and T[h] not in 'mx'}
Y = lambda h: h in yz; S_ = lambda h: h in sea
if not any(v in sea for h in yz for v in nbrs(*h)): dig('장강 어귀', yz, S_)
for n, nm in (('소호', '유수구'), ('태호', '태호의 물길'), ('동정호', '동정호 어귀'), ('파양호', '파양호 어귀'), ('운몽택', '운몽의 물목')):
    if not (comp(core(n), lambda v: T[v] in 'sw' or v in CH) & yz): dig(nm, core(n), Y)      # 호수의 몸통에서 물로 이어져 장강에 닿는가(둘레의 작은 못은 세지 않는다)
dig('상강', core('동정호'), lambda h: h in by('장사')); dig('원강', core('동정호'), lambda h: h in by('무릉')); dig('태호의 물길', core('태호'), lambda h: h in by('오')); dig('유수구', core('소호'), lambda h: h in by('여강')); dig('회수', huai, S_); dig('전당강', by('회계'), S_)
for n in ('남해', '창오', '교지'):                                 # 새 도시도 물에 닿게
    if not any(T[h] in 'sw' for k in (1, 2) for h in ring(B[BI[n]]['c'], B[BI[n]]['r'], k)): dig({'남해': '주강', '창오': '서강', '교지': '홍하'}[n], by(n), lambda h: T[h] in 'sw' and (h in sea or T[h] == 'w'))
xi = next(L_ for L_ in comps('w') if any(dist(h, (B[BI['창오']]['c'], B[BI['창오']]['r'])) <= 3 for h in L_)); hong = next(L_ for L_ in comps('w') if any(dist(h, (B[BI['교지']]['c'], B[BI['교지']]['r'])) <= 4 for h in L_))
for L_, nm in ((xi, '서강 어귀'), (hong, '홍하 어귀')):
    if not any(v in sea for h in L_ for v in nbrs(*h)): dig(nm, L_, S_)
for h in CH: T[h] = 'w'
print('호수 칸', Counter(WN.values()), '물목', Counter(CH.values()), '길이 물에 잠긴 칸', sum(1 for h in ROAD if h in WN or h in CH))
# ---------- 변경 · 숲 ----------
near = {h: 0 for h in list(ROAD) + list(BH) + list(claimed)}; dq = deque(near)
while dq:
    u = dq.popleft()
    if near[u] >= VOID_DIST: continue
    for v in nbrs(*u):
        if v not in near: near[v] = near[u] + 1; dq.append(v)
def oldvoid(h): return h[1] < H0 and old[h] == 'x'
far = {h for h in T if h not in near and T[h] != 's' and (h[1] >= H0 or oldvoid(h))} | {h for h in T if oldvoid(h) and h[1] < 190}
VOID = {h for h in far if h[1] < 190 or h[0] in (0, W - 1) or h[1] == H - 1}; dq = deque(VOID)
while dq:
    for v in nbrs(*dq.popleft()):
        if v in far and v not in VOID: VOID.add(v); dq.append(v)
bhx = list(BH); opened = 0
for h in sorted(T):
    if h in VOID or T[h] not in 'ph' or h in ROAD or h in claimed or h in BH or not (h[1] >= H0 or oldvoid(h)): continue
    x, z = center(*h); la = hlat[h[1], h[0]]; n = 0.6 * vnoise(x, z, 9.0, 7) + 0.4 * vnoise(x, z, 3.4, 11); opened += oldvoid(h)
    if T[h] == 'p':
        if n > 0.70 - 0.10 * max(min((34.0 - la) / 6.0, 1.0), 0.0) and all(dist(h, b) > 1 for b in bhx): T[h] = 'f'
    elif n > 0.80 - 0.26 * max(min((34.5 - la) / 5.0, 1.0), 0.0): T[h] = 'f'
print('변경에서 열린 옛 칸', opened)
# ---------- 이어짐 ----------
def reach(ok): return comp([(B[0]['c'], B[0]['r'])], ok)
R = reach(lambda v: T[v] not in 'ms' and v not in VOID); bad = [b['n'] for b in B if (b['c'], b['r']) not in R]; assert not bad, bad
# 옛 지도에서 이어져 있던 이웃 거점의 길이 물에 끊기지 않았는가(강은 건널 수 있으니 뭍 + 강으로 본다)
isl = [h for h in T if T[h] in 'pfhd' and h not in VOID and h not in R]; print('섬이 된 땅', len(isl))
for h in isl:
    if h[1] < H0 and old[h] not in 'xsm': print('  옛 땅이 섬이 됨', h, old[h])
tstr = ''.join('x' if (c, r) in VOID else T[(c, r)] for r in range(H) for c in range(W)); rstr = ''.join('1' if (c, r) in ROAD and (c, r) not in WN else '0' for r in range(H) for c in range(W))
for a, b in SEA: E1.append([BI[a], BI[b], dist((B[BI[a]]['c'], B[BI[a]]['r']), (B[BI[b]]['c'], B[BI[b]]['r'])), 1])
wn = {}
for h, n in sorted({**WN, **CH}.items(), key=lambda q: K(*q[0])): wn.setdefault(n, []).append(K(*h))
def simp(p, eps=0.12):
    if len(p) < 3: return p
    (x0, z0), (x1, z1) = p[0], p[-1]; L_ = math.hypot(x1 - x0, z1 - z0) or 1e-9; dm, im = 0, 0
    for i in range(1, len(p) - 1):
        d = abs((p[i][0] - x0) * (z1 - z0) - (p[i][1] - z0) * (x1 - x0)) / L_
        if d > dm: dm, im = d, i
    return [p[0], p[-1]] if dm <= eps else simp(p[:im + 1], eps)[:-1] + simp(p[im:], eps)
out = dict(D, H=H, t=tstr, road=rstr, bases=B, edges=E1, plots=PLOT, e=D['e'] + '0' * (W * (H - H0)), wn=wn); out.pop('t0', None)      # t0(0.15 에서 산을 넓히기 전의 지형)는 게임이 보지 않는다
open(OUT_JS, 'w', encoding='utf-8').write('var MAPDATA=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
chg = [(c, r) for r in range(H0) for c in range(W) if tstr[K(c, r)] != D['t'][K(c, r)]]
json.dump(dict(out, traw=''.join(T[(c, r)] for r in range(H) for c in range(W)), paths=[[list(h) for h in p] for p in PATHS], rivers=[dict(name=q['name'], major=q['major'], pts=[[round(x, 2), round(z, 2)] for x, z in simp(q['pts'])]) for q in RIV],
               chan=[[list(h), n] for h, n in CH.items()], lake=[list(h) for h in WN if WN[h] != '호수'], changed=[list(h) for h in chg], grid=dict(X0=X0, Y0=Y0, U=U, HW=HW, WX=WX, WZ=WZ)), open(OUT_JSON, 'w', encoding='utf-8'), ensure_ascii=False)
_fx = np.arange(0, WX + 0.2, 0.2); _fz = np.arange(0, WZ + 0.2, 0.2); FX, FZ = np.meshgrid(_fx, _fz); la, lo = w2ll(FX, FZ); np.save(os.path.join(os.path.dirname(os.path.abspath(OUT_JSON)), 'landmask.npy'), (samp(land, la, lo) * (1 - samp(lake, la, lo))).astype(np.float32))
print('칸', Counter(tstr), '· 옛 칸 가운데 바뀐 것', len(chg), Counter((D['t'][K(*h)], tstr[K(*h)]) for h in chg).most_common(12))
if DBG:
    SC = 5; im = Image.new('RGB', (int(WX * SC), int(WZ * SC)), (20, 30, 60)); d = ImageDraw.Draw(im); COL = {'p': (222, 222, 180), 'h': (190, 170, 115), 'm': (120, 95, 75), 'w': (60, 120, 220), 's': (90, 150, 200), 'f': (110, 160, 105), 'd': (225, 205, 150), 'x': (60, 58, 55)}
    def poly(c, r, k=1.0): x, z = center(c, r); return [((x + k * math.cos(math.radians(60 * i - 30))) * SC, (z + k * math.sin(math.radians(60 * i - 30))) * SC) for i in range(6)]
    for r in range(H):
        for c in range(W):
            d.polygon(poly(c, r), fill=COL[tstr[K(c, r)]])
            if rstr[K(c, r)] == '1': d.polygon(poly(c, r, 0.45), fill=(150, 40, 20))
    for v in PLOT.values():
        for h in v: d.polygon(poly(*h, k=0.6), fill=(255, 255, 255))
    for b in B: x, z = center(b['c'], b['r']); d.ellipse([x * SC - 6, z * SC - 6, x * SC + 6, z * SC + 6], fill=(255, 230, 0) if b['k'] == 'city' else (255, 60, 60), outline=(0, 0, 0))
    im.save(DBG)
