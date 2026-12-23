# v0.50 — 화면으로 확인: 큰 공사와 하늘의 일(102 a)
#   1 내정의 [큰 공사] — 카드 여섯 · 벌이기 · 진행   2 다 되었다는 소식 · 성의 줄 · 이름표의 도장   3 하늘의 일 다섯(묻는 장면 · 뒷이야기 · 성의 줄)   4 도움말   5 360 폭
#   python3 tests/d68.py          찍은 그림은 tests/shots68/
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots68'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
def close_all(pg): pg.evaluate('() => { if (HISTV) { HISTV.then = null; hideHist(true); } for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); clearSel(); }'); pg.wait_for_timeout(450)
OVER = "() => [].filter.call(document.querySelectorAll('#modal .dlg *, #hist:not([hidden]) *, #sheet *'), function (q) { return q.clientWidth && getComputedStyle(q).overflowX !== 'auto' && getComputedStyle(q).textOverflow !== 'ellipsis' && q.scrollWidth > q.clientWidth + 2 && !/^(I|CANVAS)$/.test(q.tagName) && !q.closest('.nm') && !q.closest('.ap5'); }).map(function (q) { return q.className + ':' + q.textContent.slice(0, 20); }).slice(0, 5)"
def sheet(pg, tab='home'):
    close_all(pg); pg.evaluate("(t) => { var b = hHome(G.player); selectBase(b, false, t); }", tab); pg.wait_for_timeout(500)
def run(pg, s):
    print('1. 큰 공사' + s); pg.evaluate("() => { var b = hHome(G.player); b.gold = 60000; b.food = 90000; G.factions[G.player].ap = 200; b.gp = null; b.gw = null; b.sky = null; b.tax = 0; b.capF = -1; baseOfficers(b).forEach(function (o) { o.acted = false; o.job = null; }); reindex(); }")
    sheet(pg); ok(pg.locator('#sheet [data-a=grand]').count() == 1, '내정에 [큰 공사]'); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '1_home' + s, 100)
    pg.locator('#sheet [data-a=grand]').tap(); pg.wait_for_timeout(900); n = pg.evaluate("() => [document.querySelectorAll('.gpc button').length, [].filter.call(document.querySelectorAll('.gp-p'), function (q) { return getComputedStyle(q).backgroundImage.indexOf('url(') >= 0; }).length]"); ok(n == [6, 6], '카드 여섯 장 · 그림 %s' % n); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '1_cards' + s, 200)
    pg.locator('.gpc [data-v=canal]').tap(); pg.wait_for_timeout(600); B.shot(pg, '1_pick' + s, 100); ok(pg.locator('#modal .tr').count() > 0, '맡을 무장을 고른다'); pg.locator('#modal .tr').first.tap(); pg.wait_for_timeout(300); pg.locator('#modal .dlg-f .btn.pri').tap(); pg.wait_for_timeout(700)
    r = pg.evaluate("() => { var b = hHome(G.player); return b.gw && [b.gw.k, b.gw.left, b.gold, b.food]; }"); ok(r and r[0] == 'canal' and r[2] == 54000 and r[3] == 82000, '공사가 시작되고 금 · 병량이 나갔다 %s' % r); pg.locator('#sheet [data-a=grand]').tap(); pg.wait_for_timeout(700); ok(pg.locator('.gpc .cur .gp-b').count() == 1, '카드에 진행 막대'); B.shot(pg, '1_cur' + s, 100)
    print('2. 다 되었다'); pg.evaluate("() => { var b = hHome(G.player); b.gw.left = 1; gpTick(G.player); b.capF = G.player; b.gp.wall = 1; EVQ.length = 0; syncScene(); requestDraw(); }"); sheet(pg); t = pg.evaluate("() => { var q = document.querySelector('#sheet .gpl'); return q ? q.innerText.replace(/\\n/g, ' ') : ''; }"); ok('수로' in t and '도읍' in t and '큰 성벽' in t, '성의 줄: %s' % t); B.shot(pg, '2_line' + s, 300)
    close_all(pg); pg.evaluate("() => { var b = hHome(G.player); b.sky = { k: 'dry', u: G.turn + 9, m: 0.7 }; ensureVisible(b.c, b.r); syncScene(); requestDraw(); }"); pg.wait_for_timeout(700); B.shot(pg, '2_map' + s, 300); m = pg.evaluate("() => { var i = hHome(G.player).id, o = R3.bases[i]; return o && o.lab.marks.map(function (q) { return q[0]; }); }"); ok(m == ['都', '旱'], '이름표의 도장 %s' % m)
    sheet(pg); t = pg.evaluate("() => document.querySelector('#sheet .skyl').innerText"); ok('가뭄' in t and '×0.7' in t, '성의 줄: %s' % t); B.shot(pg, '2_sky' + s, 100)
    print('3. 하늘의 일')
    for k, w in [('dry', 'open'), ('locust', 'tax'), ('flood', 'dike'), ('plague', 'med'), ('good', 'share')]:
        close_all(pg); pg.evaluate("(k) => { var b = hHome(G.player), L = facCities(G.player).slice(0, k === 'plague' ? 1 : 5); L.forEach(function (q) { q.sky = null; q.gold = 9000; q.food = 30000; }); histOf().ask = { id: SKYEV_OF[k], x: { f: G.player, k: k, L: L.map(function (q) { return q.id; }) }, turn: G.turn }; flowHist(); }", k); pg.wait_for_timeout(1500)
        st = pg.evaluate("() => { var e = $('hist'); return [!!e.querySelector('.hs-pic > i'), e.querySelectorAll('.hs-opts button').length, e.innerText]; }"); ok(st[0] and st[1] >= 2 and 'undefined' not in st[2] and 'NaN' not in st[2], '%s: 그림 · 고를 것 %d' % (k, st[1])); ok(not pg.evaluate(OVER), '  넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '3_%s%s' % (k, s), 200)
        pg.locator('#hist [data-k=%s]' % w).tap(); pg.wait_for_timeout(900); r = pg.evaluate("() => $('hist').innerText"); ok('확인' in r and 'undefined' not in r and 'NaN' not in r, '  뒷이야기: ' + ' / '.join(q for q in r.split('\n') if q)[:200]); B.shot(pg, '3_%s_r%s' % (k, s), 80); pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(600)
def steps(pg):
    B.start(pg, 0); close_all(pg); ok(pg.evaluate('GAME_VERSION') == B.VER, '판 번호 %s' % pg.evaluate('GAME_VERSION'))
    pg.evaluate("() => { UI.video = false; COAL_K.p = 0; HIST_K.p = 0; REL_K.p = 0; SKY_K.on = 0; scenarioUse('207'); newGame(0, 5, '207'); syncScene(); refreshHud(); refreshSheet(); }"); pg.wait_for_timeout(1000); run(pg, '')
    print('4. 도움말'); close_all(pg); pg.evaluate("() => showHelp()"); pg.wait_for_timeout(400); t = pg.evaluate("() => $('modal').textContent"); ok('큰 공사' in t and '하늘의 일' in t and '상평창' in t, '도움말')
    print('5. 360'); close_all(pg); pg.set_viewport_size({'width': 360, 'height': 740}); pg.wait_for_timeout(400); run(pg, '_360')
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_F' not in e and '404' not in e and 'no longer repeat' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails)
sys.exit(1 if fails or errs else 0)
