# v0.55.1 — 여는 순간의 5001 games 로고를 화면으로 확인한다.          python3 tests/d58.py      찍은 그림은 tests/shots58/
#   로고는 페이지가 받아지는 동안 돈다 — 시험 틀(browser.py 의 run)은 지도까지 다 풀린 뒤에 걸음을 시작하므로 여기서는 페이지를 제 손으로 연다.
#   시험 틀(자동 조작 브라우저)에서는 로고가 뜨지 않으므로(앞선 시험들의 길을 막는다) LOGO_ON 으로 켠다.
#   A 서서히 나타났다가 머물고 서서히 사라진다(투명도를 때마다 잰다) — 세로 · 가로 · 태블릿 · '동작 줄이기'
#   B 화면을 다 덮는다 · 눌러도 · Esc 를 눌러도 넘어가지 않는다 · 끝나면 걷히고 제목 화면이 눌린다
#   C 바탕은 검은색 — 로고 밖의 화소는 모두 0,0,0(그림의 네모가 보이지 않는다)
#   D 한 장짜리 판(옆의 파일이 하나도 없다)에서도 같은 로고
#   E 시험 틀에서는(LOGO_ON 없이) 뜨지 않는다 · 옛 로고(영상 · 벡터)는 어디에도 없다
#   (0.40.1 ~ 0.55 의 영상 로고를 보던 시험은 0.55 의 소스 묶음에 있다)
import sys, os
from io import BytesIO
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
import browser as B
SHOTS = os.path.join(ROOT, 'shots58'); os.makedirs(SHOTS, exist_ok=True); DIST = os.path.normpath(os.path.join(ROOT, '..', 'dist'))
PWA = B.url_of('file://' + os.path.join(DIST, 'pwa', 'index.html')); ONE = 'file://' + os.path.join(DIST, 'offline.html')
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
ST = '''() => { var b = document.getElementById('logo'), i = b && b.querySelector('img'), r = b && b.getBoundingClientRect(), q = i && i.getBoundingClientRect(), W = innerWidth, H = innerHeight;
  function top(x, y) { var e = document.elementFromPoint(x, y); return !!(e && b && (e === b || b.contains(e))); }
  return { has: !!b, mode: LOGO.mode, done: LOGO.done, el: Date.now() - LOGO.t0, op: b ? +getComputedStyle(b).opacity : -1, iop: i ? +getComputedStyle(i).opacity : -1, z: b ? getComputedStyle(b).zIndex : '', bg: b ? getComputedStyle(b).backgroundColor : '',
    cover: !!r && r.left <= 0 && r.top <= 0 && r.right >= W && r.bottom >= H, hit: b ? [top(W / 2, H / 2), top(8, 8), top(W - 8, H - 8), top(W / 2, H - 60), top(W * 0.28, H - 150)] : [],
    rect: q ? [q.left, q.top, q.width, q.height] : null, nat: i ? [i.naturalWidth, i.naturalHeight] : null, modal: !!(document.getElementById('modal') && document.getElementById('modal').innerHTML), W: W, H: H }; }'''
# 애니메이션의 때를 그때그때 읽는다(시험 기계가 바빠 늦게 재어도 어느 대목인지 안다)
AT = '''async (t) => { var b = document.getElementById('logo'), i = b.querySelector('img'); [b, i].forEach(function (e) { e.getAnimations().forEach(function (a) { a.pause(); a.currentTime = t; }); }); await new Promise(function (r) { requestAnimationFrame(function () { requestAnimationFrame(r); }); }); return [+getComputedStyle(i).opacity, +getComputedStyle(b).opacity]; }'''
# A · C · D 는 로고를 멈춰 두고 잰다 — 시험 기계가 바쁘면 재기 전에 다 지나가 버린다(처음부터 멈춘 채로 두고, 때가 되면 치우는 12초짜리 시계도 막는다)
HOLD = '''window.LOGO_ON = true; (function () { var st = window.setTimeout; window.setTimeout = function (f, ms) { return ms === 12000 ? 0 : st.apply(window, arguments); };
  var c = new CSSStyleSheet(); c.replaceSync('html body #logo, html body #logo img { animation-play-state: paused !important; }'); document.adoptedStyleSheets = [c]; })();'''
def open_page(p, url, w=412, h=915, init='window.LOGO_ON = true;', **ctx):
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    cxt = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR', **ctx)
    if init: cxt.add_init_script(init)
    pg = cxt.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.type + ': ' + m.text) if m.type == 'error' else None); pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(url, wait_until='commit'); pg.wait_for_function('typeof LOGO !== "undefined" && (LOGO.mode || LOGO.done)', timeout=20000)
    return br, pg, errs
def poke(pg, s):                                         # 넘기려고 해 본다
    W, H = s['W'], s['H']
    for x, y in ((W / 2, H / 2), (W * 0.28, H - 150), (W / 2, H - 60), (10, 10)): pg.touchscreen.tap(x, y)
    pg.mouse.dblclick(W / 2, H / 2)
    for k in ('Escape', 'Enter', ' '): pg.keyboard.press(k)

def main():
    with sync_playwright() as p:
        print('A · C. 나타남 → 머묾 → 사라짐 · 바탕')
        for nm, w, h, kw in (('세로', 412, 915, {}), ('가로', 915, 412, {}), ('태블릿', 820, 1180, {}), ("'동작 줄이기'", 412, 915, dict(reduced_motion='reduce'))):
            br, pg, errs = open_page(p, PWA, w=w, h=h, init=HOLD, **kw)
            # 때는 앞으로만 옮긴다(되돌리면 브라우저가 '애니메이션이 끝났다'고 알려 로고가 치워진다)
            o = []
            for t in (0, 550, 1000, 1700, 2380, 2800, 3200, 3500, 3745):
                o.append(pg.evaluate(AT, t))
                if t != 1700: continue
                s = pg.evaluate(ST); im = np.asarray(Image.open(BytesIO(pg.screenshot(path=os.path.join(SHOTS, 'a_%dx%d%s.png' % (w, h, '_calm' if kw else ''))))).convert('RGB')).astype(int)
            ok(o[0][0] == 0 and 0.2 < o[1][0] < 0.8 and o[2][0] > 0.99 and o[3][0] == 1 and o[4][0] > 0.99 and 0.2 < o[5][0] < 0.8 and o[6][0] < 0.01, '%s: 로고의 투명도 %s' % (nm, [round(x[0], 2) for x in o[:7]]))
            ok(all(x[1] == 1 for x in o[:7]) and 0 < o[7][1] < 1 and o[8][1] < 0.02, '   검은 덮개는 로고가 다 사라진 뒤에 걷힌다 %s' % [round(x[1], 2) for x in o[5:]])
            lw = min(0.78 * w, 1.10 * h, 860)
            ok(s['nat'] == [1414, 367] and abs(s['rect'][2] - lw) < 1 and abs(s['rect'][0] + s['rect'][2] / 2 - w / 2) < 1 and abs(s['rect'][1] + s['rect'][3] / 2 - h / 2) < 1, '   한가운데 · 너비 %.0fpx(화면 너비의 %.0f%%)' % (s['rect'][2], 100 * s['rect'][2] / w))
            x, y, a, b = [v * 2 for v in s['rect']]; out = np.ones(im.shape[:2], bool); out[int(y) - 2:int(y + b) + 3, int(x) - 2:int(x + a) + 3] = False
            lime = (np.abs(im - np.array([231, 251, 29])).max(axis=2) <= 3).mean() * im.shape[0] * im.shape[1] / (a * b)
            ok(s['bg'] == 'rgb(0, 0, 0)' and im[out].max() == 0 and 0.44 < lime < 0.52, '   로고 밖의 화소는 모두 0,0,0 · 로고의 빛 231,251,29(로고 네모의 %.0f%%)' % (100 * lime))
            ok(not errs, '   오류 없음 %s' % errs[:3]); br.close()

        print('B. 덮개 · 건너뛸 수 없다 · 걷힌 뒤')
        br, pg, errs = open_page(p, PWA); s = pg.evaluate(ST)
        for _i in range(4):                                # 기계가 바빠 재기 전에 다 지나갔으면 다시 연다
            if s['has'] and s['el'] < 2500: break
            br.close(); br, pg, errs = open_page(p, PWA); s = pg.evaluate(ST)
        ok(s['has'] and s['cover'] and s['z'] == '90' and all(s['hit']), '화면을 다 덮고 맨 위에 있다 — 어디를 눌러도 로고가 받는다(%s)' % s['hit'])
        poke(pg, s); s2 = pg.evaluate(ST); ok((s2['has'] and not s2['done'] or s2['el'] > 3700) and not s2['modal'], '누르고 · 두 번 누르고 · Esc · Enter 를 눌러도 넘어가지 않는다(%.1f초)' % (s2['el'] / 1000.0))
        pg.wait_for_function('LOGO.done', timeout=15000); s3 = pg.evaluate(ST); ok(not s3['has'] and 3600 <= s3['el'] <= 13500, '끝나면 사라진다 — 연 지 %.1f초(보통 3.8초)' % (s3['el'] / 1000.0))
        pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(700); pg.screenshot(path=os.path.join(SHOTS, 'b_title.png'))
        ver = pg.evaluate('GAME_VERSION + "|" + document.getElementById("tVer").textContent'); ok(ver.startswith(B.VER + '|' + B.VER), '판 번호 %s' % ver)
        pg.locator('#tNew').tap(); pg.wait_for_timeout(900); ok(pg.evaluate('!!MODAL || CINE.on'), '로고가 걷힌 뒤에는 제목 화면의 [새 게임]이 눌린다')
        ok(not errs, '오류 없음 %s' % errs[:3]); br.close()

        print('D · E.')
        br, pg, errs = open_page(p, ONE, init=HOLD); pg.evaluate(AT, 1700); s = pg.evaluate(ST); ok(s['has'] and s['nat'] == [1414, 367] and s['iop'] == 1, '한 장짜리 판에서도 같은 로고'); br.close()
        br, pg, errs = open_page(p, PWA, init=''); d = pg.evaluate(ST); ok(not d['has'] and d['mode'] == 'off' and d['done'], '자동 조작 브라우저에서는(LOGO_ON 없이) 로고가 뜨지 않는다'); br.close()
        for f in ('pwa/index.html', 'offline.html', 'artifact/index.html'):
            t = open(os.path.join(DIST, f), encoding='utf-8').read(); ok('video/aaronk' not in t and 'aria-label="AaronK"' not in t and 'M0 0H1.116C1.854' not in t and t.count('aria-label="5001 games"') == 1, '%s: 옛 로고가 없다' % f)
        ok(not os.path.exists(os.path.join(DIST, 'pwa', 'video', 'aaronk.mp4')) and not os.path.exists(os.path.join(DIST, 'artifact', 'video', 'aaronk.mp4')), '옛 로고의 영상 파일도 없다')
    print('\n' + ('FAIL %d' % len(fails) if fails else 'ALL OK'))
    for f in fails: print('  -', f)
    sys.exit(1 if fails else 0)
main()
