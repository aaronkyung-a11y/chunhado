# -*- coding: utf-8 -*-
"""v0.54 신무장의 자리 — 화면(ui_panels · index · style).
   · 첫 화면에 [신무장]: 만들기 · 고치기 · 자리를 모두 여기서 한다. 새 판을 고르는 창의 신무장 줄은 없앴다(시대와 따로 논다)
   · 새 판을 고르는 창: 신무장 군주는 그 시대의 군주들 맨 앞에 나온다"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

h = F('src/index.html')
h.rep("""<button id="tCont" type="button">이어하기</button></div>
      <div class="t-row t3"><button id="tLoad" type="button">불러오기</button><button id="tHelp" type="button">도움말</button><button id="tShare" type="button">공유</button></div>""",
      """<button id="tCont" type="button">이어하기</button></div>
      <div class="t-row t4"><button id="tCust" type="button">신무장</button><button id="tLoad" type="button">불러오기</button><button id="tHelp" type="button">도움말</button><button id="tShare" type="button">공유</button></div>""")
h.save()

s = F('src/style.css')
s.rep(".t-row.t3 button { font-size: 15px; letter-spacing: .06em; }", ".t-row.t3 button { font-size: 15px; letter-spacing: .06em; }\n.t-row.t4 { gap: 6px; } .t-row.t4 button { font-size: 15px; letter-spacing: 0; padding: 0; white-space: nowrap; }      /* v0.54 */")
s.rep(".note.cu-an { margin: 6px 0 0; }", """.note.cu-an { margin: 6px 0 0; }
/* v0.54 신무장의 자리 */
.cu-at { display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px; }
.cu-at button { min-height: 44px; padding: 2px; border: 1px solid var(--line-2); border-radius: 3px; background: var(--paper-2); font: 700 13px var(--font-body); color: var(--ink-2); letter-spacing: -.02em; white-space: nowrap; }
.cu-at button.on { background: var(--ink); border-color: var(--ink); color: var(--paper); }
.note.cu-ad { margin: 7px 0 6px; min-height: 2.6em; }
.cu-col { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 2px; align-items: center; }
.cu-col > span { font-size: 12.5px; color: var(--dim); margin-right: 2px; }
.cu-col button { width: 36px; height: 36px; border: 1px solid #1b1a18; border-radius: 50%; }
.cu-col button.au { width: auto; padding: 0 11px; border-radius: 18px; background: var(--paper-2); font: 700 12.5px var(--font-body); color: var(--ink-2); }
.cu-col button.on { box-shadow: 0 0 0 2px var(--paper), 0 0 0 4px var(--seal); }
.cu-tag { display: inline-block; margin-left: 6px; padding: 1px 5px; border: 1px solid var(--seal); border-radius: 2px; font: 700 11px var(--font-body); color: var(--seal); letter-spacing: 0; vertical-align: 2px; }
.cur .cu-w { font: 700 12.5px var(--font-body); color: var(--jade); white-space: nowrap; }
.cur.dim .cu-w { color: var(--dim); }
.cu-map { margin: 0 0 8px; } .cu-ct { display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px; }
.cu-ct button { min-height: 40px; padding: 0; border: 1px solid var(--line-2); border-radius: 2px; background: var(--paper-2); font: 700 13px var(--font-body); color: var(--ink); }
.cu-ct button.on { border-color: var(--seal); box-shadow: 0 0 0 1px var(--seal) inset; color: var(--seal); }""")
s.save()

u = F('src/ui_panels.js')
# ---------- 목록과 만드는 창 ----------
u.rep("새 판을 시작할 때 켜 둔 사람들이 내 군주의 성에서 우리 무장으로 함께 시작한다(customAdd) */", """새 판을 시작할 때 켜 둔 사람들이 내 군주의 성에서 우리 무장으로 함께 시작한다(customAdd)
   v0.54: 첫 화면의 [신무장]에서 따로 돌본다(새 판을 고르는 창과 시대와는 상관이 없다). 사람마다 자리(at)를 적어 두면 어느 시대로 시작하든 그대로 나온다 — 규칙은 core.js 의 custScen */""")
u.rep("""+ '</span><span class="rt">' + (x.on === false ? '끔' : '<b class="hi">켬</b>') + '</span></button>';
}
function flowCustom() {""", """+ '</span><span class="rt cu-w">' + custWord(x) + '</span></button>';
}
var CUST_AT = [['lord', '군주'], ['me', '내 부하'], ['serve', '다른 군주'], ['free', '재야'], ['rest', '쉼']];
function custAt(x) { return x.on === false ? 'rest' : (x.at || 'me'); }
function custWord(x) { var a = custAt(x); return a === 'lord' ? '군주' + (x.home ? ' · ' + x.home : '') : (a === 'serve' ? x.to + '의 부하' : (a === 'me' ? '내 부하' : (a === 'free' ? '재야' : '쉼'))); }
function customOn() { return customLoad().filter(function (x) { return x.on !== false; }); }
/* 어느 시대든 군주로 나오는 사람들(이른 시대부터) → [{n, por, y: 나오는 해들}] */
var CUST_LORDS = null;
function custLords() {
  if (CUST_LORDS) return CUST_LORDS; var m = {}, out = [];
  scenarioList().forEach(function (s) { var S = scenarioPeek(s.id), po = {}; S.officers.forEach(function (o) { po[o.n] = o.por; }); S.factions.forEach(function (f) { if (!m[f.n]) { m[f.n] = { n: f.n, por: po[f.n], y: [], c: 0 }; out.push(m[f.n]); } m[f.n].y.push(s.year); m[f.n].c = Math.max(m[f.n].c, f.cities.length); }); });
  out.sort(function (a, b) { return (b.y.length - a.y.length) || (b.c - a.c); });
  return (CUST_LORDS = out);
}
function flowCustom() {""")
u.rep("""  showDialog({
    render: function () {
      var L = customLoad(), h = dlgHead('신무장 — ' + L.length + ' / ' + CUSTOM_K.n + '명') + '<div class="dlg-b"><p class="note">직접 만든 무장은 <b>이 기기에</b> 적어 둡니다. 새 판을 시작할 때 <b>켜 둔 사람</b>이 내 군주의 성에서 우리 무장으로 함께 시작합니다(' + CUSTOM_K.age + '세 · 충성 95). 이미 하고 있는 판에는 들어가지 않습니다.</p><div class="rows">';""",
      """  showDialog({
    render: function () {
      var L = customLoad(), h = dlgHead('신무장 — ' + L.length + ' / ' + CUSTOM_K.n + '명') + '<div class="dlg-b"><p class="note">직접 만든 무장입니다. <b>어느 시대로 새 판을 시작하든</b> 정해 둔 자리로 나옵니다. 군주로 세우면 그 사람으로 천하를 시작할 수 있습니다. 하고 있던 판에는 들어가지 않습니다.</p><div class="rows">';""")
u.rep("""usedP[k]; })[0] || CUSTOM_POR[0], on: true };""", """usedP[k]; })[0] || CUSTOM_POR[0], on: true, at: 'lord', home: '', col: -1 };
  if (idx < 0 && lordsN()) st.at = 'me';      // 첫 사람은 군주로, 다음부터는 부하로 시작한다
  function lordsN() { return L.filter(function (x, i) { return i !== idx && custAt(x) === 'lord'; }).length; }
  function atNote() {
    var a = custAt(st);
    return a === 'lord' ? '세력을 세웁니다. 새 판을 고르는 창의 <b>군주 목록</b>에 나옵니다. 내가 고르지 않으면 맞수가 되어 천하를 다툽니다.'
      : (a === 'me' ? '새 판에서 <b>내가 고른 군주</b>의 성에서 함께 시작합니다.'
        : (a === 'serve' ? '그 군주를 섬깁니다. 그 시대에 없으면 뒤를 이은 집안을, 그것도 없으면 재야로 나옵니다.'
          : (a === 'free' ? '어느 도시에 숨어 있습니다. <b>탐색</b>으로 찾아 등용합니다. 남이 먼저 데려갈 수도 있습니다.' : '판에 나오지 않습니다. 언제든 다시 내보낼 수 있습니다.')));
  }
  function atBox() {
    var a = custAt(st), h = '<div class="sec">자리</div><div class="cu-at" role="group" aria-label="자리">' + CUST_AT.map(function (q) { return '<button type="button" data-a="at" data-v="' + q[0] + '" class="' + (a === q[0] ? 'on' : '') + '" aria-pressed="' + (a === q[0]) + '">' + q[1] + '</button>'; }).join('') + '</div><p class="note cu-ad">' + atNote() + '</p>';
    if (a === 'lord') h += '<button class="row cu-pk" type="button" data-a="home"><span class="mid"><span class="nm">본거지 — ' + (st.home || '저절로') + '</span><span class="ds" style="white-space:normal">' + (st.home ? '주인이 있으면 떼어 받습니다. 그 세력의 본거지면 가까운 성에서 시작합니다' : '그 시대의 빈 성에서 시작합니다') + '</span></span><span class="rt"><b class="hi">고르기</b></span></button>' +
      '<div class="cu-col" role="group" aria-label="세력의 색"><span>세력의 색</span><button type="button" class="au' + (st.col >= 0 ? '' : ' on') + '" data-a="col" data-v="-1">저절로</button>' + CUSTOM_COL.map(function (c, i) { return '<button type="button" data-a="col" data-v="' + i + '" class="' + (st.col === i ? 'on' : '') + '" style="background:' + inkTint(c) + '" aria-label="색 ' + (i + 1) + '"></button>'; }).join('') + '</div>';
    if (a === 'serve') h += '<button class="row cu-pk" type="button" data-a="to"><span class="mid"><span class="nm">섬길 군주 — ' + (st.to || '없음') + '</span><span class="ds">' + (st.to ? toDs(st.to) : '눌러서 고릅니다') + '</span></span><span class="rt"><b class="hi">고르기</b></span></button>';
    return h;
  }
  function toDs(n) { var q = custLords().filter(function (x) { return x.n === n; })[0]; return q ? q.y.join(' · ') + '년에 군주' : '내가 만든 군주'; }""")
u.rep("""placeholder="이름">' +
        '<button type="button" class="lifeb cu-on' + (st.on !== false ? ' on' : '') + '" data-a="on"><b>' + (st.on !== false ? '켬' : '끔') + '</b><span>' + (st.on !== false ? '새 판에 내보냅니다' : '새 판에 내보내지 않습니다') + '</span></button></div></div>' +""",
      """placeholder="이름"><p class="note">' + K.age + '세로 나옵니다. 이 기기에 적어 둡니다.</p></div></div>' + atBox() +""")
u.rep("    if (L.some(function (x, i) { return i !== idx && x.n === n; })) return josa(n, '은는') + ' 이미 만든 이름입니다';\n", """    if (L.some(function (x, i) { return i !== idx && x.n === n; })) return josa(n, '은는') + ' 이미 만든 이름입니다';
    if (custAt(st) === 'serve' && !st.to) return '섬길 군주를 고르세요';
""")
u.rep("      on: function () { st.on = st.on === false; refreshDialog(); },\n", """      at: function (el) {
        var v = el.getAttribute('data-v'); if (v === 'lord' && lordsN() >= K.lords) return toast('군주는 ' + K.lords + '명까지입니다 — 다른 군주를 쉬게 하세요', 2400);
        if (v === 'rest') st.on = false; else { st.on = true; st.at = v; }
        sfx('ui'); refreshDialog(); if (v === 'serve' && !st.to) pickTo();
      },
      col: function (el) { st.col = +el.getAttribute('data-v'); refreshDialog(); },
      home: function () {
        showDialog({ render: function () {
          var B = MAPDATA.bases.filter(function (b) { return b.k !== 'gate'; });
          return dlgHead('본거지') + '<div class="dlg-b"><p class="note">지도나 이름을 누르세요. 비어 있는 시대에는 그대로, 주인이 있는 시대에는 그 성을 떼어 받아 시작합니다.</p><div class="cu-map">' + custMapHtml(st.home) + '</div><div class="cu-ct"><button type="button" data-a="c" data-v="" class="' + (st.home ? '' : 'on') + '">저절로</button>' +
            B.map(function (b) { return '<button type="button" data-a="c" data-v="' + b.n + '" class="' + (st.home === b.n ? 'on' : '') + '">' + b.n + '</button>'; }).join('') + '</div></div>';
        }, on: { c: function (el) { st.home = el.getAttribute('data-v') || ''; sfx('ui'); backDialog(); } } }, true);
      },
      to: function () { pickTo(); },
""")
u.rep("""  showDialog({
    render: function () {
      var h = dlgHead(idx >= 0 ? '신무장 고치기' : '신무장 만들기')""", """  function pickTo() {
    showDialog({ render: function () {
      var h = dlgHead('섬길 군주') + '<div class="dlg-b"><div class="rows">';
      L.forEach(function (x, i) { if (i !== idx && custAt(x) === 'lord') h += '<button class="row' + (st.to === x.n ? ' sel' : '') + '" type="button" data-a="t" data-v="' + x.n + '">' + porTag({ por: x.por }) + '<span class="mid"><span class="nm">' + x.n + '<small class="cu-tag">신무장</small></span><span class="ds">어느 시대든 나옵니다</span></span></button>'; });
      custLords().forEach(function (x) { h += '<button class="row' + (st.to === x.n ? ' sel' : '') + '" type="button" data-a="t" data-v="' + x.n + '">' + porTag({ por: x.por }) + '<span class="mid"><span class="nm">' + x.n + '</span><span class="ds">' + x.y.join(' · ') + '년</span></span></button>'; });
      return h + '</div></div>';
    }, on: { t: function (el) { st.to = el.getAttribute('data-v'); sfx('ui'); backDialog(); } } }, true);
  }
  showDialog({
    render: function () {
      var h = dlgHead(idx >= 0 ? '신무장 고치기' : '신무장 만들기')""")
# 세력의 이름으로 쓰던 군주를 고치거나 지우면 그를 섬기던 사람들도 따라간다
u.rep("        L.splice(idx, 1); customSave(L); sfx('miss'); backDialog();", "        var gone = L[idx].n; L.splice(idx, 1); L.forEach(function (x) { if (x.at === 'serve' && x.to === gone) { x.at = 'free'; delete x.to; } }); customSave(L); sfx('miss'); backDialog();")
u.rep("        if (idx >= 0) L[idx] = c2; else L.push(c2);\n", "        if (idx >= 0) { var was = L[idx].n; if (was !== c2.n) L.forEach(function (x) { if (x.at === 'serve' && x.to === was) x.to = c2.n; }); L[idx] = c2; } else L.push(c2);\n")
u.rep("function showFactionSelect() {\n", """/* v0.54 본거지를 고르는 작은 지도: 도시마다 점 하나, 고른 도시는 붉은 고리와 이름 */
function custMapHtml(sel) {
  var WX = MAP3D.WX, WZ = MAP3D.WZ, dots = '', hits = '', lab = '';
  MAPDATA.bases.forEach(function (b) {
    if (b.k === 'gate') return; var p = hexCenter(b.c, b.r), on = b.n === sel, x = p[0].toFixed(1), y = p[1].toFixed(1);
    dots += '<circle cx="' + x + '" cy="' + y + '" r="' + (on ? 7 : 5) + '" fill="' + (on ? '#b5332a' : '#fbf6ea') + '" stroke="#1b1a18" stroke-width="' + (on ? 2 : 1.2) + '"/>';
    lab += '<text class="em-n" x="' + x + '" y="' + (p[1] + (on ? 18 : 14)).toFixed(1) + '" font-size="' + (on ? 13 : 9.5) + '" text-anchor="middle">' + b.n + '</text>';
    hits += '<circle class="em-hit" cx="' + x + '" cy="' + y + '" r="13" fill="#000" fill-opacity="0" data-a="c" data-v="' + b.n + '"/>';
  });
  return '<svg class="eramap" viewBox="0 0 ' + WX.toFixed(1) + ' ' + WZ.toFixed(1) + '" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="본거지를 고르는 지도"><image href="' + MAP3D.mini + '" x="0" y="0" width="' + WX + '" height="' + WZ + '" preserveAspectRatio="none" opacity="0.92"/>' + dots + lab + hits + '</svg>';
}
function showFactionSelect() {
""")
# ---------- 새 판을 고르는 창 ----------
u.rep("    S = scenarioPeek(st.scen);\n    info = ", "    S = custScen(scenarioPeek(st.scen), CD, 0);                  // v0.54: 신무장이 얹힌 시대\n    info = ")
u.rep("S = null, info = [];\n", "S = null, info = [], CD = customOn();\n")
u.rep("troops: tr, peace: peaceFor(tr), desc: sf.desc || FACTION_DESC[sf.n] || '' };\n    });", "troops: tr, peace: sf.cust ? CUSTOM_K.calm : peaceFor(tr), desc: sf.desc || FACTION_DESC[sf.n] || '', cust: sf.cust };\n    });\n    order = info.slice().sort(function (a, b) { return (b.cust ? 1 : 0) - (a.cust ? 1 : 0) || a.i - b.i; });      // 신무장 군주가 맨 앞에")
u.rep("  function load() {                                              // v0.23", "  var order = [];\n  function load() {                                              // v0.23")
u.rep("""eraMapHtml(S, st.f) + '<div class="era-leg">' + info.map(""", """eraMapHtml(S, st.f) + '<div class="era-leg">' + order.map(""")
u.rep("""      var cuN = customLoad().filter(function (x) { return x.on !== false; }).length, cuAll = customLoad().length;      // v0.37(14)
      h += '<button type="button" class="lifeb custb' + (cuN ? ' on' : '') + '" data-a="cust"><b>신무장 ' + cuN + '명</b><span>' + (cuAll ? (cuN ? '직접 만든 무장이 내 군주의 성에서 함께 시작합니다' : '만든 무장이 있으나 모두 꺼 두었습니다') + ' — 눌러서 만들기 · 고치기' : '무장을 직접 만들어 이 판에 내보냅니다 — 눌러서 만들기') + '</span></button>';
""", "")
u.rep("      for (var i = 0; i < info.length; i++) {\n        var x = info[i], ct = ", "      for (var i = 0; i < order.length; i++) {\n        var x = order[i], ct = ")
u.rep("""<span class="nm">' + x.n + ' <span class="chip" style="background:' + x.color + '">' + ct + '</span></span><span class="ds" style="white-space:normal">' + x.desc""", """<span class="nm">' + x.n + ' <span class="chip" style="background:' + x.color + '">' + ct + '</span>' + (x.cust ? '<small class="cu-tag">신무장</small>' : '') + '</span><span class="ds" style="white-space:normal">' + x.desc""")
u.rep("      cust: function () { flowCustom(); },\n", "")
u.rep("newGame(st.f, undefined, st.scen, st.life, st.diff); if (!st.hist)", "newGame(st.f, undefined, st.scen, st.life, st.diff, CD); if (!st.hist)")
u.rep("customAdd(customLoad().filter(function (x) { return x.on !== false; }));", "customAdd(CD.filter(function (x) { return x.at === 'me'; }));")
u.rep("if (Fc.cities.length < 2 && i !== sel) continue;", "if (Fc.cities.length < 2 && i !== sel && !Fc.cust) continue;")
u.rep("((SCENARIO.factions[G.player] && SCENARIO.factions[G.player].desc) ||", "(F.desc || (SCENARIO.factions[G.player] && SCENARIO.factions[G.player].desc) ||")
# ---------- 세이브의 뼈대: 신무장이 세운 세력은 시대의 자료에 없다 ----------
u.rep("!shapeFac(nf, scenarioPeek(g.scen).factions)", "!shapeFac(nf - g.factions.filter(function (f) { return f && f.cust; }).length, scenarioPeek(g.scen).factions)")
# ---------- 첫 화면 · 도움말 ----------
u.rep("  $('tLoad').addEventListener(", "  $('tCust').addEventListener('click', function () { audioInit(); playBgm('title'); sfx('ui'); flowCustom(); });      // v0.54\n  $('tLoad').addEventListener(")
u.rep("새 판을 고르는 창의 <b>신무장</b>에서 무장을 직접 만들 수도 있습니다.</p>", "첫 화면의 <b>신무장</b>에서 무장을 직접 만들어 군주로 세우거나, 부하 · 재야로 내보낼 수 있습니다.</p>")
u.save()
print('v054 s2 ok')
