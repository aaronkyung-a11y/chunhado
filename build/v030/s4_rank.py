# -*- coding: utf-8 -*-
"""v0.30 관직 · 작위 · 태수 · 군단장(17).
   (11-26 23:10 — 내가 낸 안 b '관직과 작위'에 대한 답) "abc 먼저하고 …"
   (11-28 08:44) "태수가 되는 기준은 뭐지? 방금 전에 등용된 인물이 태수가 되기도 하는데? 태수의 역할은?" · "군단장은 어떤 능력이 제일 중요한가?"
   0.29 까지: 지휘 한도 = 4000 + 통솔 + 군주 3000 + 공적 400 마다 500(6000 까지). 태수는 표시뿐(그 성에서 통솔 + 정치가 가장 높은 사람 — 하는 일 없음). 군단장은 매력 ÷ 5 만큼 군단의 행동력.
   이제: 공적 400 마다 관직이 한 품계 오른다(지휘 한도의 셈은 그대로 — 이름이 붙는다). 군주는 도시 수에 따른 작위(표시).
        태수를 직접 임명할 수 있고, 태수의 정치 → 수입, 통솔 → 성의 방어, 매력 → 징병 때의 치안에 조금 반영된다. 군단장의 지력 → 군단의 행동력, 통솔 → 군단 부대의 기력."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""/* v0.30 난이도:""", """/* v0.30 관직: 공적 RANK_STEP 마다 한 품계, 품계마다 지휘 한도 +RANK_CAP(0.29 까지의 '공적 400마다 +500, 6000까지'와 같은 값). 군주는 관직이 아니라 작위(TITLES — [도시 수 이상, 이름], 표시뿐) */
var RANKS = ['무관', '사마', '도위', '교위', '중랑장', '비장군', '편장군', '아문장군', '정로장군', '진군장군', '전장군', '거기장군', '대장군'];
var RANK_STEP = 400, RANK_CAP = 500;
var TITLES = [[20, '황제'], [12, '왕'], [7, '공'], [4, '주목'], [2, '자사'], [0, '태수']];
/* v0.30 태수: 능력이 70 을 넘는 만큼 × k(lo ~ hi) — 정치 → 금 · 병량 수입, 통솔 → 성의 방어. 매력이 chaOrder 이상이면 징병으로 깎이는 치안이 orderCut 만큼 덜하다 */
var GOV_K = { k: 0.004, lo: 0, hi: 0.12, chaOrder: 80, orderCut: 3 };      // lo 0: 깎이지는 않는다(능력이 70 아래인 태수는 덤이 없을 뿐)
/* v0.30 군단장: 지력이 intFrom 을 넘는 만큼 ÷ intDiv 를 군단의 행동력에(매력 ÷ 5 에 더해) · 통솔이 ldrFrom 을 넘는 만큼 ÷ ldrDiv(morMax 까지)를 군단이 내는 부대의 기력에 */
var CORPS_LEAD = { intFrom: 60, intDiv: 5, ldrFrom: 70, ldrDiv: 5, morMax: 6 };
/* v0.30 난이도:""")
d.save()

c = F('src/core.js')
c.rep("""function cmdCap(o) {
  var v = 4000 + (o.ldr >= 90 ? 2000 : o.ldr >= 80 ? 1000 : o.ldr >= 70 ? 500 : 0);
  if (isLord(o)) v += 3000;
  v += Math.min(6000, Math.floor(o.merit / 400) * 500);
  return v;
}""", """/* v0.30 관직(공적으로 오른다) · 작위(군주 — 도시 수) */
function rankOf(o) { return Math.min(RANKS.length - 1, Math.max(0, Math.floor((o.merit || 0) / RANK_STEP))); }
function rankName(o) { return RANKS[rankOf(o)]; }
function rankNext(o) { var r = rankOf(o); return r >= RANKS.length - 1 ? null : { name: RANKS[r + 1], need: (r + 1) * RANK_STEP - (o.merit || 0) }; }
function titleOf(f) { var n = facCities(f).length; for (var i = 0; i < TITLES.length; i++) if (n >= TITLES[i][0]) return TITLES[i][1]; return TITLES[TITLES.length - 1][1]; }
function cmdCap(o) {
  var v = 4000 + (o.ldr >= 90 ? 2000 : o.ldr >= 80 ? 1000 : o.ldr >= 70 ? 500 : 0);
  if (isLord(o)) v += 3000;
  v += rankOf(o) * RANK_CAP;                                         // v0.30: 관직의 품계 × 500(0.29 까지 min(6000, floor(공적 ÷ 400) × 500) — 같은 값)
  return v;
}
/* v0.30 태수: 군주가 그 성에 있으면 군주가 다스린다. 임명한 사람(b.gov)이 그 성에 있으면 그 사람, 아니면 그 성에서 통솔 + 정치가 가장 높은 사람(0.29 까지의 표시와 같다). 아무도 없으면 null */
function govAuto(b) { var g = null; baseOfficers(b).forEach(function (o) { if (!g || (isLord(o) ? 1000 : 0) + o.ldr + o.pol > (isLord(g) ? 1000 : 0) + g.ldr + g.pol) g = o; }); return g; }
function baseGov(b) {
  var a = govAuto(b); if (!a || isLord(a)) return a;
  if (b.gov !== undefined && b.gov !== null && b.gov >= 0) { var o = off(b.gov); if (o && o.f === b.owner && o.st === 'active' && o.unit === null && o.loc === b.id) return o; }
  return a;
}
function govPicked(b) { var g = baseGov(b); return !!g && !isLord(g) && b.gov === g.id; }      // 임명한 태수가 지금 다스리고 있는가(아니면 자동)
function govK(b, stat) { var g = b.owner >= 0 ? baseGov(b) : null; return g ? 1 + clamp((g[stat] - 70) * GOV_K.k, GOV_K.lo, GOV_K.hi) : 1; }
function cmdGov(b, id) {
  if (b.owner !== G.player) return ERR('내 거점이 아닙니다');
  if (id < 0) { delete b.gov; return { ok: true, auto: true }; }
  var o = off(id);
  if (!o || o.f !== b.owner || o.st !== 'active' || o.unit !== null || o.loc !== b.id) return ERR('그 성에 있는 무장을 고르세요');
  if (baseOfficers(b).some(isLord)) return ERR('군주가 머무는 성은 군주가 다스립니다');
  b.gov = id; return { ok: true };
}""")
# 수입: 태수의 정치
c.rep("""  if (baseHasSkill(b, '부호')) v *= 1.2;
  if (diffAI(b.owner)) v *= diffOf().inc;                           // v0.30 난이도""", """  if (baseHasSkill(b, '부호')) v *= 1.2;
  v *= govK(b, 'pol');                                               // v0.30 태수의 정치
  if (diffAI(b.owner)) v *= diffOf().inc;                           // v0.30 난이도""")
c.rep("""  if (baseHasSkill(b, '미도')) v *= 1.2;
  if (diffAI(b.owner)) v *= diffOf().inc;                           // v0.30 난이도""", """  if (baseHasSkill(b, '미도')) v *= 1.2;
  v *= govK(b, 'pol');                                               // v0.30 태수의 정치
  if (diffAI(b.owner)) v *= diffOf().inc;                           // v0.30 난이도""")
# 성의 방어: 태수의 통솔
c.rep("""  return l * (b.kind === 'gate' ? 1.6 : 1.3) * (0.7 + 0.3 * b.dur / b.maxDur);""", """  return l * (b.kind === 'gate' ? 1.6 : 1.3) * (0.7 + 0.3 * b.dur / b.maxDur) * govK(b, 'ldr');      // v0.30 태수의 통솔""")
# 징병 때의 치안: 태수의 매력
c.rep("""  b.order = Math.max(0, b.order - (anyHas(os, '인덕') ? 5 : 10));""", """  var gv0 = baseGov(b);
  b.order = Math.max(0, b.order - Math.max(0, (anyHas(os, '인덕') ? 5 : 10) - (gv0 && gv0.cha >= GOV_K.chaOrder ? GOV_K.orderCut : 0)));      // v0.30 태수의 매력""")
# 군단장의 지력 → 행동력
c.rep("""function corpsRegen(cp) { var L = corpsLead(cp); return Math.min(CORPS_AP.max, CORPS_AP.base + CORPS_AP.city * corpsCities(cp).length + (L ? Math.floor(L.cha / 5) : 0)); }""",
      """function corpsLeadAp(L) { return L ? Math.floor(L.cha / 5) + Math.floor(Math.max(0, L.int - CORPS_LEAD.intFrom) / CORPS_LEAD.intDiv) : 0; }      // v0.30: 매력 ÷ 5 + (지력 − 60) ÷ 5
function corpsLeadMor(L) { return L ? clamp(Math.floor((L.ldr - CORPS_LEAD.ldrFrom) / CORPS_LEAD.ldrDiv), 0, CORPS_LEAD.morMax) : 0; }            // v0.30: 군단이 내는 부대의 기력 +(통솔 − 70) ÷ 5, 6 까지
function corpsRegen(cp) { var L = corpsLead(cp); return Math.min(CORPS_AP.max, CORPS_AP.base + CORPS_AP.city * corpsCities(cp).length + corpsLeadAp(L)); }""")
c.save()

a = F('src/ai.js')
a.rep("""  res.unit.ai = ai;
  if (AISCOPE) res.unit.corps = AISCOPE.id;
  return res.unit;""", """  res.unit.ai = ai;
  if (AISCOPE) { res.unit.corps = AISCOPE.id; if (type !== 'trans') res.unit.morale = Math.min(100, res.unit.morale + corpsLeadMor(corpsLead(AISCOPE))); }      // v0.30: 군단장의 통솔
  return res.unit;""")
a.save()

# ---- 화면 ----
p = F('src/ui_panels.js')
# 무장 카드: 관직(군주는 작위) · 다음 관직까지
p.rep("""'</b></div><div><span>지휘</span><b>' + fmt(cmdCap(o)) + '</b></div><div><span>공적</span><b>' + fmt(o.merit) + '</b></div>' : '') + '</div>' +""",
      """'</b></div><div><span>지휘</span><b>' + fmt(cmdCap(o)) + '</b></div><div><span>공적</span><b>' + fmt(o.merit) + '</b></div><div><span>' + (isLord(o) ? '작위' : '관직') + '</span><b>' + (isLord(o) ? titleOf(o.f) : rankName(o)) + '</b></div>' : '') + '</div>' +
    ((o.f >= 0 && o.st === 'active' && !isLord(o) && rankNext(o)) ? '<p class="note rkn">다음 관직 <b>' + rankNext(o).name + '</b>까지 공적 ' + fmt(rankNext(o).need) + ' — 관직이 오르면 지휘 한도 +' + RANK_CAP + '</p>' : '') +""")
# 거점 창: 태수(임명한 사람 · 자동) — 내 직할 도시에서는 임명 단추
p.rep("""    order: function () { showOrderInfo(B()); },""", """    order: function () { showOrderInfo(B()); },
    gov: function () {                                              // v0.30 태수 임명
      var b = B(); if (b.owner !== G.player) return;
      if (baseOfficers(b).some(isLord)) return toast('군주가 머무는 성은 군주가 다스립니다', 2200);
      var pct = function (x) { var v = Math.round(clamp((x - 70) * GOV_K.k, GOV_K.lo, GOV_K.hi) * 100); return (v > 0 ? '+' : (v < 0 ? '−' : '')) + Math.abs(v) + '%'; };
      pickOfficers({ push: true, title: b.n + ' — 태수 임명', list: baseOfficers(b), max: 1, hi: 'pol', ok: '임명', key: function (o) { return o.pol + o.ldr; }, rtHead: '수입 · 방어',
        rt: function (o) { return pct(o.pol) + ' · ' + pct(o.ldr); },
        preview: function (os) { return '<b>' + os[0].n + '</b> — 수입 ' + pct(os[0].pol) + ' · 성의 방어 ' + pct(os[0].ldr) + (os[0].cha >= GOV_K.chaOrder ? ' · 징병 때 치안 −' + (10 - GOV_K.orderCut) : ''); },
        alt: { label: '자동으로', can: function () { return true; }, why: function () { return ''; }, go: function () { cmdGov(b, -1); toast(b.n + ' — 태수를 자동으로 둡니다(통솔 + 정치가 가장 높은 무장)', 2400); refreshSheet(); } } },
        function (os) { var r = cmdGov(b, os[0].id); if (!r.ok) { toast(r.msg); return false; } sfx('ui'); toast(b.n + ' 태수 — ' + os[0].n, 2000); refreshSheet(); saveGame(); });
    },""")
p.rep("""      var gov = null; baseOfficers(b).forEach(function (o) { if (!gov || (isLord(o) ? 1000 : 0) + o.ldr + o.pol > (isLord(gov) ? 1000 : 0) + gov.ldr + gov.pol) gov = o; });""",
      """      var gov = b.owner >= 0 ? baseGov(b) : null;                  // v0.30: 임명한 태수(없으면 통솔 + 정치가 가장 높은 무장)""")
p.rep("""      var cpB = mine ? baseCorps(b) : null;
      if (cpB) {                                                 // 군단에 맡긴 거점: 명령은 군단장이 내린다""",
      """      var govLine = '';                                          // v0.30 태수가 하는 일 — 직할 거점에서는 [인재] 탭에 적는다(창 맨 위에 두면 명령 단추가 밀려 내려간다 — tests/d44), 군단에 맡긴 거점 · 남의 거점은 창 위쪽에
      if (gov && b.owner >= 0) {
        var gp = function (st) { var v = Math.round((govK(b, st) - 1) * 100); return (v > 0 ? '+' : (v < 0 ? '−' : '±')) + Math.abs(v) + '%'; };
        govLine = '<p class="note govn">' + (isLord(gov) ? '군주' : '태수') + ' <b>' + gov.n + '</b>' + (isLord(gov) ? '' : (govPicked(b) ? ' <small>임명</small>' : ' <small>자동</small>')) + ' — ' + (city ? '수입 <b>' + gp('pol') + '</b> · ' : '') + '성의 방어 <b>' + gp('ldr') + '</b>' +
          (city && gov.cha >= GOV_K.chaOrder ? ' · 징병 때 치안 −' + (10 - GOV_K.orderCut) : '') + (mine && !baseCorps(b) && !isLord(gov) && baseOfficers(b).length > 1 ? '<button class="btn auto" type="button" data-a="gov">임명</button>' : '') + '</p>';
      }
      var cpB = mine ? baseCorps(b) : null;
      if (cpB || !mine) h += govLine;
      if (cpB) {                                                 // 군단에 맡긴 거점: 명령은 군단장이 내린다""")
p.rep("""(cp ? cmd('captive', '포로', cp + '명') : '') + '</div><div class="sec">무장</div><div class="rows">';""",
      """(cp ? cmd('captive', '포로', cp + '명') : '') + '</div>' + govLine + '<div class="sec">무장</div><div class="rows">';""")
p.rep("""(턴마다 ' + CORPS_AP.base + ' + 도시 × ' + CORPS_AP.city + ' + 군단장 매력 ÷ 5) — 맡긴 도시는 내 행동력에서 빠집니다.</p>' +""",
      """(턴마다 ' + CORPS_AP.base + ' + 도시 × ' + CORPS_AP.city + ' + 군단장의 매력 ÷ 5 + 지력이 ' + CORPS_LEAD.intFrom + '을 넘는 만큼 ÷ ' + CORPS_LEAD.intDiv + ') — 맡긴 도시는 내 행동력에서 빠집니다. 군단장의 통솔이 높으면 군단이 내는 부대의 기력이 오릅니다(' + CORPS_LEAD.ldrFrom + '을 넘는 만큼 ÷ ' + CORPS_LEAD.ldrDiv + ', +' + CORPS_LEAD.morMax + '까지).</p>' +
  '<p><b>태수</b> — 성마다 그 성에 있는 무장 한 사람이 다스립니다(군주가 있으면 군주). 직접 임명하지 않으면 통솔 + 정치가 가장 높은 무장이 맡습니다. 태수의 <b>정치</b>는 금 · 병량 수입에, <b>통솔</b>은 성의 방어에 반영됩니다(70을 넘는 1마다 +' + (GOV_K.k * 100).toFixed(1) + '%, +' + Math.round(GOV_K.hi * 100) + '%까지 — 70 아래라고 깎이지는 않습니다). <b>매력</b>이 ' + GOV_K.chaOrder + ' 이상이면 징병으로 깎이는 치안이 덜합니다.</p>' +
  '<p><b>관직</b> — 공적이 ' + RANK_STEP + ' 쌓일 때마다 한 품계 오르고(' + RANKS.slice(1).join(' → ') + '), 품계마다 지휘 한도가 ' + RANK_CAP + '씩 늡니다. 군주의 <b>작위</b>는 도시 수를 따릅니다(' + TITLES.slice().reverse().map(function (t) { return t[1] + (t[0] ? ' ' + t[0] + '~' : ''); }).join(' · ') + ').</p>' +""")
p.save()
st = F('src/style.css')
st.s += """/* v0.30 태수 · 관직 */
.note.govn { display: flex; align-items: center; flex-wrap: wrap; gap: 3px 6px; margin: 2px 0 8px; color: var(--ink-2); }
.note.govn small { color: var(--dim); font-size: 11px; }
.note.govn .btn { margin-left: auto; height: 30px; padding: 0 12px; }
.note.rkn { margin: 2px 0 6px; }
"""
st.save()
print('s4_rank ok')
