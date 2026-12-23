# -*- coding: utf-8 -*-
"""v0.50(102 a) 큰 공사와 하늘의 일: grand.js 를 들이고 규칙 · 화면에 잇는다"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT
HERE = os.path.dirname(os.path.abspath(__file__))
shutil.copy(os.path.join(HERE, 'grand.js'), os.path.join(ROOT, 'src', 'grand.js'))
if os.path.exists(os.path.join(HERE, 'histart.js')): shutil.copy(os.path.join(HERE, 'histart.js'), os.path.join(ROOT, 'src', 'histart.js'))
d = F('src/data.js'); d.rep("GAME_VERSION = 'v0.49'", "GAME_VERSION = 'v0.50'"); d.save()

c = F('src/core.js')
c.rep("  if (baseHasSkill(b, '부호')) v *= 1.2;\n", "  if (baseHasSkill(b, '부호')) v *= 1.2;\n  if (gpHas(b, 'market')) v *= GRAND_K.gold; v *= skyGold(b);         // v0.50\n")
c.rep("  if (baseHasSkill(b, '미도')) v *= 1.2;\n", "  if (baseHasSkill(b, '미도')) v *= 1.2;\n  if (gpHas(b, 'canal')) v *= GRAND_K.food; v *= skyFood(b);          // v0.50\n")
c.rep("    var need = Math.ceil(b.troops / 60);\n", "    var need = upkeepOf(b);                                            // v0.50: 상평창\n")
c.rep("function cityFoodTurns(b) { var need = Math.ceil(b.troops / 60);", "function cityFoodTurns(b) { var need = upkeepOf(b);")
c.rep("var upkeep = Math.ceil(b.troops / 60) * 9,", "var upkeep = upkeepOf(b) * 9,")
c.rep("  var need = Math.ceil(b.troops / 60), fd = b.food,", "  var need = upkeepOf(b), fd = b.food,")
c.rep("var spare = q.food - Math.ceil(q.troops / 60) * 27;", "var spare = q.food - upkeepOf(q) * 27;")
c.rep("if (b.order > 50) b.order--; }", "if (b.order > 50 && !(GRAND_K.on && capOf(b.owner))) b.order--; }      // v0.50: 도읍이 있으면 저절로 내려가지 않는다")
c.rep("Math.min(160, v) + RIVAL_K.apCity * Math.max(0, nc - RIVAL_K.apFree));", "Math.min(160, v) + RIVAL_K.apCity * Math.max(0, nc - RIVAL_K.apFree) + cp);")
c.rep("  return Math.min(160, v);\n}", "  return Math.min(160, v) + cp;\n}")
c.rep("  if (f !== G.player || G.aiOnly) return Math.min(RIVAL_K.apMax,", "  var cp = capOf(f) ? GRAND_K.capAp : 0;                             // v0.50: 도읍(상한 위에 더한다)\n  if (f !== G.player || G.aiOnly) return Math.min(RIVAL_K.apMax,")
c.rep("* (0.7 + 0.3 * b.dur / b.maxDur) * govK(b, 'ldr');", "* (0.7 + 0.3 * b.dur / b.maxDur) * govK(b, 'ldr') * (gpHas(b, 'wall') ? GRAND_K.def : 1);")
c.rep("  techOf(f).cur = { id: id, left: t.turns, b: b.id, t0: G.turn, by: os[0].id };", "  var tn = gpHas(b, 'school') ? Math.max(1, Math.round(t.turns * GRAND_K.study)) : t.turns;      // v0.50: 태학\n  techOf(f).cur = { id: id, left: tn, b: b.id, t0: G.turn, by: os[0].id };")
c.rep("  return { ok: true, id: id, turns: t.turns, who: os[0].n };", "  return { ok: true, id: id, turns: tn, who: os[0].n };")
c.rep("  var b = G.bases[j.b], p = b && b.plots[j.i], f = p && p.fac, wk = facWork(f);\n  if (!wk", "  if (j.gp) {                                                         // v0.50: 큰 공사를 맡았다\n    var gb = G.bases[j.b], gw = gb && gb.gw; if (!gw || gw.k !== j.gp || gw.by !== o.id || o.st !== 'active' || o.unit !== null || o.loc !== j.b || o.f !== gb.owner) { o.job = null; return null; }\n    return { gp: gpDef(j.gp), left: gw.left, b: gb };\n  }\n  var b = G.bases[j.b], p = b && b.plots[j.i], f = p && p.fac, wk = facWork(f);\n  if (!wk")
c.rep("if (o && o.job && !o.job.tech && G.bases[o.job.b]", "if (o && o.job && !o.job.tech && !o.job.gp && G.bases[o.job.b]")
c.rep("  techTick(f);                                                     // v0.31: 기술 연구\n", "  techTick(f);                                                     // v0.31: 기술 연구\n  gpTick(f);                                                       // v0.50: 큰 공사\n")
c.rep("if (old >= 0) rlUnit(u, REL_K.take);      // v0.49", "if (old >= 0) rlUnit(u, REL_K.take); gpFall(b, old);      // v0.49 · v0.50")
c.rep("  if (newYear) birthTick();                                              // v0.23: 아이\n", "  if (newYear) birthTick();                                              // v0.23: 아이\n  if (newYear) gpYear(); if (newQuarter) gpQuarter();                    // v0.50: 태학 · 도읍\n")
c.rep("  if (newMonth) rlMonth();", "  if (newMonth) skyMonth();                                              // v0.50: 가뭄 · 홍수 · 메뚜기 · 역병 · 풍년(src/grand.js)\n  if (newMonth) rlMonth();")
c.s += """/* v0.50: grand.js 가 없을 때의 빈 자리 */
var GRAND_K = { on: 0, capAp: 0, gold: 1, food: 1, def: 1, study: 1 }, SKYEV = [];
function gpHas() { return false; } function capOf() { return null; } function upkeepOf(b) { return Math.ceil(b.troops / 60); } function skyGold() { return 1; } function skyFood() { return 1; } function gpDef() { return null; } function gpTick() { } function gpFall() { } function gpYear() { } function gpQuarter() { } function skyMonth() { } function aiGrand() { return 0; }
"""
c.save()

h = F('src/hist.js')
h.rep("if (AFFAIR[i].id === id) return AFFAIR[i]; return null; }", "if (AFFAIR[i].id === id) return AFFAIR[i]; for (i = 0; i < SKYEV.length; i++) if (SKYEV[i].id === id) return SKYEV[i]; return null; }"); h.save()
a = F('src/ai.js'); a.rep("aiItems(f); aiTies(f); aiTech(f); ", "aiItems(f); aiTies(f); aiTech(f); aiGrand(f); "); a.save()
k = F('src/chron.js'); k.rep("  if (e[1] === 'coal')", "  if (e[1] === 'cap') { b = G.bases[e[2]]; return b ? { f: e[3], t: '<b>' + josa(N(e[3]), '이가') + ' ' + b.n + '에 도읍을 정함</b>', k: 2 } : null; }      // v0.50\n  if (e[1] === 'coal')"); k.save()

u = F('src/ui_panels.js')
u.rep("(j.tech ? j.tech.n + ' 연구 중' : ", "(j.tech ? j.tech.n + ' 연구 중' : j.gp ? j.gp.n + ' 공사 중' : ")
u.rep("cmd('tech', '연구', techSub(), false, false) + '</div>';      // v0.31", "cmd('tech', '연구', techSub(), false, false) + cmd('grand', '큰 공사', gpSub(b), false, false) + '</div>' + gpLine(b);      // v0.31 · v0.50")
u.rep("h += '<div class=\"cmds\">' + cmd('draft',", "h += '<div class=\"cmds c4\">' + cmd('draft',")      # 일곱 여덟이 두 줄에 든다(셋째 줄은 화면 밖으로 밀린다 — d44 · d48)
u.rep("  return T.cur ? techDef(T.cur.id).n + ' · ' + days(T.cur.left) + ' 남음' : (n ? '상위 병종 · ' + n + '가지' : '모두 마쳤습니다');", "  return T.cur ? days(T.cur.left) + ' 남음' : (n ? '병종 ' + n + '가지' : '모두 마침');")
u.rep("tech: function () { flowTech(B()); },", "tech: function () { flowTech(B()); }, grand: function () { flowGrand(B()); },")
u.rep("      var cpB = mine ? baseCorps(b) : null;\n      if (cpB || !mine) h += govLine;", "      h += skyLine(b);                                           // v0.50\n      var cpB = mine ? baseCorps(b) : null;\n      if (cpB || !mine) h += govLine + (city ? gpLine(b) : '');")
u.rep("t: histAsk().E.rep ? '답을 기다리는 사람의 일'", "t: histAsk().E.sky ? '하늘의 일' : histAsk().E.rep ? '답을 기다리는 사람의 일'")
u.rep("function techSub() {", """/* ---------- v0.50(102 a) 큰 공사 ---------- */
function gpSub(b) { if (b.gw) return gpFoe(b) ? gpDef(b.gw.k).n + ' 멈춤' : days(b.gw.left) + ' 남음'; var n = gpCount(b) + (gpHas(b, 'capital') ? 1 : 0); return n ? n + '가지 섬' : '수로 · 도읍'; }
function gpSeal(k, off0) { var d = gpDef(k); return '<i class="gps' + (off0 ? ' off' : '') + (k === 'capital' ? ' gcap' : '') + '">' + d.h + '</i>'; }
function gpLine(b) {                                             // 창의 한 줄: 선 것들의 도장 · 짓는 중
  var L = GRANDS.filter(function (d) { return gpHas(b, d.id); }), w = b.gw; if (!L.length && !w) return '';
  return '<div class="gpl">' + L.map(function (d) { return '<span>' + gpSeal(d.id) + d.n + '</span>'; }).join('') + (w ? '<span class="on">' + gpSeal(w.k, 1) + gpDef(w.k).n + ' <small>' + (gpFoe(b) ? '적이 가까워 멈춤' : days(w.left) + ' 남음') + '</small></span>' : '') + '</div>';
}
function skyLine(b) {                                            // 그 성에 든 하늘의 일
  if (b.owner < 0) return ''; var s = skyOf(b), t = b.tax && b.tax >= G.turn ? '세금을 덜어 주는 중 — 금 수입 절반 · ' + days(b.tax - G.turn + 1) : ''; if (!s && !t) return '';
  var D = s ? SKY[s.k] : null, x = s ? (s.m !== 1 ? '10월 수확까지 병량 <b>×' + s.m + '</b>' : (s.k === 'plague' ? '병이 도는 중' : '물이 빠지는 중')) : '';
  return '<p class="skyl' + (D && !D.bad ? ' good' : '') + '">' + (D ? '<i>' + D.h + '</i><b>' + D.n + '</b> ' + x : '') + (t ? (D ? '<br>' : '') + t : '') + '</p>';
}
function gpPic(k) { var f = typeof HIST_ART !== 'undefined' && HIST_ART.f['gp_' + k]; return f ? HIST_ART.dir + f : ''; }
function flowGrand(b) {
  var me = G.player;
  showDialog({
    render: function () {
      var w = b.gw, h = dlgHead('큰 공사 — ' + b.n) + '<div class="dlg-b"><p class="note">한 성에 한 번에 하나, 셋까지(도읍은 따로). 맡은 무장은 끝날 때까지 그 일에 묶이고, 적이 가까이 오면 공사가 멈춥니다. 벌일수록 값이 오릅니다.<br>' + b.n + '의 금 <b>' + fmt(b.gold) + '</b> · 병량 <b>' + fmt(b.food) + '</b> · 행동력 ' + AP.develop + ' (지금 ' + G.factions[me].ap + ')</p><div class="gpc">';
      GRANDS.forEach(function (d) {
        var done = gpHas(b, d.id), cur = !!w && w.k === d.id, why = done || cur ? '' : gpErr(b, d.id), c = gpCost(me, d), pic = gpPic(d.id);
        h += '<button type="button" class="' + (done ? 'done' : cur ? 'cur' : why ? 'no' : '') + '" data-a="g" data-v="' + d.id + '"><span class="gp-p"' + (pic ? ' style="background-image:url(' + pic + ')"' : '') + '>' + gpSeal(d.id, !done) + '</span><span class="gp-t"><b>' + d.n + '</b><small>' + d.ds + '</small>' +
          (done ? '<em class="ok">세웠습니다</em>' : cur ? '<em class="hi">' + (gpFoe(b) ? '적이 가까워 멈춤' : days(w.left) + ' 남음') + (w.by >= 0 && jobOf(off(w.by)) ? ' · ' + off(w.by).n : ' · 맡은 이가 없어 더디다') + '</em><span class="gp-b"><i style="width:' + Math.round(100 * (1 - w.left / w.n)) + '%"></i></span>'
            : '<span class="gp-c">' + nbDots('금 <b' + (b.gold < c.gold ? ' class="bad"' : '') + '>' + fmt(c.gold) + '</b> · 병량 <b' + (b.food < c.food ? ' class="bad"' : '') + '>' + fmt(c.food) + '</b> · ' + days(d.turns) + ' 안팎') + '</span>' + (why ? '<em class="bad">' + why + '</em>' : '')) + '</span></button>';
      });
      return h + '</div></div>';
    },
    on: { g: function (el) {
      var id = el.getAttribute('data-v'), d = gpDef(id); if (gpHas(b, id)) return toast(d.n + ' — ' + d.ds, 2800); if (b.gw && b.gw.k === id) return toast(days(b.gw.left) + ' 뒤에 다 됩니다'); var why = gpErr(b, id); if (why) return toast(d.n + ' — ' + why, 2800);
      var fit = idleOfficers(b).filter(function (o) { return gpFit(o, d); }), sn = { pol: '정치', ldr: '통솔', int: '지력' }[d.st], c = gpCost(me, d); if (!fit.length) return toast('맡을 무장이 없습니다 — ' + b.n + '에 ' + josa(sn, '이가') + ' ' + GRAND_K.stat + ' 이상인 쉬는 무장이 있어야 합니다', 3600); if (G.factions[me].ap < AP.develop) return toast('행동력이 부족합니다');
      pickOfficers({ push: true, title: d.n + ' 공사 — 맡을 무장', list: fit, max: 1, hi: d.st, key: function (o) { return o[d.st]; }, rtHead: sn, rt: function (o) { return '<b>' + o[d.st] + '</b><br>' + days(gpTurns(d, o)); },
        preview: function (os) { return '<b>' + os[0].n + '</b> — ' + days(gpTurns(d, os[0])) + ' 동안 이 일에 묶입니다<br><small>금 ' + fmt(c.gold) + ' · 병량 ' + fmt(c.food) + '</small>'; }, ok: '공사 시작' },
        function (os) { var r = cmdGrand(b, id, os[0].id); if (!r.ok) { toast(r.msg); return false; } sfx('ui'); sfx('good'); toast(b.n + '에서 ' + d.n + ' 공사를 시작했습니다 — ' + r.who + ' 담당 · ' + days(r.turns), 3400); refreshDialog(); refreshSheet(); refreshHud(); saveGame(); return true; });
    } }
  });
}
function techSub() {""")
u.rep("  '<h3>벗과 원수</h3>", "  '<h3>큰 공사</h3><p>도시의 [내정]에서 벌입니다. 금과 병량을 크게 들이고 무장 한 사람이 끝날 때까지 맡습니다. 한 성에 한 번에 하나, 셋까지입니다.<br>' + GRANDS.map(function (d) { return '<b>' + d.n + '</b> — ' + d.ds; }).join('<br>') + '<br>세운 것은 성의 것이라 성을 빼앗으면 함께 넘어옵니다. 도읍은 세력에 하나이고, 떨어지면 신하들의 충성과 부대의 기력이 크게 내려갑니다. 다른 세력들도 큰 공사를 벌입니다.</p>' +\n  '<h3>하늘의 일</h3><p>해마다 어딘가에 가뭄이나 큰물, 메뚜기 떼, 역병이 들고 풍년이 오기도 합니다. 내 성이 들면 어떻게 할지 정합니다. 수로는 가뭄과 홍수를, 상평창은 치안을 지켜 줍니다. 가뭄 · 메뚜기 · 풍년은 그해 10월의 수확까지 이어집니다.</p>' +\n  '<h3>벗과 원수</h3>")
u.save()

v = F('src/ui3d.js')      # 성의 이름표: 도읍 · 하늘의 일
v.rep("+ '|' + Math.round(40 * b.dur / Math.max(1, b.maxDur)) + '|' + crowd;", "+ '|' + Math.round(40 * b.dur / Math.max(1, b.maxDur)) + '|' + crowd + '|' + (gpHas(b, 'capital') ? 1 : 0) + (skyOf(b) ? b.sky.k : '');")
v.rep("      var ls = [{ t: b.n, px: 15, font: FONT_D, bold: 900 }];\n", "      var ls = [{ t: b.n, px: 15, font: FONT_D, bold: 900 }], sk5 = skyOf(b); o.lab.marks = (gpHas(b, 'capital') ? [['都', '#8a6a1f']] : []).concat(sk5 ? [[SKY[sk5.k].h, SKY[sk5.k].bad ? '#7d2219' : '#4d6b2c']] : []);      // v0.50\n")
v.rep("  w = Math.ceil(w + 22 * S / 2 + (badge ? 30 : 8)); h = Math.ceil(h) + BH;\n", "  var MK = L.marks && L.marks.length && !face ? L.marks : null, mw = MK ? 24 * MK.length : 0;      // v0.50: 이름 왼쪽의 작은 도장\n  w = Math.ceil(w + 22 * S / 2 + (badge ? 30 : 8)) + mw; h = Math.ceil(h) + BH;\n")
v.rep("sel = border === SEAL, tcx = bw / 2 + tsh;", "sel = border === SEAL, tcx = bw / 2 + tsh + mw / 2;")
v.rep("  if (bar) {                                                    // 내구 막대", "  if (MK) for (i = 0; i < MK.length; i++) { rr(x, 8 + i * 24, 8, 22, 22, 3); x.fillStyle = MK[i][1]; x.fill(); x.lineWidth = 1.2; x.strokeStyle = 'rgba(251,246,234,0.85)'; x.stroke(); x.font = '900 16px ' + FONT_D; x.fillStyle = '#fbf6ea'; x.textBaseline = 'middle'; x.fillText(MK[i][0], 19 + i * 24, 19.5); x.textBaseline = 'top'; }\n  if (bar) {                                                    // 내구 막대")
v.save()

s = F('src/style.css'); s.s += """
/* v0.50 큰 공사 · 하늘의 일 */
.gps { display: inline-flex; align-items: center; justify-content: center; width: 20px; height: 20px; flex: none; font: 900 13px/1 var(--font-display); font-style: normal; color: #f4efe3; background: var(--seal); border-radius: 3px; } .gps.gcap { background: #8a6a1f; } .gps.off { color: var(--ink-2); background: transparent; box-shadow: inset 0 0 0 1.4px var(--ink-2); }
.gpl { display: flex; flex-wrap: wrap; gap: 6px 12px; margin: 9px 0 2px; font-size: 13px; } .gpl span { display: inline-flex; align-items: center; gap: 5px; } .gpl .on small { color: var(--seal); }
.skyl { margin: 8px 0; padding: 7px 10px; font-size: 13.5px; line-height: 1.5; background: #7d221912; border-left: 3px solid #7d2219; } .skyl.good { background: #4d6b2c14; border-color: #4d6b2c; } .skyl i { display: inline-block; margin-right: 6px; padding: 1px 4px; font: 900 13px/1.3 var(--font-display); font-style: normal; color: #f4efe3; background: #7d2219; border-radius: 3px; } .skyl.good i { background: #4d6b2c; }
.gpc { display: grid; gap: 10px; margin-top: 10px; } .gpc button { display: grid; grid-template-columns: 118px 1fr; gap: 12px; padding: 0; text-align: left; font: inherit; color: var(--ink); background: #fffdf6; border: 1.2px solid var(--ink); border-radius: 3px; overflow: hidden; } .gpc button.no { opacity: .72; } .gpc button.cur { box-shadow: 0 0 0 2px var(--seal); }
.gp-p { position: relative; min-height: 112px; background: #f1ecdf center / cover no-repeat; border-right: 1px solid var(--line-2); } .gp-p .gps { position: absolute; left: 7px; top: 7px; width: 26px; height: 26px; font-size: 17px; } .gp-p .gps.off { background: #f7f1e2d9; }
.gp-t { display: grid; align-content: center; gap: 4px; padding: 10px 10px 10px 0; min-width: 0; } .gp-t > b { font: 900 18px/1.15 var(--font-display); } .gp-t small { font-size: 13px; line-height: 1.45; color: var(--ink-2); } .gp-t em { font-style: normal; font-size: 13px; font-weight: 700; } .gp-c { font-size: 13px; color: var(--dim); } .gp-c b { color: var(--ink); } .gp-c b.bad { color: var(--seal); }
.gp-b { display: block; height: 6px; background: #1b1a1822; border-radius: 3px; overflow: hidden; } .gp-b i { display: block; height: 100%; background: var(--seal); }
@media (max-width: 370px) { .gpc button { grid-template-columns: 96px 1fr; } }
@media (max-width: 380px) { .cmds.c4 .cmd small { font-size: 9.6px; letter-spacing: -.02em; } }
"""; s.save()
print('v050 s1 ok')
