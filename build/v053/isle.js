/* 이주(夷洲) (v0.53) — 바다 끝의 섬에 숨은 장면. DOM 없음.
   어느 세력의 땅도 아니고 지도에 아무 표시도 없다. 내 부대가 배로 건너가 섬의 뭍을 밟으면 장면이 열린다(한 판에 한 번 — 그냥 돌아섰으면 다시 밟을 때 또).
   G.isle = { done: 끝난 턴, k: 'join' | 'stay', f: 그때의 세력, later: 돌아선 턴, hint: 1 } */
var ISLE_K = { on: typeof document !== 'undefined' ? 1 : 0, gold: 6000, again: 6, hint: 7 };
var ISLE = new Uint8Array(NHEX);                                 // 섬의 뭍인 칸
(function () { var k = MAPDATA.isle, q = [k], i; if (k === undefined || TCH[k] === 115) return; ISLE[k] = 1; while (q.length) { var p = q.pop(); for (i = 0; i < 6; i++) { var n = NBR[p * 6 + i]; if (n >= 0 && !ISLE[n] && TCH[n] !== 115) { ISLE[n] = 1; q.push(n); } } } })();
function isleOf() { return G.isle || (G.isle = {}); }
function isleOn(u) { return ISLE[u.r * W + u.c] > 0; }
/* 섬의 사람. 처음 만날 때 생긴다(만나기 전에는 명부에도 없다) */
function isleMan() {
  var i, o; for (i = G.officers.length - 1; i >= 0; i--) if (G.officers[i].isle) return G.officers[i];
  var n = offByName('아론') ? '섬의 아론' : '아론', by = G.year - 43, b = hBase('동야') || G.bases[0];
  o = { id: G.officers.length, n: n, ldr: 68, war: 41, int: 95, pol: 96, cha: 90, apt: 'CCBCA', sk: '경륜', por: 'aron', f: -1, st: 'hidden', loc: b.id, unit: null, loy: 100, merit: 0, acted: false, y: 9999, j: null, capF: -1, dest: -1, eta: 0, pf: -1, by: by, dy: by + 84, dm: 3, isle: 1 };
  G.officers.push(o); return o;
}
function isleStart(u) { var H = histOf(); if (H.ask) return false; H.ask = { id: 'is_land', x: { f: u.f, u: u.id, o: u.off[0] }, turn: G.turn }; return true; }
/* 부대가 칸에 설 때마다(core.js placeUnit) */
function isleStep(u) { if (!isleOn(u) || G.over) return; var I = isleOf(); if (I.done || (I.later && G.turn - I.later < ISLE_K.again)) return; isleStart(u); }
/* 턴이 넘어갈 때: 다른 일이 먼저 있어 묻지 못했으면 다시 · 귀띔 · 해마다 정월에 섬에서 오는 것 */
function isleTurn(newMonth) {
  if (!ISLE_K.on || G.aiOnly || G.over) return; var I = G.isle || {}, me = G.player, i, b;
  if (!I.done) {
    for (i = 0; i < G.units.length; i++) if (G.units[i].f === me && isleOn(G.units[i])) { isleStep(G.units[i]); break; }
    b = hBase('동야'); if (newMonth && !I.hint && b && b.owner === me && (G.year * 12 + G.month) % ISLE_K.hint === 0) { isleOf().hint = 1; logMsg('동야의 늙은 뱃사람이 말한다 — 맑은 날 앞바다에 나가면 남동쪽 바다 끝에 산이 보인다고', b.c, b.r, me, 2); }
    return;
  }
  if (I.k === 'stay' && I.f === me && newMonth && G.month === 1 && dipFac(me)) { b = hBase('동야'); if (!b || b.owner !== me) b = hHome(me); b.gold += ISLE_K.gold; logMsg('이주에서 배가 왔다 — 사슴 가죽과 진주, 그리고 새로 그린 지도 한 장 (' + b.n + '에 금 +' + nf(ISLE_K.gold) + ')', b.c, b.r, me, 1); }
}
function isleEnd(k, x) { var I = isleOf(); I.done = G.turn; I.k = k; I.f = x.f; if (typeof chrEv === 'function') chrEv('isle', x.f); }
var ISLEV = [
  { id: 'is_land', pic: 'is_land', n: '바다 끝의 섬', h: '夷洲', rep: 1, isle: 1, who: function () { return null; },
    text: function () { return '안개가 걷히자 산이 섬을 가득 메우고 있었다. 지도에 이름이 없는 땅이다. 물가의 사람들이 긴 피리를 불며 낯선 배를 바라본다. 옛 책에 이주라 적힌 곳이 여기인 듯하다.'; },
    say: function (x) { var o = off(x.o); return [o ? o.n : '', '사람이 삽니다. 창을 내리게 할까요?']; },
    opts: function (x) {
      function up(t) { return function () { isleMan(); histOf().then = { id: 'is_man', x: { f: x.f, u: x.u, o: x.o } }; return { t: t, e: [] }; }; }
      return [
        { k: 'gift', t: '창을 내리고 먹을 것을 나눈다', s: '섬사람들에게 묻는다', ai: 60, go: up('노인이 구운 생선을 내밀었다. 산마루를 가리키며 붓을 쥔 시늉을 한다. 거기에 무언가를 그리는 이가 사는 모양이다.') },
        { k: 'climb', t: '산길을 찾아 올라간다', s: '산마루에 지붕이 하나 보인다', ai: 30, go: up('피리 소리가 뒤에서 멀어졌다. 길은 있었다. 누군가 자주 오르내린 듯 돌마다 먹이 튀어 있었다.') },
        { k: 'bye', t: '물만 싣고 돌아선다', s: '섬은 그대로 있다', ai: 10, go: function () { isleOf().later = G.turn; return { t: '배가 멀어지자 피리 소리도 그쳤다. 돌아보니 섬은 다시 안개 속에 있었다.', e: [] }; } }]; } },
  { id: 'is_man', pic: 'is_man', n: '천하를 그리는 사람', h: '天下圖', rep: 1, isle: 1, chain: 1, who: function () { return null; }, por: function () { return [isleMan()]; },
    text: function (x) { return x.q ? '“그건 제가 그리는 것이 아닙니다.” 그는 붓 끝으로 창밖을 가리켰다. “길과 산은 그려 두었지만, 어디로 갈지는 늘 그쪽이 정했지요.”' : '벽에도 바닥에도 종이가 깔려 있다. 강과 산, 길과 성. 모두 이 천하다. 우리가 지나온 싸움터도 거기 있다. 한 사내가 붓을 놓고 돌아본다.'; },
    say: function (x) { return [isleMan().n, x.q ? '그러니 다 그렸다는 말은 아직 못 하겠습니다.' : '일찍 오셨군요. 가운데가 텅 비어 마음에 걸렸는데, 이제 막 다 채운 참입니다.']; },
    opts: function (x) {
      var o = isleMan(), L = [
        { k: 'join', t: '그린 땅을 함께 보러 가자고 한다', s: josa(o.n, '이가') + ' 신하가 된다', ai: 60, go: function () { o.y = 0; hJoin(o, x.f, 100); o.loy = 100; o.acted = false; isleEnd('join', x); return { t: '그는 한참 바다를 보더니 붓 두 자루를 챙겼다. “그림으로만 본 길이라, 실제로는 얼마나 먼지 궁금하던 참입니다.”', e: [josa(o.n, '이가') + ' ' + hHome(x.f).n + '에 왔다 — 충성 100'] }; } },
        { k: 'stay', t: '섬에 남아 마저 그리게 한다', s: '해마다 정월에 섬에서 배가 온다', ai: 30, go: function () { isleEnd('stay', x); return { t: '그는 고개를 숙이고 다시 붓을 들었다. 내려오는 길에 섬사람들이 사슴 가죽을 배에 실어 주었다.', e: ['해마다 정월에 금 +' + nf(ISLE_K.gold)] }; } }];
      if (!x.q) L.push({ k: 'ask', t: '이 천하는 어떻게 끝나느냐고 묻는다', s: '그가 웃는다', ai: 0, go: function () { histOf().then = { id: 'is_man', x: { f: x.f, u: x.u, o: x.o, q: 1 } }; return { t: '그가 소리 내어 웃었다. 바람에 종이들이 한꺼번에 뒤집혔다.', e: [] }; } });
      L.push({ k: 'bye', t: '방해하지 않고 물러난다', s: '섬은 그대로 있다', ai: 10, go: function () { isleOf().later = G.turn; return { t: '문을 닫고 나오는데 등 뒤에서 먹 가는 소리가 들렸다.', e: [] }; } });
      return L; } }
];
