# v0.43 — 화면으로 확인: 강한 경쟁자와 연합(99)
#   1 턴이 넘어가며 나를 겨눈 연합이 선다 — 맹주의 초상과 盟, 누를 때까지 · 넘친 글이 없다   2 할 일의 줄 → 외교 창의 연합 · 세력의 뜻 · 정전의 셈
#   3 정전을 맺으면 빠지고, 둘이 남지 않으면 흩어지는 장면   4 큰 AI 를 겨눈 연합: 나에게 온 격문에 답한다   5 건너뛴 턴에도 나와 얽힌 연합은 보여 준다   6 좁은 화면 · 옛 판
#   python3 tests/d61.py          찍은 그림은 tests/shots61/
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots61'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + m)
    if not c: fails.append(m)
def close_all(pg): pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); endqHide(); }'); pg.wait_for_timeout(150)
def dtap(pg, sel, nth=0):
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000); pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(300)
PREP = '''() => { window.X = {}; var me = G.player; if (G.peace) G.peace.until = 0; G.turn = 60; G.xun = 2; COAL_K.p = 100; ROUND_K.on = 1;
  function lordAt(x) { return G.officers.some(function (o) { return o.st === 'active' && o.loc === x.id && isLord(o); }); }
  X.grow = function (f, n) { for (var g = 0; facCities(f).length < n && g < 200; g++) { var mine = facBases(f), nb = G.bases.filter(function (x) { return x.kind === 'city' && x.owner !== f && x.owner !== me && !lordAt(x); }).map(function (x) { return { x: x, d: Math.min.apply(null, mine.map(function (b) { return hdist(b.c, b.r, x.c, x.r); })) }; }).sort(function (a, b) { return a.d - b.d; })[0]; if (!nb) break; nb = nb.x;
    G.officers.forEach(function (o) { if (o.loc === nb.id && o.st === 'active' && o.f === nb.owner && nb.owner >= 0) { var h = facBases(nb.owner).filter(function (q) { return q.id !== nb.id; })[0]; if (h) o.loc = h.id; } }); nb.owner = f; nb.troops = 9000; nb.food = 90000; reindex(); } return facCities(f).length; };
  return { ver: GAME_VERSION }; }'''
END = '''() => { closeDialog(); clearSel(); UI.endSeen = {}; doEndTurn(); if ($('endq').classList.contains('on')) doEndTurn(); return !!UI.play || UI.busy; }'''
BOX = '''() => { var e = document.querySelector('#fallen .fl-in'), r = e ? e.getBoundingClientRect() : null, over = []; if (e) [].forEach.call(e.querySelectorAll('h2, p, button'), function (q) { if (q.scrollWidth > q.clientWidth + 1) over.push(q.textContent.slice(0, 20)); });
  return { on: $('fallen').classList.contains('on'), t: e ? e.innerText.replace(/\\n+/g, ' | ') : '', top: r ? Math.round(r.top) : 0, bot: r ? Math.round(r.bottom) : 0, H: innerHeight, over: over, pic: e && e.querySelector('.fl-pic i') ? e.querySelector('.fl-pic i').style.backgroundImage.length : 0 }; }'''
def waitscene(pg, ms=90000): pg.wait_for_function("() => $('fallen').classList.contains('on') && !!document.querySelector('#fallen .coal')", timeout=ms); pg.wait_for_timeout(700)
def waitidle(pg):                                                            # 남은 장면은 눌러 넘긴다(작위의 소식처럼 누를 때까지 멈추는 것이 있다)
    for i in range(240):
        if pg.evaluate('() => !UI.play && !UI.busy && !FALLEN'): break
        pg.evaluate("() => { if (FALLEN) hideFallen(); else if (UI.play && UI.play.wake) UI.play.wake(); }"); pg.wait_for_timeout(500)
    pg.wait_for_timeout(500)
def steps(pg):
    B.start(pg, 0); close_all(pg); P = pg.evaluate(PREP); ok(P['ver'] == B.VER, '판 번호 %s' % P['ver'])
    print('1. 나를 겨눈 연합이 선다')
    n = pg.evaluate('() => { X.n = X.grow(G.player, 12); requestDraw(); UI.speed = 4; return X.n; }'); pg.evaluate(END); waitscene(pg); a = pg.evaluate(BOX); B.shot(pg, '1_coal', 200)
    print('     ', n, a['t']); C = pg.evaluate('() => ({ mem: G.coal.mem.length, lead: off(G.factions[G.coal.lead].lord).n, vs: G.coal.vs === G.player })')
    ok(C['vs'] and '연합' in a['t'] and C['lead'] in a['t'] and '盟' in a['t'] and a['pic'] > 10 and '우리를' in a['t'], '맹주 %s의 초상과 盟, 우리를 먼저 노린다는 말(%d세력)' % (C['lead'], C['mem']))
    ok(a['top'] >= 0 and a['bot'] <= a['H'] and not a['over'], '화면 안에 다 들어온다 %s' % [a['top'], a['bot'], a['H'], a['over']])
    pg.wait_for_timeout(3000); ok(pg.evaluate(BOX)['on'], '누를 때까지 멈춰 있다'); pg.locator('#fallen button').tap(); waitidle(pg); close_all(pg)
    print('2. 할 일 · 외교 창')
    t = pg.evaluate("() => { showHome(); var L = todoList().filter(function (x) { return x.ic === '盟' && /연합/.test(x.t); }); return L.length ? [L[0].t, L[0].s, L[0].go[0]] : null; }"); print('     ', t); ok(t and t[2] == 'dipall', '할 일에 연합의 줄이 있다')
    pg.evaluate("() => goTodo(todoList().filter(function (x) { return x.go && x.go[0] === 'dipall'; })[0].go)"); pg.wait_for_timeout(500); B.shot(pg, '2_dip', 300)
    d = pg.evaluate("() => { var e = document.querySelector('#modal .dlg'); return { t: e.innerText.replace(/\\n+/g, ' | '), box: !!e.querySelector('.coaln.bad'), lead: e.innerText.indexOf('맹주') >= 0, w: e.querySelector('.dlg-b').scrollWidth <= e.querySelector('.dlg-b').clientWidth + 1, sw: [e.querySelector('.dlg-b').scrollWidth, e.querySelector('.dlg-b').clientWidth] }; }"); print('     ', d['box'], d['lead'], d['sw'])
    ok(d['box'] and d['lead'] and '우리를 겨눈 연합' in d['t'] and d['w'], '외교 창: 연합의 세력들과 맹주 · 세력 줄에 "우리를 겨눈 연합"')
    f = pg.evaluate('() => { var m = coalMems()[1]; flowDipFac(facCities(G.player)[0], m); return m; }'); pg.wait_for_timeout(400); B.shot(pg, '3_fac', 200)
    e = pg.evaluate("() => document.querySelector('#modal .dlg').innerText.replace(/\\n+/g, ' | ')"); ok(any(w in e for w in ('패업을 노린다', '기회를 본다', '지키려 한다')) and '의 뜻' in e, '세력 창에 군주의 뜻이 적힌다'); 
    q = pg.evaluate('(m) => { var o = facOfficers(G.player)[0]; return termsTxt(dipTerms(G.player, m, "truce", o)); }', f); ok('연합' in q and '20' in q, '정전의 셈에 연합 −20: %s' % q)
    close_all(pg)
    print('3. 떼어 내기 · 흩어짐')
    pg.evaluate("() => { var L = coalMems(); L.slice(1).forEach(function (m) { dipSign(G.player, m, 'truce'); }); X.left = coalMems().length; G.xun = 2; G.coal.from = G.turn; }"); pg.evaluate(END); waitscene(pg); g = pg.evaluate(BOX); B.shot(pg, '4_end', 200); print('     ', g['t'])
    ok('흩어졌습니다' in g['t'] and '散' in g['t'], '둘이 남지 않으면 흩어지는 장면'); pg.locator('#fallen button').tap(); waitidle(pg); close_all(pg)
    print('4. 나에게 온 격문')
    pg.evaluate('newGame(0, 42); saveGame();'); pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(600); B.tapsel(pg, '#tCont'); pg.wait_for_timeout(1000); close_all(pg); pg.evaluate(PREP)
    big = pg.evaluate("() => { var N = dipNbrs()[G.player], b = Object.keys(N).map(Number).sort(function (x, y) { return dipPower(y) - dipPower(x); })[0]; X.big = b; X.n = X.grow(b, 17); UI.speed = 4; return [facName(b), X.n]; }"); pg.evaluate(END); waitscene(pg); h = pg.evaluate(BOX); B.shot(pg, '5_other', 200); print('     ', big, h['t'])
    ok(big[0] in h['t'] and '우리를' not in h['t'], '남을 겨눈 연합도 장면으로 알린다'); pg.evaluate('() => { if (FALLEN) hideFallen(); }'); waitidle(pg); pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); }')
    k = pg.evaluate("() => { var o = dipOffers().filter(function (x) { return x.kind === 'coal'; })[0]; if (!o) return null; showHome(); var L = todoList().filter(function (x) { return x.go && x.go[0] === 'dip'; }); goTodo(L[0].go); return L[0].t; }"); pg.wait_for_timeout(500); print('     ', k); B.shot(pg, '6_offer', 300)
    ok(k and '연합' in k, '할 일에 격문이 온다'); dtap(pg, '#modal [data-a=yes]'); pg.wait_for_timeout(500)
    ok(pg.evaluate('() => G.coal.mem.indexOf(G.player) >= 0 && G.coal.mem.every(function (m) { return m === G.player || pactOn(m, G.player); })'), '들면 기한까지 서로 치지 않는다')
    close_all(pg); pg.evaluate('() => flowDip(facCities(G.player)[0])'); pg.wait_for_timeout(400); B.shot(pg, '7_in', 200); ok('우리도 들어 있습니다' in pg.evaluate("() => document.querySelector('#modal .dlg').innerText"), '외교 창에 우리도 들어 있다고 적힌다'); close_all(pg)
    print('5. 건너뛴 턴')
    pg.evaluate("() => { G.coal = null; G.coalCd = 0; G.dip.pact = {}; X.grow(G.player, 14); G.bases.forEach(function (b) { if (b.owner === X.big && facCities(X.big).length > 6 && !G.officers.some(function (o) { return isLord(o) && o.loc === b.id; })) b.owner = -1; }); reindex(); G.xun = 2; }")
    pg.evaluate(END); pg.wait_for_timeout(300); pg.evaluate("() => { var b = document.querySelector('#plSkip'); if (b) b.click(); else if (UI.play) UI.play.skip = true; }"); waitscene(pg); m = pg.evaluate(BOX); ok('연합' in m['t'], '건너뛰어도 나를 겨눈 연합은 열흘이 끝난 뒤에 보여 준다: %s' % m['t'][:40]); pg.locator('#fallen button').tap(); pg.wait_for_timeout(600); close_all(pg)
    print('5-2. 날짜가 넘어가며 생긴 일(재생하는 턴)')
    pg.evaluate("() => { COAL_K.p = 0; G.coal = null; G.dip.pact = {}; var o = facOfficers(G.player).filter(function (x) { return !isLord(x) && x.unit === null; })[0]; X.die = o.n; o.dy = G.year - 1; o.by = G.year - 60; G.life = 1; G.xun = 2; }")
    dn = pg.evaluate("() => { var o = G.officers.filter(function (x) { return x.n === X.die; })[0]; return [X.die, lifeDue(o) ? 1 : 0]; }"); pg.evaluate(END)
    try: pg.wait_for_function("() => $('fallen').classList.contains('on') && !!document.querySelector('#fallen .died')", timeout=60000); pg.wait_for_timeout(500); z = pg.evaluate("() => $('fallen').innerText.replace(/\\n+/g, ' | ')")
    except Exception: z = ''
    ok(dn[1] == 1 and dn[0] in z, '병으로 떠난 내 무장의 장면이 재생하는 턴에도 나온다(0.42 까지는 건너뛴 턴에만): %s' % z[:50]); pg.evaluate('() => { if (FALLEN) hideFallen(); }'); waitidle(pg); close_all(pg)
    print('6. 좁은 화면')
    pg.set_viewport_size({'width': 360, 'height': 640}); pg.evaluate("() => showCoal({ t: 'coal', on: 1, vs: G.player, lead: X.big, mem: G.factions.filter(function (F) { return F.alive && F.id !== G.player; }).map(function (F) { return F.id; }).slice(0, 6).concat([X.big]).filter(function (v, i, A) { return A.indexOf(v) === i; }), turns: 24 }, null, 0)"); waitscene(pg); s = pg.evaluate(BOX); B.shot(pg, '8_small', 200); ok(s['top'] >= 0 and s['bot'] <= 640 and not s['over'], '360 × 640 에도 단추까지 들어온다 %s' % [s['top'], s['bot'], s['over']]); pg.evaluate('hideFallen()'); pg.wait_for_timeout(400)
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'bgm/' not in e and '404' not in e and 'no longer repeat' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails)
sys.exit(1 if fails or errs else 0)
