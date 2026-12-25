# v0.37 — 사람과 그림을 화면으로 확인한다.          python3 tests/d54.py      찍은 그림은 tests/shots54/
#   33 보물 그림 · 12 · 13 인연 맺기(셋까지 한 무리 · 맺는 자리의 말과 그림) · 27 장성 알림 · 51 아이의 열전 · 26 저수 · 14 신무장(만들기 · 새 판에 내보내기)
#   낱말이 끊기지 않는다(360 · 390 · 412)
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots54')
os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel
def head(pg): return pg.evaluate('MODAL && document.querySelector("#modal .dlg-h h2") ? document.querySelector("#modal .dlg-h h2").textContent : ""')
def dtap(pg, sel, nth=0):
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000)
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(280)
def toast(pg): return pg.evaluate('$("toast").textContent')
def close_all(pg):
    pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); if (typeof ocardClose === "function") ocardClose(); }'); pg.wait_for_timeout(150)
SCAN = '''(sel) => { var root = document.querySelector(sel), bad = []; if (!root) return ['(없음) ' + sel];
  function vis(el) { if (!el.getClientRects().length) return false; var cs = getComputedStyle(el); return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; }
  var tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n;
  while ((n = tw.nextNode())) {
    var el = n.parentElement; if (!el || !vis(el)) continue;
    var tx = n.nodeValue, re = /[^\\s()\\[\\]·—→~:,.“”!?\\/]+/g, m;
    while ((m = re.exec(tx))) { if (m[0].length < 2) continue; var rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length); var rs = rg.getClientRects(); if (rs.length > 1 && Math.abs(rs[0].top - rs[rs.length - 1].top) > 4) bad.push(m[0]); }
  }
  var b = root.querySelector('.dlg-b'); if (b && b.scrollWidth > b.clientWidth + 1) bad.push('가로로 넘침 ' + b.scrollWidth + ' > ' + b.clientWidth);
  return bad; }'''
def scan3(pg, sel, name):
    for w in (360, 390, 412):
        pg.set_viewport_size({'width': w, 'height': 780 if w == 360 else 915}); pg.wait_for_timeout(260)
        bad = pg.evaluate(SCAN, sel); ok(not bad, '%s %d: 낱말이 끊기지 않고 가로로 넘치지 않는다 %s' % (name, w, bad))
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(260)

html = open(os.path.join(B.ROOT, '..', 'dist', os.environ.get('PAGE', 'offline.html')), encoding='utf-8').read() if os.path.exists(os.path.join(B.ROOT, '..', 'dist', os.environ.get('PAGE', 'offline.html'))) else ''
if html:
    ok(("var GAME_VERSION = '%s'" % B.VER) in html and 'var CUSTOM_K = {' in html and 'var TIE_LINES = {' in html and 'var GROWN_LINES = {' in html and 'var KID_BIO = {' in html, '판 번호 %s · 신무장 · 맺는 자리의 말 · 장성의 한마디 · 아이의 열전이 들어 있다' % B.VER)
    ok('"n37m01":"' in html and '"n37f10":"' in html and '"it_w01":"' in html and '"it_s01":"' in html and '"ev_oath":"' in html and '"ev_wedding":"' in html, '그림 묶음 n37: 신무장의 초상 · 보물 그림 · 맺는 자리의 장면이 들어 있다')

PREP = '''() => {
  window.X = {}; var me = G.player, L = off(G.factions[me].lord), A = G.bases[L.loc]; X.A = A; X.L = L.id;
  A.gold = 90000; G.factions[me].ap = 900; if (G.peace) G.peace.until = 9999;
  var P = []; G.officers.forEach(function (o) { if (P.length < 5 && o.f === me && o.st === 'active' && !isLord(o) && !isWoman(o) && swornGroup(o).length === 1 && !spouseOf(o) && !kinOf(o, L) && !P.some(function (x) { return kinOf(x, o); })) P.push(o); });
  P.forEach(function (o) { o.loc = A.id; o.unit = null; o.merit = 2000; o.acted = false; o.by = G.year - 30 - P.indexOf(o); }); X.P = P.map(function (o) { return o.id; });
  var W = G.officers.filter(function (o) { return isWoman(o) && o.st !== 'dead' && !spouseOf(o) && !kinOf(o, L); }).slice(0, 2); W.forEach(function (w) { w.f = me; w.st = 'active'; w.loc = A.id; w.unit = null; w.by = G.year - 20; w.merit = 2000; }); X.W = W.map(function (o) { return o.id; });
  window._tt = []; var t0 = toast; toast = function (m) { _tt.push(String(m)); return t0.apply(this, arguments); };
  clearSel(); syncScene(); jumpTo(A.c, A.r, 1.0); selectBase(A); requestDraw();
  return { n: A.n, P: P.map(function (o) { return o.n; }), W: W.map(function (o) { return o.n; }), items: ITEMS.length, pors: CUSTOM_POR.length };
}'''
def bgof(pg, sel): return pg.evaluate('(s) => { var e = document.querySelector(s); return e ? getComputedStyle(e).backgroundImage : "(없음)"; }', sel)

def steps(pg):
    B.start(pg, 0)
    close_all(pg)
    P = pg.evaluate(PREP); pg.wait_for_timeout(400)
    print('    ', P)

    print('33. 보물 그림')
    I0 = pg.evaluate('''() => { var have = ITEMS.filter(function (it) { return !!POR_URL['it_' + it.id]; }).length; ['w01', 'h01', 'b01'].forEach(function (id) { itemToFac(itemDef(id), G.player); });
      var o = off(X.P[0]); cmdItemGive(G.player, 'w01', o.id); flowItems(); return { have: have, n: ITEMS.length }; }''')
    pg.wait_for_timeout(500)
    R = pg.evaluate('''() => { var rows = [].slice.call(document.querySelectorAll('#modal .row.itr')); return { n: rows.length, pics: rows.filter(function (r) { var p = r.querySelector('.itp'); return p && /blob:|url\\(/.test(getComputedStyle(p).backgroundImage); }).length, w: rows.map(function (r) { var p = r.querySelector('.itp'); return p ? Math.round(p.getBoundingClientRect().width) : 0; })[0], see: document.querySelectorAll('#modal .row.itr[data-a=see]').length }; }''')
    print('    ', I0, R); B.shot(pg, '33_items', 200)
    ok(I0['have'] == I0['n'] == 25 and R['n'] == 25 and R['pics'] == 25 and R['w'] == 46, '[보물] 창의 25줄 모두에 그림이 있다(46px)')
    scan3(pg, '#modal .dlg', '보물 창')
    dtap(pg, '#modal .row.itr[data-a=see]', 0); pg.wait_for_timeout(350)
    C = pg.evaluate('''() => { var p = document.querySelector('#modal .itp.xl'), r = p ? p.getBoundingClientRect() : null; return { head: document.querySelector('#modal .dlg-h h2').textContent, w: r ? Math.round(r.width) : 0, bg: p ? /url\\(/.test(getComputedStyle(p).backgroundImage) : false, name: (document.querySelector('#modal .itcn') || {}).textContent || '', depth: MSTACK.length }; }''')
    B.shot(pg, '33_item_card', 150)
    ok(C['head'] == '천하의 보물' and C['w'] >= 200 and C['bg'] and C['name'] and C['depth'] == 1, '천하의 보물 줄을 누르면 그림이 크게 뜬다(%dpx · %s)' % (C['w'], C['name']))
    pg.evaluate('backDialog()'); pg.wait_for_timeout(250)
    ok(head(pg) == '보물', '닫으면 [보물] 창으로 돌아온다')
    close_all(pg)
    oc = pg.evaluate('''() => { showOfficer(off(X.P[0])); var e = document.querySelector('#modal .note.itn .itc .itp.sm'); return { has: !!e, bg: e ? /url\\(/.test(getComputedStyle(e).backgroundImage) : false, w: e ? Math.round(e.getBoundingClientRect().width) : 0 }; }''')
    B.shot(pg, '33_card_item', 150)
    ok(oc['has'] and oc['bg'] and oc['w'] == 22, '무장 카드의 보물에도 작은 그림이 붙는다')
    close_all(pg)
    pg.evaluate('''() => { itemCard(itemDef('s01'), '보물을 찾았습니다'); }'''); pg.wait_for_timeout(300)
    ok(head(pg) == '보물을 찾았습니다' and '옥새' in pg.evaluate('document.querySelector("#modal .itcn").textContent'), '찾았을 때의 알림 창'); scan3(pg, '#modal .dlg', '보물 카드')
    close_all(pg)

    print('12 · 13. 인연 맺기')
    pg.evaluate('''() => { showOfficer(off(X.P[0])); }'''); pg.wait_for_timeout(300)
    dtap(pg, '#modal [data-a=tie]'); pg.wait_for_timeout(350)
    T0 = pg.evaluate('''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, rows: [].map.call(document.querySelectorAll('#modal .rows .row'), function (r) { return [r.getAttribute('data-a'), +r.getAttribute('data-v'), r.querySelector('.ds') ? r.querySelector('.ds').textContent : '']; }), rules: (document.querySelector('#modal .tiem') || {}).textContent || '' })''')
    ok('인연 맺기' in T0['head'] and '3명까지 한 무리' in T0['rules'] and '수를 묶지 않습니다' in T0['rules'] and any(r[0] == 'sworn' for r in T0['rows']) and any(r[0] == 'wed' for r in T0['rows']), '인연 맺기 창: 의형제는 3명까지 한 무리 · 혼인은 수를 묶지 않는다고 적혀 있다')
    g0 = pg.evaluate('X.A.gold')
    dtap(pg, '#modal .row[data-a=sworn][data-v="%d"]' % pg.evaluate('X.P[1]')); pg.wait_for_timeout(500)
    S1 = pg.evaluate('''() => { var pic = document.querySelector('#modal .tsc-pic'); return { head: document.querySelector('#modal .dlg-h h2').textContent, bg: pic ? /url\\(/.test(getComputedStyle(pic).backgroundImage) : false, ratio: pic ? +(pic.getBoundingClientRect().width / pic.getBoundingClientRect().height).toFixed(2) : 0, pors: document.querySelectorAll('#modal .tsc-two .por').length, lines: [].map.call(document.querySelectorAll('#modal .tsc-l'), function (l) { return l.textContent; }), btn: document.querySelector('#modal [data-a=nx]').textContent, pv: document.querySelector('#modal .pv').textContent, ties: G.ties.length, gold: X.A.gold, depth: MSTACK.length }; }''')
    print('    ', S1); B.shot(pg, '13_oath_1', 150)
    ok(S1['head'] == '의형제의 맹세' and S1['bg'] and abs(S1['ratio'] - 1.33) < 0.03 and S1['pors'] == 2 and len(S1['lines']) == 1 and S1['btn'] == '다음' and S1['ties'] == 1 and g0 - S1['gold'] == 1000 and '의형제를 맺었습니다' in S1['pv'], '맺으면 장면 그림(4:3) 위에 두 사람의 얼굴, 아래에 첫 마디가 뜬다 [%s]' % (S1['lines'][0] if S1['lines'] else ''))
    seq = []
    for i in range(3):
        dtap(pg, '#modal [data-a=nx]'); pg.wait_for_timeout(200); seq.append(pg.evaluate('''() => [document.querySelectorAll('#modal .tsc-l').length, document.querySelector('#modal [data-a=nx]').textContent, document.querySelectorAll('#modal .tsc-l.r').length]'''))
    L4 = pg.evaluate('''() => [].map.call(document.querySelectorAll('#modal .tsc-l'), function (l) { return [l.querySelector('b') ? l.querySelector('b').textContent : '', l.textContent]; })''')
    print('    ', seq, [x[0] for x in L4]); B.shot(pg, '13_oath_4', 150)
    ok([s[0] for s in seq] == [2, 3, 4] and seq[-1][1] == '닫기' and seq[-1][2] == 2 and L4[0][0] != L4[1][0] and L4[0][0] == L4[2][0] and L4[1][0] == L4[3][0] and '한날한시에 죽기를' in L4[3][1], '[다음]을 누를 때마다 한 마디씩 — 두 사람이 번갈아 네 마디를 주고받는다')
    scan3(pg, '#modal .dlg', '맺는 자리')
    dtap(pg, '#modal [data-a=nx]'); pg.wait_for_timeout(300)
    ok(pg.evaluate('!!MODAL && !document.querySelector("#modal .tsc-pic")') and '의형제' in pg.evaluate('(document.querySelector("#modal .note.tin") || {}).textContent || ""'), '[닫기] → 무장 카드로 돌아오고 카드에 의형제가 적힌다')
    close_all(pg)
    # 셋째: 둘 가운데 한 사람과 맺으면 나머지와도 형제가 된다
    pg.evaluate('''() => { off(X.P[2]).acted = false; showOfficer(off(X.P[2])); }'''); pg.wait_for_timeout(300)
    dtap(pg, '#modal [data-a=tie]'); pg.wait_for_timeout(350)
    r3 = pg.evaluate('''() => { var r = document.querySelector('#modal .row[data-a=sworn][data-v="' + X.P[0] + '"] .ds'); return r ? r.textContent : ''; }''')
    ok(pg.evaluate('off(X.P[1]).n') in r3 and '도 한 형제가 됩니다' in r3, '셋째의 줄: 함께 형제가 되는 사람이 적힌다 [%s]' % r3)
    dtap(pg, '#modal .row[data-a=sworn][data-v="%d"]' % pg.evaluate('X.P[0]')); pg.wait_for_timeout(450)
    for i in range(4): dtap(pg, '#modal [data-a=nx]'); pg.wait_for_timeout(180)
    N3 = pg.evaluate('''() => ({ nar: (document.querySelector('#modal .tsc-l.nar') || {}).textContent || '', n: document.querySelectorAll('#modal .tsc-l').length, grp: swornGroup(off(X.P[2])).length, ties: G.ties.length, btn: document.querySelector('#modal [data-a=nx]').textContent })''')
    B.shot(pg, '13_oath_three', 150)
    ok(N3['n'] == 5 and '도 이 맹세로 한 형제가 되었다' in N3['nar'] and N3['grp'] == 3 and N3['ties'] == 3 and N3['btn'] == '닫기', '셋이 한 무리가 된다 — 끝에 풀이 한 줄 [%s]' % N3['nar'])
    close_all(pg)
    pg.evaluate('''() => { showOfficer(off(X.P[3])); }'''); pg.wait_for_timeout(300); dtap(pg, '#modal [data-a=tie]'); pg.wait_for_timeout(350)
    r4 = pg.evaluate('''() => [].map.call(document.querySelectorAll('#modal .rows .row[data-a=sworn]'), function (r) { return +r.getAttribute('data-v'); })''')
    ok(not any(pg.evaluate('X.P[%d]' % i) in r4 for i in range(3)) and pg.evaluate('X.P[4]') in r4, '넷째에게는 찬 무리의 세 사람이 의형제 후보로 나오지 않는다')
    # 혼례: 한 사람이 두 번
    for wi in range(2):
        dtap(pg, '#modal .row[data-a=wed][data-v="%d"]' % pg.evaluate('X.W[%d]' % wi)); pg.wait_for_timeout(450)
        if wi == 0:
            W1 = pg.evaluate('''() => { var pic = document.querySelector('#modal .tsc-pic'); return { head: document.querySelector('#modal .dlg-h h2').textContent, bg: pic ? /url\\(/.test(getComputedStyle(pic).backgroundImage) : false, who: (document.querySelector('#modal .tsc-l b') || {}).textContent || '' }; }''')
            B.shot(pg, '13_wedding', 150)
            ok(W1['head'] == '혼례' and W1['bg'] and W1['who'] == pg.evaluate('off(X.P[3]).n'), '혼례: 장면 그림이 다르고 신랑이 먼저 말한다')
            scan3(pg, '#modal .dlg', '혼례')
        for i in range(4): dtap(pg, '#modal [data-a=nx]'); pg.wait_for_timeout(160)
        pg.wait_for_timeout(250); pg.evaluate('''() => { off(X.P[3]).acted = false; }''')
        if wi == 0: dtap(pg, '#modal [data-a=tie]'); pg.wait_for_timeout(350)
    ok(pg.evaluate('wivesOf(off(X.P[3])).length') == 2, '한 사람이 두 번 혼인할 수 있다')
    close_all(pg)

    print('27. 장성 알림')
    g1 = pg.evaluate('''async () => { var fa = off(X.P[4]), used = {}; G.officers.forEach(function (o) { used[o.n] = 1; }); var k = makeKid(fa, used, null); k.st = 'active'; k.f = G.player; k.loc = X.A.id; k.loy = 95; G.officers.push(k); X.kid = k.id;
      var ev0 = { t: 'grown', f: G.player, c: X.A.c, r: X.A.r, id: k.id };
      window._pe = []; clearSel(); hideSheet(); UI.play = { skip: false, rest: [], ans: [], cp: 0 }; $('app').classList.add('playing'); presentEvent(ev0, function () { _pe.push('grown'); });
      await new Promise(function (r) { setTimeout(r, 1400); }); var out = { n: k.n, dad: fa.n, hold: $('play').classList.contains('hold'), cap: $('plMsg').textContent, talk: $('talk').classList.contains('on') ? $('talk').textContent : '', cls: evClass(ev0), line: grownLine(k) };
      await new Promise(function (r) { setTimeout(r, 2400); }); out.after = _pe.slice(); return out; }''')
    print('    ', g1); B.shot(pg, '27_grown', 100)
    ok(g1['hold'] and g1['after'] == [] and (g1['n'] + '이 장성했습니다' in g1['cap'] or g1['n'] + '가 장성했습니다' in g1['cap']) and g1['dad'] in g1['cap'] and g1['cls'] == 2, '아이가 장성하면 알림이 멈춰 선다(누를 때까지) [%s]' % g1['cap'])
    ok(g1['line'] in g1['talk'] and g1['n'] in g1['talk'] and len(g1['line']) > 8, '그 아이가 한마디 한다 ["%s"]' % g1['line'])
    pg.touchscreen.tap(200, 300); pg.wait_for_timeout(450)
    ok(pg.evaluate('_pe.slice()') == ['grown'] and not pg.evaluate('$("talk").classList.contains("on")'), '화면을 누르면 넘어가고 말풍선도 걷힌다')
    pg.evaluate('''() => { UI.play = null; $('app').classList.remove('playing'); talkHide(); showHome(); }''')

    print('51. 아이의 열전 · 26. 저수')
    b1 = pg.evaluate('''() => { var k = off(X.kid); showOfficer(k); var m = document.querySelector('#modal .dlg'); return { bio: (m.querySelector('.bio') || {}).textContent || '', tag: (m.querySelector('.sec.bioh .fic') || {}).textContent || '', by: k.by, place: G.bases[k.bp].n, por: !!POR_URL[k.por] }; }''')
    print('    ', b1); B.shot(pg, '51_kid_card', 150)
    ok(b1['bio'].startswith('%d년 %s에서 ' % (b1['by'], b1['place'])) and '태어났다.' in b1['bio'] and '이 판에서' not in b1['bio'] and '가상의 인물' not in b1['bio'] and b1['tag'] == '가상', '아이의 열전: 태어난 해 · 곳 · 부모와 자란 이야기 — "가상"은 작은 딱지로 [%s]' % b1['bio'])
    scan3(pg, '#modal .dlg', '아이의 카드')
    close_all(pg)
    j = pg.evaluate('''() => { var o = offByName('저수'); return o ? { por: o.por, has: !!POR_URL[o.por], scn: !!sceneUrl(o.por), same: PORTRAITS[o.por] === (typeof PACK_n37 !== 'undefined' && PACK_n37 ? PACK_n37.por.jushou : PORTRAITS[o.por]), len: PORTRAITS[o.por].length } : null; }''')
    if j:
        pg.evaluate('''() => { showOfficer(offByName('저수')); }'''); pg.wait_for_timeout(500); B.shot(pg, '26_jushou', 150); close_all(pg)
    ok(j and j['por'] == 'jushou' and j['has'] and j['scn'], '저수의 초상 · 장면이 있다')
    mj = re.findall(r'"jushou":"([A-Za-z0-9+/=]+)"', html)                      # 옛 흉상 · 옛 장면(src/assets.js) · 새 흉상 · 새 장면(그림 묶음 n37 — 뒤에 실려 덮는다)
    now = pg.evaluate('[PORTRAITS.jushou, SCENES.jushou]')
    ok(len(mj) == 4 and mj[2] != mj[0] and mj[3] != mj[1] and now == [mj[2], mj[3]], '저수: 판에 들어 있는 것은 새로 그린 그림이다(묶음 n37 이 옛 그림을 덮는다 — %d곳)' % len(mj))

    print('도움말 · 판')
    hp = pg.evaluate('''() => { var d = document.createElement('div'); d.innerHTML = HELP_HTML; var t = d.textContent; return { tie: t.indexOf('의형제와 부부') >= 0, cu: t.indexOf('신무장') >= 0, ver: GAME_VERSION }; }''')
    ok(hp['tie'] and hp['cu'] and hp['ver'] == B.VER, '도움말에 의형제의 무리 · 혼인 · 신무장이 적혀 있다(%s)' % hp['ver'])

def custom(pg):
    print('14. 신무장')
    tapsel(pg, '#tCust'); pg.wait_for_timeout(500)      # v0.54: 첫 화면의 [신무장]
    ok('신무장 — 0 / 30명' in head(pg) and pg.evaluate('!!document.querySelector("#modal [data-a=add]")'), '신무장 창: 아직 없다 · [새로 만들기]')
    dtap(pg, '#modal [data-a=add]'); pg.wait_for_timeout(400)
    E0 = pg.evaluate('''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, pors: document.querySelectorAll('#modal .cu-pors button').length, shown: [].filter.call(document.querySelectorAll('#modal .cu-pors .por'), function (p) { return /url\\(/.test(getComputedStyle(p).backgroundImage); }).length, sliders: document.querySelectorAll('#modal input[type=range][data-i=st]').length, sum: document.querySelector('#cuSum').textContent, apt: [].map.call(document.querySelectorAll('#modal .cu-apt button b'), function (b) { return b.textContent; }).join(''), why: document.querySelector('#cuWhy').textContent, big: !!document.querySelector('#modal .cu-big .por') })''')
    print('    ', E0); B.shot(pg, '14_edit_new', 150)
    ok(E0['head'] == '신무장 만들기' and E0['pors'] == 20 and E0['shown'] == 20 and E0['sliders'] == 5 and E0['sum'] == '350 / 400' and E0['apt'] == 'BBBBBB' and '이름을 적으세요' in E0['why'] and E0['big'], '만드는 창: 초상 남 20장(v0.55: 여 10장은 옆 칸) · 능력 다섯(합 350 / 400) · 적성 여섯(v0.55 수군) · 특기 — 이름이 없으면 까닭을 적는다')
    scan3(pg, '#modal .dlg', '신무장 만들기')
    # 이름이 없으면 저장되지 않는다
    dtap(pg, '#modal [data-a=save]'); pg.wait_for_timeout(250)
    ok('이름을 적으세요' in toast(pg) and head(pg) == '신무장 만들기', '이름 없이 [저장] → 알리고 그대로')
    pg.locator('#modal .cu-nm').fill('조조'); pg.wait_for_timeout(200)
    ok('이미 있는 사람의 이름' in pg.evaluate('document.querySelector("#cuWhy").textContent'), '명부에 있는 이름은 쓸 수 없다')
    pg.locator('#modal .cu-nm').fill('홍길동'); pg.wait_for_timeout(200)
    # 능력(처음 70 × 5 = 350): 무력을 100 으로(380), 통솔을 100 으로(→ 90 에서 멈춘다 — 400), 지력을 100 으로(→ 70 그대로)
    def slide(k, v): pg.evaluate('''([k, v]) => { var e = document.querySelector('#modal input[data-i=st][data-v=' + k + ']'); e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); }''', [k, v]); pg.wait_for_timeout(120)
    slide('war', 100); slide('ldr', 100); slide('int', 100)
    V = pg.evaluate('''() => ({ war: document.querySelector('#cuV_war').textContent, ldr: document.querySelector('#cuV_ldr').textContent, int: document.querySelector('#cuV_int').textContent, intv: document.querySelector('#modal input[data-v=int]').value, sum: document.querySelector('#cuSum').textContent, nm: document.querySelector('#modal .cu-nm').value })''')
    ok(V['war'] == '100' and V['ldr'] == '90' and V['int'] == '70' and V['intv'] == '70' and V['sum'] == '400 / 400' and V['nm'] == '홍길동', '능력의 합은 400 에서 멈춘다(무력 100 → 통솔은 90 까지 · 지력은 70 그대로) — 이름은 그대로 남는다')
    # 초상 · 적성 · 특기
    dtap(pg, '#modal [data-a=at][data-v=me]')      # v0.54: 자리 — 내 부하(첫 사람은 군주로 시작한다)
    dtap(pg, '#modal .cu-pors button', 4); pg.wait_for_timeout(250)
    for i in range(2): dtap(pg, '#modal .cu-apt button', 3); pg.wait_for_timeout(150)      # 기: B → A → S
    dtap(pg, '#modal [data-a=sk]'); pg.wait_for_timeout(350)
    ok(head(pg) == '특기 고르기' and pg.evaluate('document.querySelectorAll("#modal .row[data-a=s]").length') > 40, '특기 고르는 창')
    dtap(pg, '#modal .row[data-a=s][data-v="기마"]'); pg.wait_for_timeout(350)
    E1 = pg.evaluate('''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, nm: document.querySelector('#modal .cu-nm').value, on: document.querySelector('#modal .cu-pors button.on').getAttribute('data-v'), apt: [].map.call(document.querySelectorAll('#modal .cu-apt button b'), function (b) { return b.textContent; }).join(''), sk: document.querySelector('#modal .cu-sk .nm').textContent, war: document.querySelector('#cuV_war').textContent })''')
    print('    ', E1); B.shot(pg, '14_edit_filled', 150)
    ok(E1['head'] == '신무장 만들기' and E1['nm'] == '홍길동' and E1['on'] == 'n37m05' and E1['apt'] == 'BBBSBB' and E1['sk'] == '기마' and E1['war'] == '100', '초상 · 적성 · 특기를 골라도 적어 둔 이름과 능력이 남는다')
    # 적성 점수의 위
    for i in range(2): dtap(pg, '#modal .cu-apt button', 0); pg.wait_for_timeout(130)      # 창: B → A → S   (S S = 6 + B 넷 4 = 10)
    dtap(pg, '#modal .cu-apt button', 1); pg.wait_for_timeout(130)                         # 극: B → A (10)
    dtap(pg, '#modal .cu-apt button', 5); pg.wait_for_timeout(130)                         # 수군: B → A (12)
    dtap(pg, '#modal .cu-apt button', 2); pg.wait_for_timeout(200)                         # 노: B → A 는 13 → C 로
    ap = pg.evaluate('''() => [].map.call(document.querySelectorAll('#modal .cu-apt button b'), function (b) { return b.textContent; }).join('')''')
    ok(ap == 'SACSBA' and '적성 점수는 12 까지' in toast(pg), '적성 점수(S 3 · A 2 · B 1)는 12 까지 — 넘으면 C 로 돌아간다 [%s]' % ap)
    dtap(pg, '#modal [data-a=save]'); pg.wait_for_timeout(400)
    L1 = pg.evaluate('''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, rows: [].map.call(document.querySelectorAll('#modal .row.cur'), function (r) { return r.textContent; }), ls: JSON.parse(localStorage.getItem('chunhado_custom') || '[]') })''')
    print('    ', L1['head'], L1['rows'], L1['ls']); B.shot(pg, '14_list', 150)
    ok('신무장 — 1 / 30명' in L1['head'] and len(L1['rows']) == 1 and '홍길동' in L1['rows'][0] and '기마' in L1['rows'][0] and len(L1['ls']) == 1 and L1['ls'][0]['n'] == '홍길동' and L1['ls'][0]['war'] == 100 and L1['ls'][0]['ldr'] == 90 and L1['ls'][0]['apt'] == 'SACSB' and L1['ls'][0]['por'] == 'n37m05' and L1['ls'][0]['on'] is True, '저장하면 목록에 뜨고 이 기기에 적힌다')
    scan3(pg, '#modal .dlg', '신무장 목록')
    # 여자 초상으로 한 사람 더 → 꺼 둔다
    dtap(pg, '#modal [data-a=add]'); pg.wait_for_timeout(350)
    pg.locator('#modal .cu-nm').fill('춘향'); dtap(pg, '#modal [data-a=sex][data-v=f]'); dtap(pg, '#modal .cu-pors button', 2); pg.wait_for_timeout(200); dtap(pg, '#modal [data-a=at][data-v=rest]'); pg.wait_for_timeout(200); dtap(pg, '#modal [data-a=save]'); pg.wait_for_timeout(400)
    dtap(pg, '#modal [data-a=add]'); pg.wait_for_timeout(350)
    pg.locator('#modal .cu-nm').fill('홍길동'); pg.wait_for_timeout(150); dtap(pg, '#modal [data-a=save]'); pg.wait_for_timeout(250)
    ok('이미 만든 이름' in toast(pg) and head(pg) == '신무장 만들기', '같은 이름으로 두 번 만들 수 없다')
    pg.locator('#modal .cu-nm').fill('성춘'); dtap(pg, '#modal [data-a=at][data-v=me]'); dtap(pg, '#modal [data-a=sex][data-v=f]'); dtap(pg, '#modal .cu-pors button', 5); pg.wait_for_timeout(200); dtap(pg, '#modal [data-a=save]'); pg.wait_for_timeout(400)
    pg.evaluate('backDialog()'); pg.wait_for_timeout(350); tapsel(pg, '#tNew'); pg.wait_for_timeout(500)
    c1 = pg.evaluate('''() => customOn().map(function (x) { return x.n; })''')
    ok(c1 == ['홍길동', '성춘'] and '새 판' in head(pg), '쉬는 사람을 빼고 둘이 나온다(셋 가운데) %s' % c1)
    B.shot(pg, '14_newgame', 150)
    # 새 판을 시작한다
    tapsel(pg, '#modal .row', 0); tapsel(pg, '#modal [data-a=go]'); pg.wait_for_timeout(700); tapsel(pg, '#modal [data-a=close]'); pg.wait_for_timeout(700)
    Gm = pg.evaluate('''() => { var cs = G.officers.filter(function (o) { return o.cust; }), L = off(G.factions[G.player].lord), a = cs[0] || {}; return { n: cs.map(function (o) { return o.n; }), f: cs.every(function (o) { return o.f === G.player && o.st === 'active' && o.loc === L.loc; }), a: [a.war, a.ldr, a.int, a.apt, a.sk, a.por, ageOf(a), a.loy], woman: cs[1] ? isWoman(cs[1]) : null, por: cs.every(function (o) { return !!POR_URL[o.por]; }), log: G.log.some(function (l) { return /직접 만든 무장 2명/.test(l.t); }) }; }''')
    print('    ', Gm)
    ok(Gm['n'] == ['홍길동', '성춘'] and Gm['f'] and Gm['a'] == [100, 90, 70, 'SACSB', '기마', 'n37m05', 25, 95] and Gm['woman'] is True and Gm['por'] and Gm['log'], '새 판: 켜 둔 두 사람이 내 군주의 성에서 우리 무장으로 시작한다(꺼 둔 춘향은 없다)')
    cd = pg.evaluate('''() => { var o = G.officers.filter(function (x) { return x.cust; })[0]; showOfficer(o); var m = document.querySelector('#modal .dlg'); return { tag: (m.querySelector('.sec.bioh .fic') || {}).textContent || '', bio: (m.querySelector('.bio') || {}).textContent || '', name: m.querySelector('.dlg-h h2').textContent }; }''')
    B.shot(pg, '14_card', 150)
    ok(cd['tag'] == '신무장' and '이름을 떨쳤다' in cd['bio'] and '홍길동' in cd['name'], '무장 카드: "신무장" 딱지와 열전 [%s]' % cd['bio'])
    scan3(pg, '#modal .dlg', '신무장의 카드')
    close_all(pg)
    sv = pg.evaluate('''() => { saveGame(); var s = serialize(); deserialize(s); return G.officers.filter(function (o) { return o.cust; }).length; }''')
    ok(sv == 2, '저장하고 불러와도 그대로다')

if __name__ == '__main__':
    B.run(steps, 412, 915, 1)
    B.run(custom, 412, 915, 1)
    print('\nFAILS %d %s' % (len(fails), json.dumps(fails, ensure_ascii=False)))
    sys.exit(1 if fails else 0)
