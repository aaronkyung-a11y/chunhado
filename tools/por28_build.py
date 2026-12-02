#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.28 초상 묶음을 다시 만든다 — 색을 고친 그림(tools/por28_fix.py fix → art/fix28/)에서, 자르는 법은 그대로.
   main  <raw_main> <out_assets.js>   주요 인물 265장(src/assets.js). 0.19 와 같은 인자(SKEW=0.12 · TITLE · FOCUS=por7_focus · 256 320 72 52)로 자르고,
                                      0.22.1 처럼 이각의 흉상만 손으로 고친 얼굴 상자(art/por0221_focus.tsv)로 다시 자른 것으로 바꾼다.
                                      원본 폴더(art/raw18m)를 주면 지금의 src/assets.js 와 글자 하나 다르지 않다(확인함).
   all   <fix_dir> <out_dir>          main + 개별 253(make_pack24 p253) + 공용 120(make_pack24 pool) → <out_dir>/assets.js · assets_p253.js · assets_pool.js
                                      (make_pack24 는 src/assets_<묶음>.js 에 쓰므로 그것을 <out_dir> 로 옮겨 적고, src/ 에도 둔다)
   환경 변수 FACES_MAIN / FACES_P253 / FACES_POOL = 얼굴 상자 파일(다시 그린 그림이 섞였을 때 — 기본은 0.27 의 것)"""
import sys, os, io, re, subprocess, tempfile, shutil
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PREV = os.path.join(ROOT, 'build/assets.v027.js')
def keys_of(js):
    s = io.open(js, encoding='utf-8').read(); i0, i1 = s.index('var PORTRAITS'), s.index('var SCENES')
    return re.findall(r'"([a-z0-9_]+)":"', s[i0:i1])
def run_v08(raw, faces, out, js, roster, env_add):
    env = dict(os.environ); env.update(env_add)
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/make_assets_v08.py'), raw, faces, out, js, os.path.join(ROOT, 'build/assets.v093.js'), roster, '256', '320', '72', '52'], env=env, capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-800:]
    return r.stdout
def build_main(raw, out_js, out_dir=None):
    td = tempfile.mkdtemp(prefix='por28_'); ros = os.path.join(td, 'roster.js'); keys = keys_of(PREV)
    io.open(ros, 'w', encoding='utf-8').write('var X=[' + ','.join('{"por":"%s"}' % k for k in keys) + '];')
    faces = os.path.join(ROOT, os.environ.get('FACES_MAIN', 'art/por18_faces_all.tsv'))
    a_js = os.path.join(td, 'a.js'); b_js = os.path.join(td, 'b.js')
    log = run_v08(raw, faces, out_dir or os.path.join(td, 'out'), a_js, ros, {'SKEW': '0.12', 'TITLE': os.path.join(ROOT, 'art/title18/title.jpg'), 'FOCUS': os.path.join(ROOT, os.environ.get('FOCUS_MAIN', 'art/por7_focus.tsv'))})
    run_v08(raw, faces, os.path.join(td, 'out2'), b_js, ros, {'SKEW': '0', 'TITLE': os.path.join(ROOT, 'art/title18/title.jpg'), 'FOCUS': os.path.join(ROOT, 'art/por0221_focus.tsv')})
    a = io.open(a_js, encoding='utf-8').read(); b = io.open(b_js, encoding='utf-8').read()
    def bust(s, k):
        i0, i1 = s.index('var PORTRAITS'), s.index('var SCENES'); m = re.search(r'"%s":"([A-Za-z0-9+/=]+)"' % re.escape(k), s[i0:i1]); assert m, k; return m.group(1), i0 + m.start(1), i0 + m.end(1)
    for k in os.environ.get('REBUST', 'lijue').split(','):
        if not k: continue
        old, s0, s1 = bust(a, k); new, _, _ = bust(b, k); a = a[:s0] + new + a[s1:]
    io.open(out_js, 'w', encoding='utf-8', newline='\n').write(a)
    shutil.rmtree(td, ignore_errors=True)
    return log
cmd = sys.argv[1]
if cmd == 'main':
    print(build_main(sys.argv[2], sys.argv[3])[-400:]); print(os.path.getsize(sys.argv[3]))
elif cmd == 'all':
    FIX, OUT = sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
    print(build_main(os.path.join(FIX, 'main'), os.path.join(OUT, 'assets.js'), os.path.join(OUT, 'main'))[-300:])
    for pack, faces in (('p253', os.environ.get('FACES_P253', 'art/por26_faces.tsv')), ('pool', os.environ.get('FACES_POOL', 'art/por24_faces.tsv'))):
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/make_pack24.py'), pack, os.path.join(FIX, pack), os.path.join(ROOT, faces), os.path.join(OUT, pack)], capture_output=True, text=True, cwd=ROOT)
        assert r.returncode == 0, r.stderr[-800:]
        print(r.stdout.strip().split('\n')[0]); shutil.copyfile(os.path.join(ROOT, 'src/assets_%s.js' % pack), os.path.join(OUT, 'assets_%s.js' % pack))
    for f in ('assets.js', 'assets_p253.js', 'assets_pool.js'): print(f, os.path.getsize(os.path.join(OUT, f)))
