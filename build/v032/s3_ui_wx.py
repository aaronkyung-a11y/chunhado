# -*- coding: utf-8 -*-
"""v0.32 (19) 계절 · 날씨 · 바람 — 화면.
   · 지도 왼쪽 위의 표(#wx): 계절 · 날씨 · 바람이 부는 쪽의 화살표 · 세기. 누르면 지금의 효과와 열흘 뒤의 날씨.
   · 계절의 빛(#wxtint — 지도 위에 옅게) · 비와 눈(#wxfx — 바람 부는 쪽으로 기울어 내린다).
   · 화계 단추에 날씨의 몫(비 −20 · 순풍 +10) · 새 턴의 자막에 눈 · 비 · 강풍 · 도움말."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

h = F('src/index.html')
h.rep("""  <canvas id="map"></canvas>
""", """  <canvas id="map"></canvas>
  <div id="wxtint" aria-hidden="true"></div>
""")
h.rep("""  <div id="fx"></div>
""", """  <div id="fx"></div>
  <div id="wxfx" aria-hidden="true"><i class="wx-f1"></i><i class="wx-f2"></i></div>
""")
h.rep("""  <button id="ret" type="button" aria-label="보던 창으로 돌아가기"></button>
""", """  <button id="ret" type="button" aria-label="보던 창으로 돌아가기"></button>
  <button id="wx" type="button" aria-label="계절과 날씨" style="display:none"></button>
""")
h.save()

u = F('src/ui_panels.js')
u.rep("""  $('btnNext').style.display = facUnits(G.player).length ? '' : 'none';
  barFit();
}""", """  $('btnNext').style.display = facUnits(G.player).length ? '' : 'none';
  wxPaint();                                                     // v0.32 계절 · 날씨 · 바람
  barFit();
}""")
u.rep("""  ocardInit();                                                   // v0.18: 얼굴을 누르면 무장 카드""",
      """  ocardInit();                                                   // v0.18: 얼굴을 누르면 무장 카드
  $('wx').addEventListener('click', function () { if (!UI.busy && !UI.play) showWx(); });      // v0.32: 날씨 표""")
u.rep("""  setCaption(G.player, '<b>' + dateStr() + '</b> — 새 턴이 시작됩니다');""",
      """  setCaption(G.player, '<b>' + dateStr() + '</b> — 새 턴이 시작됩니다' + wxCap());""")
u.rep("""advMark(ployAdvice(u, pl, t)) + ' · 기력 ' + pl.cost : (u.morale < pl.cost ? '기력 부족'""",
      """advMark(ployAdvice(u, pl, t)) + ' · 기력 ' + pl.cost + (pl.id === 'fire' ? wxFireNote(u, t.u) : '') : (u.morale < pl.cost ? '기력 부족'""")

u.rep("""/* ---------- v0.31 기술 연구 ---------- */""",
      """/* ---------- v0.32 계절 · 날씨 · 바람 ---------- */
function wxArrow(x) {                                          // 바람이 부는 쪽을 가리키는 화살표(세기만큼 굵다)
  return '<svg class="wx-a" viewBox="-12 -12 24 24" width="18" height="18" style="transform:rotate(' + WIND_ANG[x.dir] + 'deg)" aria-hidden="true"><path d="M-9 0H7M2 -5L8 0L2 5" fill="none" stroke="currentColor" stroke-width="' + (1.6 + x.str * 0.7).toFixed(1) + '" stroke-linecap="round" stroke-linejoin="round"/></svg>';
}
function wxChip(x) { return '<b>' + SEASONS[x.s] + '</b><span class="wx-w">' + (x.snow ? '눈' : (x.rain ? '비' : '맑음')) + '</span>' + wxArrow(x) + '<span class="wx-s">' + WIND_STR[x.str] + '</span>'; }
function wxPaint() {
  var el = $('wx'), fx = $('wxfx'), tn = $('wxtint'); if (!el) return;
  if (!G || !wxOn()) { el.style.display = 'none'; el.removeAttribute('data-k'); if (fx) fx.className = ''; if (tn) tn.className = ''; return; }
  var x = wxNow(), key = x.s + '|' + (x.snow ? 2 : (x.rain ? 1 : 0)) + '|' + x.dir + '|' + x.str;
  el.style.display = '';
  if (el.getAttribute('data-k') !== key) {
    el.setAttribute('data-k', key);
    el.className = 's' + x.s + (x.str >= 3 ? ' gale' : '') + (x.rain || x.snow ? ' wet' : '');
    el.innerHTML = wxChip(x);
    el.setAttribute('aria-label', '계절과 날씨: ' + wxText(x));
    if (fx) {                                                   // 비 · 눈: 바람 부는 쪽으로 기울어 내린다(세기만큼 더 기울고 빠르다)
      var lean = [1, -1, 0.5, -0.5, 0.5, -0.5][x.dir] * (6 + x.str * 6);
      fx.className = x.snow ? 'snow' : (x.rain ? 'rain' : '');
      fx.style.setProperty('--lean', (-lean).toFixed(1) + 'deg');
      fx.style.setProperty('--spd', (x.snow ? 5.6 - x.str * 0.9 : 0.95 - x.str * 0.13).toFixed(2) + 's');
    }
  }
  if (tn) tn.className = 's' + x.s;
}
function wxCap() {                                             // 새 턴의 자막에 붙이는 말(눈 · 비 · 강풍일 때만)
  if (!wxOn()) return '';
  var x = wxNow(), a = []; if (x.snow) a.push('눈'); if (x.rain) a.push('비'); if (x.str >= 3) a.push(WIND_NAME[x.dir] + ' 강풍');
  return a.length ? ' · ' + a.join(' · ') : '';
}
function wxFireNote(u, tu) {                                   // 화계 단추에 적는 날씨의 몫
  var w = wxFireTerms(u, tu), a = [];
  if (w.rain) a.push((wxNow().snow ? '눈 −' : '비 −') + (-w.rain));
  if (w.wind) a.push(w.wind > 0 ? '순풍 +' + w.wind : '맞바람 −' + (-w.wind));
  return a.length ? ' · <span class="wxn">' + a.join(' · ') + '</span>' : '';
}
function wxEffects(x) {
  var L = [], wet = x.rain || x.snow, k = x.str * WX_K.windFire;
  if (x.s === 3) L.push('<b>겨울</b> — 눈길에 행군이 느려집니다(이동력 ×' + WX_K.snowMp + ' — 보병 ' + UNIT_TYPES.spear.mp + ' → ' + Math.round(UNIT_TYPES.spear.mp * WX_K.snowMp) + ' · 기병 ' + UNIT_TYPES.cav.mp + ' → ' + Math.round(UNIT_TYPES.cav.mp * WX_K.snowMp) + '). 3월에 풀립니다. 도착까지의 일수에는 이미 들어 있습니다.');
  if (wet) L.push('<b>' + (x.snow ? '눈' : '비') + '</b> — 불이 빨리 꺼지고 번지지 않습니다. 화계 성공률 −' + WX_K.rainFire + '.');
  if (x.str >= 3) L.push('<b>강풍</b> — ' + (wet ? '불이 더디게 꺼집니다.' : '불이 <b>꺼지지 않고 ' + WIND_TO[x.dir] + '쪽 칸으로 번집니다</b>(' + WX_K.galeSpread + '% · 숲은 ' + WX_K.galeForest + '%). 우리 부대와 시설이 그쪽에 있으면 조심하십시오.'));
  else if (x.str === 2 && !wet) L.push('<b>바람</b> — 불이 ' + WIND_TO[x.dir] + '쪽의 숲으로 번지기 쉽습니다(' + WX_K.windSpread + '%).');
  L.push('바람을 <b>등지고</b> 지르는 화계(' + WIND_TO[x.dir] + '쪽에 선 적에게)는 성공률 +' + k + ', 바람을 안고 지르면 −' + k + '.');
  return L;
}
function showWx() {
  if (!G || !wxOn()) return;
  var x = wxNow(), n = wxAt(G.turn + 1);
  showDialog({
    render: function () {
      return dlgHead('계절과 날씨') + '<div class="dlg-b"><div class="wx-now"><span class="wx-big s' + x.s + (x.str >= 3 ? ' gale' : '') + '">' + wxChip(x) + '</span><span class="wx-t">' + dateStr() + '<br>' + WIND_NAME[x.dir] + ' — ' + WIND_TO[x.dir] + '쪽으로 붑니다</span></div>' +
        '<ul class="wx-l"><li>' + wxEffects(x).join('</li><li>') + '</li></ul>' +
        '<div class="sec">열흘 뒤</div><div class="wx-now"><span class="wx-big s' + n.s + (n.str >= 3 ? ' gale' : '') + '">' + wxChip(n) + '</span><span class="wx-t">' + WIND_NAME[n.dir] + (n.s !== x.s ? ' — <b>' + SEASONS[n.s] + '이 옵니다</b>' : '') + '</span></div>' +
        '<p class="note">날씨는 온 천하에 같고 열흘마다 바뀝니다. 바람의 쪽은 30일, 세기는 20일쯤 이어집니다.</p></div>' +
        '<div class="dlg-f"><div class="pv">지도 왼쪽 위의 표가 지금의 날씨입니다</div><button class="btn pri" type="button" data-a="close">확인</button></div>';
    }, on: {}
  });
}

/* ---------- v0.31 기술 연구 ---------- */""")

u.rep("""  '<h3>외교</h3><p>거점 창의 [인재] 탭 → <b>[외교]</b>.""",
      """  '<h3>계절 · 날씨 · 바람</h3><p>지도 왼쪽 위의 표가 지금의 계절 · 날씨 · 바람입니다(화살표 = 바람이 부는 쪽). 누르면 지금의 효과와 <b>열흘 뒤의 날씨</b>가 나옵니다.</p><ul>' +
  '<li><b>겨울</b>(12 ~ 2월) — 행군이 느려집니다(이동력 ×' + WX_K.snowMp + '). 도착까지의 일수는 이것까지 셈한 값입니다.</li>' +
  '<li><b>비 · 눈</b> — 불이 빨리 꺼지고 번지지 않습니다. 화계 성공률 −' + WX_K.rainFire + '.</li>' +
  '<li><b>바람</b> — 등지고 지르는 화계는 세기마다 +' + WX_K.windFire + '(강풍 +' + (3 * WX_K.windFire) + '), 안고 지르면 그만큼 빠집니다.</li>' +
  '<li><b>강풍</b> — 불이 꺼지지 않고 바람 부는 쪽 칸으로 번집니다(' + WX_K.galeSpread + '% · 숲 ' + WX_K.galeForest + '%). 내 부대와 시설도 탑니다.</li></ul>' +
  '<h3>외교</h3><p>거점 창의 [인재] 탭 → <b>[외교]</b>.""")
u.save()

s = F('src/style.css')
s.s = s.s.rstrip('\n') + """

/* ---------- v0.32 계절 · 날씨 · 바람 ---------- */
#wxtint { position: absolute; inset: 0; pointer-events: none; transition: background-color 1.4s; }
#wxtint.s1 { background-color: #2f6b3a0f; } #wxtint.s2 { background-color: #a8641e17; } #wxtint.s3 { background-color: #ffffff30; }
#wxfx { position: absolute; inset: 0; pointer-events: none; overflow: hidden; display: none; }
#wxfx.rain, #wxfx.snow { display: block; }
#wxfx i { position: absolute; left: -35%; right: -35%; top: -35%; bottom: -35%; transform: rotate(var(--lean, 0deg)); }
#wxfx i::before { content: ''; position: absolute; left: 0; right: 0; top: -240px; bottom: 0; background-repeat: repeat; animation: wxfall var(--spd, 1s) linear infinite; will-change: transform; }
#wxfx.rain i.wx-f1::before { background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='240'%3E%3Cpath d='M15 10v26M52 70v30M88 130v24M30 170v28M104 40v22M70 200v28' stroke='%232a2927' stroke-opacity='.42' stroke-width='1.3' stroke-linecap='round'/%3E%3C/svg%3E"); background-size: 120px 240px; }
#wxfx.rain i.wx-f2::before { background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='80' height='120'%3E%3Cpath d='M12 8v16M44 52v18M66 90v14M28 100v12' stroke='%232a2927' stroke-opacity='.26' stroke-width='1' stroke-linecap='round'/%3E%3C/svg%3E"); background-size: 80px 120px; animation-duration: calc(var(--spd, 1s) * 1.4); }
#wxfx.snow i.wx-f1::before { background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='240'%3E%3Cg fill='%23fff' stroke='%236b655a' stroke-opacity='.55' stroke-width='.6'%3E%3Ccircle cx='15' cy='22' r='2.6'/%3E%3Ccircle cx='58' cy='84' r='2'/%3E%3Ccircle cx='96' cy='140' r='2.8'/%3E%3Ccircle cx='34' cy='186' r='2.2'/%3E%3Ccircle cx='104' cy='44' r='1.8'/%3E%3Ccircle cx='74' cy='214' r='2.4'/%3E%3C/g%3E%3C/svg%3E"); background-size: 120px 240px; }
#wxfx.snow i.wx-f2::before { background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='80' height='120'%3E%3Cg fill='%23fff' stroke='%236b655a' stroke-opacity='.4' stroke-width='.5'%3E%3Ccircle cx='12' cy='14' r='1.5'/%3E%3Ccircle cx='46' cy='58' r='1.3'/%3E%3Ccircle cx='68' cy='96' r='1.7'/%3E%3Ccircle cx='26' cy='104' r='1.2'/%3E%3C/g%3E%3C/svg%3E"); background-size: 80px 120px; animation-duration: calc(var(--spd, 5s) * 1.5); }
@keyframes wxfall { to { transform: translate3d(0, 240px, 0); } }
@media (prefers-reduced-motion: reduce) { #wxfx { display: none !important; } }
#wx { position: absolute; left: 8px; top: 92px; z-index: 5; display: flex; align-items: center; gap: 5px; height: 34px; padding: 0 9px 0 0; border: 1px solid var(--ink); border-radius: 2px; background: var(--paper); color: var(--ink); font: 700 12.5px var(--font-body); white-space: nowrap; box-shadow: 0 0 0 3px var(--paper), 0 0 0 4px var(--line-2), 0 4px 12px #1b1a1830; }
#wx b, .wx-big b { align-self: stretch; display: flex; align-items: center; padding: 0 8px; background: #5d7f4a; color: var(--paper); font: 900 13.5px var(--font-display); letter-spacing: .04em; }
#wx.s1 b, .wx-big.s1 b { background: #2f6b4f; } #wx.s2 b, .wx-big.s2 b { background: #9a5b1c; } #wx.s3 b, .wx-big.s3 b { background: #55606b; }
#wx .wx-a, .wx-big .wx-a { flex: none; }
#wx.gale .wx-a, #wx.gale .wx-s, .wx-big.gale .wx-a, .wx-big.gale .wx-s { color: var(--seal); }
#wx .wx-s, .wx-big .wx-s { font-weight: 800; }
#wx:active { background: var(--line-2); }
#ret.on ~ #wx, #app.picking #wx, #app.building #wx { display: none !important; }
.wx-now { display: flex; align-items: center; gap: 12px; margin: 2px 0 10px; }
.wx-big { display: inline-flex; align-items: center; gap: 6px; flex: none; height: 36px; padding-right: 10px; border: 1px solid var(--ink); border-radius: 2px; background: var(--paper); font: 700 14px var(--font-body); white-space: nowrap; }
.wx-t { font-size: 13.5px; line-height: 1.45; color: #4a463e; }
.wx-l { margin: 0 0 10px; padding-left: 18px; } .wx-l li { margin: 5px 0; line-height: 1.5; }
.wxn { color: var(--seal); font-weight: 700; }
"""
s.save()
print('s3_ui_wx ok')
