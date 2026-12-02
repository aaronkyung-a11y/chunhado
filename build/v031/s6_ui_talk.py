# -*- coding: utf-8 -*-
"""v0.31 화면 ② — 설전의 쓸모(25).
   a 대상 창의 [설전] 단추(일기토 다음) · 걸면 설전 화면에서 수를 고른다        b 걸어온 설전에 답하는 창(지금 할 일 · 내 차례 첫머리)
   c 포로 창의 [등용] 단추(등용 → 보낼 사람 → [설전] 은 0.13 부터 있다)        d 붙잡는 창(설전으로 붙잡는다 / 보내 준다)        e 외교 창의 [항복 권고]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
# ---------------- a 대상 창의 단추
u.rep("""    var ta1 = terr(u.c, u.r);
    for (var pi1 = 0; pi1 < PLOY_FOE.length; pi1++) {""",
      """    var dbOk = debateTargets(u).some(function (x) { return x.u === t.u; }), dbI = uTalker(u).int + ' : ' + uTalker(t.u).int;      // v0.31 설전
    out.push({ kind: 'debate', label: '설전', sub: !dbOk ? (d > 1 ? '옆 칸에서만' : '응할 수 없는 상대') : (u.morale < TALK_K.ask ? '기력 부족' : '응할 확률 <em class="pc">' + pcT(debateChance(u, t.u)) + '</em> · 지력 ' + dbI), ok: dbOk && u.morale >= TALK_K.ask });
    var ta1 = terr(u.c, u.r);
    for (var pi1 = 0; pi1 < PLOY_FOE.length; pi1++) {""")
u.rep("""    else if (a.kind === 'challenge') res = unitChallenge(u, t);""",
      """    else if (a.kind === 'challenge') res = unitChallenge(u, t);
    else if (a.kind === 'debate') res = unitDebate(u, t);            // v0.31""")
u.rep("""  if (a.kind === 'challenge') {                                    // 일기토 신청: 공격 연출 없이 곧바로""",
      """  if (a.kind === 'debate') {                                       // v0.31 설전: 공격 연출 없이 곧바로
    UI.battleTurn = G.turn; playBgm('battle'); UI.rc = null; UI.atk = null; UI.target = null; requestDraw();
    var tkA = uTalker(u), tkD = uTalker(t.u);
    if (!res.accepted) {
      floatText(t.c, t.r, '설전 거절', C_DIM0, 0, true, -20); floatText(t.c, t.r, '기력 -' + res.mor, C_PLOY0, 320, false, 22); sfx('miss');
      talk(tkD, '…말로 다툴 일이 아니다.', josa(dn, '이가') + ' 설전을 받지 않았습니다 — 기력 -' + res.mor + ' (' + pcWas(res.p, '응할 확률') + ')', 3400);
      clearSel(); afterAction(); return;
    }
    var Sd = res.duelS; UI.busy = true;
    duelOpen(Sd, 'a', { sub: an + ' 대 ' + dn, onEnd: function () { return talkOutHtml(debateFinish(Sd, res), an, dn); } }, function () {
      UI.busy = false; syncScene(); toast(name + talkTxt(res.duel).replace(' · ', ' — '), 3200); clearSel(); afterAction();
    });
    return;
  }
  if (a.kind === 'challenge') {                                    // 일기토 신청: 공격 연출 없이 곧바로""")
u.rep("""function resultMsg(name, res, hideDuel) {                          // hideDuel(v0.24): 곧 일기토를 화면으로 보여 줄 것이면 승패는 아직 적지 않는다""",
      """function talkTxt(d) { return ' · 설전! ' + d.a + ' 대 ' + d.d + ' — ' + (d.draw ? '비김' : (d.win ? d.a : d.d) + ' 승' + (d.ko ? '(말문을 막음)' : '')) + (d.confused ? ' · 혼란' : ''); }      // v0.31
/* 싸움터의 설전이 끝난 뒤 화면에 적는 것 */
function talkOutHtml(o, an, dn) {
  if (!o) return '';
  if (o.draw) return '<p>두 사람 모두 공적 +' + TALK_K.drawMerit + '</p>';
  var wn = o.win ? an : dn, ln = o.win ? dn : an;
  return '<p><b>' + ln + '</b> 기력 -' + o.mor + (o.confused ? ' · 혼란 ' + days(TALK_K.confTurns) : '') + '</p><p><b>' + wn + '</b> 기력 +' + TALK_K.morWin + ' · 공적 +' + TALK_K.merit + '</p>';
}
function resultMsg(name, res, hideDuel) {                          // hideDuel(v0.24): 곧 일기토를 화면으로 보여 줄 것이면 승패는 아직 적지 않는다
  if (res.kind === 'debate') return name + ' 설전 → ' + res.tname + (res.accepted ? (res.duel && !hideDuel ? ' — ' + (res.duel.draw ? '비김' : (res.duel.win ? res.duel.a : res.duel.d) + ' 승' + (res.duel.ko ? '(말문을 막음)' : '') + (res.duel.confused ? ' · 혼란' : '')) : ' — 응함') : ' — 받지 않음 (기력 -' + res.mor + ')');      // v0.31""")
u.rep("""  if (res.duel) msg += hideDuel ? ' · 일기토!' : duelTxt(res.duel);""",
      """  if (res.duel) msg += res.duel.talk ? talkTxt(res.duel) : (hideDuel ? ' · 일기토!' : duelTxt(res.duel));""")
# ---------------- b 걸어온 설전: 알림 · 답하는 창
u.rep("""  } else if (e.t === 'ask') {                                      // v0.16: 내 부대에 일기토를 걸어왔다 — 답은 내 차례에
    if (UI.battleTurn !== G.turn) { UI.battleTurn = G.turn; playBgm('battle'); }
    focusNear(e.tc, e.tr, pg(function () {
      setCaption(e.f, '<b>' + e.name + '</b> 일기토 신청 → ' + e.tname + ' <small>내 차례에 답합니다</small>', 'hit');
      sfx('duel'); floatText(e.c, e.r, '일기토 신청!', '#b5332a', 0, true, -20); flashHex(e.tc, e.tr, '#b5332a');""",
      """  } else if (e.t === 'ask') {                                      // v0.16: 내 부대에 일기토를 걸어왔다 — 답은 내 차례에 · v0.31: 설전(e.talk)도
    if (UI.battleTurn !== G.turn) { UI.battleTurn = G.turn; playBgm('battle'); }
    focusNear(e.tc, e.tr, pg(function () {
      setCaption(e.f, '<b>' + e.name + '</b> ' + (e.talk ? '설전' : '일기토') + ' 신청 → ' + e.tname + ' <small>내 차례에 답합니다</small>', 'hit');
      sfx(e.talk ? 'gong' : 'duel'); floatText(e.c, e.r, (e.talk ? '설전' : '일기토') + ' 신청!', e.talk ? '#2f4f6f' : '#b5332a', 0, true, -20); flashHex(e.tc, e.tr, e.talk ? '#2f4f6f' : '#b5332a');
      if (e.talk) { pwait(1500, cb); return; }""")
u.rep("""  } else if (e.t === 'act' && e.res && e.res.kind === 'challenge') {   // v0.16: AI 가 건 일기토(공격 연출 없이)""",
      """  } else if (e.t === 'act' && e.res && e.res.kind === 'debate') {      // v0.31: AI 끼리 · 내 군단이 얽힌 설전(공격 연출 없이 글로)
    var mineT = e.f === G.player || e.tf === G.player;
    focusNear(e.tc, e.tr, pg(function () {
      var r = e.res;
      setCaption(e.f, resultMsg(e.name, r), e.tf === G.player ? 'hit' : '');
      floatText(r.ac, r.ar, '설전', '#2f4f6f', 0, true, -20); sfx(r.accepted ? 'gong' : 'miss');
      if (!r.accepted) floatText(r.c, r.r, '받지 않음 · 기력 -' + r.mor, '#2f4f6f', 320, false, 22);
      else if (r.duel && !r.duel.draw) floatText(r.duel.win ? r.c : r.ac, r.duel.win ? r.r : r.ar, '설전 패 · 기력 -' + r.duel.mor + (r.duel.confused ? ' · 혼란' : ''), '#2f4f6f', 420, true, 22);
      else if (r.duel) floatText(r.c, r.r, '비김', '#6a645a', 420, false, 22);
      pwait((mineT ? 1500 : 1100) * k, cb);
    }));
  } else if (e.t === 'act' && e.res && e.res.kind === 'challenge') {   // v0.16: AI 가 건 일기토(공격 연출 없이)""")
u.rep("""  dipOffers().forEach(function (x) {                            // v0.14: AI 가 청해 온 정전 · 동맹""",
      """  talkAsks().forEach(function (x) {                             // v0.31: AI 가 걸어온 설전
    var a = UMAP[x.a], d = UMAP[x.d], la = uTalker(a), ld = uTalker(d);
    out.push({ cls: 'warn', ic: '舌', t: facName(a.f) + '군 ' + josa(la.n, '이가') + ' ' + ld.n + '에게 설전을 걸어왔습니다', s: '지력 ' + la.int + ' 대 ' + ld.int + ' · 이번 턴 안에 답해야 합니다', go: ['talkask', x.a, x.d], lb: '답하기', say: josa(la.n, '이가') + ' ' + ld.n + '에게 설전을 걸어왔습니다. 받을지 정하십시오.' });
  });
  poachHolds().forEach(function (x) {                           // v0.31: 남의 등용에 응하려는 내 무장
    var t = off(x.t), o = off(x.o), g = poachGuard(t);
    out.push({ cls: 'warn', ic: '留', t: josa(t.n, '이가') + ' ' + facName(x.f) + '군의 등용에 응하려 합니다', s: '권한 사람 ' + o.n + ' · 붙잡을 사람 ' + g.n + ' · 이번 턴 안에 정해야 합니다', go: ['poach', x.t], lb: '붙잡기', say: josa(t.n, '이가') + ' ' + facName(x.f) + '군으로 넘어가려 합니다. ' + josa(g.n, '이가') + ' 말로 붙잡아 보겠습니다.' });
  });
  dipOffers().forEach(function (x) {                            // v0.14: AI 가 청해 온 정전 · 동맹""")
u.rep("""  else if (g[0] === 'duelask') flowDuelAsk(g[1], g[2]);""",
      """  else if (g[0] === 'duelask') flowDuelAsk(g[1], g[2]);
  else if (g[0] === 'talkask') flowTalkAsk(g[1], g[2]);
  else if (g[0] === 'poach') flowPoachHold(g[1]);""")
u.rep("""    var x = duelAsks()[0]; if (!x) return;
    flowDuelAsk(x.a, x.d);""",
      """    var x = duelAsks()[0]; if (x) { flowDuelAsk(x.a, x.d); return; }
    var y = talkAsks()[0]; if (y) { flowTalkAsk(y.a, y.d); return; }            // v0.31: 걸어온 설전
    var z = poachHolds()[0]; if (z) flowPoachHold(z.t);                          // v0.31: 넘어가려는 내 무장""")
u.rep("""/* v0.16: 다른 세력끼리 맺은 협정과, 동맹의 청으로 치기로 한 상대 */""",
      """/* v0.31: AI 가 걸어온 설전에 답한다. 받으면 내가 수를 고르며 겨룬다(상대가 건 쪽 a, 내가 d) */
function talkLive(aid, did) { return talkAsks().some(function (x) { return x.a === aid && x.d === did; }); }
function flowTalkAsk(aid, did) {
  if (!talkLive(aid, did)) { toast('이미 지나간 신청입니다'); refreshSheet(); return; }
  var a = UMAP[aid], d = UMAP[did], la = uTalker(a), ld = uTalker(d), an = uName(a), dn = uName(d), K = TALK_K;
  jumpTo(d.c, d.r, Math.max(cam.z, 0.8)); flashHex(a.c, a.r, '#2f4f6f');
  function card(u, o, mine) { return '<div class="dk' + (mine ? ' me' : '') + '">' + porTag(o, 'md') + '<div><b>' + o.n + '</b><span>지력 <em>' + o.int + '</em></span><small>매력 ' + o.cha + ' · ' + uTypeName(u) + ' ' + fmt(u.troops) + '명 · 기력 ' + u.morale + '</small></div></div>'; }
  showDialog({
    render: function () {
      var live = talkLive(aid, did);
      return dlgHead('설전 신청 — ' + la.n) + '<div class="dlg-b">' + sayRow(la, '칼보다 말로 가려 봅시다.', facName(a.f) + '군 ' + an) +
        '<div class="dks">' + card(a, la, false) + '<span class="vs">對</span>' + card(d, ld, true) + '</div>' +
        '<ul class="plain"><li><b>이기면</b> 상대 부대 기력 -' + K.morLose + '(말문을 막으면 -' + K.koMor + '), ' + K.conf + '% 로 혼란(말문을 막으면 반드시) · 우리 부대 기력 +' + K.morWin + '</li>' +
        '<li><b>지면</b> 그 반대입니다. 병력은 줄지 않습니다. 비기면 두 사람의 공적만 오릅니다.</li>' +
        '<li><b>받지 않으면</b> 우리 부대 기력 -' + K.refuse + '. 답하지 않고 턴을 넘겨도 받지 않은 것이 됩니다.</li></ul>' +
        '<p class="note">피해는 두 사람의 지력 차로 정해집니다 — ' + (la.int === ld.int ? '지력이 같습니다' : (la.int > ld.int ? '상대가 ' + (la.int - ld.int) + ' 높습니다' : '우리가 ' + (ld.int - la.int) + ' 높습니다')) + '. 받으면 논마다 수를 직접 고릅니다(도리 › 이해 › 시세 › 도리).</p>' +
        (live ? '<div class="cmds two"><button class="cmd pri" type="button" data-a="yes"><b>받아들인다</b><small>직접 겨룹니다</small></button><button class="cmd" type="button" data-a="no"><b>받지 않는다</b><small>기력 -' + K.refuse + '</small></button></div>' : '<p class="note bad">이미 지나간 신청입니다</p>') + '</div>';
    },
    on: {
      yes: function () {
        var res = talkAskAnswer(aid, did, true); closeDialog();
        if (!res.ok) { toast(res.msg); refreshSheet(); return; }
        var S = res.duelS;
        UI.battleTurn = G.turn; playBgm('battle');
        duelOpen(S, 'd', { sub: an + ' 대 ' + dn, onEnd: function () { return talkOutHtml(debateFinish(S, res), an, dn); } }, function () {
          syncScene(); toast(an + talkTxt(res.duel).replace(' · ', ' — '), 3200); refreshSheet(); afterAction(); askSoon(900);
        });
      },
      no: function () {
        var r = talkAskAnswer(aid, did, false); closeDialog();
        if (!r.ok) { toast(r.msg); refreshSheet(); return; }
        sfx('ui'); talk(ld, '…말로 다툴 일이 아니다.', josa(dn, '이가') + ' 설전을 받지 않았습니다 — 기력 -' + r.mor, 3000);
        refreshSheet(); afterAction(); askSoon(900);
      }
    }
  });
}
/* v0.31: 남의 등용에 응하려는 내 무장 — 설전으로 붙잡거나 보내 준다 */
function flowPoachHold(tid) {
  var x = poachHolds().filter(function (h) { return h.t === tid; })[0];
  if (!x) { toast('이미 지나간 일입니다'); refreshSheet(); return; }
  var t = off(x.t), o = off(x.o), g = poachGuard(t), hb = G.bases[t.loc], hpD = Math.round(DUEL_K.hp * (1 + (x.p - TALK_K.holdHp) / 100));
  jumpTo(hb.c, hb.r, Math.max(cam.z, 0.8));
  function card(p, mine, tag) { return '<div class="dk' + (mine ? ' me' : '') + '">' + porTag(p, 'md') + '<div><b>' + p.n + '</b><span>지력 <em>' + p.int + '</em></span><small>' + tag + '</small></div></div>'; }
  function left(r) {                                               // 떠났다
    sfx('bad'); talk(t, sayLine(t, 'joined', facName(x.f)), josa(t.n, '이가') + ' ' + facName(x.f) + '군의 등용에 응해 떠났습니다', 3600);
    refreshSheet(); refreshHud(); afterAction(); askSoon(900);
  }
  showDialog({
    render: function () {
      var live = poachHolds().some(function (h) { return h.t === tid; });
      return dlgHead(t.n + ' — 떠나려 합니다') + '<div class="dlg-b">' + sayRow(o, '귀공의 재주를 알아줄 분은 따로 계십니다.', facName(x.f) + '군의 ' + o.n + ' → ' + hb.n + '의 ' + t.n) +
        '<div class="card supc">' + porTag(t, 'md') + '<p><b>' + t.n + '</b> 충성 ' + t.loy + '<br><small>' + josa(facName(x.f) + '군', '이가') + ' 권한 등용에 응하려 합니다(그때의 확률 ' + pcT(x.p) + ').</small></p></div>' +
        '<div class="dks">' + card(g, true, facAdv(G.player) === g ? '군사 · 매력 ' + g.cha : hb.n + ' · 매력 ' + g.cha) + '<span class="vs">對</span>' + card(o, false, '버티는 힘 ' + hpD + ' · 매력 ' + o.cha) + '</div>' +
        '<ul class="plain"><li><b>' + josa(g.n, '이가') + ' 설전에서 이기면</b> ' + josa(t.n, '은는') + ' 남습니다(충성 +' + TALK_K.holdLoy + ').</li><li><b>지거나 비기면</b> 떠납니다. 보내 주거나, 답하지 않고 턴을 넘겨도 떠납니다.</li></ul>' +
        (live ? '<div class="cmds two"><button class="cmd pri" type="button" data-a="yes"><b>설전으로 붙잡는다</b><small>' + g.n + ' · 지력 ' + g.int + ' 대 ' + o.int + '</small></button><button class="cmd" type="button" data-a="no"><b>보내 준다</b><small>' + facName(x.f) + '군으로 떠납니다</small></button></div>' : '<p class="note bad">이미 지나간 일입니다</p>') + '</div>';
    },
    on: {
      yes: function () {
        var S = poachTalkNew(tid); closeDialog();
        if (!S) { toast('이제는 붙잡을 수 없습니다'); refreshSheet(); return; }
        var r = null;
        duelOpen(S, 'a', { sub: t.n + ' 붙잡기 · ' + g.n + ' 대 ' + o.n,
          onEnd: function () {
            r = poachAnswer(tid, S);
            if (!r.ok) return '<p class="bad">' + r.msg + '</p>';
            return r.stay ? '<p><b>' + josa(t.n, '이가') + ' 남았습니다</b>' + (r.loy ? ' — 충성 ' + r.loy : '') + '</p>' : '<p><b>' + josa(t.n, '은는') + ' 뜻을 굽히지 않았습니다</b> — ' + facName(x.f) + '군으로 떠납니다</p>';
          } },
          function () {
            if (r && r.ok && r.stay) { sfx('good'); talk(t, '…제가 어리석었습니다.', josa(g.n, '이가') + ' ' + josa(t.n, '을를') + ' 붙잡았습니다' + (r.loy ? ' — 충성 ' + r.loy : ''), 3600); refreshSheet(); refreshHud(); afterAction(); askSoon(900); }
            else left(r);
          });
      },
      no: function () { var r = poachAnswer(tid, null); closeDialog(); if (!r.ok) { toast(r.msg); refreshSheet(); return; } if (r.stay) { toast('없던 일이 되었습니다 — ' + t.n + '은(는) 남았습니다'); refreshSheet(); askSoon(900); return; } left(r); }
    }
  });
}
/* v0.16: 다른 세력끼리 맺은 협정과, 동맹의 청으로 치기로 한 상대 */""")
# ---------------- c 포로 창
u.rep("""h = dlgHead('포로 ' + cs.length + '명') + '<div class="dlg-b"><p class="note">등용은 인재 → 등용에서 · <b>옛 군주를 참수하면</b>""",
      """h = dlgHead('포로 ' + cs.length + '명') + '<div class="dlg-b"><p class="note"><b>[등용]</b>을 누르고 보낼 사람을 고르면 그냥 권하거나 <b>설전</b>으로 설득할 수 있습니다 · <b>옛 군주를 참수하면</b>""")
u.rep("""<button class="btn" type="button" data-a="rel" data-v="' + cs[i].id + '">해방</button>""",
      """<button class="btn pri" type="button" data-a="rec" data-v="' + cs[i].id + '">등용</button><button class="btn" type="button" data-a="rel" data-v="' + cs[i].id + '">해방</button>""")
u.rep("""      rel: function (el) { var o = off(+el.getAttribute('data-v')); var say0 = sayLine(o, 'released');""",
      """      rec: function (el) { var o = off(+el.getAttribute('data-v')); if (askWait(o)) return toast('이번 달에는 이미 권했습니다 — 다음 달에 다시 권할 수 있습니다'); flowRecruit(b, o); },      // v0.31: 포로 창에서 바로(보낼 사람 → 그냥 권하기 · 설전)
      rel: function (el) { var o = off(+el.getAttribute('data-v')); var say0 = sayLine(o, 'released');""")
# ---------------- e 항복 권고
u.rep("""        cmd('aim', '출병 요청', aimSub(b, t), false, aimOff(b, t)) +""",
      """        cmd('aim', '출병 요청', aimSub(b, t), false, aimOff(b, t)) +
        (facCities(t).length <= YIELD_K.cities ? cmd('yield', '항복 권고', yieldSub(b, t), !yieldCan(me, t) && idle.length > 0, !!yieldCan(me, t) || !idle.length) : '') +      // v0.31: 도시가 하나만 남은 세력에게만 보인다""")
u.rep("""      truce: function () { ask('truce'); },""",
      """      truce: function () { ask('truce'); },
      yield: function () { flowYield(b, t); },""")
u.rep("""function cmdGiftCheck(b, t) {""",
      """/* v0.31 항복 권고: 사신을 골라 그냥 권하거나 설전으로 담판한다 */
function yieldSub(b, t) {
  var me = G.player, why = yieldCan(me, t); if (why) return why.replace('도시가 ' + YIELD_K.cities + '개만 남은 세력에게 권할 수 있습니다', '도시 하나만 남았을 때').replace('우리 거점과 길로 이어진 세력이어야 합니다', '길이 닿지 않습니다').replace('는 되어야 합니다', ' 필요');
  var os = idleOfficers(b); if (!os.length) return '쉬는 무장이 없습니다';
  var bp = 0; os.forEach(function (o) { bp = Math.max(bp, yieldChance(me, t, o)); });
  return '받아들일 확률 ' + (UI.pct ? '최고 ' : '') + '<em class="pc">' + pcT(bp) + '</em> · 행 ' + AP.treaty;
}
function yieldTold(r, t) {
  var L = facLord(t);
  if (r.success) { sfx('gong'); sfx('good'); sfx('cheerlate'); talk(L, '…천명이 그대에게 있구려.', facName(t) + '군이 항복했습니다 — 거점 ' + r.bases + '곳 · 무장 ' + r.offs + '명이 우리에게 들어왔습니다', 4600); }
  else { sfx('bad'); talk(L, sayLine(L, 'dipNo'), facName(t) + '군이 항복 권고를 물리쳤습니다 — 우호 −' + YIELD_K.refuse + ' · ' + days(YIELD_K.cool) + ' 뒤에 다시', 4200); }
  refreshSheet(); refreshHud(); afterAction(); requestDraw();
}
function flowYield(b, t) {
  var me = G.player, why = yieldCan(me, t); if (why) return toast(why);
  pickOfficers({ push: true, title: facName(t) + '군에 항복 권고 — 누구를 보낼까요', list: idleOfficers(b), max: 1, hi: 'cha', key: function (o) { return yieldChance(me, t, o) * 100 + o.cha; },
    rt: function (o) { return '<b>' + pcT(yieldChance(me, t, o)) + '</b>'; }, rtHead: '받아들일 확률', auto: function () { var os = idleOfficers(b).slice().sort(function (x, y) { return yieldChance(me, t, y) - yieldChance(me, t, x) || y.cha - x.cha; }); return os.length ? [os[0].id] : []; },
    preview: function (os) { var x = yieldTerms(me, t, os[0]); return '받아들일 확률 <b>' + pcG(x.p) + '</b> · 받아들이면 ' + facName(t) + '군의 거점 · 부대 · 무장이 모두 우리 것이 됩니다<br><small>바탕 ' + x.base + ' + 병력 ' + x.ratio + '배 ' + x.pow + ' + 사신의 매력 ' + (x.envoy >= 0 ? '+' : '') + x.envoy + ' (' + YIELD_K.hi + '까지)</small>'; },
    alt: { label: '설전',
      can: function (os) { return yieldTalkOk(b, os[0], t) && G.factions[me].ap >= AP.treaty; },
      why: function (os) { return G.factions[me].ap < AP.treaty ? '행동력이 부족합니다' : '말이 통할 형편이 아닙니다 — 받아들일 확률이 ' + YIELD_K.talkMin + '% 이상일 때만 설전을 걸 수 있습니다'; },
      go: function (os) { flowYieldTalk(b, os[0], t); } } },
    function (os) {
      var r = cmdYield(b, os[0].id, t);
      if (!r.ok) { toast(r.msg); return false; }
      if (r.success) closeDialog();
      yieldTold(r, t);
      return true;
    });
}
function flowYieldTalk(b, o, t) {
  var S = yieldTalkNew(b, o, t), r = null;
  duelOpen(S, 'a', { sub: facName(t) + '군에 항복 권고 · 그냥 권하면 ' + pcT(S.yp),
    onEnd: function () {
      r = cmdYield(b, o.id, t, S);
      if (!r.ok) return '<p class="bad">' + r.msg + '</p>';
      return r.success ? '<p><b>' + facName(t) + '군이 항복했습니다</b> — 거점 ' + r.bases + '곳 · 무장 ' + r.offs + '명</p>' : '<p><b>' + facName(t) + '군은 뜻을 굽히지 않았습니다</b> — 우호 −' + YIELD_K.refuse + ' · ' + days(YIELD_K.cool) + ' 뒤에 다시 권할 수 있습니다</p>';
    } },
    function () { if (r && r.ok && r.success) { sfx('good'); sfx('cheer'); closeDialog(); } else if (r && r.ok) sfx('bad'); if (MODAL) refreshDialog(); refreshSheet(); refreshHud(); afterAction(); requestDraw(); });
}
function cmdGiftCheck(b, t) {""")
# 항복한 세력의 화면: '멸망' 대신 '항복'
u.rep("""  var how = by ? (B ? josa(by.name + '군', '이가') + ' ' + josa(B.n, '을를') + (B.kind === 'gate' ? ' 점령해 ' : ' 함락해 ') : josa(by.name + '군', '이가') + ' 마지막 부대를 무너뜨려 ') : '뒤를 이을 사람이 없어 ';""",
      """  var how = by ? (B ? josa(by.name + '군', '이가') + ' ' + josa(B.n, '을를') + (B.kind === 'gate' ? ' 점령해 ' : ' 함락해 ') : josa(by.name + '군', '이가') + ' 마지막 부대를 무너뜨려 ') : '뒤를 이을 사람이 없어 ';
  if (e.yield && by) how = by.name + '군의 권고를 받아들여 ';                        // v0.31: 항복""")
u.rep("""  if (capEls > 0) ns.push('다른 곳에 사로잡혀 있던 ' + capEls + '명은 주인을 잃었습니다');""",
      """  if (capEls > 0) ns.push('다른 곳에 사로잡혀 있던 ' + capEls + '명은 주인을 잃었습니다');
  if (e.yield) ns.push('거점 ' + (e.bases || 0) + '곳 · 무장 ' + (e.offs || 0) + '명이 ' + (mine ? '우리에게' : by.name + '군에') + ' 들어갔습니다');""")
u.rep("""'<div class="fl-pic"><i' + (url ? ' style="background-image:url(' + url + ')"' : '') + '></i><span class="fl-seal">滅</span></div>' +
    '<h2><b style="color:' + F.color + '">' + F.name + '</b>군 멸망</h2>' +
    '<p>' + how + F.name + '의 세력은 역사 속으로 사라졌습니다.</p>' +""",
      """'<div class="fl-pic"><i' + (url ? ' style="background-image:url(' + url + ')"' : '') + '></i><span class="fl-seal">' + (e.yield ? '降' : '滅') + '</span></div>' +
    '<h2><b style="color:' + F.color + '">' + F.name + '</b>군 ' + (e.yield ? '항복' : '멸망') + '</h2>' +
    '<p>' + how + F.name + '의 세력은 ' + (e.yield ? '깃발을 내렸습니다.' : '역사 속으로 사라졌습니다.') + '</p>' +""")
u.rep("""    setCaption(-1, '<b>' + facName(e.f) + '군 멸망</b>', 'big', e.f);""",
      """    setCaption(-1, '<b>' + facName(e.f) + '군 ' + (e.yield ? '항복' : '멸망') + '</b>', 'big', e.f);""")
u.save()
print('s6_ui_talk ok')
