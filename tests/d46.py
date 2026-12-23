# v0.29 — 움직임과 위임 묶음(2)을 화면으로 확인한다.          python3 tests/d46.py      찍은 그림은 tests/shots46/
#   요청(CHANGELOG 의 v0.29 에 그대로 옮겨 적었다): 병력에 따라 병사 수(31) · 걷는 모습(21) · 공격 대형(30) · 작은 화살(29) ·
#   여러 부대를 짜서 한꺼번에 출진(45) · 수송대가 남의 성 옆을 지날 때의 한 줄(57) · 공격 명령의 풀이(15)
#   ① 여느 시계로: 병사 수 · 넓이 · 고르기 · 상태 옮김 · 출진 창 · 수송 창        ② 손으로 넘기는 시계로: 걷기 · 대형 · 화살        ③ 작은 화면(360 × 640)
import sys, os, re, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
from PIL import Image, ImageChops
B.SHOTS = os.path.join(B.ROOT, 'shots46')
os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
def settle(pg, ms=500):
    pg.wait_for_function('() => UI.anims.length === 0 && !UI.busy', timeout=30000); pg.wait_for_timeout(ms)
def dtap(pg, sel, nth=0):                                # 창의 단추: 창이 그려진 지 0.3초가 지나야 눌린다(연달아 누름을 버리는 MPAINT)
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000)
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(260)
def grab(pg, clip): return Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert('RGB')
def ink(im): d = im.tobytes(); return sum(1 for i in range(0, len(d), 3) if d[i] + d[i + 1] + d[i + 2] < 470)
def differ(a, b): d = ImageChops.difference(a, b).tobytes(); return sum(1 for i in range(0, len(d), 3) if max(d[i], d[i + 1], d[i + 2]) > 24)

FIELD = "function field(w, h) { for (var r = 4; r < H - h - 4; r++) for (var c = 4; c < W - w - 4; c++) { var ok = true; for (var j = 0; j < w && ok; j++) for (var i = 0; i < h && ok; i++) { var k = K(c + j, r + i); if (TCH[k] !== 112 || BAT[k] !== undefined || UAT[k] || PAT[k] || RDB[k]) ok = false; } if (ok) return [c, r]; } return null; } "
MK = ("function boost(b) { b.troops = 900000; b.food = 9000000; for (var k in b.w) b.w[k] = 900000; G.factions[b.owner].ap = 900; } "
      "function mk(b, type, troops, c, r) { boost(b); var o = idleOfficers(b)[0], res = cmdDeploy(b, { type: 'sword', ids: [o.id], troops: 1000, food: 4000 }); if (!res.ok) return -1; var u = res.unit; u.born = -9; u.done = false; u.type = type; u.troops = troops; u.max = troops; u.morale = 100; placeUnit(u, c, r); return u.id; } "
      "function foe() { return G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player && idleOfficers(b).length >= 5; })[0]; } ")
INFO = '''(ids) => ids.map(function (id) { var o = R3.units[id], u = UMAP[id], S = o.sol, xs = S.pos.map(function (p) { return p[0]; }), zs = S.pos.map(function (p) { return p[1]; });
  function groups(a) { a = a.slice().sort(function (p, q) { return p - q; }); var n = 1; for (var i = 1; i < a.length; i++) if (a[i] - a[i - 1] > 0.09) n++; return n; }
  return { type: u.type, troops: u.troops, n: S.n, nv: S.nv, count: S.mesh.count, vcount: S.meshV ? S.meshV.count : 0, spVis: o.sp.visible, inG: S.mesh.parent === o.g, inst: o.g.children.filter(function (ch) { return ch.isInstancedMesh; }).length,
    w: Math.max.apply(null, xs) - Math.min.apply(null, xs), d: Math.max.apply(null, zs) - Math.min.apply(null, zs), ranks: groups(xs), expect: solCount(u.type, u.troops), top: o.sp.userData.top, form: S.form }; })'''

print('0. 만든 판')
html = open(os.path.join(B.ROOT, '..', 'dist', 'offline.html'), encoding='utf-8').read()
ok(("var GAME_VERSION = '%s'" % B.VER) in html and 'var SOLDIERS=' in html and 'function solBuild(' in html, '판 번호 %s · 병사 그림(SOLDIERS)과 병사를 세우는 코드가 들어 있다' % B.VER)
ok(html.count('function pluck(') == 1 and html.count('function pluckFx(') == 1, '소리 함수 pluck 가 하나뿐이다(효과음의 것은 pluckFx)')
ok('길을 막는 적 부대도 칩니다' in html and '한 번에 병력의 1/3 이상을 잃을 싸움은 걸지 않습니다' in html and '적 부대의 바로 옆 칸(들어서면 그 턴의 이동이 끝납니다)을 되도록 피해 돕니다' in html, '공격 명령 · 행군의 풀이에 새 규칙(길을 막는 적 · 무리한 싸움 · 돌아가는 길)이 적혀 있다')

def steps(pg):
    B.start(pg, 0); pg.wait_for_timeout(700)
    pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); clearSel(); HOME.open = false; }''')
    # ---------- 1. 병력만큼의 병사 ----------
    print('1. 병력만큼의 병사(31)')
    S = pg.evaluate('() => { ' + FIELD + MK + ''' var F = field(13, 10), c0 = F[0], r0 = F[1], A = facBases(G.player)[0], E = foe();
      var spec = [['sword', 1000], ['sword', 10000], ['sword', 70000], ['cav', 1000], ['cav', 10000], ['cav', 70000], ['ram', 3000], ['ram', 20000], ['trans', 1000], ['trans', 10000], ['spear', 8000], ['bow', 8000], ['halberd', 8000]], ids = [], at = [];
      for (var i = 0; i < spec.length; i++) { var c = c0 + 1 + (i % 5) * 2 + (Math.floor(i / 5) % 2), r = r0 + 1 + Math.floor(i / 5) * 3; ids.push(mk(A, spec[i][0], spec[i][1], c, r)); at.push([c, r]); }
      var eid = mk(E, 'spear', 5000, c0 + 11, r0 + 8);
      clearSel(); syncScene(); requestDraw();
      return { ids: ids, at: at, c0: c0, r0: r0, eid: eid, total: G.units.length, shown: Object.keys(R3.units).length }; }''')
    settle(pg)
    I = pg.evaluate(INFO, S['ids'])
    for x in I: print('    ', x['type'], x['troops'], '→ 병사', x['n'], '(수레 %d)' % x['nv'] if x['nv'] else '', '줄', x['ranks'], '넓이 %.2f × %.2f' % (x['w'], x['d']))
    ok(-1 not in S['ids'] and all(x['count'] == x['n'] == x['expect'] and x['inG'] and x['spVis'] is False for x in I), '부대마다 병사들이 한 묶음(InstancedMesh)으로 서고, 옛 무리 그림(o.sp)은 보이지 않는 손잡이로만 남는다')
    ok([x['n'] for x in I[:3]] == [4, 12, 32] and [x['n'] for x in I[3:6]] == [3, 8, 22], '병사 수는 병력만큼: 검병 1천 · 1만 · 7만 = %s명, 기병 = %s기' % ([x['n'] for x in I[:3]], [x['n'] for x in I[3:6]]))
    ok(I[0]['ranks'] < I[1]['ranks'] < I[2]['ranks'] and I[0]['w'] * max(I[0]['d'], 0.1) < I[1]['w'] * I[1]['d'] < I[2]['w'] * I[2]['d'], '줄 수(%s)와 차지하는 넓이(%s)도 병력을 따라 는다' % ([x['ranks'] for x in I[:3]], ['%.2f' % (x['w'] * x['d']) for x in I[:3]]))
    ok(I[2]['w'] <= 1.74 and I[5]['w'] <= 2.2, '7만 명의 부대도 제 칸을 크게 벗어나지 않는다(가로 %.2f · 기병 %.2f — 칸의 폭 1.73)' % (I[2]['w'], I[5]['w']))
    ok([I[6]['nv'], I[7]['nv'], I[8]['nv'], I[9]['nv']] == [1, 3, 1, 2] and all(I[k]['vcount'] == I[k]['nv'] and I[k]['inst'] == 2 for k in (6, 7, 8, 9)) and I[6]['n'] < I[7]['n'] and I[8]['n'] < I[9]['n'],
       '충차 · 수송대는 수레(%s대)와 사람(%s명)을 따로 세운다' % ([I[k]['nv'] for k in (6, 7, 8, 9)], [I[k]['n'] for k in (6, 7, 8, 9)]))
    # 화면에 찍힌 먹의 넓이(이름표 · 발밑의 원은 잠깐 가리고 병사만 센다)
    px = []
    for k in (0, 1, 2):
        c, r = S['at'][k]
        pg.evaluate('([c, r]) => { jumpTo(c, r, 1.6, 0.5, 80); }', [c, r]); settle(pg, 350)
        pg.evaluate('() => { for (var id in R3.units) { var o = R3.units[id]; o.lab.sp.visible = o.fc.sp.visible = o.ring.visible = false; } UI.render = true; }'); pg.wait_for_timeout(250)
        x, y = B.hexpos(pg, c, r); px.append(ink(grab(pg, {'x': x - 75, 'y': y - 98, 'width': 150, 'height': 110})))
        pg.evaluate('() => { for (var id in R3.units) R3.units[id].ring.visible = true; R3.billboard = true; UI.render = true; }'); pg.wait_for_timeout(200)
    B.shot(pg, '1_7man')
    ok(px[0] * 1.8 < px[1] and px[1] * 1.5 < px[2], '화면에 찍힌 먹의 넓이가 한눈에 다르다(1천 %d · 1만 %d · 7만 %d 화소)' % tuple(px))
    pg.evaluate('([c, r]) => { jumpTo(c, r, 1.15, 0.5, 80); }', [S['c0'] + 6, S['r0'] + 4]); settle(pg, 400); B.shot(pg, '1_all')
    # 병력이 바뀌면 다시 세운다
    R = pg.evaluate('''(id) => { var u = UMAP[id], o = R3.units[id], m0 = o.sol.mesh; u.troops = 1000; u.max = 1000; syncScene(); var a = [o.sol.n, o.sol.mesh !== m0, o.g.children.filter(function (ch) { return ch.isInstancedMesh; }).length, m0.parent === null];
      u.troops = 10000; u.max = 10000; syncScene(); return a.concat([o.sol.n]); }''', S['ids'][1])
    ok(R == [4, True, 1, True, 12], '병력이 바뀌면 병사를 다시 세우고(1만 → 1천: 12 → %d명) 옛 묶음은 걷는다' % R[0])

    # ---------- 2. 고르기 ----------
    print('2. 고르기 · 상태')
    c, r = S['at'][2]
    pg.evaluate('([c, r]) => { clearSel(); jumpTo(c, r, 1.6, 0.5, 80); }', [c, r]); settle(pg, 400)
    B.taphex(pg, c, r); pg.wait_for_timeout(300)
    s1 = pg.evaluate('() => UI.sel ? [UI.sel.kind, UI.sel.id] : null')
    pg.evaluate('() => { clearSel(); }'); pg.wait_for_timeout(500)
    pt = pg.evaluate('''([c, r, id]) => { var p = hexPos(c, r), s = w2s(p[0], p[1], p[2]), rc = cv.getBoundingClientRect(), ppu = pxPerUnit(s[2]), top = R3.units[id].sp.userData.top; return [s[0] + rc.left, s[1] + rc.top - top * ppu * 0.6]; }''', [c, r, S['ids'][2]])
    pg.touchscreen.tap(pt[0], pt[1]); pg.wait_for_timeout(450)
    s2 = pg.evaluate('() => UI.sel ? [UI.sel.kind, UI.sel.id] : null')
    ok(s1 == ['unit', S['ids'][2]] and s2 == ['unit', S['ids'][2]], '부대의 가운데를 눌러도, 뒷줄 병사의 머리께를 눌러도 그 부대가 골라진다 %s %s' % (s1, s2))
    pg.evaluate('() => { clearSel(); }'); pg.wait_for_timeout(300)
    # 상태가 병사들에게 옮겨진다
    T = pg.evaluate('''([a, e]) => { var u = UMAP[a], o = R3.units[a], U = o.sol.mat.uniforms, ue = UMAP[e], eo = R3.units[e], out = {};
      u.done = true; ue.done = true; syncScene(); solSync(o); solSync(eo);
      out.mine = [o.dim, U.uWash.value, U.uOpacity.value, o.sp.material.opacity]; out.foe = [eo.dim, eo.sol.mat.uniforms.uWash.value, eo.sol.mat.uniforms.uOpacity.value];
      u.done = false; ue.done = false; u.status = 'confuse'; u.stT = 2; syncScene(); solSync(o);
      out.st = [U.uWash.value, U.uTint.value.getHex(), ST_TINT.confuse]; return out; }''', [S['ids'][1], S['eid']])
    pg.wait_for_timeout(420)
    T2 = pg.evaluate('''(a) => { var u = UMAP[a], o = R3.units[a], U = o.sol.mat.uniforms, rot = [U.uRot.value, o.sp.material.rotation]; u.status = null; u.stT = 0; syncScene(); solSync(o);
      return { rot: rot, back: [U.uTint.value.getHex(), o.sp.material.rotation, U.uWash.value] }; }''', S['ids'][1])
    print('    ', T, T2)
    ok(T['mine'][0] is True and T['mine'][1] == 0.5 and T['mine'][2] == 1 and abs(T['mine'][3] - 0.52) < 1e-6, '행동을 마친 내 부대: 병사는 비치지 않고(투명도 %s) 종이 빛으로 바랜다(%s) — 겹쳐 선 병사들이 서로 비쳐 흐려지지 않는다' % (T['mine'][2], T['mine'][1]))
    ok(not T['foe'][0] and T['foe'][1] == 0 and T['foe'][2] == 1, '적 부대는 바래지 않는다')
    ok(T['st'][1] == T['st'][2] and T2['rot'][0] == T2['rot'][1] and abs(T2['rot'][0]) > 0.00005 and T2['back'][0] == 0xffffff, '혼란: 병사들이 푸르스름해지고(%06x) 비틀거린다(기울기 %.3f) · 풀리면 돌아온다' % (T['st'][1], T2['rot'][0]))
    # 부대가 사라지면 병사들도 걷힌다
    G0 = pg.evaluate('''(e) => { function cnt() { var n = 0; R3.scene.traverse(function (o) { if (o.isInstancedMesh && o.geometry.attributes.sInfo) n++; }); return n; }
      var n0 = cnt(), u = UMAP[e]; u.off.forEach(function (id) { off(id).unit = null; }); removeUnit(u); syncScene(); return [n0, cnt(), !!R3.units[e]]; }''', S['eid'])
    ok(G0[0] - G0[1] == 1 and G0[2] is False, '부대가 사라지면 그 병사들의 묶음도 걷힌다(%d → %d)' % (G0[0], G0[1]))

    # ---------- 3. 여러 부대를 짜서 한꺼번에 출진 ----------
    print('3. 여러 부대를 짜서 한꺼번에 출진(45)')
    pg.evaluate('''(ids) => { ids.forEach(function (id) { var u = UMAP[id]; if (!u) return; u.off.forEach(function (k) { off(k).unit = null; off(k).acted = false; }); removeUnit(u); }); syncScene(); }''', S['ids'])      # 앞에서 쓴 부대를 거둔다(무장을 돌려놓는다)
    P0 = pg.evaluate('() => { ' + MK + ''' var A = facBases(G.player)[0]; boost(A); clearSel(); talkHide(); jumpTo(A.c, A.r, 1.3, 0.4, 80); return { n: G.units.length, ap: G.factions[G.player].ap, cost: AP.deploy, idle: idleOfficers(A).length, spots: deploySpots(A).length }; }''')
    settle(pg, 300)
    pg.evaluate('() => flowDeploy(facBases(G.player)[0])')
    dtap(pg, '#modal .rows .row', 0); dtap(pg, '#modal [data-a=next]')
    M1 = pg.evaluate('''() => { var m = document.querySelector('#modal .dlg-f [data-a=more]'), k = document.querySelector('#modal [data-a=ok]'), r = m.getBoundingClientRect(), kr = k.getBoundingClientRect(), pv = $('dpP').getBoundingClientRect();
      return { more: m.textContent, off: m.classList.contains('off'), ok: k.textContent, in: r.left >= 0 && r.right <= kr.left && r.bottom <= innerHeight, row: Math.abs(r.top - kr.top) < 2, pv: pv.bottom <= r.top + 1, dq: !!document.querySelector('#modal .note.dq') }; }''')
    B.shot(pg, '3_step2')
    ok(M1['more'] == '＋ 한 부대 더' and not M1['off'] and M1['ok'] == '출진' and M1['in'] and M1['row'] and M1['pv'] and not M1['dq'], '출진 창 ②의 아랫줄에 [＋ 한 부대 더] 단추가 [출진] 옆에 있다(스크롤하지 않아도 보인다 · 미리보기는 그 윗줄)')
    dtap(pg, '#modal [data-a=more]')
    pg.wait_for_function('() => !!MODAL && !!document.querySelector("#modal .note.dq")', timeout=8000)
    M2 = pg.evaluate('''() => { var q = document.querySelector('#modal .note.dq'), sd = document.querySelector('#modal [data-a=send]'), u = dqList()[0], o = u ? R3.units[u.id] : null;
      return { dq: q.textContent, send: sd ? sd.textContent : '', n: G.units.length, held: DQ.units.length, vis: o ? o.g.visible : null, ring: o ? o.ring.visible : null, ap: G.factions[G.player].ap, title: document.querySelector('#modal h2').textContent, id: u ? u.id : -1, name: u ? uName(u) : '', busy: UI.busy }; }''')
    print('    ', M2)
    B.shot(pg, '3_again')
    ok(M2['n'] == P0['n'] + 1 and M2['held'] == 1 and M2['vis'] is False and M2['ring'] is False and M2['ap'] == P0['ap'] - P0['cost'], '첫 부대는 짜였지만(행동력 −%d) 아직 지도에 보이지 않는다 — 성문 안에서 기다린다' % P0['cost'])
    ok('함께 나갈 부대 1' in M2['dq'] and M2['name'] in M2['dq'] and '짠 부대만 출진 (1)' in M2['send'] and '병과 · 무장' in M2['title'], '창이 남은 무장으로 다시 열리고, 함께 나갈 부대가 적혀 있다: %s' % M2['dq'])
    dtap(pg, '#modal .rows .row', 0); dtap(pg, '#modal [data-a=next]')
    pg.wait_for_timeout(500)
    M3 = pg.evaluate('''() => { var mk = [].slice.call(document.querySelectorAll('.mk.ex')).map(function (e) { return [e.className, e.textContent]; }); return { ok: document.querySelector('#modal [data-a=ok]').textContent, marks: mk }; }''')
    B.shot(pg, '3_step2b')
    held_mark = [m for m in M3['marks'] if '먼저 짠 부대' in m[1]]
    ok(M3['ok'] == '2부대 출진' and len(held_mark) == 1 and ' no' in held_mark[0][0], '둘째 부대의 ②: 단추는 [2부대 출진], 첫 부대가 설 칸은 "먼저 짠 부대"로 막혀 있다 %s' % held_mark)
    pg.evaluate('''(id) => { window._w4 = { walk: 0, busy: false }; var n = 0; (function f() { var o = R3.units[id]; if (o && o.g.visible && o.sol) _w4.walk = Math.max(_w4.walk, o.sol.mat.uniforms.uWalk.value); if (UI.busy) _w4.busy = true; if (n++ < 240) requestAnimationFrame(f); })(); }''', M2['id'])      # v0.41: 걸음은 짧다 — 화면 안에서 칸마다 적어 둔다(시험 기계가 느려도 놓치지 않게)
    dtap(pg, '#modal [data-a=ok]')
    pg.wait_for_timeout(120)
    M4 = pg.evaluate('''(id) => { var o = R3.units[id]; return { modal: !!MODAL, busy: UI.busy, vis: o.g.visible, anims: UI.anims.length, walk: o.sol.mat.uniforms.uWalk.value, held: DQ.units.length }; }''', M2['id'])
    settle(pg, 500); W4 = pg.evaluate('window._w4'); M4['busy'] = M4['busy'] or W4['busy']; M4['walk'] = max(M4['walk'], W4['walk'])
    M5 = pg.evaluate('''(id) => { var us = G.units.slice(-2), o1 = R3.units[us[0].id], o2 = R3.units[us[1].id]; return { n: G.units.length, vis: [o1.g.visible, o2.g.visible], wait: [!!o1.wait, !!o2.wait], anim: [o1.anim, o2.anim], walk: [o1.sol.mat.uniforms.uWalk.value, o2.sol.mat.uniforms.uWalk.value],
      sel: UI.sel ? UI.sel.id : -1, first: us[0].id, talk: $('talk').textContent, on: $('talk').classList.contains('on'), ap: G.factions[G.player].ap, names: [uName(us[0]), uName(us[1])] }; }''', M2['id'])
    print('    ', M4, M5)
    B.shot(pg, '3_out')
    ok(M4['busy'] and M4['vis'] and M4['walk'] == 1 and M4['held'] == 0 and not M4['modal'], '[2부대 출진]을 누르면 기다리던 부대도 함께 걸어 나온다')
    ok(M5['n'] == P0['n'] + 2 and M5['vis'] == [True, True] and M5['wait'] == [False, False] and M5['walk'] == [0, 0] and M5['ap'] == P0['ap'] - 2 * P0['cost'], '두 부대가 모두 성 밖에 섰다(행동력 −%d)' % (2 * P0['cost']))
    ok(M5['sel'] == M5['first'] and M5['first'] == M2['id'] and '2부대 출진' in M5['talk'] and all(n in M5['talk'] for n in M5['names']), '먼저 짠 부대가 골라지고, 한 줄로 알린다: %s' % M5['talk'][-40:])
    # 창을 닫아도 짜 둔 부대는 나간다 · [짠 부대만 출진]
    for how, sel in (('닫기(×)', '#modal [data-a=close]'), ('[짠 부대만 출진]', '#modal [data-a=send]')):
        pg.evaluate('() => { clearSel(); talkHide(); flowDeploy(facBases(G.player)[0]); }')
        dtap(pg, '#modal .rows .row', 0); dtap(pg, '#modal [data-a=next]'); dtap(pg, '#modal [data-a=more]')
        pg.wait_for_function('() => !!MODAL && !!document.querySelector("#modal .note.dq")', timeout=8000)
        hid = pg.evaluate('() => { var u = dqList()[0]; return [u.id, R3.units[u.id].g.visible]; }')
        dtap(pg, sel); settle(pg, 400)
        C = pg.evaluate('''(id) => { var o = R3.units[id]; return { modal: !!MODAL, vis: o.g.visible, wait: !!o.wait, held: DQ.units.length, sel: UI.sel ? UI.sel.id : -1, talk: $('talk').textContent }; }''', hid[0])
        ok(hid[1] is False and not C['modal'] and C['vis'] and not C['wait'] and C['held'] == 0 and C['sel'] == hid[0] and '출진' in C['talk'], '%s — 짜 둔 부대가 성문을 나선다(숨은 채로 남지 않는다)' % how)
    # 더 짤 수 없을 때
    D = pg.evaluate('''() => { var A = facBases(G.player)[0], os = idleOfficers(A); for (var i = 2; i < os.length; i++) os[i].acted = true; clearSel(); talkHide(); flowDeploy(A); return idleOfficers(A).length; }''')
    dtap(pg, '#modal .rows .row', 0); dtap(pg, '#modal [data-a=next]')
    d1 = pg.evaluate('() => document.querySelector("#modal [data-a=more]").classList.contains("off")')
    dtap(pg, '#modal [data-a=prev]'); dtap(pg, '#modal .rows .row', 1); dtap(pg, '#modal [data-a=next]')
    n1 = pg.evaluate('() => G.units.length')
    d2 = pg.evaluate('() => document.querySelector("#modal [data-a=more]").classList.contains("off")')
    dtap(pg, '#modal [data-a=more]'); pg.wait_for_timeout(200)
    d3 = pg.evaluate('() => [G.units.length, !!MODAL, $("toast").textContent, DQ.units.length]')
    pg.evaluate('() => { closeDialog(); baseOfficers(facBases(G.player)[0]).forEach(function (o) { o.acted = false; }); }')
    ok(D == 2 and d1 is False and d2 is True and d3[0] == n1 and d3[1] and d3[3] == 0 and '쉬는 무장이 더 없습니다' in d3[2], '쉬는 무장을 다 골랐으면 [＋ 한 부대 더]는 흐리고, 눌러도 까닭만 알린다: %s' % d3[2])

    # ---------- 4. 수송대의 길 ----------
    print('4. 수송대가 남의 성 옆을 지날 때(57)')
    X = pg.evaluate('() => { ' + FIELD + MK + ''' var A = facBases(G.player)[0]; boost(A); clearSel(); talkHide();
      var E = G.bases.filter(function (b) { return b.owner >= 0 && b.owner !== G.player; }).sort(function (x, y) { return hdist(x.c, x.r, A.c, A.r) - hdist(y.c, y.r, A.c, A.r); })[0], best = null;
      /* 내 부대를 세울 칸: 남의 성에서 2칸 안이고, 수송대가 가서 설 칸(그 부대의 옆 칸 가운데 내 성에서 가장 가까운 빈 칸 — destPick 의 goal 과 같은 셈)도 2칸 안인 곳 */
      for (var dc = -2; dc <= 2 && !best; dc++) for (var dr = -2; dr <= 2 && !best; dr++) { var c = E.c + dc, r = E.r + dr; if (!inMap(c, r)) continue; var hd = hdist(c, r, E.c, E.r); if (hd < 1 || hd > 2) continue; var k = K(c, r); if (TCH[k] !== 112 || UAT[k] || BAT[k] !== undefined || PAT[k]) continue;
        var g = null, gd = 1e9; nbrs(c, r).forEach(function (n) { var nk = K(n[0], n[1]), tt = terr(n[0], n[1]); if (tt === 'm' || tt === 's' || tt === 'x' || UAT[nk] || BAT[nk] !== undefined) return; var d = hdist(n[0], n[1], A.c, A.r); if (d < gd) { gd = d; g = n; } });
        if (g && hdist(g[0], g[1], E.c, E.r) <= 2) best = [c, r]; }
      var F = field(13, 10), near = mk(A, 'spear', 5000, best[0], best[1]), far = mk(A, 'spear', 5000, F[0] + 6, F[1] + 9);
      syncScene(); return { E: E.n, near: near, far: far, at: best, dist: hdist(E.c, E.r, A.c, A.r) }; }''')
    pg.evaluate('() => flowTransport(facBases(G.player)[0])')
    dtap(pg, '#modal [data-a=next]'); dtap(pg, '#modal [data-a=next]')
    pg.wait_for_timeout(600)
    Y = pg.evaluate('''([near, far]) => { function row(id) { var e = document.querySelector('#modal .row[data-v="u' + id + '"]'); if (!e) return null; var s = e.querySelector('.rt small.bad'), r = e.getBoundingClientRect(); return [s ? s.textContent : '', e.querySelector('.rt b').textContent, r.right <= innerWidth && e.scrollWidth <= e.clientWidth + 1]; }
      return { near: row(near), far: row(far) }; }''', [X['near'], X['far']])
    print('    ', X, Y)
    pg.locator('#modal .row[data-v="u%d"]' % X['near']).scroll_into_view_if_needed(); pg.wait_for_timeout(200); B.shot(pg, '4_rows')
    ok(Y['near'] and Y['near'][0] == X['E'] + ' 옆을 지남' and Y['near'][2], '%s 바로 곁에 선 내 부대로 가는 길(가서 설 칸이 그 성에서 2칸 안)에는 "%s"이 붙는다' % (X['E'], Y['near'][0] if Y['near'] else ''))
    ok(Y['far'] and Y['far'][0] == '', '남의 성에서 먼 부대로 가는 길에는 붙지 않는다(%s)' % (Y['far'][1] if Y['far'] else ''))
    dtap(pg, '#modal .row[data-v="u%d"]' % X['near']); dtap(pg, '#modal [data-a=ok]')
    pg.wait_for_timeout(200)
    tk = pg.evaluate('() => $("talk").textContent')
    settle(pg, 300)
    ok('수송대 출발' in tk and ('적 성 옆을 지납니다(%s)' % X['E']) in tk, '떠날 때 한 줄로 알린다: %s' % tk[-44:])

def anim(pg):
    B.start(pg, 0); pg.wait_for_timeout(700)
    pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); clearSel(); HOME.open = false; }''')
    S = pg.evaluate('() => { ' + FIELD + MK + ''' var F = field(13, 10), c0 = F[0], r0 = F[1], A = facBases(G.player)[0], E = foe();
      var own = { sword: mk(A, 'sword', 20000, c0 + 1, r0 + 1), bow: mk(A, 'bow', 20000, c0 + 1, r0 + 3), cav: mk(A, 'cav', 30000, c0 + 6, r0 + 1), spear: mk(A, 'spear', 8000, c0 + 4, r0 + 5) };
      var en = { e0: mk(E, 'spear', 12000, c0 + 2, r0 + 1), e1: mk(E, 'spear', 12000, c0 + 3, r0 + 3), e2: mk(E, 'sword', 12000, c0 + 7, r0 + 1) };
      clearSel(); syncScene(); requestDraw();
      var st = document.createElement('style'); st.textContent = '#sheet, #hud, #bar, #mini, #ret, #talk, #toast, #banner { display: none !important; }'; document.head.appendChild(st);
      return { own: own, en: en, c0: c0, r0: r0 }; }''')
    pg.wait_for_function('() => UI.anims.length === 0', timeout=20000); pg.wait_for_timeout(700)
    # 손으로 넘기는 시계: 연출은 모두 anim() 의 시각(performance.now · requestAnimationFrame 의 인자)으로 돈다
    pg.evaluate('''() => { window.__VT = performance.now(); window.__FR = 0; var raf0 = window.requestAnimationFrame.bind(window);
      performance.now = function () { return window.__VT; };
      window.requestAnimationFrame = function (cb) { return raf0(function () { window.__FR++; cb(window.__VT); }); }; }''')
    def step(ms):
        f0 = pg.evaluate('(d) => { window.__VT += d; UI.render = true; return window.__FR; }', ms)
        pg.wait_for_function('(f) => window.__FR >= f + 2', arg=f0, timeout=20000)
    def look(c, r, z=2.2):
        pg.evaluate('([c, r, z]) => { jumpTo(c, r, z, 0.5, 100); }', [c, r, z])
        for _ in range(4): step(60)
    c0, r0, own, en = S['c0'], S['r0'], S['own'], S['en']
    MOVE = '''([id, dc, n]) => { var u = UMAP[id], p = [], i; for (i = 1; i <= n; i++) p.push(K(u.c + dc * i, u.r)); window.__mv = 0; var from = [u.c, u.r]; placeUnit(u, u.c + dc * n, u.r);
      animMove({ id: u.id, type: u.type }, from, p, function () { window.__mv = 1; }); return 1; }'''
    STATE = '''(id) => { var o = R3.units[id], p = o.g.position, U = o.sol.mat.uniforms; return { walk: U.uWalk.value, frame: U.uFrame.value, flip: U.uFlip.value, face: o.face, hop: Math.abs(p.y - groundY(p.x, p.z)), form: o.sol.form, morph: !!o.sol.morphing, x: p.x, sp: o.sp.visible }; }'''
    # ---------- 5. 걷는 모습 ----------
    print('5. 걷는 모습(21)')
    sp = own['spear']
    x0 = pg.evaluate(STATE, sp)
    pg.evaluate(MOVE, [sp, 1, 3]); step(120); m1 = pg.evaluate(STATE, sp); step(160); m2 = pg.evaluate(STATE, sp)
    k = 0
    while not pg.evaluate('() => window.__mv === 1') and k < 100: step(80); k += 1
    step(80); m3 = pg.evaluate(STATE, sp)
    print('    ', m1, m3)
    ok(m1['walk'] == 1 and m2['walk'] == 1 and m1['hop'] < 0.01 and m2['hop'] < 0.01 and m2['x'] > m1['x'] > x0['x'] and m1['flip'] == 1, '움직이는 동안 병사들이 걷는다(걷는 그림) — 부대가 통째로 뛰어오르지 않고(높이 %.3f) 오른쪽을 본다' % max(m1['hop'], m2['hop']))
    ok(m3['walk'] == 0 and m3['frame'] == 0 and m3['sp'] is False, '멈추면 서 있는 그림으로 돌아온다')
    # 걷는 그림 두 장이 번갈아 나온다: 서 있을 때는 그림이 그대로, 걸을 때는 한 박자 뒤가 다르고 두 박자 뒤가 같다
    u = pg.evaluate('(id) => { var u = UMAP[id]; return [u.c, u.r, R3.units[id].sol.mat.uniforms.uStep.value.x]; }', sp)
    look(u[0], u[1]); x, y = B.hexpos(pg, u[0], u[1]); clip = {'x': x - 80, 'y': y - 110, 'width': 160, 'height': 110}; beat = 1000.0 / u[2]
    a0 = grab(pg, clip); step(beat); a1 = grab(pg, clip)                 # v0.41: 네 박자(뻗음 · 모음 · 뻗음 · 모음)로 걷는다
    pg.evaluate('(id) => solWalk(R3.units[id], true)', sp); step(1)
    b0 = grab(pg, clip); step(beat); b1 = grab(pg, clip); step(beat * 3); b2 = grab(pg, clip)
    pg.evaluate('(id) => solWalk(R3.units[id], false)', sp); step(1)
    b0.save(os.path.join(B.SHOTS, '5_walk_a.png')); b1.save(os.path.join(B.SHOTS, '5_walk_b.png'))
    d = [differ(a0, a1), differ(b0, b1), differ(b0, b2), differ(a0, b0)]
    print('    다른 화소:', d)
    ok(d[0] == 0 and d[1] > 400 and d[2] < d[1] * 0.05 and d[3] > 400, '서 있을 때는 그림이 그대로(%d) · 걸을 때는 한 박자 뒤가 다르고(%d 화소) 네 박자 뒤는 같다(%d) — 두 발을 모았다 벌리며 걷는다' % (d[0], d[1], d[2]))
    # 왼쪽으로 가면 왼쪽을 본다
    pg.evaluate(MOVE, [sp, -1, 2]); step(150); l1 = pg.evaluate(STATE, sp)
    k = 0
    while not pg.evaluate('() => window.__mv === 1') and k < 100: step(80); k += 1
    step(80); l2 = pg.evaluate(STATE, sp)
    ok(l1['flip'] == -1 and l1['face'] == -1 and l1['walk'] == 1 and l2['flip'] == -1 and l2['walk'] == 0, '왼쪽으로 가면 병사들이 왼쪽을 본다')

    # ---------- 6. 공격 대형 ----------
    print('6. 공격 대형(30)')
    ATK = '''([a, e]) => { var u = UMAP[a], d = UMAP[e]; u.done = false; var res = unitAttack(u, { kind: 'unit', u: d, c: d.c, r: d.r }); window.__mv = 0; if (!res.ok) return res.msg; UI.busy = true;
      animAct(res, function () { UI.busy = false; window.__mv = 1; syncScene(); requestDraw(); }); return 1; }'''
    SHAPE = '''(id) => { var o = R3.units[id], S = o.sol, U = S.mat.uniforms, d = S.dir || [1, 0], al = S.pos.map(function (p) { return p[0] * d[0] + p[1] * d[1]; }), ac = S.pos.map(function (p) { return -p[0] * d[1] + p[1] * d[0]; });
      function rng(a) { return Math.max.apply(null, a) - Math.min.apply(null, a); }
      var s = al.slice().sort(function (p, q) { return q - p; }), ranks = [], n = 1; for (var i = 1; i < s.length; i++) { if (s[i - 1] - s[i] > 0.15) { ranks.push(n); n = 1; } else n++; } ranks.push(n);
      return { form: S.form, morph: !!S.morphing, frame: U.uFrame.value, walk: U.uWalk.value, along: rng(al), across: rng(ac), ranks: ranks, dir: S.dir, flip: U.uFlip.value }; }'''
    def fight(a, e, name):
        look(*pg.evaluate('(id) => [UMAP[id].c + 0.5, UMAP[id].r]', a))
        r = pg.evaluate(ATK, [a, e]); log = []; k = 0
        while not pg.evaluate('() => window.__mv === 1') and k < 200:
            step(40); log.append(pg.evaluate(SHAPE, a)); k += 1
            if k in (8, 14): B.shot(pg, '6_%s_%d' % (name, k), 0)
        for _ in range(10): step(60)
        return r, log, pg.evaluate(SHAPE, a)
    r, log, end = fight(own['sword'], en['e0'], 'sword')
    hit = [s for s in log if s['form'] == 'atk' and not s['morph'] and s['frame'] == 3]
    print('    검병', r, len(log), hit[0] if hit else None, end)
    ok(r == 1 and log[0]['form'] == 'atk' and log[0]['morph'] and log[0]['walk'] == 1, '치기 전에 대형을 갖춘다 — 병사들이 걸어서 제자리를 찾는다')
    ok(len(hit) >= 3 and hit[0]['across'] > hit[0]['along'] * 1.5 and hit[0]['walk'] == 0, '검병은 적을 보고 옆으로 늘어선다(옆 %.2f · 앞뒤 %.2f) · 칠 때는 공격하는 그림' % ((hit[0]['across'], hit[0]['along']) if hit else (0, 0)))
    ok(end['form'] == 'march' and end['frame'] == 0 and end['walk'] == 0 and not end['morph'], '싸움이 끝나면 행군 줄로 돌아가 선다')
    r, log, end = fight(own['cav'], en['e2'], 'cav')
    hit = [s for s in log if s['form'] == 'atk' and not s['morph'] and s['frame'] == 3]
    print('    기병', r, len(log), hit[0] if hit else None)
    ok(r == 1 and len(hit) >= 3 and hit[0]['ranks'][:3] == [1, 2, 3], '기병은 쐐기 꼴로 달려든다(앞에서부터 %s기)' % (hit[0]['ranks'] if hit else None))
    ok(end['form'] == 'march' and end['frame'] == 0 and end['walk'] == 0, '기병도 싸움 뒤 행군 줄로 돌아간다')

    # ---------- 7. 화살 ----------
    print('7. 화살(29)')
    ARW = '''() => { var t = fxTex('arrow'), out = []; for (var i = 0; i < FX.live.length; i++) { var s = FX.live[i]; if (s.material.map === t) out.push([s.uuid.slice(0, 6), s.scale.x, s.scale.y, s.position.y - groundY(s.position.x, s.position.z), s.material.opacity, s.position.x, s.position.z]); } return out; }'''
    look(*pg.evaluate('(id) => [UMAP[id].c + 1, UMAP[id].r]', own['bow']))
    src = pg.evaluate('(id) => { var o = R3.units[id]; return [o.g.position.x, o.g.position.z]; }', own['bow'])
    r = pg.evaluate(ATK, [own['bow'], en['e1']]); seen = {}; first = {}; mx = 0; hi = 0; wmax = 0; lens = []; k = 0; bshape = None
    while not pg.evaluate('() => window.__mv === 1') and k < 200:
        step(40); k += 1; A = pg.evaluate(ARW); mx = max(mx, len(A))
        sh = pg.evaluate(SHAPE, own['bow'])
        if sh['form'] == 'atk' and not sh['morph'] and sh['frame'] == 3 and bshape is None: bshape = sh
        for a in A:
            if a[0] not in first: first[a[0]] = (a[5] - src[0], a[6] - src[1])
            seen[a[0]] = max(seen.get(a[0], 0), a[3]); wmax = max(wmax, a[1]); hi = max(hi, a[3])
        if k in (10, 14, 18): B.shot(pg, '7_bow_%d' % k, 0)
    for _ in range(14): step(60)
    left = len(pg.evaluate(ARW)); K0 = pg.evaluate('() => [VOLLEY.w, VOLLEY.h, VOLLEY.many, SOL_H, UNIT_W]')
    spread = max(abs(v[0]) for v in first.values()) if first else 0
    print('    ', r, '화살', len(seen), '한꺼번에', mx, '높이 %.2f' % hi, '길이 %.2f' % wmax, K0, '대형', bshape and bshape['ranks'], '쏘는 자리의 퍼짐 %.2f' % spread)
    ok(r == 1 and K0[0] <= K0[3] and wmax <= K0[0] + 1e-6 and K0[0] < K0[4] * 0.3, '화살은 병사 한 명의 크기다(길이 %.2f — 병사의 키 %.2f, 부대 폭 %.1f. 0.28 까지는 1.9)' % (K0[0], K0[3], K0[4]))
    ok(len(seen) >= 12 and mx >= 6, '작은 화살 여러 발(%d발 — 한꺼번에 떠 있는 것은 %d발까지)' % (len(seen), mx))
    ok(hi >= 1.0 and sum(1 for v in seen.values() if v >= 0.8) >= len(seen) * 0.8, '포물선으로 솟았다 떨어진다(가장 높이 %.2f)' % hi)
    ok(spread >= 0.15, '부대 한가운데가 아니라 병사들이 선 자리에서 쏜다(쏘는 자리의 좌우 퍼짐 %.2f)' % spread)
    ok(left == 0, '꽂힌 화살은 잠깐 남았다가 걷힌다(남은 것 %d)' % left)
    ok(bshape is not None and len(bshape['ranks']) <= 3 and bshape['across'] > bshape['along'], '노병은 얇게(%s줄) 늘어서서 쏜다' % (len(bshape['ranks']) if bshape else '-'))
    fin = pg.evaluate('''(ids) => ids.map(function (id) { var o = R3.units[id]; return [o.sol.form, o.sol.mat.uniforms.uFrame.value, o.sol.mat.uniforms.uWalk.value, o.sp.visible, o.dim === true, o.sol.mat.uniforms.uWash.value]; })''', [own['sword'], own['cav'], own['bow']])
    ok(all(f[:4] == ['march', 0, 0, False] and f[4] and f[5] == 0.5 for f in fin), '싸운 세 부대 모두 서 있는 그림 · 행군 줄로 끝났고, 행동을 마친 빛으로 바랬다')

def small(pg):
    print('8. 작은 화면(360 × 640)')
    B.start(pg, 0); pg.wait_for_timeout(700)
    pg.evaluate('''() => { if (MODAL) closeDialog(); talkHide(); clearSel(); HOME.open = false; }''')
    Z = pg.evaluate('() => { ' + MK + ''' var A = facBases(G.player)[0]; boost(A); jumpTo(A.c, A.r, 1.3, 0.4, 80); var n = 0, bad = 0; for (var id in R3.units) { n++; var o = R3.units[id]; if (!o.sol || o.sp.visible) bad++; } return [n, bad, G.units.length]; }''')
    settle(pg, 300)
    pg.evaluate('() => flowDeploy(facBases(G.player)[0])')
    dtap(pg, '#modal .rows .row', 0); dtap(pg, '#modal [data-a=next]')
    q1 = pg.evaluate('''() => { var f = document.querySelector('#modal .dlg-f'), ch = [].slice.call(f.querySelectorAll('.btn')).map(function (e) { var r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.height), e.scrollWidth <= e.clientWidth + 1]; });
      var pv = $('dpP').getBoundingClientRect(); return [ch.every(function (c) { return c[0] >= 0 && c[1] <= innerWidth && c[4]; }) && ch[0][1] <= ch[1][0] && ch[1][1] <= ch[2][0] && ch[0][2] === ch[2][2], f.scrollWidth <= f.clientWidth + 1, Math.round(f.getBoundingClientRect().height), ch, Math.round(pv.height)]; }''')
    B.shot(pg, '8_small_step2')
    dtap(pg, '#modal [data-a=more]')
    pg.wait_for_function('() => !!MODAL && !!document.querySelector("#modal .note.dq")', timeout=8000)
    q2 = pg.evaluate('''() => { var q = document.querySelector('#modal .note.dq').getBoundingClientRect(), f = document.querySelector('#modal .dlg-f'), ch = [].slice.call(f.children).map(function (e) { var r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.height)]; });
      return { dq: q.left >= 0 && q.right <= innerWidth, foot: ch, fw: [f.scrollWidth, f.clientWidth], iw: innerWidth }; }''')
    B.shot(pg, '8_small_again')
    print('    ', q1, q2)
    ok(q1[0] and q1[1] and q1[2] <= 112 and q1[4] <= 40, '②의 아랫줄: 단추 셋([‹ 무장][＋ 한 부대 더][출진])이 한 줄에 겹치지 않고 들고, 미리보기는 그 윗줄(아랫줄 높이 %d) %s' % (q1[2], q1[3]))
    ok(q2['dq'] and all(c[0] >= 0 and c[1] <= q2['iw'] for c in q2['foot']) and q2['fw'][0] <= q2['fw'][1] + 1, '다시 열린 창의 아랫줄(짠 부대만 출진 · 미리보기 · 다음)이 화면 안에 든다 %s' % q2['foot'])
    dtap(pg, '#modal [data-a=send]'); settle(pg, 300)
    ok(pg.evaluate('() => DQ.units.length === 0 && !MODAL && G.units.length') == Z[2] + 1, '[짠 부대만 출진]으로 그 부대만 나간다')
    V = pg.evaluate('''() => { var n = 0, bad = 0; for (var id in R3.units) { n++; var o = R3.units[id]; if (!o.sol || o.sp.visible || !o.g.visible) bad++; } return [n, bad]; }''')
    B.shot(pg, '8_small_out')
    ok(V[0] >= 1 and V[1] == 0, '작은 화면에서도 나온 부대(%d)가 병사들로 그려진다' % V[0])

B.run(steps, 393, 852, 2)
B.run(anim, 393, 852, 2)
B.run(small, 360, 640, 2)
errs = [e for e in B.errors if 'ReadPixels' not in e and 'ERR_FILE' not in e and 'GPU stall' not in e]
print('오류 기록:', errs[:6])
ok(not errs, '오류 · 경고 기록이 없다(%d건)' % len(errs))
print('\nd46: %d fail' % len(fails))
for f in fails: print('  ✗', f)
sys.exit(1 if fails else 0)
