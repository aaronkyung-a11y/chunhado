# v0.40.1 — 여는 순간의 AaronK 로고를 화면으로 확인한다.          python3 tests/d58.py      찍은 그림은 tests/shots58/
#   로고는 페이지가 받아지는 동안 돈다 — 시험 틀(browser.py 의 run)은 지도까지 다 풀린 뒤에 걸음을 시작하므로 여기서는 페이지를 제 손으로 연다.
#   시험 틀(자동 조작 브라우저)에서는 로고가 뜨지 않으므로(앞선 시험들의 길을 막는다) LOGO_ON 으로 켠다.
#   A 영상으로 돈다(세로 · 가로) — 화면을 다 덮는다 · 눌러도 · Esc 를 눌러도 넘어가지 않는다 · 끝나면 걷히고 제목 화면이 눌린다
#   A3(v0.40.2) 바탕은 흰색이고 영상이 화면을 통째로 덮는다 — 영상의 네모가 보이지 않는다(화면 그림의 화소를 잰다) · 기기가 영상의 흰색을 다르게 그려도 화면 어디에도 경계가 없다
#   B 소리 있는 자동 재생이 막히면 소리 없이 돈다 / 허락되면 소리를 내어 돈다 · 효과음을 껐으면 소리 없이
#   C 영상을 껐을 때 · '동작 줄이기' · 영상 파일이 없을 때(한 장짜리 판)는 같은 로고의 멈춘 그림 — 역시 넘어가지 않는다
#   D 시험 틀에서는(LOGO_ON 없이) 뜨지 않는다
#   영상은 판 옆의 video/ 에서 읽으므로 앱판(dist/pwa/)으로 본다. 시험 틀의 크롬은 H.264 를 튼다(진짜 크롬).
import sys, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import browser as B
SHOTS = os.path.join(ROOT, 'shots58'); os.makedirs(SHOTS, exist_ok=True)
PWA = B.url_of('file://' + os.path.normpath(os.path.join(ROOT, '..', 'dist', 'pwa', 'index.html')))      # v0.55: http 로
ONE = 'file://' + os.path.normpath(os.path.join(ROOT, '..', 'dist', 'offline.html'))
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
ST = '''() => { var b = document.getElementById('logo'), v = b && b.querySelector('video'), s = b && b.querySelector('.lg-s'), r = b && b.getBoundingClientRect(), rv = v && v.getBoundingClientRect(), rs = s && s.getBoundingClientRect();
  function top(x, y) { var e = document.elementFromPoint(x, y); return !!(e && b && (e === b || b.contains(e))); }
  var W = innerWidth, H = innerHeight;
  return { has: !!b, mode: LOGO.mode, done: LOGO.done, snd: !!LOGO.snd, el: Date.now() - LOGO.t0, cls: b ? b.className : '', op: b ? +getComputedStyle(b).opacity : -1, z: b ? getComputedStyle(b).zIndex : '',
    cover: !!r && r.left <= 0 && r.top <= 0 && r.right >= W && r.bottom >= H, hit: b ? [top(W / 2, H / 2), top(8, 8), top(W - 8, H - 8), top(W / 2, H - 60), top(W * 0.28, H - 150)] : [],
    t: v ? v.currentTime : -1, dur: v ? v.duration : -1, paused: v ? v.paused : null, muted: v ? v.muted : null, vw: v ? v.videoWidth : 0, vh: v ? v.videoHeight : 0, src: v ? (v.currentSrc || '').split('/').pop() : '',
    vop: v ? +getComputedStyle(v).opacity : -1, vdisp: v ? getComputedStyle(v).display : '', blend: v ? getComputedStyle(v).mixBlendMode : '', bg: b ? getComputedStyle(b).backgroundColor : '', fit: v ? getComputedStyle(v).objectFit : '', vrect: rv ? [Math.round(rv.left), Math.round(rv.top), Math.round(rv.width), Math.round(rv.height)] : null,
    sop: s ? +getComputedStyle(s).opacity : -1, srect: rs ? [Math.round(rs.left), Math.round(rs.top), Math.round(rs.width), Math.round(rs.height)] : null, paths: s ? s.querySelectorAll('path').length : 0,
    modal: !!(document.getElementById('modal') && document.getElementById('modal').innerHTML), ver: (typeof GAME_VERSION !== 'undefined') ? GAME_VERSION : '', W: W, H: H }; }'''
def open_page(p, url, w=412, h=915, init='window.LOGO_ON = true;', args=(), **ctx):
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] + list(args))
    cxt = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR', **ctx)
    if init: cxt.add_init_script(init)
    pg = cxt.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.type + ': ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.goto(url, wait_until='commit')
    pg.wait_for_function('typeof LOGO !== "undefined" && (LOGO.mode || LOGO.done)', timeout=20000)
    return br, pg, errs
def wait_done(pg, ms=15000):
    pg.wait_for_function('LOGO.done', timeout=ms); return pg.evaluate('Date.now() - LOGO.t0')
def poke(pg, s):                                         # 넘기려고 해 본다: 한가운데 · [새 게임] 자리 · 구석을 누르고, Esc · Enter · 뒤로
    W, H = s['W'], s['H']
    for x, y in ((W / 2, H / 2), (W * 0.28, H - 150), (W / 2, H - 60), (10, 10)):
        pg.touchscreen.tap(x, y); pg.wait_for_timeout(60)
    pg.mouse.click(W / 2, H / 2); pg.mouse.dblclick(W / 2, H / 2)
    for k in ('Escape', 'Enter', ' '): pg.keyboard.press(k)
    pg.wait_for_timeout(150)

def main():
    with sync_playwright() as p:
        print('A. 영상으로 돈다 — 세로 화면')
        br, pg, errs = open_page(p, PWA)
        pg.wait_for_function('LOGO.mode === "play"', timeout=8000); pg.wait_for_timeout(700)
        a = pg.evaluate(ST); print('   ', {k: a[k] for k in ('mode', 'el', 'cls', 'z', 'cover', 'hit', 't', 'dur', 'muted', 'vw', 'vh', 'src', 'blend', 'bg', 'fit', 'vrect', 'snd')})
        ok(a['has'] and a['mode'] == 'play' and a['cls'] == 'play' and a['src'] == 'aaronk.mp4' and a['vw'] == 1080 and a['vh'] == 1920 and 4.4 < a['dur'] < 4.6 and a['t'] > 0.3 and not a['paused'], '여는 순간 로고 영상이 돈다(%s %dx%d · %.1f초 · 지금 %.1f초)' % (a['src'], a['vw'], a['vh'], a['dur'], a['t']))
        ok(a['cover'] and a['z'] == '90' and all(a['hit']) and a['op'] == 1 and a['vop'] == 1, '화면을 다 덮고 맨 위에 있다 — 어디를 눌러도 로고가 받는다(%s)' % a['hit'])
        ok(a['bg'] == 'rgb(255, 255, 255)' and a['blend'] == 'normal' and a['fit'] == 'cover', 'v0.40.2: 바탕은 흰색 · 영상은 합성 없이 그대로 · 화면을 덮게 맞춘다(cover)')
        lw = max(0.64 * a['W'], 0.36 * a['H'])
        ok(a['vrect'][0] <= 0 and a['vrect'][1] <= 0 and a['vrect'][0] + a['vrect'][2] >= a['W'] and a['vrect'][1] + a['vrect'][3] >= a['H'], '영상이 화면을 통째로 덮는다(%s) — 로고의 너비는 화면 높이의 36%%(%.0fpx · 화면 너비의 %.0f%%)' % (a['vrect'], lw, 100.0 * lw / a['W']))
        poke(pg, a)
        a2 = pg.evaluate(ST)
        for again in range(2):                          # v0.43: 기계가 바빠 누름이 영상이 끝난 뒤에야 닿았으면(넘긴 것이 아니다) 다시 연다
            if a2['el'] < 4600: break
            print('    (누름이 %.1f초에야 닿았다 — 다시 연다)' % (a2['el'] / 1000.0)); br.close(); br, pg, errs = open_page(p, PWA)
            pg.wait_for_function('LOGO.mode === "play"', timeout=8000); pg.wait_for_timeout(700); a = pg.evaluate(ST); poke(pg, a); a2 = pg.evaluate(ST)
        ok(a2['has'] and a2['mode'] == 'play' and not a2['done'] and a2['op'] == 1 and a2['t'] > a['t'] and not a2['paused'] and not a2['modal'], '누르고 · 두 번 누르고 · Esc · Enter 를 눌러도 넘어가지 않는다(영상 %.1f → %.1f초 · 아래의 창은 열리지 않았다)' % (a['t'], a2['t']))
        pg.wait_for_function('document.querySelector("#logo video").currentTime > 2.2', timeout=8000); pg.screenshot(path=os.path.join(SHOTS, 'a1_writing.png'))
        pg.wait_for_function('document.querySelector("#logo video") && document.querySelector("#logo video").currentTime > 4.2', timeout=8000); pg.screenshot(path=os.path.join(SHOTS, 'a2_logo.png'))
        poke(pg, a)
        a3 = pg.evaluate(ST)
        ok(a3['has'] and not a3['done'] and not a3['modal'], '다 써진 뒤에 눌러도 넘어가지 않는다')
        el = wait_done(pg); a4 = pg.evaluate(ST)
        ok(not a4['has'] and 5200 <= el <= 7500, '끝나면 서서히 걷히고 사라진다 — 연 지 %.1f초(영상 4.5 + 머묾 0.3 + 걷힘 0.6)' % (el / 1000.0))
        pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(SHOTS, 'a3_title.png'))
        ver = pg.evaluate('GAME_VERSION + "|" + document.getElementById("tVer").textContent')
        ok(ver.startswith(B.VER + '|' + B.VER), '판 번호 %s' % ver)
        pg.locator('#tNew').tap(); pg.wait_for_timeout(900)
        ok(pg.evaluate('!!MODAL || CINE.on'), '로고가 걷힌 뒤에는 제목 화면의 [새 게임]이 눌린다')
        ok(not errs, '오류 없음 %s' % errs[:3]); br.close()

        print('A2. 가로 화면')
        br, pg, errs = open_page(p, PWA, w=915, h=412)
        pg.wait_for_function('LOGO.mode === "play"', timeout=8000)
        pg.wait_for_function('document.querySelector("#logo video").currentTime > 4.2', timeout=9000)
        b = pg.evaluate(ST); pg.screenshot(path=os.path.join(SHOTS, 'a4_wide.png'))
        lw = max(0.64 * b['W'], 0.36 * b['H'])
        ok(b['cover'] and all(b['hit']) and b['vrect'][0] <= 0 and b['vrect'][1] <= 0 and b['vrect'][0] + b['vrect'][2] >= b['W'] and b['vrect'][1] + b['vrect'][3] >= b['H'], '가로 화면: 영상이 화면을 통째로 덮는다(%s) — 로고의 너비 %.0fpx(화면 너비의 64%%)' % (b['vrect'], lw))
        wait_done(pg); br.close()

        print('A3. 바탕(v0.40.2) — 화면 그림의 화소를 잰다')
        import numpy as np
        from PIL import Image
        from io import BytesIO
        def grab(pg): return np.asarray(Image.open(BytesIO(pg.screenshot())).convert('RGB')).astype(int)
        HOLD = '''() => { var b = document.getElementById('logo'), v = b.querySelector('video'), par = b.parentNode; b.style.animation = 'none'; v.pause(); v.currentTime = 1.2;
          par.removeChild = function (n) { return n === b ? n : Node.prototype.removeChild.call(this, n); }; }'''      # 글씨를 쓰는 중에 멈춰 두고 잰다(재는 동안 로고가 걷히지도 치워지지도 않게)
        TINT = '''() => { var s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('width', 0); s.setAttribute('height', 0); s.style.position = 'absolute';
          s.innerHTML = '<filter id="tint" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 0.9725 0 0  0 0 0 1 0"/></filter>'; document.body.appendChild(s);
          document.querySelector('#logo video').style.filter = 'url(#tint)'; }'''
        for nm, w, h in (('세로', 412, 915), ('가로', 915, 412), ('태블릿', 820, 1180)):
            br, pg, errs = open_page(p, PWA, w=w, h=h)
            pg.wait_for_function('LOGO.mode === "play"', timeout=8000); pg.evaluate(HOLD); pg.wait_for_timeout(900)
            im = grab(pg); dark = im.sum(axis=2) < 600; ink = int(dark.sum()); ys, xs = np.where(im.sum(axis=2) < 200)
            far = np.ones(dark.shape, bool); far[max(0, ys.min() - 40):ys.max() + 41, max(0, xs.min() - 40):xs.max() + 41] = False      # 먹에서 먼 곳(먹 바로 곁의 몇 화소는 영상을 누를 때 한 단계 어두워진 데가 있다 — 254)
            ok(ink > 1500 and (im[far] == 255).all(), '%s %dx%d: 먹 밖의 화소는 모두 255,255,255 — 영상의 네모도 띠도 없다(먹 %d화소 · 먹의 자리 가로 %d ~ %d)' % (nm, w, h, ink, xs.min(), xs.max()))
            # 영상의 흰색을 다르게 그리는 기기를 흉내 낸다: 영상에 노란 기운(파랑 −7 — 아이폰이 0.40.1 의 영상을 그린 빛 255,255,248)을 입힌다
            pg.evaluate(TINT); pg.wait_for_timeout(700)
            im2 = grab(pg); vals = np.unique(im2[far].reshape(-1, 3), axis=0).tolist()
            if nm == '세로': pg.screenshot(path=os.path.join(SHOTS, 'a5_tinted.png'))
            ok(vals == [[255, 255, 248]] and pg.evaluate('!!document.getElementById("logo")'), '   영상의 흰색이 255,255,248 로 그려지는 기기를 흉내 내도 화면 전체가 한 빛이다(%s%s) — 경계가 없다' % (vals[:3], ' …' if len(vals) > 3 else ''))
            ok(not errs, '   오류 없음 %s' % errs[:3]); br.close()

        print('B. 소리')
        # 휴대폰 브라우저의 보통 때처럼: 누른 적 없는 새 탭은 소리를 못 낸다. 시험 틀의 크롬은 늘 허락하므로(정책 깃발을 줘도) play() 를 바꿔 흉내 낸다 — 소리가 켜진 채로 틀면 NotAllowedError
        BLOCK = '''window.LOGO_ON = true; (function () { var p0 = HTMLMediaElement.prototype.play; window.PLAY_TRIES = [];
          HTMLMediaElement.prototype.play = function () { if (this.closest && this.closest('#logo')) PLAY_TRIES.push(this.muted); if (!this.muted) return Promise.reject(new DOMException('blocked', 'NotAllowedError')); return p0.call(this); }; })();'''
        br, pg, errs = open_page(p, PWA, init=BLOCK)
        pg.wait_for_function('LOGO.mode === "play"', timeout=8000); pg.wait_for_timeout(500); s1 = pg.evaluate(ST)
        tries = pg.evaluate('PLAY_TRIES')
        ok(tries == [False, True] and s1['muted'] is True and not s1['snd'] and not s1['paused'] and s1['t'] > 0.2, '브라우저가 소리 있는 자동 재생을 막으면(누른 적 없는 새 탭) 소리 없이 다시 틀어 돈다(%.1f초 · 튼 차례 %s)' % (s1['t'], tries))
        br.close()
        br, pg, errs = open_page(p, PWA, args=['--autoplay-policy=no-user-gesture-required'])
        pg.wait_for_function('LOGO.mode === "play"', timeout=8000); s2 = pg.evaluate(ST)
        vol = pg.evaluate('document.querySelector("#logo video").volume')
        ok(s2['muted'] is False and s2['snd'] and abs(vol - 0.9) < 0.01, '소리 있는 자동 재생이 허락되면(홈 화면에 설치한 앱 등) 소리를 내어 돈다(크기 %.1f)' % vol)
        br.close()
        br, pg, errs = open_page(p, PWA, args=['--autoplay-policy=no-user-gesture-required'], init='window.LOGO_ON = true; try { localStorage.setItem("chunhado_opts", JSON.stringify({ sound: false })); } catch (e) {}')
        pg.wait_for_function('LOGO.mode === "play"', timeout=8000); s3 = pg.evaluate(ST)
        ok(s3['muted'] is True and not s3['snd'], '효과음을 꺼 두었으면 소리 없이 돈다')
        br.close()

        print('C. 멈춘 그림')
        for name, kw, url, why in (('영상을 껐을 때', dict(init='window.LOGO_ON = true; try { localStorage.setItem("chunhado_opts", JSON.stringify({ video: false })); } catch (e) {}'), PWA, 'c1_still_off'),
                                   ("'동작 줄이기'", dict(reduced_motion='reduce'), PWA, 'c2_still_calm'),
                                   ('영상 파일이 없을 때(한 장짜리 판)', dict(), ONE, 'c3_still_nofile')):
            br, pg, errs = open_page(p, url, **kw)
            pg.wait_for_function('LOGO.mode === "still"', timeout=9000); t_still = pg.evaluate('LOGO.t1 - LOGO.t0')
            pg.wait_for_function('() => { var e = document.querySelector("#logo .lg-s"); return e && +getComputedStyle(e).opacity > 0.995; }', timeout=2500)      # v0.43: 다 떠오른 뒤에 잰다(페이지가 바쁘면 1초 뒤에도 떠오르는 중이었다)
            c = pg.evaluate(ST)
            ok(c['has'] and c['cls'] == 'still' and c['sop'] > 0.95 and c['vdisp'] == 'none' and c['paths'] == 8 and c['cover'] and all(c['hit']), '%s: 같은 로고의 멈춘 그림(벡터 %d획 · %s) — %.1f초 만에' % (name, c['paths'], c['srect'], t_still / 1000.0))
            lw = max(0.64 * c['W'], 0.36 * c['H'])
            ok(abs(c['srect'][2] - lw * 1.0235) < 2 and abs(c['srect'][0] + c['srect'][2] / 2 - c['W'] / 2) < 1.5, '   영상 속 로고와 같은 크기 · 같은 자리(너비 %d)' % c['srect'][2])
            poke(pg, c); c2 = pg.evaluate(ST)                # 페이지가 큰 스크립트를 읽느라 누름이 늦게 닿을 수 있다 — 그사이 제때가 되어 걷혔으면 넘긴 것이 아니다(아래에서 걷힌 때를 본다)
            ok((c2['has'] and not c2['done'] or c2['el'] >= t_still + 3200) and not c2['modal'], '   눌러도 넘어가지 않는다')
            if c2['has']: pg.screenshot(path=os.path.join(SHOTS, why + '.png'))
            el = wait_done(pg)
            ok(t_still + 3200 <= el <= t_still + 5200 and not pg.evaluate(ST)['has'], '   %.1f초 뒤에 걷힌다(멈춘 그림 2.6 + 걷힘 0.6 — 눌렀어도 일찍 걷히지 않았다)' % ((el - t_still) / 1000.0))
            br.close()

        print('D. 시험 틀')
        br, pg, errs = open_page(p, PWA, init='')
        d = pg.evaluate(ST)
        ok(not d['has'] and d['mode'] == 'off' and d['done'], '자동 조작 브라우저에서는(LOGO_ON 없이) 로고가 뜨지 않는다 — 앞선 시험들이 그대로 돈다')
        br.close()
    print('\n' + ('FAIL %d' % len(fails) if fails else 'ALL OK'))
    for f in fails: print('  -', f)
    sys.exit(1 if fails else 0)
main()
