# v0.44 — 화면으로 확인: 역사의 갈림길(100)
#   1 턴이 넘어가면 내 차례 첫머리에 묻는다(삼고초려 — 세 번) · 그림 · 사연 · 한마디 · 고를 것이 화면 안   2 나중에 정하기 → 할 일 · 턴 종료의 요약 · 넘기면 맨 아래 것
#   3 남이 정한 일은 재생에서 장면으로, 누를 때까지   4 건너뛴 턴에도 나와 얽힌 일은 보여 준다   5 새 판의 '역사 끔'   6 그림을 못 받아도 · 좁은 화면   7 스물다섯 사건의 창이 모두 넘치지 않는다
#   python3 tests/d62.py          찍은 그림은 tests/shots62/
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots62'); os.makedirs(B.SHOTS, exist_ok=True)
SETUP = re.search(r'const SETUP = `\n(.*?)\n`;', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v44.js'), encoding='utf-8').read(), re.S).group(1)
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + m)
    if not c: fails.append(m)
def close_all(pg): pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); endqHide(); }'); pg.wait_for_timeout(150)
END = '''() => { closeDialog(); clearSel(); UI.endSeen = {}; UI.speed = 4; doEndTurn(); if ($('endq').classList.contains('on')) doEndTurn(); return !!UI.play || UI.busy; }'''
ST = '''() => { var e = document.querySelector('#hist .hs-in'), H = $('hist'), over = []; if (e) [].forEach.call(e.querySelectorAll('h2, p, button, small, q, li'), function (q) { if (q.scrollWidth > q.clientWidth + 1 && q.clientWidth) over.push(q.textContent.slice(0, 20)); });
  return { on: H.classList.contains('on') && !H.hidden, t: e ? e.innerText.replace(/\\n+/g, ' | ') : '', sh: H.scrollHeight, ch: H.clientHeight, over: over, ks: [].map.call(H.querySelectorAll('[data-k]'), function (b) { return b.getAttribute('data-k'); }), pic: !!H.querySelector('.hs-pic i'), ok: !!H.querySelector('[data-ok]') }; }'''
def waith(pg, sel='.hs-in', ms=120000):
    for i in range(int(ms / 400)):
        if pg.evaluate("(s) => !!HISTV && $('hist').classList.contains('on') && !!document.querySelector('#hist ' + s)", sel): break
        pg.evaluate("(s) => { if (FALLEN) hideFallen(); else if (HISTV && HISTV.r && s === '.hs-opts') hideHist(); else if (UI.play && UI.play.wake) UI.play.wake(); else if (!UI.play && MODAL) closeDialog(); }", sel); pg.wait_for_timeout(400)      # 지난 열흘의 보고가 떠 있으면 닫는다(닫아야 묻는다)
    pg.wait_for_timeout(700); return pg.evaluate(ST)
def waitidle(pg):
    for i in range(300):
        if pg.evaluate('() => !UI.play && !UI.busy && !FALLEN && (!HISTV || !HISTV.r)'): break
        pg.evaluate("() => { if (FALLEN) hideFallen(); else if (HISTV && HISTV.r) hideHist(); else if (UI.play && UI.play.wake) UI.play.wake(); }"); pg.wait_for_timeout(400)
    pg.wait_for_timeout(400)
def pick(pg, k): pg.locator('#hist [data-k="%s"]' % k).tap(); pg.wait_for_timeout(900); return pg.evaluate(ST)
def fresh(pg, js):
    pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); endqHide(); if (HISTV) hideHist(true); HIST_K.on = 1; HIST_K.p = 100; COAL_K.p = 0; ROUND_K.on = 1; }'); pg.evaluate(js); pg.wait_for_timeout(500)
def steps(pg):
    B.start(pg, 0); close_all(pg); pg.add_script_tag(content=SETUP); ok(pg.evaluate('GAME_VERSION') == B.VER, '판 번호 %s' % pg.evaluate('GAME_VERSION'))
    print('1. 삼고초려 — 세 번')
    fresh(pg, "() => { SET.sangu(); G.player = L('유비'); G.xun = 2; G.turn = 30; refreshHud(); requestDraw(); }"); pg.evaluate(END); a = waith(pg, '.hs-opts'); B.shot(pg, '1_ask', 200); print('     ', a['t'][:150])
    ok('삼고초려' in a['t'] and a['ks'] == ['go', 'send', 'no'] and a['pic'], '내 차례 첫머리에 저절로 묻는다: 그림 · 사연 · 고를 것 셋'); ok(a['sh'] <= a['ch'] + 2 and not a['over'], '한 화면에 다 들어온다(%d / %d) %s' % (a['sh'], a['ch'], a['over']))
    r = pick(pg, 'go'); B.shot(pg, '2_res', 200); ok(r['ok'] and '아이' in r['t'], '고르면 뒷이야기: %s' % r['t'][:70]); pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(700); ok(not pg.evaluate('() => !!HISTV'), '확인하면 닫힌다')
    for n in (1, 2):
        pg.evaluate('() => { G.xun = 2; G.turn += 2; }'); pg.evaluate(END); a = waith(pg, '.hs-opts'); B.shot(pg, '3_%d' % n, 100); r = pick(pg, 'again' if n == 1 else 'wait'); pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(600)
    z = pg.evaluate("() => { var o = hO('제갈량'); return [o.f === G.player, o.loy, facAdv(G.player) ? facAdv(G.player).n : '', hDone('sangu')]; }"); ok(z[0] and z[1] == 100 and z[2] == '제갈량' and z[3], '세 번째에 공명이 따라나서 군사가 된다 %s' % z); waitidle(pg); close_all(pg)
    print('2. 나중에 정하기')
    fresh(pg, "() => { SET.chibi(); G.player = L('손권'); G.xun = 2; refreshHud(); requestDraw(); }"); pg.evaluate(END); a = waith(pg, '.hs-opts'); B.shot(pg, '4_chibi', 100); pg.locator('#hist [data-later]').tap(); pg.wait_for_timeout(700); close_all(pg)
    t = pg.evaluate("() => { showHome(); var q = todoList().filter(function (x) { return x.ic === '史'; })[0]; return [q ? q.t : null, endRisks().some(function (x) { return x.k === 'hist'; })]; }"); ok(t[0] and '적벽' in t[0] and t[1], '할 일과 턴 종료의 요약에 남는다: %s' % t[0])
    pg.evaluate("() => goTodo(['hist'])"); pg.wait_for_timeout(600); ok(pg.evaluate(ST)['on'], '할 일에서 다시 연다'); pg.evaluate('hideHist(true)'); pg.wait_for_timeout(500)
    pg.evaluate('() => { HIST_K.p = 0; G.xun = 0; histLapse(); }'); ok(pg.evaluate("() => !histAsk() && G.hist.done.chibi.k === 'wait'"), '넘긴 턴에는 맨 아래 것으로 정해진다'); waitidle(pg); close_all(pg)
    print('3. 남이 정한 일')
    fresh(pg, "() => { SET.wuchao(); G.player = L('유비'); G.xun = 2; refreshHud(); requestDraw(); }"); pg.evaluate(END); a = waith(pg, '[data-ok]'); B.shot(pg, '5_other', 100); print('     ', a['t'][:120]); ok('오소의 불' in a['t'] and '결정' in a['t'], '재생에서 장면으로 나온다'); pg.wait_for_timeout(2500); ok(pg.evaluate(ST)['on'], '누를 때까지 멈춰 있다'); pg.locator('#hist [data-ok]').tap(); waitidle(pg); close_all(pg)
    print('4. 건너뛴 턴')
    fresh(pg, "() => { SET.yiling(); doit('yiling', 'war'); G.turn += 6; G.player = L('유비'); G.xun = 2; histOf().ask = null; refreshHud(); requestDraw(); }"); pg.evaluate("() => { var w = histDef('huoshao').who; }")
    pg.evaluate(END); pg.wait_for_timeout(250); pg.evaluate("() => { var b = $('plSkip'); if (b) b.click(); }"); a = waith(pg, '.hs-in'); ok('칠백 리의 불' in a['t'], '건너뛰어도 묻는다: %s' % a['t'][:40]); r = pick(pg, a['ks'][0]); B.shot(pg, '6_huo', 100); pg.locator('#hist [data-ok]').tap(); waitidle(pg); close_all(pg)
    print('5. 역사 끔')
    fresh(pg, "() => { SET.wuchao(); G.histOff = 1; histMonth(); }"); ok(pg.evaluate('() => !G.hist || !Object.keys(G.hist.done).length'), '끄면 일어나지 않는다')
    pg.evaluate('() => { newGame(0, 42); saveGame(); }'); pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(500); B.tapsel(pg, '#tNew'); n = pg.evaluate("() => { var b = document.querySelector('#modal [data-a=hist]'); return b ? b.innerText : ''; }"); ok('역사 켬' in n, '새 판의 창: %s' % n.replace('\n', ' ')); pg.locator('#modal [data-a=hist]').tap(); pg.wait_for_timeout(300); ok('역사 끔' in pg.evaluate("() => document.querySelector('#modal [data-a=hist]').innerText"), '누르면 꺼진다'); pg.locator('#modal [data-a=hist]').tap(); pg.wait_for_timeout(200); close_all(pg)
    print('6 · 7. 스물다섯 사건의 창')
    B.tapsel(pg, '#tCont'); pg.wait_for_timeout(900); close_all(pg); pg.add_script_tag(content=SETUP); pg.evaluate('() => { HIST_K.on = 0; }'); bad = []; tall = []
    for w, h in ((412, 915), (360, 640)):
        pg.set_viewport_size({'width': w, 'height': h})
        for i in pg.evaluate("() => HIST.map(function (E) { return E.id; })"):
            pg.evaluate("(i) => { SET[i](); var E = histDef(i), x = E.who(); G.player = x.f; x = E.who(); if (HISTV) HISTV = null; showHist({ E: E, x: x }, null, null); }", i); pg.wait_for_timeout(330); a = pg.evaluate(ST)
            if a['over']: bad.append((i, w, a['over']))
            if a['sh'] > a['ch'] + 2: tall.append((i, w, a['sh'] - a['ch']))
            if w == 360 and i in ('jieting', 'wuchao', 'xishu') or w == 412 and i in ('xuzhou', 'fancheng', 'jieting'): B.shot(pg, '9_%s_%d' % (i, w), 0)
        pg.evaluate('hideHist(true)'); pg.wait_for_timeout(450)
    ok(not bad, '글이 칸을 넘치지 않는다 %s' % bad); ok(not [t for t in tall if t[1] == 412], '412 폭: 모두 한 화면에 들어온다 %s' % [t for t in tall if t[1] == 412]); print('      360 × 640 에서 밀어 올려 읽는 것:', [t for t in tall if t[1] == 360])
    pg.evaluate("() => { var d = HIST_ART.f; HIST_ART.f = {}; SET.wuchao(); var E = histDef('wuchao'); showHist({ E: E, x: E.who() }, null, null); HIST_ART.f = d; }"); pg.wait_for_timeout(500); a = pg.evaluate(ST); ok(a['on'] and len(a['ks']) == 2 and not a['pic'], '그림이 없어도 읽고 고를 수 있다'); pg.evaluate('hideHist(true)')
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'bgm/' not in e and '404' not in e and 'no longer repeat' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails)
sys.exit(1 if fails or errs else 0)
