// v0.30 — 41 지형(기병 전법) · 13 난이도 · 18 계략(진정 · 복병 · 이간) · 17 관직 · 태수.   node tests/v30.js
//   A 기병 전법: 숲에서도 쓸 수 있되 덜 통한다(−10) · 강 위에서, 강 위의 적에게는 못 쓴다 · 평지끼리는 +5, 피해 ×1.10 · 다른 병과는 그대로
//   B 난이도: 플레이어가 있는 판의 AI 세력에만 수입 · 징병 · 나설 병력이 달라진다 · 쉬움에서만 내 등용 · 계략 +5 · 옛 저장과 AI 대전은 보통
//   C 계략: 진정(곁의 아군의 혼란 · 위보를 푼다) · 복병(숲 · 구릉에서 곁의 적을 기습) · 이간(적이 곁의 제 편을 친다)
//   D 관직 · 작위 · 태수 · 군단장: 지휘 한도는 0.29 와 같은 값 · 태수는 임명하거나 자동 · 태수의 정치 → 수입, 통솔 → 방어, 매력 → 징병 때 치안 · 군단장의 지력 → 행동력, 통솔 → 기력
const fs = require('fs'), vm = require('vm'), path = require('path');
const root = process.env.SRC || path.join(__dirname, '..', 'src');
function mk() {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0; const dump = {};
function ok(c, msg) { if (c) pass++; else { fail++; console.log('  ✗ ' + msg); } }
const PRE = `newGame(0, 11); G.aiOnly = false;
  var me = 0, en = 1;
  function lead(f) { return G.officers.filter(function (o) { return o.f === f && o.st === 'active' && !isLord(o) && o.unit === null; })[0]; }
  function mkU(f, type, c, r, troops) { var o = lead(f), u = { id: G.nextUnit++, f: f, type: type, troops: troops || 5000, max: troops || 5000, off: [o.id], c: c, r: r, morale: 80, food: 9000, dest: -1, mp: 0, done: false, status: null, stT: 0 }; o.unit = u.id; u.mp = uMaxMp(u); addUnit(u); return u; }
  function free(c, r) { var k = K(c, r); return inMap(c, r) && BAT[k] === undefined && !UAT[k] && !PAT[k]; }
  /* 붙어 있는 두 칸: 앞 칸의 지형 ta · 뒤 칸의 지형 td(거점 · 부대 · 부지가 없는 곳). n 번째 것 */
  function pair(ta, td, n) { n = n || 0; for (var r = 6; r < H - 6; r++) for (var c = 6; c < W - 6; c++) { if (terr(c, r) !== ta || !free(c, r)) continue; var ns = nbrs(c, r); for (var i = 0; i < ns.length; i++) if (terr(ns[i][0], ns[i][1]) === td && free(ns[i][0], ns[i][1]) && n-- <= 0) return [[c, r], ns[i]]; } return null; }
`;

console.log('A 기병 전법과 땅(41)');
const a = run(mk(), PRE + `
  var out = {}, cavT = TACTICS.cav, spT = TACTICS.spear;
  function scene(ta, td, type) {
    var P = pair(ta, td), u = mkU(me, type, P[0][0], P[0][1], 6000), d = mkU(en, 'sword', P[1][0], P[1][1], 6000), T = TACTICS[type];
    var res = { terr: tacticParts(u, d).terr, k: tacticTerrK(u, d), can: T.map(function (t) { return tacticTargets(u, t).some(function (x) { return x.u === d; }); }), odds: tacticOdds(u, d).ok, exp: Math.round(tacticExpect(u, d, T[0]).dealt), norm: Math.round(attackExpect(u, d).dealt) };
    removeUnit(u); off(u.off[0]).unit = null; removeUnit(d); off(d.off[0]).unit = null; return res;
  }
  out.pp = scene('p', 'p', 'cav'); out.pf = scene('p', 'f', 'cav'); out.fp = scene('f', 'p', 'cav'); out.pw = scene('p', 'w', 'cav'); out.wp = scene('w', 'p', 'cav'); out.dd = scene('d', 'd', 'cav'); out.ph = scene('p', 'h', 'cav');
  out.s_pp = scene('p', 'p', 'spear'); out.s_pf = scene('p', 'f', 'spear'); out.s_pw = scene('p', 'w', 'spear'); out.s_wp = scene('w', 'p', 'spear');
  out.K = TERR_K; out.flags = cavT.map(function (t) { return [!!t.noRiver, !!t.noForest]; }); out.desc = [TERRAIN_DESC.p, TERRAIN_DESC.f, TERRAIN_DESC.w];
  return out;`);
dump.a = a;
ok(a.pf.can.every(x => x) && a.fp.can.every(x => x), '숲의 적에게도, 숲에 서서도 기병 전법을 쓸 수 있다(0.29 까지는 못 썼다)');
ok(a.pf.terr === -15 && a.fp.terr === -10 && a.pf.k === 1 && a.fp.k === 1, '숲에서는 덜 통한다: 적이 숲이면 성공률 ' + a.pf.terr + '(숲의 적 −5에 −10) · 내가 숲이면 ' + a.fp.terr);
ok(a.pw.can.every(x => !x) && a.wp.can.every(x => !x), '강 위의 적에게도, 강 위에서도 기병 전법은 쓸 수 없다');
ok(a.pp.terr === 5 && a.pp.k === 1.1 && a.dd.terr === 0 && a.dd.k === 1 && a.ph.terr === -5 && a.ph.k === 1, '평지에서 평지의 적에게: 성공률 +' + a.pp.terr + ' · 피해 ×' + a.pp.k + '(황무지끼리는 0 · ×1, 구릉의 적은 전과 같이 −5)');
ok(a.pp.exp > a.dd.exp * 1.08, '창의 예상 피해에도 들어간다(평지끼리 ' + a.pp.exp + ' · 황무지끼리 ' + a.dd.exp + ')');
ok(a.s_pp.terr === 0 && a.s_pp.k === 1 && a.s_pf.terr === -5 && a.s_pf.can.every(x => x) && a.s_pw.can.every(x => x) && a.s_pw.terr === 5 && a.s_wp.can.every(x => x), '다른 병과(창병)는 전과 같다 — 강의 적에게도 쓰고(+5), 숲의 적 −5');
ok(a.flags.every(f => f[0] && !f[1]) && /기병 전법은 쓸 수 없다/.test(a.desc[2]) && /덜 통한다/.test(a.desc[1]), '지형 풀이에 적혀 있다');

console.log('B 난이도(13)');
const b = run(mk(), PRE + `
  var out = { d0: G.diff, names: DIFF_ORDER.map(function (k) { return DIFF[k].name; }) };
  var mine = facCities(me)[0], theirs = facCities(en)[0], os = baseOfficers(theirs).slice(0, 2), myOs = baseOfficers(mine).slice(0, 2);
  function snap() { return { g: goldIncome(theirs), f: foodIncome(theirs), d: draftAmount(theirs, os), mg: goldIncome(mine), mf: foodIncome(mine), md: draftAmount(mine, myOs), need: aiNeed(en, theirs, 10000, 1.25), needMe: aiNeed(en, mine, 10000, 1.25), needGate: aiNeed(en, { kind: 'gate' }, 10000, 1.25) }; }
  out.normal = snap(); G.diff = 'easy'; out.easy = snap(); G.diff = 'hard'; out.hard = snap();
  G.aiOnly = true; out.hardAuto = snap(); G.aiOnly = false;
  /* 등용 · 계략(쉬움에서 내 것만) */
  var sender = myOs.filter(function (o) { return !isLord(o); })[0] || myOs[0];
  var foe = G.officers.filter(function (o) { if (o.st !== 'active' || o.f === me || o.f < 0 || isLord(o)) return false; var q = recruitTerms(mine, sender, o).p; return q >= 3 && q <= 60; })[0];      /* 응할 수도 있는(0 도, 한도도 아닌) 다른 세력의 무장 */
  var F = (function () { for (var r = 6; r < H - 6; r++) for (var c = 6; c < W - 6; c++) if (terr(c, r) === 'p' && free(c, r) && terr(c + 1, r) === 'p' && free(c + 1, r)) return [c, r]; })();
  var u = mkU(me, 'spear', F[0], F[1], 5000), e = mkU(en, 'spear', F[0] + 1, F[1], 5000);
  function rp() { return { poach: foe ? recruitTerms(mine, sender, foe).p : -1, why: foe ? recruitTerms(mine, sender, foe).why.filter(function (w) { return /난이도/.test(w[0]); }).length : 0, aiPoach: recruitTerms(theirs, os[0], sender).p, ploy: ployChance(u, PLOYS[1], e), aiPloy: ployChance(e, PLOYS[1], u), fire: ployChance(u, PLOYS[0], e) }; }
  G.diff = 'normal'; out.rN = rp(); G.diff = 'easy'; out.rE = rp(); G.diff = 'hard'; out.rH = rp();
  /* 새 판 · 옛 저장 */
  newGame(0, 11, undefined, undefined, 'hard'); out.newHard = G.diff; newGame(0, 11, undefined, undefined, 'x'); out.newBad = G.diff;
  newGame(0, 11, undefined, undefined, 'easy'); var g = JSON.parse(serialize()); out.saved = g.diff; delete g.diff; deserialize(JSON.stringify(g)); out.old = [G.diff === undefined, diffOf() === DIFF.normal];
  out.text = DIFF_ORDER.map(diffText);
  return out;`);
dump.b = b;
const near = (x, y, tol) => Math.abs(x - y) <= (tol || 1);
ok(b.d0 === 'normal' && b.names.join() === '쉬움,보통,어려움' && b.newHard === 'hard' && b.newBad === 'normal' && b.saved === 'easy', '새 판은 고른 난이도로 시작하고(고르지 않으면 보통) 저장된다');
ok(b.old[0] && b.old[1], '난이도가 적히지 않은 옛 저장은 보통으로 돈다');
ok(near(b.easy.g, b.normal.g * 0.85) && near(b.hard.g, b.normal.g * 1.2) && near(b.easy.f, b.normal.f * 0.85, 2) && near(b.hard.f, b.normal.f * 1.2, 2), '상대 세력의 금 · 병량 수입: 쉬움 ×0.85 · 어려움 ×1.2(금 ' + [b.easy.g, b.normal.g, b.hard.g] + ')');
ok(near(b.easy.d, b.normal.d * 0.85, 10) && near(b.hard.d, b.normal.d * 1.2, 10), '상대 세력의 징병 수도 같다(' + [b.easy.d, b.normal.d, b.hard.d] + ')');
ok(b.easy.mg === b.normal.mg && b.hard.mg === b.normal.mg && b.easy.mf === b.normal.mf && b.hard.md === b.normal.md && b.easy.md === b.normal.md, '내 수입 · 징병은 난이도와 상관없다');
ok(near(b.easy.need, b.normal.need * 1.15) && near(b.hard.need, b.normal.need * 0.9) && b.easy.need === b.easy.needMe && b.hard.need === b.hard.needMe && b.normal.needGate === b.normal.need + 1500, '치러 나설 때 바라는 병력: 쉬움 ×1.15 · 어려움 ×0.9 — 대상이 나든 남이든 같다(' + [b.easy.need, b.normal.need, b.hard.need] + ')');
ok(b.hardAuto.g === b.normal.g && b.hardAuto.d === b.normal.d && b.hardAuto.need === b.normal.need, 'AI 대전에는 걸리지 않는다');
ok(b.rE.poach === b.rN.poach + 5 && b.rE.why === 1 && b.rN.why === 0 && b.rH.poach === b.rN.poach && b.rE.aiPoach === b.rN.aiPoach, '쉬움에서만 내 등용 +5(' + b.rN.poach + ' → ' + b.rE.poach + ') — 까닭에 적힌다 · 상대의 등용은 그대로');
ok(b.rE.ploy === b.rN.ploy + 5 && b.rE.fire === b.rN.fire + 5 && b.rH.ploy === b.rN.ploy && b.rE.aiPloy === b.rN.aiPloy, '쉬움에서만 내 계략 +5(' + b.rN.ploy + ' → ' + b.rE.ploy + ') · 상대의 계략은 그대로');
ok(/같습니다/.test(b.text[1]) && /−15%/.test(b.text[0]) && /\+20%/.test(b.text[2]) && /15% 더 모아야/.test(b.text[0]) && /10% 덜 모으고도/.test(b.text[2]) && /\+5%p/.test(b.text[0]) && b.text.every(t => !/undefined|NaN/.test(t)), '고르는 화면의 글에 숫자가 적힌다: ' + b.text[2]);

console.log('C 계략(18)');
const C_PRE = PRE + `var ROLL = 0; ployRoll = function () { return ROLL; };
  function clr(u) { removeUnit(u); u.off.forEach(function (id) { off(id).unit = null; }); }
`;
const c = run(mk(), C_PRE + `
  var out = { ids: PLOYS.map(function (p) { return p.id; }), foe: PLOY_FOE };
  /* 진정 */
  var P = pair('p', 'p'), u = mkU(me, 'spear', P[0][0], P[0][1], 5000), al = mkU(me, 'sword', P[1][0], P[1][1], 5000);
  out.calm0 = ployTargets(u, PLOYS[4]).length;
  setStatus(al, 'confuse', 2); out.calm1 = ployTargets(u, PLOYS[4]).length; out.calmP = ployChance(u, PLOYS[4], null); out.calmInt = uInt(u);
  ROLL = 99; var m0 = u.morale, r1 = unitPloy(u, PLOYS[4], { c: u.c, r: u.r }); out.calmFail = [r1.ok, r1.success, al.status, m0 - u.morale, u.done];
  u.done = false; ROLL = 0; var r2 = unitPloy(u, PLOYS[4], { c: u.c, r: u.r }); out.calmOk = [r2.ok, r2.success, al.status, r2.calmed, u.done];
  clr(u); clr(al);
  return out;`);
const c2 = run(mk(), C_PRE + `
  var out = {};
  /* 복병: 숲에 선 부대가 곁의 평지의 적을 */
  var P = pair('f', 'p'), u = mkU(me, 'spear', P[0][0], P[0][1], 6000), d = mkU(en, 'sword', P[1][0], P[1][1], 6000);
  out.can = ployTargets(u, PLOYS[5]).some(function (x) { return x.u === d; }); out.p = ployChance(u, PLOYS[5], d); out.want = clamp(Math.round(50 + (uInt(u) - uInt(d)) * 1.5), 5, 95);
  var base = dmgBase(u, d, PLOY_K.ambush, false), t0 = d.troops, ut0 = u.troops, m0 = u.morale;
  ROLL = 0; var r = unitPloy(u, PLOYS[5], { c: d.c, r: d.r, u: d, kind: 'unit' });
  out.hit = { ok: r.ok, success: r.success, dmg: r.dmg, lost: t0 - d.troops, base: Math.round(base), mine: ut0 - u.troops, mor: m0 - u.morale, st: r.st || '', dst: d.status || '', stT: d.stT };
  clr(u); clr(d);
  /* 평지에 서 있으면 못 쓴다 · 협정 세력에게는 못 쓴다 · 실패하면 피해가 없다 */
  var Q = pair('p', 'p'), u2 = mkU(me, 'spear', Q[0][0], Q[0][1], 6000), d2 = mkU(en, 'sword', Q[1][0], Q[1][1], 6000);
  out.plain = ployTargets(u2, PLOYS[5]).length; clr(u2); clr(d2);
  var R = pair('h', 'p'), u3 = mkU(me, 'spear', R[0][0], R[0][1], 6000), d3 = mkU(en, 'sword', R[1][0], R[1][1], 6000);
  out.hill = ployTargets(u3, PLOYS[5]).length;
  dipOf().pact[dipKey(me, en)] = { t: 'truce', until: G.turn + 9 }; out.pact = ployTargets(u3, PLOYS[5]).length; delete dipOf().pact[dipKey(me, en)];
  ROLL = 99; var t3 = d3.troops, rf = unitPloy(u3, PLOYS[5], { c: d3.c, r: d3.r, u: d3, kind: 'unit' }); out.miss = [rf.success, t3 - d3.troops, u3.done];
  /* 반계: 실패하면 내가 혼란 */
  u3.done = false; u3.morale = 80; off(d3.off[0]).sk = '반계'; var rr = unitPloy(u3, PLOYS[5], { c: d3.c, r: d3.r, u: d3, kind: 'unit' }); out.refl = [rr.reflected, rr.selfSt, u3.status];
  return out;`);
const c3 = run(mk(), C_PRE + `
  var out = {};
  /* 이간: 적 부대 T 곁에 제 편 Q 가 서 있다 */
  var F = (function () { for (var r = 8; r < H - 8; r++) for (var c = 8; c < W - 8; c++) { var good = true; for (var j = 0; j < 5 && good; j++) if (terr(c + j, r) !== 'p' || !free(c + j, r)) good = false; if (good) return [c, r]; } })();
  var u = mkU(me, 'spear', F[0], F[1], 6000), T = mkU(en, 'sword', F[0] + 1, F[1], 6000), far = mkU(en, 'sword', F[0] + 4, F[1], 6000);
  out.alone = ployTargets(u, PLOYS[6]).length;
  var Q = mkU(en, 'spear', F[0] + 2, F[1], 9000);
  out.can = ployTargets(u, PLOYS[6]).some(function (x) { return x.u === T; }); out.victim = discordVictim(T) === Q; out.p = ployChance(u, PLOYS[6], T); out.want = clamp(Math.round(35 + (uInt(u) - uInt(T)) * 1.5), 5, 95);
  var base = dmgBase(T, Q, PLOY_K.discord, false), q0 = Q.troops, t0 = T.troops, u0 = u.troops, mq = Q.morale, mt = T.morale;
  ROLL = 0; var r = unitPloy(u, PLOYS[6], { c: T.c, r: T.r, u: T, kind: 'unit' });
  out.hit = { success: r.success, dmg: r.dmg, lostQ: q0 - Q.troops, lostT: t0 - T.troops, mine: u0 - u.troops, base: Math.round(base), victim: r.victim === uName(Q), mor: [mt - T.morale, mq - Q.morale], vc: [r.vc, r.vr, Q.c, Q.r] };
  setStatus(T, 'confuse', 2); u.done = false; u.morale = 80; out.statused = ployTargets(u, PLOYS[6]).some(function (x) { return x.u === T; });
  return out;`);
dump.c = c; dump.c2 = c2; dump.c3 = c3;
ok(c.ids.join() === 'fire,confuse,rumor,douse,calm,ambush,discord' && c.foe.join() === '0,1,2,5,6', '계략 일곱 가지 — 앞의 넷은 제자리(화계 · 교란 · 위보 · 소화), 뒤에 진정 · 복병 · 이간');
ok(c.calm0 === 0 && c.calm1 === 1 && c.calmP === Math.max(20, Math.min(95, Math.round(50 + (c.calmInt - 60) * 1.5))), '진정: 곁에 혼란 · 위보에 걸린 아군이 있을 때만 쓴다 · 성공률 ' + c.calmP + '(지력 ' + c.calmInt + ')');
ok(c.calmFail[0] && c.calmFail[1] === false && c.calmFail[2] === 'confuse' && c.calmFail[3] === 10 && c.calmFail[4], '진정이 실패하면 기력 10만 쓰고 혼란은 그대로');
ok(c.calmOk[1] === true && c.calmOk[2] === null && c.calmOk[3].length === 1 && c.calmOk[4], '진정이 통하면 곁의 아군이 혼란에서 벗어난다(' + c.calmOk[3] + ')');
ok(c2.can && c2.p === c2.want && c2.plain === 0 && c2.hill === 1 && c2.pact === 0, '복병: 숲 · 구릉에 선 부대만 곁의 적에게 쓴다(평지에서는 못 쓴다 · 협정 세력에게는 못 쓴다) · 성공률 ' + c2.p);
ok(c2.hit.success && c2.hit.lost === c2.hit.dmg && c2.hit.dmg > c2.hit.base * 0.9 && c2.hit.dmg < c2.hit.base * 1.1 && c2.hit.mine === 0 && c2.hit.mor === 15 && (c2.hit.st === '' || (c2.hit.st === 'confuse' && c2.hit.dst === 'confuse' && c2.hit.stT === 1)), '복병이 통하면 통상 공격의 1.2배(' + c2.hit.dmg + ' — 셈 ' + c2.hit.base + ')를 반격 없이 준다(내 피해 ' + c2.hit.mine + ' · 기력 −15)');
ok(c2.miss[0] === false && c2.miss[1] === 0 && c2.miss[2] && c2.refl[0] === true && c2.refl[1] === 'confuse' && c2.refl[2] === 'confuse', '복병이 실패하면 피해가 없다 · 반계에 걸리면 내가 혼란에 빠진다');
ok(c3.alone === 0 && c3.can && c3.victim && c3.p === c3.want && !c3.statused, '이간: 곁에 제 편이 선 적 부대에게만 쓴다(혼란 · 위보 중인 부대에는 못 쓴다) · 성공률 ' + c3.p);
ok(c3.hit.success && c3.hit.victim && c3.hit.lostQ === c3.hit.dmg && c3.hit.dmg > c3.hit.base * 0.9 && c3.hit.dmg < c3.hit.base * 1.1 && c3.hit.lostT === 0 && c3.hit.mine === 0 && c3.hit.mor[0] === 8 && c3.hit.mor[1] === 8 && c3.hit.vc[0] === c3.hit.vc[2], '이간이 통하면 속은 부대가 곁의 제 편을 친다(' + c3.hit.dmg + ' — 통상 공격의 0.8배 ' + c3.hit.base + ') · 두 부대 기력 −8 · 나는 다치지 않는다');

console.log('D 관직 · 태수 · 군단장(18)');
const d = run(mk(), PRE + `
  /* v0.36: 품계는 교위(3)까지만 공적대로 오르고 그 위는 임명받는 자리다(군주는 공적대로). 줄기가 둘이다 — 무관 · 문관 */
  G.officers.forEach(function (o) { rankSet(o, 0); });               // 새 판에서 저절로 앉힌 자리를 모두 비우고 본다
  G.court = 0;                                                       // v0.39(59): 조정이 없는 판으로 본다 — 군주의 작위가 정하는 임명의 한계는 tests/v39.js 가 본다
  var mil = { merit: 0, ldr: 80, war: 80, int: 40, pol: 40, f: -1 }, civ = { merit: 0, ldr: 40, war: 40, int: 80, pol: 80, f: -1 }, L0 = off(G.factions[me].lord), keepL = L0.merit;
  function nm(o, m) { o.merit = m; return rankName(o); }
  var out = { ranks: RANKS.length, civs: RANKS_CIV.length, names: [0, 399, 400, 1234, 4799, 4800, 99999].map(function (m) { return nm(mil, m); }), cnames: [0, 400, 1234, 99999].map(function (m) { return nm(civ, m); }),
    lnames: [1234, 4799, 4800, 99999].map(function (m) { return nm(L0, m); }), ltr: trackOf(L0) };
  mil.merit = 1234; var n1 = rankNext(mil); mil.merit = 5000; var n2 = rankNext(mil); L0.merit = 5000; var n3 = rankNext(L0); L0.merit = keepL;
  out.next = [n1, n2, n3];
  /* 지휘 한도: 임명받은 자리가 없을 때 — 군주는 0.29 의 셈 그대로, 다른 무장은 교위까지의 몫만 */
  var bad = 0, n = 0; G.officers.forEach(function (o) { [0, 399, 400, 1234, 2000, 4799, 4800, 9000].forEach(function (m) { var keep = o.merit; o.merit = m;
    var old = 4000 + (o.ldr >= 90 ? 2000 : o.ldr >= 80 ? 1000 : o.ldr >= 70 ? 500 : 0) + (isLord(o) ? 3000 : 0) + (isLord(o) ? Math.min(6000, Math.floor(m / 400) * 500) : Math.min(RANK_FREE, Math.floor(m / 400)) * 500); n++; if (cmdCap(o) !== old) bad++; o.merit = keep; }); });
  out.cap = [n, bad];
  /* 임명: 무관의 자리는 지휘 한도를 올리고, 문관의 자리는 올리지 않는다 */
  var mine = G.officers.filter(function (o) { return o.f === me && o.st === 'active' && !isLord(o); }), am = mine[0], ac = mine[1];
  am.merit = 4000; ac.merit = 4000; var cm0 = cmdCap(am), cc0 = cmdCap(ac), lm0 = am.ldr, ic0 = ac.int;
  var r1 = cmdAppoint(am.id, 8, 'm'), r2 = cmdAppoint(ac.id, 8, 'c');
  out.app = { ok: [r1.ok, r2.ok], names: [rankName(am), rankName(ac)], cap: [cmdCap(am) - cm0, cmdCap(ac) - cc0], ldr: am.ldr - lm0, int: ac.int - ic0, bonus: RANK_BONUS[8], capM: (am.ldr >= 90) !== (lm0 >= 90) || (am.ldr >= 80) !== (lm0 >= 80) || (am.ldr >= 70) !== (lm0 >= 70) };
  cmdAppoint(am.id, 0); cmdAppoint(ac.id, 0); out.app.back = [am.ldr - lm0, ac.int - ic0, cmdCap(am) - cm0, cmdCap(ac) - cc0];
  /* 작위: 도시 수 */
  var cities = G.bases.filter(function (b) { return b.kind === 'city'; }), own0 = cities.map(function (b) { return b.owner; }), mineC = facCities(me)[0];
  function withN(k) { cities.forEach(function (b, i) { b.owner = own0[i] === me ? me : (own0[i] === me ? me : own0[i]); }); var got = facCities(me).length, i = 0; while (got < k && i < cities.length) { if (cities[i].owner !== me) { cities[i].owner = me; got++; } i++; } var t = titleOf(me); cities.forEach(function (b, i) { b.owner = own0[i]; }); return t; }
  out.titles = [1, 2, 3, 4, 6, 7, 11, 12, 19, 20, 30].map(withN);
  /* 태수 */
  var b = facCities(en)[0], bm = facCities(me)[0];
  var os = baseOfficers(bm), lordHere = os.some(isLord), auto = govAuto(bm);
  out.lord = [lordHere, baseGov(bm) && isLord(baseGov(bm)), cmdGov(bm, os.filter(function (o) { return !isLord(o); })[0].id).ok];
  /* 군주를 다른 곳으로 보낸 셈으로(자리만 옮긴다) */
  var L = off(G.factions[me].lord), other = G.bases.filter(function (x) { return x.owner !== me; })[0]; var keepLoc = L.loc; L.unit = -99;      /* 출진 중인 것으로 */
  var os2 = baseOfficers(bm), a2 = govAuto(bm), best = os2.slice().sort(function (x, y) { return (y.ldr + y.pol) - (x.ldr + x.pol); })[0], low = os2.slice().sort(function (x, y) { return x.pol - y.pol; })[0], high = os2.slice().sort(function (x, y) { return y.pol - x.pol; })[0];
  out.auto = [a2 === best, baseGov(bm) === best, govPicked(bm)];
  var g0 = goldIncome(bm), f0 = foodIncome(bm), dv0 = baseDefVal(bm);
  var r1 = cmdGov(bm, low.id); out.pick = [r1.ok, baseGov(bm) === low, govPicked(bm), bm.gov === low.id];
  var gLow = goldIncome(bm), kLow = govK(bm, 'pol'); cmdGov(bm, high.id); var gHigh = goldIncome(bm), kHigh = govK(bm, 'pol');
  out.inc = { low: [low.pol, kLow, gLow], high: [high.pol, kHigh, gHigh], want: [1 + clamp((low.pol - 70) * 0.004, 0, 0.12), 1 + clamp((high.pol - 70) * 0.004, 0, 0.12)] };
  var hiL = os2.slice().sort(function (x, y) { return y.ldr - x.ldr; })[0], loL = os2.slice().sort(function (x, y) { return x.ldr - y.ldr; })[0];
  cmdGov(bm, hiL.id); var dH = baseDefVal(bm); cmdGov(bm, loL.id); var dL = baseDefVal(bm); out.def = [hiL.ldr, loL.ldr, dH / dL, (1 + clamp((hiL.ldr - 70) * 0.004, 0, 0.12)) / (1 + clamp((loL.ldr - 70) * 0.004, 0, 0.12))];
  /* 임명한 태수가 성을 비우면 자동으로 · 돌아오면 다시 */
  cmdGov(bm, low.id); low.unit = -98; out.away = [baseGov(bm) !== low, govPicked(bm)]; low.unit = null; out.backAgain = baseGov(bm) === low;
  out.autoAgain = [cmdGov(bm, -1).ok, bm.gov === undefined, baseGov(bm) === govAuto(bm)];
  out.notMine = [cmdGov(b, baseOfficers(b)[0].id).ok, cmdGov(bm, baseOfficers(b)[0].id).ok];
  /* 징병 때의 치안: 태수의 매력 */
  function draftOrder(cha) { var g = os2.filter(function (o) { return !isLord(o); })[0], keep = g.cha; g.cha = cha; cmdGov(bm, g.id); bm.plots[0].fac = { t: 'barracks', lv: 1, done: true, hp: 1000 }; bm.gold = 9000; bm.order = 80; G.factions[me].ap = 200; var w = os2.filter(function (o) { return o !== g; })[0]; w.acted = false; var r = cmdDraft(bm, [w.id]); g.cha = keep; return [r.ok, 80 - bm.order, anyHas([w], '인덕')]; }
  out.ord = [draftOrder(79), draftOrder(80)];
  L.unit = null;
  /* 옛 저장: b.gov 가 없어도 돈다 */
  var g = JSON.parse(serialize()); g.bases.forEach(function (x) { delete x.gov; }); deserialize(JSON.stringify(g)); out.old = !!baseGov(facCities(me)[0]);
  return out;`);
const d2 = run(mk(), `newGame(4, 4242); G.aiOnly = false;
  var f = G.player, lb = G.bases[off(G.factions[f].lord).loc], others = facCities(f).filter(function (b) { return b !== lb; });
  var cp = corpsCreate([others[0].id, others[1].id]).corps, L = corpsLead(cp), out = {};
  function reg(cha, int_) { var k = [L.cha, L.int]; L.cha = cha; L.int = int_; var v = corpsRegen(cp); L.cha = k[0]; L.int = k[1]; return v; }
  out.reg = [reg(70, 60), reg(70, 90), reg(70, 100), reg(70, 40)]; out.base = CORPS_AP.base + CORPS_AP.city * 2;
  out.mor = [60, 70, 74, 75, 90, 100, 120].map(function (x) { return corpsLeadMor({ ldr: x }); }); out.none = [corpsLeadAp(null), corpsLeadMor(null)];
  /* 군단이 내는 부대의 기력 */
  var b = G.bases[L.loc], o = idleOfficers(b).filter(function (x) { return x !== L && !isLord(x); })[0]; b.troops = 20000; b.morale = 60; G.factions[f].ap = 200; L.ldr = 90;
  AISCOPE = cp; var u = aiDeploy(b, o, [], 3000, 6, { mode: 'attack', target: others[1].id, home: b.id }, others[1]); AISCOPE = null;
  var u2 = aiDeploy(b, idleOfficers(b).filter(function (x) { return x !== L && !isLord(x); })[0], [], 3000, 6, { mode: 'attack', target: others[1].id, home: b.id }, others[1]);
  out.dep = [u ? u.morale : -1, u2 ? u2.morale : -1, u ? u.corps === cp.id : false];
  return out;`);
dump.d = d; dump.d2 = d2;
ok(d.ranks === 13 && d.civs === 13 && d.names.join() === '무관,무관,사마,교위,교위,교위,교위' && d.cnames.join() === '서좌,주부,공조,공조' && d.lnames.join() === (d.ltr === 'm' ? '교위,거기장군,대장군,대장군' : '공조,사도,승상,승상') && d.next[0].name === '중랑장' && d.next[0].need === 366 && d.next[0].seat === true && d.next[1].need === 0 && d.next[2] === null,
  '관직(v0.36): 공적 400 마다 한 품계이되 교위 · 공조(3)까지만 저절로 오른다 — 무관 ' + d.names.join(' ') + ' · 문관 ' + d.cnames.join(' ') + ' · 군주는 공적대로(' + d.lnames.join(' ') + ') · 공적 1,234 는 다음 중랑장까지 366(임명받는 자리)');
ok(d.cap[1] === 0 && d.cap[0] > 3000, '지휘 한도: 임명받은 자리가 없으면 군주는 0.29 의 셈 그대로, 다른 무장은 교위까지의 몫만(무장 ' + (d.cap[0] / 8) + '명 × 공적 여덟 가지 — 어긋남 ' + d.cap[1] + ')');
ok(d.app.ok.join() === 'true,true' && d.app.names.join() === '정로장군,시중' && d.app.ldr === d.app.bonus && d.app.int === d.app.bonus && d.app.cap[1] === 0 && (d.app.capM || d.app.cap[0] === 5 * 500) && d.app.back.join() === '0,0,0,0',
  '임명(v0.36): 무관 자리(정로장군)는 지휘 한도 +' + d.app.cap[0] + ' · 통솔 +' + d.app.ldr + ', 문관 자리(시중)는 지휘 한도 그대로 · 지력 +' + d.app.int + ' — 해임하면 모두 되돌아간다');
ok(d.titles.join() === '태수,자사,자사,주목,주목,공,공,왕,왕,황제,황제', '군주의 작위는 도시 수를 따른다(1 태수 · 2 자사 · 4 주목 · 7 공 · 12 왕 · 20 황제)');
ok(d.lord[0] && d.lord[1] && d.lord[2] === false, '군주가 머무는 성은 군주가 다스린다(다른 사람을 임명할 수 없다)');
ok(d.auto[0] && d.auto[1] && d.auto[2] === false, '임명하지 않으면 통솔 + 정치가 가장 높은 무장이 태수다(0.29 까지의 표시와 같다)');
ok(d.pick.every(x => x) && d.away[0] && d.away[1] === false && d.backAgain && d.autoAgain.every(x => x), '임명하면 그 사람이 태수 · 성을 비우면 자동으로 넘어가고 돌아오면 다시 맡는다 · [자동으로]로 되돌린다');
ok(d.notMine[0] === false && d.notMine[1] === false, '남의 성에는, 그 성에 없는 무장은 임명할 수 없다');
ok(Math.abs(d.inc.low[1] - d.inc.want[0]) < 1e-9 && Math.abs(d.inc.high[1] - d.inc.want[1]) < 1e-9 && d.inc.high[2] > d.inc.low[2] && Math.abs(d.inc.high[2] / d.inc.low[2] - d.inc.want[1] / d.inc.want[0]) < 0.01, '태수의 정치 → 수입: 정치 ' + d.inc.low[0] + ' 이면 ×' + d.inc.low[1].toFixed(3) + '(금 ' + d.inc.low[2] + '), ' + d.inc.high[0] + ' 이면 ×' + d.inc.high[1].toFixed(3) + '(금 ' + d.inc.high[2] + ')');
ok(Math.abs(d.def[2] - d.def[3]) < 1e-9 && d.def[2] > 1, '태수의 통솔 → 성의 방어(통솔 ' + d.def[0] + ' 대 ' + d.def[1] + ' — ' + d.def[2].toFixed(3) + '배)');
ok(d.ord[0][0] && d.ord[1][0] && d.ord[0][1] - d.ord[1][1] === 3, '태수의 매력이 80 이상이면 징병으로 깎이는 치안이 3 덜하다(' + d.ord[0][1] + ' → ' + d.ord[1][1] + ')');
ok(d.old, '태수가 적히지 않은 옛 저장도 돈다(자동)');
ok(d2.reg[0] === d2.base + 14 && d2.reg[1] === d2.base + 14 + 6 && d2.reg[2] === d2.base + 14 + 8 && d2.reg[3] === d2.base + 14 && d2.none.join() === '0,0', '군단장의 지력 → 군단의 행동력(지력 90 이면 +6, 60 아래는 0 — 매력 70 의 몫 14 에 더해)');
ok(d2.mor.join() === '0,0,0,1,4,6,6' && d2.dep[2] && d2.dep[0] === 64 && d2.dep[1] === 60, '군단장의 통솔 → 군단이 내는 부대의 기력(통솔 90 이면 +4 — 60 → ' + d2.dep[0] + '. 직할로 내면 그대로 ' + d2.dep[1] + ')');

if (process.env.V) console.log(JSON.stringify(dump));
console.log(`\nv30: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
