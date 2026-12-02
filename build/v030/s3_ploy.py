# -*- coding: utf-8 -*-
"""v0.30 계략 늘리기(18): 화계 · 교란 · 위보 · 소화에 진정 · 복병 · 이간을 더한다.
   (11-26 23:10 — 내가 낸 안 a · b · c 에 대한 답) "abc 먼저하고 …"
   진정(鎭靜): 곁의 아군 부대들의 혼란 · 위보를 푼다.        복병(伏兵): 숲 · 구릉에 선 부대가 곁의 적을 기습한다.        이간(離間): 적 부대를 속여 곁의 제 편을 치게 한다.
   PLOYS 의 차례는 그대로다(0 화계 · 1 교란 · 2 위보 · 3 소화) — 4 진정 · 5 복병 · 6 이간을 뒤에 붙인다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""  { id: 'douse',   name: '소화', cost: 10, desc: '자신과 주위 칸의 불을 끈다.' }
];""", """  { id: 'douse',   name: '소화', cost: 10, desc: '자신과 주위 칸의 불을 끈다.' },
  /* v0.30: base · mul 이 있으면 성공률 = base + (내 지력 − 상대 지력) × mul. foe = 적 부대를 고르는 계략(대상 창에 뜬다) */
  { id: 'calm',    name: '진정', cost: 10, desc: '곁(한 칸)에 선 아군 부대들의 혼란 · 위보를 푼다.' },
  { id: 'ambush',  name: '복병', cost: 15, base: 50, mul: 1.5, foe: true, desc: '숲 · 구릉에 숨어 있다가 곁의 적을 기습한다. 통하면 통상 공격의 1.2배를 반격 없이 주고, 적이 혼란에 빠지기도 한다.' },
  { id: 'discord', name: '이간', cost: 20, base: 35, mul: 1.5, foe: true, desc: '적 부대를 속여 곁에 선 제 편을 치게 한다. 맞은 부대와 속은 부대 모두 기력이 떨어진다.' }
];
/* v0.30 새 계략의 숫자: 진정의 성공률 = calmBase + (지력 − 60) × calmInt(20 ~ 95) · 복병의 피해 배수 ambush, 혼란 확률 ambushConf(%, 10일) · 이간으로 제 편을 칠 때의 피해 배수 discord, 두 부대가 잃는 기력 discordMor
   AI: 지력 aiInt 이상인 부대가 aiCalm% · aiAmbush% · aiDiscord% 로 쓴다(성공률이 aiMin% 이상일 때) */
var PLOY_K = { calmBase: 50, calmInt: 1.5, ambush: 1.2, ambushConf: 30, discord: 0.8, discordMor: 8, aiInt: 70, aiCalm: 70, aiAmbush: 60, aiDiscord: 35, aiMin: 50 };
var PLOY_FOE = [0, 1, 2, 5, 6];                                   // 적 부대를 고르는 계략(PLOYS 의 자리)""")
d.save()

c = F('src/core.js')
# 대상
c.rep("""  if (ploy.id === 'douse') { var any = G.fires[K(u.c, u.r)]; nbrs(u.c, u.r).forEach(function (n) { if (G.fires[K(n[0], n[1])]) any = true; }); return any ? [{ c: u.c, r: u.r }] : []; }
  for (c = Math.max(0, u.c - rg - 1);""",
      """  if (ploy.id === 'douse') { var any = G.fires[K(u.c, u.r)]; nbrs(u.c, u.r).forEach(function (n) { if (G.fires[K(n[0], n[1])]) any = true; }); return any ? [{ c: u.c, r: u.r }] : []; }
  if (ploy.id === 'calm') return calmList(u).length ? [{ c: u.c, r: u.r }] : [];      // v0.30: 곁에 혼란 · 위보에 걸린 아군이 있을 때
  if (ploy.id === 'ambush') {                                        // v0.30: 숲 · 구릉에 선 부대만, 곁(한 칸)의 적 부대
    var ta0 = terr(u.c, u.r); if (ta0 !== 'f' && ta0 !== 'h') return out;
    nbrs(u.c, u.r).forEach(function (n) { var q = UAT[K(n[0], n[1])]; if (q && q.f !== u.f && !pactOn(u.f, q.f)) out.push({ c: q.c, r: q.r, u: q }); });
    return out;
  }
  for (c = Math.max(0, u.c - rg - 1);""")
c.rep("""    } else if (ou && ou.f !== u.f && !ou.status && !pactOn(u.f, ou.f)) out.push({ c: c, r: r, u: ou });
  }
  return out;
}""", """    } else if (ploy.id === 'discord') { if (ou && ou.f !== u.f && !ou.status && !pactOn(u.f, ou.f) && discordVictim(ou)) out.push({ c: c, r: r, u: ou }); }      // v0.30: 곁에 제 편이 선 적 부대
    else if (ou && ou.f !== u.f && !ou.status && !pactOn(u.f, ou.f)) out.push({ c: c, r: r, u: ou });
  }
  return out;
}
/* v0.30 진정: 곁에 선, 혼란 · 위보에 걸린 아군 부대들 */
function calmList(u) { var out = []; nbrs(u.c, u.r).forEach(function (n) { var q = UAT[K(n[0], n[1])]; if (q && q.f === u.f && q.status) out.push(q); }); return out; }
/* v0.30 이간: 속은 부대 tu 가 칠 제 편 — 곁에 선 같은 세력의 부대 가운데 병력이 가장 많은 쪽(없으면 null) */
function discordVictim(tu) { var best = null; nbrs(tu.c, tu.r).forEach(function (n) { var q = UAT[K(n[0], n[1])]; if (q && q !== tu && q.f === tu.f && (!best || q.troops > best.troops)) best = q; }); return best; }""")
# 성공률
c.rep("""  var it = uInt(u), base = ploy.id === 'fire' ? 55 : (ploy.id === 'confuse' ? 45 : 40), mul = ploy.id === 'fire' ? 1.2 : 1.5;
  if (ploy.id === 'douse') return 100;""",
      """  var it = uInt(u), base = ploy.base || (ploy.id === 'fire' ? 55 : (ploy.id === 'confuse' ? 45 : 40)), mul = ploy.mul || (ploy.id === 'fire' ? 1.2 : 1.5);
  if (ploy.id === 'douse') return 100;
  if (ploy.id === 'calm') return clamp(Math.round(PLOY_K.calmBase + (it - 60) * PLOY_K.calmInt), 20, 95);      // v0.30: 상대가 없는 계략 — 내 지력만 본다""")
# 실행
c.rep("""  if (ploy.id === 'douse') { delete G.fires[K(u.c, u.r)]; nbrs(u.c, u.r).forEach(function (n) { delete G.fires[K(n[0], n[1])]; }); res.success = true; return res; }
  var tu = t.u || null, p = ployChance(u, ploy, tu);""",
      """  if (ploy.id === 'douse') { delete G.fires[K(u.c, u.r)]; nbrs(u.c, u.r).forEach(function (n) { delete G.fires[K(n[0], n[1])]; }); res.success = true; return res; }
  if (ploy.id === 'calm') {                                          // v0.30 진정: 한 번의 판정으로 곁의 아군을 모두 푼다
    res.p = ployChance(u, ploy, null); res.calmed = [];
    if (ployRoll(ploy, t) < res.p) { res.success = true; calmList(u).forEach(function (q) { res.calmed.push(uName(q)); q.status = null; q.stT = 0; }); addMerit(u, 20); }
    else res.success = false;
    return res;
  }
  var tu = t.u || null, p = ployChance(u, ploy, tu);""")
c.rep("""    if (uHas(u, '연환') && alive(u)) {
      var ns = nbrs(t.c, t.r);""", """    if (uHas(u, '연환') && alive(u) && !ploy.foe) {                 // v0.30: 복병 · 이간은 번지지 않는다
      var ns = nbrs(t.c, t.r);""")
c.rep("""      else if (!uHas(u, '통찰') && !uHas(u, '명경')) { setStatus(u, ploy.id, 2); res.selfSt = ploy.id; res.selfStN = 2; }""",
      """      else if (!uHas(u, '통찰') && !uHas(u, '명경')) { var rs = ploy.id === 'rumor' ? 'rumor' : 'confuse'; setStatus(u, rs, 2); res.selfSt = rs; res.selfStN = 2; }      // v0.30: 복병 · 이간이 되돌아오면 혼란""")
c.rep("""  } else if (tu && alive(tu)) { setStatus(tu, ploy.id, 2 + ext); res.st = ploy.id; res.stN = 2 + ext; }
}""", """  } else if (ploy.id === 'ambush') {                                  // v0.30 복병: 통상 공격의 ambush 배, 반격 없음, ambushConf% 로 혼란(10일)
    if (tu && alive(tu)) {
      var ad = defMods(tu, dmgUU(u, tu, PLOY_K.ambush, false), 'normal'); res.dmg = (res.dmg || 0) + ad; res.killed = hurtUnit(tu, ad, u.f, u) || res.killed;
      if (!res.killed && !tu.status && !uHas(tu, '통찰') && !uHas(tu, '명경') && chance(PLOY_K.ambushConf)) { setStatus(tu, 'confuse', 1); res.st = 'confuse'; res.stN = 1; }
    }
  } else if (ploy.id === 'discord') {                                 // v0.30 이간: 속은 부대가 곁의 제 편을 친다(통상 공격의 discord 배, 반격 없음). 둘 다 기력을 잃는다
    var vq = tu && alive(tu) ? discordVictim(tu) : null;
    if (vq) {
      var dd = defMods(vq, dmgUU(tu, vq, PLOY_K.discord, false), 'normal'); res.dmg = (res.dmg || 0) + dd; res.victim = uName(vq); res.vc = vq.c; res.vr = vq.r;
      tu.morale = Math.max(0, tu.morale - PLOY_K.discordMor); vq.morale = Math.max(0, vq.morale - PLOY_K.discordMor);
      res.killed = hurtUnit(vq, dd, u.f, u) || res.killed;
    }
  } else if (tu && alive(tu)) { setStatus(tu, ploy.id, 2 + ext); res.st = ploy.id; res.stN = 2 + ext; }
}""")
c.save()

# ---- AI: 진정 · 복병 · 이간 ----
a = F('src/ai.js')
a.rep("""    // 계략
    if (uInt(u) >= 78 && u.morale >= 30 && hdist(u.c, u.r, tg.c, tg.r) <= ployRange(u) && chance(30)) {""",
      """    // v0.30 새 계략: 곁의 아군이 혼란 · 위보에 걸렸으면 진정 / 숲 · 구릉에 서 있고 대상이 곁이면 복병 / 대상 곁에 제 편이 있으면 이간
    if (uInt(u) >= PLOY_K.aiInt && u.morale >= 30) {
      var nw = [[PLOYS[4], PLOY_K.aiCalm, { c: u.c, r: u.r }], [PLOYS[5], PLOY_K.aiAmbush, null], [PLOYS[6], PLOY_K.aiDiscord, null]];
      for (var ni = 0; ni < nw.length; ni++) {
        var npl = nw[ni][0], nts = ployTargets(u, npl), nt = nw[ni][2];
        if (!nts.length || u.morale < npl.cost + 15) continue;
        if (!nt) { for (i = 0; i < nts.length; i++) if (nts[i].u === tg) nt = nts[i]; }
        if (!nt || ployChance(u, npl, nt.u || null) < PLOY_K.aiMin || !chance(nw[ni][1])) continue;
        aiReport(u, unitPloy(u, npl, nt), nt.u || u); return;
      }
    }
    // 계략
    if (uInt(u) >= 78 && u.morale >= 30 && hdist(u.c, u.r, tg.c, tg.r) <= ployRange(u) && chance(30)) {""")
a.save()

# ---- 화면 ----
p = F('src/ui_panels.js')
# 대상 창의 계략 단추: 복병은 내가 숲 · 구릉에 서 있을 때만, 이간은 대상 곁에 제 편이 있을 때만 줄에 넣는다(늘 뜨는 단추는 그대로 셋)
p.rep("""    for (i = 0; i < 3; i++) {
      var pl = PLOYS[i], inP = ployTargets(u, pl).some(function (x) { return x.u === t.u; });
      out.push({ kind: 'ploy', ploy: pl, label: pl.name, adv: inP ? ployAdvice(u, pl, t) : null, sub: inP ? '<em class="pc">' + pcG(ployChance(u, pl, t.u)) + '</em>' + advMark(ployAdvice(u, pl, t)) + ' · 기력 ' + pl.cost : (u.morale < pl.cost ? '기력 부족' : (t.u.status && i > 0 ? '이미 걸림' : '사거리 밖')), ok: inP });
    }""",
      """    var ta1 = terr(u.c, u.r);
    for (var pi1 = 0; pi1 < PLOY_FOE.length; pi1++) {
      i = PLOY_FOE[pi1];
      var pl = PLOYS[i], inP = ployTargets(u, pl).some(function (x) { return x.u === t.u; });
      if (pl.id === 'ambush' && ta1 !== 'f' && ta1 !== 'h') continue;      // v0.30
      if (pl.id === 'discord' && !discordVictim(t.u)) continue;
      out.push({ kind: 'ploy', ploy: pl, label: pl.name, adv: inP ? ployAdvice(u, pl, t) : null, sub: inP ? '<em class="pc">' + pcG(ployChance(u, pl, t.u)) + '</em>' + advMark(ployAdvice(u, pl, t)) + ' · 기력 ' + pl.cost : (u.morale < pl.cost ? '기력 부족' : (pl.id === 'ambush' ? '옆 칸에서만' : (t.u.status && i > 0 ? '이미 걸림' : '사거리 밖'))), ok: inP });
    }""")
p.rep("""  for (var i = 0; i < 3; i++) ployTargets(u, PLOYS[i]).forEach(function (t) {""", """  for (var i0 = 0; i0 < PLOY_FOE.length; i0++) ployTargets(u, PLOYS[PLOY_FOE[i0]]).forEach(function (t) {""")
p.rep("""    if (res.success) msg += res.ploy + ' 성공' + (res.dmg ? ' (-' + fmt(res.dmg) + ')' : '') + (res.st ? ' — ' + statusName(res.st) + ' ' + days(res.stN) : '') + (res.chain ? ' · 연환!' : '');""",
      """    if (res.success) msg += res.ploy + ' 성공' + (res.victim ? ' — 곁의 ' + josa(res.victim, '을를') + ' 침' : '') + (res.dmg ? ' (-' + fmt(res.dmg) + ')' : '') + (res.st ? ' — ' + statusName(res.st) + ' ' + days(res.stN) : '') + (res.calmed && res.calmed.length ? ' — ' + res.calmed.join(' · ') + ' 정신을 차림' : '') + (res.chain ? ' · 연환!' : '');""")
p.rep("""      if (res.dmg) floatText(res.c, res.r, '-' + fmt(res.dmg), C_DMG, 260);
      if (res.st) floatText(res.c, res.r, statusName(res.st) + ' ' + days(res.stN), C_PLOY, 420, false, 26);      // 걸린 상태와 턴 수""",
      """      if (res.dmg) floatText(res.vc !== undefined ? res.vc : res.c, res.vr !== undefined ? res.vr : res.r, '-' + fmt(res.dmg), C_DMG, 260);      // v0.30: 이간의 피해는 맞은 제 편의 머리 위에
      if (res.st) floatText(res.c, res.r, statusName(res.st) + ' ' + days(res.stN), C_PLOY, 420, false, 26);      // 걸린 상태와 턴 수""")
# 진정: 부대 창의 단추(소화 옆)
p.rep("""      douse: function () { var x = selUnit(); if (!x || UI.busy) return;""",
      """      calm: function () {                                           // v0.30 진정
        var x = selUnit(); if (!x || UI.busy) return; var res = unitPloy(x, PLOYS[4], { c: x.c, r: x.r }); if (!res.ok) { toast(res.msg); return; }
        UI.busy = true; animAct(res, function () { UI.busy = false; toast(res.success ? res.calmed.join(' · ') + ' — 정신을 차렸습니다' : '진정 실패 (' + pcWas(res.p, '성공률') + ')', 2400); clearSel(); afterAction(); }, function () { sfx(res.success ? 'douse' : 'wind'); }); requestDraw();
      },
      douse: function () { var x = selUnit(); if (!x || UI.busy) return;""")
p.rep("""          var canDouse = ployTargets(x, PLOYS[3]).length > 0;""", """          var canDouse = ployTargets(x, PLOYS[3]).length > 0, canCalm = ployTargets(x, PLOYS[4]).length > 0;""")
p.rep("""            (canDouse ? '<button class="act" type="button" data-a="douse"><b>소화</b><small>기력 10</small></button>' : '') +""",
      """            (canDouse ? '<button class="act" type="button" data-a="douse"><b>소화</b><small>기력 10</small></button>' : '') +
            (canCalm ? '<button class="act" type="button" data-a="calm"><b>진정</b><small><em class="pc">' + pcG(ployChance(x, PLOYS[4], null)) + '</em> · 곁의 아군 ' + calmList(x).length + '부대 · 기력 ' + PLOYS[4].cost + '</small></button>' : '') +""")
p.rep("""'<h3>계략과 상태 이상</h3><p>부대는 기력을 써서 <b>화계·교란·위보</b>를 겁니다(성공률은 양쪽 지력의 차이로 정해집니다).""",
      """'<h3>계략과 상태 이상</h3><p>부대는 기력을 써서 <b>화계·교란·위보</b>를 겁니다(성공률은 양쪽 지력의 차이로 정해집니다). <b>복병</b>은 숲·구릉에 선 부대가 곁의 적을 기습하는 것(통상 공격의 1.2배 · 반격 없음), <b>이간</b>은 적 부대가 곁의 제 편을 치게 하는 것, <b>진정</b>은 곁의 아군의 혼란·위보를 푸는 것입니다 — 쓸 수 있을 때 단추가 뜹니다.""")
p.save()

x = F('src/fx.js')
x.rep("""    if (res.ploy === '소화') { fxMark(tracks, 120, 700, 'puff', FX_INDIGO, pa, 1.2, 4.2, 0, { dy: 0.3, alpha: 0.9 }); }""",
      """    if (res.ploy === '소화') { fxMark(tracks, 120, 700, 'puff', FX_INDIGO, pa, 1.2, 4.2, 0, { dy: 0.3, alpha: 0.9 }); }
    else if (res.ploy === '진정') { if (res.success) fxMark(tracks, 120, 760, 'enso', FX_INDIGO, pa, 1.6, 4.4, 0, { dy: 0.3, fade: 1.2, alpha: 0.8 }); else fxMark(tracks, hit, 520, 'puff', FX_WASH, pa, 0.8, 1.7, 0, { dy: 0.7, rise: 0.4 }); }      // v0.30""")
x.rep("""      } else {
        fxMark(tracks, hit - 60, 900, 'swirl', FX_INDIGO, pt, 2.6, 1.1, 0, { dy: 0.8, spin: -5, fade: 0.8 });
        fxHurt(tracks, hit + 200, T, pt, 0.08);
      }""", """      } else if (res.ploy === '복병') {                               // v0.30: 덤불에서 뛰쳐나와 친다
        fxMark(tracks, hit - 90, 420, 'puff', FX_WASH, pa, 0.9, 2.0, 0, { dy: 0.5, rise: 0.3, alpha: 0.8 });
        fxMark(tracks, hit - 20, 380, 'spark', FX_INK, pt, 0.8, 2.4, 0, { order: 9.3 });
        fxHurt(tracks, hit + 40, T, pt, 0.16);
      } else if (res.ploy === '이간') {                               // v0.30: 속은 부대에 소용돌이, 맞은 제 편에 타격
        fxMark(tracks, hit - 60, 700, 'swirl', FX_INDIGO, pt, 2.2, 1.0, 0, { dy: 0.8, spin: -5, fade: 0.8 });
        if (res.vc !== undefined) { var pv = hexPos(res.vc, res.vr); fxMark(tracks, hit + 180, 380, 'spark', FX_INK, pv, 0.8, 2.2, 0, { order: 9.3 }); }
      } else {
        fxMark(tracks, hit - 60, 900, 'swirl', FX_INDIGO, pt, 2.6, 1.1, 0, { dy: 0.8, spin: -5, fade: 0.8 });
        fxHurt(tracks, hit + 200, T, pt, 0.08);
      }""")
x.save()
print('s3_ploy ok')
