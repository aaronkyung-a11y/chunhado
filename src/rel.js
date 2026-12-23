/* 무장 사이의 일 (v0.49, 101 c) — 벗과 원수가 생기고, 사람이 사람을 천거하고, 틀어진 사이를 풀고, 술자리가 벌어진다. DOM 없음.
   · 사이의 값 rlV(a, b) = 역사에서 온 바탕(REL_OLD) + 이 판에서 쌓인 것(G.rl.p['작은번호-큰번호']). REL_K.friend 이상이면 벗, REL_K.foe 이하면 원수.
     의형제 · 부부 · 핏줄(BONDS · G.ties)은 그대로 따로 있다 — 여기서는 그 밖의 사이만 다룬다.
   · 쌓이는 길: 한 부대에서 함께 적을 무너뜨리거나 성을 얻음(+win · +take) · 일기토에서 비김(+duel, 서로 다른 세력이어도) · 가까운 사람을 참수한 세력의 군주(mourn).
   · 하는 일: 벗을 부장으로 두면 공격 · 방어 ×pair, 원수가 한 부대면 ×rift · 원수가 이끄는 부대를 치면 ×rage · 등용에서 벗의 설득 +ask, 원수의 설득 −ask.
   · 사람의 일(AFFAIR): 달마다 많아야 하나, REL_K.gap 달 사이를 두고 내 세력에만 찾아온다. 묻고 답하는 틀은 역사의 갈림길(hist.js)과 같다 — 여러 번 일어날 수 있다(rep). */
var REL_K = { on: 1, friend: 40, foe: -40, win: 6, take: 10, duel: 12, mourn: -70, pair: 1.03, rift: 0.95, rage: 1.08, ask: 25, gap: 4, p: 55, max: 400 };
/* 역사의 사이(그해부터) */
var REL_OLD = [['능통', '감녕', -70, 203], ['능조', '감녕', -30, 0], ['위연', '양의', -60, 0], ['진궁', '조조', -60, 194], ['유비', '여포', -45, 196], ['장비', '여포', -60, 0], ['장소', '노숙', -40, 0], ['전풍', '봉기', -55, 0], ['저수', '곽도', -45, 0], ['심배', '허유', -60, 0], ['등애', '종회', -50, 0], ['마초', '조조', -80, 211], ['강유', '종회', 45, 0],
  ['관우', '장료', 60, 0], ['관우', '서황', 55, 0], ['제갈량', '서서', 60, 0], ['제갈량', '방통', 50, 0], ['서서', '방통', 45, 0], ['주유', '노숙', 60, 0], ['주유', '여몽', 45, 0], ['노숙', '여몽', 45, 208], ['태사자', '손책', 60, 195], ['태사자', '공융', 45, 0], ['방덕', '마초', 45, 0], ['순욱', '곽가', 50, 0], ['순욱', '순유', 55, 0], ['조조', '곽가', 55, 0], ['조조', '순욱', 45, 0], ['제갈량', '장완', 45, 0], ['제갈량', '비의', 45, 0], ['제갈량', '강유', 55, 227], ['장완', '비의', 45, 0], ['비의', '동윤', 50, 0], ['육손', '주연', 45, 0], ['황충', '엄안', 45, 0], ['제갈량', '노숙', 50, 208], ['방통', '노숙', 45, 0], ['진등', '유비', 45, 194]];
var REL_MAP = {}; REL_OLD.forEach(function (q) { REL_MAP[q[0] + '|' + q[1]] = REL_MAP[q[1] + '|' + q[0]] = q; });
function rlOf() { return G.rl || (G.rl = { p: {}, last: -99, c: {} }); }
function rlKey(a, b) { return a.id < b.id ? a.id + '-' + b.id : b.id + '-' + a.id; }
function rlV(a, b) {
  if (!a || !b || a === b || !REL_K.on) return 0; var q = REL_MAP[a.n + '|' + b.n], v = q && G.year >= q[3] ? q[2] : 0; if (G.rl) v += G.rl.p[rlKey(a, b)] || 0;
  return v > 100 ? 100 : (v < -100 ? -100 : v);
}
function rlKind(a, b) { var v = rlV(a, b); return v >= REL_K.friend ? '벗' : (v <= REL_K.foe ? '원수' : ''); }
function rlAdd(a, b, d) {                                       // 사이가 변한다 → 새로 벗 · 원수가 되었으면 그 이름
  if (!a || !b || a === b || !d || !REL_K.on) return ''; if (bondDirect(a, b) || tieDyn(a, b)) return '';      // 이미 더 깊은 사이
  var k0 = rlKind(a, b), R = rlOf(), k = rlKey(a, b), v = clamp((R.p[k] || 0) + d, -120, 120); if (v) R.p[k] = v; else delete R.p[k];
  var ks = Object.keys(R.p); if (ks.length > REL_K.max) { ks.sort(function (x, y) { return Math.abs(R.p[x]) - Math.abs(R.p[y]); }); for (var i = 0; i < 40; i++) delete R.p[ks[i]]; }
  var k1 = rlKind(a, b); if (k1 && k1 !== k0) { rlSay(a, b, k1); return k1; } return '';
}
function rlSay(a, b, k) {
  if (G.aiOnly || (a.f !== G.player && b.f !== G.player)) return; var p = offAt(a.f === G.player ? a : b);
  logMsg(josa(a.n, '과와') + ' ' + josa(b.n, '이가') + ' ' + (k === '벗' ? '벗이 되었다' : '원수가 되었다'), p.c, p.r, G.player, 2);
}
function rlUnit(u, d) { var m = uMembers(u), i, j; for (i = 0; i < m.length; i++) for (j = i + 1; j < m.length; j++) rlAdd(m[i], m[j], d); }      // 한 부대에서 함께 이겼다
function rlUnitK(u) {                                           // 부대의 공격 · 방어에 곱하는 값
  if (!REL_K.on || !u.off || u.off.length < 2) return 1; var L = off(u.off[0]), k = 1, i, v, up = false, dn = false;
  for (i = 1; i < u.off.length; i++) { v = rlV(L, off(u.off[i])); if (v >= REL_K.friend) up = true; else if (v <= REL_K.foe) dn = true; }
  if (u.off.length > 2 && rlV(off(u.off[1]), off(u.off[2])) <= REL_K.foe) dn = true;
  if (up) k *= REL_K.pair; if (dn) k *= REL_K.rift; return k;
}
function rlFace(a, d) { if (!REL_K.on || !a.off || !d.off) return false; return rlV(off(a.off[0]), off(d.off[0])) <= REL_K.foe; }      // 원수가 이끄는 부대를 만났다
function rlNear(o) {                                            // o 의 벗과 원수들 [{ o, v }] — 살아 있고 세상에 나온 사람만
  var out = []; G.officers.forEach(function (q) { if (q === o || q.st === 'dead' || q.st === 'hidden') return; var v = rlV(o, q); if (v >= REL_K.friend || v <= REL_K.foe) out.push({ o: q, v: v }); });
  return out.sort(function (a, b) { return b.v - a.v; });
}
function rlMourn(t, f) {                                        // t 가 세력 f 에게 참수되었다: 가까운 사람들이 그 군주를 원수로 여긴다
  var L = f >= 0 && G.factions[f] ? off(G.factions[f].lord) : null, n = 0; if (!L) return 0;
  G.officers.forEach(function (q) { if (q === t || q === L || q.st === 'dead' || q.st === 'hidden' || q.f === f) return; if (bondDirect(q, t) || tieDyn(q, t) || rlV(q, t) >= REL_K.friend) { if (rlAdd(q, L, REL_K.mourn)) n++; } }); return n;
}
/* 등용: 권하는 사람 o · 우리 군주 L 과의 사이가 보태는 값 { v, w: [[까닭, 값]…] }. 더 깊은 사이(tie)로 이미 세었으면 벗은 다시 세지 않는다 */
function rlAsk(o, t, L, tie, k) {
  var v = 0, w = [], n = Math.round(REL_K.ask * k), a = rlKind(o, t), b = L && L !== o ? rlKind(L, t) : '';
  if (a === '벗' && !tie) { v += n; w.push(['벗의 설득', n]); } else if (a === '원수') { v -= n; w.push(['원수가 권함', -n]); }
  if (b === '원수') { v -= n; w.push(['우리 군주를 원수로 여김', -n]); } else if (b === '벗' && !bondWith(t, L.f)) { v += n; w.push(['우리 군주와 벗', n]); }
  return { v: v, w: w };
}
/* ---------- 사람의 일 ---------- */
function afMine() { return G.officers.filter(function (o) { return o.f === G.player && o.st === 'active' && o.unit === null && !isLord(o) && G.bases[o.loc] && G.bases[o.loc].owner === G.player && G.bases[o.loc].kind === 'city'; }); }
function afPick(L) { return L.length ? L[Math.floor(rnd() * L.length)] : null; }
function afB(o) { return G.bases[o.loc]; }
function afRich(n) { var b = hHome(G.player); return !!b && b.gold >= n; }
function afPay(n) { var b = hHome(G.player); b.gold = Math.max(0, b.gold - n); }
function afBest(o) { return Math.max(o.ldr, o.war, o.int, o.pol); }
var AFFAIR = [
  /* 천거 */
  { id: 'af_rec', pic: 'af_rec', n: '사람을 천거하다', h: '薦', rep: 1, w: 34,
    who: function () {
      var M = afMine().filter(function (o) { return o.int >= 70 || o.pol >= 72 || o.cha >= 75; }), T = G.officers.filter(function (t) { if (t.st !== 'free' && !(t.st === 'hidden' && !t.kid && t.y && t.y <= G.year + 1 && t.by && G.year - t.by >= 16)) return false; if (t.f >= 0 || afBest(t) < 62 || (t.dy && t.dy <= G.year)) return false; if (t.n === '제갈량' && !hDone('sangu')) return false; /* 삼고초려의 몫 */ var b = G.bases[t.loc]; return b && (b.owner === G.player || (b.owner < 0 && hAdj(b, G.player))); }), best = null;
      if (!M.length || !T.length) return null; T.forEach(function (t) { M.forEach(function (o) { var v = afBest(t) + (rlV(o, t) >= REL_K.friend || bondDirect(o, t) ? 40 : 0) + (o.loc === t.loc ? 6 : 0) + rnd() * 18; if (!best || v > best.v) best = { v: v, o: o.id, t: t.id }; }); });
      return { f: G.player, o: best.o, t: best.t }; },
    por: function (x) { return [off(x.o), off(x.t)]; },
    text: function (x) { var o = off(x.o), t = off(x.t), w = t.cha >= 88 && t.cha > afBest(t) ? '사람의 마음을 여는' : t.war >= Math.max(t.int, t.pol, t.ldr) ? '힘과 담력이 남다른' : (t.int >= Math.max(t.pol, t.ldr) ? '꾀가 깊은' : (t.pol >= t.ldr ? '고을을 다스릴 만한' : '군사를 부릴 줄 아는')); return josa(o.n, '이가') + ' 조용히 찾아와 한 사람을 천거한다. ' + G.bases[t.loc].n + '에 묻혀 사는 ' + t.n + ', ' + w + ' 사람이라 한다.'; },
    say: function (x) { return [off(x.o).n, rlV(off(x.o), off(x.t)) >= REL_K.friend ? '제 벗이라 드리는 말씀이 아닙니다. 놓치면 두고두고 아까울 사람입니다.' : '사람을 알아보는 것도 신하의 일입니다. 한번 만나 보십시오.']; },
    opts: function (x) { var o = off(x.o), t = off(x.t), L = off(G.factions[G.player].lord), home = L.unit === null && L.st === 'active' && !L.acted, p1 = clamp(Math.round(48 + (L.cha - 60) * 0.5 + (rlV(o, t) >= REL_K.friend ? 25 : 0)), 20, 90), p2 = clamp(p1 + 25, 30, 97), out = [];
      function come(p) { t.y = Math.min(t.y || G.year, G.year); if (rnd() * 100 < p) { if (t.st === 'hidden') { t.st = 'free'; t.f = -1; } var j = hJoin(t, G.player, 86); if (j) { rlAdd(o, t, 30); o.merit += 60; return { t: josa(t.n, '이가') + ' 문을 열고 나와 절했다. “부르시기를 기다렸습니다.”', e: [josa(t.n, '이가') + ' 우리 편이 되었다', '천거한 ' + josa(o.n, '과와') + ' 가까워졌다'] }; } } if (t.st === 'hidden') { t.st = 'free'; t.f = -1; } return { t: josa(t.n, '은는') + ' 병을 핑계로 나오지 않았다. 다만 심부름꾼을 빈손으로 돌려보내지는 않았다.', e: [josa(t.n, '이가') + ' ' + G.bases[t.loc].n + '의 재야에 있다 — 등용할 수 있다'] }; }
      if (home) out.push({ k: 'self', t: josa(L.n, '이가') + ' 몸소 찾아간다', s: '이번 턴에 ' + josa(L.n, '은는') + ' 다른 일을 하지 못한다 · 올 가능성 ' + (p2 >= 75 ? '높음' : '반반'), ai: 40, go: function () { L.acted = true; return come(p2); } });
      if (afRich(500)) out.push({ k: 'gold', t: '예물을 갖추어 부른다', s: '금 500 · 올 가능성 ' + (p1 >= 65 ? '높음' : (p1 >= 40 ? '반반' : '낮음')), ai: 40, go: function () { afPay(500); return come(p1); } });
      out.push({ k: 'no', t: '지금은 사람이 넉넉하다', s: o.n + '의 충성 −2', ai: 20, go: function () { if (!bondOf(o)) o.loy = Math.max(10, o.loy - 2); return { t: josa(o.n, '은는') + ' 더 말하지 않고 물러났다.', e: [] }; } }); return out; } },
  /* 원수끼리 한 집안 */
  { id: 'af_feud', pic: 'af_feud', n: '한 장막의 두 원수', h: '仇', rep: 1, w: 30,
    who: function () { var M = afMine(), i, j, L = []; for (i = 0; i < M.length; i++) for (j = i + 1; j < M.length; j++) if (rlV(M[i], M[j]) <= REL_K.foe && !(rlOf().c['q' + rlKey(M[i], M[j])] > G.turn)) L.push([M[i].id, M[j].id]); var q = afPick(L); return q ? { f: G.player, o: q[0], t: q[1] } : null; },
    por: function (x) { return [off(x.o), off(x.t)]; },
    text: function (x) { return off(x.o).n + ', 그리고 ' + off(x.t).n + '. 두 사람은 한자리에 앉지 않는다. 어제는 군량을 나누는 일로 칼자루에 손이 갔다. 그대로 두면 싸움터에서 서로 돕지 않을 것이다.'; },
    say: function (x) { return [off(x.o).n, '같은 하늘 아래 있는 것도 주공의 얼굴을 보아 참는 것입니다.']; },
    opts: function (x) { var a = off(x.o), b = off(x.t), L = off(G.factions[G.player].lord), p = clamp(Math.round(35 + (L.cha - 60) * 0.7), 15, 85), R = rlOf(), kk = 'q' + rlKey(a, b), out = [];
      if (afRich(400)) out.push({ k: 'feast', t: '잔치를 열어 술을 나누게 한다', s: '금 400 · 군주의 매력이 높을수록 잘 풀린다', ai: 45, go: function () { afPay(400); R.c[kk] = G.turn + 36; if (rnd() * 100 < p) { rlAdd(a, b, 55 - Math.min(0, rlV(a, b) + 40)); return { t: '술이 세 순배 돌자 ' + josa(a.n, '이가') + ' 먼저 잔을 들었다. “지난 일은 이 잔에 묻겠소.” ' + josa(b.n, '은는') + ' 말없이 잔을 비웠다.', e: ['두 사람이 원한을 풀었다'] }; } [a, b].forEach(function (o) { if (!bondOf(o)) o.loy = Math.max(10, o.loy - 4); }); return { t: '잔이 날아갔다. 자리는 엉망이 되고 두 사람은 끌려 나갔다.', e: ['두 사람의 충성 −4'] }; } });
      out.push({ k: 'part', t: '서로 다른 일을 맡겨 떼어 놓는다', s: '한 부대에만 넣지 않으면 된다 · 한 해 동안 조용하다', ai: 40, go: function () { R.c[kk] = G.turn + 36; rlAdd(a, b, 5); return { t: '두 사람이 마주칠 일을 줄였다. 풀린 것은 없지만 칼은 칼집에 들어갔다.', e: [] }; } });
      out.push({ k: 'let', t: '모른 체한다', s: '두 사람의 충성 −3', ai: 15, go: function () { R.c[kk] = G.turn + 18; [a, b].forEach(function (o) { if (!bondOf(o)) o.loy = Math.max(10, o.loy - 3); }); return { t: '장막 안의 공기가 하루가 다르게 차가워졌다.', e: ['두 사람의 충성 −3'] }; } }); return out; } },
  /* 벗에게 보내는 편지 */
  { id: 'af_let', pic: 'af_let', n: '적진의 벗', h: '書', rep: 1, w: 26,
    who: function () { var M = afMine(), L = []; G.officers.forEach(function (t) { if (t.f < 0 || t.f === G.player || t.st !== 'active' || t.unit !== null || isLord(t) || bondOf(t) || t.loy >= 96 || !dipFac(t.f)) return; M.forEach(function (o) { if (rlV(o, t) >= REL_K.friend) L.push([o.id, t.id]); }); }); var q = afPick(L); return q ? { f: G.player, o: q[0], t: q[1] } : null; },
    por: function (x) { return [off(x.o), off(x.t)]; },
    text: function (x) { var o = off(x.o), t = off(x.t); return josa(o.n, '이가') + ' 편지 한 통을 들고 왔다. ' + facName(t.f) + '군에 있는 벗 ' + t.n + '에게 보내려는 것이라 한다. 봉하지 않은 채로 내민다.'; },
    say: function (x) { return [off(x.o).n, '사사로운 글이나 주공께 숨길 것은 없습니다. 읽어 보시고 정해 주십시오.']; },
    opts: function (x) { var o = off(x.o), t = off(x.t), p = clamp(Math.round((100 - t.loy) * 1.6 + 6), 5, 70); return [
      { k: 'ask', t: '“우리에게 오라”고 한 줄을 더 적는다', s: t.n + '의 충성 −12 · 마음이 흔들렸으면 넘어온다', ai: 45, go: function () { t.loy = Math.max(20, t.loy - 12); if (rnd() * 100 < p && !facAdvIs(t)) { var from = facName(t.f), j = hJoin(t, G.player, 84); if (j) return { t: '보름 뒤 새벽, ' + josa(t.n, '이가') + ' 말 한 필만 끌고 성문 앞에 섰다.', e: [josa(t.n, '이가') + ' ' + from + '군을 떠나 우리에게 왔다'] }; } hRel(G.player, t.f, relOf(G.player, t.f) - 4); return { t: '답장이 왔다. “그대의 마음은 고마우나 섬기는 이가 있소.” 글씨가 전보다 흐트러져 있었다.', e: [t.n + '의 충성 −12', facName(t.f) + '군과의 우호 −4'] }; } },
      { k: 'plain', t: '그대로 보내게 한다', s: o.n + '의 충성 +5 · 두 사람의 사이가 깊어진다', ai: 40, go: function () { if (!bondOf(o)) o.loy = Math.min(100, o.loy + 5); rlAdd(o, t, 15); return { t: '편지에는 옛날에 함께 본 강물 이야기뿐이었다. ' + josa(o.n, '은는') + ' 깊이 절하고 물러났다.', e: [bondOf(o) ? '두 사람의 사이가 깊어졌다' : o.n + '의 충성 +5'] }; } },
      { k: 'stop', t: '적과 글을 나누는 것을 금한다', s: o.n + '의 충성 −4', ai: 15, go: function () { if (!bondOf(o)) o.loy = Math.max(10, o.loy - 4); return { t: josa(o.n, '은는') + ' 편지를 촛불에 태웠다.', e: bondOf(o) ? [] : [o.n + '의 충성 −4'] }; } }]; } },
  /* 술자리 */
  { id: 'af_wine', pic: 'af_wine', n: '밤늦은 술자리', h: '酒', rep: 1, w: 22,
    who: function () { var M = afMine(), L = M.filter(function (o) { return o.war >= 82 && o.int < 65 && M.filter(function (q) { return q.loc === o.loc; }).length >= 3 && ageOf(o) >= 18; }), o = afPick(L); if (!o) return null; var P = M.filter(function (q) { return q.loc === o.loc && q !== o && ageOf(q) >= 18; }).sort(function (a, b) { return b.war - a.war; }); return P.length ? { f: G.player, o: o.id, t: P[0].id } : null; },
    por: function (x) { return [off(x.o), off(x.t)]; },
    text: function (x) { return afB(off(x.o)).n + '의 병영에서 밤마다 술판이 벌어진다. 벌이는 사람은 ' + off(x.o).n + ', 붙들려 앉은 사람은 ' + off(x.t).n + '. 번을 서야 할 군사들까지 기웃거린다.'; },
    say: function (x) { return [off(x.o).n, '내일 죽을지도 모르는 몸들이오. 한 잔쯤 어떻습니까!']; },
    opts: function (x) { var o = off(x.o), t = off(x.t), b = afB(o), L = baseOfficers(b).filter(function (q) { return !isLord(q); }), out = [];
      if (afRich(200)) out.push({ k: 'join', t: '술을 내리고 함께 어울린다', s: '금 200 · 그 성 무장들의 충성 +4 · 치안 −6 · 두 사람이 가까워진다', ai: 45, go: function () { afPay(200); L.forEach(function (q) { if (!bondOf(q)) q.loy = Math.min(100, q.loy + 4); }); b.order = Math.max(20, b.order - 6); rlAdd(o, t, 25); return { t: '그날 밤만은 윗자리도 아랫자리도 없었다. 새벽에 ' + josa(o.n, '이가') + ' ' + josa(t.n, '을를') + ' 업고 돌아갔다.', e: [b.n + ' 무장들의 충성 +4', b.n + '의 치안 −6'] }; } });
      out.push({ k: 'scold', t: '군령대로 술독을 깨뜨린다', s: '치안 +6 · 기력 +5 · ' + o.n + '의 충성 −4', ai: 35, go: function () { b.order = Math.min(100, b.order + 6); b.morale = Math.min(100, b.morale + 5); if (!bondOf(o)) o.loy = Math.max(10, o.loy - 4); return { t: '깨진 독에서 술이 흘러 마당을 적셨다. 군사들은 제 자리로 뛰어갔다.', e: [b.n + '의 치안 +6 · 기력 +5'].concat(bondOf(o) ? [] : [o.n + '의 충성 −4']) }; } });
      out.push({ k: 'let', t: '못 본 척 지나간다', s: '치안 −3', ai: 20, go: function () { b.order = Math.max(20, b.order - 3); return { t: '웃음소리가 새벽까지 그치지 않았다.', e: [b.n + '의 치안 −3'] }; } }); return out; } },
  /* 스승과 제자 */
  { id: 'af_teach', pic: 'af_teach', n: '배움을 청하다', h: '師', rep: 1, w: 24,
    who: function () { var M = afMine(), S = M.filter(function (q) { return q.by && ageOf(q) >= 15 && ageOf(q) <= 26 && !(rlOf().c['s' + q.id] > G.turn); }), y = afPick(S); if (!y) return null; var T = M.filter(function (q) { return q !== y && ageOf(q) >= ageOf(y) + 8 && (q.int >= 84 || q.war >= 90 || q.ldr >= 88 || q.pol >= 86) && rlV(q, y) > REL_K.foe; }).filter(function (q) { var k = this.key(q, y)[0]; return q[k] - y[k] >= 8; }, this), t = afPick(T); return t ? { f: G.player, o: y.id, t: t.id } : null; },
    por: function (x) { return [off(x.o), off(x.t)]; }, key: function (t, y) { return [['int', '지력'], ['war', '무력'], ['ldr', '통솔'], ['pol', '정치']].filter(function (k) { return t[k[0]] >= 80; }).sort(function (a, b) { return (t[b[0]] - y[b[0]]) - (t[a[0]] - y[a[0]]); })[0]; },      // 가르칠 것: 스승이 가장 앞선 것
    text: function (x) { var y = off(x.o), t = off(x.t); return '아직 ' + ageOf(y) + '살인 ' + josa(y.n, '이가') + ' ' + t.n + '의 문 앞에서 사흘을 기다렸다. 가르침을 받고 싶다는 것이다. ' + josa(t.n, '은는') + ' 주공의 뜻을 묻는다.'; },
    say: function (x) { return [off(x.t).n, '눈이 살아 있는 아이입니다. 다만 가르치자면 제 일을 얼마쯤 놓아야 합니다.']; },
    opts: function (x) { var y = off(x.o), t = off(x.t), K = this.key(t, y), v = Math.max(1, Math.min(4, Math.round((t[K[0]] - y[K[0]]) / 8))); return [
      { k: 'yes', t: '제자로 들이게 한다', s: y.n + '의 ' + K[1] + ' +' + v + ' · 두 사람은 이번 턴에 다른 일을 하지 못한다', ai: 75, go: function () { y[K[0]] = Math.min(100, y[K[0]] + v); y.acted = t.acted = true; rlOf().c['s' + y.id] = G.turn + 108; rlAdd(y, t, 45); return { t: '등불이 새벽까지 꺼지지 않았다. ' + josa(y.n, '은는') + ' 하루에 하나를 묻고 열을 적었다.', e: [y.n + '의 ' + K[1] + ' +' + v, josa(t.n, '과와') + ' 사제의 정을 맺었다'] }; } },
      { k: 'no', t: '지금은 싸움이 먼저다', s: '아무 일도 없다', ai: 25, go: function () { rlOf().c['s' + y.id] = G.turn + 36; return { t: josa(y.n, '은는') + ' 고개를 숙이고 창을 들러 갔다.', e: [] }; } }]; } }
];
function facAdvIs(t) { return t.f >= 0 && G.factions[t.f] && (G.factions[t.f].adv === t.id || G.factions[t.f].heir === t.id); }
/* 달이 바뀔 때(역사의 갈림길 다음): 내 세력에 사람의 일이 하나 찾아온다 */
function rlMonth() {
  if (!REL_K.on || G.histOff || G.aiOnly || G.over || G.player < 0 || !dipFac(G.player)) return; var R = rlOf(), H = histOf(); if (H.ask || G.turn - R.last < REL_K.gap * 3 || rnd() * 100 >= REL_K.p) return;
  var L = AFFAIR.slice(), s, v, i, E, x; while (L.length) { s = 0; L.forEach(function (q) { s += q.w; }); v = rnd() * s; for (i = 0; i < L.length - 1; i++) { v -= L[i].w; if (v < 0) break; } E = L.splice(i, 1)[0]; if (R.prev === E.id && L.length > 1) continue; x = E.who(); if (x) { R.last = G.turn; R.prev = E.id; H.ask = { id: E.id, x: x, turn: G.turn }; return; } }
}
