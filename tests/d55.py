# v0.38 — 화면으로 확인한다.          python3 tests/d55.py      찍은 그림은 tests/shots55/
#   53 시설 레벨 올리기: 갈래마다의 값 · 정치 조건 · 못 올리는 까닭 · 담당 고르기 · 도움말
#   54 AI 의 진 · 망루: 가까이에서 지으면 비추고 기록에 적는다 · 남의 진 · 망루가 지도에 그려진다 · 남의 망루를 칠 수 있다 · 차례를 넘겨도 멈추지 않는다
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots55')
os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel
def dtap(pg, sel, nth=0):
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000)
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(280)
def close_all(pg):
    pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); }'); pg.wait_for_timeout(150)
def tab(pg, v):
    pg.evaluate('() => { if (!SHEET || SHEET.home) selectBase(X.A); }'); pg.wait_for_timeout(120)
    tapsel(pg, '#sheet .tabs button[data-v=%s]' % v); pg.wait_for_timeout(300)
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
  // v0.39(61): 레벨 올리기의 값은 0.37 의 것으로 돌아갔다 — 여기서는 0.38 의 값을 넣어, 갈래마다의 값 · 정치 조건을 보여 주는 화면의 틀이 살아 있는지를 본다(지금의 값은 tests/d56.py)
  UP_K = { cost: { def: [0, 1500, 4000], market: [0, 3000, 8000], farm: [0, 3000, 8000] }, build: { def: [0, 1000, 2000], market: [0, 2000, 4000], farm: [0, 2000, 4000] }, pol: { def: [0, 0, 0], market: [0, 70, 85], farm: [0, 70, 85] }, aiKeep: 5000 };
  window.X = {}; X.A = facCities(G.player)[0]; var A = X.A;
  function fac(b, t, lv, at) { var p = b.plots[at]; p.fac = { t: t, lv: lv || 1, done: true, hp: FAC_HP }; return at; }
  A.plots.forEach(function (p) { p.fac = null; });
  X.mk = fac(A, 'market', 1, 0); X.fm = fac(A, 'farm', 2, 1); X.bk = fac(A, 'barracks', 1, 2); X.sm = fac(A, 'smithy', 2, 3); X.ws = fac(A, 'workshop', 1, 4);
  A.gold = 40000; A.food = 900000; A.order = 90; G.factions[G.player].ap = 900; if (G.peace) G.peace.until = 0; G.pacts = (G.pacts || []).filter(function () { return false; });
  X.os = baseOfficers(A).filter(function (o) { return !isLord(o); }); X.os.forEach(function (o, i) { o.acted = false; o.job = null; o.pol = 40 + i; }); off(G.factions[G.player].lord).pol = 30;
  X.E = G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player && b.kind === 'city' && idleOfficers(b).length >= 4; })[0];
  X.free = function (c, r) { var k = K(c, r); return inMap(c, r) && BAT[k] === undefined && !UAT[k] && !PAT[k] && ZONE[k] < 0; };
  X.field = function (n) { for (var r = 90; r < H - 12; r++) for (var c = 140; c < W - 12; c++) { var good = true; for (var dr = -n; dr <= n && good; dr++) for (var dc = -n; dc <= n && good; dc++) if (terr(c + dc, r + dr) !== 'p' || !X.free(c + dc, r + dr)) good = false; if (good) return [c, r]; }
    for (r = 12; r < H - 12; r++) for (c = 12; c < W - 12; c++) { good = true; for (dr = -n; dr <= n && good; dr++) for (dc = -n; dc <= n && good; dc++) if (terr(c + dc, r + dr) !== 'p' || !X.free(c + dc, r + dr)) good = false; if (good) return [c, r]; } return null; };
  X.mkU = function (b, type, troops, c, r, gold) { b.troops = 900000; b.food = 9000000; b.gold = Math.max(b.gold, 20000); for (var k in b.w) b.w[k] = 900000; G.factions[b.owner].ap = 900;
    var o = idleOfficers(b).filter(function (x) { return !isLord(x); })[0], res = cmdDeploy(b, { type: 'sword', ids: [o.id], troops: 1000, food: 6000, gold: gold || 0 }); if (!res.ok) return -1;
    var u = res.unit; u.born = -9; u.done = false; u.type = type; u.troops = troops; u.max = troops; u.morale = 80; off(u.off[0]).sk = ''; placeUnit(u, c, r); u.mp = uMaxMp(u); return u.id; };
  window._tt = []; var t0 = toast; toast = function (m) { _tt.push(String(m)); return t0.apply(this, arguments); };
  window._cap = []; var c0 = setCaption; setCaption = function (f, h) { _cap.push(String(h).replace(/<[^>]+>/g, '')); return c0.apply(this, arguments); };
  window._sx = []; var s0 = sfx; sfx = function (k) { _sx.push(k); return s0.apply(this, arguments); };
  clearSel(); syncScene(); jumpTo(A.c, A.r, 1.0); selectBase(A); requestDraw();
  return { K: UP_K, W: AI_WAR, WK: WAR_K, ver: GAME_VERSION, n: A.n, old: [typeof UP_COST, typeof UP_BUILD] };
}'''
FAC = '''() => ({ cmds: Array.prototype.map.call(document.querySelectorAll('#modal .cmd'), function (e) { return [e.getAttribute('data-a'), e.textContent, e.classList.contains('off')]; }), note: (document.querySelector('#modal .dlg-b .note') || {}).textContent || '', bad: Array.prototype.map.call(document.querySelectorAll('#modal .dlg-b .note b.bad'), function (e) { return e.textContent; }), h: document.querySelector('#modal .dlg-h h2').textContent })'''
def fac(pg, key):
    close_all(pg); pg.evaluate('(k) => flowFacility(X.A, X[k])', key); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(320)
    return pg.evaluate(FAC)

def steps(pg):
    B.start(pg, 0)
    close_all(pg)
    S = pg.evaluate(PREP); K = S['K']; print('  ', S['n'], S['ver'], K)
    ok(S['ver'] == B.VER and S['old'] == ['undefined', 'undefined'], '판 %s · 옛 표(UP_COST · UP_BUILD)는 없다' % S['ver'])

    print('53-1. 시장: 정치가 되는 사람이 없을 때')
    f1 = fac(pg, 'mk'); print('    ', f1['cmds'][0], '|', f1['bad'])
    ok(f1['cmds'][0][0] == 'up' and f1['cmds'][0][2] and '금 3,000' in f1['cmds'][0][1], '[레벨 올리기] 단추에 금 3,000 이 적히고, 꺼져 있다 [%s]' % f1['cmds'][0][1])
    ok('Lv2 금 3,000' in f1['note'] and 'Lv3 금 8,000' in f1['note'] and '맡는 무장의 정치 70 · 85 이상' in f1['note'] and f1['bad'] == ['정치 70 이상인 쉬는 무장이 있어야 합니다'], '풀이: 시장의 값(3,000 · 8,000)과 정치 조건(70 · 85), 못 올리는 까닭이 붉게 적힌다 %s' % f1['bad'])
    B.shot(pg, '53_market_nofit', 150)
    bad = pg.evaluate(SCAN, '#modal .dlg'); ok(not bad, '시설 창에서 낱말이 줄 사이에 끊기지 않는다 %s' % bad[:4])
    pg.evaluate('_tt.length = 0'); dtap(pg, '#modal [data-a=up]'); pg.wait_for_timeout(300)
    ok(any('정치 70 이상인 쉬는 무장' in t for t in pg.evaluate('_tt.slice()')) and '올리기' not in pg.evaluate(FAC)['h'], '꺼진 단추를 누르면 까닭을 알려 주고 담당 창은 뜨지 않는다 %s' % pg.evaluate('_tt.slice()'))

    print('53-2. 시장: 정치 72 인 사람이 생겼다')
    pg.evaluate('() => { X.os[0].pol = 72; X.os[1].pol = 65; }'); f2 = fac(pg, 'mk')
    ok(not f2['cmds'][0][2] and f2['bad'] == [], '정치 70 이 넘는 쉬는 무장이 있으면 단추가 켜진다')
    dtap(pg, '#modal [data-a=up]'); pg.wait_for_timeout(450)
    rows = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#modal .tr'), function (e) { return e.textContent.replace(/\\s+/g, ' ').trim().slice(0, 14); })''')
    names = pg.evaluate('[X.os[0].n, X.os[1].n]'); i0 = next((i for i, r in enumerate(rows) if r.startswith(names[0])), -1); i1 = next((i for i, r in enumerate(rows) if r.startswith(names[1])), -1)
    print('    ', rows[:4], names, i0, i1)
    dtap(pg, '#modal .tr', i1); pv = pg.evaluate('''() => ({ t: document.querySelector('#modal .dlg-f .pv').textContent, bad: !!document.querySelector('#modal .dlg-f .pv b.bad') })''')
    ok('Lv1 → Lv2' in pv['t'] and '금 3,000' in pv['t'] and pv['bad'] and '정치 70 이상인 무장이 한 사람은 맡아야 합니다' in pv['t'], '정치가 모자란 사람만 고르면 미리보기에 붉은 글 [%s]' % pv['t'])
    g0 = pg.evaluate('X.A.gold'); pg.evaluate('_tt.length = 0'); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(400)
    st = pg.evaluate('() => ({ up: !!X.A.plots[X.mk].fac.up, gold: X.A.gold, tt: _tt.slice() })')
    ok(not st['up'] and st['gold'] == g0 and any('정치 70 이상인 무장이 한 사람은' in t for t in st['tt']), '그대로 확인을 누르면 올리지 못한다(금은 그대로) %s' % st['tt'])
    if not pg.evaluate('!!MODAL && !!document.querySelector("#modal .tr")'): pg.evaluate('() => flowFacility(X.A, X.mk)'); pg.wait_for_timeout(300); dtap(pg, '#modal [data-a=up]'); pg.wait_for_timeout(450); dtap(pg, '#modal .tr', i1)
    dtap(pg, '#modal .tr', i0); pv2 = pg.evaluate('''() => ({ t: document.querySelector('#modal .dlg-f .pv').textContent, bad: !!document.querySelector('#modal .dlg-f .pv b.bad') })''')
    days = re.search(r'약 (\d+)일', pv2['t']); print('    ', pv2['t'])
    ok(not pv2['bad'] and '정치 70 이상 한 사람' in pv2['t'] and days and int(days.group(1)) >= 120 and '묶입니다' in pv2['t'], '정치 72 인 사람을 함께 고르면 된다 — 약 %s일(0.37 에서는 50일쯤)' % (days.group(1) if days else '?'))
    B.shot(pg, '53_pick', 150)
    dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(700); close_all(pg)
    st2 = pg.evaluate('() => { var f = X.A.plots[X.mk].fac; return { up: !!f.up, need: f.up ? f.up.need : 0, lv: f.lv, gold: X.A.gold, by: f.up ? f.up.by.length : 0 }; }')
    ok(st2['up'] and st2['need'] == K['build']['market'][1] and st2['lv'] == 1 and st2['gold'] == g0 - K['cost']['market'][1] and st2['by'] == 2, '올리기가 시작된다: 금 −3,000 · 공사량 2,000 · 두 사람이 묶인다 %s' % st2)

    print('53-3. 농장 Lv2 → Lv3(정치 85) · 병영 · 대장간')
    f3 = fac(pg, 'fm'); print('    ', f3['cmds'][0], f3['bad'])
    ok(f3['cmds'][0][2] and '금 8,000' in f3['cmds'][0][1] and f3['bad'] == ['정치 85 이상인 쉬는 무장이 있어야 합니다'], '농장 Lv3: 금 8,000 · 정치 85 인 쉬는 무장이 있어야 한다 %s' % f3['bad'])
    pg.evaluate('() => { X.os[2].pol = 85; }'); f3b = fac(pg, 'fm'); ok(not f3b['cmds'][0][2] and f3b['bad'] == [], '정치 85 인 사람이 있으면 켜진다')
    f4 = fac(pg, 'bk'); print('    ', f4['cmds'][0])
    ok(not f4['cmds'][0][2] and '금 1,500' in f4['cmds'][0][1] and 'Lv2 금 1,500' in f4['note'] and 'Lv3 금 4,000' in f4['note'] and '정치' not in f4['note'].split('옆의 시설')[0], '병영: 금 1,500 · 4,000, 정치 조건은 없다 [%s]' % f4['cmds'][0][1])
    f5 = fac(pg, 'sm'); ok('금 4,000' in f5['cmds'][0][1] and not f5['cmds'][0][2], '대장간 Lv2 → Lv3: 금 4,000 [%s]' % f5['cmds'][0][1])
    B.shot(pg, '53_smithy', 150)
    pg.evaluate('() => { X.A.gold = 3999; }'); f6 = fac(pg, 'sm'); ok(f6['cmds'][0][2] and f6['bad'] == ['금이 부족합니다 (4,000 필요)'], '금이 모자라면 그 까닭이 적힌다 %s' % f6['bad'])
    pg.evaluate('() => { X.A.gold = 40000; }'); close_all(pg)
    pg.evaluate('() => { selectBase(X.A); }'); tab(pg, 'fac')
    rr = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#sheet .row[data-a=plot]'), function (e) { return [+e.getAttribute('data-v'), e.textContent.replace(/\\s+/g, ' ')]; })''')
    def row(k): i = pg.evaluate('X.' + k); return next((r[1] for r in rr if r[0] == i), '')
    print('    ', [r[1][:30] for r in rr])
    ok('올릴 수 있음' in row('bk') and '올릴 수 있음' in row('fm') and '올릴 수 있음' not in row('ws') and '올릴 수 있음' not in row('mk'), '건설 탭: 올릴 수 있는 시설(병영 · 정치 85 가 생긴 농장)에만 표시가 붙는다(올리는 중인 시장 · 레벨이 없는 공방은 아니다)')
    pg.evaluate('() => { X.os[2].pol = 60; refreshSheet(); }'); pg.wait_for_timeout(200)
    rr = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#sheet .row[data-a=plot]'), function (e) { return [+e.getAttribute('data-v'), e.textContent.replace(/\\s+/g, ' ')]; })''')
    ok('올릴 수 있음' not in row('fm') and '올릴 수 있음' in row('bk'), '정치 85 인 사람이 없어지면 농장의 표시가 사라진다')
    B.shot(pg, '53_tab', 150)

    print('54-1. 가까이에서 AI 가 망루를 세운다')
    close_all(pg)
    w1 = pg.evaluate('''async () => { G.units.slice().forEach(function (u) { u.off.forEach(function (k) { off(k).unit = null; off(k).acted = false; }); removeUnit(u); }); (G.works || []).slice().forEach(function (w) { workRemove(w); }); EVQ.length = 0;
      var F = X.field(5); X.F = F; X.me = X.mkU(X.A, 'spear', 5000, F[0] + 3, F[1]); X.foe = X.mkU(X.E, 'spear', 5000, F[0], F[1], 700); var u = UMAP[X.foe]; u.ai = { mode: 'attack', target: X.A.id };
      AI_WAR.towerP = 100; var n0 = G.log.length, r = aiFieldWork(u, 'attack'), ev = EVQ.filter(function (q) { return q.t === 'work'; })[0], w = worksOf(X.E.owner, 'tower')[0];
      var out = { r: r, ev: ev ? [ev.kind, ev.n, evClass(ev)] : null, log: G.log.slice(n0).map(function (l) { return l.t; }), gold: u.gold, done: u.done, at: w ? [w.c, w.r] : null, d: w ? hdist(w.c, w.r, UMAP[X.me].c, UMAP[X.me].r) : -1 };
      jumpTo(F[0], F[1], 1.5); window._pe = []; _cap.length = 0; _sx.length = 0; clearSel(); hideSheet(); UI.play = { skip: false, rest: [], ans: [], cp: 0 }; $('app').classList.add('playing');
      presentEvent(ev, function () { _pe.push('work'); });
      await new Promise(function (r2) { setTimeout(r2, 500); }); out.cap = _cap.slice(); out.sp = !!(w && R3.works[w.id] && R3.works[w.id].sp.visible);
      for (var i = 0; i < 60 && !_pe.length; i++) await new Promise(function (r2) { setTimeout(r2, 100); });
      out.pe = _pe.slice(); out.sx = _sx.slice(); return out; }''')
    print('    ', w1)
    B.shot(pg, '54_tower', 200)
    pg.evaluate('''() => { UI.play = null; $('app').classList.remove('playing'); talkHide(); showHome(); }''')
    ok(w1['r'] and w1['ev'] and w1['ev'][0] == 'tower' and w1['ev'][2] == 1 and w1['gold'] == 300 and w1['done'] and w1['d'] == 2, '적 부대(금 700)가 내 부대 3칸 앞에서 망루를 세운다 — 내 쪽 옆 칸, 금 −400')
    ok(any('망루를 세움' in l for l in w1['log']) and any('망루를 세웁니다' in c for c in w1['cap']) and w1['sp'] and 'hammer' in w1['sx'] and w1['pe'] == ['work'], '기록에 적히고, 그 칸을 비추며 알린다(지도에 망루가 그려진다) [%s]' % (w1['cap'][-1] if w1['cap'] else ''))

    print('54-2. 남의 망루를 친다 · 남의 진에 들어선다')
    a1 = pg.evaluate('''() => { var u = UMAP[X.me], w = worksOf(X.E.owner, 'tower')[0]; placeUnit(u, w.c + 1, w.r); if (hdist(u.c, u.r, w.c, w.r) !== 1) { var nb = nbrs(w.c, w.r).filter(function (q) { return X.free(q[0], q[1]) && !WAT[K(q[0], q[1])]; })[0]; placeUnit(u, nb[0], nb[1]); }
      u.done = false; syncScene(); var ts = attackTargets(u).filter(function (t) { return t.kind === 'work'; }), hp0 = w.hp, r = ts.length ? unitAttack(u, ts[0]) : null; return { n: ts.length, ok: r && r.ok, hp: [hp0, w.hp], left: worksOf(X.E.owner, 'tower').length }; }''')
    ok(a1['n'] == 1 and a1['ok'] and (a1['hp'][1] < a1['hp'][0] or a1['left'] == 0), '옆 칸에서 남의 망루를 칠 수 있다(내구 %s → %s)' % (a1['hp'][0], a1['hp'][1]))
    c1 = pg.evaluate('''() => { var e = UMAP[X.foe], u = UMAP[X.me]; e.done = false; e.gold = 700; e.food = 900000; e.status = null; AI_WAR.campP = 100; EVQ.length = 0; var s = nbrs(X.A.c, X.A.r).filter(function (q) { var k = K(q[0], q[1]), t = terr(q[0], q[1]); return !UAT[k] && BAT[k] === undefined && !PAT[k] && !WAT[k] && t !== 'm' && t !== 's' && t !== 'x' && t !== 'w'; })[0];
      placeUnit(e, s[0], s[1]); X.A.troops = 6000; X.A.dur = X.A.maxDur; e.ai = { mode: 'attack', target: X.A.id }; var d0 = X.A.dur; aiUnitAct(e); var cp = worksOf(X.E.owner, 'camp')[0];
      var out = { camp: !!cp, on: cp ? (cp.c === e.c && cp.r === e.r) : false, gold: e.gold, hit: X.A.dur < d0, ev: EVQ.filter(function (q) { return q.t === 'work' && q.kind === 'camp'; }).length, def: campOf(e) ? 1 : 0 };
      syncScene(); out.sp = !!(cp && R3.works[cp.id] && R3.works[cp.id].sp.visible); jumpTo(X.A.c, X.A.r, 1.4); return out; }''')
    print('    ', c1)
    ok(c1['camp'] and c1['on'] and c1['gold'] == 400 and not c1['hit'] and c1['ev'] == 1 and c1['def'] == 1 and c1['sp'], '내 성 앞에 이른 적 부대가 치기 전에 진을 친다(금 −300 · 그 턴은 치지 않는다 · 지도에 그려지고 알린다)')
    B.shot(pg, '54_camp', 400)
    c2 = pg.evaluate('''() => { var e = UMAP[X.foe], u = UMAP[X.me], cp = worksOf(X.E.owner, 'camp')[0], c0 = cp.c, r0 = cp.r; placeUnit(e, X.F[0], X.F[1]); var nb = nbrs(c0, r0).filter(function (q) { var k = K(q[0], q[1]), t = terr(q[0], q[1]); return !UAT[k] && BAT[k] === undefined && !PAT[k] && !WAT[k] && t !== 'm' && t !== 's' && t !== 'x' && t !== 'w'; })[0]; placeUnit(u, nb[0], nb[1]); u.done = false; u.moved = false; u.mp = uMaxMp(u);
      var rc = unitReach(u), can = !!rc.stop[K(c0, r0)], res = can ? unitMove(u, c0, r0, rc) : null; return { can: can, ok: res && res.ok, razed: res ? res.razed : null, left: worksOf(X.E.owner, 'camp').length }; }''')
    ok(c2['can'] and c2['ok'] and c2['left'] == 0, '비어 있는 남의 진에 내 부대가 들어서면 진이 사라진다 %s' % c2)

    print('54-3. 차례를 넘긴다(적의 진 · 망루가 있는 채로)')
    pg.evaluate('''() => { var e = UMAP[X.foe]; e.done = false; e.gold = 700; placeUnit(e, X.F[0], X.F[1]); placeUnit(UMAP[X.me], X.F[0] + 3, X.F[1]); e.ai = { mode: 'attack', target: X.A.id }; workAdd('camp', X.E.owner, X.F[0] - 2, X.F[1]); syncScene(); clearSel(); showHome(); UI.play = null; }''')
    t0 = pg.evaluate('G.turn'); tapsel(pg, '#btnEnd'); pg.wait_for_timeout(300)
    for i in range(480):
        if pg.evaluate('G.turn') > t0 and not pg.evaluate('!!UI.play || !!UI.busy'): break
        pg.evaluate('() => { if (MODAL) closeDialog(); else if (UI.play && UI.play.wake) UI.play.wake(); }')
        pg.wait_for_timeout(500)
    pg.wait_for_timeout(600)
    if pg.evaluate('!!MODAL'): pg.evaluate('() => closeDialog()')
    e3 = pg.evaluate('() => ({ turn: G.turn, play: !!UI.play, works: (G.works || []).map(function (w) { return w.t + ":" + w.f; }), tw: Object.keys(R3.works).length })')
    print('    ', e3)
    ok(e3['turn'] == t0 + 1 and not e3['play'], '다음 차례로 넘어간다(턴 %d → %d)' % (t0, e3['turn']))
    ok(e3['tw'] == len(e3['works']), '지도에 그려진 진 · 망루의 수가 판의 것과 같다(%d)' % e3['tw'])

    print('도움말')
    hp = pg.evaluate('''() => { var d = document.createElement('div'); d.innerHTML = HELP_HTML; var t = d.textContent; return { up: t.indexOf('레벨 올리기는 어느 시설이나 Lv2 금 400 · Lv3 금 800') >= 0 && t.indexOf('0.39 에서 전으로 되돌렸습니다') >= 0, war: t.indexOf('다른 세력도 진과 망루를 씁니다') >= 0 && t.indexOf('내 군단은 진 · 망루를 짓지 않습니다') >= 0, ver: GAME_VERSION }; }''')
    ok(hp['up'] and hp['war'], '도움말에 새 값 · 조건과 "다른 세력도 진과 망루를 씁니다"가 적혀 있다 %s' % hp)
    for wv in (360, 412):
        pg.set_viewport_size({'width': wv, 'height': 800}); pg.wait_for_timeout(250); close_all(pg)
        pg.evaluate('() => { X.os.forEach(function (o) { o.pol = 40; }); flowFacility(X.A, X.fm); }'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(300)
        bad = pg.evaluate(SCAN, '#modal .dlg'); ok(not bad, '폭 %d: 시설 창(붉은 까닭까지)에서 낱말이 끊기지 않는다 %s' % (wv, bad[:4]))
        if wv == 360: B.shot(pg, '53_small', 150)
    close_all(pg)

if __name__ == '__main__':
    B.run(steps, 390, 844, 1)
    errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'bgm/' not in e and '404' not in e]
    print('console errors:', errs[:5])
    print('\nFAILS %d %s' % (len(fails), json.dumps(fails, ensure_ascii=False)))
    sys.exit(1 if fails or errs else 0)
