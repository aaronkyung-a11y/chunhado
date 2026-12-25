# v0.7 앱(PWA)판 점검 — dist/pwa 를 내 컴퓨터의 http 서버로 띄워 놓고: 서비스 워커 등록, 설치 조건, 저장(캐시), 음악 미리 받기와 구간 요청,
#   인터넷을 끊은 채 다시 열기, 새 판을 올렸을 때 바로 바뀌는지, '앱으로 설치' 단추
#   python3 tools/build.py --pwa && python3 tests/d13.py
import sys, os, json, time, subprocess, socket, hashlib
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__)); PWA = os.path.join(ROOT, '..', 'dist', 'pwa')
RES = []
def check(name, cond, got=None):
    RES.append((name, bool(cond)))
    print(('  ok   ' if cond else '  FAIL ') + name + ('' if cond else '  ← ' + json.dumps(got, ensure_ascii=False)[:500]))
s = socket.socket(); s.bind(('127.0.0.1', 0)); PORT = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=PWA, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
URL = 'http://127.0.0.1:%d/' % PORT
errors = []
idx = os.path.join(PWA, 'index.html'); orig = open(idx, 'rb').read()
import re
LIST = re.search(rb"res/list-[0-9a-f]+\.json", orig).group(0).decode(); WARM = "{ t: 'warm', list: '%s' }" % LIST; NRES = len(json.load(open(os.path.join(PWA, LIST))))      # v0.55
try:
    time.sleep(0.8)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        cxt = br.new_context(viewport={'width': 412, 'height': 915}, is_mobile=True, has_touch=True, locale='ko-KR')
        pg = cxt.new_page()
        pg.on('console', lambda m: errors.append(m.type + ': ' + m.text + ' @ ' + str((m.location or {}).get('url', ''))[:120]) if m.type == 'error' else None)      # v0.10.1: 어느 자원인지도 적는다
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        t0 = time.time(); pg.goto(URL); pg.wait_for_function('window.R3 && R3.ready', timeout=90000); t1 = time.time()
        print('  처음 열기(서버에서) %.1f초' % (t1 - t0))
        # ---------- 1. 서비스 워커·설치 조건 ----------
        sw = pg.evaluate('''async () => { var reg = await navigator.serviceWorker.ready; for (var i = 0; i < 50 && !navigator.serviceWorker.controller; i++) await new Promise(function (r) { setTimeout(r, 100); });
          return { scope: reg.scope, state: reg.active && reg.active.state, controlled: !!navigator.serviceWorker.controller, manifest: (document.querySelector('link[rel=manifest]') || {}).href,
            apple: !!document.querySelector('link[rel=apple-touch-icon]'), install: !!document.getElementById('tInstall'), hidden: document.getElementById('tInstall').hidden }; }''')
        print('  서비스 워커', sw)
        check('서비스 워커가 등록되어 이 화면을 맡음', sw['state'] == 'activated' and sw['controlled'] and sw['scope'] == URL, sw)
        check('manifest·애플 아이콘 연결이 들어 있음', sw['manifest'] == URL + 'manifest.webmanifest' and sw['apple'], sw)
        cdp = cxt.new_cdp_session(pg)
        man = cdp.send('Page.getAppManifest'); ie = cdp.send('Page.getInstallabilityErrors')
        mj = json.loads(man.get('data') or '{}')
        print('  manifest 오류', man.get('errors'), '| 설치 조건 오류', ie.get('installabilityErrors'))
        check('크롬이 manifest 를 오류 없이 읽음', not man.get('errors') and mj.get('name') == '삼국지 천하도' and mj.get('display') == 'fullscreen' and len(mj.get('icons', [])) == 3, man.get('errors'))
        other = [e for e in ie.get('installabilityErrors', []) if e.get('errorId') != 'in-incognito']     # 시험용 브라우저는 늘 시크릿 창이라 그 한 가지는 뜬다
        check('크롬의 설치 조건 검사에 걸리는 것이 없음(시험 창이 시크릿이라는 것 말고)', other == [], ie)
        from PIL import Image
        ok_icons = True; sizes = []
        for ic in mj.get('icons', []):
            im = Image.open(os.path.join(PWA, ic['src'])); sizes.append((ic['src'], im.size, ic['sizes'], ic.get('purpose')))
            if '%dx%d' % im.size != ic['sizes']: ok_icons = False
        check('아이콘 파일 크기가 manifest 에 적은 것과 같음', ok_icons, sizes)
        # ---------- 2. 저장(캐시) ----------
        ca = pg.evaluate('''async () => { var out = {}; var ks = await caches.keys(); for (var i = 0; i < ks.length; i++) { var c = await caches.open(ks[i]); out[ks[i]] = (await c.keys()).map(function (r) { return r.url.replace(location.origin, ''); }); } return out; }''')
        print('  저장:', {k: len(v) for k, v in ca.items()})
        sh = ca.get('chunhado-shell-2', [])
        check('화면·manifest·아이콘이 저장됨(v0.55: 큰 아이콘은 미리 받지 않는다)', '/' in sh and '/manifest.webmanifest' in sh and '/icons/icon-192.png' in sh, sh)
        # v0.55: 브라우저에서 열었을 때는 미리 받지 않는다. 앱으로 열었을 때(페이지가 warm 을 보낸다)만 그림 · 음성 · 영상 · 음악을 모두 받는다
        pg.wait_for_timeout(9000); n0 = pg.evaluate('''async () => { var o = []; for (var k of ['chunhado-bgm-1', 'chunhado-video-1', 'chunhado-res-1']) { var c = await caches.open(k); o.push((await c.keys()).length); } return o; }''')
        check('v0.55: 브라우저에서 열었을 때는 음악 · 영상을 미리 받지 않는다', n0[0] == 0 and n0[1] <= 2 and n0[2] < 80, n0)
        pg.evaluate('async () => { (await navigator.serviceWorker.ready).active.postMessage(' + WARM + '); }')
        n = 0
        for i in range(240):
            n = pg.evaluate('''async () => { var c = await caches.open('chunhado-bgm-1'); return (await c.keys()).length; }''')
            if n >= 29: break
            pg.wait_for_timeout(1000)
        nr = pg.evaluate('''async () => { var c = await caches.open('chunhado-res-1'); return (await c.keys()).length; }''')
        check('앱으로 열면 음악 29곡과 그림 · 음성 %d개를 모두 미리 받아 둠(v0.55)' % NRES, n == 29 and nr == NRES, [n, nr])
        # v0.36: 이름은 그대로인데 내용이 바뀐 곡(0.35 의 일기토 곡) — 받아 둔 옛것을 한 번만 지우고 새것을 받는다(dropStale)
        DUEL = os.path.getsize(os.path.join(PWA, 'bgm', 'duel.mp3'))
        ST = '''async (drop) => { var sh = await caches.open('chunhado-shell-2'), c = await caches.open('chunhado-bgm-1'), mark = new URL('__fresh/bgm35', location.href).href, u = new URL('bgm/duel.mp3', location.href).href;
          if (drop >= 1) await c.put(u, new Response('old duel', { status: 200, headers: { 'Content-Type': 'audio/mpeg', 'Content-Length': '8' } }));      // 0.34 때 받아 둔 옛 곡인 셈
          if (drop === 2) await sh.delete(mark);                                                                                                         // 0.35 까지의 폰: 표시가 없다
          if (drop >= 1) { var reg = await navigator.serviceWorker.ready; reg.active.postMessage({ t: 'warm', list: '' }); }
          var hit = await c.match(u), n = hit ? (await hit.arrayBuffer()).byteLength : -1;
          return { mark: !!(await sh.match(mark)), n: n, keys: (await c.keys()).length }; }'''
        def duel_wait(want, sec):
            r = None
            for i in range(sec * 2):
                r = pg.evaluate(ST, 0)
                if r['n'] == want and r['mark']: break
                pg.wait_for_timeout(500)
            return r
        s0 = pg.evaluate(ST, 0)
        check('v0.36: 처음 깔린 폰 — 표시(__fresh/bgm35)가 남고 일기토 곡은 지금의 것(%d바이트)' % DUEL, s0['mark'] and s0['n'] == DUEL and s0['keys'] == 29, s0)
        pg.evaluate(ST, 2); s1 = duel_wait(DUEL, 60)
        check('v0.36: 옛 곡을 받아 둔 폰(표시 없음) — 다음에 열면 옛것을 지우고 새 곡을 받는다(8 → %d바이트), 표시를 남긴다' % DUEL, s1['mark'] and s1['n'] == DUEL and s1['keys'] == 29, s1)
        pg.evaluate(ST, 1); pg.wait_for_timeout(4000); s2 = pg.evaluate(ST, 0)
        check('v0.36: 표시가 있으면 다시 지우지 않는다(받아 둔 것을 그대로 쓴다 — 열 때마다 받지 않는다)', s2['mark'] and s2['n'] == 8 and s2['keys'] == 29, s2)
        pg.evaluate('''async () => { var c = await caches.open('chunhado-bgm-1'); await c.delete(new URL('bgm/duel.mp3', location.href).href); (await navigator.serviceWorker.ready).active.postMessage({ t: 'warm', list: '' }); }''')
        s3 = duel_wait(DUEL, 60)
        check('(되돌림) 일기토 곡을 다시 받아 둠', s3['n'] == DUEL and s3['keys'] == 29, s3)
        # v0.37: 장면을 고친 시대 영상 네 편(이름은 그대로) — 받아 둔 옛것을 한 번만 지운다. 미리 받지 않는 영상이라, 지운 뒤에는 처음 틀 때 새것을 받는다
        VS = '''async (drop) => { var sh = await caches.open('chunhado-shell-2'), c = await caches.open('chunhado-video-1'), mark = new URL('__fresh/vid37', location.href).href;
          var us = ['190', '207', '221', '234'].map(function (y) { return new URL('video/era_' + y + '.mp4', location.href).href; }), keep = new URL('video/era_194.mp4', location.href).href;
          function old(t) { return new Response(t, { status: 200, headers: { 'Content-Type': 'video/mp4' } }); }
          if (drop > 0) { for (var i = 0; i < us.length; i++) await c.put(us[i], old('old video')); await c.put(keep, old('other video')); }      // 0.36 때 틀어 보아 받아 둔 옛 영상인 셈(194년 것은 고치지 않았다)
          if (drop === 2) await sh.delete(mark);
          if (drop > 0) (await navigator.serviceWorker.ready).active.postMessage({ t: 'warm', list: '' });
          if (drop < 0) { for (var k = 0; k < us.length; k++) await c.delete(us[k]); await c.delete(keep); }
          var left = 0; for (var j = 0; j < us.length; j++) if (await c.match(us[j])) left++;
          return { mark: !!(await sh.match(mark)), left: left, keep: !!(await c.match(keep)), keys: (await c.keys()).length }; }'''
        v0 = pg.evaluate(VS, 0)
        lg = pg.evaluate('''async () => { var c = await caches.open('chunhado-video-1'), r = await c.match(new URL('video/aaronk.mp4', location.href).href); return r ? (await r.arrayBuffer()).byteLength : 0; }''')
        check('v0.40.1: 여는 순간의 로고 영상을 미리 받아 둔다(%d바이트) — 인터넷이 없어도 로고가 돈다' % os.path.getsize(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dist', 'pwa', 'video', 'aaronk.mp4')), lg == os.path.getsize(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dist', 'pwa', 'video', 'aaronk.mp4')), lg)
        check('v0.37: 처음 깔린 폰 — 표시(__fresh/vid37)가 남고, 시대 영상은 미리 받지 않는다(영상 묶음 14편 — v0.55: 전투의 장면 아홉이 더해졌다)', v0['mark'] and v0['left'] == 0 and v0['keys'] == 14, v0)
        pg.evaluate(VS, 2); v1 = None
        for _i in range(60):
            v1 = pg.evaluate(VS, 0)
            if v1['left'] == 0 and v1['mark']: break
            pg.wait_for_timeout(500)
        check('v0.37: 옛 영상을 받아 둔 폰(표시 없음) — 고친 네 편만 지운다(고치지 않은 194년 영상은 그대로), 표시를 남긴다', v1['mark'] and v1['left'] == 0 and v1['keep'] and v1['keys'] == 15, v1)
        pg.evaluate(VS, 1); pg.wait_for_timeout(4000); v2 = pg.evaluate(VS, 0)
        check('v0.37: 표시가 있으면 다시 지우지 않는다', v2['mark'] and v2['left'] == 4 and v2['keep'], v2)
        v3 = pg.evaluate(VS, -1)
        check('(되돌림) 시험으로 넣은 영상을 치움', v3['left'] == 0 and not v3['keep'] and v3['keys'] == 14, v3)
        # 구간 요청(Range): 저장해 둔 곡을 잘라서 답하는가
        raw = open(os.path.join(PWA, 'bgm', 'title.mp3'), 'rb').read()
        rg = pg.evaluate('''async () => { var r = await fetch('bgm/title.mp3', { headers: { Range: 'bytes=1000-1999' } }), b = new Uint8Array(await r.arrayBuffer());
          var r2 = await fetch('bgm/title.mp3', { headers: { Range: 'bytes=-500' } }), b2 = new Uint8Array(await r2.arrayBuffer());
          var r3 = await fetch('bgm/title.mp3', { headers: { Range: 'bytes=99999999-' } });
          var r4 = await fetch('bgm/title.mp3'), b4 = await r4.arrayBuffer();
          return { st: r.status, cr: r.headers.get('content-range'), len: b.length, head: Array.prototype.slice.call(b, 0, 16), st2: r2.status, cr2: r2.headers.get('content-range'), len2: b2.length, tail: Array.prototype.slice.call(b2, 484, 500), st3: r3.status, st4: r4.status, len4: b4.byteLength }; }''')
        N = len(raw)
        check('구간 요청에 206 과 맞는 바이트', rg['st'] == 206 and rg['len'] == 1000 and rg['cr'] == 'bytes 1000-1999/%d' % N and rg['head'] == list(raw[1000:1016]), rg)
        check('끝에서부터의 구간·범위 밖·전체 요청', rg['st2'] == 206 and rg['len2'] == 500 and rg['cr2'] == 'bytes %d-%d/%d' % (N - 500, N - 1, N) and rg['tail'] == list(raw[-16:]) and rg['st3'] == 416 and rg['st4'] == 200 and rg['len4'] == N, rg)
        # ---------- 3. '앱으로 설치' 단추 ----------
        b0 = pg.evaluate('''() => { var b = document.getElementById('tInstall'), h0 = b.hidden; b.click(); var d0 = MODAL ? document.querySelector('#modal .dlg-h h2').textContent + '|' + document.querySelector('#modal .dlg-b').textContent.slice(0, 60) : ''; closeDialog();
          var called = 0, e = new Event('beforeinstallprompt'); e.prompt = function () { called++; }; window.dispatchEvent(e); var h1 = b.hidden; b.click(); var h2 = b.hidden, d1 = !!MODAL;
          window.dispatchEvent(new Event('appinstalled')); var h3 = b.hidden; INSTALL.done = false; installBtn(); return [h0, d0, h1, h2, called, d1, h3, b.textContent]; }''')
        check("v0.27: 첫 화면에 '이 폰에 앱으로 설치' 단추가 늘 보인다 — 설치 신호가 없을 때 누르면 손으로 하는 길(창)을 알려 주고, 신호가 온 뒤에 누르면 설치 창을 부른다(안내 창은 뜨지 않는다). 설치되면 숨는다",
              b0[0] is False and '이 폰에 앱으로 설치' in b0[1] and ('메뉴' in b0[1] or '사파리' in b0[1]) and b0[2] is False and b0[3] is False and b0[4] == 1 and b0[5] is False and b0[6] is True and b0[7] == '이 폰에 앱으로 설치', b0)
        pg.screenshot(path=os.path.join(ROOT, 'shots4', 'd13_01_title.png'))
        # ---------- 3b. 앱으로 열렸을 때(전체 화면) 휴대폰의 '뒤로' ----------
        base_hist = pg.evaluate('history.length')
        pg.add_init_script('''(function () { var mm = window.matchMedia.bind(window); window.matchMedia = function (q) {
          if (/display-mode:\\s*(standalone|fullscreen)/.test(q)) return { matches: true, media: q, addListener: function () {}, removeListener: function () {}, addEventListener: function () {}, removeEventListener: function () {} };
          return mm(q); }; })();''')                          # 설치된 앱으로 열린 것처럼(display-mode) 꾸민다
        pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=90000); pg.wait_for_timeout(500)
        check('v0.27: 앱으로 열렸을 때(설치된 뒤)는 설치 단추가 숨는다', pg.evaluate("document.getElementById('tInstall').hidden") is True, pg.evaluate("document.getElementById('tInstall').hidden"))
        def back(): pg.evaluate('history.back()'); pg.wait_for_timeout(450)
        def state(): return pg.evaluate('''() => ({ modal: MODAL ? (document.querySelector('#modal .dlg-h h2') || {}).textContent : null, depth: MSTACK.length, sheet: !SHEET ? null : (SHEET.home ? 'home' : 'sel'), title: !$('title').classList.contains('off'), toast: $('toast').classList.contains('on') ? $('toast').textContent : '' })''')
        pg.locator('#tHelp').tap(); pg.wait_for_timeout(400); s0 = state(); back(); s1 = state()
        check("제목 화면에서 도움말을 연 채 '뒤로' → 도움말만 닫힘", s0['modal'] == '도움말' and s1['modal'] is None and s1['title'], [s0, s1])
        pg.locator('#tNew').tap(); pg.wait_for_timeout(350)
        # v0.34: 여기서는 영상을 끄지 않아 [새 게임]을 처음 누르면 첫 오프닝이 먼저 돈다 — 세력 창은 그 뒤에 뜬다. 창이 뜬 지 0.2초 안의 누름은 버려지므로(delegate 의 MPAINT) 뜬 지 0.32초 뒤에 누른다
        pg.wait_for_function("() => MODAL && document.querySelector('#modal .row') && Date.now() - MPAINT > 320", timeout=60000)
        pg.locator('#modal .row').nth(0).tap(); pg.wait_for_timeout(300); pg.locator('#modal [data-a=go]').tap(); pg.wait_for_timeout(900)
        # v0.28: 첫 안내 창은 시작 영상(8초)이 걷힐 때 뜬다. 창이 막 바뀐 뒤 0.2초 안의 누름은 버리게 되어 있어(delegate 의 MPAINT), 뜨자마자 누르면 닫히지 않을 때가 있었다(회귀에서 한 번) → 뜬 지 0.3초 뒤에 누른다
        pg.wait_for_function("() => MODAL && document.querySelector('#modal [data-a=close]') && Date.now() - MPAINT > 300", timeout=75000)      # v0.37: 30초 → 75초 — 0.33 부터 시대 영상(28초쯤)이 먼저 돈다. 30초는 빠듯해서 다른 일이 함께 돌 때 넘겼다
        pg.locator('#modal [data-a=close]').nth(0).tap(); pg.wait_for_timeout(800)
        pg.locator('#btnList').tap(); pg.wait_for_timeout(350); pg.locator('#modal .tabs button[data-v=off]').tap(); pg.wait_for_timeout(300); pg.locator('#modal .row[data-a=off]').nth(1).tap(); pg.wait_for_timeout(400)
        a = state(); back(); b = state(); back(); c = state()
        check("목록 → 무장 정보에서 '뒤로' → 목록 → 한 번 더 → 닫힘", a['depth'] == 1 and b['modal'] == '목록' and b['depth'] == 0 and c['modal'] is None and c['sheet'] == 'home', [a, b, c])
        pg.evaluate('() => { gotoBase(facBases(G.player)[0]); }'); pg.wait_for_timeout(500); a = state(); back(); b = state()
        check("거점 창에서 '뒤로' → STATUS 창", a['sheet'] == 'sel' and b['sheet'] == 'home', [a, b])
        back(); c = state()
        check("더 물러날 곳이 없으면 '한 번 더 누르면 나갑니다'만 띄우고 그대로", '한 번 더' in c['toast'] and c['sheet'] == 'home' and pg.evaluate('!!(window.R3 && R3.ready)'), c)
        pg.wait_for_timeout(2900)
        pg.locator('#btnMenu').tap(); pg.wait_for_timeout(350); a = state(); back(); b = state()
        check("잠시 뒤에는 다시 '뒤로'를 받음(메뉴 닫힘)", a['modal'] and a['modal'].startswith('메뉴') and b['modal'] is None, [a, b])
        # ---------- 4. 인터넷을 끊고 다시 열기 ----------
        cxt.set_offline(True)
        t0 = time.time(); pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=90000); t1 = time.time()
        print('  인터넷 없이 다시 열기 %.1f초' % (t1 - t0))
        check('인터넷이 없어도 열림', pg.evaluate('!!(window.R3 && R3.ready) && typeof GAME_VERSION === "string"'), None)
        pg.locator('#tHelp').tap(); pg.wait_for_timeout(2500)
        m = pg.evaluate('() => ({ mode: BGM.mode, file: BGM.file, paused: BGM.el ? BGM.el.paused : null, t: BGM.el ? BGM.el.currentTime : -1, dead: Object.keys(BGM.dead), n: Object.keys(SND.buf).length })')
        check('인터넷이 없어도 음악(저장해 둔 title.mp3)과 효과음이 나옴', m['mode'] == 'file' and m['file'] == 'title' and m['paused'] is False and m['t'] > 0.5 and m['n'] == 35, m)
        pg.locator('#modal .dlg-h .x').tap(); pg.wait_for_timeout(300)
        pg.locator('#tNew').tap(); pg.wait_for_timeout(300); pg.locator('#modal .row').nth(0).tap(); pg.wait_for_timeout(300); pg.locator('#modal [data-a=go]').tap(); pg.wait_for_timeout(900)
        pg.wait_for_function("() => MODAL && document.querySelector('#modal [data-a=close]') && Date.now() - MPAINT > 300", timeout=75000)      # v0.28: 위와 같은 까닭. v0.36: 인터넷이 없으면 시대 영상(받아 두지 않는다) 대신 그림으로 넘기는 장면이 30초쯤 간다 — 30초 기다림은 빠듯했다
        pg.locator('#modal [data-a=close]').nth(0).tap(); pg.wait_for_timeout(2500)
        m = pg.evaluate('() => ({ mode: BGM.mode, file: BGM.file, name: BGM.name, paused: BGM.el ? BGM.el.paused : null, t: BGM.el ? BGM.el.currentTime : -1, date: dateStr() })')
        check('인터넷 없이 새 게임 시작 + 평시 음악', m['mode'] == 'file' and m['name'].startswith('field') and m['paused'] is False and m['t'] > 0.3, m)
        pg.screenshot(path=os.path.join(ROOT, 'shots4', 'd13_02_offline_game.png'))
        cxt.set_offline(False)
        # ---------- 5. 새 판을 올리면 다음에 열 때 바로 바뀌는가 ----------
        time.sleep(1.2)                                      # 서버의 Last-Modified 는 초 단위
        open(idx, 'wb').write(orig.replace(b'<title>', b'<!-- d13-new-build --><title>', 1))
        t0 = time.time(); pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=90000); t1 = time.time()
        got = pg.evaluate('() => document.documentElement.outerHTML.indexOf("d13-new-build") >= 0')
        print('  새 판을 올린 뒤 다시 열기 %.1f초' % (t1 - t0))
        check('서버의 화면이 바뀌면 다음에 열 때 새 화면', got, got)
        cxt.set_offline(True); pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=90000)
        got2 = pg.evaluate('() => document.documentElement.outerHTML.indexOf("d13-new-build") >= 0')
        check('새 화면이 저장되어 인터넷 없이도 새 화면', got2, got2)
        cxt.set_offline(False)
        br.close()
finally:
    open(idx, 'wb').write(orig)
    srv.terminate()
# v0.10.1: 인터넷 없이 새 판을 시작했을 때, 그때 처음 필요해진 글꼴 조각(예: '등용할 만한 무장'의 招 — 판에 따라 나오기도 안 나오기도 한다)은 받을 수 없다.
#   그 글자는 기기의 글꼴로 대신 그려질 뿐이라 오류로 치지 않고 적어만 둔다(전부터 있던 일 — 0.10.1 에서 군사의 권유가 잦아져 더 자주 걸렸다).
font_miss = [e for e in errors if 'fonts.gstatic.com' in e and 'ERR_FAILED' in e]
if font_miss: print('  (참고) 인터넷 없이 처음 필요해진 글꼴 조각 %d건 — 그 글자는 기기의 글꼴로 그려진다: %s' % (len(font_miss), [e.split('.')[-2] for e in font_miss]))
errs = [e for e in errors if 'GPU stall' not in e and 'GL Driver Message' not in e and 'status of 416' not in e and e not in font_miss]   # 416 은 범위 밖 구간을 일부러 물은 것
print('console errors:', len(errs)); [print('   ', e[:300]) for e in errs[:10]]
bad = [n for n, ok in RES if not ok]
print('검사 %d개 가운데 통과 %d, 실패 %d' % (len(RES), len(RES) - len(bad), len(bad)))
sys.exit(1 if bad or errs else 0)
