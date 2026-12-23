# v0.48 — 화면으로 확인: 천하의 기록(101 a)
#   1 여러 해 굴린 판의 지도 · 연표 · 돌려 보기 · 줄을 누르면 그때로   2 그림으로 남기기   3 돌아오기 · 갓 시작한 판 · 옛 저장(기록이 없는 판)   4 끝 화면에서   5 360 폭
#   python3 tests/d66.py          찍은 그림은 tests/shots66/
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots66'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
def close_all(pg): pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); clearSel(); }'); pg.wait_for_timeout(300)
PX = '''() => { var c = document.querySelector('#modal .chr-cv'); if (!c) return null; var d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, n = 0, s = 0; for (var i = 0; i < d.length; i += 64) { var mx = Math.max(d[i], d[i + 1], d[i + 2]), mn = Math.min(d[i], d[i + 1], d[i + 2]); if (mx - mn > 40) n++; s = (s * 31 + d[i] * 7 + d[i + 1] * 3 + d[i + 2]) % 1000003; } return { w: c.width, h: c.height, col: n / (d.length / 64), sum: s, d: document.querySelector('.chr-d').innerText, l: document.querySelector('.chr-l').innerText.replace(/\\n/g, ' '), i: CHRV.i, n: CHRV.F.length }; }'''
OVER = "() => [].filter.call(document.querySelectorAll('#modal .chr *, #modal .dlg-f *'), function (q) { return q.clientWidth && q.scrollWidth > q.clientWidth + 2; }).map(function (q) { return q.className + ':' + q.textContent.slice(0, 20); }).slice(0, 5)"
def steps(pg):
    B.start(pg, 0); close_all(pg); ok(pg.evaluate('GAME_VERSION') == B.VER, '판 번호 %s' % pg.evaluate('GAME_VERSION'))
    print('1. 여러 해'); pg.evaluate("() => { newGame(0, 12345, '194'); COAL_K.p = 1; HIST_K.on = 1; G.aiOnly = true; for (var i = 0; i < 170 && !G.over; i++) { endTurn(); EVQ.length = 0; } G.aiOnly = false; syncScene(); refreshHud(); }")
    pg.locator('#btnMenu').tap(); pg.wait_for_timeout(400); pg.locator('#modal [data-a=chr]').tap(); pg.wait_for_timeout(1500); a = pg.evaluate(PX); print('     ', a); B.shot(pg, '1_now', 200)
    ok(a['col'] > 0.25 and a['n'] > 50, '지도가 세력의 빛깔로 물든다(물든 화소 %.0f%% · 기록 %d달)' % (a['col'] * 100, a['n'])); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER))
    pg.locator('#modal .chr-p').tap(); pg.wait_for_timeout(2600); b = pg.evaluate(PX); print('      도는 중', b['i'], b['d'].replace('\n', '')); ok(0 < b['i'] < a['n'] - 1 and b['sum'] != a['sum'], '처음부터 돌아간다'); B.shot(pg, '1_play', 50); pg.locator('#modal .chr-p').tap(); pg.wait_for_timeout(200); c1 = pg.evaluate(PX)['i']; pg.wait_for_timeout(500); ok(pg.evaluate(PX)['i'] == c1, '다시 누르면 멈춘다')
    n = pg.evaluate("() => document.querySelectorAll('#modal .chr-e button').length"); t = pg.evaluate("() => [].slice.call(document.querySelectorAll('#modal .chr-e button')).slice(0, 8).map(function (q) { return q.innerText.replace(/\\n/g, ' '); })"); print('     ', n, t); ok(n > 5 and not any('undefined' in x or 'NaN' in x or '?' in x for x in t), '연표 %d줄' % n)
    pg.evaluate("() => { var q = document.querySelectorAll('#modal .chr-e button'); q = q[q.length - 1]; q.scrollIntoView({ block: 'center' }); }"); pg.wait_for_timeout(300); B.shot(pg, '1_years', 50); pg.evaluate("() => { var q = document.querySelectorAll('#modal .chr-e button'); q[q.length - 1].click(); }"); pg.wait_for_timeout(700); d = pg.evaluate(PX); ok(d['i'] < a['n'] / 2, '줄을 누르면 그때의 지도로(%s)' % d['d'].replace('\n', ''))
    print('2. 그림으로'); pg.locator('#modal [data-a=pic]').tap(); pg.wait_for_timeout(2500); im = pg.evaluate("() => { var q = document.querySelector('.chr-img'); return q ? [q.naturalWidth, q.naturalHeight] : null; }"); ok(im == [1080, 1500], '한 장의 그림 %s' % im); B.shot(pg, '2_card', 200)
    data = pg.evaluate("() => new Promise(function (r) { var q = document.querySelector('.chr-img'), c = document.createElement('canvas'); c.width = 1080; c.height = 1500; c.getContext('2d').drawImage(q, 0, 0); r(c.toDataURL('image/png').split(',')[1]); })"); import base64; open(os.path.join(B.SHOTS, '2_card_full.png'), 'wb').write(base64.b64decode(data))
    pg.evaluate('backDialog()'); pg.wait_for_timeout(700); e = pg.evaluate(PX); ok(e and e['col'] > 0.2, '돌아오면 지도가 다시 그려진다')
    print('3. 갓 시작한 판'); close_all(pg); pg.evaluate("() => { newGame(0, 1, '207'); showChron(); }"); pg.wait_for_timeout(700); f = pg.evaluate(PX); ok(f['n'] == 1 and '몇 달 뒤' in pg.evaluate("() => $('modal').innerText"), '갓 시작한 판: 지금의 지도와 한 줄 안내')
    close_all(pg); pg.evaluate("() => { delete G.chr; showChron(); }"); pg.wait_for_timeout(500); ok(pg.evaluate(PX)['col'] > 0.2, '기록이 없던 판도 연다'); close_all(pg)
    print('4. 끝 화면'); pg.evaluate("() => { UI.video = false; G.over = 'win'; G.bases.forEach(function (b) { b.owner = 0; }); showGameOver(); }"); pg.wait_for_timeout(900); pg.locator('#modal [data-a=chr]').tap(); pg.wait_for_timeout(800); ok(pg.evaluate(PX) is not None, '끝 화면에서 연다'); B.shot(pg, '4_end', 100); pg.evaluate("() => { closeDialog(); }"); pg.wait_for_timeout(500); ok('천하통일' in pg.evaluate("() => MODAL ? $('modal').innerText : ''"), '닫으면 끝 화면으로 돌아온다')
    print('5. 360'); pg.set_viewport_size({'width': 360, 'height': 740}); pg.evaluate("() => { G.over = null; MODAL = null; newGame(0, 12345, '194'); G.aiOnly = true; for (var i = 0; i < 60; i++) { endTurn(); EVQ.length = 0; } G.aiOnly = false; showChron(); }"); pg.wait_for_timeout(900); ok(not pg.evaluate(OVER), '좁은 화면: 넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '5_360', 200)
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_F' not in e and '404' not in e and 'no longer repeat' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails)
sys.exit(1 if fails or errs else 0)
