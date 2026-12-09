# -*- coding: utf-8 -*-
"""v0.39 (59) 군주의 작위가 임명할 수 있는 품계의 위를 정한다.
   (12-09 20:08) "임명할 수 있는 한계가 군주가 높지 않으면 임명할 수 없어야할듯하다. 군주가 관직이 있어야 임명이 가능해야하고, 군주는 조정에서부터 임명을 받거나 조정이 없거나 내가 왕이면 임명이 되거나 등"
   → 내 안 a · b · c 에 (20:19) "a 로 하고.."
   a: 조정이 있는 동안(COURT_END 년 전이고, 황제를 칭한 세력이 없을 때) 군주의 작위가 위를 정한다
      태수 4(중랑장 · 별가) · 자사 6(편장군 · 간의대부) · 주목 8(정로장군 · 시중) · 공 10(전장군 · 상서령) · 왕 · 황제 12(끝까지).
      조정이 없으면 누구나 끝까지. 이미 앉은 사람은 내리지 않는다. 다른 세력도 같은 규칙.
      작위가 오르면 알린다 — 조정이 있으면 "조정의 사신이 와서 ○○을 자사에 봉했습니다"."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""var TITLES = [[20, '황제'], [12, '왕'], [7, '공'], [4, '주목'], [2, '자사'], [0, '태수']];
""",
      """var TITLES = [[20, '황제'], [12, '왕'], [7, '공'], [4, '주목'], [2, '자사'], [0, '태수']];
/* v0.39(59) 임명의 한계: 조정이 있는 동안(COURT_END 년 전이고 황제를 칭한 세력이 없을 때) 군주의 작위가 임명할 수 있는 품계의 위를 정한다(무관 · 문관 같은 품계).
   조정이 없으면 누구나 끝까지 임명한다. 이미 앉은 사람은 내리지 않는다 */
var RANK_BY_TITLE = { '태수': 4, '자사': 6, '주목': 8, '공': 10, '왕': 12, '황제': 12 };
var COURT_END = 220;
""")
d.save()

c = F('src/core.js')
# 1) 조정 · 한계 · 알림
c.rep("""function cmdCap(o) {
  var v = 4000 + (o.ldr >= 90 ? 2000 : o.ldr >= 80 ? 1000 : o.ldr >= 70 ? 500 : 0);""",
      """/* v0.39(59) 조정과 임명의 한계 */
function courtOn() {                                                  // 조정이 있는가: COURT_END 년 전이고, 황제를 칭한 세력이 없다. 한번 사라진 조정(G.court = 0)은 돌아오지 않는다
  if (G.court === 0 || G.year >= COURT_END) return false;
  for (var i = 0; i < G.factions.length; i++) if (G.factions[i].alive && titleOf(i) === '황제') return false;
  return true;
}
function rankCap(f) { var v = courtOn() ? RANK_BY_TITLE[titleOf(f)] : undefined; return v === undefined ? RANKS.length - 1 : Math.min(RANKS.length - 1, v); }      // 그 세력이 지금 임명할 수 있는 가장 높은 품계
function rankNeedTitle(r) { for (var i = TITLES.length - 1; i >= 0; i--) if (RANK_BY_TITLE[TITLES[i][1]] >= r) return TITLES[i][1]; return TITLES[0][1]; }      // r 품계를 임명하려면 군주가 적어도 이 작위
function titleIdx(t) { for (var i = 0; i < TITLES.length; i++) if (TITLES[i][1] === t) return i; return TITLES.length - 1; }      // 0 = 황제 … 5 = 태수
function titleInit() {                                                // 알린 작위(F.tl) · 조정이 있는가(G.court)를 지금 값으로 — 새 판 · 옛 저장
  for (var i = 0; i < G.factions.length; i++) if (G.factions[i].alive && G.factions[i].tl === undefined) G.factions[i].tl = titleOf(i);
  if (G.court === undefined) G.court = courtOn() ? 1 : 0;
}
/* 턴마다: 작위가 오르내린 것 · 조정이 사라진 것을 알린다(내 세력의 것 — 황제를 칭한 것은 누구의 것이든) */
function titleTick() {
  var pl = G.player, say = !G.aiOnly && G.factions[pl] && G.factions[pl].alive, was = G.court, emp = -1, i, F, t;
  var cap = say ? (facCities(pl)[0] || facBases(pl)[0]) : null, pc = cap ? cap.c : 0, pr = cap ? cap.r : 0;
  function lordN(f) { var L = off(G.factions[f].lord); return L ? L.n : G.factions[f].name; }
  function ro(w) { return w + (josa(w, 'YN').slice(-1) === 'Y' ? '으로' : '로'); }
  for (i = 0; i < G.factions.length; i++) {
    F = G.factions[i]; if (!F.alive) continue; t = titleOf(i);
    if (F.tl === undefined) { F.tl = t; continue; }
    if (t === F.tl) continue;
    var up = titleIdx(t) < titleIdx(F.tl); F.tl = t;
    if (up && t === '황제') { emp = i; continue; }                 // 아래에서 조정이 사라진 것과 함께 알린다
    if (i !== pl || !say) continue;
    var on = courtOn(), rc = rankCap(pl), lim = rankTitle('m', rc) + ' · ' + rankTitle('c', rc);
    if (up) {
      var txt = on ? '<b>조정의 사신이 와서 ' + josa(lordN(pl), '을를') + ' ' + t + '에 봉했습니다</b> — 이제 ' + lim + '까지 임명할 수 있습니다' : '<b>' + josa(lordN(pl), '이가') + ' ' + t + '에 올랐습니다</b>';
      logMsg(on ? '조정이 ' + josa(lordN(pl), '을를') + ' ' + t + '에 봉했다 — ' + lim + '까지 임명할 수 있다' : josa(lordN(pl), '이가') + ' ' + t + '에 올랐다', pc, pr, pl, 2);
      ev({ t: 'news', hold: on ? 1 : 0, f: pl, c: pc, r: pr, text: txt });
    } else if (on) {
      logMsg('작위가 ' + ro(t) + ' 내려갔다 — 새로 임명할 수 있는 자리는 ' + lim + '까지(이미 앉은 사람은 그대로)', pc, pr, pl, 2);
      ev({ t: 'news', f: pl, c: pc, r: pr, warn: 1, text: '<b>작위가 ' + ro(t) + ' 내려갔습니다</b> — 새로 임명할 수 있는 자리는 ' + lim + '까지입니다(이미 앉은 사람은 그대로)' });
    }
  }
  var now = courtOn() ? 1 : 0;
  if (was === undefined) { G.court = now; return; }
  if (emp >= 0 && say) {
    var ec = facCities(emp)[0] || facBases(emp)[0] || cap;
    logMsg(josa(lordN(emp), '이가') + ' 황제를 칭했다' + (was && !now ? ' — 조정이 사라져 누구나 작위와 관계없이 임명한다' : ''), ec ? ec.c : pc, ec ? ec.r : pr, pl, 2);
    ev({ t: 'news', hold: 1, f: emp, c: ec ? ec.c : pc, r: ec ? ec.r : pr, warn: emp !== pl ? 1 : 0, text: '<b>' + josa(lordN(emp), '이가') + ' 황제를 칭했습니다</b>' + (was && !now ? ' — 한의 조정은 사라졌습니다. 이제 모든 세력이 작위와 관계없이 끝까지 임명합니다' : '') });
  } else if (was && !now && say) {
    logMsg('한 황실의 명이 더는 닿지 않는다 — 이제 작위와 관계없이 끝까지 임명한다', pc, pr, pl, 2);
    ev({ t: 'news', hold: 1, f: pl, c: pc, r: pr, text: '<b>한 황실의 명이 더는 닿지 않습니다</b> — 이제 작위와 관계없이 끝까지 임명할 수 있습니다' });
  }
  G.court = now;
}
function cmdCap(o) {
  var v = 4000 + (o.ldr >= 90 ? 2000 : o.ldr >= 80 ? 1000 : o.ldr >= 70 ? 500 : 0);""")
# 2) 임명: 한계 위의 자리는 못 앉힌다(이미 그 자리에 앉은 사람은 그대로)
c.rep("""  if (!(r > RANK_FREE) || r >= RANKS.length) return '임명하는 자리가 아닙니다';
""",
      """  if (!(r > RANK_FREE) || r >= RANKS.length) return '임명하는 자리가 아닙니다';
  if (r > rankCap(o.f) && !(o.rk === r && o.tr === tr)) return '군주가 ' + titleOf(o.f) + '입니다 — ' + josa(rankTitle(tr, r), '은는') + ' 군주가 ' + josa(rankNeedTitle(r), '이가') + ' 되어야 임명할 수 있습니다';      // v0.39(59)
""")
# 3) 자동 임명도 한계까지만
c.rep("""    for (var r = RANKS.length - 1; r > RANK_FREE; r--) {
      var left = rankSeatsLeft(f, tr, r); if (left <= 0) continue;""",
      """    for (var r = rankCap(f); r > RANK_FREE; r--) {                  // v0.39(59): 군주의 작위가 허락하는 자리까지
      var left = rankSeatsLeft(f, tr, r); if (left <= 0) continue;""")
# 4) 새 판
c.rep("""  for (i = 0; i < G.factions.length; i++) rankAuto(i); G.rk36 = 1;    // v0.36(50): 관직 — 처음의 공적대로 자리를 채운다
""",
      """  for (i = 0; i < G.factions.length; i++) rankAuto(i); G.rk36 = 1;    // v0.36(50): 관직 — 처음의 공적대로 자리를 채운다
  titleInit();                                                          // v0.39(59): 처음의 작위 · 조정
""")
# 5) 턴마다(달의 자동 임명보다 먼저 — 오른 작위로 채운다)
c.rep("""  if (newMonth) {                                                     // v0.36: 보수(15) · 포로(39) · 자동 임명(50)
    payMonth(); captiveMonth();""",
      """  titleTick();                                                        // v0.39(59): 작위가 오르내린 것 · 조정이 사라진 것
  if (newMonth) {                                                     // v0.36: 보수(15) · 포로(39) · 자동 임명(50)
    payMonth(); captiveMonth();""")
# 6) 옛 저장
c.rep("""  if (!G.r38) {                                                      // v0.38: 명부에서 고친 일곱 사람의 나이를 이 판에도 맞춘다""",
      """  if (G.court === undefined) {                                       // v0.39(59): 임명의 한계(옛 저장에는 없다 — 이미 앉은 사람은 그대로 두고, 지금의 작위 · 조정을 적어 둔다)
    titleInit();
    if (courtOn() && G.factions[G.player] && G.factions[G.player].alive && rankCap(G.player) < RANKS.length - 1) {
      var c39 = facCities(G.player)[0] || facBases(G.player)[0], k39 = rankCap(G.player);
      logMsg('임명의 한계가 생겼습니다(v0.39) — 조정이 있는 동안은 군주의 작위(' + titleOf(G.player) + ')가 임명할 수 있는 자리의 위를 정합니다: 지금은 ' + rankTitle('m', k39) + ' · ' + rankTitle('c', k39) + '까지. 이미 앉은 사람은 그대로입니다', c39 ? c39.c : undefined, c39 ? c39.r : undefined, G.player, 2);
    }
  }
  if (!G.r38) {                                                      // v0.38: 명부에서 고친 일곱 사람의 나이를 이 판에도 맞춘다""")
c.save()

u = F('src/ui_panels.js')
# 7) 관직 창: 지금의 한계를 적고, 한계 위의 줄은 흐리게 · 누르면 까닭
u.rep("""      var F0 = G.factions[me], auto = F0.rankAuto !== 0, pool = rankPool(me), payAll = pool.reduce(function (s, o) { return s + payOf(o); }, 0), r;""",
      """      var F0 = G.factions[me], auto = F0.rankAuto !== 0, pool = rankPool(me), payAll = pool.reduce(function (s, o) { return s + payOf(o); }, 0), r, capR = rankCap(me), court = courtOn();      // v0.39(59): capR = 지금 임명할 수 있는 가장 높은 품계""")
u.rep("""<b>자리 수가 정해져 있어 임명합니다</b>. 달마다 보수 합계 <b>금 ' + fmt(payAll) + '</b>.</p><div class="rows rkl">';""",
      """<b>자리 수가 정해져 있어 임명합니다</b>. 달마다 보수 합계 <b>금 ' + fmt(payAll) + '</b>.</p>' +
        '<p class="note rkc">' + (court ? '군주의 작위 <b>' + titleOf(me) + '</b> — 조정이 있는 동안은 <b>' + rankTitle(tab, capR) + '</b>까지 임명할 수 있습니다' + (capR < RANKS.length - 1 ? '(작위가 오르면 더 위까지)' : '') + '.' : '조정이 없습니다 — 작위와 관계없이 끝까지 임명할 수 있습니다.') + '</p><div class="rows rkl">';""")
u.rep("""        h += '<button class="row rkr" type="button" data-a="rk" data-v="' + r + '"><span class="mid">""",
      """        var lock = r > capR;                                          // v0.39(59): 군주의 작위가 모자란 자리
        h += '<button class="row rkr' + (lock ? ' dim lock' : '') + '" type="button" data-a="rk" data-v="' + r + '"><span class="mid">""")
u.rep("""'</span></span><span class="rt">' + (hs.length < RANK_SEATS[r] && can ? '<b class="hi">임명</b><br><small>후보 ' + can + '</small>' : (hs.length ? '바꾸기' : '<small>후보 없음</small>')) + '</span></button>';""",
      """'</span></span><span class="rt">' + (lock ? '<small>군주가<br>' + rankNeedTitle(r) + '부터</small>' : hs.length < RANK_SEATS[r] && can ? '<b class="hi">임명</b><br><small>후보 ' + can + '</small>' : (hs.length ? '바꾸기' : '<small>후보 없음</small>')) + '</span></button>';""")
u.rep("""        var r = +el.getAttribute('data-v'), hs = rankHolders(me, tab, r), list = elig(tab, r);
""",
      """        var r = +el.getAttribute('data-v'), hs = rankHolders(me, tab, r), list = elig(tab, r);
        if (r > rankCap(me) && !hs.length) return toast(josa(rankTitle(tab, r), '은는') + ' 군주가 ' + josa(rankNeedTitle(r), '이가') + ' 되어야 임명할 수 있습니다 (지금 ' + titleOf(me) + ')', 3000);      // v0.39(59) — 이미 앉은 사람이 있으면 열어서 내릴 수는 있다
""")
# 8) 도움말
u.rep("""[달마다 자동]을 켜 두면 달이 바뀔 때마다 그렇게 합니다. 세력을 떠나면 자리는 사라집니다.</p>' +""",
      """[달마다 자동]을 켜 두면 달이 바뀔 때마다 그렇게 합니다. 세력을 떠나면 자리는 사라집니다.</p>' +
  '<p><b>임명의 한계(v0.39)</b> — <b>조정이 있는 동안</b>(' + COURT_END + '년 전이고, 황제를 칭한 세력이 없을 때)은 <b>군주의 작위가 임명할 수 있는 자리의 위를 정합니다</b>: ' + TITLES.slice().reverse().map(function (t) { return t[1] + ' → ' + RANKS[RANK_BY_TITLE[t[1]]] + ' · ' + RANKS_CIV[RANK_BY_TITLE[t[1]]]; }).join(' / ') + '. 도시가 늘어 작위가 오르면 조정의 사신이 와서 봉하고, 그때부터 더 높은 자리를 임명할 수 있습니다. 작위가 내려가도 이미 앉은 사람은 그대로입니다. 조정이 없으면 누구나 끝까지 임명합니다. 다른 세력도 같은 규칙을 따릅니다.</p>' +""")
u.save()

s = F('src/style.css')
s.rep(""".tabs.rkt { margin: 0 0 8px; }""",
      """.tabs.rkt { margin: 0 0 8px; }
.note.rkc { margin: -2px 0 8px; color: var(--ink-2); }      /* v0.39(59): 지금 임명할 수 있는 위 */
.row.rkr.lock .rt small { line-height: 1.25; }""")
s.save()
print('s3 ok')
