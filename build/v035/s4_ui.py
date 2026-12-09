# -*- coding: utf-8 -*-
"""v0.35 싸움 — 화면(src/ui_panels.js · ui3d.js · fx.js · style.css)과 재생에 쓰는 사건 하나(core.js).
   (24) [시설 파괴] 단추를 걷는다      (43) 군자금: 출진 창의 금 한 줄 · 부대 창의 [군자금] 단추 하나 → 진 · 망루 · 독려 · 징발 · 지도의 진과 망루 · 망루가 쏘는 장면
   (44) 불길을 지난 칸과 피해를 적는다      (30) 거드는 부대의 한마디      (36) 연노의 피해는 두 번째 화살 위에
   (41) 혼란 · 위보에 걸린 부대가 제 차례에 하는 일을 몸짓과 한 줄로 · 이간에 속은 부대의 한마디      (37) 벽력거의 소리"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

# ================= core.js: 걸린 부대가 제 차례에 한 일을 재생에 알린다(41) =================
c = F('src/core.js')
c.rep("""' — 움직이지 못함') + (u.stT > 0 ? ' (이번 턴 포함 ' + (u.stT + 1) * 10 + '일)' : ' (다음 턴에 풀림)'), u.c, u.r, f, 1);
        }""",
      """' — 움직이지 못함') + (u.stT > 0 ? ' (이번 턴 포함 ' + (u.stT + 1) * 10 + '일)' : ' (다음 턴에 풀림)'), u.c, u.r, f, 1);
          if (!G.aiOnly) ev({ t: 'stat', id: u.id, f: f, c: u.c, r: u.r, st: u.status, n: uName(u), left: u.stT });      // v0.35(41): 재생에서 그 몸짓과 한 줄로 보인다
        }""")
c.save()

# ================= fx.js: 걸린 부대의 몸짓 =================
x = F('src/fx.js')
x.rep("""/* v0.35(43) 망루가 쏜다:""",
      """/* v0.35(41) 혼란 · 위보에 걸린 부대: 제자리에서 비틀거리고 머리 위에 소용돌이 */
function fxDaze(e) {
  var o = (R3 && R3.ready && R3.units) ? R3.units[e.id] : null; if (!o || o.anim) return 0;
  var p = [o.g.position.x, o.g.position.y, o.g.position.z], tracks = []; o.anim = true;
  tracks.push({ a: 0, b: 720, step: function (u) { o.g.position.set(p[0] + Math.sin(u * Math.PI * 4) * 0.16 * (1 - u * 0.5), p[1], p[2]); }, off: function () { o.g.position.set(p[0], p[1], p[2]); } });
  fxMark(tracks, 0, 800, 'swirl', FX_INDIGO, p, 1.8, 1.0, 0, { dy: 1.0, spin: -5, fade: 0.9 });
  return fxTimeline(840, tracks, function () { o.anim = false; o.c = -1; o.sig = ''; requestDraw(); });
}
/* v0.35(43) 망루가 쏜다:""")
x.save()

# ================= ui3d.js: 지도의 진 · 망루 =================
g = F('src/ui3d.js')
g.rep("fires: {}, bhold: {}", "fires: {}, works: {}, bhold: {}")
g.rep("  if (typeof FX !== 'undefined') for (k in FX.tex) up(FX.tex[k]);", "  if (typeof FX !== 'undefined') for (k in FX.tex) up(FX.tex[k]);\n  for (k in WORK_TEX) up(WORK_TEX[k]);")
g.rep("""  for (fk2 in R3.fires) if (!G.fires[fk2]) { R3.objs.remove(R3.fires[fk2]); delete R3.fires[fk2]; }""",
      """  for (fk2 in R3.fires) if (!G.fires[fk2]) { R3.objs.remove(R3.fires[fk2]); delete R3.fires[fk2]; }
  // v0.35(43): 진 · 망루
  var wsL = G.works || [], wseen = {};
  for (j = 0; j < wsL.length; j++) {
    var wk = wsL[j], wo = R3.works[wk.id], wsig = wk.f + '|' + wk.t + '|' + wk.c + '|' + wk.r;
    wseen[wk.id] = 1;
    if (wo && wo.sig === wsig) continue;
    if (wo) R3.objs.remove(wo.sp);
    p = hexPos(wk.c, wk.r);
    var wsp = new THREE.Sprite(new THREE.SpriteMaterial({ map: workTex(wk.t, G.factions[wk.f] ? G.factions[wk.f].color : '#8d877b'), transparent: true, depthTest: false, depthWrite: false }));
    wsp.center.set(0.5, 0.06); wsp.scale.set(wk.t === 'tower' ? 1.45 : 2.0, wk.t === 'tower' ? 2.05 : 1.38, 1); wsp.position.set(p[0], p[1], p[2]); wsp.renderOrder = wk.t === 'tower' ? 2.9 : 2.4;
    R3.objs.add(wsp); R3.works[wk.id] = { sp: wsp, sig: wsig };
  }
  for (var wid in R3.works) if (!wseen[wid]) { R3.objs.remove(R3.works[wid].sp); R3.works[wid].sp.material.dispose(); delete R3.works[wid]; }""")
g.rep("""/* v0.34(1): 초상 · 장면 그림을 붙잡아 둔다.""",
      """/* v0.35(43) 진 · 망루의 그림: 먹으로 그린 나무 망루 / 목책과 천막, 깃발만 세력의 빛. 한 번 그려 두고 쓴다 */
var WORK_TEX = {};
function workTex(t, col) {
  var key = t + '|' + col; if (WORK_TEX[key]) return WORK_TEX[key];
  var tw = t === 'tower', cw = tw ? 96 : 132, ch = tw ? 136 : 92, cvs = document.createElement('canvas'); cvs.width = cw * 2; cvs.height = ch * 2;
  var q = cvs.getContext('2d'), INKC = '#1b1a18', PAPERC = '#f1ead9', i; q.scale(2, 2); q.lineJoin = 'round'; q.lineCap = 'round'; q.strokeStyle = INKC;
  if (tw) {
    q.lineWidth = 3.2; q.beginPath(); q.moveTo(26, 130); q.lineTo(36, 48); q.moveTo(70, 130); q.lineTo(60, 48); q.stroke();                      // 기둥
    q.lineWidth = 2; q.beginPath();
    [108, 86, 66].forEach(function (y) { var k = (130 - y) / 82; q.moveTo(26 + 10 * k, y); q.lineTo(70 - 10 * k, y); });                         // 가로대
    q.moveTo(29, 108); q.lineTo(65, 86); q.moveTo(67, 108); q.lineTo(31, 86); q.moveTo(32, 86); q.lineTo(62, 66); q.moveTo(64, 86); q.lineTo(34, 66); q.stroke();      // 가새
    q.fillStyle = PAPERC; q.lineWidth = 2.6; q.beginPath(); q.rect(27, 31, 42, 19); q.fill(); q.stroke();                                         // 망대
    q.lineWidth = 1.6; q.beginPath(); for (i = 1; i < 5; i++) { q.moveTo(27 + i * 8.4, 31); q.lineTo(27 + i * 8.4, 50); } q.stroke();
    q.fillStyle = INKC; q.beginPath(); q.moveTo(19, 32); q.lineTo(48, 15); q.lineTo(77, 32); q.closePath(); q.fill();                             // 지붕
    q.lineWidth = 2; q.beginPath(); q.moveTo(48, 15); q.lineTo(48, 2); q.stroke();
    q.fillStyle = col; q.beginPath(); q.moveTo(48, 2); q.lineTo(67, 6.5); q.lineTo(48, 11.5); q.closePath(); q.fill(); q.lineWidth = 1; q.stroke();      // 깃발
  } else {
    q.fillStyle = PAPERC; q.lineWidth = 2.6;
    q.beginPath(); q.moveTo(30, 74); q.lineTo(53, 36); q.lineTo(76, 74); q.closePath(); q.fill(); q.stroke();                                    // 천막 둘
    q.beginPath(); q.moveTo(68, 76); q.lineTo(87, 46); q.lineTo(106, 76); q.closePath(); q.fill(); q.stroke();
    q.lineWidth = 2; q.beginPath(); q.moveTo(53, 36); q.lineTo(53, 74); q.moveTo(87, 46); q.lineTo(87, 76); q.stroke();
    q.lineWidth = 3; q.beginPath(); for (i = 0; i < 13; i++) { q.moveTo(8 + i * 9.6, 88); q.lineTo(8 + i * 9.6, 70 + (i % 2) * 3); } q.stroke();   // 목책
    q.lineWidth = 2; q.beginPath(); q.moveTo(6, 80); q.lineTo(126, 80); q.stroke();
    q.beginPath(); q.moveTo(53, 36); q.lineTo(53, 12); q.stroke();
    q.fillStyle = col; q.beginPath(); q.moveTo(53, 12); q.lineTo(74, 17.5); q.lineTo(53, 23.5); q.closePath(); q.fill(); q.lineWidth = 1; q.stroke();
  }
  var tex = new THREE.CanvasTexture(cvs); WORK_TEX[key] = tex; return tex;
}
/* v0.34(1): 초상 · 장면 그림을 붙잡아 둔다.""")
g.save()

# ================= ui_panels.js =================
u = F('src/ui_panels.js')
# ---- 지도를 눌렀을 때: 남의 망루는 대상, 진 · 망루는 한 줄 풀이 ----
u.rep("""    var t = null;
    if (u && u.f !== G.player) t = { kind: 'unit', u: u, c: c, r: r };""",
      """    var t = null, wkT = workAt(c, r);
    if (wkT && wkT.t === 'tower' && wkT.f !== G.player) t = { kind: 'work', w: wkT, c: c, r: r };      // v0.35(43): 남의 망루
    else if (u && u.f !== G.player) t = { kind: 'unit', u: u, c: c, r: r };""")
u.rep("""      if (!any) {
        if (t.kind === 'fac' && UI.rc && UI.rc.stop[k]) { UI.march = null; doMove(su, c, r); return; }""",
      """      if (!any) {
        if (t.kind === 'work') { toast('망루 — 닿지 않습니다. 옆 칸(노병은 두 칸)에서 칩니다', 2400); return; }
        if (t.kind === 'fac' && UI.rc && UI.rc.stop[k]) { UI.march = null; doMove(su, c, r); return; }""")
u.rep("""  UI.target = null;
  if (u) { selectUnit(u); return; }""",
      """  UI.target = null;
  var wk1 = workAt(c, r);                                            // v0.35(43): 진 · 망루를 누르면 한 줄로 알린다
  if (wk1 && !u) {
    toast(facName(wk1.f) + '군의 ' + (wk1.t === 'tower' ? '망루 — 내구 ' + fmt(wk1.hp) + ' · 차례마다 ' + WAR_K.towerRange + '칸 안의 적 하나를 쏩니다 · 길을 막습니다' : '진 — 안에 든 ' + facName(wk1.f) + '군 부대는 받는 피해 −' + Math.round((1 - WAR_K.campDef) * 100) + '% · 차례마다 기력 +' + WAR_K.campMorale + ' · 적이 들어서면 사라집니다'), 3600);
    if (su) { refreshSheet(); requestDraw(); }
    return;
  }
  if (u) { selectUnit(u); return; }""")
# ---- 대상의 행동: 망루 · 시설 ----
u.rep("""  var tf0 = t.kind === 'unit' ? t.u.f : (t.b ? t.b.owner : -1), pk = tf0 >= 0 ? pactOf(u.f, tf0) : null;""",
      """  var tf0 = t.kind === 'unit' ? t.u.f : (t.kind === 'work' ? t.w.f : (t.b ? t.b.owner : -1)), pk = tf0 >= 0 ? pactOf(u.f, tf0) : null;""")
u.rep("""  if (t.kind === 'unit') {
    out.push({ kind: 'attack', label: '공격', sub: d <= rg ? '예상 ' + dmgEst(u, t.u, attackExpect(u, t.u).dealt) : '사거리 밖', ok: d <= rg, pri: true });""",
      """  if (t.kind === 'work') {                                           // v0.35(43): 망루 — 치는 것뿐(반격 없음)
    var wOk = attackTargets(u).some(function (q) { return q.kind === 'work' && q.w === t.w; }), wd = Math.round(uAtk(u) * 2.2 * troopFactor(u.troops) * (u.type === 'ram' ? 2 : 1));
    return [{ kind: 'attack', label: '망루 공격', sub: wOk ? '<span class="nb">내구 -' + fmt(Math.min(wd, t.w.hp)) + '</span> <span class="nb">· 반격 없음</span>' : (d > rg ? '사거리 밖' : '산 너머 — 쏘지 못함'), ok: wOk, pri: true }];
  }
  if (t.kind === 'unit') {
    out.push({ kind: 'attack', label: '공격', sub: d <= rg ? (shotBlocked(u, t.c, t.r) && d === 2 ? '산 너머 — 쏘지 못함' : '예상 ' + dmgEst(u, t.u, attackExpect(u, t.u).dealt)) : '사거리 밖', ok: d <= rg && !(d === 2 && shotBlocked(u, t.c, t.r)), pri: true });      // v0.35(45)""")
u.rep("""    out.push({ kind: 'attack', label: '공격', sub: fresh ? '다음 턴부터' : (d <= rg ? '병력 -' + fmt(e.t) + ' · 내구 -' + fmt(e.d) : '사거리 밖'), ok: d <= rg && !fresh, pri: true });""",
      """    var blk = d === 2 && shotBlocked(u, t.c, t.r);                   // v0.35(45)
    out.push({ kind: 'attack', label: '공격', sub: fresh ? '다음 턴부터' : (blk ? '산 너머 — 쏘지 못함' : (d <= rg ? '<span class="nb">병력 -' + fmt(e.t) + '</span> <span class="nb">· 내구 -' + fmt(e.d) + '</span>' : '사거리 밖')), ok: d <= rg && !fresh && !blk, pri: true });""")
u.rep("""    out.push({ kind: 'attack', label: '시설 파괴', sub: justOut(u) ? '다음 턴부터' : (d <= 1 ? '' : '옆 칸에서만'), ok: d <= 1 && !justOut(u), pri: true });
    var inF =""", """    var inF =""")      # v0.35(24): 시설 파괴를 없앴다
# ---- 대상의 이름 줄 ----
u.rep("""(t.kind === 'base' ? t.b.n + ' · 병력 ' + fmt(t.b.troops) + ' · 내구 ' + fmt(t.b.dur) : t.b.n + '의 ' + FAC[t.b.plots[t.i].fac.t].name);""",
      """(t.kind === 'base' ? t.b.n + ' · 병력 ' + fmt(t.b.troops) + ' · 내구 ' + fmt(t.b.dur) : (t.kind === 'work' ? facName(t.w.f) + '군의 망루 · 내구 ' + fmt(t.w.hp) : t.b.n + '의 ' + FAC[t.b.plots[t.i].fac.t].name));""")
u.rep("""          if (t.kind !== 'unit' && peaceWouldBreak(t.b.owner)) h +=""", """          if (t.kind !== 'unit' && t.b && peaceWouldBreak(t.b.owner)) h +=""")
# ---- 부대 창: 군자금 ----
u.rep("""'>' + days(turns) + '치</b></div>') + '</div>' + (x.type === 'trans' && mine ? cargoLine(x) : '')""",
      """'>' + days(turns) + '치</b></div>') + (x.type !== 'trans' && mine && (x.gold || 0) > 0 ? '<div><span>' + ico('gold') + '군자금</span><b>' + fmt(x.gold) + '</b></div>' : '') + '</div>' +
        (campOf(x) ? '<p class="note campn"><b>진 안</b> — 받는 피해 −' + Math.round((1 - WAR_K.campDef) * 100) + '% · 차례마다 기력 +' + WAR_K.campMorale + '</p>' : '') + (x.type === 'trans' && mine ? cargoLine(x) : '')""")
u.rep("""            (x.ox >= 0 ? '' : '<button class="act" type="button" data-a="wait"><b>대기</b></button>') +      // v0.27: 움직인 뒤에는 누를 것이 없다""",
      """            (x.ox >= 0 ? '' : '<button class="act" type="button" data-a="wait"><b>대기</b></button>') +      // v0.27: 움직인 뒤에는 누를 것이 없다
            (x.type !== 'trans' && (x.gold || 0) > 0 ? '<button class="act" type="button" data-a="war"><b>군자금</b><small>금 ' + fmt(x.gold) + '</small></button>' : '') +      // v0.35(43): 금을 실은 부대만""")
u.rep("""      wait: function () { var x = UMAP[u.id]; if (x) unitWait(x); clearSel(); afterAction(); },""",
      """      wait: function () { var x = UMAP[u.id]; if (x) unitWait(x); clearSel(); afterAction(); },
      war: function () { var x = selUnit(); if (x && !UI.busy) flowWar(x); },""")
u.rep("""/* ---------- 보급(v0.11): 수송대 t → 옆의 아군 부대 u ---------- */""",
      """/* ---------- v0.35(43) 군자금: 단추 하나에서 넷 — 진 · 망루 · 독려 · 징발 ---------- */
function flowWar(u) {
  var KS = [['camp', '진', '이 칸에 친다'], ['tower', '망루', '옆의 빈 땅에 세운다'], ['cheer', '독려', '금을 풀어 기력을 올린다'], ['forage', '징발', '금으로 병량을 산다']];
  function fxTxt(k) {
    if (k === 'camp') return '안에 든 우리 부대: 받는 피해 −' + Math.round((1 - WAR_K.campDef) * 100) + '% · 차례마다 기력 +' + WAR_K.campMorale;
    if (k === 'tower') return '차례마다 ' + WAR_K.towerRange + '칸 안의 적 하나를 쏜다(−' + WAR_K.towerDmg[0] + ' ~ ' + WAR_K.towerDmg[1] + ') · 길을 막는다';
    if (k === 'cheer') return '기력 +' + WAR_K.cheerM + ' (지금 ' + u.morale + ')';
    return '병량 +' + fmt(WAR_K.forage * WAR_K.forageK) + ' (' + days(foodDays(WAR_K.forage * WAR_K.forageK, u, u.troops)) + '치)';
  }
  showDialog({
    render: function () {
      var h = dlgHead('군자금 — ' + uName(u)) + '<div class="dlg-b"><p class="note">실은 금 <b>' + fmt(u.gold || 0) + '</b> · 진과 망루는 그 턴의 행동을 마칩니다(적이 부술 수 있습니다). 독려와 징발은 턴에 한 번씩, 행동을 쓰지 않습니다.</p><div class="rows warl">';
      KS.forEach(function (k) {
        var why = warErr(u, k[0]);
        h += '<button class="row' + (why ? ' dim' : '') + '" type="button" data-a="w" data-v="' + k[0] + '"><span class="mid"><span class="nm">' + k[1] + ' <small>' + k[2] + '</small></span><span class="ds">' + fxTxt(k[0]) + '</span>' + (why ? '<span class="ds bad">' + why + '</span>' : '') + '</span><span class="rt">' + (why ? '' : '<b class="hi">') + '금 ' + WAR_K[k[0]] + (why ? '' : '</b>') + '</span></button>';
      });
      return h + '</div></div>';
    },
    on: { w: function (el) {
      var k = el.getAttribute('data-v'), x = UMAP[u.id]; if (!x) return closeDialog();
      var r = cmdWar(x, k); if (!r.ok) return toast(r.msg);
      sfx(k === 'cheer' ? 'shout' : (k === 'forage' ? 'coin' : 'hammer'));
      if (k === 'camp' || k === 'tower') { closeDialog(); syncScene(); flashHex(r.c, r.r, '#8a5a12'); toast(uName(x) + (k === 'camp' ? ' — 진을 쳤습니다' : ' — 망루를 세웠습니다') + ' (금 −' + r.cost + ')', 2600); clearSel(); afterAction(); return; }
      if (k === 'cheer') { floatText(x.c, x.r, '기력 +' + r.n, '#2f6b4f', 0, true); toast('군사를 독려했습니다 — 기력 +' + r.n + ' (금 −' + r.cost + ')', 2200); }
      else { floatText(x.c, x.r, '병량 +' + fmt(r.n), '#8a5a12', 0, true); toast('현지에서 병량을 사들였습니다 — 병량 +' + fmt(r.n) + ' (금 −' + r.cost + ')', 2200); }
      refreshDialog(); refreshSheet(); saveGame();
    } }
  });
}
/* ---------- 보급(v0.11): 수송대 t → 옆의 아군 부대 u ---------- */""")
# ---- 출진 창: 군자금 한 줄 ----
u.rep("  var st = { step: 1, type: 'sword', ids: [], troops: 0, turns: DEPLOY_FOOD[1], auto: true, at: null }, D, EX;", "  var st = { step: 1, type: 'sword', ids: [], troops: 0, turns: DEPLOY_FOOD[1], auto: true, at: null, gold: 0 }, D, EX;      // gold(v0.35): 군자금")
u.rep("""      h += '</div><p class="note" id="dpN">' + foodNote() + '</p>';
      return h + '</div><div class="dlg-f dp2">""",
      """      h += '</div><p class="note" id="dpN">' + foodNote() + '</p>';
      var gMax = Math.min(2000, Math.floor(b.gold / 100) * 100); st.gold = Math.min(st.gold || 0, gMax);      // v0.35(43): 군자금 — 들판에서 진 · 망루 · 독려 · 징발에 쓴다. 성에 들어가면 그 성의 금이 된다
      if (gMax >= 100) h += '<div class="fld gfl"><label><span>군자금 <small>성의 금 ' + fmt(b.gold) + ' · 들판에서 진 · 망루 · 독려 · 징발</small></span><b id="dpG">' + fmt(st.gold) + '</b></label><input type="range" min="0" max="' + gMax + '" step="100" value="' + st.gold + '" data-i="gold"></div>';
      return h + '</div><div class="dlg-f dp2">""")
u.rep("    var r = cmdDeploy(b, { type: st.type, ids: st.ids, troops: st.troops, food: food(), at: st.at || undefined });", "    var r = cmdDeploy(b, { type: st.type, ids: st.ids, troops: st.troops, food: food(), gold: st.gold || 0, at: st.at || undefined });")
u.rep("""      fmax: function () { if (canT() < 1) return toast(foodBad(), 3400); st.turns = -1; st.low = ''; refreshDialog(); },
      atauto: function () { EX.auto(); },""",
      """      fmax: function () { if (canT() < 1) return toast(foodBad(), 3400); st.turns = -1; st.low = ''; refreshDialog(); },
      gold: function (el) { st.gold = +el.value; var gv = $('dpG'); if (gv) gv.textContent = fmt(st.gold); },
      atauto: function () { EX.auto(); },""")
# ---- 이동: 불길을 지난 칸 · 남의 진 ----
u.rep("""    else if (res.dead) { toast('불길 속에서 부대가 흩어졌습니다'); clearSel(); }
    else {
      if (res.burn) { floatText(c, r, '-' + fmt(res.burn), '#b5332a'); sfx('fire'); }""",
      """    else if (res.dead) { toast('불길 속에서 부대가 흩어졌습니다'); clearSel(); }
    else {
      if (res.burn || res.burnM) {                                   // v0.35(44): 지나온 불 칸이 번쩍이고, 입은 피해를 적는다 — 이동을 취소하면 되돌아온다
        (res.hot || []).forEach(function (hk) { var hc = hk % W; flashHex(hc, (hk - hc) / W, '#c8551f'); });
        floatText(c, r, '-' + fmt(res.burn), '#b5332a'); if (res.burnM) floatText(c, r, '기력 -' + res.burnM, '#2f4f6f', 240, false, 26); sfx('fire');
        toast('불길을 지났습니다 — 병력 −' + fmt(res.burn) + (res.burnM ? ' · 기력 −' + res.burnM : '') + (u.ox >= 0 ? ' (이동을 취소하면 되돌아옵니다)' : ''), 2800);
      }
      if (res.razed !== undefined) { toast(facName(res.razed) + '군의 진을 짓밟았습니다', 2200); syncScene(); }""")
# ---- 결과의 글과 소리 ----
u.rep("    if (res.rep) floatText(tc, tr, '연노 -' + fmt(res.rep), C_DMG, 620, false, 26);      // v0.31",
      "    if (res.rep) floatText(tc, tr, '-' + fmt(res.rep), C_DMG, 820, false, 26);      // v0.31 · v0.35(36): '연노' 글자 대신 두 번째 화살 무리가 닿을 때 피해만")
u.rep("    if (res.sup) { floatText(tc, tr, res.sup.who + ' 거듦 -' + fmt(res.sup.dmg), '#7a3b2e', 820, false, 48); flashHex(res.sup.c, res.sup.r, '#7a3b2e'); }",
      "    if (res.sup) { floatText(res.sup.c, res.sup.r, '“' + supLine(res.sup) + '”', C_INK, 380, true, -30); floatText(tc, tr, '-' + fmt(res.sup.dmg), '#7a3b2e', 980, false, 48); }      // v0.35(30): 거드는 부대의 한마디 → 실제로 친 뒤에 피해")
u.rep("""    if (shot) sfx(res.fail ? 'arrowfail' :""", """    if (far && res.atype === 'ram') sfx(res.tk === 'base' || res.tk === 'work' ? 'stonewall' : 'stonehit');      // v0.35(37): 벽력거의 돌
    else if (shot) sfx(res.fail ? 'arrowfail' :""")
u.rep("(res.crit ? 'big' : (res.tk === 'base' || res.tk === 'fac' ? 'siege' : 'hit'))));\n  }\n  if (res.counter) floatText(ac, ar,", "(res.crit ? 'big' : (res.tk === 'base' || res.tk === 'fac' || res.tk === 'work' ? 'siege' : 'hit'))));\n  }\n  if (res.counter) floatText(ac, ar,")
u.rep("""      floatText(res.c, res.r, res.ploy + '!', res.ploy === '화계' ? '#c8551f' : C_PLOY, 0, true, -34);""",
      """      floatText(res.c, res.r, res.ploy + '!', res.ploy === '화계' ? '#c8551f' : C_PLOY, 0, true, -34);
      if (res.ploy === '이간' && res.victim) floatText(res.c, res.r, '“네 이놈, 배신하려 했구나!”', C_INK, 200, true, -8);      // v0.35(41): 속은 부대의 한마디""")
u.rep("    if (res.sup) msg += ' · ' + res.sup.label + ' ' + res.sup.who + '의 거듦 -' + fmt(res.sup.dmg);", "    if (res.sup) msg += ' · ' + res.sup.label + ' ' + josa(res.sup.who, '이가') + ' 거들어 -' + fmt(res.sup.dmg);")
u.rep("    if (res.rep) msg += ' · 연노 -' + fmt(res.rep);                  // v0.31", "    if (res.rep) msg += ' · 한 번 더 쏘아 -' + fmt(res.rep);          // v0.31 · v0.35(36)")
u.rep("/* 타격 순간에 띄우는 숫자·글씨와 소리. 피해는 인주색, 전법 이름은 먹, 계략은 쪽빛 */",
      """/* v0.35(30) 곁에서 거드는 부대의 한마디 — 의형제냐 부부냐에 맞춘다(같은 두 사람은 늘 같은 말) */
var SUP_LINES = { '부부': ['곁에는 내가 있습니다!', '내 사람을 건드리지 마라!', '함께 싸우겠습니다!'], '': ['함께 치겠소!', '한날한시에 죽기로 한 사이다 — 돕겠소!', '내 형제를 건드리지 마라!'] };
function supLine(s) { var L = SUP_LINES[s.label] || SUP_LINES['']; return L[(s.id + (s.who ? s.who.length : 0)) % L.length]; }
/* 타격 순간에 띄우는 숫자·글씨와 소리. 피해는 인주색, 전법 이름은 먹, 계략은 쪽빛 */""")
# ---- 재생: 망루가 쏘는 장면 · 걸린 부대가 한 일 ----
u.rep("  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask') return 2;",
      "  if (e.t === 'fallen' || e.t === 'news' || e.t === 'ask') return 2;\n  if (e.t === 'tower') return (e.f === G.player || e.tf === G.player) ? 2 : (nearMine(e.tc, e.tr, 6) ? 1 : 0);      // v0.35(43)\n  if (e.t === 'stat') return e.f === G.player ? 2 : (nearMine(e.c, e.r, 5) ? 1 : 0);                             // v0.35(41)")
u.rep("""  } else if (e.t === 'fallen') {
    setCaption(-1, '<b>' + facName(e.f) + '군 ' + (e.yield ? '항복' : '멸망') + '</b>', 'big', e.f);""",
      """  } else if (e.t === 'tower') {                                      // v0.35(43): 망루가 쏜다
    focusNear(e.tc, e.tr, pg(function () {
      setCaption(e.f, '<b>' + facName(e.f) + '군의 망루</b>가 ' + josa(e.name, '을를') + ' 쏩니다 — 병력 -' + fmt(e.dmg) + (e.dead ? ' · 궤멸!' : ''), e.tf === G.player ? 'hit' : '');
      fxTower(e, pg(function () { pwait(520, cb); }));
    }));
  } else if (e.t === 'stat') {                                       // v0.35(41): 혼란 · 위보에 걸린 부대가 제 차례에 하는 일
    focusNear(e.c, e.r, pg(function () {
      setCaption(e.f, '<b>' + e.n + '</b> — ' + (e.st === 'rumor' ? '위보에 속아 명령을 듣지 않고 물러납니다' : '혼란에 빠져 움직이지 못합니다') + (e.left > 0 ? ' (' + days(e.left) + ' 더)' : ' (다음에는 풀립니다)'), e.f === G.player ? 'hit' : '');
      fxDaze(e); floatText(e.c, e.r, e.st === 'rumor' ? '“뒤가 뚫렸다 한다 — 물러나라!”' : '“어디가 앞이냐!”', '#2f4f6f', 0, true, -30); sfx('wind');
      pwait(1100, cb);
    }));
  } else if (e.t === 'fallen') {
    setCaption(-1, '<b>' + facName(e.f) + '군 ' + (e.yield ? '항복' : '멸망') + '</b>', 'big', e.f);""")
# ---- 재생: 남의 부대가 불길을 지나면 그 피해도 적는다(44) ----
u.rep("""      animMove({ id: e.id }, e.from, e.path, pg(function () { P.ans = []; holdRest(); requestDraw(); pwait(140, cb); }), 0.8 * spdK());""",
      """      animMove({ id: e.id }, e.from, e.path, pg(function () { P.ans = []; holdRest(); requestDraw(); if (e.burn) { floatText(e.c, e.r, '-' + fmt(e.burn), '#b5332a'); sfx('fire'); } pwait(e.burn ? 420 : 140, cb); }), 0.8 * spdK());""")
u.rep("""    P.ans = UI.anims.slice(n0);
  }));
}
function presentEvents(evs, done) {""",
      """    P.ans = UI.anims.slice(n0);
    live.forEach(function (m) { if (m.burn) floatText(m.c, m.r, '-' + fmt(m.burn), '#b5332a', 520); });      // v0.35(44)
  }));
}
function presentEvents(evs, done) {""")
# ---- 발밑의 시설을 치는 단추를 걷는다(24) · 도움말의 충차 · 시설 ----
u.rep("""          var fu = facUnder(x);
          h += '<div class="acts">' + (fu ? '<button class="act' + (justOut(x) ? ' off' : ' pri') + '" type="button" data-a="facunder"><b>시설 파괴</b><small>' + (justOut(x) ? '다음 턴부터' : '발밑의 ' + FAC[fu.b.plots[fu.i].fac.t].name) + '</small></button>' : '') +""",
      """          h += '<div class="acts">' +""")
u.rep("싸움에는 약하니 다른 부대로 지켜 주세요.", "싸움에는 약하지만 v0.35 부터는 쉽게 무너지지 않습니다(부대에게 받는 피해가 창병의 1.2배쯤 · 성의 반격은 절반) — 그래도 다른 부대로 지켜 주세요.")
u.rep("시설이 선 칸도 지나가고 설 수 있습니다. 남의 시설은 옆 칸이나 그 위에서 부술 수 있습니다.", "시설이 선 칸도 지나가고 설 수 있습니다. 부대는 남의 시설을 치지 못합니다(v0.35) — 화계의 불이 태우거나 성이 떨어질 때 부서집니다.")
# ---- 도움말 ----
u.rep("'<h3>외교</h3><p>거점 창의 탭 줄 맨 끝",
      """'<h3>군자금 — 진 · 망루 · 독려 · 징발</h3><p>출진 창 ②의 <b>군자금</b>으로 싸우는 부대도 금을 싣습니다(성에 들어가면 그 성의 금이 됩니다 — 빈털터리 성을 빼앗았을 때 쓸 밑천). 금을 실은 부대의 창에 <b>[군자금]</b> 단추가 생깁니다.</p><ul>' +
  '<li><b>진</b>(금 ' + WAR_K.camp + '): 부대가 선 칸에 칩니다. 안에 든 우리 부대는 받는 피해 −' + Math.round((1 - WAR_K.campDef) * 100) + '%, 차례마다 기력 +' + WAR_K.campMorale + '. 적 부대가 들어서면 사라집니다.</li>' +
  '<li><b>망루</b>(금 ' + WAR_K.tower + ' · 세력마다 ' + WAR_K.towerMax + '개): 옆의 빈 땅에 섭니다(가장 가까운 적 쪽). 차례마다 ' + WAR_K.towerRange + '칸 안의 적 부대 하나를 쏘고(−' + WAR_K.towerDmg[0] + ' ~ ' + WAR_K.towerDmg[1] + '), 그 칸은 누구도 지나지 못합니다. 내구 ' + WAR_K.towerHp + ' — 적이 쳐서 부숩니다(반격 없음).</li>' +
  '<li><b>독려</b>(금 ' + WAR_K.cheer + '): 기력 +' + WAR_K.cheerM + '. <b>징발</b>(금 ' + WAR_K.forage + '): 병량 +' + (WAR_K.forage * WAR_K.forageK) + '. 턴에 한 번씩이고 행동을 쓰지 않습니다.</li></ul>' +
  '<p>진과 망루를 지으면 그 부대는 그 턴의 행동을 마칩니다. <b>성의 시설은 부대가 칠 수 없습니다</b>(v0.35 — 불이 태우는 것과 성이 떨어질 때 부서지는 것은 그대로).</p>' +
  '<h3>불길과 큰 산</h3><p><b>불 칸을 지나가면</b> 칸마다 병력 −' + FIRE_K.pass + ' · 기력 −' + FIRE_K.passM + ', 불 칸에 멈추면 −' + FIRE_K.stop + '(차례를 마칠 때까지 머물면 전처럼 −250 ~ 400). 이 피해로는 전멸하지 않고, <b>이동을 취소하면 되돌아옵니다</b>. 화신은 다치지 않습니다. <b>노병은 큰 산 너머를 쏘지 못합니다</b>(두 칸 사이가 모두 산일 때) — 벽력거와 계략은 넘어갑니다.</p>' +
  '<h3>외교</h3><p>거점 창의 탭 줄 맨 끝""")
u.save()

s = F('src/style.css')
s.rep(".smap-l .sm-tip { flex: 1 1 100%; color: var(--ink-2); font-weight: 700; }",
      ".smap-l .sm-tip { flex: 1 1 100%; color: var(--ink-2); font-weight: 700; }\n/* v0.35(43) 군자금 */\n.fld.gfl { margin-top: 8px; } .fld.gfl label small { color: var(--dim); font-weight: 500; margin-left: 4px; }\n.rows.warl .row .ds.bad { color: var(--seal); } .note.campn { margin: 6px 0 0; }")
s.save()
print('s4 ok')
