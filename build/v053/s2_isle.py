# -*- coding: utf-8 -*-
"""v0.53 이주(대만)의 숨은 장면. (12-23 20:47) "그리고 대만 땅에 가면 숨겨진 이스터에그가 발견되게하자" — 규칙과 글은 isle.js"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'isle.js'), os.path.join(ROOT, 'src', 'isle.js'))
c = F('src/core.js')
a = "n >= 0 && TCH[n] === 115 && !WTR[n]) { WTR[n] = 2; D[n] = D[k] + 1; q.push(n); } } }"
c.rep(a, a + "\n  (MAPDATA.wx || []).forEach(function (x) { if (TCH[x] === 115 && !WTR[x]) WTR[x] = 2; });      // v0.53: 이주로 건너가는 먼바다의 뱃길")
c.rep("  u.c = c; u.r = r; UAT[K(c, r)] = u;\n}", "  u.c = c; u.r = r; UAT[K(c, r)] = u;\n  if (ISLE_K.on && u.f === G.player && !G.aiOnly) isleStep(u);          // v0.53\n}")
c.rep("  trTurn(); if (newMonth) trMonth(); ", "  isleTurn(newMonth);                                                    // v0.53: 이주(src/isle.js)\n  trTurn(); if (newMonth) trMonth(); ")
c.s += """/* v0.53: isle.js 가 없을 때의 빈 자리 */
var ISLE_K = { on: 0 }, ISLEV = [];
function isleStep() { } function isleTurn() { }
"""
c.save()
h = F('src/hist.js'); h.rep("if (TRIBEV[i].id === id) return TRIBEV[i]; return null; }", "if (TRIBEV[i].id === id) return TRIBEV[i]; for (i = 0; i < ISLEV.length; i++) if (ISLEV[i].id === id) return ISLEV[i]; return null; }"); h.save()
k = F('src/chron.js'); k.rep("if (t === 115 || t === 120) continue;", "if (t === 115 || t === 120 || (typeof ISLE !== 'undefined' && ISLE[r * W + c])) continue;      // v0.53: 이주는 누구의 땅도 아니다\n   "); k.rep("  if (e[1] === 'coal')", "  if (e[1] === 'isle') return { f: e[2], t: '<b>' + josa(N(e[2]), '이가') + ' 이주에 닿음</b>', k: 2 };      // v0.53\n  if (e[1] === 'coal')"); k.save()
b = F('src/bios.js'); b.rep("'맹획': '", "'아론': '바다 끝 이주의 산마루에서 천하를 그리던 사람. 강과 산과 성을 모두 그려 놓고도 빈 곳이 보이면 잠을 이루지 못했다. 그림으로만 본 길이 실제로 얼마나 먼지 궁금하여 섬을 나섰다.',\n'맹획': '"); b.save()
u = F('src/ui_panels.js')
u.rep("t: histAsk().E.tr ? '국경의 일' : ", "t: histAsk().E.isle ? '바다 건너' : histAsk().E.tr ? '국경의 일' : ")
u.rep("  function fin() { marchLog(u, name, res); if (cb) cb(res); }", "  function fin() { marchLog(u, name, res); if (cb) cb(res); isleSoon(); }")
u.rep("      UI.rc = unitReach(u); UI.atk = allTargets(u); refreshSheet();\n    }\n    afterAction();\n  });\n}", "      UI.rc = unitReach(u); UI.atk = allTargets(u); refreshSheet();\n    }\n    afterAction(); isleSoon();\n  });\n}\nfunction isleSoon() { var A = histAsk(); if (A && A.E.isle) askSoon(700); }      // v0.53: 섬에 닿은 그 자리에서")
u.save()
print('v053 s2 ok')
