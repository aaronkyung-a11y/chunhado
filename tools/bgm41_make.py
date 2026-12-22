# -*- coding: utf-8 -*-
"""v0.41 주마다의 음악 — art/raw41/bgm/ 의 받은 그대로(128kbps)를 bgm/<이름>.mp3(96kbps — 곡이 열셋 늘어 받는 양을 줄인다)로. 하는 일은 bgm33_make.py 와 같다(크기 -18.4 LUFS · 앞뒤의 빈 소리 · 끝이 끊기면 줄인다).
   python3 tools/bgm41_make.py        기록은 build/v041/bgm.log. 나는 들을 수 없다 — 길이 · 크기 · 끊김만 잰다."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bgm33_make import sh, dur, meas, ROOT
from bgm41_prompt import M
RAW = os.path.join(ROOT, 'art', 'raw41', 'bgm'); OUT = os.path.join(ROOT, 'bgm'); log = []
def tail_db(p, d):      # 끝 0.4초의 크기: 조용해지지 않고 끊기는가
    import re
    e = sh(['ffmpeg', '-hide_banner', '-nostats', '-ss', '%.2f' % (d - 0.4), '-i', p, '-af', 'volumedetect', '-f', 'null', '-']).stderr
    m = re.search(r'mean_volume: (-?[0-9.]+)', e); return float(m.group(1)) if m else -91.0
for k, ko, _ in M:
    src = os.path.join(RAW, k + '.mp3'); d = dur(src); I, pk, st, en = meas(src)
    a = en[0] if st and st[0] <= 0.05 and en else 0.0
    b = min(d, st[-1] + 1.0) if st and (len(en) < len(st) or en[-1] >= d - 0.05) and st[-1] > d - 8 else d
    gain = min(-18.4 - I, -1.0 - pk); L = b - a; tl = tail_db(src, d); fade = b == d and tl > I - 14      # 꼭대기가 넘치지 않는 만큼만 키운다
    af = 'atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS,volume=%.2fdB' % (a, b, gain) + (',afade=t=out:st=%.3f:d=2.5' % (L - 2.5) if fade else '')
    out = os.path.join(OUT, k + '.mp3')
    r = sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-c:a', 'libmp3lame', '-b:a', '96k', '-ar', '44100', '-ac', '2', '-map_metadata', '-1', out])
    if r.returncode: raise SystemExit(r.stderr[-500:])
    I2, pk2, st2, en2 = meas(out); mid = [x for x in st2 if 1.0 < x < dur(out) - 4]
    line = '%-8s %s  %.2f초 → %.2f초  %d바이트  크기 %.1f → %.1f LUFS(%+.1fdB) · 꼭대기 %.1f → %.1f dBFS  가운데 끊김 %d곳%s' % (k, ko, d, dur(out), os.path.getsize(out), I, I2, gain, pk, pk2, len(mid), '  끝 2.5초 줄임' if fade else '')
    print(line); log.append(line)
open(os.path.join(ROOT, 'build', 'v041', 'bgm.log'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
