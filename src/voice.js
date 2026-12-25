/* 삼국지 천하도 — 중국어 음성(v0.13)
   v0.41(88): 갈래 일곱과 이름난 무장의 대사가 voice/voice41.json 으로 더해진다(voiceMore)
   소리: src/voicedata.js 의 VOICE_DATA — '<갈래>_<상황>_<1|2>' → mp3(base64) 120개. VOICE_TEXT 는 그 대사 [中文, 뜻].
   갈래 다섯: 맹장 brave · 지장 sage · 군주 lord · 무장 gen · 여장 lady (voiceKind 가 무장마다 고른다)
   상황 열둘: 출진 deploy · 공격 attack · 전법 tactic · 대성공 great · 실패·피격 hurt · 적 부대 궤멸 rout · 거점 함락 fall · 퇴각 retreat
              · 일기토 duel · 계략 성공 ploy · 명령 받음 order · 등용에 응함 join
   voiceSay(o, sit, opt)  무장 o 가 한마디 한다. 못 하면(꺼 둠 · 소리를 아직 못 냄 · 더 무거운 말이 나오는 중) 조용히 넘어간다.
     opt.p      이 확률로만 말한다(같은 말이 너무 잦지 않게)
     opt.delay  이만큼 뒤에(밀리초)
     opt.at     [c, r] — 그 칸 위에 뜻(우리말)을 잠깐 띄운다
     opt.cap    function (뜻, 中文) — 뜻을 다른 곳에 적을 때
   화면의 소리일 뿐이라 판의 주사위(rnd)는 쓰지 않는다. 소리는 효과음과 같은 길(sndBus)로 나간다 — 효과음을 끄면 음성도 꺼진다. */
var VOICE = { buf: {}, order: [], cur: null, tok: 0, last: {}, alt: {}, said: 0 };
var SAYV = null;                                   // 방금 고른 대화창의 말(sayLine 이 적어 둔다) — talk 가 같은 무장의 것이면 음성을 붙인다
var VOICE_KEEP = 24;                               // 풀어서 쥐고 있는 소리의 수(나머지는 쓸 때 다시 푼다)
var VOICE_WOMEN = (function () { var m = {}, L = (typeof SCENARIO !== 'undefined' && SCENARIO.women) || []; for (var i = 0; i < L.length; i++) m[L[i]] = 1; return m; })();      // v0.17: 명부(roster.js)의 여성 표
var VOICE_LADY = { '초선': 1, '축융': 1, '대교': 1, '소교': 1, '여령기': 1, '손상향': 1, '황월영': 1, '채염': 1, '왕이': 1, '마운록': 1, '견씨': 1 };
var VOICE_PRI = { fall: 5, duel: 5, join: 4, rout: 4, great: 4, tactic: 3, ploy: 3, retreat: 3, deploy: 2, order: 2, attack: 2, hurt: 1 };
/* 대화창의 말 갈래(SAY 의 열쇠) → 음성의 상황. 여기 없는 말에는 음성이 붙지 않는다 */
var VOICE_KEY = { deploy: 'deploy', joined: 'join', draft: 'order', patrol: 'order', train: 'order', produce: 'order', develop: 'order', merge: 'order', move: 'order', trans: 'order', advisor: 'order', trade: 'order', corps: 'order', cdev: 'order', carm: 'order', catk: 'order', csup: 'order', envoy: 'order' };
/* v0.41(88) 새 음성: 갈래 일곱(노장 elder · 젊은 무장 youth · 모사 wily · 젊은 책사 young · 폭군 tyrant · 부인 dame · 남만 wild)과 이름난 무장의 제 대사('@이름_상황').
   voice/voice41.json = { D: { 이름: mp3(base64) }, T: { 이름: [中文, 뜻] } }. 판이 열린 뒤 한 번 받는다 */
/* v0.55 앱판: 한마디가 저마다 파일 하나다(VOICE_DATA 의 값 = 'res/<지문>.mp3', VOICE_FILES = 1) — 그 말을 할 때 받는다. 여기서는 voice41.json 을 받지 않는다 */
var VOICE_MORE = { st: 0, url: 'voice/voice41.json' };
var VOICE_BASE = { elder: 'gen', youth: 'gen', wily: 'sage', young: 'sage', tyrant: 'lord', dame: 'lady', wild: 'brave' };      // 새 묶음을 받기 전에 대신 쓰는 갈래
var VOICE_WILY = { '가후': 1, '이유': 1, '사마의': 1, '정욱': 1, '법정': 1, '종회': 1, '허유': 1, '곽도': 1, '봉기': 1, '화흠': 1, '제갈각': 1, '사마소': 1, '손준': 1, '황호': 1, '만총': 1, '장송': 1 };
var VOICE_TYRANT = { '동탁': 1, '원술': 1, '이각': 1, '곽사': 1, '장각': 1, '엄백호': 1, '조상': 1, '공손연': 1, '손호': 1, '하진': 1, '번조': 1, '장제': 1 };
var VOICE_WILD = { '맹획': 1, '올돌골': 1, '맹우': 1, '타사대왕': 1, '목록대왕': 1, '대래동주': 1, '망아장': 1, '동도나': 1, '아회남': 1, '금환삼결': 1, '사마가': 1, '옹개': 1, '고정': 1, '악환': 1 };
function voiceMore() {
  if (VOICE_MORE.st || typeof VOICE_FILES !== 'undefined' || typeof fetch === 'undefined' || !/^http/.test(location.protocol)) return;
  VOICE_MORE.st = 1;
  fetch(VOICE_MORE.url).then(function (r) { if (!r.ok) throw new Error('voice ' + r.status); return r.json(); }).then(function (o) {
    var k; for (k in o.D) VOICE_DATA[k] = o.D[k]; for (k in o.T) VOICE_TEXT[k] = o.T[k]; VOICE_MORE.st = 2;
  }).catch(function () { VOICE_MORE.st = 3; });
}
function voiceKind(o) {
  var k = voiceKind0(o), age = typeof ageOf === 'function' && o.by ? ageOf(o) : 0;
  if (k === 'lady') return o.war < 60 ? 'dame' : 'lady';
  if (VOICE_WILD[o.n]) return 'wild';
  if (VOICE_TYRANT[o.n]) return 'tyrant';
  if (k === 'brave' || k === 'gen') return age >= 55 ? 'elder' : (k === 'gen' && age && age <= 24 ? 'youth' : k);
  if (VOICE_WILY[o.n]) return 'wily';
  if (k === 'sage') return age && age <= 30 ? 'young' : k;
  return k;
}
/* 그 무장이 그 상황에 할 말의 이름: 제 대사(네 번에 세 번) → 갈래의 두 줄을 번갈아 → 새 묶음이 아직 없으면 본래 갈래 */
function voiceName(o, sit) {
  var own = '@' + o.n + '_' + sit; if (VOICE_DATA[own] && Math.random() < 0.75) return own;
  var kind = voiceKind(o); if (!VOICE_DATA[kind + '_' + sit + '_1']) kind = VOICE_BASE[kind] || kind;
  var key = kind + '_' + sit, n = VOICE.alt[key] = VOICE.alt[key] ? 3 - VOICE.alt[key] : 1 + Math.floor(Math.random() * 2);
  return key + '_' + n;
}
function voiceKind0(o) {
  if (VOICE_LADY[o.n] || VOICE_WOMEN[o.n] || /^gf\d/.test(o.por || '')) return 'lady';
  if (o.war >= 88 && o.int < 72) return 'brave';             // 여포 · 장비 · 손책 같은 이는 군주여도 맹장의 목소리
  if (isLord(o)) return 'lord';
  if (o.war < 70 && o.int >= o.war) return 'sage';           // 싸움보다 머리를 쓰는 이
  return 'gen';
}
function voiceOn() {
  if (UI.voice !== false && UI.sound && G) voiceMore();                 // v0.41(88): 판이 열려 있고 음성을 켜 두었을 때만 받는다
  return UI.voice !== false && !!UI.sound && typeof VOICE_DATA !== 'undefined' && !!AC; }
function voiceBuf(name, cb) {
  var b = VOICE.buf[name]; if (b) { cb(b); return; }
  var d = VOICE_DATA[name]; if (!d) return;
  function dec(ab) {
    var pr = AC.decodeAudioData(ab, ok, bad);
    if (pr && pr.catch) pr.catch(bad);
  }
  var ok, bad;
  try {
    ok = function (buf) {
      if (!VOICE.buf[name]) { VOICE.buf[name] = buf; VOICE.order.push(name); while (VOICE.order.length > VOICE_KEEP) delete VOICE.buf[VOICE.order.shift()]; }
      cb(buf);
    }; bad = function () { /* 이 말은 건너뛴다 */ };
    if (d.slice(0, 4) === 'res/') { fetch(d).then(function (r) { if (!r.ok) throw new Error('voice ' + r.status); return r.arrayBuffer(); }).then(dec).catch(bad); return; }      // v0.55
    var bin = atob(d), u8 = new Uint8Array(bin.length), i;
    for (i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    dec(u8.buffer);
  } catch (e) { /* */ }
}
function voiceStop(quick) {
  var c = VOICE.cur; VOICE.cur = null; VOICE.tok++;
  if (!c || !c.g || !AC) return;
  try { var t = AC.currentTime; c.g.gain.cancelScheduledValues(t); c.g.gain.setValueAtTime(Math.max(0.0001, c.g.gain.value), t); c.g.gain.exponentialRampToValueAtTime(0.0001, t + (quick ? 0.03 : 0.09)); c.s.stop(t + 0.12); } catch (e) { /* */ }
}
/* 칸 위에 잠깐 뜨는 뜻풀이(우리말) */
function voiceCap(c, r, text, delay) {
  try {
    var el = document.createElement('div'); el.className = 'flt vsay'; el.textContent = '「' + text + '」'; el.style.opacity = 0;
    $('fx').appendChild(el);
    UI.floats.push({ p: hexPos(c, r), el: el, t0: performance.now() + (delay || 0), dur: 1900, dy: -50 }); UI.render = true;
  } catch (e) { /* */ }
}
function voiceSay(o, sit, opt) {
  if (!o || !VOICE_PRI[sit] || !voiceOn()) return false;
  opt = opt || {};
  if (opt.p !== undefined && Math.random() >= opt.p) return false;
  var now = performance.now(), pri = VOICE_PRI[sit], cur = VOICE.cur, delay = opt.delay || 0;
  if (now - (VOICE.last[o.id + ':' + sit] || 0) < 1200) return false;            // 같은 이의 같은 말이 겹쳐 불렸다
  if (cur && now + delay < cur.end) {                                              // 다른 말이 나오는 중
    if (pri <= cur.pri) return false;
    var left = cur.end - now;
    if (left <= Math.max(700, delay)) delay = Math.max(delay, left + 60);          // 곧 끝난다 → 그 뒤에 잇는다
    else voiceStop();                                                              // 길게 남았다 → 앞의 말을 줄이고 이 말을 한다
  }
  try {
    if (AC.state === 'suspended') AC.resume();
    var name = voiceName(o, sit);
    if (!VOICE_DATA[name]) return false;
    var tok = ++VOICE.tok, slot = VOICE.cur = { pri: pri, end: now + delay + 1600, name: name, s: null, g: null };
    VOICE.last[o.id + ':' + sit] = now;
    voiceBuf(name, function (buf) {
      if (tok !== VOICE.tok || VOICE.cur !== slot || !voiceOn()) return;           // 그 사이에 다른 말이 차지했다
      if (performance.now() - now > delay + 1800) { VOICE.cur = null; return; }      // v0.55: 받느라 늦은 말은 하지 않는다(다음에는 받아 둔 것으로)
      var wait = Math.max(0, delay - (performance.now() - now)) / 1000, s = AC.createBufferSource(), g = AC.createGain();
      s.buffer = buf; g.gain.value = 0.95; s.connect(g); g.connect(sndBus()); s.start(AC.currentTime + wait);
      slot.s = s; slot.g = g; slot.end = performance.now() + (wait + buf.duration) * 1000;
      s.onended = function () { if (VOICE.cur === slot) VOICE.cur = null; };
      VOICE.said++;
      var tx = typeof VOICE_TEXT !== 'undefined' && VOICE_TEXT[name];
      if (tx) { if (opt.cap) setTimeout(function () { try { opt.cap(tx[1], tx[0]); } catch (e) { /* */ } }, wait * 1000); else if (opt.at) voiceCap(opt.at[0], opt.at[1], tx[1], wait * 1000); }
    });
    return name;
  } catch (e) { return false; }
}
/* 대화창이 뜰 때: 그 말이 sayLine 으로 방금 고른 것이면 갈래에 맞는 음성을 붙인다 */
function voiceTalk(o) {
  var v = SAYV; SAYV = null;
  if (!o || !v || v.o !== o.id || performance.now() - v.t > 150) return;
  var sit = VOICE_KEY[v.key];
  if (sit) voiceSay(o, sit, sit === 'order' ? { p: 0.7 } : null);
}
/* 싸움 한 번의 음성. phase 0 = 시작할 때(치는 쪽의 기합 — 말이 나갔으면 그 이름을 돌려준다), 1 = 맞은 뒤(결과에 따른 한마디). 내가 낀 싸움에만 붙는다 */
function voiceAct(res, phase) {
  if (!res || !voiceOn() || G.over) return false;
  if (res.af !== G.player && res.tf !== G.player) return false;
  var A = res.alead >= 0 ? off(res.alead) : null, T = res.tlead >= 0 ? off(res.tlead) : null, mineA = res.af === G.player;
  var a0 = [res.ac0, res.ar0], a1 = [res.ac1 !== undefined ? res.ac1 : res.ac0, res.ar1 !== undefined ? res.ar1 : res.ar0], t1 = [res.tc1 !== undefined ? res.tc1 : res.c, res.tr1 !== undefined ? res.tr1 : res.r];
  if (!phase) {
    if (!A) return false;
    if (res.kind === 'tactic') return voiceSay(A, 'tactic', { at: a0 });
    if (res.kind === 'attack') return voiceSay(A, 'attack', { at: a0, p: mineA ? 0.7 : 0.4 });
    return false;
  }
  if (res.fell) { if (A) voiceSay(A, 'fall', { at: a1, delay: 700 }); return; }
  if (res.tid >= 0 && res.tAlive === false) {                                   // 맞은 부대가 무너졌다: 친 쪽이 외치거나, 진 쪽이 물러나며 한마디
    if (A && (!T || Math.random() < 0.6)) voiceSay(A, 'rout', { at: a1, delay: 450 });
    else if (T) voiceSay(T, 'retreat', { at: [res.c, res.r], delay: 450 });
    return;
  }
  if (res.aAlive === false) { if (A) voiceSay(A, 'retreat', { at: a0, delay: 450 }); return; }
  if (res.kind === 'ploy') { if (A) voiceSay(A, res.success ? 'ploy' : 'hurt', { at: a0, delay: 350, p: res.success ? 1 : 0.6 }); return; }
  if (res.kind === 'tactic' && res.fail) { if (A) voiceSay(A, 'hurt', { at: a1, delay: 400, p: 0.7 }); return; }
  if (res.crit && A) { voiceSay(A, 'great', { at: a1, delay: 400 }); return; }
  var tu = res.tid >= 0 ? UMAP[res.tid] : null;
  if (T && tu && res.dmg && res.dmg >= 0.3 * (tu.troops + res.dmg)) voiceSay(T, 'hurt', { at: t1, delay: 450, p: 0.5 });      // 한 번에 셋 중 하나 넘게 잃었다
}
