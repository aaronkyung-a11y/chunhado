# -*- coding: utf-8 -*-
"""v0.40 (66) 옆 성에서 등용하면 등용을 권한 성으로 온다 — 오는 날이 걸린다.
   (12-11 04:15) "옆 도시에서 등용하면 등용을 실행한 그 도시로 포로가 와야함. 오는 데 걸리는 시간도 걸려야하고"
   0.36 ~ 0.39: 옆 성에 가둔 포로는 그 성(가둔 성)의 무장이 되었다. 옆 거점에서 빼 온 다른 세력의 무장은 그 자리에서 내 성에 와 있었다.
   0.40:        둘 다 등용을 권한 성으로 '이동'한다 — 무장 이동과 같은 날수(travelTurns), 오는 동안은 일하지 못한다. 그 성에 있던 재야 · 포로는 전처럼 바로 합류한다.
                다른 세력도 같은 규칙(AI 가 내 무장을 빼 가도 그 무장은 날수를 들여 간다)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

c = F('src/core.js')
c.rep("""function recruitJoin(b, o, t, far) {
  var from = far ? t.f : -1, fb = far ? G.bases[t.loc] : null;
  if (t.st === 'captive') { var hb0 = G.bases[t.loc] || b, i = hb0.captives.indexOf(t.id); if (i >= 0) hb0.captives.splice(i, 1); }      // v0.36(39): 옆 성에 가둔 포로면 그 성의 옥에서 나와 그 성의 무장이 된다""",
      """function recruitJoin(b, o, t, far) {
  var from = far ? t.f : -1, fb = far ? G.bases[t.loc] : null, src = G.bases[t.loc] || b;      // src(v0.40 — 66): 지금 있는 곳(옆 성의 옥 · 옆 거점)
  if (t.st === 'captive') { var hb0 = G.bases[t.loc] || b, i = hb0.captives.indexOf(t.id); if (i >= 0) hb0.captives.splice(i, 1); }      // v0.36(39): 옆 성에 가둔 포로면 그 성의 옥에서 나온다 — v0.40(66): 그리고 등용을 권한 성으로 온다""")
c.rep("""  t.st = 'active'; t.f = b.owner; t.capF = -1; t.unit = null; t.acted = true; t.loy = 70 + ri(0, 15); t.merit = Math.round(t.merit * 0.5); if (bondOf(t)) t.loy = 100;
  pastNote(t);                                                        // 섬겼던 세력을 적어 둔다(v0.11)""",
      """  t.st = 'active'; t.f = b.owner; t.capF = -1; t.unit = null; t.acted = true; t.loy = 70 + ri(0, 15); t.merit = Math.round(t.merit * 0.5); if (bondOf(t)) t.loy = 100;
  if (src.id !== b.id) { t.st = 'travel'; t.dest = b.id; t.eta = travelTurns(src, b); if (src.owner !== b.owner) t.loc = b.id; }      // v0.40(66): 옆 성에서 온다 — 무장 이동과 같은 날수. 남의 거점에서 떠난 사람은 떠난 곳을 적어 두지 않는다(loc 은 늘 제 세력의 거점)
  pastNote(t);                                                        // 섬겼던 세력을 적어 둔다(v0.11)""")
c.rep("""' 등용 (' + fb.n + ' → ' + b.n + ')', b.c, b.r,""", """' 등용 (' + fb.n + ' → ' + b.n + (t.st === 'travel' ? ' · ' + t.eta * 10 + '일 뒤 도착' : '') + ')', b.c, b.r,""")
c.rep("""    var from = recruitJoin(b, o, t, far);
    jot('recruit', b, 1, t.id);
    return { ok: true, joined: true, p: p, far: far, from: from };""",
      """    var from = recruitJoin(b, o, t, far);
    jot('recruit', b, 1, t.id);
    return { ok: true, joined: true, p: p, far: far, from: from, eta: t.st === 'travel' ? t.eta : 0 };      // eta(v0.40 — 66): 옆 성에서 오는 데 걸리는 턴(그 성에 있던 사람은 0)""")
c.save()

u = F('src/ui_panels.js')
# 결과를 알리는 말: 언제 도착하는지
u.rep("""      return r.joined ? '<p><b>' + josa(t.n, '이가') + (r.far ? ' ' + facName(r.from) + '군을 떠나' : '') + ' 합류했습니다</b></p>' :""",
      """      return r.joined ? '<p><b>' + josa(t.n, '이가') + (r.far ? ' ' + facName(r.from) + '군을 떠나' : '') + ' 합류했습니다</b>' + (r.eta ? ' — ' + days(r.eta) + ' 뒤 ' + b.n + '에 도착합니다' : '') + '</p>' :""")
u.rep("""(r.joined ? (r.far ? josa(t.n, '이가') + ' ' + facName(r.from) + '군을 떠나 합류했습니다!' : josa(t.n, '이가') + ' 합류했습니다!') :""",
      """(r.joined ? (r.far ? josa(t.n, '이가') + ' ' + facName(r.from) + '군을 떠나 합류했습니다!' : josa(t.n, '이가') + ' 합류했습니다!') + (r.eta ? ' <small>' + days(r.eta) + ' 뒤 ' + b.n + '에 도착</small>' : '') :""")
# 도움말
u.rep("""<b>이웃 거점에 머무는 무장</b>이 대상입니다(인재 → 등용). 응하면 그 자리에서 내 거점으로 넘어옵니다.""",
      """<b>이웃 거점에 머무는 무장</b>이 대상입니다(인재 → 등용). 응하면 <b>등용을 권한 성으로 옵니다 — 무장 이동과 같은 날수가 걸리고</b>, 오는 동안은 일하지 못합니다(v0.40 — 옆 성에 가둔 포로를 등용해도 같습니다. 0.39 까지는 그 자리에서 와 있었고, 옆 성의 포로는 가둔 성의 무장이 되었습니다).""")
u.save()
print('s3 ok')
