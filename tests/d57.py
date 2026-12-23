# v0.40 — 화면으로 확인한다.          python3 tests/d57.py      찍은 그림은 tests/shots57/
#   62 진 · 망루의 그림(힉스필드 — 깃발은 세력의 빛) · 63 인연 맺기 창의 풀이 · 71 무장 카드의 인연 줄 · 64 소환 창의 군주 줄 · 65 군단의 무장도 소환 · 66 옆 성에서 등용하면 등용한 성으로(날수)
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots57')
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

PREP = '''() => {
  window.X = {}; var me = G.player, L = off(G.factions[me].lord); X.A = G.bases[L.loc]; var A = X.A;
  if (G.peace) G.peace.until = 0; G.pacts = []; G.factions[me].ap = 900; A.gold = 40000; A.food = 900000;
  // 옆 도시 둘을 내 것으로: nb(군단에 맡길 성) · nb2(직할)
  var ns = []; ADJ[A.id].forEach(function (e) { var x = G.bases[e.to]; if (x.kind === 'city' && x.id !== A.id && ns.indexOf(x) < 0) ns.push(x); });
  function take(nb) { var was = nb.owner; G.officers.filter(function (o) { return o.f === was && o.st === 'active' && o.loc === nb.id; }).forEach(function (o) { fleeOfficer(o, nb.c, nb.r, nb.id); }); nb.owner = me; nb.troops = 5000; if (nb.corps) nb.corps = 0; nb.captives = []; delete nb.gov; }
  X.nb = ns[0]; X.nb2 = ns[1] || null; take(X.nb); if (X.nb2) take(X.nb2);
  X.os = baseOfficers(A).filter(function (o) { return !isLord(o); }); X.os.forEach(function (o) { o.acted = false; o.job = null; o.merit = 3000; });
  X.cp = X.os.slice(0, 3); X.cp.forEach(function (o) { o.loc = X.nb.id; }); X.cp[0].ldr = 97;                 // 군단에 맡길 성의 세 사람(첫 사람이 군단장이 된다 — 통솔이 가장 높다)
  if (X.nb2) { X.dr = X.os.slice(3, 5); X.dr.forEach(function (o) { o.loc = X.nb2.id; }); }
  window._tt = []; var t0 = toast; toast = function (m) { _tt.push(String(m)); return t0.apply(this, arguments); };
  clearSel(); reindex(); syncScene(); jumpTo(A.c, A.r, 1.0); selectBase(A); requestDraw();
  return { ver: GAME_VERSION, A: A.n, nb: X.nb.n, nb2: X.nb2 ? X.nb2.n : '', lord: L.n, n: X.os.length, d: travelTurns(X.nb, A) };
}'''
# 그림판에서: 인주색으로 남은 화소 · 그 세력의 빛에 가까운 화소 · 안 비친 화소의 수
PIX = '''(key) => { var W = WORK_CV[key], c = W.cvs, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, red = 0, near = 0, solid = 0, col = W.col;
  var cr = parseInt(col.slice(1, 3), 16), cg = parseInt(col.slice(3, 5), 16), cb = parseInt(col.slice(5, 7), 16), mx = Math.max(cr, cg, cb) || 1;
  for (var i = 0; i < d.length; i += 4) { if (d[i + 3] < 200) continue; solid++; var r = d[i], g = d[i + 1], b = d[i + 2];
    if (r > 150 && g < 95 && b < 95) red++;
    var m = Math.max(r, g, b) || 1; if (Math.abs(r / m - cr / mx) < 0.12 && Math.abs(g / m - cg / mx) < 0.12 && Math.abs(b / m - cb / mx) < 0.12 && (Math.max(r, g, b) - Math.min(r, g, b)) > 40) near++; }
  return { red: red, near: near, solid: solid, w: c.width, h: c.height, ok: W.ok }; }'''
SM = '''() => { var trs = document.querySelectorAll('#modal .tr'); return { head: document.querySelector('#modal .dlg-h h2').textContent,
  rows: Array.prototype.map.call(trs, function (e) { var n = e.querySelector('.c-n'), x = e.querySelector('.c-x'), tg = n.querySelector('small.tie'), r = e.getBoundingClientRect(), xr = x.getBoundingClientRect();
    return { id: +e.getAttribute('data-v'), name: n.childNodes[n.childNodes.length - (tg ? 2 : 1)].textContent, tag: tg ? tg.textContent : '', h: Math.round(r.height), x: x.innerText.replace(/\\n/g, ' / '), xh: Math.round(xr.height), xtag: x.querySelectorAll('small.tie').length, clip: n.scrollWidth > n.clientWidth + 1, tagIn: tg ? tg.getBoundingClientRect().right <= n.getBoundingClientRect().right + 0.5 : true }; }) }; }'''

def steps(pg):
    B.start(pg, 0)
    close_all(pg)
    P = pg.evaluate(PREP); print('    ', P)
    ok(P['ver'] == B.VER and P['n'] >= 6, '%s · %s(군주 %s) · 옆 성 %s%s를 내 것으로' % (P['ver'], P['A'], P['lord'], P['nb'], (' · ' + P['nb2']) if P['nb2'] else ''))

    print('62. 진 · 망루의 그림')
    w = pg.evaluate('''async () => { var A = X.A, me = G.player, foe = -1; G.factions.forEach(function (F, i) { if (i !== me && F.alive && foe < 0 && F.color.toLowerCase() !== G.factions[me].color.toLowerCase()) foe = i; }); X.foe = foe;
      (G.works || []).slice().forEach(function (q) { workRemove(q); });
      function free(c, r) { var k = K(c, r), t = terr(c, r); return !UAT[k] && BAT[k] === undefined && !PAT[k] && !WAT[k] && t !== 'm' && t !== 's' && t !== 'x' && t !== 'w'; }
      var sp = [], d, q; for (d = 3; d <= 7 && sp.length < 4; d++) for (q = -6; q <= 6 && sp.length < 4; q++) { var c = A.c + q, r = A.r + d; if (free(c, r) && sp.every(function (s) { return hdist(s[0], s[1], c, r) >= 2; })) sp.push([c, r]); }
      X.w = [workAdd('camp', me, sp[0][0], sp[0][1]), workAdd('tower', me, sp[1][0], sp[1][1]), workAdd('camp', foe, sp[2][0], sp[2][1]), workAdd('tower', foe, sp[3][0], sp[3][1])];
      clearSel(); hideSheet(); syncScene(); jumpTo(sp[1][0], sp[1][1], 1.7); requestDraw(); await new Promise(function (r2) { setTimeout(r2, 900); });
      return { cols: [G.factions[me].color, G.factions[foe].color], S: [[SPRITES.camp.w, SPRITES.camp.h, SPRITES.camp.ay], [SPRITES.tower.w, SPRITES.tower.h, SPRITES.tower.ay]], W: WORK_W, img: [!!SITE_IMG.camp, !!SITE_IMG.tower],
        sp: G.works.map(function (k) { var o = R3.works[k.id], s = o.sp, m = s.material.map, im = m.image; return { t: k.t, f: k.f, vis: s.visible && !!s.parent, sx: +s.scale.x.toFixed(3), sy: +s.scale.y.toFixed(3), cy: s.center.y, tw: im.width, th: im.height, data: !!m.isDataTexture, same: m === WORK_TEX[k.t + '|' + G.factions[k.f].color], ro: s.renderOrder }; }),
        keys: Object.keys(WORK_TEX).filter(function (k) { return typeof TRIBES === 'undefined' || !TRIBES.some(function (t) { return 'camp|' + t.c === k; }); }).sort() }; }''')      # v0.51: 이민족의 진영 넷도 같은 그림을 쓴다 — 여기서는 세력의 것만
    print('    ', w['cols'], w['S'], [(s['t'], s['sx'], s['sy'], s['cy']) for s in w['sp']])
    ok(w['img'] == [True, True] and w['W'] == {'camp': 2.0, 'tower': 1.15}, '그림 두 장(SPRITES.camp · SPRITES.tower)이 실려 있다 — 지도에서의 너비 2.0 · 1.15')
    cs, ts = w['S']
    ok(all(s['vis'] and s['same'] and (s['tw'], s['th']) == ((cs[0], cs[1]) if s['t'] == 'camp' else (ts[0], ts[1])) for s in w['sp']), '지도의 진 · 망루 넷이 그 그림으로 그려진다(그림의 크기 %d×%d · %d×%d)' % (cs[0], cs[1], ts[0], ts[1]))
    ok(all(abs(s['sx'] - (2.0 if s['t'] == 'camp' else 1.15)) < 0.01 and abs(s['sy'] / s['sx'] - ((cs[1] / cs[0]) if s['t'] == 'camp' else (ts[1] / ts[0]))) < 0.01 and s['cy'] == (cs[2] if s['t'] == 'camp' else ts[2]) for s in w['sp']), '크기 · 기준점은 성 · 시설처럼 그림에서 온다(진은 옆으로 넓고, 망루는 위로 길다 — 찌그러지지 않는다)')
    ok(len(w['keys']) == 4, '세력의 빛마다 한 번 만든다(%s)' % ', '.join(w['keys']))
    px = {k: pg.evaluate(PIX, k) for k in w['keys']}; print('    ', {k: (v['red'], v['near']) for k, v in px.items()})
    base = pg.evaluate('''() => { var out = {}; ['camp', 'tower'].forEach(function (t) { var S = SPRITES[t], c = document.createElement('canvas'); c.width = S.w; c.height = S.h; var x = c.getContext('2d'); x.drawImage(SITE_IMG[t], 0, 0, S.w, S.h); var d = x.getImageData(0, 0, S.w, S.h).data, red = 0; for (var i = 0; i < d.length; i += 4) if (d[i + 3] >= 200 && d[i] > 150 && d[i + 1] < 95 && d[i + 2] < 95) red++; out[t] = red; }); return out; }''')
    ok(base['camp'] > 800 and base['tower'] > 800, '받은 그림의 깃발은 인주색이다(붉은 화소 진 %d · 망루 %d)' % (base['camp'], base['tower']))
    ok(all(v['ok'] and v['red'] < base[k.split('|')[0]] * 0.03 and v['near'] > base[k.split('|')[0]] * 0.6 for k, v in px.items()), '판에서는 깃발만 그 세력의 빛으로 물든다 — 인주색은 남지 않고(3%% 아래), 세력의 빛인 화소가 깃발만큼 생긴다')
    ok(px[w['keys'][0]]['solid'] > 30000, '그림이 꽉 찬 그림이다(안 비치는 화소 %s개 — 0.39 의 선 그림은 선뿐이었다)' % format(px[w['keys'][0]]['solid'], ','))
    B.shot(pg, '62_works', 300)
    pg.evaluate('''() => { var k = G.works[2]; jumpTo(k.c, k.r, 1.7); requestDraw(); }'''); pg.wait_for_timeout(800); B.shot(pg, '62_works_foe', 300)
    late = pg.evaluate('''() => { var im = SITE_IMG.camp; delete SITE_IMG.camp; var t = workTex('camp', '#123456'), k = 'camp|#123456', a = WORK_CV[k].ok, d0 = t.image.data ? Array.prototype.some.call(t.image.data, function (v) { return v > 0; }) : null;
      SITE_IMG.camp = im; workTexFill('camp'); var d1 = t.image.data ? Array.prototype.some.call(t.image.data, function (v) { return v > 0; }) : null; return [a, d0, WORK_CV[k].ok, d1, t === WORK_TEX[k]]; }''')
    ok(late == [False, False, True, True, True], '그림이 늦게 오면: 빈 그림으로 만들어 두었다가 오는 대로 채운다 %s' % late)
    pg.evaluate('''() => { (G.works || []).slice().forEach(function (q) { workRemove(q); }); syncScene(); jumpTo(X.A.c, X.A.r, 1.0); selectBase(X.A); }'''); pg.wait_for_timeout(300)

    print('63. 인연 맺기 창')
    t = pg.evaluate('''() => { var L = off(G.factions[G.player].lord), os = baseOfficers(X.A).filter(function (o) { return !isLord(o); });
      var wm = null; G.officers.forEach(function (o) {                 // 군주와 혼인할 수 있는 여성 무장 한 사람을 이 성에 둔다
        if (wm || !isWoman(o) || o.st === 'dead' || o.st === 'kid' || o.unit !== null) return; var keep = [o.f, o.st, o.loc, o.capF];
        o.f = G.player; o.st = 'active'; o.loc = X.A.id; o.capF = -1; if (!tieErr(G.player, L, o, 'wed')) wm = o; else { o.f = keep[0]; o.st = keep[1]; o.loc = keep[2]; o.capF = keep[3]; } });
      if (wm) wm.merit = 3000; reindex(); X.A.gold = 40000; G.factions[G.player].ap = 900;
      var cs = tieCands(L); flowTie(L); return { wm: wm ? wm.n : '', kinds: cs.map(function (c) { return c.kind; }), life: G.life }; }'''); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(350)
    rows = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#modal .rows .row'), function (e) { return [e.getAttribute('data-a'), (e.querySelector('.nm .hi') || {}).textContent || '', e.querySelector('.ds').textContent, Math.round(e.getBoundingClientRect().height)]; })''')
    print('    ', t, rows[:3])
    allt = pg.evaluate('''() => document.querySelector('#modal .dlg-b .rows').textContent''')
    ok('wed' in t['kinds'] and 'sworn' in t['kinds'] and any(r[0] == 'wed' for r in rows) and any(r[0] == 'sworn' for r in rows), '맺을 사람의 줄: 혼인 %d · 의형제 %d' % (sum(1 for r in rows if r[0] == 'wed'), sum(1 for r in rows if r[0] == 'sworn')))
    ok('부부가 됩니다' not in allt and '아이가 잘 태어' not in allt and '닮습니다' not in allt and '의형제를 맺습니다' not in allt, '줄마다 적던 풀이("부부가 됩니다 — 아이가 잘 태어나고 두 사람을 닮습니다" · "의형제를 맺습니다")가 없다')
    ok(all((r[1] == '혼인') == (r[0] == 'wed') and r[1] in ('혼인', '의형제') for r in rows) and all(re.search(r'통\s*\d+', r[2]) for r in rows), '딱지(혼인 · 의형제)는 그대로고, 그 자리에는 능력 다섯 가지가 적힌다("%s")' % rows[0][2][:24])
    ok(len(set(r[3] for r in rows)) == 1, '줄의 높이가 모두 같다(%dpx)' % rows[0][3])
    B.shot(pg, '63_tie', 150); close_all(pg)
    also = pg.evaluate('''() => { var L = off(G.factions[G.player].lord), os = baseOfficers(X.A).filter(function (o) { return !isLord(o) && !isWoman(o) && !kinOf(o, L); }); os.forEach(function (o) { o.merit = 3000; });
      var a = os[0], b = os[1], r = cmdTie(G.player, a.id, b.id, 'sworn'); talkHide(); for (var i = 0; i < 6 && MODAL; i++) closeDialog(); flowTie(L);
      var row = document.querySelector('#modal .row[data-a=sworn][data-v="' + a.id + '"] .ds'); return { ok: r.ok, ds: row ? row.textContent : '', a: a.n, b: b.n }; }'''); pg.wait_for_timeout(300)
    ok(also['ok'] and also['ds'] == also['b'] + '도 한 형제가 됩니다', '의형제가 이미 있는 사람의 줄에는 함께 형제가 되는 사람만 적힌다("%s")' % also['ds'])
    close_all(pg)

    print('71. 무장 카드의 인연 줄 — 같은 사이는 한 번만')
    tn = pg.evaluate('''() => { var L = off(G.factions[G.player].lord), ws = [];
      G.officers.forEach(function (o) { if (ws.length >= 2 || !isWoman(o) || o.st === 'dead' || o.st === 'kid' || o.unit !== null) return; var keep = [o.f, o.st, o.loc, o.capF];
        o.f = G.player; o.st = 'active'; o.loc = X.A.id; o.capF = -1; if (!tieErr(G.player, L, o, 'wed')) ws.push(o); else { o.f = keep[0]; o.st = keep[1]; o.loc = keep[2]; o.capF = keep[3]; } });
      reindex(); X.A.gold = 40000; G.factions[G.player].ap = 900; if (ws.length < 2) return { err: '혼인할 수 있는 여성 무장이 둘이 안 된다' };
      var r1 = cmdTie(G.player, L.id, ws[0].id, 'wed'), r2 = cmdTie(G.player, L.id, ws[1].id, 'wed');
      var sw = baseOfficers(X.A).filter(function (o) { return !isLord(o) && !isWoman(o) && !tieErr(G.player, L, o, 'sworn'); })[0]; if (sw) sw.merit = 3000; var r3 = sw ? cmdTie(G.player, L.id, sw.id, 'sworn') : { ok: false };
      talkHide(); for (var i = 0; i < 6 && MODAL; i++) closeDialog(); showOfficer(L); var n = document.querySelector('#modal .note.tin');
      return { ok: [r1.ok, r2.ok, r3.ok], txt: n ? n.textContent : '', bold: n ? Array.prototype.map.call(n.querySelectorAll('b'), function (e) { return e.textContent; }) : [], names: [ws[0].n, ws[1].n, sw ? sw.n : ''], y: G.year, lines: n ? Math.round(n.getBoundingClientRect().height / parseFloat(getComputedStyle(n).lineHeight)) : 0 }; }'''); pg.wait_for_timeout(400)
    print('    ', tn)
    ok(not tn.get('err') and tn['ok'] == [True, True, True] and tn['bold'] == ['배우자', '의형제'] and tn['txt'].count('배우자') == 1 and tn['txt'].count('의형제') == 1, '두 사람과 혼인하고 한 사람과 의형제를 맺은 군주의 카드: "배우자" · "의형제"가 한 번씩만 적힌다')
    ok(not tn.get('err') and re.sub(r'\s+', ' ', tn['txt']).strip().startswith('배우자 %s %d년 · %s %d년 · 의형제 %s %d년' % (tn['names'][0], tn['y'], tn['names'][1], tn['y'], tn['names'][2], tn['y'])), '줄: "%s"(전에는 "배우자 %s … · 배우자 %s …")' % (re.sub(r'\s+', ' ', tn.get('txt', '')).strip(), tn.get('names', ['', ''])[0], tn.get('names', ['', ''])[1]))
    B.shot(pg, '71_tienote', 150); close_all(pg)

    print('64. 소환 창 — 군주의 줄')
    # 군주를 옆 성(nb2)에 두고, 내가 있는 성으로 부르는 창을 연다(받은 화면과 같은 꼴: 군주가 목록에 있다)
    s0 = pg.evaluate('''() => { var L = off(G.factions[G.player].lord), T = X.nb2 || X.nb; L.loc = T.id; L.acted = false; baseOfficers(T).forEach(function (o) { o.acted = false; o.job = null; }); G.factions[G.player].ap = 900; reindex(); syncScene(); selectBase(X.A); gotoBase(X.A, 'men');
      return { T: T.n, lord: L.id, list: summonList(X.A).map(function (o) { return o.id; }) }; }'''); pg.wait_for_timeout(300)
    tapsel(pg, '#sheet [data-a=summon]'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(350)
    m = pg.evaluate(SM); LR = [r for r in m['rows'] if r['id'] == s0['lord']][0]; OT = [r for r in m['rows'] if r['id'] != s0['lord']]
    print('    ', m['head'], LR, OT[0])
    ok('(으)로' not in m['head'] and re.search(r'소환 — %s(으로|로) 부를 무장' % re.escape(P['A']), m['head']), '제목: "%s"(전에는 "%s(으)로")' % (m['head'], P['A']))
    ok(LR['tag'] == '군주' and LR['xtag'] == 0 and LR['x'] == '%s / %s' % (s0['T'], OT[0]['x'].split(' / ')[1] if OT[0]['x'].startswith(s0['T']) else LR['x'].split(' / ')[1]), '군주의 줄: 딱지는 이름 옆("%s %s"), 오른쪽 칸은 두 줄("%s")' % (LR['name'], LR['tag'], LR['x']))
    ok(LR['h'] == OT[0]['h'] and len(set(r['h'] for r in m['rows'])) == 1 and LR['xh'] == OT[0]['xh'], '군주의 줄이 다른 줄과 높이가 같다(%dpx · 오른쪽 칸 %dpx) — 0.39 에서는 세 줄 + 빈 줄이 되어 커졌다' % (LR['h'], LR['xh']))
    ok(all(r['x'].count(' / ') == 1 for r in m['rows']) and all(not r['clip'] and r['tagIn'] for r in m['rows']), '모든 줄의 오른쪽 칸이 두 줄(곳 / 날)이고, 이름 칸이 잘리지 않는다')
    B.shot(pg, '64_summon_lord', 150)
    for wv, hv in ((360, 780), (412, 915)):
        pg.set_viewport_size({'width': wv, 'height': hv}); pg.wait_for_timeout(300); mw = pg.evaluate(SM)
        ok(len(set(r['h'] for r in mw['rows'])) == 1 and all(not r['clip'] and r['tagIn'] for r in mw['rows']), '폭 %d: 줄의 높이가 모두 같고(%dpx) 딱지가 이름 칸 안에 있다' % (wv, mw['rows'][0]['h']))
        if wv == 360: B.shot(pg, '64_summon_360', 150)
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(260); close_all(pg)
    pg.evaluate('''() => { var L = off(G.factions[G.player].lord); L.loc = X.A.id; reindex(); syncScene(); }''')

    print('65. 군단의 무장도 부른다')
    c0 = pg.evaluate('''() => { X.cp.forEach(function (o) { o.loc = X.nb.id; o.acted = false; o.job = null; }); reindex(); var before = summonList(X.A).map(function (o) { return o.id; });
      var r = corpsCreate([X.nb.id], X.cp[0].id); if (!r.ok) return { err: r.msg }; X.corps = r.corps.id; syncScene(); selectBase(X.A); gotoBase(X.A, 'men');
      var after = summonList(X.A).map(function (o) { return o.id; }); return { lead: corpsLead(r.corps).id, name: corpsName(r.corps), cp: X.cp.map(function (o) { return o.id; }), before: before, after: after, isCorps: !!baseCorps(X.nb), btn: document.querySelector('#sheet [data-a=summon]').classList.contains('off') }; }'''); pg.wait_for_timeout(300)
    print('    ', c0)
    ok(not c0.get('err') and c0['isCorps'] and set(c0['cp']) <= set(c0['after']) and sorted(c0['before']) == sorted(c0['after']) and not c0['btn'], '%s에 맡긴 성(%s)의 쉬는 무장 셋이 소환 목록에 있다 — 0.39 까지는 직할 성만' % (c0.get('name', ''), P['nb']))
    tapsel(pg, '#sheet [data-a=summon]'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(350)
    m2 = pg.evaluate(SM); R2 = {r['id']: r for r in m2['rows']}
    ok(set(c0['cp']) <= set(R2.keys()) and R2[c0['lead']]['tag'] == '군단장' and all(R2[i]['tag'] == '' for i in c0['cp'] if i != c0['lead']) and all(P['nb'] in R2[i]['x'] for i in c0['cp']), '소환 창: 군단의 무장이 한 줄씩(곳 %s) — 군단장의 이름 옆에 딱지' % P['nb'])
    ok(len(set(r['h'] for r in m2['rows'])) == 1 and all(not r['clip'] and r['tagIn'] for r in m2['rows']), '군단장의 줄도 높이가 같고 잘리지 않는다')
    B.shot(pg, '65_summon_corps', 150)
    dtap(pg, '#modal .tr[data-v="%d"]' % c0['lead']); dtap(pg, '#modal .tr[data-v="%d"]' % c0['cp'][1])
    pv = pg.evaluate('document.querySelector("#modal .dlg-f .pv").textContent')
    ap0 = pg.evaluate('G.factions[G.player].ap'); pg.evaluate('() => { _tt.length = 0; }'); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(700)
    c1 = pg.evaluate('''() => ({ st: [X.cp[0], X.cp[1], X.cp[2]].map(function (o) { return [o.st, o.dest === X.A.id, o.eta]; }), ap: G.factions[G.player].ap, open: !!MODAL, say: ($('talk').textContent || '') + ' ' + _tt.join(' ') })''')
    print('    ', pv, c1)
    ok('2명' in pv and '1개 성에서' in pv and c1['st'][0][:2] == ['travel', True] and c1['st'][1][:2] == ['travel', True] and c1['st'][2][0] == 'active' and c1['st'][0][2] == P['d'] and ap0 - c1['ap'] == 10 and not c1['open'], '군단장과 한 사람을 부른다: 둘이 길을 떠난다(%d일 뒤 도착 · 행동력 −10 — 내 행동력에서)' % (P['d'] * 10))
    ok('(으)로' not in c1['say'] and re.search(r'2명을 %s(으로|로) 불렀습니다' % re.escape(P['A']), c1['say']), '알림: "%s"' % c1['say'].strip()[-60:])
    c2 = pg.evaluate('''() => { talkHide(); var cp = corpsById(X.corps), n0 = G.log.length; corpsFix(); var L2 = corpsLead(cp); return { lead: L2 ? L2.id : -1, log: G.log.slice(n0).map(function (l) { return l.t; }) }; }''')
    ok(c2['lead'] == c0['cp'][2] and any('군단장을 맡았다' in l for l in c2['log']), '군단장이 떠난 군단은 남은 사람을 군단장으로 세운다 — "%s"' % (c2['log'][0] if c2['log'] else ''))
    close_all(pg)

    print('66. 옆 성에서 등용하면 등용한 성으로 온다')
    r0 = pg.evaluate('''() => { var eo = G.officers.filter(function (o) { return o.f >= 0 && o.f !== G.player && o.st === 'active' && o.unit === null && !isLord(o) && !bondOf(o); }); X.c1 = eo[0]; X.c2 = eo[1];
      var J = X.nb2 || X.nb; X.J = J; captureOfficer(eo[0], G.player, J); captureOfficer(eo[1], G.player, X.A); eo[0].ask = 0; eo[1].ask = 0; recruitRoll = function () { return -1; };
      baseOfficers(X.A).forEach(function (o) { if (!jobOf(o)) o.acted = false; }); G.factions[G.player].ap = 900; reindex(); selectBase(X.A); gotoBase(X.A, 'men');
      return { J: J.n, n1: eo[0].n, n2: eo[1].n, near: captivesNear(X.A).indexOf(eo[0]) >= 0, d: travelTurns(J, X.A) }; }'''); pg.wait_for_timeout(300)
    tapsel(pg, '#sheet [data-a=recruit]'); pg.wait_for_function('() => !!MODAL', timeout=8000); pg.wait_for_timeout(350)
    bd = pg.evaluate('''() => { var e = document.querySelector('#modal .row[data-a=t][data-v="' + X.c1.id + '"]'); return e ? (e.querySelector('.nm .hi') || {}).textContent || '' : null; }''')
    ok(r0['near'] and bd == '포로·' + r0['J'], '등용 창: 옆 성(%s)에 가둔 포로의 줄(딱지 "%s")' % (r0['J'], bd))
    dtap(pg, '#modal .row[data-a=t][data-v="%d"]' % pg.evaluate('X.c1.id')); pg.wait_for_timeout(350)
    pg.evaluate('() => { _tt.length = 0; }'); dtap(pg, '#modal .tr', 0); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(800)
    r1 = pg.evaluate('''() => ({ st: X.c1.st, f: X.c1.f === G.player, loc: X.c1.loc === X.J.id, dest: X.c1.dest === X.A.id, eta: X.c1.eta, jail: X.J.captives.indexOf(X.c1.id), say: ($('talk').textContent || '') + ' ' + _tt.join(' '), inJ: baseOfficers(X.J).indexOf(X.c1) >= 0 })''')
    print('    ', r1)
    ok(r1['f'] and r1['st'] == 'travel' and r1['loc'] and r1['dest'] and r1['eta'] == r0['d'] and r1['jail'] < 0 and not r1['inJ'], '%s: 옥에서 나와 등용을 권한 성(%s)으로 떠난다(%d일) — 가둔 성(%s)의 무장이 되지 않는다' % (r0['n1'], P['A'], r0['d'] * 10, r0['J']))
    ok(('합류했습니다' in r1['say']) and ('%d일 뒤 %s에 도착' % (r0['d'] * 10, P['A'])) in r1['say'], '알림에 오는 날이 적힌다 — "%s"' % r1['say'].strip()[-50:])
    close_all(pg); pg.evaluate('() => { talkHide(); selectBase(X.A); gotoBase(X.A, "men"); }'); pg.wait_for_timeout(300)
    row = pg.evaluate('''() => { var e = document.querySelector('#sheet .rows .row[data-v="' + X.c1.id + '"]'); return e ? { dim: e.classList.contains('dim'), rt: e.querySelector('.rt').innerText.replace(/\\n/g, ' / ') } : null; }''')
    ok(row and row['dim'] and '이동 중' in row['rt'] and ('%d일' % (r0['d'] * 10)) in row['rt'], '등용한 성의 무장 목록에 오는 중으로 보인다(흐리게 · "%s")' % (row['rt'] if row else ''))
    B.shot(pg, '66_coming', 150)
    r2 = pg.evaluate('''() => { var n = 0; while (X.c1.st === 'travel' && n < 20) { phaseStart(G.player); n++; } var r = cmdRecruit(X.A, idleOfficers(X.A).filter(function (o) { return !isLord(o); })[0].id, X.c2.id); return { n: n, st: X.c1.st, at: X.c1.loc === X.A.id, here: [r.ok, r.joined, r.eta, X.c2.st, X.c2.loc === X.A.id] }; }''')
    ok(r2['n'] == r0['d'] and r2['st'] == 'active' and r2['at'], '%d일 뒤 등용한 성에 닿는다' % (r0['d'] * 10))
    ok(r2['here'] == [True, True, 0, 'active', True], '그 성에 가둔 포로(%s)는 전처럼 바로 합류한다' % r0['n2'])

    print('도움말')
    hp = pg.evaluate('''() => { var d = document.createElement('div'); d.innerHTML = HELP_HTML; var t = d.textContent; return t.indexOf('등용') >= 0 && t.indexOf('응하면 그 자리에서 내 거점으로 넘어옵니다') < 0; }''')
    ok(hp, '도움말: 등용(그 자리에서 넘어온다는 옛 글이 없다)')

if __name__ == '__main__':
    B.run(steps, 390, 844, 1)
    errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'bgm/' not in e and '404' not in e]
    print('console errors:', errs[:5])
    print('\nFAILS %d %s' % (len(fails), json.dumps(fails, ensure_ascii=False)))
    sys.exit(1 if fails or errs else 0)
