# v0.56 — 일본어 판(12-26 20:03 "일본어 버전으로 만들어볼까? 처음에 언어를 선택가능하게해서")
#   1 처음 여는 사람에게 묻는다 · 하던 사람에게는 묻지 않는다 · 첫 화면에서 바꾼다   2 창을 모두 열어 한글이 남았는지 · 넘치는 글이 없는지   3 지도의 글씨   4 열흘 재생과 기록
#   python3 tests/d75.py          찍은 그림은 tests/shots75/        ONE=1 이면 2 의 창마다 그림도 찍는다
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots75'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []; NOW = ['']; W = int(os.environ.get('W', '360'))
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
LEFT = '''() => { var out = [], w = document.createTreeWalker(document.body, 4, null, false), n, H = /[가-힣]/;
  while ((n = w.nextNode())) { var p = n.parentElement; if (!p || /^(SCRIPT|STYLE|TEXTAREA)$/.test(p.nodeName) || p.closest('[data-nolang]')) continue; if (H.test(n.nodeValue)) out.push(n.nodeValue.trim().slice(0, 70)); }
  [].forEach.call(document.querySelectorAll('[aria-label],[title],[placeholder]'), function (e) { if (e.closest('[data-nolang]')) return; ['aria-label', 'title', 'placeholder'].forEach(function (a) { var v = e.getAttribute(a); if (v && H.test(v)) out.push(a + '=' + v.slice(0, 50)); }); });
  return out.filter(function (x, i) { return out.indexOf(x) === i; }).slice(0, 12); }'''
OVER = '''() => { var out = []; ['#modal .dlg', '#sheet', '#hud', '#bar', '#fallen', '#hist', '#play'].forEach(function (sel) { var R = document.querySelector(sel); if (!R || !R.getClientRects().length) return;
  [].forEach.call(R.querySelectorAll('b, small, span, button, p, h2, h3, i, em'), function (q) { if (!q.clientWidth || q.scrollWidth <= q.clientWidth + 2) return; var s = getComputedStyle(q); if (s.overflowX === 'visible' || (s.overflowX === 'hidden' && s.textOverflow !== 'ellipsis')) { if (q.closest('svg')) return; out.push(sel + ' ' + q.nodeName + '.' + String(q.className).slice(0, 16) + ':' + q.textContent.slice(0, 26) + ' ' + q.scrollWidth + '>' + q.clientWidth); } });
  var b = R.querySelector('.dlg-b'); if (b && b.scrollWidth > b.clientWidth + 1) out.push(sel + ' 창 가로 넘침'); });
  if (document.documentElement.scrollWidth > innerWidth + 1) out.push('화면 가로 넘침'); return out.slice(0, 5); }'''
SCREENS = [   # [이름, 여는 코드(b = 내 성, o = 내 무장, L = 군주, T = 이웃 세력)]
  ('officer', "showOfficer(o)"), ('lord', "showOfficer(L)"), ('wife', "showOfficer(G.officers.filter(function (x) { return x.f === G.player && spouseOf(x); })[0] || L)"),
  ('items', "flowItems()"), ('itemGive', "giveAll(); flowItemGive(o)"), ('heir', "showHeir()"), ('advisor', "showAdvisor()"), ('peace', "showPeaceInfo()"), ('tie', "flowTie(L)"),
  ('draft', "flowDraft(b)"), ('patrol', "flowPatrol(b)"), ('train', "flowTrain(b)"), ('order', "showOrderInfo(b)"), ('produce', "flowProduce(b)"), ('trade', "flowTrade(b)"), ('search', "flowSearch(b)"),
  ('dip', "flowDip(b)"), ('dipfac', "flowDipFac(b, T)"), ('aim', "flowAim(b, T)"), ('dipoffer', "G.pend = G.pend || []; flowDipOffer(T, 'truce')"), ('recruit', "flowRecruit(b)"), ('reward', "flowReward(b)"), ('summon', "flowSummon(b)"), ('ranks', "flowRanks()"), ('move', "flowMove(b)"),
  ('wx', "WX_K.on = true; showWx()"), ('grand', "flowGrand(b)"), ('tech', "flowTech(b)"), ('develop', "flowDevelop(b, b.plots.findIndex(function (p) { return !p.fac; }))"), ('facility', "flowFacility(b, b.plots.findIndex(function (p) { return p.fac; }))"),
  ('deploy', "flowDeploy(b)"), ('transport', "flowTransport(b)"), ('listCity', "showLists('city')"), ('listUnit', "showLists('unit')"), ('listOff', "showLists('off')"), ('listFac', "showLists('fac')"), ('log', "showLog(G.log, '기록')"),
  ('help', "showHelp()"), ('share', "showShare()"), ('install', "showInstallHelp()"), ('savesend', "showSaveSend()"), ('menu', "showMenu()"), ('diag', "showDiag()"), ('saves', "showSaves()"), ('intro', "showIntro()"), ('corpsNew', "showCorpsNew()"), ('chron', "showChron()"), ('savefail', "showSaveFail()"),
  ('tribe0', "flowTribe(TRIBES[0].id, b)"), ('tribe3', "flowTribe(TRIBES[3].id, b)"), ('guideEnd', "guideEnd()"), ('over', "G.over = 'win'; showOverDialog(true)"), ('lose', "G.over = 'lose'; showOverDialog(false)")]
def crawl(pg, ja):
    pg.set_viewport_size({'width': W, 'height': 780}); bad = {}; ov = {}
    def look(nm, shot=False):
        NOW[0] = nm
        l = pg.evaluate(LEFT) if ja else []; o = pg.evaluate(OVER)
        if l: bad[nm] = l
        if o: ov[nm] = o
        if ja and (shot or os.environ.get('ONE')): B.shot(pg, '2_' + nm, 60)
    B.tapsel(pg, '#tCust'); pg.wait_for_timeout(500); look('custom'); pg.evaluate("closeDialog()"); pg.evaluate("flowCustom()"); pg.wait_for_timeout(300); pg.locator('#modal [data-a=add]').tap(); pg.wait_for_timeout(500); look('customEdit', True); pg.evaluate("() => { for (var i = 0; i < 5 && MODAL; i++) closeDialog(); }")
    B.tapsel(pg, '#tNew'); pg.wait_for_timeout(700)
    for y in ('184', '200', '219', '234'): pg.evaluate("(y) => { var e = document.querySelector('#modal [data-a=scen][data-v=\"' + y + '\"]'); if (e) e.click(); }", y); pg.wait_for_timeout(300); look('era' + y, y == '200')
    pg.evaluate("() => { for (var i = 0; i < 5 && MODAL; i++) closeDialog(); }")
    pg.evaluate("""() => { scenarioUse('200'); newGame(0, 7, '200'); UI.sound = false; startGame(true); }"""); pg.wait_for_timeout(900); pg.evaluate("() => { for (var i = 0; i < 5 && MODAL; i++) closeDialog(); }")
    look('home', True); ja and B.shot(pg, '3_map', 300)
    pg.evaluate("() => { G.aiOnly = true; for (var i = 0; i < 14; i++) { endTurn(); EVQ.length = 0; } G.aiOnly = false; if (G.events) G.events.length = 0; refreshHud(); showHome(); }"); pg.wait_for_timeout(400); look('home2', True)
    pg.evaluate("""() => { window.giveAll = function () { ITEMS.slice(0, 9).forEach(function (it) { itemsAll()[it.id] = { o: -1, f: G.player, b: -1 }; }); }; window.XB = G.bases.filter(function (x) { return x.owner === G.player && x.kind === 'city'; })[0]; XB.gold = 9000; XB.food = 90000; XB.troops = Math.max(XB.troops, 12000); window.XL = off(G.factions[G.player].lord); window.XO = baseOfficers(XB).filter(function (x) { return x !== XL; })[0] || XL; window.XT = G.factions.findIndex(function (f, i) { return i !== G.player && f.alive; }); G.factions[G.player].ap = 200; baseOfficers(XB).forEach(function (x) { x.acted = false; }); }""")
    for tab in ('home', 'mil', 'men', 'fac', 'dip', 'corps'):
        pg.evaluate("(t) => { selectBase(XB, true, t); }", tab); pg.wait_for_timeout(260); look('tab_' + tab, tab in ('home', 'men'))
    pg.evaluate("() => { var e = G.bases.filter(function (x) { return x.owner >= 0 && x.owner !== G.player; })[0]; selectBase(e); }"); pg.wait_for_timeout(260); look('enemyBase')
    pg.evaluate("() => { var u = G.units.filter(function (x) { return x.f !== G.player; })[0]; if (u) selectUnit(u.id); }"); pg.wait_for_timeout(260); look('enemyUnit')
    err = {}
    for nm, code in SCREENS:
        r = pg.evaluate("(c) => { try { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); (new Function('b', 'o', 'L', 'T', c))(XB, XO, XL, XT); return ''; } catch (e) { return String(e && e.stack || e).slice(0, 200); } }", code); pg.wait_for_timeout(230)
        if r: err[nm] = r
        elif not pg.evaluate("!!MODAL"): err[nm] = '창이 뜨지 않았다'
        look(nm, nm in ('officer', 'dipfac', 'help', 'menu', 'tech', 'deploy', 'listOff', 'develop'))
        if nm in ('over', 'lose'): pg.evaluate("() => { G.over = null; closeDialog(); }")
    pg.evaluate("() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); }")
    return bad, ov, err
def steps(pg):
    pg.on('pageerror', lambda e: print('   !!', NOW[0], str(e.stack)[:600]))
    print('1. 언어 고르기'); ok(pg.evaluate("LANG") == 'ko' and pg.evaluate("document.getElementById('lang').hidden"), '시험 틀에서는 묻지 않는다(한국어)')
    pg.evaluate("localStorage.clear()"); pg.add_init_script("window.LANG_ASK = 1; window.LDOFF = function () { var e = document.getElementById('ld'); return !e || e.classList.contains('off'); };"); pg.reload(); pg.wait_for_function("!document.getElementById('lang').hidden", timeout=20000)
    B.shot(pg, '1_ask', 200); pg.wait_for_function('window.R3 && R3.ready && LDOFF()', timeout=90000); B.shot(pg, '1_ask2', 300)
    q = pg.evaluate("() => [].map.call(document.querySelectorAll('#lang button'), function (b) { var r = b.getBoundingClientRect(); return [b.textContent.replace(/\\s+/g, ' ').trim(), Math.round(r.width), Math.round(r.height), document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2).closest('button') === b]; })")
    ok(len(q) == 2 and all(x[3] and x[2] >= 60 for x in q), '처음 열면 두 말을 고르는 창이 맨 위에 있다 %s' % q)
    pg.touchscreen.tap(180, 60); pg.wait_for_timeout(200); ok(not pg.evaluate("document.getElementById('lang').hidden"), '바깥을 눌러도 닫히지 않는다(처음에는 꼭 고른다)')
    pg.locator('#lang [data-l=ja]').tap(); pg.wait_for_function("window.LANG === 'ja' && window.R3 && R3.ready && LDOFF()", timeout=90000); pg.wait_for_timeout(500)
    ok(pg.evaluate("document.getElementById('lang').hidden") and pg.evaluate("localStorage.getItem('chunhado_lang')") == 'ja', '日本語 를 고르면 일본어로 다시 열리고 더 묻지 않는다'); left = pg.evaluate(LEFT); ok(not left, '첫 화면에 한글이 없다 %s' % left); ok(pg.evaluate('document.title') == '三国志 天下図' and pg.evaluate('document.documentElement.lang') == 'ja', pg.evaluate('document.title'))
    B.shot(pg, '1_title', 200); ok(pg.evaluate("document.getElementById('tLang').textContent") == '한국어', '첫 화면의 단추: 한국어')
    B.tapsel(pg, '#tLang'); ok(not pg.evaluate("document.getElementById('lang').hidden"), '단추를 누르면 고르는 창'); pg.touchscreen.tap(180, 60); pg.wait_for_timeout(250); ok(pg.evaluate("document.getElementById('lang').hidden"), '바깥을 누르면 닫힌다')
    B.tapsel(pg, '#tLang'); pg.locator('#lang [data-l=ko]').tap(); pg.wait_for_function("window.LANG === 'ko' && window.R3 && R3.ready && LDOFF()", timeout=90000); ok(pg.evaluate("document.querySelector('#tNew').textContent") == '새 게임', '한국어로 돌아온다')
    pg.evaluate("localStorage.removeItem('chunhado_lang'); localStorage.setItem('chunhado_opts', '{}')"); pg.reload(); pg.wait_for_function("window.R3 && R3.ready", timeout=90000); ok(pg.evaluate("LANG") == 'ko' and pg.evaluate("document.getElementById('lang').hidden"), '전에 하던 사람에게는 묻지 않는다(한국어 그대로)')
    pg.evaluate("localStorage.setItem('chunhado_lang', 'ko')"); pg.reload(); pg.wait_for_function("window.LANG === 'ko' && window.R3 && R3.ready && LDOFF()", timeout=90000)
    pg.evaluate("() => { LANG = 'ja'; document.documentElement.lang = 'ja'; langLive(); scenarioUse('200'); newGame(0, 7, '200'); startGame(true); for (var i = 0; i < 5 && MODAL; i++) closeDialog(); showHelp(); }"); pg.wait_for_timeout(700); l = [x for x in pg.evaluate(LEFT)]; ok(not l, '다시 열 수 없는 곳에서는 그 자리에서 바뀐다 %s' % l[:4]); pg.evaluate("() => { G = null; }")
    print('2. 모든 창(먼저 한국어로 — 견줄 바탕)'); pg.evaluate("localStorage.setItem('chunhado_lang', 'ko')"); pg.reload(); pg.wait_for_function("window.LANG === 'ko' && window.R3 && R3.ready && LDOFF()", timeout=90000); pg.wait_for_timeout(400); k = crawl(pg, False)
    pg.evaluate("localStorage.setItem('chunhado_lang', 'ja')"); pg.reload(); pg.wait_for_function("window.LANG === 'ja' && window.R3 && R3.ready && LDOFF()", timeout=90000); pg.wait_for_timeout(400); print('3. 일본어로'); bad, ov, err = crawl(pg, True)
    print('   한국어의 넘침', json.dumps(k[1], ensure_ascii=False)[:900]); base = lambda q: ' '.join(q.split(':')[0].split()[:2]); ov = {n: [q for q in v if base(q) not in [base(x) for x in k[1].get(n, [])]] for n, v in ov.items()}; ov = {n: v for n, v in ov.items() if v}
    print('   열지 못한 창', json.dumps(err, ensure_ascii=False)[:1500]); print('   남은 한글', json.dumps(bad, ensure_ascii=False, indent=0)[:6000]); print('   넘침', json.dumps(ov, ensure_ascii=False, indent=0)[:6000])
    ok(not bad, '한글이 남은 창이 없다(%d)' % len(bad)); ok(not ov, '넘치는 글이 없다(%d)' % len(ov)); ok(not err, '창을 모두 열었다(%d)' % len(err))
    print('  페이지 오류', [e for e in B.errors if e.startswith('pageerror') or (e.startswith('error') and 'Failed to load' not in e)][:4]); ok(not [e for e in B.errors if e.startswith('pageerror')], '페이지 오류 없음')
B.run(steps, w=360, h=780)
print('\n%s' % ('모두 통과' if not fails else '실패 %d: %s' % (len(fails), fails[:4]))); sys.exit(1 if fails else 0)
