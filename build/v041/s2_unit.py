# -*- coding: utf-8 -*-
"""v0.41 부대(코드 리뷰 R3 · R6 · 81 · 82)
   R3  병량의 셈을 한 곳으로: foodPer(부대 꼴, 병력) = 열흘에 먹는 병량. 둔전(주장이든 부장이든)이면 절반.
       출진 창 · 수송 창 · 보급 · AI 의 출진 / 돌아가기 / 수송이 저마다 '병력 ÷ 20' 으로 따로 세어, 둔전이 있어도 두 배를 싣고 두 배로 모자란다고 했다. 실제 소모(phaseStart)는 맞았다.
   82  부장의 몫: 공격 = 주장 무력 × 0.5 + 부대에서 가장 높은 무력 × 0.5(전에는 0.7 : 0.3), 방어도 통솔로 같은 꼴. 값은 DEPUTY_K 하나.
   81  출진 창과 부대 창에 '부대' 줄 — 공격 · 방어 · 지력 · 공성 · 적성(주장 혼자일 때보다 오른 값에 ▲) + 부대의 특기를 도장처럼 늘어놓는다(누르면 풀이).
   R6  출진 창 ②에 가까운 거점까지의 날수와 닿았을 때 남는 병량."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js'); c = F('src/core.js'); a = F('src/ai.js'); u = F('src/ui_panels.js'); s = F('src/style.css')

d.rep("var DEPLOY_FOOD = [9, 18, 27, 36];", """var FOOD_K = { per: 20, save: 40 };      // v0.41: 열흘에 먹는 병량 = 병력 ÷ per(둔전이 있으면 ÷ save) — 셈은 core.js 의 foodPer 한 곳에서만 한다
var DEPUTY_K = 0.5;                      // v0.41(82): 부대의 공격 · 방어에서 '부대에서 가장 높은 사람'의 몫(나머지는 주장). 0.40 까지 0.3
var DEPLOY_FOOD = [9, 18, 27, 36];""")

# ---- core ----
c.rep("""function uAtk(u) { var L = uLeader(u); return (L.war * 0.7 + uWar(u) * 0.3) * UNIT_TYPES[u.type].atk * APT_MUL[uApt(u)]; }
function uDef(u) { var L = uLeader(u); return (L.ldr * 0.7 + bestOf(uMembers(u), 'ldr') * 0.3) * UNIT_TYPES[u.type].def * APT_MUL[uApt(u)]; }""",
"""function uAtk(u) { var L = uLeader(u); return (L.war * (1 - DEPUTY_K) + uWar(u) * DEPUTY_K) * UNIT_TYPES[u.type].atk * APT_MUL[uApt(u)]; }
function uDef(u) { var L = uLeader(u); return (L.ldr * (1 - DEPUTY_K) + bestOf(uMembers(u), 'ldr') * DEPUTY_K) * UNIT_TYPES[u.type].def * APT_MUL[uApt(u)]; }
/* v0.41 병량의 셈은 여기 한 곳: 부대(또는 { off: [무장 번호들], troops } 꼴)가 열흘에 먹는 병량. 둔전은 주장 · 부장 누구에게 있어도 듣는다(uHas) */
function foodPer(u, troops) { return Math.ceil((troops === undefined ? u.troops : troops) / (uHas(u, '둔전') ? FOOD_K.save : FOOD_K.per)); }
function foodTurns(food, u, troops) { var p = foodPer(u, troops); return p > 0 ? Math.floor(food / p) : 0; }      // 그 병량으로 몇 턴""")
c.rep("var need = Math.ceil(u.troops / (uHas(u, '둔전') ? 40 : 20));", "var need = foodPer(u);")
c.rep("var atk = L.war * 0.7 + bestOf(os, 'war') * 0.3, def = L.ldr * 0.7 + bestOf(os, 'ldr') * 0.3;", "var atk = L.war * (1 - DEPUTY_K) + bestOf(os, 'war') * DEPUTY_K, def = L.ldr * (1 - DEPUTY_K) + bestOf(os, 'ldr') * DEPUTY_K;")
# 어림(수송 · 출진): 병과와 무장을 줄 수 있게
c.rep("function transPlan(b, offId, gk, best) {", "function transPlan(b, offId, gk, best, as) {      // as(v0.41) = { type, off } — 수송대가 아니라 그 부대로 나갈 때의 어림(출진 창)")
c.rep("var fu = { c: sp[i][0], r: sp[i][1], f: b.owner, type: 'trans', off: [offId], done: false, mp: 0 };", "var fu = { c: sp[i][0], r: sp[i][1], f: b.owner, type: as ? as.type : 'trans', off: as ? as.off : [offId], done: false, mp: 0 };")

# ---- AI ----
a.rep("var food = Math.min(Math.ceil(troops / 20) * turns, Math.floor(b.food * 0.6));", "var food = Math.min(foodPer({ off: [leader.id].concat(subs.map(function (o) { return o.id; })) }, troops) * turns, Math.floor(b.food * 0.6));      // v0.41: 둔전이면 절반만 싣는다")
a.rep("var lowFood = u.food < Math.ceil(u.troops / 20) * tHome,", "var lowFood = u.food < foodPer(u) * tHome,")
a.rep("Math.min(b.food, Math.ceil(troops / 20) * 8)", "Math.min(b.food, foodPer({ off: [idle[0].id] }, troops) * 8)")

# ---- UI: 병량 ----
u.rep("function unitFoodTurns(x) { return x.troops > 0 ? Math.floor(x.food / Math.ceil(x.troops / (uHas(x, '둔전') ? 40 : 20))) : 0; }", "function unitFoodTurns(x) { return x.troops > 0 ? foodTurns(x.food, x) : 0; }")
u.rep("function foodDays(food, u, troops) { var per = Math.ceil(troops / (uHas(u, '둔전') ? 40 : 20)); return per > 0 ? Math.floor(food / per) : 0; }", "function foodDays(food, u, troops) { return foodTurns(food, u, troops); }")
u.rep("own = Math.ceil(t.troops / 20) * 3;", "own = foodPer(t) * 3;")
u.rep("  function per() { return Math.max(1, Math.ceil(st.troops / 20)); }                 // 열흘에 먹는 병량", "  function per() { return Math.max(1, foodPer({ off: st.ids }, st.troops)); }       // 열흘에 먹는 병량(v0.41: 고른 무장 가운데 둔전이 있으면 절반)")
u.rep("  function per() { return Math.max(1, Math.ceil(st.troops / 20)); }\n  function need()", "  function per() { return Math.max(1, foodPer({ off: [st.id] }, st.troops)); }\n  function need()")

# ---- UI: 부대 줄 ----
u.rep("function offRow(o, opt) {\n", """/* v0.41(81 · 82) 특기를 도장처럼: 부대의 모든 무장의 특기를 한 줄에 늘어놓는다(누구 것인지는 적지 않는다). 들에서는 듣지 않는 것(금 · 병량 수입 따위)은 흐리게. 누르면 풀이 */
var SK_PLOY = ['신산', '허실', '귀모', '통찰', '명경', '간파', '반계', '연환', '심모', '화신', '화공'], SK_HOME = ['부호', '미도', '명성', '능리', '번식', '발명', '인덕', '위압', '안력', '논객', '지도', '왕좌'];
function skIcon(sk) { return '<i class="ski' + (SK_PLOY.indexOf(sk) >= 0 ? ' p' : (SK_HOME.indexOf(sk) >= 0 ? ' h' : '')) + '" data-sk="' + sk + '" role="button" aria-label="특기 ' + sk + '">' + sk + '</i>'; }
function skIcons(os) {
  var seen = {}, L = []; os.forEach(function (o) { if (o.sk && !seen[o.sk]) { seen[o.sk] = 1; L.push(o.sk); } });
  L.sort(function (x, y) { return (SK_HOME.indexOf(x) >= 0) - (SK_HOME.indexOf(y) >= 0); });
  return L.length ? '<span class="skis">' + L.map(skIcon).join('') + '</span>' : '';
}
document.addEventListener('click', function (e) { var t = e.target && e.target.closest ? e.target.closest('.ski') : null; if (t) { var k = t.getAttribute('data-sk'); toast(k + ' — ' + (SKILL_TAG[k] || SKILLS[k] || ''), 2600); } }, true);
/* 부대의 값 한 줄: x = 부대(또는 { type, off, troops, max }). 주장 혼자일 때보다 오른 값에 ▲ — 부장이 무엇을 보태는지가 여기서 보인다 */
function teamCells(x, brief) {      // brief: 공격 · 방어만(출진 창 ② — 지도를 가리지 않게 한 줄로. 나머지는 ①에서 보았다)
  var solo = { type: x.type, off: [x.off[0]], troops: x.troops, max: x.max }, ap = APT_IDX[x.type] !== undefined, more = x.off.length > 1;
  function cell(k, a, b) { return '<span>' + k + ' <b>' + fmt(a) + '</b>' + (more && a > b ? '<em>▲' + fmt(a - b) + '</em>' : '') + '</span>'; }
  var h = cell('공격', Math.round(uAtk(x)), Math.round(uAtk(solo))) + cell('방어', Math.round(uDef(x)), Math.round(uDef(solo)));
  if (brief) return h;
  h += cell('지력', uInt(x), uInt(solo));
  if (x.type !== 'trans') h += cell('공성', durDmgUB(x), durDmgUB(solo));
  if (ap) h += '<span>적성 <b>' + uApt(x) + '</b>' + (more && APT_RANK[uApt(x)] > APT_RANK[uApt(solo)] ? '<em>▲</em>' : '') + '</span>';
  return h;
}
function teamLine(x, tail, brief) { return '<div class="tml">' + teamCells(x, brief) + (tail || '') + '</div>' + (brief ? '' : skIcons(uMembers(x))); }
function offRow(o, opt) {
""")
u.rep("""    var tmp = { type: st.type, off: st.ids, troops: st.troops, max: st.troops };
    return '공격 <b>' + Math.round(uAtk(tmp)) + '</b> · 방어 <b>' + Math.round(uDef(tmp)) + '</b>' + (st.step === 2 ? ' · 병량 <b>' + fmt(food()) + '</b>' : ' · 이동 <b>' + uMaxMp(tmp) + '</b>');
  }""", """    var tmp = { type: st.type, off: st.ids, troops: st.troops, max: st.troops };
    return teamLine(tmp, st.step === 2 ? '<span>병량 <b>' + fmt(food()) + '</b></span>' : '<span>이동 <b>' + uMaxMp(tmp) + '</b></span>', st.step === 2);      // v0.41(81)
  }
  /* v0.41(R6) 가까운 거점까지 며칠 걸리고, 닿았을 때 병량이 며칠치 남는가 — 길이 난 이웃 거점 넷까지, 가까운 차례로 */
  var etaMemo = {};
  function etas() {
    if (!st.ids.length) return '';
    var key = st.type + '|' + st.ids.join(','), L = etaMemo[key];
    if (!L) {
      L = etaMemo[key] = ADJ[b.id].map(function (e) { var x = G.bases[e.to], p = transPlan(b, 0, K(x.c, x.r), false, { type: st.type, off: st.ids }); return p ? { b: x, t: p.turns } : null; }).filter(Boolean)
        .sort(function (x, y) { return x.t - y.t; }).slice(0, 4);
    }
    var ft = food() > 0 ? Math.floor(food() / per()) : 0;
    return L.map(function (e) {
      var left = ft - e.t, own = e.b.owner;
      return '<span><i class="own" style="background:' + (own >= 0 ? G.factions[own].color : '#8d877b') + '"></i>' + e.b.n + ' <b>' + days(e.t) + '</b><small' + (left < 0 ? ' class="bad"' : '') + '>' + (left < 0 ? '병량 ' + days(-left) + '치 모자람' : '닿으면 ' + days(left) + '치 남음') + '</small></span>';
    }).join('');
  }""")
u.rep("""      h += '</div><p class="note" id="dpN">' + foodNote() + '</p>';
      var gMax""", """      h += '</div><p class="note" id="dpN">' + foodNote() + '</p><div class="etas" id="dpE">' + etas() + '</div>';
      var gMax""")
u.rep("""        if ($('dpN')) $('dpN').innerHTML = foodNote();
        var ok = document""", """        if ($('dpN')) $('dpN').innerHTML = foodNote();
        if ($('dpE')) $('dpE').innerHTML = etas();
        var ok = document""")
u.rep("'치를 골랐습니다</b>' : ' · 이웃 거점까지 20~50일');", "'치를 골랐습니다</b>' : '');      // v0.41: 이웃 거점까지의 날수는 아래에 거점마다 적는다(etas)")
u.rep("""'<div class="pv" id="dpP">' + pv() + '</div><button class="btn pri" type="button" data-a="next"'""", """'<div class="pv" id="dpP">' + pv() + '</div><button class="btn pri nx1" type="button" data-a="next"'""")
u.rep("""        return h + '</div></div><div class="dlg-f">' + (DQ.units.length ?""", """        return h + '</div></div><div class="dlg-f dp2">' + (DQ.units.length ?""")

# ---- 부대 창 ----
u.rep("""      h += '<div class="rows">';
      for (i = 0; i < ms.length; i++) h += offRow(ms[i], { badge: i === 0 ? '주장' : '부장' });
      h += '</div></div>';
      return h;
    }
  };
}
""", """      h += '<div class="tmb">' + teamLine(x, '<span>이동 <b>' + uMaxMp(x) + '</b></span>') + '</div><div class="rows">';      // v0.41(81): 부대의 값과 특기
      for (i = 0; i < ms.length; i++) h += offRow(ms[i], { badge: i === 0 ? '주장' : '부장' });
      h += '</div></div>';
      return h;
    }
  };
}
""")
u.rep("""<small>내가 직접 움직인다</small></button></div><div class="rows">';""", """<small>내가 직접 움직인다</small></button></div><div class="tmb">' + teamLine(x, '<span>이동 <b>' + uMaxMp(x) + '</b></span>') + '</div><div class="rows">';""")

s.s += """
/* ── v0.41 부대 줄(81 · 82): 값은 칸으로, 특기는 도장처럼 ── */
.tml { display: flex; flex-wrap: wrap; gap: 2px 12px; font-size: 13px; line-height: 1.5; color: var(--dim); }
.tml span { white-space: nowrap; }
.tml b { color: var(--ink); font-size: 14.5px; }
.tml em { font: 700 11px var(--font-body); color: var(--seal); margin-left: 2px; }
.skis { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 5px; }
.ski { position: relative; min-width: 38px; height: 24px; padding: 0 6px; display: inline-flex; align-items: center; justify-content: center; font: 700 13px var(--font-display); font-style: normal; color: var(--seal-ink); background: var(--seal); border-radius: 3px 5px 3px 6px; cursor: pointer; }
.ski::after { content: ''; position: absolute; inset: -7px -3px; }
.ski.p { background: #2b4a6b; }
.ski.h { background: transparent; color: var(--dim); box-shadow: inset 0 0 0 1px var(--line); }
.tmb { padding: 8px 2px 9px; border-top: 1px solid var(--line-2); }
.dlg-f.dp2 .btn.nx1 { flex: 1 1 auto; }
.etas { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 10px; margin: 2px 0 10px; }
.etas:empty { display: none; }
.etas span { font-size: 13px; color: var(--ink); min-width: 0; }
.etas .own { display: inline-block; width: 9px; height: 9px; border-radius: 2px; margin-right: 5px; }
.etas b { font-size: 14px; }
.etas small { display: block; font-size: 11.5px; color: var(--dim); padding-left: 14px; }
.etas small.bad { color: var(--seal); }
"""
for x in (d, c, a, u, s): x.save()
print('s2 ok')
