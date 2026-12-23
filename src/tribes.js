/* 이민족 (v0.51, 102 b) — 남만 · 강족 · 오환 · 산월. DOM 없음.
   성을 가진 세력이 아니다: 지도 끝의 제 땅에 살며, 가까운 성(at)을 때때로 친다. 싸움은 사건으로 풀린다(역사의 갈림길과 같은 창).
   G.tr[id] = { p: 세력 0~100, m: { 세력: 마음 0~100 }, c: { 세력: 놓아준 횟수 }, sub: 따르는 세력(없으면 −1), x: 토벌 { f, b, o: [무장], n: 병력, n0, t: 닿는 턴, st } , q: 쉬는 턴 }
   길 ① 선물(마음 ↑, 60 까지) ② 토벌 → 사로잡으면 놓아준다(마음 +, 일곱 번) · 재물을 받는다 · 벤다 ③ 마음이 100 이거나 일곱 번 놓아주면 따른다: 분기마다 병사나 군마를 보내고, 다시 치지 않고, 우두머리가 신하로 온다. */
var TRIBE_K = { on: typeof document !== 'undefined' ? 1 : 0, from: 20, m0: 30, p0: 55, grow: 1.5, raidP: 11, raidCool: 9, calm: 60, base: 2500, perP: 70, gift: 1000, giftBase: 6, giftPol: 12, giftCap: 60, giftCool: 3, free: 8, seven: 7, exMin: 3000, exMax: 15000, exFood: 0.6, exGo: 3, exBack: 2, aidGold: 1500, aidN: 3000, aidMood: 70, aidCool: 12, subN: 1500, subH: 1200, joinN: 4000, ap: 20, aiGift: 14 };
var TRIBES = [
  { id: 'nan', n: '남만', h: '蠻', c: '#7a5a2b', at: ['운남', '건녕', '교지', '장가'], xy: [25, 218], kings: ['맹획', '목록대왕', '타사대왕', '올돌골'], w: 'ploy', give: 'men', ds: '남쪽 밀림의 부족들. 독한 샘과 더위, 코끼리와 등갑을 믿는다', hint: '곧이곧대로 맞부딪치는 자들이라 꾀에 약합니다' },
  { id: 'qiang', n: '강족', h: '羌', c: '#5d6d7e', at: ['무위', '천수', '안정'], xy: [47, 80], kings: ['철리길', '월길'], w: 'force', give: 'horse', ds: '서쪽 고원의 기마 부족. 쇠 수레를 이어 싸운다', hint: '수레를 믿고 나오니, 바로 부딪쳐 흩어 놓으면 뒤가 없습니다' },
  { id: 'huan', n: '오환', h: '烏', c: '#4a4a55', at: ['북평', '계', '양평'], xy: [163, 18], kings: ['답돈', '가비능'], w: 'ploy', give: 'horse', ds: '북쪽 초원의 돌기병. 바람처럼 왔다가 사라진다', hint: '빠르기만 할 뿐 대열이 없습니다. 끌어들이면 이깁니다' },
  { id: 'yue', n: '산월', h: '越', c: '#4d6b2c', at: ['회계', '오', '시상', '건안', '여릉'], xy: [178, 152], kings: ['엄백호', '엄여'], w: 'heart', give: 'men', ds: '강동의 깊은 산에 흩어져 사는 사람들. 세금과 부역을 피해 들어간 이들도 많다', hint: '본디 백성이었던 이들이 많습니다. 마음을 얻는 것이 빠릅니다' }
];
function trDays(n) { return n * 10 + '일'; }
function trDef(id) { for (var i = 0; i < TRIBES.length; i++) if (TRIBES[i].id === id) return TRIBES[i]; return null; }
function trOf(id) { if (!G.tr) G.tr = {}; return G.tr[id] || (G.tr[id] = { p: TRIBE_K.p0, m: {}, c: {}, sub: -1, x: null, q: 0 }); }
function trMood(id, f) { var v = trOf(id).m[f]; return v === undefined ? TRIBE_K.m0 : v; }
function trMoodAdd(id, f, d, cap) { var v = trMood(id, f), w = clamp(Math.round(v + d), 0, 100); if (cap && d > 0) w = Math.max(v, Math.min(cap, w)); trOf(id).m[f] = w; return w - v; }
function trKing(D) { for (var i = 0; i < D.kings.length; i++) { var o = offByName(D.kings[i]); if (o && o.st !== 'dead' && o.f < 0 && (o.st === 'hidden' || o.st === 'free') && (!o.by || G.year - o.by >= 15)) return o; } return null; }
function trKingName(D) { var o = trKing(D); return o ? o.n : D.n + '의 우두머리'; }
function trBases(D, f) { return D.at.map(hBase).filter(function (b) { return b && b.owner >= 0 && (f === undefined || b.owner === f); }); }
function trStr(id) { return Math.round((TRIBE_K.base + trOf(id).p * TRIBE_K.perP) / 100) * 100; }      // 나오는 병력
function trNear(b) { for (var i = 0; i < TRIBES.length; i++) if (TRIBES[i].at.indexOf(b.n) >= 0) return TRIBES[i]; return null; }
function trWord(v) { return v >= 100 ? '따름' : v >= 80 ? '가까움' : v >= 60 ? '온화' : v >= 35 ? '서먹함' : '사나움'; }
function trSub(id, f) {                                          // 따르게 되었다 → 글
  var T = trOf(id), D = trDef(id), e = [], k = trKing(D), b = trBases(D, f)[0] || hHome(f); T.sub = f; T.m[f] = 100; T.q = G.turn; e.push(josa(D.n, '이가') + ' 우리를 따른다');
  if (k && hJoin(k, f, 100)) { k.loy = 100; e.push(josa(k.n, '이가') + ' 신하가 되었다 — 충성 100'); } if (b) { b.troops += TRIBE_K.joinN; e.push(b.n + '의 병력 +' + nf(TRIBE_K.joinN)); } e.push('분기마다 ' + (D.give === 'men' ? '병사 ' + nf(TRIBE_K.subN) + '명' : '군마 ' + nf(TRIBE_K.subH) + '필') + '을 보내온다');
  logMsg(josa(D.n, '이가') + ' ' + facName(f) + '군을 따르게 되었다', b ? b.c : undefined, b ? b.r : undefined, f, f === G.player ? 2 : 1); if (typeof chrEv === 'function') chrEv('tribe', id, f); return e;
}
/* ---------- 내가 하는 일 ---------- */
function trErr(D, b) { if (!b || b.owner < 0) return '맞닿은 성이 없습니다'; if (D.at.indexOf(b.n) < 0) return D.n + '과 맞닿은 성이 아닙니다'; return ''; }
function cmdTrGift(id, b, oid) {
  var D = trDef(id), T = trOf(id), f = b.owner, why = trErr(D, b); if (why) return ERR(why); if (T.sub === f) return ERR('이미 우리를 따릅니다'); if (T.x) return ERR('토벌이 끝난 뒤에 보냅니다'); if ((T.gt || 0) > G.turn) return ERR(trDays((T.gt) - G.turn) + ' 뒤에 다시 보낼 수 있습니다'); if (trMood(id, f) >= TRIBE_K.giftCap) return ERR('선물만으로는 더 가까워지지 않습니다');
  var os = getIdle(b, [oid]); if (!os || os.length !== 1) return ERR('사신을 고르세요'); if (b.gold < TRIBE_K.gift) return ERR('금이 부족합니다 (' + nf(TRIBE_K.gift) + ' 필요)'); if (!needAP(f, 10)) return ERR('행동력이 부족합니다');
  b.gold -= TRIBE_K.gift; useAP(f, 10); markActed(os, 20); T.gt = G.turn + TRIBE_K.giftCool; var d = trMoodAdd(id, f, TRIBE_K.giftBase + Math.max(os[0].pol, os[0].cha) / TRIBE_K.giftPol, TRIBE_K.giftCap); return { ok: true, d: d, now: trMood(id, f), who: os[0].n };
}
function trExFood(n) { return Math.round(n * TRIBE_K.exFood / 100) * 100; }
function cmdTrWar(id, b, ids, n) {
  var D = trDef(id), T = trOf(id), f = b.owner, why = trErr(D, b); if (why) return ERR(why); if (T.x) return ERR('이미 토벌에 나섰습니다'); if (T.sub === f) return ERR('우리를 따르는 이들입니다'); if (histOf().ask) return ERR('먼저 답할 일이 있습니다');
  var os = getIdle(b, ids); if (!os || !os.length || os.length > 3) return ERR('무장을 고르세요(셋까지)'); n = Math.min(n, b.troops, TRIBE_K.exMax, cmdCap(os[0])); if (n < TRIBE_K.exMin) return ERR('병력 ' + nf(TRIBE_K.exMin) + ' 이상이 있어야 합니다'); var fd = trExFood(n); if (b.food < fd) return ERR('병량이 부족합니다 (' + nf(fd) + ' 필요)'); if (!needAP(f, TRIBE_K.ap)) return ERR('행동력이 부족합니다');
  b.troops -= n; b.food -= fd; useAP(f, TRIBE_K.ap); T.x = { f: f, b: b.id, o: os.map(function (o) { return o.id; }), n: n, n0: n, t: G.turn + TRIBE_K.exGo, st: 'go' }; os.forEach(function (o) { o.job = { tr: id, b: b.id }; }); markActed(os, 20);
  logMsg(josa(os[0].n, '이가') + ' 군사 ' + nf(n) + '명을 이끌고 ' + D.n + ' 토벌에 나섰다', b.c, b.r, f, f === G.player ? 1 : 0); return { ok: true, t: TRIBE_K.exGo, n: n };
}
function cmdTrAid(id, b) {
  var D = trDef(id), T = trOf(id), f = b.owner, why = trErr(D, b); if (why) return ERR(why); if (T.sub !== f && trMood(id, f) < TRIBE_K.aidMood) return ERR('마음이 ' + TRIBE_K.aidMood + ' 이상이어야 합니다'); if ((T.at || 0) > G.turn) return ERR(trDays(T.at - G.turn) + ' 뒤에 다시 청할 수 있습니다'); if (T.sub >= 0 && T.sub !== f) return ERR('다른 세력을 따르고 있습니다');
  if (b.gold < TRIBE_K.aidGold) return ERR('금이 부족합니다 (' + nf(TRIBE_K.aidGold) + ' 필요)'); if (!needAP(f, 10)) return ERR('행동력이 부족합니다'); b.gold -= TRIBE_K.aidGold; useAP(f, 10); b.troops += TRIBE_K.aidN; T.at = G.turn + TRIBE_K.aidCool; T.p = Math.max(10, T.p - 8); return { ok: true, n: TRIBE_K.aidN };
}
/* 토벌대가 돌아온다: 병력은 떠난 성(없으면 가까운 우리 성)으로, 무장은 풀려난다 */
function trHome(id) {
  var T = trOf(id), x = T.x; if (!x) return; var b = G.bases[x.b]; if (b.owner !== x.f) b = dipFac(x.f) ? nearestOwnBase(x.f, b.c, b.r) : null; if (b) b.troops += Math.max(0, x.n);
  x.o.forEach(function (i) { var o = off(i); if (o && o.job && o.job.tr === id) { o.job = null; if (o.st === 'active' && b) { o.loc = b.id; o.acted = false; } } }); T.x = null; T.q = G.turn + 3;
}
function trOffs(x) { return x.o.map(off).filter(function (o) { return o && o.st === 'active' && o.f === x.f; }); }
var TR_WAYS = [{ k: 'force', t: '바로 부딪쳐 무너뜨린다', st: '무력 · 통솔', v: function (L) { return bestOf(L, 'war') * 0.6 + bestOf(L, 'ldr') * 0.4; }, s: '이기면 그들의 세력이 크게 꺾인다' }, { k: 'ploy', t: '꾀로 끌어내어 에워싼다', st: '지력', v: function (L) { return bestOf(L, 'int'); }, s: '군사를 적게 잃는다' }, { k: 'heart', t: '마음을 친다', st: '매력 · 정치', v: function (L) { return bestOf(L, 'cha') * 0.6 + bestOf(L, 'pol') * 0.4; }, s: '이기면 마음이 더 기운다' }];
function trOdds(id, way) { var T = trOf(id), D = trDef(id), x = T.x, W = TR_WAYS.filter(function (w) { return w.k === way; })[0], L = trOffs(x); return clamp(Math.round(48 + (W.v(L) - 74) * 1.3 + (x.n - trStr(id)) / 1000 * 4 + (D.w === way ? 14 : 0) + Math.min(12, (T.c[x.f] || 0) * 2)), 8, 95); }
function trFight(id, way) {                                      // → { win, loss }
  var T = trOf(id), x = T.x, D = trDef(id), p = trOdds(id, way), win = rnd() * 100 < p, k = (win ? 0.08 + rnd() * 0.07 : 0.28 + rnd() * 0.12) * (way === 'ploy' ? 0.7 : 1), loss = Math.round(x.n * k); x.n -= loss; T.p = clamp(T.p + (win ? (way === 'force' ? -22 : -14) : 6), 5, 100); if (win && way === 'heart') trMoodAdd(id, x.f, 4); trOffs(x).forEach(function (o) { o.merit += win ? 260 : 60; }); x.st = 'back'; x.t = G.turn + TRIBE_K.exBack; x.win = win; return { win: win, loss: loss };
}
function trOdd(p) { return p >= 75 ? '해 볼 만하다' : p >= 50 ? '반반' : p >= 30 ? '어렵다' : '매우 어렵다'; }
/* ---------- 사건 ---------- */
function trLead(x) { var L = trOf(x.tr).x ? trOffs(trOf(x.tr).x) : []; return L[0] || off(G.factions[G.player].lord); }
var TRIBEV = [
  { id: 'tr_raid', pic: 'tr_raid', n: '국경의 북소리', h: '寇', rep: 1, tr: 1, who: function () { return null; },
    text: function (x) { var D = trDef(x.tr), b = G.bases[x.b]; return D.n + '의 무리 ' + nf(x.n) + '명이 ' + b.n + '의 들로 내려왔다. ' + (trOf(x.tr).p >= 70 ? '올해는 떼가 크다. 밭과 창고를 노린다.' : '추수한 곡식과 가축을 노린다.') + ' 성 안의 병사는 ' + nf(b.troops) + '명이다.'; },
    say: function (x) { var b = G.bases[x.b], g = baseGov(b); return [g ? g.n : skyAdv(), '명을 내려 주십시오. 나가 싸울지, 달랠지.']; },
    opts: function (x) { var D = trDef(x.tr), T = trOf(x.tr), b = G.bases[x.b], L = baseOfficers(b), o = L.slice().sort(function (p, q) { return q.ldr + q.war - p.ldr - p.war; })[0], out = [], p = o ? clamp(Math.round(45 + (o.ldr + o.war - 150) * 0.5 + (b.troops - x.n) / 1000 * 5), 8, 95) : 0;
      if (o && b.troops > 1500) out.push({ k: 'fight', t: josa(o.n, '이가') + ' 나가 맞선다', s: '이기면 그들의 세력이 꺾이고 금을 얻는다 · ' + trOdd(p), ai: 55, go: function () { var win = rnd() * 100 < p, d = Math.round(b.troops * (win ? 0.06 : 0.2)), g; b.troops -= d; o.merit += win ? 200 : 40; T.q = G.turn + TRIBE_K.raidCool; if (win) { T.p = Math.max(5, T.p - 20); b.gold += 1500; return { t: josa(o.n, '이가') + ' 해 뜨기 전에 성문을 나섰다. 들에 흩어진 무리는 북소리에 놀라 짐을 버리고 산으로 달아났다.', e: ['병사 ' + nf(d) + '명을 잃었다', '빼앗은 것 금 +1,500', D.n + '의 세력이 꺾였다'] }; } g = Math.round(b.food * 0.2); b.food -= g; b.order = Math.max(20, b.order - 8); return { t: josa(o.n, '은는') + ' 매복에 걸려 성으로 물러났다. 밤새 들이 탔다.', e: ['병사 ' + nf(d) + '명을 잃었다', '병량 −' + nf(g) + ' · 치안 −8'] }; } });
      if (b.gold >= 2000) out.push({ k: 'gold', t: '재물을 주어 돌려보낸다', s: '금 −2,000 · 마음 +10', ai: 30, go: function () { b.gold -= 2000; T.q = G.turn + TRIBE_K.raidCool; trMoodAdd(x.tr, x.f, 10); return { t: '비단과 소금을 실은 수레가 나갔다. 그들은 활을 거두고 말머리를 돌렸다.', e: ['금 −2,000', D.n + '의 마음 +10'] }; } });
      out.push({ k: 'shut', t: '성문을 닫고 버틴다', s: '들의 곡식을 잃는다 · 치안 −6', ai: 15, go: function () { var g = Math.round(b.food * 0.15); b.food -= g; b.order = Math.max(20, b.order - 6); T.q = G.turn + TRIBE_K.raidCool; T.p = Math.min(100, T.p + 4); return { t: '사흘 동안 연기가 올랐다. 그들이 떠난 뒤에야 성문이 열렸다.', e: ['병량 −' + nf(g), '치안 −6'] }; } }); return out; } },
  { id: 'tr_war', pic: 'tr_war', n: '적진 앞에서', h: '討', rep: 1, tr: 1, who: function () { return null; },
    text: function (x) { var D = trDef(x.tr), T = trOf(x.tr), c = T.c[x.f] || 0; return '군사 ' + nf(T.x.n) + '명이 ' + D.n + '의 땅에 들어섰다. ' + josa(trKingName(D), '이가') + ' 무리 ' + nf(trStr(x.tr)) + '명을 모아 맞은편에 섰다.' + (c ? ' ' + ['', '한', '두', '세', '네', '다섯', '여섯'][Math.min(6, c)] + ' 번 놓아준 얼굴이다.' : ''); },
    say: function (x) { var D = trDef(x.tr), a = facAdv(G.player); return [a && a.int >= 70 ? a.n : trLead(x).n, a && a.int >= 70 ? D.hint + '.' : '명을 내려 주십시오.']; },
    opts: function (x) { return TR_WAYS.map(function (w) { return { k: w.k, t: w.t, s: w.s + ' · ' + w.st + ' · ' + trOdd(trOdds(x.tr, w.k)), ai: 33, go: function () { var D = trDef(x.tr), r = trFight(x.tr, w.k), L = trLead(x), kn = trKingName(D); if (r.win) { histOf().then = { id: 'tr_king', x: { f: x.f, tr: x.tr } }; return { t: w.k === 'force' ? josa(L.n, '이가') + ' 북을 울리며 한가운데를 뚫었다. 무리가 갈라지고 ' + josa(kn, '은는') + ' 말에서 떨어졌다.' : w.k === 'ploy' ? '거짓으로 물러난 길 끝에서 사방의 깃발이 일어섰다. ' + josa(kn, '은는') + ' 그제야 제가 어디 서 있는지 알았다.' : '밤에 잡은 이들을 먹이고 돌려보냈다. 아침에 싸우려는 이가 절반도 남지 않았고, ' + josa(kn, '은는') + ' 홀로 창을 쥐고 있었다.', e: [josa(kn, '을를') + ' 사로잡았다', '병사 ' + nf(r.loss) + '명을 잃었다'] }; } return { t: w.k === 'heart' ? '그들은 웃으며 화살로 답했다. 물러나는 길이 길었다.' : w.k === 'ploy' ? '그들은 따라 나오지 않았다. 기다리던 쪽이 먼저 지쳤다.' : '안개가 걷히자 산마다 사람이 서 있었다. ' + josa(L.n, '은는') + ' 뒤를 끊기기 전에 물러났다.', e: ['병사 ' + nf(r.loss) + '명을 잃고 돌아온다'] }; } }; }); } },
  { id: 'tr_king', pic: 'tr_king', n: '사로잡은 우두머리', h: '擒', rep: 1, tr: 1, chain: 1, who: function () { return null; },
    por: function (x) { if (x.k === undefined) { var q = trKing(trDef(x.tr)); x.k = q ? q.id : -1; } return x.k >= 0 ? [off(x.k)] : []; },      // 처음 본 얼굴 그대로(신하가 되거나 죽은 뒤에도)
    text: function (x) { var D = trDef(x.tr), T = trOf(x.tr), c = T.c[x.f] || 0; return josa(trKingName(D), '이가') + ' 묶인 채 끌려왔다. ' + (c === 0 ? '눈을 내리깔지 않는다. “길을 몰라 졌을 뿐이다.”' : c < 3 ? '또 졌는데도 고개를 든다. “이번에도 내 잘못은 아니다.”' : c < 6 ? '이번에는 한참 말이 없다. 뒤에 선 부족 사람들이 서로를 본다.' : '무릎을 꿇기 전에 먼저 절을 했다.'); },
    say: function (x) { var D = trDef(x.tr), c = trOf(x.tr).c[x.f] || 0; return [trKingName(D), c < 3 ? '놓아주면 다시 군사를 모아 싸우겠다!' : c < 6 ? '한 번만 더… 그때도 지면 할 말이 없다.' : '이제 무슨 낯으로 다시 싸우자 하겠습니까.']; },
    opts: function (x) { var D = trDef(x.tr), T = trOf(x.tr), c = T.c[x.f] || 0, kn = trKingName(D), b = trBases(D, x.f)[0] || hHome(x.f); return [
      { k: 'free', t: '줄을 풀어 준다', s: '마음 +' + TRIBE_K.free + ' · 놓아준 것 ' + (c + 1) + ' / ' + TRIBE_K.seven, ai: 70, go: function () { T.c[x.f] = c + 1; trMoodAdd(x.tr, x.f, TRIBE_K.free); if (T.c[x.f] >= TRIBE_K.seven || trMood(x.tr, x.f) >= 100) return { t: '줄이 풀렸는데도 ' + josa(kn, '은는') + ' 떠나지 않았다. “우리 사람들은 다시 배반하지 않겠습니다.” 산에 숨었던 이들이 하나둘 내려와 창을 땅에 놓았다.', e: trSub(x.tr, x.f) }; return { t: josa(kn, '은는') + ' 손목을 문지르며 몇 번이나 뒤를 돌아보았다. 제 사람들 앞에서 무슨 말을 할지 모르는 얼굴이었다.', e: [D.n + '의 마음 ' + trMood(x.tr, x.f), '놓아준 것 ' + (c + 1) + ' / ' + TRIBE_K.seven] }; } },
      { k: 'ransom', t: '몸값을 받고 돌려보낸다', s: '금 +4,000 · 군마 +1,000 · 마음 −12', ai: 20, go: function () { b.gold += 4000; b.w.horse += 1000; trMoodAdd(x.tr, x.f, -12); T.p = Math.max(5, T.p - 15); return { t: '사흘 뒤 말 떼와 궤짝이 진 앞에 놓였다. ' + josa(kn, '은는') + ' 돌아보지 않고 떠났다.', e: [b.n + '에 금 +4,000 · 군마 +1,000', D.n + '의 마음 −12'] }; } },
      { k: 'kill', t: '목을 베어 본을 보인다', s: '여러 해 잠잠하다 · 그들은 잊지 않는다', ai: 10, go: function () { var k = trKing(D); if (k) hDie(k.n); T.p = 5; T.q = G.turn + 72; for (var q in T.m) T.m[q] = Math.min(T.m[q], +q === x.f ? 0 : 100); T.m[x.f] = 0; T.c[x.f] = 0; return { t: '산이 조용해졌다. 다만 돌아오는 길목마다 돌을 쌓은 새 무덤이 있었다.', e: [josa(kn, '이가') + ' 죽었다', D.n + '은 두 해 동안 움직이지 않는다', D.n + '의 마음 0'] }; } }]; } }
];
/* ---------- 달마다 · 턴마다 ---------- */
function trTurn() {                                              // 턴이 넘어갈 때: 토벌대가 닿고 돌아온다
  if (!TRIBE_K.on || !G.tr) return; var id, H = histOf(); for (id in G.tr) { var T = G.tr[id], x = T.x; if (!x) continue; if (!dipFac(x.f) || !trOffs(x).length) { trHome(id); continue; }
    if (x.st === 'go' && G.turn >= x.t) { if (x.f === G.player && !G.aiOnly) { if (!H.ask) H.ask = { id: 'tr_war', x: { f: x.f, tr: id }, turn: G.turn }; } else { trFight(id, trDef(id).w); } }
    else if (x.st === 'back' && G.turn >= x.t && !(H.ask && H.ask.x && H.ask.x.tr === id)) { var n = x.n, L = trOffs(x)[0]; trHome(id); if (x.f === G.player && !G.aiOnly) logMsg((L ? L.n + '의 ' : '') + '토벌대가 돌아왔다 (병사 ' + nf(n) + '명)', G.bases[x.b].c, G.bases[x.b].r, x.f, 2); } }
}
function trMonth() {
  if (!TRIBE_K.on || G.over) return; var H = histOf(), quarter = G.month % 3 === 1; TRIBES.forEach(function (D) {
    var T = trOf(D.id), bs = trBases(D), k; if (T.sub >= 0) {
      if (!dipFac(T.sub) || !trBases(D, T.sub).length) { T.m[T.sub] = 55; T.c[T.sub] = 0; T.sub = -1; T.q = G.turn + 12; return; }
      if (quarter) { var hb = trBases(D, T.sub)[0]; if (D.give === 'men') hb.troops += TRIBE_K.subN; else hb.w.horse += TRIBE_K.subH; if (T.sub === G.player) logMsg(josa(D.n, '이가') + ' ' + (D.give === 'men' ? '병사 ' + nf(TRIBE_K.subN) + '명' : '군마 ' + nf(TRIBE_K.subH) + '필') + '을 보내왔다 (' + hb.n + ')', hb.c, hb.r, T.sub, 1); } return; }
    T.p = Math.min(100, T.p + TRIBE_K.grow); for (k in T.m) if (T.m[k] > TRIBE_K.m0 && T.m[k] < TRIBE_K.giftCap && rnd() < 0.25) T.m[k]--; if (G.turn < TRIBE_K.from || T.q > G.turn || T.x || T.p < 35 || !bs.length) return;
    bs.forEach(function (b) { if ((b.owner !== G.player || G.aiOnly) && trMood(D.id, b.owner) < TRIBE_K.giftCap && b.gold > 7000 && rnd() * 100 < TRIBE_K.aiGift) { b.gold -= TRIBE_K.gift; trMoodAdd(D.id, b.owner, 12, TRIBE_K.giftCap); } });
    if (rnd() * 100 >= TRIBE_K.raidP * (0.6 + T.p / 100)) return; var L = bs.filter(function (b) { return trMood(D.id, b.owner) < TRIBE_K.calm && !(b.owner === G.player && !G.aiOnly && G.peace && G.peace.until > G.turn); }); if (!L.length) return;
    L.sort(function (p, q) { return (p.troops + trMood(D.id, p.owner) * 120) - (q.troops + trMood(D.id, q.owner) * 120); }); var b = L[rnd() < 0.7 ? 0 : Math.floor(rnd() * L.length)], n = trStr(D.id);
    if (b.owner === G.player && !G.aiOnly) { if (H.ask) return; T.q = G.turn + TRIBE_K.raidCool; H.ask = { id: 'tr_raid', x: { f: G.player, tr: D.id, b: b.id, n: n }, turn: G.turn }; logMsg(josa(D.n, '이가') + ' ' + josa(b.n, '을를') + ' 노리고 내려왔다', b.c, b.r, G.player, 2); return; }
    T.q = G.turn + TRIBE_K.raidCool; if (b.troops > n * 0.9) { b.troops -= Math.round(n * 0.12); T.p = Math.max(5, T.p - 16); } else { b.troops = Math.round(b.troops * 0.85); b.food = Math.round(b.food * 0.8); b.order = Math.max(20, b.order - 6); } logMsg(josa(D.n, '이가') + ' ' + facName(b.owner) + '군의 ' + josa(b.n, '을를') + ' 쳤다', b.c, b.r, b.owner, 0); });
}
/* 사건 뒤에 이어지는 사건(사로잡은 우두머리): histDo 가 끝난 뒤 부른다 */
function trThen() { var H = G.hist; if (!H || !H.then) return; var t = H.then; delete H.then; H.ask = { id: t.id, x: t.x, turn: G.turn }; }
