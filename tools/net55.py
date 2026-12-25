# 앱판(dist/pwa)을 GitHub Pages 처럼(gzip) 내보내며 무엇을 얼마나 받는지 잰다:  python3 tools/net55.py [폴더]
import sys, os, gzip, json, threading, http.server, functools, time, hashlib
from playwright.sync_api import sync_playwright
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dist', 'pwa')); LOG = []; GZ = {}
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def do_HEAD(self): self.go(True)
    def do_GET(self): self.go(False)
    def go(self, head):
        p = self.path.split('?')[0].lstrip('/') or 'index.html'; f = os.path.join(R, p)
        if not os.path.isfile(f): self.send_response(404); self.send_header('Content-Length', '0'); self.end_headers(); LOG.append((time.time(), p, 0, 404)); return
        b = open(f, 'rb').read(); et = '"%s"' % hashlib.md5(b).hexdigest()[:12]; ext = f.rsplit('.', 1)[-1]; ct = {'html': 'text/html; charset=utf-8', 'js': 'application/javascript', 'json': 'application/json', 'webp': 'image/webp', 'jpg': 'image/jpeg', 'png': 'image/png', 'mp3': 'audio/mpeg', 'mp4': 'video/mp4', 'webmanifest': 'application/manifest+json'}.get(ext, 'application/octet-stream')
        rg = self.headers.get('Range'); code = 200; ex = []
        if self.headers.get('If-None-Match') == et: self.send_response(304); self.send_header('ETag', et); self.end_headers(); LOG.append((time.time(), p, 0, 304)); return
        if rg and rg.startswith('bytes='):
            a, z = rg[6:].split('-'); a = int(a or 0); z = int(z) if z else len(b) - 1; ex = [('Content-Range', 'bytes %d-%d/%d' % (a, z, len(b)))]; b = b[a:z + 1]; code = 206
        elif ext in ('html', 'js', 'json', 'webmanifest') and 'gzip' in (self.headers.get('Accept-Encoding') or ''):
            if f not in GZ: GZ[f] = gzip.compress(b, 6)
            b = GZ[f]; ex = [('Content-Encoding', 'gzip')]
        self.send_response(code); [self.send_header(k, v) for k, v in ex]; self.send_header('Content-Type', ct); self.send_header('ETag', et); self.send_header('Cache-Control', 'max-age=600'); self.send_header('Accept-Ranges', 'bytes'); self.send_header('Content-Length', str(len(b))); self.end_headers()
        if not head:
            try: self.wfile.write(b); LOG.append((time.time(), p, len(b), code))
            except Exception: pass
def serve():
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=s.serve_forever, daemon=True).start(); return s.server_port
def tally(n0=0):
    m = {}
    for t, p, n, c in LOG[n0:]: k = p.split('/')[0] if '/' in p else p; m[k] = m.get(k, 0) + n
    return round(sum(m.values()) / 1e6, 2), {k: round(v / 1e6, 2) for k, v in sorted(m.items(), key=lambda q: -q[1])}
if __name__ == '__main__':
    port = serve()
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR').new_page(); err = []; pg.on('pageerror', lambda e: err.append(str(e)[:200]))
        t0 = time.time(); pg.goto('http://127.0.0.1:%d/' % port); pg.wait_for_function("() => { var e = document.getElementById('ld'); return !e || e.classList.contains('off'); }", timeout=90000); print('첫 화면을 누를 수 있기까지 %.1f초' % (time.time() - t0), tally())
        pg.wait_for_function('window.R3 && R3.ready', timeout=90000); print('지도까지', tally()); n = len(LOG); pg.wait_for_timeout(45000); print('첫 화면에 45초', tally(n))
        n = len(LOG); pg.locator('#tNew').tap(); pg.wait_for_timeout(2500); print('새 판 창', tally(n)); n = len(LOG)
        pg.evaluate("() => { UI.guidePick = false; UI.sound = true; }"); pg.locator('#modal .rows .row[data-a=f]').nth(0).tap(); pg.wait_for_timeout(300); pg.locator('#modal [data-a=go]').tap(); pg.wait_for_timeout(9000)
        for i in range(12):
            if pg.evaluate("() => !!G && typeof cineSkip === 'function' && cineSkip()"): pg.wait_for_timeout(500)
            else: break
        pg.wait_for_timeout(5000); print('판을 시작', tally(n)); n = len(LOG); pg.wait_for_timeout(20000); print('판에서 20초', tally(n)); print('모두', tally()); print('오류', err[:3]); b.close()
