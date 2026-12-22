# -*- coding: utf-8 -*-
"""v0.43(99) 화면: 연합이 서고 흩어지는 장면 · 외교 창의 연합과 군주의 뜻 · 할 일 · 군사의 말 · 도움말"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js'); d.rep("var GAME_VERSION = 'v0.42';", "var GAME_VERSION = 'v0.43';"); d.save()

u = F('src/ui_panels.js')
# ---------- 장면 ----------
u.rep("/* 재생을 건너뛴 턴: 내 사람의 죽음은 열흘이 끝난 뒤 하나씩 보여 준다 */\nfunction diedNext(L, cb) { if (!L || !L.length) { cb(); return; } var e = L.shift(); showDied(e,", """/* ---------- v0.43(99) 연합의 장면 ----------
   e = { on: 1 | 0, vs, lead, mem, turns | why }. 나를 겨눈 연합이면 누를 때까지, 남의 일이면 잠깐. 멸망 · 죽음과 같은 층(#fallen) */
function coalMine(e) { return e.vs === G.player || (e.mem || []).indexOf(G.player) >= 0; }
function facB(f) { return '<b style="color:' + G.factions[f].color + '">' + G.factions[f].name + '</b>'; }
function showCoal(e, then, autoMs) {
  var el = $('fallen'), F = G.factions[e.lead], V = G.factions[e.vs], o = F ? off(F.lord) : null, me = G.player;
  if (!el || !o || !V) { if (then) then(); return; }
  if (FALLEN) hideFallen(true);
  var url = (typeof sceneUrl === 'function' && sceneUrl(o.por)) || POR_URL[o.por] || '', oth = e.mem.filter(function (m) { return m !== e.lead; }), my = e.vs === me;
  porReady(url, 400, function () {
    el.innerHTML = '<div class="fl-in coal"><div class="fl-date">' + dateStr() + '</div><div class="fl-pic"><i' + (url ? ' style="background-image:url(' + url + ')"' : '') + '></i><span class="fl-seal">' + (e.on ? '盟' : '散') + '</span></div>' +
      '<h2><small>반(反)</small> ' + V.name + ' 연합' + (e.on ? '' : '이 흩어졌습니다') + '</h2>' +
      (e.on ? '<p>' + josa(o.n, '이가') + ' 격문을 돌렸습니다. ' + (oth.length ? oth.slice(0, 5).map(facB).join(' · ') + (oth.length > 5 ? ' 등 ' + oth.length + '세력이' : '의 군이') + ' 뜻을 함께합니다.' : '') + '</p>' +
        '<p class="fl-n">' + days(e.turns) + ' 동안 서로 치지 않고 ' + (my ? '<b>우리를</b>' : V.name + '군을') + ' 먼저 노립니다</p>' + (my ? '<p class="fl-n">한 세력씩 정전을 맺으면 연합에서 빠집니다</p>' : '')
        : '<p>' + e.why + '.</p>') +
      '<button class="btn' + (my ? ' pri' : '') + '" type="button">확인</button></div>';
    el.hidden = false; el.offsetWidth; el.classList.add('on');
    FALLEN = { then: then || null, t: autoMs ? setTimeout(function () { hideFallen(); }, autoMs) : 0, f: e.vs };
    sfx('gong'); if (e.on) sfx('drum');
  });
}
/* 재생을 건너뛴 턴: 내 사람의 죽음은 열흘이 끝난 뒤 하나씩 보여 준다(v0.43: 나와 얽힌 연합도) */
function diedNext(L, cb) { if (!L || !L.length) { cb(); return; } var e = L.shift(); (e.t === 'coal' ? showCoal : showDied)(e,""")
u.rep("evs.forEach(function (x) { if (x.t === 'died' && x.f === G.player && !x.seen) (P.died", "evs.forEach(function (x) { if (((x.t === 'died' && x.f === G.player) || (x.t === 'coal' && coalMine(x))) && !x.seen) (P.died")
u.rep("e.t === 'ask' || e.t === 'grown' || e.t === 'died') return 2;", "e.t === 'ask' || e.t === 'grown' || e.t === 'died' || e.t === 'coal') return 2;")
u.rep("  } else if (e.t === 'grown') {                                      // v0.37(27)", """  } else if (e.t === 'coal') {                                       // v0.43(99)
    setCaption(-1, '<b>반(反) ' + facName(e.vs) + ' 연합' + (e.on ? '' : '이 흩어졌습니다') + '</b>', 'big', e.lead);
    e.seen = 1; showCoal(e, pg(cb), coalMine(e) ? 0 : (e.on ? 4200 : 2600));
  } else if (e.t === 'grown') {                                      // v0.37(27)""")

# 날짜가 넘어가는 때에 생긴 일(병으로 떠난 무장 · 연구를 마침 · 아이의 탄생 · 연합 …)은 0.42 까지 재생에서 버려졌다 — 날짜 띠 뒤에 이어서 보여 준다(0.41 의 죽음의 장면이 건너뛴 턴에만 나오던 까닭)
u.rep("    if (s.kind === 'round') { presentRound(pg(pump)); return; }", "    if (s.kind === 'round') { presentRound(pg(function () { if (show.length && ROUND_K.on) presentEvents(show, pg(pump)); else pump(); })); return; }      // v0.43: 날짜가 넘어가며 생긴 일도 보여 준다")
u.rep("function pumpShow(s, show, onlyMoves) {", "var ROUND_K = { on: 1 };                                          // v0.43: 0 이면 날짜가 넘어가며 생긴 일을 재생에서 건너뛴다(앞선 시험들이 같은 길로 흐르도록 — tests/browser.py 의 ROUND)\nfunction pumpShow(s, show, onlyMoves) {")

# ---------- 외교 창 ----------
u.rep("  if (x >= 0) h.push('<em>' + facName(x) + '군을 치기로 함' + (brief ? '' : ' ' + days(dipAimLeft(f))) + '</em>');",
      "  if (x >= 0) h.push('<em>' + facName(x) + '군을 치기로 함' + (brief ? '' : ' ' + days(dipAimLeft(f))) + '</em>');\n  var cv = coalVsOf(f); if (cv >= 0) h.push('<em>' + (cv === G.player ? '우리를 겨눈 연합' : '반(反) ' + facName(cv) + ' 연합') + (G.coal.lead === f ? '의 맹주' : '') + '</em>');      // v0.43(99)")
u.rep("""      h += '<div class="sec">세력 <em class="cnt">' + fs.length + '</em></div><div class="rows dipl">';""",
      """      h += coalNote();
      h += '<div class="sec">세력 <em class="cnt">' + fs.length + '</em></div><div class="rows dipl">';""")
u.rep("/* 외교 창: 세력 표 */\n", """/* v0.43(99) 외교 창의 연합 한 토막 */
function coalNote() {
  var C = coalNow(); if (!C) return ''; var me = G.player, L = coalMems(C), my = C.vs === me, mine = C.mem.indexOf(me) >= 0;
  return '<div class="coaln' + (my ? ' bad' : '') + '"><b>반(反) ' + facName(C.vs) + ' 연합</b> <small>' + days(C.until - G.turn) + ' 남음</small><br>' + L.map(function (f) { return facChip(f) + (f === C.lead ? '<i>맹주</i>' : ''); }).join(' ') +
    '<p class="note">' + (my ? '서로 치지 않고 우리를 먼저 노립니다. 한 세력씩 정전을 맺으면 빠지고, 둘이 남지 않으면 흩어집니다.' : (mine ? '우리도 들어 있습니다. 기한까지 서로 치지 않습니다. ' + facName(C.vs) + '군과 협정을 맺으면 빠집니다.' : '서로 치지 않고 ' + facName(C.vs) + '군을 먼저 노립니다.')) + '</p></div>';
}
/* 외교 창: 세력 표 */
""")
u.rep("(dipBusy(t, me) ? ' · <em>다른 세력과 싸우는 중</em>' : '') + '</div>' + pactsLine(t)", "(dipBusy(t, me) ? ' · <em>다른 세력과 싸우는 중</em>' : '') + '</div><div class=\"pw\">' + L.n + '의 뜻 · ' + ambWord(t) + '</div>' + pactsLine(t)")
u.rep("(x.busy ? ' · 저쪽이 싸우는 중 ' + sg(x.busy) : '');", "(x.busy ? ' · 저쪽이 싸우는 중 ' + sg(x.busy) : '') + (x.coal ? ' · 우리를 겨눈 연합 ' + sg(x.coal) : '');")
u.rep("var p = pactOf(f, i); if (p) out.push({ f: i, t: p.t, left: p.until - G.turn }); }", "var p = pactOf(f, i); if (p && !(p.coal && p.t === 'truce' && coalVsOf(f) >= 0 && coalVsOf(i) === coalVsOf(f))) out.push({ f: i, t: p.t, left: p.until - G.turn }); }      // v0.43: 연합의 맹세로 맺은 정전은 '연합' 한마디로 갈음한다")
# 격문에 답하기
u.rep("function flowDipOffer(from, kind) {\n  var L = facLord(from), me = G.player;\n", """function flowDipOffer(from, kind) {
  if (kind === 'coal') return flowCoalOffer(from);
  var L = facLord(from), me = G.player;
""")
u.rep("/* v0.16: AI 가 걸어온 일기토에 답한다.", """/* v0.43(99) 나에게도 온 격문 */
function flowCoalOffer(from) {
  var L = facLord(from), me = G.player;
  showDialog({
    render: function () {
      var C = coalNow(), live = C && dipOffers().some(function (x) { return x.from === from && x.kind === 'coal'; });
      return dlgHead(facName(from) + '군의 격문') + '<div class="dlg-b">' + (C ? sayRow(L, facName(C.vs) + '의 기세를 그대로 두면 천하가 그의 것이 되오. 함께 칩시다.', '반(反) ' + facName(C.vs) + ' 연합 · ' + days(C.until - G.turn)) + '<p>' + coalMems(C).map(function (f) { return facChip(f); }).join(' ') + '</p>' : '') +
        '<ul class="plain"><li><b>들면</b> 기한까지 연합의 세력들과 서로 치지 않습니다.</li>' + (C ? '<li>' + facName(C.vs) + '군을 꼭 쳐야 하는 것은 아닙니다. 그 군과 협정을 맺으면 빠집니다.</li>' : '') + '<li><b>물리치면</b> 우호 −' + DIP_K.refuse + '</li></ul>' +
        (live ? '<div class="cmds two"><button class="cmd pri" type="button" data-a="yes"><b>연합에 든다</b></button><button class="cmd" type="button" data-a="no"><b>물리친다</b></button></div>' : '<p class="note bad">이미 지나간 격문입니다</p>') + '</div>';
    },
    on: {
      yes: function () { var C = coalNow(), r = dipAnswer(from, 'coal', true); closeDialog(); if (!r.ok) return toast(r.msg); sfx('gong'); talk(L, sayLine(L, 'dipYes'), '반(反) ' + facName(C.vs) + ' 연합에 들었습니다 — ' + days(C.until - G.turn)); refreshSheet(); afterAction(); requestDraw(); },
      no: function () { var r = dipAnswer(from, 'coal', false); closeDialog(); if (!r.ok) return toast(r.msg); sfx('ui'); toast('격문을 물리쳤습니다 (우호 −' + DIP_K.refuse + ')'); refreshSheet(); afterAction(); }
    }
  }, true);
}
/* v0.16: AI 가 걸어온 일기토에 답한다.""")
# 할 일
u.rep("  dipOffers().forEach(function (x) {                            // v0.14: AI 가 청해 온 정전 · 동맹\n", """  var CO = coalNow();                                              // v0.43(99): 우리를 겨눈 연합
  if (CO && CO.vs === f && all.length) { var CL = coalMems(CO), ct = bs.filter(function (b) { return b.kind === 'city'; })[0] || all[0]; if (CL.length) out.push({ cls: 'warn', ic: '盟', t: '우리를 겨눈 연합 — ' + facName(CO.lead) + ' 등 ' + CL.length + '세력', s: days(CO.until - G.turn) + ' 남음 · 정전을 맺으면 빠집니다', go: ['dipall', ct.id], lb: '외교', info: 1 }); }
  dipOffers().forEach(function (x) {                            // v0.14: AI 가 청해 온 정전 · 동맹
""")
u.rep("  else if (g[0] === 'dip') flowDipOffer(g[1], g[2]);", "  else if (g[0] === 'dip') flowDipOffer(g[1], g[2]);\n  else if (g[0] === 'dipall') { gotoBase(G.bases[g[1]], 'home'); flowDip(G.bases[g[1]]); }      // v0.43(99)")
# 도움말
u.rep("외교 창의 세력마다 누구와 협정을 맺었는지 적혀 있습니다.</li></ul>'", "외교 창의 세력마다 누구와 협정을 맺었는지 적혀 있습니다.</li>' +\n  '<li><b>큰 세력과 연합</b> — 야심 있는 군주는 약한 이웃을 정해 여러 성의 병력을 모아 칩니다. 도시 하나만 남은 세력은 훨씬 큰 이웃에게 항복하기도 합니다. 한 세력이 너무 커지면(우리는 도시 ' + COAL_K.cities.normal + '개부터 — 쉬움 ' + COAL_K.cities.easy + ' · 어려움 ' + COAL_K.cities.hard + '. 둘째보다 ' + COAL_K.lead + '배는 많아야) 이웃들이 연합해 ' + (COAL_K.turns * 10) + '일 동안 그 세력을 먼저 노립니다. 한 세력씩 정전을 맺으면 빠집니다.</li></ul>'")
u.save()

# 군사의 말: 연합을 푸는 법(지력 90 부터 — 형세)
c = F('src/core.js')
c.rep("  // 여러 수: 지금은 못 치는 가장 약한 이웃 성\n", """  // v0.43(99) 우리를 겨눈 연합: 가장 떼어 내기 쉬운 세력
  var CO = coalNow();
  if (CO && CO.vs === f) { var pe = coalMems(CO).filter(function (m) { return !dipCan(f, m, 'truce'); }).map(function (m) { return { f: m, p: dipChance(f, m, 'truce', null) }; }).sort(function (x, y) { return y.p - x.p || x.f - y.f; })[0]; if (pe) add('coal', bs[0], 69, { f: pe.f, lead: CO.lead, n: coalMems(CO).length, rel: relOf(f, pe.f) }); }
  // 여러 수: 지금은 못 치는 가장 약한 이웃 성
""")
c.save()
u = F('src/ui_panels.js')
u.rep("  } else if (c.kind === 'famine') {", """  } else if (c.kind === 'coal') {                                    // v0.43(99)
    go = ['dipfac', b.id, x.f]; tip = '연합에서 ' + facName(x.f) + '군 떼어 내기';
    say = x.n + '세력이 우리를 겨누고 있습니다. 한꺼번에 막기보다 하나씩 떼어 내십시오. ' + facName(x.f) + '군이 가장 흔들리기 쉽습니다' + (x.rel < 50 ? ' — 먼저 선물로 마음을 풀고 정전을 청하십시오.' : '. 정전을 청하십시오.');
  } else if (c.kind === 'famine') {""")
u.save()

s = F('src/style.css')
s.s = s.s.rstrip() + """
/* ---------- v0.43(99) 연합 ---------- */
#fallen .coal h2 small { font: 700 17px var(--font-display); color: #8e2a22; }
.fl-in.coal .fl-pic i { filter: grayscale(1) contrast(1.04) brightness(1.02); opacity: .9; }
.coaln { margin: 8px 0 4px; padding: 8px 10px; border-left: 3px solid #6b655a; background: #0000000a; line-height: 1.7; }
.coaln.bad { border-left-color: var(--seal, #8e2a22); }
.coaln small { color: #6b655a; }
.coaln i { font: 700 11px var(--font-body); color: #8e2a22; margin-left: 3px; }
.coaln .note { margin: 4px 0 0; }
"""
s.save()
w = F('pwa/sw.js')
print('s3 ok', w.s[:120].replace('\n', ' '))
