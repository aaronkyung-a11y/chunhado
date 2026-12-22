# -*- coding: utf-8 -*-
"""v0.41(88) 음악과 음성: 주군이 머무는 주(州)마다 다른 평시 음악(13곡) · 목소리 갈래 +7 · 이름난 무장 48명의 제 대사.
   (12-15 20:51) "음성과 음악이 다양하면 좋겠다. 주 에 따라서 음악이 달라도 좋고" → (12-16 11:55) "음악 a 이되, 주군이 있는 곳. 음성 b,c"
   새 음성(408줄)은 본문 밖 voice/voice41.json — 판이 열린 뒤에 받는다. 받기 전 · 못 받으면(파일 하나로 여는 판) 전처럼 다섯 갈래로 말한다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js'); v = F('src/voice.js'); g = F('src/ui3d.js'); u = F('src/ui_panels.js'); w = F('pwa/sw.js')

d.rep("var SEASONS = ", """/* v0.41(88) 주(州): 도시 → 주. 관문은 가장 가까운 도시의 것을 따른다(zhouAt). 옛 열세 주 가운데 지도에 있는 열둘 + 익주에서 남중을 떼었다 */
var ZHOU = { si: '사예', yu: '예주', yan: '연주', ji: '기주', you: '유주', bing: '병주', qing: '청주', xu: '서주', liang: '양주(涼)', yi: '익주', nan: '남중', jing: '형주', yang: '양주(揚)' };
var ZHOU_OF = { '낙양': 'si', '장안': 'si', '홍농': 'si', '허창': 'yu', '여남': 'yu', '진류': 'yan', '복양': 'yan', '업': 'ji', '남피': 'ji', '계': 'you', '북평': 'you', '양평': 'you', '진양': 'bing',
  '북해': 'qing', '평원': 'qing', '하비': 'xu', '소패': 'xu', '안정': 'liang', '천수': 'liang', '무위': 'liang', '한중': 'yi', '자동': 'yi', '강주': 'yi', '영안': 'yi', '성도': 'yi', '건녕': 'nan', '운남': 'nan',
  '상용': 'jing', '완': 'jing', '신야': 'jing', '양양': 'jing', '강릉': 'jing', '강하': 'jing', '장사': 'jing', '무릉': 'jing', '계양': 'jing', '영릉': 'jing', '수춘': 'yang', '여강': 'yang', '건업': 'yang', '오': 'yang', '회계': 'yang', '시상': 'yang' };
var SEASONS = """)
g.rep("var BGM = { el: null,", """/* v0.41(88) 평시 음악은 주마다: 그 주의 곡 → 두루 쓰는 곡 → 그 주의 곡 → 두루 쓰는 곡. 이름 = 'field@' + 주 */
var BGM_Z = { si: ['field4', 'field3'], yu: ['field1', 'field5'], yan: ['field2', 'field5'], ji: ['field3', 'field1'], you: ['field4', 'field2'], bing: ['field2', 'field4'], qing: ['field5', 'field1'], xu: ['field2', 'field3'],
  liang: ['field5', 'field4'], yi: ['field4', 'field1'], nan: ['field5', 'field2'], jing: ['field3', 'field2'], yang: ['field1', 'field5'] };
for (var _bz in BGM_Z) BGM_TRACKS['field@' + _bz] = ['z_' + _bz, BGM_Z[_bz][0], 'z_' + _bz, BGM_Z[_bz][1]];
var BGM = { el: null,""")
g.rep("BGM_FALL = { siege: 'battle', duel: 'battle', tense: 'field' };", "BGM_FALL = { siege: 'battle', duel: 'battle', tense: 'field' };\nfor (_bz in BGM_Z) BGM_FALL['field@' + _bz] = 'field';")
u.rep("  return tense ? 'tense' : 'field';\n}", """  return tense ? 'tense' : fieldBgm();
}
/* v0.41(88) 평시의 곡: 주군이 있는 곳(성에 있으면 그 성, 들에 있으면 서 있는 땅)의 주 */
function zhouAt(c, r) { var n = nearestCity(c, r); return (n && ZHOU_OF[n.n]) || ''; }
function lordZhou(f) { var L = G.factions[f] ? off(G.factions[f].lord) : null; if (!L || L.st === 'dead') return ''; var p = offAt(L); return zhouAt(p.c, p.r); }
function fieldBgm() { var z = lordZhou(G.player), k = 'field@' + z; return z && BGM_TRACKS[k] ? k : 'field'; }""")

v.rep("function voiceKind(o) {\n", """/* v0.41(88) 새 음성: 갈래 일곱(노장 elder · 젊은 무장 youth · 모사 wily · 젊은 책사 young · 폭군 tyrant · 부인 dame · 남만 wild)과 이름난 무장의 제 대사('@이름_상황').
   voice/voice41.json = { D: { 이름: mp3(base64) }, T: { 이름: [中文, 뜻] } }. 판이 열린 뒤 한 번 받는다 */
var VOICE_MORE = { st: 0, url: 'voice/voice41.json' };
var VOICE_BASE = { elder: 'gen', youth: 'gen', wily: 'sage', young: 'sage', tyrant: 'lord', dame: 'lady', wild: 'brave' };      // 새 묶음을 받기 전에 대신 쓰는 갈래
var VOICE_WILY = { '가후': 1, '이유': 1, '사마의': 1, '정욱': 1, '법정': 1, '종회': 1, '허유': 1, '곽도': 1, '봉기': 1, '화흠': 1, '제갈각': 1, '사마소': 1, '손준': 1, '황호': 1, '만총': 1, '장송': 1 };
var VOICE_TYRANT = { '동탁': 1, '원술': 1, '이각': 1, '곽사': 1, '장각': 1, '엄백호': 1, '조상': 1, '공손연': 1, '손호': 1, '하진': 1, '번조': 1, '장제': 1 };
var VOICE_WILD = { '맹획': 1, '올돌골': 1, '맹우': 1, '타사대왕': 1, '목록대왕': 1, '대래동주': 1, '망아장': 1, '동도나': 1, '아회남': 1, '금환삼결': 1, '사마가': 1, '옹개': 1, '고정': 1, '악환': 1 };
function voiceMore() {
  if (VOICE_MORE.st || typeof fetch === 'undefined' || !/^http/.test(location.protocol)) return;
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
""")
v.rep("delay = opt.delay || 0, kind = voiceKind(o), key = kind + '_' + sit;", "delay = opt.delay || 0;")
v.rep("var n = VOICE.alt[key] = VOICE.alt[key] ? 3 - VOICE.alt[key] : 1 + Math.floor(Math.random() * 2), name = key + '_' + n;", "var name = voiceName(o, sit);")
v.rep("function voiceOn() {", "function voiceOn() {\n  if (UI.voice !== false && UI.sound && G) voiceMore();                 // v0.41(88): 판이 열려 있고 음성을 켜 두었을 때만 받는다\n ")
v.rep("소리: src/voicedata.js 의 VOICE_DATA", "v0.41(88): 갈래 일곱과 이름난 무장의 대사가 voice/voice41.json 으로 더해진다(voiceMore)\n   소리: src/voicedata.js 의 VOICE_DATA")

w.rep("'tense2', 'field3', 'field4', 'field5'].map(function (n) { return new URL('bgm/' + n + '.mp3', self.registration.scope).href; });", "'tense2', 'field3', 'field4', 'field5',\n  'z_si', 'z_yu', 'z_yan', 'z_ji', 'z_you', 'z_bing', 'z_qing', 'z_xu', 'z_liang', 'z_yi', 'z_nan', 'z_jing', 'z_yang'].map(function (n) { return new URL('bgm/' + n + '.mp3', self.registration.scope).href; }).concat([new URL('voice/voice41.json', self.registration.scope).href]);      // v0.41(88): 주마다의 곡 13 · 새 음성 묶음")
w.rep("    if (/\\/bgm\\/[^/]+\\.mp3$/.test(url.pathname)) {", "    if (/\\/voice\\/[^/]+\\.json$/.test(url.pathname)) { e.respondWith(caches.open(BGM).then(function (c) { return c.match(req.url).then(function (hit) { return hit || fetch(req).then(function (r) { if (r && r.status === 200) c.put(req.url, r.clone()); return r; }); }); })); return; }      // v0.41(88)\n    if (/\\/bgm\\/[^/]+\\.mp3$/.test(url.pathname)) {")
for x in (d, v, g, u, w): x.save()
print('s9 ok')
