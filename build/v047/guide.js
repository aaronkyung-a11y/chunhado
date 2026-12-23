/* 첫걸음 (v0.47, 99) — 처음 하는 사람을 위한 안내. 군사가 하나씩 시키고, 누를 곳을 붉은 고리로 짚어 준다. 한 걸음을 떼면 금을 조금 준다.
   · 판에 적힌다(G.guide = { i: 몇째, t: 그 걸음을 시작한 턴, c: 그동안 한 일의 수, b0: 시작할 때의 도시 수, goal: 갈 성, off }). 옛 저장에는 없고, 메뉴에서 언제든 켜고 끈다.
   · 걸음(GUIDE)마다  n 제목 · s 까닭 · done(g) 해냈는가 · can(g) 지금 할 수 있는가(아니면 건너뛴다) · go(g) [보여 주십시오] · aims(g) 짚을 곳들 — 앞의 것부터 보아 지금 화면에 있는 첫 번째를 짚는다.
       짚을 곳 = [ 'css 선택자' 또는 { c, r } 지도의 칸, 고리에 붙이는 말 ]
   · 내가 한 일은 규칙의 명령(cmd…)이 성공했을 때 센다(guideDid). 규칙은 바꾸지 않는다 — 주는 것은 걸음마다의 금(GUIDE_K.gold)뿐. */
var GUIDE_K = { gold: 200, tick: 280 }, GCOACH = { t: 0, key: '', scr: '', fly: '', wait: 0 };
function guideOf() { return G && G.guide && !G.guide.off && G.guide.i < GUIDE.length ? G.guide : null; }
function guideHome() {                                           // 가르치는 성: 군주가 있는 도시, 없으면 쉬는 사람이 가장 많은 직할 도시
  var f = G.player, L = off(G.factions[f].lord), bs = directBases(f).filter(function (b) { return b.kind === 'city'; }); if (!bs.length) return null;
  var h = L && L.unit === null && L.loc >= 0 ? G.bases[L.loc] : null; if (h && bs.indexOf(h) >= 0 && idleOfficers(h).length) return h;
  return bs.slice().sort(function (a, b) { return idleOfficers(b).length - idleOfficers(a).length; })[0];
}
function guideGoal(g) {                                          // 갈 성: 길 셋 안의 빈 도시 가운데 가까운 곳, 없으면 병사가 가장 적은 남의 성
  var b = g.goal >= 0 ? G.bases[g.goal] : null; if (b && b.owner !== G.player) return b;
  var h = guideHome(); if (!h) return null; var D = {}, q = [h.id], best = null, foe = null; D[h.id] = 0;
  while (q.length) { var i = q.shift(); if (D[i] >= 3) continue; ADJ[i].forEach(function (e) { if (e.sea || D[e.to] !== undefined) return; D[e.to] = D[i] + 1; q.push(e.to); }); }
  Object.keys(D).forEach(function (k) { var x = G.bases[+k], d = hdist(h.c, h.r, x.c, x.r); if (x.owner === G.player || x.kind !== 'city') return; if (x.owner < 0) { if (!best || d < best[1]) best = [x, d]; } else if (!pactOn(G.player, x.owner) && (!foe || x.troops < foe[0].troops)) foe = [x, d]; });
  b = best ? best[0] : (foe ? foe[0] : null); g.goal = b ? b.id : -1; return b;
}
function guideUnits() { return directUnits(G.player).filter(function (u) { return u.type !== 'trans'; }); }
function guideTab(tab) { return ['#sheet .tabs [data-a="tab"][data-v="' + tab + '"]:not(.on)', { home: '내정', mil: '출진', men: '인재', fac: '건설' }[tab] + ' 탭']; }
function guidePick() { return [['#modal .dlg-f [data-a="ok"]:not([disabled])', '이대로 보냅니다'], ['#modal [data-a="pick"]:not(.sel):not(.on):not(.off):not([disabled])', '보낼 사람'], ['#modal [data-a="ok"]:not([disabled])', '이대로 정합니다']]; }
function guideCity() { var h = guideHome(); return h ? [{ c: h.c, r: h.r }, h.n + ' — 우리 성'] : null; }
function guideMine() { var b = UI.sel && UI.sel.kind === 'base' ? G.bases[UI.sel.id] : null; return !!b && b.owner === G.player && b.kind === 'city'; }
var GUIDE = [
  { id: 'look', n: '우리 성을 누르십시오', s: '빛깔이 둘러진 성이 주공의 것입니다. 누르면 아래에 금 · 병량 · 병력과 내릴 수 있는 명이 나옵니다.',
    done: function () { return guideMine(); }, go: function () { var h = guideHome(); clearSel(); jumpTo(h.c, h.r, 1); }, aims: function () { return [guideCity()]; } },
  { id: 'build', n: '시장이나 농장을 지으십시오', s: '금은 시장에서, 병량은 농장에서 납니다. 정치가 높은 사람을 보내면 빨리 섭니다.',
    can: function () { var h = guideHome(); return !!h && emptyLots(h).length > 0; }, done: function (g) { return !!g.c.cmdDevelop; }, go: function () { gotoBase(guideHome(), 'fac'); },
    aims: function () { return guidePick().concat([['#modal [data-a="f"]:not(.off):not([disabled])', '무엇을 지을까'], ['#sheet .lots .lot:not(.no)', '빈 부지'], guideTab('fac'), guideCity()]); } },
  { id: 'draft', n: '병사를 모으십시오', s: '병영이 있는 성에서 징병합니다. 매력이 높은 사람이 더 많이 모읍니다. 징병하면 치안이 내려가니 때때로 순찰하십시오.',
    can: function () { var h = guideHome(); return !!h && hasFac(h, 'barracks') && h.order >= 20 && h.gold >= COST.draft; }, done: function (g) { return !!g.c.cmdDraft; }, go: function () { gotoBase(guideHome(), 'home'); },
    aims: function () { return guidePick().concat([['#sheet [data-a="draft"]:not(.off)', '징병'], guideTab('home'), guideCity()]); } },
  { id: 'train', n: '병사를 훈련하십시오', s: '기력이 높아야 전법과 계략을 쓰고 싸움에서 버팁니다. 새로 모은 병사가 섞이면 기력이 떨어집니다.',
    can: function () { var h = guideHome(); return !!h && h.troops > 0 && h.morale < 95; }, done: function (g) { return !!g.c.cmdTrain; }, go: function () { gotoBase(guideHome(), 'home'); },
    aims: function () { return guidePick().concat([['#sheet [data-a="train"]:not(.off)', '훈련'], guideTab('home'), guideCity()]); } },
  { id: 'search', n: '숨은 인재를 찾으십시오', s: '탐색하면 재야의 사람이나 금, 때로는 보물이 나옵니다. 빈손일 때도 있습니다.',
    done: function (g) { return !!g.c.cmdSearch; }, go: function () { gotoBase(guideHome(), 'men'); },
    aims: function () { return guidePick().concat([['#sheet [data-a="search"]:not(.off)', '탐색'], guideTab('men'), guideCity()]); } },
  { id: 'end', n: '턴을 넘기십시오', s: '한 턴은 열흘입니다. 그동안 다른 세력이 움직이고, 짓던 시설이 올라가고, 행동력이 다시 찹니다.',
    done: function (g) { return G.turn > g.t; }, go: function () { clearSel(); }, aims: function () { return [['#modal [data-a="close"]', '닫기'], ['#btnEnd', '턴 종료']]; } },
  { id: 'recruit', n: '사람을 우리 편으로 모으십시오', s: '재야의 인재 · 이웃 세력의 무장 · 포로를 설득합니다. 매력이 높거나 인연이 있는 사람이 권하면 잘 응합니다. 거절당해도 괜찮습니다.',
    can: function () { var h = guideHome(); return !!h && (freeOfficers(h).length || h.captives.length || poachTargets(h).length); }, done: function (g) { return !!g.c.cmdRecruit; }, go: function () { gotoBase(guideHome(), 'men'); },
    aims: function () { return guidePick().concat([['#modal .rows [data-a="t"]:not(.dim)', '이 사람을'], ['#sheet [data-a="recruit"]:not(.off)', '등용'], guideTab('men'), guideCity()]); } },
  { id: 'deploy', n: '군사를 내보내십시오', s: '주장은 통솔과 무력이 높은 사람으로 세웁니다. [자동 편성]을 누르면 부장까지 알아서 짭니다. 병량은 넉넉히 싣고 나가십시오.',
    can: function () { var h = guideHome(); return !!h && h.troops >= 1000 && !guideUnits().length; }, done: function () { return guideUnits().length > 0; }, go: function () { gotoBase(guideHome(), 'mil'); },
    aims: function () { return [['#modal [data-a="ok"]:not([disabled])', '출진'], ['#modal [data-a="next"]:not([disabled])', '다음'], ['#modal [data-a="auto"]', '자동 편성'], ['#sheet [data-a="deploy"]:not(.off)', '출진'], guideTab('mil'), guideCity()]; } },
  { id: 'march', n: function (g) { var b = guideGoal(g); return b ? josa(b.n, '으로') + ' 보내십시오' : '부대를 움직이십시오'; }, s: function (g) { var b = guideGoal(g); return (b && b.owner < 0 ? '주인 없는 성은 들어가기만 하면 우리 것이 됩니다. ' : (b ? '가까운 성 가운데 지키는 병사가 가장 적은 곳입니다. 먼저 치면 초반 보호가 풀리니, 내키지 않으면 길목으로만 나가십시오. ' : '')) + '부대를 누르고 갈 곳을 누르면 턴마다 스스로 걸어갑니다.'; },
    can: function () { return guideUnits().length > 0; }, done: function (g) { return guideUnits().some(function (u) { return (u.dest >= 0 && u.dest !== undefined && u.dest !== null) || u.aim || u.moved; }) || facCities(G.player).length > g.b0; }, go: function () { var u = guideUnits()[0]; if (u) gotoUnit(u); },
    aims: function (g) { var u = guideUnits()[0], b = guideGoal(g), s = selUnit(); return [['#sheet [data-a="marchhere"]:not(.off)', '이 성으로 행군'], s && s.f === G.player ? (b ? [{ c: b.c, r: b.r }, b.n] : null) : (u ? [{ c: u.c, r: u.r }, uName(u)] : null)]; } },
  { id: 'take', n: '성을 하나 더 얻으십시오', s: '부대가 닿을 때까지 내정을 돌보며 턴을 넘기십시오. 남의 성이면 옆에 서서 성을 누르고 [공격]합니다 — 병사나 내구가 다하면 떨어집니다.',
    done: function (g) { return facCities(G.player).length > g.b0; }, go: function (g) { var b = guideGoal(g); if (b) { clearSel(); jumpTo(b.c, b.r, 0.9); } }, aims: function () { return []; } },
  { id: 'dip', n: '이웃과 사이를 다지십시오', s: '금을 보내 우호를 쌓고, 협정을 맺으면 한동안 서로 치지 않습니다. 등 뒤가 편해야 앞으로 나아갑니다.',
    can: function () { return !!guideHome() && G.factions.some(function (F) { return F.alive && F.id !== G.player; }); }, done: function (g) { return !!(g.c.cmdGift || g.c.cmdTreaty); }, go: function () { gotoBase(guideHome(), 'home'); },
    aims: function () { return [['#modal [data-a="ok"]:not([disabled])', '이대로 보냅니다'], ['#modal [data-a="pick"]:not(.sel):not(.on):not(.off):not([disabled])', '보낼 사람'], ['#modal .cmds [data-a="gift"]:not(.off)', '친선 — 금을 보냅니다'], ['#modal .cmds [data-a="truce"]:not(.off)', '정전'], ['#modal .rows [data-a="f"]', '이웃 세력'], ['#sheet .tabs [data-a="dip"]', '외교'], guideCity()]; } },
  { id: 'fight', n: '적과 싸워 보십시오', s: '적의 옆 칸에 서서 적을 누르면 공격 · 전법 · 계략 · 일기토 가운데 고릅니다. 창은 기병에, 기병은 극에, 극은 창에 강합니다.',
    done: function (g) { return !!(g.c.unitAttack || g.c.unitTactic || g.c.unitPloy || g.c.unitChallenge); }, go: function () { var u = guideUnits()[0]; if (u) gotoUnit(u); else toast('먼저 군사를 내보내십시오'); }, aims: function () { return []; } }
];
var GUIDE_CMDS = ['cmdDevelop', 'cmdDraft', 'cmdTrain', 'cmdSearch', 'cmdRecruit', 'cmdDeploy', 'cmdGift', 'cmdTreaty', 'unitAttack', 'unitTactic', 'unitPloy', 'unitChallenge'];
function guideDid(k, r) { var g = guideOf(); if (!g || UI.play || !r || !r.ok || (typeof AISCOPE !== 'undefined' && AISCOPE)) return; g.c[k] = (g.c[k] || 0) + 1; }
GUIDE_CMDS.forEach(function (k) { var f0 = window[k]; if (typeof f0 !== 'function') return; window[k] = function () { var r = f0.apply(this, arguments); guideDid(k, r); return r; }; });
function guideTxt(x, g) { return typeof x === 'function' ? x(g) : x; }
function guideStart() { G.guide = { i: 0, t: G.turn, c: {}, b0: facCities(G.player).length, goal: -1 }; guideSkip(G.guide); GCOACH.fly = ''; guideTick(); }
function guideSkip(g) { while (g.i < GUIDE.length && GUIDE[g.i].can && !GUIDE[g.i].can(g)) g.i++; }
function guideStop() { if (G && G.guide) { G.guide.off = 1; guideHide(); refreshSheet(); saveGame(); toast('첫걸음을 접었습니다 — 메뉴의 [첫걸음]에서 다시 켭니다', 2600); } }
function guideNext(g) {                                          // 한 걸음을 뗐다
  var S = GUIDE[g.i], h = guideHome(), A = facAdv(G.player) || off(G.factions[G.player].lord); if (h) h.gold = Math.min(h.gold + GUIDE_K.gold, 999999);
  g.i++; g.t = G.turn; g.c = {}; guideSkip(g); GCOACH.fly = ''; GCOACH.key = ''; guideHide(); refreshHud(); sfx('cheer');
  if (g.i >= GUIDE.length) { lsSet('chunhado_first', 'done'); refreshSheet(); setTimeout(guideEnd, 700); saveGame(); return; }
  var N = GUIDE[g.i]; talk(A, ({ look: '예, 이곳이 우리의 근본입니다.', build: '좋습니다. 며칠이면 올라설 것입니다.', draft: '병사들이 모였습니다.', train: '군기가 섰습니다.', search: '수고하셨습니다.', end: '열흘이 지났습니다.', recruit: '사람이 곧 나라입니다.', deploy: '깃발이 올랐습니다!', march: '곧 닿을 것입니다.', take: '감축드립니다, 주공!', dip: '이제 등 뒤가 든든합니다.', fight: '잘 싸웠습니다!' })[S.id] || '좋습니다.', '첫걸음 — 금 ' + GUIDE_K.gold + '을 얻었습니다. 다음: ' + guideTxt(N.n, g), 3600);
  refreshSheet();
}
function guideEnd() {
  if (!G || G.over || UI.play || MODAL) return;
  showDialog({ render: function () {
    return dlgHead('첫걸음을 마쳤습니다') + '<div class="dlg-b"><p class="note">이제 천하는 주공의 것입니다. 이어서 해 볼 만한 것들입니다.</p><div class="help"><ul>' +
      '<li><b>군단</b> — 도시가 둘을 넘으면 군단장에게 맡길 수 있습니다. 방침만 정하면 스스로 다스리고 싸웁니다.</li><li><b>연구</b> — 내정 탭의 [연구]. 병과와 내정이 두고두고 좋아집니다.</li><li><b>관직</b> — 인재 탭의 [관직]. 공을 세운 사람의 지휘 한도와 능력이 오릅니다.</li>' +
      '<li><b>전법 풀이</b> — 적을 고른 뒤 누르면 어느 전법이 나은지 견주어 보여 줍니다.</li><li><b>진 · 망루</b> — 지력이 높은 부대가 길목에 세웁니다.</li><li><b>역사의 갈림길</b> — 때와 사람이 맞으면 큰 사건이 찾아옵니다.</li></ul></div></div><div class="dlg-f"><span class="pv">모르는 것은 메뉴의 [도움말]에</span><button class="btn pri" type="button" data-a="close">천하로</button></div>';
  }, on: {} });
}
/* STATUS 창의 맨 위: 지금 걸음 */
function guideCard() {
  var g = guideOf(); if (!g) return ''; var S = GUIDE[g.i], n = 0, k = 0, i; for (i = 0; i < GUIDE.length; i++) { n++; if (i <= g.i) k++; }
  return '<div class="gd"><div class="gd-h"><b>첫걸음</b><i>' + k + ' / ' + n + '</i><span class="gd-p"><i style="width:' + Math.round(100 * g.i / n) + '%"></i></span><button type="button" data-a="gdx">그만</button></div><div class="gd-t">' + guideTxt(S.n, g) + '</div><p>' + guideTxt(S.s, g) + '</p><button class="btn pri gd-go" type="button" data-a="gdgo">보여 주십시오</button></div>';
}
function guideGo() { var g = guideOf(); if (!g) return; sfx('ui'); GCOACH.fly = ''; GCOACH.scr = ''; GCOACH.wait = 0; var S = GUIDE[g.i]; if (S.go) S.go(g); guideTick(); }
/* 고리: 지금 화면에서 누를 곳 */
function guideHide() { var e = $('coach'); if (e) e.className = ''; }
function guideAimRect(a) {
  if (!a) return null;
  if (typeof a[0] !== 'string') {                                // 지도의 칸
    if (MODAL || !R3 || !R3.ready) return null; var p = hexPos(a[0].c, a[0].r), s = w2s(p[0], p[1], p[2]), sa = safeArea(), k = a[0].c + ',' + a[0].r;
    if (!s || s[0] < 20 || s[0] > CW - 20 || s[1] < sa.top + 24 || s[1] > sa.bottom - 10) { if (GCOACH.fly !== k) { GCOACH.fly = k; jumpTo(a[0].c, a[0].r, Math.max(cam.z, 0.8)); } return null; }
    GCOACH.fly = k; var q = Math.max(20, 30 * Math.sqrt(cam.z)); return [s[0] - q, s[1] - q * 0.9, q * 2, q * 1.8, true];
  }
  if (MODAL && a[0].indexOf('#modal') !== 0) return null; if (!MODAL && a[0].indexOf('#modal') === 0) return null;
  var L = document.querySelectorAll(a[0]), i, r, el = null; for (i = 0; i < L.length && !el; i++) { r = L[i].getBoundingClientRect(); if (r.width > 4 && r.height > 4) el = L[i]; } if (!el) return null;
  if (r.top < 60 || r.bottom > innerHeight - 6) { if (GCOACH.scr !== a[0]) { GCOACH.scr = a[0]; try { el.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (e) { el.scrollIntoView(); } } if (r.bottom < 0 || r.top > innerHeight) return null; }
  var o = $('app').getBoundingClientRect(); return [r.left - o.left - 4, r.top - o.top - 4, r.width + 8, r.height + 8, false];
}
function guideTick() {
  var g = guideOf(), e = $('coach'), i, r = null, A, a; if (!e) return;
  if (!g || UI.play || UI.busy || G.over || (typeof CINE !== 'undefined' && CINE.on) || (typeof FALLEN !== 'undefined' && FALLEN) || (typeof HISTV !== 'undefined' && HISTV) || !$('title').classList.contains('off') || endqOn()) { guideHide(); return; }
  var S = GUIDE[g.i], dn = S.done(g); if (dn && !MODAL) { guideNext(g); return; }
  if (dn) A = [['#modal .dlg-f [data-a="close"]', '닫기'], ['#modal [data-a="close"]', '닫기']];      // 해냈는데 창이 떠 있다(열흘의 요약 …) — 닫으면 다음 걸음으로
  else if (SHEET && SHEET.home && !MODAL && S.id !== 'end') { A = [['#sheet .gd-go', '']]; if (S.id === 'look') A = S.aims(g); } else A = S.aims(g);
  for (i = 0; i < A.length && !r; i++) { a = A[i]; r = guideAimRect(a); }
  if (!r) { guideHide(); return; }
  e.className = 'on' + (r[4] ? ' map' : ''); e.style.left = Math.round(r[0]) + 'px'; e.style.top = Math.round(r[1]) + 'px'; e.style.width = Math.round(r[2]) + 'px'; e.style.height = Math.round(r[3]) + 'px';
  var b = e.firstChild, t = a[1] || ''; if (b.textContent !== t) b.textContent = t; b.hidden = !t; b.className = r[1] < 96 ? 'dn' : ''; var cx = r[0] + r[2] / 2; b.style.left = Math.round(clamp(cx, 70, CW - 70) - r[0]) + 'px';
}
setInterval(function () { try { guideTick(); } catch (e) { if (!GCOACH.err) { GCOACH.err = 1; console.error('첫걸음: ' + (e && e.message)); } } }, GUIDE_K.tick);
