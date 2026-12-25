# 모바일 뷰포트에서 실제 조작을 흉내 내며 화면을 찍는다 (v0.2: WebGL — SwiftShader)
import sys, os, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__))
URL = 'file://' + os.path.join(ROOT, '..', 'dist', os.environ.get('PAGE', 'offline.html'))   # 시험은 three.js를 넣은 판으로
SHOTS = os.path.join(ROOT, 'shots2')
VER = 'v0.55.1'                                    # 지금 판의 번호 — 판 번호를 보는 시험들이 여기서 읽는다(v0.19~)
errors = []
# v0.55: 앱판(dist/pwa/)은 그림이 따로 된 파일이라 file:// 로는 지도에 못 쓴다(다른 출처로 친다) — 이 컴퓨터의 http 로 열어 준다(구간 요청에도 답한다). 서비스 워커는 막아 둔다(그것은 d13 · d74 가 본다)
import http.server, threading
class _H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def send_head(self):
        rg = self.headers.get('Range'); f = self.translate_path(self.path)
        if not rg or not rg.startswith('bytes=') or not os.path.isfile(f): return super().send_head()
        import io; b = open(f, 'rb').read(); a, z = rg[6:].split('-'); n = len(b)
        if a == '': a, z = max(0, n - int(z)), n - 1
        else: a, z = int(a), min(int(z) if z else n - 1, n - 1)
        if a > z: self.send_response(416); self.send_header('Content-Range', 'bytes */%d' % n); self.send_header('Content-Length', '0'); self.end_headers(); return None
        self.send_response(206); self.send_header('Content-Type', self.guess_type(f)); self.send_header('Content-Range', 'bytes %d-%d/%d' % (a, z, n)); self.send_header('Accept-Ranges', 'bytes'); self.send_header('Content-Length', str(z - a + 1)); self.end_headers(); return io.BytesIO(b[a:z + 1])
def serve(d):                                    # 폴더 d 를 내보내는 주소
    import functools
    q = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(_H, directory=d)); q.daemon_threads = True; threading.Thread(target=q.serve_forever, daemon=True).start(); return 'http://127.0.0.1:%d/' % q.server_port
def url_of(u):                                   # file://…/dist/pwa/index.html → http
    f = os.path.normpath(u[7:].split('?')[0]) if u.startswith('file://') else ''
    return serve(os.path.dirname(f)) + 'index.html' if f.endswith(os.path.join('dist', 'pwa', 'index.html')) else u
def run(steps, w=412, h=915, dpr=1):
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        cxt = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr, is_mobile=True, has_touch=True, locale='ko-KR', service_workers='block')
        # v0.14: 시험은 같은 길로 흘러야 한다 — 내 공격에서 저절로 벌어지는 일기토(7%)는 화면을 덮으므로 꺼 둔다(일기토를 보는 시험 d24 는 제 손으로 켠다). DUEL_RATE 로 바꿀 수 있다
        # v0.18: 확률은 숫자(%)로 켜 둔다 — 앞선 시험들이 글자를 그대로 견주도록(말로 가늠하는 화면은 d31 이 제 손으로 끈다). PCT=false 로 바꿀 수 있다
        # v0.19: 영상(제목 · 오프닝 · 끝)은 꺼 둔다 — 화면을 덮어 앞선 시험들의 길을 막는다(d33 이 제 손으로 켠다). VIDEO=true 로 바꿀 수 있다
        # v0.31: AI 가 거는 설전(TALK_K.aiAsk) · 붙잡기(TALK_K.hold — AI 가 내 무장을 데려갈 때 내 차례에 묻는 창)도 꺼 둔다 — 앞선 시험들이 같은 길로 흐르도록(d48 이 제 손으로 켠다). AI_TALK · HOLD 로 바꿀 수 있다
        # v0.32: 날씨(WX_K.on — 겨울의 이동력 · 비와 바람이 불 · 화공을 바꾼다)와 구름 전환(WIPE_K.on — 화면을 덮는다)도 꺼 둔다 — 앞선 시험들이 같은 길로 흐르도록(d49 가 제 손으로 켠다). WX · WIPE 로 바꿀 수 있다
        # v0.43: 날짜가 넘어가며 생긴 일의 장면(ROUND_K.on — 작위의 소식처럼 누를 때까지 멈추는 것이 있다)도 꺼 둔다(d61 이 켠다)
        # v0.44: 역사의 갈림길(HIST_K.on)도 꺼 둔다(d62 가 켠다)
        # v0.46 ~ 0.51: 전투 장면(WARF) · 첫걸음 안내(GUIDE) · 사람의 일(AFFAIR) · 하늘의 일(SKY) · 이민족의 습격(RAID)도 꺼 둔다(d64 · d65 · d67 ~ d69 가 켠다)
        # v0.43: 연합(COAL_K.p — 서면 화면을 덮는 장면) · AI 끼리의 항복(RIVAL_K.yieldP)도 꺼 둔다(d61 이 제 손으로 켠다)
        # v0.16: AI 가 거는 일기토(aiAsk) · AI 끼리의 협정(aiPact)도 꺼 둔다 — 앞선 시험들이 같은 길로 흐르도록(d28 이 제 손으로 켠다). AI_ASK · AI_PACT 로 바꿀 수 있다
        cxt.add_init_script("document.addEventListener('DOMContentLoaded', function () { try { if (window.DUEL_K) { DUEL_K.rate = %s; if (DUEL_K.aiAsk !== undefined) DUEL_K.aiAsk = %s; } if (window.DIP_K && DIP_K.aiPact !== undefined) { DIP_K.aiPact = %s; DIP_K.aiPactUp = %s; } if (window.UI && UI.pct !== undefined) UI.pct = %s; if (window.UI) UI.video = %s; if (window.TALK_K) { TALK_K.aiAsk = %s; TALK_K.hold = %s; } if (window.WX_K) WX_K.on = %s; if (window.WIPE_K) WIPE_K.on = %s; if (window.COAL_K) COAL_K.p = %s; if (window.RIVAL_K) RIVAL_K.yieldP = %s; if (window.ROUND_K) ROUND_K.on = %s; if (window.HIST_K) HIST_K.on = %s; if (window.REL_K) REL_K.p = %s; if (window.SKY_K) SKY_K.on = %s; if (window.TRIBE_K) TRIBE_K.raidP = %s; if (window.WARF_K && !%s) UI.warf = false; if (!%s) localStorage.setItem('chunhado_first', 'done'); } catch (e) {} });" % (os.environ.get('DUEL_RATE', '0'), os.environ.get('AI_ASK', '0'), os.environ.get('AI_PACT', '0'), os.environ.get('AI_PACT', '0'), os.environ.get('PCT', 'true'), os.environ.get('VIDEO', 'false'), os.environ.get('AI_TALK', '0'), os.environ.get('HOLD', '0'), os.environ.get('WX', '0'), os.environ.get('WIPE', '0'), os.environ.get('COAL', '0'), os.environ.get('YIELD', '0'), os.environ.get('ROUND', '0'), os.environ.get('HIST', '0'), os.environ.get('AFFAIR', '0'), os.environ.get('SKY', '0'), os.environ.get('RAID', '0'), os.environ.get('WARF', 'false'), os.environ.get('GUIDE', 'false')))
        pg = cxt.new_page()
        pg.on('console', lambda m: errors.append(m.type + ': ' + m.text + (' @ ' + str((m.location or {}).get('url', '')) if 'Failed to load resource' in m.text else '')) if m.type in ('error', 'warning') and 'blocked by Playwright' not in m.text else None)      # 서비스 워커를 막아 둔 것은 시험 틀이다
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        if os.environ.get('CDN'):                       # CDN 판: 주소를 가로채 로컬 파일로 답한다. CDN=fail1 이면 첫 주소는 막는다
            lib = open(os.path.join(ROOT, '..', 'vendor', 'package', 'build', 'three.min.js'), 'rb').read()
            def handler(route):
                u = route.request.url
                if os.environ['CDN'] == 'fail1' and 'cdnjs' in u: route.abort(); return
                if os.environ['CDN'] == 'failall': route.abort(); return
                route.fulfill(status=200, content_type='application/javascript', body=lib)
            pg.route('**/three.min.js', handler)
        pg.goto(url_of(URL))
        if os.environ.get('CDN') == 'failall': pg.wait_for_timeout(1500); steps(pg); br.close(); return
        pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(600)
        steps(pg)
        br.close()
def shot(pg, name, wait=500):
    pg.wait_for_timeout(wait)
    pg.screenshot(path=os.path.join(SHOTS, name + '.png'))
def hexpos(pg, c, r):
    return pg.evaluate('([c,r]) => { var p = hexPos(c,r), s = w2s(p[0],p[1],p[2]), rc = cv.getBoundingClientRect(); return [s[0]+rc.left, s[1]+rc.top]; }', [c, r])
def taphex(pg, c, r):
    x, y = hexpos(pg, c, r); pg.touchscreen.tap(x, y); pg.wait_for_timeout(300)
def duel_in(pg):                                 # v0.42: 두 사람이 달려 들어올 때까지(첫 합의 단추가 켜진다)
    pg.wait_for_function('!DU || !DU.intro', timeout=20000); pg.wait_for_timeout(120)
def tapsel(pg, sel, nth=0):
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(300)
def start(pg, faction=0):
    tapsel(pg, '#tNew'); tapsel(pg, '#modal .row', faction); tapsel(pg, '#modal [data-a=go]'); pg.wait_for_timeout(500); tapsel(pg, '#modal [data-a=close]'); pg.wait_for_timeout(600)
