# -*- coding: utf-8 -*-
"""v0.29 화면(src/ui_panels.js · src/ui3d.js): 45 여러 부대를 이어서 출진 · 15 · 57 의 말 · 소리 함수의 이름 겹침."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

p = F('src/ui_panels.js')

# ---- 45. 여러 부대를 짜서 한꺼번에 출진 ----
#   (11-28 16:39) "여러 부대를 편성해서 한꺼번에 출진 시키는 기능은 어떨까"
#   0.28 까지: 한 부대를 내보내면 창이 닫히고 그 부대가 골라진다 — 또 내보내려면 성을 다시 고르고 [출진]을 다시 눌러야 했다.
#   이제: 출진 창에서 [한 부대 더 짜기]를 누르면 그 부대는 성문 안에서 기다리고(지도에는 아직 보이지 않는다) 창이 남은 무장 · 병력으로 다시 열린다.
#        마지막에 [N부대 출진]을 누르면 기다리던 부대가 모두 한꺼번에 성문을 나선다. 창을 닫아도 짜 둔 부대는 나간다(행동력 · 병력은 짤 때 이미 썼다).
p.rep("""function flowDeploy(b) {
  var list = idleOfficers(b).sort(function (x, y) { return aiMilScore(y) - aiMilScore(x); });""",
      """/* v0.29(45) 함께 나갈 부대: 짜 두고 성문 안에서 기다리는 부대들(규칙으로는 이미 나와 있다 — 그림만 숨겨 두었다가 한꺼번에 내보낸다) */
var DQ = { b: -1, units: [], keep: false };
function dqList() { var out = []; for (var i = 0; i < DQ.units.length; i++) { var u = UMAP[DQ.units[i]]; if (u && alive(u)) out.push(u); } return out; }
function dqHas(u) { return !!u && DQ.units.indexOf(u.id) >= 0; }
function dqHide(u) { var o = R3 && R3.units ? R3.units[u.id] : null; if (o) { o.anim = true; o.wait = true; o.g.visible = o.ring.visible = false; } }
function dqGo(b) {
  var us = dqList(), left = us.length, first = us[0];
  DQ.units.length = 0; DQ.b = -1;
  if (!left) { afterAction(); return; }
  syncScene();
  if (!us.every(function (u) { return onScreen(u.c, u.r, 20); })) jumpTo(b.c, b.r, Math.max(cam.z, 0.8));
  UI.busy = true;
  us.forEach(function (u) {
    var o = R3 && R3.units ? R3.units[u.id] : null; if (o && o.wait) { o.wait = false; o.g.visible = o.ring.visible = true; }
    fxDeploy(u, b, function () {                                    // 성에서 걸어 나오는 모습을 보인 뒤(모두 나왔을 때) 고른 상태로
      if (--left > 0) return;
      UI.busy = false;
      if (alive(first)) {
        selectUnit(first); UI.sret = backToBase(b.id);
        talk(uLeader(first), sayLine(uLeader(first), 'deploy'), us.length > 1 ? us.length + '부대 출진 — ' + us.map(function (x) { return uName(x); }).join(' · ') : uName(first) + ' 출진 — ' + UNIT_TYPES[first.type].name + ' ' + fmt(first.troops) + '명', us.length > 1 ? 3200 : 2600);
      }
      afterAction();
    });
  });
}
function flowDeploy(b) {
  var list = idleOfficers(b).sort(function (x, y) { return aiMilScore(y) - aiMilScore(x); });""")
p.rep("""function spotWhat(c, r) {
  var k = K(c, r), t = terr(c, r), pf = PAT[k], fc = pf ? G.bases[pf.b].plots[pf.i].fac : null;
  if (UAT[k]) return '부대';""",
      """function spotWhat(c, r) {
  var k = K(c, r), t = terr(c, r), pf = PAT[k], fc = pf ? G.bases[pf.b].plots[pf.i].fac : null;
  if (UAT[k]) return (typeof dqHas === 'function' && dqHas(UAT[k])) ? '먼저 짠 부대' : '부대';""")
p.rep("""        var ok = document.querySelector('#modal [data-a="ok"]'); if (ok) { ok.disabled = !(st.troops >= 100); ok.classList.toggle('off', !!foodBad()); }""",
      """        var ok = document.querySelector('#modal [data-a="ok"]'); if (ok) { ok.disabled = !(st.troops >= 100); ok.classList.toggle('off', !!foodBad()); }
        var mo = document.querySelector('#modal [data-a="more"]'); if (mo) mo.classList.toggle('off', !!moreBad());""")
p.rep("""      ok: function () {
        if (st.step !== 2) return;
        var fb = foodBad(); if (fb) return toast(fb, 3600);                // v0.22: 병량이 모자라면 모자라서 안 된다고 말한다
        var r = cmdDeploy(b, { type: st.type, ids: st.ids, troops: st.troops, food: food(), at: st.at || undefined });
        if (!r.ok) return toast(r.msg);
        closeDialog(); sfx('deploy');
        var u = r.unit, name = uName(u);
        clearSel(); refreshHud(); syncScene();                       // 막 나온 부대를 지도에 세우고
        if (!onScreen(u.c, u.r, 20)) jumpTo(u.c, u.r, Math.max(cam.z, 0.8));
        UI.busy = true;
        fxDeploy(u, b, function () {                                // 성에서 걸어 나오는 모습을 보인 뒤 고른 상태로
          UI.busy = false;
          if (alive(u)) { selectUnit(u); UI.sret = backToBase(b.id); talk(uLeader(u), sayLine(uLeader(u), 'deploy'), name + ' 출진 — ' + UNIT_TYPES[u.type].name + ' ' + fmt(u.troops) + '명', 2600); }
          afterAction();
        });
      }""",
      """      ok: function () { go(false); },
      more: function () { go(true); },                                 // v0.29(45): 이 부대를 성문 안에 세워 두고, 다음 부대를 짠다
      send: function () { closeDialog(); }                             // 짜 둔 부대만 내보낸다(닫으면 onClose 가 내보낸다)""")
p.rep("""  D = {
    render: function () {
      var h, i;
      if (st.step === 1) {                                         // ① 병과 · 무장""",
      """  /* v0.29(45) 한 부대 더 짤 수 없는 까닭(짤 수 있으면 ''): 지금 고른 무장을 빼고도 쉬는 무장이 있고, 이 부대가 나간 뒤에도 병력 · 나갈 자리 · 행동력이 남아야 한다 */
  function moreBad() {
    if (!st.ids.length || st.troops < 100) return '먼저 이 부대의 병력을 정하세요';
    if (list.length <= st.ids.length) return '쉬는 무장이 더 없습니다';
    if (b.troops - st.troops < 100) return '이 부대가 나가면 주둔 병력이 남지 않습니다';
    if (deploySpots(b).length < 2) return '성 밖에 나갈 자리가 더 없습니다';
    if (G.factions[G.player].ap < AP.deploy * 2) return '행동력이 모자랍니다(부대마다 ' + AP.deploy + ')';
    return '';
  }
  function dqLine() {
    var us = dqList(); if (!us.length) return '';
    return '<p class="note dq">함께 나갈 부대 <b>' + us.length + '</b> — ' + us.map(function (u) { return uName(u) + '(' + UNIT_TYPES[u.type].name + ' ' + fmt(u.troops) + ')'; }).join(' · ') + '</p>';
  }
  function go(more) {
    if (st.step !== 2) return;
    var fb = foodBad(); if (fb) return toast(fb, 3600);                // v0.22: 병량이 모자라면 모자라서 안 된다고 말한다
    if (more) { var mb = moreBad(); if (mb) return toast('한 부대 더 짤 수 없습니다 — ' + mb, 2800); }
    var r = cmdDeploy(b, { type: st.type, ids: st.ids, troops: st.troops, food: food(), at: st.at || undefined });
    if (!r.ok) return toast(r.msg);
    DQ.keep = true; closeDialog(); DQ.keep = false; sfx('deploy');
    var u = r.unit;
    clearSel(); refreshHud(); syncScene();                           // 막 나온 부대를 지도에 세우고
    DQ.b = b.id; DQ.units.push(u.id);
    if (more) {                                                      // 한 부대 더: 이 부대는 성문 안에서 기다린다
      var why = !idleOfficers(b).length ? '쉬는 무장이 없습니다' : (b.troops < 100 ? '주둔 병력이 없습니다' : (!deploySpots(b).length ? '성 밖에 나갈 자리가 없습니다' : (G.factions[G.player].ap < AP.deploy ? '행동력이 모자랍니다' : '')));
      if (!why) { dqHide(u); refreshHud(); flowDeploy(b); return; }
      toast('더 짤 수 없습니다 — ' + why, 2600);
    }
    dqGo(b);                                                         // 기다리던 부대와 함께 한꺼번에 성문을 나선다
  }
  D = {
    render: function () {
      var h, i;
      if (st.step === 1) {                                         // ① 병과 · 무장""")
# 창을 닫아도(어느 길로 닫든) 짜 둔 부대는 나간다 — 숨겨 둔 채로 남지 않게 closeDialog 가 직접 내보낸다. 판을 새로 열거나 불러올 때(clearAnimFlags)는 줄을 비운다
p.rep("""m.innerHTML = ''; paintRet(); if (d0 && d0.onClose) d0.onClose(); }""",
      """m.innerHTML = ''; paintRet(); if (d0 && d0.onClose) d0.onClose(); if (typeof DQ !== 'undefined' && !DQ.keep && DQ.units.length && G && G.bases[DQ.b]) dqGo(G.bases[DQ.b]); }""")
p.rep("""function clearAnimFlags() { if (!R3) return; R3.dhold = null;""", """function clearAnimFlags() { if (typeof DQ !== 'undefined') { DQ.units.length = 0; DQ.b = -1; } if (!R3) return; R3.dhold = null;""")
# 짜 둔 부대의 줄과 단추: ① 에서는 '짠 부대만 출진', ② 에서는 'N부대 출진'
p.rep("""        h = dlgHead('출진 — ' + b.n + stepTag(1, 2, '병과 · 무장')) + '<div class="dlg-b"><div class="sec">병과</div><div class="opts">';""",
      """        h = dlgHead('출진 — ' + b.n + stepTag(1, 2, '병과 · 무장')) + '<div class="dlg-b">' + dqLine() + '<div class="sec">병과</div><div class="opts">';""")
p.rep("""        return h + '</div></div><div class="dlg-f"><div class="pv" id="dpP">' + pv() + '</div><button class="btn pri" type="button" data-a="next"' + (st.ids.length && mx() >= 100 ? '' : ' disabled') + '>다음 ›</button></div>';""",
      """        return h + '</div></div><div class="dlg-f">' + (DQ.units.length ? '<button class="btn" type="button" data-a="send">짠 부대만 출진 (' + dqList().length + ')</button>' : '') + '<div class="pv" id="dpP">' + pv() + '</div><button class="btn pri" type="button" data-a="next"' + (st.ids.length && mx() >= 100 ? '' : ' disabled') + '>다음 ›</button></div>';""")
p.rep("""      h = dlgHead('출진 — ' + b.n + stepTag(2, 2, '병력 · 병량 · 나갈 자리')) + '<div class="dlg-b"><p class="note team">'""",
      """      h = dlgHead('출진 — ' + b.n + stepTag(2, 2, '병력 · 병량 · 나갈 자리')) + '<div class="dlg-b">' + dqLine() + '<p class="note team">'""")
p.rep("""      return h + '</div><div class="dlg-f"><button class="btn" type="button" data-a="prev">‹ 무장</button><div class="pv" id="dpP">' + pv() + '</div><button class="btn pri' + (foodBad() ? ' off' : '') + '" type="button" data-a="ok"' + (st.ids.length && st.troops >= 100 ? '' : ' disabled') + '>출진</button></div>';""",
      """      return h + '</div><div class="dlg-f dp2"><div class="pv" id="dpP">' + pv() + '</div><button class="btn" type="button" data-a="prev">‹ 무장</button><button class="btn more' + (moreBad() ? ' off' : '') + '" type="button" data-a="more">＋ 한 부대 더</button>' +
        '<button class="btn pri' + (foodBad() ? ' off' : '') + '" type="button" data-a="ok"' + (st.ids.length && st.troops >= 100 ? '' : ' disabled') + '>' + (DQ.units.length ? (dqList().length + 1) + '부대 출진' : '출진') + '</button></div>';      // v0.29(45): 미리보기는 윗줄로, 단추 셋은 아랫줄로""")

# ---- 15. 공격 명령의 풀이: 길을 막는 적도 친다 ----
p.rep(""" 공격 명령</b> — 턴을 마칠 때마다 다가가고, 닿으면 알아서 칩니다</p>'""", """ 공격 명령</b> — 턴을 마칠 때마다 다가가고, 닿으면 알아서 칩니다. 길을 막는 적 부대도 칩니다</p>'""")
p.rep("""계략 · 일기토는 걸지 않습니다). 닿는 적을 누르면 전처럼 수를 직접 고릅니다.""", """계략 · 일기토는 걸지 않습니다). <b>가는 길을 다른 적 부대가 막으면 그 부대를 칩니다</b>(한 번에 병력의 1/3 이상을 잃을 싸움은 걸지 않습니다 — 그때는 직접 명령하세요). 닿는 적을 누르면 전처럼 수를 직접 고릅니다.""")
p.rep("""행군</b>합니다 — 이번 턴에 갈 수 있는 만큼 바로 가고, 턴을 마칠 때마다 한 구간씩 알아서 갑니다.""", """행군</b>합니다 — 이번 턴에 갈 수 있는 만큼 바로 가고, 턴을 마칠 때마다 한 구간씩 알아서 갑니다. 길은 적 부대의 바로 옆 칸(들어서면 그 턴의 이동이 끝납니다)을 되도록 피해 돕니다.""")

# ---- 57. 수송: 길이 남의 성 옆을 지나면 한 줄로 알린다 ----
p.rep("""<span class="rt"><b>' + (p ? eta(p) : '길 없음') + '</b></span></button>';
      }""", """<span class="rt"><b>' + (p ? eta(p) : '길 없음') + '</b>' + (p && p.near >= 0 ? '<small class="bad">' + G.bases[p.near].n + ' 옆을 지남</small>' : '') + '</span></button>';      // v0.29(57)
      }""")
p.rep("""'수송대 출발 — ' + tn + (p.turns ? ' · 약 ' + days(p.turns) : '')""", """'수송대 출발 — ' + tn + (p.turns ? ' · 약 ' + days(p.turns) : '') + (p.near >= 0 ? ' · 적 성 옆을 지납니다(' + G.bases[p.near].n + ')' : '')""")
p.save()

# ---- 모양: 함께 나갈 부대의 줄 · 수송 길의 알림 ----
c = F('src/style.css')
c.s += '''/* v0.29 */
.note.dq { margin: 0 0 9px; padding: 6px 9px; border-left: 4px solid var(--ochre); background: var(--paper-2); color: var(--ink-2); font-size: 12.5px; line-height: 1.45; }
.dlg-f.dp2 { flex-wrap: wrap; row-gap: 7px; }
.dlg-f.dp2 .pv { flex: 1 0 100%; order: -1; }
.dlg-f.dp2 .btn.more { flex: 1 1 auto; white-space: nowrap; }
.dlg-f.dp2 .btn.more.off { opacity: .45; }
.row .rt small.bad { display: block; font-size: 11px; font-weight: 700; white-space: nowrap; }
'''
c.save()

u = F('src/ui3d.js')
# ---- 소리 함수의 이름 겹침: pluck 가 둘이었다(효과음의 것 (t, freq, dur, vol) · 음악의 것 (t, hz, vol, pan) — 뒤의 것이 이겨, 녹음한 소리를 못 쓸 때의 '맑은 소리 · 낮은 소리'가 세 배쯤 크게 났다) ----
u.rep("""function pluck(t, freq, dur, vol) {""", """function pluckFx(t, freq, dur, vol) {                      // v0.29: 음악 쪽의 pluck(t, hz, vol, pan)와 이름이 겹쳐 있었다""")
u.rep("""  else if (kind === 'good') { pluck(t, 783.99, 0.55, 0.16); pluck(t + 0.12, 1174.66, 0.85, 0.18); }""", """  else if (kind === 'good') { pluckFx(t, 783.99, 0.55, 0.16); pluckFx(t + 0.12, 1174.66, 0.85, 0.18); }""")
u.rep("""  else if (kind === 'bad') { pluck(t, 293.66, 0.42, 0.17); pluck(t + 0.15, 220.0, 0.70, 0.17);""", """  else if (kind === 'bad') { pluckFx(t, 293.66, 0.42, 0.17); pluckFx(t + 0.15, 220.0, 0.70, 0.17);""")
u.save()
print('s3_ui ok')
