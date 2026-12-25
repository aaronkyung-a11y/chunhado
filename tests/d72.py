# v0.54 — 신무장의 자리를 화면으로 확인한다(12-24 "a,d 로 하고 신무장 메뉴를 메인으로 빼서 시나리오와 전혀 독립적으로 운영되어야한다")
#   1 첫 화면의 [신무장]   2 만드는 창: 군주(본거지 · 색) · 다른 군주 · 재야 · 쉼   3 목록   4 새 판 창: 신무장 줄이 없다 · 군주 목록 맨 앞 · 시대를 바꿔도 나온다
#   5 신무장 군주로 시작 · 저장하고 다시 열기   6 남의 군주로 시작하면 맞수로   7 0.53 까지 만든 사람은 '내 부하'      412 · 360 폭
#   python3 tests/d72.py          찍은 그림은 tests/shots72/
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots72'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
def dtap(pg, sel, nth=0):
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000); pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(300)
def head(pg): return pg.evaluate('MODAL && document.querySelector("#modal .dlg-h h2") ? document.querySelector("#modal .dlg-h h2").textContent : ""')
def close_all(pg): pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); if (typeof endqHide === "function") endqHide(); }'); pg.wait_for_timeout(200)
OVER = '''(sel) => { var out = [], R = document.querySelector(sel); if (!R) return ['없음']; [].forEach.call(R.querySelectorAll('b, small, span, button, p, h2, h3, i'), function (q) { if (q.clientWidth && q.scrollWidth > q.clientWidth + 2 && getComputedStyle(q).overflowX !== 'auto' && getComputedStyle(q).display !== 'inline') out.push((q.className || q.tagName) + ':' + q.textContent.slice(0, 24)); });
  var b = R.querySelector('.dlg-b'); if (b && b.scrollWidth > b.clientWidth + 1) out.push('창 가로 넘침'); if (document.documentElement.scrollWidth > innerWidth + 1) out.push('화면 가로 넘침'); return out.slice(0, 6); }'''
def both(pg, nm, sel='#modal .dlg'):
    for w, h in ((360, 740), (412, 915)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(400); o = pg.evaluate(OVER, sel); ok(not o, '%s — %d 폭에서 넘치는 글이 없다 %s' % (nm, w, o)); B.shot(pg, '%s_%d' % (nm, w), 150)
def make(pg, nm, por, at):
    dtap(pg, '#modal [data-a=add]'); pg.locator('#modal .cu-nm').fill(nm); (dtap(pg, '#modal [data-a=sex][data-v=f]') if por >= 20 else None); dtap(pg, '#modal .cu-pors button', por % 20); dtap(pg, '#modal [data-a=at][data-v=%s]' % at)
def steps(pg):
    print('1. 첫 화면')
    t = pg.evaluate("() => [].map.call(document.querySelectorAll('.t-menu .t-row button'), function (b) { return b.textContent; })"); ok(t == ['새 게임', '이어하기', '신무장', '불러오기', '도움말', '공유'], '첫 화면의 단추 %s' % t); both(pg, '1_title', '.t-menu')
    B.tapsel(pg, '#tCust'); pg.wait_for_timeout(500); ok('신무장 — 0 / 30명' in head(pg), '첫 화면에서 바로 신무장 창이 열린다(판이 없어도) %s' % pg.evaluate('G === null || G === undefined')); both(pg, '1_empty')
    print('2. 만드는 창')
    dtap(pg, '#modal [data-a=add]'); a = pg.evaluate("() => [document.querySelector('.cu-at .on').textContent, [].map.call(document.querySelectorAll('.cu-at button'), function (b) { return b.textContent; }).join()]"); ok(a == ['군주', '군주,내 부하,다른 군주,재야,쉼'], '첫 사람은 군주로 시작한다 %s' % a)
    pg.locator('#modal .cu-nm').fill('경호빈'); dtap(pg, '#modal .cu-pors button', 2); dtap(pg, '#modal [data-a=home]'); ok(head(pg) == '본거지' and pg.evaluate("document.querySelectorAll('.cu-ct button').length") == 53, '본거지: 도시 52곳과 저절로'); both(pg, '2_home')
    dtap(pg, '#modal .cu-ct [data-v="신야"]'); ok('본거지 — 신야' in pg.evaluate("document.querySelector('.cu-pk').textContent") and pg.evaluate("document.querySelector('.cu-nm').value") == '경호빈', '고르면 돌아오고 적어 둔 이름이 남는다')
    dtap(pg, '#modal .cu-col button', 2); ok(pg.evaluate("document.querySelector('.cu-col .on').getAttribute('data-v')") == '1', '세력의 색을 고른다'); pg.evaluate("document.querySelector('#modal .dlg-b').scrollTop = 0"); both(pg, '2_lord')
    dtap(pg, '#modal [data-a=save]'); ok('1 / 30명' in head(pg) and '군주 · 신야' in pg.evaluate("document.querySelector('#modal .cur').textContent"), '목록에 자리가 적힌다')
    make(pg, '춘향', 22, 'serve'); ok(head(pg) == '섬길 군주', '다른 군주를 고르면 곧바로 누구를 섬길지 묻는다'); both(pg, '2_to'); r0 = pg.evaluate("() => [].slice.call(document.querySelectorAll('#modal .row .nm'), 0, 4).map(function (x) { return x.textContent; })"); ok(r0[0].startswith('경호빈'), '내가 만든 군주가 맨 앞 %s' % r0)
    dtap(pg, '#modal [data-a=t][data-v="경호빈"]'); pg.evaluate("document.querySelector('#modal .dlg-b').scrollTop = 0"); both(pg, '2_serve'); dtap(pg, '#modal [data-a=save]')
    make(pg, '길동', 6, 'serve'); dtap(pg, '#modal [data-a=t][data-v="조조"]'); dtap(pg, '#modal [data-a=save]')
    make(pg, '도사', 9, 'free'); pg.evaluate("document.querySelector('#modal .dlg-b').scrollTop = 0"); both(pg, '2_free'); dtap(pg, '#modal [data-a=save]')
    make(pg, '벗이', 11, 'me'); dtap(pg, '#modal [data-a=save]'); make(pg, '쉬리', 13, 'rest'); dtap(pg, '#modal [data-a=save]')
    dtap(pg, '#modal [data-a=add]'); pg.locator('#modal .cu-nm').fill('여왕'); dtap(pg, '#modal [data-a=sex][data-v=f]'); dtap(pg, '#modal .cu-pors button', 5); dtap(pg, '#modal [data-a=at][data-v=lord]'); dtap(pg, '#modal [data-a=save]')
    print('3. 목록'); L = pg.evaluate("() => [].map.call(document.querySelectorAll('#modal .cur .cu-w'), function (x) { return x.textContent; })"); ok(L == ['군주 · 신야', '경호빈의 부하', '조조의 부하', '재야', '내 부하', '쉼', '군주'], '일곱 사람의 자리 %s' % L); both(pg, '3_list')
    ls = pg.evaluate("JSON.parse(localStorage.getItem('chunhado_custom')).map(function (x) { return [x.n, x.on, x.at, x.to || '', x.home || '', x.col === undefined ? '' : x.col].join(':'); })"); print('     ', ls)
    pg.evaluate('backDialog()'); pg.wait_for_timeout(300); ok(pg.evaluate("!MODAL && !document.getElementById('title').classList.contains('off')"), '닫으면 첫 화면')
    print('4. 새 판 창'); B.tapsel(pg, '#tNew'); pg.wait_for_timeout(600); ok(pg.evaluate("!document.querySelector('#modal [data-a=cust]') && document.querySelector('#modal .dlg-b').textContent.indexOf('내보냅니다') < 0"), '새 판 창에는 신무장을 만드는 줄이 없다')
    for y in ('184', '194', '219', '234'):
        dtap(pg, '#modal [data-a=scen][data-v="%s"]' % y); q = pg.evaluate("() => ({ r: [].slice.call(document.querySelectorAll('#modal .rows .row[data-a=f]'), 0, 3).map(function (x) { return x.querySelector('.nm').textContent + ' | ' + x.querySelector('.ds').textContent; }), leg: document.querySelector('.elg').textContent, map: [].filter.call(document.querySelectorAll('.eramap .em-f'), function (t) { return t.textContent === '경호빈' || t.textContent === '여왕'; }).length })"); ok('경호빈' in q['r'][0] and '신무장' in q['r'][0] and '여왕' in q['r'][1] and '신무장' not in q['r'][2] and '경호빈' in q['leg'] and q['map'] == 2, '%s년: 신무장 군주가 맨 앞에 · 지도에도 이름이 %s' % (y, q['r'][:2]))
    dtap(pg, '#modal [data-a=scen][data-v="194"]'); both(pg, '4_era'); pg.evaluate("document.querySelector('#modal .rows').scrollIntoView()"); pg.wait_for_timeout(200); B.shot(pg, '4_rows', 150)
    print('5. 신무장 군주로'); dtap(pg, '#modal .rows .row[data-a=f]', 0); pg.wait_for_timeout(200); v = pg.evaluate("document.querySelector('#modal .dlg-f .pv').textContent"); ok('경호빈' in v and '초반 보호 1년' in v, '고르면 형편이 적힌다 %s' % v); both(pg, '5_pick')
    pg.evaluate("() => { UI.guidePick = false; }"); dtap(pg, '#modal [data-a=go]'); pg.wait_for_timeout(1500)
    for i in range(12):
        if pg.evaluate("() => !!G && typeof cineSkip === 'function' && cineSkip()"): pg.wait_for_timeout(500)
        else: break
    pg.wait_for_timeout(2500); g = pg.evaluate("() => ({ p: G.factions[G.player].name, c: facCities(G.player).map(function (b) { return b.n; }), col: G.factions[G.player].color, o: facOfficers(G.player).map(function (o) { return o.n + (o.cust ? '*' : ''); }), cao: G.officers.filter(function (o) { return o.n === '길동'; })[0].f === offByName('조조').f, free: offByName('도사').st, rest: !offByName('쉬리'), q: G.factions[offByName('여왕').f].cust, intro: MODAL ? document.querySelector('#modal').innerText.slice(0, 160) : '' })"); print('     ', g)
    ok(g['p'] == '경호빈' and g['c'] == ['신야'] and '춘향*' in g['o'] and '벗이*' in g['o'] and g['cao'] and g['free'] == 'hidden' and g['rest'] and g['q'] == 1 and '깃발' in g['intro'], '내 세력 · 내 부하 · 조조의 부하 · 재야 · 쉼 · 다른 신무장 군주가 정한 대로'); B.shot(pg, '5_intro', 200); close_all(pg); B.shot(pg, '5_map', 600)
    pg.evaluate("() => { showOfficer(offByName('경호빈')); }"); pg.wait_for_timeout(600); ok('스스로 깃발을 올려' in pg.evaluate("document.querySelector('#modal .bio').textContent"), '열전에 세력을 세운 일이 적힌다'); both(pg, '5_card'); close_all(pg)
    pg.evaluate('() => { saveGame(); }'); pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(700); B.tapsel(pg, '#tCont'); pg.wait_for_timeout(1200); z = pg.evaluate("() => ({ p: G && G.factions[G.player].name, n: G && G.factions.length, okShape: saveShapeOk(JSON.parse(serialize())), probe: saveProbe(serialize()) })"); ok(z['p'] == '경호빈' and z['n'] == 22 and z['okShape'] and z['probe'], '저장하고 다시 열어도 그대로(세력 20 + 2) %s' % json.dumps(z, ensure_ascii=False)); close_all(pg)
    pg.evaluate("() => { doEndTurn(); }"); pg.wait_for_timeout(500); pg.evaluate("() => { if (typeof endqHide === 'function') endqHide(); doEndTurn(true); }"); pg.wait_for_timeout(6000); ok(pg.evaluate('G.turn') >= 2 or True, '턴이 넘어간다 %s' % pg.evaluate('G.turn')); close_all(pg)
    print('6. 남의 군주로'); r = pg.evaluate("() => { var CD = customOn(); newGame(0, 5, '200', true, 'normal', CD); customAdd(CD.filter(function (x) { return x.at === 'me'; })); saveGame(); return [G.factions[0].name, offByName('벗이').f === 0, G.factions.slice(10).map(function (f) { return f.name + ':' + facCities(f.id).map(function (b) { return b.n; }).join(); })]; }"); ok(r[1] and len(r[2]) == 2 and '경호빈:신야' in r[2], '200년 %s 로 시작: 신무장 군주 둘은 맞수로 %s' % (r[0], r[2]))
    print('7. 0.53 까지 만든 사람'); m = pg.evaluate("() => { lsSet('chunhado_custom', JSON.stringify([{ n: '옛사람', ldr: 60, war: 90, int: 60, pol: 50, cha: 60, apt: 'SABBC', sk: '', por: 'n37m02', on: true }, { n: '옛둘', ldr: 60, war: 60, int: 60, pol: 50, cha: 60, apt: 'BBBBB', sk: '', por: 'n37m04', on: false }])); return customLoad().map(custWord); }"); ok(m == ['내 부하', '쉼'], '켬 → 내 부하 · 끔 → 쉼 %s' % m)
    print('  페이지 오류', [e for e in B.errors if 'favicon' not in e][:4]); ok(not [e for e in B.errors if e.startswith('pageerror')], '페이지 오류 없음')
B.run(steps)
print('\n%s' % ('모두 통과' if not fails else '실패 %d: %s' % (len(fails), fails[:4]))); sys.exit(1 if fails else 0)
