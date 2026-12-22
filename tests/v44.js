// v0.44 — 규칙 시험: 역사의 갈림길(100).   node tests/v44.js      (SRC=<소스 폴더> · LONG=1 이면 아홉 시대를 AI 끼리 여섯 해씩 돌려 어떤 사건이 일어나는지 센다)
//   A 사건마다 조건을 차리고, 고를 수 있는 것을 모두(씨앗 넷씩 — AI 가 정할 때 · 사람이 정할 때) 행한다: 판이 어긋나지 않는가 · 글에 빈 곳이 없는가
//   B 사건마다 바뀌는 것   C 묻고 답하기 · 넘긴 턴 · 저장   D 한 번만 · 해가 지나면 일어나지 않는다 · 끄기   E 길게
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src');
const INV = fs.readFileSync(path.join(__dirname, 'sim.js'), 'utf8').match(/function invariants\(\)[\s\S]*?\n}\nfunction summary/)[0].replace(/\nfunction summary$/, '');
function mk() {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  vm.runInContext(INV, ctx); vm.runInContext(SETUP, ctx);
  return ctx;
}
let pass = 0, fail = 0;
function ok(c, msg) { if (c) { pass++; if (process.env.V) console.log('  ✓ ' + msg); } else { fail++; console.log('  ✗ ' + msg); } }
const SETUP = `
  function L(n) { return hLord(n); }
  function start(sc, y, t, seed) { scenarioUse(sc); newGame(0, seed || 11, sc); if (G.peace) G.peace.until = 0; G.turn = t || 20; G.year = y || G.year; EVQ.length = 0; }
  function own(n, f) { var b = hBase(n); if (b.owner === f) return; if (b.owner >= 0) { if (baseOfficers(b).some(isLord)) { var L0 = baseOfficers(b).filter(isLord)[0], q = facBases(b.owner).filter(function (z) { return z.id !== b.id; })[0]; if (q) L0.loc = q.id; } if (!hGive(b, f)) throw new Error('own ' + n); } else { b.owner = f; reindex(); } b.troops = Math.max(b.troops, 9000); }
  function to(n, f, bn) { var o = hO(n); if (o.st === 'captive') return; o.st = 'active'; o.f = f; o.unit = null; o.loc = bn ? hBase(bn).id : hHome(f).id; o.job = null; }
  function doit(id, k) { var E = histDef(id), x = E.who(); if (!x) throw new Error(id + ' 조건이 맞지 않는다'); var L = E.opts(x); return histDo(E, x, k === undefined ? L[0] : L.filter(function (o) { return o.k === k; })[0]); }
  function yes(id, k, tries, want) { for (var i = 0; i < tries; i++) { var s = serialize(); var r = doit(id, k); if (want.test(r.t + r.e.join())) return r; deserialize(s); for (var q = 0; q <= i; q++) rnd(); } return null; }      // 바라는 결과가 나올 때까지
  var SET = {
    yellow: function () { start('184', 184, 8); },
    shichang: function () { start('184', 189, 180); },
    coal190: function () { start('190', 190, 3); },
    luoyang: function () { start('190', 190, 3); doit('coal190', 'go'); G.turn = 7; },
    lianhuan: function () { start('190', 192, 60); },
    xuzhou: function () { start('194', 194, 5); },
    xiandi: function () { start('194', 196, 70); },
    guanyu: function () { start('200', 200, 12); var o = hO('관우'), c = L('조조'); o.job = null; captureOfficer(o, c, hHome(c)); },
    qianli: function () { SET.guanyu(); doit('guanyu', 'oath'); G.turn += 9; },
    wuchao: function () { start('200', 200, 12); },
    sangu: function () { start('207', 207, 3); },
    sangu1: function () { SET.sangu(); histOf().st.sangu = { n: 1, t: -9 }; },
    sangu2: function () { SET.sangu(); histOf().st.sangu = { n: 2, t: -9 }; },
    changban: function () { start('207', 208, 30); },
    chibi: function () { start('207', 208, 30); own('강릉', L('조조')); own('강하', L('조조')); },
    huogong: function () { SET.chibi(); doit('chibi', 'fight'); G.turn += 3; },
    jingzhou: function () { start('207', 209, 60); own('강릉', L('손권')); hPact(L('유비'), L('손권'), 'ally', 36); },
    xishu: function () { start('207', 211, 140); own('강릉', L('유비')); own('무릉', L('유비')); },
    fancheng: function () { start('219', 219, 20); },
    baiyi: function () { SET.fancheng(); doit('fancheng', 'flood'); G.turn += 3; },
    yiling: function () { start('221', 221, 20); },
    huoshao: function () { SET.yiling(); doit('yiling', 'war'); G.turn += 6; },
    baidi: function () { start('221', 223, 70); var f = L('유비'); to('유선', f, '성도'); officerDies(hO('유비')); if (off(G.factions[f].lord).n !== '유선') { G.factions[f].lord = hO('유선').id; G.factions[f].name = '유선'; } },
    nanman: function () { start('227', 227, 20); G.year = 228; },
    jieting: function () { start('227', 228, 40); },
    masu: function () { SET.jieting(); if (!yes('jieting', '마속', 40, /산 위에/)) throw new Error('masu'); },
    wuzhang: function () { start('234', 234, 30); officerDies(hO('제갈량')); }
  };
`;
const ctx = mk();
const run = (code, c) => JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', c || ctx));

console.log('A 사건마다 · 고를 수 있는 것마다');
{
  const r = run(`
    var out = { n: 0, bad: [], ids: {}, noWho: [], len: [] };
    HIST.forEach(function (E) {
      var sets = E.id === 'sangu' ? ['sangu', 'sangu1', 'sangu2'] : [E.id];
      sets.forEach(function (sn) { [0, 1].forEach(function (human) {
        var opts; try { SET[sn](); } catch (e) { out.bad.push(sn + ' 차림 ' + e.message); return; }
        var x = E.who(); if (!x) { out.noWho.push(sn); return; }
        if (human) { var f0 = x.f; G.player = x.f; x = E.who(); if (!x) { out.noWho.push(sn + ':사람'); return; } if (x.f !== f0) out.bad.push(sn + ' 사람이 정하는 쪽이 바뀐다'); } else if (x.f === G.player) { G.player = facOther(x); x = E.who(); if (!x) { out.noWho.push(sn + ':AI'); return; } }
        // 상대편도 사람일 때(적벽의 조조 · 백의도강의 유비 …)는 아래 B 에서
        opts = E.opts(x).map(function (o) { return o.k; });
        [E.n, E.h, E.pic, E.text(x)].concat(E.say(x)).concat(E.opts(x).map(function (o) { return o.t + o.s; })).forEach(function (t) { if (!t && t !== '' || /undefined|NaN|null/.test(t)) out.bad.push(sn + ' 글: ' + String(t).slice(0, 60)); });
        if (!hO(E.say(x)[0])) out.bad.push(sn + ' 말하는 이가 명부에 없다: ' + E.say(x)[0]); out.len.push([sn, E.text(x).length]);
        opts.forEach(function (k) { for (var s = 0; s < 4; s++) {
          var keep = G.player, P; SET[sn](); if (human) G.player = keep; else if (E.who().f === G.player) G.player = facOther(E.who()); for (var z = 0; z < s * 3; z++) rnd();
          var y = E.who(); if (!y) { out.noWho.push(sn + '/' + k); continue; } var o = E.opts(y).filter(function (q) { return q.k === k; })[0]; if (!o) { out.bad.push(sn + '/' + k + ' 가 없다'); continue; }
          var q0 = invariants(); var r; try { r = histDo(E, y, o); } catch (e) { out.bad.push(sn + '/' + k + ' ' + e.message); continue; } out.n++;
          if (!r.t || /undefined|NaN/.test(r.t + r.e.join())) out.bad.push(sn + '/' + k + ' 결과: ' + r.t.slice(0, 30) + r.e.join());
          var iv = invariants(); if (iv && iv.length && JSON.stringify(iv) !== JSON.stringify(q0)) out.bad.push(sn + '/' + k + (human ? '(사람)' : '') + ' 어긋남 ' + JSON.stringify(iv).slice(0, 160));
          try { for (var t = 0; t < 4 && !G.over; t++) { endTurn(); EVQ.length = 0; if (G.hist && G.hist.ask) histLapse(); } iv = invariants(); if (iv && iv.length) out.bad.push(sn + '/' + k + ' 네 턴 뒤 ' + JSON.stringify(iv).slice(0, 160)); } catch (e) { out.bad.push(sn + '/' + k + ' 네 턴 뒤 ' + e.message + String(e.stack).split('\\n')[1]); }
          out.ids[sn] = (out.ids[sn] || 0) + 1;
        } });
      }); });
    });
    function facOther(x) { for (var i = 0; i < G.factions.length; i++) if (G.factions[i].alive && [x.f, x.u, x.s, x.c, x.t, x.z, x.w, x.y, x.vs].indexOf(i) < 0) return i; return x.f === 0 ? 1 : 0; }
    return out;`);
  if (r.bad.length) console.log([...new Set(r.bad)].slice(0, 40).join('\n'));
  ok(r.noWho.length === 0, `스물다섯 사건의 조건이 모두 차려진다 ${[...new Set(r.noWho)]}`);
  ok(r.bad.length === 0, `${Object.keys(r.ids).length}가지 자리 · ${r.n}번 행했다: 어긋남도 빈 글도 없다`);
  ok(r.len.every(q => q[1] >= 60 && q[1] <= 190), `사연의 길이 ${Math.min(...r.len.map(q => q[1]))} ~ ${Math.max(...r.len.map(q => q[1]))}자 ${r.len.filter(q => q[1] < 60 || q[1] > 190).map(q => q.join(':'))}`);
}

console.log('B 사건마다 바뀌는 것');
{
  const b = run(`var o = {}, r;      // 사람 자리는 얽히지 않은 세력으로
    SET.xuzhou(); var u = L('유비'), n = facCities(u).length; r = doit('xuzhou', 'take'); o.xz = [facCities(u).length > n, hO('도겸').st, hIn('미축', u)];
    SET.xuzhou(); r = doit('xuzhou', 'help'); u = L('유비'); o.xz2 = [L('도겸') >= 0 && pactOf(u, L('도겸')).t, hIn('미축', u)];
    SET.lianhuan(); r = doit('lianhuan', 'take'); o.lh = [hO('동탁').st, hO('여포').st, G.factions.some(function (F) { return F.alive && (F.past || []).indexOf('동탁') >= 0; }), EVQ.some(function (e) { return e.t === 'died' && e.word === '피살'; })];
    SET.xiandi(); var c = histDef('xiandi').who().f, t0 = titleIdx(titleOf(c)); doit('xiandi', 'host'); o.xd = [facName(c), titleIdx(titleOf(c)) <= t0, G.factions[c].han];
    SET.qianli(); var q = hO('관우'), w0 = q.f; doit('qianli', 'let'); o.ql = [w0 === L('조조'), q.f === L('유비'), q.loy, q.oath === undefined];
    SET.wuchao(); r = yes('wuchao', 'raid', 30, /불탐/); o.wc = [!!r, hIn('허유', L('조조')), r ? r.e.join() : ''];
    SET.wuchao(); G.player = L('원소'); var y = histDef('wuchao').who(); o.wc2 = [y.f === L('원소'), histDef('wuchao').opts(y).map(function (z) { return z.k; }).join()];
    SET.sangu2(); G.player = L('유비'); doit('sangu', 'wait'); o.sg = [hIn('제갈량', L('유비')), hO('제갈량').loy, facAdv(L('유비')).n];
    SET.huogong(); G.player = L('유장'); var ca = L('조조'), tr = hBase('강릉').troops; r = yes('huogong', 'fire', 30, /동남풍이 불었다/); o.cb = [!!r, hBase('강릉').troops < tr * 0.6, pactOn(L('손권'), L('유비'))];
    SET.jingzhou(); doit('jingzhou', 'lend'); o.jz = [hOwn('강릉', L('유비')), pactOf(L('유비'), L('손권')).t];
    SET.baiyi(); var bq = G.bases[histDef('baiyi').who().b]; r = yes('baiyi', 'go', 30, /손권의 것이/); o.by = [!!r, bq.owner === L('손권'), hO('관우').st, relOf(L('유비'), L('손권'))];
    SET.fancheng(); doit('fancheng', 'guard'); G.turn += 3; o.by2 = histDef('baiyi').who();
    SET.jieting(); r = yes('jieting', '왕평', 30, /끝까지 지켰다/); o.jt = [!!r, hIn('강유', L('유선')), hOwn('천수', L('유선'))];
    SET.masu(); doit('masu', 'cut'); o.ms = hO('마속').st;
    SET.nanman(); doit('nanman', 'free'); o.nm = hIn('맹획', L('유선')); return o;`);
  ok(b.xz[0] && b.xz[1] === 'dead' && b.xz[2] && b.xz2[0] === 'ally' && b.xz2[1], '서주: 받으면 도겸의 것이 모두 유비에게, 사양하면 동맹');
  ok(b.lh[0] === 'dead' && b.lh[1] === 'free' && b.lh[2] && b.lh[3], '연환계: 동탁이 시해되고 뒤를 이을 사람이 서고 여포는 떠난다');
  ok(b.xd[1] && b.xd[2] === 1, `천자: ${b.xd[0]}의 작위가 오른다`);
  ok(b.ql.every(Boolean) && b.ql[2] === 100, '천리를 홀로: 관우가 유비에게 돌아간다');
  ok(b.wc[0] && b.wc[1] && b.wc2[0] && b.wc2[1] === 'hear,scold', `오소: ${b.wc[2].slice(0, 40)} · 원소를 고른 사람에게는 허유의 꾀를 들을지 묻는다`);
  ok(b.sg[0] && b.sg[1] === 100 && b.sg[2] === '제갈량', '삼고초려: 기다리면 공명이 군사가 된다');
  ok(b.cb.every(Boolean), '적벽: 불이 붙으면 조조의 강가 병력이 절반으로, 손권과 유비는 동맹');
  ok(b.jz[0] && b.jz[1] === 'ally' && b.by[0] && b.by[1] && ['dead', 'captive'].includes(b.by[2]) && b.by[3] === 0 && b.by2 === null, '형주를 빌리고, 번성 뒤에 강동이 등 뒤를 친다 — 절반을 남겨 막으면 오지 않는다');
  ok(b.jt.every(Boolean) && b.ms === 'dead' && b.nm, '가정을 지키면 천수와 강유를 얻는다 · 마속 · 맹획');
}

console.log('C 묻고 답하기 · 넘긴 턴 · 저장');
{
  const c = run(`var o = {}; HIST_K.p = 100; SET.chibi(); G.player = L('손권'); G.hist = null; histMonth(); var A = histAsk(); o.ask = A ? A.E.id : null; var s = serialize(); deserialize(s); o.save = serialize() === s && histAsk().E.id === o.ask; o.bad = histAnswer('없는것').ok === undefined || histAnswer('없는것').ok === false; o.still = !!histAsk(); var r = histAnswer('fight'); o.ok = r.ok; o.gone = !histAsk(); o.again = histAnswer('fight').ok === false || !histAnswer('fight').ok;
    SET.chibi(); G.player = L('손권'); G.hist = null; histMonth(); G.xun = 0; endTurn(); endTurn(); endTurn(); o.lapse = G.hist.done.chibi ? G.hist.done.chibi.k : null;
    SET.chibi(); G.player = L('손권'); G.hist = { done: {}, st: {}, ask: null, last: G.turn - 2 }; histMonth(); o.gap = !histAsk(); return o;`);
  ok(c.ask === 'chibi' && c.save, '사람의 일이면 묻고 기다린다 · 저장했다 불러와도 그대로');
  ok(c.bad && c.still && c.ok && c.gone && c.again, '없는 것은 고를 수 없고, 고르면 끝난다');
  ok(c.lapse === 'wait', '답하지 않고 달이 바뀌면 맨 아래 것으로 정해진다'); ok(c.gap, '사람에게 묻는 일은 여섯 턴 사이를 둔다');
}

console.log('D 한 번만 · 해가 지나면 · 끄기 · 어긋남을 잡는 자가 살아 있는가');
{
  const d = run(`var o = {}; HIST_K.p = 100; SET.wuchao(); G.player = L('유비'); histMonth(); o.done = Object.keys(G.hist.done); var n = o.done.length; HIST.forEach(function (E) { if (hDone(E.id)) { } }); o.rep = histDef('wuchao').who() === null || hDone('wuchao');
    SET.wuchao(); G.year = 215; histMonth(); o.late = hDone('wuchao') ? 1 : 0; SET.wuchao(); G.histOff = 1; histMonth(); o.off = !G.hist || !Object.keys(G.hist.done).length;
    SET.wuchao(); var q = facOfficers(L('조조'))[3]; q.loc = facCities(L('원소'))[0].id; o.inv = invariants().length; return o;`);
  ok(d.done.includes('wuchao') && d.rep, '한 번 일어난 일은 다시 일어나지 않는다'); ok(d.late === 0, '때가 지나면 일어나지 않는다'); ok(d.off, '역사를 끄면 일어나지 않는다'); ok(d.inv > 0, '일부러 어긋나게 하면 검사가 잡아낸다');
}

console.log('F 천하의 기록(101a — 적어 두기)');
{
  const f = run(`scenarioUse('194'); newGame(0, 5, '194'); G.aiOnly = true; var o = {}; o.fresh = G.chr === undefined; for (var t = 0; t < 72; t++) { endTurn(); EVQ.length = 0; } var R = G.chr, cur = null; R.own.forEach(function (s) { if (s) cur = s; }); o.n = R.own.length; o.same = cur === chrOwn(); o.len = cur.length === G.bases.length; o.ev = R.ev.length; o.k = R.ev.reduce(function (a, e) { a[e[1]] = (a[e[1]] || 0) + 1; return a; }, {}); o.size = JSON.stringify(R).length; o.fac = Object.keys(R.fac).length; var s = serialize(), c0 = JSON.stringify(G.chr); deserialize(s); o.save = JSON.stringify(G.chr) === c0;
    delete G.chr; endTurn(); endTurn(); endTurn(); o.old = !!G.chr; return o;`, mk());
  ok(f.n >= 23 && f.same && f.len && f.fac >= 15, `두 해에 ${f.n}달을 적었고, 마지막 달이 지금 지도와 같다`); ok(f.k.fall > 0, `큰일 ${f.ev}건 ${JSON.stringify(f.k)}`); ok(f.size < 14000 && f.save && f.old, `크기 ${f.size}자(${f.save} ${f.old}) · 저장해도 그대로 · 기록이 없던 옛 판도 그때부터 적는다`);
}

if (process.env.LONG) {
  console.log('E 길게(AI 끼리 여섯 해)');
  const seen = {}; let bad = [];
  for (const sc of ['184', '190', '194', '200', '207', '219', '221', '227', '234']) for (const sd of [5, 6]) {
    const r = run(`scenarioUse('${sc}'); newGame(0, ${sd}, '${sc}'); G.aiOnly = true; for (var t = 0; t < 216 && !G.over; t++) { endTurn(); EVQ.length = 0; REPORT.length = 0; } var iv = invariants(); return { d: G.hist ? Object.keys(G.hist.done).map(function (k) { return k + ':' + G.hist.done[k].k; }) : [], iv: iv.slice(0, 3) };`, mk());
    r.d.forEach(k => { seen[k.split(':')[0]] = (seen[k.split(':')[0]] || 0) + 1; }); if (r.iv.length) bad.push(sc + ' ' + JSON.stringify(r.iv)); console.log(`      ${sc} #${sd}: ${r.d.join(' ')}`);
  }
  ok(!bad.length, '여섯 해를 돌려도 어긋남이 없다 ' + bad); ok(Object.keys(seen).length >= 12, `열여덟 판에서 ${Object.keys(seen).length}가지 사건이 일어났다`);
}
console.log(`v0.44 규칙: 통과 ${pass} · 실패 ${fail}`);
process.exit(fail ? 1 : 0);
