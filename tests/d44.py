# v0.27 — 화면 고침 묶음(1A)을 화면 조작으로 확인한다.          python3 tests/d44.py      찍은 그림은 tests/shots44/
#   요청(2026-11-26 ~ 12-02, CHANGELOG 의 v0.27 에 그대로 옮겨 적었다): 후계 예고 빼기 · 군단 배속 지도 · 도시의 무장 · 성 이름표 누르기 · 주군 부대 호칭 · 상태 표시 순서 · ZOC 길 표시 ·
#   가까이 보기 품질(① 멈췄을 때 기기 해상도 ② 그림 2배 ③ 이름표) · 미니맵 색 · 몰린 부대 알아보기 · 수송 안내 문구 · 이동/행군 칸 구분 · 적 출진 연출 순서 · 용어 통일 · 소리의 끝 ·
#   앱 설치 단추 · 불러오는 막대 · 탐색으로 찾은 사람 · 행동 선택지를 위로 · 이동 뒤 [대기] · 수송 병량 표시 · 특기 설명
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots44')
os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel

print('0. 만든 판')
html = open(os.path.join(B.ROOT, '..', 'dist', 'offline.html'), encoding='utf-8').read()
lds = [float(m.group(1)) for m in re.finditer(r'<script>LD\(\s*([0-9.]+)\);</script>', html)]
ok(len(lds) >= 8 and all(a <= b for a, b in zip(lds, lds[1:])) and lds[0] > 1 and lds[-1] < 94.5 and '__LD' not in html, '큰 스크립트 사이에 LD(받은 %%)가 %d번 끼어 있고 차례로 커진다: %s' % (len(lds), lds))
ok(html.index('id="ld"') < html.index('<script>LD(') and html.index('function LD(p)') < html.index('<script>LD('), '막대(#ld)와 LD 는 큰 스크립트보다 앞에 있다')

PLACE = '''function PL(u, c, r) { placeUnit(u, c, r); }'''
LABRECT = '''function LR(L) { var v = new THREE.Vector3(); L.sp.getWorldPosition(v); var s = w2s(v.x, v.y, v.z), w = L.sp.scale.x * CH / K3, h = L.sp.scale.y * CH / K3, x0 = s[0] - w * L.sp.center.x, y1 = s[1] + h * L.sp.center.y; return [x0, y1 - h, w, h]; }'''

def steps(pg):
    # ---------- 1. 첫 화면 ----------
    print('1. 첫 화면 — 불러오는 막대 · 앱 설치 단추')
    t = pg.evaluate('''() => ({ ld: getComputedStyle($('ld')).display, cls: $('ld').className, txt: $('ldT').textContent, inst: $('tInstall').hidden, itx: $('tInstall').textContent, ih: Math.round($('tInstall').getBoundingClientRect().height),
      sameRow: Math.abs($('tInstall').getBoundingClientRect().top + $('tInstall').getBoundingClientRect().height / 2 - ($('tLang').getBoundingClientRect().top + $('tLang').getBoundingClientRect().height / 2)) < 12, menuTop: document.querySelector('.t-menu').getBoundingClientRect().top / innerHeight })''')
    print('    ', t); B.shot(pg, 'a1_title', 200)
    ok(t['ld'] == 'none' and 'off' in t['cls'] and '100%' in t['txt'], '다 불러오면 막대는 걷힌다(%s — "%s")' % (t['cls'], t['txt']))
    ok(t['inst'] is False and t['itx'] == '이 폰에 앱으로 설치' and t['ih'] <= 34 and t['sameRow'] and t['menuTop'] >= 0.75, '첫 화면에 [이 폰에 앱으로 설치]가 보인다 — v0.56: 언어 단추와 한 줄(높이 %dpx), 단추들은 아래 %.0f%% 안' % (t['ih'], (1 - t['menuTop']) * 100))
    tapsel(pg, '#tInstall')
    d = pg.evaluate('''() => MODAL ? { h: document.querySelector('#modal .dlg-h h2').textContent, b: document.querySelector('#modal .dlg-b').textContent, url: (document.querySelector('#inU') || {}).value || '', a: (document.querySelector('#modal a.cmd') || {}).href || '', qr: !!document.querySelector('#modal .qrw svg') } : null''')
    ok(d and '이 폰에 앱으로 설치' in d['h'] and '앱 주소' in d['b'] and d['url'] == pg.evaluate('SHARE_URL') and d['a'] == d['url'] and d['qr'], '앱 주소가 아닌 곳(파일)에서 누르면 앱 주소를 알려 준다: %s' % (d and d['url']))
    B.shot(pg, 'a2_install', 100); pg.evaluate('closeDialog()')
    ios = pg.evaluate('''() => { var a = onAppUrl, b = isIOS; onAppUrl = function () { return true; }; isIOS = function () { return true; }; showInstallHelp(); var t1 = document.querySelector('#modal .dlg-b').textContent, n1 = document.querySelectorAll('#modal .ins-s li').length; closeDialog();
      isIOS = function () { return false; }; showInstallHelp(); var t2 = document.querySelector('#modal .dlg-b').textContent, n2 = document.querySelectorAll('#modal .ins-s li').length; closeDialog(); onAppUrl = a; isIOS = b; return [t1, n1, t2, n2]; }''')
    ok('사파리' in ios[0] and '홈 화면에 추가' in ios[0] and ios[1] == 3 and '메뉴' in ios[2] and '앱 설치' in ios[2] and ios[3] == 2, '앱 주소에서: 아이폰은 사파리의 [공유 → 홈 화면에 추가] 세 걸음, 그 밖의 브라우저는 메뉴의 [앱 설치] 두 걸음을 그림과 함께')
    B.start(pg, 0)

    # ---------- 2. 가까이 보기 품질 ----------
    print('2. 멈췄을 때 기기 해상도 · 그림 2배 · 이름표')
    S = pg.evaluate('(' + '''() => { %s
      var A = facBases(G.player)[0]; A.troops = 90000; A.food = 400000; A.gold = 90000; G.factions[G.player].ap = 500; for (var k in A.w) A.w[k] = 50000; A.w.ram = 5;
      var os_ = idleOfficers(A), lord = os_.filter(isLord)[0], rest = os_.filter(function (o) { return !isLord(o); }), ids = {}, c0 = A.c + 7, r0 = A.r + 6;
      function dep(type, o, n, x) { var r = cmdDeploy(A, { type: type, ids: [o.id], troops: n, food: x && x.food !== undefined ? x.food : 4000, gold: x ? x.gold || 0 : 0, cargo: x ? x.cargo : undefined }); if (!r.ok) throw new Error(r.msg); r.unit.born = -9; r.unit.done = false; return r.unit; }
      var L = dep('spear', lord, 7000), U2 = dep('sword', rest[0], 1200), U3 = dep('bow', rest[1], 3000), T = dep('trans', rest[2], 16296, { food: 30000, gold: 47200, cargo: { spear: 1008, halberd: 0, bow: 0, horse: 0, ram: 0 } }), FAR = dep('cav', rest[3], 5000);
      PL(L, c0, r0); PL(U2, c0 + 1, r0); PL(U3, c0, r0 + 1); PL(T, c0 - 1, r0); PL(FAR, c0 + 9, r0 + 2);
      var E = G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player && idleOfficers(b).length; })[0]; E.troops = 50000; G.factions[E.owner].ap = 500; for (var k2 in E.w) E.w[k2] = 50000;
      var er = cmdDeploy(E, { type: 'sword', ids: [idleOfficers(E)[0].id], troops: 2000, food: 2000 }); if (!er.ok) throw new Error(er.msg); var F = er.unit, nn = nbrs(c0, r0).filter(function (q) { return q[1] === r0 - 1; })[0]; PL(F, nn[0], nn[1]);      // 조조대의 바로 위 이웃 칸
      clearSel(); syncScene(); jumpTo(c0, r0, 1.0, 0, 1);
      window.T44 = { a: A.id, L: L.id, U2: U2.id, U3: U3.id, T: T.id, FAR: FAR.id, F: F.id, c0: c0, r0: r0, e: E.id };
      return T44; }''' % PLACE + ')()')
    print('    ', S); pg.wait_for_timeout(900)
    p0 = pg.evaluate('() => ({ dpr: devicePixelRatio, on: PXR.on, cur: PXR.cur, lo: PXR.lo, hi: PXR.hi, cw: cv.width, ch: cv.height, css: [cv.clientWidth, cv.clientHeight], LQ: LQ, pxr: R3.tmat.uniforms.pxr.value })')
    print('    ', p0)
    ok(p0['dpr'] == 3 and p0['on'] and p0['cur'] == 3 and p0['lo'] == 2 and p0['cw'] == p0['css'][0] * 3 and p0['ch'] == p0['css'][1] * 3 and p0['pxr'] == 3, '멈춰 있을 때: 3배 화면에서 지도를 3배로 그린다(%d×%d — 0.26 까지는 2배 %d×%d 를 늘려 보였다)' % (p0['cw'], p0['ch'], p0['css'][0] * 2, p0['css'][1] * 2))
    mv = pg.evaluate('''() => new Promise(function (res) { var out = []; anim(500, function (t) { cam.x += 0.02; UI.render = true; if (t > 0.5 && !out.length) out.push([PXR.on, PXR.cur, cv.width]); }, function () { setTimeout(function () { out.push([PXR.on, PXR.cur, cv.width]); res(out); }, 700); }); })''')
    ok(mv[0] == [False, 2, p0['css'][0] * 2] and mv[1] == [True, 3, p0['css'][0] * 3], '움직이는 동안에는 2배로, 멈추고 0.25초 뒤에 다시 3배로: %s' % mv)
    sh = pg.evaluate('''() => { UI.sharp = false; resize(); var a = [PXR.hi, PXR.cur, LQ]; UI.sharp = true; resize(); return [a, [PXR.hi, LQ]]; }'''); pg.wait_for_timeout(600)
    ok(sh[0] == [2, 2, 1] and sh[1] == [3, 1.5] and pg.evaluate('PXR.cur') == 3, "'멈췄을 때 선명하게'를 끄면 전처럼 2배까지만(이름표 그림도 1배): %s" % sh)
    sp = pg.evaluate('''() => { var c = siteCanvas('market', 1), o = R3.units[T44.L]; return { cav: [SPRITES.u_cav.w, SPRITES.u_cav.h], city: SPRITES.city_L.w, fac: SPRITES.market.w, site: c ? [c.width, c.height] : null, tex: TEX.u_cav.image.naturalWidth, lab: [o.lab.cv.width, o.lab.w], ratio: o.lab.cv.width / o.lab.w }; }''')
    ok(sp['cav'][0] == 420 and sp['city'] == 720 and sp['fac'] == 480 and sp['site'] == [480, sp['site'][1]] and sp['tex'] == 420, '성 · 시설 · 부대 그림이 2배(기병 %d · 대도시 %d · 시장 %d — 공사장 그림도 %s)' % (sp['cav'][0], sp['city'], sp['fac'], sp['site']))
    ok(abs(sp['ratio'] - 1.5) < 0.02, '이름표 그림은 치수 그대로 1.5배 촘촘하게(%d ÷ %d) — 3배 화면에서 한 점이 한 점' % (sp['lab'][0], sp['lab'][1]))

    # ---------- 3. 몰린 부대 ----------
    print('3. 몰린 부대 알아보기')
    f = pg.evaluate('''() => [fmtK(76296), fmtK(8540), fmtK(900), fmtK(20000), fmtK(123456), fmtK(76296, true), fmtK(8540, true), fmtK(9600, true), fmtK(940, true)]''')
    ok(f == ['7.6만', '8.5천', '900', '2만', '12.3만', '8만', '9천', '1만', '940'], '줄인 병력: %s' % f)
    cap = pg.evaluate('''() => { var seen = {}, d0 = drawLabel; drawLabel = function (L) { seen[L._id] = { shape: arguments[8], lines: arguments[1].map(function (x) { return x.t; }), face: !!arguments[6] }; return d0.apply(this, arguments); };
      function all(z) { cam.z = z; clampCam(); R3.nameZoom = cam.z >= 1.15; R3.faceZoom = cam.z >= 0.6; for (var id in R3.units) { R3.units[id].lab._id = 'u' + id; R3.units[id].sig = ''; } R3.bases.forEach(function (o, i) { if (o) { o.lab._id = 'b' + i; o.sig = ''; } }); seen = {}; syncScene(); return seen; }
      var out = { far: all(0.5), mid: all(1.0), near: all(1.3) }; seen = {}; selectUnit(UMAP[T44.L], true); syncScene(); out.sel = seen; clearSel(); drawLabel = d0; cam.z = 1.0; clampCam(); syncScene(); return out; }''')
    L, T, F, A = 'u%d' % S['L'], 'u%d' % S['T'], 'u%d' % S['F'], 'b%d' % S['a']
    print('     멀리', cap['far'][L], '| 중간', cap['mid'][L], '| 가까이', cap['near'][L], '| 고름', cap['sel'].get(L))
    ok(cap['far'][L]['lines'] == ['7천'] and not cap['far'][L]['face'] and cap['mid'][L]['lines'] == ['7천'] and cap['mid'][L]['face'] and len(cap['near'][L]['lines']) == 2 and cap['near'][L]['lines'][1] == '7천' and cap['sel'][L]['lines'][-1] == '7,000',
       '이름표의 단계: 멀리(0.5) 병력만 → 중간(1.0) 얼굴 + 줄인 병력 → 가까이(1.3) 이름까지 → 고른 부대만 끝자리까지(%s)' % cap['sel'][L]['lines'])
    ok(cap['far'][T]['lines'] == ['2만'] and cap['mid'][T]['lines'] == ['1.6만'] and cap['near'][T]['lines'][-1] == '금 4.7만 · 병량 3만', '수송대: 멀리 %s · 중간 %s · 가까이에서는 싣고 가는 것까지 "%s"' % (cap['far'][T]['lines'], cap['mid'][T]['lines'], cap['near'][T]['lines'][-1]))
    ok(cap['mid'][L]['shape'] == 'own' and cap['mid'][F]['shape'] == 'foe' and cap['mid'][A]['shape'] is None, '내 부대는 둥근 판(own) · 남의 부대는 모난 판(foe) · 거점은 전처럼')
    dm = pg.evaluate('''() => { function st() { var o = {}; ['L', 'U2', 'U3', 'T', 'FAR', 'F'].forEach(function (k) { var u = R3.units[T44[k]]; o[k] = [u.lab.sp.material.opacity, u.lab.sp.renderOrder]; }); return o; }
      var a = st(); selectUnit(UMAP[T44.L], true); syncScene(); var b = st(), atk = (UI.atk || []).map(function (t) { return t.u ? t.u.id : -1; }); clearSel(); syncScene(); return { none: a, sel: b, atk: atk }; }''')
    print('    ', dm)
    ok(all(v == [1, 6] for v in dm['none'].values()) and dm['sel']['L'] == [1, 6.6] and dm['sel']['U2'][0] == 0.6 and dm['sel']['U3'][0] == 0.6 and dm['sel']['T'][0] == 0.6 and dm['sel']['FAR'][0] == 1 and S['F'] in dm['atk'] and dm['sel']['F'] == [1, 6.4],
       '부대를 고르면 그 둘레(3칸)의 다른 이름표가 흐려지고(0.6) 고른 부대가 맨 위에 — 칠 수 있는 적은 또렷하게, 멀리 있는 부대는 그대로')
    st = pg.evaluate('''() => { var u = UMAP[T44.U2]; setStatus(u, 'confuse', 2); G.fires[K(u.c, u.r)] = 3; var a = statusSegs(u, true).map(function (g) { return g.t; }), b = statusSegs(u).map(function (g) { return g.t; }); return [a, b]; }''')
    ok(st[0] == ['혼', '불'] and st[1][0].startswith('혼란 ') and st[1][1] == '불길', '상태 딱지: 멀리서는 한 글자 %s, 가까이 · 고르면 %s' % (st[0], st[1]))
    cr = pg.evaluate('(' + '''() => { %s var b = G.bases[T44.a], o = R3.bases[b.id], u = UMAP[T44.FAR], odd = b.r & 1, was = [u.c, u.r];
      syncScene(); var a = [baseCrowd(b), o.labK, o.lab.h]; PL(u, b.c + odd - 1, b.r - 1); syncScene(); var c = [baseCrowd(b), o.labK, o.lab.h]; selectBase(b, true); syncScene(); var d = [o.labK, o.lab.h]; clearSel(); PL(u, was[0], was[1]); syncScene(); return [a, c, d, [baseCrowd(b), o.labK]]; }''' % PLACE + ')()')
    print('    ', cr)
    ok(cr[0][0] == 0 and cr[0][1] == 1 and cr[1][0] == 1 and cr[1][1] == 0.84 and cr[1][2] < cr[0][2] and cr[2][0] == 1 and cr[2][1] == cr[0][2] and cr[3] == [0, 1], '성의 이름표: 이름표 자리에 부대가 서면 이름만 · 작게(높이 %d → %d, 0.84배), 그 성을 고르면 다시 다 보인다' % (cr[0][2], cr[1][2]))

    # ---------- 4. 고르기 ----------
    print('4. 이름표를 눌러도 · 겹친 곳은 차례로 · 길게 누르면 목록')
    pk = pg.evaluate('(' + '''() => { %s var b = G.bases[T44.a]; jumpTo(b.c, b.r, 1.0, 0, 1); applyCam(); R3.scene.updateMatrixWorld(true); R3.cam.updateMatrixWorld(true); syncScene();
      var r = LR(R3.bases[b.id].lab), x = r[0] + r[2] / 2, y = r[1] + r[3] / 2, g = pickGround(x, y), gh = g ? worldToHex(g[0], g[1]) : null; PICK.x = -99; var h = pickAt(x, y);
      return { rect: r.map(Math.round), ground: gh, pick: h, base: [b.c, b.r] }; }''' % LABRECT + ')()')
    print('    ', pk)
    ok(pk['pick'] == pk['base'] and pk['ground'] != pk['base'], '성의 이름표 한가운데(그 밑의 땅은 %s 칸)를 눌러도 그 성 %s 이 집힌다 — 0.26 까지는 그 땅이 집혔다' % (pk['ground'], pk['base']))
    cy = pg.evaluate('(' + '''() => { %s jumpTo(T44.c0, T44.r0, 1.3, 0, 1); applyCam(); R3.cam.updateMatrixWorld(true); R3.nameZoom = true; R3.faceZoom = true; for (var id in R3.units) R3.units[id].sig = ''; syncScene(); tick(performance.now()); R3.scene.updateMatrixWorld(true);
      var uL = UMAP[T44.L], u3 = UMAP[T44.U3], r = LR(R3.units[T44.L].lab), p = hexPos(u3.c, u3.r), s = w2s(p[0], p[1], p[2]), ppu = pxPerUnit(s[2]);
      var x = Math.min(r[0] + r[2] - 6, Math.max(r[0] + 6, s[0])), y = r[1] + r[3] - 6;      // 조조대 이름표의 아랫단 — 바로 아래 칸에 선 부대의 그림(머리 위)과 겹치는 자리
      PICK.x = -99; var a = pickAt(x, y), b = pickAt(x, y), c = pickAt(x, y); PICK.x = -99; var d = pickAt(x + 60, y - 200) ;
      return { a: a, b: b, c: c, L: [uL.c, uL.r], U3: [u3.c, u3.r], at: [Math.round(x), Math.round(y)] }; }''' % LABRECT + ')()')
    print('    ', cy)
    ok(cy['a'] == cy['L'] and cy['b'] != cy['a'] and cy['c'] != cy['b'], '이름표를 누르면 그 부대, 같은 자리를 다시 누르면 거기 겹친 다음 것으로 넘어간다: %s → %s → %s' % (cy['a'], cy['b'], cy['c']))
    x, y = B.hexpos(pg, S['c0'], S['r0'])
    pg.evaluate('''([x, y]) => { clearSel(); var c = $('map'); c.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerId: 7, pointerType: 'touch', clientX: x, clientY: y, isPrimary: true })); }''', [x, y])
    pg.wait_for_timeout(350); e1 = pg.evaluate('!!MODAL'); pg.wait_for_timeout(500)
    for _i in range(12):      # v0.37: 0.55초가 지나면 뜬다 — 기계가 바쁠 때는 조금 늦는다(딱 0.85초에만 보던 것을 3초까지 기다린다)
        if pg.evaluate('!!MODAL'): break
        pg.wait_for_timeout(250)
    hd = pg.evaluate('''() => MODAL ? { h: document.querySelector('#modal .dlg-h h2').textContent, n: document.querySelectorAll('#modal .row').length, names: [].map.call(document.querySelectorAll('#modal .row .nm'), function (e) { return e.textContent.split(' ')[0]; }) } : null''')
    B.shot(pg, 'c1_hold', 100)
    ok(not e1 and hd and '이 둘레' in hd['h'] and hd['n'] >= 4, '길게 누르면(0.55초) 그 둘레 2칸의 부대 · 거점 목록: %s' % (hd and hd['names']))
    pg.evaluate('''([x, y]) => { $('map').dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 7, pointerType: 'touch', clientX: x, clientY: y, isPrimary: true })); }''', [x, y]); pg.wait_for_timeout(200)
    tapsel(pg, '#modal .row[data-a=u]', 1); pg.wait_for_timeout(500)
    ok(pg.evaluate('!MODAL && UI.sel && UI.sel.kind === "unit"'), '목록에서 고르면 그 부대로 간다')
    pg.evaluate('''() => { clearSel(); var u = UMAP[T44.U2]; u.status = null; delete G.fires[K(u.c, u.r)]; syncScene(); }''')

    # ---------- 5. 행군 길 ----------
    print('5. 행군 길 — 이동 가능 칸과 다른 빛 · 이번 턴에 가는 데까지 실선 · 막힌 칸')
    mp = pg.evaluate('''() => { var u = UMAP[T44.FAR], bs = G.bases.filter(function (b) { return hdist(b.c, b.r, u.c, u.r) > 14; }).sort(function (a, b) { return hdist(a.c, a.r, u.c, u.r) - hdist(b.c, b.r, u.c, u.r); }), t = bs[0];
      u.dest = K(t.c, t.r); selectUnit(u, true); syncScene(); var M = UI.mpath, d = R3.ovData; function px(k) { return [d[k * 4], d[k * 4 + 1], d[k * 4 + 2], d[k * 4 + 3]]; }
      var stop = null; for (var ks in UI.rc.stop) if (M.path.indexOf(+ks) < 0 && BAT[+ks] === undefined) { stop = +ks; break; }
      return { n: M.path.length, now: M.now, blk: M.blk, first: px(M.path[0]), last: px(M.path[M.now]), next: px(M.path[M.now + 1]), reach: px(stop), fs: TERRAIN_FS.indexOf('a255 - 100.0') > 0 && TERRAIN_FS.indexOf('a255 - 104.0') > 0, inReach: !!UI.rc.stop[M.path[M.now]], out: !UI.rc.stop[M.path[M.now + 1]] }; }''')
    print('    ', mp); pg.wait_for_timeout(500); B.shot(pg, 'd1_march', 100)
    ok(mp['now'] >= 0 and mp['first'] == [112, 74, 138, 104] and mp['last'] == [112, 74, 138, 104] and mp['next'] == [112, 74, 138, 100] and mp['reach'] == [47, 79, 111, 122] and mp['fs'] and mp['inReach'] and mp['out'],
       '행군 길은 보랏빛(이동 가능 칸은 파랑 그대로) — 이번 턴에 닿는 %d번째 칸까지 실선(104), 그 뒤는 점선(100)' % (mp['now'] + 1))
    bk = pg.evaluate('(' + '''() => { %s var u = UMAP[T44.FAR], M = UI.mpath, k = M.path[M.now + 2], c = k %% W, r = (k - c) / W, f = UMAP[T44.F], was = [f.c, f.r]; PL(f, c, r); syncScene();
      M.now = -1; M.blk = -1; marchSpan(u, M); refreshSheet(); syncScene(); var d = R3.ovData, o = { blk: M.blk, at: M.now + 0, t: M.blkT, px: [d[k * 4], d[k * 4 + 1], d[k * 4 + 2]], mark: PMARK.el ? PMARK.el.textContent : null, note: (document.querySelector('#sheet .note.fdw') || {}).textContent || '' };
      PL(f, was[0], was[1]); u.dest = -1; clearSel(); syncScene(); o.gone = !PMARK.el; return o; }''' % PLACE + ')()')
    print('    ', bk)
    ok(bk['blk'] >= 0 and bk['px'] == [181, 51, 42] and bk['mark'] == '적에게 막힘' and '적에게 막힘' in bk['note'] and '멈춥니다' in bk['note'] and bk['gone'], '길 위에 다른 세력의 부대가 서 있으면 그 칸이 붉고 "적에게 막힘" 딱지와 아래 창의 한 줄이 뜬다 · 명령을 거두면 딱지도 걷힌다')

    # ---------- 6. 연출 순서 ----------
    print('6. 연출 순서 — 떠날 때 풀린 상태 · 불길 딱지 · 적의 출진')
    mvst = pg.evaluate('''() => new Promise(function (res) { var u = UMAP[T44.U2], o = R3.units[u.id]; G.fires[K(u.c, u.r)] = 3; syncScene(); stApply(o, [{ t: '혼란 10일', bg: ST_COL.confuse }, { t: '불길', bg: ST_COL.fire }], 'confuse');      // 화면에는 아직 혼란 · 불길(규칙 쪽에서는 혼란이 이미 풀렸다)
      var before = [o.stOn, o.stK, o.sw.visible], ns = nbrs(u.c, u.r), to = null; for (var i = 0; i < ns.length; i++) { var k = K(ns[i][0], ns[i][1]); if (!UAT[k] && BAT[k] === undefined && MC[clsIdx(u)][k] < 99 && !G.fires[k]) { to = ns[i]; break; } }
      var n0 = UI.floats.length; animMove(unitVis(u), [u.c, u.r], [K(to[0], to[1])], function () { res({ before: before, during: during, flt: flt }); });
      var during = [o.stOn, o.stK, o.sw.visible, o.st.sp.visible, o.sp.material.rotation], flt = UI.floats.slice(n0).map(function (f) { return f.el.textContent; }); })''')
    print('    ', mvst)
    ok(mvst['before'] == [True, 'confuse', True] and mvst['during'] == [False, '', False, False, 0] and mvst['flt'] == ['혼란 풀림'], '떠나는 순간 혼란 · 불길 딱지와 소용돌이를 먼저 걷고("혼란 풀림") 움직인다 — 0.26 까지는 단 채로 움직였다')
    pg.evaluate('''() => { var u = UMAP[T44.U2]; delete G.fires[K(u.c, u.r)]; R3.units[u.id].sig = ''; syncScene(); }''')
    dh = pg.evaluate('''() => { var E = G.bases[T44.e], er = cmdDeploy(E, { type: 'spear', ids: [idleOfficers(E)[0].id], troops: 1500, food: 1500 }); if (!er.ok) return er.msg; var u = er.unit, keep = UI.play;
      UI.play = { fake: 1 }; R3.dhold = {}; R3.dhold[u.id] = [u.c, u.r]; syncScene(); var o = R3.units[u.id], a = [!!o, o && o.wait, o && o.g.visible, o && o.held]; UI.play = keep; clearAnimFlags(); syncScene(); return { a: a, b: [o.wait, o.g.visible, R3.dhold], src: pump.toString().indexOf('R3.dhold[show[i].id]') > 0 }; }''')
    print('    ', dh)
    ok(isinstance(dh, dict) and dh['a'] == [True, True, False, True] and dh['b'] == [False, True, None] and dh['src'], '출진 장면을 기다리는 새 부대는 장면이 나올 때까지 숨겨 둔다(먼저 서 있지 않는다) · 재생이 끝나면 풀린다')

    # ---------- 7. 거점 창 ----------
    print('7. 거점 창 — 무장 얼굴 · 찾은 인재 · 군단 지도')
    bs = pg.evaluate('''() => { var A = G.bases[T44.a]; selectBase(A); var s = $('sheet').getBoundingClientRect(), bar = $('bar').getBoundingClientRect(), c = document.querySelector('#sheet .cmds').getBoundingClientRect(), o = document.querySelector('#sheet .sh-head .ofs'), hd = document.querySelector('#sheet .sh-head').getBoundingClientRect();
      var n = G.officers.filter(function (x) { return x.f === G.player && x.st === 'active' && x.loc === A.id && x.unit === null; }).length;
      return { n: n, faces: o ? o.querySelectorAll('.por').length : -1, more: o ? (o.querySelector('small') || {}).textContent || '' : '', inHead: !!o, cmdsBottom: Math.round(c.bottom), barTop: Math.round(bar.top), headH: Math.round(hd.height), oid: o ? o.querySelector('.por').getAttribute('data-oid') : null }; }''')
    print('    ', bs); B.shot(pg, 'e1_base', 200)
    ok(bs['inHead'] and bs['faces'] == min(7, bs['n']) and (bs['more'] == '+%d' % (bs['n'] - 7) if bs['n'] > 7 else True) and bs['cmdsBottom'] <= bs['barTop'] and bs['oid'] is not None, '도시를 고르면 창 머리에 그 도시의 무장 얼굴 %d개%s — 명령 단추는 밀려 내려가지 않는다(단추 끝 %d ≤ 아래 줄 %d)' % (bs['faces'], bs['more'] and ' ' + bs['more'], bs['cmdsBottom'], bs['barTop']))
    tapsel(pg, '#sheet .ofs .por', 1); pg.wait_for_timeout(300)
    ok(pg.evaluate('ocardOn()'), '얼굴을 누르면 그 무장의 카드'); pg.evaluate('ocardClose()')
    tapsel(pg, '#sheet .ofs .go'); pg.wait_for_timeout(300)
    ok(pg.evaluate('''document.querySelector('#sheet .tabs .on').textContent''') == '인재', '줄을 누르면 인재 탭(이 거점의 무장)')
    fd = pg.evaluate('''() => { var A = G.bases[T44.a], f = G.officers.filter(function (o) { return o.f >= 0 && o.f !== G.player && o.st === 'active' && o.unit === null && !isLord(o); })[0]; f.f = -1; f.st = 'free'; f.loc = A.id; UI.found = { b: A.id, o: f.id }; selectBase(A);
      var e = document.querySelector('#sheet .fnd'), b = document.querySelector('#sheet .sh-body'); return { n: f.n, tx: e ? e.textContent : '', first: b.firstElementChild === e, src: flowSearch.toString().indexOf('UI.found = { b: b.id, o: r.found }') > 0 }; }''')
    print('    ', fd); B.shot(pg, 'e2_found', 200)
    ok(fd['n'] in fd['tx'] and '찾은 인재' in fd['tx'] and '등용' in fd['tx'] and fd['first'] and fd['src'], '탐색으로 찾은 사람(%s)이 아래 창 맨 위에 뜬다' % fd['n'])
    tapsel(pg, '#sheet .fnd [data-a=fndrec] .mid'); pg.wait_for_timeout(400)
    ok(pg.evaluate('''MODAL ? document.querySelector('#modal .dlg-h h2').textContent : ""''').startswith(fd['n'] + ' 등용 — 누구를 보낼까요'), '누르면 목록을 거치지 않고 보낼 사람부터 고른다')
    pg.evaluate('closeDialog()'); tapsel(pg, '#sheet .fnd [data-a=fndx]'); pg.wait_for_timeout(200)
    ok(pg.evaluate('''!document.querySelector('#sheet .fnd') && UI.found === null'''), '×를 누르면 걷힌다')
    cm = pg.evaluate('''() => { var me = G.player, A = G.bases[T44.a], nb = G.bases.filter(function (b) { return b.owner !== me && b.kind === 'city' && b.id !== T44.e; }).sort(function (x, y) { return hdist(x.c, x.r, A.c, A.r) - hdist(y.c, y.r, A.c, A.r); }).slice(0, 3);
      nb.forEach(function (b) { b.owner = me; b.corps = 0; }); var os_ = idleOfficers(A).filter(function (o) { return !isLord(o); }); os_[0].loc = nb[0].id; os_[1].loc = nb[1].id;
      var r = corpsCreate([nb[0].id, nb[1].id]); if (!r.ok) return r.msg; syncScene(); selectBase(A, true, 'corps');
      var sv = document.querySelector('#sheet svg.smap'), lg = document.querySelector('#sheet .smap-l'), cp = r.corps;
      var o = { rect: sv.querySelectorAll('rect').length, ring: sv.querySelectorAll('circle[fill=none]').length, names: [].map.call(sv.querySelectorAll('text.sm-n'), function (t) { return t.textContent; }), lg: lg.textContent, col: corpsCol(cp), fcol: G.factions[me].color, hue: [Math.round(hueOf(corpsCol(cp))), Math.round(hueOf(G.factions[me].color))], img: (sv.querySelector('image').getAttribute('href') || '').slice(0, 11), own: facBases(me).length, cid: cp.id };
      showCorps(cp.id); o.dlg = !!document.querySelector('#modal svg.smap'); closeDialog(); showCorpsNew(); o.neu = !!document.querySelector('#modal svg.smap'); closeDialog(); return o; }''')
    print('    ', cm); pg.evaluate('''() => { var e = document.querySelector('#sheet .smap'); if (e) e.scrollIntoView({ block: 'center' }); }'''); B.shot(pg, 'e3_corps', 300)
    hd_ = abs(cm['hue'][0] - cm['hue'][1]); hd_ = min(hd_, 360 - hd_)
    ok(isinstance(cm, dict) and cm['rect'] == cm['own'] == 4 and cm['ring'] == 1 and '직할 2' in cm['lg'] and '제1군단 2' in cm['lg'] and cm['img'] == 'data:image/' and hd_ > 34 and cm['dlg'] and cm['neu'],
       '군단 탭 · 군단 창 · 새 군단 창에 약식 지도: 내 거점 %d곳(%s) — 직할은 세력의 색, 군단은 다른 빛(색상 차 %d°), 지금 보는 거점에 붉은 고리' % (cm['own'], ' · '.join(cm['names']), hd_))

    # ---------- 8. 부대 창 ----------
    print('8. 부대 창 — 행동 선택지를 위로 · 이동 뒤 [대기] · 수송대가 싣고 가는 것')
    us = pg.evaluate('(' + '''() => { %s var u = UMAP[T44.L], f = UMAP[T44.F], nn = nbrs(T44.c0, T44.r0).filter(function (q) { return q[1] === T44.r0 - 1; })[0]; PL(u, T44.c0, T44.r0); PL(f, nn[0], nn[1]); u.done = false; u.ox = -1; syncScene(); selectUnit(u);
      var w0 = !!document.querySelector('#sheet [data-a=wait]'); onTap(f.c, f.r); var el = document.querySelector('#sheet .sh-body'), kids = [].map.call(el.children, function (e) { return e.className; });
      var o = { wait0: w0, tgt: !!UI.target, kids: kids.slice(0, 4), acts: [].map.call(document.querySelectorAll('#sheet .acts.tga .act b'), function (b) { return b.textContent; }).slice(0, 3), stat: document.querySelector('#sheet .stats.ust').textContent };
      UI.target = null; var ns = nbrs(u.c, u.r), to = null; UI.rc = unitReach(u); for (var i = 0; i < ns.length; i++) if (UI.rc.stop[K(ns[i][0], ns[i][1])]) { to = ns[i]; break; }
      var r = unitMove(u, to[0], to[1], UI.rc); R3.units[u.id].sig = ''; syncScene(); selectUnit(u, true); o.moved = r.ok && u.ox >= 0; o.wait1 = !!document.querySelector('#sheet [data-a=wait]'); o.undo = !document.querySelector('#sheet [data-a=undo]').classList.contains('off'); o.pend = pendingUnits().indexOf(u) >= 0;
      unitUndoMove(u); syncScene(); clearSel(); return o; }''' % PLACE + ')()')
    print('    ', us)
    ok(us['wait0'] and us['tgt'] and us['kids'][0] == 'tgt' and 'tga' in us['kids'][1] and us['kids'].index('stats ust') >= 2 and len(us['acts']) >= 1, '적을 고르면 대상과 행동 단추가 창의 맨 위(%s) — 병력 · 기력 줄보다 앞' % us['acts'])
    ok(us['moved'] and not us['wait1'] and us['undo'] and not us['pend'] and '병량' in us['stat'] and '일치' in us['stat'], '움직인 뒤에는 [대기]가 없다([이동 취소]는 켜진다 · 다음 부대 차례에서도 빠진다) — 움직이기 전에는 있다')
    tr = pg.evaluate('''() => { var t = UMAP[T44.T]; t.dest = -1; selectUnit(t, true); var c = document.querySelector('#sheet .cgo2'), big = c.querySelector('.cg-m').textContent.replace(/\\s+/g, ''), w0 = !!document.querySelector('#sheet .note.fdw');
      var far = G.bases.filter(function (b) { return b.owner === G.player; }).sort(function (a, b) { return hdist(b.c, b.r, t.c, t.r) - hdist(a.c, a.r, t.c, t.r); })[0], p = marchPath(t, K(far.c, far.r)); t.dest = K(far.c, far.r); var need = marchTurns(t, p), keep = t.food; t.food = Math.ceil(t.troops / 20) * Math.max(1, need - 2);
      selectUnit(t, true); var w1 = (document.querySelector('#sheet .note.fdw') || {}).textContent || ''; t.food = keep; selectUnit(t, true); var w2 = !!document.querySelector('#sheet .note.fdw b.bad') && /병량 부족/.test(document.querySelector('#sheet').textContent); t.dest = -1; clearSel();
      return { big: big, stat: document.querySelector('#sheet .stats.ust') ? 1 : 0, w0: w0, w1: w1, w2: w2, need: need, wp: [].map.call(c.querySelectorAll('.wp.cgo span'), function (s) { return s.textContent; }) }; }''')
    print('    ', tr)
    ok('금47,200' in tr['big'] and '병량30,000' in tr['big'] and '일치' in tr['big'] and tr['wp'] == ['창 1,008'] and not tr['w0'], '수송대 창: 싣고 가는 금 · 병량을 큰 숫자로(%s) — 병량은 며칠치인지만, 무기는 그 아래 줄' % tr['big'])
    ok(tr['w1'] == '도착지까지 병량 부족' and not tr['w2'], '가는 길(%d턴)에 병량이 모자랄 때만 "도착지까지 병량 부족" 한 줄 — 넉넉하면 아무 말이 없다' % tr['need'])

    # ---------- 9. 말 · 소리 · 그 밖 ----------
    print('9. 말 맞추기 · 주군 부대의 호칭 · 소리의 끝 · 미니맵 · 화면 진단')
    wd = pg.evaluate('''() => { var d = document.createElement('div'); d.innerHTML = HELP_HTML; var t = d.textContent, src = unitSheet.toString() + baseSheet.toString() + flowDeploy.toString() + flowTransport.toString() + todoList.toString() + flowSupply.toString() + unitRow.toString();
      return { help: [t.indexOf('군량') >= 0, t.indexOf('일분') >= 0, t.indexOf('병량') >= 0, t.indexOf('일치') >= 0], src: [src.indexOf('군량') >= 0, /\\+ '분(?!기)/.test(src), src.indexOf('열흘분') >= 0], skill: [SKILL_TAG['연격'], SKILL_TAG['전광'], SKILLS['연격']], dun: SKILL_TAG['절량'], heir: typeof heirLine }; }''')
    print('    ', wd)
    ok(wd['help'][:3] == [False, False, True] and wd['src'] == [False, False, False] and '병량' in wd['dun'], '말 맞추기: 창과 도움말에 "군량" · "며칠분"이 없다 — "병량" · "며칠치"로(절량: %s)' % wd['dun'])
    ok(wd['skill'][0] == '50%로 한 번 더 공격' and wd['skill'][1] == '50%로 반격을 안 받음' and '0.8배' in wd['skill'][2] and wd['heir'] == 'undefined', '특기 풀이: 연격 "%s" · 전광 "%s"' % (wd['skill'][0], wd['skill'][1]))
    us2 = pg.evaluate('''() => { var L = UMAP[T44.L], U = UMAP[T44.U2], t0 = G.turn, a = []; for (var i = 0; i < 4; i++) { G.turn = t0 + i; a.push(uSay(L)); } G.turn = t0; var td = todoList().filter(function (x) { return x.go && x.go[0] === 'unit' && x.go[1] === L.id; })[0];
      return { lord: a, other: uSay(U), name: uName(L), todo: td ? [td.t, td.say] : null, josa: josa(uSay(L), '이가') }; }''')
    print('    ', us2)
    ok(sorted(us2['lord']) == sorted(['주군의 군대', '주군께서 이끄시는 본대', '본대', '주군의 본진']) and us2['other'].endswith('대') and us2['other'] != us2['name'] and us2['todo'] and us2['todo'][0].startswith(us2['name']) and us2['name'] not in us2['todo'][1],
       '군사의 말에서 주군이 이끄는 부대는 돌려 부른다(턴마다 %s) — 제목과 이름표는 "%s" 그대로, 다른 부대는 그대로' % (' / '.join(us2['lord']), us2['name']))
    sn = pg.evaluate('''() => ({ fade: [SND_FADE.shout, SND_FADE.cavalry, SND_FADE.stomp], cue: CUES.shout.s.map(function (x) { return [x[0], x[1], x[3] || 0]; }), mv: /Math\\.max\\(0\\.9, ms \\/ 1000\\)/.test(sfxMove.toString()) && /dur \\+ 0\\.3\\)/.test(sfxMove.toString()), stop: /quick \\? 0\\.12 : 0\\.3/.test(sfxMoveStop.toString()) })''')
    ok(sn['fade'] == [0.55, 0.45, 0.07] and sn['cue'] == [['shout', 0.6, 0], ['shout', 0.2, 0.32]] and sn['mv'] and sn['stop'], '소리의 끝: 함성은 끝 0.55초를 줄이고 작은 메아리를 겹친다 · 이동 소리는 적어도 0.9초, 끝 0.5초에 걸쳐 잦아든다(들어 보지는 못했다 — 값만 본다)')
    mm = pg.evaluate('''() => { var A = G.bases[T44.a], m = $('mini'), keep = [cam.x, cam.y, cam.z], far = A.c < W / 2 ? 0.9 : 0.1; cam.x = MAP3D.WX * far; cam.y = MAP3D.WZ * (A.r < H / 2 ? 0.9 : 0.1); cam.z = 1.5; clampCam(); applyCam(); R3.cam.updateMatrixWorld(true); drawMini();      // 보는 자리의 붉은 네모가 거점에 걸치지 않게 멀리 둔다
      var p = hexCenter(A.c, A.r), x = Math.round(p[0] * m.width / MAP3D.WX), y = Math.round(p[1] * m.height / MAP3D.WZ), d = m.getContext('2d').getImageData(x - 2, y - 2, 5, 5).data, c = rgbOf(G.factions[G.player].color), sl = rgbOf(SEAL), nf = 0, ns = 0, i;
      for (i = 0; i < d.length; i += 4) { if (Math.max(Math.abs(d[i] - c[0]), Math.abs(d[i + 1] - c[1]), Math.abs(d[i + 2] - c[2])) <= 8) nf++; if (Math.max(Math.abs(d[i] - sl[0]), Math.abs(d[i + 1] - sl[1]), Math.abs(d[i + 2] - sl[2])) <= 30) ns++; }
      cam.x = keep[0]; cam.y = keep[1]; cam.z = keep[2]; clampCam(); applyCam(); return { nf: nf, ns: ns, fac: c }; }''')
    ok(mm['nf'] >= 12 and mm['ns'] == 0, '미니맵: 내 거점이 내 세력의 색 %s — 가운데 25점 가운데 %d점이 그 색이고 붉은 인주색은 %d점' % (mm['fac'], mm['nf'], mm['ns']))
    pg.evaluate('showMenu()'); pg.wait_for_timeout(300); tapsel(pg, '#modal [data-a=diag]'); pg.wait_for_timeout(1300)
    dg = pg.evaluate('''() => ({ h: document.querySelector('#modal .dlg-h h2').textContent, n: document.querySelectorAll('#modal .dg').length, tx: document.querySelector('#modal .dgs').textContent, btn: document.querySelector('#modal [data-a=sharp] b').textContent })''')
    B.shot(pg, 'f1_diag', 100)
    ok(dg['h'] == '화면 진단' and dg['n'] >= 10 and '기기 화소 비율3배' in dg['tx'] and '지도를 그리는 비율' in dg['tx'] and '1170 × ' in dg['tx'] and 'WebGL' in dg['tx'] and '켜짐' in dg['btn'], '메뉴 → 화면 진단: 해상도 · 그리는 비율 · 그리는 시간 · 그림 크기 %d줄' % dg['n'])
    tapsel(pg, '#modal [data-a=sharp]'); pg.wait_for_timeout(500)
    s2 = pg.evaluate('''() => [UI.sharp, PXR.hi, document.querySelector('#modal [data-a=sharp] b').textContent, JSON.parse(localStorage.getItem('chunhado_opts')).sharp]''')
    ok(s2[0] is False and s2[1] == 2 and '꺼짐' in s2[2] and s2[3] is False, "진단 창의 [멈췄을 때 선명하게]를 끄면 2배까지만 그리고 기기에 남는다: %s" % s2)
    tapsel(pg, '#modal [data-a=sharp]'); pg.wait_for_timeout(300); pg.evaluate('closeDialog()')
    oc = pg.evaluate('''() => { var o = G.officers.filter(function (x) { return x.f === G.player && !isLord(x) && x.st === 'active'; })[0]; showOfficer(o); var t = document.querySelector('#modal .dlg').textContent; closeDialog(); return t.indexOf('뒤를 이으면') >= 0; }''')
    ok(not oc, '무장 창에 "뒤를 이으면 …" 예고가 없다')

def small(pg):
    # ---------- 10. 작은 화면(360×640 · 2배) ----------
    print('10. 작은 화면')
    B.start(pg, 0)
    r = pg.evaluate('''() => { var out = {}, me = G.player, A = facBases(me)[0]; A.troops = 60000; A.food = 300000; A.gold = 200000; G.factions[me].ap = 500; for (var k in A.w) A.w[k] = 30000;
      function wide(sel) { return [].filter.call(document.querySelectorAll(sel), function (e) { return e.scrollWidth > e.clientWidth + 1 || e.getBoundingClientRect().right > innerWidth + 0.5; }).length; }
      selectBase(A); var o = document.querySelector('#sheet .ofs'); out.faces = o.querySelectorAll('.por').length; out.ofsIn = o.getBoundingClientRect().right <= document.querySelector('#sheet .sh-head .x').getBoundingClientRect().left + 1; out.go = o.querySelector('.go').getBoundingClientRect().right <= innerWidth;
      out.cmds = document.querySelector('#sheet .cmds').getBoundingClientRect().bottom <= $('bar').getBoundingClientRect().top + 1 || $('sheet').querySelector('.sh-body').scrollHeight > $('sheet').querySelector('.sh-body').clientHeight;
      var nb = G.bases.filter(function (b) { return b.owner !== me && b.kind === 'city'; }).sort(function (x, y) { return hdist(x.c, x.r, A.c, A.r) - hdist(y.c, y.r, A.c, A.r); }).slice(0, 2); nb.forEach(function (b) { b.owner = me; b.corps = 0; }); idleOfficers(A).filter(function (q) { return !isLord(q); })[0].loc = nb[0].id;
      corpsCreate([nb[0].id]); selectBase(A, true, 'corps'); var sv = document.querySelector('#sheet svg.smap').getBoundingClientRect(); out.smap = [Math.round(sv.width), Math.round(sv.height), sv.right <= innerWidth]; out.lg = wide('#sheet .smap-l');
      var t = cmdDeploy(A, { type: 'trans', ids: [idleOfficers(A)[0].id], troops: 16296, food: 30000, gold: 147200, cargo: { spear: 11008, halberd: 7140, bow: 4770, horse: 2300, ram: 2 } }).unit; syncScene(); selectUnit(t, true);
      out.cgo = [wide('#sheet .cgo2'), wide('#sheet .cgo2 .cg-m > div'), document.querySelector('#sheet .cgo2 .cg-m').textContent.replace(/\\s+/g, '')]; clearSel();
      showMenu(); showDiag(); out.diag = [wide('#modal .dg'), document.querySelectorAll('#modal .dg').length, document.querySelector('#modal .dlg').getBoundingClientRect().right <= innerWidth]; closeDialog();
      showInstallHelp(); out.ins = [wide('#modal .dlg-b > *:not(input)'), document.querySelector('#modal .qrw svg').getBoundingClientRect().right <= innerWidth]; closeDialog();
      out.pxr = [devicePixelRatio, PXR.hi, LQ]; return out; }''')
    print('    ', r); B.shot(pg, 'g1_small', 200)
    ok(r['faces'] == 6 and r['ofsIn'] and r['go'], '창 머리의 얼굴 줄: 폭 360 에서는 여섯 — 닫기 단추에 걸리지 않는다')
    ok(r['smap'][2] and r['smap'][0] > 300 and r['lg'] == 0 and r['cgo'][0] == 0 and r['cgo'][1] == 0 and '금147,200' in r['cgo'][2], '군단 지도(%d×%d) · 수송대의 큰 숫자(%s)가 화면 밖으로 나가지 않는다' % (r['smap'][0], r['smap'][1], r['cgo'][2]))
    ok(r['diag'] == [0, r['diag'][1], True] and r['diag'][1] >= 10 and r['ins'] == [0, True], '화면 진단 · 설치 길잡이 창도 폭 안에 든다')
    ok(r['pxr'] == [2, 2, 1], '2배 화면에서는 전처럼 2배로 그린다(이름표 그림도 그대로): %s' % r['pxr'])
B.run(steps, 390, 844, 3)
B.run(small, 360, 640, 2)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'willReadFrequently' not in e and 'Failed to load resource' not in e]
print('console errors:', errs[:6])
print('\nd44: %d fail' % len(fails), fails)
sys.exit(1 if fails or errs else 0)
