# v0.33 — 소리와 영상(묶음 4B)을 화면으로 확인한다.          python3 tests/d50.py      찍은 그림은 tests/shots50/
#   첫 오프닝(46 — [새 게임]을 처음 누를 때 한 번 · 도움말에서 다시 보기) · 시대의 영상(11 — 소리 · 음악 줄이기 · 큰 글이 걷힌다 · 못 틀면 예전 오프닝) ·
#   끝(44 — 집안의 영상과 글 · 군주의 장면 그림 · 그 밖은 함께 쓰는 영상과 글) · 음악(10 — 곡 목록 · 차례로 돌기 · 일기토 · 공성 · 줄였다 되돌리기)
#   영상과 음악은 판 옆의 video/ · bgm/ 에서 읽으므로 앱판(dist/pwa/)으로 본다. 시험 틀의 크롬은 H.264 를 튼다(진짜 크롬).
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots50')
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
CINE = '''() => { var b = $('cine'), v = b.querySelector('video'), tx = b.querySelector('.cn-tx');
  return { cls: b.className, on: CINE.on, held: CINE.held, name: CINE.name, snd: CINE.snd, was: CINE.was, cap: (b.querySelector('.cn-tx b') || {}).textContent || '', sub: (b.querySelector('.cn-tx span') || {}).textContent || '',
    capOp: tx ? +getComputedStyle(tx).opacity : -1, t: v ? v.currentTime : -1, dur: v ? v.duration : -1, paused: v ? v.paused : null, muted: v ? v.muted : null, vol: v ? v.volume : -1, w: v ? v.videoWidth : 0, h: v ? v.videoHeight : 0,
    src: v ? (v.currentSrc || '').split('/').pop() : '', duck: BGM.duck, bvol: BGM.el ? BGM.el.volume : -1, bname: BGM.name, want: BGM.want, modal: !!MODAL }; }'''
def playing(pg, ms=12000):
    pg.wait_for_function('$("cine").classList.contains("play")', timeout=ms); pg.wait_for_timeout(1200)
    return pg.evaluate(CINE)
def to_title(pg):
    pg.evaluate('''() => { if (MODAL) closeDialog(); cineHide(); UI.ending = null; talkHide(); clearSel(); G = null; UI.ret = null; hideSheet(); showTitle(); playBgm('title'); }'''); pg.wait_for_timeout(300)
def pick(pg, scen, lord):                                # 시대와 군주를 고른다([시작]은 누르지 않는다)
    tapsel(pg, '#tNew'); pg.wait_for_function('!!MODAL', timeout=8000)
    dtap(pg, '#modal .scb[data-v="%s"]' % scen)
    i = pg.evaluate('''(n) => { var rs = document.querySelectorAll('#modal .row .nm'); for (var i = 0; i < rs.length; i++) if (rs[i].firstChild.textContent.trim() === n) return i; return -1; }''', lord)
    assert i >= 0, (scen, lord)
    dtap(pg, '#modal .row', i)
def begin(pg, scen, lord):
    pick(pg, scen, lord); dtap(pg, '#modal [data-a=go]')
def open_help_video(pg):                                 # 도움말은 접힌 목록이다 — '영상'을 눌러 편다
    i = pg.evaluate('''() => { var ss = document.querySelectorAll('#modal summary'); for (var i = 0; i < ss.length; i++) if (ss[i].textContent.trim() === '영상과 소리') return i; return -1; }''')
    assert i >= 0
    pg.locator('#modal summary').nth(i).scroll_into_view_if_needed(); pg.wait_for_timeout(150); dtap(pg, '#modal summary', i)
    pg.locator('#modal [data-a=intro]').scroll_into_view_if_needed(); pg.wait_for_timeout(200)

def steps(pg):
    print('0. 판과 파일')
    b0 = pg.evaluate('''() => ({ ver: GAME_VERSION, video: UI.video, sound: UI.sound, music: UI.music, tracks: BGM_TRACKS, k: CINE_K, endings: Object.keys(ENDINGS).length, due: introDue(), ls: lsGet('chunhado_intro') })''')
    print('   ', b0)
    ok(b0['ver'] == B.VER and b0['video'] is False and b0['due'] is False, '판 번호 %s · 시험 틀은 영상을 꺼 둔다 — 꺼져 있으면 첫 오프닝도 나오지 않는다' % b0['ver'])
    ok(len(b0['tracks']['field']) == 5 and len(b0['tracks']['tense']) == 2 and len(b0['tracks']['battle']) == 4 and b0['tracks']['duel'] == ['duel'] and b0['tracks']['siege'] == ['siege'] and b0['endings'] == 14, '곡 목록 평시 5 · 긴장 2 · 전투 4 · 일기토 · 공성 / 끝의 글 14집안')

    print('1. 첫 오프닝(46)')
    pg.evaluate('''() => { try { localStorage.removeItem('chunhado_intro'); } catch (e) { /* */ } INTRO_SEEN = false; UI.video = true; }''')
    ok(pg.evaluate('introDue()'), '영상이 켜져 있고 아직 본 적이 없으면 첫 오프닝을 틀 차례다')
    tapsel(pg, '#tNew')
    c = playing(pg); print('    첫 오프닝:', c); B.shot(pg, 'a1_intro', 100)
    ok(c['on'] and c['name'] == 'intro' and c['src'] == 'intro.mp4' and c['w'] == 540 and c['h'] == 960 and 24 < c['dur'] < 31 and c['t'] > 0.4 and not c['paused'] and not c['modal'], '[새 게임]을 처음 누르면 첫 오프닝이 화면을 덮고 돈다(%s · %d × %d · %.1f초)' % (c['src'], c['w'], c['h'], c['dur']))
    ok(c['muted'] is False and abs(c['vol'] - 0.9) < 0.01 and c['snd'] and c['duck'] < 0.05 and (c['bvol'] < 0.03 or c['bvol'] == -1), '소리를 내어 틀고(크기 %.1f) 그동안 음악은 잦아든다(줄임 %.2f · 음악의 크기 %.2f)' % (c['vol'], c['duck'], c['bvol']))
    ok(c['cap'] == '三國志' and '영웅' in c['sub'] and c['capOp'] > 0.5 and pg.evaluate('lsGet("chunhado_intro")') == '1', '큰 글 %s / %s · 돌기 시작하면 봤다고 적는다' % (c['cap'], c['sub']))
    pg.wait_for_timeout(4600)
    c2 = pg.evaluate(CINE)
    ok('capout' in c2['cls'] and c2['capOp'] < 0.25 and c2['t'] > c['t'] + 3, '큰 글은 4.2초 뒤에 걷힌다(불투명도 %.2f) — 영상은 그대로 돈다(%.1f초)' % (c2['capOp'], c2['t']))
    pg.touchscreen.tap(190, 400); pg.wait_for_timeout(250)
    c3 = pg.evaluate(CINE)
    ok(not c3['on'] and '새 판' in head(pg) and not c3['snd'], '화면을 누르면 건너뛰고 시대 고르기 화면이 뜬다 — %s' % head(pg))
    pg.wait_for_timeout(1100)
    c4 = pg.evaluate(CINE)
    ok(c4['duck'] > 0.97 and c4['cls'] == '' and (c4['bvol'] > 0.3 or c4['bvol'] == -1), '영상이 걷히면 음악이 돌아온다(줄임 %.2f · 음악의 크기 %.2f)' % (c4['duck'], c4['bvol']))
    pg.evaluate('closeDialog()'); pg.wait_for_timeout(200)
    tapsel(pg, '#tNew'); pg.wait_for_timeout(500)
    ok('새 판' in head(pg) and pg.evaluate('$("cine").className') == '' and not pg.evaluate('introDue()'), '두 번째부터는 첫 오프닝 없이 곧바로 시대 고르기')
    ok(pg.evaluate('''() => { var k = lsGet('chunhado_intro'); try { localStorage.removeItem('chunhado_intro'); } catch (e) { /* */ } var d = introDue(); lsSet('chunhado_intro', k); return [INTRO_SEEN, d]; }''') == [True, False], '저장이 지워져도(저장이 안 되는 곳) 한 번 연 동안에는 다시 나오지 않는다')
    pg.evaluate('closeDialog()'); pg.wait_for_timeout(200)
    tapsel(pg, '#tHelp'); pg.wait_for_timeout(300)
    hp = pg.evaluate('''() => { var b = document.querySelector('#modal [data-a=intro]'); return { btn: b ? b.textContent : '', txt: document.querySelector('#modal .dlg').textContent }; }''')
    ok(hp['btn'] == '첫 오프닝 다시 보기' and '시대의 영상' in hp['txt'] and '효과음' in hp['txt'], '도움말의 영상 — [첫 오프닝 다시 보기] 단추')
    open_help_video(pg); dtap(pg, '#modal [data-a=intro]')
    c5 = playing(pg)
    ok(c5['name'] == 'intro' and c5['on'] and not c5['modal'], '[첫 오프닝 다시 보기] — 도움말이 닫히고 다시 돈다')
    pg.touchscreen.tap(190, 400); pg.wait_for_timeout(1300)
    ok(pg.evaluate('!MODAL && !CINE.on && !$("title").classList.contains("off")') and pg.evaluate('BGM.duck') > 0.97, '건너뛰면 제목 화면 그대로(창은 뜨지 않는다)')

    print('2. 시대의 영상(11)')
    begin(pg, '221', '유비')
    e = playing(pg); print('    221년:', e); B.shot(pg, 'b1_era221', 100)
    ok(e['on'] and e['name'] == 'era_221' and e['src'] == 'era_221.mp4' and e['w'] == 540 and 24 < e['dur'] < 31 and e['muted'] is False and e['duck'] < 0.05, '221년 유비로 시작 — 이릉대전의 영상이 소리와 함께 돈다(%s · %.1f초 · 음악 줄임 %.2f)' % (e['src'], e['dur'], e['duck']))
    ok(e['cap'] == '夷陵之戰' and '221년' in e['sub'] and pg.evaluate('!!G && !MODAL && $("title").classList.contains("off")'), '큰 글 %s / %s · 판은 이미 시작되어 있다' % (e['cap'], e['sub']))
    pg.touchscreen.tap(190, 400); pg.wait_for_timeout(1500)
    e2 = pg.evaluate(CINE)
    ok(not e2['on'] and '221년' in head(pg) and e2['duck'] > 0.97 and e2['want'] == pg.evaluate('bgmForState()'), '누르면 건너뛰고 첫 창이 뜬다 — %s · 음악은 그때의 장면(%s)으로 돌아온다' % (head(pg), e2['want']))
    to_title(pg)
    years = pg.evaluate('scenarioList().map(function (s) { return s.year; })')
    have = [y for y in years if os.path.isfile(os.path.join(DIST, 'pwa', 'video', 'era_%d.mp4' % y))]
    ok(len(years) == 9 and have == years, '아홉 시대 모두 제 영상 파일이 있다: %s' % years)
    pg.evaluate('() => { UI.sound = false; }')
    begin(pg, '207', '조조')
    q = playing(pg)
    ok(q['name'] == 'era_207' and q['muted'] is True and q['duck'] > 0.97 and not q['snd'] and not q['was'], '효과음을 끄면 영상은 소리 없이 돌고 음악은 그대로 흐른다(%s)' % q['src'])
    pg.touchscreen.tap(190, 400); pg.wait_for_timeout(900); pg.evaluate('() => { UI.sound = true; }'); to_title(pg)
    # 틀 수 없는 영상 → 예전 오프닝
    pg.evaluate('''() => { window.CB = null; cinePlay('era_999', { cap: '試', sub: '없는 파일', sound: true, alt: 'opening' }, function (s) { window.CB = [s, CINE.name]; }); }''')
    a = playing(pg)
    ok(a['name'] == 'opening' and a['muted'] is True and a['cap'] == '試' and a['duck'] > 0.97 and a['w'] == 720, '그 시대의 영상을 틀 수 없으면 예전 오프닝이 대신 돈다(소리 없이 · %s)' % a['src'])
    pg.touchscreen.tap(190, 400); pg.wait_for_timeout(700)
    ok(pg.evaluate('window.CB') == [True, 'opening'], '대신 돈 영상이 끝나면(건너뛰면) 다음으로 넘어간다 — 한 번만 부른다')
    t0 = pg.evaluate('''() => { window.CB = null; window.T0 = performance.now(); try { localStorage.removeItem('chunhado_intro'); } catch (e) { /* */ }
      cinePlay('intro_x', { sound: true, played: function () { lsSet('chunhado_intro', '1'); } }, function (s) { window.CB = [s, Math.round(performance.now() - T0)]; }); return true; }''')
    pg.wait_for_function('window.CB !== null', timeout=9000)
    cb = pg.evaluate('window.CB')
    ok(cb[0] is True and cb[1] < 6500 and pg.evaluate('lsGet("chunhado_intro")') is None and pg.evaluate('$("cine").className') == '', '대신 틀 것도 없으면 조용히 건너뛴다(%dms) — 돌지 못했으면 봤다고 적지 않는다' % cb[1])
    pg.evaluate('''() => { lsSet('chunhado_intro', '1'); }''')

    print('3. 끝(44)')
    begin(pg, '194', '조조')
    playing(pg); pg.touchscreen.tap(190, 400); pg.wait_for_timeout(900); pg.evaluate('closeDialog()'); pg.wait_for_timeout(300)
    pg.evaluate('() => { G.over = "win"; showGameOver(); }')
    w = playing(pg); print('    조조의 끝:', w); B.shot(pg, 'c1_end_cao', 100)
    ok(w['on'] and w['name'] == 'end_cao' and w['src'] == 'end_cao.mp4' and w['cap'] == '天下統一' and not w['modal'] and w['bname'] == 'victory', '조조로 천하통일 — 조조 집안의 끝 영상이 먼저 돈다(%s) · 창은 아직' % w['src'])
    ok((w['muted'] is False and w['duck'] < 0.05) or (w['muted'] is True and w['duck'] > 0.97), '소리가 나면 음악을 줄이고, 소리 있는 재생이 막혀 있으면 소리 없이 돈다(여기서는 %s)' % ('소리 남' if not w['muted'] else '소리 없음'))
    pg.evaluate('() => { var v = $("cine").querySelector("video"); v.currentTime = v.duration - 1.6; }')
    pg.wait_for_function('CINE.held === true', timeout=9000); pg.wait_for_timeout(1200)
    d = pg.evaluate('''() => { var m = document.querySelector('#modal'), c = m.querySelector('.endc'), p = c ? c.querySelector('.por') : null, b = m.querySelector('[data-a=t]'), r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      return { h: m.querySelector('h2').textContent, txt: c ? c.innerText.replace(/\\n+/g, ' / ') : '', por: p ? [p.className, Math.round(p.getBoundingClientRect().width), /url\\(/.test(p.style.backgroundImage || '')] : null, hit: e === b || b.contains(e),
        held: CINE.held, paused: $('cine').querySelector('video').paused, capOp: +getComputedStyle($('cine').querySelector('.cn-tx')).opacity, bname: BGM.name, duck: BGM.duck, was: CINE.was, bt: BGM.el ? BGM.el.currentTime : -1 }; }''')
    print('    끝 창:', d); B.shot(pg, 'c2_end_cao_dialog', 200)
    ok(d['h'] == '천하통일' and '조조가 천하를 하나로 만들었습니다' in d['txt'] and '난세의 간웅' in d['txt'] and d['hit'], '영상이 끝나면 그 마지막 장면 위에 끝 창 — 조조 집안의 글: %s…' % d['txt'][:60])
    ok(d['por'] is not None and d['por'][1] >= 60 and d['held'] and d['paused'] and d['capOp'] > 0.8, '창에 군주의 장면 그림(%s) · 바탕은 영상의 마지막 장면 · 큰 글(天下統一)이 다시 보인다' % (d['por'],))
    ok(d['bname'] == 'victory' and d['duck'] > 0.9 and (not d['was'] or d['bt'] < 6), '승리의 곡이 흐른다 — 영상이 소리를 냈으면 처음부터 다시(%.1f초째)' % d['bt'])
    dtap(pg, '#modal [data-a=t]'); pg.wait_for_timeout(900)
    ok(pg.evaluate('[!!G, $("title").classList.contains("off"), $("cine").className, !!MODAL]') == [False, False, '', False], '[처음으로] — 제목 화면으로')
    # 집안마다: 영상 없이(끈 채) 끝 창의 글만 본다
    pg.evaluate('() => { UI.video = false; }')
    res = {}
    for scen, lord in (('194', '손책'), ('227', '유선'), ('194', '이각'), ('194', '원술'), ('194', '공융'), ('184', '장각')):
        begin(pg, scen, lord); pg.wait_for_timeout(500); pg.evaluate('closeDialog()')
        res[lord] = pg.evaluate('''() => { G.over = 'win'; var v = endVid(), h = facHouse(G.player); showGameOver(); var c = document.querySelector('#modal .endc'); return { vid: v, house: h, txt: c ? c.innerText.replace(/\\n+/g, ' / ') : '', h2: document.querySelector('#modal h2').textContent, cine: $('cine').className }; }''')
        to_title(pg)
    for k in res: print('    %s: %s · %s · %s…' % (k, res[k]['house'], res[k]['vid'] or '(함께 쓰는 영상)', res[k]['txt'][:50]))
    ok(res['손책']['vid'] == 'end_sun' and '강동의 범' in res['손책']['txt'] and res['유선']['vid'] == 'end_liu' and '도원' in res['유선']['txt'] and res['이각']['vid'] == 'end_dong' and '서량의 철기' in res['이각']['txt'], '손책 → 손씨 · 유선 → 유비 집안 · 이각 → 동탁 집안의 영상과 글(군주가 바뀌어 있어도 집안으로 고른다)')
    ok(res['원술']['vid'] == '' and '꿀물' in res['원술']['txt'] and res['장각']['vid'] == '' and '누런 하늘' in res['장각']['txt'], '원술 · 장각: 영상은 함께 쓰는 것, 글은 제 것')
    ok(res['공융']['vid'] == '' and '공융의 깃발 아래' in res['공융']['txt'] and all(r['h2'] == '천하통일' and r['cine'] == '' for r in res.values()), '공융: 함께 쓰는 영상과 글(이름을 끼워 넣는다) · 영상을 끄면 창만 뜬다')
    begin(pg, '194', '유비'); pg.wait_for_timeout(500); pg.evaluate('closeDialog()')
    lose = pg.evaluate('''() => { G.over = 'lose'; showGameOver(); return { h2: document.querySelector('#modal h2').textContent, txt: document.querySelector('#modal .dlg-b').innerText, endc: !!document.querySelector('#modal .endc') }; }''')
    ok(lose['h2'] == '패망' and '역사 속으로 사라졌습니다' in lose['txt'] and not lose['endc'], '진 판의 끝 창은 전과 같다')
    to_title(pg)

    print('4. 음악(10)')
    seq = pg.evaluate('''async () => { var out = []; BGM.idx = {}; for (var i = 0; i < 6; i++) { stopBgm(); playBgm('field'); await new Promise(function (r) { setTimeout(r, 80); }); out.push(BGM.file); } stopBgm(); return out; }''')
    ok(len(set(seq[:5])) == 5 and seq[5] == seq[0] and seq[0] == 'field1', '평시의 곡 다섯이 차례로 돈다: %s' % seq)
    ld = pg.evaluate('''async () => { var ns = ['field3', 'field4', 'field5', 'tense2', 'battle3', 'battle4', 'duel', 'siege'], out = {};
      for (var i = 0; i < ns.length; i++) { out[ns[i]] = await new Promise(function (res) { var a = new Audio(); a.preload = 'metadata'; a.onloadedmetadata = function () { res(Math.round(a.duration)); }; a.onerror = function () { res(-1); }; a.src = 'bgm/' + ns[i] + '.mp3'; setTimeout(function () { res(-2); }, 6000); }); }
      return out; }''')
    ok(all(v > 120 for v in ld.values()), '새 여덟 곡이 읽힌다(길이, 초): %s' % ld)
    begin(pg, '194', '조조'); pg.wait_for_timeout(500); pg.evaluate('closeDialog()'); pg.wait_for_timeout(300)
    m0 = pg.evaluate('''() => ({ state: bgmForState(), want: BGM.want })''')
    du = pg.evaluate('''async () => { var os = G.officers.filter(function (o) { return o.st === 'active' && o.f >= 0; }), S = duelNew('duel', os[0], os[5]); window.DD = 0;
      duelOpen(S, null, { sub: '시험' }, function () { window.DD++; }); var a = BGM.want; await new Promise(function (r) { setTimeout(r, 900); }); var f = BGM.file, nm = BGM.name; duClose(); return { open: a, file: f, name: nm, close: BGM.want, state: bgmForState(), dd: window.DD, busy: UI.busy }; }''')
    print('    일기토:', du)
    ok(du['open'] == 'duel' and du['name'] == 'duel' and du['file'] == 'duel' and du['close'] == du['state'] and du['dd'] == 1, '일기토 화면이 뜨면 일기토의 곡(%s) — 닫히면 그때의 장면(%s)으로' % (du['file'], du['close']))
    sg = pg.evaluate('''() => { var out = {}; UI.battleTurn = undefined; UI.battleKind = undefined; out.calm = bgmForState();
      battleBgm(false); out.field = [BGM.want, bgmForState()]; battleBgm(true); out.keep1 = BGM.want;      // v0.34(22): 싸움곡이 흐르는 동안에는 성을 쳐도 곡을 바꾸지 않는다
      UI.battleTurn = undefined; UI.battleKind = undefined; playBgm('field');
      battleBgm(true); out.siege = [BGM.want, bgmForState(), UI.battleTurn === G.turn]; battleBgm(false); out.keep2 = BGM.want;
      UI.battleTurn = undefined; UI.battleKind = undefined;
      var b = facBases(G.player)[0], foe = -1; for (var i = 0; i < G.factions.length; i++) if (i !== G.player && G.factions[i].alive) { foe = i; break; }
      var o = G.officers.filter(function (x) { return x.f === foe && x.st === 'active' && x.unit === null && !isLord(x); })[0], spot = null;
      nbrsAll(b.c, b.r).forEach(function (n) { if (!spot && inMap(n[0], n[1]) && !UAT[K(n[0], n[1])] && BAT[K(n[0], n[1])] === undefined) spot = n; });
      if (!spot) nbrsAll(b.c, b.r).forEach(function (n) { nbrsAll(n[0], n[1]).forEach(function (q) { if (!spot && inMap(q[0], q[1]) && !UAT[K(q[0], q[1])] && BAT[K(q[0], q[1])] === undefined) spot = q; }); });
      var u = { id: G.nextUnit++, f: foe, type: 0, troops: 3000, max: 3000, off: [o.id], c: spot[0], r: spot[1], morale: 80, food: 5000, dest: -1, mp: 0, done: false, status: null, stT: 0 }; o.unit = u.id; addUnit(u);
      out.near = bgmForState(); out.dist = hdist(b.c, b.r, spot[0], spot[1]); removeUnit(u); out.after = bgmForState(); return out; }''')
    print('    공성:', sg)
    ok((sg['calm'] == 'tense' or sg['calm'].startswith('field')) and sg['field'] == ['battle', 'battle'] and sg['siege'] == ['siege', 'siege', True] and sg['keep1'] == 'battle' and sg['keep2'] == 'siege', '들판의 싸움은 전투곡 · 성을 치거나 막는 싸움은 공성곡(한 턴 동안 이어진다) · 싸움이 이어지는 동안에는 처음 튼 곡 그대로(v0.34)')
    ok(sg['near'] == 'siege' and sg['dist'] <= 2 and (sg['after'] == 'tense' or sg['after'].startswith('field')), '적이 내 성 두 칸 안에 오면 공성곡(거리 %d) — 물러가면 %s' % (sg['dist'], sg['after']))
    dk = pg.evaluate('''async () => { stopBgm(); playBgm('field'); for (var w = 0; w < 40 && !(BGM.el && Math.abs(BGM.el.volume - BGM.vol) < 0.03); w++) await new Promise(function (r) { setTimeout(r, 250); }); var a = BGM.el, v0 = a ? a.volume : -1;
      bgmDuck(0, 200); await new Promise(function (r) { setTimeout(r, 500); }); var v1 = a ? a.volume : -1, d1 = BGM.duck;
      stopBgm(); playBgm('tense'); await new Promise(function (r) { setTimeout(r, 2200); }); var v2 = BGM.el.volume, n2 = BGM.name;      // 줄인 채로 곡이 바뀌어도 줄인 대로
      bgmDuck(1, 200); await new Promise(function (r) { setTimeout(r, 600); }); return { mode: BGM.mode, v0: v0, v1: v1, d1: d1, v2: v2, n2: n2, v3: BGM.el.volume, d3: BGM.duck, vol: BGM.vol }; }''')
    print('    줄이기:', dk)
    ok(dk['mode'] == 'file' and abs(dk['v0'] - dk['vol']) < 0.03 and dk['v1'] < 0.02 and dk['d1'] < 0.01, '음악을 줄이면 소리가 잦아든다(%.2f → %.2f)' % (dk['v0'], dk['v1']))
    ok(dk['n2'] == 'tense' and dk['v2'] < 0.02 and abs(dk['v3'] - dk['vol']) < 0.03 and dk['d3'] > 0.99, '줄인 채로 곡이 바뀌어도 줄인 대로(%.2f) — 되돌리면 제 크기(%.2f)' % (dk['v2'], dk['v3']))
    to_title(pg)

def small(pg):
    print('5. 작은 화면(360 × 640)')
    pg.evaluate('() => { UI.video = false; }')
    begin(pg, '194', '조조'); pg.wait_for_timeout(500); pg.evaluate('closeDialog()')
    s = pg.evaluate('''() => { G.over = 'win'; showGameOver(); var d = document.querySelector('#modal .dlg'), r = d.getBoundingClientRect(), b = document.querySelector('#modal .dlg-b'), t = document.querySelector('#modal [data-a=t]').getBoundingClientRect(), p = document.querySelector('#modal .endc .por').getBoundingClientRect();
      return { dlg: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)], iw: innerWidth, ih: innerHeight, wide: b.scrollWidth > b.clientWidth + 1, scroll: b.scrollHeight > b.clientHeight + 1, btn: [Math.round(t.top), Math.round(t.bottom)], por: [Math.round(p.width), Math.round(p.height)] }; }''')
    print('   ', s); B.shot(pg, 'e1_small_end', 300)
    ok(s['dlg'][0] >= 0 and s['dlg'][2] <= s['iw'] and s['dlg'][3] <= s['ih'] and not s['wide'] and s['btn'][1] <= s['ih'] and s['por'][0] >= 60, '끝 창이 화면 안에 든다 — 옆으로 넘치지 않고 [처음으로]가 보인다 %s' % (s['dlg'],))
    pg.evaluate('''() => { closeDialog(); cineHide(); UI.ending = null; G = null; hideSheet(); showTitle(); }'''); pg.wait_for_timeout(300)
    tapsel(pg, '#tHelp'); pg.wait_for_timeout(300)
    open_help_video(pg)
    hb = pg.evaluate('''() => { var b = document.querySelector('#modal [data-a=intro]'), r = b.getBoundingClientRect(), bb = document.querySelector('#modal .dlg-b'); return [Math.round(r.left), Math.round(r.right), Math.round(r.height), innerWidth, bb.scrollWidth > bb.clientWidth + 1]; }''')
    ok(hb[0] >= 0 and hb[1] <= hb[3] and hb[2] >= 36 and not hb[4], '도움말의 [첫 오프닝 다시 보기]가 화면 안에 든다 %s' % hb)
    pg.evaluate('closeDialog()')

B.URL = 'file://' + os.path.join(DIST, 'pwa', 'index.html')
B.run(steps, 390, 844, 2)
B.run(small, 360, 640, 2)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'willReadFrequently' not in e and not ('404' in e and '/video/' in e)]
print('오류 기록:', errs[:8])
ok(len(errs) == 0, '오류 · 경고 기록이 없다(%d건 — 없는 영상 파일을 읽으려던 것은 뺀다)' % len(errs))
print('\nd50: %d fail' % len(fails))
for f in fails: print('  ✗ ' + f)
sys.exit(1 if fails else 0)
