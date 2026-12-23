# -*- coding: utf-8 -*-
"""v0.46(99) 전투의 장면: war.js 를 들이고, 무너진 부대 · 떨어진 성의 기록(DEADQ)에서 장면을 고른다"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT
HERE = os.path.dirname(os.path.abspath(__file__))
shutil.copy(os.path.join(HERE, 'war.js'), os.path.join(ROOT, 'src', 'war.js'))
d = F('src/data.js'); d.rep("GAME_VERSION = 'v0.45'", "GAME_VERSION = 'v0.46'"); d.save()
c = F('src/core.js')
c.rep("function ev(o) { EVQ.push(o); }", "var DEADQ = [], DEADL = [];                                                    // v0.46: 막 무너진 부대들 — 다음 'act' 사건에 붙는다(전투의 장면이 읽는다. 규칙은 보지 않는다)\nfunction ev(o) { if (o.t === 'act' && DEADQ.length) { o.dead = DEADL = DEADQ; DEADQ = []; } EVQ.push(o); if (o.t === 'move' || o.t === 'deploy') DEADQ = []; }")
c.rep("  ev({ t: 'dead', c: u.c, r: u.r });", "  ev({ t: 'dead', c: u.c, r: u.r });\n  if (DEADQ.length < 24) DEADQ.push(deadNote(u, byF));")
c.rep("function destroyUnit(u, byF) {", """/* v0.46: 무너진 부대 — 누구의, 얼마나 큰, 누가 무너뜨렸는가(곁에 붙은 이긴 쪽의 부대 가운데 가장 큰 것) */
function deadNote(u, byF) {
  var k = null, i, v, R = 3;
  if (byF >= 0) for (i = 0; i < G.units.length; i++) { v = G.units[i]; if (v.f !== byF || v.type === 'trans' || hdist(v.c, v.r, u.c, u.r) > R) continue; if (!k || hdist(v.c, v.r, u.c, u.r) < hdist(k.c, k.r, u.c, u.r) || (hdist(v.c, v.r, u.c, u.r) === hdist(k.c, k.r, u.c, u.r) && v.troops > k.troops)) k = v; }
  return { f: u.f, n: uLeader(u).n, o: u.off[0], max: u.max, trans: u.type === 'trans', wet: afloat(u), burn: !!G.fires[K(u.c, u.r)] && !k, by: byF === undefined || byF === null ? -1 : byF, ko: k ? k.off[0] : -1, kn: k ? k.off.length : 0, kt: k ? k.type : '', kw: k ? afloat(k) : false };
}
function destroyUnit(u, byF) {""")
c.rep("  ev({ t: 'fall', b: b.id, by: u.f, old: old, lost: lost.length });", "  ev({ t: 'fall', b: b.id, by: u.f, old: old, lost: lost.length, ut: u.type, uo: u.off[0] });")
c.save()
q = F('src/cine.js')
q.rep("function cineLong(name) {", "function cineWait(name) { return /^war_/.test(name) ? WARF_K.wait : (cineLong(name) ? CINE_K.waitLong : CINE_K.wait); }      // v0.46: 싸움의 장면은 제때 돌지 않으면 곧 넘어간다\nfunction cineLong(name) {")
q.rep("(opt.sub ? '<span>' + opt.sub + '</span>' : '') + '</div><button", "(opt.sub ? '<span>' + opt.sub + '</span>' : '') + '</div>' + (opt.war && opt.war.por ? '<div class=\"cn-por\" style=\"--fc:' + opt.war.color + '\"><img alt=\"\" src=\"' + opt.war.por + '\"><b>' + opt.war.n + '</b></div>' : '') + '<button")
q.rep("  box.className = 'on';\n", "  box.className = opt.war ? 'on war' + (opt.war.tint ? ' tint' : '') : 'on'; if (opt.war && opt.war.filter) v.style.filter = opt.war.filter;      // v0.46\n")
q.rep("}, big ? CINE_K.waitLong : CINE_K.wait);", "}, cineWait(name));")
q.rep("if (snd) { try { v.volume = CINE_K.vol; }", "if (snd) { try { v.volume = opt.war ? WARF_K.vol : CINE_K.vol; }")
q.save()
u = F('src/ui_panels.js')
# 내가 친 싸움
u.rep("  DUEL_DEFER = a.kind !== 'ploy'; ", "  DEADQ = []; DEADL = [];                                           // v0.46\n  DUEL_DEFER = a.kind !== 'ploy'; ")
u.rep("        if (fellB) fxFall(fellB, fellB.kind === 'gate' ? '점령' : '함락');\n        if (miss)", "        var wdL = DEADL, W0 = fellB && res.tf >= 0 ? warOfFall({ b: fellB.id, by: u.f, old: res.tf, ut: u.type, uo: u.off[0] }) : warOfDead(wdL, res.ploy === '화계' || res.tac === '화선'); DEADL = [];\n        warShow(W0, function () {                                        // v0.46: 큰 싸움이면 장면을 보여 준 뒤에\n        if (fellB) fxFall(fellB, fellB.kind === 'gate' ? '점령' : '함락');\n        if (miss)")
u.rep("        if (fellB && fellB.owner === G.player) selectBase(fellB);\n        back();\n        afterAction();\n      });", "        if (fellB && fellB.owner === G.player) selectBase(fellB);\n        back();\n        afterAction();\n        });\n      });")
u.rep("  battleBgm(!!(res && res.tbase >= 0) || !!(t && t.b)); ", "  battleBgm(!!(res && res.tbase >= 0) || !!(t && t.b)); warPre(); ")
# 재생
u.rep("        if (replay) { setCaption(e.f, resultMsg(e.name, e.res), capCls); duelLossFx(e.res, 0); }      // 연출 사이에 건너뛰기를 눌렀다 — 화면 없이 결과만\n        pwait((e.res.fell ? 200 : 700) * k, cb);", "        if (replay) { setCaption(e.f, resultMsg(e.name, e.res), capCls); duelLossFx(e.res, 0); }      // 연출 사이에 건너뛰기를 눌렀다 — 화면 없이 결과만\n        if (!e.res.fell && e.dead && warShow(warOfDead(e.dead, e.res.ploy === '화계' || e.res.tac === '화선'), pg(function () { pwait(300 * k, cb); }))) return;      // v0.46\n        pwait((e.res.fell ? 200 : 700) * k, cb);")
u.rep("      if (UI.battleTurn !== G.turn) battleBgm(sg);", "      warPre(); if (UI.battleTurn !== G.turn) battleBgm(sg);")
u.rep("  } else if (e.t === 'fall') {\n    b = G.bases[e.b];\n    focus(b.c, b.r, pg(function () {\n", "  } else if (e.t === 'fall') {\n    b = G.bases[e.b];\n    focus(b.c, b.r, pg(function () {\n      if (!e.film) { e.film = 1; if (warShow(warOfFall(e), pg(function () { presentEvent(e, cb); }))) return; }      // v0.46: 성이 떨어지는 장면을 먼저\n")
# 메뉴
u.rep("<small>제목 · 오프닝 · 끝</small></button>", "<small>제목 · 오프닝 · 끝</small></button><button class=\"cmd\" type=\"button\" data-a=\"warf\"><b>전투 장면 ' + (UI.warf === false || UI.video === false ? '꺼짐' : '켜짐') + '</b><small>함락 · 궤멸</small></button>")
u.rep("      vid: function () {", "      warf: function () { if (UI.video === false) return toast('영상이 꺼져 있습니다 — 영상부터 켜십시오'); UI.warf = UI.warf === false; saveOpts(); toast(UI.warf ? '전투 장면 켬 — 성이 떨어지거나 큰 부대가 무너질 때' : '전투 장면 끔', 2200); refreshDialog(); },      // v0.46\n      vid: function () {")
u.rep("video: UI.video !== false,", "video: UI.video !== false, warf: UI.warf !== false,")
u.rep("    if (o.video === false) UI.video = false; ", "    if (o.warf === false) UI.warf = false;                     // v0.46\n    if (o.video === false) UI.video = false; ")
u.save()
s = F('src/style.css'); s.s += """
/* v0.46 전투의 장면 */
#cine.war .cn-tx { top: 13%; transition: opacity .5s ease .25s; } #cine.war .cn-tx b { font-size: 40px; }
#cine .cn-por { position: absolute; left: 16px; bottom: calc(18px + env(safe-area-inset-bottom, 0px)); display: flex; align-items: center; gap: 10px; opacity: 0; transition: opacity .5s ease .4s; pointer-events: none; }
#cine.play .cn-por { opacity: 1; }
#cine.war.tint { isolation: isolate; } #cine.war.tint::after { content: ''; position: absolute; inset: 0; background: #f8f0df; mix-blend-mode: multiply; pointer-events: none; }      /* 종이의 따뜻한 빛을 곱해 돌려준다(영상의 종이는 무채색) */
#cine .cn-por img { width: 62px; height: 62px; object-fit: cover; border: 2px solid var(--fc); background: #f4efe3; border-radius: 50%; }
#cine .cn-por b { font: 900 21px var(--font-display); color: #1b1a18; text-shadow: 0 0 9px #f4efe3, 0 0 3px #f4efe3; }
"""; s.save()
i = F('src/index.html'); print([l for l in i.s.split('\n') if 'hist.js' in l or 'cine.js' in l][:4])
print('v046 s1 ok')
