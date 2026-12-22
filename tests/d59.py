# v0.41 — 화면으로 확인한다.          python3 tests/d59.py      찍은 그림은 tests/shots59/
#   세이브 · 자동 저장(R1 · R2) · 출진 창(R3 · R6 · 81) · 아래에 더 있음(R5) · 턴 요약(R7) · 진 · 망루의 창과 공사(67 ~ 78) · 증축(85) · 대사창(72) · 관직(74) · 포로(76 · 84) · 능력 막대(90) · 죽음(91) · 위 줄(93) · 군사(83) · 걸음(87) · 음악과 음성(88)
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots59')
os.makedirs(B.SHOTS, exist_ok=True)
fails = []
def ok(cond, msg):
    print(('  ok   ' if cond else '  FAIL ') + msg)
    if not cond: fails.append(msg)
tapsel = B.tapsel
def dtap(pg, sel, nth=0):
    pg.wait_for_function('() => !!MODAL && Date.now() - MPAINT > 320', timeout=10000)
    pg.locator(sel).nth(nth).tap(); pg.wait_for_timeout(300)
def close_all(pg):
    pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); endqHide(); }'); pg.wait_for_timeout(150)
PREP = '''() => { window.X = {}; var me = G.player, L = off(G.factions[me].lord), A = X.A = G.bases[L.loc]; if (G.peace) G.peace.until = 0; G.pacts = []; G.factions[me].ap = 250; A.gold = 40000; A.food = 300000; A.troops = 90000; A.w.spear = 50000;
  X.os = baseOfficers(A).filter(function (o) { return !isLord(o); }); X.os.forEach(function (o) { o.acted = false; o.job = null; });
  X.foe = -1; G.factions.forEach(function (F, i) { if (i !== me && F.alive && X.foe < 0) X.foe = i; });
  X.free = function (d0, d1) { for (var d = d0; d <= d1; d++) for (var c = A.c - d; c <= A.c + d; c++) for (var r = A.r - d; r <= A.r + d; r++) { if (c < 2 || r < 2 || c > W - 3 || r > H - 3 || hdist(c, r, A.c, A.r) !== d) continue; var k = K(c, r); if (UAT[k] || BAT[k] !== undefined || PAT[k] || WAT[k] || 'msxw'.indexOf(terr(c, r)) >= 0 || workBaseGap(c, r)) continue; return [c, r]; } return null; };
  window._tt = []; var t0 = toast; toast = function (m) { _tt.push(String(m)); return t0.apply(this, arguments); }; return { ver: GAME_VERSION, n: X.os.length, A: A.n }; }'''

def steps(pg):
    B.start(pg, 0); close_all(pg); P = pg.evaluate(PREP); print('    ', P); ok(P['ver'] == B.VER, '판 번호 %s' % P['ver'])

    print('1. 세이브를 들여다봐도 · 자동 저장이 막혔을 때(R1 · R2)')
    a = pg.evaluate('''() => { var s0 = serialize(), id0 = SCENARIO.id, keep = [G, REPORT, EVQ, SCENARIO]; scenarioUse('234'); newGame(0, 5, '234'); var other = serialize(); G = keep[0]; REPORT = keep[1]; EVQ = keep[2]; SCENARIO = keep[3]; reindex();
      localStorage.setItem(slotKey('s2'), other); localStorage.removeItem(slotKey('s2') + '_meta'); var pr = saveProbe(other), same = serialize() === s0 && SCENARIO.id === id0; showSaves('load'); var same2 = serialize() === s0 && SCENARIO.id === id0, t = document.querySelector('#modal').innerText; closeDialog(); localStorage.removeItem(slotKey('s2')); return { pr: !!pr, same: same, same2: same2, t: /234년/.test(t) }; }''')
    ok(a['pr'] and a['same'] and a['same2'] and a['t'], '194년 판에서 234년 세이브의 목록을 보아도 지금 판은 글자 하나 바뀌지 않는다')
    b = pg.evaluate('''() => { var p0 = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new DOMException('full', 'QuotaExceededError'); }; var r1 = saveGame(); X.set0 = p0; return { r: r1, bad: UI.saveBad }; }''')
    pg.wait_for_timeout(900)
    c = pg.evaluate('''() => ({ dlg: MODAL ? document.querySelector('#modal .dlg').innerText.replace(/\\n+/g, ' | ') : '', btns: MODAL ? [].map.call(document.querySelectorAll('#modal button'), function (b) { return b.textContent; }) : [] })'''); B.shot(pg, '1_savefail', 100); print('    ', b, c['dlg'][:160])
    ok(b['r'] is False and b['bad'] >= 1 and '저장' in c['dlg'] and '파일' in c['dlg'], '저장이 막히면 창으로 알리고, 지금 판을 파일로 내보낼 길을 준다')
    d = pg.evaluate('''() => { closeDialog(); showHome(); var t = document.querySelector('#sheet').innerText; Storage.prototype.setItem = X.set0; var r = saveGame(); showHome(); return { t: t.indexOf('자동 저장이 되지 않습니다') >= 0, r: r, bad: UI.saveBad || 0, t2: document.querySelector('#sheet').innerText.indexOf('자동 저장이 되지 않습니다') >= 0 }; }''')
    ok(d['t'] and d['r'] and d['bad'] == 0 and not d['t2'], '되는 때까지 할 일 맨 위에 남아 있고, 다시 저장되면 사라진다')

    print('2. 출진 창(R3 · R6 · 81) · 아래에 더 있음(R5)')
    pg.evaluate('() => { var os = X.os.slice(0, 3); os.forEach(function (o) { o.sk = ""; }); os[0].ldr = 70; os[0].war = 80; os[0].int = 40; os[1].war = 98; os[1].sk = "둔전"; os[2].int = 95; os[2].sk = "축성"; X.t = os.map(function (o) { return o.id; }); flowDeploy(X.A); }'); pg.wait_for_timeout(400)
    HINT = '''() => { var b = document.querySelector('#modal .dlg-b'), h = document.querySelector('#modal .morehint'), f = document.querySelector('#modal .dlg-f'), R = function (e) { var r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]; }; if (!b) return null;
      return { on: !!h && h.classList.contains('on'), body: R(b), hint: h ? R(h) : null, foot: f ? R(f) : null, w: innerWidth }; }'''
    h1 = pg.evaluate(HINT); ok(h1['on'] and h1['hint'][0] >= h1['body'][1] - 1 and h1['hint'][1] <= h1['foot'][0] + 1, '무장이 많은 창: 화살표 띠는 내용의 아래 · 단추의 위에 제 자리를 차지한다 %s' % h1)
    for i in range(3): pg.evaluate('(i) => { var e = document.querySelector(\'#modal [data-v="\' + X.t[i] + \'"]\'); e.scrollIntoView({ block: "center" }); }', i); pg.wait_for_timeout(200); dtap(pg, '#modal [data-v="%d"]' % pg.evaluate('(i) => X.t[i]', i))
    p1 = pg.evaluate('() => ({ t: $("dpP").innerText.replace(/\\n/g, " "), up: $("dpP").querySelectorAll(".up").length || ($("dpP").innerText.match(/▲/g) || []).length, sk: [].map.call($("dpP").querySelectorAll(".ski"), function (e) { return e.textContent; }), one: Math.round(uAtk({ f: G.player, type: "spear", off: [X.t[0]], troops: 1000, morale: 100 })), all: Math.round(uAtk({ f: G.player, type: "spear", off: X.t, troops: 1000, morale: 100 })) })')
    B.shot(pg, '2_deploy1', 200); print('    ', p1); ok('공격' in p1['t'] and '지력 95' in p1['t'] and p1['up'] >= 2 and set(p1['sk']) == {'둔전', '축성'} and X_no_owner(p1['t']), '부대 줄: 공격 · 방어 · 지력 · 적성의 합과 오른 값의 ▲, 특기는 딱지로(누구 것인지는 쓰지 않는다) %s' % p1['sk'])
    dtap(pg, '#modal [data-a=next]'); pg.wait_for_timeout(500)
    p2 = pg.evaluate('() => { var ts = [].map.call(document.querySelectorAll("#modal [data-a=turns]"), function (e) { return [e.getAttribute("data-v"), e.querySelector("small").textContent, e.classList.contains("on") || e.classList.contains("sel")]; }), tr = +($("dpT") ? $("dpT").textContent.replace(/[^0-9]/g, "") : 0), s = document.querySelector("#modal input[type=range]"); return { ts: ts, tr: s ? +s.value : tr, per: foodPer({ off: X.t }, s ? +s.value : tr), eta: $("dpE") ? $("dpE").innerText.replace(/\\n/g, " ") : "" }; }')
    B.shot(pg, '2_deploy2', 200); print('    ', p2)
    ok(all(int(re.sub(r'[^0-9]', '', t[1]) or 0) == p2['per'] * int(t[0]) for t in p2['ts'] if re.search(r'\d', t[1])), '병량 단추의 양 = 둔전을 셈에 넣은 실제 소모 × 턴(턴마다 %d)' % p2['per'])
    ok('일' in p2['eta'], '이웃 거점까지 걸리는 날과 닿았을 때 남는 병량: %s' % p2['eta'][:80])
    ov = pg.evaluate('''() => { var h = document.querySelector('#modal .morehint.on i'); if (!h) return []; var r = h.getBoundingClientRect(), out = []; document.querySelectorAll('#modal button, #modal input').forEach(function (e) { var q = e.getBoundingClientRect(); if (!q.width || e.closest('.dlg-b') && (q.top > document.querySelector('#modal .dlg-b').getBoundingClientRect().bottom)) return; if (q.left < r.right && q.right > r.left && Math.min(q.bottom, document.querySelector('#modal .dlg-b').getBoundingClientRect().bottom) > r.top && q.top < r.bottom && e.closest('.dlg-b')) out.push(e.textContent.slice(0, 12)); }); return out; }''')
    ok(ov == [], '화살표가 덮는 단추가 없다 %s' % ov)
    pg.evaluate('() => { document.querySelector("#modal [data-a=turns]:last-of-type"); }'); dtap(pg, '#modal [data-a=ok]'); pg.wait_for_timeout(500)
    u = pg.evaluate('() => { var u = facUnits(G.player).slice(-1)[0]; X.u = u.id; clearSel(); selectUnit(u); var e = document.querySelector("#sheet .tmb"); return { t: e ? e.innerText.replace(/\\n/g, " ") : "", per: foodPer(u) }; }'); B.shot(pg, '2_unit', 300)
    ok('공격' in u['t'] and '축성' in u['t'], '부대 창에도 같은 줄: %s' % u['t'][:80])

    print('3. 진 · 망루(67 ~ 78) · 증축(85)')
    w = pg.evaluate('''async () => { var u = UMAP[X.u], s = X.free(4, 6); placeUnit(u, s[0], s[1]); u.gold = 2000; u.done = false; off(u.off[2]).sk = ''; u.off.forEach(function (i) { off(i).int = Math.min(off(i).int, 65); }); var need = workNeed(u); clearSel(); syncScene(); jumpTo(u.c, u.r, 1.6); flowWar(u); await new Promise(function (r) { setTimeout(r, 400); }); var t = document.querySelector('#modal').innerText; closeDialog();
      var r = cmdWar(u, 'tower'); syncScene(); await new Promise(function (q) { setTimeout(q, 500); }); var w = G.works[G.works.length - 1], o = R3.works[w.id]; X.w = w.id; return { need: need, t: t.replace(/\\n+/g, ' | '), left: r.left, sig: o ? o.sig || o.sp.material.map.uuid : '', site: o ? o.sp.material.map === TEX[siteTexKey('tower', w.left > 1 ? 0 : 1)] : false }; }''')
    B.shot(pg, '3_site', 200); print('    ', w['t'][:140], w['left'])
    ok(w['need'] == 2 and '20일' in w['t'] and '3칸 밖' in w['t'] and w['left'] == 2 and w['site'], '군자금 창에 걸리는 날과 성에서의 거리 — 세우면 공사장 그림')
    wx = pg.evaluate('() => { var w = G.works.filter(function (x) { return x.id === X.w; })[0]; return [w.c, w.r]; }'); B.taphex(pg, wx[0], wx[1]); pg.wait_for_timeout(500)
    s1 = pg.evaluate('() => ({ dlg: MODAL ? document.querySelector("#modal .dlg").innerText.replace(/\\n+/g, " | ") : "", tt: _tt.slice(-1)[0] || "", bar: MODAL ? [].map.call(document.querySelectorAll("#modal .bar.wkb i"), function (e) { return Math.round(e.getBoundingClientRect().width); }) : [] })'); B.shot(pg, '3_work', 100); print('    ', s1['dlg'][:200])
    ok('망루' in s1['dlg'] and '내구' in s1['dlg'] and '짓는 중' in s1['dlg'] and '20일 남음' in s1['dlg'] and '공사 중단' in s1['dlg'] and s1['bar'] and s1['bar'][0] > 120, '진 · 망루를 누르면 시설처럼 창이 뜬다(주인 · 내구 막대 · 하는 일 · 남은 날 · 중단)')
    dtap(pg, '#modal [data-a=drop]'); q1 = pg.evaluate('() => [G.works.some(function (w) { return w.id === X.w; }), document.querySelector("#modal [data-a=drop]").textContent]'); dtap(pg, '#modal [data-a=drop]'); q2 = pg.evaluate('() => [G.works.some(function (w) { return w.id === X.w; }), !!MODAL]')
    ok(q1[0] and '정말' in q1[1] and not q2[0] and not q2[1], '허물기는 한 번 더 물은 뒤에')
    hp = pg.evaluate('''async () => { var u = UMAP[X.u]; u.done = false; var s = X.free(4, 6), w = workAdd('camp', X.foe, s[0], s[1]); syncScene(); X.w2 = w.id; var before = !!R3.works[w.id]; workRemove(w);
      // 돌려 보기: 짓는 장면이 나오기 전에는 그림이 없다
      UI.play = { rest: [] }; var w3 = workAdd('tower', X.foe, s[0], s[1]); var e = { t: 'work', id: w3.id, f: X.foe, kind: 'tower', c: s[0], r: s[1], n: '아무개대', left: 0, cls: 2 }; holdEv(e); syncScene(); var hid = !R3.works[w3.id] || !R3.works[w3.id].sp.visible; UI.play = null; workFree(w3.id); syncScene(); var shown = !!R3.works[w3.id]; workRemove(w3); syncScene(); return [before, hid, shown]; }''')
    ok(hp == [True, True, True], '돌려 보기: 짓는 장면 앞에서는 숨어 있다가 장면이 나오면 나타난다 %s' % hp)
    up = pg.evaluate('''async () => { var b = X.A, p = b.plots.filter(function (x) { return x.fac && x.fac.done; })[0]; syncScene(); var i = b.plots.indexOf(p), k = 'x'; p.fac.up = { need: 30, prog: 5, rate: 10, by: [] }; syncScene(); await new Promise(function (r) { setTimeout(r, 300); }); selectBase(b, true, 'fac'); await new Promise(function (r) { setTimeout(r, 700); });
      var t = siteTexKey(p.fac.t, 3), cv = TEX[t] && TEX[t].image, d = cv.data || (function () { var c2 = document.createElement('canvas'); c2.width = cv.width; c2.height = cv.height; var x2 = c2.getContext('2d'); x2.drawImage(cv, 0, 0); return x2.getImageData(0, 0, cv.width, cv.height).data; })(), n = 0; for (var q = 3; q < d.length; q += 4) if (d[q] > 40) n++; X.p = p; var txt = document.body.innerHTML; delete p.fac.up; syncScene(); clearSel(); return { tex: !!TEX[t], n: n, all: d.length / 4 }; }''')
    ok(up['tex'] and up['n'] > up['all'] * 0.05, '증축하는 동안의 그림(건물 + 비계 · 깃발)이 따로 있다 — 비치지 않는 화소 %d / %d' % (up['n'], up['all']))

    print('4. 대사창(72) · 관직(74) · 능력 막대(90)')
    tk = pg.evaluate('''async () => { var out = [], os = G.officers.filter(function (o) { return o.f >= 0 && POR_URL[o.por]; }).slice(40, 46), t = $('talk'); talkHide();
      for (var i = 0; i < os.length; i++) { talk(os[i], '한마디 합니다.', '결과 한 줄', 4000); var n = 0; while (!t.classList.contains('on') || +t.querySelector('.por').getAttribute('data-oid') !== os[i].id) { await new Promise(function (r) { requestAnimationFrame(r); }); if (++n > 60) break; } out.push([n <= 60, !!IMG_KEEP[POR_URL[os[i].por]].ok41]); }
      var p = t.querySelector('.por'); talk(os[5], '이어서 말합니다.', '', 4000); await new Promise(function (r) { setTimeout(r, 260); }); return { out: out, same: t.querySelector('.por') === p, say: t.querySelector('.tk-say').textContent, wc: getComputedStyle(t).willChange }; }''')
    ok(all(x[0] and x[1] for x in tk['out']), '대사창은 초상을 다 푼 뒤에 뜬다(여섯 사람)'); ok(tk['same'] and '이어서' in tk['say'] and 'opacity' in tk['wc'], '같은 사람이 이어 말하면 초상은 그대로 두고 글만 바꾼다')
    rk = pg.evaluate('() => { talkHide(); var o = X.os[4]; o.merit = 5000; flowRanks(); var t = document.querySelector("#modal").innerText; closeDialog(); rankSet(o, 4, "m"); o.tr = "m"; showOfficer(o); var bs = [].map.call(document.querySelectorAll("#modal .bars .bar i"), function (e) { return Math.round(e.getBoundingClientRect().width); }), ad = document.querySelectorAll("#modal .bars u.ad").length; return { duk: /덤 \\+/.test(t), has: /통솔 · 무력 \\+\\d/.test(t), w: bs, ad: ad, sup: document.querySelectorAll("#modal .bars sup").length }; }'); B.shot(pg, '4_card', 200); print('    ', rk)
    ok(not rk['duk'] and rk['has'], "관직 창: '덤 +2' 대신 오르는 능력의 이름"); ok(len(rk['w']) == 5 and len(set(rk['w'])) == 1 and rk['ad'] == rk['sup'] and rk['ad'] >= 2, '다섯 막대의 너비가 모두 같다(%s) — 더해진 몫은 붉게' % rk['w'][0])
    close_all(pg)

    print('5. 포로(76 · 84) · 죽음(91)')
    cp = pg.evaluate('''() => { var A = X.A, f = X.foe, L = G.officers.filter(function (o) { return o.f === f && o.st === 'active' && o.unit === null && !isLord(o); }).slice(0, 5); L.forEach(function (o) { captureOfficer(o, G.player, A); }); X.cap = L.map(function (o) { return o.id; }); REPORT.length = 0; EVQ.length = 0; clearSel(); selectBase(A, true, 'men'); var c = [].map.call(document.querySelectorAll('#sheet .cmds .cmd b'), function (e) { return e.textContent; }); flowRecruit(A);
      var bad = []; document.querySelectorAll('#modal .row').forEach(function (r) { var R = r.getBoundingClientRect(); r.querySelectorAll('.st5 > span, .ap5 > span, .skg, .rt, .rt b').forEach(function (e) { var q = e.getBoundingClientRect(); if (q.width && (q.right > innerWidth - 2 || e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).display !== 'inline')) bad.push(e.textContent.slice(0, 14)); }); var st = r.querySelector('.st5'), rt = r.querySelector('.rt'); if (st && rt && st.lastElementChild.getBoundingClientRect().right > rt.getBoundingClientRect().left + 1) bad.push('겹침 ' + r.innerText.slice(0, 10)); });
      return { c: c, bad: bad, n: document.querySelectorAll('#modal .row').length }; }'''); B.shot(pg, '5_recruit', 200)
    ok('포로' not in cp['c'] and len(cp['c']) >= 7, '인재 탭에 [포로]가 없다 %s' % cp['c']); ok(cp['bad'] == [], '등용 줄: 능력 다섯 · 적성 다섯 · 특기 풀이 · 가능성이 잘리거나 겹치지 않는다 %s' % cp['bad'][:4])
    ids = pg.evaluate('X.cap'); dtap(pg, '#modal [data-a=t][data-v="%d"]' % ids[0]); dtap(pg, '#modal [data-a=cprel]'); st = pg.evaluate('(id) => [off(id).st, document.querySelector("#modal h2").textContent]', ids[0]); dtap(pg, '#modal [data-a=close]', 1); pg.wait_for_timeout(200); st2 = pg.evaluate('(id) => [off(id).st, MODAL ? document.querySelector("#modal h2").textContent : ""]', ids[0])
    ok(st[0] == 'captive' and '풀어 줍니까' in st[1] and st2[0] == 'captive' and '등용' in st2[1], '[해방]은 바로 하지 않고 묻는다 — 그만두면 앞 창으로 %s' % st2[1])
    dtap(pg, '#modal [data-a=cprel]'); dtap(pg, '#modal [data-a=yes]'); pg.wait_for_timeout(400); ok(pg.evaluate('(id) => off(id).st !== "captive"', ids[0]), '한 번 더 누르면 풀어 준다')
    # 쉬는 무장이 없어도
    pg.evaluate('() => { close_ = 0; X.os.concat([off(G.factions[G.player].lord)]).forEach(function (o) { o.acted = true; }); for (var i = 0; i < 5 && MODAL; i++) closeDialog(); talkHide(); flowRecruit(X.A); }'); pg.wait_for_timeout(300); dtap(pg, '#modal [data-a=t][data-v="%d"]' % ids[1]); n0 = pg.evaluate('document.querySelector("#modal").innerText'); dtap(pg, '#modal [data-a=cpexe]'); n1 = pg.evaluate('document.querySelector("#modal").innerText'); dtap(pg, '#modal [data-a=yes]'); pg.wait_for_timeout(900); B.shot(pg, '5_died', 200)
    dd = pg.evaluate('(id) => ({ st: off(id).st, n: off(id).n, on: $("fallen").classList.contains("on"), t: $("fallen").innerText.replace(/\\n+/g, " "), img: ($("fallen").querySelector(".fl-pic i") || {}).style.backgroundImage.length > 10, seal: $("fallen").querySelector(".fl-seal").textContent })', ids[1]); print('    ', dd['t'])
    ok('쉬는 무장이 없어' in n0 and '되돌릴 수 없습니다' in n1 and dd['st'] == 'dead' and dd['on'] and dd['n'] in dd['t'] and '참수' in dd['t'] and dd['img'] and dd['seal'] == '斬', '쉬는 무장이 없어도 참수할 수 있고, 초상과 함께 죽음을 알린다')
    tapsel(pg, '#fallen .btn'); pg.wait_for_timeout(500)
    dy = pg.evaluate('''async () => { var o = X.os[6], done = 0; X.os.forEach(function (x) { x.acted = false; }); EVQ.length = 0; officerDies(o); var e = EVQ.filter(function (x) { return x.t === 'died'; })[0]; UI.play = { died: [e], timer: 0, shown: 0, cam0: null, next: function () { return null; } }; UI.busy = true; $('app').classList.add('playing'); finishPlayback(); await new Promise(function (r) { setTimeout(r, 900); }); return { on: $('fallen').classList.contains('on'), t: $('fallen').innerText.replace(/\\n+/g, ' '), n: o.n, seal: $('fallen').querySelector('.fl-seal').textContent }; }'''); B.shot(pg, '5_died2', 100); print('    ', dy['t'])
    ok(dy['on'] and dy['n'] in dy['t'] and '세상을 떠났습니다' in dy['t'] and '향년' in dy['t'] and dy['seal'] == '卒', '재생을 건너뛴 턴에도 내 무장의 죽음은 초상과 함께 보여 준다')
    tapsel(pg, '#fallen .btn'); pg.wait_for_timeout(700); close_all(pg)

    print('6. 위 줄의 큰 수(93) · 턴을 넘기기 전(R7)')
    for wd in (360, 390, 412):
        pg.set_viewport_size({'width': wd, 'height': 844}); pg.wait_for_timeout(250)
        r = pg.evaluate('''() => { var A = X.A, s = [A.gold, A.food, A.troops], fc = facCities, out; A.gold = 312600901; A.food = 925979918; A.troops = 61647695; facCities = function (f) { var L = fc(f); while (f === G.player && L.length < 100) L.push(L[0]); return L.slice(0, 100); }; refreshHud(); var e = $('hudRes'), R = e.getBoundingClientRect(); out = [].map.call(e.children, function (x) { var q = x.getBoundingClientRect(); return [x.innerText.trim(), q.right <= Math.min(R.right, innerWidth) + 0.5, q.width > 5]; }); facCities = fc; A.gold = s[0]; A.food = s[1]; A.troops = s[2]; refreshHud(); return { out: out, cls: e.className }; }''')
        ok(len(r['out']) == 4 and all(x[1] and x[2] for x in r['out']), '너비 %d: 네 칸이 모두 보인다 %s' % (wd, ' · '.join(x[0] for x in r['out'])))
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(300)
    fm = pg.evaluate('[999999, 1000000, 1647695, 12612601, 25979918, 100000000, 312600901, -2500000].map(fmtB)'); ok(fm == ['999,999', '100만', '164.7만', '1,261만', '2,597만', '1억', '3.12억', '−250만'], '줄여 적기 %s' % fm)
    pg.evaluate('() => { var u = UMAP[X.u]; u.done = false; u.moved = false; u.dest = -1; u.food = foodPer(u) * 2; UI.endSeen = {}; endAsk = ""; clearSel(); showHome(); refreshHud(); }'); t0 = pg.evaluate('G.turn'); tapsel(pg, '#btnEnd'); pg.wait_for_timeout(300); B.shot(pg, '6_endq', 100)
    eq = pg.evaluate('() => ({ on: endqOn(), t: $("endq").innerText.replace(/\\n+/g, " | "), turn: G.turn, play: !!UI.play, r: (function () { var a = $("endq").getBoundingClientRect(), b = $("btnEnd").getBoundingClientRect(); return a.bottom <= b.top + 1 && a.right <= innerWidth; })() })'); print('    ', eq['t'])
    ok(eq['on'] and '명령을 기다리는 부대' in eq['t'] and '병량' in eq['t'] and eq['turn'] == t0 and not eq['play'] and eq['r'], '첫 누름: 턴을 넘기지 않고 요약이 단추 위에 뜬다(단추를 가리지 않는다)')
    pg.locator('#endq [data-i="0"]').tap(); pg.wait_for_timeout(500); g1 = pg.evaluate('() => [endqOn(), !!document.querySelector("#sheet.unit"), G.turn]'); ok(not g1[0] and g1[1] and g1[2] == t0, '줄을 누르면 그 부대로 간다')
    pg.evaluate('() => { endAsk = ""; clearSel(); showHome(); }'); tapsel(pg, '#btnEnd'); pg.wait_for_timeout(200); pg.evaluate('UI.pspeed = 3'); tapsel(pg, '#btnEnd'); pg.wait_for_timeout(300)
    ok(pg.evaluate('!!UI.play || G.turn > %d' % t0), '한 번 더 누르면 턴을 넘긴다'); pg.wait_for_function('() => !UI.play && !UI.busy', timeout=120000); pg.wait_for_timeout(500)
    for i in range(4):
        if pg.evaluate('$("fallen").classList.contains("on")'): tapsel(pg, '#fallen .btn'); pg.wait_for_timeout(500)
    close_all(pg)

    print('7. 군사(83) · 걸음(87) · 음악과 음성(88)')
    ad = pg.evaluate('''() => { var A = facAdv(G.player), i0 = A.int; A.int = 97; if (G.peace) G.peace.until = 0; var L = counsel(G.player).list.filter(function (c) { return c.deep; }).map(function (c) { var x = counselText(c); return [c.kind, x.say, x.tip, x.go]; }); showHome(); A.int = 80; var lo = counsel(G.player).list.filter(function (c) { return c.deep; }).length; A.int = i0; return { L: L, lo: lo }; }''')
    for x in ad['L']: print('      %s — %s' % (x[0], x[1]))
    ok(len(ad['L']) >= 1 and all(len(x[1]) > 20 and x[2] and 'undefined' not in x[1] and 'NaN' not in x[1] for x in ad['L']) and ad['lo'] == 0, '지력 97 의 군사만 형세 · 앞일을 말한다(%d가지)' % len(ad['L']))
    wk = pg.evaluate('() => { var o = R3.units[X.u]; if (!o || !o.sol) return null; var g = o.sol.mat.uniforms.uGait.value, s = o.sol.mat.uniforms.uStep.value; return [g.x, g.y, s.y, SOL_WALK.cav.length]; }'); ok(wk and wk[0] == 1 and wk[1] > 0 and wk[2] >= 0.05 and wk[3] == 2, '보병은 네 박자로 걷고 몸이 기운다(기병은 전과 같다) %s' % wk)
    mu = pg.evaluate('''() => { var L = off(G.factions[G.player].lord), b0 = L.loc, u0 = L.unit, out = {}, me = G.player; L.unit = null; ['진류', '낙양', '성도', '건업', '운남', '양평', '무위', '오'].forEach(function (n) { var b = G.bases[baseByName(n)]; L.loc = b.id; out[n] = [fieldBgm(), (BGM_TRACKS[fieldBgm()] || [])[0]]; }); L.loc = b0; L.unit = u0; UI.battleTurn = -9; return { out: out, st: bgmForState(), kinds: Object.keys(BGM_TRACKS).filter(function (k) { return k.indexOf('@') > 0; }).length }; }'''); print('    ', mu)
    ok(mu['out']['낙양'] == ['field@si', 'z_si'] and mu['out']['성도'] == ['field@yi', 'z_yi'] and mu['out']['운남'][1] == 'z_nan' and mu['out']['오'][1] == 'z_yang' and mu['kinds'] == 13, '주군이 있는 곳의 주에 따라 평시 음악이 다르다')
    vo = pg.evaluate('''() => { function F(n, w, i, by) { return { id: 9000, n: n, war: w, int: i, by: by, por: '', f: -1, st: 'free' }; } var y = G.year; var K0 = [voiceKind(F('아무개', 80, 50, y - 65)), voiceKind(F('아무개', 80, 50, y - 19)), voiceKind(F('아무개', 80, 50, y - 40)), voiceKind(F('아무개', 40, 85, y - 22)), voiceKind(F('가후', 48, 97, y - 45)), voiceKind(F('맹획', 87, 42, y - 40)), voiceKind(F('동탁', 87, 69, y - 50))];
      var n0 = voiceName(F('조운', 96, 76, y - 30), 'duel'), D = VOICE_DATA; D['@조운_duel'] = 'x'; D['elder_attack_1'] = 'x'; D['elder_attack_2'] = 'x'; var n = 0; for (var i = 0; i < 200; i++) if (voiceName(F('조운', 96, 76, y - 30), 'duel') === '@조운_duel') n++; var e = voiceName(F('아무개', 80, 50, y - 65), 'attack'); delete D['@조운_duel']; delete D['elder_attack_1']; delete D['elder_attack_2']; return { k: K0, n0: n0, n: n, e: e }; }'''); print('    ', vo)
    ok(vo['k'] == ['elder', 'youth', 'gen', 'young', 'wily', 'wild', 'tyrant'], '나이 · 성품에 따라 목소리 갈래가 나뉜다 %s' % vo['k']); ok(vo['n0'].startswith('gen_duel_') and 110 <= vo['n'] <= 185 and vo['e'].startswith('elder_attack_'), '새 묶음을 받기 전에는 본래 갈래로, 받은 뒤에는 이름난 무장이 제 대사를 한다(200번에 %d번)' % vo['n'])

    print('도움말'); hp = pg.evaluate('() => { var d = document.createElement("div"); d.innerHTML = HELP_HTML; var t = d.textContent; return [t.indexOf("부장이 하는 일") >= 0, t.indexOf("짓는 날(v0.41)") >= 0, t.indexOf("공적을 쌓는 길") >= 0, t.indexOf("이상의 군사") >= 0, t.indexOf("undefined") < 0 && t.indexOf("NaN") < 0, t.indexOf("짓밟") < 0 && t.indexOf("들어서면 사라") < 0]; }'); ok(all(hp), '도움말: 부장 · 진과 망루 · 공적 · 군사 %s' % hp)

def X_no_owner(t): return '부장' not in t.split('특기')[-1] if '특기' in t else True

if __name__ == '__main__':
    B.run(steps, 390, 844, 1)
    errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_FILE_NOT_FOUND' not in e and 'bgm/' not in e and '404' not in e and 'no longer repeat' not in e]
    print('console errors:', errs[:5])
    print('\nFAILS %d %s' % (len(fails), json.dumps(fails, ensure_ascii=False)))
    sys.exit(1 if fails or errs else 0)
