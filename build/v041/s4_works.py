# -*- coding: utf-8 -*-
"""v0.41 진 · 망루(67 ~ 70 · 73 · 75 · 77 · 78) · 증축의 그림(85)
   67  성(거점)에서 baseGap 칸 안에는 짓지 못한다. 짓는 데 날이 걸린다 — 부대에서 가장 높은 지력으로 정하고(build), 축성이 있으면 바로 선다. 공사는 우리 부대가 한 칸 안에 있을 때만 나아간다.
   68 ~ 70  시설처럼: 진도 내구를 갖고 맞아서 부서진다. 남의 진에는 들어설 수 없다(전에는 밟으면 사라졌다). 짓는 중에는 공사장 그림이고 아무 일도 하지 않는다.
   73  누르면 시설을 누른 것처럼 창이 뜬다(주인 · 내구 · 하는 일 · 허물기).
   75  망루는 사거리 안의 적 부대를 모두 쏜다. 개수의 한도를 없애고, 망루끼리 towerGap 칸을 띄운다.
   77  돌려 보기: 진 · 망루의 그림은 짓는 장면이 나올 때 나타난다.   78  세력이 멸망(항복)하면 그 자리에서 사라진다.
   85  레벨을 올리는 동안 시설 그림 위에 비계와 깃발이 선다. 건설 화면의 이름표에 '증축 · N일'."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js'); c = F('src/core.js'); a = F('src/ai.js'); u = F('src/ui_panels.js'); g = F('src/ui3d.js'); s = F('src/style.css')

# ---------------------------------------------------------------- 값
d.rep("towerHp 망루의 내구 · towerRange 쏘는 거리 · towerDmg 한 번의 피해 · towerMax 세력마다 · towerPath", "towerHp · campHp 내구 · towerRange 쏘는 거리(안의 적을 모두) · towerDmg 한 부대에 한 번의 피해 · baseGap 성에서 이만큼 떨어져야 · towerGap 제 망루끼리 · build [지력, 턴] 위에서부터 맞는 것(축성은 0) · siteHp 짓는 중의 내구(다 지었을 때의 몫) · towerPath")
d.rep("campDef: 0.85, campMorale: 8, towerHp: 600, towerRange: 2, towerDmg: [140, 220], towerMax: 5, towerPath: 40 };", "campDef: 0.85, campMorale: 8, campHp: 400, towerHp: 600, towerRange: 2, towerDmg: [140, 220], baseGap: 3, towerGap: 4, build: [[90, 0], [75, 1], [60, 2], [0, 3]], siteHp: 0.4, towerPath: 40 };")
d.rep("campP 성을 치기 전에 진을 칠 확률(%) · campDur 성의 내구가 이 비율보다 많이 남았을 때만\n", "campP 지키러 나간 부대가 진을 칠 확률(%) · siteMax 이보다 오래 걸리는 공사는 벌이지 않는다(턴) · cheer 성을 칠 때 기력이 이 아래면 독려한다(v0.41)\n")
d.rep("towerNear 적 부대가 이 칸 안에 있을 때 · towerGap 제 망루와 이만큼은 떨어져서 · tidyCamp", "towerNear 적 부대가 이 칸 안에 있을 때 · tidyCamp")
d.rep("campP: 70, campDur: 0.4, towerP: 60, towerNear: 4, towerGap: 3, tidyCamp: 3,", "campP: 70, siteMax: 1, cheer: 45, towerP: 60, towerNear: 4, tidyCamp: 3,")

# ---------------------------------------------------------------- 규칙(core)
c.rep("""     진(camp)   부대가 선 칸에 친다. 그 세력의 부대가 안에 있으면 받는 피해 ×campDef, 차례마다 기력 +campMorale. 적 부대가 들어서면 사라진다. 지은 부대는 그 턴의 행동을 마친다
     망루(tower) 옆의 빈 땅에 세운다(가장 가까운 적 쪽). 차례마다 towerRange 칸 안의 적 부대 하나(가장 가까운 — 같으면 병력이 적은)를 쏜다. 길을 막고, 적이 쳐서 부순다(내구 towerHp)
""", """     진(camp)   부대가 선 칸에 친다. 그 세력의 부대가 안에 있으면 받는 피해 ×campDef, 차례마다 기력 +campMorale. 남의 부대는 들어서지 못하고, 쳐서 부순다(내구 campHp). 지은 부대는 그 턴의 행동을 마친다
     망루(tower) 옆의 빈 땅에 세운다(가장 가까운 적 쪽). 차례마다 towerRange 칸 안의 적 부대를 모두 쏜다. 누구도 지나지 못하고, 적이 쳐서 부순다(내구 towerHp)
     v0.41: 둘 다 성에서 baseGap 칸은 떨어져야 하고(망루끼리는 towerGap), 짓는 데 날이 걸린다(workNeed) — w.left = 남은 턴. 공사는 제 부대가 한 칸 안에 있는 턴에만 나아간다(workTick)
""")
c.rep("G.works = [{ id, t: 'camp' | 'tower', f, c, r, hp, born }] */", "G.works = [{ id, t: 'camp' | 'tower', f, c, r, hp, born, left }] */")
c.rep("function campOf(u) { var w = WAT[K(u.c, u.r)]; return w && w.t === 'camp' && w.f === u.f ? w : null; }", """function campOf(u) { var w = WAT[K(u.c, u.r)]; return w && w.t === 'camp' && w.f === u.f && !(w.left > 0) ? w : null; }      // 짓는 중인 진은 아직 진이 아니다
function workFull(t) { return t === 'tower' ? WAR_K.towerHp : WAR_K.campHp; }
function workShut(k, f) { var w = WAT[k]; return !!w && (w.t === 'tower' || (w.f !== f && !pactOn(f, w.f))); }      // 그 칸을 지날 수 없는가: 망루는 누구도, 진은 남(협정을 맺지 않은)만
/* 이 부대가 지으면 며칠(턴): 축성이면 바로. 아니면 부대에서 가장 높은 지력으로 — 90 이상은 바로, 75 이상 10일, 60 이상 20일, 그 아래 30일 */
function workNeed(u) { if (uHas(u, '축성')) return 0; var q = uInt(u); for (var i = 0; i < WAR_K.build.length; i++) if (q >= WAR_K.build[i][0]) return WAR_K.build[i][1]; return 3; }
function workBaseGap(c, r) { for (var i = 0; i < G.bases.length; i++) if (hdist(c, r, G.bases[i].c, G.bases[i].r) < WAR_K.baseGap) return G.bases[i]; return null; }      // 너무 가까운 성(없으면 null)""")
c.rep("""function workAdd(t, f, c, r) {
""", """function workAdd(t, f, c, r, left) {
""")
c.rep("hp: t === 'tower' ? WAR_K.towerHp : 0, born: G.turn };", "hp: Math.round(workFull(t) * (left > 0 ? WAR_K.siteHp : 1)), born: G.turn };\n  if (left > 0) w.left = left;")
c.rep("function worksOf(f, t) {", """/* 세력 f 의 차례가 시작될 때: 제 부대가 한 칸 안에서 지키는 공사가 하루치(한 턴) 나아간다. 다 되면 내구가 차고 제 일을 시작한다 */
function workTick(f) {
  worksOf(f).forEach(function (w) {
    if (!(w.left > 0)) return;
    var by = null; for (var i = 0; i < G.units.length && !by; i++) { var x = G.units[i]; if (x.f === f && hdist(x.c, x.r, w.c, w.r) <= 1) by = x; }
    if (!by) return;
    w.left--;
    if (w.left > 0) return;
    delete w.left; w.hp = Math.min(workFull(w.t), w.hp + Math.round(workFull(w.t) * (1 - WAR_K.siteHp)));
    if (f === G.player && !G.aiOnly) { logMsg(josa(workName(w), '이가') + ' 완성되었다', w.c, w.r, f, 1); ev({ t: 'work', id: w.id, f: f, kind: w.t, c: w.c, r: w.r, n: uName(by), fin: 1 }); }
  });
}
function worksClear(f) { if (!G.works) return; worksOf(f).forEach(workRemove); }      // v0.41(78): 세력이 무너진 그 자리에서
/* 내 진 · 망루를 허문다(돌려받는 금은 없다) */
function cmdWorkDrop(id) {
  var w = (G.works || []).filter(function (x) { return x.id === id; })[0]; if (!w || w.f !== G.player) return ERR('내 진 · 망루가 아닙니다');
  workRemove(w); logMsg(josa(workName(w), '을를') + ' 허묾', w.c, w.r, w.f, 1); return { ok: true, w: w };
}
function worksOf(f, t) {""")
c.rep("/* 망루를 세울 자리: 옆의 빈 땅(산 · 물 · 거점 · 시설 터 · 부대 · 다른 진 · 망루가 없는 칸, 거점 바로 옆은 안 된다) 가운데 가장 가까운 적(부대 · 거점) 쪽 */", "/* 망루를 세울 자리: 옆의 빈 땅(산 · 물 · 거점 · 시설 터 · 부대 · 다른 진 · 망루가 없는 칸) 가운데 가장 가까운 적(부대 · 거점) 쪽. v0.41: 성에서 baseGap 칸, 제 망루에서 towerGap 칸은 떨어져야 한다 */")
c.rep("  var ns = nbrs(u.c, u.r), best = null, bd = 1e9, foes = [];\n", "  var ns = nbrs(u.c, u.r), best = null, bd = 1e9, foes = [], mine = worksOf(u.f, 'tower');\n")
c.rep("    var nb = false; nbrs(c, r).forEach(function (q) { if (BAT[K(q[0], q[1])] !== undefined) nb = true; }); if (nb) continue;\n", "    if (workBaseGap(c, r) || mine.some(function (w) { return hdist(c, r, w.c, w.r) < WAR_K.towerGap; })) continue;\n")
c.rep("""terr(u.c, u.r) === 'w' || PAT[k] || BAT[k] !== undefined) return '여기에는 진을 칠 수 없습니다'; }
    else { if (worksOf(u.f, 'tower').length >= WAR_K.towerMax) return '망루는 ' + WAR_K.towerMax + '개까지 세울 수 있습니다'; if (!towerSpot(u)) return '옆에 망루를 세울 빈 땅이 없습니다'; }""",
"""terr(u.c, u.r) === 'w' || PAT[k] || BAT[k] !== undefined) return '여기에는 진을 칠 수 없습니다'; var gb = workBaseGap(u.c, u.r); if (gb) return gb.n + '에 너무 가깝습니다 — 성에서 ' + WAR_K.baseGap + '칸은 떨어져야 합니다'; }
    else if (!towerSpot(u)) {                                       // 까닭을 가려 말한다
      var gt = workBaseGap(u.c, u.r); if (gt && hdist(u.c, u.r, gt.c, gt.r) < WAR_K.baseGap - 1) return gt.n + '에 너무 가깝습니다 — 성에서 ' + WAR_K.baseGap + '칸은 떨어져야 합니다';
      if (worksOf(u.f, 'tower').some(function (w) { return hdist(u.c, u.r, w.c, w.r) < WAR_K.towerGap; })) return '우리 망루가 가깝습니다 — 망루끼리는 ' + WAR_K.towerGap + '칸을 띄웁니다';
      return '옆에 망루를 세울 자리가 없습니다(성에서 ' + WAR_K.baseGap + '칸 · 빈 땅)';
    }""")
c.rep("""  if (kind === 'camp') { workAdd('camp', u.f, u.c, u.r); u.done = true; u.ox = -1; if (u.f === G.player) logMsg(uName(u) + ' — 진을 침 (금 −' + WAR_K.camp + ')', u.c, u.r, u.f, 1); }
  else if (kind === 'tower') { var sp = towerSpot(u); workAdd('tower', u.f, sp[0], sp[1]); res.c = sp[0]; res.r = sp[1]; u.done = true; u.ox = -1; if (u.f === G.player) logMsg(uName(u) + ' — 망루를 세움 (금 −' + WAR_K.tower + ')', sp[0], sp[1], u.f, 1); }""",
"""  if (kind === 'camp' || kind === 'tower') {
    var sp = kind === 'tower' ? towerSpot(u) : [u.c, u.r]; res.left = workNeed(u); res.c = sp[0]; res.r = sp[1];
    res.id = workAdd(kind, u.f, sp[0], sp[1], res.left).id; u.done = true; u.ox = -1;
    if (u.f === G.player) logMsg(uName(u) + ' — ' + (kind === 'camp' ? (res.left ? '진을 치기 시작' : '진을 침') : (res.left ? '망루를 세우기 시작' : '망루를 세움')) + ' (금 −' + WAR_K[kind] + (res.left ? ' · ' + res.left * 10 + '일' : '') + ')', sp[0], sp[1], u.f, 1);
  }""")
# 밀려 들어가기 · 따라 들어가기 · 성문 앞: 망루만 막던 곳을 남의 진도 막는다
c.rep("  if (UAT[k] || BAT[k] !== undefined || towerAt(k)) return false;", "  if (UAT[k] || BAT[k] !== undefined || workShut(k, u.f)) return false;      // v0.41: 남의 진으로도 밀려 들어가지 않는다")
c.rep("        if (tac.follow) placeUnit(u, pc, pr);", "        if (tac.follow && !workShut(K(pc, pr), u.f)) placeUnit(u, pc, pr);      // v0.41: 적이 제 진 안에 있었으면 따라 들어가지 못한다")
c.rep("|| UAT[k] || BAT[k] !== undefined || towerAt(k)) continue;", "|| UAT[k] || BAT[k] !== undefined || workShut(k, b.owner)) continue;")
c.rep("    if (UAT[k] || BAT[k] !== undefined) continue;\n    var pf = PAT[k], onFac =", "    if (UAT[k] || BAT[k] !== undefined || workShut(k, b.owner)) continue;\n    var pf = PAT[k], onFac =")
# 망루: 사거리 안의 적을 모두
i = c.s.index("/* 세력 f 의 차례가 시작될 때: 무너진 세력의 진 · 망루를 걷고, f 의 망루가 쏜다 */"); j = c.s.index("/* v0.35(45): 두 칸 떨어진 곳을 쏠 때")
c.s = c.s[:i] + """/* 세력 f 의 차례가 시작될 때: f 의 망루마다 사거리 안의 적 부대를 모두 쏜다(v0.41 — 전에는 가장 가까운 하나) */
function towersFire(f) {
  if (!G.works || !G.works.length) return;
  G.works.slice().forEach(function (w) { if (!G.factions[w.f] || !G.factions[w.f].alive) workRemove(w); });      // 옛 저장에 남은, 이미 무너진 세력의 것
  worksOf(f, 'tower').forEach(function (w) {
    if (w.left > 0) return;
    var L = G.units.filter(function (x) { return x.f !== f && !pactOn(f, x.f) && hdist(w.c, w.r, x.c, x.r) <= WAR_K.towerRange; });
    L.sort(function (x, y) { return hdist(w.c, w.r, x.c, x.r) - hdist(w.c, w.r, y.c, y.r) || x.troops - y.troops || x.id - y.id; });
    var hits = [], tfs = {};
    L.forEach(function (x) {
      if (!UMAP[x.id]) return;
      var dmg = ri(WAR_K.towerDmg[0], WAR_K.towerDmg[1]), h = { tf: x.f, tc: x.c, tr: x.r, tid: x.id, dmg: dmg, name: uName(x) };
      h.dead = !!hurtUnit(x, dmg, f, null); hits.push(h); tfs[h.tf] = 1;
      if (f === G.player || h.tf === G.player) logMsg(facName(f) + '군의 망루가 ' + josa(h.name, '을를') + ' 쏨 (병력 -' + nf(dmg) + ')' + (h.dead ? ' — 궤멸' : ''), h.tc, h.tr, h.tf === G.player ? h.tf : f, 1);
    });
    if (!hits.length) return;
    var h0 = hits.filter(function (h) { return h.tf === G.player; })[0] || hits[0];      // 화면은 내 부대가 맞은 것을 앞에
    ev({ t: 'tower', f: f, tf: h0.tf, c: w.c, r: w.r, tc: h0.tc, tr: h0.tr, tid: h0.tid, dmg: h0.dmg, dead: h0.dead, name: h0.name, hits: hits });
  });
}
""" + c.s[j:]
c.rep("  towersFire(f);                                                    // v0.35(43)\n", "  workTick(f);                                                      // v0.41(67): 진 · 망루의 공사\n  towersFire(f);                                                    // v0.35(43)\n")
c.rep("  if (WAT[k] && WAT[k].t === 'tower') return 99;                    // v0.35(43): 망루가 선 칸은 누구도 지나지 못한다", "  if (WAT[k] && workShut(k, u.f)) return 99;                        // v0.35(43): 망루가 선 칸은 누구도 지나지 못한다 · v0.41: 남의 진도 쳐서 부수기 전에는")
c.rep("      if (WAT[nk] && WAT[nk].t === 'tower') mc += WAR_K.towerPath;      // v0.35(43): 망루 —", "      if (WAT[nk] && workShut(nk, u.f)) mc += WAR_K.towerPath;      // v0.35(43): 망루(v0.41: 남의 진도) —")
c.rep("""  var w0 = WAT[k];                                                  // v0.35(43): 남의 진에 들어서면 그 진은 사라진다(되돌릴 수 없다)
  if (w0 && w0.t === 'camp' && w0.f !== u.f) { workRemove(w0); res.razed = w0.f; u.ox = -1; logMsg(uName(u) + ' — ' + facName(w0.f) + '군의 진을 짓밟음', c, r, w0.f === G.player ? w0.f : u.f, 1); }
""", "")
c.rep("    if (wk && wk.t === 'tower') { if (wk.f !== u.f && !pactOn(u.f, wk.f)) out.push({ kind: 'work', w: wk, c: c, r: r, d: d }); continue; }      // v0.35(43): 남의 망루", "    if (wk && (wk.t === 'tower' || !ou)) { if (wk.f !== u.f && !pactOn(u.f, wk.f)) out.push({ kind: 'work', w: wk, c: c, r: r, d: d }); continue; }      // v0.35(43): 남의 망루 · v0.41: 빈 진도(안에 부대가 있으면 그 부대를 친다)")
c.rep("  if (t.kind === 'work') {                                          // v0.35(43): 망루를 친다(반격 없음 · 충차는 두 배)", "  if (t.kind === 'work') {                                          // v0.35(43): 망루(v0.41: 진도)를 친다(반격 없음 · 충차는 두 배)")
c.rep("logMsg(facName(wk.f) + '군의 망루가 무너짐 — ' + uName(u),", "logMsg(facName(wk.f) + '군의 ' + josa(workName(wk), '이가') + ' 무너짐 — ' + uName(u),")
c.rep("  F.alive = false;\n", "  F.alive = false; worksClear(f);                                    // v0.41(78): 진 · 망루도 그 자리에서 사라진다\n")
c.rep("  T.alive = false; T.adv = -1;\n", "  T.alive = false; T.adv = -1; worksClear(t);\n")

# ---------------------------------------------------------------- AI
i = a.s.index("/* 성을 치기 전에 진을 친다(나간 뒤 한 번)"); j = a.s.index("/* 이번 턴에 칠 것이 없을 때:")
a.s = a.s[:i] + """/* v0.41: 성 가까이에는 진을 칠 수 없다(전에는 성을 치기 전에 그 앞에 진을 쳤다) — 성을 치는 부대는 싣고 온 군자금으로, 기력이 떨어지면 독려한다(행동을 쓰지 않는다) */
function aiCheerSiege(u) { if (AISCOPE || u.corps || u.morale >= AI_WAR.cheer || warErr(u, 'cheer')) return false; return !!cmdWar(u, 'cheer').ok; }
/* 내가 벌인 공사가 곁(한 칸)에 있으면 끝날 때까지 지킨다 — 떠나면 공사가 멈춘다. 적이 닿으면 싸우는 것이 먼저다(그 뒤에 부른다) */
function aiSiteStay(u) { if (AISCOPE || u.corps) return false; return worksOf(u.f).some(function (w) { return w.left > 0 && hdist(u.c, u.r, w.c, w.r) <= 1; }); }
""" + a.s[j:]
a.rep("  if (gold >= WAR_K.tower && !warErr(u, 'tower') && !worksOf(f, 'tower').some(function (w) { return hdist(w.c, w.r, u.c, u.r) <= AI_WAR.towerGap; })) {", "  if (workNeed(u) > AI_WAR.siteMax + (mode === 'defend' ? 1 : 0)) return false;      // v0.41: 오래 걸리는 공사는 벌이지 않는다(지키는 부대는 한 턴 더 참는다)\n  if (gold >= WAR_K.tower && !warErr(u, 'tower')) {")
a.rep("  ev({ t: 'work', f: u.f, kind: kind, c: c, r: r, n: uLeader(u).n + '대' });", "  ev({ t: 'work', id: res.id, f: u.f, kind: kind, c: c, r: r, n: uLeader(u).n + '대', left: res.left || 0 });")
a.rep("(kind === 'tower' ? '망루를 세움' : '진을 침'), c, r, G.player, 1);", "(kind === 'tower' ? (res.left ? '망루를 세우기 시작' : '망루를 세움') : (res.left ? '진을 치기 시작' : '진을 침')), c, r, G.player, 1);")
a.rep("      if (aiCampSiege(u, best.b)) return;                             // v0.38(54): 오래 칠 성 앞에서는 먼저 진을 친다(한 번)\n", "      aiCheerSiege(u);                                                // v0.41\n")
a.rep("  // 2) 목표로 이동\n", "  if (!onFire && aiSiteStay(u)) { unitWait(u); return; }                // v0.41(67): 벌여 둔 공사를 지킨다\n  // 2) 목표로 이동\n")

# ---------------------------------------------------------------- 화면(규칙의 말)
u.rep("    if (wkT && wkT.t === 'tower' && wkT.f !== G.player) t = { kind: 'work', w: wkT, c: c, r: r };      // v0.35(43): 남의 망루", "    if (wkT && wkT.f !== G.player && (wkT.t === 'tower' || !u)) t = { kind: 'work', w: wkT, c: c, r: r };      // v0.35(43): 남의 망루 · v0.41: 빈 진")
u.rep("toast('망루 — 닿지 않습니다. 옆 칸(노병은 두 칸)에서 칩니다', 2400); return; }", "showWork(wkT); return; }      // v0.41: 닿지 않으면 그 진 · 망루의 창")
i = u.s.index("  var wk1 = workAt(c, r);                                            // v0.35(43): 진 · 망루를 누르면 한 줄로 알린다"); j = u.s.index("  if (u) { selectUnit(u); return; }", i)
u.s = u.s[:i] + """  var wk1 = workAt(c, r);                                            // v0.41(73): 진 · 망루를 누르면 시설을 누른 것처럼 창이 뜬다(전에는 알림 한 줄)
  if (wk1 && !u) { if (su) { refreshSheet(); requestDraw(); } showWork(wk1); return; }
""" + u.s[j:]
u.rep("""    return [{ kind: 'attack', label: '망루 공격',""", """    return [{ kind: 'attack', label: workName(t.w) + ' 공격',""")
u.rep("(t.kind === 'work' ? facName(t.w.f) + '군의 망루 · 내구 ' + fmt(t.w.hp) :", "(t.kind === 'work' ? facName(t.w.f) + '군의 ' + workName(t.w) + (t.w.left > 0 ? '(짓는 중)' : '') + ' · 내구 ' + fmt(t.w.hp) :")
u.rep("    if (k === 'tower') return '차례마다 ' + WAR_K.towerRange + '칸 안의 적 하나를 쏜다(−' + WAR_K.towerDmg[0] + ' ~ ' + WAR_K.towerDmg[1] + ') · 길을 막는다';", "    if (k === 'tower') return WAR_K.towerRange + '칸 안의 적 모두 −' + WAR_K.towerDmg[0] + ' ~ ' + WAR_K.towerDmg[1] + ' · 길을 막는다';")
u.rep("""      var h = dlgHead('군자금 — ' + uName(u)) + '<div class="dlg-b"><p class="note">실은 금 <b>' + fmt(u.gold || 0) + '</b> · 진과 망루는 그 턴의 행동을 마칩니다(적이 부술 수 있습니다). 독려와 징발은 턴에 한 번씩, 행동을 쓰지 않습니다.</p><div class="rows warl">';""",
"""      var nd = workNeed(u), h = dlgHead('군자금 — ' + uName(u)) + '<div class="dlg-b"><p class="note">실은 금 <b>' + fmt(u.gold || 0) + '</b> · 진과 망루는 이 부대가 지으면 <b>' + (nd ? days(nd) : '바로') + '</b>' + (nd ? ' 걸립니다(지력 ' + uInt(u) + ')' : ' 섭니다(' + (uHas(u, '축성') ? '축성' : '지력 ' + uInt(u)) + ')') + ' · 성에서 ' + WAR_K.baseGap + '칸 밖 · 그 턴의 행동을 마칩니다. 독려와 징발은 턴에 한 번씩, 행동을 쓰지 않습니다.</p><div class="rows warl">';""")
u.rep("toast(uName(x) + (k === 'camp' ? ' — 진을 쳤습니다' : ' — 망루를 세웠습니다') + ' (금 −' + r.cost + ')', 2600);", "toast(uName(x) + (k === 'camp' ? (r.left ? ' — 진을 치기 시작했습니다' : ' — 진을 쳤습니다') : (r.left ? ' — 망루를 세우기 시작했습니다' : ' — 망루를 세웠습니다')) + (r.left ? ' · ' + days(r.left) + ' · 부대가 곁을 지켜야 나아갑니다' : '') + ' (금 −' + r.cost + ')', r.left ? 3400 : 2600);")
# 진 · 망루의 창
u.rep("""function flowFacility(b, pi) {
""", """/* v0.41(73) 진 · 망루의 창 — 시설의 창과 같은 꼴 */
function showWork(w0) {
  var id = w0.id; sfx('ui');
  function get() { return (G.works || []).filter(function (x) { return x.id === id; })[0]; }
  showDialog({
    see: true,
    render: function () {
      var w = get(); if (!w) return dlgHead('사라진 자리') + '<div class="dlg-b"></div>';
      var own = w.f === G.player, full = workFull(w.t), site = w.left > 0, by = site && G.units.some(function (x) { return x.f === w.f && hdist(x.c, x.r, w.c, w.r) <= 1; });
      var im = site ? siteUrl(w.t) : '', near = nearestCity(w.c, w.r);
      var fx = w.t === 'tower' ? '차례마다 ' + WAR_K.towerRange + '칸 안의 적 부대를 모두 쏩니다 — 부대마다 −' + WAR_K.towerDmg[0] + ' ~ ' + WAR_K.towerDmg[1] : '안에 든 ' + facName(w.f) + '군 부대 — 받는 피해 −' + Math.round((1 - WAR_K.campDef) * 100) + '% · 차례마다 기력 +' + WAR_K.campMorale;
      return dlgHead(workName(w) + ' ' + facChip(w.f)) + '<div class="dlg-b"><div class="card fcd">' + (im ? '<img class="th lg" alt="" src="' + im + '">' : thumb(w.t, 'lg')) + '<p><b class="fcv">' + fx + '</b><span class="fcn">' + (near ? near.n + '에서 ' + hdist(w.c, w.r, near.c, near.r) + '칸' : '') + ' · ' + (w.t === 'tower' ? '누구도 지나지 못합니다' : '남의 부대는 들어서지 못합니다') + '</span></p></div>' +
        '<div class="bar wkb"><span>내구</span><i><u style="width:' + Math.max(2, Math.round(100 * w.hp / full)) + '%"></u></i><b>' + fmt(w.hp) + '<small>/' + fmt(full) + '</small></b></div>' +
        (site ? '<p class="note"><b>짓는 중</b> — ' + days(w.left) + ' 남음 · ' + (by ? '우리 부대가 곁에 있는 턴마다 나아갑니다' : '<b class="bad">곁에 부대가 없어 멈춰 있습니다</b>') + '</p>' : '') +
        (own ? '' : '<p class="note">' + (pactOn(G.player, w.f) ? PACT_NAME[pactOf(G.player, w.f).t] + ' 중 — 칠 수 없습니다' : '옆 칸(노병은 두 칸)에서 쳐서 부술 수 있습니다. 반격은 없습니다') + '</p>') + '</div>' + (own ? '<div class="dlg-f"><div class="pv">돌려받는 금은 없습니다</div><button class="btn" type="button" data-a="drop">' + (site ? '공사 중단' : '허물기') + '</button></div>' : '');
    },
    on: { drop: function (el) {
      if (!el.getAttribute('data-c')) { el.setAttribute('data-c', '1'); el.textContent = '정말?'; el.classList.add('pri'); return; }
      var r = cmdWorkDrop(id); if (!r.ok) return toast(r.msg); closeDialog(); sfx('miss'); toast(josa(workName(r.w), '을를') + ' 허물었습니다'); syncScene(); requestDraw(); afterAction();
    } }
  });
}
function flowFacility(b, pi) {
""")
s.s += """
/* v0.41 진 · 망루의 창: 내구 막대 */
.bar.wkb { grid-template-columns: 34px 1fr 64px; margin: 10px 0 6px; } .bar.wkb small { font-size: 11px; color: var(--dim); font-weight: 600; }
"""
# 돌려 보기
u.rep("""      setCaption(e.f, '<b>' + facName(e.f) + '군의 망루</b>가 ' + josa(e.name, '을를') + ' 쏩니다 — 병력 -' + fmt(e.dmg) + (e.dead ? ' · 궤멸!' : ''), e.tf === G.player ? 'hit' : '');
      fxTower(e, pg(function () { pwait(520, cb); }));""", """      var hs = e.hits || [e], n = hs.length, left = n, dn = hs.filter(function (h) { return h.dead; }).length;      // v0.41(75): 사거리 안의 적을 한꺼번에
      setCaption(e.f, '<b>' + facName(e.f) + '군의 망루</b>가 ' + (n > 1 ? hs.slice(0, 3).map(function (h) { return h.name; }).join(' · ') + (n > 3 ? ' 등' : '') + ' ' + n + '부대를 쏩니다' : josa(e.name, '을를') + ' 쏩니다 — 병력 -' + fmt(e.dmg)) + (dn ? ' · 궤멸!' : ''), e.tf === G.player ? 'hit' : '');
      hs.forEach(function (h, q) { setTimeout(pg(function () { fxTower({ c: e.c, r: e.r, tc: h.tc, tr: h.tr, tid: h.tid, dmg: h.dmg, dead: h.dead }, pg(function () { if (--left === 0) pwait(520, cb); })); }), q * 90); });""")
u.rep("""      setCaption(e.f, '<b>' + facName(e.f) + ' ' + e.n + '</b> — ' + (e.kind === 'tower' ? '망루를 세웁니다' : '진을 칩니다'), '');
      syncScene();""", """      setCaption(e.f, e.fin ? '<b>' + (e.kind === 'tower' ? '망루가' : '진이') + ' 완성되었습니다</b>' : '<b>' + facName(e.f) + ' ' + e.n + '</b> — ' + (e.kind === 'tower' ? '망루를 세웁니다' : '진을 칩니다') + (e.left ? ' (' + days(e.left) + ')' : ''), '');
      workFree(e.id); syncScene();""")
u.rep("""  if (!R3 || !e.cls) return;
  var o;
""", """  if (!R3 || !e.cls) return;
  var o;
  if (e.t === 'work') { workHold(e); return; }                    // v0.41(77): 짓는 장면이 나올 때까지 그림을 숨긴다(다 지은 장면이면 공사장 그대로 둔다)
""")
u.rep("  if (e.t === 'work') return nearMine(e.c, e.r, 6) ? 1 : 0;", "  if (e.t === 'work') return e.f === G.player ? 2 : (nearMine(e.c, e.r, 6) ? 1 : 0);")
# 증축의 이름표
u.rep("var left = p.fac.done ? '' : days(Math.max(1, Math.ceil((p.fac.need - p.fac.prog) / Math.max(1, p.fac.rate)))); facs.push({ i: i, no: lotNo(b, i), c: p.c, r: p.r, n: FAC[p.fac.t].name, done: p.fac.done, left: left }); sig += 'f' + i + p.fac.t + (p.fac.done ? '' : 'c' + left) + ',';",
      "var fj = p.fac.done ? p.fac.up : p.fac, left = fj ? days(Math.max(1, Math.ceil((fj.need - fj.prog) / Math.max(1, fj.rate)))) : ''; facs.push({ i: i, no: lotNo(b, i), c: p.c, r: p.r, n: p.fac.up ? '증축' : FAC[p.fac.t].name, done: !fj, left: left }); sig += 'f' + i + p.fac.t + (fj ? 'c' + left : '') + ',';")

# ---------------------------------------------------------------- 지도(ui3d)
g.rep("  var d, x0 = w, x1 = 0, y0 = h, y1 = 0, k = SITE_INK[st], al = SITE_A[st];", "  var d, x0 = w, x1 = 0, y0 = h, y1 = 0, keep = st === 3, k = keep ? 1 : SITE_INK[st], al = keep ? 1 : SITE_A[st];      // v0.41(85): st 3 = 증축 — 건물 그림은 그대로 두고 비계와 깃발만 얹는다")
g.rep("    var g = 255 - (255 - (p[i] * 0.3", "    if (keep) continue;\n    var g = 255 - (255 - (p[i] * 0.3")
g.rep("      var sk = fc.done ? '' : siteTexKey(fc.t, siteStage(fc)),", "      var sk = fc.done ? (fc.up ? siteTexKey(fc.t, 3) : '') : siteTexKey(fc.t, siteStage(fc)),")
g.rep("fs = fc.t + fc.lv + (fc.done ? 'd' : 'c' + sk) + (onU ? 'u' : '');", "fs = fc.t + fc.lv + (fc.done ? 'd' + sk : 'c' + sk) + (onU ? 'u' : '');")
g.rep("    var wk = wsL[j], wo = R3.works[wk.id], wsig = wk.f + '|' + wk.t + '|' + wk.c + '|' + wk.r;\n    wseen[wk.id] = 1;", "    var wk = wsL[j], wo = R3.works[wk.id], wh = R3.whold[wk.id], wsk = (wk.left > 0 || wh === 2) ? siteTexKey(wk.t, wk.left > 1 ? 0 : 1) : '', wsig = wk.f + '|' + wk.t + '|' + wk.c + '|' + wk.r + '|' + wsk;\n    if (wh === 1) continue;                                            // v0.41(77): 짓는 장면이 아직 나오지 않았다\n    wseen[wk.id] = 1;")
g.rep("map: workTex(wk.t, G.factions[wk.f] ? G.factions[wk.f].color : '#8d877b'), transparent: true,", "map: wsk ? TEX[wsk] : workTex(wk.t, G.factions[wk.f] ? G.factions[wk.f].color : '#8d877b'), transparent: true,")
g.rep("works: {}, bhold: {}, fhold: {},", "works: {}, bhold: {}, fhold: {}, whold: {},")
g.rep("function freeBase(id) {", "/* v0.41(77) 진 · 망루를 붙잡는다: 1 = 아직 보이지 않는다(짓는 장면 앞) · 2 = 아직 공사장이다(완성 장면 앞). 장면이 나오면 workFree */\nfunction workHold(e) { if (R3 && R3.whold && e.id) R3.whold[e.id] = e.fin ? 2 : 1; }\nfunction workFree(id) { if (R3 && R3.whold && R3.whold[id]) { delete R3.whold[id]; requestDraw(); } }\nfunction freeBase(id) {")
g.rep("  for (k in R3.fhold) { delete R3.fhold[k]; n++; }", "  for (k in R3.fhold) { delete R3.fhold[k]; n++; }\n  for (k in R3.whold) { delete R3.whold[k]; n++; }")
g.rep("for (k in R3.fhold) return true; for (k in R3.units)", "for (k in R3.fhold) return true; for (k in R3.whold) return true; for (k in R3.units)")
for x in (d, c, a, u, g, s): x.save()
print('s4 ok')
