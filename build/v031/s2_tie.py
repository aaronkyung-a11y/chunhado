# -*- coding: utf-8 -*-
"""v0.31 결혼과 의형제(34) — 규칙.
   (11-28 08:44) "결혼과 의형제 시스템이 있으면 어떨까?"
   0.30 까지: 인연은 역사의 것(BONDS)뿐이고 군주와의 사이만 셌다(충성 100). 아이는 0.23 부터 태어난다(벼슬하는 남자 무장 1.5% · 군주 4.5%, 아버지만 닮는다).
   0.31: 같은 성에 있는 우리 무장 둘이 의형제를 맺거나 혼인한다(금 · 행동력).
     · 군주와 맺으면 인연(충성 100, 0.30 까지의 인연과 같다) · 무장끼리는 같은 세력에 있는 동안 충성이 100 으로 자리 잡고 남의 등용에 응하지 않는다
     · 곁에서 거듦: 내가 치는 적 부대의 곁에 의형제 · 부부(역사의 의형제 · 부부 포함)의 부대가 있으면 한 번 거든다(그 부대 통상 공격의 sup 배, 반격 없음)
     · 부부의 아이: 해마다 wedP% 로 태어나고 두 사람의 능력을 함께 물려받는다(수명을 켠 판 — 0.23 의 규칙과 같다)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""/* 인연: 군주와 깊은 사이인 무장(군주 이름 → { 무장 이름: 사이 }). 그 군주를 모시는 동안 충성이 100 에서 내려가지 않는다.""",
      """/* v0.31 결혼과 의형제: gold · ap = 맺는 데 드는 금(두 사람이 있는 성) · 행동력 · merit = 의형제를 맺을 수 있는 공적(군주는 따지지 않는다) · age = 혼인할 수 있는 나이
   sup = 곁에서 거들 때의 피해(그 부대 통상 공격의 배수) · wedP = 부부에게 한 해에 아이가 태어날 확률(%) · wifeMax = 그때 아내의 나이 · momSk = 어머니의 특기를 물려받을 확률(%p, 아버지의 것 다음)
   aiP = AI 세력이 해가 바뀔 때 한 쌍을 맺어 줄 확률(%) · aiGold = 그때 성에 있어야 하는 금(gold 의 배수) */
var TIE_K = { gold: 1000, ap: 20, merit: 1200, age: 15, sup: 0.25, wedP: 25, wifeMax: 45, momSk: 20, aiP: 30, aiGold: 3 };
var TIE_NAME = { sworn: '의형제', wed: '부부' };

/* 인연: 군주와 깊은 사이인 무장(군주 이름 → { 무장 이름: 사이 }). 그 군주를 모시는 동안 충성이 100 에서 내려가지 않는다.""")
d.save()

c = F('src/core.js')
c.rep("""/* ---------- 부대 능력 ---------- */
function uMembers(u) { return u.off.map(off); }""",
      """/* ====================== 결혼과 의형제(v0.31) ======================
   G.ties = [{ k: 'sworn' | 'wed', a, b(무장 id), y(맺은 해) }] — 직접 맺은 사이. 역사의 사이(BONDS)는 그대로 따로 있다. */
function tiesAll() { return G.ties || (G.ties = []); }
function tieDyn(a, b) {                                               // 두 사람이 직접 맺은 사이('sworn' | 'wed') — 없으면 null
  if (!a || !b || !G.ties) return null;
  for (var i = 0; i < G.ties.length; i++) { var t = G.ties[i]; if ((t.a === a.id && t.b === b.id) || (t.a === b.id && t.b === a.id)) return t.k; }
  return null;
}
function tieDynName(a, b) { var k = tieDyn(a, b); return k ? TIE_NAME[k] : null; }
function tiesOfOff(o) {                                               // 그 사람이 맺은 사이들 [{ k, o(상대), y }]
  var out = []; if (!o || !G.ties) return out;
  for (var i = 0; i < G.ties.length; i++) { var t = G.ties[i]; if (t.a === o.id) out.push({ k: t.k, o: off(t.b), y: t.y }); else if (t.b === o.id) out.push({ k: t.k, o: off(t.a), y: t.y }); }
  return out;
}
function tieMate(o) {                                                 // 같은 세력을 섬기는, 살아 있는 의형제 · 배우자(직접 맺은 사이) — 없으면 null
  if (!o || o.f < 0 || !G.ties || !G.ties.length) return null;
  var L = tiesOfOff(o);
  for (var i = 0; i < L.length; i++) { var p = L[i].o; if (p && p.st !== 'dead' && p.st !== 'hidden' && p.f === o.f) return p; }
  return null;
}
function tieHist(a, b) {                                              // 역사의 의형제 · 부부: 둘이 직접, 또는 같은 사람의 의형제끼리(관우와 장비)
  var d = bondDirect(a, b); if (d === '의형제' || d === '부부') return d;
  for (var L in BONDS) if (BONDS[L][a.n] === '의형제' && BONDS[L][b.n] === '의형제') return '의형제';
  return null;
}
function tieClose(a, b) { return (a && b && a !== b) ? (tieDynName(a, b) || tieHist(a, b)) : null; }      // 곁에서 거드는 사이(직접 맺었거나 역사의)
function swornHas(o) {                                                // 의형제를 이미 맺었는가(역사의 의형제 포함 — 상대가 세상을 떠났어도 맹세는 하나다)
  var L = tiesOfOff(o), i, k;
  for (i = 0; i < L.length; i++) if (L[i].k === 'sworn') return true;
  var m = BONDS[o.n]; if (m) for (k in m) if (m[k] === '의형제') return true;
  for (k in BONDS) if (BONDS[k][o.n] === '의형제') return true;
  return false;
}
function spouseOf(o) {                                                // 살아 있는 배우자(직접 맺은 사람 먼저, 다음은 역사의 부부)
  var L = tiesOfOff(o), i, k, p;
  for (i = 0; i < L.length; i++) if (L[i].k === 'wed' && L[i].o && L[i].o.st !== 'dead') return L[i].o;
  var m = BONDS[o.n]; if (m) for (k in m) if (m[k] === '부부') { p = offByName(k); if (p && p.st !== 'dead') return p; }
  for (k in BONDS) if (BONDS[k][o.n] === '부부') { p = offByName(k); if (p && p.st !== 'dead') return p; }
  return null;
}
function wifeOf(o) {                                                  // 아이를 낳을 수 있는 아내: 직접 맺은 배우자가 같은 세력에서 벼슬하고 있고 나이가 wifeMax 이하
  var L = tiesOfOff(o);
  for (var i = 0; i < L.length; i++) { var p = L[i].o; if (L[i].k === 'wed' && p && isWoman(p) && p.f === o.f && (p.st === 'active' || p.st === 'travel') && (!p.by || ageOf(p) <= TIE_K.wifeMax)) return p; }
  return null;
}
function tieErr(f, a, b, kind) {                                      // 맺을 수 없는 까닭('' = 맺을 수 있다)
  if (!a || !b || a === b) return '두 사람을 고르세요';
  if (kind !== 'sworn' && kind !== 'wed') return '알 수 없는 인연입니다';
  if (a.f !== f || b.f !== f || a.st !== 'active' || b.st !== 'active' || a.unit !== null || b.unit !== null) return '성에 머무는 우리 무장끼리만 맺을 수 있습니다';
  if (a.loc !== b.loc) return '두 사람이 같은 성에 있어야 합니다';
  var now = tieClose(a, b); if (now) return '이미 ' + now + ' 사이입니다';
  if (kinOf(a, b)) return '혈연 사이에는 맺지 않습니다';
  if (kind === 'sworn') {
    if (swornHas(a) || swornHas(b)) return (swornHas(a) ? a.n : b.n) + '에게는 이미 의형제가 있습니다';
    var low = (!isLord(a) && a.merit < TIE_K.merit) ? a : ((!isLord(b) && b.merit < TIE_K.merit) ? b : null);
    if (low) return low.n + '의 공적이 모자랍니다 (' + TIE_K.merit + ' 이상)';
  } else {
    if (isWoman(a) === isWoman(b)) return '혼인은 남녀 사이에 맺습니다';
    if (spouseOf(a) || spouseOf(b)) return (spouseOf(a) ? a.n : b.n) + '에게는 이미 배우자가 있습니다';
    var young = (a.by && ageOf(a) < TIE_K.age) ? a : ((b.by && ageOf(b) < TIE_K.age) ? b : null);
    if (young) return josa(young.n, '은는') + ' 아직 어립니다';
  }
  return '';
}
/* o 와 지금 맺을 수 있는 사람들(같은 성) → [{ o, kind }] — 한 사람과 둘 다 되면 혼인을 먼저 */
function tieCands(o) {
  var out = []; if (!o || o.f < 0 || o.st !== 'active' || o.unit !== null) return out;
  var os = baseOfficers(G.bases[o.loc]);
  for (var i = 0; i < os.length; i++) {
    var p = os[i]; if (p === o || p.f !== o.f) continue;
    if (!tieErr(o.f, o, p, 'wed')) out.push({ o: p, kind: 'wed' });
    if (!tieErr(o.f, o, p, 'sworn')) out.push({ o: p, kind: 'sworn' });
  }
  return out;
}
function cmdTie(f, aid, bid, kind) {
  var a = off(aid), b = off(bid), why = tieErr(f, a, b, kind); if (why) return ERR(why);
  var hb = G.bases[a.loc];
  if (!hb || hb.owner !== f) return ERR('성에 머무는 우리 무장끼리만 맺을 수 있습니다');
  if (hb.gold < TIE_K.gold) return ERR('금이 부족합니다 (' + TIE_K.gold + ' 필요)');
  if (!needAP(f, TIE_K.ap)) return ERR('행동력이 부족합니다');
  hb.gold -= TIE_K.gold; useAP(f, TIE_K.ap);
  tiesAll().push({ k: kind, a: a.id, b: b.id, y: G.year });
  if (!isLord(a)) a.loy = 100;
  if (!isLord(b)) b.loy = 100;
  logMsg(facName(f) + '군의 ' + josa(a.n, '과와') + ' ' + josa(b.n, '이가') + ' ' + (kind === 'wed' ? '혼인했다' : '의형제를 맺었다'), hb.c, hb.r, f, f === G.player ? 1 : 0);
  return { ok: true, kind: kind, a: a.id, b: b.id };
}
/* 곁에서 거듦: u 가 d 를 칠 때, d 를 칠 수 있는 자리(제 사거리 안)에 있는 우리 부대 가운데 u 의 무장과 의형제 · 부부인 무장이 든 부대 하나(여럿이면 병력이 많은 쪽). 혼란 · 위보에 걸린 부대와 수송대는 거들지 못한다 */
function unitsTie(u, s) {
  var A = uMembers(u), B = uMembers(s);
  for (var i = 0; i < A.length; i++) for (var j = 0; j < B.length; j++) { var t = tieClose(A[i], B[j]); if (t) return { label: t, of: A[i], who: B[j] }; }
  return null;
}
function tieSupport(u, d) {
  var best = null;
  for (var i = 0; i < G.units.length; i++) {
    var s = G.units[i];
    if (s === u || s.f !== u.f || s.status || s.type === 'trans' || hdist(s.c, s.r, d.c, d.r) > uRange(s)) continue;
    var t = unitsTie(u, s); if (!t) continue;
    if (!best || s.troops > best.u.troops) best = { u: s, label: t.label, of: t.of, who: t.who };
  }
  return best;
}

/* ---------- 부대 능력 ---------- */
function uMembers(u) { return u.off.map(off); }""")
# 군주와 맺은 사이는 인연이다
c.rep("""  if (!o || !L || o.id === L.id) return null;
  var m = BONDS[L.n]; if (m && m[o.n]) return m[o.n];""",
      """  if (!o || !L || o.id === L.id) return null;
  var m = BONDS[L.n]; if (m && m[o.n]) return m[o.n];
  var dt = tieDynName(o, L); if (dt) return dt;                        // v0.31: 군주와 직접 맺은 의형제 · 부부""")
c.rep("""  if (t === '혈연' || t === '의형제' || t === '부부') return true;
  if (L.dad && (L.dad === P || L.dad === Pdad)) return true;""",
      """  if (t === '혈연' || t === '의형제' || t === '부부') return true;
  var po = offByName(P); if (po && tieDyn(po, L)) return true;         // v0.31: 선대와 직접 맺은 의형제 · 부부도 한집안이다
  if (L.dad && (L.dad === P || L.dad === Pdad)) return true;""")
c.rep("""  if (bondOf(o)) return 100;""", """  if (bondOf(o) || tieMate(o)) return 100;                             // v0.31: 같은 세력에 의형제 · 배우자가 있어도""")
# 등용: 의형제 · 배우자를 두고 떠나지 않는다 / 의형제 · 배우자가 권하면 인연으로 센다
c.rep("""    if (bondOf(t)) return { p: 0, why: why, tie: tie, no: '주군과 ' + bondOf(t) };""",
      """    if (bondOf(t)) return { p: 0, why: why, tie: tie, no: '주군과 ' + bondOf(t) };
    var tm = tieMate(t); if (tm) return { p: 0, why: why, tie: tie, no: tm.n + '의 ' + tieDynName(t, tm) };      // v0.31: 같은 세력의 의형제 · 배우자를 두고 떠나지 않는다""")
c.rep("""  if (t.st === 'captive' && t.f >= 0 && G.factions[t.f].alive && bondOf(t)) p = Math.min(p, 5);""",
      """  if (t.st === 'captive' && t.f >= 0 && G.factions[t.f].alive && (bondOf(t) || tieMate(t))) p = Math.min(p, 5);""")
c.rep("""  var d = bondDirect(o, t); if (d) return { k: 'bond',""", """  var d = bondDirect(o, t) || tieDynName(o, t); if (d) return { k: 'bond',""")
c.rep("""  if (!o || o.st !== 'active' || o.unit !== null || o.f < 0 || isLord(o) || bondOf(o)) return null;""",
      """  if (!o || o.st !== 'active' || o.unit !== null || o.f < 0 || isLord(o) || bondOf(o) || tieMate(o)) return null;""")
# 곁에서 거듦
c.rep("""    var dead = hurtUnit(d, dmg, u.f, u);
    afterHit(u, d, dmg);
    res.killed = dead;""",
      """    var dead = hurtUnit(d, dmg, u.f, u);
    afterHit(u, d, dmg);
    res.killed = dead;
    if (!dead) {                                                       // v0.31: 의형제 · 부부의 부대가 곁에서 거든다(반격 없음)
      var sp = tieSupport(u, d);
      if (sp) {
        var sd = defMods(d, dmgUU(sp.u, d, TIE_K.sup, hdist(sp.u.c, sp.u.r, d.c, d.r) > 1), 'normal');
        res.sup = { id: sp.u.id, name: uName(sp.u), who: sp.who.n, of: sp.of.n, label: sp.label, dmg: sd, c: sp.u.c, r: sp.u.r };
        dead = hurtUnit(d, sd, u.f, sp.u); if (alive(sp.u)) afterHit(sp.u, d, sd);
        res.killed = dead;
      }
    }""")
c.rep("""  return { dealt: dmgBase(u, d, 1, ranged) * (uHas(d, '금강') ? 0.65 : 1) * ((critNormal(u, d) ? 1.3 : 1) + (uHas(u, '연전') ? 0.4 : 0)),""",
      """  var sp = tieSupport(u, d), supD = sp ? dmgBase(sp.u, d, 1, hdist(sp.u.c, sp.u.r, d.c, d.r) > 1) * TIE_K.sup * (uHas(d, '금강') ? 0.65 : 1) : 0;      // v0.31: 곁에서 거드는 몫
  return { dealt: dmgBase(u, d, 1, ranged) * (uHas(d, '금강') ? 0.65 : 1) * ((critNormal(u, d) ? 1.3 : 1) + (uHas(u, '연전') ? 0.4 : 0)) + supD, sup: sp ? { name: uName(sp.u), who: sp.who.n, label: sp.label, dmg: supD } : null,""")
# 부부의 아이
c.rep("""function makeKid(o, used) {""", """function makeKid(o, used, mom) {             // v0.31: mom = 어머니(직접 맺은 배우자) — 있으면 두 사람의 능력을 함께 닮는다""")
c.rep("""  function stat(k) { return clamp(Math.round(o[k] * BIRTH.inh + 60 * (1 - BIRTH.inh) + (roll(k) * 2 - 1) * BIRTH.vr), 20, 97); }""",
      """  function own(p, k) { return p[k] - itemBonus(p, k); }                  // 보물의 덤은 물려주지 않는다
  function stat(k) { return clamp(Math.round((mom ? (own(o, k) + own(mom, k)) / 2 : own(o, k)) * BIRTH.inh + 60 * (1 - BIRTH.inh) + (roll(k) * 2 - 1) * BIRTH.vr), 20, 97); }""")
c.rep("""  if (o.sk && r < BIRTH.skP) k.sk = o.sk; else if (r >= 100 - BIRTH.skR) k.sk = BIRTH.sk[Math.floor(roll('sk2') * BIRTH.sk.length)];""",
      """  if (o.sk && r < BIRTH.skP) k.sk = o.sk; else if (mom && mom.sk && r < BIRTH.skP + TIE_K.momSk) k.sk = mom.sk; else if (r >= 100 - BIRTH.skR) k.sk = BIRTH.sk[Math.floor(roll('sk2') * BIRTH.sk.length)];
  if (mom) k.mom = mom.n;""")
c.rep("""    if (omenRoll('birth|' + o.id + '|' + G.year) >= (isLord(o) ? BIRTH.lord : BIRTH.p)) continue;
    if (kidsOf(o).length >= BIRTH.kids) continue;
    if (!used) { used = {}; for (var j = 0; j < G.officers.length; j++) used[G.officers[j].n] = 1; }
    var k = makeKid(o, used); if (!k) continue;""",
      """    var wife = wifeOf(o);                                                // v0.31: 직접 맺은 부부에게는 아이가 훨씬 잘 태어난다
    if (omenRoll('birth|' + o.id + '|' + G.year) >= (wife ? TIE_K.wedP : (isLord(o) ? BIRTH.lord : BIRTH.p))) continue;
    if (kidsOf(o).length >= BIRTH.kids) continue;
    if (!used) { used = {}; for (var j = 0; j < G.officers.length; j++) used[G.officers[j].n] = 1; }
    var k = makeKid(o, used, wife); if (!k) continue;""")
c.rep("""  logMsg(fa.n + '에게 ' + w + ' ' + josa(k.n, '이가') + ' 태어났다', p.c, p.r, fa.f, mine ? 1 : 0);
  if (mine && !G.aiOnly) ev({ t: 'news', f: fa.f, c: p.c, r: p.r, text: '<b>' + fa.n + '에게 ' + w + ' ' + josa(k.n, '이가') + ' 태어났습니다</b> — ' + k.y + '년에 장성합니다' });""",
      """  var par = k.mom ? josa(fa.n, '과와') + ' ' + k.mom : fa.n;                 // v0.31: 부부의 아이는 두 사람의 이름으로
  logMsg(par + '에게 ' + w + ' ' + josa(k.n, '이가') + ' 태어났다', p.c, p.r, fa.f, mine ? 1 : 0);
  if (mine && !G.aiOnly) ev({ t: 'news', f: fa.f, c: p.c, r: p.r, text: '<b>' + par + '에게 ' + w + ' ' + josa(k.n, '이가') + ' 태어났습니다</b> — ' + k.y + '년에 장성합니다' });""")
c.save()

b = F('src/bios.js')
b.rep("""function kidBio(o) { return o.dad + '의 ' + (o.sex === 'f' ? '딸' : '아들') + '. '""",
      """function kidBio(o) { return (o.mom ? josa(o.dad, '과와') + ' ' + o.mom : o.dad) + '의 ' + (o.sex === 'f' ? '딸' : '아들') + '. '""")
b.save()

a = F('src/ai.js')
a.rep("""function aiPoachScore(o) {""",
      """/* v0.31: 해가 바뀔 때 aiP% 로, 금이 넉넉한 성에 함께 있는 두 사람을 맺어 준다(혼인 먼저) */
function aiTies(f) {
  if (!(G.xun === 0 && G.month === 1) || omenRoll('tie|' + f + '|' + G.year) >= TIE_K.aiP) return 0;
  if (G.factions[f].ap < TIE_K.ap + 20) return 0;
  var bs = aiCities(f);
  for (var bi = 0; bi < bs.length; bi++) {
    var b = bs[bi]; if (b.gold < TIE_K.gold * TIE_K.aiGold) continue;
    var os = baseOfficers(b);
    for (var i = 0; i < os.length; i++) for (var j = i + 1; j < os.length; j++) {
      var kind = !tieErr(f, os[i], os[j], 'wed') ? 'wed' : (!tieErr(f, os[i], os[j], 'sworn') ? 'sworn' : '');
      if (kind) return cmdTie(f, os[i].id, os[j].id, kind).ok ? 1 : 0;
    }
  }
  return 0;
}
function aiPoachScore(o) {""")
a.rep("""      aiItems(f);                                                  // v0.31 보물""",
      """      aiItems(f); aiTies(f);                                       // v0.31 보물 · 의형제와 혼인""")
a.save()
print('s2_tie ok')
