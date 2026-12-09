# -*- coding: utf-8 -*-
"""v0.36 살림과 벼슬 — 화면(src/ui_panels.js · style.css · core.js 의 기록 한 줄).
   (2) 징병 창의 한도      (8 · 9) 연구 창: 맡을 무장을 고른다 · 조건을 적는다      (16) 시설 창: [흡수합병] → [레벨 올리기]
   (50 · 15) 관직 창(임명 · 해임 · 자동 임명) · 무장 카드의 관직 · 보수      (38) 소환      (39) 옆 성의 포로      등용 창: 열 제목을 눌러 정렬"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

c = F('src/core.js')
c.rep("    else if (e.k === 'merge') merged.push(FAC[e.x].name + ' Lv' + e.n);",
      "    else if (e.k === 'merge') merged.push(FAC[e.x].name + ' Lv' + e.n);\n    else if (e.k === 'upgrade') upped.push(FAC[e.x].name + ' Lv' + e.n);      // v0.36(16)")
c.rep("built = [], merged = [], joined = [],", "built = [], merged = [], upped = [], joined = [],")
c.rep("  if (merged.length) out.push(merged.join('·') + ' 합병');", "  if (merged.length) out.push(merged.join('·') + ' 합병');\n  if (upped.length) out.push(upped.join('·') + ' 증축');")
c.save()

u = F('src/ui_panels.js')
# ---- 무장 표: 고르지 않아도 되는 표(min 0) · 미리 골라 둔 사람(sel0) ----
u.rep("  var sel = [], max = opts.max || 1, min = opts.min || 1, sortK = null, sortDir = -1, autoN = 0;",
      "  var sel = (opts.sel0 || []).slice(), max = opts.max || 1, min = opts.min === 0 ? 0 : (opts.min || 1), sortK = null, sortDir = -1, autoN = 0;      // v0.36: sel0 = 미리 골라 둔 사람 · min 0 = 아무도 고르지 않아도 된다(관직 창)")
# ---- 일에 묶인 무장의 한 줄 ----
u.rep("  if (j) return '<b class=\"job\">' + FAC[j.fac.t].name + ' 건설 중</b> (' + days(j.left) + ')';      // 완공될 때까지 다른 일을 못 한다",
      "  if (j) return '<b class=\"job\">' + (j.tech ? j.tech.n + ' 연구 중' : FAC[j.fac.t].name + (j.up ? ' 증축 중' : ' 건설 중')) + '</b> (' + days(j.left) + ')';      // 끝날 때까지 다른 일을 못 한다 · v0.36: 연구 · 증축")
# ---- 무장 카드: 관직의 덤 · 줄기 · 보수 ----
u.rep("var ib = itemBonus(o, ks[i][0]);", "var ib = itemBonus(o, ks[i][0]) + rankBonus(o, ks[i][0]);")
u.rep("""    ((o.f >= 0 && o.st === 'active' && !isLord(o) && rankNext(o)) ? '<p class="note rkn">다음 관직 <b>' + rankNext(o).name + '</b>까지 공적 ' + fmt(rankNext(o).need) + ' — 관직이 오르면 지휘 한도 +' + RANK_CAP + '</p>' : '') +""",
      """    ((o.f >= 0 && (o.st === 'active' || o.st === 'travel') && !isLord(o)) ? rankNoteHtml(o) : '') +""")
u.rep("""/* 무장 선택 표(열 제목을 누르면 정렬).""",
      """/* v0.36(50 · 15) 무장 카드의 관직 줄: 줄기 · 보수 · 덤 · 다음 관직 */
function rankNoteHtml(o) {
  var nx = rankNext(o), tr = trackOf(o), rb = o.rb || 0;
  return '<p class="note rkn"><b>' + (tr === 'm' ? '무관' : '문관') + '</b> · 보수 달마다 금 ' + payOf(o) + (rb ? ' · 관직의 덤 ' + (tr === 'm' ? '통솔 · 무력' : '지력 · 정치') + ' +' + rb : '') +
    (nx ? '<br>다음 관직 <b>' + nx.name + '</b> — ' + (nx.need ? '공적 ' + fmt(nx.need) + ' 더' : '공적은 찼습니다') + (nx.seat ? ' · <span class="nb">임명받아야 오릅니다</span>' : (tr === 'm' ? ' · 지휘 한도 +' + RANK_CAP : '')) : '') + '</p>';
}
/* 무장 선택 표(열 제목을 누르면 정렬).""")
# ---- 인재 탭: [소환] · 옆 성의 포로 · [관직] ----
u.rep("""        var fr = freeOfficers(b), cp = b.captives.length, nbO = poachTargets(b).length;
        h += '<div class="cmds">' + (city ? cmd('search', '탐색', '행 ' + AP.search) : '') + cmd('recruit', '등용', (fr.length || cp || nbO) ? [fr.length ? '재야 ' + fr.length : '', cp ? '포로 ' + cp : '', nbO ? '이웃 ' + nbO : ''].filter(function (x) { return x; }).join(' · ') : '대상 없음', fr.length + cp > 0 || poachHints(b).length > 0, !(fr.length + cp + nbO)) +""",
      """        var fr = freeOfficers(b), cp = b.captives.length, nbO = poachTargets(b).length, cpN = captivesNear(b).length;      // cpN(v0.36): 옆 성에 가둔 포로
        h += '<div class="cmds">' + (city ? cmd('search', '탐색', '행 ' + AP.search) : '') + cmd('recruit', '등용', (fr.length || cp || cpN || nbO) ? [fr.length ? '재야 ' + fr.length : '', cp + cpN ? '포로 ' + (cp + cpN) : '', nbO ? '이웃 ' + nbO : ''].filter(function (x) { return x; }).join(' · ') : '대상 없음', fr.length + cp + cpN > 0 || poachHints(b).length > 0, !(fr.length + cp + cpN + nbO)) +""")
u.rep("""          cmd('move', '이동', '행 ' + AP.move) + (cp ? cmd('captive', '포로', cp + '명') : '') + '</div>' + govLine + '<div class="sec">무장</div><div class="rows">';""",
      """          cmd('move', '이동', '행 ' + AP.move) + cmd('summon', '소환', '다른 성에서', false, !summonList(b).length) + (cp ? cmd('captive', '포로', cp + '명') : '') + '</div>' + govLine +
          '<div class="sec rks">무장<button class="btn auto" type="button" data-a="ranks">관직</button></div><div class="rows">';      // v0.36: 소환(38) · 관직(50)""")
u.rep("move: function () { flowMove(B()); }, captive:", "move: function () { flowMove(B()); }, summon: function () { flowSummon(B()); }, ranks: function () { flowRanks(); }, captive:")
# ---- 징병 ----
u.rep("""  if (!hasFac(b, 'barracks')) return toast('병영이 필요합니다');
  pickOfficers({ title: '징병 — 담당 무장',""",
      """  if (!hasFac(b, 'barracks')) return toast('병영이 필요합니다');
  var capD = draftCap(b);                                          // v0.36(2): 성의 크기와 병영 단계로 정해지는 한도
  if (b.troops >= capD) return toast('병력이 이 성의 한도(' + fmt(capD) + ')에 찼습니다 — 병영의 레벨을 올리면 한도가 늡니다', 3400);
  pickOfficers({ title: '징병 — 담당 무장',""")
u.rep("""    preview: function (os) { return '예상 <b>+' + fmt(draftAmount(b, os)) + '명</b> · 치안 -' + (anyHas(os, '인덕') ? 5 : 10) + ' · 금 ' + COST.draft; } },""",
      """    preview: function (os) { var dn = draftAmount(b, os), room = capD - b.troops; return '예상 <b>+' + fmt(Math.min(dn, room)) + '명</b>' + (dn > room ? ' <small class="nb">(한도 ' + fmt(capD) + ')</small>' : '') + ' · 치안 -' + (anyHas(os, '인덕') ? 5 : 10) + ' · 금 ' + COST.draft + '<br><small>병력 ' + fmt(b.troops) + ' / 한도 ' + fmt(capD) + '</small>'; } },""")
# ---- 연구 ----
u.rep("""<span class="ds tcc">금 ' + fmt(t.gold) + ' · ' + days(t.turns) + ' · ' + FAC[t.fac].name + (t.need ? ' · ' + techDef(t.need).n + ' 다음' : '') + '</span></span><span class="rt">' + rt + '</span></button>';""",
      """<span class="ds tcc">' + nbDots('금 ' + fmt(t.gold) + ' · ' + days(t.turns) + ' · ' + FAC[t.fac].name + (t.flv ? (t.fac2 ? ' + ' + FAC[t.fac2].name : '') + ' Lv' + t.flv : '') + (t.need ? ' · ' + techDef(t.need).n + ' 다음' : '') + ' · 담당 지력/정치 ' + techWho(t) + '+') + '</span></span><span class="rt">' + rt + '</span></button>';""")
u.rep("""function short(why) { return why.replace(/ \\(\\d+ 필요\\)/, '')""", """function short(why) { return why.replace(/금이 부족합니다 \\([\\d,]+ 필요\\)/, '금 부족').replace(/ 이상이 있는 도시에서 시작합니다( \\(.*\\))?/, ' 필요').replace(/ \\(\\d+ 필요\\)/, '')""")
u.rep("""lop + ' (지금 ' + G.factions[me].ap + ')' + (T.cur ? '<br><b>' + techDef(T.cur.id).n + '</b> 연구 중 — ' + days(T.cur.left) + ' 남았습니다.' : '') + '</p><div class="rows">';""",
      """lop + ' (지금 ' + G.factions[me].ap + ')<br>맡은 무장은 <b>끝날 때까지 그 일에 묶입니다</b>(지력이나 정치가 1단계 ' + TECH_K.who[1] + ' · 2단계 ' + TECH_K.who[2] + ' 이상). 2단계는 그 시설이 <b>Lv2</b> 이상인 도시에서.' + (T.cur ? '<br><b>' + techDef(T.cur.id).n + '</b> 연구 중 — ' + days(T.cur.left) + ' 남았습니다' + (T.cur.by >= 0 && off(T.cur.by) && jobOf(off(T.cur.by)) ? ' · 담당 <b>' + off(T.cur.by).n + '</b>' : '') + '.' : '') + '</p><div class="rows">';""")
u.rep("""      var r = cmdResearch(b, id); if (!r.ok) return toast(r.msg);
      sfx('ui'); sfx('good'); toast(t.n + ' 연구를 시작했습니다 — ' + days(r.turns) + ' 뒤에 마칩니다 (' + UNIT_TYPES[t.type].name + ' → ' + t.unit + ')', 3600);
      refreshDialog(); refreshSheet(); refreshHud(); saveGame();""",
      """      var why0 = techErr(me, id, b); if (why0) return toast(t.n + ' — ' + why0, 3200);
      var fit = idleOfficers(b).filter(function (o) { return techFit(o, t); });      // v0.36(9): 맡을 무장을 고른다
      if (!fit.length) return toast('맡을 무장이 없습니다 — ' + b.n + '에 지력이나 정치가 ' + techWho(t) + ' 이상인 쉬는 무장이 있어야 합니다', 3600);
      if (G.factions[me].ap < AP.develop) return toast('행동력이 부족합니다');
      pickOfficers({ push: true, title: t.n + ' 연구 — 맡을 무장', list: fit, max: 1, hi: Math.max.apply(null, fit.map(function (o) { return o.int; })) >= techWho(t) ? 'int' : 'pol', key: function (o) { return -statSum(o); }, rtHead: '지 · 정', rt: function (o) { return '<b>' + Math.max(o.int, o.pol) + '</b>'; },
        preview: function (os) { return '<b>' + os[0].n + '</b> — ' + days(t.turns) + ' 동안 이 일에 묶입니다<br><small>금 ' + fmt(t.gold) + ' · ' + UNIT_TYPES[t.type].name + ' → ' + t.unit + '</small>'; }, ok: '연구 시작' },
        function (os) {
          var r = cmdResearch(b, id, os[0].id); if (!r.ok) { toast(r.msg); return false; }
          sfx('ui'); sfx('good'); toast(t.n + ' 연구를 시작했습니다 — ' + os[0].n + ' 담당 · ' + days(r.turns) + ' 뒤에 마칩니다 (' + UNIT_TYPES[t.type].name + ' → ' + t.unit + ')', 3600);
          refreshDialog(); refreshSheet(); refreshHud(); saveGame(); return true;
        });""")
# ---- 시설: 레벨 올리기 ----
u.rep("""(fc.done ? facDesc(fc) : '건설 중 — ' + days(Math.max(1, Math.ceil((fc.need - fc.prog) / fc.rate))) + ' 남음') + '</span></span>' + (mergeCandidates(b, i).length ? '<span class="rt hi">합병 가능</span>' : '') + '</button>';""",
      """(fc.done ? (fc.up ? '<b class="job">Lv' + (fc.lv + 1) + '로 증축 중</b> — ' + days(Math.max(1, Math.ceil((fc.up.need - fc.up.prog) / fc.up.rate))) + ' 남음' : facDesc(fc)) : '건설 중 — ' + days(Math.max(1, Math.ceil((fc.need - fc.prog) / fc.rate))) + ' 남음') + '</span></span>' + (!upgradeErr(b, i) ? '<span class="rt hi">올릴 수 있음</span>' : '') + '</button>';      // v0.36(16)""")
u.rep("""      var cands = mergeCandidates(b, pi), now = facNow(b, pi);""", """      var upWhy = upgradeErr(b, pi), now = facNow(b, pi), upLeft = fc.up ? Math.max(1, Math.ceil((fc.up.need - fc.up.prog) / fc.up.rate)) : 0;      // v0.36(16): 흡수합병 → 레벨 올리기""")
u.rep("""' 남음' + (builders(fc).length ? ' · 담당 <b>' + builders(fc).map(function (o) { return o.n; }).join('·') + '</b>' : '') + '</p>') +
        '<div class="cmds">' + (facHasLv(fc.t) ? '<button class="cmd' + (cands.length ? ' pri' : ' off') + '" type="button" data-a="merge"><b>흡수합병</b><small>' + (fc.lv >= 3 ? '최고 레벨' : (cands.length ? '금 ' + COST.merge * fc.lv + ' · 행 ' + AP.merge : '인접한 같은 시설 필요')) + '</small></button>' : '') +      // v0.18: 레벨이 없는 시설에는 합병 단추가 없다
        '<button class="cmd" type="button" data-a="demo"><b>' + (fc.done ? '철거' : '공사 중단') + '</b><small>' + (!fc.done && builders(fc).length ? '담당 무장이 풀려납니다' : '부지를 비웁니다') + '</small></button></div>' +
        (facHasLv(fc.t) ? '<p class="note">흡수합병 = 옆의 같은 시설을 합쳐 레벨 +1 (최대 3)' + (cands.length ? ' — ' + mergeNote(b, pi, cands[0]) : '') + '</p>'""",
      """' 남음' + (builders(fc).length ? ' · 담당 <b>' + builders(fc).map(function (o) { return o.n; }).join('·') + '</b>' : '') + '</p>') +
        (fc.up ? '<p class="note"><b>Lv' + (fc.lv + 1) + '로 증축 중</b> — ' + days(upLeft) + ' 남음' + (builders(fc).length ? ' · 담당 <b>' + builders(fc).map(function (o) { return o.n; }).join('·') + '</b>' : '') + ' · 그동안에도 Lv' + fc.lv + '로 돌아갑니다</p>' : '') +
        '<div class="cmds">' + (facHasLv(fc.t) && fc.done ? '<button class="cmd' + (upWhy ? ' off' : ' pri') + '" type="button" data-a="up"><b>레벨 올리기</b><small>' + (fc.lv >= 3 ? '최고 레벨' : (fc.up ? '증축 중' : '금 ' + UP_COST[fc.lv] + ' · 행 ' + AP.develop)) + '</small></button>' : '') +      // v0.18: 레벨이 없는 시설에는 단추가 없다
        '<button class="cmd" type="button" data-a="demo"><b>' + (fc.done ? '철거' : '공사 중단') + '</b><small>' + ((!fc.done || fc.up) && builders(fc).length ? '담당 무장이 풀려납니다' : '부지를 비웁니다') + '</small></button></div>' +
        (facHasLv(fc.t) ? '<p class="note">레벨 올리기 = <b>금과 시일</b>로 이 시설의 레벨 +1 (최대 3 · Lv2 금 ' + UP_COST[1] + ' · Lv3 금 ' + UP_COST[2] + '). 옆의 시설은 그대로 둡니다' + (fc.done && fc.lv < 3 && !fc.up ? ' — ' + upNote(b, pi) : '') + '</p>'""")
u.rep("""      merge: function () {
        var cands = mergeCandidates(b, pi);
        if (!cands.length) return toast(fc.lv >= 3 ? '이미 최고 레벨입니다' : '옆에 같은 시설이 있어야 합니다');
        pickOfficers({ push: true, title: '흡수합병 — 담당 무장', list: idleOfficers(b), max: 1, hi: 'pol', key: function (o) { return -statSum(o); }, auto: function () { return autoPick('merge', b, null, 1); }, preview: function () { return F.name + ' Lv' + fc.lv + ' → <b>Lv' + (fc.lv + 1) + '</b> · 금 ' + COST.merge * fc.lv + '<br><small>' + mergeNote(b, pi, cands[0]) + '</small>'; } },
          function (os) { var r = cmdMerge(b, pi, cands[0], ids(os)); return done(r, r.ok ? F.name + ' Lv' + r.lv + '로 올랐습니다' : '', 'hammer', os[0], 'merge', F.name); });
      },""",
      """      up: function () {
        var why = upgradeErr(b, pi); if (why) return toast(why);
        pickOfficers({ push: true, title: F.name + ' Lv' + (fc.lv + 1) + '로 올리기 — 담당 무장', list: idleOfficers(b), max: 3, hi: 'pol', key: function (o) { return o.pol; }, auto: function (n) { return autoPick('develop', b, null, n); },
          preview: function (os) { var rate = autoValue('develop', b, os), tn = Math.ceil(UP_BUILD[fc.lv] / Math.max(1, Math.round(rate))); return F.name + ' Lv' + fc.lv + ' → <b>Lv' + (fc.lv + 1) + '</b> · 금 ' + UP_COST[fc.lv] + ' · 약 <b>' + days(tn) + '</b><br><small>' + upNote(b, pi) + ' · 담당은 끝날 때까지 묶입니다</small>'; } },
          function (os) { var r = cmdUpgrade(b, pi, ids(os)); if (r.ok) closeDialog(); return done(r, r.ok ? F.name + ' Lv' + r.lv + '로 올립니다 — 약 ' + days(r.turns) : '', 'hammer', os[0], 'merge', F.name); });
      },""")
u.rep("""function mergeNote(b, pi, pj) {""",
      """/* v0.36(16) 레벨을 올리면 달라지는 수입 한 줄 */
function upNote(b, pi) {
  var fc = b.plots[pi].fac, g0 = goldIncome(b), f0 = foodIncome(b); fc.lv++; var g1 = goldIncome(b), f1 = foodIncome(b); fc.lv--;
  if (fc.t === 'market') return '금 수입 +' + fmt(g1 - g0) + '/월';
  if (fc.t === 'farm') return '병량 수확 +' + fmt(f1 - f0) + '/분기';
  if (fc.t === 'barracks') return '징병량 ' + mulTxt(fc.lv) + ' → ' + mulTxt(fc.lv + 1) + ' · 병력 한도 ' + fmt(Math.round(TROOP_CAP[b.sz] * TROOP_CAP_LV[fc.lv])) + ' → ' + fmt(Math.round(TROOP_CAP[b.sz] * TROOP_CAP_LV[fc.lv + 1]));
  return '생산량 ' + mulTxt(fc.lv) + ' → ' + mulTxt(fc.lv + 1);
}
function mergeNote(b, pi, pj) {""")
# ---- 등용 창: 열 제목으로 정렬 · 옆 성의 포로 ----
u.rep("""  var here = freeOfficers(b).concat(baseCaptives(b).filter(function (o) { return o.capF === b.owner; })), far = poachTargets(b);""",
      """  var here = freeOfficers(b).concat(baseCaptives(b).filter(function (o) { return o.capF === b.owner; })).concat(captivesNear(b)), far = poachTargets(b);      // v0.36(39): 길로 이어진 옆 성의 포로도""")
u.rep("""  var srt = 'p';                                               // v0.20 정렬: p 가능성 · sum 능력 합 · ldr/war/int/pol/cha · a0~a4 적성(창 극 노 기 병기)""",
      """  var srt = 'p', sdir = -1;                                    // v0.20 정렬: p 가능성 · sum 능력 합 · ldr/war/int/pol/cha · a0~a4 적성(창 극 노 기 병기) · v0.36(38): 줄 위의 열 제목을 눌러 내림차순 ↔ 오름차순""")
u.rep("""      h += '<div class="srt" role="group" aria-label="정렬"><i>정렬</i>'; for (i = 0; i < SRT.length; i++) h += '<button type="button" data-a="srt" data-v="' + SRT[i][0] + '"' + (srt === SRT[i][0] ? ' class="on"' : '') + (i === 7 ? ' data-g="1"' : '') + '>' + SRT[i][1] + '</button>'; h += '</div>';""",
      """      function hb(k, lb, cls) { return '<button type="button" data-a="srt" data-v="' + k + '" class="' + (cls || '') + (srt === k ? ' on' : '') + '">' + lb + (srt === k ? (sdir < 0 ? '▾' : '▴') : '') + '</button>'; }
      h += '<div class="srt rth" role="group" aria-label="정렬"><div class="rth1"><span class="rth-n">무장</span>'; for (i = 2; i < 7; i++) h += hb(SRT[i][0], SRT[i][1].charAt(0)); h += hb('p', '가능성', 'rth-x') + '</div>';      // 통 무 지 정 매 · 가능성
      h += '<div class="rth2"><span class="rth-n">적성</span>'; for (i = 7; i < 12; i++) h += hb(SRT[i][0], SRT[i][1]); h += hb('sum', '능력 합', 'rth-x') + '</div></div>';""")
u.rep("""        var HL = here.slice(); if (srt !== 'p') HL.sort(function (x, y) { return sval(y) - sval(x); });""",
      """        var HL = here.slice(); if (srt !== 'p') HL.sort(function (x, y) { return (sval(y) - sval(x)) * -sdir; }); else if (sdir > 0) HL.reverse();""")
u.rep("""h += offRow(t, mixo({ a: 't', dim: !!w, badge: t.st === 'captive' ? '포로' : '재야',""",
      """h += offRow(t, mixo({ a: 't', dim: !!w, badge: t.st === 'captive' ? (t.loc !== b.id ? '포로·' + G.bases[t.loc].n : '포로') : '재야',""")
u.rep("""sort(function (x, y) { return srt === 'p' ? ((x.w ? 1 : 0) - (y.w ? 1 : 0) || y.p - x.p || x.t.loy - y.t.loy) : (sval(y.t) - sval(x.t) || y.p - x.p); });""",
      """sort(function (x, y) { return srt === 'p' ? ((x.w ? 1 : 0) - (y.w ? 1 : 0) || (y.p - x.p) * -sdir || x.t.loy - y.t.loy) : ((sval(y.t) - sval(x.t)) * -sdir || y.p - x.p); });""")
u.rep("""    on: { srt: function (el) { srt = el.getAttribute('data-v'); refreshDialog(); var bd = document.querySelector('#modal .dlg-b'); if (bd) bd.scrollTop = 0; },""",
      """    on: { srt: function (el) { var k = el.getAttribute('data-v'); if (srt === k) sdir = -sdir; else { srt = k; sdir = -1; } refreshDialog(); var bd = document.querySelector('#modal .dlg-b'); if (bd) bd.scrollTop = 0; },""")
u.rep("""      var idle = idleOfficers(b).length, i, t, w, h = dlgHead('등용 — 누구를 부를까요') + '<div class="dlg-b">';""",
      """      var idle = idleOfficers(b).length, i, t, w, h = dlgHead('등용 — 누구를 부를까요') + '<div class="dlg-b rct">';""")
# ---- 소환 · 관직 창 ----
u.rep("""function flowMove(b) {""",
      """/* v0.36(38) 소환: 다른 내 성(직할)에서 쉬고 있는 무장을 이 성으로 부른다 — 능력의 열 제목을 눌러 줄 세운다. 이동과 같은 법(성마다 행동력 AP.move · 걸리는 날도 같다) */
function summonList(b) {
  return G.officers.filter(function (o) { var hb = o.st === 'active' && o.unit === null && o.f === b.owner ? G.bases[o.loc] : null; return !!hb && hb.id !== b.id && hb.owner === b.owner && !baseCorps(hb) && !o.acted && !jobOf(o); });
}
function flowSummon(b) {
  var list = summonList(b);
  if (!list.length) return toast('부를 수 있는 무장이 없습니다 — 다른 직할 성에 쉬는 무장이 있어야 합니다', 2800);
  function srcs(os) { var m = {}; os.forEach(function (o) { m[o.loc] = 1; }); return Object.keys(m).map(function (k) { return G.bases[+k]; }); }
  pickOfficers({ title: '소환 — ' + b.n + '(으)로 부를 무장', list: list, max: 99, all: true, key: function (o) { return o.ldr + o.war + o.int + o.pol; }, ok: '소환', rtHead: '있는 곳',
    rt: function (o) { var hb = G.bases[o.loc]; return hb.n + (isLord(o) ? '<small class="tie">군주</small>' : (govPicked(hb) && baseGov(hb) === o ? '<small class="tie">태수</small>' : '')) + '<br><small>' + days(travelTurns(hb, b)) + '</small>'; },
    preview: function (os) { var S = srcs(os), far = 0; S.forEach(function (x) { far = Math.max(far, travelTurns(x, b)); }); return os.length + '명 · ' + S.length + '개 성에서 · 행동력 ' + S.length * AP.move + ' (지금 ' + G.factions[b.owner].ap + ')<br><small>가장 먼 사람이 ' + days(far) + ' 뒤 도착 — 오는 동안은 일하지 못합니다</small>'; } },
    function (os) {
      var S = srcs(os); if (G.factions[b.owner].ap < S.length * AP.move) { toast('행동력이 부족합니다 (' + S.length * AP.move + ' 필요 — 성마다 ' + AP.move + ')'); return false; }
      var n = 0, far = 0;
      S.forEach(function (x) { var r = cmdMoveOfficers(x, os.filter(function (o) { return o.loc === x.id; }).map(function (o) { return o.id; }), b.id); if (r.ok) { n += os.filter(function (o) { return o.st === 'travel' && o.dest === b.id && o.eta === r.turns; }).length; far = Math.max(far, r.turns); } });
      return done({ ok: n > 0, msg: '부르지 못했습니다' }, os.length + '명을 ' + b.n + '(으)로 불렀습니다 — 가장 먼 사람이 ' + days(far) + ' 뒤 도착', '', os[0], 'move');
    });
}
/* v0.36(50) 관직 창: 무관 · 문관의 높은 자리(RANK_FREE 위)를 임명한다. 줄을 누르면 그 자리에 앉힐 사람을 고른다(지금 앉은 사람은 골라져 있다 — 풀면 해임).
   [자동 임명] = 빈 자리를 공적 순으로 채운다(앉은 사람은 그대로) · [달마다 자동] = 달이 바뀔 때마다 그렇게 한다 */
function flowRanks() {
  var me = G.player, tab = 'm';
  function elig(tr, r) { return rankPool(me).filter(function (o) { return rankMerit(o) >= r; }); }
  var D = {
    render: function () {
      var F0 = G.factions[me], auto = F0.rankAuto !== 0, pool = rankPool(me), payAll = pool.reduce(function (s, o) { return s + payOf(o); }, 0), r;
      var h = dlgHead('관직 — ' + F0.name + '군') + '<div class="dlg-b"><div class="tabs rkt"><button type="button" data-a="tab" data-v="m"' + (tab === 'm' ? ' class="on"' : '') + '>무관</button><button type="button" data-a="tab" data-v="c"' + (tab === 'c' ? ' class="on"' : '') + '>문관</button></div>' +
        '<p class="note">' + (tab === 'm' ? '<b>무관</b> — 통솔 · 무력의 덤, 품계마다 지휘 한도 +' + RANK_CAP : '<b>문관</b> — 지력 · 정치의 덤(지휘 한도는 ' + rankTitle('c', RANK_FREE) + '의 몫까지)') + '. ' + rankTitle(tab, RANK_FREE) + '까지는 공적대로 저절로 오르고, 그 위는 <b>자리 수가 정해져 있어 임명합니다</b>. 달마다 보수 합계 <b>금 ' + fmt(payAll) + '</b>.</p><div class="rows rkl">';
      for (r = RANKS.length - 1; r > RANK_FREE; r--) {
        var hs = rankHolders(me, tab, r), can = elig(tab, r).filter(function (o) { return !(o.rk === r && o.tr === tab); }).length;
        h += '<button class="row rkr" type="button" data-a="rk" data-v="' + r + '"><span class="mid"><span class="nm">' + rankTitle(tab, r) + ' <small>' + hs.length + ' / ' + RANK_SEATS[r] + '자리</small></span><span class="ds">공적 ' + fmt(r * RANK_STEP) + ' · 덤 +' + RANK_BONUS[r] + (tab === 'm' ? ' · 지휘 +' + fmt(r * RANK_CAP) : '') + ' · 보수 ' + (PAY_K.base + PAY_K.per * r) + '</span>' +
          '<span class="ds rkh">' + (hs.length ? hs.map(function (o) { return '<b>' + o.n + '</b>'; }).join(' · ') : '<i>비어 있음</i>') + '</span></span><span class="rt">' + (hs.length < RANK_SEATS[r] && can ? '<b class="hi">임명</b><br><small>후보 ' + can + '</small>' : (hs.length ? '바꾸기' : '<small>후보 없음</small>')) + '</span></button>';
      }
      return h + '</div></div><div class="dlg-f"><div class="pv">' + (auto ? '달마다 빈 자리를 공적 순으로 채웁니다' : '빈 자리는 직접 임명할 때까지 비어 있습니다') + '</div><button class="btn" type="button" data-a="tog">달마다 자동 ' + (auto ? '켬' : '끔') + '</button><button class="btn pri" type="button" data-a="auto">자동 임명</button></div>';
    },
    on: {
      tab: function (el) { tab = el.getAttribute('data-v'); refreshDialog(); },
      tog: function () { var F0 = G.factions[me]; F0.rankAuto = F0.rankAuto === 0 ? 1 : 0; sfx('ui'); refreshDialog(); saveGame(); },
      auto: function () { var n = rankAuto(me); sfx(n ? 'good' : 'ui'); toast(n ? n + '명을 빈 자리에 앉혔습니다(공적 순)' : '더 앉힐 사람이 없습니다 — 빈 자리에 맞는 공적의 무장이 없습니다', 2600); refreshDialog(); refreshSheet(); saveGame(); },
      rk: function (el) {
        var r = +el.getAttribute('data-v'), hs = rankHolders(me, tab, r), list = elig(tab, r);
        if (!list.length) return toast(rankTitle(tab, r) + ' — 공적 ' + fmt(r * RANK_STEP) + ' 이상인 무장이 없습니다', 2600);
        pickOfficers({ push: true, title: rankTitle(tab, r) + ' 임명 — ' + RANK_SEATS[r] + '자리', list: list, min: 0, max: RANK_SEATS[r], sel0: hs.map(function (o) { return o.id; }), hi: tab === 'm' ? 'ldr' : 'pol', key: function (o) { return o.merit || 0; }, ok: '임명', rtHead: '지금 관직',
          rt: function (o) { return rankName(o) + '<br><small>공적 ' + fmt(o.merit || 0) + '</small>'; },
          preview: function (os) { return (os.length ? os.map(function (o) { return o.n; }).join(' · ') : '아무도 앉히지 않습니다') + '<br><small>' + rankTitle(tab, r) + ' — 덤 +' + RANK_BONUS[r] + (tab === 'm' ? ' · 지휘 +' + fmt(r * RANK_CAP) : '') + ' · 보수 ' + (PAY_K.base + PAY_K.per * r) + '</small>'; } },
          function (os) {
            var keep = os.map(function (o) { return o.id; }), out = [], inn = [];
            hs.forEach(function (o) { if (keep.indexOf(o.id) < 0) { cmdAppoint(o.id, 0); out.push(o.n); } });
            os.forEach(function (o) { if (!(o.rk === r && o.tr === tab)) { var q = cmdAppoint(o.id, r, tab); if (q.ok) inn.push(o.n); else toast(q.msg); } });
            if (inn.length) sfx('good'); else sfx('ui');
            toast((inn.length ? inn.join(' · ') + ' — ' + rankTitle(tab, r) + ' 임명' : '') + (inn.length && out.length ? ' · ' : '') + (out.length ? out.join(' · ') + ' 해임' : '') || '바뀐 것이 없습니다', 2800);
            showDialog(D); refreshSheet(); saveGame(); return true;      // 무장 표는 닫히면서 창을 모두 닫는다 — 관직 창을 다시 연다(여럿을 이어서 임명하도록)
          });
      }
    }
  };
  showDialog(D);
}
function flowMove(b) {""")
# ---- 빈 부지의 풀이 · 도움말: 합병 → 올리기 ----
u.rep("""  if (facHasLv(t) && lv < 3 && adjFacCount(b, pi, t)) return ['옆 ' + FAC[t].name + '과 합병 가능', 'ok'];      // 같은 시설이 옆에 있으면 합쳐서 레벨을 올릴 수 있다
""", "")
u.rep("같은 시설이 붙어 있으면 흡수합병으로 레벨을 올립니다(최대 3).", "지은 시설은 <b>[레벨 올리기]</b>로 금과 시일을 들여 올립니다(최대 3 — 옆의 시설을 삼키지 않습니다).")
u.rep("""(레벨이 효과에 쓰이지 않아 적지 않고, 합칠 수도 없습니다). 합병하면 두 곳이 한 곳이 되므로 당장의 수입은 조금 줄고 <b>부지가 하나 빕니다</b>(합병 창에 얼마가 달라지는지 적혀 있습니다).</p>' +""",
      """(레벨이 효과에 쓰이지 않아 적지 않고, 올릴 수도 없습니다). <b>레벨 올리기</b>는 Lv2 금 ' + UP_COST[1] + ' · Lv3 금 ' + UP_COST[2] + ' — 담당 무장이 끝날 때까지 묶이고, 그동안에도 지금 레벨로 돌아갑니다(시설 창에 얼마가 늘어나는지 적혀 있습니다). 0.35 까지의 흡수합병은 없앴습니다.</p>' +
  '<p><b>병력 한도(v0.36)</b> — 성마다 징병으로 모을 수 있는 병력에 위가 있습니다: 성의 크기(소 ' + fmt(TROOP_CAP.S) + ' · 중 ' + fmt(TROOP_CAP.M) + ' · 대 ' + fmt(TROOP_CAP.L) + ') × 병영 단계(Lv1 ×' + TROOP_CAP_LV[1] + ' · Lv2 ×' + TROOP_CAP_LV[2] + ' · Lv3 ×' + TROOP_CAP_LV[3] + '). 한도에 차면 징병하지 못합니다(부대가 들어와 넘는 것은 됩니다).</p>' +""")
u.rep("""세력마다 한 번에 하나씩 연구하고(금 · 행동력 ' + AP.develop + ' · 그 시설이 있는 도시에서 시작), 마치면""",
      """세력마다 한 번에 하나씩 연구하고(금 · 행동력 ' + AP.develop + ' · 그 시설이 있는 도시에서 시작), <b>다섯 병종 모두 두 단계</b>입니다(v0.36). 1단계는 금 6,000, 2단계는 금 12,000에 그 시설이 <b>Lv2</b> 이상이어야 하고(대벽력거는 공방과 대장간 Lv2), <b>지력이나 정치가 ' + TECH_K.who[1] + '(2단계 ' + TECH_K.who[2] + ') 이상인 무장</b>이 맡아 끝날 때까지 그 일에 묶입니다. 마치면""")
u.rep("""t.desc + ' · 금 ' + t.gold + ' · ' + (t.turns * 10) + '일 · ' + FAC[t.fac].name + (t.need ?""", """t.desc + ' · 금 ' + fmt(t.gold) + ' · ' + (t.turns * 10) + '일 · ' + FAC[t.fac].name + (t.flv ? (t.fac2 ? ' + ' + FAC[t.fac2].name : '') + ' Lv' + t.flv : '') + (t.need ?""")
# ---- 도움말 ----
u.rep("""  '<p><b>관직</b> — 공적이 ' + RANK_STEP + ' 쌓일 때마다 한 품계 오르고(' + RANKS.slice(1).join(' → ') + '), 품계마다 지휘 한도가 ' + RANK_CAP + '씩 늡니다. 군주의""",
      """  '<p><b>관직(v0.36)</b> — <b>무관</b>(' + RANKS.slice(1).join(' → ') + ')과 <b>문관</b>(' + RANKS_CIV.slice(1).join(' → ') + ') 두 줄기입니다. ' + RANKS[RANK_FREE] + ' · ' + RANKS_CIV[RANK_FREE] + '까지는 공적 ' + RANK_STEP + '마다 저절로 오르고, 그 위는 <b>자리 수가 정해져 있어</b>([인재] 탭의 [관직]) 공적이 찬 사람을 임명합니다 — 자리 수는 위로 갈수록 적습니다(' + RANKS[4] + ' ' + RANK_SEATS[4] + ' … ' + RANKS[12] + ' ' + RANK_SEATS[12] + '). 관직의 덤: 무관은 통솔 · 무력, 문관은 지력 · 정치가 +' + RANK_BONUS[4] + ' ~ +' + RANK_BONUS[12] + ', 그리고 무관은 품계마다 지휘 한도 +' + RANK_CAP + '. [자동 임명]은 빈 자리를 공적 순으로 채우고(앉은 사람은 그대로), [달마다 자동]을 켜 두면 달이 바뀔 때마다 그렇게 합니다. 세력을 떠나면 자리는 사라집니다.</p>' +
  '<p><b>보수(v0.36)</b> — 달마다 무장 한 사람에 금 ' + PAY_K.base + ' + ' + PAY_K.per + ' × 품계가 그 무장이 있는 도시에서 나갑니다(군주는 받지 않습니다 · 관문에 있거나 출진 · 이동 중이면 가장 가까운 내 도시). 금이 모자라면 품계가 높은 사람부터 받고, <b>못 받은 사람은 충성 −' + PAY_K.loy + '</b>.</p>' +
  '<p><b>포로(v0.36)</b> — 가둔 성에서 달마다 한 사람에 금 ' + CAPTIVE_K.keep + '. 오래 가둘수록 아주 드물게 달아납니다(달마다 가둔 달수 × ' + CAPTIVE_K.per + '% · 많아야 ' + CAPTIVE_K.hi + '%) — <b>그 성의 금이 떨어지면 달마다 ' + CAPTIVE_K.broke + '%</b>. 달아난 포로는 제 세력으로 돌아갑니다. 포로는 가둔 성뿐 아니라 <b>길로 이어진 옆 성에서도</b> 등용할 수 있습니다.</p>' +
  '<p>군주의""")
u.save()

s = F('src/style.css')
s.rep("/* v0.35(43) 군자금 */",
      """/* v0.36 등용 창: 줄 위의 열 제목(누르면 정렬) — 줄의 능력 다섯 칸 · 적성 다섯 칸과 줄을 맞춘다 */
.dlg-b.rct .st5, .dlg-b.rct .ap5 { display: grid; grid-template-columns: repeat(5, 38px); gap: 0; }
.dlg-b.rct .ap5 > span, .dlg-b.rct .st5 > span { white-space: nowrap; }
.srt.rth { display: block; overflow: visible; padding: 0 0 4px; margin: 0 0 4px; border-bottom: 1px solid var(--ink); }
.rth1, .rth2 { display: flex; align-items: center; height: 30px; padding-left: 70px; }
.rth2 { height: 26px; }
.rth .rth-n { position: absolute; left: 4px; font: 700 12px var(--font-body); color: var(--dim); }
.rth1, .rth2 { position: relative; }
.srt.rth button { flex: none; width: 38px; height: 26px; padding: 0; border: 0; background: none; border-radius: 0; font: 700 12.5px var(--font-body); color: var(--dim); text-align: left; }
.srt.rth button.on { background: none; color: var(--seal); }
.srt.rth button.rth-x { width: auto; margin-left: auto; padding: 0 2px 0 6px; text-align: right; }
/* v0.36 관직 창 */
.sec.rks { display: flex; align-items: center; justify-content: space-between; }
.sec.rks .btn.auto { height: 28px; padding: 0 10px; font-size: 12.5px; }
.tabs.rkt { margin: 0 0 8px; }
.row.tcr .ds.tcc { white-space: normal; line-height: 1.35; }
.bar.ib { grid-template-columns: 34px 1fr 46px; } .bar.ib b { white-space: nowrap; }      /* 보물 · 관직의 덤(+N)이 숫자 아래로 접히던 것 */
.row.rkr { min-height: 58px; } .row.rkr .rkh { color: var(--ink-2); white-space: normal; } .row.rkr .rkh i { font-style: normal; color: var(--dim); }
/* v0.35(43) 군자금 */""")
s.save()
print('s2 ok')
