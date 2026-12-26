# v0.55 — 받는 양 줄이기(앱판 dist/pwa/): 그림 · 음성을 쓸 때 받는다(12-25 "그리고 받는 양을 줄이는 것까지 실행")
#   A 처음 열기: 받는 양 · 지도 그림을 기다리지 않고 첫 화면을 누를 수 있다   B 느린 망: 지도가 올 때까지 구름이 덮는다 · 못 받은 그림은 다시 받는다   C 음성은 말할 때 한 마디씩 · 전투의 장면은 그 싸움의 것만
#   D 다시 열기 · 인터넷 없이   E 앱으로 열면 모두 미리 받는다 · 쓰지 않게 된 옛 그림은 치운다   F 0.54 에서 옮겨 가기(서비스 워커 · 하던 판)
#   python3 tools/build.py --pwa && python3 tests/d74.py       (F 는 build/logs/v055/pwa054/ 에 0.54 의 index.html · sw.js 가 있을 때)
import sys, os, json, re, time, threading, http.server
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
from playwright.sync_api import sync_playwright
ROOT = B.ROOT; PWA = os.path.normpath(os.path.join(ROOT, '..', 'dist', 'pwa')); OLD = os.path.normpath(os.path.join(ROOT, '..', 'build', 'logs', 'v055', 'pwa054'))
SHOTS = os.path.join(ROOT, 'shots74'); os.makedirs(SHOTS, exist_ok=True)
fails = []
def ok(c, m, got=None):
    print(('  ok   ' if c else '  FAIL ') + str(m) + ('' if c or got is None else '  ← ' + json.dumps(got, ensure_ascii=False)[:400]))
    if not c: fails.append(m)
LOG = []; TOP = [None]; BAD = {}                         # TOP: 먼저 찾아볼 폴더(0.54) · BAD: {경로의 조각: 남은 실패 횟수}
class H(B._H):
    def translate_path(self, path):
        p = path.split('?')[0].lstrip('/') or 'index.html'
        if TOP[0] and os.path.isfile(os.path.join(TOP[0], p)): return os.path.join(TOP[0], p)
        return os.path.join(PWA, p)
    def do_GET(self):
        p = self.path.split('?')[0].lstrip('/') or 'index.html'
        for k in BAD:
            if k in p and BAD[k] > 0: BAD[k] -= 1; self.send_response(503); self.send_header('Content-Length', '0'); self.end_headers(); LOG.append((p, -1)); return
        f = self.translate_path(self.path); LOG.append((p, os.path.getsize(f) if os.path.isfile(f) else 0)); super().do_GET()
    def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = 'http://127.0.0.1:%d/' % srv.server_port
html = open(os.path.join(PWA, 'index.html'), encoding='utf-8').read(); LIST = re.search(r'res/list-[0-9a-f]+\.json', html).group(0); L = json.load(open(os.path.join(PWA, LIST)))
errs = []
CALM = "document.addEventListener('DOMContentLoaded', function () { try { UI.guidePick = false; } catch (e) {} });"
def ctx(p, init=CALM, **k):
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'])
    c = br.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True, locale='ko-KR', **k)
    if init: c.add_init_script(init)
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); return br, c, pg
def slow(c, pg, kbps, ms):
    q = c.new_cdp_session(pg); q.send('Network.enable'); q.send('Network.emulateNetworkConditions', {'offline': False, 'latency': ms, 'downloadThroughput': kbps * 1000 / 8, 'uploadThroughput': 1e6}); return q
def caches_(pg): return pg.evaluate("async () => { var o = {}; for (var k of await caches.keys()) { var c = await caches.open(k); o[k.replace('chunhado-', '')] = (await c.keys()).map(function (r) { return r.url.replace(location.origin + '/', ''); }); } return o; }")
def usable(pg): pg.wait_for_function("() => { var e = document.getElementById('ld'); return typeof boot === 'function' && window.R3 && (!e || e.classList.contains('off')); }", timeout=90000)
def begin(pg, i=0):
    pg.evaluate("() => { UI.guidePick = false; UI.video = false; }"); pg.locator('#tNew').tap(); pg.wait_for_function("() => MODAL && document.querySelector('#modal .rows .row[data-a=f]') && Date.now() - MPAINT > 320", timeout=30000)
    pg.locator('#modal .rows .row[data-a=f]').nth(i).tap(); pg.wait_for_timeout(300); pg.locator('#modal [data-a=go]').tap()
with sync_playwright() as p:
    print('A. 처음 열기'); br, c, pg = ctx(p); LOG.clear(); pg.goto(URL); usable(pg); pg.wait_for_function('R3.ready', timeout=60000); pg.wait_for_timeout(14000)
    ps = [x for x, n in LOG]; sz = {k: sum(n for x, n in LOG if x.startswith(k)) / 1e6 for k in ('index', 'res/', 'video/', 'bgm/', 'voice/', 'icons/')}; print('     ', {k: round(v, 2) for k, v in sz.items()})
    ok(len(html.encode()) < 6e6, '화면(index.html) %.1f MB — 0.54 는 48 MB' % (len(html.encode()) / 1e6)); ok(not [x for x in ps if x.startswith('bgm/') or x.startswith('voice/')] and sz['video/'] < 1.5, '첫 화면에서는 음악 · 음성을 받지 않는다(영상은 제목뿐)', ps[:60])
    ok(sum(1 for x in ps if x.startswith('res/')) < 60, '초상 · 장면은 받지 않는다: res/ %d개(지도 그림뿐)' % sum(1 for x in ps if x.startswith('res/')))
    n = pg.evaluate("() => [Object.keys(POR_URL).length, Object.keys(PIC_SCN).length, Object.keys(VOICE_DATA).length, Object.keys(SPRITES).length, Object.keys(SOLDIERS).length, Object.keys(TEX).filter(function (k) { return SPRITES[k]; }).length]"); print('     ', n); ok(n[0] >= 700 and n[2] == 528 and n[5] >= n[3], '초상 · 음성의 주소가 모두 있다', n)
    miss = pg.evaluate("(L) => { var h = {}, o = []; L.forEach(function (x) { h['res/' + x] = 1; }); for (var k in POR_URL) if (!h[POR_URL[k]]) o.push(k); for (k in PIC_SCN) if (!h[sceneUrl(k)]) o.push(k); for (k in VOICE_DATA) if (!h[VOICE_DATA[k]] || !VOICE_TEXT[k]) o.push(k); return o; }", L); ok(not miss, '주소마다 파일이 있다(%d개)' % len(L), miss[:5])
    begin(pg); pg.wait_for_timeout(6000); pg.screenshot(path=os.path.join(SHOTS, 'a_game.png')); q = pg.evaluate("() => ({ y: dateStr(), r: R3.ready, own: facOfficers(G.player).every(function (o) { var im = IMG_KEEP[POR_URL[o.por]]; return im && im.complete && im.naturalWidth > 0; }), n: Object.keys(IMG_KEEP).length, all: G.officers.length })"); print('     ', q); ok(q['r'] and q['own'] and q['n'] < q['all'] / 3, '판에 들어서면 우리 무장 · 군주의 초상만 미리 받는다(%d장 / 무장 %d명)' % (q['n'], q['all']))
    print('C. 음성 · 전투의 장면'); pg.evaluate("() => { while (MODAL) closeDialog(); talkHide(); UI.sound = true; UI.voice = true; UI.video = true; audioInit(); }"); pg.wait_for_timeout(500); LOG.clear()
    v = pg.evaluate("async () => { var L = off(G.factions[G.player].lord), a = VOICE.said, r = voiceSay(L, 'deploy'); await new Promise(function (z) { setTimeout(z, 1500); }); return [r, VOICE.said - a, AC.state]; }"); mp = [x for x, n in LOG if x.endswith('.mp3') and x.startswith('res/')]; ok(v[0] and v[1] == 1 and len(mp) == 1, '한마디를 할 때 그 한마디(%.0fKB)만 받아 말한다 %s' % (sum(n for x, n in LOG if x in mp) / 1e3, v), [v, LOG[:5]])
    ok(not [x for x, n in LOG if 'voice41' in x], 'voice41.json(6.4MB)은 받지 않는다')
    w = pg.evaluate("async () => { var me = G.player, foe = me ? 0 : 1, b = facBases(me)[0]; b.w.spear = 9000; b.w.ram = 3; var id = idleOfficers(b)[0].id, r = cmdDeploy(b, { type: 'spear', ids: [id], troops: 3000, food: 3000 }), a = r.unit.id; return [warNeed({ aid: a, tbase: 3 }, me, foe), warNeed({ aid: a }, me, foe), warNeed({ aid: a, tbase: 3 }, foe, me), warNeed({ aid: a }, foe, me), warNeed({ aid: a }, foe, foe)]; }"); ok(w == [['wall', 'foot'], ['foot'], ['lost'], ['rout'], []], '싸움마다 쓰일 장면만 고른다 %s' % w)
    LOG.clear(); pg.evaluate("() => { WARF.got = {}; warGet(['foot']); warGet(['foot', 'wall']); }"); pg.wait_for_timeout(1500); vs = [x for x, n in LOG if x.startswith('video/war')]; ok(vs == ['video/war_foot.mp4', 'video/war_wall.mp4'], '한 번 받은 장면은 다시 받지 않는다 %s' % vs)
    print('D. 다시 열기'); pg.evaluate('() => saveGame()'); LOG.clear(); pg.reload(); usable(pg); pg.wait_for_function('R3.ready', timeout=60000); pg.wait_for_timeout(2500); ps = [x for x, n in LOG if n > 0 and not x.startswith('video/')]; ok(not [x for x in ps if x.startswith('res/')], '두 번째부터는 받아 둔 것으로 연다(res/ 요청 0)', ps[:9])
    c.set_offline(True); pg.reload(); usable(pg); pg.wait_for_function('R3.ready', timeout=60000); pg.wait_for_timeout(500); pg.locator('#tCont').tap(); pg.wait_for_timeout(3000); g = pg.evaluate("() => [!!G, R3.ready, facOfficers(G.player).every(function (o) { var im = IMG_KEEP[POR_URL[o.por]]; return im && im.complete && im.naturalWidth > 0; })]"); ok(g == [True, True, True], '브라우저에서도 본 것까지는 인터넷 없이 이어서 한다', g); pg.screenshot(path=os.path.join(SHOTS, 'd_off.png')); c.set_offline(False)
    print('E. 앱으로 열면'); k0 = len(caches_(pg)['res-1'])
    pg.evaluate("async (x) => { var c = await caches.open('chunhado-res-1'); await c.put(new URL('res/0123456789.webp', location.href).href, new Response('old')); var s = await caches.open('chunhado-shell-2'); await s.delete(new URL('__' + x, location.href).href); await s.put(new URL('__res/list-old.json', location.href).href, new Response('1')); }", LIST)
    APP = "(function () { var mm = window.matchMedia.bind(window); window.matchMedia = function (q) { return /display-mode:\\s*(standalone|fullscreen)/.test(q) ? { matches: true, media: q, addListener: function () {}, addEventListener: function () {} } : mm(q); }; })();"
    c.add_init_script(APP); t0 = time.time(); pg.reload(); usable(pg); ok(pg.evaluate('window.INAPP === true'), '앱으로 열린 것을 안다')
    for i in range(240):
        k = caches_(pg)
        if len(k.get('bgm-1', [])) >= 29 and len(k.get('res-1', [])) >= len(L): break
        pg.wait_for_timeout(1000)
    k = caches_(pg); ok(sorted(k['res-1']) == sorted('res/' + x for x in L), '그림 · 음성 %d개를 모두(전에는 %d개) — 목록에 없는 옛 파일은 치웠다 · %.0f초' % (len(k['res-1']), k0, time.time() - t0), [len(k['res-1']), 'res/0123456789.webp' in k['res-1']]); ok(len(k['bgm-1']) == 29 and len([x for x in k['video-1'] if 'war_' in x]) == 9, '음악 29곡 · 전투의 장면 아홉'); ok([x for x in k['shell-2'] if x.startswith('__res')] == ['__' + LIST], '표시는 지금의 목록 하나', [x for x in k['shell-2'] if x.startswith('__')])
    c.set_offline(True); pg.reload(); usable(pg); pg.wait_for_function('R3.ready', timeout=60000); a = pg.evaluate("async () => { var bad = 0, n = 0; for (var k in POR_URL) { var im = new Image(); im.src = POR_URL[k]; try { await im.decode(); n++; } catch (e) { bad++; } if (n % 9 === 0) { var s = new Image(); s.src = sceneUrl(k) || POR_URL[k]; try { await s.decode(); } catch (e) { bad++; } } } return [n, bad]; }"); ok(a[0] >= 700 and a[1] == 0, '인터넷 없이도 모든 초상이 나온다 %s' % a); c.set_offline(False); br.close()
    print('B. 느린 망(4Mbps · 120ms)'); br, c, pg = ctx(p, service_workers='block'); slow(c, pg, 4000, 120); t0 = time.time(); pg.goto(URL, wait_until='commit'); usable(pg); t1 = time.time() - t0; r1 = pg.evaluate('R3.ready'); ok(not r1, '지도 그림이 오기 전에 첫 화면을 누를 수 있다(%.1f초)' % t1)
    pg.evaluate("() => { UI.video = false; window.LOGO_ON = false; }"); begin(pg); pg.wait_for_timeout(1200); s = pg.evaluate("() => ({ r: R3.ready, w: document.getElementById('wipe').className, t: document.querySelector('#wipe .wp-t').textContent })"); print('     ', s); pg.screenshot(path=os.path.join(SHOTS, 'b_wait.png'))
    if not s['r']: ok('shut' in s['w'] and '펴는 중' in s['t'], '지도가 올 때까지 구름이 덮고 있다')
    pg.wait_for_function('R3.ready', timeout=60000); pg.wait_for_timeout(3500); s = pg.evaluate("() => [document.getElementById('wipe').className, !!G, Object.keys(R3.bases).length]"); ok(s[0] == '' and s[2] > 0, '다 오면 걷힌다 %s' % s); pg.screenshot(path=os.path.join(SHOTS, 'b_done.png')); br.close()
    sp = pg_s = re.search(r'"city_L":\{"u":"(res/[0-9a-f]+\.webp)"', html).group(1); BAD[sp] = 2; br, c, pg = ctx(p, service_workers='block'); LOG.clear(); pg.goto(URL); usable(pg); pg.wait_for_function('R3.ready', timeout=30000); ok([n for x, n in LOG if x == sp][:2] == [-1, -1] and pg.evaluate("!!TEX.city_L"), '성 그림을 두 번 못 받아도 다시 받아 지도가 열린다 %s' % [n for x, n in LOG if x == sp]); BAD.clear(); br.close()
    if os.path.isfile(os.path.join(OLD, 'index.html')):
        print('F. 0.54 에서 옮겨 가기'); TOP[0] = OLD; br, c, pg = ctx(p); pg.goto(URL); pg.wait_for_function('window.R3 && R3.ready', timeout=90000); pg.evaluate("async () => { await navigator.serviceWorker.ready; }"); pg.wait_for_timeout(2500); v0 = pg.evaluate('GAME_VERSION'); pg.evaluate("() => { newGame(1, 5, '194', true, 'normal'); saveGame(); }"); pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=90000)
        TOP[0] = None; time.sleep(1.1); [os.utime(os.path.join(PWA, f)) for f in ('index.html', 'sw.js')]; LOG.clear(); t0 = time.time(); pg.reload(); usable(pg); v1 = pg.evaluate('GAME_VERSION'); pg.wait_for_function('R3.ready', timeout=60000); ok(v0 == 'v0.54' and v1 == re.search(r"GAME_VERSION = '([^']+)'", html).group(1), '다음에 열 때 곧바로 새 판 %s → %s (%.1f초, %.1f MB)' % (v0, v1, time.time() - t0, sum(n for x, n in LOG if n > 0) / 1e6)); pg.wait_for_timeout(9000)
        pg.locator('#tCont').tap(); pg.wait_for_timeout(3000); g = pg.evaluate("() => [!!G && G.factions[G.player].name, R3.ready]"); ok(g[0] and g[1], '하던 판이 그대로 이어진다 %s' % g); k = caches_(pg); print('     ', {x: len(y) for x, y in k.items()}); ok(not [x for x in k['shell-2'] if x.startswith('res/')] and len(k.get('res-1', [])) > 30, '옛 서비스 워커가 화면 묶음에 넣은 그림을 제자리로 옮겼다', [x for x in k['shell-2']][:12]); pg.screenshot(path=os.path.join(SHOTS, 'f_cont.png')); br.close()
    else: print('F. (건너뜀 — 0.54 의 앱판이 없다)')
print('  페이지 오류', errs[:4]); ok(not errs, '페이지 오류 없음')
print('\n%s' % ('모두 통과' if not fails else '실패 %d: %s' % (len(fails), fails[:4]))); sys.exit(1 if fails else 0)
