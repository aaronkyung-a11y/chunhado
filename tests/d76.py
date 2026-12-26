# v0.56 — 일본어 판의 장면들: 역사의 갈림길 · 일기토와 설전 · 멸망 · 열흘 재생 · 지도의 글씨 · 음성의 뜻 · 세이브 주고받기
#   python3 tests/d76.py          찍은 그림은 tests/shots76/
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots76'); os.makedirs(B.SHOTS, exist_ok=True)
fails = []; bad = {}
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
LEFT = '''() => { var out = [], w = document.createTreeWalker(document.body, 4, null, false), n, H = /[가-힣]/;
  while ((n = w.nextNode())) { var p = n.parentElement; if (!p || /^(SCRIPT|STYLE|TEXTAREA)$/.test(p.nodeName) || p.closest('[data-nolang]')) continue; if (H.test(n.nodeValue)) out.push(n.nodeValue.trim().slice(0, 80)); }
  return out.concat(window.CVK || []).filter(function (x, i, a) { return a.indexOf(x) === i; }).slice(0, 10); }'''
INIT = """window.LDOFF = function () { var e = document.getElementById('ld'); return !e || e.classList.contains('off'); }; window.CVK = []; try { localStorage.setItem('chunhado_lang', 'ja'); } catch (e) {}
  ['fillText', 'strokeText'].forEach(function (k) { var P = CanvasRenderingContext2D.prototype, f = P[k]; P[k] = function (s) { if (/[가-힣]/.test(s) && CVK.length < 40) CVK.push('캔버스: ' + s); return f.apply(this, arguments); }; });"""
def steps(pg):
    pg.add_init_script(INIT); pg.reload(); pg.wait_for_function("window.LANG === 'ja' && window.R3 && R3.ready && LDOFF()", timeout=90000); pg.wait_for_timeout(400)
    def look(nm, shot=True):
        l = pg.evaluate(LEFT)
        if l: bad.setdefault(nm, []).extend(l)
        o = pg.evaluate("() => document.documentElement.scrollWidth > innerWidth + 1"); ok(not o, nm + ': 화면이 옆으로 넘치지 않는다') if o else None
        if shot: B.shot(pg, nm, 60)
    pg.evaluate("() => { scenarioUse('200'); newGame(0, 7, '200'); UI.sound = false; startGame(true); }"); pg.wait_for_timeout(900); pg.evaluate("() => { for (var i = 0; i < 5 && MODAL; i++) closeDialog(); }")
    print('1. 역사의 갈림길'); ids = pg.evaluate("""() => { var o = []; HIST.concat(AFFAIR).forEach(function (E) { try { var x = E.who(); if (x) o.push(E.id); } catch (e) { } }); return o; }"""); print('     지금 맞는 사건', ids)
    for i in ids[:4]:
        pg.evaluate("(id) => { var E = histDef(id), x = E.who(); histOf().ask = { id: id, x: x, turn: G.turn }; showHist(histAsk()); }", i); pg.wait_for_timeout(1300); look('1_' + i)
        pg.evaluate("() => { var b = document.querySelector('#hist [data-k]'); if (b) b.click(); }"); pg.wait_for_timeout(900); look('1_' + i + '_r', i == ids[0]); pg.evaluate("() => { var b = document.querySelector('#hist [data-ok]'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { $('hist').hidden = true; $('hist').classList.remove('on'); HISTV = null; histOf().ask = null; for (var i = 0; i < 5 && MODAL; i++) closeDialog(); }")
    print('2. 일기토와 설전')
    for kind, nm in (('duel', 'duel'), ('talk', 'talk')):
        r = pg.evaluate("""(k) => { try { var me = G.officers.filter(function (o) { return o.f === G.player && o.st === 'active'; }).sort(function (x, y) { return k === 'duel' ? y.war - x.war : y.int - x.int; })[1], en = G.officers.filter(function (o) { return o.f !== G.player && o.f >= 0 && o.st === 'active'; }).sort(function (x, y) { return y.war - x.war; })[3];
          var S = duelNew(k, me, en, {}); duelOpen(S, 'a', { sub: tl(me.n) + ' 対 ' + tl(en.n), onEnd: function () { return '<p>' + me.n + '</p>'; } }, function () { UI.busy = false; }); return ''; } catch (e) { return String(e.stack).slice(0, 300); } }""", kind); print('     ', r) if r else None
        if r: ok(False, nm + ' 창이 열리지 않는다'); continue
        pg.wait_for_function('!DU || !DU.intro', timeout=25000); pg.wait_for_timeout(200); look('2_' + nm); m = pg.locator('#duMoves button'); m.nth(0).tap() if m.count() else None; pg.wait_for_timeout(1500); look('2_' + nm + '_1', False)
        pg.evaluate("() => { var b = document.querySelector('#duel [data-x=skip], #duel [data-x=auto]'); if (b) b.click(); }")
        for i in range(60):
            if pg.evaluate("() => { var c = document.querySelector('#duel [data-x=close]'); if (c) return true; var b = document.querySelector('#duel [data-x=skip], #duel [data-x=auto]'); if (b && !(DU && DU.busy)) b.click(); return false; }"): break
            pg.wait_for_timeout(400)
        look('2_' + nm + '_end'); pg.evaluate("() => { var b = document.querySelector('#duel [data-x=close]'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    print('3. 멸망 · 보고'); pg.evaluate("() => { var fs = G.factions.filter(function (f) { return f.alive && f.id !== G.player; }); showFallen({ f: fs[0].id, by: G.player, b: facBases(fs[0].id)[0].id, free: 12, cap: 3, capBy: 2 }, null, 0); }"); pg.wait_for_timeout(1800); look('3_fallen'); pg.evaluate("() => { hideFallen(); }"); pg.wait_for_timeout(400)
    print('4. 열흘 재생'); pg.evaluate("() => { G.aiOnly = true; for (var i = 0; i < 22 && !G.over; i++) { endTurn(); EVQ.length = 0; } G.aiOnly = false; G.hist.ask = null; refreshHud(); syncScene(); showHome(); UI.pspeed = 3; AFFAIR.length && (REL_K.on = 0); window.PLK = {}; window._pi = setInterval(function () { var e = document.getElementById('plMsg'), t = e && e.textContent; if (t) PLK[t] = 1; ['talk', 'toast', 'banner', 'fx'].forEach(function (i) { var q = document.getElementById(i); if (q && q.textContent) PLK[i + ': ' + q.textContent] = 1; }); }, 60); }")
    for t in range(7):
        pg.evaluate("() => { for (var i = 0; i < 5 && MODAL; i++) closeDialog(); if (HISTV) { HISTV = null; $('hist').hidden = true; } histOf().ask = null; UI.busy = false; doEndTurn(); if (!UI.play) doEndTurn(); }")
        for i in range(90):
            pg.wait_for_timeout(250)
            if i % 4 == 0: look('4_play%d_%d' % (t, i), t == 1 and i in (4, 12))
            if pg.evaluate("() => !UI.play && !UI.busy && !!MODAL"): break
            pg.evaluate("() => { var e = document.querySelector('#hist [data-later], #hist [data-ok], #fallen button'); if (e) e.click(); if (typeof cineSkip === 'function') cineSkip(); }")
        look('4_report%d' % t, t in (0, 5))
    P = pg.evaluate("() => { clearInterval(_pi); return Object.keys(PLK); }"); print('     흘러간 글 %d' % len(P)); print('\n'.join('       ' + x[:110] for x in P[::max(1, len(P) // 40)])); l = [x for x in P if any('가' <= c <= '힣' for c in x)]; ok(len(P) > 20 and not l, '재생의 글에 한글이 없다 %s' % l[:6])
    pg.evaluate("() => { for (var i = 0; i < 5 && MODAL; i++) closeDialog(); }")
    print('5. 음성의 뜻'); v = pg.evaluate("() => { var a = []; for (var k in VOICE_TEXT) a.push(tl(VOICE_TEXT[k][1])); return a; }"); ok(len(v) >= 120 and not [x for x in v if any('가' <= c <= '힣' for c in x)], '음성 %d마디의 뜻이 일본어다: %s' % (len(v), v[3:6]))
    print('6. 세이브'); s = pg.evaluate("() => { saveGame(); var t = saveFileText('auto'); return [t.name, t.text.slice(0, 170), t.text.length]; }"); print('     ', s[0], '|', s[1].replace('\n', ' / ')[:200]); ok(not any('가' <= c <= '힣' for c in s[0] + s[1].split('{')[0]), '파일 이름과 머리말이 일본어다')
    r = pg.evaluate("() => { var t = saveFileText('auto').text, r = null; try { r = parseSaveText ? parseSaveText(t) : null; } catch (e) { r = String(e); } return r && (r.err || r.msg || (r.meta && r.meta.f) || Object.keys(r).join()); }") if pg.evaluate("typeof parseSaveText !== 'undefined'") else '(함수 없음)'; print('      읽기:', r)
    print('   남은 한글', json.dumps(bad, ensure_ascii=False, indent=0)[:5000]); ok(not bad, '한글이 남은 장면이 없다(%d)' % len(bad))
    print('  페이지 오류', [e for e in B.errors if e.startswith('pageerror') or (e.startswith('error') and 'Failed to load' not in e)][:4]); ok(not [e for e in B.errors if e.startswith('pageerror')], '페이지 오류 없음')
B.run(steps, w=360, h=780)
print('\n%s' % ('모두 통과' if not fails else '실패 %d: %s' % (len(fails), fails[:4]))); sys.exit(1 if fails else 0)
