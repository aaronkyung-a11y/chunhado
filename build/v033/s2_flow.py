# -*- coding: utf-8 -*-
"""v0.33(11 · 44 · 46) 영상이 나오는 자리.
   (11) 새 판: 그 시대의 영상(era_<해> — 30초 · 소리)을 튼다. 틀 수 없으면 예전의 오프닝(8초 · 무음).
   (44) 끝(천하통일): 집안(facHouse)마다 글이 다르고, 여섯 집안(조조 · 유비 · 손씨 · 원소 · 동탁 · 여포)은 영상도 다르다(end_<집안>). 그 밖은 지금의 승리 영상.
        끝 화면의 창에 그 군주의 장면 그림을 넣는다.
   (46) 첫 오프닝(intro): [새 게임]을 처음 누를 때 한 번 — 돌기 시작하면 '봤다'고 적는다. 도움말의 '영상'에서 다시 볼 수 있다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js')
d.rep("""var FACTION_DESC = {""",
"""/* v0.33(44) 끝(천하통일)의 글 — 집안(처음 일으킨 사람: facHouse)마다. vid = 그 집안의 끝 영상(없으면 공통 영상 win).
   글은 군주가 바뀌어 있어도(조조 → 조비 · 유비 → 유선 · 손견 → 손책 → 손권) 어색하지 않게 집안의 일로 쓴다. */
var ENDINGS = {
  '조조': { vid: 'end_cao', t: '치세의 능신이요 난세의 간웅이라 불린 사람의 집안이 끝내 천하를 거두었습니다. 높은 대에 올라 잔을 드니, 강과 산이 모두 한 깃발 아래에 있습니다. 재주만 있으면 출신을 묻지 않던 그 뜻대로, 새 나라의 조정은 인재로 가득합니다.' },
  '유비': { vid: 'end_liu', t: '도원에서 맺은 뜻이 마침내 이루어졌습니다. 돗자리를 짜던 이의 집안이 한(漢)의 깃발을 다시 세웠고, 백성은 창을 내려놓고 쟁기를 잡습니다. 어짊으로 얻은 천하입니다.' },
  '손견': { vid: 'end_sun', t: '강동의 범이라 불린 손씨가 장강을 건너 천하를 품었습니다. 대를 이어 닦은 터 위에 선 나라 — 강을 메웠던 싸움배는 이제 물길을 지키고, 남쪽의 쌀이 온 나라를 먹입니다.' },
  '원소': { vid: 'end_yuan', t: '사세삼공의 이름난 집안 원씨가 하북의 대군으로 천하를 눌렀습니다. 가문의 이름이 곧 나라의 이름이 되었습니다. 뒤를 누가 이을지 — 남은 걱정은 그것 하나입니다.' },
  '동탁': { vid: 'end_dong', t: '서량의 철기가 천하를 짓밟았습니다. 누구도 고개를 들지 못하는 세상, 옥좌의 웃음소리만 궁궐에 울립니다. 사람들은 이날을 두려움으로 기억할 것입니다.' },
  '여포': { vid: 'end_lu', t: '천하에 맞설 자 없던 창이 끝내 천하를 얻었습니다. 방천화극 아래 모두가 무릎을 꿇었으나, 넓은 궁에 앉은 사람은 벌써 싸움터의 바람을 그리워합니다.' },
  '원술': { t: '스스로 황제를 일컬어 비웃음을 사던 사람의 집안이 정말로 천하의 주인이 되었습니다. 옥새는 제자리를 찾았다고, 그들은 말합니다. 이제 꿀물이 마를 날은 없을 것입니다.' },
  '공손찬': { t: '흰 말을 탄 장수가 북쪽 끝에서 내려와 천하를 가로질렀습니다. 백마 떼가 지나간 자리마다 그의 깃발이 섰고, 역경의 높은 누각은 이제 온 나라를 내려다봅니다.' },
  '유표': { t: '글 읽는 이들의 땅 형주에서 천하의 주인이 나왔습니다. 싸움을 피해 모여든 선비들이 나라의 기둥이 되었습니다. 지키기만 한다던 집안이 마침내 다 가졌습니다.' },
  '마등': { t: '서량의 기병이 관중을 넘어 동쪽 바다에 닿았습니다. 복파장군의 후예라던 집안이 갈라진 땅을 다시 하나로 묶었습니다. 초원의 바람이 낙양의 깃발을 흔듭니다.' },
  '유언': { t: '천자의 기운이 서려 있다던 익주에서 정말로 천하의 주인이 나왔습니다. 험한 잔도 너머에 틀어박혀 있던 집안이 산을 내려와 모든 땅을 거두었습니다.' },
  '장로': { t: '쌀 다섯 말의 도(道)가 천하에 퍼졌습니다. 길목마다 의사(義舍)가 서고, 나그네는 값을 치르지 않고 밥을 먹습니다. 칼보다 믿음으로 다스리는 나라입니다.' },
  '장각': { t: '「푸른 하늘은 이미 죽었으니 누런 하늘이 서리라」 — 그 말대로 되었습니다. 누런 두건이 온 천하를 덮고, 태평도의 세상이 열렸습니다.' },
  '공손도': { t: '요동의 끝에서 일어난 집안이 바다와 들을 건너 천하를 거두었습니다. 변방의 왕이라 불리던 이름이 이제 온 나라의 이름입니다.' }
};
var ENDING_COMMON = '{n}의 깃발 아래 긴 난세가 끝났습니다. 싸움터였던 들에 다시 씨를 뿌리고, 끊겼던 길에 장사꾼이 오갑니다.';
var FACTION_DESC = {""")
d.save()

u = F('src/ui_panels.js')
# (44) 끝
u.rep("""  var win = G.over === 'win';
  playBgm(win ? 'victory' : 'defeat', true);
  cinePlay(win ? 'win' : 'lose', { cap: win ? '天下統一' : '敗亡', hold: true }, function () { showOverDialog(win); });      // 영상이 끝나면 그 마지막 장면 위에 창이 뜬다
}""",
"""  var win = G.over === 'win', ek = win ? endVid() : '';
  playBgm(win ? 'victory' : 'defeat', true);
  cinePlay(ek || (win ? 'win' : 'lose'), { cap: win ? '天下統一' : '敗亡', hold: true, sound: !!ek, alt: ek ? 'win' : '' }, function () {      // 영상이 끝나면 그 마지막 장면 위에 창이 뜬다
    if (CINE.was && UI.music) { stopBgm(); playBgm('victory', true); }           // v0.33: 영상의 소리에 묻혀 있던 승리의 곡을 처음부터 다시
    showOverDialog(win);
  });
}
function endOf() { return (G && ENDINGS[facHouse(G.player)]) || null; }          // v0.33(44): 이 집안의 끝(글 · 영상) — 없으면 공통
function endVid() { var E = endOf(); return E && E.vid ? E.vid : ''; }""")
u.rep("""      return '<div class="dlg-h"><h2>' + (win ? '천하통일' : '패망') + '</h2></div><div class="dlg-b"><p>' + (win ? dateStr() + ', ' + josa(G.factions[G.player].name, '이가') + ' 천하를 하나로 만들었습니다.' : dateStr() + ', ' + G.factions[G.player].name + ' 세력은 역사 속으로 사라졌습니다.') + '</p></div>' +""",
"""      var Fp = G.factions[G.player], Lp = off(Fp.lord), E = win ? endOf() : null;      // v0.33(44): 이긴 판은 군주의 장면 그림과 그 집안의 글
      return '<div class="dlg-h"><h2>' + (win ? '천하통일' : '패망') + '</h2></div><div class="dlg-b">' +
        (win ? '<div class="card endc">' + (Lp ? sceneTag(Lp) : '') + '<div><p>' + dateStr() + ', ' + josa(Fp.name, '이가') + ' 천하를 하나로 만들었습니다.</p><p class="endt">' + (E ? E.t : ENDING_COMMON.replace('{n}', Fp.name)) + '</p></div></div>'
             : '<p>' + dateStr() + ', ' + Fp.name + ' 세력은 역사 속으로 사라졌습니다.</p>') + '</div>' +""")
# (11) 새 판의 영상
u.rep("""startGame(true); sfx('gong'); cinePlay('opening', { cap: S.han, sub: S.year + '년 — ' + S.sub }, function () { enterWipe(S.han, S.year + '년 ' + S.name); showIntro(); }); }      // v0.19: 오프닝 영상(끄면 곧바로 다음 창)""",
      """startGame(true); sfx('gong'); cinePlay('era_' + S.year, { cap: S.han, sub: S.year + '년 — ' + S.sub, sound: true, alt: 'opening' }, function () { enterWipe(S.han, S.year + '년 ' + S.name); showIntro(); }); }      // v0.19: 오프닝 영상(끄면 곧바로 다음 창) · v0.33(11): 그 시대의 영상(못 틀면 예전 오프닝)""")
# (46) 첫 오프닝
u.rep("""  $('tNew').addEventListener('click', function () { audioInit(); playBgm('title'); sfx('ui'); showFactionSelect(); });""",
      """  $('tNew').addEventListener('click', function () { audioInit(); playBgm('title'); sfx('ui'); if (introDue()) introPlay(showFactionSelect); else showFactionSelect(); });      // v0.33(46): 처음이면 첫 오프닝부터""")
u.rep("""function showHelp() { showDialog({ render: function () { return dlgHead('도움말') + '<div class="dlg-b">' + helpSections() + '</div>'; }, on: {} }, true); }""",
      """function showHelp() { showDialog({ render: function () { return dlgHead('도움말') + '<div class="dlg-b">' + helpSections() + '</div>'; }, on: { intro: function () { closeDialog(); introPlay(null); } } }, true); }
/* v0.33(46) 첫 오프닝: [새 게임]을 처음 누를 때 한 번 튼다(돌기 시작해야 '봤다'고 적는다 — 인터넷이 없어 못 틀었으면 다음에 다시). 도움말의 '영상'에서 다시 본다 */
var INTRO_KEY = 'chunhado_intro', INTRO_SEEN = false;      // INTRO_SEEN: 저장이 안 되는 곳(lsSet 이 실패한다)에서도 한 번 연 동안에는 한 번만
function introDue() { return videoOk() && !INTRO_SEEN && !lsGet(INTRO_KEY); }
function introPlay(done) { cinePlay('intro', { cap: '三國志', sub: '한의 해가 지고, 영웅들이 일어선다', sound: true, played: function () { INTRO_SEEN = true; lsSet(INTRO_KEY, '1'); } }, function () { if (done) done(); }); }""")
# 도움말 · 메뉴의 글
u.rep("""  '<h3>영상</h3><p>제목 화면의 그림이 움직이고, 새 판을 시작할 때와 판이 끝날 때(천하통일 · 패망) 짧은 영상이 나옵니다. <b>화면을 누르면 건너뜁니다.</b> 메뉴의 <b>영상</b>에서 끌 수 있고, 기기에서 「동작 줄이기」를 켜 두었으면 나오지 않습니다. 소리는 없습니다(음악이 그대로 흐릅니다).</p>' +""",
      """  '<h3>영상</h3><p>제목 화면의 그림이 움직입니다. <b>[새 게임]을 처음 누르면 첫 오프닝</b>이, 새 판을 시작하면 <b>그 시대의 영상</b>(아홉 시대마다 다릅니다 — 30초)이, 천하를 통일하면 <b>그 집안의 끝 영상</b>(조조 · 유비 · 손씨 · 원소 · 동탁 · 여포의 집안은 저마다, 그 밖은 함께 쓰는 영상)이 나옵니다. <b>화면을 누르면 건너뜁니다.</b></p>' +
  '<p>이 영상들에는 <b>소리</b>가 있습니다 — 메뉴의 <b>효과음</b>이 켜져 있으면 소리가 나고 그동안 음악은 잦아듭니다. 영상은 처음 틀 때 인터넷에서 받습니다(받지 못하면 예전의 짧은 영상이 대신 나옵니다). 메뉴의 <b>영상</b>에서 끌 수 있고, 기기에서 「동작 줄이기」를 켜 두었으면 나오지 않습니다.</p>' +
  '<p><button class="btn" type="button" data-a="intro">첫 오프닝 다시 보기</button></p>' +""")
u.rep("""toast(UI.video ? '영상 켬 — 제목 화면 · 새 판의 오프닝 · 끝' : '영상 끔', 2200)""", """toast(UI.video ? '영상 켬 — 제목 화면 · 첫 오프닝 · 시대의 영상 · 끝' : '영상 끔', 2200)""")
u.save()
c = F('src/cine.js')
c.rep("""var CINE = { on: false, held: false, name: '', t: 0, fin: null, n: 0, snd: false };""",
      """var CINE = { on: false, held: false, name: '', t: 0, fin: null, n: 0, snd: false, was: false };      // snd = 지금 소리 있는 영상이 돈다 · was = 마지막 영상이 소리를 냈다""")
c.rep("""  if (!box || !videoOk()) { if (done) done(true); return; }
  cineHide(); CINE.n = my;""", """  CINE.was = false;
  if (!box || !videoOk()) { if (done) done(true); return; }
  cineHide(); CINE.n = my;""")
c.rep("""      if (snd && !v.muted && !CINE.snd) { CINE.snd = true; bgmDuck(0, 500); }      // 소리가 난다 — 음악을 줄인다""",
      """      if (snd && !v.muted && !CINE.snd) { CINE.snd = true; CINE.was = true; bgmDuck(0, 500); }      // 소리가 난다 — 음악을 줄인다""")
c.save()
s = F('src/style.css')
s.rep("""#cine.capout .cn-tx { opacity: 0; transition: opacity 1.2s ease; }      /* v0.33: 긴 영상 — 큰 글은 조금 보이고 걷힌다 */""",
      """#cine.capout .cn-tx { opacity: 0; transition: opacity 1.2s ease; }      /* v0.33: 긴 영상 — 큰 글은 조금 보이고 걷힌다 */
.endc .endt { margin-top: 8px; color: var(--ink-2); }                  /* v0.33(44): 끝 화면 — 그 집안의 글 */""")
s.save()
print('s2_flow ok')
