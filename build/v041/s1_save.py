# -*- coding: utf-8 -*-
"""v0.41 저장(코드 리뷰 R1 · R2)
   R1  다른 시대의 세이브를 살펴보기만 해도 '지금 판의 시대'(SCENARIO)가 그 시대로 바뀌어 남던 것 — 보호 기간의 날짜가 13년 뒤로 나왔다.
       세이브를 열어 보는 두 곳(saveProbe · loadFrom)이 하던 판의 모든 것(G · REPORT · EVQ · JOT · SCENARIO)을 한 묶음으로 쥐었다가(worldHold) 그대로 되돌린다(worldBack).
   R2  자동 저장이 실패해도 아무 말이 없던 것 — 실패를 한 곳(saveFail)에서 받아 뚜렷이 알리고, 저장 공간을 거치지 않고 지금 하는 판을 바로 파일로 내보내게 한다.
       '보내기'의 자동 칸은 저장 공간의 글이 아니라 메모리의 지금 모습이다. '직전' 칸을 못 남기면 하던 판을 버리기 전에 먼저 묻는다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
u = F('src/ui_panels.js')

# ---- R1 ----
u.rep("""function saveProbe(sv) {
  var g0 = G, r0 = REPORT, e0 = EVQ, j0 = JOT, ok = false;
  try { ok = deserialize(sv); if (ok) { facBases(G.player); G.units.forEach(function (u) { uLeader(u); uName(u); }); saveMetaOf(G, sv.length); serialize(); } } catch (e) { ok = false; }
  G = g0; REPORT = r0; EVQ = e0; JOT = j0; if (g0) reindex();
  return ok;
}""", """function saveProbe(sv) {
  var w = worldHold(), ok = false;
  try { ok = deserialize(sv); if (ok) { facBases(G.player); G.units.forEach(function (u) { uLeader(u); uName(u); }); saveMetaOf(G, sv.length); serialize(); } } catch (e) { ok = false; }
  finally { worldBack(w); }
  return ok;
}
/* v0.41: 하던 판의 모든 것을 한 묶음으로 쥐고(worldHold) 되돌린다(worldBack). 세이브를 여는 일(deserialize)은 G 만이 아니라 지금 판의 시대(SCENARIO)도 바꾼다 —
   0.40 까지는 G · REPORT · EVQ · JOT 만 되돌려, 194년 판에서 207년 세이브를 살펴보면 시대가 207 로 남았다(보호가 끝나는 날짜가 13년 뒤로 나왔다) */
function worldHold() { return { g: G, r: REPORT, e: EVQ, j: JOT, s: SCENARIO }; }
function worldBack(w) { G = w.g; REPORT = w.r; EVQ = w.e; JOT = w.j; SCENARIO = w.s; if (w.g) reindex(); }""")

u.rep("""function loadFrom(id) {
  var s = lsGet(slotKey(id)); if (!s) return false;
  var keep = (inGame() && !UI.play) ? serialize() : lsGet(SAVE_KEY), ok = false, g0 = G, r0 = REPORT, e0 = EVQ, j0 = JOT;
  try { ok = deserialize(s); } catch (e) { ok = false; }
  if (!ok) { G = g0; REPORT = r0; EVQ = e0; JOT = j0; if (g0) reindex(); return false; }      // v0.12: 열지 못했으면 하던 판을 그대로 되돌린다
  if (keep && keep !== s) keepPrev(keep);
  if (id !== 'auto') { var m = metaAll()[id], m2 = saveMetaOf(G, s.length); if (m && m.len === s.length) { m2.n = m.n; m2.tr = m.tr; } slotWrite('auto', s, m2); }
  return true;
}""", """/* v0.41: 돌려주는 값 — true(불러왔다) · false(열 수 없다) · 'prev'(하던 판을 직전 칸에 남기지 못했다 — 아무것도 바꾸지 않았다. force 를 주면 남기지 못해도 불러온다) */
function loadFrom(id, force) {
  var s = lsGet(slotKey(id)); if (!s) return false;
  var keep = (inGame() && !UI.play) ? serialize() : lsGet(SAVE_KEY), ok = false, w = worldHold();
  try { ok = deserialize(s); } catch (e) { ok = false; }
  if (!ok) { worldBack(w); return false; }                              // v0.12: 열지 못했으면 하던 판을 그대로 되돌린다
  if (keep && keep !== s && !keepPrev(keep) && !force) { worldBack(w); return 'prev'; }
  if (id !== 'auto') { var m = metaAll()[id], m2 = saveMetaOf(G, s.length); if (m && m.len === s.length) { m2.n = m.n; m2.tr = m.tr; } if (slotWrite('auto', s, m2)) UI.saveBad = 0; else saveFail(); }
  return true;
}""")

# ---- R2: 자동 저장의 실패 ----
u.rep("""function saveGame() { if (!G || G.over || UI.play) return false; var s = serialize(); return slotWrite('auto', s, saveMetaOf(G, s.length)); }""",
"""function saveGame() {
  if (!G || G.over || UI.play) return false;
  var s = serialize(), ok = slotWrite('auto', s, saveMetaOf(G, s.length));
  if (ok) UI.saveBad = 0; else saveFail();
  return ok;
}
/* v0.41 자동 저장이 되지 않았다. 부르는 곳이 스물 가까이 되므로 여기 한 곳에서 받는다: UI.saveBad = 1(아직 알리지 않음) → 2(알렸다). 저장이 다시 되면 0.
   창(showSaveFail)은 다른 창이나 돌려 보기를 덮지 않고, 화면이 빌 때 한 번 뜬다(saveFailTick). 되지 않는 동안 [지금 할 일]의 맨 위에도 남는다 */
function saveFail() { if (!UI.saveBad) UI.saveBad = 1; setTimeout(saveFailTick, 60); }
function saveFailTick() {
  if (UI.saveBad !== 1 || !inGame()) return;
  if (MODAL || UI.play || UI.busy || document.hidden) { setTimeout(saveFailTick, 700); return; }
  UI.saveBad = 2; showSaveFail();
}
function saveFailWhy() { return canStore() ? '저장 공간이 모자랍니다' : '이 화면에서는 저장 공간을 쓸 수 없습니다'; }
function showSaveFail() {
  sfx('bad');
  showDialog({
    render: function () {
      var full = canStore();
      return dlgHead('자동 저장이 되지 않았습니다') + '<div class="dlg-b"><p class="bad"><b>' + saveFailWhy() + '.</b></p><p>지금 창을 닫으면 <b>마지막으로 저장된 때 뒤의 일이 사라집니다.</b> 지금 하는 판을 파일로 내보내 두세요 — 저장 공간을 거치지 않고 바로 나갑니다.</p>' +
        '<div class="cmds c1"><button class="cmd pri" type="button" data-a="out"><b>지금 판을 파일로 내보내기</b><small>' + dateStr() + ' · 다시 열 때는 불러오기 → 파일에서 가져오기</small></button>' +
        (full ? '<button class="cmd" type="button" data-a="slots"><b>저장 칸 비우기</b><small>안 쓰는 칸을 지우면 자동 저장이 다시 됩니다</small></button>' : '') +
        '<button class="cmd" type="button" data-a="again"><b>다시 저장해 보기</b></button></div></div>';
    },
    on: {
      out: function () { showSaveSend('auto'); },
      slots: function () { showSaves('load'); },
      again: function () { if (saveGame()) { closeDialog(); toast('저장했습니다 — 자동 저장이 다시 됩니다', 2400); refreshSheet(); } else { UI.saveBad = 2; toast('아직 저장되지 않습니다 — ' + saveFailWhy(), 2800); refreshDialog(); } }
    }
  });
}""")
u.rep("""function saveTo(id) { if (!G || G.over || UI.play) return false; var s = serialize(), m = saveMetaOf(G, s.length); if (!slotWrite(id, s, m)) return false; slotWrite('auto', s, m); return true; }""",
"""function saveTo(id) { if (!G || G.over || UI.play) return false; var s = serialize(), m = saveMetaOf(G, s.length); if (!slotWrite(id, s, m)) return false; if (slotWrite('auto', s, m)) UI.saveBad = 0; else saveFail(); return true; }""")
u.rep("""function keepPrev(keep) {
  var s = keep || lsGet(SAVE_KEY); if (!s) return;
  var m = null; try { m = saveMetaOf(JSON.parse(s), s.length); } catch (e) { return; }""", """/* v0.41: 남겼는지를 돌려준다 — 남길 것이 없거나(저장된 판이 없다) 열 수 없는 글이면 true(잃을 것이 없다), 공간이 모자라 못 남겼으면 false */
function keepPrev(keep) {
  var s = keep || lsGet(SAVE_KEY); if (!s) return true;
  var m = null; try { m = saveMetaOf(JSON.parse(s), s.length); } catch (e) { return true; }""")
u.rep("""  slotWrite('prev', s, m);
}""", """  return slotWrite('prev', s, m);
}""")
# 불러오기 창
u.rep("""        if (!loadFrom(id)) { toast('불러오지 못했습니다'); return; }
        closeDialog(); if (game) clearSel();""", """        var got = loadFrom(id, st.arm === 'l' + id);
        if (got === 'prev') { st.arm = 'l' + id; refreshDialog(); toast('하던 판을 직전 칸에 남길 자리가 없습니다 — 그래도 불러오려면 한 번 더 누르세요(하던 판은 사라집니다)', 4200); return; }
        if (!got) { toast('불러오지 못했습니다'); return; }
        closeDialog(); if (game) clearSel();""")
u.rep("""act = '<button class="btn" type="button" data-a="sload" data-v="' + id + '">불러오기</button>';""", """act = '<button class="btn' + (st.arm === 'l' + id ? ' pri' : '') + '" type="button" data-a="sload" data-v="' + id + '">' + (st.arm === 'l' + id ? '그래도 불러오기' : '불러오기') + '</button>';""")
# 새 게임
u.rep("""      go: function () { if (st.f < 0) return; closeDialog(); keepPrev(); newGame(""", """      go: function () { if (st.f < 0) return; if (!keepPrev() && st.lose !== 1) { st.lose = 1; toast('하던 판을 직전 칸에 남길 자리가 없습니다 — 그래도 시작하려면 한 번 더 누르세요(하던 판은 사라집니다)', 4200); return; } closeDialog(); newGame(""")
# 제목 화면의 이어하기: loadGame 은 자동 칸 그대로라 직전 칸을 쓰지 않는다(keep === s) — 그대로 둔다

# ---- R2: 보내기 — 자동 칸은 메모리의 지금 모습 ----
u.rep("""function saveFileText(id) {
  var sv = lsGet(slotKey(id)), m = slotInfo(id); if (!sv || !m || m.bad) return null;""", """/* v0.41: 게임 안에서 '자동' 칸은 저장 공간의 글이 아니라 메모리의 지금 모습이다 — 자동 저장이 되지 않았어도 옛 모습을 '지금 하는 판'이라며 보내지 않는다 */
function saveFileText(id) {
  var sv, m;
  if (id === 'auto' && inGame() && !UI.play) { sv = serialize(); m = saveMetaOf(G, sv.length); }
  else { sv = lsGet(slotKey(id)); m = slotInfo(id); }
  if (!sv || !m || m.bad) return null;""")
u.rep("""function showSaveSend() {
  if (inGame() && !UI.play) saveGame();                          // 지금 모습을 자동 저장에 먼저 적는다 — '자동' 칸이 곧 지금 하는 판이다
  var st = { id: '' }, game = inGame(), dlg;""", """function showSaveSend(pick) {                                     // pick(v0.41): 처음부터 그 칸을 고른 채로('auto' — 자동 저장이 되지 않았을 때)
  if (inGame() && !UI.play && !pick) saveGame();                 // 지금 모습을 자동 저장에 먼저 적는다 — '자동' 칸이 곧 지금 하는 판이다
  var st = { id: pick || '' }, game = inGame(), dlg;""")
u.rep("""for (var i = 0; i < ids.length; i++) { var m = slotInfo(ids[i]); if (!m || m.bad) continue; n++; rows += saveRowHtml(ids[i], m, '<button class="btn" type="button" data-a="spick\"""", """for (var i = 0; i < ids.length; i++) { var m = (ids[i] === 'auto' && game && !UI.play) ? saveMetaOf(G, 0) : slotInfo(ids[i]); if (!m || m.bad) continue; n++; rows += saveRowHtml(ids[i], m, '<button class="btn" type="button" data-a="spick\"""")
# ---- 지금 할 일의 맨 위 ----
u.rep("""directUnits(f), seen = {};      // v0.10: 할 일은 직할 거점·직할 부대만. 적이 다가온 것은 군단의 거점도 알린다
""", """directUnits(f), seen = {};      // v0.10: 할 일은 직할 거점·직할 부대만. 적이 다가온 것은 군단의 거점도 알린다
  if (UI.saveBad) out.push({ cls: 'warn', ic: '!', t: '자동 저장이 되지 않습니다', s: saveFailWhy() + ' · 지금 판을 파일로 내보낼 수 있습니다', go: ['savefail'], lb: '열기', info: 1 });      // v0.41
""")
u.rep("  else if (g[0] === 'corpsnew') showCorpsNew();", "  else if (g[0] === 'corpsnew') showCorpsNew();\n  else if (g[0] === 'savefail') showSaveFail();")
u.save()
print('s1 ok')
