# -*- coding: utf-8 -*-
"""v0.31 보물과 명마(16) — 규칙.
   (11-26 23:06 "더 할 만한거?" 에 낸 안 a 에 대한 답 23:10) "abc 먼저하고 그 다음에 e 를 하는데 …"
   무기(무력) · 명마(사로잡히지 않는다) · 서책(지력 · 통솔 · 정치) · 옥새(매력). 한 사람이 갈래마다 하나씩 가진다.
   시대의 해에 그 물건을 쥐고 있던 사람이 가지고 시작하고, 주인이 없으면 어느 도시에 숨어 있다(탐색으로 찾는다).
   사로잡으면 잡은 세력의 보물고로, 죽으면 제 세력의 보물고로(군주는 뒤를 잇는 사람에게). 보물고의 것은 하사하고, 준 것은 회수한다.
   능력의 덤은 무장의 능력값에 그대로 더하고 뺀다(100 을 넘을 수 있다) — 능력을 읽는 곳을 하나하나 고치지 않는다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

# ------------------------------------------------------------------ data.js
d = F('src/data.js')
d.rep("""/* 인연: 군주와 깊은 사이인 무장(군주 이름 → { 무장 이름: 사이 }). 그 군주를 모시는 동안 충성이 100 에서 내려가지 않는다.""",
      """/* v0.31 보물과 명마. k = 갈래(w 무기 · h 명마 · b 서책 · s 옥새) — 한 사람이 갈래마다 하나씩 가진다.
   war · int · ldr · pol · cha = 가진 사람의 능력에 더하는 값(100 을 넘을 수 있다). 명마는 능력을 올리지 않는다 — 부대가 궤멸하거나 성이 떨어져도 사로잡히지 않는다(달아날 제 거점이 있을 때).
   own = [[해, 이름], …]: 시대의 해 이하인 마지막 줄의 사람이 그 판에 살아 있으면 그가 쥐고 시작한다. 없으면 at 의 도시에 숨어 있다(탐색으로 찾는다). */
var ITEMS = [
  { id: 'w01', n: '방천화극',   k: 'w', war: 4, own: [[0, '여포']], at: '하비' },
  { id: 'w02', n: '청룡언월도', k: 'w', war: 3, own: [[0, '관우']], at: '강릉' },
  { id: 'w03', n: '장팔사모',   k: 'w', war: 3, own: [[0, '장비']], at: '강주' },
  { id: 'w04', n: '자웅일대검', k: 'w', war: 2, own: [[0, '유비']], at: '성도' },
  { id: 'w05', n: '의천검',     k: 'w', war: 3, own: [[0, '조조']], at: '허창' },
  { id: 'w06', n: '청강검',     k: 'w', war: 3, own: [[208, '조운']], at: '양양' },
  { id: 'w07', n: '고정도',     k: 'w', war: 2, own: [[0, '손견'], [192, '손책'], [200, '손권']], at: '오' },
  { id: 'w08', n: '쌍철극',     k: 'w', war: 3, own: [[0, '전위']], at: '완' },
  { id: 'w09', n: '철척사모',   k: 'w', war: 2, own: [[0, '정보']], at: '시상' },
  { id: 'w10', n: '대부',       k: 'w', war: 2, own: [[0, '서황']], at: '홍농' },
  { id: 'w11', n: '삼첨도',     k: 'w', war: 2, own: [[0, '기령']], at: '수춘' },
  { id: 'w12', n: '유성추',     k: 'w', war: 2, own: [[0, '왕쌍']], at: '천수' },
  { id: 'h01', n: '적토',       k: 'h', own: [[0, '여포'], [199, '관우']], at: '무위' },
  { id: 'h02', n: '적로',       k: 'h', own: [[201, '유비']], at: '신야' },
  { id: 'h03', n: '절영',       k: 'h', own: [[0, '조조']], at: '진류' },
  { id: 'h04', n: '대완마',     k: 'h', own: [], at: '안정' },
  { id: 'b01', n: '맹덕신서',   k: 'b', int: 2, own: [[196, '조조']], at: '업' },
  { id: 'b02', n: '손자병법',   k: 'b', ldr: 3, own: [], at: '건업' },
  { id: 'b03', n: '태평요술',   k: 'b', int: 3, own: [[0, '장각']], at: '남피' },
  { id: 'b04', n: '병법이십사편', k: 'b', ldr: 3, own: [[207, '제갈량']], at: '한중' },
  { id: 'b05', n: '춘추좌씨전', k: 'b', int: 2, own: [[0, '관우']], at: '평원' },
  { id: 'b06', n: '둔갑천서',   k: 'b', int: 3, own: [[0, '좌자']], at: '여강' },
  { id: 'b07', n: '육도삼략',   k: 'b', ldr: 2, own: [], at: '북해' },
  { id: 'b08', n: '전국책',     k: 'b', pol: 3, own: [], at: '장안' },
  { id: 's01', n: '옥새',       k: 's', cha: 5, own: [[191, '손견'], [193, '원술'], [199, '조조'], [220, '조비'], [226, '조예']], at: '낙양' }
];
var ITEM_KIND = { w: '무기', h: '명마', b: '서책', s: '옥새' };
var ITEM_STATS = [['war', '무력'], ['int', '지력'], ['ldr', '통솔'], ['pol', '정치'], ['cha', '매력']];
/* find = 숨은 보물이 있는 도시에서 탐색 한 번에 찾을 확률(%, 안력은 두 배 — 숨은 인재를 찾지 못했을 때 굴린다) · give = 하사하면 오르는 충성 · take = 회수하면 내리는 충성(인연이 있으면 내리지 않는다) */
var ITEM_K = { find: 30, give: 12, take: 20 };

/* 인연: 군주와 깊은 사이인 무장(군주 이름 → { 무장 이름: 사이 }). 그 군주를 모시는 동안 충성이 100 에서 내려가지 않는다.""")
d.save()

# ------------------------------------------------------------------ core.js
c = F('src/core.js')
c.rep("""/* ---------- 부대 능력 ---------- */
function uMembers(u) { return u.off.map(off); }""",
      """/* ====================== 보물과 명마(v0.31) ======================
   G.items[id] = { o 가진 무장(없으면 −1), f 보물고의 세력(없으면 −1), b 숨어 있는 도시(없으면 −1) } — 셋 가운데 하나만 0 이상이다.
   능력의 덤은 무장의 능력값(o.war …)에 그대로 더하고 뺀다: itemPut · itemDrop 만이 그 일을 한다. */
function itemsAll() { return G.items || (G.items = {}); }
function itemDef(id) { for (var i = 0; i < ITEMS.length; i++) if (ITEMS[i].id === id) return ITEMS[i]; return null; }
function itemsOf(o) { var out = [], I = G.items; if (!o || !I) return out; for (var i = 0; i < ITEMS.length; i++) { var r = I[ITEMS[i].id]; if (r && r.o === o.id) out.push(ITEMS[i]); } return out; }
function itemsOfFac(f) { var out = [], I = G.items; if (!I || f < 0) return out; for (var i = 0; i < ITEMS.length; i++) { var r = I[ITEMS[i].id]; if (r && r.o < 0 && r.f === f) out.push(ITEMS[i]); } return out; }
function itemsHiddenAt(b) { var out = [], I = G.items; if (!I || !b) return out; for (var i = 0; i < ITEMS.length; i++) { var r = I[ITEMS[i].id]; if (r && r.o < 0 && r.f < 0 && r.b === b.id) out.push(ITEMS[i]); } return out; }
function itemHas(o, kind) { var L = itemsOf(o); for (var i = 0; i < L.length; i++) if (L[i].k === kind) return true; return false; }
function itemBonus(o, k) { var v = 0, L = itemsOf(o); for (var i = 0; i < L.length; i++) v += L[i][k] || 0; return v; }      // 보물이 더해 준 값(능력값에 이미 들어 있다)
function itemHolder(it) { var r = G.items && G.items[it.id]; return (r && r.o >= 0) ? off(r.o) : null; }
function itemFx(it) {                                                // 효과 한 줄
  if (it.k === 'h') return '사로잡히지 않음';
  var s = []; for (var i = 0; i < ITEM_STATS.length; i++) if (it[ITEM_STATS[i][0]]) s.push(ITEM_STATS[i][1] + ' +' + it[ITEM_STATS[i][0]]);
  return s.join(' · ');
}
function itemDrop(it) {                                              // 가진 사람에게서 뗀다(능력을 되돌린다)
  var r = itemsAll()[it.id]; if (!r || r.o < 0) return;
  var o = off(r.o); if (o) for (var i = 0; i < ITEM_STATS.length; i++) { var k = ITEM_STATS[i][0]; if (it[k]) o[k] -= it[k]; }
  r.o = -1;
}
function itemPut(it, o) {                                            // 무장에게 쥐여 준다
  var r = itemsAll()[it.id] || (G.items[it.id] = { o: -1, f: -1, b: -1 });
  itemDrop(it); r.o = o.id; r.f = -1; r.b = -1;
  for (var i = 0; i < ITEM_STATS.length; i++) { var k = ITEM_STATS[i][0]; if (it[k]) o[k] += it[k]; }
}
function itemToFac(it, f) { var r = itemsAll()[it.id] || (G.items[it.id] = { o: -1, f: -1, b: -1 }); itemDrop(it); r.f = f; r.b = -1; }
function itemHide(it, bid) {                                          // 도시에 숨긴다(관문이면 가까운 도시)
  var r = itemsAll()[it.id] || (G.items[it.id] = { o: -1, f: -1, b: -1 }); itemDrop(it); r.f = -1;
  var b = G.bases[bid]; if (!b) { bid = baseByName(it.at); b = G.bases[bid]; }
  r.b = (b && b.kind === 'city') ? b.id : (b ? nearestCity(b.c, b.r).id : 0);
}
function itemOwner0(it) {                                             // 시대의 해에 그 물건을 쥐고 있던 사람(그 판에 살아 있을 때) — 없으면 null
  var y = SCENARIO.year, who = null;
  for (var i = 0; i < it.own.length; i++) if (it.own[i][0] <= y) who = it.own[i][1];
  var o = who ? offByName(who) : null;
  return (o && o.st !== 'dead' && !itemHas(o, it.k)) ? o : null;
}
function itemsInit() {                                                // 아직 없는 것만 만든다(새 판 · 옛 저장 · 뒤에 물건이 늘었을 때) → 만든 수
  var I = itemsAll(), n = 0;
  for (var i = 0; i < ITEMS.length; i++) {
    var it = ITEMS[i]; if (I[it.id]) continue;
    var o = itemOwner0(it);
    I[it.id] = { o: -1, f: -1, b: -1 }; n++;
    if (o) itemPut(it, o); else itemHide(it, baseByName(it.at));
  }
  return n;
}
/* 사로잡혔다: 가진 것을 잡은 세력이 거둔다 */
function itemsSeize(o, byF) {
  var L = itemsOf(o); if (!L.length) return;
  var p = offAt(o), names = L.map(function (x) { return x.n; }).join(' · ');
  for (var i = 0; i < L.length; i++) { if (byF >= 0 && G.factions[byF] && G.factions[byF].alive) itemToFac(L[i], byF); else itemHide(L[i], o.loc); }
  if (byF === G.player && !G.aiOnly) { logMsg('전리품 — ' + o.n + '의 ' + names + ' (보물고로)', p.c, p.r, G.player, 2); ev({ t: 'news', f: G.player, c: p.c, r: p.r, text: '<b>전리품</b> — 사로잡은 ' + o.n + '에게서 <b>' + names + '</b>' + josa(names, '을를').slice(names.length) + ' 거두었습니다. 보물고에서 하사할 수 있습니다' }); }
  else if (o.f === G.player && !G.aiOnly) logMsg(josa(o.n, '이가') + ' 사로잡혀 ' + josa(names, '을를') + ' 빼앗겼다', p.c, p.r, G.player, 2);
}
/* 세상을 떠났다(또는 베였다): f 가 살아 있는 세력이면 그 보물고로, 아니면 머물던 도시에 숨는다 */
function itemsLeave(o, f) {
  var L = itemsOf(o); if (!L.length) return;
  var live = f >= 0 && G.factions[f] && G.factions[f].alive, loc = cityOf(o.loc >= 0 ? o.loc : 0);
  for (var i = 0; i < L.length; i++) { if (live) itemToFac(L[i], f); else itemHide(L[i], loc); }
  if (live && f === G.player && !G.aiOnly) logMsg(o.n + '의 ' + L.map(function (x) { return x.n; }).join(' · ') + ' — 보물고로 들어왔다', undefined, undefined, G.player, 1);
}
/* 군주가 세상을 떠났다: 뒤를 잇는 사람이 물려받는다(같은 갈래를 이미 가졌으면 보물고로). 이을 사람이 없으면 그 도시에 숨는다 */
function itemsInherit(old, h, f) {
  var L = itemsOf(old); if (!L.length) return;
  var loc = cityOf(old.loc >= 0 ? old.loc : 0);
  for (var i = 0; i < L.length; i++) { itemDrop(L[i]); if (!h) itemHide(L[i], loc); else if (itemHas(h, L[i].k)) itemToFac(L[i], f); else itemPut(L[i], h); }
}
/* 세력이 사라졌다: 보물고의 것은 무너뜨린 세력이 거둔다(없으면 마지막 거점의 도시에 숨는다) */
function itemsFall(f, byF, bid) {
  var L = itemsOfFac(f); if (!L.length) return;
  var win = byF !== undefined && byF >= 0 && G.factions[byF] && G.factions[byF].alive;
  for (var i = 0; i < L.length; i++) { if (win) itemToFac(L[i], byF); else itemHide(L[i], (bid !== undefined && bid >= 0) ? bid : baseByName(L[i].at)); }
  if (win && byF === G.player && !G.aiOnly) logMsg(facName(f) + '군의 보물고 — ' + L.map(function (x) { return x.n; }).join(' · ') + josa(L[L.length - 1].n, '을를').slice(L[L.length - 1].n.length) + ' 거두었다', undefined, undefined, G.player, 2);
}
/* 하사 · 회수(행동력 AP.reward). 하사하면 충성 +give, 회수하면 −take(군주 · 인연이 있는 사람은 그대로) */
function itemGiveErr(f, it, o) {
  var r = it && G.items && G.items[it.id];
  if (!r || r.o >= 0 || r.f !== f) return '보물고에 없는 물건입니다';
  if (!o || o.f !== f || !(o.st === 'active' || o.st === 'travel')) return '우리 무장을 고르세요';
  if (itemHas(o, it.k)) return '이미 ' + josa(ITEM_KIND[it.k], '을를') + ' 가지고 있습니다';
  return '';
}
function cmdItemGive(f, iid, oid) {
  var it = itemDef(iid), o = off(oid), why = itemGiveErr(f, it, o); if (why) return ERR(why);
  if (!needAP(f, AP.reward)) return ERR('행동력이 부족합니다');
  useAP(f, AP.reward);
  var l0 = o.loy; itemPut(it, o);
  if (!isLord(o)) o.loy = Math.min(100, o.loy + ITEM_K.give);
  return { ok: true, loy: o.loy - l0, o: o.id, it: it.id };
}
function cmdItemTake(f, iid) {
  var it = itemDef(iid), o = it ? itemHolder(it) : null;
  if (!o || o.f !== f || !(o.st === 'active' || o.st === 'travel')) return ERR('우리 무장이 가진 물건이 아닙니다');
  if (!needAP(f, AP.reward)) return ERR('행동력이 부족합니다');
  useAP(f, AP.reward);
  var l0 = o.loy; itemToFac(it, f);
  if (!isLord(o) && !bondOf(o)) o.loy = Math.max(0, o.loy - ITEM_K.take);
  return { ok: true, loy: o.loy - l0, o: o.id, it: it.id };
}
/* 보물고의 물건 it 을 누구에게 주면 좋은가(AI · 추천): 무기 = 무력, 서책 = 그 책이 올리는 능력, 명마 · 옥새 = 군주 먼저(명마는 그다음 통솔 + 무력) — 그 갈래를 아직 갖지 않은 사람 가운데 */
function itemBestFor(f, it) {
  var F = G.factions[f], L = F ? off(F.lord) : null, key = it.k === 'w' ? 'war' : (it.int ? 'int' : (it.ldr ? 'ldr' : (it.pol ? 'pol' : 'cha'))), best = null, bv = -1;
  if ((it.k === 'h' || it.k === 's') && L && L.st === 'active' && !itemHas(L, it.k)) return L;
  if (it.k === 's') return null;
  for (var i = 0; i < G.officers.length; i++) {
    var o = G.officers[i]; if (o.f !== f || o.st !== 'active' || itemHas(o, it.k)) continue;
    var v = it.k === 'h' ? o.ldr + o.war : o[key];
    if (v > bv) { bv = v; best = o; }
  }
  return best;
}

/* ---------- 부대 능력 ---------- */
function uMembers(u) { return u.off.map(off); }""")
# 사로잡힘
c.rep("""function captureOfficer(o, byF, holdBase) {
  o.unit = null; o.st = 'captive'; o.capF = byF; o.loc = holdBase.id; o.acted = true;""",
      """function captureOfficer(o, byF, holdBase) {
  itemsSeize(o, byF);                                                // v0.31: 가진 보물은 잡은 세력이 거둔다
  o.unit = null; o.st = 'captive'; o.capF = byF; o.loc = holdBase.id; o.acted = true;""")
c.rep("""    if (hold && !isLord(o) && chance(capP * (u._capMul || 1))) {""",
      """    if (hold && !isLord(o) && !itemHas(o, 'h') && chance(capP * (u._capMul || 1))) {      // v0.31: 명마를 가진 사람은 사로잡히지 않는다""")
c.rep("""      else if (chance(uHas(u, '포박') ? 60 : 40) || !otherBases) { captureOfficer(o, u.f, b); }""",
      """      else if ((chance(uHas(u, '포박') ? 60 : 40) && !itemHas(o, 'h')) || !otherBases) { captureOfficer(o, u.f, b); }      // v0.31: 명마(달아날 제 거점이 있을 때)""")
# 죽음
c.rep("""  o.st = 'dead'; o.died = G.year; o.unit = null; o.capF = -1; o.f = -1; o.job = null; delete o.sick;
  if (!F || !F.alive) return;""",
      """  itemsLeave(o, cap ? -1 : f);                                       // v0.31: 가진 보물은 제 세력의 보물고로
  o.st = 'dead'; o.died = G.year; o.unit = null; o.capF = -1; o.f = -1; o.job = null; delete o.sick;
  if (!F || !F.alive) return;""")
c.rep("""  old.st = 'dead'; old.died = G.year; old.unit = null; old.capF = -1; old.f = -1; old.job = null; delete old.sick;
  if (!h) {""",
      """  itemsInherit(old, h, f);                                           // v0.31: 보물은 뒤를 잇는 사람에게
  old.st = 'dead'; old.died = G.year; old.unit = null; old.capF = -1; old.f = -1; old.job = null; delete old.sick;
  if (!h) {""")
c.rep("""    if (o.st === 'hidden') { if (lifeDue(o)) { o.st = 'dead'; o.died = G.year; } continue; }""",
      """    if (o.st === 'hidden') { if (lifeDue(o)) { itemsLeave(o, -1); o.st = 'dead'; o.died = G.year; } continue; }""")
c.rep("""  if (action === 'execute') { var i = b.captives.indexOf(t.id); if (i >= 0) b.captives.splice(i, 1); t.st = 'dead';""",
      """  if (action === 'execute') { var i = b.captives.indexOf(t.id); if (i >= 0) b.captives.splice(i, 1); itemsLeave(t, b.owner); t.st = 'dead';""")
c.rep("""  if (facBases(f).length > 0) return;
  F.alive = false;""",
      """  if (facBases(f).length > 0) return;
  F.alive = false;
  itemsFall(f, byF, bid);                                            // v0.31: 보물고""")
# 탐색
c.rep("""  if (omenRoll('g|' + key) < 35) { var g = (5 + Math.floor(omenRoll('q|' + key) / 100 * 16)) * 10; b.gold += g; return { ok: true, gold: g }; }
  return { ok: true };""",
      """  var hi = itemsHiddenAt(b);                                         // v0.31: 숨은 보물
  if (hi.length && omenRoll('i|' + key) < ITEM_K.find * (o.sk === '안력' ? 2 : 1)) { var it = hi[Math.min(hi.length - 1, Math.floor(omenRoll('j|' + key) / 100 * hi.length))]; itemToFac(it, b.owner); return { ok: true, item: it.id }; }
  if (omenRoll('g|' + key) < 35) { var g = (5 + Math.floor(omenRoll('q|' + key) / 100 * 16)) * 10; b.gold += g; return { ok: true, gold: g }; }
  return { ok: true };""")
# 새 판 · 옛 저장
c.rep("""  for (i = 0; i < G.officers.length; i++) { var lo = G.officers[i]; if (lo.f >= 0 && G.factions[lo.f].lord !== lo.id) lo.loy = loyNat(lo); }   // 군주가 정해진 뒤에 매긴다""",
      """  itemsInit();                                                     // v0.31: 보물과 명마 — 충성을 매기기 전에 나눈다(옥새를 쥔 군주의 매력 +5 가 처음 충성에도 들도록. 뒤에 두면 그 세력의 무장은 '자리 잡는 값'보다 1 낮게 시작한다 — tests/loy8.js 가 잡았다)
  for (i = 0; i < G.officers.length; i++) { var lo = G.officers[i]; if (lo.f >= 0 && G.factions[lo.f].lord !== lo.id) lo.loy = loyNat(lo); }   // 군주가 정해진 뒤에 매긴다""")
c.rep("""  for (var fi = 0; fi < G.factions.length; fi++) if (G.factions[fi].adv === undefined) {""",
      """  var hadItems = !!G.items; itemsInit();                                 // v0.31: 보물과 명마(옛 저장에는 없다 — 새 판과 같은 법으로 나눈다. 뒤에 물건이 늘면 그것만 더한다)
  if (!hadItems) {
    var icap = facCities(G.player)[0] || facBases(G.player)[0], imine = ITEMS.filter(function (x) { var ih = itemHolder(x); return ih && ih.f === G.player; }).length;
    logMsg('보물과 명마가 생겼습니다(v0.31) — 천하에 ' + ITEMS.length + '가지' + (imine ? ' · 우리 무장이 가진 것 ' + imine + '가지' : '') + '. 주인 없는 것은 탐색으로 찾습니다', icap ? icap.c : undefined, icap ? icap.r : undefined, G.player, 1);
  }
  for (var fi = 0; fi < G.factions.length; fi++) if (G.factions[fi].adv === undefined) {""")
c.save()

# ------------------------------------------------------------------ ai.js
a = F('src/ai.js')
a.rep("""function aiPoachScore(o) {""",
      """/* v0.31: 보물고의 것을 알맞은 사람에게 준다(턴마다 하나, 행동력을 쓰지 않는다) */
function aiItems(f) {
  var L = itemsOfFac(f);
  for (var i = 0; i < L.length; i++) {
    var o = itemBestFor(f, L[i]); if (!o) continue;
    itemPut(L[i], o); if (!isLord(o)) o.loy = Math.min(100, o.loy + ITEM_K.give);
    return 1;
  }
  return 0;
}
function aiPoachScore(o) {""")
a.rep("""      aiDefense(f); aiCaptives(f); aiPoach(f); aiInternal(f); aiOffense(f); aiLogistics(f);""",
      """      aiItems(f);                                                  // v0.31 보물
      aiDefense(f); aiCaptives(f); aiPoach(f); aiInternal(f); aiOffense(f); aiLogistics(f);""")
a.save()
print('s1_item ok')
