#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.37 만든 그림을 받는다: private/<이름>_urls.tsv(열쇠 <탭> 주소 — 싣지 않는 파일)를 읽어 art/<폴더>/raw/<열쇠>.png 로.
   usage: dl_item37.py <urls.tsv> <out_dir>      이미 받은 것은 건너뛴다"""
import sys, os, subprocess
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); n = 0
for ln in open(src, encoding='utf-8'):
    q = ln.rstrip('\n').split('\t')
    if len(q) < 2 or not q[1].startswith('https://'): continue
    p = os.path.join(out, q[0] + os.path.splitext(q[1].split('?')[0])[1])
    if os.path.exists(p) and os.path.getsize(p) > 1000: continue
    r = subprocess.run(['curl', '-sS', '-f', '--max-time', '120', '-o', p, q[1]], capture_output=True, text=True)
    print(q[0], 'ok' if r.returncode == 0 else 'FAIL ' + r.stderr.strip()[:80], os.path.getsize(p) if os.path.exists(p) else 0); n += 1
print('받은 것', n)
