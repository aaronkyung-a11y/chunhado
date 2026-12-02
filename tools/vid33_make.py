# -*- coding: utf-8 -*-
"""v0.33 영상 만들기 — art/raw33/ 의 받은 그대로(720×1280 · 약 5Mbps)를 게임에 넣을 파일(video/<이름>.mp4 — 540×960 · H.264 + AAC)로.
   python3 tools/vid33_make.py [이름 …]        이름을 주지 않으면 16편 모두. 기록은 build/v033/video.log
   하는 일: ① 갈아 끼울 장면이 있으면 잇는다(SEG) ② 색 다듬기 표(tools/vid33_lut.py — 포인트색 하나만 남긴다)를 입힌다
            ③ 소리 크기를 한 높이(-18 LUFS)로 맞추고 끝 0.8초는 줄인다 ④ 540×960 · crf 27(최대 1300kbps) · faststart 로 줄인다.
   넣는 쪽이 받은 파일에는 색 정보가 적혀 있지 않다 — 720p 이므로 BT.709 로 읽고, 줄인 파일에는 BT.709 라고 적는다."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'art', 'raw33'); OUT = os.path.join(ROOT, 'video'); WORK = os.path.join(ROOT, 'build', 'v033')
LUT = os.path.join(WORK, 'lut')
ACC = dict(era_184='yellow', era_190='red', era_194='red', era_200='red', era_207='blue', era_219='green', era_221='red', era_227='blue', era_234='blue',
           end_cao='red', end_liu='green', end_sun='red', end_yuan='purple', end_dong='red', end_lu='red', intro='red')
SRC = dict(era_200=os.path.join(ROOT, 'art', 'vid27', 'guandu_pilot.mp4'))          # 0.27 에서 만들어 사용자가 본 관도편
# 갈아 끼우기: (파일, 시작, 끝[None = 끝까지], 앞 장면과 겹쳐 넘기는 시간)
SEG = dict(
    era_219=[('era_219', 0, 8.75, 0), ('fix_era_219_s2', 0, None, 0), ('era_219', 15.0, None, 0.5)],
    era_227=[('fix_era_227_s1', 0, None, 0), ('era_227', 7.5833, None, 0)],
    intro=[('intro', 0, 14.4583, 0), ('fix_intro_s3', 0, None, 0), ('intro', 22.125, None, 0)],
)
TARGET = -18.0
def sh(a, **k): return subprocess.run(a, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **k)
def path(n): return SRC.get(n) or os.path.join(RAW, n + '.mp4')
def dur(p): return float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).stdout.strip())
def loud(p):
    e = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-']).stderr
    m = re.findall(r'I:\s*(-?[0-9.]+) LUFS', e); return float(m[-1]) if m else None
def join(name, tmp):
    """SEG 대로 이어 tmp(무손실에 가까운 중간 파일)로 쓴다. 이을 것이 없으면 원본 길을 돌려준다."""
    segs = SEG.get(name)
    if not segs: return path(name)
    ins, fc, lens = [], [], []
    for i, (f, a, b, x) in enumerate(segs):
        p = path(f); ins += ['-i', p]; b = dur(p) if b is None else b; L = b - a; lens.append(L)
        fc.append('[%d:v]trim=start=%.4f:end=%.4f,setpts=PTS-STARTPTS,fps=24,format=yuv420p,settb=AVTB[v%d]' % (i, a, b, i))      # xfade 는 두 줄의 시간 단위 · 빠르기가 같아야 한다
        fc.append('[%d:a]atrim=start=%.4f:end=%.4f,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st=%.4f:d=0.03[a%d]' % (i, a, b, max(0, L - 0.03), i))
    v, au, t = 'v0', 'a0', lens[0]
    for i in range(1, len(segs)):
        x = segs[i][3]
        if x > 0:
            fc.append('[%s][v%d]xfade=transition=fade:duration=%.3f:offset=%.4f[vx%d]' % (v, i, x, t - x, i)); fc.append('[%s][a%d]acrossfade=d=%.3f[ax%d]' % (au, i, x, i)); t += lens[i] - x
        else:
            fc.append('[%s][v%d]concat=n=2:v=1:a=0,fps=24,settb=AVTB[vx%d]' % (v, i, i)); fc.append('[%s][a%d]concat=n=2:v=0:a=1[ax%d]' % (au, i, i)); t += lens[i]
        v, au = 'vx%d' % i, 'ax%d' % i
    r = sh(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[%s]' % v, '-map', '[%s]' % au,
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', tmp])
    if r.returncode: raise SystemExit('join %s: %s' % (name, r.stderr[-600:]))
    return tmp
def make(name, log):
    os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
    tmp = os.path.join(WORK, '_join_%s.mkv' % name); src = join(name, tmp)
    d = dur(src); l0 = loud(src); gain = 0.0 if l0 is None else max(-12.0, min(12.0, TARGET - l0))
    vf = ('scale=iw:ih:in_color_matrix=bt709:in_range=tv,format=gbrp,lut3d=%s,scale=540:960:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p'
          % os.path.join(LUT, ACC[name] + '.cube').replace('\\', '/'))
    af = 'volume=%.2fdB,alimiter=limit=0.89:level=disabled,afade=t=out:st=%.3f:d=0.8' % (gain, max(0, d - 0.8))
    out = os.path.join(OUT, name + '.mp4')
    r = sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', vf, '-af', af, '-r', '24',
            '-c:v', 'libx264', '-preset', 'slow', '-crf', '27', '-maxrate', '1300k', '-bufsize', '2600k', '-profile:v', 'high', '-level', '3.1', '-pix_fmt', 'yuv420p',
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '64k', '-ac', '2', out])
    if r.returncode: raise SystemExit('make %s: %s' % (name, r.stderr[-600:]))
    if src == tmp: os.remove(tmp)
    line = '%-9s %s  %.2f초  %d바이트(%.0fkbps)  소리 %s → %.1f LUFS(%+.1fdB)  표 %s%s' % (
        name, '이음' if name in SEG else '그대로', dur(out), os.path.getsize(out), os.path.getsize(out) * 8 / dur(out) / 1000,
        ('%.1f' % l0) if l0 is not None else '없음', loud(out) or 0, gain, ACC[name], '  ' + json.dumps(SEG[name], ensure_ascii=False) if name in SEG else '')
    print(line); log.append(line)
if __name__ == '__main__':
    names = sys.argv[1:] or sorted(ACC)
    if not os.path.isdir(LUT) or len(os.listdir(LUT)) < 5:
        r = sh([sys.executable, os.path.join(ROOT, 'tools', 'vid33_lut.py'), LUT, '49']); print(r.stdout.strip())
    log = []
    for n in names: make(n, log)
    if not sys.argv[1:]: open(os.path.join(WORK, 'video.log'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
