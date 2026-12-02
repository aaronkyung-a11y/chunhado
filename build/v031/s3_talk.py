# -*- coding: utf-8 -*-
"""v0.31 설전의 쓸모(25) — 규칙.
   (11-27 21:27) "설전을 별로 쓸 곳이 없네 자동 설전도 없고" → (21:31, 내가 낸 안 a ~ e 에 대한 답) "abcde"
   0.30 까지: 설전은 등용(재야 · 포로 · 남의 무장)과 외교의 담판에서 주사위 대신 쓸 수 있었다 — 내가 걸 때만. 싸움터에는 없고 저절로 벌어지지도 않았다.
   a 싸움터의 설전: 곁의 적 부대에 건다(기력 ask). 두 부대에서 지력이 가장 높은 사람끼리. 이기면 적 기력 −morLose(말문을 막으면 −koMor)에 conf% 로 혼란, 지면 내가 그만큼.
   b 걸어오는 설전: AI 부대가 내 부대에 걸면 내 차례에 묻는다(받지 않으면 기력 −refuse). AI 끼리는 그 자리에서 겨룬다.
   c 포로 설득: 0.13 부터 되던 것이다(등용에서 포로를 고르고 [설전]) — 규칙은 그대로.
   d 빼가기 막기: AI 가 내 무장을 등용하는 데 성공하면 바로 데려가지 않고 내 차례에 묻는다. 군사(없으면 그 성의 지력 으뜸)가 설전으로 붙잡는다 — 이기면 남는다(충성 +holdLoy). 지거나 비기거나 보내 주면 떠난다.
     붙잡을 사람이 없으면 전처럼 바로 떠난다. AI 세력끼리, 그리고 내가 남의 무장을 데려올 때는 전과 같다.
   e 항복 권고: 도시가 하나만 남고 우리 병력이 그 ratio 배 이상인 이웃 세력에게. 받아들이면 그 세력의 거점 · 부대 · 무장이 모두 우리 것이 된다. AI 세력은 쓰지 않는다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

d = F('src/data.js')
d.rep("""/* 인연: 군주와 깊은 사이인 무장(군주 이름 → { 무장 이름: 사이 }). 그 군주를 모시는 동안 충성이 100 에서 내려가지 않는다.""",
      """/* v0.31 싸움터의 설전: ask 드는 기력 · refuse 응하지 않은 부대의 기력 손실 · 응할 확률 = accBase + (상대 지력 − 내 지력) × accK(5 ~ 95)
   morLose · koMor 진 부대의 기력 손실(말문이 막혔을 때 koMor) · morWin 이긴 부대의 기력 · conf 진 부대가 혼란에 빠질 확률(%, 말문이 막혔으면 반드시) · confTurns 그 기간(턴) · merit · drawMerit 공적
   AI: 지력이 aiMinInt 이상이고 상대보다 aiLead 넘게 높으며 기력이 ask + aiMorale 이상일 때 aiAsk% 로 건다
   빼가기 막기: hold = 1 이면 켠다(0 이면 0.30 까지처럼 바로 떠난다 — 화면 시험이 끈다) · holdHp = 권하러 온 사람의 버티는 힘이 100 이 되는 등용 확률(높을수록 버틴다) · holdLoy = 붙잡힌 무장의 충성 · holdMerit = 붙잡은 사람의 공적 */
var TALK_K = { ask: 10, refuse: 5, accBase: 50, accK: 3, morLose: 20, koMor: 30, morWin: 5, conf: 30, confTurns: 1, merit: 60, drawMerit: 20,
  aiAsk: 25, aiLead: 5, aiMinInt: 80, aiMorale: 30, hold: 1, holdHp: 50, holdLoy: 10, holdMerit: 60 };
/* v0.31 항복 권고: cities = 이만큼의 도시만 남은 세력에게 · ratio = 우리 병력이 저쪽의 몇 배 이상
   받아들일 확률 = base + (힘의 비 − ratio) × perRatio(powHi 까지) + (사신의 매력 − 70) × envoyK, hi 까지 · talkMin 부터 설전으로 담판 · talkHp(등용 · 담판의 설전과 같은 꼴)
   cool = 거절당한 뒤 다시 권할 때까지(턴) · refuse = 거절당하면 내리는 우호 · loy = 항복한 무장의 충성 · merit = 사신의 공적 */
var YIELD_K = { cities: 1, ratio: 5, base: 10, perRatio: 2, powHi: 20, envoyK: 0.4, hi: 40, talkMin: 10, talkHp: 60, cool: 9, refuse: 15, loy: 70, merit: 300 };

/* 인연: 군주와 깊은 사이인 무장(군주 이름 → { 무장 이름: 사이 }). 그 군주를 모시는 동안 충성이 100 에서 내려가지 않는다.""")
d.save()

c = F('src/core.js')
# ---- a · b 싸움터의 설전
c.rep("""function pactErr(u, t, ploy) {""",
      """/* ---------- 싸움터의 설전(v0.31) ---------- */
function uTalker(u) { var ms = uMembers(u), b = ms[0]; for (var i = 1; i < ms.length; i++) if (ms[i].int > b.int) b = ms[i]; return b; }      // 부대에서 말로 나설 사람(지력 으뜸)
function debateTargets(u) { return challengeTargets(u); }
function debateChance(u, d) { return Math.round(clamp(TALK_K.accBase + (uTalker(d).int - uTalker(u).int) * TALK_K.accK, 5, 95)); }      // 상대가 응할 확률(%)
function debateRoll(u, d) { return omenRoll('talk|' + u.id + '|' + d.id); }
/* 두 부대의 말 잘하는 사람이 겨룬다. DUEL_DEFER 가 켜져 있으면 판만 만들어 res.duelS 로 돌려준다(끝나면 화면이 debateFinish 를 부른다) */
function debateBattle(a, d, res) {
  var S = duelNew('talk', uTalker(a), uTalker(d));
  S.ua = a.id; S.ud = d.id; S.bt = 1;                                  // bt: 싸움터의 설전
  if (DUEL_DEFER) { res.duelS = S; return S; }
  duelAuto(S); debateFinish(S, res);
  res.duelRec = duelRecOf(S);
  return S;
}
/* 끝난 설전의 결과를 부대에 입힌다(한 번만) → res.duel = { a, d, win, draw, ko, talk: 1, mor(진 부대가 잃은 기력), confused } */
function debateFinish(S, res) {
  if (!S || !S.over || S.done || S.kind !== 'talk' || !S.bt) return null;
  S.done = true;
  var a = UMAP[S.ua], d = UMAP[S.ud], la = off(S.a.id), ld = off(S.d.id), out = { a: la.n, d: ld.n, win: S.win === 'a', draw: S.win === 'draw', ko: S.ko, rounds: S.round, talk: 1, mor: 0, loss: 0 };
  if (res) res.duel = out;
  if (!a || !d) return out;
  var mine = (a.f === G.player || d.f === G.player) ? 2 : 0;
  if (S.win === 'draw') {
    la.merit += TALK_K.drawMerit; ld.merit += TALK_K.drawMerit;
    logMsg('설전! ' + la.n + ' 대 ' + ld.n + ' — ' + S.round + '논을 겨루고 비김', d.c, d.r, -1, mine);
    return out;
  }
  var Wn = S.win === 'a' ? a : d, Ls = S.win === 'a' ? d : a, wl = S.win === 'a' ? la : ld;
  out.mor = S.ko ? TALK_K.koMor : TALK_K.morLose;
  Ls.morale = Math.max(0, Ls.morale - out.mor); Wn.morale = Math.min(100, Wn.morale + TALK_K.morWin);
  wl.merit += TALK_K.merit;
  logMsg('설전! ' + la.n + ' 대 ' + ld.n + ' — ' + wl.n + (S.ko ? ' 승(말문을 막음)' : ' 승'), d.c, d.r, -1, mine);
  if (!uHas(Ls, '통찰') && !uHas(Ls, '명경') && (S.ko || chance(TALK_K.conf))) { setStatus(Ls, 'confuse', TALK_K.confTurns); out.confused = true; }
  return out;
}
function unitDebate0(u, t) {
  if (u.done) return ERR('이미 행동을 마쳤습니다');
  if (u.status) return ERR('명령을 내릴 수 없는 부대입니다');
  var d = t && t.u;
  if (!d || !duelBattleOk(u, d)) return ERR('옆에 붙은 적 부대에만 걸 수 있습니다');
  if (d.status) return ERR('어지러운 부대는 응할 수 없습니다');
  if (u.morale < TALK_K.ask) return ERR('기력이 부족합니다 (' + TALK_K.ask + ' 필요)');
  var p = debateChance(u, d), yes = debateRoll(u, d) < p;
  u.morale -= TALK_K.ask; u.done = true; u.ox = -1;
  var res = { ok: true, kind: 'debate', c: d.c, r: d.r, ac: u.c, ar: u.r, tname: uName(d), p: p, accepted: yes };
  if (!yes) { d.morale = Math.max(0, d.morale - TALK_K.refuse); res.mor = TALK_K.refuse; logMsg(uTalker(u).n + '의 설전을 ' + josa(uTalker(d).n, '이가') + ' 받지 않음', d.c, d.r, -1, 0); return res; }
  debateBattle(u, d, res);
  return res;
}
function unitDebate(u, t) { var pe = pactErr(u, t); if (pe) return pe; var f = u.f, n = uName(u), ac = u.c, ar = u.r, tf = actTargetF(t); return actEv(u, t, unitDebate0(u, t), f, n, ac, ar, tf, -1); }
/* AI 가 거는 설전. 내 부대에 걸면 내 차례에 답한다(G.talks) */
function talkAskOk(x) { var a = UMAP[x.a], d = UMAP[x.d]; return !!a && !!d && duelBattleOk(a, d) && !a.status && !d.status && d.f === G.player; }
function talkAsks() { return G.talks ? G.talks.filter(talkAskOk) : []; }
function aiWantsTalk(u, d) {
  if (!duelBattleOk(u, d) || d.status || u.status || u.morale < TALK_K.ask + TALK_K.aiMorale || pactOn(u.f, d.f)) return false;
  var la = uTalker(u), ld = uTalker(d);
  return la.int >= TALK_K.aiMinInt && la.int - ld.int >= TALK_K.aiLead;
}
function aiDebate(u, d) {
  if (d.f === G.player && !G.aiOnly) {
    var i, A = G.asks || [];
    if (!G.talks) G.talks = [];
    for (i = 0; i < G.talks.length; i++) if (G.talks[i].d === d.id || G.talks[i].a === u.id) return false;      // 한 부대에는 한 번에 하나만
    for (i = 0; i < A.length; i++) if (A[i].d === d.id || A[i].a === u.id) return false;                          // 일기토 신청이 걸려 있어도
    u.morale -= TALK_K.ask; u.done = true; u.ox = -1;
    G.talks.push({ a: u.id, d: d.id, turn: G.turn });
    logMsg(facName(u.f) + '군 ' + josa(uTalker(u).n, '이가') + ' ' + uTalker(d).n + '에게 설전을 걸어왔다 — 내 차례에 답한다', d.c, d.r, G.player, 2);
    ev({ t: 'ask', f: u.f, id: u.id, c: u.c, r: u.r, tc: d.c, tr: d.r, name: uName(u), tname: uName(d), tf: d.f, talk: 1 });
    return true;
  }
  var r = unitDebate(u, { kind: 'unit', u: d, c: d.c, r: d.r });
  return !!(r && r.ok);
}
/* 걸어온 설전에 답한다. yes → 겨룰 판(res.duelS) — 화면이 겨루고 debateFinish(S, res) 로 맺는다. no → 내 부대의 기력이 내린다 */
function talkAskAnswer(aid, did, yes) {
  var L = G.talks || [], i = -1;
  for (var j = 0; j < L.length; j++) if (L[j].a === aid && L[j].d === did) i = j;
  if (i < 0) return ERR('그런 신청이 없습니다');
  var x = L[i]; L.splice(i, 1);
  if (!talkAskOk(x)) return ERR('이제는 겨룰 수 없습니다 — 두 부대가 떨어졌거나 흩어졌습니다');
  var a = UMAP[aid], d = UMAP[did];
  if (!yes) {
    d.morale = Math.max(0, d.morale - TALK_K.refuse);
    logMsg(josa(uTalker(d).n, '이가') + ' ' + uTalker(a).n + '의 설전을 받지 않음 (기력 -' + TALK_K.refuse + ')', d.c, d.r, G.player, 0);
    return { ok: true, accepted: false, mor: TALK_K.refuse };
  }
  var res = { ok: true, kind: 'debate', accepted: true, asked: true, c: d.c, r: d.r, ac: a.c, ar: a.r, tname: uName(d) };
  var keep = DUEL_DEFER; DUEL_DEFER = true; debateBattle(a, d, res); DUEL_DEFER = keep;
  return res;
}
function talkAsksLapse() {
  if (!G.talks || !G.talks.length) return 0;
  var L = talkAsks(), n = 0;
  for (var i = 0; i < L.length; i++) { var r = talkAskAnswer(L[i].a, L[i].d, false); if (r.ok) n++; }
  G.talks = [];
  return n;
}
/* ---------- 빼가기 막기(v0.31) ----------
   G.holds = [{ b(권한 쪽의 거점), o(권하러 온 무장), t(넘어가려는 내 무장), f(권한 세력), p(그때의 등용 확률), turn }] */
function poachGuard(t) {                                              // 붙잡으러 나설 사람: 군사 → 그 성에 머무는 무장 가운데 지력 으뜸 — 없으면 null
  var a = facAdv(t.f); if (a && a !== t) return a;
  var os = baseOfficers(G.bases[t.loc]), best = null;
  for (var i = 0; i < os.length; i++) { var o = os[i]; if (o === t || o.f !== t.f) continue; if (!best || o.int > best.int) best = o; }
  return best;
}
function poachHoldOk(x) {
  var t = off(x.t), o = off(x.o), b = G.bases[x.b];
  return !!t && !!o && !!b && t.f === G.player && t.st === 'active' && t.unit === null && b.owner === x.f && o.f === x.f && (o.st === 'active' || o.st === 'travel') && !!poachGuard(t);
}
function poachHolds() { return G.holds ? G.holds.filter(poachHoldOk) : []; }
function poachHeld(o) { var L = G.holds; if (!L || !o) return false; for (var i = 0; i < L.length; i++) if (L[i].t === o.id) return true; return false; }
function poachHold(b, o, t, p) {
  (G.holds || (G.holds = [])).push({ b: b.id, o: o.id, t: t.id, f: b.owner, p: p, turn: G.turn });
  t.acted = true;
  var hb = G.bases[t.loc], g = poachGuard(t);
  logMsg(facName(b.owner) + '군 ' + josa(o.n, '이가') + ' 우리 ' + josa(t.n, '을를') + ' 데려가려 한다 — 내 차례에 ' + josa(g.n, '이가') + ' 설전으로 붙잡을 수 있다', hb.c, hb.r, G.player, 2);
  ev({ t: 'news', f: b.owner, c: hb.c, r: hb.r, warn: 1, text: '<b>' + hb.n + '의 ' + josa(t.n, '이가') + ' ' + facName(b.owner) + '군의 등용에 응하려 합니다</b> — 내 차례에 설전으로 붙잡을 수 있습니다' });
}
function poachTalkNew(tid) {                                          // 붙잡는 설전의 판: 내 쪽(a) = 붙잡으러 나선 사람, 저쪽(d) = 권하러 온 사람
  var L = G.holds || [], x = null; for (var i = 0; i < L.length; i++) if (L[i].t === tid) x = L[i];
  if (!x || !poachHoldOk(x)) return null;
  var S = duelNew('talk', poachGuard(off(tid)), off(x.o), { hpD: Math.round(DUEL_K.hp * (1 + (x.p - TALK_K.holdHp) / 100)) });
  S.hold = tid; S.hp0 = x.p;
  return S;
}
/* 답한다. S = 끝난 설전(붙잡으러 나섰을 때) — 이기면 남는다. S 가 없으면 보내 준다 → { ok, stay, gone(그사이 없던 일이 되었다) } */
function poachAnswer(tid, S) {
  var L = G.holds || [], i = -1;
  for (var j = 0; j < L.length; j++) if (L[j].t === tid) i = j;
  if (i < 0) return ERR('그런 일이 없습니다');
  if (S && (S.kind !== 'talk' || !S.over || S.used || S.hold !== tid)) return ERR('설전의 결과가 맞지 않습니다');
  var x = L[i], live = poachHoldOk(x), t = off(x.t), o = off(x.o), b = G.bases[x.b];
  L.splice(i, 1);
  if (!live) return { ok: true, stay: true, gone: true };
  if (S) {
    S.used = true;
    if (S.win === 'a') {
      var g = off(S.a.id), l0 = t.loy, hb = G.bases[t.loc];
      t.loy = Math.min(100, t.loy + TALK_K.holdLoy); g.merit += TALK_K.holdMerit;
      logMsg(josa(g.n, '이가') + ' ' + facName(x.f) + '군 ' + o.n + '의 말을 꺾고 ' + josa(t.n, '을를') + ' 붙잡았다 (충성 ' + l0 + ' → ' + t.loy + ')', hb.c, hb.r, G.player, 1);
      return { ok: true, stay: true, loy: t.loy, by: g.id };
    }
  }
  recruitJoin(b, o, t, true);
  return { ok: true, stay: false, to: x.f };
}
function poachLapse() {                                               // 차례를 넘길 때: 답하지 않은 것은 보내 준 것으로 친다
  if (!G.holds || !G.holds.length) return 0;
  var L = G.holds.slice(), n = 0;
  for (var i = 0; i < L.length; i++) { var r = poachAnswer(L[i].t, null); if (r.ok && !r.stay) n++; }
  G.holds = [];
  return n;
}
/* ---------- 항복 권고(v0.31) ---------- */
function facTouch(f, t) {                                             // f 의 거점과 t 의 거점이 길로 바로 이어져 있는가
  for (var i = 0; i < G.bases.length; i++) { var b = G.bases[i]; if (b.owner !== f) continue; var a = ADJ[b.id]; for (var j = 0; j < a.length; j++) if (G.bases[a[j].to].owner === t) return true; }
  return false;
}
function yieldCool(f, t) { var D = G.dip, v = D ? D.cd['y' + f + ':' + t] : 0; return v && v > G.turn ? v - G.turn : 0; }
function yieldCan(f, t) {                                             // '' 이면 권할 수 있다
  if (f === t || !dipFac(f) || !dipFac(t)) return '상대할 세력이 아닙니다';
  if (facCities(t).length > YIELD_K.cities) return '도시가 ' + YIELD_K.cities + '개만 남은 세력에게 권할 수 있습니다';
  if (!facTouch(f, t)) return '우리 거점과 길로 이어진 세력이어야 합니다';
  var rt = dipPower(f) / Math.max(1, dipPower(t));
  if (rt < YIELD_K.ratio) return '우리 병력이 저쪽의 ' + YIELD_K.ratio + '배는 되어야 합니다 (지금 ' + (Math.floor(rt * 10) / 10) + '배)';
  var cd = yieldCool(f, t); if (cd) return dipDays(cd) + ' 뒤에 다시 권할 수 있습니다';
  return '';
}
function yieldTerms(f, t, o) {
  var K = YIELD_K, rt = dipPower(f) / Math.max(1, dipPower(t));
  var x = { base: K.base, pow: Math.round(clamp((rt - K.ratio) * K.perRatio, 0, K.powHi)), envoy: o ? Math.round((o.cha - 70) * K.envoyK) : 0, ratio: Math.floor(rt * 10) / 10 };
  x.p = clamp(x.base + x.pow + x.envoy, 0, K.hi);
  return x;
}
function yieldChance(f, t, o) { return yieldTerms(f, t, o).p; }
function yieldTalkOk(b, o, t) { var p = yieldChance(b.owner, t, o); return !yieldCan(b.owner, t) && p >= YIELD_K.talkMin && p < 100; }
function yieldTalkNew(b, o, t) {
  var p = yieldChance(b.owner, t, o), S = duelNew('talk', o, dipSpeaker(t), { hpD: Math.round(DUEL_K.hp * (1 + (YIELD_K.talkHp - p) / 100)) });
  S.yb = b.id; S.yo = o.id; S.yt = t; S.yp = p;
  return S;
}
/* 세력 t 가 f 에게 항복한다: 거점 · 부대 · 무장 · 잡아 둔 포로 · 보물고가 모두 f 의 것이 된다(군주도 f 의 무장이 된다) → { bases, offs } */
function facSurrender(t, f) {
  var T = G.factions[t], i, nb = 0, no = 0;
  for (i = 0; i < G.bases.length; i++) { var b = G.bases[i]; if (b.owner !== t) continue; b.owner = f; if (b.corps) b.corps = 0; nb++; }
  for (i = 0; i < G.units.length; i++) { var u = G.units[i]; if (u.f === t) { u.f = f; if (u.corps) u.corps = 0; delete u.aim; } }
  for (i = 0; i < G.officers.length; i++) {
    var p = G.officers[i];
    if (p.st === 'captive' && p.capF === t) p.capF = f;                                   // t 가 잡아 두었던 포로는 f 가 넘겨받는다
    if (p.f !== t) continue;
    if (p.st === 'active' || p.st === 'travel') { p.f = f; p.loy = YIELD_K.loy; pastNote(p); if (bondOf(p)) p.loy = 100; no++; }
    else if (p.st === 'captive') {
      if (p.capF === f) { var hb = G.bases[p.loc], ci = hb.captives.indexOf(p.id); if (ci >= 0) hb.captives.splice(ci, 1); p.st = 'active'; p.capF = -1; p.f = f; p.loy = YIELD_K.loy; p.acted = true; pastNote(p); no++; }      // f 가 잡고 있던 t 의 무장은 풀려나 f 를 섬긴다
      else p.f = -1;
    }
  }
  T.alive = false; T.adv = -1;
  itemsFall(t, f, -1);
  var c = facCities(f)[0] || facBases(f)[0];
  logMsg(facName(t) + '군이 ' + facName(f) + '군에 항복했다 — 거점 ' + nb + '곳 · 무장 ' + no + '명', c ? c.c : undefined, c ? c.r : undefined, t, 3);
  ev({ t: 'fallen', f: t, by: f, b: -1, free: 0, cap: 0, capBy: 0, yield: 1, bases: nb, offs: no });
  reindex();
  checkVictory();
  return { bases: nb, offs: no };
}
/* 항복을 권한다. S = 끝난 설전(있으면 그 승패가 주사위를 대신한다) */
function cmdYield(b, id, t, S) {
  var f = b.owner, os = getIdle(b, [id]); if (!os) return ERR('보낼 무장을 고르세요');
  var why = yieldCan(f, t); if (why) return ERR(why);
  if (S && (S.kind !== 'talk' || !S.over || S.used || S.yb !== b.id || S.yo !== id || S.yt !== t)) return ERR('설전의 결과가 맞지 않습니다');
  if (!needAP(f, AP.treaty)) return ERR('행동력이 부족합니다');
  useAP(f, AP.treaty); markActed(os, 20);
  var p = yieldChance(f, t, os[0]), ok = S ? S.win === 'a' : rnd() * 100 < p;
  if (S) S.used = true;
  if (ok) { var got = facSurrender(t, f); os[0].merit += YIELD_K.merit; return { ok: true, success: true, p: p, o: os[0].id, bases: got.bases, offs: got.offs }; }
  dipOf().cd['y' + f + ':' + t] = G.turn + YIELD_K.cool; relAdd(f, t, -YIELD_K.refuse);
  logMsg(facName(t) + '군이 항복 권고를 물리쳤다', b.c, b.r, f, 0);
  return { ok: true, success: false, p: p, o: os[0].id, cool: YIELD_K.cool };
}
function pactErr(u, t, ploy) {""")
# ---- d 빼가기: 합류하는 대목을 따로 떼어 낸다(붙잡지 못했을 때도 같은 일을 한다)
s = c.s
A = "  if (okR) {\n    var from = far ? t.f : -1, fb = far ? G.bases[t.loc] : null;\n"
B = "    jot('recruit', b, 1, t.id);\n    return { ok: true, joined: true, p: p, far: far, from: from };\n  }\n"
assert s.count(A) == 1 and s.count(B) == 1, (s.count(A), s.count(B))
i0 = s.index(A); i1 = s.index(B, i0)
body = s[i0 + len("  if (okR) {\n"):i1]                                # 'var from = …' 부터 합류의 일 끝까지(들여쓰기 네 칸)
assert "o.merit += far ? 100 : 60;" in body and "pastNote(t);" in body and 'return' not in body, body[:200]
fn = ("/* 등용에 응한 무장 t 가 b 의 세력으로 넘어온다(v0.31: cmdRecruit 에서 떼어 냈다 — 붙잡지 못한 빼가기도 같은 일을 한다) → 떠나온 세력(재야 · 포로였으면 −1) */\n"
      "function recruitJoin(b, o, t, far) {\n" + body.replace('\n    ', '\n  ').replace('    var from', '  var from', 1) + "  return from;\n}\n")
new = ("  if (okR) {\n"
       "    if (TALK_K.hold && far && !S && t.f === G.player && !G.aiOnly && b.owner !== G.player && poachGuard(t)) {      // v0.31: 내 무장이 넘어가려 한다 — 내 차례에 설전으로 붙잡을 수 있다\n"
       "      poachHold(b, o, t, p); jot('recruit', b, 0, t.id);\n"
       "      return { ok: true, joined: false, held: true, p: p, far: far };\n"
       "    }\n"
       "    var from = recruitJoin(b, o, t, far);\n" + B)
s = s[:i0] + new + s[i1 + len(B):]
K0 = "function cmdRecruit(b, id, tid, S) {"
assert s.count(K0) == 1
s = s.replace(K0, fn + K0)
c.s = s
# 붙잡혀 있는 동안에는 일을 맡기지 못한다 · 차례를 넘기면 답하지 않은 것이 지나간다
c.rep("""    if (o.st === 'active') o.acted = !!jobOf(o);                  // 공사를 맡은 무장은 완공될 때까지 쉬지 못한다""",
      """    if (o.st === 'active') o.acted = !!jobOf(o) || (f === G.player && poachHeld(o));      // 공사를 맡은 무장은 완공될 때까지 쉬지 못한다 · v0.31: 남의 등용에 응하려는 무장도(답할 때까지)""")
c.rep("""  if (!G.aiOnly) duelAsksLapse();                                    // v0.16: 답하지 않은 일기토 신청""",
      """  if (!G.aiOnly) { duelAsksLapse(); talkAsksLapse(); poachLapse(); }      // v0.16: 답하지 않은 일기토 신청 · v0.31: 설전 · 붙잡지 않은 무장""")
c.save()

a = F('src/ai.js')
a.rep("""    if (DUEL_K.aiAsk > 0 && aiWantsDuel(u, tg) && chance(DUEL_K.aiAsk) && aiChallenge(u, tg)) return;""",
      """    if (DUEL_K.aiAsk > 0 && aiWantsDuel(u, tg) && chance(DUEL_K.aiAsk) && aiChallenge(u, tg)) return;
    if (TALK_K.aiAsk > 0 && aiWantsTalk(u, tg) && chance(TALK_K.aiAsk) && aiDebate(u, tg)) return;      // v0.31: 설전을 건다(지력이 높고 상대보다 나을 때)""")
a.save()
print('s3_talk ok')
