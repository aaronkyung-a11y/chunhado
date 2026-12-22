#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.41 새 중국어 음성: 한 번에 여러 줄을 말한 원본(art/raw41/voice/<번호>.mp3)을 조용한 곳에서 줄마다 자르고, v0.13 과 같은 길(크기 · 앞뒤 · 끝)로 다듬어 voice/voice41.json 을 만든다.
   줄의 수와 토막의 수가 다르면 문턱을 바꿔 보고, 그래도 다르면 그 원본의 번호를 알린다(다시 뽑는다).  usage: voice41_make.py [--check]"""
import sys, os, json, base64, numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'voice41'))
sys.modules.pop('lines', None)
import importlib.util
sp = importlib.util.spec_from_file_location('lines41', os.path.join(ROOT, 'voice41', 'lines.py')); L41 = importlib.util.module_from_spec(sp); sp.loader.exec_module(L41)
import make_voice_v013 as M
SR = M.SR; RAW = os.path.join(ROOT, 'art', 'raw41', 'voice'); OUT = os.path.join(ROOT, 'art', 'raw41', 'cut'); os.makedirs(OUT, exist_ok=True)
def order():
    T = L41.takes(); A = [t for t in T if not (t[0][-1] in '123' and t[0][:-1].isascii())]; B = [t for t in T if t not in A]
    return [(i, t) for i, t in enumerate(A)] + [(100 + i, t) for i, t in enumerate(B)]
AL = {int(k): v for k, v in json.load(open(os.path.join(ROOT, 'voice41', 'align.json'))).items()}      # 받아쓰기(faster-whisper)를 대본과 맞춘 줄마다의 [시작, 끝] 초
def cut(x, no):
    """받아쓰기가 알려 준 두 줄 사이에서 가장 길게 조용한 곳의 가운데를 자른다 → (가장 짧은 틈, [[a, b] …])"""
    e = M.env(x, 0.03); m = np.percentile(e, 99); on = e > m * 0.05; A = AL[no]; at = []; gaps = []
    for k in range(len(A) - 1):
        lo, hi = max(0, int((A[k][1] - 0.7) * SR)), min(len(x), int((A[k + 1][0] + 0.7) * SR)); q = np.concatenate([[1], on[lo:hi].astype(int), [1]]); d = np.diff(q); a = np.where(d == -1)[0]; b = np.where(d == 1)[0]
        if not len(a): at.append((lo + hi) // 2); gaps.append(0); continue
        g = int(np.argmax(b - a)); at.append(lo + (a[g] + b[g]) // 2); gaps.append((b[g] - a[g]) / SR)
    ed = [0] + at + [len(x)]; return min(gaps), [[ed[k], ed[k + 1]] for k in range(len(A))]
def main():
    D = {}; T = {}; bad = []; rep = []
    for no, (key, prompt, lines) in order():
        p = os.path.join(RAW, '%03d.mp3' % no)
        if not os.path.exists(p): bad.append((no, key, '없음')); continue
        x = M.dec(p); r = cut(x, no)
        if len(r[1]) != len(lines) or r[0] < 0.12: bad.append((no, key, '두 줄 사이가 붙어 있다 (가장 짧은 틈 %.2f초)' % r[0]))
        if not r: continue
        for (name, zh, ko), (a, b) in zip(lines, r[1]):
            y = M.proc(x[a:b], 0); f = os.path.join(OUT, name.replace('@', 'at_') + '.mp3'); M.enc(y, f)
            by = open(f, 'rb').read(); D[name] = base64.b64encode(by).decode(); T[name] = [zh, ko]; rep.append((no, name, len(y) / SR, len(by), len(zh)))
    # 말의 길이가 글자 수에 견주어 이상한 것(한 글자에 0.09초 아래 · 0.75초 위)
    odd = [r for r in rep if r[2] / max(1, r[4] - 2) < 0.09 or r[2] / max(1, r[4] - 2) > 0.75]
    os.makedirs(os.path.join(ROOT, 'voice'), exist_ok=True)
    s = json.dumps({'D': D, 'T': T}, ensure_ascii=False, separators=(',', ':')); open(os.path.join(ROOT, 'voice', 'voice41.json'), 'w', encoding='utf8').write(s)
    print('줄 %d · 묶음 %d B · 길이 평균 %.2f초' % (len(D), len(s.encode()), sum(r[2] for r in rep) / max(1, len(rep)))); print('문제', bad); print('길이가 이상한 줄', [(r[0], r[1], round(r[2], 2), r[4]) for r in odd])
if __name__ == '__main__': main()
