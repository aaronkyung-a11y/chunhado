# -*- coding: utf-8 -*-
"""v0.28 화면(src/ui_panels.js · style.css · index.html): 39 등용할 때 함성 대신 그 무장의 말 · 40 세력 멸망 화면 · 47 옛 부하의 복귀 알림 · 긴 알림의 폭."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

p = F('src/ui_panels.js')

# ---- 39. 등용: 함성(cheer)을 빼고 그 무장의 한마디로 ----
#   (11-28 16:39) "등용 시 대사가 나오면 좋겠다. 함성소리는 어색해."
#   응한 사람의 말(대화창)과 음성(join)은 전부터 있었다. 그 위에 군중의 함성이 함께 깔려 말이 묻혔다 → 함성을 뺀다(맑은 소리 good 하나만 남긴다).
p.rep("""      if (r && r.ok && r.joined) { sfx('good'); sfx('cheer'); talk(t, sayLine(t, 'joined', G.factions[G.player].name), josa(t.n, '이가') + ' 합류했습니다!', 3000); }""",
      """      if (r && r.ok && r.joined) { sfx('good'); talk(t, sayLine(t, 'joined', G.factions[G.player].name), josa(t.n, '이가') + ' 합류했습니다!', 3400); }""")
p.rep("""r = cmdRecruit(b, os[0].id, t.id); if (r.ok && r.joined) { sfx('good'); sfx('cheer'); } else if (r.ok) sfx('bad');""",
      """r = cmdRecruit(b, os[0].id, t.id); if (r.ok && r.joined) sfx('good'); else if (r.ok) sfx('bad');""")
p.rep("""  joined:   { W: ['이 한 몸, {x} 공께 맡기겠소.', '{x} 공을 따르겠소!'], C: ['미력하나마 힘을 보태겠습니다.', '{x} 공을 모시겠습니다.'], L: ['…'] },""",
      """  joined:   { W: ['이 한 몸, {x} 공께 맡기겠소.', '{x} 공을 따르겠소!', '이 칼, 오늘부터 {x} 공의 것이오.', '싸움터에서 이 은혜를 갚겠소!'], C: ['미력하나마 힘을 보태겠습니다.', '{x} 공을 모시겠습니다.', '부르심을 기다렸습니다. 힘을 다하겠습니다.', '{x} 공의 큰 뜻을 돕겠습니다.'], L: ['세상일은 알 수 없구려. 이 몸을 써 주시오.', '이제는 {x} 공의 깃발 아래 서겠소.'] },
  back:     { W: ['주공! 다시 뵙게 되었소. 면목이 없소.', '몸은 저쪽에 있었으나 마음은 늘 이곳에 있었소!'], C: ['다시 뵙습니다, 주공. 면목이 없습니다.', '몸은 저쪽에 있었으나 마음은 늘 이곳에 있었습니다.'], L: ['…'] },      // v0.28: 포로로 잡혀 넘어갔던 옛 부하가 돌아왔을 때""")
p.rep("""  '장비': { deploy: ['연인 장익덕이 나간다! 길을 비켜라!'], train: ['게으름 피우는 놈은 내가 가만두지 않겠소!'] },
  '관우': { deploy: ['관운장, 출진하오.'], reward: ['형님의 은혜, 잊지 않겠소.'] },
  '여포': { deploy: ['천하에 이 여포를 막을 자가 있느냐!'] },
  '조운': { deploy: ['상산의 조자룡, 나갑니다!'] },
  '조조': { deploy: ['내가 간다. 따르라!'], found: ['인재로다! {x}{을} 얻었구나.'] },
  '유비': { patrol: ['백성이 편안해야 나라가 선다.'], found: ['반가운 분을 만났소. {x} 공이오.'] },
  '손책': { deploy: ['강동의 호랑이가 나간다!'] },
  '제갈량': { advisor: ['삼가 명을 받들겠습니다. 몸이 다할 때까지.'] },
  '초선': { reward: ['과분한 은혜이옵니다.'] }
};""",
      """  '장비': { deploy: ['연인 장익덕이 나간다! 길을 비켜라!'], train: ['게으름 피우는 놈은 내가 가만두지 않겠소!'], joined: ['좋소! 이 장익덕의 장팔사모, {x} 공께 맡기겠소!'] },
  '관우': { deploy: ['관운장, 출진하오.'], reward: ['형님의 은혜, 잊지 않겠소.'], joined: ['한번 맺은 의리는 저버리지 않소. 이 관 아무개, 따르겠소.'] },
  '여포': { deploy: ['천하에 이 여포를 막을 자가 있느냐!'], joined: ['이 여포를 얻었으니, 천하는 이미 그대의 것이오.'] },
  '조운': { deploy: ['상산의 조자룡, 나갑니다!'], joined: ['상산의 조자룡, {x} 공을 위해 창을 들겠습니다.'] },
  '조조': { deploy: ['내가 간다. 따르라!'], found: ['인재로다! {x}{을} 얻었구나.'], joined: ['하하, 세상일은 알 수 없구려. 이 조맹덕의 재주를 써 보시오.'] },
  '유비': { patrol: ['백성이 편안해야 나라가 선다.'], found: ['반가운 분을 만났소. {x} 공이오.'], joined: ['백성을 위하는 길이라면, 이 비도 힘을 보태겠소.'] },
  '손책': { deploy: ['강동의 호랑이가 나간다!'], joined: ['강동의 호랑이를 길들이겠다? 좋소, 한번 따라가 보지!'] },
  '제갈량': { advisor: ['삼가 명을 받들겠습니다. 몸이 다할 때까지.'], joined: ['부족한 몸이나, 견마의 수고를 다하겠습니다.'] },
  '초선': { reward: ['과분한 은혜이옵니다.'], joined: ['소첩의 미력이나마 보태겠사옵니다.'] },
  // v0.28(39): 등용에 응할 때의 제 말
  '장료': { joined: ['장문원, 오늘부터 {x} 공의 칼이 되겠소.'] },
  '황충': { joined: ['늙었다고 얕보지 마시오. 이 활은 아직 녹슬지 않았소!'] },
  '마초': { joined: ['서량의 마맹기, {x} 공의 선봉이 되겠소!'] },
  '감녕': { joined: ['이 감흥패의 방울 소리, 싸움터에서 크게 울려 보이겠소!'] },
  '태사자': { joined: ['사내로 태어났으면 석 자 칼로 공을 세워야지요. 따르겠소!'] },
  '주유': { joined: ['이 주공근의 계책, {x} 공께 바치겠소.'] },
  '사마의': { joined: ['때를 기다린 보람이 있군요. 힘을 다하겠습니다.'] },
  '방통': { joined: ['봉추를 얻으셨으니, 천하의 절반은 얻으신 셈이오.'] },
  '서서': { joined: ['어머님께 부끄럽지 않게 섬기겠습니다.'] },
  '순욱': { joined: ['{x} 공의 대업에 이 몸의 재주를 보태겠습니다.'] },
  '가후': { joined: ['살아남는 법은 압니다. 이기는 법도 조금은 알지요.'] },
  '허저': { joined: ['이 허중강, 주공 곁을 한 걸음도 떠나지 않겠소!'] },
  '전위': { joined: ['쌍철극 하나면 족하오. 주공의 문 앞은 내가 지키겠소.'] },
  '하후돈': { joined: ['맡겨 주시오. 눈 하나쯤 없어도 싸우는 데는 지장 없소!'] },
  '강유': { joined: ['천수의 강백약, 배운 바를 다해 섬기겠습니다.'] },
  '육손': { joined: ['한낱 서생이나, 맡기신 일은 해내겠습니다.'] },
  '여몽': { joined: ['사흘만 지나 보십시오. 눈을 비비고 다시 보게 되실 겁니다.'] },
  '장합': { joined: ['장준예, 싸움의 변화를 읽는 법은 압니다. 써 주십시오.'] },
  '서황': { joined: ['밝은 주인을 만났으니 무엇을 더 바라겠소.'] },
  '위연': { joined: ['이 위문장을 쓸 줄 아는 주인을 기다렸소!'] },
  '손상향': { joined: ['활 솜씨라면 사내들에게 지지 않아요. 두고 보세요.'] }
};""")

# ---- 47. 옛 부하: 무장 카드의 한 줄 · 돌아왔을 때의 말 ----
p.rep("""    (servedF(o).length ? '<p class="note">섬겼던 세력 — ' + servedTxt(o) + '</p>' : '');""",
      """    (servedF(o).length ? '<p class="note">섬겼던 세력 — ' + servedTxt(o) + '</p>' : '') +
    (o.exF === G.player && o.f === o.exTo && o.f !== G.player && o.st !== 'dead' ? '<p class="note exb"><b>옛 부하</b> — 포로로 잡혀 넘어갔습니다. 다시 사로잡으면 포로가 되지 않고 곧바로 돌아옵니다</p>' : '');""")
p.rep("""사로잡은 적장도 등용할 수 있습니다. 해가 바뀌면 새 인물이 세상에 나옵니다.</p>' +""",
      """사로잡은 적장도 등용할 수 있습니다. 포로로 잡혀 적에게 넘어간 <b>옛 부하</b>는 다시 사로잡으면 포로가 되지 않고 곧바로 돌아옵니다(적도 마찬가지입니다). 해가 바뀌면 새 인물이 세상에 나옵니다.</p>' +""")

# ---- 40 · 47. 내 차례에 내 손으로 일으킨 큰 사건을 그 자리에서 보여 준다 ----
p.rep("""function afterAction() { requestDraw(); refreshHud(); if (SHEET && SHEET.home) refreshSheet(); if (G.over) showGameOver(); }""",
      """function afterAction() { requestDraw(); refreshHud(); if (SHEET && SHEET.home) refreshSheet(); if (G.over) showGameOver(); else evAfter(); }
/* v0.28: 내 차례에 내 손으로 일으킨 큰 사건(세력의 멸망 · 옛 부하의 복귀)을 그 자리에서 보여 준다. 적의 차례(재생)에서는 presentEv 가 한다.
   사건은 EVQ 에 쌓여 있다가 턴을 넘길 때 비워진다 — 본 것은 seen 으로 적어 두 번 보이지 않게 한다. */
function evAfter() {
  if (UI.play || !G || G.over || typeof EVQ === 'undefined') return;
  for (var i = 0; i < EVQ.length; i++) {
    var e = EVQ[i]; if (e.seen) continue;
    if (e.t === 'back') { e.seen = 1; if (e.f === G.player) backTalk(e, 2300); }
    else if (e.t === 'fallen') { e.seen = 1; if (e.f !== G.player) fallenSoon(e, 900); }
  }
}
function backTalk(e, wait) {                                   // 결과 알림(공격의 결과)이 먼저 읽히게 조금 뒤에
  var g0 = G;
  setTimeout(function () { if (G !== g0 || G.over || UI.play) return; var bo = off(e.o), hb = G.bases[e.b]; sfx('good'); talk(bo, sayLine(bo, 'back'), '옛 부하 ' + josa(bo.n, '이가') + ' 돌아왔습니다' + (hb ? ' — ' + hb.n : ''), 3800); refreshSheet(); }, wait || 0);
}
function fallenSoon(e, wait) { var g0 = G; setTimeout(function () { if (G === g0 && !G.over && !UI.play) showFallen(e, null, 0); }, wait || 0); }
/* ---------- v0.28 세력 멸망 화면 ----------
   (11-28 16:39) "내가 하나의 나라를 멸망시키면 멸망되었다는 화면이 뜨면 좋겠다"
   e = { f: 사라진 세력, by: 무너뜨린 세력(-1 = 뒤를 이을 사람이 없음), b: 마지막 거점(-1 = 마지막 부대가 무너짐), free · cap: 흩어진 · 주인 잃은 포로가 된 무장 수 }
   내가 무너뜨렸으면 누를 때까지 떠 있고(autoMs = 0), 남들끼리의 일이면 잠깐 떴다가 넘어간다. 닫히면 then. */
var FALLEN = null;
function showFallen(e, then, autoMs) {
  var el = $('fallen'), F = G.factions[e.f];
  if (!el || !F) { if (then) then(); return; }
  if (FALLEN) hideFallen(true);
  var L = off(F.lord), by = e.by >= 0 ? G.factions[e.by] : null, B = e.b >= 0 ? G.bases[e.b] : null, mine = e.by === G.player;
  var url = L ? ((typeof sceneUrl === 'function' && sceneUrl(L.por)) || POR_URL[L.por] || '') : '';
  var how = by ? (B ? josa(by.name + '군', '이가') + ' ' + josa(B.n, '을를') + (B.kind === 'gate' ? ' 점령해 ' : ' 함락해 ') : josa(by.name + '군', '이가') + ' 마지막 부대를 무너뜨려 ') : '뒤를 이을 사람이 없어 ';
  var left = G.factions.filter(function (x) { return x.alive; }).length, ns = [];
  var capBy = e.capBy || 0, capEls = (e.cap || 0) - capBy;
  if (capBy) ns.push(mine ? '무장 ' + capBy + '명을 사로잡았습니다(주인을 잃어 등용에 더 잘 응합니다)' : by.name + '군이 무장 ' + capBy + '명을 사로잡았습니다');
  if (e.free) ns.push('무장 ' + e.free + '명이 재야로 흩어졌습니다');
  if (capEls > 0) ns.push('다른 곳에 사로잡혀 있던 ' + capEls + '명은 주인을 잃었습니다');
  el.innerHTML = '<div class="fl-in"><div class="fl-date">' + dateStr() + '</div>' +
    '<div class="fl-pic"><i' + (url ? ' style="background-image:url(' + url + ')"' : '') + '></i><span class="fl-seal">滅</span></div>' +
    '<h2><b style="color:' + F.color + '">' + F.name + '</b>군 멸망</h2>' +
    '<p>' + how + F.name + '의 세력은 역사 속으로 사라졌습니다.</p>' +
    (ns.length ? '<p class="fl-n">' + ns.join(' · ') + '</p>' : '') +
    '<p class="fl-n">천하에 남은 세력 ' + left + '</p>' +
    '<button class="btn' + (mine ? ' pri' : '') + '" type="button">확인</button></div>';
  el.hidden = false; el.offsetWidth; el.classList.add('on');      // offsetWidth: 숨겨져 있던 것을 그린 뒤에 켜야 스며든다
  FALLEN = { then: then || null, t: autoMs ? setTimeout(function () { hideFallen(); }, autoMs) : 0, f: e.f };
  sfx('gong'); if (mine) sfx('cheerlate');
}
function hideFallen(quiet) {
  var el = $('fallen'), X = FALLEN; if (!X) return;
  FALLEN = null; clearTimeout(X.t);
  el.classList.remove('on'); setTimeout(function () { if (!FALLEN) el.hidden = true; }, 380);
  if (!quiet && typeof sfx === 'function') sfx('ui');
  if (X.then) X.then();
}""")
p.rep("""  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask') return 2;""",
      """  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask' || e.t === 'back') return 2;""")
p.rep("""  } else if (e.t === 'fallen') {
    setCaption(-1, '<b>' + facName(e.f) + '군 멸망</b>', 'big', e.f); sfx('gong');
    pwait(2200, cb);
  } else cb();""",
      """  } else if (e.t === 'fallen') {
    setCaption(-1, '<b>' + facName(e.f) + '군 멸망</b>', 'big', e.f);
    if (e.f === G.player || G.over) { sfx('gong'); pwait(2200, cb); }      // 내가 무너졌거나 판이 끝났으면 끝 화면이 이어진다
    else showFallen(e, pg(cb), e.by === G.player ? 0 : 3400);              // v0.28: 멸망 화면 — 내 군단이 무너뜨렸으면 누를 때까지, 남의 일이면 잠깐
  } else if (e.t === 'back') {                                             // v0.28: 옛 부하가 돌아왔다(또는 내게 넘어왔던 무장이 옛 주군에게 돌아갔다)
    focus(e.c, e.r, pg(function () {
      var bo = off(e.o), mineB = e.f === G.player;
      setCaption(e.f, mineB ? '<b>옛 부하 ' + josa(bo.n, '이가') + ' 돌아왔습니다</b>' : '<b>' + josa(bo.n, '이가') + ' 옛 주군 ' + facName(e.f) + '군으로 돌아갔습니다</b>', mineB ? '' : 'hit');
      flashHex(e.c, e.r, mineB ? '#3f6b4a' : '#b5332a'); sfx(mineB ? 'good' : 'drum');
      if (mineB) talk(bo, sayLine(bo, 'back'), '', 2400);
      requestDraw(); pwait(2200, cb);
    }));
  } else cb();""")
p.rep("""  $('ret').addEventListener('click', function () { if (!G || G.over || UI.busy || UI.play || MODAL) return; audioInit(); sfx('ui'); goRet(); });""",
      """  $('ret').addEventListener('click', function () { if (!G || G.over || UI.busy || UI.play || MODAL) return; audioInit(); sfx('ui'); goRet(); });
  $('fallen').addEventListener('click', function () { hideFallen(); });      // v0.28: 멸망 화면은 어디를 눌러도 닫힌다""")
p.save()

h = F('src/index.html')
h.rep("""  <div id="veil">열흘이 흐르는 중…</div>""", """  <div id="veil">열흘이 흐르는 중…</div>
  <div id="fallen" hidden></div>""")
h.save()

s = F('src/style.css')
# 긴 알림: left 50% 에서 시작하는 상자는 폭이 '남은 절반'으로 잡혀(393 화면에서 197px) 긴 글이 네 줄로 접혔다 → 글의 폭만큼(화면의 92% 까지)
s.rep("""#toast { position: absolute; left: 50%; top: 194px; transform: translateX(-50%); max-width: 92%;""",
      """#toast { position: absolute; left: 50%; top: 194px; transform: translateX(-50%); width: max-content; max-width: 92%;""")
s.s = s.s.rstrip('\n') + """

/* ---------- v0.28 세력 멸망 화면 ---------- */
#fallen { position: absolute; inset: 0; z-index: 35; display: flex; align-items: center; justify-content: center; background-color: #f4efe3f5; background-image: var(--hanji); background-size: 240px 240px; opacity: 0; transition: opacity .42s; }
#fallen[hidden] { display: none; }
#fallen.on { opacity: 1; }
.fl-in { width: min(86%, 340px); text-align: center; }
.fl-date { font: 700 13px var(--font-body); color: #6b655a; letter-spacing: .08em; }
.fl-pic { position: relative; width: min(54vw, 200px, 30vh); aspect-ratio: 3 / 4; margin: 10px auto 12px; }
.fl-pic i { position: absolute; inset: 0; background: center / cover no-repeat; filter: grayscale(1) contrast(.9) brightness(1.1); opacity: .5; -webkit-mask-image: radial-gradient(ellipse at 50% 44%, #000 44%, transparent 73%); mask-image: radial-gradient(ellipse at 50% 44%, #000 44%, transparent 73%); }
.fl-seal { position: absolute; right: -4%; bottom: 7%; width: 72px; height: 72px; display: flex; align-items: center; justify-content: center; font: 900 46px/1 var(--font-display); color: #f4efe3; background: var(--seal); border-radius: 6px; transform: rotate(-7deg) scale(1.7); opacity: 0; transition: transform .26s cubic-bezier(.2, .9, .3, 1.25) .42s, opacity .16s .42s; box-shadow: 0 2px 9px #b5332a55; }
#fallen.on .fl-seal { transform: rotate(-7deg) scale(1); opacity: .93; }
#fallen h2 { font: 900 28px var(--font-display); letter-spacing: .06em; margin: 0 0 8px; }
#fallen p { font: 500 14.5px/1.55 var(--font-body); margin: 4px 0; }
#fallen .fl-n { color: #6b655a; font-size: 13px; }
#fallen .btn { margin-top: 14px; min-width: 124px; }
.note.exb b { color: var(--seal); }
@media (prefers-reduced-motion: reduce) { #fallen, .fl-seal { transition: none; } }
"""
s.save()
print('s2_ui ok')
