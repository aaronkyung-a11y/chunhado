# v0.35 — 싸움 묶음을 화면으로 확인한다.          python3 tests/d52.py      찍은 그림은 tests/shots52/
#   43 군자금(출진 창의 금 한 줄 · 부대 창의 [군자금] → 진 · 망루 · 독려 · 징발 · 지도의 진과 망루 · 남의 망루를 친다 · 망루가 쏘는 장면)
#   24 [시설 파괴]가 없다 · 45 큰 산 너머 · 44 불길을 지난다(취소하면 되돌아온다) · 37 벽력거의 돌과 소리 · 36 연노 · 30 거드는 부대의 한마디 ·
#   41 이간에 속은 부대 · 혼란 · 위보에 걸린 부대의 차례 · 40 일기토 곡 · 42 화살 맞는 소리 · 낱말이 끊기지 않는다(360 · 390 · 412)
import sys, os, json, re, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots52')
os.makedirs(B.SHOTS, exist_ok=True)
BASE = os.path.join(B.ROOT, '..')
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel
def dtap(pg, sel, nth=0):                                # 창의 단추: 창이 그려진 지 0.3초가 지나야 눌린다
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000)
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(260)
def idle(pg, ms=400):
    pg.wait_for_function('() => !UI.busy', timeout=20000); pg.wait_for_timeout(ms)
def act(pg, label):                                      # 부대 창의 행동 단추를 이름으로 누른다 → 연출이 끝날 때까지
    i = pg.evaluate('''(lb) => { var bs = document.querySelectorAll('#sheet .act'); for (var i = 0; i < bs.length; i++) { var b = bs[i].querySelector('b'); if (b && b.textContent.indexOf(lb) === 0) return bs[i].classList.contains('off') || bs[i].disabled ? -2 : i; } return -1; }''', label)
    if i < 0: return i
    pg.evaluate('() => { _ft.length = 0; _sx.length = 0; _tt.length = 0; }')
    pg.locator('#sheet .act').nth(i).tap(); idle(pg, 700)
    return i
def acts(pg):
    return pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#sheet .act'), function (b) { var s = b.querySelector('small'); return [b.querySelector('b') ? b.querySelector('b').textContent : '', s ? s.textContent : '', b.classList.contains('off') || b.disabled ? 0 : 1]; })''')

PREP = '''() => {
  window.X = {};
  X.boost = function (b) { b.troops = 900000; b.food = 9000000; b.gold = 20000; for (var k in b.w) b.w[k] = 900000; G.factions[b.owner].ap = 900; };
  X.mk = function (b, type, troops, c, r, gold) { X.boost(b); var o = idleOfficers(b).filter(function (x) { return !isLord(x); })[0], res = cmdDeploy(b, { type: 'sword', ids: [o.id], troops: 1000, food: 6000, gold: gold || 0 }); if (!res.ok) return -1;
    var u = res.unit; u.born = -9; u.done = false; u.type = type; u.troops = troops; u.max = troops; u.morale = 80; off(u.off[0]).sk = ''; placeUnit(u, c, r); u.mp = uMaxMp(u); return u.id; };
  X.drop = function () { G.units.slice().forEach(function (u) { u.off.forEach(function (k) { off(k).unit = null; off(k).acted = false; }); removeUnit(u); }); (G.works || []).slice().forEach(function (w) { workRemove(w); }); for (var k in G.fires) delete G.fires[k]; EVQ.length = 0; clearSel(); syncScene(); };
  X.free = function (c, r) { var k = K(c, r); return inMap(c, r) && BAT[k] === undefined && !UAT[k] && !PAT[k] && ZONE[k] < 0; };
  X.field = function (n) { for (var r = 90; r < H - 12; r++) for (var c = 140; c < W - 12; c++) { var good = true; for (var dr = -n; dr <= n && good; dr++) for (var dc = -n; dc <= n && good; dc++) if (terr(c + dc, r + dr) !== 'p' || !X.free(c + dc, r + dr)) good = false; if (good) return [c, r]; }
    for (r = 12; r < H - 12; r++) for (c = 12; c < W - 12; c++) { good = true; for (dr = -n; dr <= n && good; dr++) for (dc = -n; dc <= n && good; dc++) if (terr(c + dc, r + dr) !== 'p' || !X.free(c + dc, r + dr)) good = false; if (good) return [c, r]; } return null; };
  X.sel = function (id, tid) { var u = UMAP[id]; clearSel(); syncScene(); selectUnit(u, true); if (tid !== undefined) { var d = UMAP[tid]; UI.target = { kind: 'unit', u: d, c: d.c, r: d.r }; refreshSheet(); } };
  X.A = facBases(G.player)[0]; X.E = G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player && b.kind === 'city' && idleOfficers(b).length >= 5; })[0];
  if (G.peace) G.peace.until = 0; G.pacts = (G.pacts || []).filter(function () { return false; });
  X.F = X.field(5);
  window._ft = []; var f0 = floatText; floatText = function (c, r, t) { _ft.push(String(t)); return f0.apply(this, arguments); };
  window._sx = []; var s0 = sfx; sfx = function (k) { _sx.push(k); return s0.apply(this, arguments); };
  window._tt = []; var t0 = toast; toast = function (m) { _tt.push(String(m)); return t0.apply(this, arguments); }; var k0 = talk; talk = function (who, line, msg) { _tt.push(String(msg || '')); return k0.apply(this, arguments); };
  window._cap = []; var c0 = setCaption; setCaption = function (f, h) { _cap.push(String(h).replace(/<[^>]+>/g, '')); return c0.apply(this, arguments); };
  X.drop(); jumpTo(X.F[0], X.F[1], 1.5); requestDraw();
  return { F: X.F, me: G.factions[G.player].name, foe: G.factions[X.E.owner].name, K: WAR_K, FK: FIRE_K };
}'''
# 낱말이 두 줄에 걸쳤는가 · 묶음(.nb)이 끊겼는가
SCAN = '''(sel) => { var root = document.querySelector(sel), bad = []; if (!root) return ['(없음) ' + sel];
  function vis(el) { if (!el.getClientRects().length) return false; var cs = getComputedStyle(el); return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; }
  var tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n;
  while ((n = tw.nextNode())) {
    var el = n.parentElement; if (!el || !vis(el)) continue;
    var tx = n.nodeValue, re = /[^\\s()\\[\\]·—→~:,.“”]+/g, m;
    while ((m = re.exec(tx))) { if (m[0].length < 2) continue; var rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length); var rs = rg.getClientRects(); if (rs.length > 1 && Math.abs(rs[0].top - rs[rs.length - 1].top) > 4) bad.push(m[0]); }
  }
  Array.prototype.forEach.call(root.querySelectorAll('.nb'), function (e) { if (vis(e) && e.getClientRects().length > 1) bad.push('nb:' + e.textContent); });
  return bad; }'''

def steps(pg):
    B.start(pg, 0)
    if pg.evaluate('!!MODAL'): pg.evaluate('closeDialog()')
    pg.evaluate('talkHide()'); pg.wait_for_timeout(300)
    P = pg.evaluate(PREP); K = P['K']; FK = P['FK']; F = P['F']
    print('    판:', P['me'], '대', P['foe'], '· 싸움터', F)

    print('43-1. 출진 창의 군자금')
    pg.evaluate('() => { X.boost(X.A); X.A.gold = 1550; clearSel(); talkHide(); flowDeploy(X.A); }')
    dtap(pg, '#modal .rows .row', 0); dtap(pg, '#modal [data-a=next]')
    pg.wait_for_function('() => !!document.querySelector("#modal input[data-i=gold]")', timeout=8000)
    g1 = pg.evaluate('''() => { var el = document.querySelector('#modal input[data-i=gold]'), o = { max: +el.max, step: +el.step, v0: +el.value, lab: document.querySelector('#modal .gfl label span').textContent, n0: G.units.length };
      el.value = 700; el.dispatchEvent(new Event('input', { bubbles: true })); o.shown = $('dpG').textContent; var r = el.getBoundingClientRect(), b = document.querySelector('#modal .dlg-b').getBoundingClientRect(); o.inBody = r.left >= b.left && r.right <= b.right + 1; return o; }''')
    B.shot(pg, '43_deploy_gold', 200)
    ok(g1['max'] == 1500 and g1['step'] == 100 and g1['v0'] == 0 and g1['shown'] == '700' and '군자금' in g1['lab'] and '1,550' in g1['lab'] and g1['inBody'], '출진 창 ②에 군자금 한 줄(0 ~ 1,500 · 100 단위 · 처음은 0) — 700 을 고르면 700 이라 적힌다 [%s]' % g1['lab'])
    bad = pg.evaluate(SCAN, '#modal .dlg'); ok(not bad, '출진 창 ②: 낱말이 끊기지 않는다 %s' % bad)
    dtap(pg, '#modal [data-a=ok]')
    pg.wait_for_function('(n) => !MODAL && G.units.length > n', arg=g1['n0'], timeout=15000); idle(pg, 900)
    g2 = pg.evaluate('''() => { var u = G.units[G.units.length - 1]; X.u1 = u.id; return { gold: u.gold, base: X.A.gold, type: u.type }; }''')
    ok(g2['gold'] == 700 and g2['base'] == 850 and g2['type'] != 'trans', '싸우는 부대가 금 700 을 싣고 나간다(성의 금 1,550 → %s)' % g2['base'])

    print('43-2. 부대 창의 [군자금] — 독려 · 징발 · 진')
    pg.evaluate('() => { var u = UMAP[X.u1]; placeUnit(u, X.F[0], X.F[1]); u.born = -9; u.done = false; u.morale = 60; u.mp = uMaxMp(u); u.ox = -1; jumpTo(u.c, u.r, 1.5); X.sel(u.id); }'); pg.wait_for_timeout(500)
    s2 = pg.evaluate('''() => { var st = document.querySelector('#sheet .stats.ust'), w = document.querySelector('#sheet [data-a=war]'); return { st: st ? st.textContent : '', war: w ? w.textContent : '', n: uName(UMAP[X.u1]), food: UMAP[X.u1].food }; }''')
    ok('군자금' in s2['st'] and '700' in s2['st'] and '군자금' in s2['war'] and '700' in s2['war'], '금을 실은 부대의 창: 군자금 700 과 [군자금] 단추 [%s]' % s2['war'])
    B.shot(pg, '43_unit_sheet', 200)
    tapsel(pg, '#sheet [data-a=war]'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(350)
    rows = pg.evaluate('''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, rows: Array.prototype.map.call(document.querySelectorAll('#modal [data-a=w]'), function (e) { return [e.getAttribute('data-v'), e.textContent, e.classList.contains('dim') ? 1 : 0]; }) })''')
    print('    ', rows['head'], [r[1] for r in rows['rows']])
    ok(rows['head'].startswith('군자금 — ' + s2['n']) and [r[0] for r in rows['rows']] == ['camp', 'tower', 'cheer', 'forage'] and not any(r[2] for r in rows['rows']), '단추 하나에서 넷: 진 · 망루 · 독려 · 징발(금이 넉넉하면 모두 고를 수 있다)')
    ok(all(('금 %d' % K[r[0]]) in r[1] for r in rows['rows']), '줄마다 드는 금이 적혀 있다(진 %d · 망루 %d · 독려 %d · 징발 %d)' % (K['camp'], K['tower'], K['cheer'], K['forage']))
    B.shot(pg, '43_war_dialog', 200)
    for w in (360, 390, 412):
        pg.set_viewport_size({'width': w, 'height': 780 if w == 360 else 915}); pg.wait_for_timeout(250)
        bad = pg.evaluate(SCAN, '#modal .dlg'); ok(not bad, '군자금 창 %d: 낱말이 끊기지 않는다 %s' % (w, bad))
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(250)
    dtap(pg, '#modal [data-a=w][data-v=cheer]')
    c1 = pg.evaluate('''() => { var u = UMAP[X.u1], r = document.querySelector('#modal [data-a=w][data-v=cheer]'); return { m: u.morale, g: u.gold, done: u.done, open: !!MODAL, dim: r.classList.contains('dim'), why: r.textContent, toast: $('toast').textContent }; }''')
    ok(c1['m'] == 60 + K['cheerM'] and c1['g'] == 700 - K['cheer'] and not c1['done'] and c1['open'] and c1['dim'] and '이미 독려' in c1['why'], '독려: 기력 60 → %d · 금 −%d · 행동은 남는다 · 창은 그대로, 그 줄은 흐려지고 까닭이 적힌다' % (c1['m'], K['cheer']))
    dtap(pg, '#modal [data-a=w][data-v=forage]')
    c2 = pg.evaluate('''() => { var u = UMAP[X.u1], r = document.querySelector('#modal [data-a=w][data-v=forage]'); return { f: u.food, g: u.gold, dim: r.classList.contains('dim'), toast: $('toast').textContent, sx: _sx.slice() }; }''')
    ok(c2['f'] == s2['food'] + K['forage'] * K['forageK'] and c2['g'] == 700 - K['cheer'] - K['forage'] and c2['dim'] and '병량 +' in c2['toast'], '징발: 병량 +%d · 금 −%d [%s]' % (K['forage'] * K['forageK'], K['forage'], c2['toast']))
    dtap(pg, '#modal [data-a=w][data-v=cheer]'); pg.wait_for_timeout(200)
    ok('이미 독려' in pg.evaluate('$("toast").textContent') and pg.evaluate('UMAP[X.u1].gold') == c2['g'], '흐린 줄을 누르면 까닭만 알리고 금은 그대로다')
    pg.evaluate('off(UMAP[X.u1].off[0]).sk = "축성"'); dtap(pg, '#modal [data-a=w][data-v=camp]'); pg.wait_for_timeout(700)      # v0.41: 축성이면 바로 선다(날이 걸리는 것은 d59)
    c3 = pg.evaluate('''() => { var u = UMAP[X.u1], w = workAt(u.c, u.r), o = w ? R3.works[w.id] : null; return { open: !!MODAL, n: G.works.length, t: w ? w.t : '', f: w ? w.f : -1, sp: !!(o && o.sp && o.sp.visible && o.sp.parent), done: u.done, g: u.gold, toast: $('toast').textContent, sel: !!UI.sel }; }''')
    ok(not c3['open'] and c3['n'] == 1 and c3['t'] == 'camp' and c3['sp'] and c3['done'] and c3['g'] == c2['g'] - K['camp'] and '진을 쳤습니다' in c3['toast'], '진: 부대가 선 칸에 진이 서고(지도에 그려진다) 그 턴의 행동을 마친다 [%s]' % c3['toast'])
    B.shot(pg, '43_camp', 500)
    pg.evaluate('() => { X.sel(X.u1); }'); pg.wait_for_timeout(400)
    c4 = pg.evaluate('''() => { var n = document.querySelector('#sheet .note.campn'); return n ? n.textContent : ''; }''')
    ok('진 안' in c4 and ('%d%%' % round((1 - K['campDef']) * 100)) in c4, '진 안의 부대 창에 덕이 적힌다 [%s]' % c4)
    bad = pg.evaluate(SCAN, '#sheet'); ok(not bad, '부대 창(진 안): 낱말이 끊기지 않는다 %s' % bad)

    print('43-3. 망루를 세운다')
    pg.evaluate('() => { X.e1 = X.mk(X.E, "spear", 6000, X.F[0] + 4, X.F[1] + 3); X.u2 = X.mk(X.A, "spear", 5000, X.F[0], X.F[1] + 3, 500); off(UMAP[X.u2].off[0]).sk = "축성"; X.sel(X.u2); }'); pg.wait_for_timeout(500)
    tapsel(pg, '#sheet [data-a=war]'); pg.wait_for_function('() => !!MODAL', timeout=8000)
    dtap(pg, '#modal [data-a=w][data-v=tower]'); pg.wait_for_timeout(700)
    t1 = pg.evaluate('''() => { var u = UMAP[X.u2], e = UMAP[X.e1], w = worksOf(G.player, 'tower')[0], o = w ? R3.works[w.id] : null; X.tw = w ? w.id : -1;
      return { n: G.works.length, d: w ? hdist(w.c, w.r, u.c, u.r) : -1, toE: w ? hdist(w.c, w.r, e.c, e.r) : -1, uE: hdist(u.c, u.r, e.c, e.r), hp: w ? w.hp : 0, sp: !!(o && o.sp.visible && o.sp.parent), g: u.gold, done: u.done, cost: w ? moveCost(e, w.c, w.r) : 0, toast: $('toast').textContent, at: w ? [w.c, w.r] : null }; }''')
    ok(t1['n'] == 2 and t1['d'] == 1 and t1['toE'] < t1['uE'] and t1['hp'] == K['towerHp'] and t1['sp'] and t1['g'] == 500 - K['tower'] and t1['done'] and t1['cost'] == 99 and '망루를 세웠습니다' in t1['toast'], '망루: 적 쪽 옆 칸에 서고(지도에 그려진다 · 내구 %d) 그 칸은 지나지 못한다 [%s]' % (K['towerHp'], t1['toast']))
    B.shot(pg, '43_tower', 500)
    pg.evaluate('() => { clearSel(); $("toast").textContent = ""; }'); B.taphex(pg, t1['at'][0], t1['at'][1]); pg.wait_for_timeout(500)
    wt = pg.evaluate('MODAL ? document.querySelector("#modal .dlg").innerText.replace(/\\n+/g, " | ") : ""'); ok('망루' in wt and '내구' in wt and '허물기' in wt, '지도의 망루를 누르면 시설처럼 창이 뜬다(v0.41) [%s]' % wt[:60]); pg.evaluate('closeDialog()'); pg.wait_for_timeout(200)

    print('43-4. 망루가 쏜다(재생)')
    e5 = pg.evaluate('''async () => { EVQ.length = 0; var e = UMAP[X.e1], w = worksOf(G.player, 'tower')[0]; placeUnit(e, w.c + (w.c < e.c ? 1 : -1) * 1, w.r); if (hdist(e.c, e.r, w.c, w.r) > 2) placeUnit(e, w.c, w.r + 1); syncScene(); var t0 = e.troops; towersFire(G.player);
      var ev = EVQ.filter(function (x) { return x.t === 'tower'; })[0]; if (!ev) return { none: true, d: hdist(e.c, e.r, w.c, w.r) };
      var out = { dmg: ev.dmg, lost: t0 - e.troops, cls: evClass(ev), name: ev.name }; window._pe = []; _cap.length = 0; _ft.length = 0; _sx.length = 0;
      clearSel(); hideSheet(); UI.play = { skip: false, rest: [], ans: [], cp: 0 }; $('app').classList.add('playing'); presentEvent(ev, function () { _pe.push('tower'); });
      await new Promise(function (r) { setTimeout(r, 700); }); out.cap = _cap.slice(); out.mid = _pe.slice();
      for (var i = 0; i < 60 && !_pe.length; i++) await new Promise(function (r) { setTimeout(r, 100); });
      out.pe = _pe.slice(); out.ft = _ft.slice(); out.sx = _sx.slice(); return out; }''')
    print('    ', e5)
    B.shot(pg, '43_tower_fire', 100)
    pg.evaluate('''() => { UI.play = null; $('app').classList.remove('playing'); talkHide(); showHome(); }''')
    ok(not e5.get('none') and K['towerDmg'][0] <= e5['dmg'] <= K['towerDmg'][1] and e5['lost'] == e5['dmg'] and e5['cls'] == 2, '내 차례가 시작될 때 망루가 %d칸 안의 적을 쏜다(−%s)' % (K['towerRange'], e5.get('dmg')))
    ok(not e5.get('none') and any('망루' in c and '쏩니다' in c for c in e5['cap']) and e5['pe'] == ['tower'] and ('-' + format(e5['dmg'], ',')) in e5['ft'] and 'bow' in e5['sx'] and 'arrowhit' in e5['sx'], '그 장면: 망루에서 화살이 날고 맞은 부대 위에 피해가 뜬다 %s' % e5.get('cap'))

    print('43-5. 남의 망루를 친다')
    pg.evaluate('''() => { X.drop(); var w = workAdd('tower', X.E.owner, X.F[0] + 1, X.F[1]); X.ew = w.id; X.u3 = X.mk(X.A, 'spear', 6000, X.F[0], X.F[1]); jumpTo(X.F[0], X.F[1], 1.5); X.sel(X.u3); }'''); pg.wait_for_timeout(600)
    B.taphex(pg, F[0] + 1, F[1]); pg.wait_for_timeout(600)
    a1 = pg.evaluate('''() => ({ kind: UI.target ? UI.target.kind : null, tn: (document.querySelector('#sheet .tgt') || document.querySelector('#sheet')).textContent.replace(/\\s+/g, ' ').slice(0, 200) })''')
    A = acts(pg); print('    ', a1['kind'], A)
    A = [x for x in A if x[0] != '대상 취소']
    ok(a1['kind'] == 'work' and len(A) == 1 and A[0][0] == '망루 공격' and '내구 -' in A[0][1] and '반격 없음' in A[0][1] and A[0][2] == 1 and ('망루 · 내구 %s' % format(K['towerHp'], ',')) in a1['tn'], '남의 망루를 누르면 대상이 되고 [망루 공격] 하나가 뜬다 [%s]' % A[0][1] if A else '(없음)')
    B.shot(pg, '43_tower_target', 200)
    bad = pg.evaluate(SCAN, '#sheet'); ok(not bad, '망루를 겨눈 부대 창: 낱말이 끊기지 않는다 %s' % bad)
    i = act(pg, '망루 공격')
    a2 = pg.evaluate('''() => { var w = G.works.filter(function (x) { return x.id === X.ew; })[0], u = UMAP[X.u3]; return { hp: w ? w.hp : -1, t: u.troops, done: u.done, toast: $('toast').textContent, ft: _ft.slice(), sx: _sx.slice() }; }''')
    print('    ', a2)
    ok(i >= 0 and 0 < a2['hp'] < K['towerHp'] and a2['t'] == 6000 and a2['done'] and '공격 → 망루 -' in a2['toast'] and 'siege' in a2['sx'], '친다: 내구 %d → %d · 반격 없음 [%s]' % (K['towerHp'], a2['hp'], a2['toast']))
    pg.evaluate('''() => { var w = G.works.filter(function (x) { return x.id === X.ew; })[0]; w.hp = 20; UMAP[X.u3].done = false; X.sel(X.u3); UI.target = { kind: 'work', w: w, c: w.c, r: w.r }; refreshSheet(); }'''); pg.wait_for_timeout(300)
    act(pg, '망루 공격')
    a3 = pg.evaluate('''() => ({ left: G.works.filter(function (x) { return x.id === X.ew; }).length, sp: !!R3.works[X.ew], toast: $('toast').textContent })''')
    ok(a3['left'] == 0 and not a3['sp'] and '파괴!' in a3['toast'], '내구가 다하면 무너지고 지도에서도 사라진다 [%s]' % a3['toast'])

    print('24. [시설 파괴]가 없다')
    f1 = pg.evaluate('''() => { X.drop(); var eb = G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player && b.kind === 'city' && b.plots.some(function (p) { return p.fac; }); })[0], p = eb.plots.filter(function (x) { return x.fac; })[0], pi = eb.plots.indexOf(p);
      var n = nbrs(p.c, p.r).filter(function (q) { return X.free(q[0], q[1]) || (inMap(q[0], q[1]) && !UAT[K(q[0], q[1])] && BAT[K(q[0], q[1])] === undefined && !PAT[K(q[0], q[1])]); })[0]; var id = X.mk(X.A, 'spear', 6000, n[0], n[1]), u = UMAP[id];
      var T = { kind: 'fac', b: eb, i: pi, c: p.c, r: p.r }, d = document.createElement('div'); d.innerHTML = HELP_HTML;
      return { tg: attackTargets(u).map(function (t) { return t.kind; }), acts: targetActions(u, T).map(function (a) { return a.label; }), src: targetActions.toString().indexOf('시설 파괴'), help: d.textContent.indexOf('성의 시설은 부대가 칠 수 없습니다') >= 0, under: facUnder(u) }; }''')
    print('    ', f1)
    ok('fac' not in f1['tg'] and '시설 파괴' not in f1['acts'] and f1['src'] < 0 and f1['under'] is None and f1['help'], '남의 시설 곁에 서도 [시설 파괴]는 뜨지 않는다(도움말에도 적혀 있다) %s' % f1['acts'])

    print('45. 큰 산 너머')
    m1 = pg.evaluate('''() => { X.drop(); var S = null;
      function land(c, r) { var t = terr(c, r); return inMap(c, r) && t !== 'm' && t !== 's' && t !== 'x' && t !== 'w' && BAT[K(c, r)] === undefined && !PAT[K(c, r)]; }
      for (var r = 4; r < H - 4 && !S; r++) for (var c = 4; c < W - 4 && !S; c++) { if (!land(c, r)) continue;
        for (var rr = r - 2; rr <= r + 2 && !S; rr++) for (var cc = c - 2; cc <= c + 2 && !S; cc++) { if (!land(cc, rr) || hdist(c, r, cc, rr) !== 2) continue;
          var mid = nbrs(c, r).filter(function (n) { return hdist(n[0], n[1], cc, rr) === 1; }); if (mid.length === 1 && terr(mid[0][0], mid[0][1]) === 'm') S = [c, r, cc, rr]; } }
      if (!S) return null; X.S = S; X.b1 = X.mk(X.A, 'bow', 6000, S[0], S[1]); X.e2 = X.mk(X.E, 'spear', 6000, S[2], S[3]); jumpTo(S[0], S[1], 1.6); X.sel(X.b1, X.e2); return S; }'''); pg.wait_for_timeout(600)
    A = acts(pg); atk = [a for a in A if a[0] == '공격']; print('    ', m1, atk)
    ok(m1 and atk and atk[0][2] == 0 and '산 너머' in atk[0][1], '노병: 큰 산 너머의 적에게는 [공격]이 꺼지고 "산 너머 — 쏘지 못함"이라 적힌다')
    B.shot(pg, '45_mountain', 200)
    pg.evaluate('''() => { techOf(G.player).done.treb = 1; var u = UMAP[X.b1]; u.type = 'ram'; X.sel(X.b1, X.e2); }'''); pg.wait_for_timeout(400)
    A = acts(pg); atk = [a for a in A if a[0] == '공격']
    ok(atk and atk[0][2] == 1 and '산 너머' not in atk[0][1], '벽력거는 산을 넘겨 던진다([공격]이 켜져 있다 — %s)' % (atk[0][1] if atk else ''))

    print('37. 벽력거 — 세 칸 · 돌 · 소리')
    r1 = pg.evaluate('''() => { X.drop(); techOf(G.player).done.treb = 1; X.rm = X.mk(X.A, 'ram', 6000, X.F[0] - 1, X.F[1]); X.e3 = X.mk(X.E, 'spear', 6000, X.F[0] + 2, X.F[1]); jumpTo(X.F[0], X.F[1], 1.5); X.sel(X.rm, X.e3);
      return { rg: uRange(UMAP[X.rm]), d: hdist(UMAP[X.rm].c, UMAP[X.rm].r, UMAP[X.e3].c, UMAP[X.e3].r), name: typeName(G.player, 'ram') }; }'''); pg.wait_for_timeout(500)
    i = act(pg, '공격')
    r2 = pg.evaluate('''() => ({ sx: _sx.slice(), lost: 6000 - UMAP[X.e3].troops, mine: UMAP[X.rm].troops })''')
    print('    ', r1, r2)
    ok(r1['rg'] == 3 and r1['d'] == 3 and r1['name'] == '벽력거' and i >= 0 and r2['lost'] > 0 and r2['mine'] == 6000, '벽력거는 세 칸 밖에서 친다(반격을 받지 않는다 · 적 −%s)' % r2['lost'])
    ok('trebfire' in r2['sx'] and 'stonehit' in r2['sx'] and 'bow' not in r2['sx'] and 'arrows' not in r2['sx'] and 'arrowhit' not in r2['sx'], '돌을 던지는 소리 · 떨어지는 소리가 난다(화살 소리는 나지 않는다) %s' % r2['sx'])

    print('36. 연노 — 한 번 더 쏜다')
    q1 = pg.evaluate('''() => { X.drop(); techOf(G.player).done.rep = 1; X.rep0 = TECH_K.rep; TECH_K.rep = 100; X.bw = X.mk(X.A, 'bow', 6000, X.F[0] - 1, X.F[1]); X.e4 = X.mk(X.E, 'spear', 9000, X.F[0] + 1, X.F[1]); X.sel(X.bw, X.e4); return techHas(G.player, 'rep'); }'''); pg.wait_for_timeout(500)
    act(pg, '공격')
    q2 = pg.evaluate('''() => { TECH_K.rep = X.rep0; return { ft: _ft.slice(), sx: _sx.slice(), toast: $('toast').textContent }; }''')
    print('    ', q2)
    dm = [t for t in q2['ft'] if re.match(r'^-[\d,]+$', t)]
    ok(q1 and len(dm) >= 2 and not any('연노' in t for t in q2['ft']) and q2['sx'].count('bow') >= 2 and '한 번 더 쏘아' in q2['toast'], '연노: 화살을 한 번 더 쏘고 그 위에 피해만 뜬다("연노 -N" 글자는 없다) %s' % q2['ft'])

    print('30. 거드는 부대')
    h1 = pg.evaluate('''() => { X.drop(); X.s1 = X.mk(X.A, 'spear', 6000, X.F[0] - 1, X.F[1]); X.s2 = X.mk(X.A, 'spear', 7000, X.F[0], X.F[1] + 1); X.e5 = X.mk(X.E, 'spear', 12000, X.F[0], X.F[1]);
      var a = off(UMAP[X.s1].off[0]), b = off(UMAP[X.s2].off[0]); tiesAll().push({ a: a.id, b: b.id, k: 'sworn', y: G.year }); X.sel(X.s1, X.e5);
      return { near: hdist(UMAP[X.s2].c, UMAP[X.s2].r, UMAP[X.e5].c, UMAP[X.e5].r), tie: tieClose(a, b), who: b.n }; }'''); pg.wait_for_timeout(500)
    pg.evaluate('''() => { window._tr = { on: true, p: [] }; (function f() { if (!_tr.on) return; var g = R3.units[X.s2] ? R3.units[X.s2].g.position : null; if (g) _tr.p.push([g.x, g.z]); requestAnimationFrame(f); })(); }''')
    act(pg, '공격')
    h2 = pg.evaluate('''() => { _tr.on = false; var h = hexPos(UMAP[X.s2].c, UMAP[X.s2].r), mx = 0; _tr.p.forEach(function (q) { mx = Math.max(mx, Math.hypot(q[0] - h[0], q[1] - h[2])); }); return { ft: _ft.slice(), toast: $('toast').textContent, far: mx, lines: [].concat(SUP_LINES[''], SUP_LINES['부부']) }; }''')
    print('    ', h1, h2['ft'], round(h2['far'], 2), h2['toast'])
    said = [t for t in h2['ft'] if t.startswith('“')]
    ok(h1['near'] == 1 and h1['tie'] and len(said) == 1 and said[0].strip('“”') in h2['lines'] and not any('거듦' in t for t in h2['ft']) and '거들어' in h2['toast'] and h1['who'] in h2['toast'], '곁의 의형제 부대가 한마디 하며 거든다 %s · [%s]' % (said, h2['toast']))
    ok(h2['far'] > 0.25, '거드는 부대가 실제로 달려들어 친다(제자리에서 %.2f 만큼 움직였다)' % h2['far'])

    print('41. 이간 · 혼란 · 위보')
    d1 = pg.evaluate('''() => { X.drop(); G.ties.length = 0; X.pc = ployChance; ployChance = function () { return 100; }; X.p1 = X.mk(X.A, 'spear', 6000, X.F[0] - 1, X.F[1]); X.t1 = X.mk(X.E, 'sword', 6000, X.F[0], X.F[1]); X.t2 = X.mk(X.E, 'spear', 9000, X.F[0] + 1, X.F[1]);
      UMAP[X.p1].morale = 100; X.sel(X.p1, X.t1); return targetActions(UMAP[X.p1], UI.target).filter(function (a) { return a.kind === 'ploy'; }).map(function (a) { return [a.label, !!a.ok]; }); }'''); pg.wait_for_timeout(500)
    pg.evaluate('''() => { window._tr = { on: true, p: [] }; (function f() { if (!_tr.on) return; var g = R3.units[X.t1] ? R3.units[X.t1].g.position : null; if (g) _tr.p.push([g.x, g.z]); requestAnimationFrame(f); })(); }''')
    i = act(pg, '이간')
    d2 = pg.evaluate('''() => { ployChance = X.pc; _tr.on = false; var h = hexPos(UMAP[X.t1].c, UMAP[X.t1].r), v = hexPos(UMAP[X.t2] ? UMAP[X.t2].c : X.F[0] + 1, UMAP[X.t2] ? UMAP[X.t2].r : X.F[1]), mx = 0, to = 0;
      _tr.p.forEach(function (q) { var d = Math.hypot(q[0] - h[0], q[1] - h[2]); if (d > mx) { mx = d; to = Math.hypot(q[0] - v[0], q[1] - v[2]); } });
      return { ft: _ft.slice(), toast: _tt.join(' | '), lost: 9000 - (UMAP[X.t2] ? UMAP[X.t2].troops : 0), far: mx, gap: Math.hypot(h[0] - v[0], h[2] - v[2]), to: to }; }''')
    print('    ', d1, d2)
    ok(i >= 0 and '“네 이놈, 배신하려 했구나!”' in d2['ft'] and '이간!' in d2['ft'] and d2['lost'] > 0 and '이간 성공' in d2['toast'], '이간: 속은 부대가 한마디 하고 곁의 제 편을 친다(−%s) [%s]' % (d2['lost'], d2['toast']))
    ok(d2['far'] > 0.25 and d2['to'] < d2['gap'], '속은 부대가 실제로 제 편 쪽으로 달려든다(%.2f 만큼 · 맞는 쪽으로 가까워진다)' % d2['far'])
    for st, want, line in (('confuse', '혼란에 빠져 움직이지 못합니다', '“어디가 앞이냐!”'), ('rumor', '위보에 속아', '“뒤가 뚫렸다 한다 — 물러나라!”')):
        s1 = pg.evaluate('''async (st) => { X.drop(); var id = X.mk(X.A, 'spear', 6000, X.F[0], X.F[1]), u = UMAP[id]; setStatus(u, st, 2); EVQ.length = 0; phaseStart(G.player); syncScene();
          var ev = EVQ.filter(function (x) { return x.t === 'stat'; })[0]; if (!ev) return { none: true };
          var out = { st: ev.st, id: ev.id === id, left: ev.left, cls: evClass(ev), done: u.done }; window._pe = []; _cap.length = 0; _ft.length = 0;
          clearSel(); hideSheet(); UI.play = { skip: false, rest: [], ans: [], cp: 0 }; $('app').classList.add('playing'); presentEvent(ev, function () { _pe.push('stat'); });
          for (var i = 0; i < 60 && !_pe.length; i++) await new Promise(function (r) { setTimeout(r, 100); });
          out.cap = _cap.slice(); out.ft = _ft.slice(); out.pe = _pe.slice(); return out; }''', st)
        if st == 'confuse': B.shot(pg, '41_confused', 0)
        pg.evaluate('''() => { UI.play = null; $('app').classList.remove('playing'); talkHide(); showHome(); }''')
        print('    ', s1)
        ok(not s1.get('none') and s1['st'] == st and s1['id'] and s1['cls'] == 2 and s1['done'] and any(want in c for c in s1['cap']) and line in s1['ft'] and s1['pe'] == ['stat'], '%s에 걸린 내 부대의 차례: 몸짓과 한 줄로 보인다 %s' % ('혼란' if st == 'confuse' else '위보', s1.get('cap')))

    print('44. 불길을 지난다')
    b1 = pg.evaluate('''() => { X.drop(); var c0 = X.F[0] - 3, r0 = X.F[1]; X.fu = X.mk(X.A, 'spear', 5000, c0, r0); for (var fr = r0 - 5; fr <= r0 + 5; fr++) setFire(c0 + 1, fr, 3); syncScene(); jumpTo(c0 + 1, r0, 1.5);
      var u = UMAP[X.fu]; u.mp = 30; selectUnit(u, true); UI.rc = unitReach(u); _ft.length = 0; _sx.length = 0; doMove(u, c0 + 2, r0); return [c0, r0]; }'''); pg.wait_for_timeout(2600)
    b2 = pg.evaluate('''() => { var u = UMAP[X.fu]; return { t: u.troops, m: u.morale, at: [u.c, u.r], toast: $('toast').textContent, ft: _ft.slice(), sx: _sx.slice(), undo: !!document.querySelector('#sheet [data-a=undo]') }; }''')
    print('    ', b2)
    ok(b2['t'] == 5000 - FK['pass'] and b2['m'] == 80 - FK['passM'] and b2['at'] == [b1[0] + 2, b1[1]] and '불길을 지났습니다' in b2['toast'] and ('-%d' % FK['pass']) in b2['ft'] and 'fire' in b2['sx'], '불 칸 하나를 지나면 병력 −%d · 기력 −%d(머무는 것보다 약하다) [%s]' % (FK['pass'], FK['passM'], b2['toast']))
    B.shot(pg, '44_fire_pass', 100)
    ok(b2['undo'] and '취소하면 되돌아옵니다' in b2['toast'], '이동을 취소할 수 있다고 알린다')
    tapsel(pg, '#sheet [data-a=undo]'); pg.wait_for_timeout(600)
    b3 = pg.evaluate('''() => { var u = UMAP[X.fu]; return { t: u.troops, m: u.morale, at: [u.c, u.r] }; }''')
    ok(b3['t'] == 5000 and b3['m'] == 80 and b3['at'] == b1, '이동을 취소하면 병력 · 기력도 되돌아온다(%s · %s)' % (b3['t'], b3['m']))

    print('도움말 · 판')
    hp = pg.evaluate('''() => { X.drop(); var d = document.createElement('div'); d.innerHTML = HELP_HTML; var t = d.textContent; return { war: t.indexOf('군자금 — 진 · 망루 · 독려 · 징발') >= 0, fire: t.indexOf('불 칸을 지나가면') >= 0, mt: t.indexOf('노병은 큰 산 너머를 쏘지 못합니다') >= 0, ver: GAME_VERSION, snd: ['arrowhit2', 'arrowland2', 'stonehit', 'stonewall', 'trebfire'].filter(function (k) { return !SFX_DATA[k]; }) }; }''')
    ok(hp['war'] and hp['fire'] and hp['mt'] and hp['ver'] == B.VER and not hp['snd'], '도움말에 군자금 · 불길 · 큰 산이 적혀 있고, 새 소리 다섯이 들어 있다(%s)' % hp['ver'])

def files():
    print('40. 일기토 곡')
    a = os.path.join(BASE, 'bgm', 'duel.mp3'); b = os.path.join(BASE, 'art', 'sfx35', 'duel.mp3'); c = os.path.join(BASE, 'dist', 'pwa', 'bgm', 'duel.mp3')
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else ''
    ok(sha(a) and sha(a) == sha(b) and (not os.path.exists(c) or sha(c) == sha(a)), '일기토 곡이 새 곡으로 바뀌었다(bgm/duel.mp3 %s바이트)' % (os.path.getsize(a) if os.path.exists(a) else 0))
    old = os.path.join(BASE, 'bgm_old', 'duel.v034.mp3')
    ok(os.path.exists(old) and sha(old) != sha(a), '앞의 곡은 bgm_old/ 에 남겨 두었다(싣지 않는다)')

if __name__ == '__main__':
    B.run(steps, 412, 915, 1)
    files()
    print('\nFAILS %d %s' % (len(fails), json.dumps(fails, ensure_ascii=False)))
    sys.exit(1 if fails else 0)
