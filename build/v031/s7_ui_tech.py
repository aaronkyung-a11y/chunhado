# -*- coding: utf-8 -*-
"""v0.31 화면 ③ — 기술 연구(32) · 병종의 이름과 모습 · 도움말.
   거점 창 [내정] 탭의 [연구] · 연구한 세력의 부대는 이름(강노병 · 철기병 …)과 병사 그림이 바뀐다 · 벽력거가 두 칸 밖에서 칠 때의 예상 내구 피해."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
# ---- 거점 창 [내정] 탭
u.rep("""cmd('trade', '거래', '행 ' + AP.trade, false, !hasFac(b, 'market')) + '</div>';""",
      """cmd('trade', '거래', '행 ' + AP.trade, false, !hasFac(b, 'market')) + cmd('tech', '연구', techSub(), false, false) + '</div>';      // v0.31""")
u.rep("""dip: function () { flowDip(B()); }, items: function () { flowItems(); },""",
      """dip: function () { flowDip(B()); }, items: function () { flowItems(); }, tech: function () { flowTech(B()); },""")
u.rep("""/* ---------- 시설 ---------- */
function flowDevelop(b, pi) {""",
      """/* ---------- v0.31 기술 연구 ---------- */
function techSub() {
  var T = techOf(G.player), n = TECHS.filter(function (t) { return !T.done[t.id]; }).length;
  return T.cur ? techDef(T.cur.id).n + ' · ' + days(T.cur.left) + ' 남음' : (n ? '상위 병종 · ' + n + '가지' : '모두 마쳤습니다');
}
function flowTech(b) {
  var me = G.player;
  function short(why) { return why.replace(/ \\(\\d+ 필요\\)/, '').replace('가 끝나야 합니다', ' 중').replace('다른 연구(', '').replace(')', '').replace(' 연구해야 합니다', '').replace('먼저 ', '').replace(/[이가] 있는 도시에서 시작합니다/, ' 필요'); }
  showDialog({
    render: function () {
      var T = techOf(me), h = dlgHead('기술 연구 — ' + b.n) + '<div class="dlg-b"><p class="note">한 번에 하나씩 연구합니다. 마치면 우리 세력의 그 병종이 <b>모두</b> 바뀝니다(이름 · 모습 · 능력). 금은 ' + b.n + '에서 나갑니다(보유 ' + fmt(b.gold) + ') · 행동력 ' + AP.develop + ' (지금 ' + G.factions[me].ap + ')' + (T.cur ? '<br><b>' + techDef(T.cur.id).n + '</b> 연구 중 — ' + days(T.cur.left) + ' 남았습니다.' : '') + '</p><div class="rows">';
      TECHS.forEach(function (t) {
        var done = !!T.done[t.id], cur = !!T.cur && T.cur.id === t.id, why = (done || cur) ? '' : techErr(me, t.id, b);
        var rt = done ? '<span class="ok">마침</span>' : (cur ? '<b>' + days(T.cur.left) + '</b> 남음' : (why ? '<span class="bad">' + short(why) + '</span>' : '<b class="hi">연구</b>'));
        h += '<button class="row tcr' + (done ? ' dim' : '') + (cur ? ' sel' : '') + '" type="button" data-a="t" data-v="' + t.id + '">' + thumb('u_' + t.type) + '<span class="mid"><span class="nm">' + t.n + ' <small>' + UNIT_TYPES[t.type].name + ' → <b>' + t.unit + '</b></small></span><span class="ds">' + t.desc + '</span><span class="ds tcc">금 ' + fmt(t.gold) + ' · ' + days(t.turns) + ' · ' + FAC[t.fac].name + (t.need ? ' · ' + techDef(t.need).n + ' 다음' : '') + '</span></span><span class="rt">' + rt + '</span></button>';
      });
      return h + '</div></div>';
    },
    on: { t: function (el) {
      var id = el.getAttribute('data-v'), T = techOf(me), t = techDef(id);
      if (T.done[id]) return toast(t.n + ' — 이미 마친 연구입니다');
      var r = cmdResearch(b, id); if (!r.ok) return toast(r.msg);
      sfx('ui'); sfx('good'); toast(t.n + ' 연구를 시작했습니다 — ' + days(r.turns) + ' 뒤에 마칩니다 (' + UNIT_TYPES[t.type].name + ' → ' + t.unit + ')', 3600);
      refreshDialog(); refreshSheet(); refreshHud(); saveGame();
    } }
  });
}
/* ---------- 시설 ---------- */
function flowDevelop(b, pi) {""")
# ---- 병종의 이름: 부대를 가리키는 곳은 uTypeName, 출진 창(내 세력)은 typeName
n1 = len(re.findall(r"UNIT_TYPES\[(un|u|d|o|t\.u|first)\.type\]\.name", u.s))
assert n1 == 11, n1
u.s = re.sub(r"UNIT_TYPES\[(un|u|d|o|t\.u|first)\.type\]\.name", r"uTypeName(\1)", u.s)
u.rep("""UNIT_TYPES[st.type].name""", """typeName(G.player, st.type)""", 2)
u.rep("""<div class="sh-sub">' + T.name + (APT_IDX[x.type] !== undefined""", """<div class="sh-sub">' + uTypeName(x) + (APT_IDX[x.type] !== undefined""")
u.rep("""thumb(UKEY[t]) + '<b>' + T.name + '</b><small>' + (t === 'sword'""", """thumb(UKEY[t]) + '<b>' + typeName(G.player, t) + '</b><small>' + (t === 'sword'""")
# ---- 벽력거: 두 칸 밖에서 칠 때의 예상 내구 피해
u.rep("""troopFactor(u.troops) * T.vsBase)), d: durDmgUB(u) };""",
      """troopFactor(u.troops) * T.vsBase)), d: Math.round(durDmgUB(u) * ((u.type === 'ram' && hdist(u.c, u.r, b.c, b.r) > 1) ? TECH_K.trebMul : 1)) };      // v0.31: 벽력거가 두 칸 밖에서 칠 때""")
# ---- 도움말
u.rep("""  '<h3>외교</h3><p>거점 창의 [인재] 탭 → <b>[외교]</b>.""",
      """  '<p><b>싸움터의 설전</b>(v0.31) — 옆의 적 부대를 누르고 <b>설전</b>을 누르면 두 부대에서 지력이 가장 높은 사람끼리 겨룹니다(기력 ' + TALK_K.ask + ' · 응할 확률 = ' + TALK_K.accBase + ' + (상대 지력 − 내 지력) × ' + TALK_K.accK + '). 이기면 상대 부대 기력 -' + TALK_K.morLose + '(말문을 막으면 -' + TALK_K.koMor + ')에 ' + TALK_K.conf + '% 로 혼란, 지면 내 부대가 그만큼 잃습니다. 병력은 줄지 않습니다. AI 도 지력이 ' + TALK_K.aiMinInt + ' 이상이고 상대보다 ' + TALK_K.aiLead + ' 넘게 높을 때 걸어옵니다 — 내 차례에 답합니다.</p>' +
  '<p><b>붙잡기</b>(v0.31) — 다른 세력이 우리 무장을 등용하는 데 성공해도 바로 떠나지 않습니다. 내 차례에 <b>군사</b>(없으면 그 성의 지력이 가장 높은 무장)가 권하러 온 사람과 설전을 벌여, 이기면 남습니다(충성 +' + TALK_K.holdLoy + '). 지거나 비기거나 보내 주면 떠납니다. 붙잡을 사람이 없으면 전처럼 바로 떠납니다. <b>포로</b>는 포로 창의 [등용] → 보낼 사람 → [설전]으로 설득할 수 있습니다.</p>' +
  '<h3>보물과 명마</h3><p>천하에 ' + ITEMS.length + '가지가 있습니다. <b>무기</b>는 무력, <b>서책</b>은 지력 · 통솔 · 정치, <b>옥새</b>는 매력을 올리고(100을 넘을 수 있습니다), <b>명마</b>를 가진 사람은 부대가 궤멸하거나 성이 떨어져도 사로잡히지 않습니다(달아날 우리 거점이 있을 때). 한 사람이 갈래마다 하나씩 가집니다.</p>' +
  '<p>시대마다 그 물건을 쥐고 있던 사람이 가지고 시작하고, 주인이 없는 것은 어느 도시에 숨어 있습니다 — 그 도시에서 <b>탐색</b>하면 ' + ITEM_K.find + '% 로 찾습니다(안력은 두 배 · 숨은 인재를 만나지 못했을 때). 보물을 가진 적장을 <b>사로잡으면</b> 보물고로 들어오고, 무장이 세상을 떠나면 제 세력의 보물고로(군주의 것은 뒤를 잇는 사람에게) 갑니다. 거점 창 [인재] 탭의 <b>[보물]</b> 또는 무장 카드에서 <b>하사</b>(충성 +' + ITEM_K.give + ')하고 <b>회수</b>(충성 −' + ITEM_K.take + ')합니다 — 행동력 ' + AP.reward + '.</p>' +
  '<h3>결혼과 의형제</h3><p>같은 성에 머무는 우리 무장 둘을 맺어 줍니다 — 무장 카드의 <b>[인연 맺기]</b>(금 ' + TIE_K.gold + ' · 행동력 ' + TIE_K.ap + '). <b>의형제</b>는 두 사람 모두 공적 ' + TIE_K.merit + ' 이상(군주는 따지지 않습니다)이고 한 사람에 한 번, <b>혼인</b>은 배우자가 없는 남녀(' + TIE_K.age + '세부터)가 맺습니다. 혈연끼리는 맺지 않습니다.</p>' +
  '<ul><li>맺으면 두 사람의 충성이 100이 되고, 같은 세력에 있는 동안 100에 머물며 남의 등용에 응하지 않습니다. <b>군주와 맺으면 인연</b>이 됩니다.</li>' +
  '<li><b>곁에서 거듦</b> — 내가 치는 적 부대를 칠 수 있는 자리에 의형제 · 부부의 부대가 있으면 한 번 거듭니다(그 부대 통상 공격의 ' + TIE_K.sup + '배, 반격 없음 · 행동을 쓰지 않습니다). 관우와 장비 같은 <b>역사의 의형제 · 부부</b>도 거듭니다. 혼란 · 위보에 걸린 부대와 수송대는 거들지 못합니다.</li>' +
  '<li><b>부부의 아이</b> — 수명을 켠 판에서, 해마다 ' + TIE_K.wedP + '% 로 아이가 태어납니다(아내가 ' + TIE_K.wifeMax + '세까지 · 맺지 않은 무장은 ' + BIRTH.p + '%). 아이는 두 사람의 능력을 함께 닮고 ' + BIRTH.grow + '년 뒤 장성합니다.</li></ul>' +
  '<h3>기술 연구</h3><p>거점 창 [내정] 탭의 <b>[연구]</b>. 세력마다 한 번에 하나씩 연구하고(금 · 행동력 ' + AP.develop + ' · 그 시설이 있는 도시에서 시작), 마치면 그 세력의 그 병종이 모두 바뀝니다 — 이름과 모습도 달라집니다. AI 세력도 연구합니다.</p><ul>' +
  TECHS.map(function (t) { return '<li><b>' + t.n + '</b> (' + UNIT_TYPES[t.type].name + ' → ' + t.unit + ') — ' + t.desc + ' · 금 ' + t.gold + ' · ' + (t.turns * 10) + '일 · ' + FAC[t.fac].name + (t.need ? ' · ' + techDef(t.need).n + ' 다음' : '') + '</li>'; }).join('') + '</ul>' +
  '<h3>외교</h3><p>거점 창의 [인재] 탭 → <b>[외교]</b>.""")
u.rep("""  '<li>AI 세력이 달이 바뀔 때 <b>정전 · 동맹을 청해 오기도</b> 합니다""",
      """  '<li><b>항복 권고</b>(v0.31 · 행동력 ' + AP.treaty + ') — 도시가 하나만 남고 우리 병력이 그 ' + YIELD_K.ratio + '배 이상인 이웃 세력에게 권합니다. 받아들일 확률 = ' + YIELD_K.base + ' + (힘의 비 − ' + YIELD_K.ratio + ') × ' + YIELD_K.perRatio + '(+' + YIELD_K.powHi + '까지) + 사신의 매력이 70을 넘는 만큼 × ' + YIELD_K.envoyK + ', ' + YIELD_K.hi + '%까지. ' + YIELD_K.talkMin + '% 부터 설전으로 담판할 수 있습니다. 받아들이면 그 세력의 거점 · 부대 · 무장(군주 포함)이 모두 우리 것이 되고, 물리치면 우호 −' + YIELD_K.refuse + ', ' + (YIELD_K.cool * 10) + '일 뒤에 다시 권할 수 있습니다. AI 세력은 항복을 권하지 않습니다.</li>' +
  '<li>AI 세력이 달이 바뀔 때 <b>정전 · 동맹을 청해 오기도</b> 합니다""")
u.save()

# ---- 병사 그림: 연구한 세력의 병종은 제 그림으로(그림이 없으면 본래 병종의 것)
g = F('src/ui3d.js')
g.rep("""  var type = u.type, name = SOLDIERS[type] ? type : 'sword', n = solCount(type, u.troops),""",
      """  var type = u.type, tkS = typeof techTop === 'function' ? techTop(u.f, type) : null /* v0.31: 기술 연구로 바뀐 병종의 그림 */, name = (tkS && SOLDIERS[tkS.sol]) ? tkS.sol : (SOLDIERS[type] ? type : 'sword'), n = solCount(type, u.troops),""")
g.save()

s = F('src/style.css')
s.s += """
/* v0.31 기술 연구 */
.row.tcr .nm small { font-weight: 400; color: #6a5f52; margin-left: 4px; }
.row.tcr .ds.tcc { color: #8a7f70; font-size: 11.5px; }
.row.tcr .rt { min-width: 64px; text-align: right; }
"""
s.save()
print('s7_ui_tech ok')
