# -*- coding: utf-8 -*-
"""v0.44(100) 역사의 갈림길 — 화면: 두루마리 같은 한 장(그림 · 사연 · 한마디 · 고를 것) → 뒷이야기"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT, REAL
shutil.copy(os.path.join(REAL, 'build', 'v044', 'histart.js'), os.path.join(ROOT, 'src', 'histart.js'))
d = F('src/data.js'); d.rep("var GAME_VERSION = 'v0.43';", "var GAME_VERSION = 'v0.44';"); d.save()
h = F('src/index.html'); h.rep('  <div id="fallen" hidden></div>\n', '  <div id="fallen" hidden></div>\n  <div id="hist" hidden></div>\n'); h.save()

u = F('src/ui_panels.js')
u.rep("/* 재생을 건너뛴 턴: 내 사람의 죽음은", """/* ---------- v0.44(100) 역사의 갈림길 ----------
   showHist({ E, x }, r, then): r 이 없으면 묻는 장면(고를 것) · 있으면 뒷이야기. 그림은 그때 받는다(hist/*.webp — 앱은 받은 것을 두고 다시 받지 않는다). 못 받으면 한자만 크게 */
var HISTV = null;
function histUrl(E) { return typeof HIST_ART !== 'undefined' && HIST_ART.f[E.pic] ? HIST_ART.dir + HIST_ART.f[E.pic] : ''; }
function histOn() { return !!HISTV; }
function showHist(A, r, then) {
  var el = $('hist'), E = A.E, x = A.x, url = histUrl(E), me = hMe(x.f); if (!el) { if (then) then(); return; }
  var F0 = G.factions[x.f], s = E.say(x), so = hO(s[0]), opts = r ? null : E.opts(x), re = HISTV && HISTV.id === E.id;
  HISTV = { id: E.id, A: A, r: r, then: then || null };
  porReady(url, re ? 0 : 1600, function (okv) {
    if (!HISTV || HISTV.id !== E.id) return;
    var h = '<div class="hs-in' + (r ? ' res' : opts.length > 3 ? ' many' : '') + '"><div class="hs-pic' + (url ? '' : ' none') + '">' + (url ? '<i style="background-image:url(' + url + ')"></i>' : '') + '<span class="hs-han">' + E.h + '</span></div>' +
      '<div class="hs-date">' + dateStr() + '</div><h2>' + E.n + '</h2>';
    if (!r) {
      h += '<p class="hs-t">' + E.text(x) + '</p>' + (so ? '<div class="hs-say">' + porTag(so, 'sm') + '<div><b>' + so.n + '</b><q>' + s[1] + '</q></div></div>' : '') +
        '<div class="hs-opts">' + opts.map(function (o) { return '<button type="button" data-k="' + o.k + '"><b>' + o.t + '</b>' + (o.s ? '<small>' + o.s + '</small>' : '') + '</button>'; }).join('') + '</div>' +
        '<button class="hs-later" type="button" data-later="1">나중에 정하기</button>';
    } else {
      h += (me ? '' : '<p class="hs-who">' + (F0 ? '<b style="color:' + F0.color + '">' + F0.name + '</b>의 결정 — ' : '') + r.opt + '</p>') + '<p class="hs-t">' + r.t + '</p>' +
        (r.e.length ? '<ul class="hs-e">' + r.e.map(function (t) { return '<li>' + t + '</li>'; }).join('') + '</ul>' : '') + '<button class="btn' + (me ? ' pri' : '') + '" type="button" data-ok="1">확인</button>';
    }
    el.innerHTML = h + '</div>'; el.scrollTop = 0; el.hidden = false; el.offsetWidth; el.classList.add('on');
    if (!re) sfx('gong'); else sfx('ui');
  });
}
function hideHist(quiet) {
  var el = $('hist'), X = HISTV; if (!X) return; HISTV = null; el.classList.remove('on'); setTimeout(function () { if (!HISTV) el.hidden = true; }, 380);
  if (!quiet) sfx('ui'); if (X.then) X.then();
}
function histTap(e) {
  var X = HISTV, b = e.target.closest ? e.target.closest('button') : null; if (!X || !b) return;
  if (b.getAttribute('data-ok')) { hideHist(); return; }
  if (b.getAttribute('data-later')) { hideHist(); toast('할 일에 남겨 두었습니다 — 턴을 넘기면 맨 아래 것으로 정해집니다'); refreshSheet(); return; }
  var k = b.getAttribute('data-k'); if (!k) return;
  var A = X.A, r = histAnswer(k); if (!r.ok) { hideHist(); toast(r.msg); return; }
  if (typeof reindexScene === 'function') reindexScene();
  showHist(A, r, function () { refreshHud(); refreshSheet(); afterAction(); requestDraw(); askSoon(400); });
}
function flowHist() { var A = histAsk(); if (!A) { toast('이미 지나간 일입니다'); refreshSheet(); return; } showHist(A, null, null); }
/* 재생을 건너뛴 턴: 내 사람의 죽음은""")
u.rep("(e.t === 'coal' ? showCoal : showDied)(e,", "(e.t === 'hist' ? function (q, f) { showHist({ E: histDef(q.id), x: q.x }, q.r, f); } : e.t === 'coal' ? showCoal : showDied)(e,")
u.rep("(x.t === 'coal' && coalMine(x))) && !x.seen)", "(x.t === 'coal' && coalMine(x)) || (x.t === 'hist' && histMine(x))) && !x.seen)")
u.rep("function facB(f) {", "function histMine(e) { return ['f', 'u', 's', 'c', 't', 'z', 'w', 'y', 'vs'].some(function (k) { return e.x[k] === G.player && !(k === 't' && e.id !== 'xuzhou'); }); }      // v0.44: 나와 얽힌 사건인가(t 는 서주에서만 세력이고 다른 사건에서는 거점이다)\nfunction facB(f) {")
u.rep("e.t === 'died' || e.t === 'coal') return 2;", "e.t === 'died' || e.t === 'coal' || e.t === 'hist') return 2;")
u.rep("  } else if (e.t === 'coal') {                                       // v0.43(99)", """  } else if (e.t === 'hist') {                                       // v0.44(100): 남이 정한 갈림길 — 누를 때까지
    var hE = histDef(e.id); if (!hE) { cb(); return; }
    setCaption(e.f, '<b>' + hE.n + '</b>', 'big'); e.seen = 1; showHist({ E: hE, x: e.x }, e.r, pg(cb));
  } else if (e.t === 'coal') {                                       // v0.43(99)""")
# 내 차례 첫머리에 묻는다
u.rep("    if (MODAL) { askSoon(600); return; }\n    var x = duelAsks()[0];", "    if (MODAL || HISTV || FALLEN) { askSoon(600); return; }\n    var hk = histAsk() ? [G.seed0, G.turn, histAsk().E.id, histOf().ask.turn].join() : ''; if (hk && UI.histT !== hk) { UI.histT = hk; flowHist(); return; }      // v0.44(100): 한 턴에 한 번만 저절로 뜬다\n    var x = duelAsks()[0];")
u.rep("  var CO = coalNow();                                              // v0.43(99): 우리를 겨눈 연합\n", "  var HA = histAsk(); if (HA) out.push({ cls: 'warn', ic: '史', t: HA.E.n + ' — 정해야 합니다', s: '턴을 넘기면 맨 아래 것으로 정해집니다', go: ['hist'], lb: '정하기', say: HA.E.n + '의 일을 정하셔야 합니다.' });      // v0.44(100)\n  var CO = coalNow();                                              // v0.43(99): 우리를 겨눈 연합\n")
u.rep("  else if (g[0] === 'dip') flowDipOffer(g[1], g[2]);", "  else if (g[0] === 'hist') flowHist();                                 // v0.44(100)\n  else if (g[0] === 'dip') flowDipOffer(g[1], g[2]);")
u.rep("  if (pend.length) out.push({ k: 'pend',", "  if (histAsk()) out.push({ k: 'hist', t: '정하지 않은 역사의 갈림길', v: histAsk().E.n, go: ['hist'] });      // v0.44(100)\n  if (pend.length) out.push({ k: 'pend',")
u.rep("  if (UI.busy || !G || G.over || MODAL || UI.play) return;\n  if (!endqOn()) {", "  if (UI.busy || !G || G.over || MODAL || UI.play || HISTV) return;\n  if (!endqOn()) {")
u.rep("  $('fallen').addEventListener('click', function () { hideFallen(); });", "  $('hist').addEventListener('click', histTap);      // v0.44(100)\n  $('fallen').addEventListener('click', function () { hideFallen(); });")
# 시해된 군주
u.rep("var how = ax ? (e.by >= 0", "var how = e.word === '피살' ? '칼에 쓰러졌습니다' : ax ? (e.by >= 0")
# 새 판: 역사의 갈림길 켬 · 끔
u.rep("life: UI.lifePick !== false, diff:", "life: UI.lifePick !== false, hist: UI.histPick !== false, diff:")
u.rep("      var cuN = customLoad().filter(function (x) { return x.on !== false; }).length, cuAll", '''      h += '<button type="button" class="lifeb' + (st.hist ? ' on' : '') + '" data-a="hist" aria-pressed="' + (st.hist ? 'true' : 'false') + '"><b>역사 ' + (st.hist ? '켬' : '끔') + '</b><span>' + (st.hist ? '때와 사람이 맞으면 삼국지의 큰 사건이 찾아와 갈림길을 묻습니다' : '역사 속 사건이 일어나지 않습니다') + '</span></button>';      // v0.44(100)\n      var cuN = customLoad().filter(function (x) { return x.on !== false; }).length, cuAll''')
u.rep("      life: function () { st.life = !st.life; UI.lifePick = st.life; sfx('ui'); refreshDialog(); },", "      life: function () { st.life = !st.life; UI.lifePick = st.life; sfx('ui'); refreshDialog(); },\n      hist: function () { st.hist = !st.hist; UI.histPick = st.hist; sfx('ui'); refreshDialog(); },")
u.rep("newGame(st.f, undefined, st.scen, st.life, st.diff); customAdd(", "newGame(st.f, undefined, st.scen, st.life, st.diff); if (!st.hist) G.histOff = 1; customAdd(")
# 도움말
u.rep("  '<h3>소리</h3><p><b>음성</b>", "  '<h3>역사의 갈림길</h3><p>때와 사람이 맞으면 삼국지의 큰 사건이 찾아옵니다(반동탁 연합 · 삼고초려 · 적벽 · 번성 · 오장원 … 스물다섯 가지). 내 세력의 일이면 내가 정하고, 남의 일이면 그들이 정합니다. 판이 역사와 다르게 흘렀으면 일어나지 않는 것도 있습니다. 묻는 창을 [나중에 정하기]로 닫아 두면 할 일에 남고, 턴을 넘기면 맨 아래 것으로 정해집니다.</p><h3>소리</h3><p><b>음성</b>")
u.save()

s = F('src/style.css')
s.s = s.s.rstrip() + """
/* ---------- v0.44(100) 역사의 갈림길 ---------- */
#hist { position: absolute; inset: 0; z-index: 36; display: flex; overflow-y: auto; -webkit-overflow-scrolling: touch; background-color: #f6f2e8; background-image: var(--hanji); background-size: 240px 240px; opacity: 0; transition: opacity .42s; }
#hist[hidden] { display: none; }
#hist.on { opacity: 1; }
.hs-in { width: min(100%, 460px); margin: auto; padding: max(10px, env(safe-area-inset-top)) 18px calc(18px + env(safe-area-inset-bottom)); text-align: center; }
.hs-pic { position: relative; width: calc(100% + 36px); margin: 0 -18px 2px; aspect-ratio: 3 / 2; max-height: 40vh; }
.hs-pic i { position: absolute; inset: 0; background: center / cover no-repeat; mix-blend-mode: multiply; }
.hs-pic.none { aspect-ratio: 5 / 2; }
.hs-in.many .hs-pic { max-height: 25vh; }      /* 고를 것이 넷을 넘으면 그림을 줄인다 */
.hs-han { position: absolute; right: 14px; bottom: 8px; padding: 7px 5px; writing-mode: vertical-rl; font: 900 17px/1.12 var(--font-display); letter-spacing: .06em; color: #f4efe3; background: var(--seal); border-radius: 3px; transform: rotate(-2deg); opacity: .94; }
.hs-date { font: 700 12.5px var(--font-body); color: #6b655a; letter-spacing: .08em; }
#hist h2 { font: 900 27px var(--font-display); letter-spacing: .05em; margin: 2px 0 8px; }
.hs-t { font: 500 15px/1.68 var(--font-body); margin: 0 0 10px; text-align: left; word-break: keep-all; }
.hs-who { font: 700 13.5px/1.5 var(--font-body); color: #4b463d; margin: 0 0 8px; }
.hs-say { display: flex; gap: 10px; align-items: center; text-align: left; margin: 0 0 12px; padding: 8px 10px; border-left: 3px solid #6b655a; background: #0000000a; }
.hs-say b { font: 700 13px var(--font-body); display: block; }
.hs-say q { font: 600 14px/1.5 var(--font-body); word-break: keep-all; }
.hs-opts { display: flex; flex-direction: column; gap: 8px; }
.hs-opts button { text-align: left; padding: 11px 13px; border: 1.6px solid var(--ink); border-radius: 3px; background: #fffdf6b8; color: var(--ink); }
.hs-opts button b { display: block; font: 800 15.5px/1.35 var(--font-body); }
.hs-opts button small { display: block; margin-top: 3px; font: 500 12.5px/1.45 var(--font-body); color: #5c564b; word-break: keep-all; }
.hs-opts button:active { background: var(--ink); color: #f4efe3; }
.hs-opts button:active small { color: #d8d0bf; }
.hs-later { margin-top: 10px; padding: 8px 14px; background: none; border: 0; font: 600 13px var(--font-body); color: #6b655a; text-decoration: underline; text-underline-offset: 3px; }
.hs-e { list-style: none; margin: 0 0 14px; padding: 9px 12px; text-align: left; border-top: 1.4px solid #1b181533; border-bottom: 1.4px solid #1b181533; }
.hs-e li { font: 600 13.5px/1.6 var(--font-body); }
.hs-e li::before { content: '· '; color: var(--seal); font-weight: 900; }
#hist .btn { min-width: 132px; }
@media (max-height: 700px) { .hs-pic { max-height: 32vh; } .hs-t { font-size: 14px; line-height: 1.58; } #hist h2 { font-size: 23px; margin-bottom: 5px; } .hs-opts button { padding: 9px 11px; } }
"""
s.save()
w = F('pwa/sw.js')
w.rep("var DUEL = 'chunhado-duel-1';\n", "var DUEL = 'chunhado-duel-1';\nvar HISTC = 'chunhado-hist-1';      // v0.44(100): 역사의 갈림길 그림(hist/*.webp) — 같은 방식\n")
w.rep("&& k !== DUEL; })", "&& k !== DUEL && k !== HISTC; })")
import re
m = re.search(r"    if \(/\\/duel\\/\[\^/\]\+\\\.webp\$/\.test\(url\.pathname\)\) \{[^\n]*\n", w.s); assert m, 'duel 줄'
w.s = w.s.replace(m.group(0), m.group(0) + m.group(0).replace("/\\/duel\\/", "/\\/hist\\/").replace("caches.open(DUEL)", "caches.open(HISTC)"))
w.save()
print('s2 ok')
