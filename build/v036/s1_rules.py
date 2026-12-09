# -*- coding: utf-8 -*-
"""v0.36 살림과 벼슬 — 규칙(src/data.js · core.js · ai.js).
   (2) 징병 한도: 성의 크기 × 병영 단계      (8 · 9) 연구: 병종마다 두 단계 · 금 6,000 / 12,000 · 2단계는 시설 Lv2 · 맡는 무장(지력이나 정치)이 끝날 때까지 묶인다
   (16) 시설 올리기: 옆의 시설을 삼키지 않고 금과 시일로      (15) 보수: 달마다 관직에 따라 · 못 주면 충성 −2
   (50) 관직: 무관 · 문관 두 줄기 · 높은 자리는 수가 정해져 있고 임명한다(자동 임명) · 능력의 덤 · 지휘 한도는 무관만
   (39) 포로: 달마다 금 · 오래 가두면 아주 드물게 달아난다(금이 떨어지면 자주) · 옆 성에서도 등용"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

# ================================ data.js ================================
d = F('src/data.js')
d.rep("var RANK_STEP = 400, RANK_CAP = 500;",
      """var RANK_STEP = 400, RANK_CAP = 500;
/* v0.36 관직(50): 두 줄기 — 무관(RANKS) · 문관(RANKS_CIV). RANK_FREE 품계까지는 공적만 차면 저절로 오르고(자리 수 없음), 그 위는 임명한다.
   RANK_SEATS = 품계마다 줄기마다의 자리 수(0 = 제한 없음) · RANK_BONUS = 그 품계의 능력 덤(무관은 통솔 · 무력, 문관은 지력 · 정치 — 능력값에 그대로 더하고 뺀다, 보물과 같다)
   지휘 한도의 덤(품계 × RANK_CAP)은 무관만 끝까지 받는다(문관은 RANK_FREE 품계의 몫까지). 군주는 관직이 없다(공적만큼의 지휘 한도는 그대로). */
var RANKS_CIV = ['서좌', '주부', '종사', '공조', '별가', '장사', '간의대부', '태사령', '시중', '어사중승', '상서령', '사도', '승상'];
var RANK_FREE = 3;
var RANK_SEATS = [0, 0, 0, 0, 6, 4, 4, 3, 3, 2, 2, 1, 1];
var RANK_BONUS = [0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 5];
var RANK_STAT = { m: ['ldr', 'war'], c: ['int', 'pol'] };
/* v0.36 보수(15): 달마다 무장 한 사람에게 base + per × 품계(군주는 받지 않는다). 그 무장이 있는 도시의 금에서 나가고(관문 · 출진 · 이동 중이면 가장 가까운 내 도시),
   모자라면 품계가 높은 사람부터 주고 못 받은 사람은 충성 −loy */
var PAY_K = { base: 8, per: 4, loy: 2 };
/* v0.36 포로(39): 달마다 한 사람에 keep 의 금(가둔 성에서). 달아날 확률(%/달) = 가둔 달수 × per(hi 까지), 그 성이 유지비를 대지 못한 달에는 broke */
var CAPTIVE_K = { keep: 10, per: 0.5, hi: 4, broke: 25 };
/* v0.36 징병 한도(2): 성의 크기마다의 기본 × 병영 단계의 곱. 이 위로는 징병하지 못한다(부대가 들어와 넘는 것은 된다) */
var TROOP_CAP = { S: 30000, M: 40000, L: 50000 }, TROOP_CAP_LV = [0, 1, 1.25, 1.5];
/* v0.36 시설 올리기(16): 옆의 시설을 삼키지 않고 금과 시일로 — UP_COST[지금 레벨] 의 금, UP_BUILD[지금 레벨] 의 공사량(짓기와 같은 셈) */
var UP_COST = [0, 400, 800], UP_BUILD = [0, 500, 800];""")
m = re.search(r"var TECHS = \[\n(?:  \{.*\n)+\];\n", d.s); assert m and d.s.count(m.group(0)) == 1
d.s = d.s.replace(m.group(0), """var TECHS = [
  { id: 'xbow',    n: '강노',     type: 'bow',     lv: 1, fac: 'smithy',   gold: 6000,  turns: 12, unit: '강노병',   sol: 'bow1',     desc: '노병의 피해 +10%' },
  { id: 'rep',     n: '연노',     type: 'bow',     lv: 2, need: 'xbow',   fac: 'smithy', flv: 2, gold: 12000, turns: 18, unit: '연노병', sol: 'bow2', desc: '노병이 쏜 뒤 35% 확률로 한 번 더 쏜다(0.5배)' },
  { id: 'armor',   n: '기갑',     type: 'cav',     lv: 1, fac: 'stable',   gold: 6000,  turns: 15, unit: '철기병',   sol: 'cav1',     desc: '기병이 받는 피해 -10%' },
  { id: 'charge',  n: '돌기',     type: 'cav',     lv: 2, need: 'armor',  fac: 'stable', flv: 2, gold: 12000, turns: 18, unit: '돌기병', sol: 'cav1', desc: '기병이 주는 피해 +8%' },
  { id: 'pike',    n: '장창',     type: 'spear',   lv: 1, fac: 'smithy',   gold: 6000,  turns: 12, unit: '장창병',   sol: 'spear1',   desc: '창병이 기병에게 주는 피해 +10%, 기병에게 받는 피해 -10%' },
  { id: 'phalanx', n: '창진',     type: 'spear',   lv: 2, need: 'pike',   fac: 'smithy', flv: 2, gold: 12000, turns: 18, unit: '철창병', sol: 'spear1', desc: '창병이 주는 피해 +8%' },
  { id: 'shield',  n: '큰방패',   type: 'halberd', lv: 1, fac: 'smithy',   gold: 6000,  turns: 12, unit: '대순병',   sol: 'halberd1', desc: '극병이 노병에게 받는 피해 -25%' },
  { id: 'heavy',   n: '중갑',     type: 'halberd', lv: 2, need: 'shield', fac: 'smithy', flv: 2, gold: 12000, turns: 18, unit: '중갑병', sol: 'halberd1', desc: '극병이 받는 피해 -8%' },
  { id: 'treb',    n: '벽력거',   type: 'ram',     lv: 1, fac: 'workshop', gold: 6000,  turns: 18, unit: '벽력거',   sol: 'ram1',     desc: '충차가 세 칸 밖에서도 돌을 던진다(반격을 받지 않는다 · 산을 넘긴다). 떨어져서 칠 때 성의 내구 피해는 0.6배' },
  { id: 'treb2',   n: '대벽력거', type: 'ram',     lv: 2, need: 'treb',   fac: 'workshop', fac2: 'smithy', flv: 2, gold: 12000, turns: 24, unit: '대벽력거', sol: 'ram1', desc: '떨어져서 칠 때 성의 내구 피해 0.6배 → 0.9배' }
];
""")
d.rep("""/* v0.31 기술 연구. type = 바뀌는 병종 · lv = 그 병종의 몇째 단계 · need = 먼저 마쳐야 하는 연구 · fac = 시작하는 도시에 있어야 하는 시설 · gold · turns = 드는 금 · 걸리는 턴 · unit = 마친 뒤의 병종 이름 · sol = 병사 그림(soldiers.js 의 열쇠) */""",
      """/* v0.31 기술 연구. type = 바뀌는 병종 · lv = 그 병종의 몇째 단계 · need = 먼저 마쳐야 하는 연구 · fac = 시작하는 도시에 있어야 하는 시설 · gold · turns = 드는 금 · 걸리는 턴 · unit = 마친 뒤의 병종 이름 · sol = 병사 그림(soldiers.js 의 열쇠)
   v0.36(8 · 9): 다섯 병종 모두 두 단계. 금은 1단계 6,000 · 2단계 12,000(0.35 까지 2,000 ~ 3,500). flv = 그 시설의 레벨이 이만큼은 되어야 한다(2단계 — 레벨이 없는 공방은 fac2 의 레벨을 본다).
   맡는 무장: 지력이나 정치가 TECH_K.who[단계] 이상 — 끝날 때까지 그 일에 묶인다(공사와 같다). 2단계의 병사 그림은 1단계의 것을 그대로 쓴다. */""")
d.rep("trebRange: 3, trebMul: 0.6,", "trebRange: 3, trebMul: 0.6, trebMul2: 0.9, phalanx: 1.08, heavy: 0.92, charge: 1.08, who: [0, 70, 80],")
d.rep("aiFrom: 36, aiGold: 2, aiGap: 18, aiOrder: ['xbow', 'armor', 'pike', 'shield', 'rep', 'treb'] };",
      "aiFrom: 36, aiGold: 1.25, aiGap: 18, aiOrder: ['xbow', 'armor', 'pike', 'shield', 'rep', 'treb', 'charge', 'phalanx', 'heavy', 'treb2'] };      // v0.36: 값이 세 배가 되어 aiGold 2 → 1.25")
d.save()

# ================================ core.js ================================
c = F('src/core.js')
# ---- 일에 묶인 무장: 공사(짓기 · 올리기) · 연구 ----
c.rep("""function jobOf(o) {
  var j = o.job; if (!j) return null;
  var b = G.bases[j.b], p = b && b.plots[j.i], f = p && p.fac;
  if (!f || f.done || !f.by || f.by.indexOf(o.id) < 0 || o.st !== 'active' || o.unit !== null || o.loc !== j.b || o.f !== b.owner) { o.job = null; return null; }
  return { b: b, i: j.i, fac: f, left: Math.max(1, Math.ceil((f.need - f.prog) / f.rate)) };
}
function builders(f) {                          // 지금 이 공사를 맡고 있는 무장들
  var out = [];
  if (f && !f.done && f.by) for (var i = 0; i < f.by.length; i++) { var o = off(f.by[i]), j = o && jobOf(o); if (j && j.fac === f) out.push(o); }
  return out;
}
function freeBuilders(f, rest) {                // 담당 무장을 풀어 준다. rest = 이번 턴은 이미 일한 것으로 둔다(행동 완료 유지)
  if (!f || !f.by) return;
  for (var i = 0; i < f.by.length; i++) { var o = off(f.by[i]); if (o && o.job && G.bases[o.job.b] && G.bases[o.job.b].plots[o.job.i] && G.bases[o.job.b].plots[o.job.i].fac === f) { o.job = null; if (!rest) o.acted = false; } }
  f.by = [];
}""",
      """function facWork(f) { return f ? (f.done ? (f.up || null) : f) : null; }      // v0.36(16): 그 시설에서 벌어지고 있는 공사 — 짓는 중이면 시설 자신, 올리는 중이면 f.up, 없으면 null
function jobOf(o) {
  var j = o.job; if (!j) return null;
  if (j.tech) {                                                       // v0.36(9): 연구를 맡았다 — 그 연구가 끝나거나, 그 도시를 떠나게 되면 풀린다(연구는 이어진다)
    var TF = o.f >= 0 ? G.factions[o.f] : null, cur = TF && TF.tech ? TF.tech.cur : null;
    if (!cur || cur.id !== j.tech || cur.by !== o.id || o.st !== 'active' || o.unit !== null || o.loc !== cur.b) { o.job = null; return null; }
    return { tech: techDef(cur.id), left: cur.left, b: G.bases[cur.b] };
  }
  var b = G.bases[j.b], p = b && b.plots[j.i], f = p && p.fac, wk = facWork(f);
  if (!wk || !wk.by || wk.by.indexOf(o.id) < 0 || o.st !== 'active' || o.unit !== null || o.loc !== j.b || o.f !== b.owner) { o.job = null; return null; }
  return { b: b, i: j.i, fac: f, up: f.done ? wk : null, left: Math.max(1, Math.ceil((wk.need - wk.prog) / wk.rate)) };
}
function builders(f) {                          // 지금 이 공사를 맡고 있는 무장들
  var out = [], wk = facWork(f);
  if (wk && wk.by) for (var i = 0; i < wk.by.length; i++) { var o = off(wk.by[i]), j = o && jobOf(o); if (j && j.fac === f) out.push(o); }
  return out;
}
function freeBuilders(f, rest) {                // 담당 무장을 풀어 준다. rest = 이번 턴은 이미 일한 것으로 둔다(행동 완료 유지)
  var wk = facWork(f); if (!wk || !wk.by) return;
  for (var i = 0; i < wk.by.length; i++) { var o = off(wk.by[i]); if (o && o.job && !o.job.tech && G.bases[o.job.b] && G.bases[o.job.b].plots[o.job.i] && G.bases[o.job.b].plots[o.job.i].fac === f) { o.job = null; if (!rest) o.acted = false; } }
  wk.by = [];
}""")
# ---- 관직 ----
c.rep("""function rankOf(o) { return Math.min(RANKS.length - 1, Math.max(0, Math.floor((o.merit || 0) / RANK_STEP))); }
function rankName(o) { return RANKS[rankOf(o)]; }
function rankNext(o) { var r = rankOf(o); return r >= RANKS.length - 1 ? null : { name: RANKS[r + 1], need: (r + 1) * RANK_STEP - (o.merit || 0) }; }""",
      """function rankMerit(o) { return Math.min(RANKS.length - 1, Math.max(0, Math.floor((o.merit || 0) / RANK_STEP))); }      // 공적으로 오를 수 있는 가장 높은 품계(0.35 까지의 rankOf)
/* v0.36(50): 품계 = RANK_FREE 까지는 공적대로, 그 위는 임명받은 자리(o.rk — 임명한 세력 o.rkF, 줄기 o.tr, 더해 둔 능력의 덤 o.rb). 군주는 공적대로(자리를 차지하지 않는다).
   세력을 옮겼거나 공적이 모자라게 된 사람의 자리는 여기서 거둔다 */
function rankOf(o) {
  if (isLord(o)) return rankMerit(o);
  if (o.rk && (o.rkF !== o.f || o.st === 'dead' || o.st === 'free' || rankMerit(o) < o.rk)) rankSet(o, 0);
  return Math.max(Math.min(RANK_FREE, rankMerit(o)), o.rk || 0);
}
function trackNat(o) {                                                // 타고난 줄기: 통솔 · 무력의 큰 쪽이 지력 · 정치의 큰 쪽보다 낮지 않으면 무관(관직의 덤은 빼고 본다)
  function v(k) { return o[k] - ((o.rb && o.tr && RANK_STAT[o.tr].indexOf(k) >= 0) ? o.rb : 0); }
  return Math.max(v('ldr'), v('war')) >= Math.max(v('int'), v('pol')) ? 'm' : 'c';
}
function trackOf(o) { return o.tr || trackNat(o); }
function rankTitle(tr, r) { return (tr === 'c' ? RANKS_CIV : RANKS)[r]; }
function rankName(o) { return rankTitle(trackOf(o), rankOf(o)); }
function rankBonus(o, k) { return (o.rb && o.tr && RANK_STAT[o.tr].indexOf(k) >= 0) ? o.rb : 0; }      // 관직이 더해 준 값(능력값에 이미 들어 있다)
function rankSet(o, r, tr) {                                          // 자리에 앉히고(r > RANK_FREE) 내린다(r = 0) — 능력의 덤을 되돌리고 새로 더한다
  var k;
  if (o.rb && o.tr) for (k = 0; k < RANK_STAT[o.tr].length; k++) o[RANK_STAT[o.tr][k]] -= o.rb;
  delete o.rb; delete o.rk; delete o.rkF;
  if (!(r > RANK_FREE)) { if (tr) o.tr = tr; return; }
  o.tr = tr || trackOf(o); o.rk = r; o.rkF = o.f; o.rb = RANK_BONUS[r];
  if (o.rb) for (k = 0; k < RANK_STAT[o.tr].length; k++) o[RANK_STAT[o.tr][k]] += o.rb;
}
function rankHolders(f, tr, r) { return G.officers.filter(function (o) { return o.f === f && o.st !== 'dead' && o.rk === r && o.rkF === f && o.tr === tr && !isLord(o); }); }
function rankSeatsLeft(f, tr, r) { return RANK_SEATS[r] ? RANK_SEATS[r] - rankHolders(f, tr, r).length : 99; }
function rankPool(f) { return G.officers.filter(function (o) { return o.f === f && (o.st === 'active' || o.st === 'travel') && !isLord(o); }); }      // 임명할 수 있는 사람들
function rankErr(o, r, tr) {                                          // o 를 tr 줄기의 r 품계에 앉힐 수 없는 까닭('' = 된다)
  if (!o || o.f < 0 || isLord(o) || (o.st !== 'active' && o.st !== 'travel')) return '임명할 수 없는 사람입니다';
  if (tr !== 'm' && tr !== 'c') return '무관 · 문관 가운데 고르세요';
  if (!(r > RANK_FREE) || r >= RANKS.length) return '임명하는 자리가 아닙니다';
  if (rankMerit(o) < r) return '공적이 모자랍니다 (' + nf(r * RANK_STEP) + ' 필요 · 지금 ' + nf(o.merit || 0) + ')';
  if (!(o.rk === r && o.tr === tr) && rankSeatsLeft(o.f, tr, r) <= 0) return rankTitle(tr, r) + ' 자리가 찼습니다 (' + RANK_SEATS[r] + '자리)';
  return '';
}
function cmdAppoint(oid, r, tr) {                                     // 임명(r > RANK_FREE) · 해임(r = 0). 행동력은 들지 않는다
  var o = off(oid); if (!o || o.f < 0) return ERR('대상이 없습니다');
  if (!r) { var was = o.rk ? rankTitle(o.tr, o.rk) : ''; rankSet(o, 0); return { ok: true, off: true, was: was, name: rankName(o) }; }
  var why = rankErr(o, r, tr); if (why) return ERR(why);
  rankSet(o, r, tr); return { ok: true, name: rankTitle(tr, r), bonus: RANK_BONUS[r] };
}
/* 자동 임명: 빈 자리를, 줄기마다(타고난 줄기 — 이미 줄기를 정해 준 사람은 그 줄기), 높은 자리부터 공적이 높은 사람으로 채운다. 앉아 있는 사람을 내리지는 않는다(올리기만 한다) → 바뀐 사람 수 */
function rankAuto(f) {
  var pool = rankPool(f), n = 0;
  ['m', 'c'].forEach(function (tr) {
    for (var r = RANKS.length - 1; r > RANK_FREE; r--) {
      var left = rankSeatsLeft(f, tr, r); if (left <= 0) continue;
      var cand = pool.filter(function (o) { return trackOf(o) === tr && rankOf(o) < r && rankMerit(o) >= r; }).sort(function (x, y) { return (y.merit || 0) - (x.merit || 0) || x.id - y.id; });
      for (var i = 0; i < left && i < cand.length; i++) { rankSet(cand[i], r, tr); n++; }
    }
  });
  return n;
}
function rankNext(o) {                                                // 다음 품계와 거기까지 모자란 공적(자리를 받아야 하는 품계면 seat: true)
  var r = rankOf(o); if (r >= RANKS.length - 1) return null;
  return { name: rankTitle(trackOf(o), r + 1), need: Math.max(0, (r + 1) * RANK_STEP - (o.merit || 0)), seat: r + 1 > RANK_FREE };
}
/* v0.36 보수(15) */
function payOf(o) { return (!o || o.f < 0 || isLord(o)) ? 0 : PAY_K.base + PAY_K.per * rankOf(o); }
function payBase(o) {                                                 // 그 무장의 보수가 나가는 도시(없으면 null)
  var b = (o.st === 'active' && o.unit === null) ? G.bases[o.loc] : null;
  if (b && b.owner === o.f && b.kind === 'city') return b;
  var p = offAt(o), best = null, bd = 1e9;
  for (var i = 0; i < G.bases.length; i++) { var x = G.bases[i]; if (x.owner !== o.f || x.kind !== 'city') continue; var dd = p ? hdist(p.c, p.r, x.c, x.r) : 0; if (dd < bd) { bd = dd; best = x; } }
  return best;
}
function payMonth() {                                                 // 달이 바뀔 때: 세력마다 보수를 준다 → 내 세력에서 못 받은 사람 수
  var by = {}, i, miss = 0;
  for (i = 0; i < G.officers.length; i++) {
    var o = G.officers[i]; if (o.f < 0 || (o.st !== 'active' && o.st !== 'travel') || isLord(o) || !G.factions[o.f] || !G.factions[o.f].alive) continue;
    var b = payBase(o); if (!b) continue;
    (by[b.id] || (by[b.id] = [])).push(o);
  }
  for (var bid in by) {
    var pb = G.bases[bid], L = by[bid].sort(function (x, y) { return rankOf(y) - rankOf(x) || (y.merit || 0) - (x.merit || 0) || x.id - y.id; }), unpaid = [];
    for (i = 0; i < L.length; i++) { var pay = payOf(L[i]); if (pb.gold >= pay) pb.gold -= pay; else { unpaid.push(L[i]); if (L[i].loy < 100 || !bondOf(L[i])) L[i].loy = Math.max(0, L[i].loy - PAY_K.loy); } }
    if (unpaid.length && pb.owner === G.player && !G.aiOnly) { miss += unpaid.length; logMsg(pb.n + ' — 금이 모자라 ' + unpaid.length + '명의 보수를 주지 못했다 (충성 −' + PAY_K.loy + ': ' + unpaid.slice(0, 4).map(function (x) { return x.n; }).join(' · ') + (unpaid.length > 4 ? ' …' : '') + ')', pb.c, pb.r, pb.owner, 2); }
  }
  return miss;
}
/* v0.36 포로(39): 달이 바뀔 때 — 유지비를 내고, 아주 드물게 달아난다 */
function captiveMonth() {
  for (var i = 0; i < G.bases.length; i++) {
    var b = G.bases[i]; if (b.owner < 0 || !b.captives || !b.captives.length) continue;
    var cost = b.captives.length * CAPTIVE_K.keep, broke = b.gold < cost;
    b.gold = Math.max(0, b.gold - cost);
    b.captives.slice().forEach(function (id) {
      var t = off(id); if (!t || t.st !== 'captive') return;
      if (t.capT === undefined) t.capT = G.turn;                      // 옛 저장: 지금부터 센다
      var months = Math.floor((G.turn - t.capT) / 3), p = broke ? CAPTIVE_K.broke : Math.min(CAPTIVE_K.hi, months * CAPTIVE_K.per);
      if (!(rnd() * 100 < p)) return;
      var hadF = t.f, holder = b.owner; releaseCaptive(t);
      var back = t.f >= 0 && t.st === 'active', txt = '<b>' + b.n + '의 포로 ' + josa(t.n, '이가') + ' 달아났습니다</b>' + (back ? ' — ' + facName(t.f) + '군으로 돌아갔습니다' : ' — 자취를 감췄습니다') + (broke ? ' (금이 떨어져 옥을 지키지 못했습니다)' : '');
      logMsg(b.n + '의 포로 ' + josa(t.n, '이가') + ' 달아났다' + (back ? ' (' + facName(t.f) + '군으로)' : ''), b.c, b.r, holder, holder === G.player ? 2 : 0);
      if (!G.aiOnly && holder === G.player) ev({ t: 'news', hold: 1, warn: 1, f: holder, c: b.c, r: b.r, text: txt });
      else if (!G.aiOnly && hadF === G.player && back) ev({ t: 'news', hold: 1, f: G.player, c: b.c, r: b.r, text: '<b>' + josa(t.n, '이가') + ' ' + facName(holder) + '군의 옥(' + b.n + ')에서 빠져나와 돌아왔습니다!</b>' });
    });
  }
}
function captiveNear(b, t) { return !!t && t.st === 'captive' && t.capF === b.owner && G.bases[t.loc] && G.bases[t.loc].owner === b.owner && (t.loc === b.id || isNeighbor(b, t.loc)); }      // 이 성이나 길로 이어진 옆 성에 가둔 포로
function captivesNear(b) { var out = []; ADJ[b.id].forEach(function (e) { var nb = G.bases[e.to]; if (nb.owner === b.owner && nb.id !== b.id) nb.captives.forEach(function (id) { var t = off(id); if (t && t.capF === b.owner && out.indexOf(t) < 0) out.push(t); }); }); return out; }
/* v0.36 징병 한도(2) */
function draftCap(b) { return b.kind === 'city' ? Math.round(TROOP_CAP[b.sz] * TROOP_CAP_LV[Math.max(1, bestFacLv(b, 'barracks'))]) : 0; }""")
c.rep("  v += rankOf(o) * RANK_CAP;                                         // v0.30: 관직의 품계 × 500(0.29 까지 min(6000, floor(공적 ÷ 400) × 500) — 같은 값)",
      "  v += ((isLord(o) || trackOf(o) === 'm') ? rankOf(o) : Math.min(RANK_FREE, rankOf(o))) * RANK_CAP;      // v0.30: 품계 × 500 · v0.36: 임명받는 자리의 몫은 무관만")
# ---- 연구 ----
c.rep("""  if (a.type === 'bow' && d.type === 'halberd' && techHas(d.f, 'shield')) m *= TECH_K.shield;
  return m;""",
      """  if (a.type === 'bow' && d.type === 'halberd' && techHas(d.f, 'shield')) m *= TECH_K.shield;
  if (a.type === 'spear' && techHas(a.f, 'phalanx')) m *= TECH_K.phalanx;      // v0.36(8): 2단계
  if (a.type === 'cav' && techHas(a.f, 'charge')) m *= TECH_K.charge;
  if (d.type === 'halberd' && techHas(d.f, 'heavy')) m *= TECH_K.heavy;
  return m;""")
c.rep("""  if (!hasFac(b, t.fac)) return josa(FAC[t.fac].name, '이가') + ' 있는 도시에서 시작합니다';
  if (b.gold < t.gold) return '금이 부족합니다 (' + t.gold + ' 필요)';
  return '';
}
function cmdResearch(b, id) {
  var f = b ? b.owner : -1, why = techErr(f, id, b); if (why) return ERR(why);
  if (!needAP(f, AP.develop)) return ERR('행동력이 부족합니다');
  var t = techDef(id); b.gold -= t.gold; useAP(f, AP.develop);
  techOf(f).cur = { id: id, left: t.turns, b: b.id, t0: G.turn };
  return { ok: true, id: id, turns: t.turns };
}""",
      """  if (!hasFac(b, t.fac)) return josa(FAC[t.fac].name, '이가') + ' 있는 도시에서 시작합니다';
  if (t.flv) {                                                        // v0.36(9): 2단계는 시설이 Lv2 이상(레벨이 없는 공방은 그 도시의 대장간을 본다)
    var lf = t.fac2 || t.fac;
    if (bestFacLv(b, lf) < t.flv) return FAC[lf].name + ' Lv' + t.flv + ' 이상이 있는 도시에서 시작합니다' + (t.fac2 ? ' (' + FAC[t.fac].name + '도 함께)' : '');
  }
  if (b.gold < t.gold) return '금이 부족합니다 (' + nf(t.gold) + ' 필요)';
  return '';
}
function techWho(t) { return TECH_K.who[t.lv] || 0; }                 // 맡을 무장의 지력이나 정치가 이만큼은 되어야 한다
function techFit(o, t) { return !!o && Math.max(o.int, o.pol) >= techWho(t); }
function cmdResearch(b, id, oid) {
  var f = b ? b.owner : -1, why = techErr(f, id, b); if (why) return ERR(why);
  var t = techDef(id), os = getIdle(b, [oid]); if (!os || os.length !== 1) return ERR('맡을 무장을 고르세요');
  if (!techFit(os[0], t)) return ERR('지력이나 정치가 ' + techWho(t) + ' 이상인 무장이 맡아야 합니다');
  if (!needAP(f, AP.develop)) return ERR('행동력이 부족합니다');
  b.gold -= t.gold; useAP(f, AP.develop);
  techOf(f).cur = { id: id, left: t.turns, b: b.id, t0: G.turn, by: os[0].id };
  os[0].job = { tech: id }; markActed(os, 30);                        // 끝날 때까지 이 일에 묶인다
  return { ok: true, id: id, turns: t.turns, who: os[0].n };
}""")
c.rep("""  var t = techDef(T.cur.id), b = G.bases[T.cur.b]; T.done[t.id] = G.turn; T.cur = null;""",
      """  var t = techDef(T.cur.id), b = G.bases[T.cur.b], who = T.cur.by >= 0 ? off(T.cur.by) : null; T.done[t.id] = G.turn; T.cur = null;
  if (who && who.job && who.job.tech === t.id) { who.job = null; who.acted = false; who.merit += 60; }      // v0.36(9): 맡았던 무장이 풀려난다""")
c.rep("    if (ranged2 && u.type === 'ram') dd = Math.round(dd * TECH_K.trebMul);      // v0.31: 벽력거가 두 칸 밖에서 칠 때",
      "    if (ranged2 && u.type === 'ram') dd = Math.round(dd * trebK(u.f));      // v0.31: 벽력거가 떨어져서 칠 때 · v0.36: 대벽력거는 0.9배")
c.rep("function techDef(id) {", "function trebK(f) { return techHas(f, 'treb2') ? TECH_K.trebMul2 : TECH_K.trebMul; }\nfunction techDef(id) {")
# ---- 공사: 올리기 ----
c.rep("""      if (fc && !fc.done) {
        fc.prog += fc.rate;""",
      """      if (fc && fc.done && fc.up) {                                  // v0.36(16): 올리는 공사
        fc.up.prog += fc.up.rate;
        if (fc.up.prog >= fc.up.need) {
          var whoU = builders(fc).map(function (x) { return x.n; });
          freeBuilders(fc, false); delete fc.up; fc.lv++;
          if (f === G.player) logMsg(b.n + '의 ' + FAC[fc.t].name + ' Lv' + fc.lv + '로 증축 완료' + (whoU.length ? ' — ' + whoU.join('·') + ' 복귀' : ''), b.plots[j].c, b.plots[j].r, f, 1);
        }
      }
      if (fc && !fc.done) {
        fc.prog += fc.rate;""")
c.rep("""function cmdDemolish(b, pi) {
  if (!b.plots[pi] || !b.plots[pi].fac) return ERR('시설이 없습니다');
  var f = b.plots[pi].fac, freed = builders(f).map(function (o) { return o.id; });
  if (!f.done) freeBuilders(f, f.t0 === G.turn);""",
      """/* v0.36(16) 시설 올리기: 옆의 시설을 삼키지 않는다. 금 UP_COST · 공사량 UP_BUILD(짓기와 같은 셈) — 올리는 동안에도 지금 레벨로 돌아간다 */
function upgradeErr(b, pi) {
  var p = b.plots[pi], f = p && p.fac;
  if (!f || !f.done) return '다 지은 시설이 아닙니다';
  if (!facHasLv(f.t)) return FAC[f.t].name + '에는 레벨이 없습니다';
  if (f.lv >= 3) return '가장 높은 레벨입니다';
  if (f.up) return '이미 올리고 있습니다';
  if (b.gold < UP_COST[f.lv]) return '금이 부족합니다 (' + UP_COST[f.lv] + ' 필요)';
  return '';
}
function cmdUpgrade(b, pi, ids) {
  var why = upgradeErr(b, pi); if (why) return ERR(why);
  var f = b.plots[pi].fac, os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('담당 무장을 고르세요');
  if (!needAP(b.owner, AP.develop)) return ERR('행동력이 부족합니다');
  b.gold -= UP_COST[f.lv]; useAP(b.owner, AP.develop);
  var rate = 60 + Math.round((bestOf(os, 'pol') + sumOthers(os, 'pol') * 0.5) * 0.6);
  if (anyHas(os, '축성')) rate *= 2;
  f.up = { prog: 0, need: UP_BUILD[f.lv], rate: rate, by: os.map(function (o) { return o.id; }), t0: G.turn };
  jot('upgrade', b, f.lv + 1, f.t);
  for (var i = 0; i < os.length; i++) os[i].job = { b: b.id, i: pi };
  markActed(os, 30);
  return { ok: true, lv: f.lv + 1, turns: Math.ceil(f.up.need / rate) };
}
function cmdDemolish(b, pi) {
  if (!b.plots[pi] || !b.plots[pi].fac) return ERR('시설이 없습니다');
  var f = b.plots[pi].fac, freed = builders(f).map(function (o) { return o.id; });
  if (f.done && f.up) freeBuilders(f, f.up.t0 === G.turn);
  if (!f.done) freeBuilders(f, f.t0 === G.turn);""")
# ---- 징병 ----
c.rep("""  if (!needAP(b.owner, AP.draft)) return ERR('행동력이 부족합니다');
  var n = draftAmount(b, os);""",
      """  if (!needAP(b.owner, AP.draft)) return ERR('행동력이 부족합니다');
  var cap = draftCap(b); if (b.troops >= cap) return ERR('병력이 이 성의 한도에 찼습니다 (' + nf(cap) + ' — 성의 크기와 병영 단계)');      // v0.36(2)
  var n = Math.min(draftAmount(b, os), cap - b.troops);""")
# ---- 달마다: 보수 · 포로 · 관직 ----
c.rep("""  for (i = 0; i < G.bases.length; i++) { var gb = G.bases[i]; if (gb.kind === 'gate' && gb.owner >= 0) durHeal(gb); }
  if (newMonth && pg) logMsg('금 수입 +' + nf(pg), undefined, undefined, G.player, 1);""",
      """  for (i = 0; i < G.bases.length; i++) { var gb = G.bases[i]; if (gb.kind === 'gate' && gb.owner >= 0) durHeal(gb); }
  if (newMonth) {                                                     // v0.36: 보수(15) · 포로(39) · 자동 임명(50)
    payMonth(); captiveMonth();
    for (i = 0; i < G.factions.length; i++) if (G.factions[i].alive && (i !== G.player || G.aiOnly || G.factions[i].rankAuto !== 0)) rankAuto(i);
  }
  if (newMonth && pg) logMsg('금 수입 +' + nf(pg), undefined, undefined, G.player, 1);""")
c.rep("  o.unit = null; o.st = 'captive'; o.capF = byF; o.loc = holdBase.id; o.acted = true;",
      "  o.unit = null; o.st = 'captive'; o.capF = byF; o.loc = holdBase.id; o.acted = true; o.capT = G.turn;      // capT(v0.36): 갇힌 때")
# ---- 포로: 옆 성에서도 등용 ----
c.rep("  if (t.st === 'captive') { var i = b.captives.indexOf(t.id); if (i >= 0) b.captives.splice(i, 1); }\n  if (far) {",
      "  if (t.st === 'captive') { var hb0 = G.bases[t.loc] || b, i = hb0.captives.indexOf(t.id); if (i >= 0) hb0.captives.splice(i, 1); }      // v0.36(39): 옆 성에 가둔 포로면 그 성의 옥에서 나와 그 성의 무장이 된다\n  if (far) {")
c.rep("  if (!t || !(far || (t.loc === b.id && ((t.st === 'free') || (t.st === 'captive' && t.capF === b.owner))))) return ERR('등용할 수 없는 대상입니다');",
      "  if (!t || !(far || (t.loc === b.id && t.st === 'free') || captiveNear(b, t))) return ERR('등용할 수 없는 대상입니다');      // v0.36(39): 길로 이어진 옆 성의 포로도")
# ---- 새 판 · 옛 저장: 처음 한 번 자리를 채운다 ----
c.rep("""  for (i = 0; i < G.factions.length; i++) autoAdvisor(i);          // 군사: 처음에는 지력이 가장 높은 무장(군주 제외)
  reindex();""",
      """  for (i = 0; i < G.factions.length; i++) autoAdvisor(i);          // 군사: 처음에는 지력이 가장 높은 무장(군주 제외)
  for (i = 0; i < G.factions.length; i++) rankAuto(i); G.rk36 = 1;    // v0.36(50): 관직 — 처음의 공적대로 자리를 채운다
  reindex();""")
c.rep("""  var hadItems = !!G.items; itemsInit();""",
      """  if (!G.rk36) {                                                     // v0.36(50): 관직(옛 저장에는 없다 — 공적대로 자리를 채운다. 자리가 모자라 내려앉는 사람이 있을 수 있다)
    G.rk36 = 1; var rkN = 0; for (var rf = 0; rf < G.factions.length; rf++) if (G.factions[rf].alive) { var rn = rankAuto(rf); if (rf === G.player) rkN = rn; }
    var rcap = facCities(G.player)[0] || facBases(G.player)[0];
    logMsg('관직이 바뀌었습니다(v0.36) — 높은 자리는 수가 정해져 있고 [인재] 탭의 [관직]에서 임명합니다' + (rkN ? ' · 공적대로 ' + rkN + '명을 앉혔습니다' : '') + ' · 달마다 보수가 나갑니다', rcap ? rcap.c : undefined, rcap ? rcap.r : undefined, G.player, 2);
  }
  var hadItems = !!G.items; itemsInit();""")
c.save()

# ================================ ai.js ================================
a = F('src/ai.js')
a.rep("""    var bs = aiCities(f).filter(function (b) { return hasFac(b, t.fac) && b.gold >= t.gold * TECH_K.aiGold; });
    if (!bs.length) continue;
    bs.sort(function (x, y) { return y.gold - x.gold || x.id - y.id; });
    return cmdResearch(bs[0], t.id).ok ? 1 : 0;""",
      """    var bs = aiCities(f).filter(function (b) { return b.gold >= t.gold * TECH_K.aiGold && !techErr(f, t.id, b) && aiTechWho(b, t); });      // v0.36: 시설의 레벨 · 맡을 무장까지 본다
    if (!bs.length) continue;
    bs.sort(function (x, y) { return y.gold - x.gold || x.id - y.id; });
    return cmdResearch(bs[0], t.id, aiTechWho(bs[0], t).id).ok ? 1 : 0;""")
a.rep("function aiTech(f) {", """function aiTechWho(b, t) {                                           // 그 도시에서 연구를 맡길 사람: 자격이 되는 쉬는 무장(군주 말고) 가운데 싸움에 가장 덜 쓰이는 사람
  var os = idleOfficers(b).filter(function (o) { return !isLord(o) && techFit(o, t); }).sort(function (x, y) { return (x.ldr + x.war) - (y.ldr + y.war) || x.id - y.id; });
  return os.length ? os[0] : null;
}
function aiTech(f) {""")
a.rep("""    // 흡수합병: 부지가 다 찼으면 붙어 있는 같은 시설을 합친다
    if (F.ap >= AP.merge + 10 && b.gold >= COST.merge * 2 + 200 && !b.plots.some(function (p) { return !p.fac; })) {
      for (var mp = 0; mp < b.plots.length; mp++) {
        var mc = mergeCandidates(b, mp);
        if (!mc.length) continue;
        os = idle(); if (os.length) { os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdMerge(b, mp, mc[0], [os[0].id]); }
        break;
      }
    }""",
      """    // v0.36(16) 시설 올리기: 부지가 다 찼으면 금이 넉넉할 때 한 채씩 올린다(시장 · 농장 먼저, 낮은 레벨부터) — 0.35 까지는 흡수합병
    if (F.ap >= AP.develop + 10 && !b.plots.some(function (p) { return !p.fac; }) && !b.plots.some(function (p) { return p.fac && p.fac.up; })) {
      var ups = []; for (var mp = 0; mp < b.plots.length; mp++) { var uf = b.plots[mp].fac; if (uf && !upgradeErr(b, mp) && b.gold >= UP_COST[uf.lv] + 300) ups.push(mp); }
      ups.sort(function (x, y) { var fx = b.plots[x].fac, fy = b.plots[y].fac, px = fx.t === 'market' || fx.t === 'farm' ? 0 : 1, py = fy.t === 'market' || fy.t === 'farm' ? 0 : 1; return px - py || fx.lv - fy.lv || x - y; });
      if (ups.length) { os = idle(); if (os.length) { os.sort(function (a, c2) { return c2.pol - a.pol; }); cmdUpgrade(b, ups[0], [os[0].id]); } }
    }""")
a.save()
print('s1 ok')
