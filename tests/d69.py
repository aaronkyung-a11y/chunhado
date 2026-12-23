# v0.51 — 화면으로 확인: 이민족(102 b)
#   1 외교 · 내정 · 지도의 진영에서 열기   2 선물 · 원병   3 토벌(무장 → 병력 → 적진 앞 → 사로잡음 → 놓아줌)   4 습격   5 따르게 되었을 때   6 도움말   7 360 폭
#   python3 tests/d69.py          찍은 그림은 tests/shots69/
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots69'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
def close_all(pg): pg.evaluate('() => { if (HISTV) { HISTV.then = null; hideHist(true); } for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); clearSel(); }'); pg.wait_for_timeout(450)
OVER = "() => [].filter.call(document.querySelectorAll('#modal .dlg *, #hist:not([hidden]) *, #sheet *'), function (q) { return q.clientWidth && getComputedStyle(q).overflowX !== 'auto' && getComputedStyle(q).textOverflow !== 'ellipsis' && q.scrollWidth > q.clientWidth + 2 && !/^(I|CANVAS)$/.test(q.tagName) && !q.closest('.nm') && !q.closest('.ap5'); }).map(function (q) { return q.className + ':' + q.textContent.slice(0, 20); }).slice(0, 5)"
SET = '''() => { UI.video = false; COAL_K.p = 0; HIST_K.p = 0; REL_K.p = 0; SKY_K.on = 0; TRIBE_K.raidP = 0; scenarioUse('207'); newGame(0, 5, '207'); var me = G.player, b = hBase('건녕'), home = hHome(me); b.owner = me; baseOfficers(home).filter(function (o) { return !isLord(o); }).slice(0, 8).forEach(function (o) { o.loc = b.id; o.acted = false; }); b.gold = 30000; b.food = 60000; b.troops = 30000; G.factions[me].ap = 250; reindex(); syncScene(); refreshHud(); refreshSheet(); }'''
def hist(pg): return pg.evaluate("() => { var e = $('hist'); return { on: !e.hidden && !!HISTV, id: HISTV && HISTV.id, t: e.innerText, pic: !!e.querySelector('.hs-pic > i'), n: e.querySelectorAll('.hs-opts button').length, por: e.querySelectorAll('.hs-two .por').length }; }")
def run(pg, s):
    pg.evaluate(SET); pg.wait_for_timeout(900)
    print('1. 여는 곳' + s); close_all(pg); pg.evaluate("() => { var b = hBase('건녕'); selectBase(b, false, 'home'); }"); pg.wait_for_timeout(500); ok(pg.locator('#sheet [data-a=tribe]').count() == 1, '맞닿은 성의 내정에 [남만]'); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '1_home' + s, 80)
    close_all(pg); pg.evaluate("() => flowDip(hBase('건녕'))"); pg.wait_for_timeout(400); n = pg.locator('#modal [data-a=tr]').count(); ok(n == 4, '외교에 국경 너머 넷 %d' % n); pg.evaluate("() => document.querySelector('#modal [data-a=tr]').scrollIntoView({ block: 'center' })"); B.shot(pg, '1_dip' + s, 150); pg.locator('#modal [data-a=tr]').first.tap(); pg.wait_for_timeout(700); ok('남만' in pg.evaluate("() => $('modal').innerText"), '누르면 그 부족의 창'); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '1_tribe' + s, 200)
    close_all(pg); pg.evaluate("() => { ensureVisible(25, 218); requestDraw(); }"); pg.wait_for_timeout(900); B.shot(pg, '1_map' + s, 300); pg.evaluate("() => onTap(25, 217)"); pg.wait_for_timeout(500); ok('남만' in pg.evaluate("() => MODAL ? $('modal').innerText : ''"), '지도의 진영을 누르면 열린다')
    print('2. 선물 · 원병'); pg.locator('#modal [data-a=gift]').tap(); pg.wait_for_timeout(500); B.shot(pg, '2_gift' + s, 80); pg.locator('#modal .tr').first.tap(); pg.wait_for_timeout(250); pg.locator('#modal .dlg-f [data-a=ok]').tap(); pg.wait_for_timeout(600); v = pg.evaluate("() => trMood('nan', G.player)"); ok(40 <= v <= 46, '마음이 올랐다 %d' % v); pg.evaluate("() => { trOf('nan').m[G.player] = 74; refreshDialog(); }"); t0 = pg.evaluate("() => hBase('건녕').troops"); pg.locator('#modal [data-a=aid]').tap(); pg.wait_for_timeout(500); ok(pg.evaluate("() => hBase('건녕').troops") == t0 + 3000, '원병 3,000')
    print('3. 토벌'); pg.evaluate("() => { trOf('nan').p = 5; trOf('nan').m[G.player] = 74; }"); pg.locator('#modal [data-a=war]').tap(); pg.wait_for_timeout(500)
    for i in range(2): pg.locator('#modal .tr').nth(i).tap(); pg.wait_for_timeout(200)
    pg.locator('#modal .dlg-f [data-a=ok]').tap(); pg.wait_for_timeout(700); ok(pg.locator('#modal input[type=range]').count() == 1, '병력을 정한다'); B.shot(pg, '3_n' + s, 80); pg.locator('#modal .dlg-f [data-a=ok]').tap(); pg.wait_for_timeout(700); ok(pg.evaluate("() => !!trOf('nan').x"), '출정했다'); t = pg.evaluate("() => $('modal').innerText"); ok('적진으로 가는 중' in t, '창에 토벌대가 보인다'); B.shot(pg, '3_go' + s, 80)
    st = pg.evaluate("() => offStatus(trOffs(trOf('nan').x)[0])"); ok('토벌 중' in st, '무장의 상태: %s' % st)
    close_all(pg); won = False
    for k in range(6):
        pg.evaluate("() => { var x = trOf('nan').x; if (!x) { var b = hBase('건녕'), L = idleOfficers(b).sort(function (p, q) { return q.ldr + q.war - p.ldr - p.war; }).slice(0, 3); trOf('nan').q = 0; G.factions[G.player].ap = 250; b.troops = 30000; cmdTrWar('nan', b, L.map(function (o) { return o.id; }), 9000); x = trOf('nan').x; } histOf().ask = { id: 'tr_war', x: { f: G.player, tr: 'nan' }, turn: G.turn }; flowHist(); }"); pg.wait_for_timeout(1500); h = hist(pg)
        if k == 0: ok(h['id'] == 'tr_war' and h['pic'] and h['n'] == 3 and 'undefined' not in h['t'], '적진 앞: 고를 것 셋'); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '3_war' + s, 200)
        pg.locator('#hist [data-k=ploy]').tap(); pg.wait_for_timeout(900); h = hist(pg); B.shot(pg, '3_war_r' + s, 80); pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(1900); h2 = hist(pg)
        if h2['on'] and h2['id'] == 'tr_king': won = True; break
        pg.evaluate("() => { trHome('nan'); G.officers.forEach(function (o) { if (o.f === G.player) o.acted = false; }); }")
    ok(won, '이기면 사로잡은 우두머리가 이어서 나온다'); ok(h2['por'] == 1 and h2['n'] == 3 and 'undefined' not in h2['t'], '맹획의 얼굴 · 고를 것 셋'); B.shot(pg, '3_king' + s, 200); pg.locator('#hist [data-k=free]').tap(); pg.wait_for_timeout(900); h = hist(pg); ok('놓아준 것 1 / 7' in h['t'], '놓아주었다: ' + ' / '.join(q for q in h['t'].split('\n') if q)[:160]); B.shot(pg, '3_free' + s, 80); pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(600)
    print('4. 습격'); close_all(pg); pg.evaluate("() => { histOf().ask = { id: 'tr_raid', x: { f: G.player, tr: 'nan', b: hBase('건녕').id, n: 6200 }, turn: G.turn }; flowHist(); }"); pg.wait_for_timeout(1500); h = hist(pg); ok(h['pic'] and h['n'] == 3 and 'undefined' not in h['t'], '습격: 고를 것 셋'); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '4_raid' + s, 200); pg.locator('#hist .hs-opts button').first.tap(); pg.wait_for_timeout(900); B.shot(pg, '4_raid_r' + s, 80); pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(500)
    print('5. 따름'); close_all(pg); pg.evaluate("() => { trHome('nan'); trOf('nan').c[G.player] = 6; histOf().ask = { id: 'tr_king', x: { f: G.player, tr: 'nan' }, turn: G.turn }; flowHist(); }"); pg.wait_for_timeout(1300); pg.locator('#hist [data-k=free]').tap(); pg.wait_for_timeout(900); h = hist(pg); ok('우리를 따른다' in h['t'] and '맹획이 신하가 되었다' in h['t'], '일곱 번째: ' + ' / '.join(q for q in h['t'].split('\n') if q)[:200]); B.shot(pg, '5_sub' + s, 80); pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(500); close_all(pg); pg.evaluate("() => flowTribe('nan')"); pg.wait_for_timeout(600); ok('우리를 따름' in pg.evaluate("() => $('modal').innerText"), '창에 따름'); B.shot(pg, '5_tribe' + s, 80)
def steps(pg):
    B.start(pg, 0); close_all(pg); ok(pg.evaluate('GAME_VERSION') == B.VER, '판 번호 %s' % pg.evaluate('GAME_VERSION')); run(pg, '')
    print('6. 도움말'); close_all(pg); pg.evaluate("() => showHelp()"); pg.wait_for_timeout(400); ok('이민족' in pg.evaluate("() => $('modal').textContent"), '도움말')
    print('7. 360'); close_all(pg); pg.set_viewport_size({'width': 360, 'height': 740}); pg.wait_for_timeout(400); run(pg, '_360')
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_F' not in e and '404' not in e and 'no longer repeat' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails)
sys.exit(1 if fails or errs else 0)
