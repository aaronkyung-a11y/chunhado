# -*- coding: utf-8 -*-
"""v0.51(102 b) 이민족: tribes.js 를 들이고 규칙 · 화면에 잇는다"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT
HERE = os.path.dirname(os.path.abspath(__file__))
shutil.copy(os.path.join(HERE, 'tribes.js'), os.path.join(ROOT, 'src', 'tribes.js'))
if os.path.exists(os.path.join(HERE, 'histart.js')): shutil.copy(os.path.join(HERE, 'histart.js'), os.path.join(ROOT, 'src', 'histart.js'))
d = F('src/data.js'); d.rep("GAME_VERSION = 'v0.50'", "GAME_VERSION = 'v0.51'"); d.save()

c = F('src/core.js')
c.rep("  if (j.gp) {                                                         // v0.50: 큰 공사를 맡았다\n", "  if (j.tr) {                                                         // v0.51: 이민족 토벌에 나갔다\n    var tx = G.tr && G.tr[j.tr] ? G.tr[j.tr].x : null; if (!tx || tx.o.indexOf(o.id) < 0 || o.st !== 'active' || o.unit !== null || o.f !== tx.f) { o.job = null; return null; }\n    return { tr: trDef(j.tr), left: Math.max(1, tx.t - G.turn + (tx.st === 'go' ? TRIBE_K.exBack : 0)), b: G.bases[tx.b] };\n  }\n  if (j.gp) {                                                         // v0.50: 큰 공사를 맡았다\n")
c.rep("!o.job.tech && !o.job.gp && G.bases[o.job.b]", "!o.job.tech && !o.job.gp && !o.job.tr && G.bases[o.job.b]")
c.rep("  if (newMonth) skyMonth(); ", "  trTurn(); if (newMonth) trMonth();                                     // v0.51: 이민족(src/tribes.js)\n  if (newMonth) skyMonth(); ")
c.s += """/* v0.51: tribes.js 가 없을 때의 빈 자리 */
var TRIBE_K = { on: 0 }, TRIBEV = [];
function trDef() { return null; } function trTurn() { } function trMonth() { } function trThen() { }
"""
c.save()

h = F('src/hist.js')
h.rep("if (SKYEV[i].id === id) return SKYEV[i]; return null; }", "if (SKYEV[i].id === id) return SKYEV[i]; for (i = 0; i < TRIBEV.length; i++) if (TRIBEV[i].id === id) return TRIBEV[i]; return null; }")
h.rep("  checkVictory();\n  return { t: r.t, e: r.e, k: o.k, opt: o.t };", "  checkVictory(); trThen();                                             // v0.51: 이어지는 사건(사로잡은 우두머리)\n  return { t: r.t, e: r.e, k: o.k, opt: o.t };")
h.rep("if (hJoin('맹획', x.f, 100)) e.push('맹획이 따라왔다 — 충성 100');", "if (hJoin('맹획', x.f, 100)) e.push('맹획이 따라왔다 — 충성 100'); if (TRIBE_K.on) { trOf('nan').sub = x.f; trOf('nan').m[x.f] = 100; }")
h.save()
k = F('src/chron.js'); k.rep("  if (e[1] === 'coal')", "  if (e[1] === 'tribe') { var TD = trDef(e[2]); return TD ? { f: e[3], t: '<b>' + josa(TD.n, '이가') + ' ' + josa(N(e[3]), '을를') + ' 따름</b>', k: 2 } : null; }      // v0.51\n  if (e[1] === 'coal')"); k.save()

u = F('src/ui_panels.js')
u.rep("j.gp ? j.gp.n + ' 공사 중' : ", "j.gp ? j.gp.n + ' 공사 중' : j.tr ? j.tr.n + ' 토벌 중' : ")
u.rep("cmd('grand', '큰 공사', gpSub(b), false, false) + '</div>'", "cmd('grand', '큰 공사', gpSub(b), false, false) + (TRIBE_K.on && trNear(b) ? cmd('tribe', trNear(b).n, trSubT(trNear(b), G.player), false, false) : '') + '</div>'")
u.rep("grand: function () { flowGrand(B()); },", "grand: function () { flowGrand(B()); }, tribe: function () { flowTribe(trNear(B()).id, B()); },")
u.rep("t: histAsk().E.sky ? '하늘의 일' : ", "t: histAsk().E.tr ? '국경의 일' : histAsk().E.sky ? '하늘의 일' : ")
u.rep("      return h + '</div><p class=\"note\">우호는 처음 '", "      h += '</div>' + (TRIBE_K.on ? '<div class=\"sec\">국경 너머</div><div class=\"rows dipl\">' + TRIBES.map(function (D) { return '<button class=\"row\" type=\"button\" data-a=\"tr\" data-v=\"' + D.id + '\">' + trThumb(D) + '<span class=\"mid\"><span class=\"nm\">' + D.n + '</span><span class=\"ds\">' + relBar(trMood(D.id, me)) + '<b>' + trMood(D.id, me) + '</b> ' + trSubT(D, me) + '</span></span></button>'; }).join('') : '');\n      return h + '</div><p class=\"note\">우호는 처음 '")
u.rep("      f: function (el) { flowDipFac(b, +el.getAttribute('data-v')); },\n", "      f: function (el) { flowDipFac(b, +el.getAttribute('data-v')); },\n      tr: function (el) { flowTribe(el.getAttribute('data-v')); },\n")
u.rep("  if (su || UI.sel) { clearSel(); return; }\n  var tt = terr(c, r);", "  var tb = tribeAt(c, r); if (tb && !su) { flowTribe(tb.id); return; }      // v0.51\n  if (su || UI.sel) { clearSel(); return; }\n  var tt = terr(c, r);")
u.rep("  showHist(A, r, function () { refreshHud(); refreshSheet(); afterAction(); requestDraw(); askSoon(400); });", "  showHist(A, r, function () { refreshHud(); refreshSheet(); afterAction(); requestDraw(); if (histAsk() && histAsk().E.chain) { setTimeout(flowHist, 60); return; } askSoon(400); });")
u.rep("/* ---------- v0.50(102 a) 큰 공사 ---------- */", """/* ---------- v0.51(102 b) 이민족 ---------- */
function tribeAt(c, r) { if (!TRIBE_K.on) return null; for (var i = 0; i < TRIBES.length; i++) if (hdist(c, r, TRIBES[i].xy[0], TRIBES[i].xy[1]) <= 2) return TRIBES[i]; return null; }
function trSubT(D, f) { var T = trOf(D.id); return T.x && T.x.f === f ? '토벌 중 · ' + days(Math.max(1, T.x.t - G.turn)) : T.sub === f ? '우리를 따름' : T.sub >= 0 ? facName(T.sub) + '군을 따름' : trWord(trMood(D.id, f)); }
function trPic(id) { var f = typeof HIST_ART !== 'undefined' && HIST_ART.f['tr_' + id]; return f ? HIST_ART.dir + f : ''; }
function trThumb(D) { var p = trPic(D.id); return '<i class="trt" style="' + (p ? 'background-image:url(' + p + ')' : '') + '"><em style="background:' + D.c + '">' + D.h + '</em></i>'; }
function flowTribe(id, b0) {
  var me = G.player, D = trDef(id);
  function base() { var L = trBases(D, me); return b0 && L.indexOf(b0) >= 0 ? b0 : L.slice().sort(function (x, y) { return y.troops - x.troops; })[0] || null; }
  showDialog({
    render: function () {
      var T = trOf(id), b = base(), v = trMood(id, me), n = T.c[me] || 0, king = trKing(D), pic = trPic(id), i, s = '', h = dlgHead(D.n + ' <em class="advt">' + trSubT(D, me) + '</em>') + '<div class="dlg-b">';
      h += '<div class="trh"><span class="trp"' + (pic ? ' style="background-image:url(' + pic + ')"' : '') + '></span><div><p>' + D.ds + '.</p>' + (king ? '<div class="trk">' + porTag(king, 'sm') + '<b>' + king.n + '</b></div>' : '') + '</div></div>';
      for (i = 0; i < TRIBE_K.seven; i++) s += '<i class="' + (i < n || T.sub === me ? 'on' : '') + '"></i>';
      h += '<div class="trv"><span>세력</span>' + relBar(Math.round(T.p)) + '<b>' + nf(trStr(id)) + '명</b></div><div class="trv"><span>마음</span>' + relBar(v) + '<b>' + v + ' ' + trWord(v) + '</b></div><div class="trv"><span>놓아줌</span><span class="tr7">' + s + '</span><b>' + n + ' / ' + TRIBE_K.seven + '</b></div>';
      h += '<p class="note">' + (T.sub === me ? '분기마다 ' + (D.give === 'men' ? '병사 ' + nf(TRIBE_K.subN) + '명' : '군마 ' + nf(TRIBE_K.subH) + '필') + '을 보내옵니다. ' + D.at.join(' · ') + ' 가운데 하나는 쥐고 있어야 합니다.' : '사로잡은 우두머리를 놓아주면 마음이 기웁니다. 마음이 100이 되거나 일곱 번 놓아주면 우리를 따릅니다. 마음이 ' + TRIBE_K.calm + ' 이상이면 우리 성을 치지 않습니다.') + '</p>';
      if (T.x && T.x.f === me) h += '<p class="note"><b>' + trOffs(T.x).map(function (o) { return o.n; }).join(' · ') + '</b> — 병사 ' + nf(T.x.n) + '명, ' + (T.x.st === 'go' ? '적진으로 가는 중' : '돌아오는 중') + ' (' + days(Math.max(1, T.x.t - G.turn)) + ')</p>';
      if (!b) h += '<p class="note">맞닿은 성(' + D.at.join(' · ') + ')이 없어 손을 쓸 수 없습니다.</p>';
      else h += '<p class="note">' + b.n + ' — 금 <b>' + fmt(b.gold) + '</b> · 병력 <b>' + fmt(b.troops) + '</b> · 쉬는 무장 <b>' + idleOfficers(b).length + '</b> · 행동력 <b>' + G.factions[me].ap + '</b></p>';
      h += '</div><div class="dlg-f trf">' + (T.sub === me ? '' : '<button class="btn' + (!b || T.x || v >= TRIBE_K.giftCap ? ' off' : '') + '" type="button" data-a="gift">선물<small>금 ' + fmt(TRIBE_K.gift) + '</small></button><button class="btn pri' + (!b || T.x ? ' off' : '') + '" type="button" data-a="war">토벌<small>' + days(TRIBE_K.exGo + TRIBE_K.exBack) + '</small></button>') + '<button class="btn' + (!b || (T.sub !== me && v < TRIBE_K.aidMood) ? ' off' : '') + '" type="button" data-a="aid">원병<small>금 ' + fmt(TRIBE_K.aidGold) + '</small></button></div>';
      return h;
    },
    on: {
      gift: function () { var b = base(), T = trOf(id); if (!b) return toast('맞닿은 성이 없습니다'); if (trMood(id, me) >= TRIBE_K.giftCap) return toast('선물만으로는 더 가까워지지 않습니다'); if ((T.gt || 0) > G.turn) return toast(days(T.gt - G.turn) + ' 뒤에 다시 보낼 수 있습니다');
        pickOfficers({ push: true, title: D.n + ' — 사신', list: idleOfficers(b), max: 1, hi: 'cha', key: function (o) { return Math.max(o.pol, o.cha); }, rtHead: '마음', rt: function (o) { return '<b>+' + Math.round(TRIBE_K.giftBase + Math.max(o.pol, o.cha) / TRIBE_K.giftPol) + '</b>'; }, preview: function () { return '금 −' + fmt(TRIBE_K.gift) + ' · 행동력 10'; }, ok: '보내기' }, function (os) { var r = cmdTrGift(id, b, os[0].id); if (!r.ok) { toast(r.msg); return false; } sfx('coin'); toast(D.n + '의 마음 +' + r.d + ' → ' + r.now); refreshSheet(); refreshHud(); saveGame(); setTimeout(function () { if (!MODAL) flowTribe(id, b0); }, 0); return true; }); },
      aid: function () { var b = base(); if (!b) return toast('맞닿은 성이 없습니다'); var r = cmdTrAid(id, b); if (!r.ok) return toast(r.msg, 2600); sfx('good'); toast(D.n + '의 원병 ' + fmt(r.n) + '명이 ' + b.n + '에 닿았습니다'); refreshDialog(); refreshSheet(); refreshHud(); requestDraw(); saveGame(); },
      war: function () { var b = base(); if (!b) return toast('맞닿은 성이 없습니다'); if (trOf(id).x) return toast('이미 토벌에 나섰습니다'); if (b.troops < TRIBE_K.exMin) return toast(b.n + '의 병력이 ' + fmt(TRIBE_K.exMin) + ' 이상이어야 합니다');
        pickOfficers({ push: true, title: D.n + ' 토벌 — 무장(셋까지)', list: idleOfficers(b), max: 3, hi: 'ldr', key: function (o) { return o.ldr + o.war; }, rtHead: '지휘', rt: function (o) { return fmt(cmdCap(o)); }, preview: function (os) { return '<b>' + os.map(function (o) { return o.n; }).join(' · ') + '</b><br><small>상대 ' + fmt(trStr(id)) + '명 · 첫 번째가 이끕니다</small>'; }, ok: '다음' }, function (os) { setTimeout(function () { flowTrWar(id, b, os.map(function (o) { return o.id; })); }, 0); return true; }); }
    }
  });
}
function flowTrWar(id, b, ids) {
  var D = trDef(id), mx = Math.floor(Math.min(b.troops, TRIBE_K.exMax, cmdCap(off(ids[0]))) / 100) * 100, st = { n: Math.min(mx, Math.max(TRIBE_K.exMin, Math.round(Math.min(b.troops * 0.6, trStr(id) * 1.3) / 100) * 100)) };
  if (mx < TRIBE_K.exMin) return toast(off(ids[0]).n + '의 지휘가 모자랍니다');
  function pv() { return '병력 <b>' + fmt(st.n) + '</b> · 병량 −' + fmt(trExFood(st.n)) + '<br><small>상대 ' + fmt(trStr(id)) + '명 · ' + days(TRIBE_K.exGo) + ' 뒤에 닿습니다 · 행동력 ' + TRIBE_K.ap + '</small>'; }
  showDialog({
    render: function () { return dlgHead(D.n + ' 토벌 — 병력') + '<div class="dlg-b"><p class="note"><b>' + ids.map(function (i) { return off(i).n; }).join(' · ') + '</b> — 토벌이 끝날 때까지 그 일에 묶입니다. 닿으면 어떻게 싸울지 정합니다.</p><div class="fld"><label><span>병력 (' + fmt(mx) + '명까지)</span><b id="twV">' + fmt(st.n) + '</b></label><input type="range" min="' + TRIBE_K.exMin + '" max="' + mx + '" step="100" value="' + st.n + '" data-i="v"></div></div><div class="dlg-f"><div class="pv" id="twP">' + pv() + '</div><button class="btn pri" type="button" data-a="ok">출정</button></div>'; },
    on: { v: function (el) { st.n = +el.value; $('twV').textContent = fmt(st.n); $('twP').innerHTML = pv(); }, ok: function () { var r = cmdTrWar(id, b, ids, st.n); if (!r.ok) return toast(r.msg, 2600); sfx('drum'); closeDialog(); toast(D.n + ' 토벌에 나섰습니다 — ' + days(r.t) + ' 뒤에 닿습니다', 2800); refreshSheet(); refreshHud(); requestDraw(); saveGame(); flowTribe(id, b); } }
  }, true);
}
/* ---------- v0.50(102 a) 큰 공사 ---------- */""")
u.rep("  '<h3>큰 공사</h3>", "  '<h3>이민족</h3><p>남만 · 강족 · 오환 · 산월이 지도의 끝에 삽니다. 마음이 사나우면 맞닿은 성을 칩니다. 지도의 진영이나 [외교], 맞닿은 성의 [내정]에서 볼 수 있습니다.<br>선물로 마음을 ' + TRIBE_K.giftCap + '까지 올릴 수 있고, 그 위로는 토벌해서 우두머리를 사로잡고 놓아주어야 합니다. 마음이 100이 되거나 일곱 번 놓아주면 우리를 따릅니다 — 우두머리가 신하로 오고, 분기마다 병사나 군마를 보내옵니다. 마음이 ' + TRIBE_K.aidMood + ' 이상이면 원병을 청할 수 있습니다.</p>' +\n  '<h3>큰 공사</h3>")
u.save()

v = F('src/ui3d.js')      # 지도의 진영: 진의 그림 + 이름표
v.rep("  // 부대\n  var seen = {},", """  // 이민족의 진영(v0.51)
  if (TRIBE_K.on) { if (!R3.tribes) R3.tribes = TRIBES.map(function (D) { var p = hexPos(D.xy[0], D.xy[1]), q = { g: new THREE.Group(), sig: '' }; q.sp = spriteObj('camp', WORK_W.camp * SQ3 * 1.25, 2); q.sp.material.map = workTex('camp', D.c); q.lab = mkLabel(); q.g.position.set(p[0], p[1], p[2]); q.g.add(q.sp); q.g.add(q.lab.sp); q.lab.sp.position.set(0, (q.sp.userData.top || 2) * 0.8, 0); q.lab.sp.renderOrder = 6.1; R3.objs.add(q.g); R3.billboard = true; return q; });
    R3.tribes.forEach(function (q, i) { var D = TRIBES[i], T = G.tr && G.tr[D.id], s2 = T ? T.sub + '|' + (T.x ? T.x.st : '') : ''; if (q.sig === 's' + s2) return; q.sig = 's' + s2; q.lab.marks = [[D.h, D.c]]; drawLabel(q.lab, [{ t: D.n, px: 14, font: FONT_D, bold: 900 }], T && T.sub >= 0 ? shade(G.factions[T.sub].color, 0.86) : '#4a443b', INK, 0, null, null, null); R3.labelK = 0; }); }
  // 부대
  var seen = {},""")
v.rep("        for (var k2 in R3.facs) R3.facs[k2].sp.visible = showF;\n", "        for (var k2 in R3.facs) R3.facs[k2].sp.visible = showF;\n        if (R3.tribes) R3.tribes.forEach(function (tq) { tq.g.quaternion.copy(q); labelSize(tq.lab, lk * (cam.z < 0.3 ? 0.76 : 0.92)); });      // v0.51\n")
v.save()

s = F('src/style.css'); s.s += """
/* v0.51 이민족 */
.hs-two span:only-child { margin-left: auto; }
.trt { position: relative; display: block; width: 44px; height: 44px; flex: none; border: 1px solid var(--ink); border-radius: 2px; background: #f1ecdf center / cover no-repeat; } .trt em { position: absolute; right: -4px; bottom: -4px; width: 19px; height: 19px; font: 900 13px/19px var(--font-display); font-style: normal; text-align: center; color: #f4efe3; border-radius: 3px; }
.trh { display: grid; grid-template-columns: 128px 1fr; gap: 12px; align-items: center; margin-bottom: 10px; } .trp { display: block; aspect-ratio: 1; border: 1.2px solid var(--ink); background: #f1ecdf center / cover no-repeat; } .trh p { margin: 0; font-size: 14px; line-height: 1.55; } .trk { display: flex; align-items: center; gap: 8px; margin-top: 8px; font: 900 16px var(--font-display); }
.trv { display: grid; grid-template-columns: 46px 1fr auto; align-items: center; gap: 10px; padding: 5px 0; font-size: 14px; } .trv > span:first-child { color: var(--dim); } .trv b { min-width: 78px; text-align: right; } .trv .relbar { width: 100%; }
.tr7 { display: flex; gap: 6px; } .tr7 i { width: 15px; height: 15px; border: 1.5px solid var(--ink-2); border-radius: 50%; } .tr7 i.on { background: var(--seal); border-color: var(--seal); }
.trf { display: flex; gap: 8px; } .trf .btn { flex: 1; line-height: 1.2; } .trf .btn small { display: block; font: 400 12px/1.3 var(--font-body); opacity: .85; } .trf .btn.off { opacity: .5; }
"""; s.save()
print('v051 s1 ok')
