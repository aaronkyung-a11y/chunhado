# -*- coding: utf-8 -*-
"""v0.30 난이도(13): 쉬움 · 보통(지금까지의 판) · 어려움.
   (11-26 21:18) "난이도도 조정하면 좋겠다. 아것보다 더 쉬운것도 있고 어려운 것도 있게" · (21:23) "난이도 조정에서 상대 세력의 적극성 중에 플레이어를 더 견제한다는 건 빼자"
   거는 곳: 플레이어가 있는 판의 AI 세력에만 — 금 · 병량 수입(inc) · 징병 수(draft) · 치러 나설 때 바라는 병력(need — 대상이 누구든 같다).
   쉬움에서만: 내 등용(recruit) · 계략(ploy)의 성공률을 조금. 전투의 셈은 건드리지 않는다. AI 대전(aiOnly)과 옛 저장은 보통이다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""/* 다른 세력의 무장 등용(v0.9).""",
      """/* v0.30 난이도: 플레이어가 있는 판의 AI 세력에게만 건다. inc = 금 · 병량 수입의 곱 · draft = 징병 수의 곱 · need = 남의 거점을 치러 나설 때 바라는 병력의 곱(작을수록 일찍 나선다 — 대상이 플레이어든 아니든 같다)
   recruit · ploy = 내(플레이어) 등용 · 계략의 성공률에 더하는 값(%p). 전투 피해의 셈은 난이도와 상관없다. G.diff 가 없으면(옛 저장) 보통 */
var DIFF = {
  easy:   { name: '쉬움',   inc: 0.85, draft: 0.85, need: 1.15, recruit: 5, ploy: 5 },
  normal: { name: '보통',   inc: 1,    draft: 1,    need: 1,    recruit: 0, ploy: 0 },
  hard:   { name: '어려움', inc: 1.2,  draft: 1.2,  need: 0.9,  recruit: 0, ploy: 0 }
};
var DIFF_ORDER = ['easy', 'normal', 'hard'];
/* 다른 세력의 무장 등용(v0.9).""")
d.save()

c = F('src/core.js')
c.rep("""function newGame(playerFaction, seed, scen, life) {      // v0.23: scen = 시대(없으면 194년 군웅할거) · life = false 면 수명을 끈 판""",
      """function diffOf() { return (G && DIFF[G.diff]) || DIFF.normal; }
function diffAI(f) { return !!G && !G.aiOnly && f >= 0 && f !== G.player; }      // 난이도가 걸리는 세력: 플레이어가 있는 판의 다른 세력
function diffText(k) {                                           // 고르는 화면 · 메뉴에 적는 숫자
  var D = DIFF[k] || DIFF.normal, pc = function (x) { return (x >= 1 ? '+' : '−') + Math.round(Math.abs(x - 1) * 100) + '%'; };
  if (D.inc === 1 && D.draft === 1 && D.need === 1 && !D.recruit && !D.ploy) return '지금까지의 판과 같습니다.';
  return '상대 세력의 수입 ' + pc(D.inc) + ' · 징병 ' + pc(D.draft) + ' · ' + (D.need > 1 ? '병력을 ' + Math.round((D.need - 1) * 100) + '% 더 모아야 치러 나섭니다' : '병력을 ' + Math.round((1 - D.need) * 100) + '% 덜 모으고도 치러 나섭니다') +
    (D.recruit || D.ploy ? ' · 내 등용 +' + D.recruit + '%p · 계략 +' + D.ploy + '%p' : '') + '. 전투의 셈은 같고, 나만 따로 노리지는 않습니다.';
}
function newGame(playerFaction, seed, scen, life, diff) {      // v0.23: scen = 시대(없으면 194년 군웅할거) · life = false 면 수명을 끈 판 · v0.30: diff = 난이도(없으면 보통)""")
c.rep("""  G.seed0 = G.seed;                                                // 판마다 고정된 씨앗""", """  G.diff = DIFF[diff] ? diff : 'normal';
  G.seed0 = G.seed;                                                // 판마다 고정된 씨앗""")
c.rep("""  v *= 0.5 + 0.5 * b.order / 100;
  if (baseHasSkill(b, '부호')) v *= 1.2;
  return Math.round(v);""", """  v *= 0.5 + 0.5 * b.order / 100;
  if (baseHasSkill(b, '부호')) v *= 1.2;
  if (diffAI(b.owner)) v *= diffOf().inc;                           // v0.30 난이도
  return Math.round(v);""")
c.rep("""  v *= 0.5 + 0.5 * b.order / 100;
  if (baseHasSkill(b, '미도')) v *= 1.2;
  return Math.round(v);""", """  v *= 0.5 + 0.5 * b.order / 100;
  if (baseHasSkill(b, '미도')) v *= 1.2;
  if (diffAI(b.owner)) v *= diffOf().inc;                           // v0.30 난이도
  return Math.round(v);""")
c.rep("""  if (anyHas(os, '명성')) v *= 1.5;
  return Math.round(v / 10) * 10;""", """  if (anyHas(os, '명성')) v *= 1.5;
  if (diffAI(b.owner)) v *= diffOf().draft;                         // v0.30 난이도
  return Math.round(v / 10) * 10;""")
# 내 등용(쉬움): 재야 · 포로 · 다른 세력의 무장 — 0 인 것(인연 · 충성 100 …)은 그대로 0
c.rep("""    q = clamp(Math.round(q), 0, POACH.max);
    if (gr && gr.bond) q = Math.min(q, TIES.grudgeCap);
    return { p: q, why: why, tie: tie };""", """    if (b.owner === G.player && !G.aiOnly && diffOf().recruit) { q += diffOf().recruit; why.push(['난이도 ' + diffOf().name, diffOf().recruit]); }      // v0.30
    q = clamp(Math.round(q), 0, POACH.max);
    if (gr && gr.bond) q = Math.min(q, TIES.grudgeCap);
    return { p: q, why: why, tie: tie };""")
c.rep("""  if (gr) { p += TIES.grudge; why.push([gr.lord.n + ' 참수의 원한', TIES.grudge]); }
  p = clamp(Math.round(p), RECRUIT.min, RECRUIT.max);""", """  if (gr) { p += TIES.grudge; why.push([gr.lord.n + ' 참수의 원한', TIES.grudge]); }
  if (b.owner === G.player && !G.aiOnly && diffOf().recruit) { p += diffOf().recruit; why.push(['난이도 ' + diffOf().name, diffOf().recruit]); }      // v0.30
  p = clamp(Math.round(p), RECRUIT.min, RECRUIT.max);""")
c.rep("""  var p = base + (it - ti) * mul;
  if (uHas(u, '허실')) p += 20;""", """  var p = base + (it - ti) * mul;
  if (u.f === G.player && !G.aiOnly) p += diffOf().ploy;             // v0.30 난이도(쉬움)
  if (uHas(u, '허실')) p += 20;""")
c.save()

a = F('src/ai.js')
a.rep("""        need = AISCOPE ? corpsNeed(corpsDef(T), len, T) : def * mul + 2500 + (T.kind === 'gate' ? 1500 : 0);""",
      """        need = AISCOPE ? corpsNeed(corpsDef(T), len, T) : aiNeed(f, T, def, mul);""")
a.rep("""function aiOffense(f) {""", """/* AI 세력이 남의 거점을 치러 나설 때 바라는 병력: 수비 × mul + 2,500(관문 +1,500). v0.30: 난이도의 need 를 곱한다 — 대상이 누구든 같다 */
function aiNeed(f, T, def, mul) { var n = def * mul + 2500 + (T.kind === 'gate' ? 1500 : 0); return diffAI(f) ? n * diffOf().need : n; }
function aiOffense(f) {""")
# 징병의 한도(AI 세력이 한 도시에 모으는 병력의 위): 징병 수만 곱해서는 병력이 한도에 걸려 달라지지 않았다(잰 것 — CHANGELOG)
a.rep("""    var cap = Math.min(45000, 10000 + baseOfficers(b).length * 3500);""",
      """    var cap = Math.min(45000, 10000 + baseOfficers(b).length * 3500);
    if (!AISCOPE && diffAI(f)) cap = Math.round(cap * diffOf().draft);      // v0.30 난이도""")
a.save()

# ---- 화면: 새 판 창에서 고른다(숫자를 적는다) · 메뉴에 지금 판의 난이도 ----
p = F('src/ui_panels.js')
p.rep("""  var st = { f: -1, scen: UI.scenPick || '194', life: UI.lifePick !== false }, S = null, info = [];""",
      """  var st = { f: -1, scen: UI.scenPick || '194', life: UI.lifePick !== false, diff: DIFF[UI.diffPick] ? UI.diffPick : 'normal' }, S = null, info = [];""")
p.rep("""(st.life ? '무장이 제 수명에 세상을 떠나고, 아이가 태어납니다' : '무장이 늙어 죽지 않습니다 · 아이도 태어나지 않습니다') + '</span></button><div class="rows">';""",
      """(st.life ? '무장이 제 수명에 세상을 떠나고, 아이가 태어납니다' : '무장이 늙어 죽지 않습니다 · 아이도 태어나지 않습니다') + '</span></button>';
      h += '<div class="dfb" role="group" aria-label="난이도"><span class="dfl">난이도</span>';      // v0.30(13)
      DIFF_ORDER.forEach(function (k) { h += '<button type="button" class="dfo' + (k === st.diff ? ' on' : '') + '" data-a="diff" data-v="' + k + '" aria-pressed="' + (k === st.diff ? 'true' : 'false') + '">' + DIFF[k].name + '</button>'; });
      h += '</div><p class="dfn" id="dfN">' + diffText(st.diff) + '</p><div class="rows">';""")
p.rep("""      life: function () { st.life = !st.life; UI.lifePick = st.life; sfx('ui'); refreshDialog(); },
      f: function (el) { st.f = +el.getAttribute('data-v'); refreshDialog(); },""",
      """      life: function () { st.life = !st.life; UI.lifePick = st.life; sfx('ui'); refreshDialog(); },
      diff: function (el) { st.diff = el.getAttribute('data-v'); UI.diffPick = st.diff; sfx('ui'); refreshDialog(); },
      f: function (el) { st.f = +el.getAttribute('data-v'); refreshDialog(); },""")
p.rep("""newGame(st.f, undefined, st.scen, st.life); saveGame(); startGame(); sfx('gong');""", """newGame(st.f, undefined, st.scen, st.life, st.diff); saveGame(); startGame(); sfx('gong');""")
p.rep("""<p class="note">턴마다 자동 저장 · 저장 칸 ' + SAVE_SLOTS + '개""", """<p class="note dfm">난이도 <b>' + diffOf().name + '</b> — ' + diffText(G.diff) + '</p><p class="note">턴마다 자동 저장 · 저장 칸 ' + SAVE_SLOTS + '개""")
p.save()
s2 = F('src/style.css')
s2.s += """/* v0.30 난이도 */
.dfb { display: flex; align-items: center; gap: 6px; margin: 0 0 4px; }
.dfb .dfl { flex: 0 0 auto; font: 900 13px var(--font-display); color: var(--ink); margin-right: 3px; }
.dfo { flex: 1 1 0; min-height: 36px; border: 1px solid var(--line-2); border-radius: 2px; background: var(--paper-2); font: 700 13px var(--font-body); color: var(--ink-2); }
.dfo.on { border-color: var(--seal); background: var(--seal); color: var(--seal-ink); }
.dfn { margin: 0 0 7px; font-size: 11.5px; line-height: 1.4; color: var(--ink-2); }
.note.dfm { margin-bottom: 4px; }
"""
s2.save()
print('s2_diff ok')
