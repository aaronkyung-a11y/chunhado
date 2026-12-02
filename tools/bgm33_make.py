# -*- coding: utf-8 -*-
"""v0.33 음악 만들기 — art/raw33/bgm/ 의 받은 그대로(128kbps)를 게임에 넣을 파일(bgm/<이름>.mp3 — 112kbps, 옛 여덟 곡과 같다)로.
   python3 tools/bgm33_make.py        기록은 build/v033/bgm.log
   하는 일: ① 소리 크기를 그 갈래의 옛 곡 높이에 맞춘다(TARGET — 잰 값: 평시 -18.4 · 긴장 -18.9 · 전투 -16.8 LUFS) ② 앞의 빈 소리를 걷고 끝의 빈 소리는 1초만 남긴다
            ③ 끝이 조용해지지 않고 끊기는 곡(FADE)은 마지막 2.5초를 줄인다. 나는 들을 수 없다 — 길이 · 크기 · 끊김만 잰다."""
import os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'art', 'raw33', 'bgm'); OUT = os.path.join(ROOT, 'bgm'); WORK = os.path.join(ROOT, 'build', 'v033')
TARGET = dict(field3=-18.4, field4=-18.4, field5=-18.4, tense2=-18.9, battle3=-16.8, battle4=-16.8, duel=-16.8, siege=-16.8)
FADE = ('field5', 'tense2')
def sh(a): return subprocess.run(a, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
def dur(p): return float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).stdout.strip())
def meas(p):
    e = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    i = re.findall(r'I:\s*(-?[0-9.]+) LUFS', e); pk = re.findall(r'Peak:\s*(-?[0-9.]+) dBFS', e)
    s = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'silencedetect=noise=-45dB:d=0.7', '-f', 'null', '-']).stderr
    st = [float(x) for x in re.findall(r'silence_start: (-?[0-9.]+)', s)]; en = [float(x) for x in re.findall(r'silence_end: (-?[0-9.]+)', s)]
    return float(i[-1]), float(pk[-1]), st, en
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True); log = []
    for k in TARGET:
        src = os.path.join(RAW, k + '.mp3'); d = dur(src); I, pk, st, en = meas(src)
        a = en[0] if st and st[0] <= 0.05 and en else 0.0                                   # 앞의 빈 소리
        b = min(d, st[-1] + 1.0) if st and (len(en) < len(st) or en[-1] >= d - 0.05) and st[-1] > d - 8 else d      # 끝의 빈 소리는 1초만
        gain = TARGET[k] - I; L = b - a
        af = 'atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS,volume=%.2fdB' % (a, b, gain)
        if k in FADE: af += ',afade=t=out:st=%.3f:d=2.5' % (L - 2.5)
        out = os.path.join(OUT, k + '.mp3')
        r = sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-c:a', 'libmp3lame', '-b:a', '112k', '-ar', '44100', '-ac', '2', '-map_metadata', '-1', out])
        if r.returncode: raise SystemExit(r.stderr[-500:])
        I2, pk2, st2, en2 = meas(out); mid = [x for x in st2 if 1.0 < x < dur(out) - 4]
        line = '%-8s %.2f초 → %.2f초  %d바이트  크기 %.1f → %.1f LUFS(%+.1fdB) · 꼭대기 %.1f → %.1f dBFS  가운데 끊김 %d곳%s' % (
            k, d, dur(out), os.path.getsize(out), I, I2, gain, pk, pk2, len(mid), '  끝 2.5초 줄임' if k in FADE else '')
        print(line); log.append(line)
    open(os.path.join(WORK, 'bgm.log'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
