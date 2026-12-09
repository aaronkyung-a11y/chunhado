# -*- coding: utf-8 -*-
"""v0.37 영상 고치기 — 네 편(207 · 190 · 221 · 234)에서 어색하다고 한 장면을 새로 찍은 짧은 장면(art/vid37/fix_*.mp4)으로 갈아 끼워 video/<이름>.mp4 를 다시 만든다.
   python3 tools/vid37_make.py [이름 …]        기록은 build/v037/video.log.   만드는 법(색 다듬기 · 소리 높이 · 줄이기)은 tools/vid33_make.py 그대로다.
   갈아 끼우는 자리는 장면이 바뀌는 그림(ffmpeg 의 scene 값으로 찾은 때)에 맞췄다:
     207  원본 0 ~ 17.375초 + 새 7초(초려를 나선다) + 원본 23.833초부터          — 갈대 골짜기가 터지는 장면을 뺐다
     190  원본 0 ~ 23.833초 + 새 6초(연합군을 바라보는 뒷모습)                    — 손과 창이 맞지 않던 끝 장면을 뺐다
     221  원본 0 ~ 7.958초 + 새 장면의 0 ~ 1.9초(불화살을 메겨 쏜다) + 새 장면의 3.958초부터(불화살이 진영에 떨어진다) + 원본 17.0초부터
          — 꼬리에 불이 달린 화살과 박힌 글자를 뺐다. 새 장면의 1.9 ~ 3.958초(하늘로 오르는 화살)는 쓰지 않는다: 불은 앞쪽에 붙었으나 화살촉 모양이 뒤쪽에 그려져 다시 어색했다.
          새 장면의 왼쪽 아래 구석에 낙관 같은 옅은 붉은 얼룩(14 × 10 픽셀)이 있어, 그 장면만 가장자리를 조금 잘라 낸다(왼쪽 16 · 아래 28 픽셀 → 다시 720 × 1280)
     234  새 장면의 0 ~ 7.0초(두 손은 소매 안) + 원본 8.792 ~ 18.042초(별이 떨어진다) + 새 12초(등불이 꺼지고 군사가 물러난다) — 손이 둘로 보이던 장면과 수레를 뺐다.
          새 첫 장면의 7초 뒤(얼굴을 크게 잡으며 눈동자가 파랗게 빛난다)는 쓰지 않는다
   새 장면의 소리는 갈아 끼우기 전에 원본의 소리 높이에 맞춘다(따로 만든 소리라 크기가 다르다)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vid33_make as M
ROOT = M.ROOT; FIX = os.path.join(ROOT, 'art', 'vid37'); WORK = os.path.join(ROOT, 'build', 'v037')
SEG = dict(
    era_207=[('era_207', 0, 17.375, 0), ('fix_era_207_s3', 0, None, 0), ('era_207', 23.8333, None, 0)],
    era_190=[('era_190', 0, 23.8333, 0), ('fix_era_190_s5', 0, None, 0)],
    era_221=[('era_221', 0, 7.9583, 0), ('fix_era_221_s2', 0, 1.9, 0), ('fix_era_221_s2', 3.9583, None, 0), ('era_221', 17.0, None, 0)],
    era_234=[('fix_era_234_s1', 0, 7.0, 0), ('era_234', 8.7917, 18.0417, 0), ('fix_era_234_s4', 0, None, 0)],
)
VF = dict(fix_era_221_s2='crop=704:1252:16:0,scale=720:1280:flags=lanczos')      # 구석의 얼룩을 잘라 낸다
def level(name):
    """새 장면의 소리를 그 편 원본의 높이에 맞춘 파일(build/v037/_lv_<이름>.mkv)을 만든다 → 그 길"""
    era = name[4:11]; src = os.path.join(FIX, name + '.mp4'); out = os.path.join(WORK, '_lv_%s.mkv' % name)
    l0 = M.loud(M.path(era)); l1 = M.loud(src); g = 0.0 if (l0 is None or l1 is None) else max(-12.0, min(12.0, l0 - l1))
    vc = ['-vf', VF[name], '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv420p'] if name in VF else ['-c:v', 'copy']
    r = M.sh(['ffmpeg', '-v', 'error', '-y', '-i', src] + vc + ['-af', 'volume=%.2fdB' % g, '-c:a', 'pcm_s16le', out])
    if r.returncode: raise SystemExit('level %s: %s' % (name, r.stderr[-400:]))
    print('  %s  %.2f초  소리 %s → 원본 %s (%+.1fdB)' % (name, M.dur(src), l1, l0, g))
    return out
if __name__ == '__main__':
    names = sys.argv[1:] or sorted(SEG)
    os.makedirs(WORK, exist_ok=True); M.WORK = WORK
    if os.environ.get('OUT'): M.OUT = os.path.abspath(os.environ['OUT'])      # 다른 곳에 먼저 만들어 볼 때(OUT=<폴더>)
    if not os.path.isdir(M.LUT) or len(os.listdir(M.LUT)) < 5:
        r = M.sh([sys.executable, os.path.join(ROOT, 'tools', 'vid33_lut.py'), M.LUT, '49']); print(r.stdout.strip())
    log = []; tmp = []
    for n in names:
        M.SEG[n] = SEG[n]
        for f, a, b, x in SEG[n]:
            if f.startswith('fix_') and f not in M.SRC: M.SRC[f] = level(f); tmp.append(M.SRC[f])
        M.make(n, log)
    for p in tmp: os.remove(p)
    open(os.path.join(WORK, 'video.log'), 'a', encoding='utf-8').write('\n'.join(log) + '\n')
