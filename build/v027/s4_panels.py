# -*- coding: utf-8 -*-
"""v0.27 s4 — 창 쪽(src/ui_panels.js) + 소리(src/ui3d.js) + 첫 화면(src/index.html)
 8 주군 부대의 호칭 · 37 병량/며칠치로 말 맞추기 · 4 도시의 무장 얼굴 줄 · 3 군단 약식 지도 · 50 탐색으로 찾은 사람을 아래 창에
 38 소리의 끝 · 48 첫 화면의 앱 설치 단추 · 49 불러오는 막대 · 화면 진단 · 14 막힌 행군 길의 한 줄"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

p = F('src/ui_panels.js')

# ---------- 8 주군이 이끄는 부대는 달리 부른다(보고 · 경고의 말에서만. 이름표와 제목은 '조조대' 그대로) ----------
p.rep("say: josa(uName(u), '이가') + ' 적과 맞닿아 있습니다. 명을 내리십시오.' });", "say: josa(uSay(u), '이가') + ' 적과 맞닿아 있습니다. 명을 내리십시오.' });")
p.rep("say: josa(uName(u), '이가') + ' ' + statusName(u.status) + '에 빠졌습니다.' });", "say: josa(uSay(u), '이가') + ' ' + statusName(u.status) + '에 빠졌습니다.' });")
p.rep("say: josa(uName(u), '이가') + ' 불길 속에 있습니다. 어서 빼내십시오.' });", "say: josa(uSay(u), '이가') + ' 불길 속에 있습니다. 어서 빼내십시오.' });")
p.rep("say: josa(uName(u), '이가') + ' 명을 기다립니다.' });", "say: josa(uSay(u), '이가') + ' 명을 기다립니다.' });")
p.rep("say: uName(u) + '의 군량이 ' + days(ft) + '분뿐입니다.' });", "say: uSay(u) + '의 병량이 ' + days(ft) + '치뿐입니다.' });")
p.rep("""function unitSheet(u) {
  var st = { acts: [] };""", """/* v0.27: 군사 · 무장이 말로 부대를 가리킬 때 — 내 군주가 몸소 이끄는 부대는 '조조대'라 하지 않고 돌려 부른다(턴과 부대에 따라 바뀐다). 그 밖의 부대는 이름 그대로 */
var LORD_UNIT = ['주군의 군대', '주군께서 이끄시는 본대', '본대', '주군의 본진'];
function uSay(u) { return (u && G && u.f === G.player && isLord(uLeader(u))) ? LORD_UNIT[(G.turn + u.id) % LORD_UNIT.length] : uName(u); }
function unitSheet(u) {
  var st = { acts: [] };""")

# ---------- 14 막힌 행군 길: 아래 창에 한 줄 ----------
p.rep("""            (x.aim ? '<p class="note aimn"><b class="hi">' + aimName(x) + ' 공격 명령</b> — 턴을 마칠 때마다 다가가고, 닿으면 알아서 칩니다</p>' : (x.dest >= 0 ? '<p class="note"><b class="hi">' + destName(x.dest) + ' 방면 행군 중</b>' + marchLeft(x) + '</p>' : '<p class="note">파란 칸 = 이동 · 적 = 공격 · <b>먼 곳을 누르면 그곳으로 행군</b> · 먼 적을 누르면 가서 칩니다</p>'));""",
      """            (x.aim ? '<p class="note aimn"><b class="hi">' + aimName(x) + ' 공격 명령</b> — 턴을 마칠 때마다 다가가고, 닿으면 알아서 칩니다</p>' : (x.dest >= 0 ? '<p class="note"><b class="hi">' + destName(x.dest) + ' 방면 행군 중</b>' + marchLeft(x) + '</p>' : '<p class="note">파란 칸 = 이동 · 적 = 공격 · <b>먼 곳을 누르면 그곳으로 행군</b> · 먼 적을 누르면 가서 칩니다</p>')) +
            ((UI.mpath && UI.mpath.id === x.id && UI.mpath.blk >= 0) ? '<p class="note fdw"><b class="bad">' + UI.mpath.blkT + '</b> — 길 위에 다른 부대가 서 있습니다. 비키지 않으면 그 앞에서 멈춥니다' + (x.aim ? '' : '(보라 실선 = 이번 턴에 가는 데까지)') + '</p>' : '');""")

# ---------- 4 도시를 고르면 그 도시의 무장(얼굴 줄 — 누르면 인재 탭) · 50 탐색으로 찾은 사람 ----------
# 놓는 자리 — 명령 단추를 밀어내지 않게: 무장 얼굴은 창 머리(제목 · 설명 아래 한 줄), 찾은 인재는 창 맨 위(등용하거나 닫으면 사라진다)
p.rep("""(mine ? ' · 대기 무장 ' + idleOfficers(b).length + '명' : '') + '</div></div><button class="x" data-a="close" type="button" aria-label="닫기">×</button></div><div class="sh-body">';""",
      """(mine ? ' · 대기 무장 ' + idleOfficers(b).length + '명' : '') + '</div>' + (mine && !baseCorps(b) ? offStrip(b) : '') + '</div><button class="x" data-a="close" type="button" aria-label="닫기">×</button></div><div class="sh-body">' + (mine ? foundCard(b) : '');""")
p.rep("""    order: function () { showOrderInfo(B()); },
""", """    order: function () { showOrderInfo(B()); },
    fndrec: function () { var b = B(), o = foundOf(b); if (o) flowRecruit(b, o); else { UI.found = null; refreshSheet(); } },      // v0.27: 탐색으로 찾은 사람을 그 자리에서 등용
    fndx: function () { UI.found = null; refreshSheet(); },
    ofs: function () { st.tab = 'men'; refreshSheet(); },      // 창 머리의 얼굴 줄 → 인재 탭
""")
p.rep("""function baseSheet(b0, tab0) {""", """/* v0.27(4): 이 거점에 있는 내 무장의 얼굴 — 창 머리의 제목 아래 한 줄(둥근 작은 얼굴 일곱까지 + 나머지 수). 얼굴을 누르면 그 무장의 카드, 줄을 누르면 인재 탭(이 거점의 무장만 나온다).
   0.26 까지는 도시를 골라도 누가 있는지 보이지 않아 인재 탭까지 들어가야 했다. 창의 높이는 그대로다(머리의 빈 자리에 놓는다 — 명령 단추가 밀려 내려가지 않는다) */
function offStrip(b) {
  var os = G.officers.filter(function (o) { return o.f === b.owner && o.st === 'active' && o.loc === b.id && o.unit === null; }), MAXF = innerWidth < 380 ? 6 : 7, h, i;
  if (!os.length) return '';
  os.sort(function (x, y) { return (isLord(y) ? 1000 : 0) + (y.ldr + y.war + y.int + y.pol) / 4 - (isLord(x) ? 1000 : 0) - (x.ldr + x.war + x.int + x.pol) / 4; });
  h = '<div class="ofs" data-a="ofs" aria-label="이 거점의 무장 ' + os.length + '명">';
  for (i = 0; i < os.length && i < MAXF; i++) h += porTag(os[i], 'mn' + (os[i].acted ? ' dim' : ''));
  return h + (os.length > MAXF ? '<small>+' + (os.length - MAXF) + '</small>' : '') + '<i class="go">›</i></div>';
}
/* v0.27(50): 탐색으로 방금 찾은 사람 — 아직 이 거점의 재야로 있으면 아래 창 맨 위에 띄운다(누르면 곧바로 등용할 사람을 고른다) */
function foundOf(b) { var f = UI.found, o = (f && f.b === b.id) ? off(f.o) : null; return (o && o.st === 'free' && o.loc === b.id) ? o : null; }
function foundCard(b) {
  var o = foundOf(b); if (!o) return '';
  return '<div class="fnd"><button class="x" data-a="fndx" type="button" aria-label="닫기">×</button><div class="rows">' + offRow(o, { a: 'fndrec', badge: '찾은 인재', rt: '<b class="hi">등용 ›</b>' }) + '</div></div>';
}
function baseSheet(b0, tab0) {""")
p.rep("""      if (r.found !== undefined) { sfx('good'); done(r, josa(off(r.found).n, '을를') + ' 찾았습니다' + tail, '', os[0], 'found', off(r.found).n); }""",
      """      if (r.found !== undefined) { sfx('good'); UI.found = { b: b.id, o: r.found }; done(r, josa(off(r.found).n, '을를') + ' 찾았습니다' + tail, '', os[0], 'found', off(r.found).n); }      // v0.27: 찾은 사람을 아래 창에도 띄운다""")
# 등용: 대상을 바로 주고 부를 수 있게(direct)
p.rep("""function flowRecruit(b) {
  var here = freeOfficers(b).concat(baseCaptives(b).filter(function (o) { return o.capF === b.owner; })), far = poachTargets(b);""",
      """function flowRecruit(b, direct) {                              // direct(v0.27): 대상을 이미 골랐다(탐색으로 찾은 사람) — 목록을 거치지 않고 보낼 사람부터 고른다
  var here = freeOfficers(b).concat(baseCaptives(b).filter(function (o) { return o.capF === b.owner; })), far = poachTargets(b);""")
p.rep("""    on: { srt: function (el) { srt = el.getAttribute('data-v'); refreshDialog(); var bd = document.querySelector('#modal .dlg-b'); if (bd) bd.scrollTop = 0; }, t: function (el) {
      var t = off(+el.getAttribute('data-v')), w = why(t), farT = t.st === 'active';
      if (w) return toast(t.n + ' — ' + w + (farT && !askWait(t) ? '이라 응하지 않습니다' : ''));""",
      """    on: { srt: function (el) { srt = el.getAttribute('data-v'); refreshDialog(); var bd = document.querySelector('#modal .dlg-b'); if (bd) bd.scrollTop = 0; }, t: function (el) { pickFor(off(+el.getAttribute('data-v'))); } }
  };
  function pickFor(t) {
      var w = why(t), farT = t.st === 'active';
      if (w) return toast(t.n + ' — ' + w + (farT && !askWait(t) ? '이라 응하지 않습니다' : ''));""")
p.rep("""          if (ok) { here = freeOfficers(b).concat(baseCaptives(b).filter(function (o) { return o.capF === b.owner; })); far = poachTargets(b); }
          return ok;
        });
    } }
  });
}""", """          if (ok) { here = freeOfficers(b).concat(baseCaptives(b).filter(function (o) { return o.capF === b.owner; })); far = poachTargets(b); }
          return ok;
        });
  }
  if (direct) { if (!idleOfficers(b).length) return toast('쉬는 무장이 없어 지금은 권할 수 없습니다'); pickFor(direct); return; }
  showDialog(DLG);
}""")
p.rep("""  function mixo(a, x) { for (var k in x) a[k] = x[k]; return a; }
  showDialog({
    render: function () {
      var idle = idleOfficers(b).length, i, t, w, h = dlgHead('등용 — 누구를 부를까요') + '<div class="dlg-b">';""",
      """  function mixo(a, x) { for (var k in x) a[k] = x[k]; return a; }
  var DLG = {
    render: function () {
      var idle = idleOfficers(b).length, i, t, w, h = dlgHead('등용 — 누구를 부를까요') + '<div class="dlg-b">';""")

# ---------- 3 군단 배속: 약식 지도 ----------
p.rep("""/* ---------- 군단(v0.10) ---------- */
""", """/* ---------- 군단(v0.10) ---------- */
/* v0.27(3) 약식 지도: 내 거점이 어느 군단에 들어 있는지 한눈에. 직할 = 세력의 색 네모에 '직', 군단 = 군단마다 정해진 빛깔의 동그라미에 번호.
   o = { cur: 지금 보는 거점 id(붉은 고리) · corps: 그 군단의 거점을 굵게 · sel: {id: 1}(고른 거점) }.  내 거점을 모두 담는 네모만 잘라 보인다(둘레의 다른 세력 거점은 옅은 점) */
var CORPS_COL = ['#8a5a12', '#3d6b4f', '#6b3d7a', '#8a3a2a', '#2f6f78', '#2f5f8a', '#5a5a5a'];
function hueOf(hex) { var c = rgbOf(hex), mx = Math.max(c[0], c[1], c[2]), mn = Math.min(c[0], c[1], c[2]), d = mx - mn, h; if (d < 12) return -1; h = mx === c[0] ? ((c[1] - c[2]) / d) % 6 : (mx === c[1] ? (c[2] - c[0]) / d + 2 : (c[0] - c[1]) / d + 4); return (h * 60 + 360) % 360; }
function corpsCol(cp) {                                        // 군단의 빛깔: 내 세력의 색과 비슷한 것은 건너뛴다(직할과 헷갈리지 않게)
  var fh = hueOf(G.factions[G.player].color), pal = CORPS_COL.filter(function (c) { var h = hueOf(c), dd = Math.abs(h - fh); return fh < 0 || h < 0 || Math.min(dd, 360 - dd) > 34; });
  return pal[((cp.n || 1) - 1) % pal.length];
}
function smapHtml(o) {
  o = o || {};
  var mine = facBases(G.player), i, x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, pts = [], WX = MAP3D.WX, WZ = MAP3D.WZ;
  for (i = 0; i < G.bases.length; i++) { var p0 = hexCenter(G.bases[i].c, G.bases[i].r); pts.push(p0); if (G.bases[i].owner === G.player) { x0 = Math.min(x0, p0[0]); x1 = Math.max(x1, p0[0]); y0 = Math.min(y0, p0[1]); y1 = Math.max(y1, p0[1]); } }
  if (!mine.length) return '';
  var AR = 1.7, w = Math.max((x1 - x0) * 1.25 + 26, ((y1 - y0) * 1.25 + 22) * AR, 70), h = w / AR;
  if (w > WX) { w = WX; h = w / AR; }
  var vx = clamp((x0 + x1) / 2 - w / 2, 0, Math.max(0, WX - w)), vy = clamp((y0 + y1) / 2 - h / 2, 0, Math.max(0, WZ - h)), k = w / 100, n0 = 0, cnt = {};
  var s = '<svg class="smap" viewBox="' + vx.toFixed(1) + ' ' + vy.toFixed(1) + ' ' + w.toFixed(1) + ' ' + h.toFixed(1) + '" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice" role="img" aria-label="군단 약식 지도"><image href="' + MAP3D.mini + '" x="0" y="0" width="' + WX + '" height="' + WZ + '" preserveAspectRatio="none" opacity="0.85"/>';
  for (i = 0; i < G.bases.length; i++) {                        // 남의 거점: 옅은 점
    var b = G.bases[i], q = pts[i]; if (b.owner === G.player || q[0] < vx || q[0] > vx + w || q[1] < vy || q[1] > vy + h) continue;
    s += '<circle cx="' + q[0].toFixed(1) + '" cy="' + q[1].toFixed(1) + '" r="' + (0.9 * k).toFixed(2) + '" fill="' + (b.owner >= 0 ? G.factions[b.owner].color : '#a8a295') + '" stroke="#1b1a18" stroke-width="' + (0.18 * k).toFixed(2) + '" opacity="0.7"/>';
  }
  for (i = 0; i < G.bases.length; i++) {                        // 내 거점: 네모 + 번호(직할은 '직') + 이름
    b = G.bases[i]; q = pts[i]; if (b.owner !== G.player) continue;
    var cp = baseCorps(b), col = cp ? corpsCol(cp) : G.factions[G.player].color, sz = (b.kind === 'gate' ? 3.6 : 4.6) * k, on = (o.sel && o.sel[b.id]) || (o.corps && cp && cp.id === o.corps), key = cp ? 'c' + cp.id : 'd';
    cnt[key] = (cnt[key] || 0) + 1; if (!cp) n0++;
    if (o.cur === b.id) s += '<circle cx="' + q[0].toFixed(1) + '" cy="' + q[1].toFixed(1) + '" r="' + (4.6 * k).toFixed(2) + '" fill="none" stroke="#b5332a" stroke-width="' + (0.9 * k).toFixed(2) + '"/>';
    s += '<rect x="' + (q[0] - sz / 2).toFixed(1) + '" y="' + (q[1] - sz / 2).toFixed(1) + '" width="' + sz.toFixed(2) + '" height="' + sz.toFixed(2) + '" rx="' + ((cp ? sz / 2 : 0.6 * k)).toFixed(2) + '" fill="' + col + '" stroke="' + (on ? '#b5332a' : '#fbf6ea') + '" stroke-width="' + ((on ? 0.9 : 0.5) * k).toFixed(2) + '"/>' +
      '<text x="' + q[0].toFixed(1) + '" y="' + (q[1] + 1.05 * k).toFixed(1) + '" font-size="' + (2.9 * k).toFixed(2) + '" text-anchor="middle" fill="#fbf6ea" font-weight="800">' + (cp ? cp.n : '직') + '</text>' +
      '<text class="sm-n" x="' + q[0].toFixed(1) + '" y="' + (q[1] + sz / 2 + 3.0 * k).toFixed(1) + '" font-size="' + (2.7 * k).toFixed(2) + '" text-anchor="middle" stroke-width="' + (0.7 * k).toFixed(2) + '">' + b.n + '</text>';
  }
  s += '</svg><div class="smap-l"><span><i style="background:' + G.factions[G.player].color + '">직</i>직할 ' + n0 + '</span>';
  corpsAll().forEach(function (c) { s += '<span' + (o.corps === c.id ? ' class="on"' : '') + '><i class="r" style="background:' + corpsCol(c) + '">' + c.n + '</i>' + corpsName(c) + ' ' + (cnt['c' + c.id] || 0) + '</span>'; });
  return s + '</div>';
}
""")
p.rep("""        h += '<p class="note">직할 거점입니다. 군단에 맡기면 군단장이 <b>방침</b>대로 다스리고, 언제든 직할로 되돌릴 수 있습니다.</p><div class="rows">';""",
      """        h += '<p class="note">직할 거점입니다. 군단에 맡기면 군단장이 <b>방침</b>대로 다스리고, 언제든 직할로 되돌릴 수 있습니다.</p>' + smapHtml({ cur: b.id }) + '<div class="rows">';""")
p.rep("""      h += '<div class="sec">거점 <em class="cnt">' + bs.length + '</em><button class="btn sm" type="button" data-a="add">+ 넣기</button></div><div class="rows cpl">';""",
      """      h += '<div class="sec">거점 <em class="cnt">' + bs.length + '</em><button class="btn sm" type="button" data-a="add">+ 넣기</button></div>' + smapHtml({ corps: cp.id }) + '<div class="rows cpl">';""")
p.rep("""h = dlgHead(corpsName(cp) + ' — 넣을 거점') + '<div class="dlg-b"><div class="rows cpl">';""", """h = dlgHead(corpsName(cp) + ' — 넣을 거점') + '<div class="dlg-b">' + smapHtml({ corps: cp.id }) + '<div class="rows cpl">';""")
p.rep("""<p class="cap">고른 거점을 군단장이 방침대로 다스립니다. 언제든 직할로 되돌릴 수 있습니다.</p><div class="rows">';""", """<p class="cap">고른 거점을 군단장이 방침대로 다스립니다. 언제든 직할로 되돌릴 수 있습니다.</p>' + smapHtml({ sel: sel }) + '<div class="rows">';""")

# ---------- 37 말 맞추기: 군량 → 병량 · '며칠분' → '며칠치' ----------
p.rep("')이 군량(분기 −'", "')이 드는 양(분기 −'")
p.rep("'의 병량 수입이 군량에 못 미칩니다. 농장을 지으십시오.'", "'의 병량 수입이 드는 양에 못 미칩니다. 농장을 지으십시오.'")
p.rep("'. 군량을 더 짧게 고르거나 [있는 만큼 싣기], 아니면 병력을 줄이세요'", "'. 기간을 더 짧게 고르거나 [있는 만큼 싣기], 아니면 병력을 줄이세요'")
p.rep("호송 병력의 군량 80일분은 고르지 않아도 실립니다", "호송 병력이 먹을 병량 80일치는 고르지 않아도 실립니다")
n_g = p.s.count('군량'); p.s = p.s.replace('군량', '병량')
n_b = len(re.findall(r"\+ '분(?!기)", p.s)); p.s = re.sub(r"\+ '분(?!기)", "+ '치", p.s)
assert "+ '분" not in p.s.replace("+ '분기", ''), '분이 남았다'
p.rep("+ '치을 골랐습니다</b>'", "+ '치를 골랐습니다</b>'")       # 토씨
n_y = p.s.count('열흘분'); p.s = p.s.replace('열흘분', '열흘치')
print('  37: 군량→병량 %d곳 · 일분→일치 %d곳 · 열흘분→열흘치 %d곳' % (n_g, n_b, n_y))

# ---------- 48 첫 화면의 앱 설치 단추 ----------
p.rep("""function shareGame() { showShare(); }""", """function shareGame() { showShare(); }
/* v0.27(48) 앱 설치 단추: 첫 화면에 늘 낸다(이미 앱으로 열렸으면 숨긴다). 0.26 까지는 앱 주소에서, 그것도 브라우저가 설치를 받아 줄 때(안드로이드 크롬)만 나왔다.
   누르면 — ① 브라우저가 설치 창을 내줄 수 있으면 곧바로 그 창  ② 앱 주소인데 설치 창이 없는 곳(아이폰 · 다른 브라우저)이면 손으로 하는 길을 그림과 함께
           ③ 앱 주소가 아닌 곳(Claude 아티팩트 · 파일)이면 앱 주소를 알려 준다 — 설치는 그 주소에서만 된다 */
var INSTALL = { ask: null, done: false };
function inAppMode() { try { return matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches || navigator.standalone === true; } catch (e) { return false; } }
function onAppUrl() { try { return !!document.querySelector('link[rel="manifest"]') && /^https?:$/.test(location.protocol); } catch (e) { return false; } }
function isIOS() { var ua = navigator.userAgent || ''; return /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1); }
function installBtn() { var b = $('tInstall'); if (b) b.hidden = inAppMode() || INSTALL.done; }
window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); INSTALL.ask = e; installBtn(); });
window.addEventListener('appinstalled', function () { INSTALL.ask = null; INSTALL.done = true; installBtn(); });
function installGo() {
  if (INSTALL.ask) {
    var a = INSTALL.ask; INSTALL.ask = null;
    try { a.prompt(); if (a.userChoice && a.userChoice.then) a.userChoice.then(function (c) { if (c && c.outcome === 'accepted') { INSTALL.done = true; installBtn(); } }); } catch (e) { showInstallHelp(); }
    return;
  }
  showInstallHelp();
}
var ICO_SHARE = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M12 3v12M8 6.5 12 3l4 3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M7 10H5.5v10.5h13V10H17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
var ICO_ADD = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="3.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 8v8M8 12h8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
var ICO_DOTS = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="12" cy="5" r="1.9" fill="currentColor"/><circle cx="12" cy="12" r="1.9" fill="currentColor"/><circle cx="12" cy="19" r="1.9" fill="currentColor"/></svg>';
function showInstallHelp() {
  var here = onAppUrl(), ios = isIOS();
  showDialog({
    render: function () {
      var h = dlgHead('이 폰에 앱으로 설치') + '<div class="dlg-b ins">';
      if (!here) {
        h += '<p>앱 설치는 <b>앱 주소</b>에서만 됩니다. 아래 주소를 ' + (ios ? '<b>사파리</b>' : '<b>크롬</b> 같은 브라우저') + '로 열고, 첫 화면의 <b>[이 폰에 앱으로 설치]</b>를 누르세요.</p>' +
          '<input class="shurl" id="inU" type="text" readonly value="' + SHARE_URL + '">' +
          '<div class="cmds c2"><button class="cmd pri" type="button" data-a="copy"><b>주소 복사</b></button><a class="cmd" href="' + SHARE_URL + '" target="_blank" rel="noopener"><b>주소 열기</b><small>새 창</small></a></div>' +
          '<div class="qrw">' + qrSvg(SHARE_QR) + '<small>다른 기기라면 카메라로 QR을 비추면 됩니다</small></div>' +
          '<p class="note">저장은 여는 곳마다 따로입니다. 하던 판은 [공유 → 세이브 파일 보내기]로 옮길 수 있습니다.</p>';
      } else if (ios) {
        h += '<p>아이폰 · 아이패드는 <b>사파리</b>에서 손으로 더합니다.</p><ol class="ins-s"><li><i>' + ICO_SHARE + '</i><span>화면 아래(또는 위)의 <b>공유</b> 단추를 누릅니다</span></li><li><i>' + ICO_ADD + '</i><span>목록을 내려 <b>홈 화면에 추가</b>를 고릅니다</span></li><li><i class="t">추가</i><span>오른쪽 위의 <b>추가</b>를 누르면 홈 화면에 천하도가 생깁니다</span></li></ol>' +
          '<p class="note">카카오톡 · 네이버 앱 안에서 연 화면에는 이 메뉴가 없습니다 — 사파리로 다시 여세요.</p>';
      } else {
        h += '<p>이 브라우저는 설치 창을 바로 띄워 주지 않습니다. 메뉴에서 손으로 더할 수 있습니다.</p><ol class="ins-s"><li><i>' + ICO_DOTS + '</i><span>브라우저의 <b>메뉴</b>(오른쪽 위 점 세 개)를 엽니다</span></li><li><i>' + ICO_ADD + '</i><span><b>앱 설치</b> 또는 <b>홈 화면에 추가</b>를 고릅니다</span></li></ol>' +
          '<p class="note">이미 설치했다면 홈 화면의 천하도 아이콘으로 여세요. 카카오톡 같은 앱 안에서 연 화면이면 크롬으로 다시 여세요.</p>';
      }
      return h + '</div>';
    },
    on: { copy: function () { if (copyText(SHARE_URL, $('inU'))) toast('주소를 복사했습니다'); else toast('복사가 막혀 있습니다 — 주소를 길게 눌러 복사하세요', 3200); } }
  }, !!MODAL);
}""")
p.rep("""  $('tShare').addEventListener('click', function () { audioInit(); sfx('ui'); shareGame(); });
""", """  $('tShare').addEventListener('click', function () { audioInit(); sfx('ui'); shareGame(); });
  if ($('tInstall')) { $('tInstall').addEventListener('click', function () { audioInit(); sfx('ui'); installGo(); }); installBtn(); }      // v0.27: 첫 화면의 앱 설치 단추
""")
p.rep("""휴대폰 브라우저에서 <b>aaronkyung-a11y.github.io/chunhado</b> 를 열면 제목 화면에 <b>앱으로 설치</b> 단추가 나옵니다(안 나오면 브라우저 메뉴의 <b>홈 화면에 추가</b>).""",
      """첫 화면의 <b>이 폰에 앱으로 설치</b>를 누르세요. 앱 주소(<b>aaronkyung-a11y.github.io/chunhado</b>)를 안드로이드 크롬으로 열었다면 설치 창이 바로 뜨고, 아이폰 · 다른 브라우저에서는 손으로 하는 길(공유 → <b>홈 화면에 추가</b>)을 알려 줍니다. Claude 안에서 연 화면이라면 앱 주소를 알려 줍니다 — 설치는 그 주소에서만 됩니다.""")

# ---------- 도움말에도 적는다 ----------
p.rep("""거점 이름표의 붉은 낙관 숫자는 아직 일하지 않은 무장 수입니다. 부대 이름표에는 주장의 얼굴이 붙습니다.</p>' +""",
      """거점 이름표의 붉은 낙관 숫자는 아직 일하지 않은 무장 수입니다. 부대 이름표에는 주장의 얼굴이 붙습니다. <b>이름표를 눌러도</b> 그 성 · 부대를 고릅니다.</p>' +
  '<p><b>부대가 몰려 있을 때</b> — 멀리 볼수록 이름표가 줄어듭니다(병력은 7.6만처럼 줄여 적고, 고른 부대만 끝자리까지 적습니다). 내 부대의 이름표는 <b>둥글고</b> 남의 부대는 <b>모납니다</b>. 부대를 고르면 그 둘레의 다른 이름표가 흐려집니다. 겹쳐서 가려진 부대는 <b>같은 자리를 다시 눌러</b> 다음 것으로 넘어가거나, <b>길게 눌러</b> 그 둘레의 부대 · 거점 목록에서 고르세요.</p>' +
  '<p><b>화면 진단</b> — 멈춰 있을 때는 지도를 기기 해상도(3배까지)로 다시 그립니다. 흐리거나 느리면 메뉴의 화면 진단에서 해상도 · 그리는 시간을 보고, 거기서 끌 수 있습니다.</p>' +""")
p.rep("""내 성이나 빈 성으로 보내려면 그 성을 누르고 맨 위의 <b>이 성으로 행군</b>을 누르세요.</p>' +""",
      """내 성이나 빈 성으로 보내려면 그 성을 누르고 맨 위의 <b>이 성으로 행군</b>을 누르세요. 고른 부대의 갈 길은 <b>보랏빛</b>으로 보입니다 — 실선은 이번 턴에 가는 데까지, 점선은 그 뒤입니다(파란 칸은 이번 턴에 갈 수 있는 곳). 길 위에 다른 세력의 부대가 서 있으면 그 칸이 붉고 <b>적에게 막힘</b>이라고 뜹니다.</p>' +""")
p.rep("""'<h3>도시와 시설</h3><p>도시를 누르면 명령 창이 열립니다. <b>건설</b> 탭을 열면""", """'<h3>도시와 시설</h3><p>도시를 누르면 명령 창이 열립니다. 창 머리에 <b>그 도시에 있는 무장의 얼굴</b>이 보입니다(얼굴을 누르면 그 무장의 카드, 줄을 누르면 인재 탭). <b>건설</b> 탭을 열면""")

# ---------- 49 불러오는 막대: 다 떴으면 걷는다 ----------
p.rep("""  requestAnimationFrame(tick);
}
(function () {
  var hot = window.claude && window.claude.hot;""", """  requestAnimationFrame(tick);
  ldDone();
}
/* v0.27(49): 첫 화면의 불러오는 막대(src/index.html 의 #ld · LD)를 걷는다 — 지도 그림까지 다 풀렸을 때(R3.ready). 8초가 지나도 안 풀리면 그냥 걷는다 */
function ldDone() {
  var el = $('ld'), t0 = performance.now(); if (!el) return;
  if (typeof LD === 'function') LD(96);
  (function wait() {
    if ((R3 && R3.ready) || performance.now() - t0 > 8000) { if (typeof LD === 'function') LD(100); el.classList.add('off'); setTimeout(function () { el.style.display = 'none'; }, 400); return; }
    setTimeout(wait, 60);
  })();
}
(function () {
  var hot = window.claude && window.claude.hot;""")

# ---------- 화면 진단(메뉴) ----------
p.rep("""<button class="cmd" type="button" data-a="help"><b>도움말</b></button><button class="cmd" type="button" data-a="share"><b>공유</b></button>' +""",
      """<button class="cmd" type="button" data-a="help"><b>도움말</b></button><button class="cmd" type="button" data-a="share"><b>공유</b></button><button class="cmd" type="button" data-a="diag"><b>화면 진단</b><small>해상도 · 속도</small></button>' +""")
p.rep("""      help: function () { showHelp(); },
      share: function () { shareGame(); },
      title: function () {""", """      help: function () { showHelp(); },
      share: function () { shareGame(); },
      diag: function () { showDiag(); },
      title: function () {""")
p.rep("""/* ---------- 저장 ---------- */
function saveOpts() {""", """/* v0.27 화면 진단: 지도가 흐리거나 느릴 때 무엇 때문인지 보이는 숫자들(추정이 아니라 이 기기에서 지금 잰 값). 1초마다 다시 읽는다 */
function diagRows() {
  var rd = R3 && R3.renderer, gl = rd ? rd.getContext() : null, cap = rd ? rd.capabilities : null, dpr = window.devicePixelRatio || 1, rows = [], c = $('map');
  function row(k, v, bad) { rows.push('<div class="dg' + (bad ? ' bad' : '') + '"><span>' + k + '</span><b>' + v + '</b></div>'); }
  row('화면(CSS 점)', innerWidth + ' × ' + innerHeight);
  row('기기 화소 비율', (Math.round(dpr * 100) / 100) + '배');
  row('지도를 그리는 비율', PXR.cur + '배 <small>(움직일 때 ' + PXR.lo + ' · 멈추면 ' + PXR.hi + ')</small>', PXR.hi < Math.min(dpr, 3) - 0.01);
  row('지도 그림판', c ? c.width + ' × ' + c.height + ' 점' : '—');
  row('지난 1초에 그린 장 수', DIAG.fps + '장 <small>(멈춰 있으면 적다)</small>');
  row('한 장 그리는 시간', (Math.round(DIAG.ms * 10) / 10) + 'ms', DIAG.ms > 33);
  row('WebGL', cap ? (cap.isWebGL2 ? '2' : '1') + ' · 텍스처 ' + cap.maxTextureSize + ' · 한 번에 ' + cap.maxTextures + '장' : '—', !!cap && !cap.isWebGL2);
  row('이름표 그림 배율', (typeof LQ !== 'undefined' ? LQ * 2 : 2) + '배');
  var sp = typeof SPRITES !== 'undefined' && SPRITES.u_cav ? SPRITES.u_cav.w + ' · 성 ' + SPRITES.city_L.w : '—';
  row('부대 · 성 그림 폭', sp + ' 점');
  if (window.HITILE && window.HITILE.base) row('가까이 볼 때의 바탕 조각', (HT.on ? '켜짐' : '꺼짐') + ' · 받음 ' + HT.loaded + ' · 실패 ' + HT.fail + (cam.z < HI_Z ? ' <small>(확대 ' + HI_Z + ' 부터 받는다 — 지금 ' + cam.z.toFixed(2) + ')</small>' : ''), !HT.on || (HT.fail > 0 && !HT.loaded));
  else row('가까이 볼 때의 바탕 조각', '이 판에는 없음 <small>(한 파일짜리 판)</small>');
  row('확대', cam.z.toFixed(2) + ' <small>(' + Z_MIN + ' ~ ' + Z_MAX + ')</small>');
  return rows.join('');
}
function showDiag() {
  var iv = setInterval(function () { if (!MODAL || !MODAL.diag) { clearInterval(iv); return; } var e = document.querySelector('#modal .dgs'); if (e) e.innerHTML = diagRows(); }, 1000);      // 숫자 줄만 다시 쓴다(단추는 그대로 — 누르는 중에 바뀌지 않게)
  showDialog({
    render: function () {
      return dlgHead('화면 진단') + '<div class="dlg-b dgb"><div class="dgs">' + diagRows() + '</div>' +
        '<div class="cmds c1"><button class="cmd" type="button" data-a="sharp"><b>멈췄을 때 선명하게 ' + (UI.sharp === false ? '꺼짐' : '켜짐') + '</b><small>기기 해상도로 다시 그린다(3배까지) — 느리거나 뜨거워지면 끄세요</small></button></div>' +
        '<p class="note">지도가 흐리면 — 그리는 비율이 기기 비율보다 낮은지, 바탕 조각이 실패하지 않는지 보세요. 붉은 줄이 문제가 될 만한 곳입니다.</p>' +
        '<p class="note dgu">' + String(navigator.userAgent || '').replace(/</g, '&lt;') + '</p></div>';
    },
    diag: true,
    on: { sharp: function () { UI.sharp = UI.sharp === false; saveOpts(); resize(); requestDraw(); refreshDialog(); } }
  }, true);
}
/* ---------- 저장 ---------- */
function saveOpts() {""")
p.rep("tback: !!UI.tback, video: UI.video !== false })); } catch (e) { /* */ } }", "tback: !!UI.tback, video: UI.video !== false, sharp: UI.sharp !== false })); } catch (e) { /* */ } }")
p.rep("""    if (o.video === false) UI.video = false;                   // v0.19: 영상 끔
""", """    if (o.video === false) UI.video = false;                   // v0.19: 영상 끔
    if (o.sharp === false) UI.sharp = false;                   // v0.27: 멈췄을 때 기기 해상도로 다시 그리기를 끔
""")
p.save()

# ---------- 37: 규칙 쪽 기록 · 특기 설명 ----------
c = F('src/core.js')
c.rep("logMsg(uName(u) + ' 군량이 떨어져 병사 '", "logMsg(uName(u) + ' 병량이 떨어져 병사 '")
c.save()
d = F('src/data.js')
d.rep("'둔전': '군량 소모", "'둔전': '병량 소모")
d.rep("'둔전': '부대의 군량 소모 절반.'", "'둔전': '부대의 병량 소모 절반.'")
d.save()

# ---------- 38 소리의 끝 ----------
u = F('src/ui3d.js')
u.rep("""function sndPlay(name, vol, jit, delay) {
  var b = SND.buf[name]; if (!b) return null;
  var s = AC.createBufferSource(); s.buffer = b;
  if (jit) s.playbackRate.value = 1 + (Math.random() * 2 - 1) * jit;
  var g = AC.createGain(); g.gain.value = vol;
  s.connect(g); g.connect(sndBus());
  s.start(AC.currentTime + (delay || 0), SND.off[name] || 0);
  return { s: s, g: g };
}""", """/* v0.27(38) 소리의 끝: 녹음이 끝나기 직전까지 크게 울리다 뚝 끊기는 소리들 — 끝의 이만큼(초)을 서서히 줄인다.
   잰 것(끝 0.2초 앞의 크기, 가장 큰 소리 대비): 함성 −24dB · 말발굽 −27dB · 수레 −30dB · 망치 −29dB … 끝 0.06초에만 급히 줄어든다(tools 로 잰 값은 CHANGELOG) */
var SND_FADE = { shout: 0.55, cavalry: 0.45, cheer: 0.6, duel: 0.45, fall: 0.6, rout: 0.4, drums: 0.3, horn: 0.4, douse: 0.3, coin: 0.25, hammer: 0.2, patrol: 0.2, fire: 0.35, wind: 0.35, crush: 0.25, stomp: 0.07, tick: 0.04 };
function sndPlay(name, vol, jit, delay) {
  var b = SND.buf[name]; if (!b) return null;
  var s = AC.createBufferSource(); s.buffer = b;
  if (jit) s.playbackRate.value = 1 + (Math.random() * 2 - 1) * jit;
  var g = AC.createGain(), t0 = AC.currentTime + (delay || 0), off = SND.off[name] || 0, fd = SND_FADE[name] || 0, len = (b.duration - off) / s.playbackRate.value;
  g.gain.value = vol;
  if (fd && len > fd * 1.3) { g.gain.setValueAtTime(vol, t0); g.gain.setValueAtTime(vol, t0 + len - fd); g.gain.linearRampToValueAtTime(0.0001, t0 + len); }
  s.connect(g); g.connect(sndBus());
  s.start(t0, off);
  return { s: s, g: g };
}""")
u.rep("  shout:    { s: [['shout', 0.6, 0.05]], gap: 250, syn: '' },", "  shout:    { s: [['shout', 0.6, 0.05], ['shout', 0.2, 0.05, 0.32]], gap: 250, syn: '' },      // v0.27: 한 박 늦게 작은 메아리 — 함성이 뚝 끊기지 않고 잦아든다")
u.rep("""  try { var t = AC.currentTime; m.g.gain.cancelScheduledValues(t); m.g.gain.setValueAtTime(Math.max(0.0001, m.g.gain.value), t); m.g.gain.exponentialRampToValueAtTime(0.0001, t + (quick ? 0.05 : 0.14)); m.s.stop(t + 0.2); } catch (e) { /* */ }""",
      """  try { var t = AC.currentTime, fd = quick ? 0.12 : 0.3; m.g.gain.cancelScheduledValues(t); m.g.gain.setValueAtTime(Math.max(0.0001, m.g.gain.value), t); m.g.gain.exponentialRampToValueAtTime(0.0001, t + fd); m.s.stop(t + fd + 0.05); } catch (e) { /* */ }      // v0.27: 끊을 때도 조금 더 길게 잦아든다(0.05 · 0.14초 → 0.12 · 0.3초)""")
u.rep("""    var s = AC.createBufferSource(), g = AC.createGain(), t = AC.currentTime, dur = Math.max(0.25, ms / 1000), off = SND.off[name] || 0, vol = name === 'cart' ? 0.55 : 0.5;""",
      """    /* v0.27(38): 한두 칸만 가도 소리가 '틱' 하고 끊기지 않게 — 적어도 0.9초는 울리고, 끝은 0.5초에 걸쳐 잦아든다.
       0.26 까지: 이동 시간(한 칸 0.27초)만큼만 나고 끝 0.22초에 꺼져서, 한 칸 이동은 0.1초 남짓만 제 크기로 들렸다 */
    var s = AC.createBufferSource(), g = AC.createGain(), t = AC.currentTime, dur = Math.max(0.9, ms / 1000), off = SND.off[name] || 0, vol = name === 'cart' ? 0.55 : 0.5;""")
u.rep("""    g.gain.setValueAtTime(vol, t); g.gain.setValueAtTime(vol, t + Math.max(0.05, dur - 0.16)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur + 0.06);
    s.connect(g); g.connect(sndBus()); s.start(t, off); s.stop(t + dur + 0.1);""",
      """    g.gain.setValueAtTime(vol, t); g.gain.setValueAtTime(vol, t + Math.max(0.05, dur - 0.2)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur + 0.3);
    s.connect(g); g.connect(sndBus()); s.start(t, off); s.stop(t + dur + 0.35);""")
u.save()

# ---------- 48 · 49 첫 화면 ----------
h = F('src/index.html')
h.rep("""      <button id="tInstall" type="button" hidden>앱으로 설치</button>
      <div class="t-ver" id="tVer"></div>""", """      <div class="t-foot"><button id="tInstall" type="button" hidden>이 폰에 앱으로 설치</button><div class="t-ver" id="tVer"></div></div>""")      # 판 번호와 한 줄에 — 단추들이 위로 밀려 제목 그림(발끝)을 가리지 않게
h.rep("""  <div id="cine"></div>
</div>
""", """  <div id="cine"></div>
  <div id="ld" role="progressbar" aria-label="불러오는 중"><div class="ld-b"><i id="ldB"></i></div><span id="ldT">불러오는 중</span></div>
</div>
<script>
/* v0.27(49) 불러오는 막대: 이 뒤로 큰 스크립트(그림 · 소리 · 코드)가 이어진다. tools/build.py 가 그 사이사이에 LD(받은 %) 를 끼워 넣어, 받은 만큼 막대가 찬다 */
function LD(p) { try { var b = document.getElementById('ldB'), t = document.getElementById('ldT'); if (b) b.style.width = Math.max(2, Math.min(100, p)) + '%'; if (t) t.textContent = '불러오는 중 ' + Math.floor(Math.min(100, p)) + '%'; } catch (e) { /* */ } }
LD(1);
</script>
""")
h.save()

s = F('src/style.css')
s.s += """
/* v0.27(4) 거점 창 머리의 무장 얼굴 한 줄 · (50) 방금 찾은 인재 */
.por.mn { width: 26px; height: 26px; border-radius: 50%; background-size: 160%, 100%; }
.ofs { display: flex; align-items: center; gap: 3px; height: 28px; margin-top: 3px; overflow: hidden; cursor: pointer; }
.ofs .por.dim { opacity: .45; }
.ofs small { flex: none; margin-left: 3px; font: 800 11.5px var(--font-body); color: var(--dim); }
.ofs .go { flex: none; margin-left: 2px; font: 900 15px var(--font-display); color: var(--dim); font-style: normal; }
.fnd { position: relative; margin: 2px 0 9px; border: 1.5px solid var(--seal); border-radius: var(--rad-s); background: #fbf6ea; }
.fnd > .x { position: absolute; right: -7px; top: -9px; z-index: 1; width: 24px; height: 24px; padding: 0; border-radius: 50%; background: var(--seal); color: var(--seal-ink); border: 1.5px solid #fbf6ea; font-size: 15px; line-height: 20px; }
.fnd .rows { margin: 0; }
.fnd .row { border: 0; }
/* v0.27(3) 군단 약식 지도 */
.smap { display: block; width: 100%; aspect-ratio: 1.7; margin: 6px 0 4px; border: 1px solid var(--ink); border-radius: var(--rad-s); background: #efe9db; font-family: var(--font-body); }
.smap .sm-n { fill: #1b1a18; font-weight: 800; stroke: #f4efe3; paint-order: stroke; stroke-linejoin: round; }
.smap-l { display: flex; flex-wrap: wrap; gap: 4px 10px; margin: 0 0 8px; font: 700 11.5px var(--font-body); color: var(--dim); }
.smap-l span { display: inline-flex; align-items: center; gap: 4px; }
.smap-l span.on { color: var(--ink); }
.smap-l i.r { border-radius: 50%; }
.smap-l i { display: inline-block; min-width: 17px; height: 17px; padding: 0 2px; border-radius: 3px; color: #fbf6ea; font: 800 11px/17px var(--font-body); text-align: center; font-style: normal; box-shadow: 0 0 0 1px #fbf6ea, 0 0 0 2px #1b1a1855; }
/* v0.27(48) 첫 화면의 설치 단추: 판 번호와 한 줄(낮은 단추) · 앱 설치 길잡이 */
.t-foot { display: flex; align-items: center; justify-content: space-between; gap: 10px; min-height: 16px; }
.t-foot .t-ver { flex: 1; text-align: right; }
.t-foot #tInstall[hidden] + .t-ver { text-align: center; }
.t-menu #tInstall { flex: none; height: 32px; padding: 0 12px; font-family: var(--font-body); font-weight: 800; font-size: 13.5px; letter-spacing: .02em; border-style: solid; background-color: #f4efe3f5; }
.ins p { margin: 0 0 10px; }
.ins-s { list-style: none; margin: 0 0 10px; padding: 0; counter-reset: ins; }
.ins-s li { display: flex; align-items: center; gap: 10px; padding: 8px 4px; border-bottom: 1px solid var(--line); counter-increment: ins; }
.ins-s li::before { content: counter(ins); flex: none; width: 22px; height: 22px; border-radius: 50%; background: var(--ink); color: var(--paper); font: 800 12px/22px var(--font-body); text-align: center; }
.ins-s li i { flex: none; display: inline-flex; align-items: center; justify-content: center; width: 38px; height: 38px; border: 1.4px solid var(--ink); border-radius: 8px; color: #2f5f8a; background: #fbf6ea; font-style: normal; }
.ins-s li i.t { font: 800 12px var(--font-body); }
.ins a.cmd { display: flex; flex-direction: column; align-items: center; justify-content: center; text-decoration: none; color: var(--ink); }
/* v0.27(49) 불러오는 막대 — 첫 화면의 단추 자리를 덮는다(단추는 다 불러온 뒤에야 듣는다) */
#ld { position: absolute; left: 0; right: 0; bottom: 0; z-index: 60; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; gap: 8px; height: 240px; padding: 0 28px calc(34px + env(safe-area-inset-bottom, 0px)); background: linear-gradient(#f4efe300, #f4efe3f5 46%); transition: opacity .35s; }
#ld.off { opacity: 0; pointer-events: none; }
.ld-b { width: 100%; max-width: 320px; height: 9px; border: 1px solid var(--ink); border-radius: 5px; background: #f4efe3; overflow: hidden; }
.ld-b i { display: block; width: 2%; height: 100%; background: var(--seal) repeating-linear-gradient(-45deg, #fbf6ea38 0 7px, #fbf6ea00 7px 14px); background-size: 19.8px 100%; transition: width .25s; animation: ldm .7s linear infinite; }
@keyframes ldm { to { background-position: 19.8px 0; } }      /* 받는 동안 무늬가 흐른다 — 큰 토막을 받느라 막대가 서 있어도 멈춘 것이 아님을 알린다 */
#ld span { font: 800 13px var(--font-body); color: var(--ink); letter-spacing: .06em; }
/* v0.27 화면 진단 */
.dgs { display: grid; gap: 0; margin: 0 0 10px; border: 1px solid var(--line-2); border-radius: var(--rad-s); overflow: hidden; }
.dg { display: flex; justify-content: space-between; align-items: baseline; gap: 10px; padding: 6px 9px; border-bottom: 1px solid var(--line); font: 700 12.5px var(--font-body); }
.dg:last-child { border-bottom: 0; }
.dg span { color: var(--dim); flex: none; }
.dg b { color: var(--ink); text-align: right; font-variant-numeric: tabular-nums; }
.dg b small { font-weight: 700; color: var(--dim); }
.dg.bad b { color: var(--seal); }
.dgu { font-size: 10.5px; word-break: break-all; opacity: .8; }
"""
s.save()
print('s4 ok')
