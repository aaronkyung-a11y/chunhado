# -*- coding: utf-8 -*-
"""v0.35 싸움 — 규칙(src/data.js · core.js · ai.js).
   (24) 부대는 시설을 칠 수 없다(불이 시설을 태우는 것과 성이 떨어질 때 부서지는 것은 그대로)
   (31) 충차 · 벽력거: 성의 반격을 절반으로 · 부대에게 덜 맞는다(방어 0.70 → 0.95 · 근접에 약한 정도 1.3 → 1.1)
   (37) 벽력거의 사거리 2 → 3      (45) 큰 산 너머로 노병은 쏘지 못한다(벽력거 · 계략은 넘어간다)
   (44) 불길: 지나가는 불 칸마다 병력 −100 · 기력 −1, 불 칸에 멈추면 −200. 이 피해로는 전멸하지 않고, 이동을 취소하면 되돌아온다. 불 칸은 이동 비용 +2
   (43) 군자금: 싸우는 부대가 실은 금으로 진 · 망루 · 군사 독려 · 현지 징발"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("ram:     { name: '충차', g: '차', cls: 'siege', mp: 10, atk: 0.40, def: 0.70, range: 1,", "ram:     { name: '충차', g: '차', cls: 'siege', mp: 10, atk: 0.40, def: 0.95, range: 1,")      # v0.35(31): 방어 0.70 → 0.95
d.rep("var VS_TYPE = { bow: 1.1, sword: 1.1, trans: 1.5, ram: 1.3 };", "var VS_TYPE = { bow: 1.1, sword: 1.1, trans: 1.5, ram: 1.1 };      // v0.35(31): 충차 1.3 → 1.1(성에서 나온 부대에 한두 번에 무너졌다)")
d.rep("shield: 0.75, trebRange: 2, trebMul: 0.6,", "shield: 0.75, trebRange: 3, trebMul: 0.6,")      # v0.35(37)
d.rep("desc: '충차가 두 칸 밖에서 친다(반격을 받지 않는다). 두 칸 밖에서 칠 때 성의 내구 피해는 0.6배' }", "desc: '충차가 세 칸 밖에서도 돌을 던진다(반격을 받지 않는다 · 산을 넘긴다). 떨어져서 칠 때 성의 내구 피해는 0.6배' }")
d.rep("var SEASONS = ['봄', '여름', '가을', '겨울'];",
      """/* v0.35 —
   RAM_K.baseCounter: 성이 충차 · 벽력거에 되받아치는 피해의 곱(31)
   FIRE_K(44): pass 지나가는 불 칸마다의 병력 피해 · passM 기력 · stop 불 칸에 멈췄을 때 · mp 불 칸의 이동 비용 덤 · keep 이 피해로는 이 병력 아래로 줄지 않는다
   WAR_K(43 군자금): 값 camp · tower · cheer · forage(금) / cheerM 독려의 기력 · forageK 금 1 에 병량 / campDef 진 안에서 받는 피해의 곱 · campMorale 차례마다 기력
        towerHp 망루의 내구 · towerRange 쏘는 거리 · towerDmg 한 번의 피해 · towerMax 세력마다 · towerPath 길 찾기에서 망루 칸의 값(막힌 칸이지만 돌아갈 길이 없으면 그쪽으로 다가가 부순다) */
var RAM_K = { baseCounter: 0.5 };
var FIRE_K = { pass: 100, passM: 1, stop: 200, mp: 2, keep: 100 };
var WAR_K = { camp: 300, tower: 400, cheer: 100, cheerM: 15, forage: 100, forageK: 3, campDef: 0.85, campMorale: 8, towerHp: 600, towerRange: 2, towerDmg: [140, 220], towerMax: 5, towerPath: 40 };
var SEASONS = ['봄', '여름', '가을', '겨울'];""")
d.save()

c = F('src/core.js')
# ---------- 색인 ----------
c.rep("var UMAP = {}, UAT = {};      // 런타임 색인: 부대 id→부대, 헥스→부대", "var UMAP = {}, UAT = {};      // 런타임 색인: 부대 id→부대, 헥스→부대\nvar WAT = {};                 // v0.35(43): 헥스→들판의 진 · 망루(G.works)")
c.rep("""  UMAP = {}; UAT = {};
  for (var i = 0; i < G.units.length; i++) { var u = G.units[i]; UMAP[u.id] = u; UAT[K(u.c, u.r)] = u; }
}""",
      """  UMAP = {}; UAT = {};
  for (var i = 0; i < G.units.length; i++) { var u = G.units[i]; UMAP[u.id] = u; UAT[K(u.c, u.r)] = u; }
  WAT = {}; if (!G.works) G.works = [];                              // v0.35(43) — 옛 저장에는 없다
  for (i = 0; i < G.works.length; i++) WAT[K(G.works[i].c, G.works[i].r)] = G.works[i];
}
/* ====================== 군자금(v0.35 — 43) ======================
   싸우는 부대도 출진할 때 금을 싣는다(u.gold). 그 금으로 들판에서 —
     진(camp)   부대가 선 칸에 친다. 그 세력의 부대가 안에 있으면 받는 피해 ×campDef, 차례마다 기력 +campMorale. 적 부대가 들어서면 사라진다. 지은 부대는 그 턴의 행동을 마친다
     망루(tower) 옆의 빈 땅에 세운다(가장 가까운 적 쪽). 차례마다 towerRange 칸 안의 적 부대 하나(가장 가까운 — 같으면 병력이 적은)를 쏜다. 길을 막고, 적이 쳐서 부순다(내구 towerHp)
     독려(cheer) 금을 풀어 기력 +cheerM(턴에 한 번 · 행동을 쓰지 않는다)      징발(forage) 금으로 병량을 산다(금 1 = 병량 forageK · 턴에 한 번 · 행동을 쓰지 않는다)
   G.works = [{ id, t: 'camp' | 'tower', f, c, r, hp, born }] */
function workAt(c, r) { return WAT[K(c, r)] || null; }
function towerAt(k) { var w = WAT[k]; return w && w.t === 'tower' ? w : null; }
function campOf(u) { var w = WAT[K(u.c, u.r)]; return w && w.t === 'camp' && w.f === u.f ? w : null; }
function workName(w) { return w.t === 'tower' ? '망루' : '진'; }
function workAdd(t, f, c, r) {
  if (!G.works) G.works = [];
  G.nextWork = (G.nextWork || 0) + 1;
  var w = { id: G.nextWork, t: t, f: f, c: c, r: r, hp: t === 'tower' ? WAR_K.towerHp : 0, born: G.turn };
  G.works.push(w); WAT[K(c, r)] = w; return w;
}
function workRemove(w) { var i = G.works.indexOf(w); if (i >= 0) G.works.splice(i, 1); if (WAT[K(w.c, w.r)] === w) delete WAT[K(w.c, w.r)]; }
function worksOf(f, t) { return (G.works || []).filter(function (w) { return w.f === f && (!t || w.t === t); }); }
/* 망루를 세울 자리: 옆의 빈 땅(산 · 물 · 거점 · 시설 터 · 부대 · 다른 진 · 망루가 없는 칸, 거점 바로 옆은 안 된다) 가운데 가장 가까운 적(부대 · 거점) 쪽 */
function towerSpot(u) {
  var ns = nbrs(u.c, u.r), best = null, bd = 1e9, foes = [];
  G.units.forEach(function (x) { if (x.f !== u.f && !pactOn(u.f, x.f) && hdist(u.c, u.r, x.c, x.r) <= 10) foes.push(x); });
  G.bases.forEach(function (b) { if (b.owner >= 0 && b.owner !== u.f && !pactOn(u.f, b.owner) && hdist(u.c, u.r, b.c, b.r) <= 10) foes.push(b); });
  for (var i = 0; i < ns.length; i++) {
    var c = ns[i][0], r = ns[i][1], k = K(c, r), t = terr(c, r);
    if (t === 'm' || t === 's' || t === 'x' || t === 'w' || UAT[k] || BAT[k] !== undefined || PAT[k] || WAT[k]) continue;
    var nb = false; nbrs(c, r).forEach(function (q) { if (BAT[K(q[0], q[1])] !== undefined) nb = true; }); if (nb) continue;
    var dd = 1e6 + i; foes.forEach(function (x) { dd = Math.min(dd, hdist(c, r, x.c, x.r) * 10 + i * 0.01); });
    if (dd < bd) { bd = dd; best = [c, r]; }
  }
  return best;
}
function warErr(u, kind) {                                            // 지금 이 부대가 그 일을 할 수 없는 까닭('' = 할 수 있다)
  if (!u || !UMAP[u.id]) return '부대가 없습니다';
  if (u.type === 'trans') return '수송대는 할 수 없습니다';
  if (u.status) return '명령을 내릴 수 없습니다';
  var cost = WAR_K[kind]; if (cost === undefined) return '알 수 없는 일입니다';
  if ((u.gold || 0) < cost) return '군자금이 부족합니다 (금 ' + cost + ' 필요)';
  var k = K(u.c, u.r);
  if (kind === 'camp' || kind === 'tower') {
    if (u.done) return '이미 행동을 마쳤습니다';
    if (kind === 'camp') { if (WAT[k]) return '이미 ' + josa(workName(WAT[k]), '이가') + ' 있습니다'; if (terr(u.c, u.r) === 'w' || PAT[k] || BAT[k] !== undefined) return '여기에는 진을 칠 수 없습니다'; }
    else { if (worksOf(u.f, 'tower').length >= WAR_K.towerMax) return '망루는 ' + WAR_K.towerMax + '개까지 세울 수 있습니다'; if (!towerSpot(u)) return '옆에 망루를 세울 빈 땅이 없습니다'; }
  } else if (kind === 'cheer') { if (u.cheerT === G.turn) return '이번 턴에는 이미 독려했습니다'; if (u.morale >= 100) return '기력이 가득합니다'; }
  else if (kind === 'forage') { if (u.forageT === G.turn) return '이번 턴에는 이미 징발했습니다'; }
  return '';
}
function cmdWar(u, kind) {
  var why = warErr(u, kind); if (why) return ERR(why);
  var res = { ok: true, kind: kind, c: u.c, r: u.r, cost: WAR_K[kind] };
  u.gold -= WAR_K[kind];
  if (kind === 'camp') { workAdd('camp', u.f, u.c, u.r); u.done = true; u.ox = -1; if (u.f === G.player) logMsg(uName(u) + ' — 진을 침 (금 −' + WAR_K.camp + ')', u.c, u.r, u.f, 1); }
  else if (kind === 'tower') { var sp = towerSpot(u); workAdd('tower', u.f, sp[0], sp[1]); res.c = sp[0]; res.r = sp[1]; u.done = true; u.ox = -1; if (u.f === G.player) logMsg(uName(u) + ' — 망루를 세움 (금 −' + WAR_K.tower + ')', sp[0], sp[1], u.f, 1); }
  else if (kind === 'cheer') { var m0 = u.morale; u.morale = Math.min(100, u.morale + WAR_K.cheerM); u.cheerT = G.turn; res.n = u.morale - m0; }
  else { res.n = WAR_K.forage * WAR_K.forageK; u.food += res.n; u.forageT = G.turn; }
  return res;
}
/* 세력 f 의 차례가 시작될 때: 무너진 세력의 진 · 망루를 걷고, f 의 망루가 쏜다 */
function towersFire(f) {
  if (!G.works || !G.works.length) return;
  G.works.slice().forEach(function (w) { if (!G.factions[w.f] || !G.factions[w.f].alive) workRemove(w); });
  worksOf(f, 'tower').forEach(function (w) {
    var best = null, bd = 1e9;
    for (var i = 0; i < G.units.length; i++) {
      var x = G.units[i]; if (x.f === f || pactOn(f, x.f)) continue;
      var dd = hdist(w.c, w.r, x.c, x.r); if (dd > WAR_K.towerRange) continue;
      var v = dd * 1e6 + x.troops; if (v < bd) { bd = v; best = x; }
    }
    if (!best) return;
    var dmg = ri(WAR_K.towerDmg[0], WAR_K.towerDmg[1]), nm = uName(best), tf = best.f, tc = best.c, tr = best.r, tid = best.id;
    var dead = hurtUnit(best, dmg, f, null);
    if (f === G.player || tf === G.player) logMsg(facName(f) + '군의 망루가 ' + josa(nm, '을를') + ' 쏨 (병력 -' + nf(dmg) + ')' + (dead ? ' — 궤멸' : ''), tc, tr, tf === G.player ? tf : f, 1);
    ev({ t: 'tower', f: f, tf: tf, c: w.c, r: w.r, tc: tc, tr: tr, tid: tid, dmg: dmg, dead: !!dead, name: nm });
  });
}
/* v0.35(45): 두 칸 떨어진 곳을 쏠 때 그 사이가 큰 산으로 막혔는가 — 사이의 칸(둘 모두의 이웃)이 하나면 그 칸이, 둘이면 둘 다 산('m')일 때 막힌 것 */
function losBlocked(c1, r1, c2, r2) {
  if (hdist(c1, r1, c2, r2) !== 2) return false;
  var a = nbrs(c1, r1), n = 0, m = 0;
  for (var i = 0; i < a.length; i++) if (hdist(a[i][0], a[i][1], c2, r2) === 1) { n++; if (terr(a[i][0], a[i][1]) === 'm') m++; }
  return n > 0 && m === n;
}
function shotBlocked(u, c, r) { return u.type === 'bow' && losBlocked(u.c, u.r, c, r); }      // 노병만 — 벽력거는 넘겨 던지고 계략은 넘어간다""")
# ---------- 이동: 망루는 막힌 칸 · 불 칸은 비용 +2 ----------
c.rep("""  var k = r * W + c, ci = clsIdx(u), v = MC[ci][k];
  if (v < 99 && !RDB[k]""", """  var k = r * W + c, ci = clsIdx(u), v = MC[ci][k];
  if (WAT[k] && WAT[k].t === 'tower') return 99;                    // v0.35(43): 망루가 선 칸은 누구도 지나지 못한다
  if (v < 99 && !RDB[k]""")
c.rep("""      var mc = moveCost(u, cc, rr);
      if (mc >= 99) continue;
      var nd = d + mc;
      if (nd > u.mp) continue;
      var ou = UAT[nk];
      if (ou && ou.f !== u.f) continue;                                // 적 부대""",
      """      var mc = moveCost(u, cc, rr);
      if (mc >= 99) continue;
      if (G.fires[nk] && !fireProof) mc += FIRE_K.mp;                  // v0.35(44): 불 칸은 더 든다 — 돌아갈 수 있으면 돌아간다
      var nd = d + mc;
      if (nd > u.mp) continue;
      var ou = UAT[nk];
      if (ou && ou.f !== u.f) continue;                                // 적 부대""")
c.rep("  var ignoreZoc = uHas(u, '비장');\n  cost[start] = 0; h.push(0, start);", "  var ignoreZoc = uHas(u, '비장'), fireProof = uHas(u, '화신');\n  cost[start] = 0; h.push(0, start);")
c.rep("""      var mc = mcT[nk];
      if (mc >= 99) continue;
      if (dapa && !RDB[nk] && (TCH[nk] === 102 || TCH[nk] === 104)) mc = pc;""",
      """      var mc = mcT[nk];
      if (mc >= 99) continue;
      if (WAT[nk] && WAT[nk].t === 'tower') mc += WAR_K.towerPath;      // v0.35(43): 망루 — 돌아갈 길이 있으면 돌아가고, 없으면 그 앞까지 가서 부순다
      if (dapa && !RDB[nk] && (TCH[nk] === 102 || TCH[nk] === 104)) mc = pc;""")
c.rep("    if (t === 'm' || t === 's' || t === 'x' || UAT[k] || BAT[k] !== undefined) continue;\n    out.push([c, r]);", "    if (t === 'm' || t === 's' || t === 'x' || UAT[k] || BAT[k] !== undefined || towerAt(k)) continue;\n    out.push([c, r]);")
c.rep("  if (UAT[k] || BAT[k] !== undefined) return false;\n  return true;                                                     // v0.12: 시설 칸으로도 밀려난다", "  if (UAT[k] || BAT[k] !== undefined || towerAt(k)) return false;\n  return true;                                                     // v0.12: 시설 칸으로도 밀려난다")
# ---------- 이동: 불길(44) · 남의 진(43) ----------
c.rep("""  var from = [u.c, u.r];
  u.ox = u.c; u.oy = u.r; u.omp = u.mp;
  var b = baseAt(c, r);""",
      """  var from = [u.c, u.r];
  u.ox = u.c; u.oy = u.r; u.omp = u.mp;
  /* v0.35(44) 불길: 지나가는 불 칸마다 약한 피해(병력 · 기력), 불 칸에 멈추면 조금 더. 이 피해로는 FIRE_K.keep 명 아래로 줄지 않는다 — 이동을 취소하면 되돌아온다(u.oB · u.oBm) */
  var burnT = 0, burnM = 0, hot = [];
  if (!uHas(u, '화신')) for (var pi = 0; pi < path.length; pi++) if (G.fires[path[pi]]) { var lastP = pi === path.length - 1; burnT += lastP ? FIRE_K.stop : FIRE_K.pass; if (!lastP) burnM += FIRE_K.passM; hot.push(path[pi]); }
  burnT = Math.min(burnT, Math.max(0, u.troops - FIRE_K.keep)); burnM = Math.min(burnM, u.morale);
  u.oB = burnT; u.oBm = burnM; u.troops -= burnT; u.morale -= burnM;
  var b = baseAt(c, r);""")
c.rep("""  var res = { ok: true, path: path, from: from };
  ev({ t: 'move', id: u.id, f: u.f, n: uName(u), from: from, path: path, c: c, r: r });
  if (G.fires[k] && !uHas(u, '화신')) { var fd = ri(150, 250); res.burn = fd; u.ox = -1; if (hurtUnit(u, fd, -1)) res.dead = true; }
  return res;""",
      """  var res = { ok: true, path: path, from: from };
  ev({ t: 'move', id: u.id, f: u.f, n: uName(u), from: from, path: path, c: c, r: r, burn: burnT, hot: hot });
  if (burnT || burnM) { res.burn = burnT; res.burnM = burnM; res.hot = hot; }
  var w0 = WAT[k];                                                  // v0.35(43): 남의 진에 들어서면 그 진은 사라진다(되돌릴 수 없다)
  if (w0 && w0.t === 'camp' && w0.f !== u.f) { workRemove(w0); res.razed = w0.f; u.ox = -1; logMsg(uName(u) + ' — ' + facName(w0.f) + '군의 진을 짓밟음', c, r, w0.f === G.player ? w0.f : u.f, 1); }
  return res;""")
c.rep("  placeUnit(u, u.ox, u.oy); u.mp = u.omp; u.moved = false; u.ox = -1;\n  return true;",
      "  placeUnit(u, u.ox, u.oy); u.mp = u.omp; u.moved = false; u.ox = -1;\n  if (u.oB) u.troops += u.oB; if (u.oBm) u.morale = Math.min(100, u.morale + u.oBm); u.oB = 0; u.oBm = 0;      // v0.35(44): 불길에 입은 피해도 되돌린다\n  return true;")
# ---------- 차례의 시작: 망루가 쏜다 · 진 안의 부대는 기력을 되찾는다 ----------
c.rep("  var F = G.factions[f], i;\n  if (!F.alive) return;\n  if (f === G.player && !G.aiOnly) corpsFix();", "  var F = G.factions[f], i;\n  if (!F.alive) return;\n  towersFire(f);                                                    // v0.35(43)\n  if (f === G.player && !G.aiOnly) corpsFix();")
c.rep("""      if (f === G.player) logMsg(uName(u) + ' 불길에 ' + nf(fd) + '명 피해', u.c, u.r, f, 1);
      if (hurtUnit(u, fd, -1)) continue;
    }""",
      """      if (f === G.player) logMsg(uName(u) + ' 불길에 ' + nf(fd) + '명 피해', u.c, u.r, f, 1);
      if (hurtUnit(u, fd, -1)) continue;
    }
    if (campOf(u) && !u.status && u.morale < 100) u.morale = Math.min(100, u.morale + WAR_K.campMorale);      // v0.35(43): 진 안에서 쉰다""")
c.rep("function defMods(d, dmg, kind) {\n  if (kind === 'normal' && uHas(d, '금강')) dmg *= 0.65;", "function defMods(d, dmg, kind) {\n  if (campOf(d)) dmg *= WAR_K.campDef;                              // v0.35(43): 진 안의 부대\n  if (kind === 'normal' && uHas(d, '금강')) dmg *= 0.65;")
# ---------- 칠 수 있는 대상: 시설은 빼고(24) · 망루를 넣고(43) · 산 너머는 못 쏜다(45) ----------
c.rep("""    if (d === 1 && walled(K(u.c, u.r), k)) continue;                   // v0.21: 능선 너머 바로 옆 칸은 칠 수 없다(계략은 넘어간다)
    if (ou && ou.f !== u.f) {""",
      """    if (d === 1 && walled(K(u.c, u.r), k)) continue;                   // v0.21: 능선 너머 바로 옆 칸은 칠 수 없다(계략은 넘어간다)
    if (d === 2 && shotBlocked(u, c, r)) continue;                     // v0.35(45): 큰 산 너머로 노병은 쏘지 못한다
    var wk = WAT[k];
    if (wk && wk.t === 'tower') { if (wk.f !== u.f && !pactOn(u.f, wk.f)) out.push({ kind: 'work', w: wk, c: c, r: r, d: d }); continue; }      // v0.35(43): 남의 망루
    if (ou && ou.f !== u.f) {""")
c.rep("""    var pf = PAT[k];
    if (pf) { var pb = G.bases[pf.b], fc = pb.plots[pf.i].fac; if (fc && pb.owner >= 0 && pb.owner !== u.f && d === 1 && !justOut(u) && !pactOn(u.f, pb.owner)) out.push({ kind: 'fac', b: pb, i: pf.i, c: c, r: r, d: d }); }
  }
  var uf = facUnder(u); if (uf && !justOut(u)) out.push(uf);            // v0.12: 올라선 시설
  return out;
}""",
      """  }
  return out;                                                        // v0.35(24): 부대는 시설을 치지 못한다(0.34 까지: 옆 칸 · 올라선 칸의 남의 시설)
}""")
c.rep("""function facUnder(u) {
  var pf = PAT[K(u.c, u.r)]; if (!pf) return null;""", """function facUnder(u) {
  return null;                                                      // v0.35(24): 시설 파괴를 없앴다 — 올라서 있어도 칠 수 없다
  var pf = PAT[K(u.c, u.r)]; if (!pf) return null;""")
c.rep("function aimInRange(u, t) { var d = hdist(u.c, u.r, t.c, t.r); return d >= 1 && d <= uRange(u); }", "function aimInRange(u, t) { var d = hdist(u.c, u.r, t.c, t.r); return d >= 1 && d <= uRange(u) && !(d === 2 && shotBlocked(u, t.c, t.r)); }      // v0.35(45)")
c.rep("function actTargetF(t) { return t && t.u ? t.u.f : (t && t.b ? t.b.owner : -1); }", "function actTargetF(t) { return t && t.u ? t.u.f : (t && t.w ? t.w.f : (t && t.b ? t.b.owner : -1)); }      // v0.35: 망루(t.w)")
# ---------- 공격: 망루(43) · 성의 반격(31) ----------
c.rep("""  if (t.kind === 'fac') {
    var fc = t.b.plots[t.i].fac;
    if (!fc) return res;""",
      """  if (t.kind === 'work') {                                          // v0.35(43): 망루를 친다(반격 없음 · 충차는 두 배)
    var wd = Math.round(uAtk(u) * 2.2 * troopFactor(u.troops) * (u.type === 'ram' ? 2 : 1)), wk = t.w;
    wk.hp -= wd; res.dmg = wd; res.tname = workName(wk); res.work = wk.id; res.whp = Math.max(0, wk.hp);
    addMerit(u, Math.round(wd / 25));
    if (wk.hp <= 0) { workRemove(wk); res.destroyed = true; logMsg(facName(wk.f) + '군의 망루가 무너짐 — ' + uName(u), t.c, t.r, wk.f === G.player ? wk.f : u.f, 1); }
    return res;
  }
  if (t.kind === 'fac') {
    var fc = t.b.plots[t.i].fac;
    if (!fc) return res;""")
c.rep("    if (!ranged2 && b.troops > 0) { var cb = dmgBU(b, u); res.counter = cb;", "    if (!ranged2 && b.troops > 0) { var cb = dmgBU(b, u); if (u.type === 'ram') cb = Math.round(cb * RAM_K.baseCounter);      /* v0.35(31): 충차에는 성의 반격이 절반 */ res.counter = cb;")
c.save()

a = F('src/ai.js')
a.rep("""      for (i = 0; i < ats.length; i++) if (ats[i].kind === 'fac' && aiMayStrike(f, ats[i].b.owner) && chance(15)) { best = { kind: 'fac', t: ats[i], k: K(u.c, u.r) }; bv = 1; break; }
    }""",
      """      for (i = 0; i < ats.length; i++) if (ats[i].kind === 'fac' && aiMayStrike(f, ats[i].b.owner) && chance(15)) { best = { kind: 'fac', t: ats[i], k: K(u.c, u.r) }; bv = 1; break; }
    }
    if (!best) {                                                     // v0.35(43): 칠 부대 · 성이 없으면 닿는 남의 망루를 부순다(가만두면 차례마다 맞는다)
      var wts = attackTargets(u).filter(function (x) { return x.kind === 'work'; }).sort(function (x, y) { return x.w.hp - y.w.hp; });
      if (wts.length) { best = { kind: 'fac', t: wts[0], k: K(u.c, u.r) }; bv = 1; }
    }""")
a.save()
print('s1 ok')
