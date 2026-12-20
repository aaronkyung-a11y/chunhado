#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.40.1: AaronK 로고 영상 다듬기 — python3 tools/logo401_make.py
   힉스필드에서 받은 원본(art/logo401/raw/brush.mp4 — 1920×1080 · 24fps · 5초 · 소리 있음. 저장소에는 올리지 않는다)을
     ① 끝 장면의 글씨가 CI(art/logo401/frame_end.png — 회사 CI 의 벡터를 그대로 그린 것)와 겹치게 통째로 조금 옮기고(ECC 로 잰 아핀 변환)
     ② 바탕의 흰빛을 완전한 흰색으로 누르고(LUT — 판에서는 종이 빛 위에 곱하기로 얹는다)
     ③ 글씨가 다 써진 뒤(T_X0 ~ T_X1) 생성된 그림에서 CI 그대로의 그림으로 넘어가 끝까지 CI 를 보여 준다(마지막 장면은 CI 와 화소까지 같다)
     ④ 앞의 빈 두 장을 자르고 4.5초로 맞춘다. 소리는 조금 키우고 끝을 줄인다
   → art/logo401/aaronk_logo_master.mp4(1920×1080 · 화질 높게 — 다른 게임에도 쓰는 본) · video/logo.mp4(같은 크기 · 조금 더 눌러서 — 이 판이 트는 것.
     가는 붓 선이 휴대폰의 촘촘한 화면에서도 또렷하도록 줄이지 않았다)
   기록은 build/v0401/video.log"""
import os, sys, subprocess, json
import cv2, numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
RAW = os.path.join(ROOT, 'art', 'logo401', 'raw', 'brush.mp4')
END = os.path.join(ROOT, 'art', 'logo401', 'frame_end.png')
MASTER = os.path.join(ROOT, 'art', 'logo401', 'aaronk_logo_master.mp4')
GAME = os.path.join(ROOT, 'video', 'logo.mp4')
LOG = os.path.join(ROOT, 'build', 'v0401', 'video.log')
FPS = 24
TRIM = 2                      # 앞에서 자르는 장 수(먹이 닿기 전의 빈 종이)
LEN = 4.5                     # 다듬은 영상의 길이(초)
T_X0, T_X1 = 3.30, 3.62       # 생성된 그림 → CI 그대로의 그림으로 넘어가는 구간(초 — 다듬은 영상의 시간)
WHITE = 244                   # 이 밝기부터는 완전한 흰색으로
GAIN_DB, FADE0 = 4.0, 3.85    # 소리: 키우는 양 · 줄이기 시작하는 때
# 흰 바탕의 밝기(Y)를 규격의 흰색(235)보다 높게(255) 적는다 — 어느 기기에서 풀어도 흰 바탕이 꼭 255,255,255 가 되게(조금이라도 어두우면 종이 빛 위에 곱했을 때 영상의 네모가 비친다)
SUPER = "lutyuv=y='if(gt(val,200),min(255,200+(val-200)*1.6),val)'"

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
    def encode(dst, vf, crf, abr):
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
               '-ss', '%.4f' % (TRIM / FPS), '-t', '%.3f' % LEN, '-i', RAW, '-map', '0:v', '-map', '1:a',
               '-vf', vf + 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,' + SUPER, '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'veryslow', '-crf', str(crf), '-g', '48',
               '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
               '-af', 'volume=%.1fdB,alimiter=limit=0.84:level=disabled,afade=t=in:d=0.02,afade=t=out:st=%.2f:d=%.2f' % (GAIN_DB, FADE0, LEN - FADE0),
               '-c:a', 'aac', '-b:a', abr, '-ar', '44100', '-t', '%.3f' % LEN, '-movflags', '+faststart', dst]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(n): p.stdin.write(out_frame(i).tobytes())
        p.stdin.close(); assert p.wait() == 0, dst
        log.append('%s %d바이트' % (os.path.relpath(dst, ROOT), os.path.getsize(dst)))
    encode(MASTER, '', 15, '160k')
    encode(GAME, '', 21, '96k')
    # 확인: 판에 넣는 파일의 마지막 장이 CI 와 같은가(줄인 CI 와의 차이)
    g = frames(GAME); assert len(g) == n, (len(g), n)
    ref = end
    d = np.abs(g[-1].astype(np.int16) - ref.astype(np.int16))
    bgv = cv2.cvtColor(g[0], cv2.COLOR_BGR2GRAY)
    wh = min(int(f[:, [0, 1, -2, -1]].min()) for f in g)             # 모든 장의 왼쪽 · 오른쪽 끝 두 줄(바탕)에서 가장 어두운 값 — 255 여야 한다
    log.append('video/logo.mp4: %d장 · 마지막 장과 CI 의 차이 평균 %.2f 최대 %d · 겹침 %.3f · 첫 장의 바탕 가장 어두운 곳 %d · 가장자리의 가장 어두운 값 %d' % (len(g), d.mean(), d.max(), iou(cv2.cvtColor(g[-1], cv2.COLOR_BGR2GRAY), cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)), bgv.min(), wh))
    assert wh == 255, wh
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, 'w', encoding='utf-8').write('\n'.join(log) + '\n')
    print('\n'.join(log))

if __name__ == '__main__': main()
