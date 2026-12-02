# -*- coding: utf-8 -*-
"""v0.33 영상의 색 다듬기 — '먹 바탕 + 포인트색 하나'를 손으로가 아니라 표(3D LUT)로 지킨다.
   python3 tools/vid33_lut.py <out_dir> [size]     red · yellow · blue · green · purple .cube 를 쓴다(ffmpeg 의 lut3d 가 읽는다)
   법: 화소의 색상(hue)이 포인트색의 창 안이면 그대로 두고, 창 밖이면 밝기만 남긴 회색으로 바꾼다.
       다만 채도가 낮은 색(종이의 누르스름한 바탕 · 먹의 번짐)은 건드리지 않는다 — 채도 0.10 아래는 그대로, 0.26 위는 다 바꾸고 그 사이는 부드럽게.
       창의 가장자리도 부드럽게(창 밖 fo 도에 걸쳐) 넘어간다.
   창(가운데 색상 · 반폭 · 가장자리, 도): 영상을 2장/초로 뽑아 물든 화소의 색상을 잰 것(Higgsfield 상자의 hue.py)에 맞췄다."""
import colorsys, os, sys
ACC = {                     # 가운데, 반폭, 가장자리
    'red':    (5, 27, 14),      # 주홍 · 붉은 불빛(345 ~ 20도가 대부분) — 불의 누런 속(45도 위)은 밝은 회색이 된다
    'yellow': (40, 16, 12),     # 누런 두건(30 ~ 50도)
    'blue':   (215, 36, 14),    # 쪽빛 · 별빛(180 ~ 250도)
    'green':  (140, 26, 14),    # 비취빛(115 ~ 165도)
    'purple': (282, 26, 14),    # 보라(270 ~ 300도)
}
S0, S1 = 0.10, 0.26
def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def keep_w(h, c, hw, fo):
    d = abs((h - c + 180.0) % 360.0 - 180.0)
    return 1.0 - smooth(hw, hw + fo, d)
def fix(r, g, b, acc):
    c, hw, fo = ACC[acc]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    k = (1.0 - keep_w(h * 360.0, c, hw, fo)) * smooth(S0, S1, s)
    if k <= 0: return r, g, b
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return r + (y - r) * k, g + (y - g) * k, b + (y - b) * k
def cube(path, acc, n):
    with open(path, 'w') as f:
        f.write('TITLE "chunhado %s"\nLUT_3D_SIZE %d\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n' % (acc, n))
        m = n - 1.0
        for bi in range(n):
            for gi in range(n):
                for ri in range(n):
                    f.write('%.5f %.5f %.5f\n' % fix(ri / m, gi / m, bi / m, acc))
if __name__ == '__main__':
    out = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 49
    os.makedirs(out, exist_ok=True)
    for acc in ACC: cube(os.path.join(out, acc + '.cube'), acc, n); print(acc, ACC[acc])
