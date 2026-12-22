# v0.45 — 화면으로 확인: 물과 배 · 교주(95 · 103)
#   1 남쪽까지 넓어진 지도(조각 88장 · 나루 · 작은 지도 · 남쪽 끝)   2 물에 들면 배, 뭍에 오르면 병사   3 출진의 배 고르기   4 배 만들기   5 물 위의 부대 창 · 전법 · 결과의 말
#   6 수군 적성(무장 창 · 목록)   7 도움말   8 0.44 의 저장을 열면 새 땅이 붙는다   — 412 · 360 폭에서 글이 넘치지 않는지
#   python3 tests/d63.py          찍은 그림은 tests/shots63/
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots63'); os.makedirs(B.SHOTS, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
def close_all(pg): pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); if (typeof endqHide === "function") endqHide(); clearSel(); }'); pg.wait_for_timeout(200)
OVER = '''(sel) => { var out = [], R = document.querySelector(sel); if (!R) return ['없음']; [].forEach.call(R.querySelectorAll('b, small, span, button, p, h2, h3, i'), function (q) { if (q.clientWidth && q.scrollWidth > q.clientWidth + 2 && !/^(ski|nm)$/.test(q.className) && getComputedStyle(q).overflowX !== 'auto' && getComputedStyle(q).display !== 'inline') out.push((q.className || q.tagName) + ':' + q.textContent.slice(0, 14)); });
  if (document.documentElement.scrollWidth > innerWidth + 1) out.push('화면 가로 넘침'); return out.slice(0, 6); }'''
LOOK = '(n, z, dy) => { var b = G.bases[baseByName(n)], p = hexCenter(b.c, b.r); cam.x = p[0]; cam.y = p[1] + (dy || 0); cam.z = z; clampCam(); requestDraw(); return [cam.x, cam.y]; }'
def look(pg, n, z=1.0, dy=1): pg.evaluate("(a) => (%s)(a[0], a[1], a[2])" % LOOK, [n, z, dy]); pg.wait_for_timeout(900)
def steps(pg):
    B.start(pg, 0); close_all(pg); ok(pg.evaluate('GAME_VERSION') == B.VER, '판 번호 %s' % pg.evaluate('GAME_VERSION'))
    print('1. 지도')
    a = pg.evaluate("() => ({ b: G.bases.length, c: G.bases.filter(function (b) { return b.kind === 'city'; }).length, docks: (R3.docks || []).length, dock: !!TEX.dock, mini: [$('mini').clientWidth, $('mini').clientHeight], H: H })")
    ok(a['b'] == 53 and a['c'] == 46 and a['docks'] == 20 and a['dock'] and a['H'] == 282, '거점 53(도시 46) · 나루 그림 20곳: %s' % json.dumps(a)); ok(abs(a['mini'][1] / a['mini'][0] - 236 / 212) < 0.03, '작은 지도의 비율이 지도와 같다')
    for n in ('교지', '남해', '창오'):
        look(pg, n); s = pg.evaluate("(n) => { var b = G.bases[baseByName(n)]; jumpTo(b.c, b.r, 1, 0, 1); applyCam(); return onScreen(b.c, b.r, 0); }", n); pg.wait_for_timeout(700)
        ok(s, '%s 을(를) 화면 안에 둘 수 있다' % n); B.shot(pg, '1_%s' % n, 300)
    look(pg, '강릉'); B.shot(pg, '1_river', 300)
    print('2. 물에 들면 배')
    pg.evaluate("""() => { var f = G.player, os = G.officers.filter(function (o) { return o.f === f && o.st === 'active' && !o.unit && G.factions[f].lord !== o.id; }).slice(0, 3), L = MAPDATA.wn['운몽택'].filter(function (k) { return WTR[k] && !UAT[k]; }), shore = -1, land = -1;
      for (var i = 0; i < L.length && shore < 0; i++) for (var d = 0; d < 6; d++) { var z = NBR[L[i] * 6 + d]; if (z >= 0 && TCH[z] === 112 && BAT[z] === undefined && !UAT[z]) { shore = L[i]; land = z; break; } }
      window.MKU = function (k, type, ship, o, n) { var u = { id: G.nextUnit++, f: o.f, c: k % W, r: (k - k % W) / W, type: type, off: [o.id], troops: n, max: n, morale: 100, food: 90000, gold: 0, cargo: null, status: null, stT: 0, done: false, moved: false, mp: 12, home: 0, ox: -1, oy: -1, omp: 0, born: 0, ai: null, dest: -1 }; if (ship) u.ship = ship; o.unit = u.id; o.loc = -1; u.mp = uMaxMp(u); addUnit(u); return u; };
      window.U1 = MKU(land, 'spear', 's3', os[0], 9000); window.SH = shore; window.LD = land; syncScene(); var p = hexCenter(U1.c, U1.r); cam.x = p[0]; cam.y = p[1] + 1; cam.z = 1.2; clampCam(); requestDraw(); }"""); pg.wait_for_timeout(900)
    key = "() => { var R = R3.units[U1.id]; return R && R.sol ? R.sol.key : null; }"
    a0 = pg.evaluate(key); B.shot(pg, '2_land', 200); pg.evaluate("() => { selectUnit(U1); }"); pg.wait_for_timeout(500)
    r = pg.evaluate("() => { var rc = unitReach(U1); return [rc.cost[SH], rc.stop[SH]]; }"); pg.evaluate("() => { UI.reach = unitReach(U1); if (typeof doMove === 'function') doMove(U1, SH % W, (SH - SH % W) / W); else { unitMove(U1, SH % W, (SH - SH % W) / W, UI.reach); syncScene(); } }"); pg.wait_for_timeout(2600)
    a1 = pg.evaluate(key); B.shot(pg, '2_water', 200); ok(a0 and not str(a0).startswith('ship') and str(a1).startswith('ship3'), '뭍에서는 %s, 물에서는 %s (드는 이동력 %s)' % (a0, a1, r[0]))
    print('5. 물 위의 부대')
    pg.evaluate("() => { var e = G.officers.filter(function (o) { return o.f >= 0 && o.f !== G.player && o.st === 'active' && !o.unit && G.factions[o.f].lord !== o.id; })[0], k = -1; for (var d = 0; d < 6; d++) { var z = NBR[SH * 6 + d]; if (z >= 0 && WTR[z] && !UAT[z]) { k = z; break; } } window.U2 = MKU(k, 'cav', 's2', e, 6000); G.peace.until = 0; U1.done = false; U1.mp = 0; syncScene(); clearSel(); selectUnit(U1); requestDraw(); }"); pg.wait_for_timeout(700)
    t = pg.evaluate("() => $('sheet').innerText.replace(/\\n+/g, ' | ')"); print('     ', t[:260]); ok('누선' in t and '수군 적성' in t and '운몽택' in t, '부대 창: 물의 이름 · 배 · 수군 적성'); ok(not pg.evaluate(OVER, '#sheet'), '넘치는 글 없음 %s' % pg.evaluate(OVER, '#sheet')); B.shot(pg, '5_unit', 100)
    t = pg.evaluate("() => { var e = attackExpect(U1, U2); return [Math.round(e.dealt), Math.round(e.recv), tacAll(U1).map(function (t) { return t.name; }).join(), tacWhy(U2, TACTICS.ship[1])]; }"); print('     ', t); ok(t[2] == '화선,충각,접현', '전법 목록이 배의 전법으로 바뀐다')
    pg.evaluate("() => { showTacticInfo(U1, U2); }"); pg.wait_for_timeout(700); t = pg.evaluate("() => $('modal').innerText.replace(/\\n+/g, ' | ')"); print('     ', t[:420]); ok('화선' in t and '충각' in t and '접현' in t and '수군' in t, '전법 창: 배의 전법 셋'); ok(not pg.evaluate(OVER, '#modal'), '넘치는 글 없음 %s' % pg.evaluate(OVER, '#modal')); B.shot(pg, '5_tac', 100); close_all(pg)
    print('3 · 4. 출진 · 생산')
    z = pg.evaluate("""() => { var b = G.bases.filter(function (x) { return x.kind === 'city' && isPort(x) && x.owner !== G.player && x.owner >= 0; })[0], me = G.bases.filter(function (x) { return x.owner === G.player && x.kind === 'city' && idleOfficers(x).length > 3; })[0], o0 = b.owner; b.owner = G.player; idleOfficers(me).slice(0, 4).forEach(function (o) { o.loc = b.id; }); b.gold = 9000; b.troops = 20000; b.food = 90000; b.w.spear = 20000; b.w.s2 = 1; delete b.w.s3; b.plots[3].fac = { t: 'workshop', lv: 1, done: true, prog: 0, need: 0, rate: 0, hp: FAC_HP }; G.factions[G.player].ap = 200; window.PB = b; refreshHud(); syncScene(); selectBase(b); return b.n; }"""); pg.wait_for_timeout(500); print('      성:', z)
    for w, h in ((412, 915), (360, 740)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(400)
        pg.evaluate("() => { flowDeploy(PB); }")
        pg.wait_for_timeout(900); t = pg.evaluate("() => { var q = document.querySelectorAll('[data-a=\"ship\"]'); return [].map.call(q, function (x) { return x.innerText.replace(/\\n/g, ' ') + (x.classList.contains('off') ? '(꺼짐)' : '') + (x.classList.contains('on') ? '(고름)' : ''); }); }"); print('     ', w, t)
        ok(len(t) == 3 and '늘 있음' in t[0] and '고름' in t[0] and '1무리' in t[1] and '꺼짐' in t[2], '배 셋: 주가는 늘, 몽충 1무리, 누선은 없음'); o = pg.evaluate(OVER, '#modal') if pg.evaluate("!!$('modal')") else pg.evaluate(OVER, 'body'); ok(not o, '%d 폭: 넘치는 글 없음 %s' % (w, o))
        pg.evaluate("() => { var q = document.querySelectorAll('[data-a=\"ship\"]')[1]; q.scrollIntoView({ block: 'center' }); q.click(); }"); pg.wait_for_timeout(400); ok(pg.evaluate("() => document.querySelectorAll('[data-a=\"ship\"]')[1].classList.contains('on')"), '몽충을 고른다'); B.shot(pg, '3_deploy_%d' % w, 100); close_all(pg)
        pg.evaluate("() => { flowProduce(PB); }")
        pg.wait_for_timeout(700); B.shot(pg, '4_make_%d' % w, 100); t = pg.evaluate("() => document.body.innerText"); ok('몽충' in t and '누선' in t, '생산 창에 몽충 · 누선'); close_all(pg)
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(300)
    print('6. 수군 적성')
    for w, h in ((412, 915), (360, 740)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(300); pg.evaluate("() => { var o = offByName('감녕') && offByName('감녕').st !== 'hidden' ? offByName('감녕') : offByName('조조'); showOfficer(o); }"); pg.wait_for_timeout(700)
        a = pg.evaluate("() => { var q = document.querySelectorAll('.apt > div'), r = [].map.call(q, function (x) { var b = x.getBoundingClientRect(); return [x.innerText.replace(/\\n/g, ''), Math.round(b.left), Math.round(b.right), Math.round(b.top)]; }); return r; }"); print('     ', w, a); ok(len(a) == 6 and a[5][2] <= w and len(set(x[3] for x in a)) == 1, '%d 폭: 여섯 적성이 한 줄에' % w); B.shot(pg, '6_off_%d' % w, 100); close_all(pg)
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(300)
    print('7. 도움말')
    pg.evaluate("() => { showHelp(); }")
    pg.wait_for_timeout(700); t = pg.evaluate("() => $('modal').textContent"); ok('물과 배' in t and '수군 적성' in t and '접현' in t, '도움말에 물과 배'); pg.evaluate("() => { var h = [].filter.call(document.querySelectorAll('h3'), function (x) { return /물과 배/.test(x.textContent); })[0]; if (h) h.scrollIntoView(); }"); B.shot(pg, '7_help', 200); close_all(pg)
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_FILE_NOT_FOUND' not in e and '404' not in e and 'no longer repeat' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails)
sys.exit(1 if fails or errs else 0)
