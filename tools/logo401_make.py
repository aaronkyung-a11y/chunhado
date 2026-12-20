#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.40.1 · v0.40.2: AaronK 로고 영상 다듬기 — python3 tools/logo401_make.py
   힉스필드에서 받은 원본(art/logo401/raw/brush.mp4 — 1920×1080 · 24fps · 5초 · 소리 있음. 저장소에는 올리지 않는다)을
     ① 끝 장면의 글씨가 CI(art/logo401/frame_end.png — 회사 CI 의 벡터를 그대로 그린 것)와 겹치게 통째로 조금 옮기고(ECC 로 잰 아핀 변환)
     ② 바탕의 흰빛을 완전한 흰색으로 누르고(LUT — 판에서는 흰 바탕 위에 그대로 놓는다. 0.40.1 은 종이 빛 위에 곱하기로 얹었으나 아이폰의 브라우저는 영상에 곱하기를 하지 않는다)
     ③ 글씨가 다 써진 뒤(T_X0 ~ T_X1) 생성된 그림에서 CI 그대로의 그림으로 넘어가 끝까지 CI 를 보여 준다(마지막 장면은 CI 와 화소까지 같다)
     ④ 앞의 빈 두 장을 자르고 4.5초로 맞춘다. 소리는 조금 키우고 끝을 줄인다
   → art/logo401/aaronk_logo_master.mp4(1920×1080 · 화질 높게 — 본) · video/aaronk.mp4(1080×1920 세로 — 이 판이 트는 것. 다른 게임에도 이 파일을 그대로 쓴다)
   v0.40.2: 판이 트는 파일은 **화면을 통째로 덮는 세로 영상**이다 — 본의 장면을 0.6545배로 줄여 1080×1920 흰 바탕의 한가운데에 놓았다(로고의 너비 = 영상 높이의 36% = 영상 너비의 64%).
     화면에서는 object-fit: cover 로 덮으므로 영상이 도는 동안 화면의 모든 화소가 영상이다 — 기기가 영상의 흰색을 어떻게 그리든 바탕과 어긋날 수가 없다
     (0.40.1 은 가로 영상을 화면 가운데에 띠처럼 놓아, 아이폰에서 그 띠가 바탕과 다른 빛으로 보였다).
     세로로 긴 휴대폰에서는 영상의 높이가 화면 높이에 맞아 로고가 화면 너비의 78%쯤(19.5:9 일 때), 그 밖의 화면(가로 · 태블릿 · 컴퓨터)에서는 영상의 너비가 화면 너비에 맞아 64% 가 된다.
     1080×1920 은 H.264 레벨 4.0 에 드는 가장 큰 세로 크기다(8,160 매크로블록) — 1080p 까지만 트는 기기에서도 돈다.
   v0.40.2: 흰 바탕을 규격의 흰색 그대로(Y 235 · U 128 · V 128) 적는다. 0.40.1 은 255 로 높여 적었는데(어느 기기에서나 255,255,255 로 풀리라고),
     아이폰은 그 영상의 흰색을 255,255,248 로 그렸다(화면 그림으로 잰 값) — 규격을 벗어난 값을 기기마다 다르게 다룬다. 그래서 규격대로 되돌렸다.
     파일 이름도 logo.mp4 → aaronk.mp4 로 바꿨다(받아 둔 옛 영상이 한 번이라도 다시 나오지 않게). 참조 장 수 4 · 레벨 4.0 으로 묶었다(0.40.1 의 파일은 레벨 5.1 이었다)
   기록은 build/v0401/video.log"""
import os, sys, subprocess, json
import cv2, numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
RAW = os.path.join(ROOT, 'art', 'logo401', 'raw', 'brush.mp4')
END = os.path.join(ROOT, 'art', 'logo401', 'frame_end.png')
MASTER = os.path.join(ROOT, 'art', 'logo401', 'aaronk_logo_master.mp4')
GAME = os.path.join(ROOT, 'video', 'aaronk.mp4')
LOG = os.path.join(ROOT, 'build', 'v0402', 'video.log')
FPS = 24
GW, GH, GFRAC = 1080, 1920, 0.36   # 판이 트는 세로 영상의 크기 · 로고의 너비 / 영상의 높이
TRIM = 2                      # 앞에서 자르는 장 수(먹이 닿기 전의 빈 종이)
LEN = 4.5                     # 다듬은 영상의 길이(초)
T_X0, T_X1 = 3.30, 3.62       # 생성된 그림 → CI 그대로의 그림으로 넘어가는 구간(초 — 다듬은 영상의 시간)
WHITE = 244                   # 이 밝기부터는 완전한 흰색으로
GAIN_DB, FADE0 = 4.0, 3.85    # 소리: 키우는 양 · 줄이기 시작하는 때

def frames(path):
    cap = cv2.VideoCapture(path); out = []
    while True:
        ok, f = cap.read()
        if not ok: break
        out.append(f)
    cap.release(); return out

def soft(g):                  # 먹의 자리를 0~1 로(부드럽게) — 맞추기에 쓴다
    return cv2.GaussianBlur((255 - g).astype(np.float32) / 255.0, (0, 0), 3.0)

def main():
    log = []
    fr = frames(RAW); assert len(fr) >= 110, len(fr)
    H, W = fr[0].shape[:2]
    end = cv2.imread(END); assert end.shape[:2] == (H, W), end.shape
    ge = cv2.cvtColor(end, cv2.COLOR_BGR2GRAY); gl = cv2.cvtColor(fr[-1], cv2.COLOR_BGR2GRAY)
    def iou(a, b): a, b = a < 128, b < 128; return float((a & b).sum()) / max(1, (a | b).sum())
    log.append('원본 %d장 %dx%d · 끝 장면과 CI 의 겹침(IoU) %.3f' % (len(fr), W, H, iou(gl, ge)))
    # ① 끝 장면 → CI 로 가는 아핀 변환
    warp = np.eye(2, 3, dtype=np.float32)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 400, 1e-7)
    cc, warp = cv2.findTransformECC(soft(ge), soft(gl), warp, cv2.MOTION_AFFINE, crit, None, 5)
    def fix(f): return cv2.warpAffine(f, warp, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    gw = cv2.cvtColor(fix(fr[-1]), cv2.COLOR_BGR2GRAY)
    log.append('아핀 [[%.5f %.5f %.2f] [%.5f %.5f %.2f]] · ECC %.4f · 옮긴 뒤 겹침 %.3f' % (tuple(warp.flatten()) + (cc, iou(gw, ge))))
    assert iou(gw, ge) > 0.80, '끝 장면이 CI 와 맞지 않는다'
    # ② 흰빛 누르기
    lut = np.clip(np.arange(256, dtype=np.float32) * 255.0 / WHITE, 0, 255).astype(np.uint8)
    n = int(round(LEN * FPS)); a0, a1 = T_X0 * FPS, T_X1 * FPS
    endf = end.astype(np.float32)
    def out_frame(i):
        if i >= a1: return end
        f = cv2.LUT(fix(fr[min(i + TRIM, len(fr) - 1)]), lut)
        if i <= a0: return f
        k = (i - a0) / (a1 - a0); k = k * k * (3 - 2 * k)
        return np.clip(f.astype(np.float32) * (1 - k) + endf * k, 0, 255).astype(np.uint8)
    # 세로 영상의 한 장: 본의 장면을 줄여 흰 바탕 한가운데에(본에서 로고의 너비는 화면 너비의 55% — tools 의 frame_end.png)
    ys0, xs0 = np.where(ge < 128); lw0 = xs0.max() - xs0.min() + 1; k = GFRAC * GH / float(lw0)
    sw, sh = int(round(W * k)), int(round(H * k)); ox, oy = (GW - sw) // 2, (GH - sh) // 2
    def tall(f):
        small = cv2.resize(f, (sw, sh), interpolation=cv2.INTER_AREA)
        out = np.full((GH, GW, 3), 255, np.uint8)
        x0, x1 = max(0, ox), min(GW, ox + sw); y0, y1 = max(0, oy), min(GH, oy + sh)
        out[y0:y1, x0:x1] = small[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        return out
    log.append('세로 영상 %dx%d: 본을 %.4f배로(%dx%d) 한가운데에 — 로고의 너비 %.0f화소(영상 너비의 %.1f%%)' % (GW, GH, k, sw, sh, lw0 * k, 100.0 * lw0 * k / GW))
    def encode(dst, vf, crf, abr, fn=None, size=None):
        ew, eh = size or (W, H)
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (ew, eh), '-r', str(FPS), '-i', '-',
               '-ss', '%.4f' % (TRIM / FPS), '-t', '%.3f' % LEN, '-i', RAW, '-map', '0:v', '-map', '1:a',
               '-vf', vf + 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.0', '-preset', 'veryslow', '-refs', '4', '-crf', str(crf), '-g', '48',
               '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
               '-af', 'volume=%.1fdB,alimiter=limit=0.84:level=disabled,afade=t=in:d=0.02,afade=t=out:st=%.2f:d=%.2f' % (GAIN_DB, FADE0, LEN - FADE0),
               '-c:a', 'aac', '-b:a', abr, '-ar', '44100', '-t', '%.3f' % LEN, '-movflags', '+faststart', dst]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(n): p.stdin.write((fn(out_frame(i)) if fn else out_frame(i)).tobytes())
        p.stdin.close(); assert p.wait() == 0, dst
        log.append('%s %d바이트' % (os.path.relpath(dst, ROOT), os.path.getsize(dst)))
    encode(MASTER, '', 15, '160k')
    encode(GAME, '', 20, '96k', tall, (GW, GH))
    # 확인: 판에 넣는 파일의 마지막 장이 CI 와 같은가(줄인 CI 와의 차이)
    g = frames(GAME); assert len(g) == n, (len(g), n)
    ref = tall(end); W, H = GW, GH
    d = np.abs(g[-1].astype(np.int16) - ref.astype(np.int16))
    bgv = cv2.cvtColor(g[0], cv2.COLOR_BGR2GRAY)
    log.append('video/aaronk.mp4: %d장 · 마지막 장과 CI 의 차이 평균 %.2f 최대 %d · 겹침 %.3f · 첫 장의 바탕 가장 어두운 곳 %d' % (len(g), d.mean(), d.max(), iou(cv2.cvtColor(g[-1], cv2.COLOR_BGR2GRAY), cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)), bgv.min()))
    # 가장자리(바탕)의 날값: 모든 장에서 Y 235 · U 128 · V 128 — 규격의 흰색 그대로여야 한다
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', GAME, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], stdout=subprocess.PIPE, check=True).stdout
    fs = W * H * 3 // 2; assert len(raw) == fs * n, (len(raw), fs * n)
    ys, us, vs = set(), set(), set()
    for i in range(n):
        f = np.frombuffer(raw, np.uint8, fs, i * fs); Y = f[:W * H].reshape(H, W); U = f[W * H:W * H + W * H // 4].reshape(H // 2, W // 2); V = f[W * H + W * H // 4:].reshape(H // 2, W // 2)
        for a, st in ((Y, ys), (U, us), (V, vs)): st.update(np.unique(np.concatenate([a[:4].ravel(), a[-4:].ravel(), a[:, :4].ravel(), a[:, -4:].ravel()])).tolist())
    log.append('가장자리의 날값 Y %s · U %s · V %s' % (sorted(ys), sorted(us), sorted(vs)))
    assert ys == {235} and us == {128} and vs == {128}, (ys, us, vs)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, 'w', encoding='utf-8').write('\n'.join(log) + '\n')
    print('\n'.join(log))

if __name__ == '__main__': main()
