#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.31 기술 연구로 바뀌는 병종의 병사 그림 — 받은 그림(2 × 2 네 자세, tools/sol31_prompt.py)을 0.29 와 똑같은 손질(tools/sol29_make.py 의 함수를 그대로 쓴다)로 오려 띠 그림을 만들고,
   0.29 의 soldiers.js(본래 병종의 그림 — 손대지 않는다)에 새 열쇠만 덧붙여 쓴다.
   usage: sol31_make.py <raw31_dir> <out_dir> <old soldiers.js> <new soldiers.js> [raw29_dir]
   새 열쇠: bow1(강노병) · bow2(연노병) · cav1(철기병) · spear1(장창병) · halberd1(대순병) · ram1(벽력거를 미는 사람) + ram1_v(벽력거)
   사람의 키(원본 화소)는 0.29 의 값(눈으로 잰 PH)에 견주어 정한다: 같은 자로(auto_ph) 새 그림과 본래 병종의 그림(raw29)을 재서, 새 키 = 본래의 PH × (새 그림의 잰 값 ÷ 본래 그림의 잰 값).
   자의 치우침(깃 · 자루가 섞이는 정도)은 같은 병종끼리 비슷하므로 비율로는 지워진다. 환경 변수 PH_<key> 로 바꿀 수 있다."""
import sys, os, io, json
RAW, OUT, OLD_JS, NEW_JS = sys.argv[1:5]
RAW29 = sys.argv[5] if len(sys.argv) > 5 else os.path.join(os.path.dirname(os.path.abspath(RAW)), 'raw29')
HERE = os.path.dirname(os.path.abspath(__file__))
src = io.open(os.path.join(HERE, 'sol29_make.py'), encoding='utf-8').read().split('out = {}; log = []')[0]      # 함수와 표까지(그리는 대목 앞)
ns = {}; argv0 = sys.argv; sys.argv = ['sol29_make.py', RAW, OUT, NEW_JS]
exec(compile(src, 'sol29_make.py', 'exec'), ns)
sys.argv = argv0
BASE = {'u_bow1': 'u_bow', 'u_bow2': 'u_bow', 'u_cav1': 'u_cav', 'u_spear1': 'u_spear', 'u_halberd1': 'u_halberd', 'u_ram1': 'u_ram'}      # 담채 · 발 자리 · 칸의 차례는 본래 병종을 따른다
PH31 = {'u_bow1': 0, 'u_bow2': 0, 'u_cav1': 0, 'u_spear1': 0, 'u_halberd1': 312, 'u_ram1': 0}      # 0 = 본래 병종에 견주어 잰다(아래). 대순병은 눈금을 대고 눈으로 쟀다(투구 끝 152 ~ 발 462 — 큰 방패 때문에 자가 본래의 극병과 다르게 잰다: dev/scratch/v031/halberd_ruler.jpg)
def auto_ph(key, ps, base=None):
    """서 있는 그림(칸 0 — 충차는 사람 칸)에서 사람의 키를 어림한다: 그림의 위에서부터, 폭이 몸통 폭의 0.45 배를 넘는 첫 줄(= 투구)에서 맨 아래(발)까지.
    창 · 극 자루와 깃은 가늘어서 걸러진다. 기병은 그림 전체 높이(투구 ~ 발굽)."""
    import numpy as np
    base = base or BASE[key]
    order = ns['ORDER'].get(base, [0, 1, 2, 3]); i = order.index(0)
    a = ps[i][1] > 0.5; h, w = a.shape
    if base == 'u_cav':
        rows = np.where(a.sum(axis=1) > w * 0.25)[0]; return int(h - rows[0]) if len(rows) else h
    wid = a.sum(axis=1).astype(float); body = np.percentile(wid[wid > 0], 75)
    rows = np.where(wid > body * 0.45)[0]
    return int(h - rows[0]) if len(rows) else h
old = io.open(OLD_JS, encoding='utf-8').read()
assert old.startswith('var SOLDIERS=') and old.rstrip().endswith(';')
out = json.loads(old[len('var SOLDIERS='):].rstrip().rstrip(';')); log = []
CELL_PH, CAV_K = ns['CELL_PH'], ns['CAV_K']
for key in ['u_bow1', 'u_bow2', 'u_cav1', 'u_spear1', 'u_halberd1', 'u_ram1']:
    if not os.path.exists(os.path.join(RAW, key + '.png')): print('없음', key); continue
    base = BASE[key]; ps = ns['poses'](key); order = ns['ORDER'].get(base, [0, 1, 2, 3]); name = key[2:]
    people = [i for i, o in enumerate(order) if o != 'v']
    ns['RAW'] = RAW29; psb = ns['poses'](base); ns['RAW'] = RAW                      # 본래 병종의 그림을 같은 자로 잰다
    m_new, m_base = auto_ph(key, ps), auto_ph(base, psb, base)
    ph = float(os.environ.get('PH_' + key, PH31[key] or ns['PH'][base] * m_new / m_base))
    k = CELL_PH * (CAV_K if base == 'u_cav' else 1.0) / ph
    cells = [None] * 4
    for i in people:
        rgb, a, box = ps[i]; rgb = ns['wash'](rgb, a, base); f_rgb, f_a, pad = ns['finish'](rgb, a, k)
        cells[order[i]] = (f_rgb, f_a, ns['anchor'](f_a, base == 'u_cav'))
    if cells[3] is None: cells[3] = cells[0]
    out[name], nb = ns['strip'](cells, name); log.append('%-9s 잰 값 %d(본래 %d → 눈으로 잰 %d) → 사람 키 %4d화소 → 배율 %.3f · 칸 %d × %d · %d바이트' % (name, m_new, m_base, ns['PH'][base], ph, k, out[name]['cw'], out[name]['ch'], nb))
    if 'v' in order:
        rgb, a, box = ps[order.index('v')]; f_rgb, f_a, pad = ns['finish'](ns['wash'](rgb, a, base), a, k)
        out[name + '_v'], nb = ns['strip']([(f_rgb, f_a, f_a.shape[1] / 2.0)], name + '_v'); log.append('%-9s 수레 · 칸 %d × %d · %d바이트' % (name + '_v', out[name + '_v']['cw'], out[name + '_v']['ch'], nb))
with io.open(NEW_JS, 'w', encoding='utf-8') as f: f.write('var SOLDIERS=' + json.dumps(out, separators=(',', ':')) + ';\n')
for l in log: print(l)
print('열쇠', ' '.join(sorted(out)))
print('soldiers.js', os.path.getsize(NEW_JS), '(전', os.path.getsize(OLD_JS), ')')
