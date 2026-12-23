// v0.49 — 규칙 시험: 무장 사이의 일(101 c) — 벗과 원수 · 싸움 · 등용 · 사람의 일 다섯.   node tests/v49.js   (SRC=<소스 폴더>)
const fs = require('fs'), vm = require('vm'), path = require('path');
const root = process.env.SRC || path.join(__dirname, '..', 'src');
function mk(r) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array, Uint16Array };
  vm.createContext(ctx); for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'rel.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(r, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
let pass = 0, fail = 0; function ok(c, m) { if (c) { pass++; if (process.env.V) console.log('  ✓ ' + m); } else { fail++; console.log('  ✗ ' + m); } }
const run = (ctx, code) => JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx));
const N = mk(root);
console.log('A 바탕');
{
  const a = run(N, `scenarioUse('207'); newGame(0, 5, '207'); var miss = []; REL_OLD.forEach(function (q) { if (!offByName(q[0])) miss.push(q[0]); if (!offByName(q[1])) miss.push(q[1]); }); var O = offByName, dbl = REL_OLD.filter(function (q) { return q[2] > 0 && bondDirect(O(q[0]), O(q[1])); }).map(function (q) { return q[0] + '-' + q[1]; });
    var r = { miss: miss, dbl: dbl, gj: rlKind(O('관우'), O('장료')), ng: rlKind(O('능통'), O('감녕')), jn: rlKind(O('제갈량'), O('노숙')), no: rlKind(O('조운'), O('허저')), sym: rlV(O('감녕'), O('능통')) === rlV(O('능통'), O('감녕')) }; G.year = 209; r.jn2 = rlKind(O('제갈량'), O('노숙')); return r;`);
  ok(!a.miss.length, '역사의 사이에 적힌 이름이 모두 명부에 있다 ' + a.miss); ok(!a.dbl.length, '이미 인연(BONDS)이 있는 사이를 다시 적지 않았다 ' + a.dbl);
  ok(a.gj === '벗' && a.ng === '원수' && a.no === '' && a.sym, '관우 · 장료는 벗, 능통 · 감녕은 원수, 조운 · 허저는 남남'); ok(a.jn === '' && a.jn2 === '벗', '제갈량 · 노숙은 208년부터');
}
console.log('B 쌓이는 사이');
{
  const b = run(N, `scenarioUse('207'); newGame(0, 5, '207'); var O = offByName, n = O('능통'), g = O('감녕'), v0 = rlV(n, g), i; for (i = 0; i < 5; i++) rlAdd(n, g, REL_K.win); var v1 = rlV(n, g), k1 = rlKind(n, g);
    var a = O('허저'), c = O('장료'), k = []; for (i = 0; i < 8; i++) k.push(rlAdd(a, c, REL_K.win)); var t0 = rlAdd(O('유비'), O('관우'), 50), j = serialize(); G = null; deserialize(j); return { v0: v0, v1: v1, k1: k1, k: k, now: rlKind(O('허저'), O('장료')), t0: t0, tie: rlV(O('유비'), O('관우')), log: G.log ? G.log.slice(-6).map(function (l) { return l.s || l.t || l[1] || JSON.stringify(l); }) : [] };`);
  ok(b.v0 === -70 && b.v1 === -40 && b.k1 === '원수', `능통 · 감녕: 함께 다섯 번 이기면 ${b.v0} → ${b.v1}(한 번 더면 원한이 풀린다)`); ok(b.k.filter(x => x === '벗').length === 1 && b.now === '벗', '한 부대에서 일곱 번 이기면 벗이 되고, 그 소식은 한 번만 · 저장하고 불러도 그대로');
  ok(b.t0 === '' && b.tie === 0, '의형제 사이에는 따로 쌓이지 않는다');
}
console.log('C 싸움');
{
  const c = run(N, `scenarioUse('207'); newGame(0, 5, '207'); var O = offByName, U = function (a, b, c) { var ids = [O(a).id]; if (b) ids.push(O(b).id); if (c) ids.push(O(c).id); return { type: 'sword', off: ids, troops: 5000, max: 5000, f: 0, c: 60, r: 60 }; };
    function K(x) { return rlUnitK(x); } var A = uAtk(U('관우', '장료')), REL = REL_K.on; REL_K.on = 0; var A0 = uAtk(U('관우', '장료')); REL_K.on = REL;
    return { solo: K(U('관우')), pal: K(U('관우', '장료')), foe: K(U('능통', '감녕')), side: K(U('여몽', '능통', '감녕')), both: K(U('관우', '장료', '허저')), rat: A / A0, face: rlFace(U('마초'), U('조조')), face0: (G.year = 212, rlFace(U('마초'), U('조조'))), self: rlFace(U('관우'), U('장료')) };`);
  ok(c.solo === 1 && Math.abs(c.pal - 1.03) < 1e-9 && Math.abs(c.rat - 1.03) < 1e-9, '벗을 부장으로 두면 공격 · 방어 × 1.03'); ok(Math.abs(c.foe - 0.95) < 1e-9 && Math.abs(c.side - 0.95) < 1e-9, '원수가 한 부대면 × 0.95(부장끼리여도)'); ok(!c.face && c.face0 && !c.self, '원수가 이끄는 부대를 알아본다(마초와 조조는 211년부터)');
}
console.log('D 등용');
{
  const d = run(N, `scenarioUse('207'); newGame(0, 5, '207'); var me = G.player, L = off(G.factions[me].lord), b = G.bases[L.loc], M = baseOfficers(b).filter(function (o) { return !isLord(o); }), s = null, t = null; M.forEach(function (m) { if (!t) { t = G.officers.filter(function (q) { return q.st === 'active' && q.f !== me && q.f >= 0 && !isLord(q) && !bondOf(q) && !bondWith(q, me) && !tieOf(m, q, me) && !tieMate(q) && !grudgeOf(me, q) && !rlKind(m, q) && !rlKind(L, q); })[0]; if (t) s = m; } }); t.loy = 70;
    function P() { var r = recruitTerms(b, s, t); return [r.p, r.why.map(function (w) { return w[0] + w[1]; }).join('/')]; } var a0 = P(); rlAdd(s, t, 60); var a1 = P(); rlAdd(s, t, -130); var a2 = P(); rlAdd(s, t, 70); rlAdd(L, t, -80); var a3 = P();
    var c0 = t.f, cl = off(G.factions[c0].lord), x = G.officers.filter(function (q) { return q.f === c0 && q !== t && q.st === 'active' && !isLord(q); })[0]; rlAdd(x, t, 70); x.st = 'captive'; x.capF = me; x.loc = b.id; x.unit = null; b.captives.push(x.id); var v0 = rlV(t, L); cmdCaptive(b, x.id, 'execute'); return { a0: a0, a1: a1, a2: a2, a3: a3, mourn: rlV(t, L), v0: v0, x: x.n, t: t.n };`);
  ok(d.a1[0] > d.a0[0] && /벗의 설득/.test(d.a1[1]), `벗이 권하면 쉽다 ${d.a0[0]} → ${d.a1[0]}`); ok(d.a2[0] <= d.a0[0] && /원수가 권함/.test(d.a2[1]), `원수가 권하면 어렵다 → ${d.a2[0]}`); ok(/우리 군주를 원수로/.test(d.a3[1]), '군주를 원수로 여기면 어렵다'); ok(d.mourn < d.v0, `벗 ${d.x} 를 참수하자 ${d.t} 의 마음이 돌아섰다 ${d.v0} → ${d.mourn}`);
}
console.log('E 사람의 일');
{
  const e = run(N, `var out = { seen: {}, ask: 0, bad: [], gap: [], opt: {}, err: [], rng: 0 }; [['194', 0, 3], ['207', 0, 5], ['207', 3, 7], ['219', 1, 9], ['219', 2, 4]].forEach(function (q) { scenarioUse(q[0]); newGame(q[1], q[2], q[0]); G.peace.until = G.turn + 9999; var last = -99, n = 0;
      for (var t = 0; t < 150 && !G.over; t++) { try { endTurn(); } catch (x) { out.err.push(String(x)); break; } EVQ.length = 0; var A = histAsk(); if (!A) continue; if (A.E.rep) { out.ask++; out.seen[A.E.id] = (out.seen[A.E.id] || 0) + 1; if (last > 0) out.gap.push(G.turn - last); last = G.turn;
            var tx = [A.E.text(A.x), A.E.say(A.x).join(' ')].concat(A.E.opts(A.x).map(function (o) { return o.t + ' ' + o.s; })).join(' | '); if (/undefined|NaN|null/.test(tx)) out.bad.push(tx); if (A.E.por(A.x).length !== 2) out.bad.push('por'); }
          var L = A.E.opts(A.x), o = L[n++ % L.length], r = histAnswer(o.k); if (A.E.rep) { out.opt[A.E.id + ':' + o.k] = (out.opt[A.E.id + ':' + o.k] || 0) + 1; if (!r.ok || !r.t || /undefined|NaN|null/.test(r.t + r.e.join())) out.bad.push(A.E.id + ' ' + o.k + ' ' + r.t + r.e.join()); if (G.hist.done[A.E.id]) out.bad.push('done'); }
          G.officers.forEach(function (o) { ['ldr', 'war', 'int', 'pol', 'cha', 'loy'].forEach(function (k) { if (!(o[k] >= 0 && o[k] <= 120)) out.bad.push(o.n + k + o[k]); }); if (o.st === 'active' && o.unit === null && (!G.bases[o.loc] || G.bases[o.loc].owner !== o.f)) out.bad.push('loc ' + o.n); }); } });
    out.minGap = Math.min.apply(null, out.gap); return out;`);
  ok(!e.err.length, '멈추지 않는다 ' + e.err.slice(0, 2)); ok(!e.bad.length, '글과 값이 옳다 ' + e.bad.slice(0, 3)); ok(e.ask >= 20 && e.minGap >= 12, `다섯 판 150턴에 ${e.ask}번 · 가장 가까운 사이 ${e.minGap}턴`); ok(Object.keys(e.seen).length === 5, '다섯 가지가 모두 나온다 ' + JSON.stringify(e.seen)); console.log('    고른 것 ' + JSON.stringify(e.opt));
  const f = run(N, `scenarioUse('207'); newGame(0, 5, '207'); G.histOff = true; var n = 0; for (var t = 0; t < 90 && !G.over; t++) { endTurn(); EVQ.length = 0; if (histAsk()) n++; } return n;`); ok(f === 0, '역사의 갈림길을 끄면 찾아오지 않는다');
}
console.log('F 결정성 · 빠르기 · 옛 저장');
{
  const code = `scenarioUse('194'); newGame(0, 3, '194'); G.aiOnly = true; for (var t = 0; t < 60 && !G.over; t++) { endTurn(); EVQ.length = 0; } var s = serialize(); return [s.length, strHash(s), G.rl ? Object.keys(G.rl.p).length : 0, G.factions.filter(function (f) { return f.alive; }).length];`;
  const t0 = Date.now(), a = run(N, code), t1 = Date.now(), b = run(mk(root), code); ok(a[0] === b[0] && a[1] === b[1], `같은 씨앗은 같은 판(${a[2]}쌍의 사이가 쌓였다 · ${t1 - t0}ms)`);
  const g = run(N, `scenarioUse('207'); newGame(0, 5, '207'); for (var t = 0; t < 12; t++) { endTurn(); EVQ.length = 0; } var s = JSON.parse(serialize()); delete s.rl; if (s.G) delete s.G.rl; deserialize(JSON.stringify(s)); var e = ''; try { for (t = 0; t < 12; t++) { endTurn(); EVQ.length = 0; } } catch (x) { e = String(x); } return e;`); ok(!g, '사이의 기록이 없는 옛 저장도 이어진다 ' + g);
}
console.log(`v49: ${pass} pass, ${fail} fail`); process.exit(fail ? 1 : 0);
