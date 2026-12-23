# v0.53 — 화면으로 확인: 채운 두 자리(12-23 "가운데가 넘 텅비었어" · "여기도")와 섬의 숨은 장면
#   1 사용자가 찍어 보낸 두 자리 · 북쪽의 모래땅   2 새 도시의 창   3 배로 섬에 닿으면 장면 둘 — 412 · 360 폭   4 무장 창 · 천하의 기록 · 작은 지도   5 0.52 의 저장을 열면 새 땅이 붙는다
#   python3 tests/d71.py          찍은 그림은 tests/shots71/
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots71'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
def close_all(pg): pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); if (typeof endqHide === "function") endqHide(); clearSel(); }'); pg.wait_for_timeout(200)
OVER = '''(sel) => { var out = [], R = document.querySelector(sel); if (!R) return ['없음']; [].forEach.call(R.querySelectorAll('b, small, span, button, p, h2, h3, i, li, q'), function (q) { if (q.clientWidth && q.scrollWidth > q.clientWidth + 2 && !/^(ski|nm)$/.test(q.className) && getComputedStyle(q).overflowX !== 'auto' && getComputedStyle(q).display !== 'inline') out.push((q.className || q.tagName) + ':' + q.textContent.slice(0, 24)); });
  if (document.documentElement.scrollWidth > innerWidth + 1) out.push('화면 가로 넘침'); return out.slice(0, 6); }'''
AT = "(a) => { var p = hexCenter(a[0], a[1]); cam.x = p[0]; cam.y = p[1]; cam.z = a[2]; clampCam(); requestDraw(); }"
NEW = ['부릉', '장가', '울림', '여릉', '건안', '동야']
def steps(pg):
    print('1. 두 자리')
    pg.evaluate("() => { scenarioUse('219'); newGame(0, 5, '219'); saveGame(); }"); pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(500); B.tapsel(pg, '#tCont'); pg.wait_for_timeout(900); close_all(pg)
    ok(pg.evaluate('GAME_VERSION') == B.VER, '판 번호 %s' % pg.evaluate('GAME_VERSION'))
    a = pg.evaluate("() => ({ b: G.bases.length, c: G.bases.filter(function (b) { return b.kind === 'city'; }).length, docks: (R3.docks || []).length })"); ok(a['b'] == 59 and a['c'] == 52, '거점 59(도시 52) %s' % json.dumps(a))
    pg.evaluate("() => { HOME.open = false; showHome(); }"); pg.wait_for_timeout(400)      # 창을 접고(보내 준 그림과 같은 넓이로)
    for nm, c, r, z in (('mid', 92, 196, .2), ('south', 168, 200, .2), ('north', 88, 60, .2), ('all', 110, 160, .14)):
        pg.evaluate(AT, [c, r, z]); pg.wait_for_timeout(2500); B.shot(pg, '1_' + nm, 300)
    for n in NEW:
        s = pg.evaluate("(n) => { var b = G.bases[baseByName(n)]; jumpTo(b.c, b.r, 1, 0, 1); applyCam(); }", n); pg.wait_for_timeout(1500); s = pg.evaluate("(n) => { var b = G.bases[baseByName(n)]; return onScreen(b.c, b.r, 0); }", n); ok(s, '%s 을(를) 화면 안에 둘 수 있다' % n); B.shot(pg, '1_%s' % n, 300)
    pg.evaluate("() => { HOME.open = true; showHome(); }")
    print('2. 도시 창')
    for w, h in ((412, 915), (360, 740)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(500); pg.evaluate("() => { selectBase(G.bases[baseByName('여릉')]); }"); pg.wait_for_timeout(700)
        t = pg.evaluate("() => $('sheet').innerText.replace(/\\n+/g, ' | ')"); print('     ', t[:200]); ok('여릉' in t and not pg.evaluate(OVER, '#sheet'), '%d 폭: 여릉의 창 %s' % (w, pg.evaluate(OVER, '#sheet'))); B.shot(pg, '2_city_%d' % w, 100); close_all(pg)
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(400)
    print('3. 섬')
    r = pg.evaluate("""() => { ISLE_K.on = 1; var me = G.player, b = G.bases[baseByName('동야')], cell = -1, sea = -1, i, d; b.owner = me; b.troops = 9000; b.food = 50000;
      for (i = 0; i < NHEX && cell < 0; i++) if (ISLE[i] && TCH[i] !== 109) for (d = 0; d < 6; d++) { var n = NBR[i * 6 + d]; if (n >= 0 && WTR[n] && !UAT[n]) { cell = i; sea = n; break; } }
      var o = G.officers.filter(function (x) { return x.f === me && x.st === 'active' && !x.unit && G.factions[me].lord !== x.id; })[0]; o.loc = b.id; o.acted = false; var q = cmdDeploy(b, { type: 'spear', ids: [o.id], troops: 3000, food: 9000 }), u = G.units[G.units.length - 1]; placeUnit(u, sea % W, sea / W | 0); u.done = false; u.moved = false; u.mp = uMaxMp(u); window.IU = u; window.IC = cell; syncScene(); var p = hexCenter(u.c, u.r); cam.x = p[0]; cam.y = p[1]; cam.z = .9; clampCam(); requestDraw(); selectUnit(u); return [q.ok, o.n, cell, sea]; }"""); pg.wait_for_timeout(1800); print('     ', r); B.shot(pg, '3_sea', 300)
    x, y = B.hexpos(pg, r[2] % 220, r[2] // 220); pg.touchscreen.tap(x, y); pg.wait_for_timeout(700)
    if not pg.evaluate('ISLE[IU.r * W + IU.c]'): pg.touchscreen.tap(x, y); pg.wait_for_timeout(700)
    pg.wait_for_function("() => HISTV && document.querySelector('#hist .hs-in')", timeout=15000); pg.wait_for_timeout(900)
    ok(pg.evaluate('HISTV.id') == 'is_land', '섬을 밟자 장면이 열린다: %s' % pg.evaluate("document.querySelector('#hist h2').innerText")); im = pg.evaluate("() => { var q = document.querySelector('#hist .hs-pic i'); return q ? q.style.backgroundImage.slice(0, 60) : ''; }"); ok('is_land' in im, '그림 ' + im)
    def both(nm):
        for w, h in ((412, 915), (360, 740), (412, 700)):
            pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(500); f = pg.evaluate("() => { var e = $('hist'); return [e.scrollHeight, e.clientHeight, porOk()]; function porOk() { var q = document.querySelector('#hist .hs-two i, #hist .hs-two img'); return q ? 1 : 0; } }"); ok(not pg.evaluate(OVER, '#hist'), '%s %d×%d: 넘치는 글 없음 %s · 높이 %s' % (nm, w, h, pg.evaluate(OVER, '#hist'), f)); B.shot(pg, '3_%s_%d_%d' % (nm, w, h), 200)
        pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(300)
    both('land'); pg.locator('#hist [data-k=gift]').tap(); pg.wait_for_timeout(700); both('gift'); pg.locator('#hist [data-ok]').tap(); pg.wait_for_function("() => HISTV && HISTV.id === 'is_man'", timeout=8000); pg.wait_for_timeout(1500); both('man')
    pg.locator('#hist [data-k=ask]').tap(); pg.wait_for_timeout(700); both('ask'); pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(1800); ok(pg.evaluate("() => HISTV && HISTV.id === 'is_man' && !document.querySelector('#hist [data-k=ask]')"), '물은 뒤에는 셋 가운데 고른다'); both('man2')
    pg.locator('#hist [data-k=join]').tap(); pg.wait_for_timeout(700); both('join'); pg.locator('#hist [data-ok]').tap(); pg.wait_for_timeout(1200); ok(pg.evaluate("() => !HISTV && offByName('아론').f === G.player && !histAsk()"), '아론이 신하가 되고 장면이 닫힌다')
    print('4. 무장 창 · 기록'); close_all(pg)
    for w, h in ((412, 915), (360, 740)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(300); pg.evaluate("() => { showOfficer(offByName('아론')); }"); pg.wait_for_timeout(1200); ok(not pg.evaluate(OVER, '#modal'), '%d 폭: 아론의 창 %s' % (w, pg.evaluate(OVER, '#modal'))); B.shot(pg, '4_aron_%d' % w, 200); close_all(pg)
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.evaluate("() => { showChron(); }"); pg.wait_for_timeout(1500); ok(pg.evaluate("() => { var N = chronNear(), n = 0; for (var i = 0; i < NHEX; i++) if (ISLE[i] && i % 2 && !((i / W | 0) % 2) && N.a[((i / W | 0) / 2) * N.w + ((i % W) - 1) / 2] !== 255) n++; return n; }") == 0, '기록의 지도에서 섬은 누구의 빛깔도 아니다'); B.shot(pg, '4_chron', 200); close_all(pg); pg.evaluate("() => { clearSel(); }"); B.shot(pg, '4_mini', 300)
    s = pg.evaluate("() => { saveGame(); return invariants ? 1 : 0; }") if pg.evaluate("typeof invariants") != 'undefined' else 1
    print('  페이지 오류', [e for e in B.errors if 'favicon' not in e][:4])
    ok(not [e for e in B.errors if e.startswith('pageerror')], '페이지 오류 없음')
B.run(steps)
print('\n%s' % ('모두 통과' if not fails else '실패 %d: %s' % (len(fails), fails[:4]))); sys.exit(1 if fails else 0)
