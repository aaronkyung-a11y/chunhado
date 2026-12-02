# -*- coding: utf-8 -*-
"""v0.32 (51) 구름이 덮였다 걷히는 전환 — 매 턴이 아니라 계절이 바뀔 때(3 · 6 · 9 · 12월 상순)와 큰 전환(새 판 · 이어 하기 · 불러오기 · 세력 멸망 화면 · 후계)에만.
   · cloudWipe(opt, mid, done): 구름 여섯 덩이가 좌우에서 밀려와 덮고(inMs) → mid() → 글(opt.big · sub)을 잠깐 보이고(holdMs) → 반대쪽으로 걷힌다(outMs) → done().
     opt.covered = 덮인 채로 시작해 걷히기만 한다(판에 들어갈 때). 누르면 곧바로 끝난다. WIPE_K.on 이 0 이거나 '움직임 줄이기'면 mid · done 만 부른다.
   · 구름 그림은 tools/cloud32.py 가 셈으로 그린 한 장(build/v032/cloud.webp)."""
import sys, os, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT

b64 = base64.b64encode(open(os.path.join(ROOT, 'build', 'v032', 'cloud.webp'), 'rb').read()).decode()
assert 8000 < len(b64) < 60000, len(b64)

h = F('src/index.html')
h.rep("""  <div id="fallen" hidden></div>
""", """  <div id="fallen" hidden></div>
  <div id="wipe" aria-hidden="true"><div class="fog"></div><i class="wp1"></i><i class="wp2"></i><i class="wp3"></i><i class="wp4"></i><i class="wp5"></i><i class="wp6"></i><div class="wp-t"></div></div>
""")
h.save()

u = F('src/ui_panels.js')
# 1) 부품
u.rep("""/* ---------- v0.32 계절 · 날씨 · 바람 ---------- */
function wxArrow(x) {""",
      """/* ---------- v0.32 구름이 덮였다 걷히는 전환 ---------- */
var WIPE_K = { on: 1, inMs: 460, holdMs: 720, outMs: 880 }, WIPE = null;
function wipeOk() {
  try { if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return false; } catch (e) { /* */ }
  return !!WIPE_K.on && !!$('wipe');
}
function cloudWipe(opt, mid, done) {
  opt = opt || {};
  if (WIPE) wipeEnd();
  if (!wipeOk()) { if (mid) mid(); if (done) done(); return; }
  var el = $('wipe'), W = WIPE = { mid: mid, done: done, midDone: false, t: 0 };
  el.style.setProperty('--win', WIPE_K.inMs + 'ms'); el.style.setProperty('--wout', WIPE_K.outMs + 'ms');
  el.querySelector('.wp-t').innerHTML = opt.big ? '<b>' + opt.big + '</b>' + (opt.sub ? '<small>' + opt.sub + '</small>' : '') : '';
  function open() { if (WIPE !== W) return; el.classList.remove('wp-cap'); el.classList.remove('shut'); el.classList.add('open'); W.t = setTimeout(function () { if (WIPE === W) wipeEnd(); }, WIPE_K.outMs + 40); }
  function hold() {                                              // 덮인 모습이 두 번은 그려진 뒤부터 머무는 시간을 센다(판에 들어갈 때처럼 화면이 버벅이면 덮인 것을 보기도 전에 걷혔다)
    if (WIPE !== W) return; W.midDone = true; if (W.mid) W.mid(); if (WIPE !== W) return; el.classList.add('wp-cap');
    var n = 0, ms = opt.big ? WIPE_K.holdMs : Math.round(WIPE_K.holdMs * 0.35);
    (function step() {
      if (WIPE !== W) return;
      if (++n > 2) { W.t = setTimeout(open, ms); return; }
      var fired = false, go = function () { if (fired) return; fired = true; clearTimeout(W.t); step(); };
      W.t = setTimeout(go, 400); if (window.requestAnimationFrame) requestAnimationFrame(go);      // 그림이 멈춘 탭에서는 0.4초 뒤에 그냥 넘어간다
    })();
  }
  if (opt.covered) { el.className = 'on shut now'; void el.offsetWidth; el.classList.remove('now'); hold(); }
  else { el.className = 'on'; void el.offsetWidth; el.classList.add('shut'); W.t = setTimeout(hold, WIPE_K.inMs + 30); }
}
function seasonTurn() { return !!G && G.xun === 0 && G.month % 3 === 0; }      // 계절이 바뀌는 턴(3 · 6 · 9 · 12월 상순)
function seasonOpt() { return { big: SEASONS[seasonOf(G.month)], sub: G.year + '년 ' + G.month + '월' + (wxOn() && G.month === 12 ? ' — 눈길에 행군이 느려집니다' : (wxOn() && G.month === 3 ? ' — 눈이 녹아 행군이 풀립니다' : '')) }; }
function wipeEnd() {                                           // 끝낸다(도중이면 남은 일을 곧바로 한다)
  var W = WIPE, el = $('wipe'); if (!W) return;
  WIPE = null; clearTimeout(W.t); el.className = '';
  if (!W.midDone && W.mid) W.mid();
  if (W.done) W.done();
}

/* ---------- v0.32 계절 · 날씨 · 바람 ---------- */
function wxArrow(x) {""")
u.rep("""  $('wx').addEventListener('click', function () { if (!UI.busy && !UI.play) showWx(); });      // v0.32: 날씨 표""",
      """  $('wx').addEventListener('click', function () { if (!UI.busy && !UI.play) showWx(); });      // v0.32: 날씨 표
  $('wipe').addEventListener('click', function () { wipeEnd(); });                                // v0.32: 구름은 누르면 곧바로 걷힌다""")

# 2) 계절이 바뀌는 턴
u.rep("""function presentRound(cb) {
  refreshHud(); requestDraw();
  showBanner(dateStr(), '열흘이 지났습니다');""",
      """function presentRound(cb) {
  refreshHud(); requestDraw();
  if (seasonTurn() && wipeOk()) {                                // v0.32(51): 계절이 바뀔 때는 알림 띠 대신 구름이 덮였다 걷힌다
    if (UI.play) UI.play.wiped = G.turn;
    setCaption(G.player, '<b>' + dateStr() + '</b> — ' + SEASONS[seasonOf(G.month)] + '이 왔습니다' + wxCap());
    sfx('gong');
    cloudWipe(seasonOpt(), null, cb);
    return;
  }
  showBanner(dateStr(), '열흘이 지났습니다');""")

u.rep("""  playBgm(bgmForState());
  askNext(function () { succShow(function () { showReport(REPORT); }); });      // v0.21: 수송을 마친 무장이 있으면 먼저 묻는다 · v0.23: 군주가 바뀌었으면 그것부터""",
      """  playBgm(bgmForState());
  var after = function () { askNext(function () { succShow(function () { showReport(REPORT); }); }); };      // v0.21: 수송을 마친 무장이 있으면 먼저 묻는다 · v0.23: 군주가 바뀌었으면 그것부터
  if (seasonTurn() && P.wiped !== G.turn && wipeOk()) cloudWipe(seasonOpt(), null, after);      // v0.32(51): 열흘 재생을 끄거나 건너뛴 턴에도 계절이 바뀌면 구름이 덮였다 걷힌다
  else after();""")

# 3) 판에 들어갈 때(이어 하기 · 불러오기 · 저장을 품고 열렸을 때) — 새 판은 오프닝 영상이 끝난 뒤에
u.rep("""function startGame() {
  ocardClose();""",
      """function startGame(noWipe) {
  ocardClose();""")
u.rep("""  advBrief(900);                                               // 이어 하기로 들어왔을 때도 군사가 한마디
}""",
      """  advBrief(900);                                               // 이어 하기로 들어왔을 때도 군사가 한마디
  if (!noWipe) enterWipe();                                    // v0.32(51): 구름이 걷히며 판이 나타난다
}
function enterWipe(big, sub) {
  var F = G.factions[G.player];
  cloudWipe({ covered: true, big: big || G.year + '년', sub: sub || (G.month + '월 ' + ['상순', '중순', '하순'][G.xun] + ' · ' + F.name + '군') }, null, null);
}""")
u.rep("""newGame(st.f, undefined, st.scen, st.life, st.diff); saveGame(); startGame(); sfx('gong'); cinePlay('opening', { cap: S.han, sub: S.year + '년 — ' + S.sub }, function () { showIntro(); }); }""",
      """newGame(st.f, undefined, st.scen, st.life, st.diff); saveGame(); startGame(true); sfx('gong'); cinePlay('opening', { cap: S.han, sub: S.year + '년 — ' + S.sub }, function () { enterWipe(S.han, S.year + '년 ' + S.name); showIntro(); }); }""")

# 4) 세력 멸망 화면 · 후계 알림: 구름이 덮인 사이에 띄운다
u.rep("""function showFallen(e, then, autoMs) {
  var el = $('fallen'), F = G.factions[e.f];""",
      """function showFallen(e, then, autoMs) { cloudWipe(null, function () { showFallen0(e, then, autoMs); }, null); }      // v0.32(51)
function showFallen0(e, then, autoMs) {
  var el = $('fallen'), F = G.factions[e.f];""")
u.rep("""function succShow(cb) {
  var S = G.succ;
  if (!S || S.seen || G.aiOnly || !off(S.heir) || !off(S.old)) { if (cb) cb(); return; }""",
      """function succShow(cb) {                                         // v0.32(51): 군주가 바뀐 알림은 구름이 덮인 사이에 띄운다
  var S = G.succ;
  if (!S || S.seen || G.aiOnly || !off(S.heir) || !off(S.old)) { if (cb) cb(); return; }
  cloudWipe({ big: '후계', sub: off(S.old).n + ' → ' + off(S.heir).n }, function () { succShow0(cb); }, null);
}
function succShow0(cb) {
  var S = G.succ;
  if (!S || S.seen || G.aiOnly || !off(S.heir) || !off(S.old)) { if (cb) cb(); return; }""")
u.save()

s = F('src/style.css')
s.s = s.s.rstrip('\n') + """

/* ---------- v0.32 구름이 덮였다 걷히는 전환 ---------- */
#wipe { position: absolute; inset: 0; z-index: 38; display: none; overflow: hidden; --cloud: url(data:image/webp;base64,""" + b64 + """); }
#wipe.on { display: block; }
#wipe .fog { position: absolute; inset: 0; background-color: #f4efe3; background-image: var(--hanji); background-size: 240px 240px; opacity: 0; transition: opacity var(--win, .46s) cubic-bezier(.6, 0, .9, .6); }
#wipe.shut .fog { opacity: 1; }
#wipe.open .fog { transition: opacity calc(var(--wout, .88s) * .5) ease-out; }
#wipe i { position: absolute; left: -45%; width: 190%; height: 46%; background: var(--cloud) center / 100% 100% no-repeat; transition: transform var(--win, .46s) cubic-bezier(.25, .6, .35, 1); will-change: transform; }
#wipe i.wp1 { top: -16%; transform: translate3d(-112%, 0, 0); } #wipe i.wp2 { top: 2%; transform: translate3d(112%, 0, 0) scaleX(-1); }
#wipe i.wp3 { top: 20%; transform: translate3d(-112%, 0, 0); } #wipe i.wp4 { top: 38%; transform: translate3d(112%, 0, 0) scaleX(-1); }
#wipe i.wp5 { top: 56%; transform: translate3d(-112%, 0, 0); } #wipe i.wp6 { top: 72%; transform: translate3d(112%, 0, 0) scaleX(-1); }
#wipe i.wp2, #wipe i.wp5 { transition-delay: 40ms; } #wipe i.wp3, #wipe i.wp6 { transition-delay: 80ms; }
#wipe.shut i.wp1, #wipe.shut i.wp3, #wipe.shut i.wp5 { transform: translate3d(0, 0, 0); }
#wipe.shut i.wp2, #wipe.shut i.wp4, #wipe.shut i.wp6 { transform: translate3d(0, 0, 0) scaleX(-1); }
#wipe.open i { transition-duration: var(--wout, .88s); transition-timing-function: cubic-bezier(.55, 0, .75, .5); }
#wipe.open i.wp1, #wipe.open i.wp3, #wipe.open i.wp5 { transform: translate3d(112%, 0, 0); }
#wipe.open i.wp2, #wipe.open i.wp4, #wipe.open i.wp6 { transform: translate3d(-112%, 0, 0) scaleX(-1); }
#wipe.now, #wipe.now * { transition: none !important; }
#wipe .wp-t { position: absolute; left: 12px; right: 12px; top: 38%; text-align: center; opacity: 0; transition: opacity .22s; color: var(--ink); }
#wipe .wp-t b { display: block; font: 900 32px var(--font-display); letter-spacing: .16em; text-indent: .16em; }
#wipe .wp-t small { display: block; margin-top: 8px; font: 600 14px var(--font-body); letter-spacing: .03em; color: #4a463e; }
#wipe.wp-cap .wp-t { opacity: 1; }
"""
s.save()
print('s4_ui_wipe ok', len(b64))
