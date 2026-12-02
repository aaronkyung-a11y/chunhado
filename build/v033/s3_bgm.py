# -*- coding: utf-8 -*-
"""v0.33(10) 음악 여덟 곡: 평시 3(field3 ~ 5) · 긴장 1(tense2) · 전투 2(battle3 · 4) · 일기토 1(duel) · 공성 1(siege).
   · 평시 · 긴장 · 전투는 곡이 늘어 차례로 돌아간다(전부터 그랬다 — 장면에 들 때마다 다음 곡).
   · 일기토(duel): 일기토 · 설전 화면이 떠 있는 동안. 닫히면 그때의 장면(대개 전투)으로 돌아간다.
   · 공성(siege): 내가 성(거점)을 치거나 내 성이 맞을 때, 그리고 적이 내 성 두 칸 안에 와 있을 때(전에는 전투곡). 들판의 싸움은 전투곡 그대로.
   · 소리 있는 영상이 도는 동안 음악을 줄였다 되돌린다(bgmDuck) — 곡을 바꾸는 흐름(bgmFade)과 부딪히지 않게 '바탕 크기 × 줄임'으로 나눠 셈한다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
g = F('src/ui3d.js')
g.rep("""var BGM_TRACKS = { title: ['title'], field: ['field1', 'field2'], tense: ['tense'], battle: ['battle1', 'battle2'], victory: ['victory'], defeat: ['defeat'] };
var BGM = { el: null, name: '', want: '', vol: 0.5, dead: {}, tok: 0, mode: '', idx: {}, file: '' };""",
"""var BGM_TRACKS = { title: ['title'], field: ['field1', 'field2', 'field3', 'field4', 'field5'], tense: ['tense', 'tense2'], battle: ['battle1', 'battle2', 'battle3', 'battle4'],
  duel: ['duel'], siege: ['siege'], victory: ['victory'], defeat: ['defeat'] };      // v0.33(10): 평시 +3 · 긴장 +1 · 전투 +2 · 일기토 · 공성
var BGM = { el: null, name: '', want: '', vol: 0.5, dead: {}, tok: 0, mode: '', idx: {}, file: '', duck: 1, dk: 0 };      // duck = 영상의 소리에 자리를 내주는 몫(0 ~ 1)""")
g.rep("""SYN.g.gain.exponentialRampToValueAtTime(BGM.vol * SYN.style.gain, t + 1.6);""", """SYN.g.gain.exponentialRampToValueAtTime(Math.max(0.0001, BGM.vol * BGM.duck * SYN.style.gain), t + 1.6);""")
g.rep("""function bgmFade(a, to, ms, end, tok) {
  var from = a.volume, t0 = performance.now();
  (function step() {
    if (tok !== BGM.tok) return;
    var t = clamp((performance.now() - t0) / ms, 0, 1);
    try { a.volume = from + (to - from) * t; } catch (e) { /* */ }
    if (t < 1) setTimeout(step, 40); else if (end) end();
  })();
}""",
"""function bgmSet(a, base) { a._b = base; try { a.volume = clamp(base * BGM.duck, 0, 1); } catch (e) { /* */ } }      // v0.33: 곡의 바탕 크기(_b) × 줄임(BGM.duck)
function bgmFade(a, to, ms, end, tok) {
  var from = a._b === undefined ? a.volume : a._b, t0 = performance.now();
  (function step() {
    if (tok !== BGM.tok) return;
    var t = clamp((performance.now() - t0) / ms, 0, 1);
    bgmSet(a, from + (to - from) * t);
    if (t < 1) setTimeout(step, 40); else if (end) end();
  })();
}
/* v0.33: 소리 있는 영상이 도는 동안 음악을 줄인다(k = 0) · 끝나면 되돌린다(k = 1). 곡을 바꾸는 흐름과는 따로 간다 */
function bgmDuck(k, ms) {
  var from = BGM.duck, t0 = performance.now(), id = ++BGM.dk;
  (function step() {
    if (id !== BGM.dk) return;
    var t = clamp((performance.now() - t0) / (ms || 400), 0, 1), a = BGM.el;
    BGM.duck = from + (k - from) * t;
    if (a && a._b !== undefined) bgmSet(a, a._b);
    if (SYN.g && AC && SYN.style) { try { SYN.g.gain.setTargetAtTime(Math.max(0.0001, BGM.vol * BGM.duck * SYN.style.gain), AC.currentTime, 0.05); } catch (e) { /* */ } }
    if (t < 1) setTimeout(step, 40);
  })();
}""")
g.rep("""  if (!list.length) { synStart(SYN_STYLE[name] ? name : 'field'); return; }""",
      """  if (!list.length) { synStart(SYN_STYLE[name] ? name : (name === 'duel' || name === 'siege' ? 'battle' : 'field')); return; }      // v0.33: 일기토 · 공성의 곡이 없으면 만든 전투 음악""")
g.rep("""  try { a.volume = fadeIn ? 0 : BGM.vol; } catch (e) { /* */ }""", """  bgmSet(a, fadeIn ? 0 : BGM.vol);""")
g.save()

u = F('src/ui_panels.js')
u.rep("""/* 지금 틀 음악의 장면: 싸운 지 한 턴 안이거나 적이 내 성 코앞이면 전투, 적이 가까이 있으면 긴장, 아니면 평시 */
function bgmForState() {
  if (!G) return 'title';
  if (G.turn - (UI.battleTurn === undefined ? -9 : UI.battleTurn) <= 1) return 'battle';
  var bs = facBases(G.player), us = facUnits(G.player), i, tense = false;
  for (i = 0; i < bs.length; i++) {
    if (enemyUnitsNear(G.player, bs[i].c, bs[i].r, 2).length) return 'battle';""",
"""/* 지금 틀 음악의 장면: 싸운 지 한 턴 안이면 그 싸움의 곡(성을 치고 막는 싸움은 공성, 들판은 전투), 적이 내 성 코앞이면 공성, 적이 가까이 있으면 긴장, 아니면 평시 */
function bgmForState() {
  if (!G) return 'title';
  if (G.turn - (UI.battleTurn === undefined ? -9 : UI.battleTurn) <= 1) return UI.battleKind === 'siege' ? 'siege' : 'battle';
  var bs = facBases(G.player), us = facUnits(G.player), i, tense = false;
  for (i = 0; i < bs.length; i++) {
    if (enemyUnitsNear(G.player, bs[i].c, bs[i].r, 2).length) return 'siege';                // v0.33(10): 성벽 아래까지 왔다""")
u.rep("""function slotKey(id) { return id === 'auto' ? SAVE_KEY : SAVE_KEY + '_' + id; }""",
"""/* v0.33(10) 싸움이 벌어졌다 — 그 싸움의 곡을 튼다. siege = 성(거점)을 치거나 막는 싸움 */
function battleBgm(siege) { UI.battleTurn = G.turn; UI.battleKind = siege ? 'siege' : 'battle'; playBgm(UI.battleKind); }
function slotKey(id) { return id === 'auto' ? SAVE_KEY : SAVE_KEY + '_' + id; }""")
u.rep("""  keepAct(res, true);                                              // v0.22: 연출이 끝날 때까지 얽힌 부대 · 거점의 그림을 지금 모습 그대로 둔다
  UI.battleTurn = G.turn; playBgm('battle');""",
"""  keepAct(res, true);                                              // v0.22: 연출이 끝날 때까지 얽힌 부대 · 거점의 그림을 지금 모습 그대로 둔다
  battleBgm(!!(res && res.tbase >= 0) || !!(t && t.b));             // v0.33(10): 성을 치면 공성곡""")
u.rep("""    if ((e.f === G.player || e.tf === G.player) && UI.battleTurn !== G.turn) { UI.battleTurn = G.turn; playBgm('battle'); }   // 내가 얽힌 싸움이면 전투 음악으로""",
"""    if (e.f === G.player || e.tf === G.player) {                                          // 내가 얽힌 싸움이면 전투 음악으로 · v0.33(10): 성을 치는 싸움이면 공성곡(같은 열흘 안에서는 전투 → 공성으로만 바뀐다)
      var sg = !!(e.res && e.res.tbase >= 0);
      if (UI.battleTurn !== G.turn || (sg && UI.battleKind !== 'siege')) battleBgm(sg);
    }""")
u.rep("""음악은 형편에 따라 바뀝니다 — 평시에는 두 곡이 번갈아 나오고, 다른 세력의 부대가 가까이 오면 긴장된 곡으로, 싸움이 벌어지면 전투 곡으로 넘어갑니다.</p>' +""",
      """음악은 형편에 따라 바뀝니다 — 평시에는 다섯 곡이 차례로 나오고, 다른 세력의 부대가 가까이 오면 긴장된 곡(두 곡)으로, 싸움이 벌어지면 전투 곡(네 곡)으로 넘어갑니다. <b>성을 치거나 내 성이 맞을 때</b>, 적이 내 성 코앞에 와 있을 때는 공성의 곡이, <b>일기토 · 설전</b> 화면에서는 일기토의 곡이 흐릅니다.</p>' +""")
u.save()
k = F('src/duel.js')
k.rep("""  UI.busy = true;
  sfx(S.kind === 'duel' ? 'duel' : 'gong');""",
"""  UI.busy = true;
  playBgm('duel');                                                 // v0.33(10): 일기토 · 설전의 곡
  sfx(S.kind === 'duel' ? 'duel' : 'gong');""")
k.rep("""  UI.busy = !!d.busy0 && !!d.rec; if (!d.rec) sfx('ui');                  // 다시 보기는 열흘 재생 도중이다 — 그때의 상태로 되돌린다
  if (d.done) d.done(d.S);""",
"""  UI.busy = !!d.busy0 && !!d.rec; if (!d.rec) sfx('ui');                  // 다시 보기는 열흘 재생 도중이다 — 그때의 상태로 되돌린다
  if (G && !G.over) playBgm(bgmForState());                               // v0.33(10): 일기토의 곡을 걷고 그때의 장면으로
  if (d.done) d.done(d.S);""")
k.save()
print('s3_bgm ok')
