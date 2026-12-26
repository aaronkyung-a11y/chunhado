# v0.56 — 방문 집계(12-26 21:27 "이 게임에 GoatCounter 집계를 넣어 줘"). 진짜 집계 주소로는 아무것도 보내지 않는다 — 앱 주소와 집계 주소를 모두 가로채 이 컴퓨터에서 답한다.
#   1 다섯 가지를 센다 · 보내는 칸   2 세지 않는 곳(클로드 안 · 자동 점검 · 개발용 컴퓨터 · 아티팩트 판)   3 메뉴의 글(한국어 · 일본어)
import sys, os, json, mimetypes, urllib.parse as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__)); PWA = os.path.join(ROOT, '..', 'dist', 'pwa'); SH = os.path.join(ROOT, 'shots77'); os.makedirs(SH, exist_ok=True)
APP = 'https://aaronkyung-a11y.github.io/chunhado/'; GC = 'https://5001games.goatcounter.com/count'; fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
def world(p, init='', human=True, base=APP, folder=PWA):
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    cx = br.new_context(viewport={'width': 360, 'height': 780}, is_mobile=True, has_touch=True, locale='ko-KR', service_workers='block'); hits = []
    if human: cx.add_init_script("Object.defineProperty(Navigator.prototype, 'webdriver', { get: function () { return false; } }); window.LOGO_OFF = 1;")
    cx.add_init_script("window.LANG_ASK = 0; try { if (!localStorage.getItem('chunhado_lang')) localStorage.setItem('chunhado_lang', 'ko'); localStorage.setItem('chunhado_intro', '1'); } catch (e) { }" + init)
    def files(route):
        u = route.request.url.split('?')[0].split('#')[0][len(base):] or 'index.html'; f = os.path.join(folder, U.unquote(u)); f = os.path.join(f, 'index.html') if os.path.isdir(f) else f
        route.fulfill(status=200, body=open(f, 'rb').read(), content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream') if os.path.isfile(f) else route.fulfill(status=404, body='')
    cx.route('**/*', lambda r: r.abort()); cx.route(base + '**', files)
    def count(route): hits.append(dict(U.parse_qsl(U.urlsplit(route.request.url).query)) | {'_h': {k: v for k, v in route.request.headers.items() if k in ('cookie', 'referer')}}); route.fulfill(status=200, body='')
    cx.route('https://5001games.goatcounter.com/**', count); cx.route(lambda u: u.startswith('https://example.com/gc-test'), count)
    pg = cx.new_page(); return br, pg, hits
def ready(pg): pg.wait_for_function("window.R3 && R3.ready && typeof TALLY === 'function'", timeout=90000); pg.wait_for_timeout(700)
def ps(h): return [x['p'] for x in h]
START = "() => { scenarioUse('200'); newGame(0, 7, '200'); UI.sound = false; UI.video = false; startGame(true); }"
with sync_playwright() as p:
    print('1. 세는 것'); br, pg, h = world(p); pg.goto(APP + '?from=' + U.quote('맘카페') + '&x=1', referer='https://cafe.example.com/post/12'); ready(pg); print('     ', h)
    ok(ps(h) == ['/chunhado'], '첫 화면을 열면 한 번: %s' % ps(h)); a = h[0]; ok(a['t'] == '천하도 첫 화면' and a['q'] == 'utm_campaign=' + U.quote('맘카페') and a['r'].startswith('https://cafe.example.com') and a['s'].startswith('360,780'), '이름 · 들어온 글 · 화면 크기'); ok(pg.evaluate('location.search') == '?x=1', '?from= 은 읽은 뒤 주소에서 지운다')
    pg.evaluate("customSave([{ n: '비밀이름', ldr: 70, war: 70, int: 70, pol: 70, cha: 70, apt: 'BBBBB', nav: 'B', by: 170, sk: '', por: 'n37m03', on: true, at: 'me' }])"); pg.evaluate(START); pg.wait_for_timeout(600); pg.evaluate("() => { G = null; showTitle(); }"); pg.evaluate(START); pg.wait_for_timeout(600)
    ok(ps(h) == ['/chunhado', 'chunhado-게임 시작'], '게임 시작은 하루에 한 번: %s' % ps(h)); ok(h[1]['e'] == 'true' and h[1]['t'] == '천하도 게임 시작', '사건으로 보낸다')
    pg.evaluate("() => { G.over = 'win'; showGameOver(); }"); pg.wait_for_timeout(900); ok(ps(h)[2:] == ['chunhado-한 판 완료'], '천하통일: %s' % ps(h)); pg.evaluate("() => { UI.ending = null; for (var i = 0; i < 5 && MODAL; i++) closeDialog(); }")
    pg.evaluate("window.dispatchEvent(new Event('appinstalled')); window.dispatchEvent(new Event('appinstalled'));"); pg.wait_for_timeout(300); ok(ps(h)[3:] == ['chunhado-앱 설치'], '앱 설치는 한 번: %s' % ps(h))
    keys = set(k for x in h for k in x); ok(keys <= {'p', 't', 's', 'rnd', 'e', 'r', 'q', '_h'}, '보내는 칸은 이것뿐이다: %s' % sorted(keys)); ok(not any('비밀이름' in json.dumps(x, ensure_ascii=False) or '조조' in json.dumps(x, ensure_ascii=False) or 'cookie' in x['_h'] for x in h), '이름 · 게임 기록 · 쿠키가 없다'); s = pg.evaluate("localStorage.getItem('chunhado.seen')"); ok(json.loads(s).keys() == {'d', 'a'}, '저장 이름 chunhado.seen = ' + s)
    n = len(h); pg.reload(); ready(pg); ok(ps(h)[n:] == ['/chunhado'], '같은 날 다시 열면 첫 화면만: %s' % ps(h)[n:]); pg.evaluate("localStorage.setItem('chunhado.seen', JSON.stringify({ d: '2026-1-1', a: 1 }))"); n = len(h); pg.reload(); ready(pg); ok(ps(h)[n:] == ['/chunhado', 'chunhado-다시 온 기기'], '다른 날 다시 열면: %s' % ps(h)[n:])
    n = len(h); pg.evaluate("() => { G = null; localStorage.setItem('chunhado.seen', JSON.stringify({ d: '2026-1-1', a: 1 })); document.dispatchEvent(new Event('visibilitychange')); }"); pg.wait_for_timeout(300); ok(ps(h)[n:] == [], '같은 날에는 다시 보내지 않는다'); br.close()
    br, pg, h = world(p, "var mm0 = window.matchMedia; window.matchMedia = function (q) { return /standalone/.test(q) ? { matches: true, addEventListener: function () { }, addListener: function () { } } : mm0.call(window, q); };"); pg.goto(APP); ready(pg); ok(ps(h) == ['/chunhado', 'chunhado-앱 설치'], '앱으로 처음 열면 설치를 센다: %s' % ps(h)); pg.evaluate("() => { scenarioUse('200'); newGame(0, 7, '200'); startGame(true); G.over = 'lose'; showGameOver(); }"); pg.wait_for_timeout(700); ok('chunhado-한 판 완료' in ps(h), '패망도 한 판 완료'); br.close()
    br, pg, h = world(p, "try { localStorage.setItem('chunhado_lang', 'ja'); } catch (e) { }"); pg.goto(APP + 'ja/?from=x-ja'); ready(pg); pg.evaluate(START); pg.wait_for_timeout(500); ok(ps(h) == ['/chunhado', 'chunhado-게임 시작'] and h[0].get('q') == 'utm_campaign=x-ja', '일본어 판도 같은 이름으로 센다: %s %s' % (ps(h), h[0].get('q')))
    print('3. 메뉴의 글'); 
    for lg in ('ja', 'ko'):
        if lg == 'ko': br.close(); br, pg, h = world(p); pg.goto(APP); ready(pg); pg.evaluate(START); pg.wait_for_timeout(500)
        pg.evaluate("() => { for (var i = 0; i < 5 && MODAL; i++) closeDialog(); showMenu(); }"); pg.wait_for_timeout(500); pg.locator('#modal details.tly summary').tap(); pg.wait_for_timeout(300); pg.evaluate("document.querySelector('details.tly').scrollIntoView({ block: 'end' })"); pg.wait_for_timeout(200); t = pg.evaluate("document.querySelector('details.tly').textContent"); pg.screenshot(path=os.path.join(SH, 'menu_%s.png' % lg)); ok('GoatCounter' in t and ('쿠키를 쓰지 않고' in t if lg == 'ko' else 'Cookie は使わず' in t and not any('가' <= c <= '힣' for c in t)), t)
    br.close()
    print('2. 세지 않는 곳')
    for nm, kw, url in (('자동 점검(navigator.webdriver)', dict(human=False), APP), ('클로드 안(window.claude.use)', dict(init="window.claude = { use: function () { return Promise.reject(); } };"), APP), ('클로드의 주소', dict(base='https://abc.claudeusercontent.com/x/'), 'https://abc.claudeusercontent.com/x/'), ('아티팩트 판', dict(base='https://abc.example.com/x/', folder=os.path.join(ROOT, '..', 'dist', 'artifact')), 'https://abc.example.com/x/'), ('개발용 컴퓨터', dict(base='http://127.0.0.1:9/'), 'http://127.0.0.1:9/')):
        br, pg, h = world(p, **kw); pg.route('**/three.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=open(os.path.join(ROOT, '..', 'vendor', 'package', 'build', 'three.min.js'), 'rb').read())); pg.goto(url); ready(pg); pg.evaluate(START); pg.wait_for_timeout(400); pg.evaluate("() => { G.over = 'win'; showGameOver(); window.dispatchEvent(new Event('appinstalled')); }"); pg.wait_for_timeout(500); ok(not h and pg.evaluate("localStorage.getItem('chunhado.seen')") is None, '%s: 아무것도 보내지도 적지도 않는다 %s' % (nm, ps(h))); br.close()
    br, pg, h = world(p, human=False, base='http://127.0.0.1:9/'); pg.goto('http://127.0.0.1:9/?gc=' + U.quote('https://example.com/gc-test')); ready(pg); ok(ps(h) == ['/chunhado'], '개발용 컴퓨터에서 ?gc= 를 주면 그리로(시험용)'); br.close()
print('\n%s' % ('모두 통과' if not fails else '실패 %d: %s' % (len(fails), fails[:4]))); sys.exit(1 if fails else 0)
