# -*- coding: utf-8 -*-
"""v0.27 (2) 부대 창 — 행동 선택지를 맨 위로 · 수송대가 싣고 가는 것 · 군량의 말.
  53번 (11-29 13:08) "내 부대를 선택한 후 적 부대를 선택했을 때 어떤 행동을 할지가 제일 위에 올라와야할 것 같아. 지금은 스크롤 다운를 좀 해야 선택지가 있어."
  56번 (11-30 15:27) "수송대가 금과 군량을 얼마나 싣고 가는지를 볼 수가 없어"
  55 · 56번 (11-30 15:29) "열흘에 얼마를 먹는다 이런 말은 필요없고 결론적으로 몇일치다. 거나 수송하려는 곳까지 못 가면 주의 메시지로 도착지까지 군량 부족 같은 메시지면 되지 않나"
   python3 build/v027/s2_sheet.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')

# ---- 53. 대상을 골랐으면: 대상 줄과 행동 단추를 창의 맨 위(능력 줄보다 앞)에 둔다. 지형 · 참모의 말은 그 아래.
u.rep("""          h += '<div class="tgt">대상 — <b>' + tn + '</b>'""", """          var tl = '<div class="tgt">대상 — <b>' + tn + '</b>'""")
u.rep("""          h += '<div class="acts">';
          for (i = 0; i < st.acts.length; i++) { var a = st.acts[i]; h += '<button class="act'""",
      """          var ax = '<div class="acts tga">';
          for (i = 0; i < st.acts.length; i++) { var a = st.acts[i]; ax += '<button class="act'""")
u.rep("""!pactOn(x.f, t.u.f)) h += '<button class="act" type="button" data-a="tacinfo">""", """!pactOn(x.f, t.u.f)) ax += '<button class="act" type="button" data-a="tacinfo">""")
u.rep("""UI.rc.stop[K(t.c, t.r)]) h += '<button class="act" type="button" data-a="moveon">""", """UI.rc.stop[K(t.c, t.r)]) ax += '<button class="act" type="button" data-a="moveon">""")
u.rep("""          h += '<button class="act" type="button" data-a="untarget"><b>대상 취소</b></button></div>';""",
      """          ax += '<button class="act" type="button" data-a="untarget"><b>대상 취소</b></button></div>';
          var hTop = h.indexOf('<div class="stats ust">'); h = h.slice(0, hTop) + tl + ax + h.slice(hTop);      // v0.27: 무엇을 할지가 맨 위 — 내려 보지 않고 고른다""")

# ---- 56. 수송대: 금 · 병량을 크게, 병량은 며칠치인지만. 능력 줄의 '군량' 칸은 수송대에서는 뺀다(같은 것을 두 번 적지 않는다)
u.rep("""<div><span>' + ico('food') + '군량</span><b' + (turns <= 3 ? ' class="bad"' : '') + '>' + days(turns) + '분</b></div></div>' + (x.type === 'trans' && mine ? cargoLine(x) : '') + terrLine(x) + statusBanner(x);""",
      """' + (x.type === 'trans' && mine ? '' : '<div><span>' + ico('food') + '군량</span><b' + (turns <= 3 ? ' class="bad"' : '') + '>' + days(turns) + '치</b></div>') + '</div>' + (x.type === 'trans' && mine ? cargoLine(x) : '') + (mine ? foodWarn(x) : '') + terrLine(x) + statusBanner(x);""")
i = u.s.index('function cargoLine(t) {'); j = u.s.index('\n}\n', i) + 3
assert 300 < j - i < 900, j - i
u.s = u.s[:i] + """function cargoLine(t) {                                    // 수송대에 실은 것 — v0.27: 금 · 병량을 크게, 병량은 며칠치인지만 말한다
  var c = t.cargo || {}, dn = unitFoodTurns(t), ws = '';
  [['spear', '창'], ['halberd', '극'], ['bow', '노'], ['horse', '군마']].forEach(function (w) { if (c[w[0]]) ws += '<span>' + ico(w[0]) + w[1] + ' <b>' + fmt(c[w[0]]) + '</b></span>'; });
  if (c.ram) ws += '<span>' + ico('ram') + '충차 <b>' + c.ram + '</b></span>';
  return '<div class="cgo2"><div class="cg-h">싣고 가는 것</div><div class="cg-m"><div><span>' + ico('gold') + '금</span><b>' + fmt(t.gold || 0) + '</b></div><div><span>' + ico('food') + '병량</span><b>' + fmt(t.food) + '</b><small' + (dn <= 3 ? ' class="bad"' : '') + '>' + days(dn) + '치</small></div></div>' +
    (ws ? '<div class="wp cgo">' + ws + '</div>' : '') + '</div>';
}
/* v0.27 가는 곳까지 군량이 닿는가: 못 닿을 때만 한 줄. 넉넉하면 말하지 않는다 */
function foodWarn(x) {
  if (!(x.dest >= 0) || x.aim) return '';
  var p = marchPath(x, x.dest); if (!p) return '';
  return marchTurns(x, p) > unitFoodTurns(x) ? '<p class="note fdw"><b class="bad">도착지까지 군량 부족</b></p>' : '';
}
""" + u.s[j:]
u.rep("""(turns > food ? ' · 군량이 모자랍니다(' + days(food) + '분)' : '')""", """(turns > food ? ' · 도착지까지 군량 부족' : '')""")

# ---- 55. 수송을 정하는 창: 먹는 양은 말하지 않는다. 싣는 병량과 며칠치, 갈 곳을 고른 뒤 못 닿으면 '도착지까지 군량 부족'
i = u.s.index('  function foodNote() {\n    if (b.food >= need()) return'); j = u.s.index('\n  var on = {', i)
assert 300 < j - i < 900, j - i
u.s = u.s[:i] + """  function foodNote() {                          // v0.27: 며칠치인지만
    var fo = foodOut(), dn = Math.floor(fo / per());
    if (dn < 1) return '<b class="bad">병량이 모자라 떠날 수 없습니다</b> — 호송 병력 ' + fmt(st.troops) + '명의 열흘치(' + fmt(per()) + ')도 없습니다 · 도시 병량 ' + fmt(b.food);
    return '싣는 병량 <b>' + fmt(fo) + '</b> · <b' + (dn < 3 ? ' class="bad"' : '') + '>' + days(dn) + '치</b>' + (b.food < need() && st.food < need() ? ' <b class="bad">(도시의 병량이 이것뿐입니다)</b>' : '');
  }""" + u.s[j:]
u.rep("""(st.to ? '<b>' + st.to.n + '</b> — ' + (p ? DP.eta(p) : '길 없음') : '갈 곳을 고르세요')) + '</div><button class="btn pri' + (free || (st.to && p) ? '' : ' off') + '" type="button" data-a="ok">출발</button></div>';""",
      """(st.to ? '<b>' + st.to.n + '</b> — ' + (p ? DP.eta(p) + (p.turns > Math.floor(foodOut() / per()) ? ' · <b class="bad">도착지까지 군량 부족</b>' : '') : '길 없음') : '갈 곳을 고르세요')) + '</div><button class="btn pri' + (free || (st.to && p) ? '' : ' off') + '" type="button" data-a="ok">출발</button></div>';""")
u.save()

c = F('src/style.css')
c.s += """
/* ---- v0.27 부대 창: 대상의 행동 단추가 맨 위 · 수송대가 싣고 가는 것 ---- */
.acts.tga { margin: 0 0 10px; }
.cgo2 { margin: 0 0 8px; padding: 7px 9px 8px; background: var(--paper-2); border: 1px solid rgba(27,26,24,0.25); border-radius: 2px; }
.cgo2 .cg-h { font-size: 11.5px; letter-spacing: 0.08em; opacity: 0.7; margin-bottom: 4px; }
.cgo2 .cg-m { display: flex; gap: 10px; }
.cgo2 .cg-m > div { flex: 1; display: flex; align-items: baseline; gap: 6px; flex-wrap: wrap; }
.cgo2 .cg-m span { font-size: 13px; opacity: 0.85; }
.cgo2 .cg-m b { font-size: 21px; font-weight: 900; font-variant-numeric: tabular-nums; }
.cgo2 .cg-m small { font-size: 12.5px; font-weight: 700; }
.cgo2 .cg-m small.bad { color: var(--seal); }
.cgo2 .wp.cgo { margin: 6px 0 0; }
.note.fdw { margin: 0 0 8px; }
"""
c.save()
print('s2_sheet ok')
