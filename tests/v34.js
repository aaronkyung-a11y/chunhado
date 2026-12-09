// v0.34 — 손보기 묶음의 규칙 쪽.   node tests/v34.js
//   A 바람 없음(17): 세기 0 — 미풍의 몫에서 떼어 낸다 · 글 · 화계에 바람의 몫 없음 · 불이 바람으로 번지지 않는다
//   B 벽력거의 이름(34): 벽력거를 연구한 세력의 충차는 '벽력거'
//   C 특기와 적성(35): 하후돈 · 관색 → 극장 · 병과 특기는 가장 높은 적성과 맞는다 · 옛 저장을 열 때 고친다
//   D 누를 때까지 멈추는 소식(18): 연구를 마쳤다는 소식에 hold
//   E 서비스 워커(20): 16곡을 모두 미리 받는다
const fs = require('fs'), vm = require('vm'), path = require('path');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src');
function mk() {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0;
function ok(c, msg) { if (c) pass++; else { fail++; console.log('  ✗ ' + msg); } }
const pct = (x, n) => Math.round(x / n * 100);

console.log('A 바람 없음(17)');
{
  const a = run(mk(), `
    WX_K.on = 1; newGame(0, 23);
    var out = { calmP: WX_K.calmP, windP: WX_K.windP, str: [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], n: [0, 0, 0, 0], brk: 0 }, prev = null, calmT = -1, windT = -1;
    for (var t = 1; t <= 3600; t++) { var x = wxAt(t); out.n[x.s]++; out.str[x.s][x.str]++; if (!x.str && calmT < 0 && !x.rain && !x.snow) calmT = t; if (x.str === 2 && windT < 0 && !x.rain && !x.snow) windT = t;
      if (prev && x.str !== prev.str && t % WX_K.strSpan !== 0 && x.s === prev.s) out.brk++; prev = x; }
    out.name = WIND_STR[0]; out.text = wxText(wxAt(calmT)); out.textW = wxText(wxAt(windT));
    // 화계: 바람이 없으면 바람의 몫이 0 — 같은 자리에서 바람이 불 때는 0 이 아니다(바람 부는 쪽에 선 적)
    var xc = wxAt(calmT), xw = wxAt(windT), w0 = wxAt;                    // 그 날의 날씨를 지금의 날씨로 놓고 잰다(턴을 옮기면 달이 따라 바뀐다)
    function terms(x) { wxAt = function () { return x; }; var u = { c: 20, r: 20 }, n = wxDown(20, 20, x.dir), r = wxFireTerms(u, { c: n[0], r: n[1] }); wxAt = w0; return r; }
    out.fireCalm = terms(xc); out.fireWind = terms(xw); out.kWind = WX_K.windFire; out.strs = [xc.str, xw.str];
    return out;`);
  ok(a.name === '바람 없음' && / · 바람 없음$/.test(a.text) && /풍\(.+쪽으로\) 바람$/.test(a.textW), `글: "${a.text}" · "${a.textW}"`);
  ok([0, 1, 2, 3].every(s => Math.abs(pct(a.str[s][0], a.n[s]) - a.calmP[s]) <= 6), `바람 없음의 몫: 봄 ${pct(a.str[0][0], a.n[0])}% · 여름 ${pct(a.str[1][0], a.n[1])}% · 가을 ${pct(a.str[2][0], a.n[2])}% · 겨울 ${pct(a.str[3][0], a.n[3])}% (정한 값 ${a.calmP.join(' · ')})`);
  ok([0, 1, 2, 3].every(s => Math.abs(pct(a.str[s][2], a.n[s]) - a.windP[s][1]) <= 7 && Math.abs(pct(a.str[s][3], a.n[s]) - a.windP[s][2]) <= 6 && Math.abs(pct(a.str[s][0] + a.str[s][1], a.n[s]) - a.windP[s][0]) <= 8),
    '바람 · 강풍의 몫은 그대로, 바람 없음 + 미풍 = 예전 미풍의 몫');
  ok(a.brk === 0, '세기는 20일 단위로만 바뀐다(바람 없음도)');
  ok(a.strs.join() === '0,2' && a.fireCalm.wind === 0 && a.fireWind.wind === 2 * a.kWind, `화계: 바람이 없으면 바람의 몫 0 · 바람(세기 2)을 등지면 +${a.fireWind.wind}`);
}

console.log('B 벽력거의 이름(34)');
{
  const b = run(mk(), `
    newGame(0, 5); var f = G.player, e = (f + 1) % G.factions.length, b0 = facBases(f)[0], out = {};
    out.before = [wpName(f, 'ram'), wpName(f, 'spear'), wpName(-1, 'ram'), typeName(f, 'ram')];
    b0.w.ram = 0; var o = idleOfficers(b0)[0]; out.err0 = cmdDeploy(b0, { type: 'ram', ids: [o.id], troops: 1000, food: 1000 }).msg;
    techOf(f).done.treb = 1;
    out.after = [wpName(f, 'ram'), wpName(e, 'ram'), wpName(f, 'horse')];
    out.err1 = cmdDeploy(b0, { type: 'ram', ids: [o.id], troops: 1000, food: 1000 }).msg;
    return out;`);
  ok(b.before.join() === '충차,창,충차,충차' && b.after.join() === '벽력거,충차,군마', `연구 전 ${b.before[0]} → 연구 뒤 ${b.after[0]}(남의 세력은 ${b.after[1]})`);
  ok(b.err0 === '충차가 없습니다' && b.err1 === '벽력거가 없습니다', `출진할 병기가 없을 때의 말: "${b.err0}" → "${b.err1}"`);
}

console.log('C 특기와 적성(35)');
{
  const c = run(mk(), `
    var out = { who: {}, bad: [], n: 0, mig: null };
    var IDX = { '창장': 0, '극장': 1, '궁장': 2, '궁신': 2, '기장': 3, '기신': 3 }, RANK = 'CBAS';
    scenarioList().forEach(function (S) {
      newGame(0, 7, S.id);
      G.officers.forEach(function (o) {
        if (o.n === '하후돈' || o.n === '관색') out.who[o.n] = [o.sk, o.apt];
        if (IDX[o.sk] === undefined) return;
        out.n++;
        var top = Math.max.apply(null, [0, 1, 2, 3].map(function (i) { return RANK.indexOf(o.apt[i]); }));
        if (RANK.indexOf(o.apt[IDX[o.sk]]) < top && out.bad.indexOf(o.n + ' ' + o.sk + ' ' + o.apt) < 0) out.bad.push(o.n + ' ' + o.sk + ' ' + o.apt);
      });
    });
    // 옛 저장: 두 사람의 특기를 예전 것으로 되돌린 저장본을 열면 고쳐진다(다른 사람은 그대로)
    newGame(0, 7, '194');
    var x = G.officers.filter(function (o) { return o.n === '하후돈'; })[0], other = G.officers.filter(function (o) { return o.sk === '기장' && o.n !== '하후돈'; })[0];
    var j = JSON.parse(serialize()); j.officers[x.id].sk = '기장'; deserialize(JSON.stringify(j));
    out.mig = [G.officers[x.id].sk, other ? G.officers[other.id].sk : ''];
    return out;`);
  ok(c.who['하후돈'] && c.who['하후돈'][0] === '극장' && c.who['하후돈'][1][1] === 'S' && c.who['관색'] && c.who['관색'][0] === '극장' && c.who['관색'][1][1] === 'A', `하후돈 ${JSON.stringify(c.who['하후돈'])} · 관색 ${JSON.stringify(c.who['관색'])}`);
  ok(c.bad.length === 0 && c.n > 30, `병과 특기(창장 · 극장 · 궁장 · 기장 · 궁신 · 기신)는 그 병과의 적성이 가장 높다 — 아홉 시대의 ${c.n}명` + (c.bad.length ? ' · 어긋남: ' + c.bad.join(', ') : ''));
  ok(c.mig[0] === '극장' && c.mig[1] === '기장', `옛 저장의 하후돈(기장)은 열 때 극장으로 · 다른 기장은 그대로(${c.mig.join(' · ')})`);
}

console.log('D 누를 때까지 멈추는 소식(18)');
{
  const d = run(mk(), `
    newGame(0, 9); var f = G.player, b = facBases(f)[0]; EVQ.length = 0;
    techOf(f).cur = { id: 'xbow', left: 1, b: b.id, t0: G.turn }; var t = techTick(f);
    var ns = EVQ.filter(function (e) { return e.t === 'news'; });
    var e2 = (f + 1) % G.factions.length; EVQ.length = 0; techOf(e2).cur = { id: 'xbow', left: 1, b: facBases(e2)[0].id, t0: G.turn }; techTick(e2);
    return { done: !!t, n: ns.length, hold: ns.length ? ns[0].hold : 0, text: ns.length ? ns[0].text : '', other: EVQ.filter(function (e) { return e.t === 'news'; }).length };`);
  ok(d.done && d.n === 1 && d.hold === 1 && /강노 연구를 마쳤습니다/.test(d.text) && d.other === 0, `내 연구가 끝난 소식은 누를 때까지 멈춘다(hold) — "${d.text.replace(/<[^>]+>/g, '').slice(0, 30)}" · 남의 연구는 알리지 않는다`);
}

console.log('E 서비스 워커(20)');
{
  const sw = fs.readFileSync(path.join(base, 'pwa', 'sw.js'), 'utf8'), m = /var BGM_FILES = \[([^\]]+)\]/.exec(sw);
  const names = m ? m[1].split(',').map(s => s.trim().replace(/'/g, '')) : [];
  const ui = fs.readFileSync(path.join(root, 'ui3d.js'), 'utf8');
  const files = fs.readdirSync(path.join(base, 'bgm')).filter(n => /\.mp3$/.test(n)).map(n => n.replace('.mp3', ''));
  ok(names.length === 16 && files.every(n => names.indexOf(n) >= 0) && names.every(n => files.indexOf(n) >= 0), `앱이 미리 받는 곡 ${names.length} = bgm/ 의 곡 ${files.length}`);
  ok(names.slice(0, 8).join() === 'title,field1,field2,tense,battle1,battle2,victory,defeat', '전에 받던 여덟 곡이 앞(이미 받은 곡은 건너뛴다)');
  ok(/BGM_RETRY = 40000/.test(ui) && /BGM_FALL = \{ siege: 'battle', duel: 'battle', tense: 'field' \}/.test(ui), '못 받은 곡은 40초 뒤에 다시 · 공성 · 일기토는 전투곡이 먼저 대신한다');
}

console.log(`\nv34: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
