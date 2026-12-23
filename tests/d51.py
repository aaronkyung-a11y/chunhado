# v0.34 — 손보기 묶음을 화면으로 확인한다.          python3 tests/d51.py      찍은 그림은 tests/shots51/
#   1 창을 다시 그릴 때의 깜빡임 · 7 [외교]의 자리 · 10 '강노 먼저' · 11 인연 맺기의 짧은 풀이 · 17 풍향계와 바람 없음 · 18 · 19 누를 때까지 멈추는 장면 ·
#   20 음악(못 받은 곡 · 대신 트는 곡 · 다시 받기) · 21 · 49 군단 창의 작은 지도 고르기 · 23 성의 병력 · 25 지금 할 일 · 28 의견 보내기 · 29 링크 미리보기 ·
#   32 밀려나는 부대 · 34 벽력거의 이름 · 46 낱말이 끊기지 않는다(360 · 390 · 412) · 47 인물의 말 · 48 이름표 글꼴
#   음악은 판 옆의 bgm/ 에서 읽으므로 앱판(dist/pwa/)으로 본다.
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots51')
os.makedirs(B.SHOTS, exist_ok=True)
DIST = os.path.join(B.ROOT, '..', 'dist')
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel
def head(pg): return pg.evaluate('MODAL && document.querySelector("#modal .dlg-h h2") ? document.querySelector("#modal .dlg-h h2").textContent : ""')
def dtap(pg, sel, nth=0):                                # 창의 단추: 창이 그려진 지 0.3초가 지나야 눌린다
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000)
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(260)
def begin(pg):
    B.start(pg, 0)
    if pg.evaluate('!!MODAL'): pg.evaluate('closeDialog()')
    pg.evaluate('talkHide()'); pg.wait_for_timeout(300)

# 싸움터: 내 기병(축출 — 밀어내는 전법) 옆에 적 창병
SETUP = '''() => {
  function field() { for (var r = 92; r < 112; r++) for (var c = 146; c < 168; c++) { var good = true; for (var dr = -2; dr <= 2 && good; dr++) for (var dc = -3; dc <= 3 && good; dc++) { var k = K(c + dc, r + dr); if (TCH[k] !== 112 || ZONE[k] >= 0 || BAT[k] !== undefined || PAT[k] || UAT[k]) good = false; } if (good) return [c, r]; } return null; }
  var f = field(), b = facBases(G.player)[0], eb = G.bases.filter(function (x) { return x.owner >= 0 && x.owner !== G.player && x.kind === 'city'; })[0];
  b.w.spear = 30000; b.w.horse = 30000; b.troops = 60000; b.food = 200000; G.factions[G.player].ap = 250; eb.troops = 60000; eb.w.spear = 30000; eb.food = 200000; G.factions[eb.owner].ap = 250;
  if (G.peace) G.peace.until = 0;
  var me = idleOfficers(b).filter(function (o) { return !isLord(o); }).sort(function (x, y) { return 'CBAS'.indexOf(y.apt[3]) - 'CBAS'.indexOf(x.apt[3]) || y.war - x.war; })[0], foe = idleOfficers(eb).filter(function (o) { return !isLord(o); }).sort(function (x, y) { return cmdCap(y) - cmdCap(x) || x.war - y.war; })[0];
  var a = cmdDeploy(b, { type: 'cav', ids: [me.id], troops: 4000, food: 5000 }).unit, d = cmdDeploy(eb, { type: 'spear', ids: [foe.id], troops: 4000, food: 5000 }).unit;
  placeUnit(a, f[0], f[1]); placeUnit(d, f[0] + 1, f[1]);
  [a, d].forEach(function (u) { u.born = -9; u.done = false; u.mp = uMaxMp(u); u.morale = 100; });
  window.T = { a: a.id, d: d.id, f: f, b: b.id, eb: eb.id };
  EVQ.length = 0; clearSel(); syncScene(); jumpTo(f[0], f[1], 1.5); requestDraw();
  return { a: uName(a), d: uName(d), apt: me.apt };
}'''
RESET = '''() => { var a = UMAP[T.a], d = UMAP[T.d]; placeUnit(a, T.f[0], T.f[1]); placeUnit(d, T.f[0] + 1, T.f[1]);
  [a, d].forEach(function (u) { u.troops = 4000; u.morale = 100; u.status = null; u.done = false; u.mp = uMaxMp(u); u.ox = -1; }); clearSel(); syncScene(); selectUnit(a, true); UI.target = { kind: 'unit', u: d, c: d.c, r: d.r }; refreshSheet(); }'''
# 낱말이 두 줄에 걸쳤는가 · 묶음(.nb)이 끊겼는가 · 단추의 글이 테두리에 닿았는가
SCAN = '''(sel) => { var root = document.querySelector(sel), bad = []; if (!root) return ['(없음) ' + sel];
  function vis(el) { if (!el.getClientRects().length) return false; var cs = getComputedStyle(el); return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; }
  var tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n;
  while ((n = tw.nextNode())) {
    var el = n.parentElement; if (!el || !vis(el)) continue;
    var tx = n.nodeValue, re = /[^\\s()\\[\\]·—→~:,.]+/g, m;
    while ((m = re.exec(tx))) {
      if (!/[가-힣]/.test(m[0]) || m[0].length < 2) continue;
      var r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
      var rs = r.getClientRects(), tops = {}, w = 0; for (var i = 0; i < rs.length; i++) if (rs[i].width > 0.5) { tops[Math.round(rs[i].top / 4)] = 1; w += rs[i].width; }
      if (Object.keys(tops).length > 1) { var box = el.closest('button, .row, p, li, td, div') || el; if (w <= box.getBoundingClientRect().width - 2) bad.push('끊긴 낱말 "' + m[0] + '" (' + (el.className || el.tagName) + ')'); }
    }
  }
  Array.prototype.forEach.call(root.querySelectorAll('.nb'), function (e) { if (vis(e) && e.getClientRects().length > 1) bad.push('끊긴 묶음 "' + e.textContent + '"'); });
  Array.prototype.forEach.call(root.querySelectorAll('.act, .cmd, .opt'), function (b) {
    if (!vis(b)) return; var br = b.getBoundingClientRect(), tw2 = document.createTreeWalker(b, NodeFilter.SHOW_TEXT, null), t;
    while ((t = tw2.nextNode())) { if (!t.nodeValue.trim() || !vis(t.parentElement) || t.parentElement.classList.contains('rec')) continue; var r2 = document.createRange(); r2.selectNodeContents(t); var q = r2.getClientRects();
      for (var j = 0; j < q.length; j++) if (q[j].width > 0.5 && (q[j].left < br.left + 3 || q[j].right > br.right - 3)) { bad.push('테두리에 닿은 글 "' + t.nodeValue.trim() + '" (' + Math.round(q[j].left - br.left) + ' · ' + Math.round(br.right - q[j].right) + ')'); break; } }
  });
  return bad; }'''

def steps(pg):
    print('0. 판')
    v = pg.evaluate('GAME_VERSION'); ok(v == B.VER, '판 번호 %s' % v)
    begin(pg)
    pg.evaluate(SETUP)
    BID = pg.evaluate('T.b')

    print('1. 창을 다시 그릴 때(깜빡임)')
    pg.evaluate('clearSel(); gotoBase(G.bases[T.b], "men")'); pg.wait_for_timeout(500)
    f1 = pg.evaluate('''async () => { var sh = $('sheet'), out = { ops: [] };
      var mo = new MutationObserver(function (ms) { ms.forEach(function (m) { Array.prototype.forEach.call(m.addedNodes, function (nd) { if (nd.classList && nd.classList.contains('morehint')) out.ops.push([nd.className, getComputedStyle(nd).opacity]); }); }); });
      mo.observe(sh, { childList: true, subtree: true });
      var body = sh.querySelector('.sh-body'); out.scroll = body.scrollHeight - body.clientHeight;
      sh._h = null; refreshSheet(); await new Promise(function (r) { setTimeout(r, 60); });
      var n0 = sh.firstElementChild; refreshSheet(); refreshSheet(); out.same = sh.firstElementChild === n0;
      G.bases[T.b].gold += 7; refreshSheet(); out.changed = sh.firstElementChild !== n0; G.bases[T.b].gold -= 7; refreshSheet();
      await new Promise(function (r) { setTimeout(r, 120); }); mo.disconnect();
      out.keep = Object.keys(IMG_KEEP).length; out.warm = typeof gameWarm === 'function' && WARM.g === G; return out; }''')
    print('   ', f1)
    ok(f1['scroll'] > 40 and len(f1['ops']) >= 1 and all('on' in o[0].split() and o[1] == '1' for o in f1['ops']), "'아래에 더 있습니다' 표시는 처음부터 켜진 채 붙는다(스며들며 창 아래를 가리지 않는다) — %s" % f1['ops'][:2])
    ok(f1['same'] and f1['changed'], '달라진 것이 없으면 창을 다시 그리지 않는다 · 달라지면 다시 그린다')
    n1 = pg.evaluate('''() => { window._n0 = $('sheet').firstElementChild; return true; }''')
    tapsel(pg, '#sheet .tabs [data-v=men]'); pg.wait_for_timeout(200)
    ok(pg.evaluate('''$('sheet').firstElementChild !== window._n0'''), '단추를 누른 뒤에는 언제나 다시 그린다')
    ok(f1['keep'] >= 20 and f1['warm'], '이 판의 초상을 미리 받아 붙잡아 둔다(%d장)' % f1['keep'])

    print('7. [외교]의 자리')
    t7 = pg.evaluate('''() => { var out = {}; ['home', 'mil', 'men', 'fac'].forEach(function (k) { gotoBase(G.bases[T.b], k); var t = document.querySelector('#sheet .tabs'); out[k] = [!!t.querySelector('[data-a=dip]'), !!document.querySelector('#sheet .cmds [data-a=dip]')]; });
      var bs = document.querySelectorAll('#sheet .tabs button'), last = bs[bs.length - 1], r = document.querySelector('#sheet .tabs').getBoundingClientRect(), lr = last.getBoundingClientRect();
      out.tabs = Array.prototype.map.call(bs, function (e) { return e.textContent; }); out.fit = lr.right <= r.right + 1 && last.scrollWidth <= last.clientWidth + 1; out.title = last.title; return out; }''')
    print('   ', t7)
    ok(all(t7[k] == [True, False] for k in ('home', 'mil', 'men', 'fac')) and t7['tabs'][-1].startswith('외교') and t7['fit'], '[외교]는 탭 줄의 맨 끝에 — 인재 탭의 명령 단추에는 없다 %s' % t7['tabs'])
    tapsel(pg, '#sheet .tabs [data-a=dip]'); pg.wait_for_timeout(400)
    ok(head(pg).startswith('외교 — ') and pg.evaluate('''document.querySelectorAll('#modal .rows.dipl .row[data-a=f]').length''') >= 1, '누르면 외교 창이 열린다(%s)' % head(pg))
    B.shot(pg, '7_dip', 200); pg.evaluate('closeDialog()')

    print('10 · 11. 연구 창 · 인연 맺기')
    pg.evaluate('flowTech(G.bases[T.b])'); pg.wait_for_timeout(300)
    r10 = pg.evaluate('''() => Array.prototype.map.call(document.querySelectorAll('#modal .tcr'), function (e) { return [e.getAttribute('data-v'), e.querySelector('.rt').textContent, e.querySelector('.rt').scrollWidth <= e.querySelector('.rt').clientWidth + 1]; })''')
    print('   ', r10)
    rep = [x for x in r10 if x[0] == 'rep'][0]
    ok(rep[1] == '강노 먼저' and all('를' != x[1][-1:] for x in r10), "연노의 줄: '%s'(전에는 '강노를')" % rep[1])
    B.shot(pg, '10_tech', 200); pg.evaluate('closeDialog()')
    t11 = pg.evaluate('''() => { var L = off(G.factions[G.player].lord); flowTie(L); var n = document.querySelector('#modal .dlg-b .note'), d = document.querySelector('#modal details.tiem');
      return { head: document.querySelector('#modal .dlg-h h2').textContent, note: n ? n.innerText : '', lines: n ? Math.round(n.getBoundingClientRect().height / parseFloat(getComputedStyle(n).lineHeight)) : 99, det: d ? [d.open, d.querySelectorAll('li').length] : null }; }''')
    print('   ', t11)
    ok(t11['head'].startswith('인연 맺기') and len(t11['note']) <= 70 and t11['lines'] <= 2 and t11['det'] == [False, 4] and '충성 100' in t11['note'], '인연 맺기의 풀이는 두 줄 안(%d자) — 나머지는 [자세히]에 접어 둔다' % len(t11['note']))
    B.shot(pg, '11_tie', 200); pg.evaluate('closeDialog()')

    print('17. 풍향계와 바람 없음')
    pg.evaluate('''() => { if (MODAL) closeDialog(); clearRet(); clearSel(); showHome(); WX_K.on = 1; refreshHud(); }'''); pg.wait_for_timeout(300)
    w = pg.evaluate('''() => { var out = { chip: [], calm: -1 };
      function force(o) { window._wx0 = window._wx0 || wxAt; wxAt = function (t) { var m = turnMonth(t); return { t: t, m: m, s: seasonOf(m), rain: false, snow: false, dir: o.dir, str: o.str }; }; refreshHud(); }
      [[0, 1], [2, 2], [5, 3], [1, 0]].forEach(function (p) { force({ dir: p[0], str: p[1] }); var e = $('wx'), a = e.querySelector('.wx-a');
        out.chip.push({ txt: e.innerText.replace(/\\s+/g, ' ').trim(), w: a.getAttribute('data-w'), ang: a.getAttribute('data-ang'), barbs: (a.innerHTML.match(/l-2\\.6 -3\\.6/g) || []).length, ring: /stroke-dasharray/.test(a.innerHTML), g: /rotate\\(/.test(a.innerHTML), aria: e.getAttribute('aria-label'), gale: e.classList.contains('gale'), size: Math.round(a.getBoundingClientRect().width) }); });
      showWx(); out.dlg = document.querySelector('#modal .dlg-b').innerText.replace(/\\n+/g, ' / '); closeDialog();
      wxAt = window._wx0; window._wx0 = null; refreshHud();
      for (var t = G.turn; t < G.turn + 600; t++) if (wxAt(t).str === 0) { out.calm = t - G.turn; break; }
      return out; }''')
    for c in w['chip']: print('   ', c)
    ch = w['chip']
    ok(all(not re.search('미풍|강풍|바람', c['txt']) for c in ch) and [c['w'] for c in ch] == ['미풍', '바람', '강풍', '바람 없음'] and [c['barbs'] for c in ch] == [1, 2, 3, 0], '표에는 글자 없이 풍향계 — 깃 하나 · 둘 · 셋 · 바람 없음은 깃이 없다')
    ok([c['ang'] for c in ch[:3]] == ['0', '-60', '120'] and all(c['g'] for c in ch[:3]) and ch[3]['ring'] and not ch[3]['g'] and ch[2]['gale'] and all(c['size'] >= 22 for c in ch), '살은 바람이 부는 쪽을 가리킨다(0 · -60 · 120도) · 바람이 없으면 점선 고리')
    ok('바람 없음' in ch[3]['aria'] and '바람 없음 — 불이 바람을 타고 번지지 않습니다' in w['dlg'] and '풍향계' in w['dlg'] and '등지고' not in w['dlg'], '바람 없음의 풀이: "%s"' % ch[3]['aria'])
    ok(0 <= w['calm'] < 600, '이 판에서 바람 없는 날이 온다(%d턴 뒤)' % w['calm'])
    pg.evaluate('showWx()'); B.shot(pg, '17_wx', 300); pg.evaluate('closeDialog(); WX_K.on = 0; refreshHud()')

    print('18 · 19. 누를 때까지 멈추는 장면')
    h18 = pg.evaluate('''async () => { window._pe = []; var b = G.bases[T.b]; clearSel(); hideSheet(); UI.play = { skip: false, rest: [], ans: [], cp: 0 }; $('app').classList.add('playing');
      presentEvent({ t: 'news', hold: 1, f: G.player, c: b.c, r: b.r, text: '<b>강노 연구를 마쳤습니다</b> — 우리 노병이 이제 <b>강노병</b>입니다.' }, function () { _pe.push('news'); });
      await new Promise(function (r) { setTimeout(r, 1200); }); var out = { hold0: $('play').classList.contains('hold'), hint0: $('play').querySelector('.pl-hint').textContent, cap: $('plMsg').textContent };
      await new Promise(function (r) { setTimeout(r, 3200); }); out.after4 = _pe.slice(); out.hold4 = $('play').classList.contains('hold');
      return out; }''')
    B.shot(pg, '18_hold', 100)
    pg.touchscreen.tap(200, 300); pg.wait_for_timeout(400)
    h18b = pg.evaluate('''() => ({ pe: _pe.slice(), hold: $('play').classList.contains('hold'), hint: $('play').querySelector('.pl-hint').textContent })''')
    print('   ', h18, h18b)
    ok(h18['hold0'] and h18['after4'] == [] and h18['hold4'] and '연구를 마쳤습니다' in h18['cap'] and '넘어갑니다' in h18['hint0'], '연구를 마쳤다는 소식은 4초가 지나도 그대로 멈춰 있다("%s")' % h18['hint0'])
    ok(h18b['pe'] == ['news'] and not h18b['hold'] and h18b['hint'] == '화면을 누르면 다음 장면', '화면을 누르면 넘어간다')
    h18c = pg.evaluate('''async () => { window._pe = []; var b = G.bases[T.b];
      presentEvent({ t: 'news', hold: 1, f: G.player, c: b.c, r: b.r, text: '<b>시험</b>' }, function () { _pe.push('news'); });
      await new Promise(function (r) { setTimeout(r, 300); }); var w0 = !!UI.play.wake; playNudge(); var early = _pe.slice();      // 뜬 직후(0.3초)의 누름
      await new Promise(function (r) { setTimeout(r, 200); }); playSkip(); await new Promise(function (r) { setTimeout(r, 200); });
      var out = { w0: w0, early: early, skip: _pe.slice() }; $('veil').classList.remove('on'); UI.play.skip = false; return out; }''')
    ok(h18c['early'] == [] and h18c['skip'] == ['news'], '뜬 직후의 누름은 받지 않는다 · [건너뛰기]는 넘긴다 %s' % h18c)
    f19 = pg.evaluate('''async () => { window._pe = []; var fs = G.factions.filter(function (f) { return f.alive && f.id !== G.player; });
      presentEvent({ t: 'fallen', cls: 2, f: fs[2].id, by: fs[3].id, b: facBases(fs[3].id)[0].id, free: 2, cap: 0, capBy: 0 }, function () { _pe.push('fallen'); });
      await new Promise(function (r) { setTimeout(r, 5200); });
      return { shown: !$('fallen').hidden && $('fallen').classList.contains('on'), pe: _pe.slice(), txt: $('fallen').textContent.slice(0, 30) }; }''')
    B.shot(pg, '19_fallen', 100)
    tapsel(pg, '#fallen .btn'); pg.wait_for_timeout(600)
    f19b = pg.evaluate('''() => { var out = { pe: _pe.slice(), hidden: $('fallen').hidden }; UI.play = null; $('app').classList.remove('playing'); talkHide(); showHome(); return out; }''')
    print('   ', f19, f19b)
    ok(f19['shown'] and f19['pe'] == [] and '멸망' in f19['txt'], '남들끼리의 멸망 화면도 5초가 지나도 그대로 있다(전에는 3.4초 뒤에 넘어갔다)')
    ok(f19b['pe'] == ['fallen'] and f19b['hidden'], '[확인]을 누르면 닫히고 다음 장면으로')

    print('20. 음악 — 못 받은 곡')
    m = pg.evaluate('''async () => { var out = {}, sl = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
      UI.music = true; stopBgm(); BGM.dead = {}; playBgm('siege'); await sl(1500); out.ok = [BGM.name, BGM.file, BGM.mode];
      stopBgm(); BGM.dead = { siege: Date.now() }; playBgm('siege'); await sl(1500); out.fall = [BGM.name, BGM.file, BGM.mode, BGM.fell];
      stopBgm(); BGM.dead = {}; ['siege', 'battle1', 'battle2', 'battle3', 'battle4'].forEach(function (f) { BGM.dead[f] = Date.now(); }); playBgm('siege'); await sl(900); out.syn = [BGM.name, BGM.mode, BGM.fell, SYN.name];
      playBgm('siege'); await sl(300); out.noProbe = !BGM.probe && BGM.mode === 'syn';                         // 틈(40초)이 지나기 전에는 다시 받아 보지 않는다
      Object.keys(BGM.dead).forEach(function (f) { BGM.dead[f] = Date.now() - BGM_RETRY - 500; });
      playBgm('siege'); out.probing = !!BGM.probe; await sl(3000); out.back = [BGM.name, BGM.file, BGM.mode, BGM.fell];
      stopBgm(); BGM.dead = {}; BGM.dead.bogus = 1; out.old = bgmDead('bogus');                               // 옛 표시(1)는 죽은 것으로 치지 않는다
      BGM.dead = {}; playBgm(bgmForState()); return out; }''')
    print('   ', m)
    ok(m['ok'] == ['siege', 'siege', 'file'], '공성 곡을 받으면 공성 곡')
    ok(m['fall'][0] == 'siege' and m['fall'][1].startswith('battle') and m['fall'][2] == 'file' and m['fall'][3] == '', '공성 곡을 못 받으면 받아 둔 전투곡(%s) — 코드로 내는 음악이 아니다' % m['fall'][1])
    ok(m['syn'] == ['siege', 'syn', 'siege', 'battle'] and m['noProbe'], '전투곡까지 못 받을 때만 코드로 내는 음악 · 40초 안에는 다시 받아 보지 않는다')
    ok(m['probing'] and m['back'][1] == 'siege' and m['back'][2] == 'file' and m['back'][3] == '' and not m['old'], '틈이 지나면 소리 없이 받아 보고, 받아지면 그 곡으로 돌아온다 %s' % m['back'])

    print('21 · 49. 군단 창의 작은 지도')
    cm = pg.evaluate('''() => { var me = G.player, A = G.bases[T.b], nb = G.bases.filter(function (b) { return b.owner !== me && b.kind === 'city' && b.id !== T.eb; }).sort(function (x, y) { return hdist(x.c, x.r, A.c, A.r) - hdist(y.c, y.r, A.c, A.r); }).slice(0, 3);
      nb.forEach(function (b) { b.owner = me; b.corps = 0; }); var os_ = idleOfficers(A).filter(function (o) { return !isLord(o); }); os_[0].loc = nb[0].id; os_[1].loc = nb[1].id; os_[2].loc = nb[2].id;
      window.T2 = { nb: nb.map(function (b) { return b.id; }) }; syncScene(); showCorpsNew();
      var hs = document.querySelectorAll('#modal .smap .sm-hit'); return { hits: hs.length, a: hs.length ? hs[0].getAttribute('data-a') : '', ids: Array.prototype.map.call(hs, function (e) { return +e.getAttribute('data-v'); }), tip: (document.querySelector('#modal .sm-tip') || {}).textContent || '', rows: document.querySelectorAll('#modal .rows .row').length }; }''')
    print('   ', cm)
    ok(cm['hits'] == cm['rows'] and cm['hits'] == 4 and cm['a'] == 'b' and '눌러도' in cm['tip'], '새 군단: 작은 지도의 내 거점 %d곳을 누를 수 있다' % cm['hits'])
    def hit_xy(pg, bid):
        return pg.evaluate('''(id) => { var e = document.querySelector('#modal .smap .sm-hit[data-v="' + id + '"]'); e.scrollIntoView({ block: 'center' }); var r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, Math.round(r.width)]; }''', bid)
    nb0 = pg.evaluate('T2.nb[0]'); x, y, hw = hit_xy(pg, nb0)
    pg.wait_for_function('() => Date.now() - MPAINT > 320'); pg.touchscreen.tap(x, y); pg.wait_for_timeout(350)
    s1 = pg.evaluate('''(id) => { var row = document.querySelector('#modal .rows .row[data-v="' + id + '"]'), sq = document.querySelectorAll('#modal .smap rect[stroke="#b5332a"]').length; return [row.classList.contains('sel'), sq, document.querySelector('#modal .pv').textContent]; }''', nb0)
    x, y, hw = hit_xy(pg, nb0); pg.wait_for_function('() => Date.now() - MPAINT > 320'); pg.touchscreen.tap(x, y); pg.wait_for_timeout(350)
    s2 = pg.evaluate('''(id) => document.querySelector('#modal .rows .row[data-v="' + id + '"]').classList.contains('sel')''', nb0)
    print('   ', s1, s2, hw)
    ok(s1[0] and s1[1] == 1 and '1' in s1[2] and not s2 and hw >= 18, '지도의 거점을 누르면 목록의 그 줄이 골라지고(붉은 테두리), 다시 누르면 풀린다 — 누를 자리 %dpx' % hw)
    B.shot(pg, '49_corpsnew', 200); pg.evaluate('closeDialog()')
    ct = pg.evaluate('''() => { var r = corpsCreate([T2.nb[0], T2.nb[1]]); if (!r.ok) return r.msg; var cp = r.corps; window.T2.cp = cp.id; syncScene(); pickCorpsTarget(cp);
      var hs = document.querySelectorAll('#modal .smap .sm-hit'), rows = document.querySelectorAll('#modal .rows.cptl .row'), sv = document.querySelector('#modal .smap').getBoundingClientRect(), names = document.querySelectorAll('#modal .smap text.sm-n').length;
      return { head: document.querySelector('#modal .dlg-h h2').textContent, hits: hs.length, rows: rows.length, a: hs.length ? hs[0].getAttribute('data-a') : '', first: rows.length ? +rows[0].getAttribute('data-v') : -1, map: [Math.round(sv.width), Math.round(sv.height)], names: names,
        inView: Array.prototype.every.call(hs, function (e) { var q = e.getBoundingClientRect(); return q.right > sv.left && q.left < sv.right && q.bottom > sv.top && q.top < sv.bottom; }) }; }''')
    print('   ', ct)
    ok(isinstance(ct, dict) and '어디를 칠까요' in ct['head'] and ct['hits'] == ct['rows'] and ct['rows'] >= 5 and ct['a'] == 't' and ct['inView'] and ct['map'][0] > 250, "'어디를 칠까요' 창에 작은 지도 — 칠 곳 %d곳이 모두 지도 안에 있고 누를 수 있다" % ct['hits'])
    B.shot(pg, '21_target', 300)
    tgt = ct['first']; x, y, hw = hit_xy(pg, tgt); pg.wait_for_function('() => Date.now() - MPAINT > 320'); pg.touchscreen.tap(x, y); pg.wait_for_timeout(500)
    c2 = pg.evaluate('''() => { var cp = corpsById(T2.cp); return [cp.dir, cp.target]; }''')
    ok(c2 == ['atk', tgt], '지도에서 누른 곳이 군단의 칠 곳이 된다 %s' % c2)
    cd = pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); var cp = corpsById(T2.cp); pickCorpsDest(cp); var hs = document.querySelectorAll('#modal .smap .sm-hit'); var o = { d: [hs.length, document.querySelectorAll('#modal .rows .row').length, hs.length ? hs[0].getAttribute('data-a') : ''] };
      closeDialog(); pickCorpsBase(cp); hs = document.querySelectorAll('#modal .smap .sm-hit'); o.b = [hs.length, document.querySelectorAll('#modal .rows .row').length, hs.length ? hs[0].getAttribute('data-a') : '']; closeDialog(); return o; }''')
    print('   ', cd)
    ok(cd['d'][0] == cd['d'][1] and cd['d'][0] >= 1 and cd['d'][2] == 'd' and cd['b'][0] == cd['b'][1] and cd['b'][0] >= 1 and cd['b'][2] == 'b', "'어디로 보낼까요' · '넣을 거점' 창의 지도도 누를 수 있다")
    pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); }''')

    print('23 · 48. 성의 이름표')
    lb = pg.evaluate('''async () => { var d0 = drawLabel, seen = {}; drawLabel = function (lab, ls) { seen[ls[0].t] = ls.map(function (x) { return [x.t, x.px]; }); return d0.apply(this, arguments); };
      var b = G.bases[T.b], o = b.r & 1, a = UMAP[T.a]; clearSel(); placeUnit(a, b.c + o - 1, b.r - 1); syncScene(); requestDraw(); await new Promise(function (r) { setTimeout(r, 400); });
      var out = { crowd: baseCrowd(b), ls: seen[b.n], want: fmt(b.troops) };
      labelsRedraw(); out.cleared = R3.bases.every(function (x) { return x.sig === ''; }); await new Promise(function (r) { setTimeout(r, 400); }); out.redrawn = R3.bases.some(function (x) { return x.sig !== ''; });
      out.fw = typeof fontWarm === 'function'; try { fontWarm(); out.fwOk = true; } catch (e) { out.fwOk = String(e); }
      drawLabel = d0; placeUnit(a, T.f[0], T.f[1]); syncScene(); return out; }''')
    print('   ', lb)
    ok(lb['crowd'] == 1 and lb['ls'] and len(lb['ls']) == 2 and lb['ls'][1][0] == lb['want'] and lb['ls'][1][1] == 9.5, '부대가 곁에 서 있어도 성의 이름표에 병력이 남는다 %s' % lb['ls'])
    ok(lb['cleared'] and lb['redrawn'] and lb['fw'] and lb['fwOk'] is True, '글꼴 조각을 받은 뒤 이름표를 다시 그린다(labelsRedraw) · 판에 들어설 때 이름표의 글자를 미리 받는다(fontWarm)')

    print('25 · 47. 지금 할 일 · 인물의 말')
    td = pg.evaluate('''() => { var out = {}, me = G.player, bs = directBases(me), F = G.factions[me];      // 할 일은 직할 거점만(군단의 거점은 군단장이 다스린다)
      F.ap = 200; var L = todoList(); out.rows = bs.filter(function (b) { return idleOfficers(b).length > 0; }).map(function (b) { return [b.n, L.filter(function (x) { return x.t.indexOf(b.n + ' — 쉬는 무장') === 0; }).length]; });
      var ba = baseAdvice; baseAdvice = function () { return null; }; var L2 = todoList(); baseAdvice = ba;
      out.plain = bs.filter(function (b) { return idleOfficers(b).length > 0; }).map(function (b) { var x = L2.filter(function (y) { return y.t.indexOf(b.n + ' — 쉬는 무장') === 0; })[0]; return [b.n, !!x, x ? !!x.info : null, x ? x.go : null]; }); out.need2 = L2.need;
      var says = []; function take(L0) { L0.forEach(function (x) { if (x.say) says.push(x.say); }); (L0.cs ? L0.cs.list : []).forEach(function (c) { var t = counselText(c); if (t && t.say) says.push(t.say); }); }
      take(L); F.ap = 0; take(todoList()); F.ap = 200; facUnits(me).forEach(function (u) { u.done = true; }); bs.forEach(function (b) { idleOfficers(b).forEach(function (o) { o.acted = true; }); }); var L3 = todoList(); take(L3); out.endSay = L3.filter(function (x) { return x.cls === 'end'; }).map(function (x) { return x.say; });
      bs.forEach(function (b) { baseOfficers(b).forEach(function (o) { o.acted = false; }); }); facUnits(me).forEach(function (u) { u.done = false; });
      out.n = says.length; out.bad = says.filter(function (s) { return /턴|행동력/.test(s); }); out.apSay = says.filter(function (s) { return /여력/.test(s); }).length; return out; }''')
    print('   ', {k: td[k] for k in ('rows', 'plain', 'need2', 'n', 'bad', 'endSay')})
    ok(len(td['rows']) >= 2 and all(r[1] == 1 for r in td['rows']), "'지금 할 일'에 쉬는 무장이 있는 거점이 모두 나온다 %s" % td['rows'])
    ok(all(p[1] and p[2] is True and p[3][0] == 'base' for p in td['plain']), '군사가 권할 것이 없는 거점도 적는다(꼭 해야 할 일로는 세지 않는다)')
    ok(td['n'] >= 6 and td['bad'] == [] and td['apSay'] >= 1 and td['endSay'] and '다음을 기약' in td['endSay'][0], "군사 · 무장의 말 %d마디에 '턴 · 행동력'이 없다 — 끝말: %s" % (td['n'], td['endSay']))

    print('28 · 34 · 35. 의견 보내기 · 벽력거 · 특기')
    pg.evaluate('showMenu()'); pg.wait_for_timeout(300)
    fb = pg.evaluate('''() => { var a = document.querySelector('#modal a.fbk'); if (!a) return null; var r = a.getBoundingClientRect(), d = document.querySelector('#modal .dlg').getBoundingClientRect(); return { href: a.href, target: a.target, rel: a.rel, txt: a.innerText.replace(/\\n+/g, ' | '), inside: r.left >= d.left && r.right <= d.right, h: Math.round(r.height), col: getComputedStyle(a).color, deco: getComputedStyle(a).textDecorationLine }; }''')
    print('   ', fb)
    q = fb['href'].split('?', 1)[1] if fb else ''
    from urllib.parse import parse_qs
    qs = parse_qs(q)
    ok(fb and fb['href'].startswith('https://docs.google.com/forms/d/e/1FAIpQLScDCwaLuZ5m6TpVGFi9_PgMuohOMRTOMQyjCqONB5TcSc8UpA/viewform?') and fb['target'] == '_blank' and 'noopener' in fb['rel'] and fb['txt'].startswith('의견 보내기') and fb['inside'] and fb['h'] >= 40 and fb['deco'] == 'none', '메뉴에 [의견 보내기] — 새 창으로 구글 설문')
    ok(qs.get('entry.734589774') == [B.VER] and '군' in qs.get('entry.1506956025', [''])[0] and '년' in qs.get('entry.1506956025', [''])[0] and len(qs) == 3, '미리 적어 보내는 것은 판 번호와 판 정보뿐: %s' % qs.get('entry.1506956025'))
    B.shot(pg, '28_menu', 200); pg.evaluate('closeDialog()')
    rm = pg.evaluate('''() => { var b = G.bases[T.b], T0 = techOf(G.player), out = {}; b.w.ram = 2; if (!hasFac(b, 'workshop')) { var p = b.plots.filter(function (x) { return !x.fac; })[0]; p.fac = { t: 'workshop', lv: 1, hp: 800 }; }
      function look() { gotoBase(b, 'home'); var wp = document.querySelector('#sheet .wp').innerText.replace(/\\s+/g, ' '); flowProduce(b); var t = document.querySelector('#modal .dlg-b').innerText.replace(/\\n+/g, ' / '); closeDialog(); return [wp, t]; }
      out.before = look(); T0.done.treb = 1; out.after = look(); delete T0.done.treb; b.w.ram = 0;
      out.sk = G.officers.filter(function (o) { return o.n === '하후돈' || o.n === '관색'; }).map(function (o) { return [o.n, o.sk, o.apt]; }); return out; }''')
    print('   ', rm)
    ok('충차 2' in rm['before'][0] and '충차' in rm['before'][1] and '벽력거 2' in rm['after'][0] and '벽력거' in rm['after'][1] and '충차' not in rm['after'][0] and '충차' not in rm['after'][1], "벽력거를 연구한 뒤에는 거점 창과 생산 창에 '벽력거'(전에는 '충차')")
    ok(all(s[1] == '극장' for s in rm['sk']) and len(rm['sk']) >= 1, '하후돈 · 관색의 특기는 극장 %s' % rm['sk'])

    print('32. 밀려나는 부대')
    pushed = None
    for i in range(14):
        pg.evaluate(RESET); pg.wait_for_timeout(300)
        idx = pg.evaluate('''() => { var bs = document.querySelectorAll('#sheet .act'); for (var i = 0; i < bs.length; i++) if (bs[i].querySelector('b').textContent.indexOf('축출') === 0 && !bs[i].classList.contains('off')) return i; return -1; }''')
        if idx < 0: break
        pg.evaluate('''() => { var d = UMAP[T.d], o = R3.units[d.id]; window._tr = { on: true, p: [], home: hexPos(d.c, d.r) };
          (function f() { if (!_tr.on) return; var g = R3.units[T.d] ? R3.units[T.d].g.position : null; if (g) _tr.p.push([performance.now(), g.x, g.z]); requestAnimationFrame(f); })(); }''')
        pg.locator('#sheet .act').nth(idx).tap()
        pg.wait_for_function('() => !UI.busy', timeout=15000); pg.wait_for_timeout(500)
        r = pg.evaluate('''() => { _tr.on = false; var d = UMAP[T.d]; if (MODAL) closeDialog(); talkHide(); if (!d) return { gone: true };
          var h = _tr.home, e = hexPos(d.c, d.r), L = Math.sqrt((e[0] - h[0]) * (e[0] - h[0]) + (e[2] - h[2]) * (e[2] - h[2])), ps = _tr.p.map(function (q) { return Math.sqrt((q[1] - h[0]) * (q[1] - h[0]) + (q[2] - h[2]) * (q[2] - h[2])); });
          var first = -1, back = 0, maxd = 0; for (var i = 0; i < ps.length; i++) { if (first < 0 && ps[i] > L * 0.45) first = i; if (first >= 0 && ps[i] < L * 0.25) back++; maxd = Math.max(maxd, ps[i]); }
          return { moved: L > 0.5, L: +L.toFixed(2), n: ps.length, first: first, back: back, end: +(ps[ps.length - 1] || 0).toFixed(2), max: +maxd.toFixed(2), at: [d.c, d.r] }; }''')
        if r.get('moved'): pushed = r; break
        pg.evaluate('G.seed0 = (G.seed0 + 7919) | 0')            # 전법이 통하지 않았다 — 판의 씨앗을 바꿔 다시
    print('   ', pushed)
    ok(pushed is not None and pushed['n'] >= 20 and pushed['first'] >= 0 and pushed['back'] == 0 and abs(pushed['end'] - pushed['L']) < 0.2, '밀려난 부대는 원래 칸으로 되돌아오지 않고 새 칸에 멈춘다(밀려난 뒤 원래 칸 가까이에 있던 장면 %s개)' % (pushed['back'] if pushed else '?'))
    pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); clearSel(); }''')

def scan(pg):
    W = pg.evaluate('innerWidth')
    print('46. 낱말이 끊기지 않는다 — 폭 %d' % W)
    begin(pg); pg.evaluate(SETUP)
    bad = {}
    def look(name, sel='#sheet'):
        pg.wait_for_timeout(250); r = pg.evaluate(SCAN, sel)
        if r: bad[name] = r
    for pct in (False, True):
        pg.evaluate('(p) => { UI.pct = p; }', pct); pg.evaluate(RESET); look('부대 → 부대(%s)' % ('%' if pct else '말'))
        if W == 360: B.shot(pg, '46_acts_%s' % ('pct' if pct else 'word'), 200)
    # 가장 긴 가늠말('매우 낮음' + 눈금)일 때 — 0.33 에서 '매우 낮 / 음' 으로 끊기던 자리
    pg.evaluate('''() => { UI.pct = false; window._ol = oddsLv; window._oe = oddsEye; oddsLv = function () { return 1; }; oddsEye = function () { return { o: null, adv: false, fine: true }; }; }'''); pg.evaluate(RESET); look('부대 → 부대(매우 낮음)')
    if W == 360: B.shot(pg, '46_acts_long', 200)
    pg.evaluate('''() => { oddsLv = window._ol; oddsEye = window._oe; }''')
    pg.evaluate('''() => { var a = UMAP[T.a]; clearSel(); selectUnit(a, true); UI.target = { kind: 'base', b: G.bases[T.eb], c: G.bases[T.eb].c, r: G.bases[T.eb].r }; refreshSheet(); }'''); look('부대 → 성')
    pg.evaluate('''() => { clearSel(); selectUnit(UMAP[T.a], true); }'''); look('부대')
    for tab in ('home', 'mil', 'men', 'fac'):
        pg.evaluate('(t) => { clearSel(); gotoBase(G.bases[T.b], t); }', tab); look('거점 · ' + tab)
    pg.evaluate('clearSel(); showHome()'); look('STATUS')
    for name, js in (('연구', 'flowTech(G.bases[T.b])'), ('생산', 'flowProduce(G.bases[T.b])'), ('메뉴', 'showMenu()'), ('날씨', 'WX_K.on = 1; showWx()'), ('인연', 'flowTie(off(G.factions[G.player].lord))'), ('외교', 'flowDip(G.bases[T.b])'),
                     ('외교 · 세력', 'flowDipFac(G.bases[T.b], dipFacs()[0])'), ('출진', 'flowDeploy(G.bases[T.b])'), ('징병', 'flowDraft(G.bases[T.b])'), ('전법 풀이', 'RESETX()')):
        if js == 'RESETX()':
            pg.evaluate(RESET); pg.wait_for_timeout(200)
            if pg.evaluate('''!!document.querySelector('#sheet [data-a=tacinfo]')'''): pg.locator('#sheet [data-a=tacinfo]').tap(); pg.wait_for_timeout(300)
            else: continue
        else:
            try: pg.evaluate('() => { if (MODAL) closeDialog(); ' + js + '; }')
            except Exception as e: print('    (건너뜀: %s — %s)' % (name, str(e)[:80])); continue
        if not pg.evaluate('!!MODAL'): print('    (창이 뜨지 않음: %s)' % name); continue
        look('창 · ' + name, '#modal')
        pg.evaluate('() => { if (MODAL) closeDialog(); WX_K.on = 0; }')
    for k, v in bad.items(): print('    %s: %s' % (k, v[:6]))
    ok(not bad, '폭 %d: 낱말이 두 줄에 걸치지 않고, 묶음(기력 10 · 매우 낮음)이 끊기지 않으며, 단추의 글이 테두리에 닿지 않는다' % W)

def files():
    print('29. 링크 미리보기')
    html = open(os.path.join(DIST, 'pwa', 'index.html'), encoding='utf-8').read(); headp = html[:html.index('<style>')]
    def meta(k, attr='property'):
        m = re.search(r'<meta %s="%s" content="([^"]*)">' % (attr, re.escape(k)), headp); return m.group(1) if m else None
    URL = 'https://aaronkyung-a11y.github.io/chunhado/'
    ok(meta('og:title') and meta('og:description') and meta('og:url') == URL and meta('og:image') == URL + 'icons/og.png' and meta('og:type') == 'website' and meta('og:image:width') == '1200' and meta('og:image:height') == '630', 'og:title · description · url · image(1200×630) · type')
    ok(meta('twitter:card', 'name') == 'summary_large_image' and meta('twitter:image', 'name') == URL + 'icons/og.png' and ('<link rel="canonical" href="%s">' % URL) in headp and meta('description', 'name'), 'twitter:card(summary_large_image) · canonical · description')
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', headp, re.S); ld = json.loads(m.group(1)) if m else {}
    ok(ld.get('@type') == 'VideoGame' and ld.get('url') == URL and ld.get('image') == URL + 'icons/og.png' and ld.get('name') == '삼국지 천하도', '구조화 데이터(JSON-LD): VideoGame')
    from PIL import Image
    og = os.path.join(DIST, 'pwa', 'icons', 'og.png'); im = Image.open(og)
    ok(im.size == (1200, 630) and im.format == 'PNG' and 50000 < os.path.getsize(og) < 1500000, '미리보기 그림 icons/og.png — %d×%d · %d바이트' % (im.size[0], im.size[1], os.path.getsize(og)))
    art = open(os.path.join(DIST, 'artifact', 'index.html'), encoding='utf-8').read(); th = os.path.join(DIST, 'artifact', 'thumb.png')
    ok(0 <= art.find('<link rel="artifact-thumbnail" href="thumb.png">') < 8000 and os.path.exists(th) and os.path.getsize(th) < 1000000 and 'og:image' not in art[:9000], '아티팩트 판에는 미리보기 그림 하나(thumb.png %d바이트 — 첫 8KB 안에 적는다)' % os.path.getsize(th))
    off = open(os.path.join(DIST, 'offline.html'), encoding='utf-8').read()[:9000]
    ok('og:image' not in off and 'artifact-thumbnail' not in off, '파일로 여는 판에는 넣지 않는다')

files()
B.URL = 'file://' + os.path.join(DIST, 'pwa', 'index.html')
B.run(steps, 412, 915, 1)
for w_, h_ in ((360, 760), (390, 844), (412, 915)): B.run(scan, w_, h_, 2)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'willReadFrequently' not in e]
print('오류 기록:', errs[:8])
ok(not errs, '콘솔 오류 없음')
print('\nd51: %d fail' % len(fails))
for f in fails: print('  FAIL ' + f)
sys.exit(1 if fails else 0)
