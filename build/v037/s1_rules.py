# -*- coding: utf-8 -*-
"""v0.37 규칙: 12 의형제는 셋까지 한 무리 · 혼인은 수를 묶지 않는다 / 27 아이가 장성하면 알린다 / 51 아이의 태어난 곳 / 14 신무장"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""var TIE_K = { gold: 1000, ap: 20, merit: 1200, age: 15, sup: 0.25, wedP: 25, wifeMax: 45, momSk: 20, aiP: 30, aiGold: 3 };""",
"""var TIE_K = { gold: 1000, ap: 20, merit: 1200, age: 15, sup: 0.25, wedP: 25, wifeMax: 45, momSk: 20, aiP: 30, aiGold: 3, sworn: 3 };      // v0.37(12): sworn = 의형제 한 무리의 사람 수
/* v0.37(14) 신무장: 직접 만든 무장. n = 한 판에 내보낼 수 있는 수 · sum = 다섯 능력의 합의 위 · lo ~ hi = 능력 하나의 범위 · apt = 적성 점수의 합의 위(S 3 · A 2 · B 1 · C 0) · age = 새 판에서의 나이 · life = 수명(세는나이)의 범위
   por = 초상의 열쇠들(그림 묶음 n37 — 남 20 · 여 10). 특기는 CUSTOM_SK 가운데 하나(없어도 된다) */
var CUSTOM_K = { n: 30, sum: 400, lo: 30, hi: 100, apt: 10, age: 25, life: [60, 75] };
var CUSTOM_POR = (function () { var a = [], i; for (i = 1; i <= 20; i++) a.push('n37m' + (i < 10 ? '0' : '') + i); for (i = 1; i <= 10; i++) a.push('n37f' + (i < 10 ? '0' : '') + i); return a; })();""")
d.save()

c = F('src/core.js')
# ---- 12 의형제: 셋까지 한 무리 ----
c.rep("""function swornHas(o) {                                                // 의형제를 이미 맺었는가(역사의 의형제 포함 — 상대가 세상을 떠났어도 맹세는 하나다)
  var L = tiesOfOff(o), i, k;
  for (i = 0; i < L.length; i++) if (L[i].k === 'sworn') return true;
  var m = BONDS[o.n]; if (m) for (k in m) if (m[k] === '의형제') return true;
  for (k in BONDS) if (BONDS[k][o.n] === '의형제') return true;
  return false;
}""",
"""/* v0.37(12) 의형제는 TIE_K.sworn(셋)까지 한 무리다 — 무리 안에서는 모두가 서로 의형제(도원결의). 세상을 떠난 사람도 무리에 남는다(맹세는 하나다) */
function swornDirect(o) {                                             // o 와 직접 맺었거나 역사에서 의형제인 사람들
  var out = [], L = tiesOfOff(o), i, k, q;
  function add(x) { if (x && x !== o && out.indexOf(x) < 0) out.push(x); }
  for (i = 0; i < L.length; i++) if (L[i].k === 'sworn') add(L[i].o);
  var m = BONDS[o.n]; if (m) for (k in m) if (m[k] === '의형제') add(offByName(k));
  for (k in BONDS) if (BONDS[k][o.n] === '의형제') { add(offByName(k)); for (q in BONDS[k]) if (BONDS[k][q] === '의형제') add(offByName(q)); }
  return out;
}
function swornGroup(o) {                                              // o 가 든 무리(o 부터)
  var g = [o], i = 0, j, d2;
  while (i < g.length) { d2 = swornDirect(g[i++]); for (j = 0; j < d2.length; j++) if (g.indexOf(d2[j]) < 0) g.push(d2[j]); }
  return g;
}
function swornHas(o) {                                                // 의형제가 이미 있는가(역사의 의형제 포함 — 이름만 전하는 사람이어도)
  if (swornGroup(o).length > 1) return true;
  var m = BONDS[o.n], k; if (m) for (k in m) if (m[k] === '의형제') return true;
  for (k in BONDS) if (BONDS[k][o.n] === '의형제') return true;
  return false;
}
function swornFull(o) { return swornGroup(o).length >= TIE_K.sworn; }   // 무리가 다 찼는가""")
c.rep("""  if (kind === 'sworn') {
    if (swornHas(a) || swornHas(b)) return (swornHas(a) ? a.n : b.n) + '에게는 이미 의형제가 있습니다';
    var low =""",
"""  if (kind === 'sworn') {
    var ga = swornGroup(a), gb = swornGroup(b), gi, gj;                // v0.37(12): 두 사람의 무리를 합쳐 TIE_K.sworn 명까지
    if (ga.length + gb.length > TIE_K.sworn) { var big = ga.length >= gb.length ? ga : gb; return '의형제는 ' + TIE_K.sworn + '명까지 한 무리입니다 (' + big.map(function (x) { return x.n; }).join(' · ') + ')'; }
    for (gi = 0; gi < ga.length; gi++) for (gj = 0; gj < gb.length; gj++) {
      if (kinOf(ga[gi], gb[gj])) return josa(ga[gi].n, '과와') + ' ' + josa(gb[gj].n, '은는') + ' 혈연입니다';
      if (tieClose(ga[gi], gb[gj]) === '부부') return josa(ga[gi].n, '과와') + ' ' + josa(gb[gj].n, '은는') + ' 부부입니다';
    }
    var low =""")
c.rep("""    if (spouseOf(a) || spouseOf(b)) return (spouseOf(a) ? a.n : b.n) + '에게는 이미 배우자가 있습니다';""",
"""    var bride = isWoman(a) ? a : b;                                    // v0.37(12): 혼인의 수는 묶지 않는다 — 다만 아내에게는 살아 있는 남편이 한 사람이다
    if (spouseOf(bride)) return bride.n + '에게는 이미 배우자가 있습니다';""")
c.rep("""  hb.gold -= TIE_K.gold; useAP(f, TIE_K.ap);
  tiesAll().push({ k: kind, a: a.id, b: b.id, y: G.year });
  if (!isLord(a)) a.loy = 100;
  if (!isLord(b)) b.loy = 100;
  logMsg(facName(f) + '군의 ' + josa(a.n, '과와') + ' ' + josa(b.n, '이가') + ' ' + (kind === 'wed' ? '혼인했다' : '의형제를 맺었다'), hb.c, hb.r, f, f === G.player ? 1 : 0);
  return { ok: true, kind: kind, a: a.id, b: b.id };""",
"""  hb.gold -= TIE_K.gold; useAP(f, TIE_K.ap);
  var also = [];
  if (kind === 'sworn') {                                              // v0.37(12): 두 사람의 무리가 하나가 된다 — 서로 모두 의형제
    var ga = swornGroup(a), gb = swornGroup(b), gi, gj;
    for (gi = 0; gi < ga.length; gi++) for (gj = 0; gj < gb.length; gj++) if (!tieClose(ga[gi], gb[gj])) tiesAll().push({ k: 'sworn', a: ga[gi].id, b: gb[gj].id, y: G.year });
    ga.concat(gb).forEach(function (x) { if (x !== a && x !== b) { also.push(x.id); if (x.f === f && !isLord(x) && x.st !== 'dead') x.loy = 100; } });
  } else tiesAll().push({ k: kind, a: a.id, b: b.id, y: G.year });
  if (!isLord(a)) a.loy = 100;
  if (!isLord(b)) b.loy = 100;
  logMsg(facName(f) + '군의 ' + josa(a.n, '과와') + ' ' + josa(b.n, '이가') + ' ' + (kind === 'wed' ? '혼인했다' : '의형제를 맺었다') + (also.length ? ' (' + also.map(function (id) { return off(id).n; }).join(' · ') + '도 한 형제가 되었다)' : ''), hb.c, hb.r, f, f === G.player ? 1 : 0);
  return { ok: true, kind: kind, a: a.id, b: b.id, also: also };""")
c.rep("""function wifeOf(o) {                                                  // 아이를 낳을 수 있는 아내: 직접 맺은 배우자가 같은 세력에서 벼슬하고 있고 나이가 wifeMax 이하
  var L = tiesOfOff(o);
  for (var i = 0; i < L.length; i++) { var p = L[i].o; if (L[i].k === 'wed' && p && isWoman(p) && p.f === o.f && (p.st === 'active' || p.st === 'travel') && (!p.by || ageOf(p) <= TIE_K.wifeMax)) return p; }
  return null;
}""",
"""function wivesOf(o) {                                                 // 아이를 낳을 수 있는 아내들: 직접 맺은 배우자가 같은 세력에서 벼슬하고 있고 나이가 wifeMax 이하
  var L = tiesOfOff(o), out = [];
  for (var i = 0; i < L.length; i++) { var p = L[i].o; if (L[i].k === 'wed' && p && isWoman(p) && p.f === o.f && (p.st === 'active' || p.st === 'travel') && (!p.by || ageOf(p) <= TIE_K.wifeMax)) out.push(p); }
  return out;
}
function wifeOf(o) { var W = wivesOf(o); return W.length ? W[(G.year + o.id) % W.length] : null; }      // v0.37(12): 아내가 여럿이면 해마다 돌아가며(한 해에 아이는 한 번만 굴린다)""")
# ---- 27 장성 알림 · 51 태어난 곳 ----
c.rep("""        if (lb && lb.owner === lf) { h.st = 'active'; h.f = lf; h.loc = lb.id; h.loy = 95; h.j = null; if (bondOf(h)) h.loy = 100; logMsg(josa(h.n, '이가') + ' 장성하여 ' + facName(lf) + ' 진영에 가담', lb.c, lb.r, lf, 1); continue; }""",
"""        if (lb && lb.owner === lf) {
          if (h.dad && h.bp === undefined && h.kid) h.bp = h.loc;        // (옛 저장의 아이: 숨어 있던 곳이 태어난 곳이다)
          h.st = 'active'; h.f = lf; h.loc = lb.id; h.loy = 95; h.j = null; if (bondOf(h)) h.loy = 100; logMsg(josa(h.n, '이가') + ' 장성하여 ' + facName(lf) + ' 진영에 가담', lb.c, lb.r, lf, 1);
          if (h.dad && lf === G.player && !G.aiOnly) ev({ t: 'grown', f: lf, c: lb.c, r: lb.r, id: h.id });      // v0.37(27): 내 세력의 아이가 장성했다 — 누를 때까지 멈추고 그 아이가 한마디 한다
          continue;
        }""")
c.rep("""dy: 0, dm: 1 + Math.floor(roll('dm') * 12), dad: o.n, kid: 1 };""", """dy: 0, dm: 1 + Math.floor(roll('dm') * 12), dad: o.n, kid: 1 };
  k.bp = k.loc;                                                          // v0.37(51): 태어난 곳(열전에 적는다)""")
# ---- 14 신무장 ----
c.rep("""function serialize() { return JSON.stringify(G); }""",
"""/* v0.37(14) 신무장: 직접 만든 무장들(defs — 화면이 기기에 적어 둔 것)을 새 판에 넣는다. 내 군주가 있는 성에서 내 세력의 무장으로 시작한다 → 넣은 수.
   값은 여기서 다시 고른다(범위 · 합 · 적성 · 특기 · 초상). 명부나 이 판의 누구와 이름이 같으면 넣지 않는다(이름으로 찾는 것이 많다) */
function customClean(x) {                                             // 정의 하나를 규칙에 맞게 다듬는다(안 되면 null)
  if (!x || typeof x.n !== 'string') return null;
  var n = x.n.replace(/\\s+/g, ''), K = CUSTOM_K, ks = ['ldr', 'war', 'int', 'pol', 'cha'], o = { n: n }, sum = 0, i, pts = 0;
  if (!n.length || n.length > 4 || /[<>&"']/.test(n)) return null;
  for (i = 0; i < 5; i++) { var v = Math.round(+x[ks[i]]); if (!(v >= K.lo)) v = K.lo; if (v > K.hi) v = K.hi; o[ks[i]] = v; sum += v; }
  for (i = 4; sum > K.sum && i >= 0; i--) { var cut = Math.min(sum - K.sum, o[ks[i]] - K.lo); o[ks[i]] -= cut; sum -= cut; }      // 합이 넘치면 뒤의 능력부터 깎는다
  var apt = /^[SABC]{5}$/.test(x.apt || '') ? x.apt : 'BBBBB', a2 = '';
  for (i = 0; i < 5; i++) { var p = 'CBAS'.indexOf(apt.charAt(i)); if (pts + p > K.apt) p = Math.max(0, K.apt - pts); pts += p; a2 += 'CBAS'.charAt(p); }
  o.apt = a2; o.sk = (x.sk && customSkills().indexOf(x.sk) >= 0) ? x.sk : '';
  o.por = CUSTOM_POR.indexOf(x.por) >= 0 ? x.por : CUSTOM_POR[0];
  o.sex = /^n37f/.test(o.por) ? 'f' : 'm';
  return o;
}
function customSkills() { var out = [], k; for (k in SKILL_TAG) out.push(k); return out; }
function customAdd(defs) {
  if (!G || G.aiOnly || !defs || !defs.length) return 0;
  var me = G.player, L = off(G.factions[me].lord), hb = (L.unit === null) ? G.bases[L.loc] : nearestOwnBase(me, UMAP[L.unit].c, UMAP[L.unit].r), used = {}, n = 0, i;
  if (!hb || hb.owner !== me) return 0;
  for (i = 0; i < G.officers.length; i++) used[G.officers[i].n] = 1;
  for (i = 0; i < defs.length && n < CUSTOM_K.n; i++) {
    var x = customClean(defs[i]); if (!x || used[x.n]) continue;
    var h = strHash('cust|' + x.n) >>> 0, by = G.year - CUSTOM_K.age + 1;
    var o = { id: G.officers.length, n: x.n, ldr: x.ldr, war: x.war, int: x.int, pol: x.pol, cha: x.cha, apt: x.apt, sk: x.sk, por: x.por, f: me, st: 'active', loc: hb.id, unit: null, loy: 95, merit: Math.max(0, (x.ldr + x.war - 120) * 20), acted: false,
      y: G.year, j: null, capF: -1, dest: -1, eta: 0, pf: me, by: by, dy: by + CUSTOM_K.life[0] + h % (CUSTOM_K.life[1] - CUSTOM_K.life[0] + 1), dm: 1 + (h >>> 8) % 12, cust: 1, grown: 1 };
    if (x.sex === 'f') o.sex = 'f';
    G.officers.push(o); used[o.n] = 1; n++;
  }
  if (n) logMsg('직접 만든 무장 ' + n + '명이 ' + hb.n + '에서 우리 군에 가담했다', hb.c, hb.r, me, 1);
  return n;
}
function serialize() { return JSON.stringify(G); }""")
c.save()

a = F('src/ai.js')
a.rep("""      var kind = !tieErr(f, os[i], os[j], 'wed') ? 'wed' : (!tieErr(f, os[i], os[j], 'sworn') ? 'sworn' : '');""",
"""      var solo = !spouseOf(os[i]) && !spouseOf(os[j]), lone = !swornHas(os[i]) && !swornHas(os[j]);      // v0.37(12): AI 는 전처럼 한 사람에 한 번씩만 맺는다(아내를 여럿 두거나 셋이 맺지 않는다)
      var kind = (solo && !tieErr(f, os[i], os[j], 'wed')) ? 'wed' : ((lone && !tieErr(f, os[i], os[j], 'sworn')) ? 'sworn' : '');""")
a.save()
print('s1 ok')
