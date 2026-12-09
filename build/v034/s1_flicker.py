# -*- coding: utf-8 -*-
"""v0.34 (1) 조언창 · 대사창 · 메뉴의 깜빡임.
   찾은 것(실제 크롬에서 프레임을 받아 봄 — dev 기록): 창을 다시 그릴 때마다 '▼ 아래에 더 있습니다' 표시가 새로 만들어져
   0.16초 동안 스며들며 창의 아래 54px 를 가렸다 — 징병 · 건설을 마칠 때, 무장을 고를 때마다.
   함께 고친 것(휴대폰에서만 보일 수 있는 것 — 내 쪽에서는 다시 내지 못했다): 창을 다시 그리면 초상(blob 주소의 배경 그림)을 새 요소가 다시 불러온다
   → 그림 객체를 붙잡아 두어 다시 불러오지 않게 · 달라진 것이 없으면 다시 그리지 않게."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')
# 1) '아래에 더 있습니다': 붙이기 전에 재서, 켠 채로 붙인다(스며드는 전환이 일어나지 않는다) · 흔들림의 박자는 시계에 맞춘다(다시 그려도 튀지 않는다)
u.rep("""    if (!body.querySelector(':scope > .morehint')) {
      var h = document.createElement('div'); h.className = 'morehint'; h.setAttribute('aria-hidden', 'true'); h.innerHTML = '<i>▼ 아래에 더 있습니다</i>';""",
      """    if (!body.querySelector(':scope > .morehint')) {
      var on0 = body.scrollHeight - body.scrollTop - body.clientHeight > MORE_GAP;      // v0.34(1): 붙이기 전에 잰다 — 붙인 뒤에 켜면 다시 그릴 때마다 0.16초 스며들며 창의 아래쪽이 깜빡였다
      var h = document.createElement('div'); h.className = 'morehint' + (on0 ? ' on' : ''); h.setAttribute('aria-hidden', 'true'); h.innerHTML = '<i style="animation-delay:-' + (Date.now() % 1600) + 'ms">▼ 아래에 더 있습니다</i>';""")
# 2) 달라진 것이 없으면 다시 그리지 않는다(누른 뒤에는 언제나 다시 그린다 — delegate 가 _h 를 지운다)
u.rep("function showSheet(s) { SHEET = s; var el = $('sheet'); el.className = 'on' + (s.cls ? ' ' + s.cls : ''); el.innerHTML = s.render(); }",
      "function showSheet(s) { SHEET = s; var el = $('sheet'); el.className = 'on' + (s.cls ? ' ' + s.cls : ''); el._h = s.render(); el.innerHTML = el._h; }")
u.rep("""  var el = $('sheet'), body = el.querySelector('.sh-body'), st = body ? body.scrollTop : 0;
  el.innerHTML = SHEET.render();
  body = el.querySelector('.sh-body'); if (body) body.scrollTop = st;""",
      """  var el = $('sheet'), html = SHEET.render();
  if (el._h === html) return;                                        // v0.34(1): 달라진 것이 없으면 그대로 둔다(명령 하나에 두 번 다시 그리던 것 — 초상과 표시가 깜빡였다)
  var body = el.querySelector('.sh-body'), st = body ? body.scrollTop : 0;
  el._h = html; el.innerHTML = html;
  body = el.querySelector('.sh-body'); if (body) body.scrollTop = st;""")
u.rep("function hideSheet() { SHEET = null; var el = $('sheet'); el.className = ''; el.innerHTML = ''; }",
      "function hideSheet() { SHEET = null; var el = $('sheet'); el.className = ''; el.innerHTML = ''; el._h = null; }")
u.rep("""  var m = $('modal'); m.innerHTML = '<div class="dlg">' + MODAL.render() + '</div>'; m.classList.add('on');""",
      """  var m = $('modal'); m._h = '<div class="dlg">' + MODAL.render() + '</div>'; m.innerHTML = m._h; m.classList.add('on');""")
u.rep("""  var m = $('modal'), b = m.querySelector('.dlg-b'), st = b ? b.scrollTop : 0;
  m.innerHTML = '<div class="dlg">' + MODAL.render() + '</div>';
  b = m.querySelector('.dlg-b'); if (b) b.scrollTop = st;""",
      """  var m = $('modal'), html = '<div class="dlg">' + MODAL.render() + '</div>';
  if (m._h === html) return;                                         // v0.34(1)
  var b = m.querySelector('.dlg-b'), st = b ? b.scrollTop : 0;
  m._h = html; m.innerHTML = html;
  b = m.querySelector('.dlg-b'); if (b) b.scrollTop = st;""")
u.rep("    audioInit(); bgmKick(); sfx('ui');\n    if (a === 'close') { onClose(); return; }",
      "    audioInit(); bgmKick(); sfx('ui');\n    root._h = null;                                                    // v0.34(1): 누른 뒤의 다시 그리기는 언제나 한다(단추가 제 글을 바꿔 둔 것까지 되돌리도록)\n    if (a === 'close') { onClose(); return; }")
# 3) 초상 · 장면 그림을 붙잡아 둔다
u.rep("function porTag(o, cls) { var u = o ? POR_URL[o.por] : ''; return ", "function porTag(o, cls) { var u = o ? POR_URL[o.por] : ''; if (u) imgKeep(u); return ")
u.rep("function sceneTag(o) { var u = o ? sceneUrl(o.por) : ''; return ", "function sceneTag(o) { var u = o ? sceneUrl(o.por) : ''; if (u) imgKeep(u, 1); return ")
u.rep("  refreshHud(); showHome(); requestDraw(); playBgm(bgmForState());\n  advBrief(900);", "  refreshHud(); showHome(); requestDraw(); playBgm(bgmForState());\n  gameWarm();                                                  // v0.34(1 · 48): 이 판의 초상과 이름표 글꼴을 미리 받아 둔다\n  advBrief(900);")
u.save()

g = F('src/ui3d.js')
g.rep("/* 장면 초상(3:4): 처음 볼 때만 주소를 만든다. 장면이 없는 키는 '' */",
      """/* v0.34(1): 초상 · 장면 그림을 붙잡아 둔다. 창을 다시 그리면 새 요소가 같은 그림(blob 주소의 배경 그림)을 다시 찾는데, 그 그림을 쓰던 요소가 모두 사라진 뒤면
   브라우저가 그림을 다시 불러오느라 한두 장면 비었다가 뜬다(깜빡임 — 메모리가 빠듯한 휴대폰에서). 그림 객체를 하나씩 들고 있으면 다시 불러오지 않는다.
   dec = 큰 그림(장면)은 미리 풀어 둔다 */
var IMG_KEEP = {}, WARM = { g: null, t: 0 };
function imgKeep(u, dec) {
  if (!u) return;
  var im = IMG_KEEP[u];
  if (!im) { im = IMG_KEEP[u] = new Image(); im.decoding = 'async'; im.src = u; }
  if (dec && !im.dec && im.decode) { im.dec = 1; try { im.decode().catch(function () { /* */ }); } catch (e) { /* */ } }
}
/* 판에 들어설 때: 이 판에 나오는 무장의 초상을 조금씩 받아 두고(한 번에 24장), 이름표에 쓰는 글자의 글꼴을 미리 받는다(48) */
function gameWarm() {
  if (!G || WARM.g === G) return;
  WARM.g = G; clearTimeout(WARM.t);
  var os = G.officers, i = 0, g0 = G;
  (function step() {
    if (G !== g0) return;
    for (var n = 0; n < 24 && i < os.length; i++) { var o = os[i]; if (o.st !== 'dead' && POR_URL[o.por] && !IMG_KEEP[POR_URL[o.por]]) { imgKeep(POR_URL[o.por]); n++; } }
    if (i < os.length) WARM.t = setTimeout(step, 120);
  })();
  fontWarm();
}
/* 장면 초상(3:4): 처음 볼 때만 주소를 만든다. 장면이 없는 키는 '' */""")
g.save()
print('s1 ok')
