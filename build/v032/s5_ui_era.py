# -*- coding: utf-8 -*-
"""v0.32 (6) 시대 고르기 화면: 고른 시대를 크게(해 · 이름 · 한자 · 한 줄) + 그 시대의 세력 판도 지도.
   · 지도(eraMapHtml): 약식 지도(MAP3D.mini) 위에 거점마다 그 시대 주인의 빛깔 — 도시는 동그라미(둘레가 옅게 물든다), 관문은 네모.
     도시를 누르면 그 세력의 군주가 골라진다(아래 줄에서 고르는 것과 같다). 고른 세력은 붉은 테두리 + 도시 이름.
   · 지도 아래에 세력의 표(빛깔 · 군주 · 도시 수) — 눌러도 골라진다.
   · 시대 단추는 다섯 칸 두 줄(아홉 시대). 난이도 · 수명 · 군주의 줄 · [시작]은 0.31 그대로 아래에."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
u.rep("""      var h = dlgHead(S.year + '년 ' + S.name + ' — 군주를 고르세요') + '<div class="dlg-b"><div class="scn">';""",
      """      var h = dlgHead('새 판 — ' + S.year + '년 ' + S.name) + '<div class="dlg-b era"><div class="scn">';""")
u.rep("""      h += '</div><p class="scsub"><b>' + S.han + '</b> ' + S.sub + '</p><button type="button" class="lifeb'""",
      """      h += '</div><div class="era-card"><div class="era-t"><b class="era-y">' + S.year + '<small>년</small></b><div class="era-nn"><span class="era-n">' + S.name + '</span><span class="era-h">' + S.han + '</span></div></div><p class="scsub">' + S.sub + '</p>' +
        eraMapHtml(S, st.f) + '<div class="era-leg">' + info.map(function (x) { return '<button type="button" class="elg' + (st.f === x.i ? ' on' : '') + '" data-a="f" data-v="' + x.i + '"><i style="background:' + x.color + '"></i>' + x.n + '<small>' + x.cities.length + '</small></button>'; }).join('') + '</div>' +
        '<p class="era-hint">' + (st.f >= 0 ? '<b>' + info[st.f].n + '</b> — ' + info[st.f].cities.join(' · ') : '지도의 도시나 아래의 군주를 눌러 고르세요') + '</p></div>';      // v0.32(6)
      h += '<button type="button" class="lifeb'""")
u.rep("""function showIntro() {
  var F = G.factions[G.player], L = off(F.lord);""",
      """/* v0.32(6) 그 시대의 세력 판도: S = scenarioPeek 의 시대, sel = 고른 세력(-1 = 없음) */
function eraMapHtml(S, sel) {
  var WX = MAP3D.WX, WZ = MAP3D.WZ, own = {}, B = MAPDATA.bases, pts = [], i, j, f, blobs = '', dots = '', labs = '', hits = '';
  for (i = 0; i < S.factions.length; i++) for (j = 0; j < S.factions[i].cities.length; j++) own[S.factions[i].cities[j]] = i;
  for (var g in S.gates) if (S.gates[g] >= 0) own[g] = S.gates[g];
  for (i = 0; i < B.length; i++) pts.push(hexCenter(B[i].c, B[i].r));
  for (i = 0; i < B.length; i++) {                              // 물든 땅
    f = own[B[i].n]; if (f === undefined || B[i].k === 'gate') continue;
    blobs += '<circle cx="' + pts[i][0].toFixed(1) + '" cy="' + pts[i][1].toFixed(1) + '" r="19" fill="' + S.factions[f].color + '" opacity="' + (sel === f ? 0.5 : 0.24) + '"/>';
  }
  for (i = 0; i < B.length; i++) {                              // 거점
    f = own[B[i].n];
    var col = f === undefined ? '#b9b3a4' : S.factions[f].color, on = sel >= 0 && f === sel, gate = B[i].k === 'gate', x = pts[i][0], y = pts[i][1], r = gate ? 3.3 : (on ? 6.6 : 5.3);
    dots += gate ? '<rect x="' + (x - r).toFixed(1) + '" y="' + (y - r).toFixed(1) + '" width="' + (2 * r).toFixed(1) + '" height="' + (2 * r).toFixed(1) + '" fill="' + col + '" stroke="' + (on ? '#b5332a' : '#1b1a18') + '" stroke-width="' + (on ? 1.8 : 1) + '"/>'
      : '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + r + '" fill="' + col + '" stroke="' + (on ? '#b5332a' : '#1b1a18') + '" stroke-width="' + (on ? 2.3 : 1.1) + '"/>';
    if (on && !gate) labs += '<text class="em-n" x="' + x.toFixed(1) + '" y="' + (y + 16.5).toFixed(1) + '" font-size="10.5" text-anchor="middle">' + B[i].n + '</text>';
    if (f !== undefined && !gate) hits += '<circle class="em-hit" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="13" fill="#000" fill-opacity="0" data-a="f" data-v="' + f + '"/>';
  }
  for (i = 0; i < S.factions.length; i++) {                     // 군주의 이름: 도시가 둘 이상인 세력과 고른 세력만(본거지 위에)
    var Fc = S.factions[i]; if (Fc.cities.length < 2 && i !== sel) continue;
    var bi = baseByName(Fc.cities[0]); if (bi < 0) continue;
    labs += '<text class="em-f' + (i === sel ? ' on' : '') + '" x="' + pts[bi][0].toFixed(1) + '" y="' + (pts[bi][1] - 10).toFixed(1) + '" font-size="13" text-anchor="middle">' + Fc.n + '</text>';
  }
  return '<svg class="eramap" viewBox="0 0 ' + WX.toFixed(1) + ' ' + WZ.toFixed(1) + '" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="' + S.year + '년의 세력 판도"><image href="' + MAP3D.mini + '" x="0" y="0" width="' + WX + '" height="' + WZ + '" preserveAspectRatio="none" opacity="0.92"/>' + blobs + dots + labs + hits + '</svg>';
}
function showIntro() {
  var F = G.factions[G.player], L = off(F.lord);""")
u.save()

s = F('src/style.css')
s.s = s.s.rstrip('\n') + """

/* ---------- v0.32 시대 고르기 화면 ---------- */
.dlg-b.era .scn { grid-template-columns: repeat(5, 1fr); gap: 4px; margin-bottom: 6px; }
.dlg-b.era .scb { min-height: 42px; padding: 4px 1px 5px; }
.dlg-b.era .scb span { font-size: 10.5px; letter-spacing: -0.03em; }
.era-card { margin: 0 0 8px; padding: 9px 9px 7px; border: 1px solid var(--ink); border-radius: 2px; background: var(--paper-2); }
.era-t { display: flex; align-items: flex-end; gap: 11px; }
.era-y { font: 900 46px/0.92 var(--font-display); color: var(--ink); font-variant-numeric: tabular-nums; white-space: nowrap; }
.era-y small { font-size: 18px; margin-left: 2px; }
.era-nn { display: flex; flex-direction: column; min-width: 0; padding-bottom: 1px; }
.era-n { font: 900 23px/1.15 var(--font-display); color: var(--ink); white-space: nowrap; }
.era-h { font: 400 15px/1.25 var(--font-display); color: var(--seal); letter-spacing: .14em; white-space: nowrap; }
.era-card .scsub { margin: 7px 0 7px; font-size: 13px; }
.eramap { display: block; width: 100%; height: auto; border: 1px solid var(--ink); border-radius: 2px; background: #efe9db; touch-action: manipulation; -webkit-user-select: none; user-select: none; }
.eramap text { font-family: var(--font-display); font-weight: 900; fill: #1b1a18; stroke: #fbf6ea; stroke-width: 3.2px; paint-order: stroke; pointer-events: none; }
.eramap text.em-f.on { fill: #8f241d; }
.eramap text.em-n { font-family: var(--font-body); font-weight: 700; stroke-width: 2.8px; }
.eramap .em-hit { cursor: pointer; }
.era-leg { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 7px; }
.elg { display: inline-flex; align-items: center; gap: 4px; min-height: 30px; padding: 2px 7px 2px 5px; border: 1px solid var(--line-2); border-radius: 2px; background: var(--paper); font: 700 12px var(--font-body); color: var(--ink); white-space: nowrap; }
.elg i { flex: none; width: 11px; height: 11px; border: 1px solid #1b1a18; border-radius: 50%; }
.elg small { font-size: 10.5px; font-weight: 600; color: var(--ink-2); }
.elg.on { border-color: var(--seal); box-shadow: 0 0 0 1px var(--seal) inset; }
.era-hint { margin: 6px 0 0; font-size: 12px; line-height: 1.4; color: var(--ink-2); }
"""
s.save()
print('s5_ui_era ok')
