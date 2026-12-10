# -*- coding: utf-8 -*-
"""v0.40(62) 진 · 망루의 지도 그림.
   힉스필드에서 그린 두 장(art/work40/raw/camp_a.png · tower_a.png — 성 · 시설과 같은 등각 수묵, 본은 art/spr_raw3 의 병영 · 관문)을
   성 · 시설과 같은 법(tools/make_sprites_ink.py 의 건물 갈래)으로 다듬어 SPRITES.camp · SPRITES.tower 로 더한다.
     · 받은 그림은 투명 PNG 다 → 흰 종이에 얹은 뒤 같은 법으로 바탕을 걷는다(바깥으로 번진 담묵은 반투명 먹으로 남는다)
     · 깃발은 인주색 그대로 둔다 — 판에서 세력의 빛으로 물들인다(src/ui3d.js workTex)
   사용: python3 tools/make_works40.py [<바탕 sprites.js> [<나올 sprites.js>]]     기본: build/sprites.v039.js → build/v040/sprites40.js
   작은 그림(확인용)은 art/work40/out/ 에 남긴다."""
import sys, os, io, json, base64, re
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'sprites.v039.js')
OUT_JS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'build', 'v040', 'sprites40.js')
RAW = os.path.join(ROOT, 'art', 'work40', 'raw'); OUT = os.path.join(ROOT, 'art', 'work40', 'out')
os.makedirs(OUT, exist_ok=True)
# key: (원본, 가장 긴 변 px, 기준점 y — 아래에서의 비율: 땅의 가운데)
SPEC = {'camp': ('camp_a.png', 520, 0.34), 'tower': ('tower_a.png', 600, 0.10)}
PAPER = np.array([250, 247, 239], np.float32)
GAMMA = float(os.environ.get('WORK_GAMMA', '1.55'))      # 받은 그림은 성 · 시설보다 먹이 옅다 — 줄이면서 눌러 준다(성 · 시설은 1.15)

def make(src, size, ay):
    rgba = Image.open(os.path.join(RAW, src)).convert('RGBA')
    flat = Image.new('RGBA', rgba.size, (255, 255, 255, 255)); flat.alpha_composite(rgba)
    im = np.asarray(flat.convert('RGB')).astype(np.float32)
    mn = im.min(axis=2); mx = im.max(axis=2)
    # 바깥: 가장자리에서 '밝은 칸'으로 이어진 곳(선 사이의 좁은 틈으로 안까지 새어 들지 않게 한 번 깎았다가 되돌린다) — make_sprites_ink.py 의 건물 갈래와 같다
    light = (mn >= 198) & (mx - mn <= 26)
    core = ndi.binary_erosion(light, iterations=3, border_value=1)
    lab, n = ndi.label(core)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    outside = ndi.binary_dilation(np.isin(lab, list(border)), iterations=4) & light
    a_out = np.clip((252.0 - mn) / 64.0, 0.0, 1.0)                     # 바깥의 먹은 흰 종이 위의 먹으로 보고 투명도로: 밝을수록 투명
    alpha = np.where(outside, a_out, 1.0).astype(np.float32)
    alpha = np.minimum(alpha, ndi.gaussian_filter(alpha, 0.6) + 0.5)
    a3 = np.clip(alpha, 0.03, 1)[..., None]
    rgb = np.where(outside[..., None], np.clip((im - 255.0 * (1 - a3)) / a3, 0, 255), im)
    rgb = rgb * (PAPER / 255.0)[None, None, :]                          # 안쪽의 흰 곳은 종이 빛으로
    out = np.dstack([rgb, alpha * 255.0]).astype(np.uint8)
    ys, xs = np.where(alpha > 0.06)
    sp = Image.fromarray(out, 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    k = size / max(sp.size)
    sp = sp.resize((max(1, round(sp.width * k)), max(1, round(sp.height * k))), Image.LANCZOS)
    arr = np.asarray(sp).astype(np.float32); rgbf = np.clip((arr[..., :3] / 255.0) ** GAMMA, 0, 1); al = arr[..., 3] / 255.0      # 줄이면서 옅어진 먹을 눌러 준다
    return Image.fromarray(np.dstack([rgbf * 255.0, al * 255.0]).astype(np.uint8), 'RGBA')

s = io.open(BASE, encoding='utf-8').read()
m = re.match(r'^(var SPRITES\s*=\s*)(.*?)(;\s*)$', s, re.S); S = json.loads(m.group(2))
for key, (src, size, ay) in SPEC.items():
    sp = make(src, size, ay)
    sp.save(os.path.join(OUT, key + '.png'))
    bio = io.BytesIO(); sp.save(bio, 'WEBP', quality=88, method=6)
    S[key] = dict(u='data:image/webp;base64,' + base64.b64encode(bio.getvalue()).decode('ascii'), w=sp.width, h=sp.height, ay=ay)
    print(key, sp.size, len(bio.getvalue()))
with io.open(OUT_JS, 'w', encoding='utf-8', newline='\n') as f: f.write('var SPRITES=' + json.dumps(S, separators=(',', ':')) + ';\n')
print(os.path.relpath(OUT_JS, ROOT), os.path.getsize(OUT_JS), len(S), 'sprites')
