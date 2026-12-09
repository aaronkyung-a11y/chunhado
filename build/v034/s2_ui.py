# -*- coding: utf-8 -*-
"""v0.34 화면의 손질 —
   (48) 이름표 글꼴: 쓰는 글자의 글꼴 조각을 미리 받고, 받고 나면 이름표를 다시 그린다('릉'만 가늘던 것)
   (23) 부대가 곁에 서 있어도 성의 병력을 적는다
   (25) '지금 할 일'에 쉬는 무장이 있는 거점은 모두(군사의 조언이 없는 곳도)
   (10) 연구 창의 '강노를' → '강노 먼저'      (11) 인연 맺기의 풀이를 짧게(나머지는 접어 둔다)
   (7) [외교]를 인재 탭의 단추에서 탭 줄 맨 끝으로(누르면 외교 창)      (34) 벽력거를 연구한 뒤에는 '충차' 대신 '벽력거'
   (47) 인물의 말에서 '턴 · 행동력'을 뺀다      (28) 메뉴 · 공유 창에 [의견 보내기]
   (17) 바람: 글자 대신 풍향계 + 바람 없음      (46) 낱말이 끊기지 않게"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

# ================= ui3d.js =================
g = F('src/ui3d.js')
g.rep("  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { R3.labelCache = {}; R3.bases.forEach(function (o) { o.sig = ''; }); for (var id in R3.units) R3.units[id].sig = ''; requestDraw(); });",
      """  if (document.fonts && document.fonts.ready) document.fonts.ready.then(labelsRedraw);
  if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', function () { clearTimeout(FONT_W.t); FONT_W.t = setTimeout(labelsRedraw, 80); });      // v0.34(48): 나중에 받은 글꼴 조각도""")
g.rep("/* 판에 들어설 때: 이 판에 나오는 무장의 초상을 조금씩 받아 두고(한 번에 24장), 이름표에 쓰는 글자의 글꼴을 미리 받는다(48) */",
      """/* v0.34(48): 이름표의 글자(거점 · 무장 · 세력 이름)에 쓰는 글꼴 조각을 미리 받고, 받고 나면 이름표를 다시 그린다.
   구글 글꼴은 한글을 백여 묶음으로 나눠 준다 — 이름표를 그릴 때 아직 받지 못한 묶음의 글자(강릉의 '릉')는 기기의 글꼴로 그려지고, 뒤에 받아도 다시 그리지 않았다 */
var FONT_W = { t: 0 };
function labelsRedraw() {
  if (typeof R3 === 'undefined' || !R3 || !R3.bases) return;
  R3.labelCache = {}; R3.bases.forEach(function (o) { o.sig = ''; }); for (var id in R3.units) R3.units[id].sig = ''; requestDraw();
}
function fontWarm() {
  if (!G || typeof document === 'undefined' || !document.fonts || !document.fonts.load) return;
  var seen = {}, txt = '';
  function add(s) { s = String(s || ''); for (var i = 0; i < s.length; i++) if (!seen[s[i]]) { seen[s[i]] = 1; txt += s[i]; } }
  G.bases.forEach(function (b) { add(b.n); }); G.officers.forEach(function (o) { add(o.n); }); G.factions.forEach(function (f) { add(f.name); });
  add('0123456789,여기군');
  try {
    Promise.all([document.fonts.load('900 15px "Noto Serif KR"', txt), document.fonts.load('600 15px "Noto Serif KR"', txt)]).then(labelsRedraw, function () { /* 인터넷이 없으면 기기의 글꼴 그대로 */ });
  } catch (e) { /* */ }
}
/* 판에 들어설 때: 이 판에 나오는 무장의 초상을 조금씩 받아 두고(한 번에 24장), 이름표에 쓰는 글자의 글꼴을 미리 받는다(48) */""")
g.rep("      if (b.owner >= 0 && !crowd) ls.push({ t: fmt(b.troops), px: 10.5, color: '#f6efdf' });",
      "      if (b.owner >= 0) ls.push({ t: fmt(b.troops), px: crowd ? 9.5 : 10.5, color: '#f6efdf' });      // v0.34(23): 부대가 곁에 서 있어도 병력은 적는다(성을 칠 때 성의 병력이 보이지 않았다)")
g.save()

# ================= core.js / data.js =================
c = F('src/core.js')
c.rep("function uTypeName(u) { return typeName(u.f, u.type); }",
      "function uTypeName(u) { return typeName(u.f, u.type); }\nfunction wpName(f, k) { return k === 'ram' ? typeName(f >= 0 ? f : G.player, 'ram') : WEAPON_NAMES[k]; }      // v0.34(34): 병기의 이름 — 벽력거를 연구한 세력의 충차는 '벽력거'")
c.rep("  if (T.weapon === 'ram') { if (b.w.ram < 1) return ERR('충차가 없습니다'); }", "  if (T.weapon === 'ram') { if (b.w.ram < 1) return ERR(josa(wpName(b.owner, 'ram'), '이가') + ' 없습니다'); }")
c.rep("if (cargo[k] > b.w[k]) return ERR(WEAPON_NAMES[k] + ' 재고가 부족합니다');", "if (cargo[k] > b.w[k]) return ERR(wpName(b.owner, k) + ' 재고가 부족합니다');")
# (17) 바람 없음: 미풍의 몫에서 떼어 낸다(바람 · 강풍의 몫은 그대로)
c.rep("o.str = r < P[0] ? 1 : (r < P[0] + P[1] ? 2 : 3);", "o.str = r < WX_K.calmP[s] ? 0 : (r < P[0] ? 1 : (r < P[0] + P[1] ? 2 : 3));      // v0.34(17): 0 = 바람 없음(미풍의 몫에서 떼어 낸다)")
c.rep("/* 턴 t 의 날씨 → { t, m 달, s 계절, rain, snow, dir 바람이 부는 쪽(0 ~ 5), str 세기(1 ~ 3) } */", "/* 턴 t 의 날씨 → { t, m 달, s 계절, rain, snow, dir 바람이 부는 쪽(0 ~ 5), str 세기(0 없음 · 1 ~ 3) } */")
c.rep("+ ' · ' + WIND_NAME[x.dir] + '(' + WIND_TO[x.dir] + '쪽으로) ' + WIND_STR[x.str]; }", "+ ' · ' + (x.str ? WIND_NAME[x.dir] + '(' + WIND_TO[x.dir] + '쪽으로) ' + WIND_STR[x.str] : WIND_STR[0]); }")
c.save()

d = F('src/data.js')
d.rep("var WIND_STR = ['', '미풍', '바람', '강풍'];", "var WIND_STR = ['바람 없음', '미풍', '바람', '강풍'];")
d.rep("windP: [[50, 35, 15], [60, 30, 10], [50, 35, 15], [45, 37, 18]],", "windP: [[50, 35, 15], [60, 30, 10], [50, 35, 15], [45, 37, 18]], calmP: [12, 15, 12, 8],      // calmP(v0.34): 바람이 없는 때의 몫(%) — 미풍의 몫 안에서")
d.rep("var SHARE_URL = 'https://aaronkyung-a11y.github.io/chunhado/';", "var FEEDBACK_URL = 'https://docs.google.com/forms/d/e/1FAIpQLScDCwaLuZ5m6TpVGFi9_PgMuohOMRTOMQyjCqONB5TcSc8UpA/viewform';      // v0.34(28): 의견 보내기(구글 설문 — 이름 · 메일을 묻지 않는다)\nvar SHARE_URL = 'https://aaronkyung-a11y.github.io/chunhado/';")
d.save()

# ================= ui_panels.js =================
u = F('src/ui_panels.js')

# ---- (25) 지금 할 일: 쉬는 무장이 있는 거점은 모두 ----
u.rep("""    var nb = 0, more = 0, lordLoc = off(F.lord).unit === null ? off(F.lord).loc : -1;""",
      """    var nb = 0, more = 0, plain = [], lordLoc = off(F.lord).unit === null ? off(F.lord).loc : -1;""")
u.rep("""      var a = baseAdvice(b, CS); if (!a) return;
      if (nb >= 5) { more++; return; }""",
      """      var a = baseAdvice(b, CS); if (!a) { var n0 = idleOfficers(b).length; if (n0) plain.push([b, n0]); return; }
      if (nb >= 6) { more++; return; }""")
u.rep("""    if (more) out.push({ ic: '+', t: '다른 거점 ' + more + '곳에도 쉬는 무장', s: '', go: ['list', 'city'], lb: '목록' });""",
      """    plain.forEach(function (x) {                                 // v0.34(25): 군사가 권할 것이 없는 거점도 쉬는 무장이 있으면 적는다(진류가 목록에 없었다) — 꼭 해야 할 일로는 세지 않는다
      if (nb >= 12) { more++; return; }
      nb++;
      out.push({ ic: String(x[1]), num: 1, t: x[0].n + ' — 쉬는 무장 ' + x[1] + '명', s: '군사가 권할 일은 없습니다', go: ['base', x[0].id], lb: '열기', info: 1 });
    });
    if (more) out.push({ ic: '+', t: '다른 거점 ' + more + '곳에도 쉬는 무장', s: '', go: ['list', 'city'], lb: '목록' });""")

# ---- (47) 인물의 말에서 게임 낱말을 뺀다 ----
u.rep("오늘은 응하지 않겠습니다. 다음 턴에 다시 권하시지요.'", "오늘은 응하지 않겠습니다. 다음 기회에 다시 권하시지요.'")
u.rep("오늘은 만나기 어렵겠습니다. 다음 턴에 찾아보시지요.'", "오늘은 만나기 어렵겠습니다. 다음 기회에 찾아보시지요.'")
u.rep("say: '행동력이 다했습니다. 턴을 넘기시지요.' }", "say: '오늘은 더 벌일 여력이 없습니다. 이쯤에서 쉬고 다음을 기약하시지요.' }")
u.rep("say: '할 일을 모두 마쳤습니다. 턴을 넘기시지요.' }", "say: '오늘 할 일은 다 했습니다. 다음을 기약하시지요.' }")

# ---- (10) 연구 창: 앞선 연구가 먼저일 때 ----
u.rep("""(why ? '<span class="bad">' + short(why) + '</span>' : '<b class="hi">연구</b>'));""",
      """(why ? '<span class="bad">' + (!T.cur && t.need && !T.done[t.need] ? techDef(t.need).n + ' 먼저' : short(why)) + '</span>' : '<b class="hi">연구</b>'));      // v0.34(10): '강노를' 처럼 잘리던 말""")

# ---- (11) 인연 맺기: 풀이를 짧게 ----
u.rep("""'<div class="dlg-b"><p class="note">금 ' + fmt(TIE_K.gold) + ' (' + b.n + ' 보유 ' + fmt(b.gold) + ') · 행동력 ' + TIE_K.ap + '. 맺으면 두 사람의 충성이 100이 되고, 같은 세력에 있는 동안 남의 등용에 응하지 않으며, 싸움터에서 곁에 있으면 서로 거듭니다. 의형제는 두 사람 모두 공적 ' + fmt(TIE_K.merit) + ' 이상(군주는 따지지 않습니다), 한 사람에 한 번입니다.</p><div class="rows">';""",
      """'<div class="dlg-b"><p class="note">금 ' + fmt(TIE_K.gold) + ' <small>(' + b.n + ' ' + fmt(b.gold) + ')</small> · 행동력 ' + TIE_K.ap + ' — 맺으면 <b>충성 100</b> · 싸움터에서 서로 거듭니다.</p>' +
        '<details class="more tiem"><summary>자세히</summary><ul class="rules"><li>같은 세력에 있는 동안 남의 등용에 응하지 않습니다.</li><li>의형제는 두 사람 모두 공적 ' + fmt(TIE_K.merit) + ' 이상(군주는 공적이 없어도 됩니다).</li><li>한 사람에 한 번입니다.</li></ul></details><div class="rows">';      // v0.34(11)""")

# ---- (7) 외교: 인재 탭의 단추 → 탭 줄 맨 끝의 [외교](누르면 외교 창이 열린다 — 내정 · 출진 · 인재 · 건설과 나란한 제 갈래) ----
u.rep(" + cmd('reward', '포상', '금 ' + COST.reward + ' · 행 ' + AP.reward) + cmd('dip', '외교', dipSub(), dipOffers().length > 0) + cmd('items',",
      " + cmd('reward', '포상', '금 ' + COST.reward + ' · 행 ' + AP.reward) + cmd('items',")
u.rep("""(st.tab === tabs[i][0] ? ' class="on"' : '') + '>' + tabs[i][1] + '</button>'; h += '</div>';""",
      """(st.tab === tabs[i][0] ? ' class="on"' : '') + '>' + tabs[i][1] + '</button>';
      h += '<button type="button" class="tdip' + (dipOffers().length ? ' new' : '') + '" data-a="dip" title="' + dipSub() + '">외교<i>›</i></button></div>';      // v0.34(7): 외교는 인재 탭의 단추에서 탭 줄로 — 누르면 외교 창""")
u.rep("'<h3>외교</h3><p>거점 창의 [인재] 탭 → <b>[외교]</b>.", "'<h3>외교</h3><p>거점 창의 탭 줄 맨 끝 <b>[외교]</b>(내정 · 출진 · 인재 · 건설 옆).")

# ---- (34) 벽력거를 연구한 세력의 충차는 '벽력거' ----
u.rep("/* ---------- 보급(v0.11): 수송대 t → 옆의 아군 부대 u ---------- */",
      "function ramN(f) { return wpName(f === undefined ? G.player : f, 'ram'); }      // v0.34(34)\n/* ---------- 보급(v0.11): 수송대 t → 옆의 아군 부대 u ---------- */")
u.rep("  if (t === 'workshop') return '충차 생산';", "  if (t === 'workshop') return ramN() + ' 생산';")
u.rep("  if (t === 'workshop') return '충차 생산은 그대로 · ' + free;", "  if (t === 'workshop') return ramN() + ' 생산은 그대로 · ' + free;")
u.rep("stable: '군마 생산', workshop: '충차 생산' }[t];", "stable: '군마 생산', workshop: ramN(b.owner) + ' 생산' }[t];")
u.rep("  if (c.ram) ws += '<span>' + ico('ram') + '충차 <b>' + c.ram + '</b></span>';", "  if (c.ram) ws += '<span>' + ico('ram') + ramN(t.f) + ' <b>' + c.ram + '</b></span>';")
u.rep("(b.w.ram ? '<span>' + ico('ram') + '충차 <b>' + b.w.ram + '</b></span>' : '') + '</div>';", "(b.w.ram ? '<span>' + ico('ram') + ramN(b.owner) + ' <b>' + b.w.ram + '</b></span>' : '') + '</div>';")
u.rep("['horse', '군마', 'stable'], ['ram', '충차', 'workshop']];", "['horse', '군마', 'stable'], ['ram', ramN(b.owner), 'workshop']];      // v0.34(34): 벽력거를 연구했으면 '벽력거'")
u.rep("' · 충차는 금 ' + COST.ram + '</p></div>';", "' · ' + josa(ramN(b.owner), '은는') + ' 금 ' + COST.ram + '</p></div>';")
u.rep("return k[0] === 'ram' ? '충차 1대 · 금 '", "return k[0] === 'ram' ? k[1] + ' 1대 · 금 '")
u.rep("'하나만 있으면 충차를 만들 수 있습니다.'", "'하나만 있으면 ' + josa(ramN(), '을를') + ' 만들 수 있습니다.'")
u.rep("(t === 'ram' ? '충차 ' + b.w.ram + '대' :", "(t === 'ram' ? ramN(b.owner) + ' ' + b.w.ram + '대' :")
u.rep("return toast(t === 'ram' ? '충차가 없습니다' :", "return toast(t === 'ram' ? josa(ramN(b.owner), '이가') + ' 없습니다' :")
u.rep("['horse', '군마', b.w.horse, 100], ['ram', '충차', b.w.ram, 1]];", "['horse', '군마', b.w.horse, 100], ['ram', ramN(b.owner), b.w.ram, 1]];")

# ---- (28) 의견 보내기 ----
u.rep("function shareGame() { showShare(); }",
      """function shareGame() { showShare(); }
/* v0.34(28) 의견 보내기: 구글 설문을 새 창으로 연다. 버전과 판(시대 · 세력 · 날짜 · 난이도 · 여는 곳)만 미리 적어 보낸다 — 이름 · 메일 · 기기 정보는 넣지 않는다.
   아티팩트 안에서는 window.open 이 막혀 있어 <a> 로 연다 */
function feedbackUrl() {
  var info = '제목 화면';
  try { if (G) info = [G.scen + '년 시대', facName(G.player) + '군', dateStr(), diffOf().name].join(' · '); } catch (e) { /* */ }
  try { info += ' · ' + (onAppUrl() ? (inAppMode() ? '앱' : '웹') : '아티팩트'); } catch (e) { /* */ }
  return FEEDBACK_URL + '?usp=pp_url&entry.734589774=' + encodeURIComponent(GAME_VERSION) + '&entry.1506956025=' + encodeURIComponent(info);
}
function feedbackBtn() { return '<a class="cmd fbk" href="' + feedbackUrl() + '" target="_blank" rel="noopener"><b>의견 보내기</b><small>구글 설문 · 새 창</small></a>'; }""")
u.rep("""<button class="cmd" type="button" data-a="diag"><b>화면 진단</b><small>해상도 · 속도</small></button>' +""",
      """<button class="cmd" type="button" data-a="diag"><b>화면 진단</b><small>해상도 · 속도</small></button>' + feedbackBtn() +""")

# ---- (17) 바람: 풍향계 ----
u.rep("""function wxArrow(x) {                                          // 바람이 부는 쪽을 가리키는 화살표(세기만큼 굵다)
  return '<svg class="wx-a" viewBox="-12 -12 24 24" width="18" height="18" style="transform:rotate(' + WIND_ANG[x.dir] + 'deg)" aria-hidden="true"><path d="M-9 0H7M2 -5L8 0L2 5" fill="none" stroke="currentColor" stroke-width="' + (1.6 + x.str * 0.7).toFixed(1) + '" stroke-linecap="round" stroke-linejoin="round"/></svg>';
}
function wxChip(x) { return '<b>' + SEASONS[x.s] + '</b><span class="wx-w">' + (x.snow ? '눈' : (x.rain ? '비' : '맑음')) + '</span>' + wxArrow(x) + '<span class="wx-s">' + WIND_STR[x.str] + '</span>'; }""",
      """/* v0.34(17) 풍향계: 살이 바람이 부는 쪽을 가리키고, 꼬리의 깃이 세기(하나 미풍 · 둘 바람 · 셋 강풍). 바람이 없으면 살 없이 점선 고리.
   글자('미풍 · 강풍')는 적지 않는다 — 표를 누르면 풀이가 나온다. data-w 세기 · data-ang 살의 각도(시험이 읽는다) */
function wxArrow(x) {
  var g = '<path d="M0 2V10.5M-4 10.5H4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" opacity=".5"/>';      // 받침대
  if (!x.str) g += '<circle r="6.2" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="2.4 2.6" opacity=".75"/>';
  else {
    var p = 'M-9.5 0H6';
    for (var i = 0; i < x.str; i++) { var bx = (-9.5 + i * 3.1).toFixed(1); p += 'M' + bx + ' 0l-2.6 -3.6M' + bx + ' 0l-2.6 3.6'; }
    g += '<g transform="rotate(' + WIND_ANG[x.dir] + ')"><path d="' + p + '" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M4.5 -4.2L11 0L4.5 4.2Z" fill="currentColor"/></g>';
  }
  return '<svg class="wx-a" data-w="' + WIND_STR[x.str] + '" data-ang="' + (x.str ? WIND_ANG[x.dir] : '') + '" viewBox="-12.5 -12.5 25 25" width="24" height="24" aria-hidden="true">' + g + '<circle r="1.7" fill="currentColor"/></svg>';
}
function wxWind(x) { return x.str ? WIND_NAME[x.dir] + ' · ' + WIND_STR[x.str] : WIND_STR[0]; }
function wxChip(x) { return '<b>' + SEASONS[x.s] + '</b><span class="wx-w">' + (x.snow ? '눈' : (x.rain ? '비' : '맑음')) + '</span>' + wxArrow(x); }""")
u.rep("      var lean = [1, -1, 0.5, -0.5, 0.5, -0.5][x.dir] * (6 + x.str * 6);", "      var lean = x.str ? [1, -1, 0.5, -0.5, 0.5, -0.5][x.dir] * (6 + x.str * 6) : 0;      // 바람이 없으면 곧게 내린다")
u.rep("""  L.push('바람을 <b>등지고</b> 지르는 화계(' + WIND_TO[x.dir] + '쪽에 선 적에게)는 성공률 +' + k + ', 바람을 안고 지르면 −' + k + '.');""",
      """  if (!x.str) L.push('<b>바람 없음</b> — 불이 바람을 타고 번지지 않습니다. 화계에 바람의 덕도 탓도 없습니다.');
  else L.push('바람을 <b>등지고</b> 지르는 화계(' + WIND_TO[x.dir] + '쪽에 선 적에게)는 성공률 +' + k + ', 바람을 안고 지르면 −' + k + '.');""")
u.rep("""<span class="wx-t">' + dateStr() + '<br>' + WIND_NAME[x.dir] + ' — ' + WIND_TO[x.dir] + '쪽으로 붑니다</span></div>' +""",
      """<span class="wx-t">' + dateStr() + '<br><b>' + wxWind(x) + '</b>' + (x.str ? ' — ' + WIND_TO[x.dir] + '쪽으로 붑니다' : '') + '</span></div>' +""")
u.rep("""<span class="wx-t">' + WIND_NAME[n.dir] + (n.s !== x.s ? ' — <b>' + SEASONS[n.s] + '이 옵니다</b>' : '') + '</span></div>' +
        '<p class="note">날씨는 온 천하에 같고 열흘마다 바뀝니다. 바람의 쪽은 30일, 세기는 20일쯤 이어집니다.</p></div>' +""",
      """<span class="wx-t">' + wxWind(n) + (n.s !== x.s ? ' — <b>' + SEASONS[n.s] + '이 옵니다</b>' : '') + '</span></div>' +
        '<p class="note"><b>풍향계</b> — 살이 바람이 <b>부는 쪽</b>을 가리키고, 꼬리의 깃이 많을수록 셉니다(하나 미풍 · 둘 바람 · 셋 강풍). 점선 고리는 바람 없음.</p>' +
        '<p class="note">날씨는 온 천하에 같고 열흘마다 바뀝니다. 바람의 쪽은 30일, 세기는 20일쯤 이어집니다.</p></div>' +""")

# ---- (46) 끊기면 안 되는 짝을 묶는다 ----
u.rep("""'<em class="pc">' + pcG(od.ok) + '</em> · 기력 ' + tac.cost));""", """'<em class="pc">' + pcG(od.ok) + '</em> <span class="nb">· 기력 ' + tac.cost + '</span>'));""")
u.rep("""'응할 확률 <em class="pc">' + pcT(challengeChance(u, t.u)) + '</em> · 무력 ' + chW), ok:""", """'<span class="nb">응할 확률</span> <em class="pc nb">' + pcT(challengeChance(u, t.u)) + '</em> <span class="nb">· 무력 ' + chW + '</span>'), ok:""")
u.rep("""'응할 확률 <em class="pc">' + pcT(debateChance(u, t.u)) + '</em> · 지력 ' + dbI), ok:""", """'<span class="nb">응할 확률</span> <em class="pc nb">' + pcT(debateChance(u, t.u)) + '</em> <span class="nb">· 지력 ' + dbI + '</span>'), ok:""")
u.rep("""'</em>' + advMark(ployAdvice(u, pl, t)) + ' · 기력 ' + pl.cost + (pl.id === 'fire' ? wxFireNote(u, t.u) : '')""", """'</em>' + advMark(ployAdvice(u, pl, t)) + ' <span class="nb">· 기력 ' + pl.cost + '</span>' + (pl.id === 'fire' ? wxFireNote(u, t.u) : '')""")
u.rep("""  return (e.fine ? ODDS_W : ODDS_WC)[lv] + '<i class="odg lv' + lv + (e.fine ? '' : ' dim') + '">' + g + '</i>';""",
      """  return '<span class="nb">' + (e.fine ? ODDS_W : ODDS_WC)[lv] + '</span><i class="odg lv' + lv + (e.fine ? '' : ' dim') + '">' + g + '</i>';      // v0.34(46): '매우 낮 / 음' 으로 끊기지 않게(눈금은 다음 줄로 내려갈 수 있다)""")
u.rep("""(a.fx ? '<small class="fx">' + a.fx + '</small>' : '')""", """(a.fx ? '<small class="fx">' + nbDots(a.fx) + '</small>' : '')""")
u.rep("function pcT(p) { return UI.pct ? p + '%' : oddsWord(p); }",
      """function pcT(p) { return UI.pct ? p + '%' : oddsWord(p); }
function nbDots(t) { return String(t).split(' · ').map(function (x, i) { return '<span class="nb">' + (i ? '· ' : '') + x + '</span>'; }).join(' '); }      // v0.34(46): 'A · B' 를 마디마다 묶는다 — 줄은 마디 사이에서만 바뀐다""")
u.rep("""'</em> · 곁의 아군 ' + calmList(x).length + '부대 · 기력 ' + PLOYS[4].cost + '</small></button>' : '') +""",
      """'</em> <span class="nb">· 곁의 아군 ' + calmList(x).length + '부대</span> <span class="nb">· 기력 ' + PLOYS[4].cost + '</span></small></button>' : '') +""")
u.save()

# ================= style.css =================
s = F('src/style.css')
s.rep("* { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }",
      """* { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
/* v0.34(46): 한국어는 낱말 사이에서만 줄을 바꾼다('기 / 력 10' · '매우 낮 / 음' 처럼 끊기던 것). 한 낱말이 칸보다 길면 그때만 끊는다 */
html, body, button, input, textarea { word-break: keep-all; overflow-wrap: break-word; }
.nb, .wxn { white-space: nowrap; }""")
s.rep(".act small.fx { display: block; color: var(--ink-2); font-size: 11px; font-weight: 700; line-height: 1.25; }",
      ".act small.fx { display: block; color: var(--ink-2); font-size: 11px; font-weight: 700; line-height: 1.25; padding: 0 2px; }")
s.rep(".ins a.cmd { display: flex; flex-direction: column; align-items: center; justify-content: center; text-decoration: none; color: var(--ink); }",
      ".ins a.cmd, a.cmd { display: flex; flex-direction: column; align-items: center; justify-content: center; text-decoration: none; color: var(--ink); }\na.cmd.pri { color: var(--seal-ink); }\ndetails.more.tiem { margin: -2px 0 8px; border-top: 0; } details.more.tiem > summary { padding: 2px 0 4px; font-size: 12.5px; }\n.tabs button.tdip { color: var(--ink-2); } .tabs button.tdip i { font-style: normal; font-weight: 800; margin-left: 1px; color: var(--seal); }\n.tabs button.tdip.new::before { content: ''; position: absolute; top: 6px; right: 8%; width: 7px; height: 7px; border-radius: 50%; background: var(--seal); }")
s.rep("#wx .wx-a, .wx-big .wx-a { flex: none; }", "#wx .wx-a, .wx-big .wx-a { flex: none; margin: 0 -1px 0 1px; }")
s.save()
print('s2 ok')
