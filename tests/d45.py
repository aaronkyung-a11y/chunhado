# v0.28 — 그림과 지형 묶음(1B)을 화면으로 확인한다.          python3 tests/d45.py      찍은 그림은 tests/shots45/
#   요청(CHANGELOG 의 v0.28 에 그대로 옮겨 적었다): 초상의 색(먹 + 포인트색 하나) · 다시 그린 초상 · 숲을 수묵 나무로 · 불길 · 길의 가장자리 · 가까이 볼 때의 조각 ·
#   등용할 때 함성 대신 그 무장의 말 · 세력 멸망 화면 · 옛 부하의 복귀 · 긴 알림의 폭
import sys, os, re, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
from PIL import Image
B.SHOTS = os.path.join(B.ROOT, 'shots45')
os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel
def count(pg, clip, pred):
    im = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert('RGB'); return sum(1 for p in im.getdata() if pred(p))
def settle(pg, ms=1100):
    pg.wait_for_function('() => UI.anims.length === 0', timeout=20000); pg.wait_for_timeout(ms)
    pg.wait_for_function('''() => getComputedStyle(document.getElementById("toast")).opacity === "0"''', timeout=10000)

print('0. 만든 판')
html = open(os.path.join(B.ROOT, '..', 'dist', 'offline.html'), encoding='utf-8').read()
ok('id="fallen"' in html and "var GAME_VERSION = 'v0.28'" in html, "판 번호 v0.28 · 멸망 화면의 자리(#fallen)가 있다")
ok('ConeGeometry(0.21' not in html and 'function treeAtlas()' in html and 'function roadBrush()' in html, '원뿔 나무가 없고 붓으로 그린 나무 · 길의 그림이 있다')

def steps(pg):
    B.start(pg, 0); pg.wait_for_timeout(700)
    pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); clearSel(); HOME.open = false; }''')
    # ---------- 1. 나무 ----------
    print('1. 붓으로 그린 나무(52 · 22④)')
    T = pg.evaluate('''() => { var cones = 0; R3.scene.traverse(function (o) { if (o.geometry && o.geometry.type === 'ConeGeometry') cones++; });
      var im = R3.treeTex.image, d = im.data, w = im.width, h = im.height, cells = [], S = w / 2;
      for (var j = 0; j < 2; j++) for (var i = 0; i < 2; i++) { var n = 0, base = 0, teal = 0; for (var y = 0; y < S; y++) for (var x = 0; x < S; x++) { var o = ((j * S + y) * w + i * S + x) * 4; if (d[o + 3] > 40) { n++; if (y < 10) base++; if (d[o + 1] > d[o] + 12 && d[o + 2] > d[o] + 6) teal++; } } cells.push([n, base, teal]); }
      var forest = 0; for (var k = 0; k < NHEX; k++) if (TCH[k] === 102 && !PAT[k]) forest++;
      return { n: R3.treeN, meshes: R3.trees.length, cones: cones, mul: R3.treeMat.blending === THREE.MultiplyBlending, dw: R3.treeMat.depthWrite, data: R3.treeTex.isDataTexture === true, size: [w, h], cells: cells, forest: forest,
        inst: R3.trees.every(function (m) { return m.isInstancedMesh && !!m.geometry.attributes.tInfo && m.geometry.attributes.tInfo.count === m.count; }) }; }''')
    print('    ', T)
    ok(T['cones'] == 0 and T['n'] >= T['forest'] * 4 and T['inst'], '원뿔은 하나도 없다 · 숲 %d칸에 나무 %d그루(칸마다 넷 + 지도 밖으로 풀리는 것)' % (T['forest'], T['n']))
    ok(T['mul'] and T['dw'] is False and T['data'] and T['size'] == [512, 512], '먹을 올리듯 곱해서 그린다(깊이를 쓰지 않는다 — 부대 · 성을 가리지 않는다) · 그림은 화소를 지닌 텍스처(512²)')
    ok(all(c[0] > 3000 and c[1] > 20 and c[2] > 300 for c in T['cells']), '네 그루 모두 그려져 있고(먹 점 %s) 밑동이 칸의 아래 끝에 닿으며(%s) 청록 담채가 있다(%s)' % ([c[0] for c in T['cells']], [c[1] for c in T['cells']], [c[2] for c in T['cells']]))
    se = pg.evaluate('''() => { var m0 = G.month, out = [6, 10, 1].map(function (m) { G.month = m; syncScene(); return R3.treeMat.uniforms.season.value; }); G.month = m0; syncScene(); return out; }''')
    ok(se == [0, 0.4, 0.9], '철: 여름 0 · 가을 0.4 · 겨울 0.9 만큼 담채를 걷는다 %s' % se)
    F = pg.evaluate('''() => { var A = G.bases.filter(function (b) { return b.owner === G.player; })[0], best = null, bd = 1e9, plain = null;
      for (var k = 0; k < NHEX; k++) { var c = k % W, r = (k - c) / W; if (hdist(c, r, A.c, A.r) > 14) continue; var n = 0, np = 0;
        for (var dc = -1; dc <= 1; dc++) for (var dr = -1; dr <= 1; dr++) { var kk = K(c + dc, r + dr); if (TCH[kk] === 102 && !PAT[kk] && !UAT[kk]) n++; if (TCH[kk] === 112 && !PAT[kk] && !UAT[kk] && !RDB[kk] && BAT[kk] === undefined) np++; }
        if (n === 9) { var d = hdist(c, r, A.c, A.r); if (d < bd) { bd = d; best = [c, r]; } } if (np === 9 && !plain && hdist(c, r, A.c, A.r) > 4) plain = [c, r]; }
      return { f: best, p: plain }; }''')
    def clip(c, r): x, y = B.hexpos(pg, c, r); return {'x': x - 60, 'y': y - 60, 'width': 120, 'height': 110}
    def ink(p): return p[0] + p[1] + p[2] < 330                                                  # 짙은 먹
    def teal(p): return p[1] - p[0] >= 8 and p[2] - p[0] >= 3 and p[0] + p[1] + p[2] < 560        # 청록 담채가 낀 점
    res = {}
    for m in (6, 1):
        pg.evaluate('([c, r, m]) => { G.month = m; syncScene(); jumpTo(c, r, 1.5); requestDraw(); }', F['f'] + [m]); settle(pg)
        res[m] = (count(pg, clip(*F['f']), ink), count(pg, clip(*F['f']), teal)); B.shot(pg, 'a%d_forest_m%d' % (1 if m == 6 else 2, m), 100)
    pg.evaluate('([c, r]) => { G.month = 6; syncScene(); jumpTo(c, r, 1.5); requestDraw(); }', F['p']); settle(pg)
    pl = (count(pg, clip(*F['p']), ink), count(pg, clip(*F['p']), teal))
    print('     숲(6월) 먹 %d · 청록 %d / 숲(1월) 먹 %d · 청록 %d / 평지 먹 %d · 청록 %d' % (res[6] + res[1] + pl))
    ok(res[6][0] > 2500 and res[6][0] > 8 * max(1, pl[0]), '숲 칸에는 먹으로 친 나무가 보인다(짙은 점 %d — 평지 %d)' % (res[6][0], pl[0]))
    ok(res[6][1] > 1500 and res[6][1] > 3 * max(1, res[1][1]) and res[6][1] > 6 * max(1, pl[1]), '여름의 숲은 청록 담채로 알아볼 수 있다(청록 점 %d — 겨울 %d · 평지 %d)' % (res[6][1], res[1][1], pl[1]))

    # ---------- 2. 불길 · 길 ----------
    print('2. 붓으로 친 불길 · 마른 붓의 길(22④)')
    FL = pg.evaluate('''([c, r]) => { var t = R3.flame, im = t.image, n = 0, hot = 0; for (var i = 0; i < im.data.length; i += 4) if (im.data[i + 3] > 30) { n++; if (im.data[i] > 235 && im.data[i + 1] > 150) hot++; }
      G.fires[K(c, r)] = { t: 3, f: G.player }; syncScene(); jumpTo(c, r, 1.5); requestDraw();
      var rt = R3.roadTex, d = rt.image.data, w = rt.image.width, h = rt.image.height, mid = 0, edge = 0, x, y; for (x = 0; x < w; x++) { for (y = 13; y < 19; y++) mid += d[(y * w + x) * 4 + 3]; for (y = 0; y < 3; y++) edge += d[(y * w + x) * 4 + 3] + d[((h - 1 - y) * w + x) * 4 + 3]; }
      var rm = null; R3.scene.traverse(function (o) { if (o.material && o.material.map === rt) rm = o; });
      return { size: [im.width, im.height], data: t.isDataTexture === true, n: n, hot: hot, road: [w, h, Math.round(mid / (w * 6)), Math.round(edge / (w * 6))], wrap: rt.wrapS === THREE.RepeatWrapping, rdata: rt.isDataTexture === true,
        uv: !!(rm && rm.geometry.attributes.uv && rm.geometry.attributes.uv.count === rm.geometry.attributes.position.count), op: rm ? rm.material.opacity : 0 }; }''', F['p'])
    settle(pg)
    def fire(p): return p[0] > 200 and p[1] > 80 and p[2] < 140 and p[0] - p[2] > 90
    fx, fy = B.hexpos(pg, *F['p']); nf = count(pg, {'x': fx - 50, 'y': fy - 80, 'width': 100, 'height': 100}, fire); B.shot(pg, 'b1_fire', 100)
    print('    ', FL, '불빛 점', nf)
    ok(FL['size'] == [96, 144] and FL['data'] and FL['n'] > 4000 and FL['hot'] > 300, '불꽃 그림 96×144(0.27 까지 64×96) · 속불까지 그려져 있다(점 %d · 밝은 속 %d)' % (FL['n'], FL['hot']))
    ok(nf > 150, '불난 칸에 불길이 보인다(불빛 점 %d)' % nf)
    ok(FL['road'][:2] == [256, 32] and FL['road'][2] > 150 and FL['road'][3] < 40 and FL['wrap'] and FL['rdata'] and FL['uv'], '길: 붓 자국 한 토막(256×32)을 이어 붙인다 — 가운데는 짙고(%d) 가장자리는 풀린다(%d)' % (FL['road'][2], FL['road'][3]))
    pg.evaluate('''() => { for (var k in G.fires) delete G.fires[k]; G.month = 1; syncScene(); }''')

    # ---------- 3. 긴 알림 ----------
    print('3. 긴 알림의 폭')
    tw = pg.evaluate('''() => { function R() { var r = $('toast').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.width), Math.round(r.height)]; }
      toast('병량이 모자라 수송대를 낼 수 없습니다 — 호송 병력 1,000명의 열흘치(50)도 없습니다 · 도시 병량 20', 300); var a = R(); toast('도착', 300); var b = R(); return { long: a, short: b, w: innerWidth }; }''')
    print('    ', tw)
    ok(tw['long'][2] >= 0.85 * tw['w'] and tw['long'][0] >= 0 and tw['long'][1] <= tw['w'] and tw['long'][3] <= 70, '긴 알림은 화면 폭의 %d%%까지 넓어져 %dpx 높이(두 줄)다 — 0.27 까지는 폭이 절반(197px)으로 잡혀 네 줄(97px)이었다' % (round(100 * tw['long'][2] / tw['w']), tw['long'][3]))
    ok(tw['short'][2] < 110, '짧은 알림은 글의 폭만큼만(%dpx)' % tw['short'][2])
    pg.wait_for_timeout(700)

    # ---------- 4. 등용의 말 ----------
    print('4. 등용할 때 함성 대신 그 무장의 말(39)')
    R = pg.evaluate('''() => { var A = G.bases.filter(function (b) { return b.owner === G.player; })[0];
      var t = G.officers.filter(function (o) { return o.n === '조운'; })[0] || G.officers.filter(function (o) { return o.st === 'hidden' || o.st === 'free'; })[0];
      if (t.unit !== null && UMAP[t.unit]) { var u = UMAP[t.unit]; u.off.splice(u.off.indexOf(t.id), 1); if (!u.off.length) removeUnit(u); t.unit = null; }
      if (t.f >= 0 && G.factions[t.f].adv === t.id) G.factions[t.f].adv = -1;
      t.f = -1; t.st = 'free'; t.loc = A.id; t.capF = -1; delete t.ask; G.factions[G.player].ap = 250; G.officers.forEach(function (o) { if (o.f === G.player) o.acted = false; });
      window._rr = recruitRoll; recruitRoll = function () { return 0; };
      window._sfx = []; window._sfx0 = sfx; sfx = function (n) { _sfx.push(n); return _sfx0.apply(this, arguments); };
      UI.talk = true; reindex(); syncScene(); flowRecruit(A, t);
      return { t: t.id, n: t.n, own: !!(SAY_OWN[t.n] && SAY_OWN[t.n].joined), nJ: [SAY.joined.W.length, SAY.joined.C.length, SAY.joined.L.length], nOwn: Object.keys(SAY_OWN).filter(function (k) { return SAY_OWN[k].joined; }).length, key: VOICE_KEY.joined }; }''')
    pg.wait_for_timeout(500)
    tapsel(pg, '#modal [data-a=auto]'); pg.wait_for_timeout(300); tapsel(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(900)
    J = pg.evaluate('''(id) => { var o = off(id), tk = $('talk'); return { f: o.f, st: o.st, on: tk.classList.contains('on'), who: (tk.querySelector('.tk-who b') || {}).textContent, say: (tk.querySelector('.tk-say') || {}).textContent, sub: (tk.querySelector('.tk-sub') || {}).textContent, sfx: _sfx.slice(), own: SAY_OWN[o.n] ? SAY_OWN[o.n].joined : null }; }''', R['t'])
    print('    ', R, J); B.shot(pg, 'c1_joined', 100)
    ok(J['f'] == 0 and J['st'] == 'active' and J['on'] and J['who'] == R['n'] and '합류했습니다' in (J['sub'] or ''), '%s 등용 → 대화창에 그 무장이 나와 말한다: "%s"' % (R['n'], J['say']))
    ok('cheer' not in J['sfx'] and 'good' in J['sfx'], '군중의 함성(cheer)은 나지 않는다 — 난 소리 %s' % J['sfx'])
    ok(R['own'] and J['own'] and J['say'] == J['own'][0].replace('{x}', pg.evaluate('G.factions[G.player].name')), '이름난 무장은 제 말을 한다(제 말이 있는 무장 %d명)' % R['nOwn'])
    ok(R['nJ'][0] >= 4 and R['nJ'][1] >= 4 and R['nJ'][2] >= 2 and R['key'] == 'join', '그 밖의 무장도 말투마다 여러 가지(무인 %d · 문관 %d · 군주였던 이 %d) · 음성은 등용의 한마디(join)' % tuple(R['nJ']))
    pg.evaluate('''() => { recruitRoll = window._rr; sfx = window._sfx0; talkHide(); if (MODAL) closeDialog(); }''')

    # ---------- 5. 옛 부하의 복귀 ----------
    print('5. 옛 부하의 복귀(47)')
    Bk = pg.evaluate('''() => { var me = G.player, A = G.bases.filter(function (b) { return b.owner === me; })[0], en = G.factions.filter(function (f) { return f.alive && f.id !== me; })[0].id, eb = facCities(en)[0];
      var o = G.officers.filter(function (x) { return x.f === me && x.st === 'active' && !isLord(x) && x.unit === null && G.factions[me].adv !== x.id; })[0];
      o.st = 'active'; o.f = en; o.loc = eb.id; o.exF = me; o.exTo = en; o.loy = 60; pastNote(o);
      ocardOpen(o); var card = $('ocard').textContent; ocardClose();
      var n0 = A.captives.length; EVQ.length = 0; var res = captureOfficer(o, me, A); UI.talk = true; afterAction();
      return { o: o.id, n: o.n, card: card.indexOf('옛 부하') >= 0 && card.indexOf('곧바로 돌아옵니다') >= 0, res: res, f: o.f, st: o.st, cap: A.captives.length - n0, loy: o.loy, seen: EVQ.filter(function (e) { return e.t === 'back'; }).map(function (e) { return e.seen; }), base: A.n,
        help: HELP_HTML.indexOf('옛 부하') >= 0 }; }''')
    pg.wait_for_timeout(2700)
    tk = pg.evaluate('''() => { var tk = $('talk'); return { on: tk.classList.contains('on'), who: (tk.querySelector('.tk-who b') || {}).textContent, say: (tk.querySelector('.tk-say') || {}).textContent, sub: (tk.querySelector('.tk-sub') || {}).textContent }; }''')
    print('    ', Bk, tk); B.shot(pg, 'd1_back', 100)
    ok(Bk['card'] and Bk['help'], '적에게 넘어간 옛 부하의 카드에 "옛 부하 — 다시 사로잡으면 … 곧바로 돌아옵니다"가 뜬다 · 도움말에도 있다')
    ok(Bk['res'] == 'back' and Bk['f'] == 0 and Bk['st'] == 'active' and Bk['cap'] == 0 and Bk['loy'] >= 80, '다시 사로잡으면 포로 칸에 들지 않고 내 무장이 된다(충성 %d)' % Bk['loy'])
    ok(Bk['seen'] == [1] and tk['on'] and tk['who'] == Bk['n'] and '돌아왔습니다' in (tk['sub'] or '') and Bk['base'] in (tk['sub'] or ''), '조금 뒤 그 무장이 대화창에 나온다: "%s" — %s' % (tk['say'], tk['sub']))
    pg.evaluate('talkHide()')

    # ---------- 6. 세력 멸망 화면 ----------
    print('6. 세력 멸망 화면(40)')
    Fa = pg.evaluate('''() => { var me = G.player, en = G.factions.filter(function (f) { return f.alive && f.id !== me && facBases(f.id).length >= 1; }).sort(function (a, b) { return facBases(a.id).length - facBases(b.id).length; })[0].id;
      var bs = facBases(en), last = bs[0], i; for (i = 1; i < bs.length; i++) { bs[i].owner = -1; bs[i].troops = 0; bs[i].captives.slice().forEach(function (id) { releaseCaptive(off(id)); }); }
      facUnits(en).forEach(function (u) { u.off.forEach(function (id) { off(id).unit = null; off(id).loc = last.id; }); removeUnit(u); });
      G.officers.forEach(function (o) { if (o.f === en && (o.st === 'active' || o.st === 'travel')) { o.st = 'active'; o.loc = last.id; } });
      var nOff = G.officers.filter(function (o) { return o.f === en && o.st === 'active'; }).length;
      var A = G.bases.filter(function (b) { return b.owner === me; })[0], lead = idleOfficers(A).filter(function (o) { return !isLord(o); })[0];
      var mu = { id: G.nextUnit++, f: me, type: 'spear', troops: 9000, off: [lead.id], c: last.c + 1, r: last.r, mor: 80, food: 900, dest: -1 }; lead.unit = mu.id; addUnit(mu);
      EVQ.length = 0; captureBase(last, mu); reindex(); syncScene(); var n1 = G.factions.filter(function (f) { return f.alive; }).length;
      afterAction();
      return { en: en, name: G.factions[en].name, alive: G.factions[en].alive, last: last.n, nOff: nOff, left: n1, over: G.over || '', ev: EVQ.filter(function (e) { return e.t === 'fallen'; })[0] }; }''')
    pg.wait_for_timeout(300)
    early = pg.evaluate('''() => $('fallen').hidden''')
    pg.wait_for_timeout(1300)
    S = pg.evaluate('''() => { var el = $('fallen'), r = el.getBoundingClientRect(), b = el.querySelector('.btn'), pic = el.querySelector('.fl-pic i'), top = document.elementFromPoint(innerWidth / 2, innerHeight / 2), seal = el.querySelector('.fl-seal');
      return { hidden: el.hidden, on: el.classList.contains('on'), op: getComputedStyle(el).opacity, full: r.width >= innerWidth - 1 && r.height >= innerHeight - 1, txt: el.textContent, h2: el.querySelector('h2').textContent, btn: b ? b.textContent : '', pri: b ? b.classList.contains('pri') : false,
        pic: pic ? pic.style.backgroundImage.length > 20 : false, covers: !!(top && el.contains(top)), seal: seal ? [seal.textContent, getComputedStyle(seal).opacity] : null, z: +getComputedStyle(el).zIndex, zM: +getComputedStyle($('modal')).zIndex, zT: +getComputedStyle($('talk')).zIndex,
        fit: (function () { var q = el.querySelector('.fl-in').getBoundingClientRect(); return q.top >= 0 && q.bottom <= innerHeight && q.left >= 0 && q.right <= innerWidth; })() }; }''')
    print('    ', Fa); print('    ', {k: v for k, v in S.items() if k != 'txt'}, S['txt'][:160]); B.shot(pg, 'e1_fallen', 100)
    ok(Fa['alive'] is False and not Fa['over'] and Fa['ev'] and Fa['ev']['by'] == 0 and Fa['ev']['capBy'] + Fa['ev']['free'] <= Fa['nOff'] and Fa['ev']['cap'] + Fa['ev']['free'] == Fa['nOff'], '%s군의 마지막 거점 %s 함락 → 멸망 사건(무장 %d명 = 사로잡힌 %d + 흩어진 %d)' % (Fa['name'], Fa['last'], Fa['nOff'], Fa['ev']['cap'], Fa['ev']['free']))
    ok(early and not S['hidden'] and S['on'] and S['op'] == '1' and S['full'] and S['covers'] and S['z'] > S['zM'] and S['z'] > S['zT'], '결과 알림이 읽힌 뒤(0.9초) 화면을 다 덮는 멸망 화면이 뜬다')
    ok(S['h2'] == Fa['name'] + '군 멸망' and (Fa['last'] + '을') in S['txt'].replace('를', '을') and '함락해' in S['txt'] and '역사 속으로 사라졌습니다' in S['txt'] and ('천하에 남은 세력 %d' % Fa['left']) in S['txt'], '"%s" — 누가 어디를 함락했는지 · 남은 세력 수가 적혀 있다' % S['h2'])
    ok((('무장 %d명을 사로잡았습니다' % Fa['ev']['capBy']) in S['txt']) if Fa['ev']['capBy'] else True, '사로잡은 무장 수(%d명 — 주인을 잃어 등용에 더 잘 응한다)' % Fa['ev']['capBy'])
    ok(S['pic'] and S['seal'] and S['seal'][0] == '滅' and float(S['seal'][1]) > 0.8 and S['btn'] == '확인' and S['pri'] and S['fit'], '그 세력 군주의 그림(먹빛으로 가라앉힌다) · 붉은 滅 · [확인] — 화면 안에 다 들어온다')
    pg.evaluate('afterAction()'); pg.wait_for_timeout(300)
    tapsel(pg, '#fallen .btn'); pg.wait_for_timeout(600)
    aft = pg.evaluate('''() => ({ hidden: $('fallen').hidden, on: $('fallen').classList.contains('on'), seen: EVQ.filter(function (e) { return e.t === 'fallen'; }).map(function (e) { return e.seen; }) })''')
    pg.evaluate('afterAction()'); pg.wait_for_timeout(1500)
    again = pg.evaluate('''() => $('fallen').hidden''')
    ok(aft['hidden'] and not aft['on'] and aft['seen'] == [1] and again, '[확인]을 누르면 닫히고 다시 뜨지 않는다')
    auto = pg.evaluate('''() => { window._fc = 0; var fs = G.factions.filter(function (f) { return f.alive && f.id !== G.player; }); showFallen({ f: fs[0].id, by: fs[1].id, b: facBases(fs[1].id)[0].id, free: 3, cap: 2, capBy: 1 }, function () { window._fc++; }, 700);
      var el = $('fallen'); return { txt: el.textContent, pri: el.querySelector('.btn').classList.contains('pri'), a: fs[0].name, b: fs[1].name }; }''')
    pg.wait_for_timeout(1300)
    au2 = pg.evaluate('''() => ({ hidden: $('fallen').hidden, fc: window._fc })''')
    print('    ', auto, au2)
    ok((auto['a'] + '군 멸망') in auto['txt'] and (auto['b'] + '군이') in auto['txt'] and ('%s군이 무장 1명을 사로잡았습니다' % auto['b']) in auto['txt'] and '무장 3명이 재야로 흩어졌습니다' in auto['txt'] and '다른 곳에 사로잡혀 있던 1명' in auto['txt'] and not auto['pri'], '남들끼리의 멸망도 같은 화면: 누가 무너뜨렸는지 · 사로잡힌 이 · 흩어진 이')
    ok(au2['hidden'] and au2['fc'] == 1, '남의 일은 잠깐 떴다가 저절로 닫히고 재생이 이어진다(닫힌 뒤 한 번 부른다)')
    col = pg.evaluate('''() => { var f = G.factions.filter(function (x) { return x.alive && x.id !== G.player; })[0]; showFallen({ f: f.id, by: -1, b: -1, free: 4, cap: 0, capBy: 0 }, null, 0); var t = $('fallen').textContent; hideFallen(true); return t; }''')
    ok('뒤를 이을 사람이 없어' in col, '뒤를 이을 사람이 없어 사라진 세력은 그렇게 적는다')
    # 적의 차례(재생)에서: 장면을 보여 주는 길(presentEvent)로
    pe = pg.evaluate('''() => { window._pe = []; var fs = G.factions.filter(function (f) { return f.alive && f.id !== G.player; }), A = G.bases.filter(function (b) { return b.owner === G.player; })[0];
      UI.play = { skip: false, rest: [], ans: [], cp: 0 };
      presentEvent({ t: 'fallen', cls: 2, f: fs[2].id, by: fs[3].id, b: facBases(fs[3].id)[0].id, free: 2, cap: 0, capBy: 0 }, function () { _pe.push('fallen'); });
      return { shown: !$('fallen').hidden, cap: $('plMsg').textContent, name: fs[2].name }; }''')
    pg.wait_for_timeout(900)
    tapsel(pg, '#fallen'); pg.wait_for_timeout(500)
    pe2 = pg.evaluate('''() => { var out = { pe: _pe.slice(), hidden: $('fallen').hidden };
      var me = G.player, A = G.bases.filter(function (b) { return b.owner === me; })[0], o = G.officers.filter(function (x) { return x.f === me && x.st === 'active' && !isLord(x); })[0];
      UI.talk = true; presentEvent({ t: 'back', cls: 2, o: o.id, f: me, from: 1, c: A.c, r: A.r, b: A.id }, function () { _pe.push('back'); }); out.o = o.n; return out; }''')
    pg.wait_for_timeout(1200)
    pe3 = pg.evaluate('''() => ({ cap: $('plMsg').textContent, talk: $('talk').classList.contains('on') ? ($('talk').querySelector('.tk-who b') || {}).textContent : '', say: ($('talk').querySelector('.tk-say') || {}).textContent })''')
    pg.evaluate('''() => { if (UI.play.wake) UI.play.wake(); }'''); pg.wait_for_timeout(300)      # 기다림(재생 속도에 따라 2.2초 × 배율)을 건너뛴다 — 화면을 누른 것과 같다
    pe4 = pg.evaluate('''() => { var out = _pe.slice(); UI.play = null; talkHide(); return out; }''')
    print('    ', pe, pe2, pe3, pe4)
    ok(pe['shown'] and (pe['name'] + '군 멸망') in pe['cap'] and pe2['pe'] == ['fallen'] and pe2['hidden'], '재생 중의 멸망: 자막과 함께 멸망 화면이 뜨고, 누르면 닫히며 다음 장면으로 넘어간다')
    ok(('옛 부하 ' + pe2['o']) in pe3['cap'] and '돌아왔습니다' in pe3['cap'] and pe3['talk'] == pe2['o'] and pe4 == ['fallen', 'back'], '재생 중의 복귀: 자막 "%s" · 그 무장의 한마디 "%s" → 다음 장면으로' % (pe3['cap'], pe3['say']))

def small(pg):
    print('7. 작은 화면(360×640)')
    B.start(pg, 0); pg.wait_for_timeout(600)
    r = pg.evaluate('''() => { if (MODAL) closeDialog(); var fs = G.factions.filter(function (f) { return f.alive && f.id !== G.player; }); showFallen({ f: fs[0].id, by: G.player, b: facBases(fs[0].id)[0].id, free: 12, cap: 9, capBy: 7 }, null, 0);
      var q = $('fallen').querySelector('.fl-in').getBoundingClientRect(), b = $('fallen').querySelector('.btn').getBoundingClientRect(); return { fit: q.top >= 0 && q.bottom <= innerHeight && q.left >= 0 && q.right <= innerWidth, btn: b.bottom <= innerHeight && b.height >= 36, h: Math.round(q.height), ih: innerHeight }; }''')
    pg.wait_for_timeout(900); B.shot(pg, 'f1_fallen_small', 100)
    ok(r['fit'] and r['btn'], '멸망 화면이 360×640 에도 다 들어온다(높이 %d / %d)' % (r['h'], r['ih']))
    pg.evaluate('hideFallen(true)')
    tw = pg.evaluate('''() => { toast('병량이 모자라 수송대를 낼 수 없습니다 — 호송 병력 1,000명의 열흘치(50)도 없습니다 · 도시 병량 20', 300); var r = $('toast').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.height), innerWidth]; }''')
    ok(tw[0] >= 0 and tw[1] <= tw[3] and tw[2] <= 96, '긴 알림이 작은 화면에서도 화면 안에 든다 %s' % tw)

B.run(steps, 393, 852, 2)
B.run(small, 360, 640, 2)
errs = [e for e in B.errors if 'ReadPixels' not in e and 'ERR_FILE' not in e and 'GPU stall' not in e]
print('오류 기록:', errs[:6])
ok(not errs, '오류 · 경고 기록이 없다(%d건)' % len(errs))
print('\nd45: %d fail' % len(fails))
for f in fails: print('  ✗', f)
sys.exit(1 if fails else 0)
