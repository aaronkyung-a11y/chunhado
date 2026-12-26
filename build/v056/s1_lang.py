# -*- coding: utf-8 -*-
"""v0.56 일본어 판(12-26 20:03): 처음 열 때 언어를 고르고, 첫 화면에서 언제든 바꾼다.
   글은 만들 때 바뀐다(tools/langpack.py · i18n/). 여기서는 우리말의 생김새에 기대던 곳(조사 · 정규식)과 고르는 창을 고친다."""
import os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, wr, REAL
wr('src/lang.js', io.open(os.path.join(REAL, 'build/v056/lang.js'), encoding='utf-8').read())
F('src/data.js').rep("var GAME_VERSION = 'v0.55.1';", "var GAME_VERSION = 'v0.56';").save()
c = F('src/core.js')
c.rep("function josa(w, pair) {\n", "function josa(w, pair) {\n  if (typeof JA_ !== 'undefined' && JA_) return w + (JOSA_JA[pair] || pair.charAt(1));      // v0.56\n")
c.save()
F('src/war.js').rep("function warFix(s) { return s.replace(", "function warFix(s) { return typeof JA_ !== 'undefined' && JA_ ? s : s.replace(").save()
F('src/guide.js').rep("josa(b.n, '으로') + ' 보내십시오'", "euro(b.n) + ' 보내십시오'").save()      # '여남으 보내십시오' 로 나오던 것
u3 = F('src/ui3d.js')
u3.rep("  add('0123456789,여기군');\n  try {\n    Promise.all([document.fonts.load('900 15px \"Noto Serif KR\"', txt), document.fonts.load('600 15px \"Noto Serif KR\"', txt)])",
       "  add('0123456789,여기군'); var fnt = JA_ ? 'px \"Noto Serif JP\"' : 'px \"Noto Serif KR\"';\n  try {\n    Promise.all([document.fonts.load('900 15' + fnt, txt), document.fonts.load('600 15' + fnt, txt)])")
u3.rep("function add(s) { s = String(s || ''); for", "function add(s) { s = T_(String(s || '')); for")
u3.save()
u = F('src/ui_panels.js')
u.rep("function euro(w) { var c", "function euro(w) { if (JA_) return w + 'へ'; var c")
u.rep("' 신청 → ' + e.tname + ' <small>내 차례에 답합니다</small>', 'hit');", "' 신청 → ' + e.tname, 'hit');")      # 12-15 "현상만 주로 이야기하면 될 것 같아"
u.rep("  function short(why) { return why.replace(/금이 부족합니다", "  function short(why) { if (JA_) return why.replace(/金が足りません\\([\\d,]+ 必要\\)/, '金不足').replace(/以上のある都市で始めます(\\(.*\\))?/, ' 必要').replace(/が?のある都市で始めます|がある都市で始めます/, ' 必要').replace(/^別の研究\\((.*)\\)が終わる必要があります$/, '$1 中').replace(/^先に(.*?)を研究する必要があります$/, '$1'); return why.replace(/금이 부족합니다")
# 일본어는 이름이 이미 한자다 — 곁에 붙이던 한자 이름(亂陣 난진)을 뺀다
u.rep("tcH && tcH.han ? tcH.han + ' ' + tcH.name : res.tac", "tcH && tcH.han && !JA_ ? tcH.han + ' ' + tcH.name : tcH ? tcH.name : res.tac")
u.rep("(a.han ? ' <i class=\"hj\">' + a.han + '</i>' : '')", "(a.han && !JA_ ? ' <i class=\"hj\">' + a.han + '</i>' : '')")
u.rep("function tacNameH(tac) { return tac.name + tacHan(tac); }", "function tacNameH(tac) { return tac.name + (JA_ ? '' : tacHan(tac)); }")
# 공유 · 세이브: 화면을 거치지 않고 나가는 글
u.rep("function shareUrl() {\n", "function langUrl(url) { return JA_ ? url + 'ja/' : url; }      // v0.56: 일본어로 하는 사람이 보내는 주소는 미리보기도 화면도 일본어다(pwa/ja/index.html → ?lang=ja)\nfunction shareUrl() {\n")
u.rep("        '<input class=\"shurl\" id=\"shU\" type=\"text\" readonly value=\"' + url + '\">' +", "        '<input class=\"shurl\" id=\"shU\" type=\"text\" readonly value=\"' + langUrl(url) + '\">' +")
u.rep("copy: function () { if (copyText(url, $('shU')))", "copy: function () { if (copyText(langUrl(url), $('shU')))")
u.rep("send: function () { shareSend(url, true); },", "send: function () { shareSend(langUrl(url), true); },")
u.rep("function saveFileName(m) { return '천하도_' + m.f + '_' + String(m.d).replace(/\\s+/g, '') + '.txt'; }", "function saveFileName(m) { return T_('천하도_' + m.f + '_' + String(m.d).replace(/\\s+/g, '')) + '.txt'; }")
u.rep("text: '삼국지 천하도 세이브 — ' + m.f + ' · ' + m.d + ' · ' + m.n + '성 · ' + fmt(m.tr) + '명 (' + GAME_VERSION + ')\\n여는 법: ' + SHARE_URL + ' → 불러오기 → 파일에서 가져오기\\n' + sv",
      "text: T_('삼국지 천하도 세이브 — ' + m.f + ' · ' + m.d + ' · ' + m.n + '성 · ' + fmt(m.tr) + '명 (' + GAME_VERSION + ')\\n여는 법: ' + SHARE_URL + ' → 불러오기 → 파일에서 가져오기\\n') + sv")
u.rep("title: '삼국지 천하도 세이브', text: '삼국지 천하도 세이브(' + p.meta.f + ' · ' + p.meta.d + ') — ' + SHARE_URL + ' 에서 불러오기 → 파일에서 가져오기' })",
      "title: '삼국지 천하도 세이브', text: T_('삼국지 천하도 세이브(' + p.meta.f + ' · ' + p.meta.d + ') — ' + SHARE_URL + ' 에서 불러오기 → 파일에서 가져오기') })")
u.rep("  $('tVer').textContent = GAME_VERSION + ' · 삼국지 천하도';", "  $('tVer').textContent = GAME_VERSION + ' · 삼국지 천하도'; if ($('tLang')) $('tLang').hidden = false;")
u.save()
h = F('src/index.html')
h.rep('<div class="t-foot"><button id="tInstall" type="button" hidden>이 폰에 앱으로 설치</button><div class="t-ver" id="tVer"></div></div>',
      '<div class="t-foot"><button id="tInstall" type="button" hidden>이 폰에 앱으로 설치</button><button id="tLang" type="button" data-nolang hidden>日本語</button><div class="t-ver" id="tVer"></div></div>')
h.rep('  <div id="logo" role="img"', '''  <div id="lang" data-nolang hidden role="dialog" aria-modal="true" aria-label="언어 · 言語">
    <div class="lg-b"><div class="lg-h">언어 <i>·</i> 言語</div>
      <button type="button" data-l="ko" lang="ko"><b data-nolang>한국어</b><small data-nolang>삼국지 천하도</small></button>
      <button type="button" data-l="ja" lang="ja"><b data-nolang>日本語</b><small data-nolang>三国志 天下図</small></button></div>
  </div>
  <div id="logo" role="img"''')
h.rep("function LD(p) {", r"""/* v0.56 언어(12-26 20:03 "처음에 언어를 선택가능하게해서"). LANG = 'ko' | 'ja' — 코드가 돌기 전에 정해져 있어야 한다(표를 그때 고른다: tools/langpack.py).
   정하는 차례: 주소의 ?lang=ja → 전에 고른 것 → 이 기기에 천하도의 저장이 있으면 한국어(하던 사람에게는 묻지 않는다) → 처음이면 고르는 창을 낸다.
   고르는 창이 떠 있는 동안에도 뒤에서는 그림을 받는다. 고른 말이 미리 짚은 말(브라우저의 말)과 같으면 그대로 이어지고, 다르면 페이지를 다시 연다 */
var LANG = 'ko', L_PAGE = /*__LPAGE__*/{};
(function () {
  var K = 'chunhado_lang', v = '', old = false, auto = false, m = null, i, k, box = document.getElementById('lang');
  function ok(x) { return x === 'ko' || x === 'ja' ? x : ''; }
  function keep(x) {                                           // 저장이 막힌 곳에서는 창의 이름에 적는다(다시 열어도 남는다)
    try { localStorage.setItem(K, x); if (localStorage.getItem(K) === x) return; } catch (e) { /* */ }
    try { window.name = 'chunhado_lang=' + x; } catch (e2) { /* */ }
  }
  try { auto = !!navigator.webdriver; } catch (e0) { /* */ }
  try { m = /[?&]lang=(ko|ja)\b/.exec(location.search); } catch (e1) { /* */ }
  try { v = ok(localStorage.getItem(K)); for (i = 0; i < localStorage.length; i++) { k = localStorage.key(i) || ''; if (k.indexOf('chunhado_') === 0 && k !== K) old = true; } } catch (e2) { /* */ }
  if (!v) try { v = ok((/^chunhado_lang=(ko|ja)$/.exec(window.name) || [])[1]); } catch (e3) { /* */ }
  if (m) { v = m[1]; keep(v); }
  if (!v && old) v = 'ko';
  var ask = !v && (!auto || window.LANG_ASK);
  LANG = v || (!auto && /^ja\b/i.test(navigator.language || '') ? 'ja' : 'ko');
  function page() {                                            // 이 문서에 적힌 글을 옮긴다(코드가 만드는 글은 src/lang.js 가 맡는다)
    if (LANG !== 'ja') return; var D = document.documentElement, A = ['aria-label', 'title', 'placeholder'], T = [], w, n, q;
    D.lang = 'ja'; document.title = L_PAGE[document.title] || document.title;
    w = document.createTreeWalker(document.body, 4, null, false); while ((n = w.nextNode())) T.push(n);
    T.forEach(function (x) { var p = x.parentNode; if (p && (p.nodeName === 'SCRIPT' || p.hasAttribute('data-nolang'))) return; if (L_PAGE[x.nodeValue]) x.nodeValue = L_PAGE[x.nodeValue]; });
    A.forEach(function (a) { [].forEach.call(document.querySelectorAll('[' + a + ']'), function (e) { var y = L_PAGE[e.getAttribute(a)]; if (y && !e.hasAttribute('data-nolang')) e.setAttribute(a, y); }); });
    q = document.createElement('link'); q.rel = 'stylesheet'; q.href = 'https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@600;900&display=swap'; q.crossOrigin = ''; document.head.appendChild(q);
    q = document.querySelector('link[rel="manifest"]'); if (q) q.href = 'manifest.ja.webmanifest';
    q = document.querySelector('meta[name="apple-mobile-web-app-title"]'); if (q) q.content = '天下図';
  }
  page();
  function mark() { [].forEach.call(box.querySelectorAll('button'), function (b) { b.className = b.getAttribute('data-l') === LANG ? 'on' : ''; }); }
  function pick(x) {
    keep(x); box.hidden = true; if (x === LANG) return;
    if (!window.L_KO && x === 'ja') { LANG = x; page(); btn(); return; }      // 코드가 아직 돌지 않았다 — 그대로 이어 간다
    try { if (typeof saveGame === 'function') saveGame(); } catch (e) { /* */ }
    try { if (/[?&]lang=/.test(location.search) && history.replaceState) history.replaceState(null, '', location.pathname + location.search.replace(/([?&])lang=(ko|ja)&?/, '$1').replace(/[?&]$/, '') + location.hash); } catch (e4) { /* */ }
    location.reload();
    if (x === 'ja') setTimeout(function () { if (window.langLive) { LANG = x; page(); btn(); langLive(); } }, 2500);      // 다시 여는 것이 막힌 곳이면 그 자리에서 바꾼다
  }
  var tb = document.getElementById('tLang'); function btn() { if (tb) tb.textContent = LANG === 'ja' ? '한국어' : '日本語'; }
  btn();
  if (box) box.addEventListener('click', function (e) {
    var b = e.target; while (b && b !== box && !b.getAttribute('data-l')) b = b.parentNode;
    if (b && b !== box) pick(b.getAttribute('data-l')); else if (!ask) box.hidden = true;      // 첫 물음은 꼭 고른다. 첫 화면의 단추로 연 것이면 바깥을 눌러 닫는다
  });
  if (tb) tb.addEventListener('click', function () { ask = false; mark(); box.hidden = false; });
  if (ask) { mark(); box.hidden = false; }
})();
function LD(p) {""")
h.rep("if (t) t.textContent = '불러오는 중 ' + Math.floor(", "if (t) t.textContent = (LANG === 'ja' ? L_PAGE['불러오는 중'] : '불러오는 중') + ' ' + Math.floor(")
h.save()
s = F('src/style.css')
s.s += """
/* v0.56 언어 고르기 · 일본어 */
#lang { position: absolute; inset: 0; z-index: 80; display: flex; align-items: flex-end; justify-content: center; padding: 0 24px calc(96px + env(safe-area-inset-bottom, 0px)); background: linear-gradient(#f4efe300 24%, #f4efe3 60%); }
#lang[hidden] { display: none; }
.lg-b { width: 100%; max-width: 320px; display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.lg-h { grid-column: 1 / -1; text-align: center; font: 800 14px var(--font-body); color: var(--ink-2); letter-spacing: .08em; } .lg-h i { font-style: normal; color: var(--seal); }
#lang button { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3px; min-height: 68px; border: 1.4px solid var(--ink); border-radius: 3px; background: var(--paper); box-shadow: 0 0 0 3px var(--paper), 0 0 0 4px var(--line-2); }
#lang button b { font: 900 19px var(--font-display); } #lang button small { font: 600 11.5px var(--font-body); color: var(--dim); }
#lang button.on { background: var(--ink); color: var(--paper); } #lang button.on small { color: #d8cfbb; }
.t-menu #tLang { flex: none; height: 32px; padding: 0 12px; font-family: var(--font-body); font-weight: 800; font-size: 13.5px; border-style: solid; background-color: #f4efe3f5; } .t-menu #tLang[hidden] { display: none; }
.t-foot { flex-wrap: wrap; justify-content: center; gap: 7px 10px; } .t-foot .t-ver, .t-foot #tInstall[hidden] + #tLang + .t-ver { flex: 1 0 100%; text-align: center; }
html[lang=ja] { --font-display: "Noto Serif JP", "Hiragino Mincho ProN", "Yu Mincho", "Noto Serif KR", serif; --font-body: "Hiragino Kaku Gothic ProN", "Noto Sans JP", "Yu Gothic", Meiryo, "Noto Sans CJK JP", "Noto Sans KR", sans-serif; }
html[lang=ja] *, html[lang=ja] { word-break: normal; word-break: auto-phrase; line-break: strict; overflow-wrap: break-word; }
html[lang=ja] .sec, html[lang=ja] .sec * { word-break: keep-all; }
html[lang=ja] #bar button { padding: 0 6px; letter-spacing: 0; } html[lang=ja] #bar #btnEnd { padding: 0 9px; }
html[lang=ja] .btn, html[lang=ja] .btn *, html[lang=ja] .cmd b, html[lang=ja] .act b { letter-spacing: 0; }
"""
s.save()
w = F('pwa/sw.js')
w.rep("var SHELL_FILES = [HOME, 'manifest.webmanifest', ", "var SHELL_FILES = [HOME, 'manifest.webmanifest', 'manifest.ja.webmanifest', ")
w.save()
