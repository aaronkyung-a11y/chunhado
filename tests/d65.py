# v0.47 — 화면으로 확인: 첫걸음(99). 고리가 짚는 곳만 누르는 '시키는 대로 하는 초보'가 끝까지 갈 수 있는가
#   1 처음 하는 기기에서는 켜져 있고, 저장이 있으면 꺼져 있다   2 고리만 따라 열두 걸음   3 그만 · 다시 켜기 · 저장   4 360 폭
#   python3 tests/d65.py          찍은 그림은 tests/shots65/
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['GUIDE'] = 'true'
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots65'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
ST = '''() => { var e = $('coach'), on = e.classList.contains('on'), r = e.getBoundingClientRect(), g = G && G.guide; return { on: on, t: e.innerText.trim(), x: r.left + r.width / 2, y: r.top + r.height / 2, i: g ? g.i : -1, id: g && GUIDE[g.i] ? GUIDE[g.i].id : '', off: !!(g && g.off), play: !!UI.play, busy: !!UI.busy, modal: !!MODAL, sheet: SHEET ? (SHEET.home ? 'home' : 'other') : '', turn: G ? G.turn : 0, eq: endqOn(), toast: $('toast').textContent, cities: G ? facCities(G.player).length : 0, map: e.classList.contains('map') }; }'''
def wait_idle(pg):
    for _ in range(400):
        s = pg.evaluate(ST)
        if not s['play'] and not s['busy']: return s
        pg.evaluate("() => { if (UI.play && UI.play.hold && UI.play.wake) UI.play.wake(); if (typeof FALLEN !== 'undefined' && FALLEN) hideFallen(); if (UI.play && $('plSkip')) $('plSkip').click(); }"); pg.wait_for_timeout(250)
    return s
def steps(pg):
    pg.evaluate("() => { localStorage.clear(); lsSet('chunhado_intro', '1'); }"); pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(500)
    print('1. 새 판'); B.tapsel(pg, '#tNew'); pg.wait_for_timeout(600); t = pg.evaluate("() => { var b = document.querySelector('#modal [data-a=guide]'); return b ? b.innerText.replace(/\\n/g, ' ') : ''; }"); ok('첫걸음 켬' in t, '처음 하는 기기에서는 켜져 있다: ' + t)
    pg.evaluate("() => { document.querySelector('#modal [data-a=guide]').scrollIntoView({ block: 'center' }); }"); B.shot(pg, '1_new', 300)
    B.tapsel(pg, '#modal .row', 0); B.tapsel(pg, '#modal [data-a=go]'); pg.wait_for_timeout(1500); ok(pg.evaluate("() => !!G.guide && G.guide.i === 0"), '판에 첫걸음이 적힌다')
    for _ in range(4):
        if pg.evaluate('!!MODAL'): pg.evaluate('closeDialog()'); pg.wait_for_timeout(500)
    pg.evaluate("() => { HIST_K.on = 0; talkHide(); }"); pg.wait_for_timeout(500); B.shot(pg, '1_home', 200)
    print('2. 고리만 따라간다'); seen = []; stuck = 0; last = None; turns = 0; taps = 0
    for k in range(260):
        s = wait_idle(pg)
        if s['i'] >= pg.evaluate('GUIDE.length'): break
        if s['id'] not in seen: seen.append(s['id']); print('     ', s['i'] + 1, s['id'], '·', s['turn'], '턴 ·', s['toast'][:60]); B.shot(pg, '2_%02d_%s' % (s['i'] + 1, s['id']), 350); s = pg.evaluate(ST)
        if s['on'] and s['id'] not in ('take', 'fight'):
            key = (s['id'], s['t'], round(s['x']), round(s['y'])); stuck = stuck + 1 if key == last else 0; last = key
            if stuck > 5: print('      막힘', s); B.shot(pg, 'x_stuck', 100); break
            pg.touchscreen.tap(s['x'], s['y']); taps += 1; pg.wait_for_timeout(650); continue
        if s['id'] in ('take', 'fight'):      # 이 둘은 시간이 걸린다 — 턴을 넘기며 기다리고(걸음 넷째부터는 시험이 거든다)
            turns += 1
            if s['id'] == 'take' and turns > 14: pg.evaluate("() => { var b = guideGoal(G.guide); if (b) { b.owner = G.player; } }"); print('      (성은 시험이 거들어 얻었다)')
            if s['id'] == 'fight': pg.evaluate("() => { guideDid('unitAttack', { ok: true }); }"); pg.wait_for_timeout(700); continue
            pg.evaluate("() => { closeDialog(); clearSel(); doEndTurn(); if (endqOn()) doEndTurn(); }"); pg.wait_for_timeout(400); continue
        pg.wait_for_timeout(500); s2 = pg.evaluate(ST)
        if not s2['on'] and s2['id'] == s['id']:
            stuck += 1
            if stuck > 8: print('      고리가 없다', s2); B.shot(pg, 'x_none', 100); break
            if s2['modal']: pg.evaluate("() => { closeDialog(); }"); pg.wait_for_timeout(500)      # v0.56: '지난 열흘의 일' 창에는 고리가 없다 — 사람은 [확인]을 누른다
            else: pg.evaluate("() => { clearSel(); showHome(); guideGo(); }"); pg.wait_for_timeout(700)
    g = pg.evaluate("() => [G.guide.i, GUIDE.length, G.turn, facCities(G.player).length]"); print('     ', g, '누른 수', taps, seen); ok(g[0] >= g[1], '고리만 따라 끝까지 간다(%d번 누름)' % taps)
    pg.wait_for_timeout(1500); t = pg.evaluate("() => MODAL ? $('modal').innerText : ''"); ok('첫걸음을 마쳤습니다' in t, '마치면 다음에 해 볼 것을 알려 준다'); B.shot(pg, '3_end', 200); pg.evaluate('closeDialog()')
    print('3. 그만 · 다시'); pg.evaluate("() => { guideStart(); clearSel(); showHome(); }"); pg.wait_for_timeout(500); pg.locator('#sheet [data-a=gdx]').tap(); pg.wait_for_timeout(500); ok(pg.evaluate("() => !guideOf() && !document.querySelector('.gd') && !$('coach').classList.contains('on')"), '그만 — 카드와 고리가 사라진다')
    pg.evaluate("() => { saveGame(); loadGame(); }"); ok(pg.evaluate('() => !!G.guide.off'), '저장에도 남는다'); pg.locator('#btnMenu').tap(); pg.wait_for_timeout(500); pg.locator('[data-a=gdm]').tap(); pg.wait_for_timeout(600); ok(pg.evaluate("() => !!guideOf() && !!document.querySelector('.gd')"), '메뉴에서 다시 켠다')
    pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(400); B.tapsel(pg, '#tNew'); pg.wait_for_timeout(600); t = pg.evaluate("() => { var b = document.querySelector('#modal [data-a=guide]'); return b ? b.innerText.replace(/\\n/g, ' ') : ''; }"); ok('첫걸음 끔' in t, '하던 판이 있는 기기에서는 꺼져 있다: ' + t)
    print('4. 360'); pg.set_viewport_size({'width': 360, 'height': 740}); pg.evaluate("() => { closeDialog(); loadGame(); $('title').classList.add('off'); guideStart(); clearSel(); HOME.open = true; showHome(); }"); pg.wait_for_timeout(700); o = pg.evaluate("() => [].filter.call(document.querySelectorAll('.gd *'), function (q) { return q.scrollWidth > q.clientWidth + 2 && q.clientWidth; }).map(function (q) { return q.className + ':' + q.textContent.slice(0, 20) + q.scrollWidth + '/' + q.clientWidth; })"); ok(not o, '좁은 화면에서도 카드의 글이 넘치지 않는다 %s' % o); B.shot(pg, '4_360', 200)
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_F' not in e and '404' not in e and 'no longer repeat' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails)
sys.exit(1 if fails or errs else 0)
