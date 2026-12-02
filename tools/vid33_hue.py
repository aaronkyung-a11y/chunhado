# -*- coding: utf-8 -*-
"""v0.33 영상의 색 재기 — 1초에 한 장씩 뽑아(72 × 128), 물든 화소(채도 0.26 초과 · 밝기 0.2 초과)의 색상을 10도 칸으로 나눠 센다.
   python3 tools/vid33_hue.py <영상> [<영상> …]
   한 줄: 이름 · 물든 화소의 몫(모든 화소 가운데) · 칸마다 '<칸의 시작 각도>:<물든 화소 가운데 몫>(s<그 칸의 평균 채도>)' — 1% 가 안 되는 칸은 적지 않는다.
   받은 원본에는 색 표시(colorspace)가 없다. 브라우저는 높이 720 이상의 영상을 BT.709 로 풀므로 여기서도 BT.709 로 푼다
   (ffmpeg 은 표시가 없으면 BT.601 로 풀어 붉은색이 5 ~ 10도 달리 재진다). 다 만든 영상은 BT.709 로 표시되어 있어 어느 쪽이든 같다."""
import sys, subprocess, colorsys, glob, tempfile, shutil
from PIL import Image

def run(f):
    d = tempfile.mkdtemp()
    try:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', 'fps=1,scale=72:128:in_color_matrix=bt709:in_range=tv:flags=bilinear,format=rgb24', '%s/f%%03d.png' % d], check=True)
        bins = {}; sat = 0; ss = {}; tot = 0; n = 0
        for p in sorted(glob.glob(d + '/*.png')):
            b = Image.open(p).convert('RGB').tobytes(); n += 1
            for i in range(0, len(b), 3):
                h, s, v = colorsys.rgb_to_hsv(b[i] / 255, b[i + 1] / 255, b[i + 2] / 255); tot += 1
                if s > 0.26 and v > 0.2:
                    k = int(h * 360 / 10) * 10; bins[k] = bins.get(k, 0) + 1; sat += 1; ss[k] = ss.get(k, 0) + s
        out = ['%d:%.0f%%(s%.2f)' % (k, 100 * bins[k] / sat, ss[k] / bins[k]) for k in sorted(bins) if bins[k] / sat >= 0.01] if sat else []
        print(f.split('/')[-1], '%d장' % n, '물든 화소 %.1f%%' % (100 * sat / tot), ' '.join(out))
    finally:
        shutil.rmtree(d, ignore_errors=True)

if __name__ == '__main__':
    for f in sys.argv[1:]: run(f)
