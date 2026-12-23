# v0.49 — 화면으로 확인: 무장 사이의 일(101 c)
#   1 무장 창의 벗 · 원수   2 출진 창의 표와 부대의 줄   3 사람의 일 다섯(묻는 장면 · 뒷이야기)   4 싸움의 예상   5 도움말   6 360 폭
#   python3 tests/d67.py          찍은 그림은 tests/shots67/
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots67'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
def close_all(pg): pg.evaluate('() => { if (typeof HISTV !== "undefined" && HISTV) { HISTV.then = null; hideHist(true); } for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); clearSel(); }'); pg.wait_for_timeout(450)
OVER = "() => [].filter.call(document.querySelectorAll('#modal .dlg *, #hist:not([hidden]) *'), function (q) { return q.clientWidth && getComputedStyle(q).overflowX !== 'auto' && q.scrollWidth > q.clientWidth + 2 && !/^(I|CANVAS)$/.test(q.tagName) && !q.closest('.nm'); }).map(function (q) { return q.className + ':' + q.textContent.slice(0, 20); }).slice(0, 5)"
SET = {
 'af_rec': "var M = afMine(), t = G.officers.filter(function (q) { return q.st === 'free' && q.f < 0 && afBest(q) >= 62; })[0]; t.loc = hHome(G.player).id; X = { f: G.player, o: offByName('제갈량').id, t: t.id };",
 'af_feud': "X = { f: G.player, o: offByName('장비').id, t: offByName('조운').id }; rlAdd(offByName('장비'), offByName('조운'), -60);",
 'af_let': "X = { f: G.player, o: offByName('관우').id, t: offByName('장료').id };",
 'af_wine': "X = { f: G.player, o: offByName('장비').id, t: offByName('조운').id };",
 'af_teach': "X = { f: G.player, o: offByName('관평').id, t: offByName('제갈량').id };",
}
def ask(pg, k):
    close_all(pg)
    return pg.evaluate("() => { var X; " + SET[k] + " afB(offByName('제갈량')).gold = 9000; hHome(G.player).gold = 9000; histOf().ask = { id: '" + k + "', x: X, turn: G.turn }; flowHist(); return X; }")
def run(pg, w):
    s = '' if w > 400 else '_360'
    print('1. 무장 창'); close_all(pg); pg.evaluate("() => showOfficer(offByName('관우'))"); pg.wait_for_timeout(500)
    t = pg.evaluate("() => { var q = document.querySelector('.rln'); return q ? q.innerText.replace(/\\n/g, ' ') : ''; }"); print('     ', t); ok('벗' in t and '장료' in t and '서황' in t, '관우의 벗: 장료 · 서황'); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '1_off' + s, 150)
    pg.locator(".rln .rlb").first.tap(); pg.wait_for_timeout(500); h = pg.evaluate("() => document.querySelector('#modal .dlg-h, #modal header, #modal h2').innerText"); ok(any(q in h for q in ('장료', '서황', '제갈량')), '이름을 누르면 그 사람의 창 %s' % h.split('\n')[0]); pg.evaluate('backDialog()'); pg.wait_for_timeout(300)
    print('2. 출진'); close_all(pg); pg.evaluate("() => { var b = G.bases[offByName('관우').loc]; ['장비', '조운', '제갈량'].forEach(function (n) { var o = offByName(n); o.st = 'active'; o.f = G.player; o.unit = null; o.loc = b.id; o.acted = false; }); offByName('관우').acted = false; if (relKindSet !== 1) { relKindSet = 1; rlAdd(offByName('제갈량'), offByName('조운'), 70); rlAdd(offByName('관우'), offByName('제갈량'), 70); rlAdd(offByName('조운'), offByName('제갈량'), 0); } b.troops = 20000; b.food = 60000; b.act = 9; b.w.spear = 9000; reindex(); flowDeploy(b); }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { var s = document.querySelectorAll('#modal .row.sel'); for (var i = 0; i < s.length; i++) { var q = document.querySelector('#modal .row.sel'); if (q) q.click(); } }"); pg.wait_for_timeout(300)
    for n in ['관우', '제갈량']: pg.evaluate("(n) => { var r = [].filter.call(document.querySelectorAll('#modal .row'), function (q) { return q.getAttribute('data-v') == offByName(n).id; })[0]; r.scrollIntoView({ block: 'center' }); r.click(); }", n); pg.wait_for_timeout(350)
    t = pg.evaluate("() => $('modal').innerText.replace(/\\n+/g, ' ')"); ok('벗 제갈량 — 공격 · 방어 +3%' in t, '벗을 부장으로: 부대의 줄에 +3%%'); ok(pg.evaluate("() => document.querySelectorAll('#modal .row .rl').length") > 0, '줄마다 주장과의 사이'); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER)); B.shot(pg, '2_dep' + s, 150)
    print('3. 사람의 일')
    for k in ['af_rec', 'af_feud', 'af_let', 'af_wine', 'af_teach']:
        x = ask(pg, k); pg.wait_for_timeout(1500); st = pg.evaluate("() => { var e = $('hist'), i = e.querySelector('.hs-pic > i'); return { on: !e.hidden && e.classList.contains('on'), pic: !!i, two: e.querySelectorAll('.hs-two .por').length, por: [].map.call(e.querySelectorAll('.hs-two .por'), function (q) { return getComputedStyle(q).backgroundImage.indexOf('url(') >= 0; }), n: e.querySelectorAll('.hs-opts button').length, t: e.innerText.slice(0, 400), sh: e.scrollHeight, ch: e.clientHeight }; }")
        ok(st['on'] and st['pic'] and st['two'] == 2 and all(st['por']) and st['n'] >= 2 and 'undefined' not in st['t'], '%s: 그림 · 두 사람 · 고를 것 %d (높이 %d / %d)' % (k, st['n'], st['sh'], st['ch'])); o = pg.evaluate(OVER); ok(not o, '  넘치는 글 없음 %s' % o); B.shot(pg, '3_%s%s' % (k, s), 200)
        pg.locator('#hist .hs-opts button').first.tap(); pg.wait_for_timeout(900); r = pg.evaluate("() => $('hist').innerText"); ok('확인' in r and 'undefined' not in r, '  뒷이야기: ' + ' / '.join(q for q in r.split('\n') if q)[:170]); B.shot(pg, '3_%s_r%s' % (k, s), 120)
        pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(700); ok(pg.evaluate("() => $('hist').hidden || !HISTV") and not pg.evaluate("() => !!(G.hist && G.hist.ask)"), '  닫히고 묻는 일이 없다')
def steps(pg):
    B.start(pg, 0); close_all(pg); ok(pg.evaluate('GAME_VERSION') == B.VER, '판 번호 %s' % pg.evaluate('GAME_VERSION'))
    pg.evaluate("() => { window.relKindSet = 0; UI.video = false; COAL_K.p = 0; HIST_K.p = 0; REL_K.p = 0; scenarioUse('207'); var f = -1; newGame(0, 5, '207'); f = offByName('유비').f; newGame(f, 5, '207'); syncScene(); refreshHud(); refreshSheet(); }"); pg.wait_for_timeout(1200); ok(pg.evaluate("() => off(G.factions[G.player].lord).n") == '유비', '유비로 207년')
    run(pg, 412)
    print('4. 싸움의 예상'); close_all(pg); t = pg.evaluate("() => { var a = { id: 9001, f: G.player, off: [offByName('마초').id], type: 'cav', troops: 5000, max: 5000, c: 60, r: 60 }, d = { id: 9002, f: 1, off: [offByName('조조').id], type: 'sword', troops: 5000, max: 5000, c: 61, r: 60 }; G.year = 212; var h = terrNote(a, d); G.year = 207; return h; }"); print('     ', t[:260]); ok('원수를 만남' in t and '+8%' in t, '원수를 만나면 예상에 적힌다')
    print('5. 도움말'); pg.evaluate("() => showHelp && showHelp()"); pg.wait_for_timeout(500); t = pg.evaluate("() => $('modal').textContent"); ok('벗과 원수' in t and '+3%' in t and '−5%' in t.replace('-5%', '−5%') and '+8%' in t, '도움말에 벗과 원수')
    print('6. 360'); pg.set_viewport_size({'width': 360, 'height': 740}); pg.wait_for_timeout(400); run(pg, 360)
    print('7. 달마다'); close_all(pg); n = pg.evaluate("() => { REL_K.p = 100; G.peace.until = G.turn + 999; var n = 0; for (var i = 0; i < 90 && !G.over; i++) { endTurn(); EVQ.length = 0; if (histAsk()) { n++; histAnswer(histAsk().E.opts(histAsk().x)[0].k); } } return n; }"); ok(3 <= n <= 9, '90턴에 %d번' % n)
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_F' not in e and '404' not in e and 'no longer repeat' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails)
sys.exit(1 if fails or errs else 0)
