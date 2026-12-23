#!/usr/bin/env python3
"""v0.46 전투의 장면: 깃발의 빛깔을 세력의 색으로 돌려 쓰려면 종이가 완전한 무채색이어야 한다(누르스름한 종이를 돌리면 보랏빛이 된다).
   vid33_lut 의 red 표를 거친 뒤 채도가 낮은 곳(종이 · 먹)을 회색으로 — 종이의 따뜻한 빛은 게임이 화면 위에 곱해 되돌린다(#cine.war.tint).   python3 tools/battle46_lut.py <나갈 .cube>"""
import sys, colorsys
from vid33_lut import fix, smooth
n = 33; m = n - 1.0
with open(sys.argv[1], 'w') as f:
    f.write('TITLE "chunhado war"\nLUT_3D_SIZE %d\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n' % n)
    for bi in range(n):
        for gi in range(n):
            for ri in range(n):
                r, g, b = fix(ri / m, gi / m, bi / m, 'red'); h, s, v = colorsys.rgb_to_hsv(r, g, b); d = abs((h * 360 + 180) % 360 - 180)
                k = smooth(0.14, 0.30, s) * (1 - smooth(16, 26, d)); y = 0.2126 * r + 0.7152 * g + 0.0722 * b
                f.write('%.5f %.5f %.5f\n' % (y + (r - y) * k, y + (g - y) * k, y + (b - y) * k))
