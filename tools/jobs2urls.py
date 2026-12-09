#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""jobs_wait 가 돌려준 글(붙여 넣은 것 — 표준 입력)에서 작업 번호와 결과 주소를 뽑아, private/<이름>_jobs.tsv 의 열쇠와 맞춰 private/<이름>_urls.tsv 에 덧붙인다(싣지 않는 파일).
   usage: jobs2urls.py <jobs.tsv> <urls.tsv> < 붙여 넣은 글      이미 있는 열쇠는 건너뛴다"""
import sys, re, os
jobs = {}
for ln in open(sys.argv[1], encoding='utf-8'):
    q = ln.rstrip('\n').split('\t')
    if len(q) >= 4: jobs[q[3]] = q[2]
have = set(l.split('\t')[0] for l in open(sys.argv[2], encoding='utf-8')) if os.path.exists(sys.argv[2]) else set()
txt = sys.stdin.read(); n = 0; bad = []
for m in re.finditer(r'https://[^\s"]+?_([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.(?:png|jpg|jpeg|webp|mp4|mp3|wav)', txt):
    k = jobs.get(m.group(1))
    if k and k not in have: open(sys.argv[2], 'a', encoding='utf-8').write('%s\t%s\n' % (k, m.group(0))); have.add(k); n += 1
for m in re.finditer(r'([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\s*\n?\s*status: (nsfw|failed|ip_detected)|([0-9a-f]{8}-[0-9a-f-]{27}),(nsfw|failed|ip_detected)', txt):
    j = m.group(1) or m.group(3); bad.append(jobs.get(j, j))
print('덧붙인 주소', n, '· 걸린 것', bad)
