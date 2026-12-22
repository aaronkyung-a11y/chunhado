# v0.42 — 화면 조작으로 확인: 일기토 · 설전의 무대(92)
#   (12-18 17:07) "일기토와 설전 그래픽의 완성도를 높이고 실제로 싸우는 애니메이션이 들어가면 좋겠다."
#   1 그림 — 움직이는 그림 묶음이 와서 두 사람이 달려 들어온다 · 누가 어떤 모습인가 · 세력의 빛
#   2 일기토 한 판 — 수마다 두 사람의 동작 · 부딪친 순간에 숫자가 준다 · 쓰러지면 말에서 떨어지고 화면이 따라간다 · 결과가 화면 안
#   3 설전 한 판   4 맡기기(달려 들어오는 동안에도) · 지켜보는 판의 건너뛰기   5 그림을 받지 못해도 끝까지   6 좁은 화면 · 그리는 데 드는 시간
#   python3 tests/d60.py          찍은 그림은 tests/shots60/
import sys, os, http.server, threading, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots60'); os.makedirs(B.SHOTS, exist_ok=True)
DIST = os.path.join(B.ROOT, '..', 'dist')
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=DIST, **k)
    def log_message(self, *a): pass
sv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=sv.serve_forever, daemon=True).start()
B.URL = 'http://127.0.0.1:%d/offline.html' % sv.server_address[1]          # 주소로 열어야 그림의 화소를 읽어 세력의 빛으로 물들일 수 있다
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + m)
    if not c: fails.append(m)
OPEN = '''([kind, a, d, human, hpD]) => { function who(n) { return G.officers.filter(function (o) { return o.n === n; })[0]; } window._out = null; window._sx = []; if (!window._sfx) { window._sfx = sfx; sfx = function (k) { _sx.push(k); return _sfx(k); }; }
  var S = duelNew(kind, who(a), who(d), hpD ? { hpD: hpD } : {}); window._S = S; duelOpen(S, human, { sub: '시험', onEnd: function () { return '<p>결과</p>'; } }, function () { window._out = true; }); return true; }'''
ST = '''() => { if (!DU || !DFX) return null; function A(s) { var q = DFX[s]; return { skin: q.skin, clip: q.clip, x: +q.x.toFixed(3), src: !!q.src, cv: !!(q.src && q.src.getContext), st: q.img.st }; }
  return { a: A('a'), d: A('d'), bg: DFX.bg.st, cam: [+DFX.cam.x.toFixed(2), +DFX.cam.z.toFixed(2)], hp: [+$('duHa').textContent, +$('duHd').textContent], S: [DU.S.a.hp, DU.S.d.hp], busy: DU.busy, ended: DU.ended, r: DU.S.round, over: DU.S.over, ko: DU.S.ko, win: DU.S.win }; }'''
def beat(pg):
    return pg.evaluate('''() => { var K = DUEL_KIND[DU.S.kind], p = DU.S.plan[DU.human === 'a' ? 'd' : 'a'], m = K.order.filter(function (q) { return K.moves[q].beats === p; })[0]; document.querySelector('#duel [data-m=' + m + ']').click(); return [m, p]; }''')
def ready(pg): pg.wait_for_function('DU && (DU.ended || !DU.busy)', timeout=20000)
def lit(pg):                                                                  # 무대에 그려진 짙은 화소의 몫(사람 · 말의 먹)
    return pg.evaluate('''() => { var c = document.createElement('canvas'); c.width = 60; c.height = 50; var x = c.getContext('2d'); x.drawImage(DFX.cv, 0, 0, 60, 50); var p = x.getImageData(0, 0, 60, 50).data, n = 0; for (var i = 0; i < p.length; i += 4) if (p[i] + p[i + 1] + p[i + 2] < 240) n++; return n / 3000; }''')
def reload(pg): pg.reload(); pg.wait_for_function('window.R3 && R3.ready', timeout=60000); pg.wait_for_timeout(600)
def steps(pg):
    pg.evaluate('newGame(0, 42); saveGame();'); reload(pg); B.tapsel(pg, '#tCont'); pg.wait_for_timeout(1200); pg.evaluate('closeDialog(); talkHide(); clearSel();')
    print('1. 그림')
    k = pg.evaluate('''() => { function w(n) { return G.officers.filter(function (o) { return o.n === n; })[0]; } var o = {}; ['관우', '장비', '여포', '조운', '하후돈', '초선', '손책', '유비', '순욱'].forEach(function (n) { var p = w(n); o[n] = p ? [dfxSkin(p, 'duel'), dfxSkin(p, 'talk')] : null; }); return o; }''')
    print('     ', k)
    ok([k[n][0] for n in ('관우', '장비', '여포', '조운')] == ['guanyu', 'zhangfei', 'lubu', 'zhaoyun'] and k['초선'] == ['lady', 'tlady'] and k['유비'][0] == 'sword' and k['순욱'] == ['sword', 'sage'] and k['하후돈'][0] in ('spear', 'glaive') and k['하후돈'][1] == 'tlord', '관우 · 장비 · 여포 · 조운은 제 모습, 나머지는 네 갈래(창 · 대도 · 검 · 여장)')
    art = pg.evaluate('''() => { var o = { n: 0, bad: [] }; Object.keys(DUEL_ART.sets).forEach(function (s) { var S = DUEL_ART.sets[s], want = s === 'sage' || s === 'tlord' || s === 'tlady' ? ['idle', 'say1', 'say2', 'hit', 'fall'] : ['idle', 'run', 'atk', 'sp', 'def', 'hit', 'fall']; o.n++; want.forEach(function (c) { var q = S.clips[c]; if (!q || !q.f.length || !(q.ms > 0) || (q.hit !== undefined && q.hit >= q.f.length)) o.bad.push(s + '.' + c); }); }); return o; }''')
    ok(art['n'] == 11 and not art['bad'], '차림표: 열한 벌 모두 동작이 빠짐없다 %s' % art['bad'])
    pg.evaluate(OPEN, ['duel', '관우', '여포', 'a', 0]); pg.wait_for_timeout(120)
    pg.wait_for_function('DFX && DFX.begun', timeout=9000); pg.wait_for_timeout(350); s0 = pg.evaluate(ST); B.shot(pg, 'a1_enter', 0); ready(pg); pg.wait_for_function("DFX.a.clip === 'idle' && DFX.d.clip === 'idle' && Math.abs(DFX.a.x - 0.2) < 0.01 && Math.abs(DFX.d.x - 0.8) < 0.01", timeout=3000); s1 = pg.evaluate(ST); pg.wait_for_timeout(300)      # 기계가 바쁘면 단추가 열린 뒤에 마지막 칸이 그려진다
    ok(s0['a']['clip'] == 'run' and s0['d']['clip'] == 'run' and s0['a']['x'] < 0.2 and s0['d']['x'] > 0.8 and s0['bg'] == 1 and s0['a']['src'] and s0['d']['src'], '두 사람이 양쪽 끝에서 말을 달려 들어온다 %s · %s' % (s0['a'], s0['d']))
    ok(s1['a']['clip'] == 'idle' and abs(s1['a']['x'] - 0.2) < 0.02 and abs(s1['d']['x'] - 0.8) < 0.02 and lit(pg) > 0.04, '마주 선다 · 무대에 사람과 말이 그려져 있다(짙은 화소 %.0f%%) %s · %s' % (lit(pg) * 100, s1['a'], s1['d']))
    pg.evaluate('duClose()')
    pg.evaluate(OPEN, ['duel', '하후돈', '초선', 'a', 0]); ready(pg); s2 = pg.evaluate(ST)
    tint = pg.evaluate('''() => { var c = DFX.a.src, x = c.getContext('2d'), f = DFX.a.set.clips.idle.f[0], p = x.getImageData(f[0], f[1], f[2], f[3]).data, red = 0, col = 0, n = parseInt(DFX.a.col.slice(1), 16), C = [n >> 16, n >> 8 & 255, n & 255], hi = C.indexOf(Math.max.apply(null, C)); for (var i = 0; i < p.length; i += 4) { if (p[i + 3] < 100) continue; if (p[i] - p[i + 1] > 60 && p[i] - p[i + 2] > 60) red++; var q = [p[i], p[i + 1], p[i + 2]]; if (Math.max.apply(null, q) - Math.min.apply(null, q) > 40 && q.indexOf(Math.max.apply(null, q)) === hi) col++; } return { col: DFX.a.col, red: red, n: col }; }''')
    ok(s2['a']['cv'] and tint['n'] > 40 and (tint['red'] < tint['n'] / 4 or tint['col'].lower().startswith('#b') or tint['col'].lower().startswith('#c')), '투구의 술 · 망토가 그 세력의 빛이다(%s — 그 빛의 화소 %d · 남은 붉은 화소 %d)' % (tint['col'], tint['n'], tint['red']))
    B.shot(pg, 'a2_faction', 100); pg.evaluate('duClose()')

    print('2. 일기토 한 판')
    pg.evaluate(OPEN, ['duel', '관우', '여포', 'a', 52]); ready(pg); B.shot(pg, 'b1_stand', 100); n = 0; saw = set(); last = None
    while n < 6 and not pg.evaluate('DU.ended'):
        before = pg.evaluate(ST); mv = beat(pg); n += 1; got = None
        for i in range(90):
            q = pg.evaluate(ST)
            if q is None: break
            saw.add('a.' + q['a']['clip']); saw.add('d.' + q['d']['clip'])
            if got is None and q['hp'] != before['hp']: got = i
            if i == 14: B.shot(pg, 'b2_clash%d' % n, 0)
            if not q['busy'] or q['ended']: break
            pg.wait_for_timeout(40)
        last = pg.evaluate(ST); ok(last['hp'] == [max(0, v) for v in last['S']] and last['hp'] != before['hp'], '%d합 %s 대 %s: 숫자가 준다 %s → %s' % (n, mv[0], mv[1], before['hp'], last['hp']))
    pg.wait_for_timeout(500); last = pg.evaluate(ST); print('     ', sorted(saw))
    ok({'a.run', 'd.run', 'a.def', 'd.def', 'a.atk', 'd.atk', 'd.hit'} <= saw or {'a.run', 'a.def', 'a.atk', 'd.fall'} <= saw, '달리고 · 막고 · 치고 · 맞는 동작이 모두 나왔다')
    ok(last['ended'] and last['win'] == 'a' and last['ko'] and last['d']['clip'] == 'fall' and last['cam'][0] > 0.55, '쓰러지면 말에서 떨어져 눕고, 화면이 그쪽으로 옮겨 간다 %s' % last['cam'])
    r = pg.evaluate('''() => { var b = document.querySelector('#duRes .btn').getBoundingClientRect(), s = $('duStage').getBoundingClientRect(), c = $('duRes').getBoundingClientRect(); return { b: Math.round(b.bottom), h: innerHeight, over: s.bottom > c.top + 1, gap: Math.round(c.top - s.bottom), sw: document.documentElement.scrollWidth <= innerWidth }; }''')
    ok(r['b'] <= r['h'] and not r['over'] and r['gap'] < 40 and r['sw'], '결과가 무대 바로 아래, 화면 안에 선다 %s' % r); B.shot(pg, 'b3_end', 500)
    pg.evaluate('duClose()'); pg.wait_for_timeout(200); ok(pg.evaluate('!DU && !DFX && !$("duCv") && window._out === true && !UI.busy'), '닫으면 무대도 치운다')

    print('3. 설전 한 판')
    pg.evaluate(OPEN, ['talk', '순욱', '하후돈', 'a', 60]); ready(pg); B.shot(pg, 'c1_stand', 200); saw = set(); words = 0; n = 0
    while n < 6 and not pg.evaluate('DU.ended'):
        beat(pg); n += 1
        for i in range(80):
            q = pg.evaluate('() => DFX && DU ? [DFX.a.clip, DFX.d.clip, DFX.words.length, DU.busy, DU.ended] : null')
            if q is None: break
            saw |= {'a.' + q[0], 'd.' + q[1]}; words = max(words, q[2])
            if i == 11 and n == 1: B.shot(pg, 'c2_words', 0)
            if not q[3] or q[4]: break
            pg.wait_for_timeout(40)
    pg.wait_for_timeout(500); last = pg.evaluate(ST); B.shot(pg, 'c3_end', 400)
    ok(words == 2 and {'d.hit', 'd.fall'} & saw and ({'a.say1', 'a.say2'} & saw) and last['win'] == 'a' and (last['d']['clip'] == 'fall' or not last['ko']), '글자 둘이 날아가 부딪치고, 진 쪽이 물러선다 · 말문이 막히면 주저앉는다 %s' % sorted(saw)); pg.evaluate('duClose()')

    print('4. 맡기기 · 건너뛰기')
    pg.evaluate(OPEN, ['duel', '조운', '장비', 'd', 0]); pg.wait_for_timeout(200); pg.evaluate('document.querySelector("#duel [data-x=auto]").click()'); h = pg.evaluate('$("duHint").innerText'); pg.wait_for_function('DU && DU.ended', timeout=30000)
    ok('맡겼습니다' in h and pg.evaluate('DU.S.over && DU.S.log.length >= 1'), '달려 들어오는 동안 맡겨도 첫 합부터 알아서 겨룬다(%d합)' % pg.evaluate('DU.S.log.length')); pg.evaluate('duClose()')
    rec = pg.evaluate('''() => { function who(n) { return G.officers.filter(function (o) { return o.n === n; })[0]; } var S = duelAuto(duelNew('duel', who('관우'), who('하후돈'))); window._rec = duelRecOf(S); window._done = 0; duelReplay(_rec, { sub: '다시', out: '', autoClose: 1500 }, function () { window._done = 1; }); return { n: S.log.length, win: S.win, hp: [S.log[S.log.length - 1].hpA, S.log[S.log.length - 1].hpD] }; }''')
    pg.wait_for_timeout(1500); b = pg.evaluate('!!document.querySelector("#duel [data-x=skip]")'); pg.evaluate('document.querySelector("#duel [data-x=skip]").click()'); pg.wait_for_timeout(250); e = pg.evaluate('({ e: DU.ended, hp: [+$("duHa").textContent, +$("duHd").textContent], n: document.querySelectorAll("#duLogL li").length, win: DU.S.win })'); B.shot(pg, 'd1_skipped', 200)
    ok(b and e['e'] and e['win'] == rec['win'] and e['hp'] == rec['hp'] and e['n'] == rec['n'], '지켜보는 판: [건너뛰기]를 누르면 바로 끝 — 적힌 결과 그대로(%d합 · %s)' % (e['n'], e['hp']))
    pg.wait_for_function('window._done === 1', timeout=8000); ok(True, '잠시 뒤 저절로 닫힌다'); pg.wait_for_timeout(1500); ok(pg.evaluate('!DU && !DFX'), '건너뛴 뒤에 남은 예약이 판을 다시 건드리지 않는다')

    print('5. 그림을 받지 못할 때')
    pg.route('**/duel/*', lambda rt: rt.abort()); pg.evaluate('DFX_IMG = {}'); pg.evaluate(OPEN, ['duel', '관우', '여포', 'a', 14]); ready(pg); s5 = pg.evaluate(ST); B.shot(pg, 'e1_card', 200); m = 0
    while m < 6 and not pg.evaluate('DU.ended'): beat(pg); m += 1; ready(pg)
    ok(s5['a']['st'] == -1 and not s5['a']['src'] and lit(pg) > 0.02 and pg.evaluate('DU.ended && DU.S.win === "a"'), '초상 카드가 대신 싸우고 끝까지 간다'); B.shot(pg, 'e2_card_end', 200); pg.evaluate('duClose()'); pg.unroute('**/duel/*'); pg.evaluate('DFX_IMG = {}')

    print('6. 좁은 화면 · 그리는 시간')
    pg.set_viewport_size({'width': 360, 'height': 640}); pg.wait_for_timeout(300); pg.evaluate(OPEN, ['duel', '조조', '손책', 'a', 0]) if pg.evaluate('G.officers.some(function (o) { return o.n === "손책"; })') else pg.evaluate(OPEN, ['duel', '조조', '여포', 'a', 0]); ready(pg)
    f = pg.evaluate('''() => { var m = $('duMoves').getBoundingClientRect(), t = $('duFoot').getBoundingClientRect(), s = $('duStage').getBoundingClientRect(); return [Math.round(Math.max(m.bottom, t.bottom)), innerHeight, Math.round(s.height), document.documentElement.scrollWidth <= innerWidth]; }''')
    ok(f[0] <= f[1] and f[2] >= 140 and f[3], '360 × 640: 단추까지 화면 안 · 무대 높이 %dpx' % f[2]); B.shot(pg, 'f1_small', 200)
    ms = pg.evaluate('''() => { var t = performance.now(), i; for (i = 0; i < 60; i++) dfxDraw(); return (performance.now() - t) / 60; }'''); print('      한 칸을 그리는 명령 %.2f ms(시험 기계)' % ms); ok(ms < 12, '한 칸에 드는 시간이 짧다'); pg.evaluate('duClose()')
B.run(steps, 390, 844, 2)
errs = [e for e in B.errors if 'GPU stall' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'willReadFrequently' not in e and 'ERR_FAILED' not in e and '404' not in e]
print('console errors:', errs[:6]); print('FAILS %d' % len(fails), fails); sys.exit(1 if fails or errs else 0)
