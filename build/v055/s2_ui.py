# -*- coding: utf-8 -*-
"""v0.55 신무장을 만드는 창 — 초상을 바로 옆에 크게 · 생년(시대마다의 나이) · 수군 적성(ui_panels · style).
   요청(12-25 07:25): "신무장 초상화를 고를 때 바로 옆에서 크게 보여줘서 고르기 편하게 하고, … 생년을 정해서 어느 시대에 시작하느냐에 따라 나이가 결정되게끔 해줘" """
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
u = F('src/ui_panels.js')
u.rep("porTag({ por: x.por }) + '<span class=\"mid\"><span class=\"nm\">' + x.n + (x.sk ? ' <em>' + x.sk + '</em>' : '') + '</span>'", "porTag({ por: x.por }) + '<span class=\"mid\"><span class=\"nm\">' + x.n + '<small class=\"cu-by\">' + x.by + '년생</small>' + (x.sk ? ' <em>' + x.sk + '</em>' : '') + '</span>'")
u.rep("function customOn() {", """/* v0.55 생년: 시대마다의 나이 한 줄 — 흐린 칸 = 아직 어리다(장성하면 나온다), 줄 그은 칸 = 세상을 떠난 뒤 */
function custAges(x) {
  var P = { n: (x.n || '').replace(/\\s+/g, ''), by: x.by }, kid = 0, dead = 0, h = scenarioList().map(function (s) {
    var ph = custPhase(P, s.year), a = custAge(P, s.year); if (ph === 'kid') kid = 1; if (ph === 'dead') dead = 1;
    return '<span class="' + ph + '"><i>' + s.year + '</i><b>' + (ph === 'dead' || a < 1 ? '–' : a) + '</b></span>';
  }).join(''), t = [];
  if (kid) t.push('흐린 시대에는 아직 어려, 열다섯이 되는 <b>' + (x.by + CUSTOM_K.adult - 1) + '년</b>부터 나옵니다.' + (custAt(x) === 'lord' ? ' 그때는 세력 없이 재야로 나옵니다.' : ''));
  if (dead) t.push('줄 그은 시대에는 이미 세상을 떠났습니다.');
  return '<div class="cu-ages">' + h + '</div><p class="note cu-agn">' + (t.join(' ') || '시작하는 해의 나이입니다. 모든 시대에 나옵니다.') + '</p>';
}
function customOn() {""")
u.rep("AN = ['창', '극', '노', '기', '병기'], bad = customNames();", "AN = ['창', '극', '노', '기', '병기', '수군'], bad = customNames();")
u.rep("apt: 'BBBBB', sk: '', por: CUSTOM_POR.filter(function (k) { return !usedP[k]; })[0] || CUSTOM_POR[0], on: true, at: 'lord', home: '', col: -1 };", "apt: 'BBBBB', nav: 'B', by: K.by, sk: '', por: CUSTOM_POR.filter(function (k) { return !usedP[k]; })[0] || CUSTOM_POR[0], on: true, at: 'lord', home: '', col: -1 };")
u.rep("  function pts(a) { var n = 0; for (var i = 0; i < 5; i++) n += 'CBAS'.indexOf((a || st.apt).charAt(i)); return n; }", """  function all6() { return st.apt + (st.nav || 'C'); }            // v0.55 창 극 노 기 병기 수군
  function pts(a) { var n = 0; for (var i = 0; i < 6; i++) n += 'CBAS'.indexOf((a || all6()).charAt(i)); return n; }
  var sex = /^n37f/.test(st.por) ? 'f' : 'm';                      // v0.55 초상을 고르는 칸: 남 · 여
  function pors() { return CUSTOM_POR.filter(function (k) { return k.charAt(3) === sex; }).map(function (k) { return '<button type="button" data-a="por" data-v="' + k + '" class="' + (k === st.por ? 'on' : '') + (usedP[k] ? ' used' : '') + '" aria-pressed="' + (k === st.por) + '" aria-label="초상 ' + (sex === 'f' ? '여 ' : '남 ') + (+k.slice(4)) + (usedP[k] ? ' · 다른 신무장이 쓰는 초상' : '') + '">' + porTag({ por: k }) + '</button>'; }).join(''); }
  function big(k) {                                                // 크게 보는 초상: 새 그림을 다 받은 뒤에 바꾼다(빈 칸이 번쩍이지 않게)
    var u = sceneUrl(k), im = new Image(); im.onload = im.onerror = function () { var e = $('cuBig'); if (e && st.por === k) e.innerHTML = sceneTag({ por: k }); }; im.src = u || '';
  }""")
u.rep("""+ '<div class="dlg-b cue"><div class="cu-top">' + sceneTag({ por: st.por }) + '<div class="cu-id"><label class="cu-lb">이름 <small>네 글자까지</small></label><input class="cu-nm\"""", """+ '<div class="dlg-b cue"><div class="cu-id"><input class="cu-nm\"""")
u.rep("""placeholder="이름"><p class="note">' + K.age + '세로 나옵니다. 이 기기에 적어 둡니다.</p></div></div>' + atBox() +
        '<div class="sec">초상 <em class="cnt">' + (/^n37f/.test(st.por) ? '여' : '남') + '</em></div><div class="cu-pors">';
      CUSTOM_POR.forEach(function (k) { h += '<button type="button" data-a="por" data-v="' + k + '" class="' + (k === st.por ? 'on' : '') + (usedP[k] ? ' used' : '') + '" aria-label="초상 ' + k.slice(3) + '">' + porTag({ por: k }) + '</button>'; });
      h += '</div><div class="sec">능력""", """placeholder="이름 (네 글자까지)" aria-label="이름"><div class="cu-sex" role="group" aria-label="초상">' + [['m', '남'], ['f', '여']].map(function (q) { return '<button type="button" data-a="sex" data-v="' + q[0] + '" class="' + (sex === q[0] ? 'on' : '') + '" aria-pressed="' + (sex === q[0]) + '">' + q[1] + '</button>'; }).join('') + '</div></div>' +
        '<div class="cu-pick"><div class="cu-big" id="cuBig">' + sceneTag({ por: st.por }) + '</div><div class="cu-pors" id="cuPors">' + pors() + '</div></div>' +
        '<div class="sec">생년 <em class="cnt" id="cuBy">' + st.by + '년</em></div><div class="cu-yr"><button type="button" data-a="by" data-v="-1" aria-label="한 해 먼저">−</button><input type="range" min="' + K.byLo + '" max="' + K.byHi + '" step="1" value="' + st.by + '" data-i="by" id="cuByR" aria-label="생년"><button type="button" data-a="by" data-v="1" aria-label="한 해 나중">+</button></div><div id="cuAges">' + custAges(st) + '</div>' + atBox();
      h += '<div class="sec">능력""")
u.rep("for (var i = 0; i < 5; i++) h += '<button type=\"button\" data-a=\"apt\" data-v=\"' + i + '\" class=\"ap-' + st.apt.charAt(i) + '\">' + AN[i] + '<b>' + st.apt.charAt(i) + '</b></button>';", "for (var i = 0; i < 6; i++) h += '<button type=\"button\" data-a=\"apt\" data-v=\"' + i + '\" class=\"ap-' + all6().charAt(i) + '\">' + AN[i] + '<b>' + all6().charAt(i) + '</b></button>';")
u.rep("누를 때마다 C → B → A → S. 점수는 S 3 · A 2 · B 1.", "누를 때마다 C → B → A → S. 점수는 S 3 · A 2 · B 1. 수군은 배를 탄 동안의 솜씨입니다.")
u.rep("(why() || '능력의 합 ' + sum() + ' · 적성 ' + st.apt)", "(why() || '능력의 합 ' + sum() + ' · 적성 ' + pts())")
u.rep("nm: function (el) { st.n = el.value; var w = $('cuWhy'); if (w) w.textContent = why() || '능력의 합 ' + sum() + ' · 적성 ' + st.apt; },", """nm: function (el) { st.n = el.value; var w = $('cuWhy'), g = $('cuAges'); if (w) w.textContent = why() || '능력의 합 ' + sum() + ' · 적성 ' + pts(); if (g) g.innerHTML = custAges(st); },
      by: function (el) {                                          // v0.55 생년: 밀거나 − + 로 한 해씩
        var d = el.getAttribute('data-v'), r = $('cuByR'); st.by = Math.max(K.byLo, Math.min(K.byHi, d ? st.by + (+d) : +el.value)); if (d && r) r.value = st.by;
        var b1 = $('cuBy'), g = $('cuAges'); if (b1) b1.textContent = st.by + '년'; if (g) g.innerHTML = custAges(st);
      },""")
u.rep("      por: function (el) { st.por = el.getAttribute('data-v'); refreshDialog(); },", """      por: function (el) { st.por = el.getAttribute('data-v'); [].forEach.call(document.querySelectorAll('#cuPors button'), function (b) { var on = b === el; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); big(st.por); sfx('ui'); },
      sex: function (el) { sex = el.getAttribute('data-v'); sfx('ui'); refreshDialog(); },""")
u.rep("var i = +el.getAttribute('data-v'), cur = 'CBAS'.indexOf(st.apt.charAt(i)), nx = (cur + 1) % 4, a2 = st.apt.slice(0, i) + 'CBAS'.charAt(nx) + st.apt.slice(i + 1);", "var i = +el.getAttribute('data-v'), a0 = all6(), cur = 'CBAS'.indexOf(a0.charAt(i)), nx = (cur + 1) % 4, a2 = a0.slice(0, i) + 'CBAS'.charAt(nx) + a0.slice(i + 1);")
u.rep("{ a2 = st.apt.slice(0, i) + 'C' + st.apt.slice(i + 1); toast(", "{ a2 = a0.slice(0, i) + 'C' + a0.slice(i + 1); toast(")
u.rep("        st.apt = a2; refreshDialog();", "        st.apt = a2.slice(0, 5); st.nav = a2.charAt(5); refreshDialog();")
u.rep("<b>어느 시대로 새 판을 시작하든</b> 정해 둔 자리로 나옵니다.", "<b>어느 시대로 새 판을 시작하든</b> 정해 둔 자리로 나오고, 나이는 생년을 따릅니다.")
# 새 판 창: 이 시대에 나오지 않는 신무장을 한 줄로
u.rep("h += '</div><p class=\"dfn\" id=\"dfN\">' + diffText(st.diff) + '</p><div class=\"rows\">';", """h += '</div><p class="dfn" id="dfN">' + diffText(st.diff) + '</p>' + custEra(CD, S.year) + '<div class="rows">';""")
u.rep("function showFactionSelect() {", """/* v0.55 새 판 창의 한 줄: 이 시대에 바로 나오지 않는 신무장 */
function custEra(CD, y) {
  var kid = [], dead = []; CD.forEach(function (x) { var p = custPhase(x, y); if (p === 'kid') kid.push(x.n + '(' + (x.by + CUSTOM_K.adult - 1) + '년)'); else if (p === 'dead') dead.push(x.n); });
  if (!kid.length && !dead.length) return '';
  function some(a) { return a.length > 4 ? a.slice(0, 4).join(' · ') + ' 외 ' + (a.length - 4) : a.join(' · '); }
  return '<p class="note cu-era">신무장 — ' + (kid.length ? '장성하면 나옴: ' + some(kid) : '') + (kid.length && dead.length ? ' / ' : '') + (dead.length ? '세상을 떠남: ' + some(dead) : '') + '</p>';
}
function showFactionSelect() {""")
u.save()

s = F('src/style.css')
s.rep(""".cu-top { display: flex; gap: 12px; align-items: stretch; }
.cu-top .por.sc { flex: none; width: 96px; height: 128px; }
.cu-top .por.lg { flex: none; width: 96px; height: 96px; }
.cu-id { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px; }
.cu-lb { font-size: 12px; color: var(--dim); } .cu-lb small { margin-left: 4px; }
.cu-nm { width: 100%;""", """.cu-id { display: flex; gap: 8px; }                              /* v0.55: 이름 · 남/여, 그 아래 큰 초상과 고르는 칸이 나란히 */
.cu-sex { flex: none; display: flex; } .cu-sex button { width: 44px; height: 44px; border: 1px solid var(--line-2); background: var(--paper-2); font: 700 15px var(--font-body); color: var(--ink-2); }
.cu-sex button:first-child { border-radius: 3px 0 0 3px; } .cu-sex button:last-child { border-radius: 0 3px 3px 0; border-left: 0; } .cu-sex button.on { background: var(--ink); border-color: var(--ink); color: var(--paper); }
.cu-pick { display: flex; gap: 10px; align-items: flex-start; margin-top: 10px; }
.cu-big { flex: 1; min-width: 0; max-width: 240px; position: sticky; top: 0; } .cu-big .por.sc, .cu-big .por.lg { display: block; width: 100%; height: auto; aspect-ratio: 3 / 4; }
.cu-yr { display: flex; gap: 8px; align-items: center; } .cu-yr input { flex: 1; min-width: 0; } .cu-yr button { flex: none; width: 44px; height: 44px; border: 1px solid var(--line-2); border-radius: 3px; background: var(--paper-2); font: 700 20px var(--font-body); color: var(--ink); }
.cu-ages { display: grid; grid-template-columns: repeat(9, 1fr); gap: 3px; margin-top: 6px; } .cu-ages span { display: flex; flex-direction: column; align-items: center; padding: 4px 0 5px; border: 1px solid var(--line-2); border-radius: 2px; background: var(--paper); }
.cu-ages i { font: 500 11px var(--font-body); color: var(--dim); font-variant-numeric: tabular-nums; } .cu-ages b { font: 700 17px/1.15 var(--font-display); color: var(--ink); }
.cu-ages .kid { background: none; border-style: dashed; } .cu-ages .kid b { color: var(--dim); font-weight: 500; opacity: .75; } .cu-ages .dead { background: none; border-color: transparent; } .cu-ages .dead i, .cu-ages .dead b { text-decoration: line-through; opacity: .6; }
.note.cu-agn { margin: 6px 0 0; min-height: 1.5em; } .cu-by { margin-left: 6px; font: 500 12px var(--font-body); color: var(--dim); } .note.cu-era { margin: 6px 0 8px; }
.cu-nm { flex: 1; min-width: 0;""")
s.rep(".cu-pors { display: grid; grid-template-columns: repeat(6, 1fr); gap: 5px; }", ".cu-pors { flex: none; display: grid; grid-template-columns: repeat(3, 46px); gap: 4px; }\n@media (min-width: 400px) { .cu-pors { grid-template-columns: repeat(4, 46px); } }")
s.rep(".cu-pors button { padding: 0; aspect-ratio: 1; border: 2px solid transparent;", ".cu-pors button { padding: 0; width: 46px; height: 46px; border: 2px solid transparent;")
s.rep(".cu-pors button.on { border-color: var(--seal); }", ".cu-pors button.on { border-color: var(--seal); box-shadow: 0 0 0 1px var(--seal); }")
s.rep(".cu-apt { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; }", ".cu-apt { display: grid; grid-template-columns: repeat(6, 1fr); gap: 5px; }")
s.rep(".cu-apt button b { margin-left: 5px;", ".cu-apt button { padding: 0; white-space: nowrap; } .cu-apt button b { margin-left: 3px;")
s.save()
print('v055 s2 ok')
