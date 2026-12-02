# -*- coding: utf-8 -*-
"""v0.31 화면 ① — 보물과 명마(16) · 결혼과 의형제(34).
   무장 카드: 능력 옆의 덤(+3) · 가진 보물 · 맺은 인연. 내 무장의 카드에는 [보물 하사] [회수] [인연 맺기].
   거점 창 [인재] 탭의 [보물]: 보물고 · 우리 무장이 가진 것 · 천하의 보물이 어디 있는가.
   탐색으로 보물을 찾았을 때 · 공격 결과에 '곁에서 거듦'."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
# ---- 무장 카드
u.rep("""  for (i = 0; i < 5; i++) bars += '<div class="bar"><span>' + ks[i][1] + '</span><i><u style="width:' + o[ks[i][0]] + '%"></u></i><b>' + o[ks[i][0]] + '</b></div>';""",
      """  for (i = 0; i < 5; i++) { var ib = itemBonus(o, ks[i][0]); bars += '<div class="bar' + (ib ? ' ib' : '') + '"><span>' + ks[i][1] + '</span><i><u style="width:' + Math.min(100, o[ks[i][0]]) + '%"></u></i><b>' + o[ks[i][0]] + (ib ? '<sup>+' + ib + '</sup>' : '') + '</b></div>'; }      // v0.31: 보물의 덤(값에 이미 들어 있다)""")
u.rep("""    famNote(o) + heirNote(o) +""", """    itemNote(o) + tieNote(o) + famNote(o) + heirNote(o) +""")
u.rep("""+ '<div class="dlg-b">' + officerBody(o) + '</div>' +""", """+ '<div class="dlg-b">' + officerBody(o) + offActs(o) + '</div>' +""")
u.rep("""      heirs: function () { showHeir(); }
    }""",
      """      heirs: function () { showHeir(); },
      igive: function () { flowItemGive(o); }, itake: function () { flowItemTake(o); }, tie: function () { flowTie(o); }      // v0.31
    }""")
u.rep("""/* v0.23 후계 정하기: 뒤를 이을 차례대로 늘어놓고""",
      """/* ---------- v0.31 보물과 명마 · 결혼과 의형제: 무장 카드에 적는 것과 내 무장에게 하는 일 ---------- */
function itemTag(it) { return it.n + ' <em class="itk k' + it.k + '">' + ITEM_KIND[it.k] + '</em>'; }
function itemNote(o) {
  var L = itemsOf(o); if (!L.length) return '';
  return '<p class="note itn"><b>보물</b> ' + L.map(function (it) { return '<span class="itc">' + it.n + ' <small>' + itemFx(it) + '</small></span>'; }).join('') + '</p>';
}
function tieNote(o) {
  var L = tiesOfOff(o); if (!L.length) return '';
  return '<p class="note tin">' + L.map(function (t) { return '<b>' + (t.k === 'wed' ? '배우자' : '의형제') + '</b> ' + (t.o ? t.o.n : '?') + (t.o && t.o.st === 'dead' ? '(고인)' : '') + ' <small>' + t.y + '년</small>'; }).join(' · ') + '</p>';
}
function tieWhyNone(o) {                                           // 지금 맺을 사람이 없는 까닭(단추에 짧게)
  if (o.st !== 'active' || o.unit !== null) return '성에 머물 때 맺습니다';
  var os = baseOfficers(G.bases[o.loc]).filter(function (p) { return p !== o && p.f === o.f; });
  if (!os.length) return '같은 성에 다른 무장이 없습니다';
  if (swornHas(o) && spouseOf(o)) return '의형제도 배우자도 이미 있습니다';
  if (!isLord(o) && o.merit < TIE_K.merit && !os.some(function (p) { return isWoman(p) !== isWoman(o); })) return '의형제는 공적 ' + fmt(TIE_K.merit) + ' 이상';
  return '같은 성에 맺을 만한 사람이 없습니다';
}
function offActs(o) {                                              // 내 무장의 카드 아래: 보물 하사 · 회수 · 인연 맺기
  if (!G || G.aiOnly || o.f !== G.player || !(o.st === 'active' || o.st === 'travel')) return '';
  var all = itemsOfFac(G.player), can = all.filter(function (it) { return !itemHas(o, it.k); }).length, mine = itemsOf(o).length, tc = tieCands(o).length;
  return '<div class="cmds oacts">' +
    '<button class="cmd' + (can ? '' : ' off') + '" type="button" data-a="igive"><b>보물 하사</b><small>' + (can ? '보물고 ' + can + '가지' + (isLord(o) ? '' : ' · 충성 +' + ITEM_K.give) : (all.length ? '줄 만한 것이 없습니다' : '보물고가 비었습니다')) + '</small></button>' +
    (mine ? '<button class="cmd" type="button" data-a="itake"><b>회수</b><small>' + mine + '가지' + (isLord(o) || bondOf(o) ? '' : ' · 충성 −' + ITEM_K.take) + '</small></button>' : '') +
    '<button class="cmd' + (tc ? '' : ' off') + '" type="button" data-a="tie"><b>인연 맺기</b><small>' + (tc ? '의형제 · 혼인 — 금 ' + fmt(TIE_K.gold) : tieWhyNone(o)) + '</small></button></div>';
}
function flowItemGive(o) {
  var me = G.player;
  if (!itemsOfFac(me).length) return toast('보물고가 비었습니다 — 탐색으로 찾거나, 보물을 가진 적장을 사로잡으면 들어옵니다');
  showDialog({
    render: function () {
      var L = itemsOfFac(me), h = dlgHead('보물 하사 — ' + o.n) + '<div class="dlg-b"><p class="note">행동력 ' + AP.reward + (isLord(o) ? '' : ' · 충성 +' + ITEM_K.give + ' (지금 ' + o.loy + ')') + ' · 한 사람이 갈래마다 하나씩 가집니다</p><div class="rows">';
      L.forEach(function (it) { var why = itemGiveErr(me, it, o); h += '<button class="row' + (why ? ' dim' : '') + '" type="button" data-a="g" data-v="' + it.id + '"><span class="mid"><span class="nm">' + itemTag(it) + '</span><span class="ds">' + itemFx(it) + '</span></span><span class="rt">' + (why ? '<span class="bad">이미 ' + ITEM_KIND[it.k] + ' 있음</span>' : '<b class="hi">하사</b>') + '</span></button>'; });
      return h + '</div></div>';
    },
    on: { g: function (el) {
      var r = cmdItemGive(me, el.getAttribute('data-v'), o.id); if (!r.ok) return toast(r.msg);
      var it = itemDef(r.it); sfx('good'); backDialog();
      talk(o, sayLine(o, 'reward'), o.n + '에게 ' + josa(it.n, '을를') + ' 하사했습니다 — ' + itemFx(it) + (r.loy ? ' · 충성 +' + r.loy : ''), 3400);
      refreshDialog(); refreshSheet(); refreshHud(); saveGame();
    } }
  }, true);
}
function flowItemTake(o) {
  var me = G.player;
  showDialog({
    render: function () {
      var L = itemsOf(o), h = dlgHead('보물 회수 — ' + o.n) + '<div class="dlg-b"><p class="note">행동력 ' + AP.reward + (isLord(o) || bondOf(o) ? '' : ' · <b class="bad">충성 −' + ITEM_K.take + '</b> (지금 ' + o.loy + ')') + ' · 거둔 것은 보물고로 갑니다</p><div class="rows">';
      L.forEach(function (it) { h += '<button class="row" type="button" data-a="t" data-v="' + it.id + '"><span class="mid"><span class="nm">' + itemTag(it) + '</span><span class="ds">' + itemFx(it) + '</span></span><span class="rt"><b class="hi">회수</b></span></button>'; });
      return h + '</div></div>';
    },
    on: { t: function (el) {
      var r = cmdItemTake(me, el.getAttribute('data-v')); if (!r.ok) return toast(r.msg);
      sfx('ui'); backDialog(); toast(o.n + '에게서 ' + josa(itemDef(r.it).n, '을를') + ' 거두었습니다' + (r.loy ? ' (충성 ' + r.loy + ')' : ''), 3000);
      refreshDialog(); refreshSheet(); refreshHud(); saveGame();
    } }
  }, true);
}
function flowTie(o) {
  var b = G.bases[o.loc];
  function go(id, kind) {
    var p = off(id), r = cmdTie(G.player, o.id, id, kind); if (!r.ok) return toast(r.msg);
    sfx('gong'); sfx('good'); backDialog();
    talk(o, kind === 'wed' ? '백년을 함께하겠습니다.' : '한날한시에 죽기를 바랄 뿐입니다.', josa(o.n, '과와') + ' ' + josa(p.n, '이가') + ' ' + (kind === 'wed' ? '혼인했습니다' : '의형제를 맺었습니다') + ' — 금 −' + fmt(TIE_K.gold), 3800);
    refreshDialog(); refreshSheet(); refreshHud(); saveGame();
  }
  showDialog({
    render: function () {
      var L = tieCands(o), h = dlgHead('인연 맺기 — ' + o.n) + '<div class="dlg-b"><p class="note">금 ' + fmt(TIE_K.gold) + ' (' + b.n + ' 보유 ' + fmt(b.gold) + ') · 행동력 ' + TIE_K.ap + '. 맺으면 두 사람의 충성이 100이 되고, 같은 세력에 있는 동안 남의 등용에 응하지 않으며, 싸움터에서 곁에 있으면 서로 거듭니다. 의형제는 두 사람 모두 공적 ' + fmt(TIE_K.merit) + ' 이상(군주는 따지지 않습니다), 한 사람에 한 번입니다.</p><div class="rows">';
      L.forEach(function (x) { h += offRow(x.o, { a: x.kind, noapt: true, badge: x.kind === 'wed' ? '혼인' : '의형제', ds: x.kind === 'wed' ? '부부가 됩니다' + (G.life === 1 ? ' — 아이가 잘 태어나고 두 사람을 닮습니다' : '') : '의형제를 맺습니다', rt: isLord(x.o) ? '군주' : '충성 <b>' + x.o.loy + '</b>' }); });
      if (!L.length) h += '<p class="note">' + tieWhyNone(o) + '</p>';
      return h + '</div></div>';
    },
    on: { wed: function (el) { go(+el.getAttribute('data-v'), 'wed'); }, sworn: function (el) { go(+el.getAttribute('data-v'), 'sworn'); } }
  }, true);
}
/* 보물: 보물고 · 우리 무장이 가진 것 · 천하의 보물 */
function itemsSub() { var n = itemsOfFac(G.player).length; return n ? '보물고 ' + n + '가지' : '하사 · 회수'; }
function itemWhere(it) {
  var o = itemHolder(it), r = G.items[it.id];
  if (o) return o.st === 'hidden' ? '행방을 모름' : (o.f >= 0 ? facName(o.f) + '군 ' + o.n : '재야 ' + o.n);
  return r && r.f >= 0 ? facName(r.f) + '군의 보물고' : '행방을 모름';
}
function flowItemTo(it) {                                          // 보물고의 it 을 누구에게 줄까
  var me = G.player, key = it.k === 'w' ? 'war' : (it.int ? 'int' : (it.ldr ? 'ldr' : (it.pol ? 'pol' : 'cha')));
  var list = G.officers.filter(function (o) { return !itemGiveErr(me, it, o); });
  if (!list.length) return toast('줄 만한 무장이 없습니다 — 모두 ' + josa(ITEM_KIND[it.k], '을를') + ' 가지고 있습니다');
  pickOfficers({ push: true, title: it.n + ' 하사 — 누구에게 줄까요', list: list, max: 1, hi: it.k === 'h' ? 'ldr' : key, key: function (o) { return it.k === 'h' || it.k === 's' ? (isLord(o) ? 1000 : 0) + o.ldr + o.war : o[key]; },
      rt: function (o) { return isLord(o) ? '군주' : '충성 <b>' + o.loy + '</b>'; }, rtHead: '충성', auto: function () { var bo = itemBestFor(me, it); return bo ? [bo.id] : []; },
      preview: function (os) { return it.n + ' — ' + itemFx(it) + ' · 행동력 ' + AP.reward + (isLord(os[0]) ? '' : ' · 충성 +' + ITEM_K.give); } },
    function (os) {
      var r = cmdItemGive(me, it.id, os[0].id); if (!r.ok) { toast(r.msg); return false; }
      sfx('good'); talk(os[0], sayLine(os[0], 'reward'), os[0].n + '에게 ' + josa(it.n, '을를') + ' 하사했습니다 — ' + itemFx(it) + (r.loy ? ' · 충성 +' + r.loy : ''), 3400);
      refreshSheet(); refreshHud(); saveGame(); return true;
    });
}
function flowItems() {
  var me = G.player;
  function row(it, rt, a, dim) { return '<' + (a ? 'button type="button" data-a="' + a + '" data-v="' + it.id + '"' : 'div') + ' class="row itr' + (dim ? ' dim' : '') + '"><span class="mid"><span class="nm">' + itemTag(it) + '</span><span class="ds">' + itemFx(it) + '</span></span><span class="rt">' + rt + '</span></' + (a ? 'button' : 'div') + '>'; }
  showDialog({
    render: function () {
      var fac = itemsOfFac(me), mine = ITEMS.filter(function (it) { var o = itemHolder(it); return o && o.f === me; }), rest = ITEMS.filter(function (it) { return fac.indexOf(it) < 0 && mine.indexOf(it) < 0; });
      var h = dlgHead('보물') + '<div class="dlg-b"><p class="note">무기는 무력, 서책은 지력 · 통솔 · 정치, 옥새는 매력을 올리고, 명마를 가진 사람은 사로잡히지 않습니다. 한 사람이 갈래마다 하나씩. 하사 · 회수는 행동력 ' + AP.reward + ' (지금 ' + G.factions[me].ap + ') · 하사하면 충성 +' + ITEM_K.give + ', 회수하면 −' + ITEM_K.take + '.</p>' +
        '<div class="sec">보물고 <em class="cnt">' + fac.length + '</em></div><div class="rows">';
      fac.forEach(function (it) { h += row(it, '<b class="hi">하사</b>', 'give'); });
      if (!fac.length) h += '<p class="note">비어 있습니다. <b>탐색</b>으로 찾거나, 보물을 가진 적장을 <b>사로잡으면</b> 들어옵니다.</p>';
      h += '</div><div class="sec">우리 무장이 가진 것 <em class="cnt">' + mine.length + '</em></div><div class="rows">';
      mine.forEach(function (it) { h += row(it, itemHolder(it).n, 'who'); });
      h += '</div><div class="sec">천하의 보물 <em class="cnt">' + rest.length + '</em></div><div class="rows">';
      rest.forEach(function (it) { var r = G.items[it.id], here = r.o < 0 && r.f < 0 && r.b >= 0 && G.bases[r.b].owner === me; h += row(it, here ? '<b>' + G.bases[r.b].n + '</b>에 있다는 소문' : itemWhere(it), '', !here); });
      return h + '</div></div>';
    },
    on: {
      give: function (el) { flowItemTo(itemDef(el.getAttribute('data-v'))); },
      who: function (el) { var o = itemHolder(itemDef(el.getAttribute('data-v'))); if (o) showOfficer(o); }
    }
  });
}
/* v0.23 후계 정하기: 뒤를 이을 차례대로 늘어놓고""")
# ---- 거점 창 [인재] 탭
u.rep("""cmd('reward', '포상', '금 ' + COST.reward + ' · 행 ' + AP.reward) + cmd('dip', '외교', dipSub(), dipOffers().length > 0) +""",
      """cmd('reward', '포상', '금 ' + COST.reward + ' · 행 ' + AP.reward) + cmd('dip', '외교', dipSub(), dipOffers().length > 0) + cmd('items', '보물', itemsSub(), itemsOfFac(G.player).length > 0) +""")
u.rep("""captive: function () { flowCaptive(B()); }, dip: function () { flowDip(B()); },""",
      """captive: function () { flowCaptive(B()); }, dip: function () { flowDip(B()); }, items: function () { flowItems(); },""")
# ---- 탐색
u.rep("""preview: function () { return '인재나 재물을 찾습니다'; },""",
      """preview: function () { return '인재나 재물을 찾습니다' + (itemsHiddenAt(b).length ? ' · <b>이 성 어딘가에 ' + itemsHiddenAt(b)[0].n + (itemsHiddenAt(b).length > 1 ? ' 등' : '') + '이 숨어 있다는 소문</b>이 있습니다' : ''); },""")
u.rep("""      else if (r.gold) done(r, '금 ' + josa(String(r.gold), '을를') + ' 찾았습니다' + tail, 'good', os[0], 'gold');""",
      """      else if (r.item) done(r, '<b>' + josa(itemDef(r.item).n, '을를') + '</b> 찾았습니다 — ' + itemFx(itemDef(r.item)) + ' · 보물고로 들였습니다' + tail, 'good', os[0], 'gold');      // v0.31
      else if (r.gold) done(r, '금 ' + josa(String(r.gold), '을를') + ' 찾았습니다' + tail, 'good', os[0], 'gold');""")
# ---- 공격 결과: 곁에서 거듦 · 연노
u.rep("""    if (res.dmg2) msg += ' · 연전 -' + fmt(res.dmg2);""",
      """    if (res.dmg2) msg += ' · 연전 -' + fmt(res.dmg2);
    if (res.rep) msg += ' · 연노 -' + fmt(res.rep);                  // v0.31
    if (res.sup) msg += ' · ' + res.sup.label + ' ' + res.sup.who + '의 거듦 -' + fmt(res.sup.dmg);""")
u.rep("""    if (res.dmg2) floatText(tc, tr, '연전 -' + fmt(res.dmg2), C_DMG, 620, false, 26);""",
      """    if (res.dmg2) floatText(tc, tr, '연전 -' + fmt(res.dmg2), C_DMG, 620, false, 26);
    if (res.rep) floatText(tc, tr, '연노 -' + fmt(res.rep), C_DMG, 620, false, 26);      // v0.31
    if (res.sup) { floatText(tc, tr, res.sup.who + ' 거듦 -' + fmt(res.sup.dmg), '#7a3b2e', 820, false, 48); flashHex(res.sup.c, res.sup.r, '#7a3b2e'); }""")
u.save()

s = F('src/style.css')
s.s += """
/* v0.31 보물과 명마 · 결혼과 의형제 */
.bar b sup { font-size: 10px; color: var(--seal, #a5382c); margin-left: 1px; font-weight: 700; }
.note.itn, .note.tin { margin-top: 6px; }
.note.itn .itc { display: inline-block; margin: 2px 6px 2px 0; padding: 1px 7px; border: 1px solid rgba(60, 50, 40, .28); border-radius: 3px; background: rgba(255, 255, 255, .5); color: #2a2520; font-weight: 600; white-space: nowrap; }
.note.itn .itc small { font-weight: 400; color: #6a5f52; margin-left: 3px; }
.itk { font-style: normal; font-size: 11px; font-weight: 600; padding: 0 5px; border-radius: 2px; background: rgba(60, 50, 40, .12); color: #5a4f44; margin-left: 2px; }
.itk.kh { background: rgba(142, 107, 62, .2); } .itk.ks { background: rgba(165, 56, 44, .16); color: #8a2f25; } .itk.kb { background: rgba(47, 79, 111, .15); color: #2f4f6f; }
.cmds.oacts { margin-top: 10px; }
.row.itr .rt { max-width: 46%; text-align: right; }
"""
s.save()
print('s5_ui_item ok')
