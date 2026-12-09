#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""결과 주소를 private/<이름>_urls.tsv 에 덧붙인다(싣지 않는 파일). 주소의 꼴이 <앞부분>hf_<날짜>_<시각>_<작업 번호>.<확장자> 라서 작업 번호의 앞 여덟 자와 시각만 받으면 된다.
   usage: urls_from_times.py <jobs.tsv> <urls.tsv> <앞부분(…/hf_날짜_)> <ext> <앞여덟자:시각> …      앞부분은 인자로만 받는다(이 파일에 적지 않는다)"""
import sys, os
jobs = {}
for ln in open(sys.argv[1], encoding='utf-8'):
    q = ln.rstrip('\n').split('\t')
    if len(q) >= 4: jobs[q[3][:8]] = (q[2], q[3])
have = set(l.split('\t')[0] for l in open(sys.argv[2], encoding='utf-8')) if os.path.exists(sys.argv[2]) else set()
n = 0
for a in sys.argv[5:]:
    p, t = a.split(':'); k, j = jobs[p]
    if k in have: continue
    open(sys.argv[2], 'a', encoding='utf-8').write('%s\t%s%s_%s.%s\n' % (k, sys.argv[3], t, j, sys.argv[4])); have.add(k); n += 1
print('덧붙인 주소', n)
