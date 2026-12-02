// v0.29 — 14 막힌 길 돌아가기 · 57 수송대가 남의 성을 피한다 · 15 길을 막는 적과 싸운다 · 42 불 속의 적.   node tests/v29.js
//   A 행군 길(marchPath)은 적 부대의 바로 옆 칸(ZOC)을 비싸게 본다 — 조금 돌아 적 옆을 스치지 않는 길이 있으면 그리로 간다. AI 의 길 찾기(opt 없는 longPath)는 그대로다
//   B 수송대의 길은 협정 없는 다른 세력의 거점 둘레(2칸)를 피한다 · 못 피하면 transPlan 이 near 로 알린다 · 협정을 맺은 세력의 성은 피하지 않는다
//   C 공격 명령(aim)을 받은 부대가 대상에 닿지 못했을 때: 길을 막는 적 부대를 친다(명령은 남는다) · 막힌 것이 아니면 치지 않는다 · 무리한 싸움은 걸지 않는다
//   D 불난 칸에 선 AI 부대: 불 밖으로 비킨다 · 비킬 데가 없으면 불을 끈다(소화)
//   E 군단 위임(43): 군단의 행동력(30 + 도시 × 12 + 매력 ÷ 5, 많아도 160) · 군단의 내정은 치안 75 · 사기 85 아래에서 순찰 · 훈련하고 쉬는 무장을 탐색에 더 보낸다 — AI 세력의 내정은 그대로
const fs = require('fs'), vm = require('vm'), path = require('path');
const root = process.env.SRC || path.join(__dirname, '..', 'src');
function mk() {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0;
function ok(c, msg) { if (c) pass++; else { fail++; console.log('  ✗ ' + msg); } }
const PRE = `newGame(0, 11); G.aiOnly = false;
  var me = 0, en = 1, mine = facCities(me)[0], theirs = facCities(en)[0];
  function lead(f) { return G.officers.filter(function (o) { return o.f === f && o.st === 'active' && !isLord(o) && o.unit === null; })[0]; }
  function mkU(f, type, c, r, troops) { var o = lead(f), u = { id: G.nextUnit++, f: f, type: type, troops: troops || 5000, max: troops || 5000, off: [o.id], c: c, r: r, morale: 80, food: 9000, dest: -1, mp: 0, done: false }; o.unit = u.id; u.mp = uMaxMp(u); addUnit(u); return u; }
  /* 평지가 넓게 이어진 곳(가로 w · 세로 h 칸이 모두 평지이고 거점 · 부대 · 건설 자리가 없다) */
  function field(w, h) { for (var r = 4; r < H - h - 4; r++) for (var c = 4; c < W - w - 4; c++) { var ok = true; for (var j = 0; j < w && ok; j++) for (var i = 0; i < h && ok; i++) { var k = K(c + j, r + i); if (TCH[k] !== 112 || BAT[k] !== undefined || UAT[k] || PAT[k] || RDB[k]) ok = false; } if (ok) return [c, r]; } return null; }
  function zocN(f, p) { var n = 0; for (var i = 0; i < p.length; i++) { var c = p[i] % W; if (enemyAdjacent(f, c, (p[i] - c) / W)) n++; } return n; }
`;

console.log('A 행군 길은 적 부대의 옆을 피해 돈다(14)');
const a = run(mk(), PRE + `
  var F = field(13, 9), c0 = F[0], r0 = F[1] + 4, u = mkU(me, 'spear', c0, r0), gk = K(c0 + 12, r0);
  var e = mkU(en, 'spear', c0 + 6, r0 + 1);                                    /* 곧은 길의 바로 아래 줄에 선 적 */
  var goal = function (k) { return k === gk; }, hint = [c0 + 12, r0, 0];
  var old = longPath(u, goal, 3000, hint), now = marchPath(u, gk);
  var cost = function (p) { var s = 0; for (var i = 0; i < p.length; i++) s += moveCost(u, p[i] % W, (p[i] - p[i] % W) / W); return s; };
  /* 적이 없을 때는 두 길이 같아야 한다 */
  removeUnit(e); off(e.off[0]).unit = null;
  var old0 = longPath(u, goal, 3000, hint), now0 = marchPath(u, gk);
  return { old: [old.length, zocN(me, old), cost(old)], now: [now.length, cost(now)], nowZ: 0, same: JSON.stringify(old0) === JSON.stringify(now0), k: PATH_K, zOld: old.filter(function (k) { return hdist(k % W, (k - k % W) / W, c0 + 6, r0 + 1) <= 1; }).length, zNow: now.filter(function (k) { return hdist(k % W, (k - k % W) / W, c0 + 6, r0 + 1) <= 1; }).length };`);
ok(a.zOld >= 1 && a.zNow === 0, '곧은 길은 적 부대의 옆 칸을 ' + a.zOld + '칸 지난다(지나면 그 턴의 이동이 끝난다) → 행군 길은 그 칸을 하나도 밟지 않는다(' + a.zNow + '칸)');
ok(a.now[1] <= a.old[2] + 12, '돌아가는 값은 크지 않다(이동력 ' + a.old[2] + ' → ' + a.now[1] + ')');
ok(a.same, '적이 없으면 전과 같은 길이다');

console.log('B 수송대는 남의 성 둘레를 피한다(57)');
const b = run(mk(), PRE + `
  /* 적의 성 E 의 두 이웃 거점 A · B 를 내 것으로 만들어, A 에서 B 로 가는 수송대의 길을 본다 */
  var out = { tri: 0, oldNear: 0, nowNear: 0, flagged: 0, ex: null, pact: null }, bs = G.bases;
  for (var ei = 0; ei < bs.length && out.tri < 12; ei++) {
    var E = bs[ei]; if (E.owner < 0 || E.owner === me || E.kind !== 'city') continue;
    var nb = ADJ[E.id].map(function (x) { return bs[x.to]; });
    for (var i = 0; i < nb.length; i++) for (var j = i + 1; j < nb.length; j++) {
      var A = nb[i], B = nb[j]; if (A.id === mine.id || B.id === mine.id) continue;
      var oa = A.owner, ob = B.owner; A.owner = me; B.owner = me;
      var sp = deploySpot(A, { c: B.c, r: B.r });
      if (sp) {
        var fu = { c: sp[0], r: sp[1], f: me, type: 'trans', off: [lead(me).id], done: false, mp: 0 }; fu.mp = uMaxMp(fu);
        var gk = K(B.c, B.r), old = longPath(fu, function (k) { return k === gk; }, 3000, [B.c, B.r, 0]), now = marchPath(fu, gk);
        if (old && now) {
          out.tri++; var on = pathNear(me, old), nn = pathNear(me, now);
          if (on) out.oldNear++; if (nn) out.nowNear++;
          var pl = transPlan(A, lead(me).id, gk, true); if (pl && pl.near >= 0) out.flagged++;
          if (on && !nn && !out.ex) out.ex = { from: A.n, to: B.n, by: on.n, oldLen: old.length, nowLen: now.length, planNear: pl ? pl.near : null };
          if (on && !out.pact) { G.pacts = G.pacts || []; var pk0 = pactOf(me, on.owner); out.pact = { before: !!nn || true }; }
        }
      }
      A.owner = oa; B.owner = ob;
    }
  }
  var E0 = G.bases.filter(function (x) { return x.owner >= 0 && x.owner !== me && inMap(x.c + 3, x.r); })[0], n1 = pathNear(me, [K(E0.c + 2, E0.r)]), n2 = pathNear(me, [K(E0.c + 3, E0.r)]) === E0;
  dipOf().pact[dipKey(me, E0.owner)] = { t: 'truce', until: G.turn + 9 }; var n3 = pathNear(me, [K(E0.c + 1, E0.r)]) === E0;
  out.pn = [!!n1 && n1.id === E0.id, n2, n3];
  return out;`);
ok(b.tri >= 6, '적의 성을 사이에 둔 내 거점 두 곳의 조합 ' + b.tri + '가지를 봤다');
ok(b.oldNear >= 1 && b.nowNear < b.oldNear, '가장 짧은 길로는 ' + b.oldNear + '가지가 남의 성 둘레(2칸)를 지난다 → 수송대의 길로는 ' + b.nowNear + '가지뿐');
ok(b.ex && b.ex.planNear === -1, '보기: ' + (b.ex ? b.ex.from + ' → ' + b.ex.to + ' — 가장 짧은 길(' + b.ex.oldLen + '칸)은 ' + b.ex.by + ' 옆을 지나고, 수송대의 길(' + b.ex.nowLen + '칸)은 지나지 않는다(transPlan near -1)' : '없음'));
ok(b.flagged === b.nowNear && b.pn && b.pn[0] && !b.pn[1] && !b.pn[2], '피할 수 없는 길은 transPlan 이 near 로 알린다(이 조합들에서는 ' + b.flagged + '가지) — 길이 남의 성에서 2칸 안을 지나면 그 성을 돌려준다 · 3칸 밖이면 아니다 · 협정을 맺은 세력의 성은 아니다');

console.log('C 길을 막는 적과 싸운다(15)');
/* 넓은 들에서는 적 하나쯤은 돌아서 간다(A — 벽을 세워도 벽 끝으로 돌아간다). 막힌 것을 보려면 돌아갈 수 없게 둘레 여섯 칸을 적으로 에워싼다 */
const RING = `function ring(f, c, r, troops) { return nbrs(c, r).filter(function (n) { return inMap(n[0], n[1]); }).map(function (n) { return mkU(f, 'sword', n[0], n[1], troops); }); }
  function idleN(f) { return G.officers.filter(function (o) { return o.f === f && o.st === 'active' && !isLord(o) && o.unit === null; }).length; }
`;
const c = run(mk(), PRE + RING + `
  var F = field(13, 11), c0 = F[0], r0 = F[1] + 5, out = {};
  var u = mkU(me, 'spear', c0 + 2, r0, 8000), far = mkU(en, 'sword', c0 + 12, r0, 3000), R1 = ring(en, c0 + 2, r0, 2000);
  aimSet(u, { kind: 'unit', u: far });
  var p = marchPath(u, u.dest), first = p ? UAT[p[0]] : null, tot0 = R1.reduce(function (a, x) { return a + x.troops; }, 0), r = aimStep(u);
  var hit = R1.filter(function (x) { return !UMAP[x.id] || x.troops < 2000; });
  out.block = { n: R1.length, res: !!(r && r.res && r.res.ok), blocker: r && r.blocker, hurt: tot0 - R1.reduce(function (a, x) { return a + (UMAP[x.id] ? x.troops : 0); }, 0), nHit: hit.length, onPath: !!(first && hit.length && hit[0].id === first.id), aim: !!u.aim && u.aim.id === far.id,
    log: G.log.map(function (e) { return e.t; }).filter(function (t) { return /길을 막는/.test(t); })[0] || '', stay: u.c === c0 + 2 && u.r === r0, done: u.done };
  /* 막힌 것이 아니라 멀 뿐일 때: 아무도 치지 않는다 */
  var far3 = mkU(en, 'sword', c0 + 12, F[1] + 10, 3000), u3 = mkU(me, 'spear', c0 + 6, F[1] + 10, 8000);
  aimSet(u3, { kind: 'unit', u: far3 }); var r3 = aimStep(u3);
  out.free = { res: !!(r3 && r3.res), moved: !!(r3 && r3.moved), blocker: r3 && r3.blocker };
  return out;`);
ok(c.block.n === 6 && c.block.res && c.block.hurt > 0 && c.block.nHit === 1 && c.block.onPath && c.block.stay, '둘레를 에워싼 적에게 막히면 갈 길 위에 선 부대를 친다(-' + c.block.hurt + '명) — ' + c.block.log);
ok(c.block.aim && /길을 막는/.test(c.block.log) && c.block.done, '공격 명령은 남는다(뚫리면 다음 턴에 다시 대상으로) · 그 턴의 행동은 끝난다');
ok(!c.free.blocker && c.free.moved, '막힌 것이 아니라 멀 뿐이면 다가가기만 한다(길을 막는 적을 찾지 않는다)');
const c2 = run(mk(), PRE + RING + `
  var F = field(13, 11), c0 = F[0], r0 = F[1] + 5;
  /* 무리한 싸움: 내 200명이 에워싼 3만 명짜리 부대들에게 덤비지는 않는다 */
  var u = mkU(me, 'sword', c0 + 2, r0, 200), far = mkU(en, 'sword', c0 + 12, r0, 3000), R1 = ring(en, c0 + 2, r0, 30000);
  aimSet(u, { kind: 'unit', u: far });
  var ex = R1.map(function (d) { var N = attackExpect(u, d); return [Math.round(N.dealt), Math.round(N.recv), aimReckless(u, d)]; }), t0 = u.troops, r = aimStep(u);
  /* 문턱: 받을 피해가 병력의 1/3 이상이면 걸지 않는다 — 같은 적(3만)을 병력만 바꿔 가며 본다 */
  var d0 = R1[0], tab = [300, 600, 1000, 1500, 3000, 8000].map(function (n) { u.troops = n; var N = attackExpect(u, d0); return [n, Math.round(N.dealt), Math.round(N.recv), aimReckless(u, d0)]; });
  return { weak: { res: !!(r && r.res), kept: u.troops !== undefined && t0 === 200, ex: ex, troops: t0, left: R1.every(function (d) { return d.troops === 30000; }) }, tab: tab, risk: AIM_RISK };`);
ok(c2.weak.ex.every(e => e[2]) && !c2.weak.res && c2.weak.left, '무리한 싸움은 걸지 않는다: 내 ' + c2.weak.troops + '명 — 에워싼 여섯 부대 어느 것을 쳐도 받을 피해가 병력의 1/3 이상(줄 피해 · 받을 피해 ' + JSON.stringify(c2.weak.ex[0].slice(0, 2)) + ')');
ok(c2.tab.every(t => t[3] === (t[2] >= t[0] / 3 || (t[2] > t[1] * 2 && t[2] > t[0] * 0.2))) && c2.tab[0][3] && !c2.tab[c2.tab.length - 1][3], '문턱은 병력에 달렸다(3만 명 부대를 칠 때 [내 병력, 줄 피해, 받을 피해, 안 침] ' + JSON.stringify(c2.tab) + ')');
const c3 = run(mk(), PRE + RING + `
  var F = field(13, 11), c0 = F[0], r0 = F[1] + 5, third = G.factions.filter(function (x) { return x.alive && x.id !== me && x.id !== en && idleN(x.id) >= 6; })[0].id;
  /* 협정을 맺은 세력의 부대가 막고 있으면 치지 않는다 */
  dipOf().pact[dipKey(me, third)] = { t: 'truce', until: G.turn + 9 };
  var u = mkU(me, 'spear', c0 + 2, r0, 8000), far = mkU(en, 'sword', c0 + 12, r0, 3000), R1 = ring(third, c0 + 2, r0, 2000);
  aimSet(u, { kind: 'unit', u: far }); var tot0 = R1.reduce(function (a, x) { return a + x.troops; }, 0), r = aimStep(u), tot1 = R1.reduce(function (a, x) { return a + x.troops; }, 0);
  return { has: pactOn(me, third), res: !!(r && r.res), same: tot0 === tot1 };`);
ok(c3.has && !c3.res && c3.same, '협정을 맺은 세력의 부대가 막고 있으면 치지 않는다');

console.log('D 불 속의 적(42)');
const RING2 = `function idleN(f) { return G.officers.filter(function (o) { return o.f === f && o.st === 'active' && !isLord(o) && o.unit === null; }).length; }
  var third = G.factions.filter(function (x) { return x.alive && x.id !== me && x.id !== en && idleN(x.id) >= 6; })[0].id;
  dipOf().pact[dipKey(en, third)] = { t: 'truce', until: G.turn + 9 };
  function cage(c, r) { nbrs(c, r).forEach(function (n) { if (inMap(n[0], n[1]) && !UAT[K(n[0], n[1])]) { var w = mkU(third, 'sword', n[0], n[1], 1000); w.done = true; } }); }      /* 협정을 맺은 세력의 부대로 에워싼다: 지나갈 수도 칠 수도 없다 */
`;
const d = run(mk(), PRE + RING2 + `
  var F = field(9, 7), c0 = F[0] + 6, r0 = F[1] + 3, out = {};
  /* 비킬 데가 있다: 불 밖으로 나온다 */
  var u = mkU(en, 'spear', c0, r0, 4000); u.ai = { mode: 'return' }; setFire(c0, r0, 3);
  aiUnitAct(u);
  out.move = { fire: !!G.fires[K(u.c, u.r)], moved: u.c !== c0 || u.r !== r0, done: u.done, left: !!G.fires[K(c0, r0)] };
  /* 비킬 데가 없다: 불을 끈다 */
  var c1 = F[0] + 2, r1 = F[1] + 3, v = mkU(en, 'spear', c1, r1, 4000); v.ai = { mode: 'return' }; cage(c1, r1);
  setFire(c1, r1, 3); var mv = v.morale, rc = unitReach(v); aiUnitAct(v);
  out.douse = { fire: !!G.fires[K(c1, r1)], same: v.c === c1 && v.r === r1, cost: mv - v.morale, done: v.done, stops: Object.keys(rc.stop).length };
  return out;`);
const d2 = run(mk(), PRE + RING2 + `
  /* 기력이 없으면 끄지 못한다(그대로 선다) */
  var F = field(9, 7), c2 = F[0] + 4, r2 = F[1] + 3, w2 = mkU(en, 'spear', c2, r2, 4000); w2.ai = { mode: 'return' }; w2.morale = 5; cage(c2, r2);
  setFire(c2, r2, 3); aiUnitAct(w2); return { tired: { fire: !!G.fires[K(c2, r2)], done: w2.done, same: w2.c === c2 && w2.r === r2 } };`);
d.tired = d2.tired;
ok(d.move.moved && !d.move.fire && d.move.done, '불난 칸에 선 부대는 불 밖으로 비킨다');
ok(d.douse.stops === 0 && !d.douse.fire && d.douse.same && d.douse.cost === 10 && d.douse.done, '둘레가 막혀 비킬 데가 없으면(멈출 칸 ' + d.douse.stops + ') 불을 끈다(소화 — 기력 -' + d.douse.cost + ')');
ok(d.tired.fire && d.tired.done && d.tired.same, '기력이 모자라면 끄지 못하고 그대로 선다');

console.log('E 군단 위임(43)');
const E_PRE = `newGame(4, 4242); G.aiOnly = false;
  var f = G.player, F = G.factions[f], lb = G.bases[off(F.lord).loc], others = facCities(f).filter(function (b) { return b !== lb; });
  var cp = corpsCreate([others[0].id, others[1].id]).corps, b = others[0];
  /* 그 도시: 치안 70 · 사기 80 · 금 넉넉 · 쉬는 무장 열둘(모자라면 군주의 도시에서 데려온다 — 공사 셋 · 순찰 · 훈련에 여덟이 나가고도 둘 넘게 남도록) · 병력은 징병 한도 위 */
  var need = 12 - idleOfficers(b).length; baseOfficers(lb).filter(function (o) { return !isLord(o); }).slice(0, Math.max(0, need)).forEach(function (o) { o.loc = b.id; });
  b.order = 70; b.morale = 80; b.gold = 9000; b.troops = 60000; b.food = 900000; others[1].order = 95; others[1].morale = 95; others[1].troops = 60000; others[1].food = 900000;
  function runInt(scope, dir) { cp.dir = dir; F.ap = 250; JOT = []; AISCOPE = scope ? cp : null; try { aiInternal(f); } finally { AISCOPE = null; } var J = JOT; JOT = null;
    function n(k, id) { return J.filter(function (e) { return e.k === k && (id === undefined || e.b === id); }).length; }
    return { patrol: n('patrol', b.id), train: n('train', b.id), search: n('search', b.id), searchAll: n('search'), all: J.length, idle: idleOfficers(b).length, ap: F.ap }; }
`;
const e1 = run(mk(), E_PRE + `var L = corpsLead(cp); return { ap: CORPS_AP, regen: corpsRegen(cp), want: Math.min(CORPS_AP.max, CORPS_AP.base + CORPS_AP.city * 2 + Math.floor(L.cha / 5)), cha: L.cha, idle0: idleOfficers(b).length, corps: runInt(true, 'dev') };`);
const e2 = run(mk(), E_PRE + `return { idle0: idleOfficers(b).length, ai: runInt(false, 'arm') };`);
const e3 = run(mk(), E_PRE + `var s = 0, n = 0; for (var i = 0; i < 12; i++) { G.turn++; baseOfficers(b).forEach(function (o) { o.acted = false; }); b.order = 95; b.morale = 95; var r = runInt(true, 'arm'); s += r.search; n = Math.max(n, r.search); } return { sum: s, max: n };`);
if (process.env.V) console.log(JSON.stringify({ e1, e2, e3 }));
ok(e1.ap.base === 30 && e1.ap.city === 12 && e1.ap.max === 160 && e1.regen === e1.want && e1.regen === 30 + 24 + Math.floor(e1.cha / 5), '군단의 행동력: 턴마다 30 + 도시 × 12 + 군단장의 매력 ÷ 5 = ' + e1.regen + '(도시 둘 · 매력 ' + e1.cha + '. 0.28 까지는 ' + (20 + 16 + Math.floor(e1.cha / 5)) + ')');
ok(e1.idle0 >= 11 && e1.corps.patrol === 1 && e1.corps.train === 1, '군단의 도시: 치안 70 · 사기 80 에서 순찰 · 훈련을 한다(0.28 까지는 치안 60 · 사기 75 아래에서만)');
ok(e1.corps.search >= 1 && e1.corps.search <= 2, '쉬는 무장이 남으면 탐색을 보낸다(내정 방침 — 이 도시에서 ' + e1.corps.search + '번, 많아도 두 번 · 끝에 쉬는 무장 ' + e1.corps.idle + '명)');
ok(e2.ai.patrol === 0 && e2.ai.train === 0 && e2.ai.search <= 1, 'AI 세력의 내정은 그대로다(같은 도시에서 순찰 ' + e2.ai.patrol + ' · 훈련 ' + e2.ai.train + ' · 탐색 ' + e2.ai.search + ')');
ok(e3.max <= 2 && e3.sum >= 4, '군비 방침에서도 탐색을 보낸다(열두 턴에 ' + e3.sum + '번 — 한 턴에 많아도 ' + e3.max + '번)');

if (process.env.V) console.log(JSON.stringify({ a: a, b: b, c: c, c2: c2, c3: c3, d: d }));
console.log(`\nv29: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
