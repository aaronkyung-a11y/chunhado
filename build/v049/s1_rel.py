# -*- coding: utf-8 -*-
"""v0.49(101 c) 무장 사이의 일: rel.js 를 들이고 규칙 · 화면에 잇는다"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT
HERE = os.path.dirname(os.path.abspath(__file__))
shutil.copy(os.path.join(HERE, 'rel.js'), os.path.join(ROOT, 'src', 'rel.js'))
if os.path.exists(os.path.join(HERE, 'histart.js')): shutil.copy(os.path.join(HERE, 'histart.js'), os.path.join(ROOT, 'src', 'histart.js'))
d = F('src/data.js'); d.rep("GAME_VERSION = 'v0.48'", "GAME_VERSION = 'v0.49'"); d.save()

c = F('src/core.js')
# 부대의 공격 · 방어
c.rep("* uBody(u, 'atk') * APT_MUL[uApt(u)]; }", "* uBody(u, 'atk') * APT_MUL[uApt(u)] * rlUnitK(u); }")
c.rep("* uBody(u, 'def') * APT_MUL[uApt(u)]; }", "* uBody(u, 'def') * APT_MUL[uApt(u)] * rlUnitK(u); }")
c.rep("  if (dh) out.push({ k: dh > 0 ? '높은 곳에서' : '낮은 곳에서', m: 1 + ELEV_K.step * dh, dh: dh });\n  return out;", "  if (dh) out.push({ k: dh > 0 ? '높은 곳에서' : '낮은 곳에서', m: 1 + ELEV_K.step * dh, dh: dh });\n  if (rlFace(a, d)) out.push({ k: '원수를 만남', m: REL_K.rage, rl: 1 });      // v0.49\n  return out;")
# 쌓이는 길
c.rep("    if (byUnit) addMerit(byUnit, 150);\n", "    if (byUnit) { addMerit(byUnit, 150); rlUnit(byUnit, REL_K.win); }      // v0.49: 함께 이긴 사이\n")
c.rep("  ev({ t: 'fall', b: b.id, by: u.f, old: old, lost: lost.length, ut: u.type, uo: u.off[0] });", "  ev({ t: 'fall', b: b.id, by: u.f, old: old, lost: lost.length, ut: u.type, uo: u.off[0] }); if (old >= 0) rlUnit(u, REL_K.take);      // v0.49")
c.rep("    la.merit += DUEL_K.drawMerit; ld.merit += DUEL_K.drawMerit;\n", "    la.merit += DUEL_K.drawMerit; ld.merit += DUEL_K.drawMerit; rlAdd(la, ld, REL_K.duel);      // v0.49: 맞수\n")
c.rep("    la.merit += TALK_K.drawMerit; ld.merit += TALK_K.drawMerit;\n", "    la.merit += TALK_K.drawMerit; ld.merit += TALK_K.drawMerit; rlAdd(la, ld, REL_K.duel);\n")
c.rep("t.exBy = b.owner; t.died = G.year; return { ok: true }; }", "t.exBy = b.owner; t.died = G.year; rlMourn(t, b.owner); return { ok: true }; }")
# 등용
c.rep("    if (gr) { q += TIES.grudge; why.push([gr.lord.n + ' 참수의 원한', TIES.grudge]); }\n", "    if (gr) { q += TIES.grudge; why.push([gr.lord.n + ' 참수의 원한', TIES.grudge]); }\n    var rq = rlAsk(o, t, L, tie, TIES.poach); if (rq.v) { q += rq.v; why = why.concat(rq.w); }      // v0.49\n")
c.rep("  if (gr) { p += TIES.grudge; why.push([gr.lord.n + ' 참수의 원한', TIES.grudge]); }\n", "  if (gr) { p += TIES.grudge; why.push([gr.lord.n + ' 참수의 원한', TIES.grudge]); }\n  var rp = rlAsk(o, t, L, tie, 1); if (rp.v) { p += rp.v; why = why.concat(rp.w); }      // v0.49\n")
c.rep("  if (newMonth && typeof histMonth === 'function') histMonth();          // v0.44(100): 역사의 갈림길(src/hist.js)", "  if (newMonth && typeof histMonth === 'function') histMonth();          // v0.44(100): 역사의 갈림길(src/hist.js)\n  if (newMonth) rlMonth();                                               // v0.49(101 c): 무장 사이의 일(src/rel.js)")
c.s += """
/* v0.49: rel.js 가 없을 때의 빈 자리(규칙 시험은 core.js 까지만 올리기도 한다) — 뒤에 오는 rel.js 가 덮어쓴다 */
var REL_K = { win: 0, take: 0, duel: 0, rage: 1 }, AFFAIR = [];
function rlUnitK() { return 1; } function rlFace() { return false; } function rlUnit() { } function rlAdd() { return ''; } function rlMourn() { } function rlAsk() { return { v: 0, w: [] }; } function rlMonth() { }
"""
c.save()

h = F('src/hist.js')
h.rep("if (HIST[i].id === id) return HIST[i]; return null; }", "if (HIST[i].id === id) return HIST[i]; for (i = 0; i < AFFAIR.length; i++) if (AFFAIR[i].id === id) return AFFAIR[i]; return null; }")
h.rep("  if (!r.more) { H.done", "  if (!r.more && !E.rep) { H.done")      # 되풀이되는 일은 끝난 것으로 적지 않는다(연표에도)
h.save()

a = F('src/ai.js')
a.rep("  if (d.status === 'confuse') x *= 1.25;\n  return x;\n}\nfunction enemyUnitsNear", "  if (d.status === 'confuse') x *= 1.25;\n  if (rlFace(a, d)) x *= REL_K.rage;\n  return x;\n}\nfunction enemyUnitsNear")
a.save()

u = F('src/ui_panels.js')
u.rep("  var h = '<p class=\"note tnote\"><b>지형</b> ';", "  var rlx = ms.concat(cs).some(function (m) { return m.rl; }), h = '<p class=\"note tnote\"><b>' + (rlx ? (ms.concat(cs).every(function (m) { return m.rl; }) ? '사이' : '지형 · 사이') : '지형') + '</b> ';")
u.rep("(brief ? '' : skIcons(uMembers(x))); }", "(brief ? '' : skIcons(uMembers(x)) + rlTeam(x)); }")
u.rep("itemNote(o) + tieNote(o) +", "itemNote(o) + tieNote(o) + rlNote(o) +")
u.rep("function tieNote(o) {", """/* v0.49(101 c) 벗과 원수: 무장 창의 한 줄 · 부대의 한 줄 · 고르는 줄의 표 */
function rlNote(o) {
  var L = rlNear(o), F = L.filter(function (q) { return q.v > 0; }).slice(0, 6), E = L.filter(function (q) { return q.v < 0; }).reverse().slice(0, 6); if (!L.length) return '';
  function one(q) { return '<button class="rlb" type="button" data-a="rlo" data-v="' + q.o.id + '">' + q.o.n + (q.o.f >= 0 && q.o.f !== o.f ? ' <small>' + facName(q.o.f) + '</small>' : '') + '</button>'; }
  return '<p class="note rln">' + (F.length ? '<span><b class="rl g">벗</b>' + F.map(one).join('') + '</span>' : '') + (E.length ? '<span><b class="rl b">원수</b>' + E.map(one).join('') + '</span>' : '') + '</p>';
}
function rlTeam(x) {
  if (!x.off || x.off.length < 2) return ''; var L = off(x.off[0]), f = [], e = [], i, j, h = '';
  for (i = 1; i < x.off.length; i++) { var p = off(x.off[i]), k = rlKind(L, p); if (k === '벗') f.push(p.n); else if (k === '원수') e.push(josa(L.n, '과와') + ' ' + p.n); }
  if (x.off.length > 2 && rlKind(off(x.off[1]), off(x.off[2])) === '원수') e.push(josa(off(x.off[1]).n, '과와') + ' ' + off(x.off[2]).n);
  if (f.length) h += '<span class="good">벗 ' + f.join(' · ') + ' — 공격 · 방어 ' + pctTxt(REL_K.pair) + '</span>';
  if (e.length) h += '<span class="bad">' + e[0] + ', 원수 사이 — 공격 · 방어 ' + pctTxt(REL_K.rift) + '</span>';
  return h ? '<div class="rlt">' + h + '</div>' : '';
}
function rlTag(a, b) { var k = a && b && a !== b ? rlKind(a, b) : ''; return k ? '<b class="rl ' + (k === '벗' ? 'g' : 'b') + '">' + k + '</b> ' : ''; }
function tieNote(o) {""")
u.rep("      igive: function () { flowItemGive(o); }, itake: function () { flowItemTake(o); }, tie: function () { flowTie(o); }      // v0.31\n", "      igive: function () { flowItemGive(o); }, itake: function () { flowItemTake(o); }, tie: function () { flowTie(o); },      // v0.31\n      rlo: function (el) { showOfficer(off(+el.getAttribute('data-v'))); }                                                      // v0.49\n")
# 출진: 주장과의 사이
u.rep("rt: (ai !== undefined ? '적성 <b class=\"'", "rt: (st.ids.length && si !== 0 ? rlTag(off(st.ids[0]), o) : '') + (ai !== undefined ? '적성 <b class=\"'")
# 사람의 일: 배경 위에 두 사람
u.rep("(url ? '<i style=\"background-image:url(' + url + ')\"></i>' : '') + '<span class=\"hs-han\">' + E.h + '</span></div>' +", "(url ? '<i style=\"background-image:url(' + url + ')\"></i>' : '') + (E.por ? '<div class=\"hs-two\">' + E.por(x).map(function (p) { return '<span>' + porTag(p, 'lg') + '<em>' + p.n + '</em></span>'; }).join('') + '</div>' : '') + '<span class=\"hs-han\">' + E.h + '</span></div>' +")
u.rep("(so ? '<div class=\"hs-say\">' + porTag(so, 'sm') + '<div>", "(so ? '<div class=\"hs-say\">' + (E.por ? '' : porTag(so, 'sm')) + '<div>")
u.rep("out.push({ k: 'hist', t: '정하지 않은 역사의 갈림길', v: histAsk().E.n, go: ['hist'] });", "out.push({ k: 'hist', t: histAsk().E.rep ? '답을 기다리는 사람의 일' : '정하지 않은 역사의 갈림길', v: histAsk().E.n, go: ['hist'] });")
u.rep("  '<h3>역사의 갈림길</h3>", "  '<h3>벗과 원수</h3><p>무장들 사이에도 정과 원한이 있습니다. 역사에서 가까웠던 이들(관우와 장료, 주유와 노숙 …)은 처음부터 벗이고, 한 부대에서 함께 이기거나 일기토에서 비기면 가까워집니다. 가까운 이를 참수한 군주는 원수가 됩니다.<br>벗을 부장으로 두면 공격 · 방어 ' + pctTxt(REL_K.pair) + ', 원수가 한 부대에 있으면 ' + pctTxt(REL_K.rift) + ', 원수가 이끄는 부대를 칠 때는 피해 ' + pctTxt(REL_K.rage) + '. 벗이 권하면 등용이 쉽고 원수가 권하면 어렵습니다. 무장 창에서 벗과 원수를 볼 수 있습니다.<br>몇 달에 한 번은 사람의 일이 찾아옵니다 — 천거, 틀어진 두 사람, 적진의 벗에게 쓰는 편지, 밤늦은 술자리, 배움을 청하는 젊은이.</p>' +\n  '<h3>역사의 갈림길</h3>")
u.save()

s = F('src/style.css'); s.s += """
/* v0.49 벗과 원수 */
.rl { display: inline-block; padding: 1px 5px; font: 700 11px/1.35 var(--font-body); border-radius: 2px; color: #f4efe3; background: var(--ink-2); } .rl.g { background: #3f6b52; } .rl.b { background: var(--seal); }
.rln { display: grid; gap: 4px; } .rln span { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 10px; } .rlb { padding: 6px 0; margin: -4px 0; font: inherit; color: var(--ink); background: none; border: 0; border-bottom: 1px solid var(--line-2); } .rlb small { color: var(--dim); }
.rlt { display: grid; gap: 2px; margin-top: 4px; font-size: 13px; } .rlt .good { color: #2f5d44; } .rlt .bad { color: var(--seal); }
.hs-two { position: absolute; left: 0; right: 0; bottom: 8px; display: flex; justify-content: space-between; padding: 0 24px; pointer-events: none; } .hs-two span { position: relative; display: block; text-align: center; }
.hs-two { --porbg: none; } .hs-two .por.lg { position: static; mix-blend-mode: normal; width: min(32vw, 132px); height: min(32vw, 132px); border: 1.5px solid var(--ink); box-shadow: 0 0 0 3px #f3ecdd, 0 3px 10px #1b1a1840; background-color: #f3ecdd; background-size: 100%; background-blend-mode: multiply; }
.hs-in.many .hs-two .por.lg { width: min(27vw, 108px); height: min(27vw, 108px); }
.hs-two em { position: absolute; left: 50%; bottom: -8px; transform: translateX(-50%); padding: 1px 9px; white-space: nowrap; font: 700 13px/1.5 var(--font-display); color: #f4efe3; background: #1b1a18d9; border-radius: 2px; } .hs-two ~ .hs-han { bottom: auto; top: 10px; }
"""; s.save()
print('v049 s1 ok')
