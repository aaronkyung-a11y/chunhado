# -*- coding: utf-8 -*-
"""v0.44: 저장소의 archive 가지에 옛 스냅샷을 더한다(이미 있는 것은 그대로 둔다 — 지우는 일은 없다).
   까닭: main 은 GitHub Pages 가 그대로 올리는 가지라 1GB 를 넘기면 안 된다(안내 한도). 옛 판 55벌이 900MB 를 차지했다.
   python3 tools/archive_repo.py <archive 가지를 푼 폴더> 0.41 [0.42 …]      그 폴더는 git worktree add <폴더> archive 로 만든다"""
import os, re, shutil, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); dst = sys.argv[1]
BAD = [w for w in re.findall(r"'([^']+)'", re.search(r"^BAD = \((.*)\)$", open(os.path.join(ROOT, 'tools', 'deploy_repo.py'), encoding='utf-8').read(), re.M).group(1))]
assert os.path.isdir(os.path.join(dst, 'versions')), 'archive 가지를 푼 폴더가 아니다'
todo = []
for v in sys.argv[2:]:
    h = 'versions/chunhado-v%s.html' % v; t = 'dev/sources-v%s.txt' % v; s = open(os.path.join(ROOT, h), encoding='utf-8').read(); todo += [h, t]
    slim = ''.join(l for l in s.split('\n') if len(l) < 4000)
    src = '\n'.join(q for q in open(os.path.join(ROOT, t), encoding='utf-8').read().split('\n=====8<===== ') if not q.startswith(('tools/pack_sources.py', 'tools/deploy_repo.py')))
    for b in BAD:
        if b in slim or b in src: raise SystemExit('올릴 수 없음: %s 에 %r' % (v, b))
    for n in sorted(set(re.findall(r'data/((?:por|scn)-[a-z0-9]+-[0-9a-f]{8})\.json', s))):      # 이 스냅샷이 받아 쓰는 그림 묶음
        if not os.path.exists(os.path.join(dst, 'data', n + '.json')): todo.append('data/%s.json' % n)
    for n in sorted(set(re.findall(r'data/(terrain-[0-9a-f]{8}\.jpg)', s))):                  # v0.45: 바탕 그림
        if not os.path.exists(os.path.join(dst, 'data', n)): todo.append('data/' + n)
for rel in todo:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p): p = os.path.join(ROOT, 'dist', 'artifact', rel)
    if not os.path.exists(p): p = os.path.join(ROOT, 'build', 'oldpacks', os.path.basename(rel))
    q = os.path.join(dst, rel); os.makedirs(os.path.dirname(q), exist_ok=True)
    if os.path.exists(q): print('이미 있다', rel); continue
    shutil.copyfile(p, q); print('더함', rel, os.path.getsize(q))
