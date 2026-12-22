# -*- coding: utf-8 -*-
"""v0.41 화면과 글: 72 대사창의 깜빡임 · 74 덤 → 오르는 능력의 이름 · 76 등용 줄의 잘림 · 79 전리품은 싸움 장면 뒤에 · 84 [포로] 메뉴를 등용으로 합침(해방 · 참수는 따로 한 번 더 묻는다)
   86 보고는 일어난 일만 · 90 능력 막대의 너비 · 91 죽음의 장면(초상) · 93 위 줄의 큰 수 · R7 턴을 넘기기 전의 요약"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
c = F('src/core.js'); u = F('src/ui_panels.js'); g = F('src/ui3d.js'); s = F('src/style.css'); h = F('src/index.html')

# ---------------------------------------------------------------- 72 대사창
u.rep("""  var t = $('talk'), rl = role || roleOf(o);
  t.innerHTML = porTag(o, 'md') + '<div class="tk-tx"><div class="tk-who"><b>' + o.n + '</b>' + (rl ? '<em>' + rl + '</em>' : '') + (o.f >= 0 ? facChip(o.f) : '') + '</div><div class="tk-say">' + say + '</div>' + (sub ? '<div class="tk-sub">' + sub + '</div>' : '') + '</div>';
  t.classList.add('on'); $('toast').classList.remove('on');
  TALK = { o: o.id, say: say, sub: sub || '' };
  clearTimeout(talkT); talkT = setTimeout(talkHide, ms || Math.max(2600, Math.min(5200, 1500 + (say.length + (sub ? sub.length : 0)) * 70)));
}""", """  var t = $('talk'), rl = role || roleOf(o), T = TALK = { o: o.id, say: say, sub: sub || '' };
  var tx = '<div class="tk-who"><b>' + o.n + '</b>' + (rl ? '<em>' + rl + '</em>' : '') + (o.f >= 0 ? facChip(o.f) : '') + '</div><div class="tk-say">' + say + '</div>' + (sub ? '<div class="tk-sub">' + sub + '</div>' : '');
  clearTimeout(talkT); $('toast').classList.remove('on');           // 앞서 뜬 알림 줄은 바로 걷는다(이 말 뒤에 뜬 알림 줄은 건드리지 않는다)
  /* v0.41(72): 초상을 다 푼 뒤에 창을 켠다(먼저 켜면 빈 얼굴이 한순간 보이다가 채워졌다). 같은 사람이 이어서 말하면 초상은 건드리지 않고 글만 바꾼다. 늦어도 160ms 뒤에는 켠다 */
  porReady(POR_URL[o.por], 160, function () {
    if (TALK !== T) return;
    var p = t.querySelector('.por'), b = t.querySelector('.tk-tx');
    if (p && b && +p.getAttribute('data-oid') === o.id && t._u === POR_URL[o.por]) { if (b.innerHTML !== tx) b.innerHTML = tx; }
    else { t.innerHTML = porTag(o, 'md') + '<div class="tk-tx">' + tx + '</div>'; t._u = POR_URL[o.por]; }
    t.classList.add('on');
    talkT = setTimeout(talkHide, ms || Math.max(2600, Math.min(5200, 1500 + (say.length + (sub ? sub.length : 0)) * 70)));
  });
}""")
g.rep("/* v0.34(48): 이름표의 글자(거점 · 무장 · 세력 이름)에 쓰는 글꼴 조각을 미리 받고", """/* v0.41(72): 그림 u 를 풀어 둔 뒤에 cb(이미 풀었으면 곧바로 · 늦어도 ms 뒤에는) */
function porReady(u, ms, cb) {
  if (!u) { cb(); return; }
  imgKeep(u); var im = IMG_KEEP[u];
  if (im.ok41 || !im.decode) { cb(); return; }
  var fired = false, go = function () { if (fired) return; fired = true; clearTimeout(t); cb(); }, t = setTimeout(go, ms || 160);
  im.decode().then(function () { im.ok41 = 1; go(); }, go);
}
/* v0.34(48): 이름표의 글자(거점 · 무장 · 세력 이름)에 쓰는 글꼴 조각을 미리 받고""")
s.rep("transition: opacity .18s, transform .18s; pointer-events: none; }\n#talk.on {", "transition: opacity .18s, transform .18s; pointer-events: none; will-change: opacity, transform; }      /* v0.41(72): 제 층을 늘 갖는다 — 켜질 때마다 층이 생겼다 없어지며 글자가 다시 그려졌다 */\n#talk.on {")
s.rep("#talk.on { opacity: 1; transform: none;", "#talk.on { opacity: 1; transform: translateY(0);")

# ---------------------------------------------------------------- 74 덤
u.rep("' · 덤 +' + RANK_BONUS[r] + (tab === 'm' ? ' · 지휘 +' + fmt(r * RANK_CAP) : '') + ' · 보수 ' + (PAY_K.base + PAY_K.per * r) + '</span>' +", "' · ' + (tab === 'm' ? '통솔 · 무력 +' : '지력 · 정치 +') + RANK_BONUS[r] + (tab === 'm' ? ' · 지휘 +' + fmt(r * RANK_CAP) : '') + ' · 보수 ' + (PAY_K.base + PAY_K.per * r) + '</span>' +")
u.rep("rankTitle(tab, r) + ' — 덤 +' + RANK_BONUS[r]", "rankTitle(tab, r) + ' — ' + (tab === 'm' ? '통솔 · 무력 +' : '지력 · 정치 +') + RANK_BONUS[r]")
u.rep("' · 관직의 덤 ' + (tr === 'm' ? '통솔 · 무력' : '지력 · 정치') + ' +' + rb", "' · 관직으로 ' + (tr === 'm' ? '통솔 · 무력' : '지력 · 정치') + ' +' + rb")
u.rep("'<b>무관</b> — 통솔 · 무력의 덤, 품계마다 지휘 한도 +' + RANK_CAP : '<b>문관</b> — 지력 · 정치의 덤(지휘 한도는 '", "'<b>무관</b> — 오를수록 통솔 · 무력이 더해지고, 품계마다 지휘 한도 +' + RANK_CAP : '<b>문관</b> — 오를수록 지력 · 정치가 더해집니다(지휘 한도는 '")

# ---------------------------------------------------------------- 90 능력 막대: 한 카드의 모든 줄을 같은 너비로. 더해진 몫(보물 · 관직)은 막대 끝을 붉은 먹으로
u.rep("""  for (i = 0; i < 5; i++) { var ib = itemBonus(o, ks[i][0]) + rankBonus(o, ks[i][0]); bars += '<div class="bar' + (ib ? ' ib' : '') + '"><span>' + ks[i][1] + '</span><i><u style="width:' + Math.min(100, o[ks[i][0]]) + '%"></u></i><b>'""",
"""  var IB = ks.map(function (k) { return itemBonus(o, k[0]) + rankBonus(o, k[0]); }), anyB = IB.some(function (x) { return x > 0; });      // v0.41(90): 더한 값이 붙은 줄만 숫자 칸이 넓어 막대가 짧았다 → 하나라도 있으면 다섯 줄 모두 같은 너비
  for (i = 0; i < 5; i++) { var ib = IB[i], v0 = Math.min(100, o[ks[i][0]]); bars += '<div class="bar' + (anyB ? ' ib' : '') + '"><span>' + ks[i][1] + '</span><i><u style="width:' + (v0 - ib) + '%"></u>' + (ib ? '<u class="ad" style="width:' + ib + '%"></u>' : '') + '</i><b>'""")
s.rep(".bar i u { display: block; height: 100%; background: var(--ink); }", ".bar i { display: flex; }\n.bar i u { display: block; flex: none; height: 100%; background: var(--ink); }\n.bar i u.ad { background: var(--seal); }      /* v0.41(90): 보물 · 관직이 더한 몫 */")
s.rep(".bar i { height: 7px; background: var(--paper-3); border-radius: 1px; overflow: hidden; display: block; }\n.bar i { display: flex; }\n", ".bar i { height: 7px; background: var(--paper-3); border-radius: 1px; overflow: hidden; display: flex; }\n")

# ---------------------------------------------------------------- 93 위 줄의 큰 수
g.rep("function fmt(n) {", """/* v0.41(93) 백만부터는 줄여 적는다: 1,647,695 → 164.7만 · 12,612,601 → 1,261만 · 312,000,000 → 3.12억(아래 자리는 버린다) */
function fmtB(n) {
  n = Math.round(n); var a = Math.abs(n), sg = n < 0 ? '−' : '';
  if (a < 1000000) return fmt(n);
  if (a < 10000000) return sg + (Math.floor(a / 1000) / 10).toFixed(1).replace(/\\.0$/, '') + '만';
  if (a < 100000000) return sg + Math.floor(a / 10000).toLocaleString('en-US') + '만';
  return sg + (Math.floor(a / 1000000) / 100).toFixed(2).replace(/\\.?0+$/, '') + '억';
}
function fmt(n) {""")
u.rep("'<span>' + ico('gold') + '<b>' + fmt(g) + '</b></span><span>' + ico('food') + '<b>' + fmt(fd) + '</b></span><span>' + ico('troops') + '<b>' + fmt(t) + '</b></span><span>' + ico('dur') + '<b>' + facCities(G.player).length + '</b>성</span>';", "'<span>' + ico('gold') + '<b>' + fmtB(g) + '</b></span><span>' + ico('food') + '<b>' + fmtB(fd) + '</b></span><span>' + ico('troops') + '<b>' + fmtB(t) + '</b></span><span>' + ico('dur') + '<b>' + facCities(G.player).length + '</b>성</span>';      // v0.41(93)\n  var hrs = $('hudRes'); hrs.classList.remove('t1'); hrs.classList.remove('t2'); if (hrs.scrollWidth > hrs.clientWidth + 1) hrs.classList.add('t1'); if (hrs.scrollWidth > hrs.clientWidth + 1) hrs.classList.add('t2');      // 그래도 넘치면 사이와 글자를 줄인다 — 네 칸이 늘 보인다")
s.rep(".hud-res span { display: flex; align-items: center; color: var(--dim); }", ".hud-res.t1 { gap: 9px; font-size: 13.5px; } .hud-res.t2 { gap: 6px; font-size: 12px; letter-spacing: -.03em; }      /* v0.41(93) */\n.hud-res span { display: flex; align-items: center; color: var(--dim); }")

# ---------------------------------------------------------------- 86 보고는 일어난 일만
c.rep("'에게 일기토를 걸어왔다 — 내 차례에 답한다'", "'에게 일기토를 걸어왔다'")
c.rep("'에게 설전을 걸어왔다 — 내 차례에 답한다'", "'에게 설전을 걸어왔다'")
c.rep("을 청해 왔습니다 — 이번 턴 안에 답하십시오'", "을 청해 왔습니다'")
c.rep("군의 등용에 응하려 합니다</b> — 내 차례에 설전으로 붙잡을 수 있습니다'", "군의 등용에 응하려 합니다</b>'")
u.rep("' · 이번 턴 안에 답해야 합니다', go: ['duelask'", "'', go: ['duelask'")
u.rep("' · 이번 턴 안에 답해야 합니다', go: ['talkask'", "'', go: ['talkask'")
u.rep("s: '이번 턴 안에 답해야 합니다 · 우호 ' + relOf(f, x.from)", "s: '우호 ' + relOf(f, x.from)")

# ---------------------------------------------------------------- 79 전리품은 싸움 장면 뒤에
c.rep("ev({ t: 'news', f: G.player, c: p.c, r: p.r, text: '<b>전리품</b>", "ev({ t: 'news', loot: 1, f: G.player, c: p.c, r: p.r, text: '<b>전리품</b>")
u.rep("""      if ((c.t === 'act' && c.res && c.res.fell && c.res.tbase === e.b) || (c.t === 'move' && c.into === e.b)) { evs.splice(i, 1); evs.splice(j, 0, e); i--; break; }      // 빼면 c 가 j - 1 로 당겨진다 → j 에 넣으면 c 바로 뒤
    }
  }
""", """      if ((c.t === 'act' && c.res && c.res.fell && c.res.tbase === e.b) || (c.t === 'move' && c.into === e.b)) { evs.splice(i, 1); evs.splice(j, 0, e); i--; break; }      // 빼면 c 가 j - 1 로 당겨진다 → j 에 넣으면 c 바로 뒤
    }
  }
  /* v0.41(79): 전리품도 규칙 쪽에서는 싸움보다 먼저 적힌다(사로잡는 순간) → 그 싸움(공격 · 망루)의 장면 뒤로, 그 싸움으로 거점이 떨어졌으면 함락 장면 뒤로 */
  for (i = evs.length - 1; i >= 0; i--) {
    e = evs[i]; if (e.t !== 'news' || !e.loot || e.moved) continue;
    for (j = i + 1; j < evs.length && evs[j].t !== 'act' && evs[j].t !== 'tower' && evs[j].t !== 'fall' && evs[j].t !== 'move'; j++) { /* 싸움을 찾는다 */ }
    if (j >= evs.length) continue;
    while (j + 1 < evs.length && (evs[j + 1].t === 'fall' || (evs[j + 1].t === 'news' && evs[j + 1].loot && evs[j + 1].moved))) j++;
    e.moved = 1; evs.splice(i, 1); evs.splice(j, 0, e);
  }
""")
u.rep("  for (var i = 0; i < evs.length; i++) {\n    var e = evs[i]; if (e.t !== 'fall') continue;\n    for (var j = i + 1;", "  var i, j, e;\n  for (i = 0; i < evs.length; i++) {\n    e = evs[i]; if (e.t !== 'fall') continue;\n    for (j = i + 1;")

# ---------------------------------------------------------------- 91 죽음의 장면
c.rep("  if (f === G.player && !G.aiOnly) ev({ t: 'news', f: f, c: p.c, r: p.r, warn: 1, text: '<b>' + josa(o.n, '이가') + ' 세상을 떠났습니다</b> — ' + word + ' (향년 ' + age + '세)' });",
      "  if (f === G.player && !G.aiOnly) ev({ t: 'died', f: f, c: p.c, r: p.r, id: o.id, word: word, age: age, cap: cap ? 1 : 0, at: G.bases[o.loc] ? G.bases[o.loc].n : '' });      // v0.41(91): 초상과 함께")
c.rep("    if (!G.aiOnly) ev({ t: 'news', f: f, c: p.c, r: p.r, warn: 1, text: '<b>' + old.n + ' ' + word + '</b> (향년 ' + age + '세) — 뒤를 이을 사람이 없습니다' });", "    if (!G.aiOnly) ev({ t: 'died', f: f, c: p.c, r: p.r, id: old.id, word: word, age: age, lord: 1, heir: -1 });")
c.rep("  if (!G.aiOnly) ev({ t: 'news', f: f, c: p.c, r: p.r, warn: f === G.player ? 1 : 0, text: '<b>' + old.n + ' ' + word + '</b> (향년 ' + age + '세) — <b>' + josa(h.n, '이가') + '</b> 뒤를 이었습니다' + (down ? ' · 충성이 흔들린 무장 ' + down + '명' : '') });", "  if (!G.aiOnly) ev({ t: 'died', f: f, c: p.c, r: p.r, id: old.id, word: word, age: age, lord: 1, heir: h.id });      // v0.41(91)")
u.rep("/* ---------- STATUS 창: 늘 떠 있는 세력 현황 + 지금 할 일 ---------- */", """/* ---------- v0.41(91) 죽음의 장면 ----------
   (12-17 22:28) "누가 죽으면 초상화를 보여주면서 죽었다고 해"
   내 무장(옥에 갇힌 사람까지) · 모든 군주 · 참수된 사람. 멸망 화면과 같은 층(#fallen)을 쓴다. 내 사람이면 누를 때까지, 남의 군주면 잠깐 떴다가 넘어간다.
   e = { id, f, word: 병사 | 노환으로 별세 | 참수, age, lord, heir, cap, at, by } */
function showDied(e, then, autoMs) {
  var el = $('fallen'), o = off(e.id), F = e.f >= 0 ? G.factions[e.f] : null;
  if (!el || !o) { if (then) then(); return; }
  if (FALLEN) hideFallen(true);
  var url = (typeof sceneUrl === 'function' && sceneUrl(o.por)) || POR_URL[o.por] || '', hr = e.heir !== undefined && e.heir >= 0 ? off(e.heir) : null, ax = e.word === '참수';
  var who = F ? '<b style="color:' + F.color + '">' + F.name + '</b>군' + (e.lord ? '의 군주' : (e.title ? ' ' + e.title : '')) : (e.was || '재야');
  var how = ax ? (e.by >= 0 ? facName(e.by) + '군에게 참수당했습니다' : '참수당했습니다') : (e.word === '병사' ? '병으로 세상을 떠났습니다' : '노환으로 세상을 떠났습니다');
  porReady(url, 400, function () {
    el.innerHTML = '<div class="fl-in died"><div class="fl-date">' + dateStr() + '</div><div class="fl-pic"><i' + (url ? ' style="background-image:url(' + url + ')"' : '') + '></i><span class="fl-seal">' + (ax ? '斬' : '卒') + '</span></div>' +
      '<h2>' + o.n + '</h2><p class="fl-n">' + who + (e.age ? ' · 향년 ' + e.age + '세' : '') + '</p><p>' + (e.cap && e.at ? e.at + '의 옥에서 ' : '') + how + '.</p>' +
      (e.lord ? '<p class="fl-n">' + (hr ? '<b>' + josa(hr.n, '이가') + '</b> 뒤를 이었습니다' : '뒤를 이을 사람이 없습니다') + '</p>' : '') + (e.note ? '<p class="fl-n">' + e.note + '</p>' : '') +
      '<button class="btn" type="button">확인</button></div>';
    el.hidden = false; el.offsetWidth; el.classList.add('on');
    FALLEN = { then: then || null, t: autoMs ? setTimeout(function () { hideFallen(); }, autoMs) : 0, f: e.f };
    sfx('gong');
  });
}
/* 재생을 건너뛴 턴: 내 사람의 죽음은 열흘이 끝난 뒤 하나씩 보여 준다 */
function diedNext(L, cb) { if (!L || !L.length) { cb(); return; } var e = L.shift(); showDied(e, function () { setTimeout(function () { diedNext(L, cb); }, 60); }, 0); }

/* ---------- STATUS 창: 늘 떠 있는 세력 현황 + 지금 할 일 ---------- */""")
u.rep("  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask' || e.t === 'grown') return 2;", "  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask' || e.t === 'grown' || e.t === 'died') return 2;")
u.rep("  } else if (e.t === 'grown') {                                      // v0.37(27)", """  } else if (e.t === 'died') {                                       // v0.41(91): 초상과 함께. 내 사람이면 누를 때까지
    focus(e.c, e.r, pg(function () {
      setCaption(e.f, '<b>' + josa(off(e.id).n, '이가') + ' 세상을 떠났습니다</b>', e.f === G.player ? 'hit' : '');
      requestDraw(); e.seen = 1; showDied(e, pg(cb), e.f === G.player ? 0 : 2600);
    }));
  } else if (e.t === 'grown') {                                      // v0.37(27)""")
u.rep("    if (P.skip) { P.batch = []; if (!s) { finishPlayback(); return; } continue; }", "    if (P.skip) { evs.forEach(function (x) { if (x.t === 'died' && x.f === G.player && !x.seen) (P.died = P.died || []).push(x); }); P.batch = []; if (!s) { finishPlayback(); return; } continue; }")
u.rep("  var after = function () { askNext(function () { succShow(function () { showReport(REPORT); }); }); };", "  var after = function () { diedNext(P.died, function () { askNext(function () { succShow(function () { showReport(REPORT); }); }); }); };      // v0.41(91): 건너뛴 사이에 떠난 내 사람부터\n  ")
s.rep(".fl-seal { position: absolute; right: -4%;", ".fl-in.died .fl-pic i { filter: grayscale(1) contrast(1.02) brightness(1.02); opacity: .82; }\n.fl-in.died h2 { letter-spacing: .1em; }\n.fl-in.died .fl-seal { background: var(--ink); }      /* v0.41(91): 죽음은 먹빛 낙관 */\n.fl-seal { position: absolute; right: -4%;")

# ---------------------------------------------------------------- 84 포로는 등용 창에서
i = u.s.index("function flowCaptive(b) {"); j = u.s.index("/* ---------- v0.32 구름이 덮였다 걷히는 전환 ---------- */")
u.s = u.s[:i] + """/* v0.41(84): 포로의 해방 · 참수 — 등용 창에서 포로를 고르면 나온다(따로 있던 [포로] 창은 없앴다). 둘 다 따로 묻는 창으로 한 번 더 확인한다. 쉬는 무장이 없어도 된다 */
function capActs(t) { return '<div class="cpx"><span>포로 — ' + G.bases[t.loc].n + (originTxt(t) ? ' · ' + originTxt(t) : '') + '</span><button class="btn" type="button" data-a="cprel">해방</button><button class="btn" type="button" data-a="cpexe">참수</button></div>'; }
function capAsk(b, t, kind) {
  var ex = kind === 'execute', wasL = ex && G.factions.some(function (F) { return F.lord === t.id; });
  showDialog({
    render: function () {
      return dlgHead(josa(t.n, '을를') + (ex ? ' 참수합니까?' : ' 풀어 줍니까?')) + '<div class="dlg-b"><div class="card">' + sceneTag(t) + '<div><p><b>' + t.n + '</b>' + (t.sk ? ' <span class="ski on">' + t.sk + '</span>' : '') + '</p><p class="note">' + (originTxt(t) || '포로') + ' · ' + G.bases[t.loc].n + '</p>' + st5(t) + '</div></div>' +
        '<ul class="plain">' + (ex ? '<li><b>되돌릴 수 없습니다.</b> 세상에서 사라집니다.</li>' + (wasL ? '<li><b class="bad">군주였던 사람입니다</b> — 그 신하였던 무장들이 우리의 등용에 잘 응하지 않습니다(' + TIES.grudge + ', 인연이 있던 무장은 거의 불가).</li>' : '') : '<li>제 세력이 남아 있으면 그리로 돌아가고, 없으면 재야로 흩어집니다.</li><li>되돌릴 수 없습니다.</li>') + '</ul></div>' +
        '<div class="dlg-f"><div class="pv"></div><button class="btn" type="button" data-a="close">그만두기</button><button class="btn pri" type="button" data-a="yes">' + (ex ? '참수' : '해방') + '</button></div>';
    },
    on: { yes: function () {
      var hb = G.bases[t.loc], F0 = t.f, was = originTxt(t), age = ageOf(t), say0 = sayLine(t, 'released'), r = cmdCaptive(hb, t.id, kind);
      if (!r.ok) return toast(r.msg);
      closeDialog(); refreshSheet(); refreshHud(); saveGame();
      if (ex) showDied({ id: t.id, f: F0, word: '참수', age: age, by: G.player, was: was, at: hb.n }, function () { afterAction(); }, 0);
      else { sfx('good'); talk(t, say0, josa(t.n, '을를') + ' 풀어 주었습니다'); afterAction(); }
    } }
  }, true);
}

""" + u.s[j:]
u.rep("captive: function () { flowCaptive(B()); }, ", "")
u.rep(" + (cp ? cmd('captive', '포로', cp + '명') : '') + '</div>' + govLine +", " + '</div>' + govLine +")
u.rep("      if (farT && !canPoach(b, t)) return toast('지금은 권할 수 없습니다 — 자리를 옮겼습니다');\n", """      if (farT && !canPoach(b, t)) return toast('지금은 권할 수 없습니다 — 자리를 옮겼습니다');
      var capM = t.st === 'captive' && t.capF === b.owner, capOn = capM ? { cprel: function () { capAsk(b, t, 'release'); }, cpexe: function () { capAsk(b, t, 'execute'); } } : null;      // v0.41(84)
      if (capM && !idleOfficers(b).length) { showDialog({ render: function () { return dlgHead(t.n + ' — 포로') + '<div class="dlg-b"><div class="card">' + sceneTag(t) + '<div><p><b>' + t.n + '</b></p>' + st5(t) + apt5(t) + '</div></div><p class="note">쉬는 무장이 없어 지금은 권할 수 없습니다</p>' + capActs(t) + '</div>'; }, on: capOn }, true); return; }
""")
u.rep("      if (w) return toast(t.n + ' — ' + w + (farT && !askWait(t) ? '이라 응하지 않습니다' : ''));\n", "      if (w && !(t.st === 'captive' && t.capF === b.owner)) return toast(t.n + ' — ' + w + (farT && !askWait(t) ? '이라 응하지 않습니다' : ''));\n")
u.rep("      pickOfficers({ push: true, title: t.n + ' 등용 — 누구를 보낼까요',", "      if (capM && w) { showDialog({ render: function () { return dlgHead(t.n + ' — 포로') + '<div class=\"dlg-b\"><div class=\"card\">' + sceneTag(t) + '<div><p><b>' + t.n + '</b></p>' + st5(t) + apt5(t) + '</div></div><p class=\"note\">이번 달에는 이미 권했습니다 — 다음 달에 다시 권할 수 있습니다</p>' + capActs(t) + '</div>'; }, on: capOn }, true); return; }\n      pickOfficers({ push: true, top: capM ? capActs(t) : '', topOn: capOn, title: t.n + ' 등용 — 누구를 보낼까요',")
u.rep("list = sorted(), i, j, h = dlgHead(opts.title) + '<div class=\"dlg-b tbl\">", "list = sorted(), i, j, h = dlgHead(opts.title) + (opts.top || '') + '<div class=\"dlg-b tbl\">")
u.rep("  showDialog({\n    render: function () {\n      var list = sorted(), i, j,", "  var D41 = {\n    render: function () {\n      var list = sorted(), i, j,")
u.rep("""        if (cb(os) === false && !MODAL) { MSTACK = stk; MODAL = m; paintDialog(sc); }   // 명령이 안 됐으면(금·행동력 부족 등) 표를 그대로 둔다
      }
    }
  }, !!opts.push);
}""", """        if (cb(os) === false && !MODAL) { MSTACK = stk; MODAL = m; paintDialog(sc); }   // 명령이 안 됐으면(금·행동력 부족 등) 표를 그대로 둔다
      }
    }
  };
  for (var tk in (opts.topOn || {})) D41.on[tk] = opts.topOn[tk];      // v0.41(84): 표 위에 덧붙인 줄의 단추
  showDialog(D41, !!opts.push);
}""")
u.rep("  if (direct) { if (!idleOfficers(b).length) return toast('쉬는 무장이 없어 지금은 권할 수 없습니다'); pickFor(direct); return; }", "  if (direct) { if (!idleOfficers(b).length && direct.st !== 'captive') return toast('쉬는 무장이 없어 지금은 권할 수 없습니다'); pickFor(direct); return; }")
u.rep("h += offRow(t, mixo({ a: 't', dim: !!w, badge: t.st === 'captive'", "h += offRow(t, mixo({ a: 't', dim: !!w && t.st !== 'captive', badge: t.st === 'captive'")

# ---------------------------------------------------------------- R7 턴을 넘기기 전의 요약
i = u.s.index("function doEndTurn() {"); j = u.s.index("/* 재생 중 콜백 보호: 재생이 끝났으면 무시")
u.s = u.s[:i] + """/* v0.41(R7): 첫 누름에 알림 한 줄 대신 요약 판이 단추 위에 뜬다 — 줄을 누르면 그리로 간다. 한 번 더 누르면 턴을 넘긴다. 다른 곳을 누르면 닫힌다.
   명령을 기다리는 부대가 있으면 전처럼 늘 묻고, 위험(바닥나는 병량 · 코앞의 적 · 떠날 듯한 무장)만 있을 때는 새로 생긴 것이 있을 때만 묻는다 */
function endRisks() {
  var f = G.player, out = [], us = directUnits(f), pend = pendingUnits();
  if (pend.length) out.push({ k: 'pend', n: pend.length, t: '명령을 기다리는 부대', v: pend.length + '부대', go: ['unit', pend[0].id] });
  us.filter(function (x) { return x.troops > 0 && x.type !== 'trans' && unitFoodTurns(x) <= 3; }).sort(function (x, y) { return unitFoodTurns(x) - unitFoodTurns(y); }).slice(0, 3).forEach(function (x) { var d = unitFoodTurns(x); out.push({ k: 'food' + x.id + (d <= 1 ? '!' : ''), t: uName(x) + '의 병량', v: d < 1 ? '바닥' : days(Math.floor(d)) + '치', hot: d <= 1, go: ['unit', x.id] }); });
  directBases(f).map(function (b) { return { b: b, e: enemyUnitsNear(f, b.c, b.r, 2) }; }).filter(function (x) { return x.e.length; }).slice(0, 3).forEach(function (x) { var t = 0; x.e.forEach(function (e) { t += e.troops; }); out.push({ k: 'near' + x.b.id, t: x.b.n + '에 닿은 적', v: x.e.length + '부대 ' + fmtK(t), hot: 1, go: ['base', x.b.id] }); });
  var low = facOfficers(f).filter(function (o) { return !isLord(o) && !bondOf(o) && o.loy < POACH.low41 && (o.st === 'active' || o.st === 'travel'); }).sort(function (x, y) { return x.loy - y.loy; });
  if (low.length) out.push({ k: 'loy' + low[0].id, t: '떠날 수 있는 무장', v: low[0].n + ' ' + low[0].loy + (low.length > 1 ? ' 외 ' + (low.length - 1) : ''), go: ['base', low[0].loc, 'men'] });
  return out;
}
function endqHide() { var e = $('endq'); if (e) e.classList.remove('on'); }
function endqOn() { var e = $('endq'); return !!e && e.classList.contains('on'); }
function doEndTurn() {
  if (UI.busy || !G || G.over || MODAL || UI.play) return;
  if (!endqOn()) {
    var L = endRisks(), seen = UI.endSeen || (UI.endSeen = {}), fresh = L.some(function (x) { return x.k === 'pend' || !seen[x.k]; }); UI.endSeen = {}; L.forEach(function (x) { UI.endSeen[x.k] = 1; });
    var sig = G.turn + ':' + pendingUnits().length;
    if (fresh && endAsk !== sig) {
      endAsk = sig;
      $('endq').innerHTML = '<div class="eq-h">턴을 넘기기 전에</div>' + L.map(function (x, i) { return '<button type="button" data-i="' + i + '"' + (x.hot ? ' class="hot"' : '') + '><span>' + x.t + '</span><b>' + x.v + '</b></button>'; }).join('') + '<div class="eq-f">한 번 더 누르면 턴을 넘깁니다</div>';
      UI.endL = L; $('endq').classList.add('on'); sfx('ui'); return;
    }
  }
  endAsk = ''; endqHide();
  clearRet(); clearSel();
  startPlayback();
}
document.addEventListener('click', function (e) {              // 줄 = 그리로 간다 · [턴 종료] = 제 일 · 그 밖의 곳 = 닫힌다
  if (!endqOn()) return; var t = e.target, el = t.closest ? t.closest('#endq [data-i]') : null;
  if (el) { var x = UI.endL[+el.getAttribute('data-i')]; endqHide(); if (x && x.go && !UI.busy) goTodo(x.go); return; }
  if (t.closest && (t.closest('#btnEnd') || t.closest('#endq'))) return;
  endqHide();
}, true);
""" + u.s[j:]
h.rep('  <section id="sheet" aria-label="STATUS 창"></section>\n', '  <section id="sheet" aria-label="STATUS 창"></section>\n  <div id="endq" role="status"></div>\n')
d = F('src/data.js')
import re
m = re.search(r"POACH = \{", d.s); assert m
d.s = d.s[:m.end()] + " low41: 60," + d.s[m.end():]
s.s += """
/* v0.41(R7) 턴을 넘기기 전의 요약 */
#endq { position: absolute; right: 8px; bottom: calc(var(--barh) + env(safe-area-inset-bottom, 0px) + 8px); z-index: 13; width: min(300px, calc(100% - 16px)); display: none; padding: 8px 10px; background-color: var(--paper); background-image: var(--hanji); background-size: 240px 240px; border: 1px solid var(--ink); border-radius: 3px; box-shadow: 0 0 0 3px var(--paper), 0 0 0 4px var(--line-2), 0 8px 22px #1b1a1848; }
#endq.on { display: block; }
#endq .eq-h { font: 900 15px var(--font-display); color: var(--ink); margin-bottom: 2px; }
#endq button { display: flex; width: 100%; min-height: 40px; align-items: center; justify-content: space-between; gap: 10px; padding: 4px 2px; background: none; border: 0; border-bottom: 1px solid var(--line); font: 600 14px var(--font-body); color: var(--ink-2); text-align: left; }
#endq button b { color: var(--ink); font-weight: 800; white-space: nowrap; } #endq button.hot b { color: var(--seal); }
#endq .eq-f { padding-top: 6px; font: 600 12.5px var(--font-body); color: var(--dim); text-align: right; }
/* v0.41(84) 등용 창의 포로 줄 */
.cpx { display: flex; align-items: center; gap: 8px; padding: 8px 14px; border-bottom: 1px solid var(--line-2); font-size: 13px; color: var(--dim); }
.cpx span { flex: 1; min-width: 0; } .cpx .btn { flex: none; min-height: 38px; padding: 0 14px; }
.dlg-b .cpx { padding: 10px 0; border-bottom: 0; }
/* v0.41(76) 등용 줄: 오른쪽 칸이 길면 줄을 바꾸고, 능력 칸은 남은 너비에 맞춘다 — 매력 · 병기 · 특기 풀이가 잘리지 않게 */
.dlg-b.rct .row .rt { white-space: normal; max-width: 34%; line-height: 1.3; }
.dlg-b.rct .row .rt b { white-space: nowrap; }
.dlg-b.rct .row .nm { display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 5px; }
.dlg-b.rct .row .nm .skg { white-space: normal; margin-left: 0; }
"""
for x in (c, u, g, s, h, d): x.save()
print('s5 ok')
