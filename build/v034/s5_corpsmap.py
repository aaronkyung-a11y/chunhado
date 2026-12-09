# -*- coding: utf-8 -*-
"""v0.34 (21) 군단의 '어디를 칠까요' · '어디로 보낼까요' 창에도 작은 지도 · (49) 군단 창의 작은 지도를 눌러도 고른다(새 군단 · 넣을 거점 · 칠 곳 · 보낼 곳).
   smapHtml 에 더한 것:  fit [거점 id] = 내 거점 말고도 지도에 넣을 곳 · pick { a, ids } = 누를 수 있는 거점(눌린 것은 목록의 그 줄과 같은 일을 한다) · tgt = 지금 고른 곳."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
# 보이는 넓이: 내 거점 + fit
u.rep("""  for (i = 0; i < G.bases.length; i++) { var p0 = hexCenter(G.bases[i].c, G.bases[i].r); pts.push(p0); if (G.bases[i].owner === G.player) { x0 = Math.min(x0, p0[0]); x1 = Math.max(x1, p0[0]); y0 = Math.min(y0, p0[1]); y1 = Math.max(y1, p0[1]); } }""",
      """  var fit = {}, pk = {}, pa = o.pick ? o.pick.a : '';
  (o.fit || []).forEach(function (id) { fit[id] = 1; }); if (o.pick) o.pick.ids.forEach(function (id) { pk[id] = 1; });
  for (i = 0; i < G.bases.length; i++) { var p0 = hexCenter(G.bases[i].c, G.bases[i].r); pts.push(p0); if (G.bases[i].owner === G.player || fit[i]) { x0 = Math.min(x0, p0[0]); x1 = Math.max(x1, p0[0]); y0 = Math.min(y0, p0[1]); y1 = Math.max(y1, p0[1]); } }""")
# 남의 거점: 고를 수 있는 곳은 크게 + 이름, 지금 고른 곳은 붉은 고리
u.rep("""    s += '<circle cx="' + q[0].toFixed(1) + '" cy="' + q[1].toFixed(1) + '" r="' + (0.9 * k).toFixed(2) + '" fill="' + (b.owner >= 0 ? G.factions[b.owner].color : '#a8a295') + '" stroke="#1b1a18" stroke-width="' + (0.18 * k).toFixed(2) + '" opacity="0.7"/>';""",
      """    var big = !!pk[b.id];
    if (o.tgt === b.id) s += '<circle cx="' + q[0].toFixed(1) + '" cy="' + q[1].toFixed(1) + '" r="' + (3.6 * k).toFixed(2) + '" fill="none" stroke="#b5332a" stroke-width="' + (0.9 * k).toFixed(2) + '"/>';
    s += '<circle cx="' + q[0].toFixed(1) + '" cy="' + q[1].toFixed(1) + '" r="' + ((big ? 1.9 : 0.9) * k).toFixed(2) + '" fill="' + (b.owner >= 0 ? G.factions[b.owner].color : '#a8a295') + '" stroke="#1b1a18" stroke-width="' + ((big ? 0.32 : 0.18) * k).toFixed(2) + '" opacity="' + (big ? 1 : 0.7) + '"/>';
    if (big) s += '<text class="sm-n" x="' + q[0].toFixed(1) + '" y="' + (q[1] + 4.6 * k).toFixed(1) + '" font-size="' + (2.6 * k).toFixed(2) + '" text-anchor="middle" stroke-width="' + (0.7 * k).toFixed(2) + '">' + b.n + '</text>';""")
u.rep("""    if (o.cur === b.id) s += '<circle cx="' + q[0].toFixed(1) + '" cy="' + q[1].toFixed(1) + '" r="' + (4.6 * k).toFixed(2) + '" fill="none" stroke="#b5332a" stroke-width="' + (0.9 * k).toFixed(2) + '"/>';""",
      """    if (o.cur === b.id || o.tgt === b.id) s += '<circle cx="' + q[0].toFixed(1) + '" cy="' + q[1].toFixed(1) + '" r="' + (4.6 * k).toFixed(2) + '" fill="none" stroke="#b5332a" stroke-width="' + (0.9 * k).toFixed(2) + '"/>';""")
u.rep("""  s += '</svg><div class="smap-l"><span><i style="background:' + G.factions[G.player].color + '">직</i>직할 ' + n0 + '</span>';""",
      """  if (o.pick) {                                                 // v0.34(49): 누를 자리 — 손가락 크기로 넓히되, 가까운 거점끼리는 겹치지 않게(가장 가까운 거점이 고른다)
    var ids = o.pick.ids.filter(function (id) { var q1 = pts[id]; return q1[0] >= vx && q1[0] <= vx + w && q1[1] >= vy && q1[1] <= vy + h; });
    ids.forEach(function (id) {
      var q1 = pts[id], dm = 1e9;
      ids.forEach(function (j) { if (j !== id) dm = Math.min(dm, Math.sqrt((pts[j][0] - q1[0]) * (pts[j][0] - q1[0]) + (pts[j][1] - q1[1]) * (pts[j][1] - q1[1]))); });
      s += '<circle class="sm-hit" data-a="' + pa + '" data-v="' + id + '" cx="' + q1[0].toFixed(1) + '" cy="' + q1[1].toFixed(1) + '" r="' + clamp(dm / 2, 2.4 * k, 7 * k).toFixed(2) + '" fill="#000" fill-opacity="0"/>';
    });
  }
  s += '</svg><div class="smap-l"><span><i style="background:' + G.factions[G.player].color + '">직</i>직할 ' + n0 + '</span>';""")
u.rep("""  return s + '</div>';
}
var DIR_KEYS = ['dev', 'arm', 'atk', 'sup'];""",
      """  return s + (o.pick ? '<span class="sm-tip">지도의 거점을 눌러도 고릅니다</span>' : '') + '</div>';
}
var DIR_KEYS = ['dev', 'arm', 'atk', 'sup'];""")

# (21) 칠 곳: 지도 + 목록
u.rep("""<p class="cap">지금 낼 수 있는 병력 <b>' + fmt(have) + '</b>. <b>필요</b>를 넘으면 군단장이 나섭니다.</p><div class="rows cptl">';""",
      """<p class="cap">지금 낼 수 있는 병력 <b>' + fmt(have) + '</b>. <b>필요</b>를 넘으면 군단장이 나섭니다.</p>' +
        smapHtml({ corps: cp.id, fit: L.map(function (x) { return x.b.id; }), pick: { a: 't', ids: L.map(function (x) { return x.b.id; }) }, tgt: cp.dir === 'atk' ? cp.target : -1 }) + '<div class="rows cptl">';      // v0.34(21 · 49)""")
# 보낼 곳
u.rep("""<p class="cap">병력 · 금 · 병량 · 병기를 한 달에 한 번 실어 보냅니다.</p><div class="rows">';""",
      """<p class="cap">병력 · 금 · 병량 · 병기를 한 달에 한 번 실어 보냅니다.</p>' + smapHtml({ corps: cp.id, pick: { a: 'd', ids: L.map(function (x) { return x.id; }) }, tgt: cp.dir === 'sup' ? cp.target : -1 }) + '<div class="rows">';      // v0.34(21 · 49)""")
# 넣을 거점
u.rep("""h = dlgHead(corpsName(cp) + ' — 넣을 거점') + '<div class="dlg-b">' + smapHtml({ corps: cp.id }) + '<div class="rows cpl">';""",
      """h = dlgHead(corpsName(cp) + ' — 넣을 거점') + '<div class="dlg-b">' + smapHtml({ corps: cp.id, pick: { a: 'b', ids: L.map(function (x) { return x.id; }) } }) + '<div class="rows cpl">';      // v0.34(49)""")
# 새 군단
u.rep("""<p class="cap">고른 거점을 군단장이 방침대로 다스립니다. 언제든 직할로 되돌릴 수 있습니다.</p>' + smapHtml({ sel: sel }) + '<div class="rows">';""",
      """<p class="cap">고른 거점을 군단장이 방침대로 다스립니다. 언제든 직할로 되돌릴 수 있습니다.</p>' + smapHtml({ sel: sel, pick: { a: 'b', ids: bs.map(function (x) { return x.id; }) } }) + '<div class="rows">';      // v0.34(49)""")
u.save()

s = F('src/style.css')
s.rep(".smap-l span.on { color: var(--ink); }", ".smap-l span.on { color: var(--ink); }\n.smap .sm-hit { cursor: pointer; -webkit-tap-highlight-color: transparent; }\n.smap .sm-hit:active { fill-opacity: .16; }\n.smap-l .sm-tip { flex: 1 1 100%; color: var(--ink-2); font-weight: 700; }")
s.save()
print('s5 ok')
