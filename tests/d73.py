# v0.55 — 신무장: 초상을 바로 옆에 크게 · 생년과 시대마다의 나이 · 수군 적성(12-25 "신무장 초상화를 고를 때 바로 옆에서 크게 보여줘서 고르기 편하게 하고 … 생년을 정해서 …")
#   python3 tests/d73.py          찍은 그림은 tests/shots73/
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots73'); os.makedirs(B.SHOTS, exist_ok=True)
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
    dtap(pg, '#modal [data-a=add]'); pg.locator('#modal .cu-nm').fill(nm); dtap(pg, '#modal .cu-pors button', por); dtap(pg, '#modal [data-a=at][data-v=%s]' % at)
def ages(pg): return pg.evaluate("() => [].map.call(document.querySelectorAll('#cuAges .cu-ages span'), function (x) { return x.className + ':' + x.textContent.slice(3); }).join(' ')")
def steps(pg):
    pg.set_viewport_size({'width': 360, 'height': 740}); B.tapsel(pg, '#tCust'); pg.wait_for_timeout(400); dtap(pg, '#modal [data-a=add]')
    print('1. 초상'); q = pg.evaluate("""() => { var b = document.querySelector('#cuBig .por').getBoundingClientRect(), g = document.querySelector('#cuPors').getBoundingClientRect(), d = document.querySelector('#modal .dlg-b').getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height), Math.round(g.left - b.right), Math.round(g.top - b.top), document.querySelectorAll('#cuPors button').length, Math.round(d.bottom - g.bottom), Math.round(document.querySelector('#cuPors button').getBoundingClientRect().width)]; }"""); print('     ', q)
    ok(q[0] >= 140 and q[1] >= 190 and 0 < q[2] < 40 and q[4] == 20 and q[5] >= 0 and q[6] >= 44, '큰 초상(%d×%d)이 고르는 칸 바로 옆에 있고 스무 장이 한 화면에 다 보인다' % (q[0], q[1])); both(pg, '1_edit')
    pg.set_viewport_size({'width': 360, 'height': 740}); pg.locator('#modal .cu-nm').fill('경호빈'); s0 = pg.evaluate("document.querySelector('#cuBig .por').style.backgroundImage.slice(0, 80)"); dtap(pg, '#cuPors button', 7); pg.wait_for_timeout(300)
    r = pg.evaluate("() => [document.querySelector('#cuBig .por').style.backgroundImage.slice(0, 80), document.querySelectorAll('#cuPors .on').length, document.querySelector('.cu-nm').value, document.querySelector('#cuPors .on').getAttribute('data-v')]"); ok(r[0] != s0 and r[1] == 1 and r[2] == '경호빈' and r[3] == 'n37m08', '누르면 큰 초상이 곧바로 바뀌고 이름은 그대로 %s' % r[1:])
    dtap(pg, '#modal [data-a=sex][data-v=f]'); ok(pg.evaluate("document.querySelectorAll('#cuPors button').length") == 10, '여: 열 장'); dtap(pg, '#cuPors button', 3); pg.wait_for_timeout(300); both(pg, '1_f')
    print('2. 생년'); pg.set_viewport_size({'width': 360, 'height': 740}); a = ages(pg); ok(a.startswith('ok:15 ok:21 ok:25') , '170년생: ' + a)
    dtap(pg, '#modal [data-a=by][data-v="1"]'); ok(ages(pg).startswith('kid:14 ok:20 ok:24') and pg.evaluate("document.getElementById('cuBy').textContent") == '171년', '+ 를 누르면 한 해 늦게: 184년에는 아직 어리다'); ok('185년' in pg.evaluate("document.querySelector('.cu-agn').textContent"), '언제부터 나오는지 적는다 — ' + pg.evaluate("document.querySelector('.cu-agn').textContent"))
    def yr(v): pg.evaluate("(v) => { var r = document.getElementById('cuByR'); r.value = v; r.dispatchEvent(new Event('input', { bubbles: true })); }", v); pg.wait_for_timeout(80)
    yr(200); print('      200', ages(pg)); ok(ages(pg).startswith('kid:– kid:– kid:– kid:1 kid:8 ok:20'), '200년생'); pg.evaluate("document.querySelector('#cuAges').scrollIntoView({block: 'center'})"); both(pg, '2_kid'); yr(125); print('      125', ages(pg)); ok('dead:–' in ages(pg), '수명이 다한 시대는 줄을 긋는다'); both(pg, '2_old'); yr(160)
    print('3. 수군'); pg.set_viewport_size({'width': 360, 'height': 740}); t = pg.evaluate("() => [].map.call(document.querySelectorAll('.cu-apt button'), function (b) { return b.textContent; }).join(' ')"); ok(t == '창B 극B 노B 기B 병기B 수군B', t); dtap(pg, '.cu-apt button', 5); dtap(pg, '.cu-apt button', 5); t = pg.evaluate("document.querySelectorAll('.cu-apt button')[5].textContent"); ok(t == '수군S', '누르면 오른다 ' + t); pg.evaluate("document.querySelector('.cu-apt').scrollIntoView({block: 'center'})"); both(pg, '3_apt')
    dtap(pg, '#modal [data-a=at][data-v=lord]'); dtap(pg, '#modal [data-a=save]'); w = pg.evaluate("document.querySelector('#modal .cur').textContent"); ok('160년생' in w and '수S' in w, '목록: ' + w); d = pg.evaluate("JSON.parse(localStorage.getItem('chunhado_custom'))[0]"); ok(d['by'] == 160 and d['nav'] == 'S' and d['por'] == 'n37f04', '적힌 것 %s' % json.dumps(d, ensure_ascii=False))
    pg.evaluate("() => { var L = customLoad(); function C(n, at, by, to) { return { n: n, ldr: 70, war: 70, int: 70, pol: 70, cha: 70, apt: 'BBBBB', nav: 'A', by: by, sk: '', por: 'n37m0' + (1 + L.length), on: true, at: at, to: to }; } L.push(C('어린이', 'me', 190)); L.push(C('나중이', 'serve', 185, '조조')); L.push(C('옛어른', 'free', 121)); customSave(L); refreshDialog(); }"); pg.wait_for_timeout(300); both(pg, '3_list')
    print('4. 새 판'); pg.evaluate('backDialog()'); pg.wait_for_timeout(300); B.tapsel(pg, '#tNew'); pg.wait_for_timeout(500); dtap(pg, '#modal [data-a=scen][data-v="194"]'); e = pg.evaluate("document.querySelector('.cu-era').textContent"); print('     ', e); ok('어린이(204년)' in e and '나중이(199년)' in e and '옛어른' in e, '이 시대에 바로 나오지 않는 사람을 한 줄로'); pg.evaluate("document.querySelector('.cu-era').scrollIntoView({block: 'center'})"); both(pg, '4_era')
    ok('35세' in pg.evaluate("document.querySelector('#modal .rows .row[data-a=f] .ds').textContent"), '군주 줄에 나이가 적힌다'); dtap(pg, '#modal [data-a=scen][data-v="219"]'); ok('60세' in pg.evaluate("document.querySelector('#modal .rows .row[data-a=f] .ds').textContent"), '시대를 바꾸면 나이도 바뀐다'); dtap(pg, '#modal [data-a=scen][data-v="194"]')
    dtap(pg, '#modal .rows .row[data-a=f]', 0); pg.evaluate("() => { UI.guidePick = false; }"); dtap(pg, '#modal [data-a=go]'); pg.wait_for_timeout(1500)
    for i in range(12):
        if pg.evaluate("() => !!G && typeof cineSkip === 'function' && cineSkip()"): pg.wait_for_timeout(500)
        else: break
    pg.wait_for_timeout(2500); close_all(pg); g = pg.evaluate("() => ['경호빈', '어린이', '나중이', '옛어른'].map(function (n) { var o = offByName(n); return o ? o.st + ' ' + ageOf(o) + ' ' + navApt(o) : '없음'; })"); print('     ', g); ok(g[0] == 'active 35 S' and g[1].startswith('hidden 5') and g[2].startswith('hidden 10') and g[3] == '없음', '판에 놓인 나이와 수군')
    pg.evaluate("() => { showOfficer(offByName('경호빈')); }"); pg.wait_for_timeout(600); ok('35세' in pg.evaluate("document.querySelector('#modal').textContent"), '무장 창에도 35세'); both(pg, '4_card'); close_all(pg)
    print('  페이지 오류', [e for e in B.errors if 'favicon' not in e][:4]); ok(not [e for e in B.errors if e.startswith('pageerror')], '페이지 오류 없음')
B.run(steps)
print('\n%s' % ('모두 통과' if not fails else '실패 %d: %s' % (len(fails), fails[:4]))); sys.exit(1 if fails else 0)
