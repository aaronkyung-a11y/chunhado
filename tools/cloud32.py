# -*- coding: utf-8 -*-
"""v0.32 (51) 구름 전환의 구름 그림: 수묵으로 번진 구름 덩이 한 장(투명 바탕)을 셈으로 그린다 — 생성 도구를 쓰지 않는다.
   python3 tools/cloud32.py build/v032/cloud.webp [미리 보기.png]
   가운데는 종이 빛으로 꽉 차고(겹치면 화면을 덮는다), 가장자리는 먹이 번진 듯 풀린다. 아래쪽 가장자리에 옅은 먹 그늘."""
import sys
import numpy as np
from PIL import Image

W, H = 640, 288
PAPER = np.array([244, 239, 227], dtype=np.float64)
INK = np.array([58, 56, 52], dtype=np.float64)


def fbm(w, h, seed, base=3, octaves=5):
    rng = np.random.RandomState(seed); out = np.zeros((h, w)); amp = 1.0; tot = 0.0
    for o in range(octaves):
        gw, gh = base * 2 ** (o + 1), base * 2 ** o
        g = rng.rand(gh + 2, gw + 2)
        ys = np.linspace(0, gh, h, endpoint=False); xs = np.linspace(0, gw, w, endpoint=False)
        y0 = ys.astype(int); x0 = xs.astype(int); fy = ys - y0; fx = xs - x0
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy)[:, None] + (c * (1 - fx) + d * fx) * fy[:, None])
        tot += amp; amp *= 0.55
    return out / tot


def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def main(out, preview=None):
    y, x = np.mgrid[0:H, 0:W]; u = (x + 0.5) / W; v = (y + 0.5) / H
    n1 = fbm(W, H, 32, 3, 6); n2 = fbm(W, H, 51, 2, 5); n3 = fbm(W, H, 77, 6, 4)
    # 덩이의 안쪽: 길쭉한 둥근 꼴(가로로는 끝까지 차고 위아래 · 양 끝은 풀린다)
    lob = fbm(W, 8, 91, 2, 3)[0]                            # 가로로 흐르는 큰 굴곡: 덩이의 두께가 자리마다 다르다
    th = 0.36 + (lob[None, :] - 0.5) * 0.30
    d = 1.0 - np.maximum(0, (np.abs(u - 0.5) - 0.34) / 0.16) ** 2 - ((v - 0.5) / th) ** 2
    f = d + (n1 - 0.5) * 1.15 + (n3 - 0.5) * 0.25          # 가장자리를 흔든다
    a = smooth((f - 0.18) / 0.34)                           # 불투명도
    # 먹 그늘: 가장자리(불투명도가 반쯤인 곳)와 아래쪽에 짙게, 안쪽에는 옅은 얼룩
    rim = np.exp(-((f - 0.36) / 0.13) ** 2)
    under = smooth((v - 0.45) / 0.5)
    k = rim * (0.20 + 0.30 * under) + (n2 - 0.5) * 0.16 * a + 0.03
    k = np.clip(k, 0, 0.55)
    rgb = PAPER[None, None, :] * (1 - k[..., None]) + INK[None, None, :] * k[..., None]
    img = np.dstack([rgb, a * 255.0]).round().clip(0, 255).astype(np.uint8)
    im = Image.fromarray(img, 'RGBA')
    im.save(out, 'WEBP', quality=82, method=6)
    if preview:
        bg = Image.new('RGBA', (W, H * 2), (150, 160, 140, 255)); bg.paste(im, (0, 0), im); bg.paste(im, (0, H - 60), im); bg.convert('RGB').save(preview)
    import os
    print('cloud', im.size, os.path.getsize(out), 'bytes', 'min a', int(img[..., 3].min()), 'solid%', round(float((img[..., 3] > 250).mean()) * 100, 1))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
