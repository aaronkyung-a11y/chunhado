/* 전투의 장면 (v0.46, 99) — 큰 싸움이 끝나는 순간과 성이 떨어지는 순간에 나오는 네 초짜리 수묵 영상.
   · 그림은 video/war_<열쇠>.mp4 아홉 편: gate 충차가 성문을 부순다 · wall 성벽 위에 깃발을 꽂는다 · lost 내 성이 무너진다 · cav 기병 · foot 창과 극 · bow 활 · fire 불 · ship 배 · rout 내 군사가 무너진다.
   · 영상 속의 깃발과 망토는 주홍 하나뿐이고 나머지는 무채색이다 — 빛깔을 돌리면(hue-rotate) 이긴 세력의 색이 된다. 불이 나오는 장면(WARF_FIX)은 돌리지 않는다.
   · 나오는 때: 내가 싸워서 도시를 얻거나 잃었을 때는 늘, 군사 WARF_K.min 이 넘는 부대가 나와의 싸움에서 궤멸했을 때는 가끔(같은 장면은 WARF_K.gap 턴을 사이에 두고, 열흘 재생 한 번에 WARF_K.per 편까지).
   · 누르면 곧바로 넘어간다. 메뉴에서 끌 수 있고(UI.warf), 영상을 껐거나 '동작 줄이기'가 켜졌거나 제때 받지 못하면 조용히 건너뛴다.
   규칙은 하나도 바꾸지 않는다 — 어느 부대가 어떻게 무너졌는지는 core.js 의 destroyUnit 이 DEADQ 에 적어 둔다. */
var WARF_K = { min: 5000, gap: 3, per: 2, wait: 2200, hue: 6, vol: 0.8 }, WARF_FIX = { lost: 1, fire: 1, rout: 1 }, WARF = { last: {}, turn: -1, n: 0, pre: false, on: false, got: {}, q: [] };
var WARF_ALL = ['gate', 'wall', 'lost', 'cav', 'foot', 'bow', 'fire', 'ship', 'rout'];
function warOk() { return UI.warf !== false && typeof cinePlay === 'function' && videoOk() && !(UI.play && UI.play.skip); }
/* 싸움이 벌어지면 그 싸움에 쓰일 만한 장면을 받아 둔다(데이터 절약이 켜져 있으면 받지 않는다).
   v0.55: 0.54 까지는 첫 싸움에서 아홉 편(7MB)을 다 받았다 — 이제 그 싸움의 것만: 내가 성을 치면 성벽(충차면 성문) · 내가 부대를 치면 그 병과 · 내 성이 맞으면 함락 · 내 부대가 맞으면 패주 */
function warNeed(res, f, tf) {
  var u = res && res.aid !== undefined ? UMAP[res.aid] : null, base = !!(res && res.tbase >= 0), wetU = !!(u && typeof afloat === 'function' && afloat(u)), arm = u ? warArm(u.type, wetU) : 'foot';
  if (f === G.player) return base ? [u && u.type === 'ram' ? 'gate' : 'wall', arm] : [arm];
  return tf === G.player ? [base ? 'lost' : 'rout'] : [];
}
function warPre(res, f, tf) {
  if (UI.warf === false || !videoOk() || !/^http/.test(location.protocol)) return;
  var c = navigator.connection; if (c && c.saveData) return;
  warGet(warNeed(res, f, tf));
}
function warGet(ks) {
  ks.forEach(function (k) { if (WARF.got[k] || WARF_ALL.indexOf(k) < 0) return; WARF.got[k] = 1; WARF.q.push(k); });
  if (WARF.pre || !WARF.q.length) return; WARF.pre = true;
  (function nx() { var k = WARF.q.shift(); if (!k) { WARF.pre = false; return; } fetch('video/war_' + k + '.mp4').then(function (r) { return r.ok ? r.blob() : null; }).then(function () { nx(); }).catch(function () { delete WARF.got[k]; WARF.pre = false; }); })();
}
function warHue(hex) {
  var v = parseInt(String(hex).slice(1), 16), r = (v >> 16) / 255, g = ((v >> 8) & 255) / 255, b = (v & 255) / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn, h = 0;
  if (d > 0) h = mx === r ? ((g - b) / d + 6) % 6 : (mx === g ? (b - r) / d + 2 : (r - g) / d + 4);
  return { h: h * 60, s: mx ? d / mx : 0, v: mx };
}
function warFilter(kind, f) {                                  // 주홍을 세력의 색으로
  var F = G.factions[f]; if (WARF_FIX[kind] || !F) return '';
  var q = warHue(F.color), d = Math.round(((q.h - WARF_K.hue) % 360 + 360) % 360);
  return (d > 8 && d < 352 ? 'hue-rotate(' + d + 'deg) ' : '') + (q.s < 0.35 ? 'saturate(' + Math.max(0.25, q.s * 2).toFixed(2) + ')' : '');
}
function warArm(type, wetU) { var T = UNIT_TYPES[type]; if (wetU) return 'ship'; if (!T) return 'foot'; return T.cls === 'horse' ? 'cav' : (type === 'bow' || type === 'xbow' || (T.range || 1) > 1 ? 'bow' : 'foot'); }
/* 무너진 부대들(DEADQ 에서 온 것)에서 보여 줄 장면을 고른다. 나와의 싸움이 아니면 없다 */
function warOfDead(L, burn) {
  var best = null, i, d;
  for (i = 0; i < (L || []).length; i++) { d = L[i]; if (d.max < WARF_K.min || d.trans || (d.f !== G.player && d.by !== G.player)) continue; if (!best || d.max > best.max) best = d; }
  if (!best) return null; d = best;
  if (d.f === G.player) return { k: 'rout', f: d.by, o: d.o, cap: d.n + '대 궤멸', sub: d.by >= 0 ? facName(d.by) + '군에게 무너졌습니다' : '흩어졌습니다' };
  return { k: burn || d.burn ? 'fire' : (d.wet || d.kw ? 'ship' : warArm(d.kt, false)), f: G.player, o: d.ko, cap: d.n + '대 궤멸', sub: d.ko >= 0 ? off(d.ko).n + (d.kn > 1 ? ' 등' : '') + '이 ' + facName(d.f) + '군을 무찔렀습니다' : facName(d.f) + '군을 무찔렀습니다' };
}
/* 성이 떨어졌다. e = { b, by, old, ut, uo } */
function warOfFall(e) {
  var b = G.bases[e.b]; if (!b || b.kind === 'gate' || e.old < 0 || (e.by !== G.player && e.old !== G.player)) return null;
  if (e.old === G.player) return { k: 'lost', f: e.by, o: -1, cap: b.n + ' 함락', sub: facName(e.by) + '군에게 성을 잃었습니다', must: 1 };
  return { k: e.ut === 'ram' ? 'gate' : 'wall', f: e.by, o: e.uo === undefined ? -1 : e.uo, cap: b.n + ' 함락', sub: (e.uo >= 0 ? off(e.uo).n + '이 ' : '') + facName(e.old) + '군의 성을 얻었습니다', must: 1 };
}
function warFix(s) { return typeof JA_ !== 'undefined' && JA_ ? s : s.replace(/([가-힣])이 /g, function (m, w) { return josa(w, '이가') + ' '; }); }
/* 장면 W 를 보여 주고 done() — 보여 줄 때가 아니면 곧바로 done(). done 은 꼭 한 번 불린다 */
function warShow(W, done) {
  if (!W || !warOk()) { if (done) done(false); return false; }
  if (WARF.turn !== G.turn) { WARF.turn = G.turn; WARF.n = 0; }
  if (!W.must && (WARF.n >= WARF_K.per || (WARF.last[W.k] !== undefined && G.turn >= WARF.last[W.k] && G.turn - WARF.last[W.k] < WARF_K.gap))) { if (done) done(false); return false; }
  var o = W.o >= 0 ? off(W.o) : null, url = o ? POR_URL[o.por] : '', called = false, seen = false;
  WARF.on = true;
  function fin(sk) { if (called) return; called = true; WARF.on = false; if (!seen && /^http/.test(location.protocol)) { delete WARF.got[W.k]; warGet([W.k]); } if (done) done(!sk); }      // v0.55: 제때 못 받아 건너뛴 장면은 다음을 위해 받아 둔다
  cinePlay('war_' + W.k, { cap: W.cap, sub: warFix(W.sub), sound: true, war: { filter: warFilter(W.k, W.f), tint: !WARF_FIX[W.k], por: url, n: o ? o.n : '', color: G.factions[W.f] ? G.factions[W.f].color : '' }, played: function () { seen = true; WARF.n++; WARF.last[W.k] = G.turn; } }, fin);
  return true;
}
