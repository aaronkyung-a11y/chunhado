// v0.32 재기: 날씨를 켠 판과 끈 판(AI 끼리 N 턴 × 씨앗들).   node build/v032/measure.js [턴=360] [씨앗들=1,2,3]
//   · 그 판의 날씨: 비 · 눈 · 강풍이 든 턴 수
//   · 날씨를 켰을 때와 껐을 때: 남은 세력 · 거점의 주인이 바뀐 횟수 · 불이 붙은 횟수 · 바람에 번진 불
const fs = require('fs'), vm = require('vm'), path = require('path');
const root = process.env.SRC || path.join(__dirname, '..', '..', 'src');
const turns = +(process.argv[2] || 360), seeds = (process.argv[3] || '1,2,3').split(',').map(Number);
function play(seed, on) {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  return JSON.parse(vm.runInContext(`JSON.stringify((function () {
    WX_K.on = ${on};
    var C = { flips: 0, fireSet: 0, blown: 0, blownCells: 0, rain: 0, snow: 0, gale: 0, burn: 0 };
    var _sf = setFire; setFire = function (c, r, t) { var ok = _sf(c, r, t); if (ok) C.fireSet++; return ok; };
    var _lm = logMsg; logMsg = function (t) { var m = /에 불이 .*번졌다 \\(([0-9]+)칸\\)/.exec(t); if (m) { C.blown++; C.blownCells += +m[1]; } return _lm.apply(this, arguments); };
    newGame(0, ${seed}); G.aiOnly = true;
    var own = G.bases.map(function (b) { return b.owner; }), a0 = G.factions.filter(function (x) { return x.alive; }).length;
    for (var t = 0; t < ${turns} && !G.over; t++) {
      var x = wxAt(G.turn); if (x.rain) C.rain++; if (x.snow) C.snow++; if (x.str >= 3) C.gale++;
      C.burn += Object.keys(G.fires).length;
      endTurn();
      for (var i = 0; i < G.bases.length; i++) if (G.bases[i].owner !== own[i]) { C.flips++; own[i] = G.bases[i].owner; }
    }
    return { turn: G.turn, a0: a0, alive: G.factions.filter(function (x) { return x.alive; }).length, C: C };
  })())`, ctx));
}
for (const seed of seeds) {
  const a = play(seed, 1), b = play(seed, 0), C = a.C, D = b.C;
  console.log(`씨앗 ${seed} (${a.turn - 1}턴): 비 ${C.rain}턴 · 눈 ${C.snow}턴 · 강풍 ${C.gale}턴`);
  console.log(`  날씨 켬: 세력 ${a.a0} → ${a.alive} · 거점의 주인이 바뀜 ${C.flips}번 · 불이 붙음 ${C.fireSet}번(그 가운데 바람에 번진 것 ${C.blownCells}칸 — ${C.blown}턴) · 턴마다 타고 있던 칸의 합 ${C.burn}`);
  console.log(`  날씨 끔: 세력 ${b.a0} → ${b.alive} · 거점의 주인이 바뀜 ${D.flips}번 · 불이 붙음 ${D.fireSet}번 · 턴마다 타고 있던 칸의 합 ${D.burn}`);
}
