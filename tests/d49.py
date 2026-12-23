# v0.32 — 시대와 날씨(묶음 4A)를 화면으로 확인한다.          python3 tests/d49.py      찍은 그림은 tests/shots49/
#   시대 고르기 화면(6 — 큰 제목 · 판도 지도 · 지도에서 군주 고르기) · 221년 이릉대전(7) ·
#   계절 · 날씨 · 바람(19 — 지도 왼쪽 위의 표 · 창 · 비와 눈 · 화공 단추의 날씨 몫 · 겨울의 이동력) · 구름 전환(51 — 판에 들어갈 때 · 계절이 바뀔 때 · 멸망 화면 · 누르면 걷힌다) · 360 × 640
import sys, os, re, io, json
os.environ.setdefault('WX', '1'); os.environ.setdefault('WIPE', '1')      # 이 시험은 날씨와 구름 전환을 켜고 돈다(시험 도구는 꺼 둔 채로 연다)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots49')
os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel
def dtap(pg, sel, nth=0):                                # 창의 단추: 창이 그려진 지 0.3초가 지나야 눌린다
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000)
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(260)
def clean(pg): pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); clearSel(); HOME.open = false; if (typeof ocardClose === 'function') ocardClose(); }''')
def wipe_done(pg, ms=9000):
    pg.wait_for_function('() => !WIPE', timeout=ms); pg.wait_for_timeout(150)
ERA = '''() => { var q = function (s) { return document.querySelector('#modal ' + s); }, qa = function (s) { return [].slice.call(document.querySelectorAll('#modal ' + s)); };
  var m = q('.eramap'), r = m.getBoundingClientRect(), b = q('.dlg-b'), card = q('.era-card').getBoundingClientRect(), tops = {};
  qa('.scb').forEach(function (e) { tops[Math.round(e.getBoundingClientRect().top)] = 1; });
  var fills = {}; qa('.eramap circle[stroke]').forEach(function (e) { var f = e.getAttribute('fill'); fills[f] = (fills[f] || 0) + 1; });
  return { h: q('h2').textContent, n: qa('.scb').length, chipRows: Object.keys(tops).length, on: qa('.scb.on').map(function (e) { return e.getAttribute('data-v'); }).join(),
    y: q('.era-y').textContent, yPx: parseFloat(getComputedStyle(q('.era-y')).fontSize), nm: q('.era-n').textContent, nmPx: parseFloat(getComputedStyle(q('.era-n')).fontSize), han: q('.era-h').textContent, sub: q('.era-card .scsub').textContent,
    map: [Math.round(r.width), Math.round(r.height)], ar: r.width / r.height, war: MAP3D.WX / MAP3D.WZ, mapTop: Math.round(r.top), ih: innerHeight,
    cities: qa('.eramap circle[stroke]').length, gates: qa('.eramap rect').length, hits: qa('.eramap .em-hit').length, img: qa('.eramap image').length, fills: fills,
    red: qa('.eramap circle[stroke="#b5332a"]').length, names: qa('.eramap text.em-n').map(function (e) { return e.textContent; }), lords: qa('.eramap text.em-f').map(function (e) { return e.textContent; }),
    leg: qa('.elg').map(function (e) { return e.textContent; }), legOn: qa('.elg.on').map(function (e) { return e.textContent; }), legOut: qa('.elg').filter(function (e) { var x = e.getBoundingClientRect(); return x.left < card.left - 1 || x.right > card.right + 1; }).length,
    rows: qa('.row').length, rowNames: qa('.row .nm').map(function (e) { return e.firstChild.textContent.trim(); }), sel: qa('.row.sel').length, hint: q('.era-hint').textContent, pv: q('.pv').innerText.replace(/\\n/g, ' / '), go: q('[data-a=go]').disabled,
    wide: b.scrollWidth > b.clientWidth + 1, cut: qa('.scb span').some(function (e) { return e.scrollWidth > e.parentNode.clientWidth + 1; }), dfo: qa('.dfo').length, life: !!q('.lifeb') }; }'''
CITY = '''(name) => { var hs = document.querySelectorAll('#modal .em-hit'), b = baseByName(name), pt = hexCenter(MAPDATA.bases[b].c, MAPDATA.bases[b].r);
  for (var i = 0; i < hs.length; i++) if (Math.abs(+hs[i].getAttribute('cx') - pt[0]) < 0.2 && Math.abs(+hs[i].getAttribute('cy') - pt[1]) < 0.2) { hs[i].scrollIntoView({ block: 'center' }); var r = hs[i].getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; } return null; }'''
WXQ = '''() => { var e = $('wx'), r = e.getBoundingClientRect(), cs = getComputedStyle(e), x = wxNow(), a = e.querySelector('.wx-a'), m = $('mini').getBoundingClientRect(), hud = $('hud').getBoundingClientRect(), fx = $('wxfx'), bf = getComputedStyle(fx.querySelector('i'), '::before');
  return { shown: cs.display !== 'none', rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], txt: (e.innerText.replace(/\\s+/g, ' ').trim() + ' ' + (a ? a.getAttribute('data-w') : '')).trim(), chip: e.innerText.replace(/\\s+/g, ' ').trim(), cls: e.className, aria: e.getAttribute('aria-label'), want: wxText(x),
    rot: a ? 'rotate(' + a.getAttribute('data-ang') + 'deg)' : '', ang: WIND_ANG[x.dir], season: SEASONS[x.s], word: x.snow ? '눈' : (x.rain ? '비' : '맑음'), str: WIND_STR[x.str], tint: $('wxtint').className, fx: fx.className, fxShown: getComputedStyle(fx).display !== 'none', anim: bf.animationName, lean: fx.style.getPropertyValue('--lean'),
    overMini: !(r.right < m.left || r.left > m.right || r.bottom < m.top || r.top > m.bottom), underHud: r.top >= hud.bottom - 12, inside: r.left >= 0 && r.right <= innerWidth }; }'''
FORCE = '''(o) => { window._wx0 = window._wx0 || wxAt; wxAt = function (t) { var m = turnMonth(t); return { t: t, m: m, s: seasonOf(m), rain: !!o.rain, snow: !!o.snow, dir: o.dir || 0, str: o.str || 1 }; }; refreshHud(); }'''
UNFORCE = '''() => { if (window._wx0) { wxAt = window._wx0; window._wx0 = null; } refreshHud(); }'''
PREP = ("function boost(b) { b.troops = 900000; b.food = 9000000; b.gold = Math.max(b.gold, 50000); for (var k in b.w) b.w[k] = 900000; G.factions[b.owner].ap = 900; } "
        "function mk(b, type, troops, c, r, o) { boost(b); o = o || idleOfficers(b).filter(function (x) { return !isLord(x); })[0]; var res = cmdDeploy(b, { type: 'sword', ids: [o.id], troops: 1000, food: 4000 }); if (!res.ok) return -1; var u = res.unit; u.born = -9; u.done = false; u.type = type; u.troops = troops; u.max = troops; u.morale = 100; placeUnit(u, c, r); return u.id; } "
        "function foe() { return G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player && idleOfficers(b).length >= 5; })[0]; } "
        "function free(c, r) { var k = K(c, r); return inMap(c, r) && BAT[k] === undefined && !UAT[k] && !PAT[k]; } "
        "function ring() { for (var r = 8; r < H - 8; r++) for (var c = 8; c < W - 8; c++) { if (terr(c, r) !== 'p' || !free(c, r)) continue; var ns = nbrs(c, r).filter(function (n) { return terr(n[0], n[1]) === 'p' && free(n[0], n[1]); }); if (ns.length === 6) return { d: [c, r], ns: ns }; } return null; } "
        "function acts(a, e) { var u = UMAP[a], d = UMAP[e]; return targetActions(u, { kind: 'unit', u: d, c: d.c, r: d.r }).map(function (x) { return [x.label, !!x.ok, String(x.sub || '').replace(/<[^>]+>/g, ''), x.kind]; }); } "
        "function drop(ids) { (ids || G.units.map(function (u) { return u.id; })).forEach(function (id) { var u = UMAP[id]; if (!u) return; u.off.forEach(function (k) { off(k).unit = null; off(k).acted = false; }); removeUnit(u); }); syncScene(); } "
        "function home() { return G.bases[off(G.factions[G.player].lord).loc]; } ")

print('0. 만든 판')
html = open(os.path.join(B.ROOT, '..', 'dist', 'offline.html'), encoding='utf-8').read()
ok(("var GAME_VERSION = '%s'" % B.VER) in html and 'var WX_K = {' in html and 'var WIPE_K = {' in html and 'function eraMapHtml(' in html and '"id":"221"' in html and 'id="wipe"' in html and 'id="wx"' in html, '판 번호 %s · 날씨의 표 · 구름 전환 · 시대의 지도 · 221년이 들어 있다' % B.VER)
ok('<h3>때와 하늘</h3>' in html and "on: typeof document !== 'undefined' ? 1 : 0" in html, '도움말에 계절 · 날씨 · 바람 · 날씨는 브라우저에서 켜진 채로 시작한다')

def steps(pg):
    def hook():
        pg.on('pageerror', lambda e: print('     PAGEERROR', str(e)[:300]))
    hook()
    on = pg.evaluate('[WX_K.on, WIPE_K.on, GAME_VERSION]')
    ok(on == [1, 1, B.VER], '날씨 · 구름 전환이 켜져 있다 %s' % on)

    # ================= 1. 시대 고르기 화면 =================
    print('1. 시대 고르기 화면(6)')
    tapsel(pg, '#tNew'); pg.wait_for_timeout(400)
    a = pg.evaluate(ERA); print('    ', {k: a[k] for k in ('h', 'n', 'chipRows', 'y', 'yPx', 'nm', 'han', 'map', 'cities', 'gates', 'hits', 'rows', 'mapTop')})
    B.shot(pg, '1_era194', 200)
    ok(a['h'] == '새 판 — 194년 군웅할거' and a['n'] == 9 and a['chipRows'] == 2 and a['on'] == '194' and not a['cut'], '시대 단추 9개가 두 줄(다섯 · 넷) — 처음은 194년 · 이름이 단추 밖으로 넘치지 않는다')
    ok(a['y'] == '194년' and a['yPx'] >= 40 and a['nm'] == '군웅할거' and a['nmPx'] >= 20 and a['han'] == '群雄割據' and '영웅' in a['sub'], '고른 시대가 크게: %s(%dpx) %s(%dpx) %s — %s' % (a['y'], a['yPx'], a['nm'], a['nmPx'], a['han'], a['sub']))
    ok(a['map'][0] >= 300 and abs(a['ar'] - a['war']) < 0.03 and a['img'] == 1 and a['cities'] == 52 and a['gates'] == 7 and a['hits'] >= 28 and a['mapTop'] < a['ih'] - 200, '판도 지도: 폭 %dpx · 도시 52 · 관문 7 · 누를 수 있는 도시 %d — 첫 화면에 지도가 보인다(위 %d)' % (a['map'][0], a['hits'], a['mapTop']))
    ok(len(a['leg']) == 20 and a['rows'] == 20 and a['legOut'] == 0 and not a['wide'] and a['dfo'] == 3 and a['life'] and a['go'] and a['red'] == 0 and '눌러 고르세요' in a['hint'], '세력의 표 20칸(카드 안에 든다) · 군주의 줄 20 · 난이도 · 수명은 그대로 · 고르기 전에는 [시작]이 잠겨 있다')
    ok(sorted(a['lords']) == sorted([x for x in ['마등', '공손찬', '원소', '이각', '유표', '유장', '원술', '사섭', '왕랑'] if x in a['lords']]) and len(a['lords']) >= 5, '도시가 둘 이상인 세력은 지도에 군주의 이름 %s' % a['lords'])
    tapsel(pg, '#modal .scb[data-v="221"]'); pg.wait_for_timeout(350)
    b = pg.evaluate(ERA); print('    ', {k: b[k] for k in ('h', 'y', 'nm', 'han', 'sub', 'fills', 'rowNames', 'lords')})
    B.shot(pg, '1_era221', 200)
    ok(b['h'] == '새 판 — 221년 이릉대전' and b['y'] == '221년' and b['nm'] == '이릉대전' and b['han'] == '夷陵之戰' and '육손' in b['sub'] and b['rowNames'] == ['조비', '유비', '손권', '공손공'], '221년 이릉대전: %s — 군주 %s' % (b['sub'], b['rowNames']))
    ok(sorted(b['fills'].values()) == [1, 9, 18, 24] and len(b['fills']) == 4 and sorted(b['lords']) == ['손권', '유비', '조비'], '그 시대의 판도: 네 빛깔로 24 · 18 · 9 · 1곳(조비 · 손권 · 유비 · 공손공) — 지도에 %s' % b['lords'])
    p = pg.evaluate(CITY, '성도'); pg.wait_for_timeout(250); p = pg.evaluate(CITY, '성도'); pg.touchscreen.tap(p[0], p[1]); pg.wait_for_timeout(450)
    c = pg.evaluate(ERA); print('    ', {k: c[k] for k in ('legOn', 'sel', 'pv', 'hint', 'red', 'names', 'go')})
    B.shot(pg, '1_era221_sel', 200)
    ok(c['legOn'] == ['유비9'] and c['sel'] == 1 and c['pv'].startswith('유비 · 도시 9') and not c['go'] and c['red'] == 9 and sorted(c['names']) == sorted(['성도', '자동', '강주', '영안', '건녕', '운남', '한중', '부릉', '장가']) and '성도 · 자동' in c['hint'], '지도의 성도를 누르면 유비가 골라진다 — 그 세력의 도시 9곳에 붉은 테두리와 이름 · 아래 줄 · [시작]이 열린다')
    tapsel(pg, '#modal .elg', 2); pg.wait_for_timeout(350); d1 = pg.evaluate(ERA)
    tapsel(pg, '#modal .row', 0); pg.wait_for_timeout(350); d2 = pg.evaluate(ERA)
    ok(d1['pv'].startswith('손권 · 도시 18') and d1['red'] == 18 and d2['pv'].startswith('조비 · 도시 24') and d2['red'] == 24 and d2['legOn'] == ['조비24'], '세력의 표를 눌러도(손권), 군주의 줄을 눌러도(조비) 골라지고 지도가 따라 바뀐다')
    tapsel(pg, '#modal .elg', 1); pg.wait_for_timeout(350)

    # ================= 2. 221년으로 시작 · 구름이 걷히며 들어간다 =================
    print('2. 221년 이릉대전(7) · 판에 들어갈 때의 구름(51)')
    pg.evaluate('() => { window._t0 = performance.now(); }')
    pg.locator('#modal [data-a=go]').tap()
    w0 = pg.evaluate('''() => ({ cls: $('wipe').className, cap: $('wipe').querySelector('.wp-t').innerText.replace(/\\n/g, ' / '), on: !!WIPE, disp: getComputedStyle($('wipe')).display, z: +getComputedStyle($('wipe')).zIndex, rect: (function (r) { return [Math.round(r.top), Math.round(r.bottom), Math.round(r.width)]; })($('wipe').getBoundingClientRect()), ih: innerHeight, iw: innerWidth })''')
    pg.wait_for_timeout(120); B.shot(pg, '2_enter_covered', 0)
    wipe_done(pg); w1 = pg.evaluate('''() => ({ cls: $('wipe').className, ms: Math.round(performance.now() - window._t0), disp: getComputedStyle($('wipe')).display, modal: !!MODAL, title: $('title').classList.contains('off') })''')
    print('    ', w0, w1)
    ok(w0['on'] and 'on' in w0['cls'].split() and 'shut' in w0['cls'].split() and w0['disp'] == 'block' and w0['cap'] == '夷陵之戰 / 221년 이릉대전' and w0['rect'] == [0, w0['ih'], w0['iw']] and w0['z'] > 35, '[시작]을 누르면 구름이 화면을 다 덮은 채(위 0 · 아래 %d) 시대의 이름이 뜬다: %s' % (w0['rect'][1], w0['cap']))
    ok(w1['cls'] == '' and w1['disp'] == 'none' and 900 <= w1['ms'] <= 8000 and w1['modal'] and w1['title'], '구름이 걷히고(%.1f초) 첫 창이 나타난다' % (w1['ms'] / 1000.0))
    B.shot(pg, '2_intro', 200)
    dtap(pg, '#modal [data-a=close]'); pg.wait_for_timeout(500)
    g = pg.evaluate('''() => ({ scen: G.scen, date: dateStr(), me: G.factions[G.player].name, titles: G.factions.map(function (F, i) { return titleOf(i); }).join(), city: G.bases[off(G.factions[G.player].lord).loc].n,
      zgl: G.bases[offByName('제갈량').loc].n, ls: [offByName('육손').f, G.bases[offByName('육손').loc].n], gy: offByName('관우').st, mp: uMaxMp({ type: 'spear', off: [] }) })''')
    print('    ', g)
    ok(g['scen'] == '221' and g['date'] == '221년 1월 상순' and g['me'] == '유비' and g['city'] == '성도' and g['titles'] == '황제,황제,왕,태수' and g['zgl'] == '성도' and g['ls'] == [2, '강릉'] and g['gy'] == 'dead', '221년 1월 상순 · 유비(성도) — 작위 %s · 제갈량은 성도, 육손은 강릉, 관우는 없다' % g['titles'])
    pg.evaluate('() => { talkHide(); UI.talk = false; HOME.open = false; showHome(); }'); pg.wait_for_timeout(300)

    # ================= 3. 날씨의 표와 창 =================
    print('3. 계절 · 날씨 · 바람(19) — 표와 창')
    q = pg.evaluate(WXQ); print('    ', q)
    B.shot(pg, '3_chip', 200)
    ok(q['shown'] and q['rect'][0] == 8 and q['rect'][3] >= 32 and q['inside'] and q['underHud'] and not q['overMini'], '지도 왼쪽 위에 날씨의 표(%s) — 화면 안 · 위쪽 띠 아래 · 작은 지도와 겹치지 않는다' % q['rect'])
    ok(q['txt'] == '%s %s %s' % (q['season'], q['word'], q['str']) and q['season'] == '겨울' and q['aria'] == '계절과 날씨: ' + q['want'] and (q['rot'] == 'rotate(deg)' if q['str'] == '바람 없음' else ('rotate(%ddeg)' % q['ang']) in q['rot']) and q['tint'] == 's3', '표: "%s" · 화살표는 바람이 부는 쪽(%d도) · 겨울의 빛' % (q['txt'], q['ang']))
    ok(g['mp'] == 10, '겨울이라 창병의 이동력이 10 이다(12 × 0.85)')
    tapsel(pg, '#wx'); pg.wait_for_timeout(450)
    dl = pg.evaluate('''() => { var b = document.querySelector('#modal .dlg-b'); return { h: document.querySelector('#modal h2').textContent, t: b.innerText.replace(/\\n+/g, ' / '), big: document.querySelectorAll('#modal .wx-big').length, wide: b.scrollWidth > b.clientWidth + 1 }; }''')
    print('    ', dl['t'][:330])
    B.shot(pg, '3_dialog', 200)
    ok(dl['h'] == '계절과 날씨' and '눈길에 행군이 느려집니다(이동력 ×0.85 — 보병 12 → 10 · 기병 16 → 14)' in dl['t'] and '열흘 뒤' in dl['t'] and ('바람을 등지고' in dl['t'] or '바람 없음 — 불이 바람을 타고 번지지 않습니다' in dl['t']) and dl['big'] == 2 and not dl['wide'], '표를 누르면 창: 지금의 효과(겨울의 이동력 · 바람과 화공) · 열흘 뒤의 날씨')
    dtap(pg, '#modal [data-a=close]'); pg.wait_for_timeout(300)
    pg.evaluate(FORCE, {'rain': True, 'dir': 0, 'str': 3}); pg.wait_for_timeout(500); r1 = pg.evaluate(WXQ)
    B.shot(pg, '3_rain_gale', 600)
    tapsel(pg, '#wx'); pg.wait_for_timeout(400); t1 = pg.evaluate('''() => document.querySelector('#modal .dlg-b').innerText.replace(/\\n+/g, ' / ')'''); dtap(pg, '#modal [data-a=close]'); pg.wait_for_timeout(250)
    pg.evaluate(FORCE, {'snow': True, 'dir': 5, 'str': 1}); pg.wait_for_timeout(500); r2 = pg.evaluate(WXQ); B.shot(pg, '3_snow', 600)
    pg.evaluate(FORCE, {'dir': 3, 'str': 3}); pg.wait_for_timeout(500); r3 = pg.evaluate(WXQ)
    tapsel(pg, '#wx'); pg.wait_for_timeout(400); t3 = pg.evaluate('''() => document.querySelector('#modal .dlg-b').innerText.replace(/\\n+/g, ' / ')'''); B.shot(pg, '3_dialog_gale', 200); dtap(pg, '#modal [data-a=close]'); pg.wait_for_timeout(250)
    print('    ', r1['txt'], r1['fx'], r1['anim'], r1['lean'], '|', r2['txt'], r2['fx'], r2['lean'], '|', r3['txt'], r3['fx'], r3['fxShown'])
    ok(r1['txt'] == '겨울 비 강풍' and r1['fx'] == 'rain' and r1['fxShown'] and r1['anim'] == 'wxfall' and r1['lean'] == '-24.0deg' and 'gale' in r1['cls'] and 'wet' in r1['cls'] and 'rotate(0deg)' in r1['rot'], '비 · 강풍(동쪽으로): 비가 바람 부는 쪽으로 기울어 내린다(%s) · 표의 화살표와 "강풍"이 붉다' % r1['lean'])
    ok('비 — 불이 빨리 꺼지고 번지지 않습니다. 화공 성공률 −20' in t1 and '강풍 — 불이 더디게 꺼집니다' in t1, '창(비 · 강풍): 불이 빨리 꺼지고 번지지 않는다 · 화공 −20')
    ok(r2['txt'] == '겨울 눈 미풍' and r2['fx'] == 'snow' and r2['fxShown'] and r2['lean'] == '6.0deg' and 'rotate(120deg)' in r2['rot'], '눈 · 미풍(남서쪽으로): 눈이 내린다(%s)' % r2['lean'])
    ok(r3['txt'] == '겨울 맑음 강풍' and r3['fx'] == '' and not r3['fxShown'] and '불이 꺼지지 않고 북서쪽 칸으로 번집니다(60% · 숲은 90%)' in t3 and '남동풍' in t3 and '성공률 +15' in t3, '맑음 · 강풍(북서쪽으로 = 남동풍): 비 · 눈의 그림은 없다 · 창에 "꺼지지 않고 북서쪽 칸으로 번집니다" · 등지면 +15')
    hid = pg.evaluate('''() => { $('ret').classList.add('on'); var a = getComputedStyle($('wx')).display; $('ret').classList.remove('on'); return [a, getComputedStyle($('wx')).display]; }''')
    ok(hid[0] == 'none' and hid[1] != 'none', '[돌아가기] 단추가 뜨는 동안에는 날씨의 표가 비킨다')

    # 화공 단추의 날씨 몫
    U = pg.evaluate('() => { ' + PREP + ''' var hb = home(), E = foe(), R = ring(); drop();
      var A = idleOfficers(hb).filter(function (x) { return !isLord(x); })[0], Bo = idleOfficers(E)[0]; A.int = 70; Bo.int = 70; A.sk = ""; Bo.sk = "";
      var a = mk(hb, 'spear', 6000, R.d[0], R.d[1], A), e = mk(E, 'spear', 6000, R.ns[0][0], R.ns[0][1], Bo); syncScene();
      window._acts = function () { return acts(a, e).filter(function (x) { return x[0] === '화공'; })[0]; };
      return { a: a, e: e, dir: hexDir(UMAP[a].c, UMAP[a].r, UMAP[e].c, UMAP[e].r), at: R.d }; }''')
    F1 = {}
    for nm, o in (('side', {'dir': 2, 'str': 3}), ('rainTail', {'rain': True, 'dir': 0, 'str': 3}), ('head', {'dir': 1, 'str': 2}), ('snow', {'snow': True, 'dir': 4, 'str': 1})):
        pg.evaluate(FORCE, o); F1[nm] = pg.evaluate('() => _acts()')
    print('    ', U, F1)
    ok(U['dir'] == 0 and F1['side'][2].startswith('55%') and '순풍' not in F1['side'][2] and '비' not in F1['side'][2], '화공 단추(지력이 같을 때): 옆바람이면 55%% 그대로 — "%s"' % F1['side'][2])
    ok(F1['rainTail'][2].startswith('50%') and '비 −20' in F1['rainTail'][2] and '순풍 +15' in F1['rainTail'][2] and F1['head'][2].startswith('45%') and '맞바람 −10' in F1['head'][2] and F1['snow'][2].startswith('35%') and '눈 −20' in F1['snow'][2], '날씨의 몫이 단추에 적힌다: "%s" / "%s" / "%s"' % (F1['rainTail'][2], F1['head'][2], F1['snow'][2]))
    pg.evaluate(UNFORCE); pg.evaluate('() => { ' + PREP + ' drop(); }')

    # ================= 4. 구름 전환 =================
    print('4. 구름 전환(51)')
    # 계절이 바뀌는 턴 ① 열흘 재생을 끈 채(요약만): 2월 하순에서 턴을 넘기면 봄
    pg.evaluate('''() => { clearSel(); if (MODAL) closeDialog(); G.month = 2; G.xun = 2; UI.pspeed = 0; refreshHud(); window._turn0 = G.turn; window._wseen = null; var _c = cloudWipe; cloudWipe = function (o, m, d) { if (o && o.big && !o.covered) window._wseen = { big: o.big, sub: o.sub, date: dateStr(), play: !!UI.play }; return _c(o, m, d); }; }''')
    tapsel(pg, '#btnEnd'); pg.wait_for_timeout(300)
    pg.wait_for_function('() => !!window._wseen', timeout=240000)
    pg.wait_for_function('''() => $('wipe').classList.contains('wp-cap')''', timeout=8000); pg.wait_for_timeout(260)
    s1 = pg.evaluate('''() => ({ seen: window._wseen, cls: $('wipe').className, cap: $('wipe').querySelector('.wp-t').innerText.replace(/\\n/g, ' / '), op: getComputedStyle($('wipe').querySelector('.wp-t')).opacity, fog: getComputedStyle($('wipe').querySelector('.fog')).opacity, banner: $('banner').classList.contains('on') })''')
    B.shot(pg, '4_season_spring', 0)
    wipe_done(pg); pg.wait_for_function('() => G.turn > window._turn0 && !UI.play && !UI.busy', timeout=240000); pg.wait_for_timeout(500)
    if pg.evaluate('!!MODAL'): pg.evaluate('() => closeDialog()')
    s2 = pg.evaluate('''() => ({ date: dateStr(), chip: $('wx').innerText.replace(/\\s+/g, ' ').trim(), tint: $('wxtint').className, mp: uMaxMp({ type: 'spear', off: [] }), log: G.log.filter(function (e) { return /이 왔다/.test(e.t); }).map(function (e) { return e.t; }).slice(-1)[0] || '' })''')
    print('    ', s1, s2)
    ok(s1['seen'] and s1['seen']['big'] == '봄' and s1['seen']['date'] == '221년 3월 상순' and not s1['seen']['play'] and s1['cap'] == '봄 / 221년 3월 — 눈이 녹아 행군이 풀립니다' and float(s1['op']) > 0.6 and float(s1['fog']) > 0.9, '열흘 재생을 꺼 두어도, 2월 하순에서 턴을 넘기면 구름이 덮이고 "%s"' % s1['cap'])
    ok(s2['date'] == '221년 3월 상순' and s2['chip'].startswith('봄 ') and s2['tint'] == 's0' and s2['mp'] == 12 and '봄이 왔다' in s2['log'], '걷히면 봄: 표 "%s" · 창병의 이동력 12 · 기록 "%s"' % (s2['chip'], s2['log']))
    # ② 열흘 재생을 켠 채: 5월 하순에서 턴을 넘기면 여름 — 새 턴의 알림 띠 대신 구름
    pg.evaluate('''() => { talkHide(); clearSel(); if (MODAL) closeDialog(); G.month = 5; G.xun = 2; UI.pspeed = 3; refreshHud(); window._turn0 = G.turn; window._wseen = null; }''')
    tapsel(pg, '#btnEnd'); pg.wait_for_timeout(300)
    pg.wait_for_function('() => !!window._wseen', timeout=240000)
    pg.wait_for_function('''() => $('wipe').classList.contains('wp-cap')''', timeout=8000); pg.wait_for_timeout(200)
    s3 = pg.evaluate('''() => ({ seen: window._wseen, cap: $('wipe').querySelector('.wp-t').innerText.replace(/\\n/g, ' / '), banner: $('banner').classList.contains('on'), msg: $('plMsg').textContent })''')
    B.shot(pg, '4_season_summer', 0)
    wipe_done(pg); pg.wait_for_function('() => G.turn > window._turn0 && !UI.play && !UI.busy', timeout=240000); pg.wait_for_timeout(500)
    if pg.evaluate('!!MODAL'): pg.evaluate('() => closeDialog()')
    s4 = pg.evaluate('''() => ({ date: dateStr(), chip: $('wx').innerText.replace(/\\s+/g, ' ').trim(), tint: $('wxtint').className, wipes: 0 })''')
    print('    ', s3, s4)
    ok(s3['seen'] and s3['seen']['big'] == '여름' and s3['seen']['play'] and s3['cap'] == '여름 / 221년 6월' and not s3['banner'] and '여름이 왔습니다' in s3['msg'] and s4['date'] == '221년 6월 상순' and s4['chip'].startswith('여름 ') and s4['tint'] == 's1', '열흘 재생 중에는 새 턴의 알림 띠 대신 구름: "%s" · 자막 "%s"' % (s3['cap'], s3['msg'][:40]))
    pg.evaluate('() => { talkHide(); UI.pspeed = 2; }')
    # 누르면 곧바로 걷힌다 · 끄면 곧바로 지나간다
    pg.evaluate('''() => { window._n = { mid: 0, done: 0 }; cloudWipe({ big: '시험', sub: '누르면 걷힌다' }, function () { _n.mid++; }, function () { _n.done++; }); }''')
    pg.wait_for_timeout(150); t0 = pg.evaluate('() => [!!WIPE, _n.mid, _n.done]')
    pg.touchscreen.tap(190, 400); pg.wait_for_timeout(200); t1 = pg.evaluate('''() => [!!WIPE, _n.mid, _n.done, $('wipe').className]''')
    t2 = pg.evaluate('''() => { WIPE_K.on = 0; var n = { mid: 0, done: 0 }; cloudWipe({ big: 'x' }, function () { n.mid++; }, function () { n.done++; }); var r = [!!WIPE, n.mid, n.done, $('wipe').className]; WIPE_K.on = 1; return r; }''')
    print('    ', t0, t1, t2)
    ok(t0 == [True, 0, 0] and t1 == [False, 1, 1, ''] and t2 == [False, 1, 1, ''], '구름을 누르면 곧바로 걷히고 하던 일이 이어진다(가운데 일 · 끝 일을 한 번씩) · 꺼 두면 구름 없이 곧바로 지나간다')
    # 세력 멸망 화면: 구름이 덮인 사이에 뜬다
    f1 = pg.evaluate('''() => { var f = G.factions.filter(function (x) { return x.alive && x.id !== G.player; })[2]; window._fc = 0; showFallen({ f: f.id, by: G.player, b: -1, free: 2, cap: 0, capBy: 0 }, function () { window._fc++; }, 0); return { hidden: $('fallen').hidden, wipe: !!WIPE, name: f.name }; }''')
    pg.wait_for_function('''() => !$('fallen').hidden''', timeout=6000); f2 = pg.evaluate('''() => ({ wipe: !!WIPE, cls: $('wipe').className, txt: $('fallen').textContent.slice(0, 40) })''')
    wipe_done(pg); pg.wait_for_timeout(300); B.shot(pg, '4_fallen', 100)
    f3 = pg.evaluate('''() => ({ hidden: $('fallen').hidden, on: $('fallen').classList.contains('on') })''')
    pg.evaluate('() => hideFallen(true)'); pg.wait_for_timeout(200)
    print('    ', f1, f2, f3)
    ok(f1['hidden'] and f1['wipe'] and f2['wipe'] and (f1['name'] + '군') in f2['txt'] and not f3['hidden'], '세력 멸망 화면은 구름이 덮인 사이에 뜨고, 걷히면 보인다(%s)' % f2['txt'][:16])
    # 이어 하기: 구름이 걷히며 판이 나타난다
    pg.evaluate('() => { saveGame(); clearSel(); showTitle(); }'); pg.wait_for_timeout(500)
    pg.locator('#tCont').tap()
    c0 = pg.evaluate('''() => ({ on: !!WIPE, cls: $('wipe').className, cap: $('wipe').querySelector('.wp-t').innerText.replace(/\\n/g, ' / ') })''')
    wipe_done(pg); c1 = pg.evaluate('''() => ({ title: $('title').classList.contains('off'), date: dateStr() })''')
    print('    ', c0, c1)
    ok(c0['on'] and 'shut' in c0['cls'].split() and c0['cap'] == '221년 / 6월 상순 · 유비군' and c1['title'], '이어 하기: 구름이 덮인 채 "%s" → 걷히며 판이 나타난다' % c0['cap'])
    clean(pg)

def small(pg):
    print('5. 작은 화면(360 × 640)')
    tapsel(pg, '#tNew'); pg.wait_for_timeout(400)
    a = pg.evaluate(ERA); B.shot(pg, '5_small_era', 200)
    ok(a['n'] == 9 and a['chipRows'] == 2 and not a['cut'] and not a['wide'] and a['legOut'] == 0 and a['map'][0] >= 290 and a['yPx'] >= 40, '시대 고르기 화면: 단추 9개 두 줄 · 이름이 넘치지 않는다 · 지도 폭 %dpx · 세력의 표가 카드 안에 든다' % a['map'][0])
    tapsel(pg, '#modal .scb[data-v="221"]'); pg.wait_for_timeout(300)
    p = pg.evaluate(CITY, '건업'); pg.wait_for_timeout(250); p = pg.evaluate(CITY, '건업'); pg.touchscreen.tap(p[0], p[1]); pg.wait_for_timeout(400)
    b = pg.evaluate(ERA); B.shot(pg, '5_small_era221', 200)
    ok(b['pv'].startswith('손권 · 도시 18') and b['red'] == 18 and not b['wide'] and not b['go'], '작은 화면에서도 지도의 도시(건업)를 눌러 고른다 — %s' % b['pv'][:24])
    pg.locator('#modal [data-a=go]').tap(); wipe_done(pg); dtap(pg, '#modal [data-a=close]'); pg.wait_for_timeout(400)
    pg.evaluate('() => { talkHide(); UI.talk = false; HOME.open = false; showHome(); }'); pg.wait_for_timeout(300)
    q = pg.evaluate(WXQ); B.shot(pg, '5_small_chip', 200)
    ok(q['shown'] and q['inside'] and not q['overMini'] and q['rect'][0] + q['rect'][2] < 360 - 106 - 8, '날씨의 표가 화면 안에 들고 작은 지도와 겹치지 않는다 %s' % q['rect'])
    tapsel(pg, '#wx'); pg.wait_for_timeout(400)
    d = pg.evaluate('''() => { var b = document.querySelector('#modal .dlg-b'), bigs = [].slice.call(document.querySelectorAll('#modal .wx-big')); return { wide: b.scrollWidth > b.clientWidth + 1, out: bigs.filter(function (e) { return e.getBoundingClientRect().right > innerWidth - 4; }).length, foot: document.querySelector('#modal [data-a=close]').getBoundingClientRect().bottom <= innerHeight }; }''')
    B.shot(pg, '5_small_dialog', 200)
    ok(not d['wide'] and d['out'] == 0 and d['foot'], '날씨의 창이 화면 폭 안에 든다 · [확인]이 화면 안에 있다')
    clean(pg)

B.run(steps, 393, 852, 2)
B.run(small, 360, 640, 2)
errs = [e for e in B.errors if 'ReadPixels' not in e and 'ERR_FILE' not in e and 'GPU stall' not in e]
print('오류 기록:', errs[:6])
ok(not errs, '오류 · 경고 기록이 없다(%d건)' % len(errs))
print('\nd49: %d fail' % len(fails))
for f in fails: print('  ✗', f)
sys.exit(1 if fails else 0)
