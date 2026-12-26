/* ============================================================
   v0.56 다른 언어(일본어)로 보이기
   · 코드의 글은 만들 때(tools/langpack.py) L_[번호] 로 바뀌어 있다 — L_ 은 고른 언어의 표다.
   · 사람 · 땅 · 특기 이름처럼 판에 적히는 말은 어느 언어에서나 한국어 그대로다. 화면에 나갈 때 여기서 옮긴다:
     글 마디(MutationObserver) · 읽어 주는 이름(aria-label …) · 캔버스의 글씨.
   · 한국어로 하던 판의 옛 기록도 같은 길로 옮긴다(표에서 가장 길게 맞는 토막들로 나눈다).
   · 이용자가 한글로 지은 이름은 그대로 둔다. 태어난 아이의 이름은 아버지의 성과 이름자 표(KID_JA)로 짓는다.
   ============================================================ */
var JA_ = LANG === 'ja', LX = null;
var HAN_ = /[가-힣]/;
var KID_JA = {
  b: '충忠안安평平흥興녕寧익翼광広성成현賢무武준俊원元기基승承찬賛연延수秀통通정正화和휘輝윤允훈勲강剛담潭소昭진晋범範표彪굉宏홍弘함咸림林집集염炎빈彬건健규珪술述융隆택沢서瑞임任철哲웅雄창昌봉鳳운雲백伯개凱경慶근謹단端랑朗렴廉륜倫목穆민敏보輔상尚석碩섭燮순順식植악岳양良엄厳영英예叡온温완琬요耀우佑위偉은殷응応일逸재載전典종宗주周지志직直참参초超총聡추秋치治침忱탐耽태泰필弼하夏한翰합合항恒해楷혁赫형亨호浩환桓황煌회恢효孝후厚흠欽희熙',
  g: '연妍란蘭향香영瑛옥玉월月설雪선仙은銀혜恵아娥숙淑련蓮빙氷교嬌채彩예蕊완婉형馨희姫화花주珠정貞소素진珍하霞미美봉鳳운雲유柔경瓊단丹리梨매梅명明서瑞수秀순純실実애愛여麗용蓉윤潤인仁임琳자紫지芝춘春취翠홍紅효暁',
  s2: { '제갈': '諸葛', '사마': '司馬', '하후': '夏侯', '공손': '公孫', '황보': '皇甫', '태사': '太史', '순우': '淳于', '선우': '鮮于', '관구': '毌丘', '영호': '令狐', '남궁': '南宮' }
};
var JOSA_JA = { '이가': 'が', '은는': 'は', '을를': 'を', '과와': 'と' };
/* 아이의 이름: 성은 아버지의 한자(모르면 같은 성의 다른 사람), 이름자는 표에서 */
function langKid(o) {
  var n = o.n, sn = typeof surnameOf === 'function' ? surnameOf(n) : n.charAt(0), g = n.slice(sn.length), s = '', d = o.dad && LX.v[o.dad], k, i, c, t = KID_JA[o.sex === 'f' ? 'g' : 'b'], u = KID_JA[o.sex === 'f' ? 'b' : 'g'], r = '';
  if (d && o.dad.slice(0, sn.length) === sn) s = d.slice(0, sn.length);
  if (!s) s = KID_JA.s2[sn] || '';
  if (!s) for (k in L_V) if (k.length > 1 && k.slice(0, sn.length) === sn && LX.nm[k]) { s = L_V[k].slice(0, sn.length); break; }
  if (!s) return '';
  for (i = 0; i < g.length; i++) { c = t.indexOf(g.charAt(i)); if (c >= 0) { r += t.charAt(c + 1); continue; } c = u.indexOf(g.charAt(i)); if (c < 0) return ''; r += u.charAt(c + 1); }
  return s + r;
}
/* 이 판에 새로 생긴 이름(신무장 · 아이)을 표에 더한다. 새로 더한 것이 있으면 true */
function langNames() {
  var add = false, L = [], i, o;
  try { if (typeof G !== 'undefined' && G && G.officers) L = G.officers; } catch (e) { /* */ }
  for (i = 0; i < L.length; i++) { o = L[i]; if (!o || !o.n || LX.v[o.n] || !HAN_.test(o.n)) continue; LX.v[o.n] = (o.kid && langKid(o)) || o.n; langPut(LX.vb, o.n); add = true; }
  try { if (typeof customLoad === 'function') customLoad().forEach(function (x) { if (!LX.v[x.n] && HAN_.test(x.n)) { LX.v[x.n] = x.n; langPut(LX.vb, x.n); add = true; } }); } catch (e2) { /* */ }
  if (add) LX.c = {};
  return add;
}
function langPut(B, k) { var c = k.charAt(0); (B[c] = B[c] || []).push(k); B[c].sort(function (a, b) { return b.length - a.length; }); }
function langInit() {
  var i, k; LX = { v: {}, vb: {}, a: {}, ab: null, c: {}, n: 0, nm: {} };
  for (k in L_V) LX.v[k] = L_V[k];
  if (typeof BIOS !== 'undefined') for (k in BIOS) LX.nm[k] = 1;
  for (k in L_X) LX.a[k] = L_X[k];
  for (i = 0; i < L_KO.length; i++) if (!LX.a[L_KO[i]] || LX.a[L_KO[i]] === L_KO[i] || L_X[L_KO[i]] !== undefined) LX.a[L_KO[i]] = L_JA[i];
  for (k in L_V) LX.a[k] = L_V[k];
  for (k in LX.v) { var c = k.charAt(0); (LX.vb[c] = LX.vb[c] || []).push(k); }
  for (k in LX.vb) LX.vb[k].sort(function (a, b) { return b.length - a.length; });
}
function langAll() {                                              // 옛 기록에 쓰는 온 표(처음 쓸 때 만든다)
  if (LX.ab) return LX.ab; LX.ab = {}; var k, c;
  for (k in LX.a) if (HAN_.test(k)) { c = k.charAt(0); (LX.ab[c] = LX.ab[c] || []).push(k); }
  for (k in LX.ab) LX.ab[k].sort(function (a, b) { return b.length - a.length; });
  return LX.ab;
}
/* 한글이 이어진 토막을 이름들로 남김없이 나눈다. 못 나누면 null */
function langRun(r) {
  var n = r.length, best = [''], i, L, j, k;
  for (i = 0; i < n; i++) {
    if (best[i] === undefined) continue; L = LX.vb[r.charAt(i)]; if (!L) continue;
    for (j = 0; j < L.length; j++) { k = L[j]; if (r.substr(i, k.length) === k && (best[i + k.length] === undefined || k.length > 1)) if (best[i + k.length] === undefined) best[i + k.length] = best[i] + LX.v[k]; }
  }
  return best[n] === undefined ? null : best[n];
}
var JOSA_ONE = { '이': 'が', '가': 'が', '은': 'は', '는': 'は', '을': 'を', '를': 'を', '과': 'と', '와': 'と', '으로': 'へ', '로': 'へ', '의': 'の', '에': 'に', '도': 'も', '군': '軍', '군이': '軍が', '군은': '軍は', '군을': '軍を', '군의': '軍の' };
/* 온 글을 표의 토막들로 나눈다(옛 한국어 기록). 한글이 하나라도 남으면 null */
function langCut(s) {
  var A = langAll(), n = s.length, cost = [0], out = [''], i, j, L, k, c, v, w;
  if (n > 400) return null;
  function put(e, x, t) { if (cost[e] === undefined || x < cost[e]) { cost[e] = x; out[e] = t; } }
  for (i = 0; i < n; i++) {
    if (cost[i] === undefined) continue; c = s.charAt(i);
    if (!HAN_.test(c)) put(i + 1, cost[i] + 0.2, out[i] + c);
    L = A[c]; if (L) for (j = 0; j < L.length; j++) { k = L[j]; if (s.substr(i, k.length) === k) put(i + k.length, cost[i] + (k.length === 1 ? 2.5 : 1), out[i] + LX.a[k]); }
    L = LX.vb[c]; if (L) for (j = 0; j < L.length; j++) { k = L[j]; if (s.substr(i, k.length) === k) put(i + k.length, cost[i] + (k.length === 1 ? 2.5 : 0.9), out[i] + LX.v[k]); }
    if (i) for (w = 2; w > 0; w--) { v = JOSA_ONE[s.substr(i, w)]; if (v && s.substr(i, w).length === w) put(i + w, cost[i] + 1.5, out[i] + v); }
  }
  return cost[n] === undefined ? null : out[n];
}
function langFix(s) {                                             // 우리말의 띄어쓰기: 일본어에서는 조사 · 마침표 뒤를 띄우지 않는다
  if (s.indexOf('·') >= 0 || s.indexOf('・') >= 0) s = s.replace(/\s*[·・]\s*/g, '・');      // 가운뎃점: 우리 글의 ' · ' 는 붙여 쓴다
  s = s.replace(/([ぁ-ん一-龥々])\.(?![\w.])/g, '$1。').replace(/([ぁ-んァ-ヶ一-龥々]), (?=[ぁ-んァ-ヶ一-龥々〇])/g, '$1、');
  return s.replace(/([ぁ-んァ-ヶ一-龥々가-힣][がはをにのとへで]|[、。])\s+(?=[ぁ-んァ-ヶ一-龥々〇“「])/g, '$1').replace(/([一-龥々ァ-ヶー0-9%가-힣]) (?=[はがをにのとへでも](?:[^ぁ-ん]|$))/g, '$1');
}
/* 글 하나를 옮긴다 */
function tl(s) {
  if (!JA_ || !s) return s; s = String(s);
  if (!HAN_.test(s)) return s;
  if (!LX) langInit();
  var h = LX.c[s]; if (h !== undefined) return h;
  h = LX.a[s] || LX.v[s];
  if (!h) {
    var bad = false, t = s.replace(/[가-힣]+/g, function (r) { var x = langRun(r); if (x === null) { bad = true; return r; } return x; });
    if (bad && langNames()) { bad = false; t = s.replace(/[가-힣]+/g, function (r) { var x = langRun(r); if (x === null) { bad = true; return r; } return x; }); }
    if (bad) { var m = /^(\s*)([\s\S]*?)(\s*)$/.exec(s); h = LX.a[m[2]] ? m[1] + LX.a[m[2]] + m[3] : (langCut(s) || t); } else h = t;
  }
  h = langFix(h);
  if (++LX.n > 6000) { LX.c = {}; LX.n = 0; }
  return (LX.c[s] = h);
}
function T_(s) { return JA_ ? tl(s) : s; }                        // 화면을 거치지 않고 나가는 글(파일 이름 · 보내는 글)
var LANG_AT = ['aria-label', 'placeholder', 'title', 'alt'];
function langNode(n) {
  var v = n.nodeValue, t, p; if (!v) return;
  p = n.parentNode; if (p && (p.nodeName === 'SCRIPT' || p.nodeName === 'STYLE' || p.nodeName === 'TEXTAREA' || (p.hasAttribute && p.hasAttribute('data-nolang')))) return;
  t = HAN_.test(v) ? tl(v) : langFix(v);
  if (n.nextSibling && /[ぁ-んァ-ヶ一-龥々가-힣][がはをにのとへで] +$|[、。] +$/.test(t)) t = t.replace(/ +$/, '');
  if (n.previousSibling && /^ +[はがをにのとへでも](?:[^ぁ-ん]|$)/.test(t)) t = t.replace(/^ +/, '');
  if (t !== v) n.nodeValue = t;
}
function langEl(e) {
  if (e.hasAttribute('data-nolang')) return; var i, a, t;
  for (i = 0; i < LANG_AT.length; i++) { a = e.getAttribute(LANG_AT[i]); if (a && HAN_.test(a) && (t = tl(a)) !== a) e.setAttribute(LANG_AT[i], t); }      // 바뀐 것만 다시 적는다(이용자가 지은 이름이 남은 글을 되적으면 끝없이 돈다)
}
function langTree(n) {
  if (n.nodeType === 3) { langNode(n); return; }
  if (n.nodeType !== 1 || n.nodeName === 'SCRIPT' || n.nodeName === 'STYLE') return;
  langEl(n); var c = n.firstChild; while (c) { langTree(c); c = c.nextSibling; }
}
function langWatch() {
  if (typeof document === 'undefined' || typeof MutationObserver === 'undefined') return;
  new MutationObserver(function (R) {
    for (var i = 0; i < R.length; i++) {
      var r = R[i], j;
      if (r.type === 'childList') { for (j = 0; j < r.addedNodes.length; j++) langTree(r.addedNodes[j]); }
      else if (r.type === 'characterData') langNode(r.target);
      else langEl(r.target);
    }
  }).observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: LANG_AT });
  langTree(document.body);
  var P = window.CanvasRenderingContext2D && CanvasRenderingContext2D.prototype; if (!P) return;
  ['fillText', 'strokeText', 'measureText'].forEach(function (k) { var f = P[k]; P[k] = function (s) { arguments[0] = tl(s); return f.apply(this, arguments); }; });
  var d = Object.getOwnPropertyDescriptor(P, 'font');              // 캔버스의 글씨체도 일본어 글꼴로
  if (d && d.set) Object.defineProperty(P, 'font', { configurable: true, enumerable: d.enumerable, get: d.get, set: function (v) { d.set.call(this, String(v).replace(/Noto Serif KR/g, 'Noto Serif JP').replace(/Noto Sans KR/g, 'Noto Sans JP')); } });
}
function langLive() { if (JA_) return; JA_ = true; L_ = L_JA; langWatch();
  for (var i = 0; i < L_KO.length; i++) if (L_KO[i].length > 9 && HELP_HTML.indexOf(L_KO[i]) >= 0) HELP_HTML = HELP_HTML.split(L_KO[i]).join(L_JA[i]); }      // 페이지를 다시 열 수 없는 곳: 표만 바꾼다(코드가 처음에 만들어 둔 글은 사전으로 옮긴다)
if (JA_) langWatch();
