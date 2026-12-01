# 시험 2: 먹은 무채색으로, 살빛은 회색이 아니라 '흰 종이 + 옅은 음영'으로, 포인트색 하나만 남긴다
from PIL import Image
import numpy as np
def inkfix2(im, face=None, tone=0.9, K=0.60, KF=0.85):
    a = np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0
    H, W = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(2); mn = a.min(2); d = np.maximum(mx - mn, 1e-6)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    strong = (s > 0.5) & (mx > 0.3) & (mx < 0.98)
    h0 = None
    if strong.sum() > 200:
        hist = np.bincount((h[strong] // 10).astype(int) % 36, weights=s[strong], minlength=36)
        k = np.convolve(np.concatenate([hist[-2:], hist, hist[:2]]), [1, 2, 3, 2, 1], 'same')[2:-2]
        h0 = (int(k.argmax()) + 0.5) * 10
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    cw = np.clip((s - 0.06) / 0.16, 0, 1)
    g0 = lum * (1 - cw) + mx * cw                      # 색이 낀 자리는 가장 밝은 채널로 — 색을 빼면 종이에 가까워진다
    dsk = np.abs(((h - 26 + 180) % 360) - 180)
    sk = np.clip((18 - dsk) / 8, 0, 1) * np.clip((s - 0.08) / 0.10, 0, 1) * np.clip((mx - 0.42) / 0.20, 0, 1)   # 살빛: 따뜻한 색 · 밝은 자리
    fe = np.zeros((H, W), np.float32)
    if face:
        fx, fy, fw, fh = face; cx, cy = fx + fw / 2, fy + fh / 2
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        q = np.sqrt(((xx - cx) / (fw * 0.75)) ** 2 + ((yy - cy) / (fh * 0.85)) ** 2)
        fe = np.clip((1.6 - q) / 0.5, 0, 1)
    kk = K + (KF - K) * fe
    g1 = 1 - (1 - g0) * (1 - sk * kk)
    g1 = 1 - (1 - g1) * (1 - 0.35 * fe * np.clip((g1 - 0.35) / 0.25, 0, 1))      # 얼굴 둘레: 회색으로 칠한 옅은 음영도 조금 걷는다(선은 그대로)
    if h0 is None: w = np.zeros_like(s)
    else:
        dh = np.abs(((h - h0 + 180) % 360) - 180)
        wh = np.clip((46 - dh) / 18, 0, 1)
        band = (h >= 12) & (h <= 50)                      # 살빛 · 갈색 먹이 있는 색상대: 여기서는 채도가 높아야 포인트색으로 친다
        ws = np.where(band, np.clip((s - 0.34) / 0.26, 0, 1), np.clip((s - 0.13) / 0.17, 0, 1)); ws = ws * ws * (3 - 2 * ws)
        w = wh * ws * (1 - sk * np.clip((0.62 - s) / 0.2, 0, 1) * (0.6 + 0.4 * fe))
    col = lum[..., None] + (a - lum[..., None]) * tone
    out = g1[..., None] * (1 - w[..., None]) + col * w[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)), h0
