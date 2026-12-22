# v0.31 — 규칙 묶음 3B 를 화면으로 확인한다.          python3 tests/d48.py      찍은 그림은 tests/shots48/
#   보물과 명마(16 — 무장 카드 · [보물] 창 · 하사와 회수 · 탐색) · 결혼과 의형제(34 — [인연 맺기] · 곁에서 거듦) ·
#   설전의 쓸모(25 — 대상 창의 [설전] · 걸어온 설전 · 붙잡기 · 포로 창의 [등용] · 항복 권고) · 기술 연구(32 — [연구] 창 · 병종의 이름과 병사 그림 · 벽력거) · 360 × 640
import sys, os, re, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots48')
os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel
def settle(pg, ms=500):
    pg.wait_for_function('() => UI.anims.length === 0 && !UI.busy', timeout=30000); pg.wait_for_timeout(ms)
def dtap(pg, sel, nth=0):                                # 창의 단추: 창이 그려진 지 0.3초가 지나야 눌린다
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000)
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(260)
def clean(pg): pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); clearSel(); HOME.open = false; if (typeof ocardClose === 'function') ocardClose(); }''')
def said(pg): return pg.evaluate('''() => ($('toast') ? $('toast').textContent : '') + ' | ' + ($('talk') ? $('talk').textContent : '')''')
def duel_auto(pg):                                       # 설전 화면: [맡기기] → 끝날 때까지 → 결과 글 → 닫기
    pg.wait_for_function('() => !!DU', timeout=8000); pg.wait_for_timeout(900)
    kind = pg.evaluate('() => ({ kind: DU.S.kind, cls: $("duel") ? $("duel").className : (document.querySelector(".du-in") ? document.querySelector(".du-in").parentNode.className : ""), a: off(DU.S.a.id).n, d: off(DU.S.d.id).n, human: DU.human, hpD: DU.S.d.max })')
    pg.locator('[data-x=auto]').tap()
    pg.wait_for_function('() => !DU || DU.ended', timeout=60000); pg.wait_for_timeout(700)
    res = pg.evaluate('() => document.getElementById("duRes") ? document.getElementById("duRes").textContent : ""')
    win = pg.evaluate('() => DU ? DU.S.win : null')
    if pg.evaluate('() => !!DU'): pg.locator('[data-x=close]').first.tap()
    pg.wait_for_function('() => !DU', timeout=8000); pg.wait_for_timeout(500)
    kind['res'] = res; kind['win'] = win
    return kind
PREP = ("function boost(b) { b.troops = 900000; b.food = 9000000; b.gold = Math.max(b.gold, 50000); for (var k in b.w) b.w[k] = 900000; G.factions[b.owner].ap = 900; } "
        "function mk(b, type, troops, c, r, o) { boost(b); o = o || idleOfficers(b).filter(function (x) { return !isLord(x); })[0]; var res = cmdDeploy(b, { type: 'sword', ids: [o.id], troops: 1000, food: 4000 }); if (!res.ok) return -1; var u = res.unit; u.born = -9; u.done = false; u.type = type; u.troops = troops; u.max = troops; u.morale = 100; placeUnit(u, c, r); return u.id; } "
        "function foe() { return G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player && idleOfficers(b).length >= 5; })[0]; } "
        "function free(c, r) { var k = K(c, r); return inMap(c, r) && BAT[k] === undefined && !UAT[k] && !PAT[k]; } "
        "function pair(ta, td, n) { n = n || 0; for (var r = 6; r < H - 6; r++) for (var c = 6; c < W - 6; c++) { if (terr(c, r) !== ta || !free(c, r)) continue; var ns = nbrs(c, r); for (var i = 0; i < ns.length; i++) if (terr(ns[i][0], ns[i][1]) === td && free(ns[i][0], ns[i][1]) && n-- <= 0) return [[c, r], ns[i]]; } return null; } "
        "function ring() { for (var r = 8; r < H - 8; r++) for (var c = 8; c < W - 8; c++) { if (terr(c, r) !== 'p' || !free(c, r)) continue; var ns = nbrs(c, r).filter(function (n) { return terr(n[0], n[1]) === 'p' && free(n[0], n[1]); }); if (ns.length === 6) return { d: [c, r], ns: ns }; } return null; } "
        "function acts(a, e) { var u = UMAP[a], d = UMAP[e]; return targetActions(u, { kind: 'unit', u: d, c: d.c, r: d.r }).map(function (x) { return [x.label, !!x.ok, String(x.sub || '').replace(/<[^>]+>/g, ''), x.kind]; }); } "
        "function drop(ids) { (ids || G.units.map(function (u) { return u.id; })).forEach(function (id) { var u = UMAP[id]; if (!u) return; u.off.forEach(function (k) { off(k).unit = null; off(k).acted = false; }); removeUnit(u); }); syncScene(); } "
        "function home() { return G.bases[off(G.factions[G.player].lord).loc]; } ")

print('0. 만든 판')
html = open(os.path.join(B.ROOT, '..', 'dist', 'offline.html'), encoding='utf-8').read()
ok(("var GAME_VERSION = '%s'" % B.VER) in html and 'var ITEMS = [' in html and 'var TIE_K = {' in html and 'var TALK_K = {' in html and 'var YIELD_K = {' in html and 'var TECHS = [' in html, '판 번호 %s · 보물 · 인연 · 설전 · 항복 권고 · 기술 연구의 표가 들어 있다' % B.VER)
ok('<h3>보물과 명마</h3>' in html and '<h3>결혼과 의형제</h3>' in html and '<h3>기술 연구</h3>' in html and '<b>싸움터의 설전</b>' in html and '<b>붙잡기</b>' in html and '<b>항복 권고</b>' in html, '도움말에 보물 · 인연 · 기술 연구 · 싸움터의 설전 · 붙잡기 · 항복 권고가 적혀 있다')
sol = re.search(r'var SOLDIERS=(\{.*?\});\n', html)
keys = sorted(json.loads(sol.group(1)).keys()) if sol else []
ok(all(k in keys for k in ['bow1', 'bow2', 'cav1', 'spear1', 'halberd1', 'ram1', 'ram1_v']) and len(keys) == 19, '병사 그림에 새 병종 일곱 열쇠가 들어 있다(%d가지)' % len(keys))

def errs_here(pg, tag):
    e = pg.evaluate('() => { var x = window.__errs || []; window.__errs = []; return x; }')
    if e: print('     !! 오류(%s):' % tag, e[:3])
def hook(pg): pg.evaluate('''() => { window.__errs = []; window.addEventListener('error', function (e) { window.__errs.push(String(e.error && e.error.stack || e.message).slice(0, 600)); }); }''')

def steps(pg):
    hook(pg); B.start(pg, 0); pg.wait_for_timeout(700); clean(pg)
    # ---------- 1. 보물과 명마 ----------
    print('1. 보물과 명마(16)')
    C = pg.evaluate('''() => { var L = off(G.factions[G.player].lord), lb = offByName('여포');
      function card(x) { showOfficer(x); var m = document.querySelector('#modal .dlg'), n = m.querySelector('.note.itn'), sup = [].slice.call(m.querySelectorAll('.bar.ib b sup')).map(function (e) { return e.textContent; }), bars = [].slice.call(m.querySelectorAll('.bar')).map(function (b) { return [b.querySelector('span').textContent, b.querySelector('b').textContent, [].reduce.call(b.querySelectorAll('u'), function (t, e) { return t + parseFloat(e.style.width); }, 0)]; });
        var r = { note: n ? n.textContent : '', sup: sup, bars: bars, acts: [].slice.call(m.querySelectorAll('.oacts .cmd')).map(function (b) { return [b.getAttribute('data-a'), b.classList.contains('off'), b.textContent]; }) }; closeDialog(); return r; }
      var o = facOfficers(G.player).filter(function (x) { return !isLord(x) && x.unit === null && !itemsOf(x).length && !bondOf(x); })[0];
      return { lord: L.n, L: card(L), lb: card(lb), o: card(o), oname: o.n, oid: o.id, lbWar: lb.war, items: itemsOf(L).map(function (x) { return x.n; }) }; }''')
    print('    ', C['lord'], C['L']['note'], C['L']['sup'], '|', C['lb']['note'], '|', [a[0] for a in C['o']['acts']])
    ok(C['lord'] == '조조' and '의천검' in C['L']['note'] and '무력 +3' in C['L']['note'] and '절영' in C['L']['note'] and '사로잡히지 않음' in C['L']['note'] and C['L']['sup'] == ['+3'], '조조의 카드: 의천검(무력 +3) · 절영(사로잡히지 않음) — 무력 옆에 +3')
    wbar = [b for b in C['lb']['bars'] if b[0] == '무력'][0]
    ok('방천화극' in C['lb']['note'] and '적토' in C['lb']['note'] and C['lbWar'] == 104 and wbar[1].startswith('104') and wbar[2] == 100 and C['lb']['acts'] == [], '여포의 카드: 방천화극 · 적토 — 무력 104(막대는 100%에서 멈춘다) · 남의 무장에게는 단추가 없다')
    ok(C['o']['note'] == '' and [a[0] for a in C['o']['acts']] == ['igive', 'tie'] and C['o']['acts'][0][1] and '보물고가 비었습니다' in C['o']['acts'][0][2], '내 무장의 카드 아래에 [보물 하사](보물고가 비어 꺼져 있다) · [인연 맺기]')
    # [보물] 창
    pg.evaluate('''() => { itemToFac(itemDef('b07'), G.player); itemToFac(itemDef('w10'), G.player); G.factions[G.player].ap = 200; gotoBase(G.bases[off(G.factions[G.player].lord).loc], 'men'); }'''); pg.wait_for_timeout(400)
    I0 = pg.evaluate('''() => { var b = document.querySelector('#sheet [data-a=items]'); return b ? [b.textContent, b.classList.contains('pri')] : null; }''')
    ok(I0 and '보물' in I0[0] and '보물고 2가지' in I0[0] and I0[1], '[인재] 탭에 [보물] 단추 — "%s"' % (I0[0] if I0 else ''))
    tapsel(pg, '#sheet [data-a=items]'); pg.wait_for_timeout(300)
    I1 = pg.evaluate('''() => { var m = document.querySelector('#modal .dlg'), secs = [].slice.call(m.querySelectorAll('.sec')).map(function (s) { return s.textContent; }), rows = [].slice.call(m.querySelectorAll('.row.itr')).map(function (r) { return r.textContent; });
      return { title: m.querySelector('h2').textContent, secs: secs, n: rows.length, give: m.querySelectorAll('[data-a=give]').length, who: m.querySelectorAll('[data-a=who]').length, mine: ITEMS.filter(function (x) { var h = itemHolder(x); return h && h.f === G.player; }).length, rows: rows, fit: m.querySelector('.dlg-b').scrollWidth <= m.querySelector('.dlg-b').clientWidth + 1 }; }''')
    B.shot(pg, '1_items', 200)
    print('    ', I1['secs'], I1['give'], I1['who'], [r for r in I1['rows'] if '여포' in r or '소문' in r][:3])
    ok(I1['title'] == '보물' and I1['n'] == 25 and I1['give'] == 2 and I1['who'] == I1['mine'] and I1['who'] >= len(C['items']) and '보물고 2' in I1['secs'][0] and '천하의 보물' in I1['secs'][2] and I1['fit'], '[보물] 창: 보물고 2 · 우리 무장이 가진 것 %d · 천하의 보물 — 모두 25가지' % I1['who'])
    ok(any('방천화극' in r and '여포' in r for r in I1['rows']) and any('행방을 모름' in r for r in I1['rows']), '남이 가진 것은 누가 가졌는지, 숨은 것은 "행방을 모름"으로 적힌다')
    dtap(pg, '#modal [data-a=give]', 0); pg.wait_for_timeout(300)
    PK = pg.evaluate('''() => { var rows = [].slice.call(document.querySelectorAll('#modal .tr')); return { title: document.querySelector('#modal h2').textContent, n: rows.length, first: rows[0] ? rows[0].querySelector('.c-n').textContent : '' }; }''')
    dtap(pg, '#modal .tr', 0); pv = pg.evaluate('() => document.querySelector("#modal .dlg-f .pv").textContent'); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(500)
    G1 = pg.evaluate('''() => { var it = ITEMS.filter(function (x) { var o = itemHolder(x); return o && o.f === G.player && (x.id === 'b07' || x.id === 'w10'); })[0], o = it ? itemHolder(it) : null; return { it: it ? it.n : '', to: o ? o.n : '', fac: itemsOfFac(G.player).length, modal: !!MODAL, ap: G.factions[G.player].ap }; }''')
    t1 = said(pg); print('    ', PK['title'], '|', pv, '|', t1[:80])
    ok('하사 — 누구에게' in PK['title'] and PK['n'] > 5 and G1['to'] and G1['fac'] == 1 and '하사했습니다' in t1 and G1['ap'] == 195 and not G1['modal'], '[하사] → 무장을 고르면 %s 이(가) %s 을(를) 받는다(행동력 5)' % (G1['to'], G1['it']))
    # 무장 카드에서 회수 · 하사
    R1 = pg.evaluate('''(nm) => { var o = offByName(nm); o.loy = 80; if (bondOf(o)) return { skip: true }; showOfficer(o); return { acts: [].slice.call(document.querySelectorAll('#modal .oacts .cmd')).map(function (b) { return b.getAttribute('data-a'); }), loy: o.loy, war: o.war, ldr: o.ldr }; }''', G1['to'])
    if not R1.get('skip'):
        dtap(pg, '#modal [data-a=itake]'); pg.wait_for_timeout(200)
        T0 = pg.evaluate('() => ({ title: document.querySelector("#modal h2").textContent, rows: document.querySelectorAll("#modal [data-a=t]").length, note: document.querySelector("#modal .note").textContent })')
        dtap(pg, '#modal [data-a=t]', 0); pg.wait_for_timeout(400)
        R2 = pg.evaluate('''(nm) => { var o = offByName(nm); return { loy: o.loy, n: itemsOf(o).length, fac: itemsOfFac(G.player).length, back: MODAL ? document.querySelector('#modal h2').textContent : '', acts: [].slice.call(document.querySelectorAll('#modal .oacts .cmd')).map(function (b) { return b.getAttribute('data-a'); }), toast: $('toast').textContent }; }''', G1['to'])
        print('    ', T0['title'], '|', R2)
        ok('itake' in R1['acts'] and '보물 회수' in T0['title'] and T0['rows'] == 1 and '충성 −20' in T0['note'] and R2['loy'] == 60 and R2['n'] == 0 and R2['fac'] == 2 and '거두었습니다' in R2['toast'] and G1['to'] in R2['back'] and 'itake' not in R2['acts'], '무장 카드의 [회수]: 충성 80 → 60 · 보물고로 돌아오고 카드로 돌아온다')
        dtap(pg, '#modal [data-a=igive]'); pg.wait_for_timeout(200); dtap(pg, '#modal [data-a=g]', 0); pg.wait_for_timeout(400)
        R3 = pg.evaluate('''(nm) => { var o = offByName(nm); return { loy: o.loy, n: itemsOf(o).length, note: (document.querySelector('#modal .note.itn') || {}).textContent || '' }; }''', G1['to'])
        ok(R3['loy'] == 72 and R3['n'] == 1 and '보물' in R3['note'], '무장 카드의 [보물 하사]: 충성 60 → 72 · 카드에 보물이 적힌다')
    clean(pg)
    # 탐색으로 찾는다
    S0 = pg.evaluate('''() => { var b = G.bases[off(G.factions[G.player].lord).loc]; itemHide(itemDef('b08'), b.id); G.factions[G.player].ap = 200; window.__om = omenRoll; omenRoll = function (k, m) { return String(k).indexOf('i|') === 0 ? 0 : 99; }; gotoBase(b, 'men'); return { hid: itemsHiddenAt(b).length }; }''')
    pg.wait_for_timeout(300); tapsel(pg, '#sheet [data-a=search]'); pg.wait_for_timeout(300)
    dtap(pg, '#modal .tr', 0); pv2 = pg.evaluate('() => document.querySelector("#modal .dlg-f .pv").textContent'); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(500)
    t2 = said(pg); S1 = pg.evaluate('''() => { omenRoll = window.__om; return { fac: itemsOfFac(G.player).map(function (x) { return x.id; }), hid: itemsHiddenAt(G.bases[off(G.factions[G.player].lord).loc]).length }; }''')
    print('    ', pv2, '|', t2[:90])
    ok(S0['hid'] == 1 and '숨어 있다는 소문' in pv2 and '전국책' in pv2 and '전국책' in t2 and '찾았습니다' in t2 and '보물고로' in t2 and 'b08' in S1['fac'] and S1['hid'] == 0, '보물이 숨은 성에서는 탐색 창에 소문이 적히고, 찾으면 보물고로 들어온다')
    clean(pg); errs_here(pg, '1')

    # ---------- 2. 결혼과 의형제 ----------
    print('2. 결혼과 의형제(34)')
    T = pg.evaluate('() => { ' + PREP + ''' var me = G.player, hb = home(); boost(hb);
      var P = G.officers.filter(function (o) { return o.f === me && o.st === 'active' && !isLord(o) && !bondOf(o) && !swornHas(o) && !isWoman(o) && !spouseOf(o) && o.unit === null; }), A = P[0], Bo = P[1], Cm = P[2];
      [A, Bo, Cm].forEach(function (o) { o.loc = hb.id; o.merit = 2000; o.loy = 75; o.acted = false; });
      var Wm = G.officers.filter(function (o) { return isWoman(o) && o.st !== 'dead' && !spouseOf(o) && o.by && ageOf(o) >= 18 && ageOf(o) <= 35 && !kinOf(Cm, o); })[0];
      Wm.f = me; Wm.st = 'active'; Wm.loc = hb.id; Wm.unit = null; Wm.loy = 70; Wm.pf = me; Wm.acted = false;
      window.__T = { a: A.id, b: Bo.id, c: Cm.id, w: Wm.id }; showOfficer(A);
      var btn = document.querySelector('#modal [data-a=tie]'); return { a: A.n, b: Bo.n, c: Cm.n, w: Wm.n, btn: btn ? [btn.classList.contains('off'), btn.textContent] : null, gold: hb.gold, hb: hb.id }; }''')
    ok(T['btn'] and not T['btn'][0] and '의형제 · 혼인' in T['btn'][1] and '금 1,000' in T['btn'][1], '맺을 사람이 있으면 [인연 맺기]가 켜진다("%s")' % (T['btn'][1] if T['btn'] else ''))
    dtap(pg, '#modal [data-a=tie]'); pg.wait_for_timeout(200)
    TL = pg.evaluate('''() => { var rows = [].slice.call(document.querySelectorAll('#modal .rows .row')); return { title: document.querySelector('#modal h2').textContent, rows: rows.map(function (r) { return [r.getAttribute('data-a'), +r.getAttribute('data-v'), r.querySelector('.nm').textContent]; }), note: document.querySelector('#modal .note').textContent + ' ' + ((document.querySelector('#modal details.tiem') || {}).textContent || '') }; }''')      # v0.34(11): 풀이의 뒤쪽은 [자세히]에 접어 두었다
    B.shot(pg, '2_tie', 100)
    swb = [i for i, r in enumerate(TL['rows']) if r[0] == 'sworn' and r[1] == pg.evaluate('() => __T.b')]
    wed = [i for i, r in enumerate(TL['rows']) if r[0] == 'wed']
    print('    ', TL['title'], [(r[0], r[2]) for r in TL['rows']][:6])
    ok('인연 맺기' in TL['title'] and len(swb) == 1 and len(wed) >= 1 and '공적 1,200' in TL['note'] and all(r[0] in ('sworn', 'wed') for r in TL['rows']), '맺을 수 있는 사람이 줄마다 [의형제] · [혼인]으로 적힌다(%d줄)' % len(TL['rows']))
    dtap(pg, '#modal .rows .row', swb[0]); pg.wait_for_timeout(500)
    sc3 = pg.evaluate('''() => ({ head: MODAL ? document.querySelector('#modal h2').textContent : '', pv: (document.querySelector('#modal .dlg-f .pv') || {}).textContent || '', pic: !!document.querySelector('#modal .tsc-pic') })''')      # v0.37(13): 맺는 자리(장면 그림과 주고받는 말)가 먼저 뜬다
    for _i in range(4): dtap(pg, '#modal [data-a=nx]'); pg.wait_for_timeout(120)
    pg.wait_for_timeout(300)
    T1 = pg.evaluate('''() => { var A = off(__T.a), Bo = off(__T.b), n = document.querySelector('#modal .note.tin'); return { tie: tieDynName(A, Bo), loy: [A.loy, Bo.loy], note: n ? n.textContent : '', back: MODAL ? document.querySelector('#modal h2').textContent : '', n: G.ties.length }; }''')
    t3 = sc3['pv']; print('    ', T1, '|', sc3)
    ok(sc3['head'] == '의형제의 맹세' and sc3['pic'], '맺는 자리가 뜬다(v0.37) [%s]' % sc3['head'])
    ok(T1['tie'] == '의형제' and T1['loy'] == [100, 100] and '의형제를 맺었습니다' in t3 and ('의형제 ' + T['b']) in T1['note'] and T['a'] in T1['back'], '%s · %s 이(가) 의형제를 맺는다 — 충성 100 · 카드에 "의형제 %s"' % (T['a'], T['b'], T['b']))
    clean(pg)
    pg.evaluate('() => showOfficer(off(__T.c))'); dtap(pg, '#modal [data-a=tie]'); pg.wait_for_timeout(200)
    wi = pg.evaluate('''() => { var rows = [].slice.call(document.querySelectorAll('#modal .rows .row')); for (var i = 0; i < rows.length; i++) if (rows[i].getAttribute('data-a') === 'wed' && +rows[i].getAttribute('data-v') === __T.w) return i; return -1; }''')
    dtap(pg, '#modal .rows .row', wi); pg.wait_for_timeout(500)
    t4 = pg.evaluate('''() => (MODAL ? document.querySelector('#modal h2').textContent : '') + ' | ' + ((document.querySelector('#modal .dlg-f .pv') || {}).textContent || '')''')      # v0.37(13): 혼례의 자리
    for _i in range(4): dtap(pg, '#modal [data-a=nx]'); pg.wait_for_timeout(120)
    pg.wait_for_timeout(300)
    T2 = pg.evaluate('''() => { var Cm = off(__T.c), Wm = off(__T.w), n = document.querySelector('#modal .note.tin'); return { tie: tieDynName(Cm, Wm), sp: spouseOf(Cm) === Wm, note: n ? n.textContent : '' }; }''')
    ok(wi >= 0 and T2['tie'] == '부부' and T2['sp'] and '혼인했습니다' in t4 and ('배우자 ' + T['w']) in T2['note'], '%s · %s 이(가) 혼인한다 — 카드에 "배우자 %s"' % (T['c'], T['w'], T['w']))
    clean(pg)
    # 곁에서 거듦
    U = pg.evaluate('() => { ' + PREP + ''' var hb = home(), E = foe(), R = ring(); drop();
      var d = mk(E, 'sword', 60000, R.d[0], R.d[1]), a = mk(hb, 'spear', 6000, R.ns[0][0], R.ns[0][1], off(__T.a)), s = mk(hb, 'spear', 6000, R.ns[2][0], R.ns[2][1], off(__T.b));
      UMAP[d].morale = 100; off(UMAP[d].off[0]).sk = ''; off(__T.a).sk = ''; off(__T.b).sk = '';
      clearSel(); syncScene(); jumpTo(R.d[0], R.d[1], 1.5, 0.4, 80);
      var ex = attackExpect(UMAP[a], UMAP[d]); return { a: a, s: s, d: d, at: R.d, t0: UMAP[d].troops, sup: ex.sup ? [ex.sup.who, ex.sup.label, Math.round(ex.sup.dmg)] : null }; }''')
    settle(pg, 400)
    pg.evaluate('(a) => selectUnit(UMAP[a])', U['a']); pg.wait_for_timeout(400)
    B.taphex(pg, U['at'][0], U['at'][1]); pg.wait_for_timeout(500)
    labels = pg.evaluate('''() => [].slice.call(document.querySelectorAll('#sheet [data-a=act]')).map(function (b) { return b.querySelector('b').textContent.replace(/\\s.*$/, ''); })''')
    pg.locator('#sheet [data-a=act]').nth(labels.index('공격')).tap(); pg.wait_for_timeout(200); settle(pg, 600)
    U1 = pg.evaluate('''([s, d, t0]) => ({ lost: t0 - UMAP[d].troops, sDone: UMAP[s].done, sTroops: UMAP[s].troops })''', [U['s'], U['d'], U['t0']])
    t5 = said(pg); B.shot(pg, '2_support', 100); print('    ', U['sup'], labels, '|', t5[:110])
    ok(U['sup'] and U['sup'][0] == T['b'] and U['sup'][1] == '의형제' and ('의형제 ' + T['b']) in t5 and '거들어' in t5 and U1['lost'] > 0 and not U1['sDone'] and U1['sTroops'] == 6000 and '설전' in labels, '%s 이(가) 치면 곁의 의형제 %s 이(가) 거든다 — 알림 줄에 적히고 거든 부대는 행동을 쓰지 않는다' % (T['a'], T['b']))
    clean(pg); errs_here(pg, '2')

    # ---------- 3. 설전의 쓸모 ----------
    print('3. 설전의 쓸모(25)')
    D = pg.evaluate('() => { ' + PREP + ''' var hb = home(), E = foe(), P = pair('p', 'p'); drop();
      var a = mk(hb, 'spear', 6000, P[0][0], P[0][1]), e = mk(E, 'sword', 6000, P[1][0], P[1][1]);
      uTalker(UMAP[a]).int = 100; uTalker(UMAP[e]).int = 40; UMAP[e].off.forEach(function (k) { off(k).sk = ''; });
      window.__dr = debateRoll; debateRoll = function () { return 0; };
      clearSel(); syncScene(); jumpTo(P[0][0], P[0][1], 1.5, 0.4, 80);
      return { a: a, e: e, at: P, acts: acts(a, e).filter(function (x) { return x[3] === 'debate'; }), m0: UMAP[e].morale, um0: UMAP[a].morale, me: uTalker(UMAP[a]).n, en: uTalker(UMAP[e]).n }; }''')
    settle(pg, 400)
    ok(len(D['acts']) == 1 and D['acts'][0][0] == '설전' and D['acts'][0][1] and '응할 확률' in D['acts'][0][2] and '지력 100 : 40' in D['acts'][0][2], '대상 창에 [설전]이 뜬다("%s")' % (D['acts'][0][2] if D['acts'] else ''))
    pg.evaluate('(a) => selectUnit(UMAP[a])', D['a']); pg.wait_for_timeout(400)
    B.taphex(pg, D['at'][1][0], D['at'][1][1]); pg.wait_for_timeout(500)
    labels = pg.evaluate('''() => [].slice.call(document.querySelectorAll('#sheet [data-a=act]')).map(function (b) { return b.querySelector('b').textContent.replace(/\\s.*$/, ''); })''')
    pg.locator('#sheet [data-a=act]').nth(labels.index('설전')).tap()
    K1 = duel_auto(pg); B.shot(pg, '3_debate_end', 100)
    D1 = pg.evaluate('''([a, e, m0, um0]) => { debateRoll = window.__dr; var u = UMAP[a], d = UMAP[e]; return { dm: m0 - d.morale, um: um0 - u.morale, st: d.status, done: u.done, tr: [u.troops, d.troops], busy: UI.busy }; }''', [D['a'], D['e'], D['m0'], D['um0']])
    t6 = said(pg); print('    ', K1, D1, '|', t6[:90])
    ok(K1['kind'] == 'talk' and K1['a'] == D['me'] and K1['d'] == D['en'] and K1['human'] == 'a', '누르면 설전 화면이 뜬다 — %s 대 %s(지력이 가장 높은 사람끼리)' % (K1['a'], K1['d']))
    ok(K1['win'] == 'a' and D1['dm'] in (20, 30) and D1['um'] == 5 and D1['tr'] == [6000, 6000] and D1['done'] and not D1['busy'] and '기력 -' in K1['res'] and '설전' in t6 and (D['me'] + ' 승') in t6, '이기면 적 부대 기력 −%d · 내 부대는 건 값 10 에서 +5 · 병력은 그대로' % D1['dm'])
    clean(pg); errs_here(pg, '3a')
    # 걸어온 설전
    Q = pg.evaluate('() => { ' + PREP + ''' var hb = home(), E = foe(), P = pair('p', 'p'); drop();
      var a = mk(hb, 'spear', 6000, P[0][0], P[0][1]), e = mk(E, 'sword', 6000, P[1][0], P[1][1]);
      uTalker(UMAP[a]).int = 60; uTalker(UMAP[e]).int = 95; UMAP[e].morale = 100; UMAP[a].morale = 80;
      var want = aiWantsTalk(UMAP[e], UMAP[a]), okA = aiDebate(UMAP[e], UMAP[a]); EVQ.length = 0;
      var todo = (typeof todoList === 'function' ? todoList() : []);
      clearSel(); syncScene(); jumpTo(P[0][0], P[0][1], 1.5, 0.4, 80);
      flowTalkAsk(e, a);
      return { a: a, e: e, want: want, ok: okA, n: talkAsks().length, title: MODAL ? document.querySelector('#modal h2').textContent : '', btns: [].slice.call(document.querySelectorAll('#modal .cmds .cmd')).map(function (b) { return b.textContent; }), txt: MODAL ? document.querySelector('#modal .dlg-b').textContent : '' }; }''')
    B.shot(pg, '3_talkask', 200)
    ok(Q['want'] and Q['ok'] and Q['n'] == 1 and '설전 신청' in Q['title'] and len(Q['btns']) == 2 and '받아들인다' in Q['btns'][0] and '받지 않는다' in Q['btns'][1] and '병력은 줄지 않습니다' in Q['txt'], 'AI 가 설전을 걸어오면 답하는 창이 뜬다(%s)' % Q['title'])
    dtap(pg, '#modal [data-a=no]'); pg.wait_for_timeout(400)
    Q1 = pg.evaluate('([a]) => ({ mor: 80 - UMAP[a].morale, n: talkAsks().length, modal: !!MODAL })', [Q['a']])
    t7 = said(pg)
    ok(Q1['mor'] == 5 and Q1['n'] == 0 and not Q1['modal'] and '설전을 받지 않았습니다' in t7, '받지 않으면 내 부대 기력 −5')
    clean(pg); errs_here(pg, '3b')
    # 붙잡기
    Hd = pg.evaluate('() => { ' + PREP + ''' drop(); TALK_K.hold = 1; var me = G.player, my = null, eb = null;
      G.bases.forEach(function (b) { if (my || b.owner !== me || b.kind !== 'city') return; ADJ[b.id].forEach(function (x) { var nb = G.bases[x.to]; if (!my && nb.owner >= 0 && nb.owner !== me && nb.kind === 'city') { my = b; eb = nb; } }); });
      var t = G.officers.filter(function (o) { return o.f === me && o.st === 'active' && !isLord(o) && !bondOf(o) && !tieMate(o) && facAdv(me) !== o && o.unit === null; })[0]; t.loc = my.id; t.loy = 55; t.acted = false;
      var o = baseOfficers(eb).filter(function (x) { return !isLord(x); })[0]; o.acted = false; o.cha = 95; o.int = 30; G.factions[eb.owner].ap = 200; G.peace.until = 0;
      var g = poachGuard(t); g.int = 100;
      window.__rr = recruitRoll; recruitRoll = function () { return 0; };
      var r = cmdRecruit(eb, o.id, t.id); recruitRoll = window.__rr; EVQ.length = 0;
      window.__H = { t: t.id, o: o.id, f: eb.owner, g: g.id };
      flowPoachHold(t.id);
      return { held: !!r.held, n: poachHolds().length, t: t.n, o: o.n, g: g.n, loy: t.loy, title: MODAL ? document.querySelector('#modal h2').textContent : '', btns: [].slice.call(document.querySelectorAll('#modal .cmds .cmd')).map(function (b) { return b.textContent; }), acted: t.acted }; }''')
    B.shot(pg, '3_hold', 200); print('    ', Hd)
    ok(Hd['held'] and Hd['n'] == 1 and Hd['acted'] and '떠나려 합니다' in Hd['title'] and Hd['t'] in Hd['title'] and len(Hd['btns']) == 2 and '설전으로 붙잡는다' in Hd['btns'][0] and Hd['g'] in Hd['btns'][0] and '보내 준다' in Hd['btns'][1], 'AI 가 내 무장(%s)을 데려가려 하면 붙잡는 창이 뜬다 — 나설 사람 %s' % (Hd['t'], Hd['g']))
    dtap(pg, '#modal [data-a=yes]')
    K2 = duel_auto(pg)
    H1 = pg.evaluate('''() => { var t = off(__H.t); return { mine: t.f === G.player, loy: t.loy, n: (G.holds || []).length }; }''')
    t8 = said(pg); print('    ', K2['a'], K2['d'], K2['win'], H1, '|', t8[:90])
    ok(K2['kind'] == 'talk' and K2['a'] == Hd['g'] and K2['d'] == Hd['o'] and H1['n'] == 0 and ((K2['win'] == 'a' and H1['mine'] and H1['loy'] == Hd['loy'] + 10 and '붙잡았습니다' in t8) or (K2['win'] != 'a' and not H1['mine'])), '설전으로 붙잡는다: %s 대 %s — %s' % (K2['a'], K2['d'], '이겨서 남았다(충성 +10)' if H1['mine'] else '져서 떠났다'))
    ok(K2['win'] == 'a', '지력 100 대 30 이면 이긴다(이 판에서는 %s)' % K2['win'])
    pg.evaluate('() => { TALK_K.hold = 0; }'); clean(pg); errs_here(pg, '3d')
    # v0.41: 포로는 등용 창에서 — 고르면 보낼 사람을 고르는 표(설전 단추) 위에 [해방] · [참수]
    Cp = pg.evaluate('() => { ' + PREP + ''' var hb = home(), E = foe(), c = baseOfficers(E).filter(function (x) { return !isLord(x) && !bondOf(x); })[0]; captureOfficer(c, G.player, hb); G.factions[G.player].ap = 200; idleOfficers(hb).forEach(function (o) { o.acted = false; });
      flowRecruit(hb); return { c: c.n, id: c.id, row: !!document.querySelector('#modal [data-a=t][data-v="' + c.id + '"]') }; }''')
    dtap(pg, '#modal [data-a=t][data-v="%d"]' % Cp['id'], 0); pg.wait_for_timeout(300)
    Cq = pg.evaluate('''() => ({ title: MODAL ? document.querySelector('#modal h2').textContent : '', alt: (document.querySelector('#modal [data-a=alt]') || {}).textContent || '', btns: [].slice.call(document.querySelectorAll('#modal .cpx button')).map(function (b) { return b.textContent; }) })''')
    ok(Cp['row'] and Cp['c'] in Cq['title'] and '등용' in Cq['title'] and Cq['alt'] == '설전' and Cq['btns'] == ['해방', '참수'], '등용 창에서 포로를 고르면 보낼 사람을 고르는 표(설전 단추)와 %s: %s' % (Cq['btns'], Cq['title']))
    clean(pg); errs_here(pg, '3c')
    # 항복 권고
    Y = pg.evaluate('() => { ' + PREP + ''' drop(); var me = G.player, my = null, eb = null;
      G.bases.forEach(function (b) { if (my || b.owner !== me || b.kind !== 'city') return; ADJ[b.id].forEach(function (x) { var nb = G.bases[x.to]; if (!my && nb.owner >= 0 && nb.owner !== me && nb.kind === 'city') { my = b; eb = nb; } }); });
      var t = eb.owner; G.bases.forEach(function (b) { if (b.owner === t && b.id !== eb.id) { baseOfficers(b).forEach(function (o) { o.loc = eb.id; }); b.owner = -1; b.troops = 0; } });
      eb.troops = 3000; my.troops = 90000; G.factions[me].ap = 200; idleOfficers(my).forEach(function (o) { o.acted = false; });
      var other = -1; for (var f = 0; f < G.factions.length; f++) if (f !== me && f !== t && G.factions[f].alive && facCities(f).length >= 2) { other = f; break; }
      window.__Y = { my: my.id, t: t, eb: eb.id, other: other };
      flowDipFac(my, other); var y0 = !!document.querySelector('#modal [data-a=yield]'); closeDialog();
      flowDipFac(my, t); var yb = document.querySelector('#modal [data-a=yield]');
      return { can: yieldCan(me, t), name: facName(t), y0: y0, btn: yb ? [yb.classList.contains('off'), yb.textContent] : null, lord: off(G.factions[t].lord).n }; }''')
    B.shot(pg, '3_yield', 200); print('    ', Y)
    ok(Y['can'] == '' and not Y['y0'] and Y['btn'] and not Y['btn'][0] and '항복 권고' in Y['btn'][1] and '받아들일 확률' in Y['btn'][1], '외교 창: 도시가 하나만 남은 %s군에게만 [항복 권고]가 보인다("%s")' % (Y['name'], Y['btn'][1] if Y['btn'] else ''))
    dtap(pg, '#modal [data-a=yield]'); pg.wait_for_timeout(300)
    Yp = pg.evaluate('''() => ({ title: document.querySelector('#modal h2').textContent, alt: (document.querySelector('#modal [data-a=alt]') || {}).textContent || '' })''')
    pg.evaluate('() => { window.__rnd = rnd; rnd = function () { return 0; }; }')
    dtap(pg, '#modal .tr', 0); pv3 = pg.evaluate('() => document.querySelector("#modal .dlg-f .pv").textContent'); dtap(pg, '#modal [data-a=ok]'); errs_here(pg, '3e-ok')
    try: pg.wait_for_function('() => { var f = $("fallen"); return f && !f.hidden && f.classList.contains("on"); }', timeout=6000)
    except Exception as ex: print('     (항복 화면이 뜨지 않았다)')
    pg.wait_for_timeout(500)
    Y1 = pg.evaluate('''() => { rnd = window.__rnd; var t = __Y.t, f = $('fallen'); return { alive: G.factions[t].alive, mine: G.bases[__Y.eb].owner === G.player, lordMine: off(G.factions[t].lord).f === G.player, fl: f && !f.hidden ? f.textContent : '', seal: f && f.querySelector('.fl-seal') ? f.querySelector('.fl-seal').textContent : '', over: G.over }; }''')
    t9 = said(pg); B.shot(pg, '3_yield_done', 300); print('    ', Yp['title'], '|', pv3[:80], '|', Y1, '|', t9[:80])
    ok('항복 권고 — 누구를' in Yp['title'] and Yp['alt'] == '설전' and '받아들일 확률' in pv3 and '바탕 10' in pv3, '보낼 사람을 고르는 표: 확률과 그 내역이 적히고 [설전]으로 담판할 수도 있다')
    ok(not Y1['alive'] and Y1['mine'] and Y1['lordMine'] and Y1['seal'] == '降' and (Y['name'] + '군 항복') in Y1['fl'] and '권고를 받아들여' in Y1['fl'], '받아들이면 %s군의 성과 무장(군주 %s 포함)이 우리 것이 되고 "항복" 화면이 뜬다' % (Y['name'], Y['lord']))
    pg.evaluate('''() => { if (FALLEN) hideFallen(true); }'''); clean(pg); errs_here(pg, '3e')

    # ---------- 4. 기술 연구 ----------
    print('4. 기술 연구(32)')
    R0 = pg.evaluate('() => { ' + PREP + ''' var hb = home(); boost(hb); G.factions[G.player].ap = 200; var w36 = idleOfficers(hb).filter(function (x) { return !isLord(x); })[0]; w36.int = Math.max(w36.int, 80); window.W36 = w36.id;      // v0.36: 연구를 맡을 사람(지력이나 정치 70 이상)
      gotoBase(hb, 'home'); var b = document.querySelector('#sheet [data-a=tech]');
      return { btn: b ? b.textContent : '', sm: !!hasFac(hb, 'smithy'), st: !!hasFac(hb, 'stable'), ws: !!hasFac(hb, 'workshop'), gold: hb.gold, cmdsBottom: Math.round(document.querySelector('#sheet .cmds').getBoundingClientRect().bottom), barTop: Math.round($('bar') ? $('bar').getBoundingClientRect().top : innerHeight) }; }''')
    pg.wait_for_timeout(300)
    ok('연구' in R0['btn'] and '상위 병종 · 10가지' in R0['btn'] and R0['sm'] and R0['cmdsBottom'] <= R0['barTop'], '[내정] 탭에 [연구] 단추("%s") — 명령 단추는 밀려 내려가지 않는다(단추 끝 %d ≤ 아래 줄 %d)' % (R0['btn'], R0['cmdsBottom'], R0['barTop']))
    tapsel(pg, '#sheet [data-a=tech]'); pg.wait_for_timeout(300)
    R1 = pg.evaluate('''() => { var rows = [].slice.call(document.querySelectorAll('#modal .row.tcr')); return { title: document.querySelector('#modal h2').textContent, rows: rows.map(function (r) { return [r.getAttribute('data-v'), r.querySelector('.nm').textContent, r.querySelector('.rt').textContent, r.querySelector('.tcc').textContent.replace(/[ \u00a0]+/g, ' ')]; }), fit: document.querySelector('#modal .dlg-b').scrollWidth <= document.querySelector('#modal .dlg-b').clientWidth + 1 }; }''')
    B.shot(pg, '4_tech', 200); print('    ', [(r[0], r[2]) for r in R1['rows']])
    by = dict((r[0], r) for r in R1['rows'])
    ok('기술 연구' in R1['title'] and len(R1['rows']) == 10 and '강노병' in by['xbow'][1] and by['xbow'][2] == '연구' and '강노' in by['rep'][2] and '금 6,000 · 120일 · 대장간' in by['xbow'][3] and '담당 지력/정치 70+' in by['xbow'][3] and '대장간 Lv2' in by['rep'][3] and R1['fit'],
       '[연구] 창(v0.36): 열 가지가 값 · 기간 · 시설 · 맡을 사람의 조건과 함께 적힌다 — 강노는 [연구], 연노는 강노 다음 [%s]' % by['xbow'][3])
    ok((R0['st'] or '마구간' in by['armor'][2]) and (R0['ws'] or '공방' in by['treb'][2]), '시설이 없는 연구는 까닭이 적힌다(기갑 "%s" · 벽력거 "%s")' % (by['armor'][2], by['treb'][2]))
    dtap(pg, '#modal .row.tcr[data-v=xbow]'); pg.wait_for_timeout(450)
    pk36 = pg.evaluate('''() => ({ head: (document.querySelector('#modal .dlg-h h2') || {}).textContent || '', has: !!document.querySelector('#modal .tr[data-v="' + W36 + '"]') })''')
    ok('강노 연구 — 맡을 무장' in pk36['head'] and pk36['has'], '강노를 누르면 맡을 무장을 고른다(v0.36) [%s]' % pk36['head'])
    dtap(pg, '#modal .tr[data-v="%d"]' % pg.evaluate('W36')); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(600)
    t36 = pg.evaluate('$("toast").textContent'); pg.evaluate('() => { if (!MODAL) flowTech(G.bases[off(G.factions[G.player].lord).loc]); }'); pg.wait_for_timeout(400)
    R2 = pg.evaluate('''() => { var T = techOf(G.player), q = function (id) { var r = document.querySelector('#modal .row.tcr[data-v=' + id + '] .rt'); return r ? r.textContent : ''; }; return { cur: T.cur ? [T.cur.id, T.cur.left] : null, by: T.cur ? T.cur.by === W36 : false, rt: q('xbow'), rt2: q('pike'), sub: (document.querySelector('#sheet [data-a=tech]') || {}).textContent || '', gold: G.bases[off(G.factions[G.player].lord).loc].gold }; }''')
    R2['toast'] = t36; print('    ', R2)
    ok(R2['cur'] == ['xbow', 12] and R2['by'] and '120일' in R2['rt'] and '남음' in R2['rt'] and '강노 중' in R2['rt2'] and '연구를 시작했습니다' in R2['toast'] and '노병 → 강노병' in R2['toast'] and '강노 · 120일 남음' in R2['sub'] and R0['gold'] - R2['gold'] == 6000, '맡을 무장을 고르면 연구가 시작된다(금 6,000 · 120일) — 다른 연구는 그동안 못 한다')
    clean(pg)
    N = pg.evaluate('() => { ' + PREP + ''' var hb = home(), E = foe(), P = pair('p', 'p'); drop(); EVQ.length = 0;
      var a = mk(hb, 'bow', 6000, P[0][0], P[0][1]), e = mk(E, 'bow', 6000, P[1][0], P[1][1]);
      techOf(G.player).cur.left = 1; var t = techTick(G.player), news = EVQ.filter(function (x) { return x.t === 'news'; }).map(function (x) { return x.text; }); EVQ.length = 0;
      clearSel(); syncScene(); selectUnit(UMAP[a]); var sub = document.querySelector('#sheet .sh-sub').textContent; clearSel(); selectUnit(UMAP[e]); var subE = document.querySelector('#sheet .sh-sub').textContent; clearSel();
      syncScene(); var so = R3.units[a] && R3.units[a].sol ? R3.units[a].sol.name : '', se = R3.units[e] && R3.units[e].sol ? R3.units[e].sol.name : '';
      return { done: !!t, has: techHas(G.player, 'xbow'), news: news, sub: sub, subE: subE, sol: so, solE: se, a: a, e: e, at: P }; }''')
    pg.wait_for_timeout(400); B.shot(pg, '4_xbow', 300); print('    ', N['news'][:1], N['sub'][:20], N['subE'][:20], N['sol'], N['solE'])
    ok(N['done'] and N['has'] and any('강노 연구를 마쳤습니다' in x for x in N['news']) and N['sub'].startswith('강노병') and N['subE'].startswith('노병') and N['sol'] == 'bow1' and N['solE'] == 'bow', '연구를 마치면 우리 노병은 강노병(이름 · 병사 그림 bow1)이 되고 남의 노병은 그대로다')
    pg.evaluate('() => { flowDeploy(G.bases[off(G.factions[G.player].lord).loc]); }'); pg.wait_for_timeout(400)
    Dp = pg.evaluate('''() => [].slice.call(document.querySelectorAll('#modal .opt[data-a=type] b')).map(function (b) { return b.textContent; })''')
    ok('강노병' in Dp and '노병' not in Dp and '창병' in Dp, '출진 창의 병종 이름도 바뀐다 %s' % Dp)
    clean(pg)
    # 벽력거
    V = pg.evaluate('() => { ' + PREP + ''' var hb = home(), E = foe(); drop(); techOf(G.player).done.treb = 1;
      var s2 = null; for (var r = E.r - 3; r <= E.r + 3 && !s2; r++) for (var c = E.c - 3; c <= E.c + 3 && !s2; c++) if (free(c, r) && terr(c, r) !== 'm' && terr(c, r) !== 'w' && hdist(c, r, E.c, E.r) === 2) s2 = [c, r];
      var a = mk(hb, 'ram', 6000, s2[0], s2[1]); E.troops = 50000; E.dur = E.maxDur; G.peace.until = 0;
      clearSel(); syncScene(); selectUnit(UMAP[a]); var sub = document.querySelector('#sheet .sh-sub').textContent, est = estBase(UMAP[a], E), full = durDmgUB(UMAP[a]), can = attackTargets(UMAP[a]).some(function (t) { return t.kind === 'base' && t.b === E; });
      var so = R3.units[a] && R3.units[a].sol ? [R3.units[a].sol.name, R3.units[a].sol.nv] : null; clearSel();
      return { sub: sub, est: est.d, full: full, can: can, range: uRange(UMAP[a]), sol: so }; }''')
    pg.wait_for_timeout(300); B.shot(pg, '4_treb', 300); print('    ', V)
    ok(V['sub'].startswith('벽력거') and V['range'] == 3 and V['can'] and V['est'] == round(V['full'] * 0.6) and V['sol'] and V['sol'][0] == 'ram1' and V['sol'][1] >= 1, '벽력거: 떨어져서(v0.35 — 세 칸까지) 성을 칠 수 있고 예상 내구 피해는 0.6배(%d / %d) — 병사 그림 ram1' % (V['est'], V['full']))
    clean(pg)

def small(pg):
    print('5. 작은 화면(360 × 640)')
    hook(pg); B.start(pg, 0); pg.wait_for_timeout(700); clean(pg)
    S = pg.evaluate('''() => { var me = G.player, L = off(G.factions[me].lord), hb = G.bases[L.loc]; itemToFac(itemDef('b07'), me);
      var P = G.officers.filter(function (o) { return o.f === me && o.st === 'active' && !isLord(o) && !bondOf(o) && !swornHas(o) && o.unit === null; }); P[0].loc = P[1].loc = hb.id; P[0].merit = P[1].merit = 2000;
      showOfficer(P[0]); var m = document.querySelector('#modal .dlg'), body = m.querySelector('.dlg-b'), ac = m.querySelector('.oacts'), r = ac.getBoundingClientRect();
      return { fit: body.scrollWidth <= body.clientWidth + 1, acts: [].slice.call(ac.querySelectorAll('.cmd')).map(function (b) { var q = b.getBoundingClientRect(); return [Math.round(q.left), Math.round(q.right), Math.round(q.height)]; }), iw: innerWidth }; }''')
    B.shot(pg, '5_small_card', 200)
    ok(S['fit'] and all(a[0] >= 0 and a[1] <= S['iw'] and a[2] >= 40 for a in S['acts']) and len(S['acts']) == 2, '무장 카드의 단추(보물 하사 · 인연 맺기)가 화면 안에 든다 %s' % S['acts'])
    clean(pg)
    pg.evaluate('''() => { flowItems(); }'''); pg.wait_for_timeout(300)
    S2 = pg.evaluate('''() => { var body = document.querySelector('#modal .dlg-b'), rows = [].slice.call(document.querySelectorAll('#modal .row.itr')); return { fit: body.scrollWidth <= body.clientWidth + 1, n: rows.length, over: rows.filter(function (r) { return r.getBoundingClientRect().right > innerWidth + 1 || r.scrollWidth > r.clientWidth + 1; }).length }; }''')
    B.shot(pg, '5_small_items', 200)
    ok(S2['fit'] and S2['n'] == 25 and S2['over'] == 0, '[보물] 창의 25줄이 화면 폭 안에 든다')
    clean(pg)
    pg.evaluate('''() => { var hb = G.bases[off(G.factions[G.player].lord).loc]; gotoBase(hb, 'home'); }'''); pg.wait_for_timeout(300)
    S3 = pg.evaluate('''() => { var cm = document.querySelector('#sheet .cmds'), bs = [].slice.call(cm.querySelectorAll('.cmd')).map(function (b) { return b.getAttribute('data-a'); }), bar = $('bar'); return { cmds: bs, bottom: Math.round(cm.getBoundingClientRect().bottom), barTop: Math.round(bar ? bar.getBoundingClientRect().top : innerHeight), ih: innerHeight }; }''')
    print('    ', S3)
    ok('tech' in S3['cmds'] and S3['bottom'] <= S3['ih'], '[내정] 탭의 명령 단추(연구 포함 %d개)가 화면 안에 든다(단추 끝 %d ≤ %d)' % (len(S3['cmds']), S3['bottom'], S3['ih']))
    tapsel(pg, '#sheet [data-a=tech]'); pg.wait_for_timeout(300)
    S4 = pg.evaluate('''() => { var body = document.querySelector('#modal .dlg-b'), rows = [].slice.call(document.querySelectorAll('#modal .row.tcr')); return { fit: body.scrollWidth <= body.clientWidth + 1, over: rows.filter(function (r) { return r.getBoundingClientRect().right > innerWidth + 1; }).length, n: rows.length }; }''')
    B.shot(pg, '5_small_tech', 200)
    ok(S4['fit'] and S4['n'] == 10 and S4['over'] == 0, '[연구] 창의 열 줄이 화면 폭 안에 든다')
    clean(pg); errs_here(pg, '5')

B.run(steps, 393, 852, 2)
B.run(small, 360, 640, 2)
errs = [e for e in B.errors if 'ReadPixels' not in e and 'ERR_FILE' not in e and 'GPU stall' not in e]
print('오류 기록:', errs[:6])
ok(not errs, '오류 · 경고 기록이 없다(%d건)' % len(errs))
print('\nd48: %d fail' % len(fails))
for f in fails: print('  ✗', f)
sys.exit(1 if fails else 0)
