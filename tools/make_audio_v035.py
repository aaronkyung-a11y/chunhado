# -*- coding: utf-8 -*-
"""v0.35 소리 만들기 — art/raw35/ 의 받은 그대로(Higgsfield: mirelo_text_to_audio 효과음 · elevenlabs_music_v2_5 음악)를 게임에 넣을 파일로.
   python3 tools/make_audio_v035.py        → art/sfx35/*.mp3 · 기록 build/v035/audio.log
   ① 효과음 다섯(모노 64kbps — src/sfxdata.js 의 다른 소리와 같다): 앞의 빈 소리를 걷고, 정한 길이에서 끝을 줄이고, 가장 큰 곳을 0.80 에 맞춘다
        arrowhit2  ← arrowhit_b  화살 여러 대가 방패 · 갑옷 · 땅에 박힌다 + 짧은 신음        (40) 통상 원거리 공격
        arrowland2 ← arrowbig_b  살 무리가 쏟아져 박힌다                                      (40) 쏘는 전법 · 크게 맞음
        stonehit   ← stone_ground 큰 돌이 떨어진다(쿵 + 흙)                                    (37) 벽력거가 부대를 칠 때
        stonewall  ← stone_wall  큰 돌이 성벽에 맞는다(쿵 + 무너지는 돌)                       (37) 벽력거가 성을 칠 때
        trebfire   ← treb_fire   벽력거를 쏜다(나무 삐걱 · 줄 · 휘두르는 소리)                 (37)
   ② 일기토 곡 duel.mp3 (40): 쉬지 않는 큰 북의 곡(duel2) + 두 군의 함성(roar_b · roar_a 를 10초씩 번갈아 1초씩 겹쳐 이은 것 — 곡보다 6dB 아래)
        → 끝의 빈 소리를 걷고 −16.8 LUFS(0.33 의 일기토 · 전투 곡과 같다) · 112kbps.
   나는 들을 수 없다 — 길이 · 크기 · 타격의 수 · 조용한 구간만 잰다(후보를 고른 근거는 build/v035/audio.log)."""
import os, re, subprocess, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'art', 'raw35'); OUT = os.path.join(ROOT, 'art', 'sfx35'); WORK = os.path.join(ROOT, 'build', 'v035')
SR = 44100
SFX = [('arrowhit2', 'arrowhit_b', 1.05, 0.25), ('arrowland2', 'arrowbig_b', 1.80, 0.35), ('stonehit', 'stone_ground', 1.60, 0.45), ('stonewall', 'stone_wall', 1.90, 0.45), ('trebfire', 'treb_fire', 1.20, 0.30)]      # (이름, 원본, 길이, 끝을 줄이는 시간)
def sh(a, inp=None): return subprocess.run(a, input=inp, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
def dec(p, ch=1):
    raw = sh(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']).stdout
    y = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    return y.reshape(-1, ch) if ch > 1 else y
def enc(y, out, br, ch=1):
    r = sh(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', 'pipe:0', '-c:a', 'libmp3lame', '-b:a', br, '-ar', str(SR), '-ac', str(ch), '-map_metadata', '-1', out], np.asarray(y, dtype=np.float32).tobytes())
    if r.returncode: raise SystemExit(r.stderr.decode()[-400:])
def db(y): return 20 * np.log10(max(1e-9, np.sqrt(np.mean(np.square(y)))))
def lufs(p):
    e = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr.decode()
    return float(re.findall(r'I:\s*(-?[0-9.]+) LUFS', e)[-1]), float(re.findall(r'Peak:\s*(-?[0-9.]+) dBFS', e)[-1])
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True); log = []
    for name, src, L, fade in SFX:
        y = dec(os.path.join(RAW, src + '.mp3')); w = int(SR * 0.01); env = np.sqrt(np.convolve(y * y, np.ones(w) / w, 'same'))
        a = max(0, int(np.argmax(env > env.max() * 0.06)) - int(SR * 0.008))                 # 앞의 빈 소리
        y = y[a:a + int(L * SR)].copy(); n = len(y); f = int(fade * SR)
        y[:int(SR * 0.004)] *= np.linspace(0, 1, int(SR * 0.004)); y[n - f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
        y *= 0.80 / np.max(np.abs(y))
        out = os.path.join(OUT, name + '.mp3'); enc(y, out, '64k')
        log.append('%-10s ← %-12s 앞 %.3f초 걷음 · 길이 %.2f초 · 평균 %.1fdB · %d바이트' % (name, src, a / SR, n / SR, db(y), os.path.getsize(out)))
    # 일기토 곡
    m = dec(os.path.join(RAW, 'duel2.mp3'), 2); mono = m.mean(axis=1); w = SR
    seg = np.array([db(mono[i:i + w]) for i in range(0, len(mono) - w + 1, w)]); med = np.median(seg)
    last = max(i for i, v in enumerate(seg) if v > med - 10) + 1; end = min(len(m), int((last + 1.0) * SR))      # 끝의 빈 소리는 1초만 남긴다
    quiet = [i for i, v in enumerate(seg[:last]) if v < med - 10]
    m = m[:end].copy(); f = int(1.5 * SR); m[end - f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
    ra = dec(os.path.join(RAW, 'roar_a.mp3'), 2); rb = dec(os.path.join(RAW, 'roar_b.mp3'), 2); ra *= 10 ** ((db(rb) - db(ra)) / 20)
    X = int(1.0 * SR); roar = np.zeros_like(m); pos = 0; k = 0; fin = np.sin(np.linspace(0, np.pi / 2, X))[:, None]; fout = np.cos(np.linspace(0, np.pi / 2, X))[:, None]
    while pos < end:
        s = (rb if k % 2 == 0 else ra).copy(); s[:X] *= fin; s[-X:] *= fout
        n = min(len(s), end - pos); roar[pos:pos + n] += s[:n]; pos += len(s) - X; k += 1
    g = 10 ** ((db(mono[:end]) - 6.0 - db(roar.mean(axis=1))) / 20)                         # 함성은 곡보다 6dB 아래
    mix = m + roar * g
    tmp = os.path.join(WORK, '_duel_mix.mp3'); enc(mix / max(1.0, np.max(np.abs(mix))), tmp, '192k', 2)
    I, pk = lufs(tmp); gain = -16.8 - I
    out = os.path.join(OUT, 'duel.mp3')
    r = sh(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'volume=%.2fdB,alimiter=limit=0.97' % gain, '-c:a', 'libmp3lame', '-b:a', '112k', '-ar', '44100', '-ac', '2', '-map_metadata', '-1', out])
    if r.returncode: raise SystemExit(r.stderr.decode()[-400:])
    os.remove(tmp); I2, pk2 = lufs(out)
    y2 = dec(out); seg2 = np.array([db(y2[i:i + w]) for i in range(0, len(y2) - w + 1, w)])
    log.append('duel.mp3   ← duel2 + 함성(%d조각 · 곡보다 6dB 아래 — 건 값 %.1fdB) · 길이 %.1f초(끝의 빈 소리 %.1f초 걷음) · 조용한 초(중앙값보다 10dB 아래) %d곳 → 섞은 뒤 %d곳 · %.1f → %.1f LUFS · 최대 %.1fdBFS · %d바이트'
               % (k, 20 * np.log10(g), end / SR, len(mono) / SR - end / SR, len(quiet), int(np.sum(seg2[:-2] < np.median(seg2) - 10)), I, I2, pk2, os.path.getsize(out)))
    open(os.path.join(WORK, 'audio.log'), 'w', encoding='utf-8').write('\n'.join(log) + '\n'); print('\n'.join(log))
