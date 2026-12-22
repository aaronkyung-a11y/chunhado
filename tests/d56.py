# v0.39 — 화면으로 확인한다.          python3 tests/d56.py      찍은 그림은 tests/shots56/
#   56 관은병 그림 · 57 징병 한도의 값 · 58 병영의 수 · 59 임명의 한계(관직 창 · 알림) · 60 [태수] · [관직] 단추의 자리
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots56')
os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel
html = open(os.path.join(B.ROOT, '..', 'dist', os.environ.get('PAGE', 'offline.html')), encoding='utf-8').read() if os.path.exists(os.path.join(B.ROOT, '..', 'dist', os.environ.get('PAGE', 'offline.html'))) else ''
def dtap(pg, sel, nth=0):
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000)
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(280)
def close_all(pg):
    pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); }'); pg.wait_for_timeout(150)
def men(pg, key='A'):
    close_all(pg); pg.evaluate('(k) => { clearSel(); gotoBase(X[k], "men"); }', key); pg.wait_for_timeout(350)
    return pg.evaluate(CMDS)
# 낱말이 두 줄에 걸쳤는가
SCAN = '''(sel) => { var root = document.querySelector(sel), bad = []; if (!root) return ['(없음) ' + sel];
  function vis(el) { if (!el.getClientRects().length) return false; var cs = getComputedStyle(el); return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; }
  var tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n;
  while ((n = tw.nextNode())) {
    var el = n.parentElement; if (!el || !vis(el)) continue;
    var tx = n.nodeValue, re = /[^\\s()\\[\\]·—→~:,.“”]+/g, m;
    while ((m = re.exec(tx))) { if (m[0].length < 2) continue; var rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length); var rs = rg.getClientRects(); if (rs.length > 1 && Math.abs(rs[0].top - rs[rs.length - 1].top) > 4) bad.push(m[0]); }
  }
  return bad; }'''

PREP = '''() => {
  window.X = {}; var me = G.player, L = off(G.factions[me].lord); X.A = G.bases[L.loc]; var A = X.A;
  // 내 도시를 하나만 남긴다(태수) — 나머지는 가장 가까운 다른 세력에 넘긴다
  var foe = -1; G.factions.forEach(function (F, i) { if (i !== me && F.alive && foe < 0) foe = i; });
  facCities(me).forEach(function (b) { if (b.id !== A.id) { baseOfficers(b).forEach(function (o) { o.loc = A.id; }); b.owner = foe; delete b.gov; } });
  G.factions.forEach(function (F, i) { if (F.alive) F.tl = titleOf(i); }); G.court = 1;
  function fac(b, t, lv, at) { b.plots[at].fac = { t: t, lv: lv || 1, done: true, hp: FAC_HP }; return at; }
  A.plots.forEach(function (p) { p.fac = null; });
  X.bk = fac(A, 'barracks', 1, 0); X.mk = fac(A, 'market', 1, 1); X.empty = 2;
  A.gold = 40000; A.food = 900000; A.order = 90; A.troops = 8000; G.factions[me].ap = 900; if (G.peace) G.peace.until = 0; G.factions[me].rankAuto = 0;
  rankPool(me).forEach(function (o) { rankSet(o, 0); });
  X.os = baseOfficers(A).filter(function (o) { return !isLord(o); }); X.os.forEach(function (o, i) { o.acted = false; o.job = null; o.merit = [5200, 5000, 3300, 2100, 1700, 900, 300][i] || 0; });
  var a = X.os[0], b = X.os[1]; a.ldr = 92; a.war = 90; a.int = 55; a.pol = 50; b.ldr = 45; b.war = 40; b.int = 90; b.pol = 93;
  // 둘째 도시로 삼을 가장 가까운 남의 도시
  X.B2 = G.bases.filter(function (x) { return x.kind === 'city' && x.owner !== me; }).sort(function (x, y) { return hdist(x.c, x.r, A.c, A.r) - hdist(y.c, y.r, A.c, A.r); })[0]; X.B2own = X.B2.owner;
  X.take = function () { var b2 = X.B2; baseOfficers(b2).forEach(function (o) { var h = G.bases.filter(function (x) { return x.owner === o.f && x.id !== b2.id; })[0]; if (h) o.loc = h.id; }); b2.owner = me; delete b2.gov; reindex(); syncScene(); };
  X.give = function () { var b2 = X.B2; baseOfficers(b2).forEach(function (o) { o.loc = A.id; }); b2.owner = X.B2own; delete b2.gov; reindex(); syncScene(); };
  window._tt = []; var t0 = toast; toast = function (m) { _tt.push(String(m)); return t0.apply(this, arguments); };
  clearSel(); reindex(); syncScene(); jumpTo(A.c, A.r, 1.0); selectBase(A); requestDraw();
  return { cap: TROOP_CAP, more: TROOP_CAP_MORE, ver: GAME_VERSION, n: A.n, sz: A.sz, title: titleOf(me), court: courtOn(), rc: rankCap(me), cities: facCities(me).length, lord: L.n, year: G.year, os: X.os.length, b2: X.B2.n };
}'''
CMDS = '''() => { var cs = Array.prototype.map.call(document.querySelectorAll('#sheet .cmds .cmd'), function (e) { var r = e.getBoundingClientRect(); return [e.getAttribute('data-a'), e.querySelector('b').textContent, e.querySelector('small').textContent, e.classList.contains('off'), Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; });
  var g = document.querySelector('#sheet .note.govn'), sec = document.querySelector('#sheet .sec'), rows = document.querySelector('#sheet .rows');
  var sh = document.getElementById('sheet').getBoundingClientRect(), mh = document.querySelector('#sheet .morehint'), fade = mh && mh.classList.contains('on') ? 26 : 0, grid = document.querySelector('#sheet .cmds');
  return { clear: Math.round(sh.bottom - fade), fade: fade, cols: grid ? getComputedStyle(grid).gridTemplateColumns.split(' ').length : 0, cs: cs, govn: g ? g.textContent : '', govnBtn: g ? g.querySelectorAll('button').length : -1, small: document.querySelectorAll('#sheet .btn.auto').length, secBtn: document.querySelectorAll('#sheet .sec button').length, W: innerWidth, H: innerHeight,
    govTop: g ? Math.round(g.getBoundingClientRect().top) : -1, rowsTop: rows ? Math.round(rows.getBoundingClientRect().top) : -1 }; }'''
RK = '''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, tab: document.querySelector('#modal .tabs.rkt button.on').textContent, cap: (document.querySelector('#modal .note.rkc') || {}).textContent || '',
  rows: Array.prototype.map.call(document.querySelectorAll('#modal .row.rkr'), function (e) { return [+e.getAttribute('data-v'), e.querySelector('.nm').childNodes[0].textContent.trim(), e.querySelector('.rkh').textContent, e.querySelector('.rt').textContent, e.classList.contains('lock'), e.classList.contains('dim')]; }) })'''
def ranks(pg, tabv=None):
    close_all(pg); pg.evaluate('() => flowRanks()'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(320)
    if tabv: dtap(pg, '#modal .tabs.rkt button[data-v=%s]' % tabv); pg.wait_for_timeout(200)
    return pg.evaluate(RK)
NEWS = '''async (tick) => { window._pe = []; EVQ.length = 0; var n0 = G.log.length; clearSel(); hideSheet(); titleTick(); var e = EVQ.filter(function (q) { return q.t === 'news'; })[0];
  if (!e) return { none: true, log: G.log.slice(n0).map(function (l) { return l.t; }) };
  UI.play = { skip: false, rest: [], ans: [], cp: 0 }; $('app').classList.add('playing'); presentEvent(e, function () { _pe.push('news'); });
  await new Promise(function (r) { setTimeout(r, 1300); });
  return { text: $('plMsg').textContent, hold: $('play').classList.contains('hold'), ehold: e.hold || 0, warn: e.warn || 0, n: EVQ.filter(function (q) { return q.t === 'news'; }).length, pe: _pe.slice(), log: G.log.slice(n0).map(function (l) { return l.t; }) }; }'''
def news_done(pg, tap=True):
    if tap: pg.touchscreen.tap(200, 300)
    pg.wait_for_function('() => _pe.length > 0', timeout=8000); pg.wait_for_timeout(200)
    pg.evaluate('''() => { UI.play = null; $('app').classList.remove('playing'); EVQ.length = 0; var p = $('play'); if (p) p.classList.remove('hold'); requestDraw(); }'''); pg.wait_for_timeout(150)

def steps(pg):
    B.start(pg, 0)
    close_all(pg)
    P = pg.evaluate(PREP); print('    ', P)
    ok(P['ver'] == B.VER and P['cities'] == 1 and P['title'] == '태수' and P['court'] and P['rc'] == 4, '%s · 도시 하나(%s) — 작위 태수 · 조정이 있다(%d년)' % (P['ver'], P['n'], P['year']))

    print('57 · 58. 징병 한도 · 병영의 수')
    ok(P['cap'] == {'S': 50000, 'M': 70000, 'L': 100000} and P['more'] == 0.2, '값: 작은 성 50,000 · 중간 성 70,000 · 큰 성 100,000 · 병영 하나 더마다 +20%')
    c1 = pg.evaluate('''() => { var A = X.A; flowDevelop(A, X.empty); return { cap: draftCap(A), base: TROOP_CAP[A.sz], next: draftCapOf(A, 1, 2), up: draftCapOf(A, 2, 1) }; }'''); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(350)
    cards = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#modal .row[data-a=f]'), function (e) { var ds = e.querySelector('.ds'); return [e.getAttribute('data-v'), ds.textContent, ds.className.replace('ds', '').trim()]; })''')
    C = {c[0]: c for c in cards}; print('    ', c1, C.get('barracks'), C.get('market'))
    ok(c1['cap'] == c1['base'] and c1['next'] == round(c1['base'] * 1.2), '병영 하나: 한도 %s — 하나 더 지으면 %s' % (format(c1['cap'], ','), format(c1['next'], ',')))
    ok(C['barracks'][1] == '병력 한도 +{:,}'.format(c1['next'] - c1['cap']) and C['barracks'][2] == '', '빈 부지의 병영 카드: "%s"(전에는 "이미 있음")' % C['barracks'][1])
    ok(C['smithy'][1] != '' and all(len(c[1]) <= 13 for c in cards), '카드의 풀이는 한 줄(가장 긴 것 %d자)' % max(len(c[1]) for c in cards))
    B.shot(pg, '58_card', 150); close_all(pg)
    pg.evaluate('() => flowFacility(X.A, X.bk)'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(320)
    ft = pg.evaluate('() => document.querySelector("#modal .dlg").textContent')
    ok(('병력 한도 {:,} → {:,}'.format(c1['cap'], c1['up'])) in ft, '병영의 창: 레벨을 올리면 "병력 한도 {:,} → {:,}"'.format(c1['cap'], c1['up']))
    close_all(pg)
    two = pg.evaluate('''() => { var A = X.A; A.plots[X.empty].fac = { t: 'barracks', lv: 1, done: true, hp: FAC_HP }; var c2 = draftCap(A); flowFacility(A, X.bk); return c2; }'''); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(320)
    ft2 = pg.evaluate('() => document.querySelector("#modal .dlg").textContent'); up2 = pg.evaluate('() => draftCapOf(X.A, 2, 2)')
    ok(two == c1['next'] and ('병력 한도 {:,} → {:,}'.format(two, up2)) in ft2, '병영 둘: 한도 {:,} · 한 곳을 Lv2 로 올리면 {:,}(수까지 넣은 실제 값)'.format(two, up2))
    close_all(pg)
    full = pg.evaluate('''() => { var A = X.A; A.troops = draftCap(A); _tt.length = 0; flowDraft(A); return { tt: _tt.slice(), modal: !!MODAL }; }'''); pg.wait_for_timeout(300)
    ok(any('병영의 레벨을 올리거나 병영을 더 지으면 한도가 늡니다' in t for t in full['tt']), '한도에 찬 성에서 징병을 누르면 — "%s"' % (full['tt'][-1] if full['tt'] else ''))
    close_all(pg); pg.evaluate('() => { X.A.troops = 8000; X.A.plots[X.empty].fac = null; }')

    print('60. [인재] 탭 — 태수 · 관직 단추의 자리')
    M = men(pg); cs = M['cs']; names = [c[1] for c in cs]; D = {c[0]: c for c in cs}; print('    ', names, D.get('gov'), D.get('ranks'), M['govn'][:40])
    ok(names == ['탐색', '등용', '포상', '보물', '이동', '소환', '태수', '관직'], '명령 단추: %s' % ' · '.join(names))
    ok(M['cols'] == 4 and D['search'][5] == D['recruit'][5] == D['reward'][5] == D['items'][5] and D['move'][5] == D['summon'][5] == D['gov'][5] == D['ranks'][5] and D['gov'][5] > D['search'][5] and D['gov'][4] == D['reward'][4] and D['ranks'][4] == D['items'][4], '네 칸 두 줄: 탐색 · 등용 · 포상 · 보물 / 이동 · 소환 · 태수 · 관직(위의 단추들과 줄이 맞는다)')
    ok(all(c[7] <= M['clear'] + 1 for c in cs), '여덟 단추가 모두 거점 창의 아래 그림자(더 있음 표시 %dpx) 위에 있다 — 가장 아래 단추의 끝 %d ≤ %d' % (M['fade'], max(c[7] for c in cs), M['clear']))
    ok(M['small'] == 0 and M['govnBtn'] == 0 and M['secBtn'] == 0, '작은 단추([임명] · [관직])는 없어졌다 — 태수를 적은 줄 · 무장 제목 줄에 단추가 없다')
    ok(M['govn'].startswith('군주 ' + P['lord']) and M['govTop'] > D['gov'][7] and M['rowsTop'] > M['govTop'], '태수가 하는 일을 적은 줄은 단추 아래에, 무장 목록은 그 아래에 그대로("%s")' % M['govn'][:30])
    ok(D['gov'][2] == '군주가 다스림' and D['gov'][3], '군주가 머무는 성: [태수] 단추가 흐리다("%s")' % D['gov'][2])
    ok(D['ranks'][2] == '중랑장까지' and not D['ranks'][3], '[관직] 단추에 지금 임명할 수 있는 위("%s")' % D['ranks'][2])
    ok(all(c[6] <= M['W'] + 1 and c[7] <= M['H'] + 1 for c in cs), '단추 여덟이 모두 화면 안에 있다')
    B.shot(pg, '60_men_lord', 150)
    pg.evaluate('() => { _tt.length = 0; }'); tapsel(pg, '#sheet [data-a=gov]'); pg.wait_for_timeout(250)
    g0 = pg.evaluate('() => ({ tt: _tt.slice(), modal: !!MODAL })')
    ok(not g0['modal'] and any('군주가 머무는 성은 군주가 다스립니다' in t for t in g0['tt']), '흐린 [태수]를 누르면 까닭을 말한다 — "%s"' % (g0['tt'][-1] if g0['tt'] else ''))
    # 둘째 도시(군주가 없는 성): 무장 넷을 보낸다 — 작위는 아직 알리지 않은 채로 둔다
    pg.evaluate('''() => { X.take(); G.factions[G.player].tl = '자사'; X.os.slice(2, 6).forEach(function (o) { o.loc = X.B2.id; }); X.B = X.B2; reindex(); syncScene(); }''')
    M2 = men(pg, 'B'); D2 = {c[0]: c for c in M2['cs']}; print('    ', D2.get('gov'), M2['govn'][:40])
    gv = pg.evaluate('() => baseGov(X.B2).n')
    ok(D2['gov'][2] == gv + ' · 자동' and not D2['gov'][3] and ('태수 ' + gv + ' 자동') in M2['govn'], '군주가 없는 내 성: [태수] 단추에 지금의 태수("%s")' % D2['gov'][2])
    pg.wait_for_timeout(2500); B.shot(pg, '60_men_gov', 150)      # 앞의 알림 글이 사라진 뒤에 찍는다
    tapsel(pg, '#sheet [data-a=gov]'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(350)
    pk = pg.evaluate('''() => ({ title: document.querySelector('#modal h2').textContent, n: document.querySelectorAll('#modal .tr').length, names: Array.prototype.map.call(document.querySelectorAll('#modal .tr .c-n'), function (e) { return e.textContent; }) })''')
    ok('태수 임명' in pk['title'] and pk['n'] == 4, '[태수]를 누르면 임명 창이 열린다(무장 %d명)' % pk['n'])
    pick = [i for i, nm in enumerate(pk['names']) if nm != gv][0]
    dtap(pg, '#modal .tr', pick); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(400)
    M3 = pg.evaluate(CMDS); D3 = {c[0]: c for c in M3['cs']}
    ok(D3['gov'][2] == pk['names'][pick] + ' · 임명' and ('태수 ' + pk['names'][pick] + ' 임명') in M3['govn'], '임명하면 단추의 글이 바뀐다("%s")' % D3['gov'][2])
    pg.evaluate('''() => { X.os.slice(3, 6).forEach(function (o) { o.loc = X.A.id; }); reindex(); }''')
    M4 = men(pg, 'B'); D4 = {c[0]: c for c in M4['cs']}
    pg.evaluate('() => { _tt.length = 0; }'); tapsel(pg, '#sheet [data-a=gov]'); pg.wait_for_timeout(250)
    g1 = pg.evaluate('() => ({ tt: _tt.slice(), modal: !!MODAL })')
    ok(D4['gov'][3] and not g1['modal'] and any('태수를 맡길 다른 무장이 없습니다' in t for t in g1['tt']), '무장이 하나뿐인 성: [태수]가 흐리고, 누르면 — "%s"' % (g1['tt'][-1] if g1['tt'] else ''))
    for w in (360, 412):
        pg.set_viewport_size({'width': w, 'height': 780 if w == 360 else 915}); pg.wait_for_timeout(300)
        Mw = men(pg); bad = pg.evaluate(SCAN, '#sheet .cmds')
        end = max(c[7] for c in Mw['cs'])
        # 내정 탭(세 칸 두 줄 — 전부터 있던 것)의 단추 끝과 견준다: 인재 탭이 그보다 아래로 내려가지 않는다
        dom = pg.evaluate('''() => { clearSel(); gotoBase(X.A, 'home'); var cs = document.querySelectorAll('#sheet .cmds .cmd'), m = 0; for (var i = 0; i < cs.length; i++) m = Math.max(m, Math.round(cs[i].getBoundingClientRect().bottom)); return [cs.length, m]; }'''); pg.wait_for_timeout(150)
        ok(all(c[6] <= Mw['W'] + 1 for c in Mw['cs']) and end <= dom[1] and not bad, '폭 %d: 인재 탭의 단추 %d개의 끝(%d)이 내정 탭 단추의 끝(%d)보다 아래로 내려가지 않고, 글이 끊기지 않는다 %s' % (w, len(Mw['cs']), end, dom[1], bad[:3]))
        if w == 412: ok(end <= Mw['clear'] + 1, '폭 412 × 915: 여덟 단추가 아래 그림자 위에 있다(끝 %d ≤ %d)' % (end, Mw['clear']))
        else: print('       (360 × 780 은 창이 낮아 둘째 줄이 아래 그림자에 %dpx 걸친다 — 내정 탭은 %dpx: 전부터 그렇다)' % (max(0, end - Mw['clear']), max(0, dom[1] - Mw['clear'])))
        men(pg)
        over = pg.evaluate('''() => Array.prototype.filter.call(document.querySelectorAll('#sheet .cmds .cmd small'), function (e) { return e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().width > e.parentElement.getBoundingClientRect().width; }).map(function (e) { return e.textContent; })''')
        ok(not over, '폭 %d: 단추 안의 작은 글이 단추를 넘지 않는다 %s' % (w, over))
        if w == 360: B.shot(pg, '60_men_360', 150)
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(260)
    # 포로가 있으면 셋째 줄의 셋째 칸
    pg.evaluate('''() => { var o = G.officers.filter(function (x) { return x.f >= 0 && x.f !== G.player && x.st === 'active' && x.unit === null && !isLord(x); })[0]; X.cap = o.id; X.cap0 = [o.st, o.loc, o.capF]; o.st = 'captive'; o.capF = G.player; o.loc = X.A.id; X.A.captives.push(o.id); reindex(); }''')
    M5 = men(pg); n5 = [c[1] for c in M5['cs']]
    ok(n5 == ['탐색', '등용', '포상', '보물', '이동', '소환', '태수', '관직'], '포로가 있어도 단추는 그대로(v0.41 — [포로]는 등용 창으로 합쳤다): %s' % ' · '.join(n5[6:]))
    B.shot(pg, '60_men_captive', 150)
    pg.evaluate('''() => { var o = off(X.cap); X.A.captives = X.A.captives.filter(function (k) { return k !== o.id; }); o.st = X.cap0[0]; o.loc = X.cap0[1]; o.capF = X.cap0[2]; reindex(); }''')

    print('59. 임명의 한계 — 관직 창')
    pg.evaluate('''() => { X.give(); X.os.forEach(function (o) { o.loc = X.A.id; }); G.factions.forEach(function (F, i) { if (F.alive) F.tl = titleOf(i); }); reindex(); syncScene(); }''')
    R1 = ranks(pg); rows = {r[0]: r for r in R1['rows']}; print('    ', R1['cap']); [print('      ', r) for r in R1['rows'][:4] + R1['rows'][-2:]]
    ok('군주의 작위 태수' in R1['cap'] and '조정이 있는 동안은 중랑장까지 임명할 수 있습니다' in R1['cap'] and '작위가 오르면 더 위까지' in R1['cap'], '관직 창에 지금의 한계 — "%s"' % R1['cap'])
    ok(len(rows) == 9 and not rows[4][4] and all(rows[r][4] and rows[r][5] for r in range(5, 13)), '중랑장 줄만 밝고, 그 위 여덟 줄은 흐리다')
    ok('자사부터' in rows[5][3] and '자사부터' in rows[6][3] and '주목부터' in rows[7][3] and '공부터' in rows[10][3] and '왕부터' in rows[12][3] and rows[4][3].startswith('임명'), '흐린 줄의 오른쪽에 필요한 작위(비장군 "%s" · 대장군 "%s")' % (rows[5][3], rows[12][3]))
    B.shot(pg, '59_ranks_taesu', 150)
    pg.evaluate('() => { _tt.length = 0; }'); dtap(pg, '#modal .row.rkr[data-v="5"]'); pg.wait_for_timeout(250)
    t5 = pg.evaluate('''() => ({ tt: _tt.slice(), head: document.querySelector('#modal .dlg-h h2').textContent })''')
    ok('관직' in t5['head'] and any('비장군은 군주가 자사가 되어야 임명할 수 있습니다 (지금 태수)' in t for t in t5['tt']), '흐린 줄을 누르면 — "%s"' % (t5['tt'][-1] if t5['tt'] else ''))
    dtap(pg, '#modal .row.rkr[data-v="4"]'); pg.wait_for_timeout(300)
    nm4 = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#modal .tr .c-n'), function (e) { return e.textContent; })''')
    dtap(pg, '#modal .tr', nm4.index(pg.evaluate('() => X.os[0].n'))); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(450)
    a4 = pg.evaluate('''() => ({ rk: X.os[0].rk || 0, tr: X.os[0].tr, head: MODAL ? document.querySelector('#modal .dlg-h h2').textContent : '' })''')
    ok(a4['rk'] == 4 and a4['tr'] == 'm' and '관직' in a4['head'], '한계 안의 자리(중랑장)는 임명된다')
    R1c = ranks(pg, 'c')
    ok('별가까지' in R1c['cap'] and R1c['tab'] == '문관', '문관 탭: "%s"' % R1c['cap'])
    for w in (360, 412):
        pg.set_viewport_size({'width': w, 'height': 780 if w == 360 else 915}); pg.wait_for_timeout(300)
        bad = pg.evaluate(SCAN, '#modal .dlg'); ok(not bad, '폭 %d: 관직 창에서 낱말이 끊기지 않는다 %s' % (w, bad[:4]))
        if w == 360: B.shot(pg, '59_ranks_360', 150)
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(260); close_all(pg)

    print('59. 작위가 오르내릴 때')
    pg.evaluate('''() => { X.take(); X.os.forEach(function (o) { o.loc = X.A.id; }); reindex(); syncScene(); }''')
    n1 = pg.evaluate(NEWS); print('    ', n1)
    ok(not n1.get('none') and ('조정의 사신이 와서 ' + P['lord']) in n1['text'] and '자사에 봉했습니다' in n1['text'] and '편장군 · 간의대부까지 임명할 수 있습니다' in n1['text'], '도시가 둘이 되면 — "%s"' % n1.get('text', ''))
    ok(n1.get('hold') and n1.get('pe') == [] and any('자사에 봉했다' in l for l in n1.get('log', [])), '누를 때까지 멈추고, 기록에도 남는다')
    B.shot(pg, '59_news_up', 100); news_done(pg)
    R2 = ranks(pg); rows2 = {r[0]: r for r in R2['rows']}
    ok('군주의 작위 자사' in R2['cap'] and '편장군까지' in R2['cap'] and not rows2[5][4] and not rows2[6][4] and rows2[7][4] and '주목부터' in rows2[7][3], '자사: 편장군까지 밝다 — "%s"' % R2['cap'])
    dtap(pg, '#modal .row.rkr[data-v="6"]'); pg.wait_for_timeout(300)
    nm6 = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#modal .tr .c-n'), function (e) { return e.textContent; })''')
    i6 = nm6.index(pg.evaluate('() => X.os[0].n')); dtap(pg, '#modal .tr', i6); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(450)
    ok(pg.evaluate('() => X.os[0].rk') == 6, '편장군에 앉힌다')
    Mr = men(pg); ok({c[0]: c for c in Mr['cs']}['ranks'][2] == '편장군까지', '[관직] 단추의 글도 바뀐다("편장군까지")')
    pg.evaluate('''() => { X.give(); X.os.forEach(function (o) { o.loc = X.A.id; }); reindex(); syncScene(); }''')
    n2 = pg.evaluate(NEWS); print('    ', n2)
    ok(not n2.get('none') and '작위가 태수로 내려갔습니다' in n2['text'] and '중랑장 · 별가까지' in n2['text'] and '이미 앉은 사람은 그대로' in n2['text'] and n2['warn'] == 1 and not n2['hold'], '도시를 잃으면 — "%s"' % n2.get('text', ''))
    news_done(pg, tap=False)
    R3 = ranks(pg); rows3 = {r[0]: r for r in R3['rows']}; nm0 = pg.evaluate('() => X.os[0].n')
    ok(pg.evaluate('() => [X.os[0].rk, rankOf(X.os[0])]') == [6, 6] and rows3[6][4] and nm0 in rows3[6][2], '앉아 있던 편장군(%s)은 그대로다 — 그 줄은 흐리지만 이름이 적혀 있다' % nm0)
    dtap(pg, '#modal .row.rkr[data-v="6"]'); pg.wait_for_timeout(350)
    h6 = pg.evaluate('''() => (document.querySelector('#modal h2') || {}).textContent || ""''')
    ok('편장군 임명' in h6, '사람이 앉아 있는 흐린 줄은 열 수 있다(내릴 수 있게)')
    close_all(pg)

    print('59. 조정이 사라질 때')
    pg.evaluate('() => { G.year = COURT_END; }'); n3 = pg.evaluate(NEWS); print('    ', n3)
    ok(not n3.get('none') and '한 황실의 명이 더는 닿지 않습니다' in n3['text'] and '끝까지 임명할 수 있습니다' in n3['text'] and n3['hold'], '220년이 되면 — "%s"' % n3.get('text', ''))
    B.shot(pg, '59_news_end', 100); news_done(pg)
    R4 = ranks(pg)
    ok('조정이 없습니다' in R4['cap'] and '끝까지 임명할 수 있습니다' in R4['cap'] and not any(r[4] for r in R4['rows']), '조정이 없으면 흐린 줄이 없다 — "%s"' % R4['cap'])
    B.shot(pg, '59_ranks_nocourt', 150)
    dtap(pg, '#modal .row.rkr[data-v="12"]'); pg.wait_for_timeout(300)
    nm12 = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#modal .tr .c-n'), function (e) { return e.textContent; })''')
    i12 = nm12.index(nm0); dtap(pg, '#modal .tr', i12); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(450)
    ok(pg.evaluate('() => X.os[0].rk') == 12, '태수의 세력도 대장군을 임명한다')
    Mn = men(pg); ok({c[0]: c for c in Mn['cs']}['ranks'][2] == '무관 · 문관', '[관직] 단추의 글: "무관 · 문관"')
    close_all(pg)

    print('56. 관은병')
    j = pg.evaluate('''() => { var o = offByName('관은병'); return o ? { por: o.por, has: !!POR_URL[o.por], scn: !!sceneUrl(o.por), same: typeof PACK_n37 === 'undefined' || !PACK_n37 || (PORTRAITS[o.por] === PACK_n37.por.guanyinping && SCENES[o.por] === PACK_n37.scn.guanyinping) } : null; }''')
    ok(j and j['por'] == 'guanyinping' and j['has'] and j['scn'] and j['same'], '관은병의 초상 · 장면이 그림 묶음 n37 의 것이다')
    if html:
        mg = re.findall(r'"guanyinping":"([A-Za-z0-9+/=]+)"', html); now = pg.evaluate('[PORTRAITS.guanyinping, SCENES.guanyinping]')
        ok(len(mg) == 4 and mg[2] != mg[0] and mg[3] != mg[1] and now == [mg[2], mg[3]], '판에 들어 있는 것은 새로 그린 그림이다(묶음 n37 이 옛 그림을 덮는다 — %d곳)' % len(mg))
    pg.evaluate('''() => { showOfficer(offByName('관은병')); }'''); pg.wait_for_timeout(600); B.shot(pg, '56_guanyinping', 200); close_all(pg)

    print('도움말')
    hp = pg.evaluate('''() => { var d = document.createElement('div'); d.innerHTML = HELP_HTML; var t = d.textContent; return { cap: t.indexOf('임명의 한계(v0.39)') >= 0 && t.indexOf('태수 → 중랑장 · 별가') >= 0 && t.indexOf('왕 → 대장군 · 승상') >= 0 && t.indexOf('조정이 없으면 누구나 끝까지 임명합니다') >= 0,
      troop: t.indexOf('0.39 에서 값을 올렸습니다') >= 0 && t.indexOf('소 50,000 · 중 70,000 · 대 100,000') >= 0 }; }''')
    ok(hp['cap'] and hp['troop'], '도움말에 임명의 한계 · 새 한도 값이 적혀 있다 %s' % hp)

if __name__ == '__main__':
    B.run(steps, 390, 844, 1)
    errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'bgm/' not in e and '404' not in e]
    print('console errors:', errs[:5])
    print('\nFAILS %d %s' % (len(fails), json.dumps(fails, ensure_ascii=False)))
    sys.exit(1 if fails or errs else 0)
