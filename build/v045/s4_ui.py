# -*- coding: utf-8 -*-
"""v0.45(95 · 103) 화면: 출진 때 배 고르기 · 공방에서 배 만들기 · 수군 적성 · 물 위의 땅 풀이 · 전법 목록 · 결과의 말 · 도움말"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js'); d.rep("GAME_VERSION = 'v0.44'", "GAME_VERSION = 'v0.45'"); d.save()
u = F('src/ui_panels.js')
# 그림 딱지
u.rep("  ram: '<svg viewBox=\"0 0 16 16\">", "  s1: '<svg viewBox=\"0 0 16 16\"><path d=\"M1.6 8.6h12.8c-.8 2.6-2.6 4-5 4H6.400c-2.400 0-4-1.400-4.800-4z\" fill=\"#b9a37c\" stroke=\"#1b1a18\"/><path d=\"M5 8.600l-2 4.800M8 8.600l-2 4.800M11 8.600l-2 4.800\" stroke=\"#4a4037\"/></svg>',\n  s2: '<svg viewBox=\"0 0 16 16\"><path d=\"M1.400 9h11.600l1.800 1c-1 2.200-2.800 3.400-5.200 3.400H6c-2.400 0-4-1.600-4.600-4.400z\" fill=\"#a8946c\" stroke=\"#1b1a18\"/><path d=\"M3 9V6.400l2-1.600h5.400L12.600 7v2z\" fill=\"#d3ccba\" stroke=\"#1b1a18\"/></svg>',\n  s3: '<svg viewBox=\"0 0 16 16\"><path d=\"M1.200 10h13.600c-.6 2.600-2.200 4-4.600 4H5.800c-2.400 0-4-1.400-4.600-4z\" fill=\"#a8946c\" stroke=\"#1b1a18\"/><path d=\"M3 10V7.400h10V10M4.400 7.400V5h7.200v2.400M5 5l3-2.400L11 5z\" fill=\"#d3ccba\" stroke=\"#1b1a18\"/><path d=\"M8 2.600V1l2.400.7\" fill=\"#b5332a\" stroke=\"#b5332a\" stroke-width=\".7\"/></svg>',\n  ram: '<svg viewBox=\"0 0 16 16\">")
# 적성: 여섯째 = 수군
u.rep("  return s + '</span>';\n}\nfunction facChip", "  var nv = navApt(o); s += '<span' + (on === 5 ? ' class=\"on\"' : '') + '><i>수</i><b class=\"' + nv + '\">' + nv + '</b></span>';      // v0.45 수군\n  return s + '</span>';\n}\nfunction facChip")
u.rep("  for (i = 0; i < 5; i++) a += '<div class=\"' + o.apt.charAt(i) + '\">' + apt[i] + '<b>' + o.apt.charAt(i) + '</b></div>';\n", "  for (i = 0; i < 5; i++) a += '<div class=\"' + o.apt.charAt(i) + '\">' + apt[i] + '<b>' + o.apt.charAt(i) + '</b></div>';\n  a += '<div class=\"' + navApt(o) + '\">수군<b>' + navApt(o) + '</b></div>';      // v0.45\n")
# 땅 풀이
u.rep("  toast(TERRAIN_NAME[tt] + (isRoad(c, r) && tt !== 'w' ? ' (길)' : (isRoad(c, r) ? ' (나루)' : '')) + (tt === 'm' || tt === 's' || tt === 'x' ? '' : ' · 높이 ' + elevOf(c, r))", "  if (wet(c, r)) return toast(waterName(K(c, r)) + (isRoad(c, r) ? ' (나루)' : '') + ' — ' + TERRAIN_DESC.w, 2600);      // v0.45\n  if (tt === 's') return toast('먼바다 — 뭍에서 ' + NAVY_K.coast + '칸 넘게 떨어진 바다로는 나갈 수 없습니다', 2200);\n  toast(TERRAIN_NAME[tt] + (isRoad(c, r) && tt !== 'w' ? ' (길)' : (isRoad(c, r) ? ' (나루)' : '')) + (tt === 'm' || tt === 's' || tt === 'x' ? '' : ' · 높이 ' + elevOf(c, r))")
u.rep("nm = b ? b.n : TERRAIN_NAME[terr(c, r)], turns = marchTurns(u, path)", "nm = b ? b.n : (wet(c, r) ? waterName(k) : TERRAIN_NAME[terr(c, r)]), turns = marchTurns(u, path)")
u.rep("return b ? b.n : TERRAIN_NAME[terr(c, r)]; }", "return b ? b.n : (WTR[k] ? waterName(k) : TERRAIN_NAME[terr(c, r)]); }")
u.rep("  return isRoad(c, r) ? (t === 'w' ? '나루' : '길') : TERRAIN_NAME[t];", "  if (WTR[k]) return waterName(k) + ' — 배로 나섭니다';                  // v0.45\n  return isRoad(c, r) ? (t === 'w' ? '나루' : '길') : TERRAIN_NAME[t];")
u.rep("w: '공격 −30% · 받는 피해 +20%' };", "w: '' };")
u.rep("  var t = terr(u.c, u.r), cav = UNIT_TYPES[u.type].cls === 'horse', tx = TERRAIN_SHORT[t] || '';\n", """  if (afloat(u)) {                                                     // v0.45: 배를 타고 있다
    var sh = shipOf(u), nv = uNav(u);
    return '<div class="terrl"><i class="tmk">水</i><b>' + waterName(K(u.c, u.r)) + '</b> · <b>' + (u.type === 'trans' ? '짐배' : sh.name) + '</b><span>수군 적성 <b class="nv ' + nv + '">' + nv + '</b>' + (sh.range > 1 && u.type !== 'trans' ? ' · 두 칸까지 쏨' : '') + '</span></div>';
  }
  var t = terr(u.c, u.r), cav = UNIT_TYPES[u.type].cls === 'horse', tx = TERRAIN_SHORT[t] || '';
""")
u.rep("+ (tx ? '<span>' + tx + '</span>' : '') + '</div>';\n}", "+ (tx ? '<span>' + tx + '</span>' : '') + (u.ship && u.ship !== 's1' ? '<span>' + ico(u.ship) + SHIPS[u.ship].name + ' 싣고 감</span>' : '') + '</div>';\n}")
u.rep("  var T = UNIT_TYPES[u.type];\n  return { t: Math.min(b.troops, Math.round(620 * Math.pow(uAtk(u) / baseDefVal(b), 0.9) * troopFactor(u.troops) * T.vsBase)),", "  return { t: Math.min(b.troops, Math.round(620 * Math.pow(uAtk(u) / baseDefVal(b), 0.9) * troopFactor(u.troops) * uBody(u, 'vsBase'))),")
# 전법 목록
u.rep("    var all = TACTICS[u.type] || [], can = tacticList(u);\n    for (i = 0; i < all.length; i++) {\n      var tac = all[i],", "    var all = tacAll(u), can = tacticList(u);\n    for (i = 0; i < all.length; i++) {\n      var tac = all[i],")
u.rep("      var sub = !have ? '적성 ' + tac.need + ' 필요' :", "      var sub = !have ? tacWhy(u, tac) :")
u.rep("(have ? '' : ' · 적성 ' + tac.need + ' 필요') + '</span></div>' +", "(have ? '' : ' · ' + tacWhy(u, tac)) + '</span></div>' +")
u.rep("function pctTxt(m) {", """function tacAll(u) { return TACTICS[afloat(u) && u.type !== 'trans' ? 'ship' : u.type] || []; }      // v0.45: 배를 탔으면 배의 전법
function tacWhy(u, tac) { return tac.ship && tac.ship.indexOf(shipKey(u)) < 0 ? tac.ship.map(function (k) { return SHIPS[k].name; }).join(' · ') + '만' : (afloat(u) ? '수군 ' : '적성 ') + tac.need + ' 필요'; }
function pctTxt(m) {""")
u.rep("      var all = TACTICS[u.type] || [], can = tacticList(u), od = tacticOdds(u, d)", "      var all = tacAll(u), can = tacticList(u), od = tacticOdds(u, d)")
u.rep("'</b> ' + uTypeName(u) + ' 적성 ' + uApt(u) + ' · 무력 '", "'</b> ' + aptWord(u) + ' ' + uApt(u) + ' · 무력 '")
u.rep("'</b> ' + uTypeName(d) + ' 적성 ' + uApt(d) + ' · 통솔 ' + uLdr(d) + ' · 지력 '", "'</b> ' + aptWord(d) + ' ' + uApt(d) + ' · 통솔 ' + uLdr(d) + ' · 지력 '")
u.rep("function pctTxt(m) {", "function aptWord(u) { return afloat(u) ? (u.type === 'trans' ? '짐배' : shipOf(u).name) + ' · 수군' : uTypeName(u) + ' 적성'; }\nfunction pctTxt(m) {")
u.rep("uTypeName(x) + (APT_IDX[x.type] !== undefined ? ' 적성 ' + uApt(x) : '') + (stChips(x)", "uTypeName(x) + (APT_IDX[x.type] !== undefined ? (afloat(x) ? ' · 배 위(수군 ' + uApt(x) + ')' : ' 적성 ' + uApt(x)) : '') + (stChips(x)")
u.rep("h += '<span>적성 <b>' + uApt(x) + '</b>'", "h += '<span>' + (afloat(x) ? '수군 ' : '적성 ') + '<b>' + uApt(x) + '</b>'")
# 거점 창의 재고
u.rep("(b.w.ram ? '<span>' + ico('ram') + ramN(b.owner) + ' <b>' + b.w.ram + '</b></span>' : '') + '</div>';\n      var govLine", "(b.w.ram ? '<span>' + ico('ram') + ramN(b.owner) + ' <b>' + b.w.ram + '</b></span>' : '') + ['s2', 's3'].map(function (k) { return shipN(b, k) ? '<span>' + ico(k) + SHIPS[k].name + ' <b>' + b.w[k] + '</b></span>' : ''; }).join('') + '</div>';\n      var govLine")
# 만들기
u.rep("['ram', ramN(b.owner), 'workshop']];      // v0.34(34)", "['ram', ramN(b.owner), 'workshop']].concat(isPort(b) ? [['s2', '몽충', 'workshop'], ['s3', '누선', 'workshop']] : []);      // v0.45: 나루가 있는 도시에서는 배도 · v0.34(34)")
u.rep("(ok ? '재고 ' + fmt(b.w[kinds[i][0]]) : FAC[kinds[i][2]].name + ' 필요')", "(ok ? '재고 ' + fmt(b.w[kinds[i][0]] || 0) : FAC[kinds[i][2]].name + ' 필요')")
u.rep("<p class=\"note\">금 ' + COST.produce + ' · ' + josa(ramN(b.owner), '은는') + ' 금 ' + COST.ram + '</p></div>';", "<p class=\"note\">금 ' + COST.produce + ' · ' + josa(ramN(b.owner), '은는') + ' 금 ' + COST.ram + (isPort(b) ? ' · 몽충은 금 ' + COST.s2 + ' · 누선은 금 ' + COST.s3 + '</p><p class=\"note\"><b>몽충</b> — ' + SHIPS.s2.desc + '.<br><b>누선</b> — ' + SHIPS.s3.desc + '.<br>한 척이 한 부대를 태웁니다(배 한 무리). 배가 없는 부대는 물에서 <b>주가</b>(작은 배)를 탑니다.' : '') + '</p></div>';")
u.rep("max: k[0] === 'ram' ? 1 : 3, hi: 'int'", "max: k[0] === 'ram' || SHIPS[k[0]] ? 1 : 3, hi: 'int'")
u.rep("preview: function (os) { return k[0] === 'ram' ?", "preview: function (os) { return SHIPS[k[0]] ? k[1] + ' 한 무리 · 금 ' + shipCost(k[0], os) : k[0] === 'ram' ?")
# 출진: 배 고르기
u.rep("        var ai = APT_IDX[st.type], L1 = list;\n", """        if (isPort(b) || shipN(b, 's2') || shipN(b, 's3')) {              // v0.45: 물에 들면 탈 배
          if (st.ship && !shipN(b, st.ship)) st.ship = '';
          h += '</div><div class="sec">배 <small>물에 들면 탑니다</small></div><div class="opts ship3">' + ['s1', 's2', 's3'].map(function (k) {
            var n = k === 's1' ? 1 : shipN(b, k), on = (st.ship || 's1') === k;
            return '<button class="opt' + (on ? ' on' : '') + (n ? '' : ' off') + '" type="button" data-a="ship" data-v="' + k + '"><b>' + ico(k) + SHIPS[k].name + '</b><small>' + (k === 's1' ? '늘 있음' : (n ? n + '무리' : '없음')) + '</small></button>'; }).join('');
        }
        var ai = APT_IDX[st.type], L1 = list;
""")
u.rep("      type: function (el) { var t = el.getAttribute('data-v'); if (!usable(t))", "      ship: function (el) { var k = el.getAttribute('data-v'); if (k !== 's1' && !shipN(b, k)) return toast(josa(SHIPS[k].name, '이가') + ' 없습니다 — ' + (isPort(b) ? '공방에서 만듭니다' : '나루가 있는 도시의 공방에서 만듭니다')); st.ship = k === 's1' ? '' : k; sfx('ui'); refreshDialog(); },      // v0.45\n      type: function (el) { var t = el.getAttribute('data-v'); if (!usable(t))")
u.rep("food: food(), gold: st.gold || 0, at: st.at || undefined });\n    if (!r.ok) return toast(r.msg);\n    DQ.keep", "food: food(), gold: st.gold || 0, at: st.at || undefined, ship: st.ship || undefined });\n    if (!r.ok) return toast(r.msg);\n    DQ.keep")
# 결과의 말
u.rep("    if (res.slam) msg += ' · 뒤가 막혀 추가 피해';\n    if (res.mor)", "    if (res.slam) msg += ' · 뒤가 막혀 추가 피해';\n    if (res.gain) msg += ' · 적병 ' + fmt(res.gain) + '명을 얻음';      // v0.45 접현\n    if (res.prize) msg += ' · ' + josa(SHIPS[res.prize].name, '을를') + ' 빼앗음';\n    if (res.mor)")
u.rep("    if (res.pulled) fxs.push('끌어당김');", "    if (res.gain) fxs.push('적병 +' + fmt(res.gain)); if (res.prize) fxs.push(SHIPS[res.prize].name + ' 빼앗음');\n    if (res.pulled) fxs.push('끌어당김');")
# 도움말
u.rep("  '<h3>계략과 상태 이상</h3>", """  '<h3>물과 배(v0.45)</h3><p>강 · 호수 · 바닷가를 <b>배로</b> 다닙니다. 어느 부대든 물에 들면 저절로 배를 탑니다. 오르고 내리는 데 이동력이 들지만(길이 물을 건너는 <b>나루</b>에서는 적게), 타고 나면 <b>큰길의 두 배로 빠릅니다</b>. 바다는 뭍에서 ' + NAVY_K.coast + '칸까지만 나갑니다. 말과 수레, 누선은 큰길만큼만 갑니다.</p>' +
  '<p>물 위에서는 <b>병과가 아니라 배와 수군 적성</b>으로 싸웁니다. 배는 셋입니다 — ' + ['s1', 's2', 's3'].map(function (k) { return '<b>' + SHIPS[k].name + '</b> <i class="hj">' + SHIPS[k].han + '</i> ' + SHIPS[k].desc; }).join(' / ') + '. 물고 물립니다: <b>몽충은 누선에, 누선은 주가에, 주가는 몽충에</b> 강합니다(+' + Math.round((NAVY_K.counter - 1) * 100) + '%). 몽충과 누선은 <b>나루가 있는 도시</b>(물이 두 칸 안)의 공방에서 만들고(금 ' + COST.s2 + ' · ' + COST.s3 + '), 출진할 때 고릅니다. 성에 돌아오면 다시 재고가 됩니다. 부대가 무너지면 배도 잃습니다.</p>' +
  '<p><b>수군 적성</b>은 D · C · B · A · S 다섯입니다. 강동과 형주의 장수가 높고 북쪽 사람은 대개 D 입니다 — D 는 배의 전법을 쓰지 못합니다. 배의 전법은 셋: ' + TACTICS.ship.map(function (t) { return '<b>' + t.name + '</b> <i class="hj">' + t.han + '</i> ' + t.tag + (t.ship ? '(몽충 · 누선)' : ''); }).join(' / ') + '. 물 위의 <b>불</b>은 뭍보다 아프고 곁의 배로 옮겨 붙습니다 — 배를 붙여 세우지 마세요. 배에서 뭍의 적을 칠 때는 −' + Math.round((1 - NAVY_K.toLand) * 100) + '%(누선은 −' + Math.round((1 - NAVY_K.tower) * 100) + '%), 뭍에서 물 위의 적과 맞붙으면 −' + Math.round((1 - NAVY_K.fromLand) * 100) + '%입니다. 활은 그대로 닿습니다.</p>' +
  '<h3>계략과 상태 이상</h3>""")
# 수송 · 출진의 '어디로': 날수를 실제로 나갈 칸으로 잰다(물길이 생겨 나가는 칸에 따라 크게 달라진다 — 길의 값은 목적지마다 한 번만 그리므로 무겁지 않다)
u.rep("memo[id] = g < 0 ? null : transPlan(b, st.id, g, best); } return memo[id]; }", "memo[id] = g < 0 ? null : transPlan(b, st.id, g, true); } return memo[id]; }")
# 등용 창의 정렬: 적성의 열 제목도 여섯(수군) — 칸이 여섯이 되어 제목과 줄이 어긋나던 것
u.rep("['a4', '병기']];\n  function sval", "['a4', '병기'], ['a5', '수']];\n  function sval")
u.rep("return APT_RANK[t.apt.charAt(+srt.charAt(1))] * 1000 + t.ldr + t.war;", "return APT_RANK[srt === 'a5' ? navApt(t) : t.apt.charAt(+srt.charAt(1))] * 1000 + t.ldr + t.war;")
u.rep("for (i = 7; i < 12; i++) h += hb(SRT[i][0], SRT[i][1]);", "for (i = 7; i < 13; i++) h += hb(SRT[i][0], SRT[i][1]);")
u.save()
s = F('src/style.css')
s.rep(".ap5 b.C { color: var(--dim); font-weight: 400; }", ".ap5 b.C, .ap5 b.D { color: var(--dim); font-weight: 400; } .ap5 b.D { opacity: .62; }")
s.s += """
/* v0.45 수군 */
.apt { gap: 5px; } .apt .D b { color: var(--dim); opacity: .7; }
.opts.ship3 { grid-template-columns: repeat(3, 1fr); } .opts.ship3 .opt b { display: flex; align-items: center; justify-content: center; gap: 4px; }
.terrl b.nv.S { color: var(--seal); } .terrl b.nv.A { color: var(--ochre); } .terrl b.nv.D { color: var(--dim); }
.terrl .ico { display: inline-block; vertical-align: -3px; margin-right: 2px; }
#mini { height: 118px; }
.row .ap5 { gap: 7px; } .tr .c-2 .ap5 { gap: 5px; }
.dlg-b.rct .ap5 { grid-template-columns: 30px 30px 30px 30px 42px 30px; } .srt.rth .rth2 button { width: 30px; } .srt.rth .rth2 button:nth-of-type(5) { width: 42px; } .srt.rth .rth2 button.rth-x { width: auto; }
@media (max-width: 380px) { .row .ap5 { gap: 4px; font-size: 11px; } .row .st5 { gap: 4px; font-size: 11.5px; } }
"""
s.save()
i = F('src/index.html'); i.rep('<canvas id="mini" width="212" height="180"', '<canvas id="mini" width="212" height="236"'); i.save()
print('s4 ok')
