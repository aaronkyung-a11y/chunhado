#!/usr/bin/env python3
"""링크 미리보기 그림(v0.34 — 29): 제목 그림(src/assets.js 의 TITLE_IMG — 관우)을 오른쪽에, 제목과 낙관을 왼쪽에 놓은 1200×630 PNG.
   pwa/icons/og.png      ← 깃허브 판의 og:image · twitter:image
   pwa/icons/thumb.png   ← 아티팩트의 <link rel="artifact-thumbnail">(같은 그림 — 1MB 아래)
   pwa/icons/og-ja.png   ← 일본어 공유 쪽(ja/index.html)의 그림(v0.56)
usage: make_og.py [preview.jpg] · make_og.py --ja"""
import os, sys, re, io, base64
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
W, H = 1200, 630
PAPER = (244, 239, 227); INK = (27, 26, 24); DIM = (94, 88, 78); SEAL = (181, 51, 42); SEAL_INK = (251, 243, 228)
BLACK = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc'; BOLD = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
JAP = '--ja' in sys.argv
def font(p, px): return ImageFont.truetype(p, px, index=0 if JAP else 1)      # index 0 = JP · 1 = KR

s = open(os.path.join(ROOT, 'src/assets.js'), encoding='utf-8').read()
m = re.search(r'var TITLE_IMG ?= ?["\']data:image/\w+;base64,([^"\']+)["\']', s); assert m, 'TITLE_IMG 를 찾지 못했다'
art = Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGB')      # 960×1698 세로 그림

im = Image.new('RGB', (W, H), PAPER)
# 관우: 머리 ~ 허리(그림의 x 100 ~ 960 · y 40 ~ 800 쯤)를 오른쪽에. 흰 종이는 곱해서 바탕색에 녹이고, 왼쪽 가장자리는 풀어 준다
box = (40, 30, 960, 30 + int(920 * H / 700)); crop = art.crop(box)
k = H / crop.size[1]; crop = crop.resize((int(crop.size[0] * k), H), Image.LANCZOS)
lay = Image.new('RGB', (W, H), (255, 255, 255)); x0 = W - crop.size[0] + 96; lay.paste(crop, (x0, 0))
mask = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mask); d.rectangle((x0 + 150, 0, W, H), fill=255); mask = mask.filter(ImageFilter.GaussianBlur(70))
lay = Image.composite(lay, Image.new('RGB', (W, H), (255, 255, 255)), mask)
_px = art.resize((64, 64)).load(); white = tuple(sorted([_px[i, j] for i in range(64) for j in range(64)], key=sum)[-200])                 # 그림의 종이 빛(가장 밝은 쪽)
gain = [255.0 / max(1, c) for c in white]
lay = Image.merge('RGB', [ch.point(lambda v, g=g: min(255, int(v * g))) for ch, g in zip(lay.split(), gain)])
im = ImageChops.multiply(im, lay)

d = ImageDraw.Draw(im)
# 제목: 三國志(작게) · 천하도(크게) · 낙관 天下圖 · 한 줄 소개
fx = 84
TOP, BIG, SEALT, L1, L2 = ('三国志', '天下図', '三國志', 'モバイル三国志戦略ゲーム', '拠点・軍団・一騎討ち・舌戦 — インストール不要') if JAP else ('三國志', '천하도', '天下圖', '모바일 삼국지 전략 게임', '거점 · 군단 · 일기토 · 설전 — 설치 없이 바로')
d.text((fx, 118), TOP, font=font(BOLD, 58), fill=DIM)
f_big = font(BLACK, 156); d.text((fx - 6, 176), BIG, font=f_big, fill=INK)
bb = d.textbbox((fx - 6, 176), BIG, font=f_big)
# 낙관(세로 세 글자)
sw = 58; sx = bb[2] + 40; sy = 176 + 30; n = 3; pad = 0.215; step = 0.865; sh = int(sw * (2 * pad + step * (n - 1) + 0.80))
d.rounded_rectangle((sx, sy, sx + sw, sy + sh), radius=6, fill=SEAL)
fs = font(BOLD, int(sw * 0.80))
for i, ch in enumerate(SEALT):
    b2 = d.textbbox((0, 0), ch, font=fs); tw, th = b2[2] - b2[0], b2[3] - b2[1]
    d.text((sx + sw // 2 - tw // 2 - b2[0], sy + int(sw * (pad + 0.40 + step * i)) - th // 2 - b2[1]), ch, font=fs, fill=SEAL_INK)
d.line((fx, 424, fx + 420, 424), fill=INK, width=3)
d.text((fx, 444), L1, font=font(BOLD, 40), fill=INK)
d.text((fx, 502), L2, font=font(BOLD, 25 if JAP else 27), fill=DIM)

out = os.path.join(ROOT, 'pwa/icons'); os.makedirs(out, exist_ok=True)
if JAP: im.save(os.path.join(out, 'og-ja.png'), optimize=True); print('  og-ja.png', os.path.getsize(os.path.join(out, 'og-ja.png'))); sys.exit(0)
im.save(os.path.join(out, 'og.png'), optimize=True)
q = im.quantize(colors=160, method=Image.FASTOCTREE, dither=Image.FLOYDSTEINBERG) if os.path.getsize(os.path.join(out, 'og.png')) > 900000 else im
q.save(os.path.join(out, 'thumb.png'), optimize=True)
for nme in ('og.png', 'thumb.png'): print('  %-10s %d×%d %7d바이트' % (nme, W, H, os.path.getsize(os.path.join(out, nme))))
if len(sys.argv) > 1: im.save(sys.argv[1], quality=88)
