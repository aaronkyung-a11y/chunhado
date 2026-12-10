# -*- coding: utf-8 -*-
"""v0.40 (64 · 65) 소환.
   (12-11 04:12, 소환 창의 화면 그림과 함께) "유비 부분만 창이 크고 깨지는 현상도 있다"
     0.36 ~ 0.39: 오른쪽 칸(곳 · 날)에 군주 · 태수 딱지를 함께 넣었다 — 딱지가 한 줄을 다 쓰는 글(block)인데 그 뒤에 줄바꿈까지 있어 그 줄만 세 줄 + 빈 줄이 되어 커지고 어긋났다.
     0.40:        오른쪽 칸은 늘 두 줄(곳 / 날). 딱지는 이름 옆의 작은 글로 옮겼다(pickOfficers 의 tag).
                  제목과 알림의 '복양(으)로'도 받침에 맞게 '복양으로'(euro).
   (12-11 04:13) "그리고 소환은 다른 군단에 있어도 부를 수 있어야해"
     0.36 ~ 0.39: 직할 성의 쉬는 무장만 불렀다.
     0.40:        군단에 맡긴 성의 쉬는 무장도 부른다(행동력은 전처럼 성마다 AP.move — 내 행동력에서). 군단장을 부르면 군단이 다음 사람을 군단장으로 세운다(전부터 있던 corpsTick 의 일).
                  이름 옆 딱지: 군주 · 군단장 · 태수."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
# pickOfficers: 이름 옆의 작은 딱지(opts.tag)
u.rep("""'<span class="c-n">' + (si >= 0 && max > 1 ? '<i class="ord">' + (si + 1) + '</i>' : '') + o.n + '</span>';""",
      """'<span class="c-n">' + (si >= 0 && max > 1 ? '<i class="ord">' + (si + 1) + '</i>' : '') + o.n + (opts.tag && opts.tag(o) ? '<small class="tie">' + opts.tag(o) + '</small>' : '') + '</span>';      // tag(v0.40 — 64): 이름 옆의 작은 딱지""")
u.rep("""/* v0.36(38) 소환: 다른 내 성(직할)에서 쉬고 있는 무장을 이 성으로 부른다 — 능력의 열 제목을 눌러 줄 세운다. 이동과 같은 법(성마다 행동력 AP.move · 걸리는 날도 같다) */
function summonList(b) {
  return G.officers.filter(function (o) { var hb = o.st === 'active' && o.unit === null && o.f === b.owner ? G.bases[o.loc] : null; return !!hb && hb.id !== b.id && hb.owner === b.owner && !baseCorps(hb) && !o.acted && !jobOf(o); });
}""",
      """/* v0.36(38) 소환: 다른 내 성에서 쉬고 있는 무장을 이 성으로 부른다 — 능력의 열 제목을 눌러 줄 세운다. 이동과 같은 법(성마다 행동력 AP.move · 걸리는 날도 같다)
   v0.40(65): 군단에 맡긴 성의 무장도 부른다(0.39 까지는 직할 성만) */
function summonList(b) {
  return G.officers.filter(function (o) { var hb = o.st === 'active' && o.unit === null && o.f === b.owner ? G.bases[o.loc] : null; return !!hb && hb.id !== b.id && hb.owner === b.owner && !o.acted && !jobOf(o); });
}
function summonTag(o) {                                            // 이름 옆의 딱지: 부르면 자리가 비는 사람
  var hb = G.bases[o.loc], cp = baseCorps(hb);
  return isLord(o) ? '군주' : (cp && corpsLead(cp) === o ? '군단장' : (govPicked(hb) && baseGov(hb) === o ? '태수' : ''));
}""")
u.rep("""  if (!list.length) return toast('부를 수 있는 무장이 없습니다 — 다른 직할 성에 쉬는 무장이 있어야 합니다', 2800);""",
      """  if (!list.length) return toast('부를 수 있는 무장이 없습니다 — 다른 성에 쉬는 무장이 있어야 합니다', 2800);""")
u.rep("""  pickOfficers({ title: '소환 — ' + b.n + '(으)로 부를 무장', list: list, max: 99, all: true, key: function (o) { return o.ldr + o.war + o.int + o.pol; }, ok: '소환', rtHead: '곳 · 날', rtKey: function (o) { return travelTurns(G.bases[o.loc], b); },
    rt: function (o) { var hb = G.bases[o.loc]; return hb.n + (isLord(o) ? '<small class="tie">군주</small>' : (govPicked(hb) && baseGov(hb) === o ? '<small class="tie">태수</small>' : '')) + '<br><small>' + days(travelTurns(hb, b)) + '</small>'; },""",
      """  pickOfficers({ title: '소환 — ' + euro(b.n) + ' 부를 무장', list: list, max: 99, all: true, key: function (o) { return o.ldr + o.war + o.int + o.pol; }, ok: '소환', rtHead: '곳 · 날', rtKey: function (o) { return travelTurns(G.bases[o.loc], b); },
    tag: summonTag,                                                  // v0.40(64): 군주 · 군단장 · 태수는 이름 옆에 — 오른쪽 칸은 늘 두 줄(곳 / 날)
    rt: function (o) { var hb = G.bases[o.loc]; return hb.n + '<br><small>' + days(travelTurns(hb, b)) + '</small>'; },""")
u.rep("""os.length + '명을 ' + b.n + '(으)로 불렀습니다 — 가장 먼 사람이 '""", """os.length + '명을 ' + euro(b.n) + ' 불렀습니다 — 가장 먼 사람이 '""")
u.save()

s = F('src/style.css')
s.rep(""".tr .c-n { font-weight: 700; font-size: 15px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
""",
      """.tr .c-n { font-weight: 700; font-size: 15px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tr .c-n small.tie { margin-left: 3px; font-size: 10px; font-weight: 700; color: var(--seal); letter-spacing: -.02em; }      /* v0.40(64): 이름 옆의 딱지(군주 · 군단장 · 태수) */
""")
s.save()
print('s2 ok')
