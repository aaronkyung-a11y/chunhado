# v0.36 — 살림과 벼슬을 화면으로 확인한다.          python3 tests/d53.py      찍은 그림은 tests/shots53/
#   2 징병 한도 · 8 · 9 연구(열 가지 · 맡을 무장) · 16 시설 레벨 올리기 · 50 관직 창(임명 · 해임 · 자동) · 15 보수(무장 카드 · 못 준 달) ·
#   38 소환 · 등용 창의 열 제목 정렬 · 39 포로(옆 성에서 등용 · 달아난 알림) · 낱말이 끊기지 않는다(360 · 390 · 412)
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots53')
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
    pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); }'); pg.wait_for_timeout(150)
def tab(pg, v):
    pg.evaluate('() => { if (!SHEET || SHEET.home) selectBase(X.A); }'); pg.wait_for_timeout(120)
    tapsel(pg, '#sheet .tabs button[data-v=%s]' % v); pg.wait_for_timeout(300)

PREP = '''() => {
  window.X = {}; X.A = facCities(G.player)[0]; var A = X.A;
  function fac(b, t, lv, at) { var p = at !== undefined ? b.plots[at] : (b.plots.filter(function (x) { return x.fac && x.fac.t === t; })[0] || b.plots.filter(function (x) { return !x.fac; })[0]); p.fac = { t: t, lv: lv || 1, done: true, hp: FAC_HP }; return b.plots.indexOf(p); }
  X.fac = fac; A.plots.forEach(function (p) { p.fac = null; });
  X.mk = fac(A, 'market', 1, 0); X.fm = fac(A, 'farm', 2, 1); X.bk = fac(A, 'barracks', 1, 2); X.sm = fac(A, 'smithy', 1, 3); X.st = fac(A, 'stable', 1, 4); X.ws = fac(A, 'workshop', 1, 5);
  A.gold = 40000; A.food = 900000; A.order = 90; G.factions[G.player].ap = 900; if (G.peace) G.peace.until = 9999;
  X.os = baseOfficers(A).filter(function (o) { return !isLord(o); }); X.os.forEach(function (o) { o.acted = false; rankSet(o, 0); delete o.tr; o.merit = 0; });
  window._tt = []; var t0 = toast; toast = function (m) { _tt.push(String(m)); return t0.apply(this, arguments); };
  clearSel(); syncScene(); jumpTo(A.c, A.r, 1.0); selectBase(A); requestDraw();
  return { n: A.n, sz: A.sz, os: X.os.length, cap: draftCap(A), K: { cap: TROOP_CAP, pay: PAY_K, up: UP_K.cost.market, seats: RANK_SEATS, bonus: RANK_BONUS, free: RANK_FREE, who: TECH_K.who, capt: CAPTIVE_K, step: RANK_STEP } };
}'''
SCAN = '''(sel) => { var root = document.querySelector(sel), bad = []; if (!root) return ['(없음) ' + sel];
  function vis(el) { if (!el.getClientRects().length) return false; var cs = getComputedStyle(el); return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; }
  var tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n;
  while ((n = tw.nextNode())) {
    var el = n.parentElement; if (!el || !vis(el)) continue;
    var tx = n.nodeValue, re = /[^\\s()\\[\\]·—→~:,.“”\\/]+/g, m;
    while ((m = re.exec(tx))) { if (m[0].length < 2) continue; var rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length); var rs = rg.getClientRects(); if (rs.length > 1 && Math.abs(rs[0].top - rs[rs.length - 1].top) > 4) bad.push(m[0]); }
  }
  Array.prototype.forEach.call(root.querySelectorAll('.nb'), function (e) { if (vis(e) && e.getClientRects().length > 1) bad.push('nb:' + e.textContent); });
  return bad; }'''
def scan3(pg, sel, name):
    for w in (360, 390, 412):
        pg.set_viewport_size({'width': w, 'height': 780 if w == 360 else 915}); pg.wait_for_timeout(260)
        bad = pg.evaluate(SCAN, sel); ok(not bad, '%s %d: 낱말이 끊기지 않는다 %s' % (name, w, bad))
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(260)

def steps(pg):
    B.start(pg, 0)
    close_all(pg)
    P = pg.evaluate(PREP); K = P['K']; pg.wait_for_timeout(400)
    print('    ', P['n'], P['sz'], '무장', P['os'], '한도', P['cap'])

    print('2. 징병 한도')
    tab(pg, 'home')
    pg.evaluate('() => { X.A.troops = draftCap(X.A) - 400; _tt.length = 0; }'); tapsel(pg, '#sheet [data-a=draft]'); pg.wait_for_function('() => !!MODAL', timeout=8000)
    dtap(pg, '#modal .tr', 0); pv = pg.evaluate('document.querySelector("#modal .dlg-f .pv").textContent'); B.shot(pg, '02_draft_cap', 150)
    ok('+400명' in pv and ('한도 %s' % format(P['cap'], ',')) in pv, '징병 창: 한도까지 남은 만큼만 온다고 적힌다 [%s]' % pv)
    bad = pg.evaluate(SCAN, '#modal .dlg'); ok(not bad, '징병 창: 낱말이 끊기지 않는다 %s' % bad)
    dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(500); close_all(pg)
    t1 = pg.evaluate('X.A.troops'); ok(t1 == P['cap'], '징병하면 한도(%s)에서 멈춘다' % format(P['cap'], ','))
    pg.evaluate('() => { _tt.length = 0; X.os.forEach(function (o) { o.acted = false; }); selectBase(X.A); }'); tab(pg, 'home'); tapsel(pg, '#sheet [data-a=draft]'); pg.wait_for_timeout(400)
    tt = pg.evaluate('_tt.slice()'); ok(not pg.evaluate('!!MODAL') and any('한도' in x and '병영' in x for x in tt), '한도에 찬 성에서는 창이 열리지 않고 까닭을 알린다 %s' % tt)
    pg.evaluate('() => { X.A.troops = 12000; }')

    print('8 · 9. 연구')
    pg.evaluate('() => { var q = X.os.slice().sort(function (a, b) { return Math.max(b.int, b.pol) - Math.max(a.int, a.pol); }); q[0].int = 86; q[1].pol = 74; q.slice(2).forEach(function (o) { o.int = Math.min(o.int, 60); o.pol = Math.min(o.pol, 60); }); X.hi = q[0].id; X.mid = q[1].id; selectBase(X.A); }')
    tab(pg, 'home'); tapsel(pg, '#sheet [data-a=tech]'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(300)
    rows = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#modal .row.tcr'), function (e) { return [e.getAttribute('data-v'), e.textContent]; })''')
    note = pg.evaluate('document.querySelector("#modal .dlg-b .note").textContent')
    print('    ', [r[0] for r in rows])
    ok(len(rows) == 10 and sum(1 for r in rows if '금 6,000' in r[1]) == 5 and sum(1 for r in rows if '금 12,000' in r[1]) == 5, '연구 열 가지: 다섯 병종 × 두 단계(금 6,000 · 12,000)')
    ok(all(('지력/정치 %d+' % K['who'][2 if '12,000' in r[1] else 1]) in r[1] for r in rows) and all('Lv2' in r[1] for r in rows if '12,000' in r[1]) and '끝날 때까지 그 일에 묶입니다' in note, '줄마다 조건이 적혀 있다(시설 Lv2 · 맡을 무장)')
    B.shot(pg, '08_tech', 150); scan3(pg, '#modal .dlg', '연구 창')
    g9 = pg.evaluate('X.A.gold'); dtap(pg, '#modal .row.tcr[data-v=xbow]'); pg.wait_for_timeout(450)
    pk = pg.evaluate('''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, ids: Array.prototype.map.call(document.querySelectorAll('#modal .tr'), function (e) { return +e.getAttribute('data-v'); }) })''')
    ok('강노 연구 — 맡을 무장' in pk['head'] and sorted(pk['ids']) == sorted([pg.evaluate('X.hi'), pg.evaluate('X.mid')]), '맡을 무장을 고른다 — 지력이나 정치가 %d 이상인 사람만 나온다(%d명)' % (K['who'][1], len(pk['ids'])))
    dtap(pg, '#modal .tr[data-v="%d"]' % pg.evaluate('X.mid')); pv = pg.evaluate('document.querySelector("#modal .dlg-f .pv").textContent'); B.shot(pg, '09_tech_who', 100)
    ok('이 일에 묶입니다' in pv and '금 6,000' in pv, '고르면 얼마 동안 묶이는지 적힌다 [%s]' % pv)
    dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(600)
    r9 = pg.evaluate('''() => { var o = off(X.mid), T = techOf(G.player); return { cur: T.cur ? T.cur.id : '', by: T.cur ? T.cur.by === o.id : false, job: !!jobOf(o), acted: o.acted, gold: X.A.gold, st: offStatus(o).replace(/<[^>]+>/g, ''), open: head_() }; function head_() { return MODAL && document.querySelector('#modal .dlg-h h2') ? document.querySelector('#modal .dlg-h h2').textContent : ''; } }''')
    print('    ', r9)
    ok(r9['cur'] == 'xbow' and r9['by'] and r9['job'] and r9['acted'] and r9['gold'] == g9 - 6000 and '강노 연구 중' in r9['st'], '연구가 시작되고 맡은 무장은 "강노 연구 중"으로 묶인다(금 −6,000)')
    close_all(pg)
    r2 = pg.evaluate('''() => { var o = off(X.hi); return [techErr(G.player, 'rep', X.A), techErr(G.player, 'treb2', X.A)]; }''')
    pg.evaluate('''() => { var T = techOf(G.player); T.cur.left = 1; techTick(G.player); EVQ.length = 0; }''')

    print('16. 시설 레벨 올리기')
    pg.evaluate('() => { X.os.forEach(function (o) { if (!jobOf(o)) o.acted = false; }); selectBase(X.A); }'); tab(pg, 'fac')
    rr = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#sheet .row[data-a=plot]'), function (e) { return [+e.getAttribute('data-v'), e.textContent]; })''')
    ok(any(r[0] == pg.evaluate('X.mk') and '올릴 수 있음' in r[1] for r in rr) and not any('합병' in r[1] for r in rr) and not any(r[0] == pg.evaluate('X.ws') and '올릴 수 있음' in r[1] for r in rr), '건설 탭: 올릴 수 있는 시설에 표시가 붙는다(합병 표시는 없다 · 레벨이 없는 공방에는 붙지 않는다)')
    pg.evaluate('() => flowFacility(X.A, X.mk)'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(300)
    f1 = pg.evaluate('''() => ({ cmds: Array.prototype.map.call(document.querySelectorAll('#modal .cmd'), function (e) { return [e.getAttribute('data-a'), e.textContent, e.classList.contains('off')]; }), txt: document.querySelector('#modal .dlg').textContent })''')
    print('    ', f1['cmds'])
    ok(f1['cmds'][0][0] == 'up' and '레벨 올리기' in f1['cmds'][0][1] and ('금 %s' % format(K['up'][1], ',')) in f1['cmds'][0][1] and not f1['cmds'][0][2] and '흡수합병' not in f1['txt'] and '옆의 시설은 그대로' in f1['txt'] and '금 수입 +' in f1['txt'], '시설 창: [흡수합병] 대신 [레벨 올리기](금 %s) — 옆의 시설은 그대로, 늘어나는 수입이 적힌다' % format(K['up'][1], ','))
    B.shot(pg, '16_upgrade', 150); scan3(pg, '#modal .dlg', '시설 창')
    dtap(pg, '#modal [data-a=up]'); pg.wait_for_timeout(450); dtap(pg, '#modal .tr', 0); pv = pg.evaluate('document.querySelector("#modal .dlg-f .pv").textContent')
    ok('Lv1 → Lv2' in pv and ('금 %s' % format(K['up'][1], ',')) in pv and '일' in pv and '묶입니다' in pv, '담당을 고르면 걸리는 날과 값이 적힌다 [%s]' % pv)
    dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(700); close_all(pg)
    f2 = pg.evaluate('''() => { var f = X.A.plots[X.mk].fac; selectBase(X.A); return { up: !!f.up, lv: f.lv, gold: X.A.gold, n: X.A.plots.filter(function (p) { return p.fac; }).length, who: f.up ? f.up.by.map(function (id) { return offStatus(off(id)).replace(/<[^>]+>/g, ''); }) : [] }; }''')
    tab(pg, 'fac'); row = pg.evaluate('''() => { var e = document.querySelector('#sheet .row[data-a=plot][data-v="' + X.mk + '"]'); return e ? e.textContent : ''; }''')
    print('    ', f2, row)
    ok(f2['up'] and f2['lv'] == 1 and f2['n'] == 6 and any('시장 증축 중' in w for w in f2['who']) and 'Lv2로 증축 중' in row, '올리는 동안: 시설은 Lv1 로 돌아가고 담당은 "시장 증축 중", 건설 탭에 "Lv2로 증축 중"')
    f3 = pg.evaluate('''() => { var f = X.A.plots[X.mk].fac, g0 = goldIncome(X.A), t = 0; while (f.up && t < 40) { phaseStart(G.player); t++; } EVQ.length = 0; return { lv: f.lv, t: t, inc: goldIncome(X.A) - g0, n: X.A.plots.filter(function (p) { return p.fac; }).length }; }''')
    ok(f3['lv'] == 2 and f3['inc'] > 0 and f3['n'] == 6, '%d턴 뒤 Lv2 — 금 수입 +%d/월 · 시설 여섯 채 그대로' % (f3['t'], f3['inc']))

    print('50 · 15. 관직 · 보수')
    pg.evaluate('''() => { X.os.forEach(function (o, i) { o.acted = false; o.merit = [5200, 5000, 3300, 2100, 1700, 900, 300][i] || 0; }); var a = X.os[0], b = X.os[1]; a.ldr = 92; a.war = 90; a.int = 55; a.pol = 50; b.ldr = 45; b.war = 40; b.int = 90; b.pol = 93; G.factions[G.player].rankAuto = 0; G.court = 0; selectBase(X.A); }''')      # G.court = 0(v0.39 — 59): 조정이 없는 판으로 본다(군주의 작위가 정하는 임명의 한계는 tests/d56.py 가 본다)
    tab(pg, 'men')
    bt = pg.evaluate('''() => { var e = document.querySelector('#sheet [data-a=ranks]'), s = document.querySelector('#sheet [data-a=summon]'); return [e ? e.textContent : '', e ? e.getBoundingClientRect().bottom <= innerHeight : false, s ? s.textContent : '']; }''')
    ok(bt[0].startswith('관직') and bt[1] and '소환' in bt[2], '인재 탭: 명령 줄에 [관직](v0.39 — 60) · [소환]')
    B.shot(pg, '50_men_tab', 150)
    for w in (360, 412):
        pg.set_viewport_size({'width': w, 'height': 780 if w == 360 else 915}); pg.wait_for_timeout(300)
        vis = pg.evaluate('''() => { var cs = document.querySelectorAll('#sheet .cmds .cmd'), s = document.getElementById('sheet').getBoundingClientRect(), ok = true; for (var i = 0; i < cs.length; i++) { var r = cs[i].getBoundingClientRect(); if (r.bottom > innerHeight + 1 || r.right > innerWidth + 1) ok = false; } return [cs.length, ok]; }''')
        ok(vis[1], '인재 탭 %d: 명령 단추 %d개가 모두 화면 안에 있다' % (w, vis[0]))
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(260)
    tapsel(pg, '#sheet [data-a=ranks]'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(300)
    R = '''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, tab: document.querySelector('#modal .tabs.rkt button.on').textContent, note: document.querySelector('#modal .dlg-b .note').textContent,
      rows: Array.prototype.map.call(document.querySelectorAll('#modal .row.rkr'), function (e) { return [+e.getAttribute('data-v'), e.querySelector('.nm').textContent, e.querySelector('.rkh').textContent, e.querySelector('.rt').textContent, e.querySelector('.ds').textContent]; }), foot: document.querySelector('#modal .dlg-f').textContent })'''
    r1 = pg.evaluate(R); print('    ', r1['head'], r1['tab'], [x[1] for x in r1['rows']][:3])
    ok('관직' in r1['head'] and r1['tab'] == '무관' and len(r1['rows']) == 9 and r1['rows'][0][1].startswith('대장군') and '0 / 1자리' in r1['rows'][0][1] and '비어 있음' in r1['rows'][0][2] and '임명' in r1['rows'][0][3] and '보수 %d' % (K['pay']['base'] + K['pay']['per'] * 12) in r1['rows'][0][4], '관직 창(무관): 대장군부터 중랑장까지 아홉 줄 — 자리 수 · 공적 · 덤 · 보수 · 앉은 사람')
    ok('달마다 보수 합계' in r1['note'] and '달마다 자동 끔' in r1['foot'] and '자동 임명' in r1['foot'], '창 위에 보수 합계, 아래에 [달마다 자동] · [자동 임명]')
    B.shot(pg, '50_ranks', 150); scan3(pg, '#modal .dlg', '관직 창')
    dtap(pg, '#modal .row.rkr[data-v="12"]'); pg.wait_for_timeout(450)
    pk = pg.evaluate('''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, ids: Array.prototype.map.call(document.querySelectorAll('#modal .tr'), function (e) { return +e.getAttribute('data-v'); }), ok: !document.querySelector('#modal [data-a=ok]').disabled })''')
    ok('대장군 임명' in pk['head'] and sorted(pk['ids']) == sorted(pg.evaluate('[X.os[0].id, X.os[1].id]')) and pk['ok'], '대장군 줄을 누르면 공적이 찬 사람(%d명)만 나온다 · 아무도 고르지 않아도 [임명]을 누를 수 있다(해임)' % len(pk['ids']))
    dtap(pg, '#modal .tr[data-v="%d"]' % pg.evaluate('X.os[0].id')); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(500)
    a1 = pg.evaluate('''() => { var o = X.os[0]; return { rk: rankOf(o), name: rankName(o), ldr: o.ldr, war: o.war, cap: cmdCap(o), pay: payOf(o), toast: $('toast').textContent, row: document.querySelector('#modal .row.rkr[data-v="12"] .rkh') ? document.querySelector('#modal .row.rkr[data-v="12"] .rkh').textContent : '' }; }''')
    print('    ', a1)
    ok(a1['rk'] == 12 and a1['name'] == '대장군' and a1['ldr'] == 97 and a1['war'] == 95 and a1['pay'] == K['pay']['base'] + K['pay']['per'] * 12 and '대장군 임명' in a1['toast'] and pg.evaluate('X.os[0].n') in a1['row'], '임명: 대장군 — 통솔 · 무력 +5, 보수 %d [%s]' % (a1['pay'], a1['toast']))
    dtap(pg, '#modal .tabs.rkt button[data-v=c]'); pg.wait_for_timeout(300)
    r2 = pg.evaluate(R); ok(r2['tab'] == '문관' and r2['rows'][0][1].startswith('승상') and '지휘' not in r2['rows'][0][4], '문관 탭: 승상부터 — 지휘 한도의 덤은 적지 않는다')
    dtap(pg, '#modal [data-a=auto]'); pg.wait_for_timeout(400)
    a2 = pg.evaluate('''() => ({ toast: $('toast').textContent, b: rankName(X.os[1]), bint: X.os[1].int, c: rankName(X.os[2]), n4: rankOf(X.os[4]), seats: [4, 5, 6, 7, 8, 9, 10, 11, 12].every(function (r) { return rankHolders(G.player, 'm', r).length <= RANK_SEATS[r] && rankHolders(G.player, 'c', r).length <= RANK_SEATS[r]; }) })''')
    print('    ', a2)
    ok('앉혔습니다' in a2['toast'] and a2['b'] == '승상' and a2['bint'] == 95 and a2['n4'] == 4 and a2['seats'], '[자동 임명]: 빈 자리를 공적 순 · 타고난 줄기대로 채운다(%s — 승상) [%s]' % (pg.evaluate('X.os[1].n'), a2['toast']))
    dtap(pg, '#modal [data-a=tog]'); pg.wait_for_timeout(250); ok(pg.evaluate('G.factions[G.player].rankAuto') == 1 and '달마다 자동 켬' in pg.evaluate('document.querySelector("#modal .dlg-f").textContent'), '[달마다 자동]을 켜고 끈다')
    close_all(pg)
    pg.evaluate('() => { showOfficer(X.os[0]); }'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(300)
    cd = pg.evaluate('''() => ({ rk: document.querySelector('#modal .note.rkn') ? document.querySelector('#modal .note.rkn').textContent : '', st: document.querySelector('#modal .stats').textContent, sup: Array.prototype.map.call(document.querySelectorAll('#modal .bar sup'), function (e) { return e.textContent; }) })''')
    print('    ', cd['rk'], cd['sup'])
    ok('무관' in cd['rk'] and ('보수 달마다 금 %d' % a1['pay']) in cd['rk'] and '통솔 · 무력 +5' in cd['rk'] and '대장군' in cd['st'] and cd['sup'].count('+5') >= 2, '무장 카드: 관직 · 줄기 · 보수 · 덤(능력 막대에 +5)')
    B.shot(pg, '50_card', 150); scan3(pg, '#modal .dlg', '무장 카드'); close_all(pg)
    p1 = pg.evaluate('''async () => { var tot = facOfficers(G.player).reduce(function (s, o) { return s + payOf(o); }, 0); facCities(G.player).forEach(function (b) { b.gold = 3; }); X.os.forEach(function (o) { o.loy = 80; }); REPORT = []; var miss = payMonth();
      return { tot: tot, miss: miss, lo: X.os.filter(function (o) { return o.loy === 78; }).length, log: REPORT.map(function (x) { return typeof x === 'string' ? x : (x.text || x.t || x.msg || JSON.stringify(x)); }).filter(function (x) { return /보수를 주지 못했다/.test(x); }) }; }''')
    print('    ', p1)
    ok(p1['miss'] >= 1 and p1['lo'] >= 1 and len(p1['log']) >= 1 and '충성 −2' in p1['log'][0], '금이 모자란 달: 못 받은 %d명의 충성 −2, 기록에 남는다 [%s]' % (p1['miss'], p1['log'][0] if p1['log'] else ''))
    pg.evaluate('() => { X.A.gold = 40000; }')

    print('38. 소환 · 등용 창의 열 제목')
    s0 = pg.evaluate('''() => { var nb = null; ADJ[X.A.id].forEach(function (e) { var x = G.bases[e.to]; if (!nb && x.kind === 'city') nb = x; }); var was = nb.owner; X.nb = nb;
      var movers = G.officers.filter(function (o) { return o.f === was && o.st === 'active' && o.loc === nb.id; }); movers.forEach(function (o) { fleeOfficer(o, nb.c, nb.r, nb.id); }); nb.owner = G.player; nb.troops = 5000; if (nb.corps) nb.corps = 0; nb.captives = [];
      var mv = X.os.slice(3, 6); mv.forEach(function (o) { o.loc = nb.id; o.acted = false; o.job = null; }); mv[0].ldr = 99; mv[1].ldr = 11; mv[2].ldr = 55; X.mv = mv.map(function (o) { return o.id; }); G.factions[G.player].ap = 900; reindex(); syncScene(); selectBase(X.A);
      return { nb: nb.n, list: summonList(X.A).map(function (o) { return o.id; }), d: travelTurns(nb, X.A) }; }''')
    tab(pg, 'men'); tapsel(pg, '#sheet [data-a=summon]'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(300)
    SM = '''() => ({ head: document.querySelector('#modal .dlg-h h2').textContent, ids: Array.prototype.map.call(document.querySelectorAll('#modal .tr'), function (e) { return +e.getAttribute('data-v'); }), x: Array.prototype.map.call(document.querySelectorAll('#modal .tr .c-x'), function (e) { return e.textContent; }), th: document.querySelector('#modal .th-row').textContent })'''
    m1 = pg.evaluate(SM)
    ok('소환' in m1['head'] and sorted(m1['ids']) == sorted(s0['list']) and set(pg.evaluate('X.mv')) <= set(m1['ids']) and all(s0['nb'] in x for i, x in enumerate(m1['x']) if m1['ids'][i] in pg.evaluate('X.mv')) and '곳 · 날' in m1['th'], '소환 창: 다른 직할 성의 쉬는 무장이 한 줄씩 — 있는 곳과 걸리는 날')
    dtap(pg, '#modal .th-row [data-a=sort][data-v=ldr]'); m2 = pg.evaluate(SM); ld = pg.evaluate('(ids) => ids.map(function (id) { return off(id).ldr; })', m2['ids'])
    ok(ld == sorted(ld, reverse=True) and ld[0] == 99, '열 제목 [통]을 누르면 통솔 내림차순 %s' % ld[:4])
    dtap(pg, '#modal .th-row [data-a=sort][data-v=ldr]'); m3 = pg.evaluate(SM); ld3 = pg.evaluate('(ids) => ids.map(function (id) { return off(id).ldr; })', m3['ids'])
    ok(ld3 == sorted(ld3), '한 번 더 누르면 오름차순')
    DAYS = '(ids) => ids.map(function (id) { return travelTurns(G.bases[off(id).loc], X.A); })'
    dtap(pg, '#modal .th-row [data-a=sort][data-v=_rt]'); m4 = pg.evaluate(SM); dy = pg.evaluate(DAYS, m4['ids'])
    dtap(pg, '#modal .th-row [data-a=sort][data-v=_rt]'); m5 = pg.evaluate(SM); dy5 = pg.evaluate(DAYS, m5['ids'])
    ok(dy == sorted(dy) and dy5 == sorted(dy5, reverse=True) and '▾' in m5['th'], '오른쪽 열 제목 [곳 · 날]을 누르면 가까운 사람부터, 다시 누르면 먼 사람부터 %s' % dy[:5])
    B.shot(pg, '38_summon', 150); scan3(pg, '#modal .dlg', '소환 창')
    dtap(pg, '#modal .th-row [data-a=sort][data-v=ldr]')
    dtap(pg, '#modal .tr[data-v="%d"]' % pg.evaluate('X.mv[0]')); dtap(pg, '#modal .tr[data-v="%d"]' % pg.evaluate('X.mv[2]'))
    pv = pg.evaluate('document.querySelector("#modal .dlg-f .pv").textContent'); ok('2명' in pv and '1개 성에서' in pv and '행동력 10' in pv, '고르면 몇 명 · 몇 성 · 행동력이 적힌다 [%s]' % pv)
    ap0 = pg.evaluate('G.factions[G.player].ap'); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(700)
    m4 = pg.evaluate('''() => ({ st: X.mv.map(function (id) { var o = off(id); return [o.st, o.dest, o.eta]; }), ap: G.factions[G.player].ap, open: !!MODAL })''')
    print('    ', m4)
    ok(m4['st'][0][0] == 'travel' and m4['st'][0][1] == pg.evaluate('X.A.id') and m4['st'][0][2] == s0['d'] and m4['st'][1][0] == 'active' and m4['st'][2][0] == 'travel' and ap0 - m4['ap'] == 10 and not m4['open'], '소환: 고른 두 사람이 길을 떠난다(%d일 뒤 도착 · 행동력 −10)' % (s0['d'] * 10))
    close_all(pg)
    c0 = pg.evaluate('''() => { var eo = G.officers.filter(function (o) { return o.f >= 0 && o.f !== G.player && o.st === 'active' && o.unit === null && !isLord(o) && !bondOf(o); }); X.c1 = eo[0].id; X.c2 = eo[1].id; X.c3 = eo[2].id;
      captureOfficer(eo[0], G.player, X.A); captureOfficer(eo[1], G.player, X.nb); eo.slice(0, 2).forEach(function (o) { o.ask = 0; });
      var fr = G.officers.filter(function (o) { return o.st === 'free'; }).slice(0, 4); fr.forEach(function (o, i) { o.loc = X.A.id; o.war = [30, 95, 60, 77][i]; o.ask = 0; }); X.fr = fr.map(function (o) { return o.id; });
      X.os.forEach(function (o) { if (o.st === 'active' && !jobOf(o)) o.acted = false; }); selectBase(X.A); return { near: captivesNear(X.A).map(function (o) { return o.id; }), nb: X.nb.n, c2: eo[1].n }; }''')
    tab(pg, 'men'); sub = pg.evaluate('document.querySelector("#sheet [data-a=recruit]").textContent'); ok('포로 2' in sub, '등용 단추에 옆 성의 포로도 센다 [%s]' % sub)
    tapsel(pg, '#sheet [data-a=recruit]'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(300)
    RC = '''() => { var hs = document.querySelectorAll('#modal .srt.rth button'), rows = document.querySelectorAll('#modal .row[data-a=t]');
      function x(e) { return Math.round(e.getBoundingClientRect().left); }
      var r0 = rows[0], st = r0 ? r0.querySelectorAll('.st5 > span') : [], ap = r0 ? r0.querySelectorAll('.ap5 > span') : [];
      return { hs: Array.prototype.map.call(hs, function (e) { return [e.getAttribute('data-v'), e.textContent, e.classList.contains('on'), x(e)]; }), rows: Array.prototype.map.call(rows, function (e) { return [+e.getAttribute('data-v'), e.querySelector('.nm').textContent]; }),
        stx: Array.prototype.map.call(st, x), apx: Array.prototype.map.call(ap, x), old: !!document.querySelector('#modal .srt:not(.rth)'), sticky: getComputedStyle(document.querySelector('#modal .srt.rth')).position }; }'''
    q1 = pg.evaluate(RC); print('    ', [h[:3] for h in q1['hs']])
    keys = [h[0] for h in q1['hs']]
    ok(keys == ['ldr', 'war', 'int', 'pol', 'cha', 'p', 'a0', 'a1', 'a2', 'a3', 'a4', 'a5', 'sum'] and [h[1] for h in q1['hs']][:5] == ['통', '무', '지', '정', '매'] and q1['hs'][5][2] and '가능성▾' == q1['hs'][5][1] and q1['sticky'] == 'sticky', '등용 창: 정렬 단추가 줄 위의 열 제목으로 — 통 무 지 정 매 · 가능성 / 창 극 노 기 병기 · 능력 합(스크롤해도 붙어 있다)')
    al = [abs(q1['hs'][i][3] - q1['stx'][i]) for i in range(5)] + [abs(q1['hs'][6 + i][3] - q1['apx'][i]) for i in range(6)]
    ok(len(q1['stx']) == 5 and max(al) <= 3, '열 제목이 줄의 능력 · 적성 칸과 줄이 맞는다(어긋남 %s px)' % al)
    ok(any(r[0] == pg.evaluate('X.c2') and ('포로·' + c0['nb']) in r[1] for r in q1['rows']) and any(r[0] == pg.evaluate('X.c1') and '포로' in r[1] and '·' not in r[1].split('포로')[1][:1] for r in q1['rows']), '옆 성(%s)에 가둔 포로도 대상에 나온다("포로·%s")' % (c0['nb'], c0['nb']))
    B.shot(pg, '38_recruit_head', 150)
    dtap(pg, '#modal .srt.rth [data-v=war]'); q2 = pg.evaluate(RC); here = [r[0] for r in q2['rows'] if r[0] in pg.evaluate('X.fr.concat([X.c1, X.c2])')]; wv = pg.evaluate('(ids) => ids.map(function (id) { return off(id).war; })', here)
    ok(wv == sorted(wv, reverse=True) and [h for h in q2['hs'] if h[0] == 'war'][0][1] == '무▾', '[무]를 누르면 무력 내림차순 %s' % wv)
    dtap(pg, '#modal .srt.rth [data-v=war]'); q3 = pg.evaluate(RC); here3 = [r[0] for r in q3['rows'] if r[0] in pg.evaluate('X.fr.concat([X.c1, X.c2])')]; wv3 = pg.evaluate('(ids) => ids.map(function (id) { return off(id).war; })', here3)
    ok(wv3 == sorted(wv3) and [h for h in q3['hs'] if h[0] == 'war'][0][1] == '무▴', '한 번 더 누르면 오름차순')
    scan3(pg, '#modal .dlg', '등용 창')
    for w in (360, 412):
        pg.set_viewport_size({'width': w, 'height': 780 if w == 360 else 915}); pg.wait_for_timeout(300)
        ov = pg.evaluate('''() => { var d = document.querySelector('#modal .dlg-b'), bad = []; Array.prototype.forEach.call(document.querySelectorAll('#modal .row[data-a=t]'), function (e) { var r = e.getBoundingClientRect(), rt = e.querySelector('.rt'), q = rt ? rt.getBoundingClientRect() : null, st = e.querySelector('.st5').getBoundingClientRect(); if (q && (q.right > r.right + 1 || q.left < st.right - 2)) bad.push(e.querySelector('.nm').textContent); }); return [d.scrollWidth <= d.clientWidth + 1, bad]; }''')
        ok(ov[0] and not ov[1], '등용 창 %d: 가로로 넘치지 않고 능력 칸과 오른쪽 글이 겹치지 않는다 %s' % (w, ov[1]))
    pg.set_viewport_size({'width': 412, 'height': 915}); pg.wait_for_timeout(260)
    pg.evaluate('() => { recruitRoll = function () { return -1; }; }')
    dtap(pg, '#modal .row[data-a=t][data-v="%d"]' % pg.evaluate('X.c2')); pg.wait_for_timeout(450); dtap(pg, '#modal .tr', 0); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(900)
    c1 = pg.evaluate('''() => { var o = off(X.c2); return { f: o.f === G.player, st: o.st, at: o.loc === X.nb.id, left: X.nb.captives.length, dest: o.dest === X.A.id, eta: o.eta === travelTurns(X.nb, X.A) }; }''')
    ok(c1['f'] and c1['st'] == 'travel' and c1['at'] and c1['left'] == 0 and c1['dest'] and c1['eta'], '옆 성(%s)의 포로를 등용했다 — 옥에서 나와 등용한 성으로 온다(v0.40: 전에는 그 성의 무장이 되었다)' % c0['nb'])
    close_all(pg)

    print('39. 포로가 달아난다')
    e1 = pg.evaluate('''async () => { var o = off(X.c1), b = X.A; b.gold = 0; EVQ.length = 0; var n = 0; while (o.st === 'captive' && n < 300) { captiveMonth(); n++; }
      var ev0 = EVQ.filter(function (x) { return x.t === 'news'; })[0]; if (!ev0) return { none: true, st: o.st };
      window._pe = []; clearSel(); hideSheet(); UI.play = { skip: false, rest: [], ans: [], cp: 0 }; $('app').classList.add('playing'); presentEvent(ev0, function () { _pe.push('news'); });
      await new Promise(function (r) { setTimeout(r, 1300); }); var out = { st: o.st, hold: $('play').classList.contains('hold'), cap: $('plMsg').textContent, cls: evClass(ev0) };
      await new Promise(function (r) { setTimeout(r, 2600); }); out.after = _pe.slice(); return out; }''')
    print('    ', e1); B.shot(pg, '39_escape', 100)
    ok(not e1.get('none') and e1['st'] != 'captive' and e1['hold'] and e1['after'] == [] and '달아났습니다' in e1['cap'] and '금이 떨어져' in e1['cap'], '금이 떨어진 성의 포로가 달아나면 알림이 멈춰 선다(누를 때까지) [%s]' % e1.get('cap'))
    pg.touchscreen.tap(200, 300); pg.wait_for_timeout(400)
    ok(pg.evaluate('_pe.slice()') == ['news'], '화면을 누르면 넘어간다')
    pg.evaluate('''() => { UI.play = null; $('app').classList.remove('playing'); talkHide(); showHome(); }''')

    print('도움말 · 판')
    hp = pg.evaluate('''() => { var d = document.createElement('div'); d.innerHTML = HELP_HTML; var t = d.textContent; return { rk: t.indexOf('관직(v0.36)') >= 0 && t.indexOf('자리 수가 정해져 있어') >= 0, pay: t.indexOf('보수(v0.36)') >= 0, cp: t.indexOf('길로 이어진 옆 성에서도') >= 0, ver: GAME_VERSION, merge: t.indexOf('흡수합병') }; }''')
    ok(hp['rk'] and hp['pay'] and hp['cp'] and hp['ver'] == B.VER, '도움말에 관직 · 보수 · 포로가 적혀 있다(%s)' % hp['ver'])

if __name__ == '__main__':
    B.run(steps, 412, 915, 1)
    print('\nFAILS %d %s' % (len(fails), json.dumps(fails, ensure_ascii=False)))
    sys.exit(1 if fails else 0)
