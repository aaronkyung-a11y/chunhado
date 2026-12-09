# -*- coding: utf-8 -*-
"""v0.37 화면: 12 · 13 인연 맺기(셋까지 한 무리 · 주고받는 말과 장면 그림) / 27 장성 알림 / 33 보물 그림 / 14 신무장 / 51 열전의 딱지"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
# ---------- 33 보물 그림 ----------
u.rep("""function itemTag(it) { return it.n + ' <em class="itk k' + it.k + '">' + ITEM_KIND[it.k] + '</em>'; }
function itemNote(o) {
  var L = itemsOf(o); if (!L.length) return '';
  return '<p class="note itn"><b>보물</b> ' + L.map(function (it) { return '<span class="itc">' + it.n + ' <small>' + itemFx(it) + '</small></span>'; }).join('') + '</p>';
}""",
"""function itemTag(it) { return it.n + ' <em class="itk k' + it.k + '">' + ITEM_KIND[it.k] + '</em>'; }
/* v0.37(33) 보물 그림: 그림 묶음 n37 의 흉상 칸에 'it_<id>' 로 들어 있다(256². 아직 받지 못했으면 빈 종이) */
function itemPic(it, cls) { var u2 = POR_URL['it_' + it.id] || ''; if (u2) imgKeep(u2); return '<i class="itp' + (cls ? ' ' + cls : '') + '"' + (u2 ? ' style="background-image:url(' + u2 + ')"' : '') + '></i>'; }
function itemCard(it, head, push) {                                // 보물 한 가지를 크게 본다
  showDialog({ render: function () { return dlgHead(head || '보물') + '<div class="dlg-b itcd">' + itemPic(it, 'xl') + '<p class="itcn">' + itemTag(it) + '</p><p class="note">' + itemFx(it) + '<br>' + itemWhere(it) + '</p></div>'; } }, !!push);
}
function itemNote(o) {
  var L = itemsOf(o); if (!L.length) return '';
  return '<p class="note itn"><b>보물</b> ' + L.map(function (it) { return '<span class="itc">' + itemPic(it, 'sm') + it.n + ' <small>' + itemFx(it) + '</small></span>'; }).join('') + '</p>';
}""")
u.rep("""h += '<button class="row' + (why ? ' dim' : '') + '" type="button" data-a="g" data-v="' + it.id + '"><span class="mid">""",
      """h += '<button class="row' + (why ? ' dim' : '') + '" type="button" data-a="g" data-v="' + it.id + '">' + itemPic(it) + '<span class="mid">""")
u.rep("""h += '<button class="row" type="button" data-a="t" data-v="' + it.id + '"><span class="mid"><span class="nm">' + itemTag(it)""",
      """h += '<button class="row" type="button" data-a="t" data-v="' + it.id + '">' + itemPic(it) + '<span class="mid"><span class="nm">' + itemTag(it)""")
u.rep("""' class="row itr' + (dim ? ' dim' : '') + '"><span class="mid"><span class="nm">' + itemTag(it)""",
      """' class="row itr' + (dim ? ' dim' : '') + '">' + itemPic(it) + '<span class="mid"><span class="nm">' + itemTag(it)""")
u.rep("""h += row(it, here ? '<b>' + G.bases[r.b].n + '</b>에 있다는 소문' : itemWhere(it), '', !here); });""",
      """h += row(it, here ? '<b>' + G.bases[r.b].n + '</b>에 있다는 소문' : itemWhere(it), 'see', !here); });""")
u.rep("""      who: function (el) { var o = itemHolder(itemDef(el.getAttribute('data-v'))); if (o) showOfficer(o); }
    }
  });
}""",
"""      who: function (el) { var o = itemHolder(itemDef(el.getAttribute('data-v'))); if (o) showOfficer(o); },
      see: function (el) { itemCard(itemDef(el.getAttribute('data-v')), '천하의 보물', true); }      // v0.37(33)
    }
  });
}""")
u.rep("""      else if (r.item) done(r, '<b>' + josa(itemDef(r.item).n, '을를') + '</b> 찾았습니다 — ' + itemFx(itemDef(r.item)) + ' · 보물고로 들였습니다' + tail, 'good', os[0], 'gold');      // v0.31""",
      """      else if (r.item) { done(r, '<b>' + josa(itemDef(r.item).n, '을를') + '</b> 찾았습니다 — ' + itemFx(itemDef(r.item)) + ' · 보물고로 들였습니다' + tail, 'good', os[0], 'gold'); itemCard(itemDef(r.item), '보물을 찾았습니다'); }      // v0.31 · v0.37(33): 그림과 함께""")

# ---------- 12 · 13 인연 맺기 ----------
u.rep("""  if (swornHas(o) && spouseOf(o)) return '의형제도 배우자도 이미 있습니다';""",
      """  if (swornFull(o) && isWoman(o) && spouseOf(o)) return '의형제의 무리가 찼고 배우자도 있습니다';      // v0.37(12)""")
u.rep("""    sfx('gong'); sfx('good'); backDialog();
    talk(o, kind === 'wed' ? '백년을 함께하겠습니다.' : '한날한시에 죽기를 바랄 뿐입니다.', josa(o.n, '과와') + ' ' + josa(p.n, '이가') + ' ' + (kind === 'wed' ? '혼인했습니다' : '의형제를 맺었습니다') + ' — 금 −' + fmt(TIE_K.gold), 3800);
    refreshDialog(); refreshSheet(); refreshHud(); saveGame();
  }""",
"""    sfx('gong'); sfx('good'); backDialog();
    refreshDialog(); refreshSheet(); refreshHud(); saveGame();
    tieScene(o, p, kind, r.also || []);                              // v0.37(13): 주고받는 말과 장면 그림
  }""")
u.rep("""<li>한 사람에 한 번입니다.</li>""", """<li>의형제는 ' + TIE_K.sworn + '명까지 한 무리입니다 — 무리 안에서는 모두가 서로 형제입니다.</li><li>혼인은 수를 묶지 않습니다(아내에게는 남편이 한 사람).</li>""")
u.rep(""" : '의형제를 맺습니다', rt: isLord(x.o) ? '군주' : '충성 <b>' + x.o.loy + '</b>' }); });""",
      """ : '의형제를 맺습니다' + tieAlso(o, x.o), rt: isLord(x.o) ? '군주' : '충성 <b>' + x.o.loy + '</b>' }); });""")
u.rep("""function flowTie(o) {
  var b = G.bases[o.loc];""",
"""function tieAlso(a, b) {                                           // 두 사람이 맺으면 함께 형제가 되는 사람들(이미 있던 의형제) — 줄에 적는 말
  var g = swornGroup(a).concat(swornGroup(b)).filter(function (x) { return x !== a && x !== b; });
  return g.length ? ' — ' + g.map(function (x) { return x.n; }).join(' · ') + '도 한 형제가 됩니다' : '';
}
/* v0.37(13) 맺는 자리: 장면 그림 위에 두 사람의 얼굴, 아래에 주고받는 말 — [다음]을 누를 때마다 한 마디씩. 같은 두 사람은 늘 같은 말을 한다 */
var TIE_LINES = {
  sworn: {
    a: { L: ['그대 같은 이를 얻었으니 천하가 두렵지 않소. 내 아우가 되어 주겠는가.', '난세에 믿을 것은 사람뿐이오. 오늘 그대와 형제의 예를 올리고 싶소.'],
         W: ['사내가 뜻이 맞았으면 그만이지, 무엇을 더 재겠나. 오늘부터 그대는 내 아우다!', '전장에서 등을 맡길 사람은 그대뿐이오. 형제가 되세!'],
         C: ['그대와 뜻을 같이한 지 오래요. 오늘 형제의 예를 올립시다.', '벗으로는 모자라오. 오늘부터 형제라 부르고 싶소.'] },
    b: { L: ['기꺼이 받겠소. 오늘부터 그대가 내 형이오.', '바라던 바요. 형으로 모시겠소.'],
         W: ['형님! 이 목숨, 오늘부터 형님의 것이오!', '좋소! 형님이 가는 곳이면 불 속이라도 따르겠소!'],
         C: ['모자란 몸이나 형님으로 모시겠습니다.', '오래 품어 온 뜻입니다. 형님, 절 받으십시오.'] },
    c: ['한날한시에 태어나지는 못했으나—', '한날한시에 죽기를 바랄 뿐입니다.']
  },
  wed: {
    a: { L: ['이 난세에 그대를 만났으니 하늘이 나를 버리지 않았소.', '천하를 얻는 것보다 그대의 마음을 얻는 것이 어려웠소.'],
         W: ['싸움밖에 모르는 사람이오. 그래도 그대만은 평생 지키겠소.', '말재주는 없소. 다만 내 등 뒤는 언제나 그대의 자리요.'],
         C: ['그대와 백년을 함께하고 싶소.', '글로는 다 적지 못한 마음이오. 내 곁에 있어 주겠소?'] },
    b: { L: ['그 뜻, 기꺼이 받겠습니다.', '오늘을 오래 기다렸습니다.'],
         W: ['지켜 주실 것 없습니다. 곁에서 함께 싸우겠어요.', '등 뒤가 아니라 곁에 서겠습니다. 그래도 좋으시다면.'],
         C: ['이 몸, 평생 곁을 지키겠습니다.', '모자란 사람이나 좋은 날도 궂은 날도 함께하겠습니다.'] },
    c: ['좋은 날에도 궂은 날에도—', '백년을 함께하겠습니다.']
  }
};
function tieLines(a, b, kind, also) {                               // → [[말하는 사람 | null(풀이), 말] …]. a = 먼저 말하는 사람(의형제는 형 · 혼인은 신랑)
  var x = a, y = b;
  if (kind === 'wed') { if (isWoman(a)) { x = b; y = a; } }
  else if (isLord(b) || (!isLord(a) && ((b.by && a.by && b.by < a.by) || ((!b.by || !a.by || b.by === a.by) && (b.merit || 0) > (a.merit || 0))))) { x = b; y = a; }      // 군주 · 나이 · 공적의 차례로 형
  var T = TIE_LINES[kind], h = strHash(x.n + '|' + y.n + '|' + kind) >>> 0;
  var L = [[x, T.a[toneOf(x)][h % 2]], [y, T.b[toneOf(y)][(h >>> 3) % 2]], [x, T.c[0]], [y, T.c[1]]];
  if (also && also.length) L.push([null, also.map(function (id) { return off(id).n; }).join(' · ') + '도 이 맹세로 한 형제가 되었다.']);
  return L;
}
function tieScene(a, b, kind, also) {
  var L = tieLines(a, b, kind, also), i = 0, bg = sceneUrl(kind === 'wed' ? 'ev_wedding' : 'ev_oath'), x = L[0][0], y = L[1][0];
  showDialog({
    render: function () {
      var h = dlgHead(kind === 'wed' ? '혼례' : '의형제의 맹세') + '<div class="dlg-b tsc"><div class="tsc-pic"' + (bg ? ' style="background-image:url(' + bg + ')"' : '') + '><div class="tsc-two">' + porTag(x, 'md') + porTag(y, 'md') + '</div></div><div class="tsc-ls">';
      for (var k = 0; k <= i; k++) h += L[k][0] ? '<p class="tsc-l' + (L[k][0] === y ? ' r' : '') + (k === i ? ' now' : '') + '"><b>' + L[k][0].n + '</b>' + L[k][1] + '</p>' : '<p class="tsc-l nar">' + L[k][1] + '</p>';
      return h + '</div></div><div class="dlg-f"><div class="pv">' + josa(a.n, '과와') + ' ' + josa(b.n, '이가') + ' ' + (kind === 'wed' ? '혼인했습니다' : '의형제를 맺었습니다') + '<br><small>금 −' + fmt(TIE_K.gold) + ' · 충성 100 · 싸움터에서 서로 거듭니다</small></div><button class="btn pri" type="button" data-a="nx">' + (i < L.length - 1 ? '다음' : '닫기') + '</button></div>';
    },
    on: { nx: function () { if (i < L.length - 1) { i++; if (i === 3) sfx('gong'); refreshDialog(); var bd = document.querySelector('#modal .dlg-b'); if (bd) bd.scrollTop = bd.scrollHeight; } else backDialog(); } }
  }, true);
}
function flowTie(o) {
  var b = G.bases[o.loc];""")

# ---------- 27 장성 알림 ----------
u.rep("""  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask') return 2;""", """  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask' || e.t === 'grown') return 2;""")
u.rep("""  } else if (e.t === 'tower') {                                      // v0.35(43): 망루가 쏜다""",
"""  } else if (e.t === 'grown') {                                      // v0.37(27): 내 세력의 아이가 장성했다 — 그 아이가 한마디 하고, 누를 때까지 멈춘다
    var gk = off(e.id);
    focus(e.c, e.r, pg(function () {
      setCaption(e.f, '<b>' + josa(gk.n, '이가') + ' 장성했습니다</b> — ' + grownNote(gk), '');
      flashHex(e.c, e.r, SEAL); sfx('good');
      talk(gk, grownLine(gk), G.bases[gk.loc] ? G.bases[gk.loc].n + '에서 우리 군에 가담했습니다' : '', 60000);
      requestDraw(); pwaitTap(function () { talkHide(); cb(); });
    }));
  } else if (e.t === 'tower') {                                      // v0.35(43): 망루가 쏜다""")
u.rep("""/* 말투: 군주(L) · 무인(W: 무력이 지력보다 10 넘게 높고 70 이상) · 문관(C) */""",
"""/* v0.37(27) 장성한 아이의 한마디: 아버지가 군주인가 · 딸인가 · 무인인가로 갈래를 나누고, 같은 아이는 늘 같은 말을 한다 */
var GROWN_LINES = {
  heirW: ['아버님, 이제 저도 한몫을 하겠습니다. 선봉을 맡겨 주십시오!', '아버님의 깃발 아래 서는 날을 손꼽아 기다렸습니다!'],
  heirC: ['아버님, 이제 곁에서 일을 거들겠습니다. 무엇이든 맡겨 주십시오.', '아버님의 뜻을 이으려 밤낮으로 익혔습니다. 써 주십시오.'],
  sonW: ['{dad}의 아들 {n}, 오늘부터 주군을 모십니다. 아버님의 이름에 부끄럽지 않게 싸우겠습니다!', '이 창을 주군께 바칩니다. {dad}의 아들이 어떤지 싸움터에서 보여 드리겠습니다!'],
  sonC: ['{dad}의 아들 {n}입니다. 배운 것을 이제 주군을 위해 쓰겠습니다.', '글만 읽던 몸이나 작은 일부터 맡겨 주십시오. 아버님께 누가 되지 않겠습니다.'],
  girlW: ['{dad}의 딸 {n}입니다. 딸이라고 얕보지 마십시오 — 아버님께 배운 창입니다!', '저도 싸울 수 있습니다. {dad}의 딸이 어떤지 싸움터에서 보여 드리지요!'],
  girlC: ['{dad}의 딸 {n}입니다. 아버님 곁에서 보고 배운 것을 써 보겠습니다.', '바느질보다 책이 좋았습니다. 주군께 쓸모 있는 사람이 되겠습니다.']
};
function grownLine(o) {
  var dad = o.dad ? offByName(o.dad) : null, heir = !!dad && isLord(dad) && dad.f === o.f, w = o.war >= 70 && o.war > o.int + 10;
  var k = heir ? (w ? 'heirW' : 'heirC') : ((isWoman(o) ? 'girl' : 'son') + (w ? 'W' : 'C')), L = GROWN_LINES[k];
  return L[(strHash('grown|' + o.n) >>> 0) % L.length].replace('{dad}', o.dad || '아버님').replace('{n}', o.n);
}
function grownNote(o) { return (o.mom ? josa(o.dad, '과와') + ' ' + o.mom : o.dad) + '의 ' + (isWoman(o) ? '딸' : '아들') + ' · 통 ' + o.ldr + ' 무 ' + o.war + ' 지 ' + o.int + ' 정 ' + o.pol + ' 매 ' + o.cha + (o.sk ? ' · ' + o.sk : ''); }
/* 말투: 군주(L) · 무인(W: 무력이 지력보다 10 넘게 높고 70 이상) · 문관(C) */""")

# ---------- 51 열전의 딱지 ----------
u.rep("""    (bioOf(o) ? '<div class="sec bioh">열전</div><p class="bio">' + bioOf(o) + '</p>' : '') +""",
      """    (bioOf(o) ? '<div class="sec bioh">열전' + (o.kid ? '<em class="fic">가상</em>' : (o.cust ? '<em class="fic">신무장</em>' : '')) + '</div><p class="bio">' + bioOf(o) + '</p>' : '') +""")

# ---------- 14 신무장 ----------
u.rep("""      h += '<div class="dfb" role="group" aria-label="난이도"><span class="dfl">난이도</span>';      // v0.30(13)""",
"""      var cuN = customLoad().filter(function (x) { return x.on !== false; }).length, cuAll = customLoad().length;      // v0.37(14)
      h += '<button type="button" class="lifeb custb' + (cuN ? ' on' : '') + '" data-a="cust"><b>신무장 ' + cuN + '명</b><span>' + (cuAll ? (cuN ? '직접 만든 무장이 내 군주의 성에서 함께 시작합니다' : '만든 무장이 있으나 모두 꺼 두었습니다') + ' — 눌러서 만들기 · 고치기' : '무장을 직접 만들어 이 판에 내보냅니다 — 눌러서 만들기') + '</span></button>';
      h += '<div class="dfb" role="group" aria-label="난이도"><span class="dfl">난이도</span>';      // v0.30(13)""")
u.rep("""      f: function (el) { st.f = +el.getAttribute('data-v'); refreshDialog(); },
      go: function () { if (st.f < 0) return; closeDialog(); keepPrev(); newGame(st.f, undefined, st.scen, st.life, st.diff); saveGame(); startGame(true);""",
"""      f: function (el) { st.f = +el.getAttribute('data-v'); refreshDialog(); },
      cust: function () { flowCustom(); },
      go: function () { if (st.f < 0) return; closeDialog(); keepPrev(); newGame(st.f, undefined, st.scen, st.life, st.diff); customAdd(customLoad().filter(function (x) { return x.on !== false; })); saveGame(); startGame(true);""")
u.rep("""function showFactionSelect() {""",
"""/* v0.37(14) 신무장: 직접 만든 무장들은 이 기기에 적어 둔다(판의 저장과 따로 — 'chunhado_custom'). 새 판을 시작할 때 켜 둔 사람들이 내 군주의 성에서 우리 무장으로 함께 시작한다(customAdd) */
function customLoad() {
  var L = []; try { L = JSON.parse(lsGet('chunhado_custom') || '[]'); } catch (e) { L = []; }
  if (!L || !L.length) return [];
  return L.map(function (x) { var c2 = customClean(x); if (c2) c2.on = x.on !== false; return c2; }).filter(function (x) { return !!x; }).slice(0, CUSTOM_K.n);
}
function customSave(L) { return lsSet('chunhado_custom', JSON.stringify(L)); }
function customNames() {                                           // 쓸 수 없는 이름: 어느 시대든 명부에 있는 사람
  var m = {}; scenarioList().forEach(function (s) { scenarioPeek(s.id).officers.forEach(function (o) { m[o.n] = 1; }); }); return m;
}
function customRow(x, i) {
  return '<button class="row cur' + (x.on === false ? ' dim' : '') + '" type="button" data-a="ed" data-v="' + i + '">' + porTag({ por: x.por }) + '<span class="mid"><span class="nm">' + x.n + (x.sk ? ' <em>' + x.sk + '</em>' : '') + '</span>' + st5(x) + apt5(x) + '</span><span class="rt">' + (x.on === false ? '끔' : '<b class="hi">켬</b>') + '</span></button>';
}
function flowCustom() {
  showDialog({
    render: function () {
      var L = customLoad(), h = dlgHead('신무장 — ' + L.length + ' / ' + CUSTOM_K.n + '명') + '<div class="dlg-b"><p class="note">직접 만든 무장은 <b>이 기기에</b> 적어 둡니다. 새 판을 시작할 때 <b>켜 둔 사람</b>이 내 군주의 성에서 우리 무장으로 함께 시작합니다(' + CUSTOM_K.age + '세 · 충성 95). 이미 하고 있는 판에는 들어가지 않습니다.</p><div class="rows">';
      L.forEach(function (x, i) { h += customRow(x, i); });
      if (!L.length) h += '<p class="note">아직 만든 무장이 없습니다.</p>';
      return h + '</div></div><div class="dlg-f"><div class="pv">능력의 합 ' + CUSTOM_K.sum + ' 까지 · 적성 점수 ' + CUSTOM_K.apt + ' 까지 · 초상 ' + CUSTOM_POR.length + '장</div><button class="btn pri" type="button" data-a="add"' + (L.length >= CUSTOM_K.n ? ' disabled' : '') + '>새로 만들기</button></div>';
    },
    on: { ed: function (el) { flowCustomEdit(+el.getAttribute('data-v')); }, add: function () { flowCustomEdit(-1); } }
  }, true);
}
function flowCustomEdit(idx) {
  var L = customLoad(), K = CUSTOM_K, ks = [['ldr', '통솔'], ['war', '무력'], ['int', '지력'], ['pol', '정치'], ['cha', '매력']], AN = ['창', '극', '노', '기', '병기'], bad = customNames();
  var usedP = {}; L.forEach(function (x, i) { if (i !== idx) usedP[x.por] = 1; });
  var st = idx >= 0 ? JSON.parse(JSON.stringify(L[idx])) : { n: '', ldr: 70, war: 70, int: 70, pol: 70, cha: 70, apt: 'BBBBB', sk: '', por: CUSTOM_POR.filter(function (k) { return !usedP[k]; })[0] || CUSTOM_POR[0], on: true };
  function sum() { return st.ldr + st.war + st.int + st.pol + st.cha; }
  function pts(a) { var n = 0; for (var i = 0; i < 5; i++) n += 'CBAS'.indexOf((a || st.apt).charAt(i)); return n; }
  function why() {
    var n = (st.n || '').replace(/\\s+/g, '');
    if (!n.length) return '이름을 적으세요';
    if (n.length > 4) return '이름은 네 글자까지입니다';
    if (/[<>&"']/.test(n)) return '이름에 쓸 수 없는 글자가 있습니다';
    if (bad[n]) return josa(n, '은는') + ' 이미 있는 사람의 이름입니다';
    if (L.some(function (x, i) { return i !== idx && x.n === n; })) return josa(n, '은는') + ' 이미 만든 이름입니다';
    return '';
  }
  showDialog({
    render: function () {
      var h = dlgHead(idx >= 0 ? '신무장 고치기' : '신무장 만들기') + '<div class="dlg-b cue"><div class="cu-top">' + sceneTag({ por: st.por }) + '<div class="cu-id"><label class="cu-lb">이름 <small>네 글자까지</small></label><input class="cu-nm" type="text" maxlength="4" autocomplete="off" autocapitalize="off" spellcheck="false" data-i="nm" value="' + (st.n || '').replace(/[<>&"']/g, '') + '" placeholder="이름">' +
        '<button type="button" class="lifeb cu-on' + (st.on !== false ? ' on' : '') + '" data-a="on"><b>' + (st.on !== false ? '켬' : '끔') + '</b><span>' + (st.on !== false ? '새 판에 내보냅니다' : '새 판에 내보내지 않습니다') + '</span></button></div></div>' +
        '<div class="sec">초상 <em class="cnt">' + (/^n37f/.test(st.por) ? '여' : '남') + '</em></div><div class="cu-pors">';
      CUSTOM_POR.forEach(function (k) { h += '<button type="button" data-a="por" data-v="' + k + '" class="' + (k === st.por ? 'on' : '') + (usedP[k] ? ' used' : '') + '" aria-label="초상 ' + k.slice(3) + '">' + porTag({ por: k }) + '</button>'; });
      h += '</div><div class="sec">능력 <em class="cnt" id="cuSum">' + sum() + ' / ' + K.sum + '</em></div>';
      ks.forEach(function (q) { h += '<div class="fld cu-st"><label><span>' + q[1] + '</span><b id="cuV_' + q[0] + '">' + st[q[0]] + '</b></label><input type="range" min="' + K.lo + '" max="' + K.hi + '" step="1" value="' + st[q[0]] + '" data-i="st" data-v="' + q[0] + '"></div>'; });
      h += '<div class="sec">적성 <em class="cnt">' + pts() + ' / ' + K.apt + '</em></div><div class="cu-apt">';
      for (var i = 0; i < 5; i++) h += '<button type="button" data-a="apt" data-v="' + i + '" class="ap-' + st.apt.charAt(i) + '">' + AN[i] + '<b>' + st.apt.charAt(i) + '</b></button>';
      h += '</div><p class="note cu-an">누를 때마다 C → B → A → S. 점수는 S 3 · A 2 · B 1.</p><div class="sec">특기</div><button class="row cu-sk" type="button" data-a="sk"><span class="mid"><span class="nm">' + (st.sk || '없음') + '</span><span class="ds">' + (st.sk ? SKILL_TAG[st.sk] : '눌러서 고릅니다') + '</span></span><span class="rt"><b class="hi">고르기</b></span></button></div>' +
        '<div class="dlg-f"><div class="pv" id="cuWhy">' + (why() || '능력의 합 ' + sum() + ' · 적성 ' + st.apt) + '</div>' + (idx >= 0 ? '<button class="btn alt" type="button" data-a="del">지우기</button>' : '') + '<button class="btn pri" type="button" data-a="save">저장</button></div>';
      return h;
    },
    on: {
      nm: function (el) { st.n = el.value; var w = $('cuWhy'); if (w) w.textContent = why() || '능력의 합 ' + sum() + ' · 적성 ' + st.apt; },
      st: function (el) {
        var k = el.getAttribute('data-v'), v = +el.value, room = K.sum - (sum() - st[k]);
        if (v > room) { v = Math.max(K.lo, room); el.value = v; }
        st[k] = v; var b1 = $('cuV_' + k), s1 = $('cuSum'); if (b1) b1.textContent = v; if (s1) s1.textContent = sum() + ' / ' + K.sum;
      },
      por: function (el) { st.por = el.getAttribute('data-v'); refreshDialog(); },
      on: function () { st.on = st.on === false; refreshDialog(); },
      apt: function (el) {
        var i = +el.getAttribute('data-v'), cur = 'CBAS'.indexOf(st.apt.charAt(i)), nx = (cur + 1) % 4, a2 = st.apt.slice(0, i) + 'CBAS'.charAt(nx) + st.apt.slice(i + 1);
        if (pts(a2) > K.apt) { a2 = st.apt.slice(0, i) + 'C' + st.apt.slice(i + 1); toast('적성 점수는 ' + K.apt + ' 까지입니다 — C 로 돌아갑니다', 1800); }
        st.apt = a2; refreshDialog();
      },
      sk: function () {
        var S = customSkills();
        showDialog({ render: function () { var h = dlgHead('특기 고르기') + '<div class="dlg-b"><div class="rows"><button class="row' + (!st.sk ? ' sel' : '') + '" type="button" data-a="s" data-v=""><span class="mid"><span class="nm">없음</span></span></button>'; S.forEach(function (k) { h += '<button class="row' + (st.sk === k ? ' sel' : '') + '" type="button" data-a="s" data-v="' + k + '"><span class="mid"><span class="nm">' + k + '</span><span class="ds" style="white-space:normal">' + SKILL_TAG[k] + '</span></span></button>'; }); return h + '</div></div>'; },
          on: { s: function (el) { st.sk = el.getAttribute('data-v') || ''; backDialog(); } } }, true);
      },
      del: function (el) {
        if (!el.getAttribute('data-c')) { el.setAttribute('data-c', '1'); el.textContent = '정말 지움?'; return; }
        L.splice(idx, 1); customSave(L); sfx('miss'); backDialog();
      },
      save: function () {
        var w = why(); if (w) return toast(w);
        var c2 = customClean(st); if (!c2) return toast('저장할 수 없는 값입니다');
        c2.on = st.on !== false;
        if (idx >= 0) L[idx] = c2; else L.push(c2);
        if (!customSave(L)) return toast('이 기기에 적어 둘 수 없습니다(저장 공간이 막혀 있습니다)', 3200);
        sfx('good'); toast(josa(c2.n, '을를') + ' 적어 두었습니다'); backDialog();
      }
    }
  }, true);
}
function showFactionSelect() {""")

# ---------- 도움말 ----------
u.rep("""<b>의형제</b>는 두 사람 모두 공적 ' + TIE_K.merit + ' 이상(군주는 따지지 않습니다)이고 한 사람에 한 번, <b>혼인</b>은 배우자가 없는 남녀(' + TIE_K.age + '세부터)가 맺습니다. 혈연끼리는 맺지 않습니다.</p>' +""",
      """<b>의형제</b>는 두 사람 모두 공적 ' + TIE_K.merit + ' 이상(군주는 따지지 않습니다)이고 <b>' + TIE_K.sworn + '명까지 한 무리</b>(무리 안에서는 모두가 서로 형제 — v0.37), <b>혼인</b>은 남녀(' + TIE_K.age + '세부터)가 맺으며 수를 묶지 않습니다(아내에게는 남편이 한 사람). 혈연끼리는 맺지 않습니다. 맺는 자리에서는 두 사람이 말을 주고받습니다.</p>' +
  '<p><b>신무장(v0.37)</b> — 새 판을 고르는 창의 <b>[신무장]</b>에서 무장을 직접 만듭니다(이름 · 초상 ' + CUSTOM_POR.length + '장 · 능력의 합 ' + CUSTOM_K.sum + ' 까지 · 적성 · 특기). 이 기기에 적어 두고, 켜 둔 사람이 새 판에서 내 군주의 성에 우리 무장으로 함께 시작합니다.</p>' +""")
u.save()

s = F('src/style.css')
s.rep("""/* v0.36 관직 창 */""",
"""/* v0.37(33) 보물 그림 */
.itp { flex: none; width: 46px; height: 46px; border-radius: 3px; background: var(--paper) center / cover no-repeat; background-blend-mode: multiply; }      /* 흰 바탕의 그림을 종이 빛에 얹는다 */
.itp.sm { display: inline-block; width: 22px; height: 22px; vertical-align: -6px; margin-right: 4px; }
.itp.xl { display: block; width: min(220px, 60vw); height: min(220px, 60vw); margin: 2px auto 10px; border: 1px solid var(--line); }
.itcd .itcn { text-align: center; font-family: var(--font-display); font-size: 19px; font-weight: 700; margin: 0 0 6px; }
.itcd .itcn em { font-style: normal; font-size: 11px; color: var(--seal); border: 1px solid var(--seal); border-radius: 2px; padding: 0 4px; margin-left: 6px; font-family: var(--font-body); vertical-align: 3px; }
.itcd .note { text-align: center; }
/* v0.37(13) 맺는 자리 */
.tsc-pic { position: relative; aspect-ratio: 4 / 3; background: var(--paper) center / cover no-repeat; background-blend-mode: multiply; border: 1px solid var(--line); border-radius: 3px; }
.tsc-two { position: absolute; left: 0; right: 0; bottom: 8px; display: flex; justify-content: space-between; padding: 0 12px; pointer-events: none; }
.tsc-two .por { width: 62px; height: 62px; border: 2px solid var(--paper); box-shadow: 0 1px 5px rgba(0, 0, 0, .4); pointer-events: auto; }
.tsc-ls { display: flex; flex-direction: column; gap: 6px; margin-top: 10px; min-height: 96px; }
.tsc-l { max-width: 88%; margin: 0; padding: 7px 10px; border: 1px solid var(--line); border-radius: 3px; background: var(--paper); font-size: 14.5px; line-height: 1.45; align-self: flex-start; }
.tsc-l b { display: block; font-size: 11.5px; color: var(--seal); }
.tsc-l.r { align-self: flex-end; text-align: right; }
.tsc-l.now { border-color: var(--ink); }
.tsc-l.nar { align-self: center; max-width: 100%; border: 0; background: none; color: var(--dim); font-size: 13px; text-align: center; }
/* v0.37(51) 열전의 딱지 */
.sec.bioh .fic { font-style: normal; font-size: 10.5px; font-weight: 700; color: var(--dim); border: 1px solid var(--line); border-radius: 2px; padding: 0 4px; margin-left: 6px; font-family: var(--font-body); }
/* v0.37(14) 신무장 */
.cu-top { display: flex; gap: 12px; align-items: stretch; }
.cu-top .por.sc { flex: none; width: 96px; height: 128px; }
.cu-top .por.lg { flex: none; width: 96px; height: 96px; }
.cu-id { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px; }
.cu-lb { font-size: 12px; color: var(--dim); } .cu-lb small { margin-left: 4px; }
.cu-nm { width: 100%; height: 44px; padding: 0 10px; font-size: 19px; font-family: var(--font-display); font-weight: 700; border: 1px solid var(--ink); border-radius: 3px; background: var(--paper); color: var(--ink); }
.lifeb.cu-on { margin: 0; min-height: 44px; }
.cu-pors { display: grid; grid-template-columns: repeat(6, 1fr); gap: 5px; }
.cu-pors button { padding: 0; aspect-ratio: 1; border: 2px solid transparent; border-radius: 4px; overflow: hidden; }
.cu-pors button.on { border-color: var(--seal); }
.cu-pors button.used { opacity: .45; }
.cu-pors .por { display: block; width: 100%; height: 100%; border: 0; border-radius: 0; }
.fld.cu-st { margin: 0; } .fld.cu-st label b { font-family: var(--font-display); font-size: 17px; }
.cu-apt { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; }
.cu-apt button { height: 44px; border: 1px solid var(--line); border-radius: 3px; font-size: 13px; color: var(--ink-2); }
.cu-apt button b { margin-left: 5px; font-size: 17px; font-family: var(--font-display); color: var(--ink); }
.cu-apt button.ap-S b { color: var(--seal); } .cu-apt button.ap-C b { color: var(--dim); }
.note.cu-an { margin: 6px 0 0; }
.row.cur .st5, .row.cur .ap5 { display: block; }
/* v0.36 관직 창 */""")
s.save()
print('s2 ok')
