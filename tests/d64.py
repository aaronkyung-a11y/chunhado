# v0.46 — 화면으로 확인: 전투의 장면(99)
#   1 내가 큰 부대를 무너뜨리면(기병) 장면 → 누르면 곧바로 결과로   2 성을 떨어뜨리면 장면 뒤에 함락 연출   3 열흘 재생에서 내 부대가 무너질 때   4 재생에서 내 성을 잃을 때
#   5 메뉴에서 끄기   6 영상을 받지 못하면 조용히 넘어간다   7 끝까지 두면 저절로 걷힌다
#   영상은 판 옆의 video/ 에서 읽으므로 앱판(dist/pwa/)으로 본다.   python3 tests/d64.py          찍은 그림은 tests/shots64/
import sys, os, json
os.environ['VIDEO'] = 'true'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['WARF'] = 'true'
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots64'); os.makedirs(B.SHOTS, exist_ok=True)
B.URL = 'file://' + os.path.join(B.ROOT, '..', 'dist', 'pwa', 'index.html')
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
CINE = '''() => { var b = $('cine'), v = b.querySelector('video'), t = b.querySelector('.cn-tx'), p = b.querySelector('.cn-por'); return { cls: b.className, on: CINE.on, name: CINE.name, cap: t && t.querySelector('b') ? t.querySelector('b').textContent : '', sub: t && t.querySelector('span') ? t.querySelector('span').textContent : '',
  f: v ? v.style.filter : '', t: v ? v.currentTime : -1, w: v ? v.videoWidth : 0, por: p ? p.innerText.trim() : '', pw: p && p.querySelector('img') ? p.querySelector('img').naturalWidth : 0, busy: !!UI.busy, play: !!UI.play, over: t ? [].some.call(t.children, function (q) { return q.scrollWidth > innerWidth + 8; }) : false }; }'''
def close_all(pg): pg.evaluate('() => { cineSkip(); for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); if (typeof endqHide === "function") endqHide(); clearSel(); }'); pg.wait_for_timeout(500)
def waitcine(pg, ms=9000):
    try: pg.wait_for_function("() => CINE.on && /^war_/.test(CINE.name) && $('cine').classList.contains('play')", timeout=ms); return True
    except Exception: return False
SET = '''(o) => { newGame(0, 7, '207'); G.peace.until = 0; EVQ = []; DEADQ = []; WARF.last = {}; WARF.n = 0; WARF.turn = -1; G.turn = 30; G.units.slice().forEach(removeUnit); G.officers.forEach(function (x) { x.unit = null; });
  window.MKU = function (k, type, name, n, max) { var o = offByName(name); var u = { id: G.nextUnit++, f: o.f, c: k % W, r: (k - k % W) / W, type: type, off: [o.id], troops: n, max: max || n, morale: 100, food: 90000, gold: 0, cargo: null, status: null, stT: 0, done: false, moved: false, mp: 0, home: 0, ox: -1, oy: -1, omp: 0, born: 0, ai: null, dest: -1 }; o.unit = u.id; o.st = 'active'; u.mp = uMaxMp(u); addUnit(u); return u; };
  window.SPOT = (function () { for (var r = 60; r < H - 60; r++) for (var c = 60; c < W - 40; c++) { var good = true; for (var dr = -3; dr <= 3 && good; dr++) for (var dc = -3; dc <= 3 && good; dc++) { var k = K(c + dc, r + dr); if (TCH[k] !== 112 || BAT[k] !== undefined || PAT[k] || G.bases.some(function (b) { return hdist(b.c, b.r, c + dc, r + dr) < 6; })) good = false; } if (good) return K(c, r); } })(); refreshHud(); }'''
def base(pg): close_all(pg); pg.evaluate(SET); pg.evaluate("() => { $('title').classList.add('off'); UI.pspeed = 1; syncScene(); }"); pg.wait_for_timeout(300)
def steps(pg):
    pg.evaluate('() => { lsSet("chunhado_intro", "1"); }'); B.start(pg, 0); close_all(pg); ok(pg.evaluate('GAME_VERSION') == B.VER, '판 번호 %s' % pg.evaluate('GAME_VERSION'))
    print('1. 큰 부대를 무너뜨리다')
    base(pg); pg.evaluate("() => { var a = MKU(SPOT, 'cav', '장료', 9000), d = MKU(NBR[SPOT * 6], 'spear', '황조', 40, 9000); syncScene(); selectUnit(a); UI.target = { kind: 'unit', u: d, c: d.c, r: d.r }; doAct({ kind: 'attack' }); }")
    ok(waitcine(pg), '장면이 돈다'); pg.wait_for_timeout(1200); pg.evaluate("() => { $('cine').querySelector('video').pause(); }"); c = pg.evaluate(CINE); print('     ', c); B.shot(pg, '1_cav', 50)
    ok(c['name'] == 'war_cav' and c['cap'] == '황조대 궤멸' and '장료가' in c['sub'] and 'hue-rotate' in c['f'] and c['w'] == 608 and c['pw'] > 50 and c['por'] == '장료' and not c['over'], '기병의 장면 · 글 · 장수의 얼굴 · 깃발은 우리 세력의 빛깔')
    pg.touchscreen.tap(200, 420); pg.wait_for_timeout(500); z = pg.evaluate("() => [CINE.on, !!UI.busy, $('toast').textContent, G.units.length]"); print('     ', z); ok(not z[0] and not z[1] and '궤멸' in z[2] and z[3] == 1, '누르면 곧바로 결과로'); pg.wait_for_timeout(600); B.shot(pg, '1_after', 100)
    print('2. 성을 떨어뜨리다')
    for who, ty, kind in (('조인', 'spear', 'war_wall'), ('장합', 'ram', 'war_gate')):
        base(pg); pg.evaluate("([n, ty]) => { var b = G.bases[baseByName('강릉')], q = nbrs(b.c, b.r).filter(function (x) { var k = K(x[0], x[1]); return MC[0][k] < 99 && !UAT[k] && !WTR[k]; })[0]; b.troops = 1; b.dur = 1; b.gold = 0; window.TB = b; var a = MKU(K(q[0], q[1]), ty, n, 9000); syncScene(); selectUnit(a); UI.target = { kind: 'base', b: b, c: b.c, r: b.r }; doAct({ kind: 'attack' }); }", [who, ty])
        g = waitcine(pg); pg.wait_for_timeout(1500); c = pg.evaluate(CINE); print('     ', c); B.shot(pg, '2_%s' % kind, 50); ok(g and c['name'] == kind and c['cap'] == '강릉 함락' and who in c['sub'], '%s: %s — %s' % (kind, c['cap'], c['sub']))
        pg.touchscreen.tap(200, 420); pg.wait_for_timeout(900); ok(pg.evaluate("() => TB.owner === G.player && !UI.busy"), '성은 우리 것이고 화면은 풀렸다')
    print('3. 재생에서 내 부대가 무너지다')
    base(pg); pg.evaluate("() => { var d = MKU(SPOT, 'spear', '장료', 30, 9000); for (var i = 0; i < 3; i++) { var u = MKU(NBR[SPOT * 6 + i * 2], 'halberd', ['황조', '문빙', '채모'][i], 9000); u.ai = { mode: 'attack', target: baseByName('허창'), home: u.home }; } syncScene(); clearSel(); doEndTurn(); if ($('endq').classList.contains('on')) doEndTurn(); }")
    g = waitcine(pg, 60000); pg.wait_for_timeout(1500); c = pg.evaluate(CINE); print('     ', c); B.shot(pg, '3_rout', 50); ok(g and c['name'] == 'war_rout' and c['cap'] == '장료대 궤멸' and c['play'] and c['f'] == '', '재생 사이에 장면이 나온다: %s' % c['sub'])
    pg.wait_for_function("() => !CINE.on", timeout=9000); pg.wait_for_timeout(300); print('      저절로 걷힘', pg.evaluate("() => [$('cine').className, !!UI.play]")); pg.evaluate("() => { if ($('plSkip')) $('plSkip').click(); }"); pg.wait_for_function("() => !UI.play", timeout=90000); ok(True, '7. 끝까지 두면 저절로 걷히고 재생이 이어진다')
    print('4. 내 성을 잃다')
    base(pg); pg.evaluate("() => { var b = G.bases.filter(function (x) { return x.owner === G.player && x.kind === 'city'; })[3]; b.troops = 10; b.dur = 1; baseOfficers(b).forEach(function (o) { o.loc = G.bases[baseByName('업')].id; }); window.TB = b; var q = nbrs(b.c, b.r).filter(function (x) { var k = K(x[0], x[1]); return MC[0][k] < 99 && !UAT[k]; }).slice(0, 3); q.forEach(function (x, i) { var u = MKU(K(x[0], x[1]), 'spear', ['황조', '문빙', '채모'][i], 9000); u.ai = { mode: 'attack', target: b.id, home: u.home }; }); syncScene(); clearSel(); doEndTurn(); if ($('endq').classList.contains('on')) doEndTurn(); }")
    g = waitcine(pg, 60000); pg.wait_for_timeout(1300); c = pg.evaluate(CINE); print('     ', c); B.shot(pg, '4_lost', 50); ok(g and c['name'] == 'war_lost' and '함락' in c['cap'] and '잃었습니다' in c['sub'], '내 성을 잃는 장면: %s — %s' % (c['cap'], c['sub']))
    pg.touchscreen.tap(200, 420); pg.wait_for_timeout(400); pg.evaluate("() => { if ($('plSkip')) $('plSkip').click(); }"); pg.wait_for_function("() => !UI.play", timeout=90000)
    print('5. 끄기'); close_all(pg); pg.wait_for_timeout(600); close_all(pg)
    pg.locator('#btnMenu').tap(); pg.wait_for_timeout(500); b = pg.locator('[data-a=warf]'); t0 = b.inner_text(); b.tap(); pg.wait_for_timeout(400); t1 = pg.locator('[data-a=warf]').inner_text(); ok('켜짐' in t0 and '꺼짐' in t1 and pg.evaluate("() => JSON.parse(localStorage.getItem('chunhado_opts')).warf === false"), '메뉴에서 끈다: %s → %s' % (t0.replace('\n', ' '), t1.replace('\n', ' '))); B.shot(pg, '5_menu', 100)
    base(pg); pg.evaluate("() => { var a = MKU(SPOT, 'cav', '장료', 9000), d = MKU(NBR[SPOT * 6], 'spear', '황조', 40, 9000); syncScene(); selectUnit(a); UI.target = { kind: 'unit', u: d, c: d.c, r: d.r }; doAct({ kind: 'attack' }); }"); ok(not waitcine(pg, 4500) and pg.evaluate("() => !UI.busy && G.units.length === 1"), '끄면 장면 없이 결과로')
    print('6. 받지 못하면'); pg.evaluate("() => { UI.warf = true; }"); pg.route('**/war_*.mp4', lambda r: r.abort())
    base(pg); pg.evaluate("() => { window.vidSet0 = vidSet; vidSet = function (v, n, bad, s) { vidSet0(v, n + '_none', bad, s); }; var a = MKU(SPOT, 'cav', '장료', 9000), d = MKU(NBR[SPOT * 6], 'spear', '황조', 40, 9000); syncScene(); selectUnit(a); UI.target = { kind: 'unit', u: d, c: d.c, r: d.r }; window.T0 = performance.now(); doAct({ kind: 'attack' }); }"); pg.wait_for_function("() => !UI.busy && !CINE.on", timeout=12000); ok(pg.evaluate("() => G.units.length === 1 && $('cine').className === ''"), '영상이 없으면 조용히 넘어간다')
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_F' not in e and '404' not in e and 'no longer repeat' not in e and 'CORS' not in e and 'manifest' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails)
sys.exit(1 if fails or errs else 0)
