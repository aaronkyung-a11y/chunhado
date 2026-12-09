# v0.30 — 규칙 묶음 3A 를 화면으로 확인한다.          python3 tests/d47.py      찍은 그림은 tests/shots47/
#   난이도(13 — 새 판 창에서 고르고 숫자가 적힌다 · 메뉴에 지금 판의 난이도) · 지형(41 — 기병 전법의 단추와 풀이) ·
#   계략(18 — 복병 · 이간은 쓸 수 있을 때만 뜬다 · 진정은 부대 창의 단추) · 관직 · 태수(17 — 무장 카드 · 거점 창의 태수 줄과 임명) · 360 × 640
import sys, os, re, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots47')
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
PREP = ("function boost(b) { b.troops = 900000; b.food = 9000000; for (var k in b.w) b.w[k] = 900000; G.factions[b.owner].ap = 900; } "
        "function mk(b, type, troops, c, r) { boost(b); var o = idleOfficers(b).filter(function (x) { return !isLord(x); })[0], res = cmdDeploy(b, { type: 'sword', ids: [o.id], troops: 1000, food: 4000 }); if (!res.ok) return -1; var u = res.unit; u.born = -9; u.done = false; u.type = type; u.troops = troops; u.max = troops; u.morale = 100; placeUnit(u, c, r); return u.id; } "
        "function foe() { return G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player && idleOfficers(b).length >= 5; })[0]; } "
        "function free(c, r) { var k = K(c, r); return inMap(c, r) && BAT[k] === undefined && !UAT[k] && !PAT[k]; } "
        "function pair(ta, td, n) { n = n || 0; for (var r = 6; r < H - 6; r++) for (var c = 6; c < W - 6; c++) { if (terr(c, r) !== ta || !free(c, r)) continue; var ns = nbrs(c, r); for (var i = 0; i < ns.length; i++) if (terr(ns[i][0], ns[i][1]) === td && free(ns[i][0], ns[i][1]) && n-- <= 0) return [[c, r], ns[i]]; } return null; } "
        "function acts(a, e) { var u = UMAP[a], d = UMAP[e]; return targetActions(u, { kind: 'unit', u: d, c: d.c, r: d.r }).map(function (x) { return [x.label, !!x.ok, String(x.sub || '').replace(/<[^>]+>/g, ''), x.kind]; }); } "
        "function drop(ids) { ids.forEach(function (id) { var u = UMAP[id]; if (!u) return; u.off.forEach(function (k) { off(k).unit = null; off(k).acted = false; }); removeUnit(u); }); syncScene(); } ")

print('0. 만든 판')
html = open(os.path.join(B.ROOT, '..', 'dist', 'offline.html'), encoding='utf-8').read()
ok(("var GAME_VERSION = '%s'" % B.VER) in html and 'var DIFF = {' in html and 'var RANKS = [' in html and "id: 'ambush'" in html, '판 번호 %s · 난이도 · 관직 · 새 계략이 들어 있다' % B.VER)
ok('<b>태수</b> — 성마다 그 성에 있는 무장 한 사람이 다스립니다' in html and '<b>관직(v0.36)</b> — ' in html and '<b>복병</b>은 숲·구릉에 선 부대가' in html and '강에서는 쓸 수 없습니다' in html, '도움말에 태수 · 관직 · 새 계략 · 기병 전법과 강이 적혀 있다')

def steps(pg):
    # ---------- 1. 난이도 ----------
    print('1. 난이도(13)')
    tapsel(pg, '#tNew'); pg.wait_for_timeout(300)
    D0 = pg.evaluate('''() => { var bs = [].slice.call(document.querySelectorAll('#modal .dfo')), r = document.querySelector('#modal .dfb').getBoundingClientRect();
      return { names: bs.map(function (b) { return b.textContent; }), on: bs.map(function (b) { return b.classList.contains('on'); }), note: $('dfN').textContent, in: r.left >= 0 && r.right <= innerWidth, h: bs.map(function (b) { return Math.round(b.getBoundingClientRect().height); }) }; }''')
    dtap(pg, '#modal .dfo', 0); e_txt = pg.evaluate('() => $("dfN").textContent')
    dtap(pg, '#modal .dfo', 2); h_txt = pg.evaluate('() => [$("dfN").textContent, [].slice.call(document.querySelectorAll("#modal .dfo")).map(function (b) { return b.classList.contains("on"); })]')
    B.shot(pg, '1_new', 200)
    print('    ', D0, '|', e_txt, '|', h_txt[0])
    ok(D0['names'] == ['쉬움', '보통', '어려움'] and D0['on'] == [False, True, False] and '지금까지의 판과 같습니다' in D0['note'] and D0['in'] and min(D0['h']) >= 34, '새 판 창에 난이도 줄(쉬움 · 보통 · 어려움)이 있고 처음에는 보통이다')
    ok('−15%' in e_txt and '15% 더 모아야' in e_txt and '내 등용 +5%p' in e_txt and '계략 +5%p' in e_txt, '쉬움의 숫자가 적힌다: %s' % e_txt)
    ok('+20%' in h_txt[0] and '10% 덜 모으고도' in h_txt[0] and '나만 따로 노리지는 않습니다' in h_txt[0] and h_txt[1] == [False, False, True], '어려움의 숫자가 적힌다: %s' % h_txt[0])
    dtap(pg, '#modal .row', 0); dtap(pg, '#modal [data-a=go]'); pg.wait_for_timeout(600); dtap(pg, '#modal [data-a=close]'); pg.wait_for_timeout(600)
    pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); clearSel(); HOME.open = false; }''')
    G1 = pg.evaluate('''() => { var en = G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player && b.kind === 'city'; })[0], g1 = goldIncome(en); G.diff = 'normal'; var g0 = goldIncome(en); G.diff = 'hard';
      showMenu(); var m = document.querySelector('#modal .note.dfm'), t = m ? m.textContent : ''; closeDialog(); var s = serialize(); deserialize(s); return { diff: G.diff, menu: t, g: [g0, g1], pick: UI.diffPick }; }''')
    print('    ', G1)
    ok(G1['diff'] == 'hard' and '난이도 어려움' in G1['menu'] and '+20%' in G1['menu'] and abs(G1['g'][1] - G1['g'][0] * 1.2) <= 1, '고른 난이도로 판이 시작되고(저장에도 남는다) 메뉴에 적힌다 — 상대 도시의 금 수입 %d → %d' % (G1['g'][0], G1['g'][1]))

    # ---------- 2. 기병 전법과 땅 ----------
    print('2. 기병 전법과 땅(41)')
    T = pg.evaluate('() => { ' + PREP + ''' var A = facBases(G.player)[0], E = foe(), out = {};
      function scene(ta, td) { var P = pair(ta, td), a = mk(A, 'cav', 6000, P[0][0], P[0][1]), e = mk(E, 'sword', 6000, P[1][0], P[1][1]); var r = acts(a, e).filter(function (x) { return x[3] === 'tactic'; }); drop([a, e]); return r; }
      out.pf = scene('p', 'f'); out.pw = scene('p', 'w'); out.wp = scene('w', 'p');
      var P = pair('p', 'p'), a = mk(A, 'cav', 6000, P[0][0], P[0][1]), e = mk(E, 'sword', 6000, P[1][0], P[1][1]);
      showTacticInfo(UMAP[a], UMAP[e]); out.info = document.querySelector('#modal .dlg').textContent; closeDialog(); drop([a, e]);
      return out; }''')
    print('    ', T['pf'], T['pw'])
    ok(len(T['pf']) == 3 and all(x[1] for x in T['pf']), '숲의 적에게도 기병 전법 셋이 눌린다(%s)' % [x[0] for x in T['pf']])
    ok(len(T['pw']) == 3 and all((not x[1]) and x[2] == '강에서는 불가' for x in T['pw']) and all((not x[1]) for x in T['wp']), '강 위의 적에게는(강 위에서도) 눌리지 않고 "강에서는 불가"라고 적힌다')
    ok('기병 전법은 평지에서 평지의 적에게 +5(피해도 ×1.10), 숲에서는 -10, 강에서는 쓸 수 없습니다(지금 피해 ×1.10)' in T['info'], '전법 풀이의 셈법에 땅의 값이 적힌다')

    # ---------- 3. 계략 ----------
    print('3. 새 계략(18)')
    P = pg.evaluate('() => { ' + PREP + ''' var A = facBases(G.player)[0], E = foe(), out = {};
      var Q = pair('p', 'p'), a = mk(A, 'spear', 6000, Q[0][0], Q[0][1]), e = mk(E, 'sword', 6000, Q[1][0], Q[1][1]);
      out.plain = acts(a, e).filter(function (x) { return x[3] === 'ploy'; }).map(function (x) { return x[0]; }); drop([a, e]);
      window.__roll0 = ployRoll; ployRoll = function () { return 0; };      /* 계략이 통하는 쪽으로 */
      var F = pair('f', 'p'), a2 = mk(A, 'spear', 6000, F[0][0], F[0][1]), e2 = mk(E, 'sword', 6000, F[1][0], F[1][1]);
      out.forest = acts(a2, e2).filter(function (x) { return x[3] === 'ploy'; });
      clearSel(); syncScene(); jumpTo(F[0][0], F[0][1], 1.5, 0.4, 80);
      return Object.assign(out, { a: a2, e: e2, at: F, t0: UMAP[e2].troops, m0: UMAP[a2].morale }); }''')
    settle(pg, 400)
    print('    ', P['plain'], [x[0] for x in P['forest']])
    ok(P['plain'] == ['화계', '교란', '위보'], '평지에 서 있고 대상 곁에 제 편이 없으면 계략 단추는 전과 같이 셋이다')
    amb = [x for x in P['forest'] if x[0] == '복병']
    ok(len(amb) == 1 and amb[0][1] and '기력 15' in amb[0][2], '숲에 서면 [복병]이 뜬다(%s)' % (amb[0][2] if amb else ''))
    pg.evaluate('(a) => selectUnit(UMAP[a])', P['a']); pg.wait_for_timeout(400)
    B.taphex(pg, P['at'][1][0], P['at'][1][1]); pg.wait_for_timeout(500)
    labels = pg.evaluate('''() => [].slice.call(document.querySelectorAll('#sheet [data-a=act]')).map(function (b) { return b.querySelector('b').textContent.replace(/\\s.*$/, ''); })''')
    B.shot(pg, '3_acts', 200)
    idx = labels.index('복병') if '복병' in labels else -1
    ok(idx >= 0, '부대 창의 대상 줄에 [복병] 단추가 그려진다 %s' % labels)
    if idx >= 0:
        pg.locator('#sheet [data-a=act]').nth(idx).tap(); pg.wait_for_timeout(200); settle(pg, 500)
    R = pg.evaluate('''([a, e, t0, m0]) => { var u = UMAP[a], d = UMAP[e], lg = G.log.slice(-3).map(function (x) { return x.t; }); return { lost: d ? t0 - d.troops : -1, mine: u.troops, mor: m0 - u.morale, done: u.done, log: lg, toast: $('toast').textContent + ' ' + ($('talk') ? $('talk').textContent : '') }; }''', [P['a'], P['e'], P['t0'], P['m0']])      # 군사의 예측이 빗나가면 결과가 알림 줄이 아니라 대화창(군사의 한마디 아래)에 적힌다
    print('    ', R)
    ok(R['lost'] > 300 and R['mine'] == 6000 and R['mor'] == 15 and R['done'] and '복병 성공' in (R['toast'] + ' '.join(R['log'])), '눌러서 쓰면 적이 %d명 줄고 나는 다치지 않는다(기력 −15) — %s' % (R['lost'], R['toast'][:40]))
    # 이간 · 진정
    Q = pg.evaluate('() => { ' + PREP + ''' var A = facBases(G.player)[0], E = foe(), out = {};
      drop(G.units.map(function (u) { return u.id; }));
      var F = (function () { for (var r = 8; r < H - 8; r++) for (var c = 8; c < W - 8; c++) { var good = true; for (var j = 0; j < 5 && good; j++) if (terr(c + j, r) !== 'p' || !free(c + j, r) || !free(c + j, r + 1)) good = false; if (good) return [c, r]; } })();
      var a = mk(A, 'spear', 6000, F[0], F[1]), t = mk(E, 'sword', 6000, F[0] + 1, F[1]), q = mk(E, 'spear', 9000, F[0] + 2, F[1]);
      off(UMAP[t].off[0]).sk = '';                                 /* 계략을 막는 특기(통찰 · 명경 · 간파)가 없는 상대로 */
      var as = acts(a, t).filter(function (x) { return x[3] === 'ploy'; }); out.labels = as.map(function (x) { return x[0]; }); out.dis = as.filter(function (x) { return x[0] === '이간'; })[0];
      var res = unitPloy(UMAP[a], PLOYS[6], { kind: 'unit', u: UMAP[t], c: UMAP[t].c, r: UMAP[t].r }); out.msg = resultMsg(uName(UMAP[a]), res); out.lostQ = 9000 - UMAP[q].troops; out.vname = uName(UMAP[q]);
      /* 진정: 내 부대 곁의 내 부대가 혼란 */
      var al = mk(A, 'sword', 5000, F[0], F[1] + 1); UMAP[a].done = false; UMAP[a].morale = 100; setStatus(UMAP[al], 'confuse', 2);
      clearSel(); syncScene(); jumpTo(F[0], F[1], 1.5, 0.4, 80);
      return Object.assign(out, { a: a, al: al, at: F, near: hdist(F[0], F[1], F[0], F[1] + 1) }); }''')
    settle(pg, 400)
    print('    ', Q['labels'], Q['msg'])
    ok('이간' in Q['labels'] and Q['dis'] and Q['dis'][1], '대상 곁에 제 편이 서 있으면 [이간]이 뜬다(%s)' % (Q['dis'][2] if Q['dis'] else ''))
    ok('이간 성공' in Q['msg'] and ('곁의 ' + Q['vname']) in Q['msg'] and Q['lostQ'] > 100, '이간이 통하면 한 줄로 알린다: %s' % Q['msg'])
    pg.evaluate('(a) => selectUnit(UMAP[a])', Q['a']); pg.wait_for_timeout(500)
    C0 = pg.evaluate('''() => { var b = document.querySelector('#sheet [data-a=calm]'); return b ? b.textContent : ''; }''')
    B.shot(pg, '3_calm', 200)
    ok('진정' in C0 and '곁의 아군 1부대' in C0 and '기력 10' in C0, '혼란한 아군 곁에 선 부대의 창에 [진정] 단추가 뜬다(%s)' % C0)
    if C0: pg.locator('#sheet [data-a=calm]').tap(); pg.wait_for_timeout(200); settle(pg, 500)
    C1 = pg.evaluate('''([a, al]) => ({ st: UMAP[al].status, mor: UMAP[a].morale, done: UMAP[a].done, toast: $('toast').textContent })''', [Q['a'], Q['al']])
    print('    ', C1)
    ok(C1['st'] is None and C1['mor'] == 90 and C1['done'] and '정신을 차렸습니다' in C1['toast'], '누르면 곁의 아군이 혼란에서 벗어난다: %s' % C1['toast'])
    pg.evaluate('() => { ployRoll = window.__roll0; ' + PREP + ' drop(G.units.map(function (u) { return u.id; })); clearSel(); }')

    # ---------- 4. 관직 · 태수 ----------
    print('4. 관직 · 태수(17)')
    O = pg.evaluate('''() => { var L = off(G.factions[G.player].lord), o = facOfficers(G.player).filter(function (x) { return !isLord(x) && x.unit === null; })[0]; o.merit = 1234;
      function card(x) { showOfficer(x); var m = document.querySelector('#modal .dlg'), cells = [].slice.call(m.querySelectorAll('.stats div')).map(function (d) { return d.textContent; }), n = m.querySelector('.note.rkn'); var r = { cells: cells, note: n ? n.textContent : '' }; closeDialog(); return r; }
      return { o: card(o), L: card(L), cap: cmdCap(o), title: titleOf(G.player), name: o.n, tr: trackOf(o), pay: payOf(o) }; }''')
    print('    ', O['o']['cells'][-3:], O['o']['note'], '|', O['L']['cells'][-1])
    rk36 = ('교위', '중랑장', '무관') if O['tr'] == 'm' else ('공조', '별가', '문관')      # v0.36: 줄기가 둘(무관 · 문관) — 교위 · 공조(3)까지는 공적대로, 그 위는 임명받아야 오른다
    ok(('관직' + rk36[0]) in O['o']['cells'] and '공적1,234' in O['o']['cells'] and ('다음 관직 %s — 공적 366 더' % rk36[1]) in O['o']['note'] and '임명받아야 오릅니다' in O['o']['note'] and rk36[2] in O['o']['note'] and ('보수 달마다 금 %d' % O['pay']) in O['o']['note'] and O['pay'] == 8 + 4 * 3,
       '무장 카드에 관직 · 줄기 · 보수와 다음 관직까지의 공적이 적힌다(%s)' % O['o']['note'])
    ok(('작위' + O['title']) in O['L']['cells'] and O['L']['note'] == '', '군주의 카드에는 관직 대신 작위(%s)가 적힌다' % O['title'])
    # 군주가 있는 성: 군주가 다스린다(임명 단추 없음)        — 직할 거점의 태수 줄은 [인재] 탭에 있다(창 맨 위에 두면 명령 단추가 밀려 내려간다 — d44)
    T0 = pg.evaluate('''() => { var b = G.bases[off(G.factions[G.player].lord).loc]; selectBase(b); var r = { top: !!document.querySelector('#sheet .note.govn'), tab: (document.querySelector('#sheet .tabs button.on') || {}).textContent }; return r; }''')
    ok(not T0['top'] and T0['tab'] == '내정', '직할 거점을 고르면 처음 탭(내정)에는 태수 줄이 없다 — 명령 단추가 밀리지 않는다')
    V = pg.evaluate('''() => { var b = G.bases[off(G.factions[G.player].lord).loc]; gotoBase(b, 'men'); var n = document.querySelector('#sheet .note.govn'); var gb = document.querySelector('#sheet .cmds [data-a=gov]'); return { t: n ? n.textContent : '', btn: !!gb, off: !!gb && gb.classList.contains('off'), inline: n ? n.querySelectorAll('button').length : -1, sub: document.querySelector('#sheet .sh-sub').textContent }; }''')
    ok(V['t'].startswith('군주 ') and '수입' in V['t'] and '성의 방어' in V['t'] and V['btn'] and V['off'] and V['inline'] == 0, '군주가 머무는 성: "%s" — 명령 줄의 [태수] 단추가 흐리다(v0.39: 태수 줄의 작은 [임명] 단추는 없어졌다)' % V['t'])
    # 군주가 없는 내 성: 자동 → 임명 → 자동으로
    W0 = pg.evaluate('''() => { var me = G.player, L = off(G.factions[me].lord), home = G.bases[L.loc], b2 = G.bases.filter(function (b) { return b.kind === 'city' && b.owner !== me; }).sort(function (x, y) { return hdist(x.c, x.r, home.c, home.r) - hdist(y.c, y.r, home.c, home.r); })[0];
      baseOfficers(b2).forEach(function (o) { o.loc = G.bases.filter(function (x) { return x.owner === o.f && x.id !== b2.id; })[0] ? G.bases.filter(function (x) { return x.owner === o.f && x.id !== b2.id; })[0].id : o.loc; });
      b2.owner = me; delete b2.gov; var mv = baseOfficers(home).filter(function (o) { return !isLord(o); }).slice(0, 4); mv.forEach(function (o) { o.loc = b2.id; });
      clearSel(); syncScene(); gotoBase(b2, 'men'); var n = document.querySelector('#sheet .note.govn'), g = baseGov(b2), best = mv.slice().sort(function (x, y) { return (y.ldr + y.pol) - (x.ldr + x.pol); })[0];
      return { id: b2.id, name: b2.n, t: n ? n.textContent : '', btn: !!document.querySelector('#sheet [data-a=gov]'), gov: g ? g.n : '', best: best.n, n: mv.length, inc: goldIncome(b2), in: n ? n.getBoundingClientRect().right <= innerWidth : false }; }''')
    pg.wait_for_timeout(400); B.shot(pg, '4_gov_auto', 200)
    print('    ', W0)
    ok(W0['gov'] == W0['best'] and ('태수 ' + W0['gov'] + ' 자동') in W0['t'] and W0['btn'] and W0['in'], '군주가 없는 내 성: 통솔 + 정치가 가장 높은 %s 이(가) 태수(자동) — [태수] 단추가 있다' % W0['gov'])
    pg.locator('#sheet [data-a=gov]').tap(); pg.wait_for_timeout(400)
    PK = pg.evaluate('''() => { var rows = [].slice.call(document.querySelectorAll('#modal .tr')); return { title: document.querySelector('#modal h2').textContent, n: rows.length, rt: rows.map(function (r) { return r.querySelector('.c-x').textContent; }), names: rows.map(function (r) { return r.querySelector('.c-n').textContent; }), alt: (document.querySelector('#modal [data-a=alt]') || {}).textContent, ok: (document.querySelector('#modal [data-a=ok]') || {}).textContent }; }''')
    B.shot(pg, '4_gov_pick', 100)
    ok('태수 임명' in PK['title'] and PK['n'] == W0['n'] and PK['alt'] == '자동으로' and PK['ok'] == '임명' and all(re.match(r'^[+−±]?\d+% · [+−±]?\d+%$', x) for x in PK['rt']), '임명 창: 그 성의 무장 %d명 · 무장마다 수입 · 방어의 덤(%s)' % (PK['n'], PK['rt'][:2]))
    pick = [i for i, nm in enumerate(PK['names']) if nm != W0['gov']][-1]
    dtap(pg, '#modal .tr', pick); pv = pg.evaluate('() => document.querySelector("#modal .dlg-f .pv").textContent'); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(400)
    W1 = pg.evaluate('''(id) => { var b = G.bases[id], n = document.querySelector('#sheet .note.govn'), g = baseGov(b); return { t: n ? n.textContent : '', gov: g.n, set: b.gov === g.id, picked: govPicked(b), modal: !!MODAL, toast: $('toast').textContent, sub: document.querySelector('#sheet .sh-sub').textContent }; }''', W0['id'])
    print('    ', pv, '|', W1)
    ok(W1['gov'] == PK['names'][pick] and W1['set'] and W1['picked'] and ('태수 ' + W1['gov'] + ' 임명') in W1['t'] and not W1['modal'] and ('태수 ' + W1['gov']) in W1['sub'], '고른 무장이 태수가 된다("%s")' % W1['t'][:40])
    pg.locator('#sheet [data-a=gov]').tap(); pg.wait_for_timeout(400); dtap(pg, '#modal .tr', 0); dtap(pg, '#modal [data-a=alt]'); pg.wait_for_timeout(400)
    W2 = pg.evaluate('''(id) => { var b = G.bases[id], n = document.querySelector('#sheet .note.govn'); return { t: n ? n.textContent : '', unset: b.gov === undefined, gov: baseGov(b).n, modal: !!MODAL }; }''', W0['id'])
    ok(W2['unset'] and W2['gov'] == W0['best'] and '자동' in W2['t'] and not W2['modal'], '[자동으로]를 누르면 다시 통솔 + 정치가 가장 높은 무장이 맡는다')
    # 남의 성: 태수 줄은 보이고 단추는 없다
    X = pg.evaluate('''() => { var b = G.bases.filter(function (x) { return x.owner >= 0 && x.owner !== G.player && x.kind === 'city' && baseOfficers(x).length > 1; })[0]; selectBase(b); var n = document.querySelector('#sheet .note.govn'); var r = { t: n ? n.textContent : '', btn: !!document.querySelector('#sheet [data-a=gov]') }; clearSel(); return r; }''')
    ok(('태수 ' in X['t'] or '군주 ' in X['t']) and not X['btn'], '남의 성에도 태수가 적히지만 임명 단추는 없다(%s)' % X['t'][:30])

def small(pg):
    print('5. 작은 화면(360 × 640)')
    tapsel(pg, '#tNew'); pg.wait_for_timeout(300)
    S = pg.evaluate('''() => { var bs = [].slice.call(document.querySelectorAll('#modal .dfo')).map(function (b) { var r = b.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), b.scrollWidth <= b.clientWidth + 1]; }), n = $('dfN').getBoundingClientRect(), body = document.querySelector('#modal .dlg-b');
      return { bs: bs, note: [Math.round(n.left), Math.round(n.right), Math.round(n.height)], fit: body.scrollWidth <= body.clientWidth + 1, iw: innerWidth }; }''')
    dtap(pg, '#modal .dfo', 0); n2 = pg.evaluate('() => Math.round($("dfN").getBoundingClientRect().height)')
    B.shot(pg, '5_small_new', 200)
    print('    ', S, n2)
    ok(all(b[0] >= 0 and b[1] <= S['iw'] and b[2] for b in S['bs']) and S['bs'][0][1] <= S['bs'][1][0] and S['bs'][1][1] <= S['bs'][2][0] and S['fit'] and n2 <= 70, '난이도 단추 셋과 풀이가 화면 안에 든다(풀이의 높이 %d)' % n2)
    dtap(pg, '#modal .row', 0); dtap(pg, '#modal [data-a=go]'); pg.wait_for_timeout(600); dtap(pg, '#modal [data-a=close]'); pg.wait_for_timeout(600)
    pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); clearSel(); }''')
    Z = pg.evaluate('''() => { var b = G.bases[off(G.factions[G.player].lord).loc]; gotoBase(b, 'men'); var n = document.querySelector('#sheet .note.govn'), r = n.getBoundingClientRect(); return { diff: G.diff, in: r.left >= 0 && r.right <= innerWidth, h: Math.round(r.height), t: n.textContent }; }''')
    B.shot(pg, '5_small_base', 300)
    ok(Z['diff'] == 'easy' and Z['in'] and Z['h'] <= 44, '쉬움으로 시작했고, 거점 창의 태수 줄이 화면 안에 든다(높이 %d)' % Z['h'])

B.run(steps, 393, 852, 2)
B.run(small, 360, 640, 2)
errs = [e for e in B.errors if 'ReadPixels' not in e and 'ERR_FILE' not in e and 'GPU stall' not in e]
print('오류 기록:', errs[:6])
ok(not errs, '오류 · 경고 기록이 없다(%d건)' % len(errs))
print('\nd47: %d fail' % len(fails))
for f in fails: print('  ✗', f)
sys.exit(1 if fails else 0)
