/* ============================================================
   v0.56 몇 명이 하는지 세기(GoatCounter) — 12-26 21:27. P-73 의 js/count.js 를 따랐다.
   · 세는 것 다섯: 첫 화면 열림(chunhado) · 게임 시작 · 한 판 완료 · 다시 온 기기 · 앱 설치. 같은 것은 하루에 한 번만 보낸다.
   · 쿠키를 쓰지 않는다. 이름과 게임 기록은 보내지 않는다 — 아래 EV 의 정해진 말과 화면 크기 · 들어온 경로뿐이다.
   · 세지 않는 곳: 클로드 안(아티팩트) · 앱 주소가 아닌 판(파일로 연 것) · 자동 점검(navigator.webdriver) · 개발용 컴퓨터(localhost — ?gc=주소 를 주면 그리로 보낸다. 시험용).
   · 이 기기에 남기는 것: chunhado.seen = { d: 마지막으로 연 날, a: 설치를 이미 셌는가 }
   · 부르는 곳: 첫 화면 = boot(src/ui_panels.js) · 게임 시작 = startGame(새 게임 · 이어하기 · 불러오기) · 한 판 완료 = showGameOver(천하통일 · 패망)
   이 파일의 글은 언어와 상관없이 한국어 그대로 나간다(집계의 이름이 둘로 갈리지 않게). tools/i18n.py 의 FILES 에 넣지 않는다.
   ============================================================ */
var TALLY = (function () {
  var NAME = 'chunhado', KEY = NAME + '.seen', EV = { go: '게임 시작', done: '한 판 완료', back: '다시 온 기기', inst: '앱 설치' }, sent = {}, q, local, emb, to = '', from = '';
  try {
    q = new URLSearchParams(location.search); local = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
    emb = !!(window.claude && window.claude.use) || !/^https?:$/.test(location.protocol) || /(^|\.)claude(usercontent)?\.(ai|com)$/.test(location.hostname) || !document.querySelector('link[rel="manifest"]');
    to = local ? q.get('gc') || '' : emb || navigator.webdriver ? '' : 'https://5001games.goatcounter.com/count';
    // 글마다 주소 끝에 ?from=이름 을 붙이면 어느 글에서 왔는지 나뉜다. 읽은 뒤에는 주소에서 지운다(다시 공유할 때 따라가지 않게)
    from = (/^[\w가-힣-]{1,24}$/.exec(q.get('from') || '') || [''])[0];
    if (q.has('from')) { q['delete']('from'); var s0 = q.toString(); history.replaceState(history.state, '', location.pathname + (s0 ? '?' + s0 : '') + location.hash); }
  } catch (e) { /* */ }
  function day() { var d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
  function get() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function set(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) { /* */ } }
  function send(k) {
    var id = k + day(), p, r = ''; if (!to || sent[id]) return; sent[id] = 1;
    try {
      p = new URLSearchParams({ p: EV[k] ? NAME + '-' + EV[k] : '/' + NAME, t: '천하도 ' + (EV[k] || '첫 화면'), s: [screen.width, screen.height, window.devicePixelRatio || 1].join(), rnd: Math.random().toString(36).slice(2, 8) });
      if (EV[k]) p.set('e', 'true');
      else { try { if (document.referrer && new URL(document.referrer).host !== location.host) r = document.referrer; } catch (e) { /* */ } if (r) p.set('r', r); if (from) p.set('q', 'utm_campaign=' + encodeURIComponent(from)); }
      fetch(to + '?' + p, { mode: 'no-cors', credentials: 'omit', cache: 'no-store', keepalive: true }).then(null, function () { /* 인터넷이 없으면 그만둔다 */ });
    } catch (e2) { /* */ }
  }
  function app() { try { return navigator.standalone === true || (matchMedia('(display-mode: standalone), (display-mode: fullscreen)').matches && !document.fullscreenElement); } catch (e) { return false; } }
  function tally(k) {
    if (k !== 'open') { send(k); return; }
    if (!to) return; send('open'); var m = get(), d = day();
    if (m.d && m.d !== d) send('back');
    if (!m.a && app()) { m.a = 1; send('inst'); }
    m.d = d; set(m);
  }
  if (to) {
    window.addEventListener('appinstalled', function () { var m = get(); if (m.a) return; m.a = 1; set(m); send('inst'); });
    document.addEventListener('visibilitychange', function () { var m = get(); if (!document.hidden && m.d && m.d !== day()) tally('open'); });      // 켜 둔 채 날이 바뀐 경우
  }
  return tally;
})();
