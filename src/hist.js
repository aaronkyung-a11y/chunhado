/* ---------- 역사의 갈림길(v0.44 — 100) ----------
   (12-22 20:13) 완성도를 높이는 다섯 가지의 둘째 — "역사 속 사건에 선택지를" → (20:15) "다 반영해야지"
   달마다 조건이 맞는 사건을 하나 고른다. 정하는 세력이 AI 면 그 자리에서(역사대로 갈 때가 많게), 사람이면 내 차례에 묻는다(G.hist.ask — 턴을 넘기면 마지막 것으로 정해진다).
   사건 하나: id · n 이름 · h 한자 · pic 그림(hist/<pic>-<지문>.webp) · y [해, 해] · who() → null 이거나 { f: 정하는 세력, … }(번호와 글자만 — 저장된다)
             · text(x) 사연 · say(x) → [말하는 무장의 이름, 말] · opts(x) → [{ k, t 단추, s 얻고 잃는 것, ai 무게, go(x) → { t: 뒷이야기, e: [바뀐 것…], next } }]. 마지막 것이 '묻지 않고 지나갔을 때'다
   규칙만 있다(화면은 ui_panels.js 의 showHist). 사건이 바꾸는 것은 모두 아래의 도우미로 한다 — 군주를 옮기거나 거점을 비우는 일은 원래의 규칙(facSurrender · succeed · fleeOfficer)을 탄다 */
var HIST_K = { on: 1, p: 50, gap: 2, chain: 1 };      // p 조건이 맞은 달에 일어날 확률(%) · gap 사람에게 묻는 사건은 이만큼(달) 사이를 둔다 · chain 이어지는 사건은 확률을 묻지 않는다
function histOf() { if (!G.hist) G.hist = { done: {}, st: {}, ask: null, last: -99 }; return G.hist; }
function hDone(id) { return !!(G.hist && G.hist.done[id]); }
function hO(n) { return offByName(n) || null; }
function hIn(n, f) { var o = hO(n); return !!o && o.f === f && (o.st === 'active' || o.st === 'travel'); }      // 그 세력을 섬기고 있다(옥에 갇히지 않았다)
function hFree(n) { var o = hO(n); return !!o && (o.st === 'free' || o.st === 'hidden'); }
function hLord() { for (var a = 0; a < arguments.length; a++) for (var i = 0; i < G.factions.length; i++) { var F = G.factions[i]; if (F.alive && off(F.lord) && off(F.lord).n === arguments[a]) return i; } return -1; }      // 이름이 먼저 나온 사람부터 — 그가 군주인 살아 있는 세력
function hBase(n) { for (var i = 0; i < G.bases.length; i++) if (G.bases[i].n === n) return G.bases[i]; return null; }
function hOwn(n, f) { var b = hBase(n); return !!b && b.owner === f; }
function hMe(f) { return f === G.player && !G.aiOnly; }
function hNear(a, b) { return dipNear(a, b); }
function hAdj(b, f) { return ADJ[b.id].some(function (e) { return G.bases[e.to].owner === f; }); }
function hFront(f, t) { return facCities(f).filter(function (b) { return hAdj(b, t); }); }      // t 와 맞닿은 f 의 도시들
function hHome(f) { var F = G.factions[f], L = off(F.lord), b = L && L.unit === null ? G.bases[L.loc] : null; return b && b.owner === f ? b : (facCities(f)[0] || facBases(f)[0]); }      // 군주가 있는 거점
function hYr(a, b) { return G.year >= a && G.year <= b; }
function hP(p) { return rnd() * 100 < p; }
function hMul(b, k) { var d = b.troops - Math.round(b.troops * k); b.troops -= d; return d; }
function hMorF(f, d) { facBases(f).forEach(function (b) { b.morale = clamp(b.morale + d, 0, 100); }); facUnits(f).forEach(function (u) { u.morale = clamp(u.morale + d, 0, 100); }); }
function hLoyF(f, d) { facOfficers(f).forEach(function (o) { if (!isLord(o) && !(d < 0 && bondOf(o))) o.loy = clamp(o.loy + d, 10, 100); }); }
function hRel(a, b, v) { dipOf(); if (a === b || !dipFac(a) || !dipFac(b)) return; G.dip.rel[dipKey(a, b)] = clamp(Math.round(v), 0, 100); }
function hPact(a, b, t, turns) { if (a === b || !dipFac(a) || !dipFac(b)) return false; dipOf().pact[dipKey(a, b)] = { t: t, until: G.turn + turns, by: a }; return true; }
function hNoPact(a, b) { if (G.dip) delete G.dip.pact[dipKey(a, b)]; }
/* 무장이 세력 f 로 온다(재야 · 숨은 사람 · 남의 신하 · 포로 — 부대에 있으면 오지 못한다) */
function hJoin(n, f, loy) {
  var o = typeof n === 'string' ? hO(n) : n; if (!o || o.st === 'dead' || o.unit !== null || isLord(o)) return null;
  if (o.st === 'captive') { var hb = G.bases[o.loc], i = hb.captives.indexOf(o.id); if (i >= 0) hb.captives.splice(i, 1); }
  if (o.f >= 0 && G.factions[o.f].adv === o.id) G.factions[o.f].adv = -1;
  if (o.f >= 0 && o.f !== f && jobOf(o)) return null;
  var b = hHome(f); o.st = 'active'; o.f = f; o.loc = b.id; o.capF = -1; o.dest = -1; o.unit = null; o.acted = true; o.j = null; o.loy = bondOf(o) ? 100 : loy; pastNote(o);
  if (o.rk) rankSet(o, 0);
  if (!facAdv(f)) autoAdvisor(f);
  return o;
}
function hDie(n) {                                                          // 사건으로 죽는다(군주는 쓰지 않는다 — hSlay)
  var o = hO(n); if (!o || o.st === 'dead' || isLord(o) || o.unit !== null) return null;
  var f = o.f; if (o.st === 'captive') { var hb = G.bases[o.loc], i = hb.captives.indexOf(o.id); if (i >= 0) hb.captives.splice(i, 1); }
  itemsLeave(o, f >= 0 && G.factions[f].alive ? f : -1); o.st = 'dead'; o.died = G.year; o.f = -1; o.capF = -1; o.job = null; delete o.sick;
  if (f >= 0 && G.factions[f].alive) { if (G.factions[f].heir === o.id) G.factions[f].heir = -1; if (G.factions[f].adv === o.id) autoAdvisor(f); if (f === G.player) corpsFix(); }
  return o;
}
function hSlay(f) { var L = off(G.factions[f].lord); if (L.unit !== null) return null; return succeed(f, L, ageOf(L), '피살') || 1; }      // 군주가 시해된다 → 뒤를 잇는다
/* 거점이 싸움 없이 넘어간다: 있던 무장은 가까운 제 거점으로. 마지막 거점이면 하지 않는다 */
function hGive(b, f) {
  var old = b.owner; if (old === f || (old >= 0 && facBases(old).length < 2)) return false;
  if (old >= 0) {
    b.plots.forEach(function (p) { if (p.fac && !p.fac.done) { freeBuilders(p.fac, true); p.fac = null; } });
    baseOfficers(b).forEach(function (o) { o.job = null; fleeOfficer(o, b.c, b.r, b.id); });
    G.officers.forEach(function (o) { if (o.st === 'travel' && o.f === old && o.dest === b.id) { var nb = nearestOwnBase(old, b.c, b.r, b.id); if (nb) o.dest = nb.id; } });
    b.captives.slice().forEach(function (id) { var o = off(id); if (o.capF !== old) return; if (o.f === f) { b.captives.splice(b.captives.indexOf(id), 1); o.st = 'active'; o.capF = -1; o.loc = b.id; } else o.capF = f; });
  }
  b.owner = f; if (b.corps) b.corps = 0; b.ai = {}; b.morale = Math.max(b.morale, 60); reindex();
  return true;
}
function hN(f) { return facName(f) + '군'; }
function hBs(L) { return L.map(function (b) { return b.n; }).join(' · '); }

var HIST = [
  /* 184 — 누런 하늘 */
  { id: 'yellow', n: '누런 하늘', h: '黃天', pic: 'huangjin', y: [184, 186],
    who: function () { var j = hLord('장각'); return j >= 0 && G.turn >= 6 && off(G.factions[j].lord).unit === null && (hIn('장보', j) || hIn('장량', j)) ? { f: j } : null; },
    text: function () { return '큰 스승 장각이 피를 토하고 쓰러졌다. 부적 태운 물로 수만 명을 살렸다는 이가 제 병은 고치지 못한다. 누런 두건을 쓴 이들은 오직 그의 이름을 부르며 싸운다.'; },
    say: function (x) { return [hIn('장보', x.f) ? '장보' : '장량', '형님이 쓰러진 것을 알면 하룻밤에 흩어질 것이오.']; },
    opts: function (x) { return [
      { k: 'hide', t: '병을 숨기고 누런 깃발을 높인다', s: '모든 부대 · 거점의 기력 +20 · 장각의 남은 날이 줄어든다', ai: 45, go: function () { var L = off(G.factions[x.f].lord); hMorF(x.f, 20); L.dy = Math.min(L.dy || 999, G.year + 1); return { t: '병풍 뒤에서 아우가 대신 주문을 외웠다. 들판의 함성이 하늘에 닿았다. “푸른 하늘은 이미 죽었다. 누런 하늘이 서리라!”', e: ['모든 부대 · 거점의 기력 +20'] }; } },
      { k: 'pass', t: '아우에게 뜻을 넘긴다', s: '장각이 물러나 눈을 감는다 · 무장들의 충성 +8 · 기력 −10', ai: 55, go: function () { var L = off(G.factions[x.f].lord), e; succeed(x.f, L, ageOf(L), '병사'); e = ['장각이 세상을 떠났다', josa(off(G.factions[x.f].lord).n, '이가') + ' 뒤를 이었다']; hLoyF(x.f, 8); hMorF(x.f, -10); return { t: '장각은 아홉 마디 지팡이를 아우의 손에 쥐여 주었다. 그날 밤 들판의 불빛이 하나씩 꺼졌다가, 새벽에 다시 켜졌다.', e: e.concat(['무장들의 충성 +8 · 기력 −10']) }; } }]; } },
  /* 188 ~ 191 — 십상시의 난 */
  { id: 'shichang', n: '십상시의 난', h: '十常侍', pic: 'palace', y: [187, 191],
    who: function () { var j = hLord('하진'); return j >= 0 && hOwn('낙양', j) && off(G.factions[j].lord).unit === null && facBases(j).length >= 2 ? { f: j, d: hLord('동탁') } : null; },
    text: function () { return '환관들이 태후의 이름으로 대장군 하진을 궁으로 부른다. 문밖에 군사를 세우라는 이도 있고, 변방의 군사를 불러 겁을 주자는 이도 있다. 궁문은 반쯤 열려 있다.'; },
    say: function (x) { return [hIn('원소', x.f) ? '원소' : (facAdv(x.f) ? facAdv(x.f).n : '하진'), '이 조서는 함정입니다. 들어가시면 나오지 못합니다!']; },
    opts: function (x) { var L = [
      { k: 'enter', t: '홀로 궁에 든다', s: '태후의 부름을 거스를 수 없다 — 무슨 일이 벌어질지 모른다', ai: 50, go: function () { var b = hBase('낙양'); hSlay(x.f); b.order = Math.max(15, b.order - 35); var e = ['하진이 궁 안에서 칼에 쓰러졌다']; if (G.factions[x.f].alive) e.push(josa(off(G.factions[x.f].lord).n, '이가') + ' 뒤를 이었다'); return { t: '문이 닫혔다. 담장 너머로 머리 하나가 던져졌다. 그날 밤 궁궐이 불탔고, 수염 없는 이는 모두 베였다.', e: e.concat(['낙양의 치안 −35']) }; } },
      { k: 'guard', t: '군사를 앞세워 궁을 친다', s: '무장들의 충성 +8 · 낙양의 치안 −20 · 다른 세력의 우호 −6', ai: 22, go: function () { var b = hBase('낙양'); b.order = Math.max(20, b.order - 20); b.gold += 4000; hLoyF(x.f, 8); G.factions.forEach(function (F) { if (F.alive && F.id !== x.f) relAdd(F.id, x.f, -6); }); return { t: '횃불이 궁의 긴 복도를 메웠다. 열 명의 환관이 물에 몸을 던졌다. 황제는 반딧불을 따라 걷다가 새벽에야 돌아왔다.', e: ['무장들의 충성 +8', '낙양의 금 +4,000 · 치안 −20', '다른 세력의 우호 −6'] }; } }];
      if (x.d >= 0 && x.d !== x.f && dipFac(x.d)) L.push({ k: 'call', t: '동탁을 불러들인다', s: '서량의 군사가 낙양으로 온다 — 부르기는 쉬우나 보내기는 어렵다', ai: 28, go: function () { var b = hBase('낙양'), ok1 = hGive(b, x.d), D = off(G.factions[x.d].lord); if (ok1) { b.troops += 5000; if (D.unit === null) { D.loc = b.id; D.acted = true; } hRel(x.f, x.d, 15); } return { t: '동탁의 군사는 밤이면 나갔다가 낮이면 깃발을 바꾸어 들고 다시 들어왔다. 낙양 사람들은 서량의 군사가 끝이 없는 줄 알았다.', e: ok1 ? ['낙양이 동탁의 것이 되었다', '동탁과의 우호가 식었다'] : [] }; } });
      else L.push({ k: 'no', t: '부름을 물리친다', s: '아무 일도 일어나지 않는다', ai: 20, go: function () { return { t: '조서는 세 번 더 왔다. 하진은 병이라 하고 문을 나서지 않았다.', e: [] }; } });
      return L; } },

  /* 190 — 반동탁 연합 */
  { id: 'coal190', n: '반동탁 연합', h: '討董', pic: 'coal', y: [190, 190],
    who: function () { var d = hLord('동탁'), c = hLord('조조', '원소'); if (d < 0 || c < 0 || coalNow() || G.turn < 2) return null; if (d !== G.player || G.aiOnly) { if (!G.aiOnly && G.player !== d && coalWho(d, dipNbrs()).length >= 2 && hLord('조조') !== G.player && hLord('원소') === G.player) c = G.player; } return coalWho(d, dipNbrs()).filter(function (m) { return m !== c; }).length >= 2 ? { f: c, vs: d } : null; },
    text: function (x) { return '동탁이 황제를 갈아치우고 낙양을 짓밟았다. 이름 있는 제후들이 저마다 군사를 일으켰으나, 누구도 먼저 나서려 하지 않는다. 격문 한 장이면 흩어진 깃발이 한곳에 모일 것이다.'; },
    say: function (x) { return [off(G.factions[x.f].lord).n, '역적을 두고 볼 셈인가. 격문을 띄우라!']; },
    opts: function (x) { return [
      { k: 'go', t: '격문을 띄운다', s: '제후들과 240일 동안 서로 치지 않고 동탁을 먼저 노린다', ai: 92, go: function () {
        var N = dipNbrs(), W = coalWho(x.vs, N).filter(function (m) { return m !== x.f; }).slice(0, COAL_K.max - 1), C = coalMake(x.vs, [x.f].concat(W));
        return { t: '격문이 닿자 제후들이 산조에 모여 피를 나누어 마셨다. 술잔은 하나이되 마음은 저마다였다.', e: ['반(反) 동탁 연합 — ' + C.mem.map(facName).join(' · ')] }; } },
      { k: 'no', t: '때를 기다린다', s: '아무 일도 일어나지 않는다', ai: 8, go: function () { return { t: '격문은 쓰이지 않았다. 낙양의 밤은 여전히 길다.', e: [] }; } }]; } },

  /* 190 ~ 191 — 장안 천도 */
  { id: 'luoyang', n: '불타는 낙양', h: '遷都', pic: 'luoyang', y: [190, 191],
    who: function () { var d = hLord('동탁'), C = coalNow(); return d >= 0 && C && C.vs === d && G.turn - C.from >= 3 && hOwn('낙양', d) && hOwn('장안', d) ? { f: d } : null; },
    text: function () { return '제후들의 깃발이 동쪽 하늘을 덮었다. 이유가 말한다. “낙양은 사방이 트여 지키기 어렵습니다. 부자들의 재물을 거두고 궁궐을 불사른 뒤, 관중의 험한 땅으로 들어가십시오.”'; },
    say: function () { return ['동탁', '가져갈 것은 가져가고, 나머지는 태워 버려라!']; },
    opts: function (x) { return [
      { k: 'burn', t: '낙양을 불사르고 장안으로 간다', s: '낙양의 병력 · 물자를 장안으로 · 연합의 기세가 꺾인다 · 낙양은 폐허가 된다', ai: 85, go: function () {
        var a = hBase('낙양'), b = hBase('장안'), t = Math.round(a.troops * 0.7), g = Math.round(a.gold * 0.8), fd = Math.round(a.food * 0.8), n = 0;
        a.troops -= t; b.troops += t; a.gold -= g; b.gold += g; a.food -= fd; b.food += fd; a.order = Math.max(10, a.order - 45);
        a.plots.forEach(function (p) { if (p.fac && p.fac.done && hP(55)) { p.fac = null; n++; } });
        baseOfficers(a).forEach(function (o, i) { if (isLord(o) || i % 2 === 0) { o.loc = b.id; o.acted = true; } });
        if (G.coal) G.coal.until = Math.max(G.turn + 3, G.coal.until - 12);
        return { t: '이백 리 길에 울음소리가 이어졌다. 궁궐은 사흘을 탔고, 연합의 군사가 닿았을 때 남은 것은 재뿐이었다.', e: ['병력 ' + nf(t) + ' · 금 ' + nf(g) + ' · 병량 ' + nf(fd) + '이 장안으로', '낙양의 시설 ' + n + '채가 불탐 · 치안 −45', '연합의 기한이 줄었다'] }; } },
      { k: 'hold', t: '낙양을 지킨다', s: '낙양의 기력 100 · 병력 +4,000', ai: 15, go: function () { var a = hBase('낙양'); a.morale = 100; a.troops += 4000; return { t: '성문이 닫히고 서량의 기병이 성벽 아래 늘어섰다. 낙양은 아직 타지 않았다.', e: ['낙양의 기력 100 · 병력 +4,000'] }; } }]; } },

  /* 191 ~ 193 — 연환계 */
  { id: 'lianhuan', n: '연환계', h: '連環計', pic: 'lianhuan', y: [191, 193],
    who: function () { var d = hLord('동탁'); return d >= 0 && hIn('여포', d) && hIn('왕윤', d) && hO('여포').unit === null && off(G.factions[d].lord).unit === null ? { f: d } : null; },
    text: function () { return '사도 왕윤의 집 뜰에서 한 여인이 춤을 춘다. 초선이다. 왕윤은 그를 여포에게 보이고, 며칠 뒤 다시 동탁에게 보였다. 두 사람의 눈빛이 달라졌다.'; },
    say: function () { return ['왕윤', '이 아이를 태사께 바치고자 합니다.']; },
    opts: function (x) { return [
      { k: 'take', t: '초선을 내가 거둔다', s: '여포가 앙심을 품는다 — 무슨 일이 벌어질지 모른다', ai: 88, go: function () {
        var lb = hO('여포'), old = off(G.factions[x.f].lord), h = hSlay(x.f), e = ['동탁이 죽었다'];
        if (G.factions[x.f].alive) e.push(josa(off(G.factions[x.f].lord).n, '이가') + ' 뒤를 이었다');
        if (lb && lb.st === 'active' && lb.f === x.f && !isLord(lb)) { lb.f = -1; lb.st = 'free'; lb.loc = cityOf(lb.loc); lb.job = null; if (lb.rk) rankSet(lb, 0); e.push('여포가 진영을 떠나 재야가 되었다'); }
        var c = hO('초선'); if (c && c.st === 'hidden') { c.st = 'free'; c.loc = lb ? lb.loc : c.loc; }
        return { t: '미오에서 돌아오는 길, 북쪽 궁문 앞에서 방천화극이 수레를 꿰뚫었다. “조서를 받들어 역적을 친다!” 저잣거리에는 노래와 술이 넘쳤다.', e: e }; } },
      { k: 'give', t: '초선을 여포에게 준다', s: '여포의 충성 100 · 왕윤의 꾀가 헛되이 끝난다', ai: 6, go: function () { hO('여포').loy = 100; return { t: '여포가 엎드려 절했다. 왕윤은 웃으며 잔을 들었으나 손이 떨렸다.', e: ['여포의 충성 100'] }; } },
      { k: 'kill', t: '왕윤의 속셈을 묻고 벤다', s: '왕윤을 잃는다 · 무장들의 충성 −5', ai: 6, go: function () { hDie('왕윤'); hLoyF(x.f, -5); return { t: '사도의 머리가 성문에 걸렸다. 조정의 대신들은 그날부터 서로 눈을 마주치지 않았다.', e: ['왕윤이 죽었다', '무장들의 충성 −5'] }; } }]; } },

  /* 194 ~ 196 — 서주를 넘기다 */
  { id: 'xuzhou', n: '서주를 넘기다', h: '三讓徐州', pic: 'xuzhou', y: [194, 196],
    who: function () { var t = hLord('도겸'), u = hLord('유비'); return t >= 0 && u >= 0 && t !== u && !hMe(t) && facCities(t).length <= 3 && off(G.factions[t].lord).unit === null ? { f: u, t: t } : null; },
    text: function (x) { return '병든 도겸이 유비의 손을 잡았다. “두 아들은 큰일을 맡을 그릇이 못 되오. 서주의 백성을 부디 거두어 주시오.” 머리맡에 서주의 인수가 놓여 있다.'; },
    say: function () { return ['도겸', '공이 받지 않으면 이 몸은 눈을 감지 못하오.']; },
    opts: function (x) { return [
      { k: 'take', t: '인수를 받는다', s: '도겸의 거점 · 군사 · 무장을 모두 얻는다 · 이웃 세력의 우호 −8', ai: 82, go: function () {
        var r = facSurrender(x.t, x.f), o = hO('도겸'); if (o && !isLord(o)) hDie('도겸'); G.factions.forEach(function (F) { if (F.alive && F.id !== x.f) relAdd(F.id, x.f, -8); });
        return { t: '세 번을 사양한 끝이었다. 도겸은 그제야 눈을 감았고, 서주의 백성이 길에 나와 절했다.', e: ['거점 ' + r.bases + '곳 · 무장 ' + r.offs + '명을 얻었다', '도겸이 세상을 떠났다'] }; } },
      { k: 'help', t: '사양하고 곁에서 돕는다', s: '도겸과 동맹 360일 · 단양병 3,000 · 미축이 따라온다', ai: 18, go: function () {
        hPact(x.f, x.t, 'ally', DIP_K.allyTurns); hRel(x.f, x.t, 95); var b = hHome(x.f), m; b.troops += 3000; m = hJoin('미축', x.f, 100);
        return { t: '유비는 끝내 인수를 받지 않았다. 도겸은 단양의 군사를 나누어 주고 소패를 울타리로 삼았다.', e: ['도겸과 동맹 — ' + dipDays(DIP_K.allyTurns), b.n + '의 병력 +3,000'].concat(m ? ['미축이 따라왔다'] : []) }; } }]; } },

  /* 195 ~ 198 — 천자를 맞이하다 */
  { id: 'xiandi', n: '천자를 맞이하다', h: '奉天子', pic: 'xiandi', y: [195, 198],
    who: function () {
      if (!courtOn()) return null; var L = hBase('낙양'), best = -1;
      function near(f) { return f >= 0 && facCities(f).some(function (b) { return hdist(b.c, b.r, L.c, L.r) <= 26; }); }
      var c = hLord('조조'); if (near(c)) best = c; else if (!G.aiOnly && dipFac(G.player) && near(G.player)) best = G.player; else { var y = hLord('원소'); if (near(y)) best = y; }
      return best >= 0 ? { f: best } : null; },
    text: function () { return '장안을 빠져나온 천자의 수레가 폐허가 된 낙양에 닿았다. 백관은 쑥을 캐어 먹고, 울타리에 기대어 잔다. 누군가 맞이한다면, 그는 천하에 명할 이름을 얻는다.'; },
    say: function (x) { var a = facAdv(x.f); return [a ? a.n : off(G.factions[x.f].lord).n, '천자를 받들어 불충한 자에게 명하십시오. 늦으면 남이 먼저 합니다.']; },
    opts: function (x) { return [
      { k: 'host', t: '천자를 맞아들인다', s: '작위가 한 단계 오른다 · 무장들의 충성 +5 · 다른 세력의 우호 −8 · 금 3,000', ai: 90, go: function () {
        var F = G.factions[x.f], i = titleIdx(titleOf(x.f)), j = Math.max(2, i - 1), b = hHome(x.f), g = Math.min(b.gold, 3000); b.gold -= g; if (j < i) F.tt = TITLES[j][1]; F.han = 1; hLoyF(x.f, 5);
        G.factions.forEach(function (o) { if (o.alive && o.id !== x.f) relAdd(o.id, x.f, -8); });
        return { t: '새 도읍에 궁이 서고 종묘에 연기가 올랐다. 이제 명은 천자의 이름으로 나간다. 멀리서 이를 가는 소리가 들렸다.', e: [(j < i ? '작위가 ' + TITLES[j][1] + '에 이르렀다' : '작위는 그대로다'), '무장들의 충성 +5', '다른 세력의 우호 −8'] }; } },
      { k: 'no', t: '번거로운 짐이다 — 사양한다', s: '다른 세력의 우호 +5', ai: 10, go: function () { G.factions.forEach(function (o) { if (o.alive && o.id !== x.f) relAdd(o.id, x.f, 5); }); return { t: '수레는 다시 먼 길을 떠났다. 천자의 이름은 누구의 것도 되지 못했다.', e: ['다른 세력의 우호 +5'] }; } }]; } },

  /* 관우의 세 약조 → 천리를 홀로 */
  { id: 'guanyu', n: '관우의 세 약조', h: '屯土山', pic: 'qianli', y: [195, 212],
    who: function () { var o = hO('관우'), u = hLord('유비'); return o && o.st === 'captive' && o.capF >= 0 && u >= 0 && o.f === u && o.capF !== u && dipFac(o.capF) && !hMe(u) ? { f: o.capF, u: u } : (o && o.st === 'captive' && o.capF >= 0 && u >= 0 && o.f === u && dipFac(o.capF) && hLord('조조') === o.capF ? { f: o.capF, u: u } : null); },
    text: function (x) { return '사로잡힌 관우가 세 가지를 말했다. 한나라에 항복할 뿐 ' + facName(x.f) + '에게 항복하는 것이 아니고, 형수들을 예로 대할 것이며, 유비가 있는 곳을 알면 천 리라도 떠나겠다는 것이다.'; },
    say: function () { return ['관우', '셋 가운데 하나라도 어긋나면 이 칼을 놓지 않겠소.']; },
    opts: function (x) { return [
      { k: 'oath', t: '세 약조를 받아들인다', s: '관우가 우리 진영에 온다 · 언젠가 떠날 것이다', ai: 85, go: function () { var o = hJoin('관우', x.f, 78); if (o) o.oath = { u: x.u, t: G.turn + 9 }; return { t: '관우는 비단 옷 위에 낡은 옷을 덧입었다. 형이 준 옷이라 했다.', e: ['관우가 들어왔다'] }; } },
      { k: 'free', t: '그 의기를 보아 놓아준다', s: '유비와의 우호 +30', ai: 5, go: function () { releaseCaptive(hO('관우')); relAdd(x.f, x.u, 30); return { t: '문이 열렸다. 관우는 말에 올라 한 번 돌아보고는 긴 수염을 쓸었다.', e: ['관우가 유비에게 돌아갔다', '유비와의 우호 +30'] }; } },
      { k: 'keep', t: '그대로 가두어 둔다', s: '달라지는 것이 없다', ai: 10, go: function () { return { t: '옥문이 다시 닫혔다. 안에서는 책장을 넘기는 소리만 들렸다.', e: [] }; } }]; } },
  { id: 'qianli', n: '천리를 홀로', h: '千里獨行', pic: 'qianli', y: [195, 214], chain: 1,
    who: function () { var o = hO('관우'); if (!o || !o.oath || o.st !== 'active' || o.unit !== null || isLord(o) || G.turn < o.oath.t || jobOf(o)) return null; var u = hLord('유비'); return u >= 0 && u !== o.f && o.f >= 0 ? { f: o.f, u: u } : null; },
    text: function (x) { return '유비가 살아 있다는 소식이 닿았다. 관우는 받은 금을 봉하여 창고에 두고, 관인을 들보에 걸고, 형수의 수레를 앞세워 북문을 나섰다.'; },
    say: function () { return ['관우', '새 은혜가 두터우나 옛 의를 잊을 수 없소.']; },
    opts: function (x) { return [
      { k: 'let', t: '옷 한 벌을 주어 보낸다', s: '관우가 유비에게 돌아간다 · 유비와의 우호 +20 · 무장들의 충성 +3', ai: 80, go: function () { var o = hO('관우'); delete o.oath; hJoin(o, x.u, 100); relAdd(x.f, x.u, 20); hLoyF(x.f, 3); return { t: '관우는 말 위에서 칼끝으로 옷을 받아 걸쳤다. 아무도 뒤쫓지 않았다.', e: ['관우가 유비에게 돌아갔다', '유비와의 우호 +20 · 무장들의 충성 +3'] }; } },
      { k: 'stop', t: '관문을 닫고 막는다', s: '막아 낼 수도, 장수를 잃을 수도 있다', ai: 20, go: function () {
        var o = hO('관우'); delete o.oath; if (hP(40)) { var b = hHome(x.f); o.st = 'captive'; o.capF = x.f; o.f = x.u; o.loc = b.id; o.capT = G.turn; b.captives.push(o.id); return { t: '다섯 관문이 모두 닫혔다. 관우는 칼을 땅에 꽂고 하늘을 보았다.', e: ['관우를 사로잡았다'] }; }
        var v = facOfficers(x.f).filter(function (q) { return !isLord(q) && !bondOf(q) && q.unit === null && q.st === 'active' && q.war < 80 && q.war >= 50; }).sort(function (a, c) { return a.merit - c.merit || a.id - c.id; }).slice(0, 2); v.forEach(function (q) { hDie(q.n); });
        hJoin(o, x.u, 100); relAdd(x.f, x.u, -20); return { t: '다섯 관문에 여섯 장수의 피가 뿌려졌다. 수레는 끝내 멈추지 않았다.', e: ['관우가 유비에게 돌아갔다'].concat(v.length ? [v.map(function (q) { return q.n; }).join(' · ') + '이 목숨을 잃었다'] : []) }; } }]; } },

  /* 관도 — 오소의 불 */
  { id: 'wuchao', n: '오소의 불', h: '烏巢', pic: 'wuchao', y: [199, 203],
    who: function () { var y = hLord('원소'), c = hLord('조조'); return y >= 0 && c >= 0 && hNear(y, c) && !pactOn(y, c) && hIn('허유', y) && hO('허유').unit === null ? { f: hMe(y) ? y : c, y: y, c: c } : null; },
    text: function (x) { return x.f === x.y ? '허유가 밤중에 들어왔다. “조조는 군사를 모두 앞으로 내었습니다. 날랜 기병으로 허창을 치면 하룻밤에 끝납니다.” 심배는 허유의 집안이 뇌물을 받았다고 편지를 보내 왔다.' : '맨발로 달려 나가 맞은 사람은 원소의 모사 허유다. 그가 물었다. “군량이 얼마나 남았소?” 세 번을 거짓으로 답한 끝에, 허유가 웃으며 한 곳을 짚었다. 오소(烏巢). 원소의 곡식이 모두 거기 있다.'; },
    say: function (x) { return ['허유', x.f === x.y ? '때를 놓치면 다시 오지 않습니다!' : '오늘 밤 오소를 태우면 사흘 안에 저들은 스스로 무너지오.']; },
    opts: function (x) {
      function raid() {                                                        // 오소를 친다: 조조와 맞닿은 원소의 도시들의 병량 · 기력
        var L = hFront(x.y, x.c).concat(facCities(x.y)).filter(function (b, i, A) { return A.indexOf(b) === i; }).slice(0, 3), e = [], q = 0; L.forEach(function (b) { q += b.food - Math.round(b.food * 0.25); b.food = Math.round(b.food * 0.25); b.morale = Math.max(20, b.morale - 30); }); facUnits(x.y).forEach(function (u) { u.morale = Math.max(10, u.morale - 20); u.food = Math.round(u.food * 0.5); });
        e.push(hBs(L) + '의 병량 ' + nf(q) + '이 불탐 · 기력 −30'); ['장합', '고람'].forEach(function (n) { if (hIn(n, x.y) && hP(65)) { if (hJoin(n, x.c, 85)) e.push(josa(n, '이가') + ' 조조에게 항복했다'); } }); return e;
      }
      if (x.f === x.y) return [
        { k: 'hear', t: '허유의 말대로 허창을 친다', s: '조조가 있는 도시의 병력 −30% · 기력 −25 · 허유의 충성 100', ai: 30, go: function () { var b = hHome(x.c), d = hMul(b, 0.7); b.morale = Math.max(20, b.morale - 25); b.order = Math.max(20, b.order - 15); hO('허유').loy = 100; return { t: '기병이 밤길을 달렸다. ' + b.n + '의 북소리가 끊겼을 때, 관도의 조조군이 술렁이기 시작했다.', e: [b.n + '의 병력 −' + nf(d) + ' · 기력 −25'] }; } },
        { k: 'scold', t: '허유를 꾸짖어 물리친다', s: '허유가 떠난다 — 우리 사정을 다 아는 사람이다', ai: 70, go: function () { var e = []; if (hJoin('허유', x.c, 85)) e.push('허유가 조조에게 갔다'); if (hP(60)) return { t: '며칠 뒤 오소의 하늘이 붉게 물들었다. 순우경은 술에 취해 있었다.', e: e.concat(raid()) }; return { t: '허유는 하늘을 보며 탄식하고 진을 나갔다.', e: e }; } }];
      return [
        { k: 'raid', t: '오소를 불사른다', s: '되면 원소의 병량이 타고 장수들이 흔들린다 · 그르치면 군사를 잃는다', ai: 85, go: function () { var e = []; if (hJoin('허유', x.c, 80)) e.push('허유가 들어왔다'); if (hP(75)) return { t: '저들의 깃발을 들고 저들의 말씨로 길을 물었다. 새벽, 사십 리 밖에서도 불길이 보였다.', e: e.concat(raid()) }; var b = hFront(x.c, x.y)[0] || hHome(x.c), d = hMul(b, 0.75); return { t: '장합의 구원이 생각보다 빨랐다. 돌아온 기병은 떠날 때의 절반이었다.', e: e.concat([b.n + '의 병력 −' + nf(d)]) }; } },
        { k: 'doubt', t: '속임수일지 모른다 — 지킨다', s: '허유는 우리에게 남는다', ai: 15, go: function () { var j = hJoin('허유', x.c, 55); return { t: '허유는 쓴웃음을 지었다. 관도의 진은 그날도 아무 일이 없었다.', e: j ? ['허유가 들어왔다(충성 55)'] : [] }; } }]; } },

  /* 삼고초려 — 세 번 */
  { id: 'sangu', n: '삼고초려', h: '三顧草廬', pic: 'sangu', y: [206, 212], keep: 1,
    who: function () { var u = hLord('유비'); if (u < 0 || !hFree('제갈량') || off(G.factions[u].lord).unit !== null) return null; var s = histOf().st.sangu || { n: 0, t: -9 }; return G.turn - s.t >= 3 ? { f: u, n: s.n } : null; },
    text: function (x) { return ['양양 서쪽 융중에 와룡이라 불리는 이가 밭을 갈며 산다고 한다. 그를 아는 이마다 말한다. 와룡과 봉추 가운데 하나만 얻어도 천하를 편안히 한다고.', '다시 찾아간 날은 큰 눈이 내렸다. 초당에서 글을 읽던 이는 아우 제갈균이었다. 형님은 어제 벗과 나가 언제 돌아올지 모른다 한다. 장비가 씩씩거린다.', '세 번째. 공명은 안에 있다. 다만 낮잠을 자고 있다. 유비는 섬돌 아래 두 손을 모으고 섰다. 해가 기운다. 장비가 집 뒤에 불을 놓겠다고 나선다.'][x.n]; },
    say: function (x) { return [['유비', '몸소 가서 뵙는 것이 옳다.'], ['장비', '한낱 시골뜨기를 형님이 왜 또 찾아가오!'], ['장비', '내가 불을 질러 깨워 보겠소!']][x.n]; },
    opts: function (x) {
      function on(n) { histOf().st.sangu = { n: n, t: G.turn }; }
      function got(l) { var o = hJoin('제갈량', x.f, l), F = G.factions[x.f]; if (o && advOk(o, x.f)) setAdvisor(x.f, o.id); return o; }
      if (!hMe(x.f)) return [{ k: 'ai', t: '세 번 찾아간다', s: '', ai: 100, go: function () { got(100); histOf().done.sangu = { t: G.turn, k: 'ai' }; return { t: '유비가 눈 속에 세 번 초당을 찾았다. 마침내 문이 열리고, 두 사람은 지도 한 장을 사이에 두고 날이 새도록 이야기했다.', e: ['제갈량이 유비를 따라나섰다'] }; } }];
      if (x.n === 0) return [
        { k: 'go', t: '몸소 찾아간다', s: '한 달 뒤에 다시 이어진다', ai: 100, go: function () { on(1); return { t: '사립문을 두드리니 아이가 나왔다. “선생님은 아침에 나가셨습니다.” 어디로 갔는지, 언제 돌아오는지 모른다 했다.', e: ['다음 달에 다시 찾아갈 수 있다'], more: 1 }; } },
        { k: 'send', t: '사람을 보내 부른다', s: '석 달을 헛되이 보낼 수 있다', ai: 0, go: function () { histOf().st.sangu = { n: 0, t: G.turn + 6 }; return { t: '보낸 사람은 빈손으로 돌아왔다. 선비는 부른다고 오는 물건이 아니었다.', e: ['석 달 뒤에 다시 찾아갈 수 있다'], more: 1 }; } },
        { k: 'no', t: '그만둔다', s: '공명은 융중에 남는다(탐색으로는 찾을 수 있다)', ai: 0, go: function () { return { t: '융중의 구름은 걷히지 않았다.', e: [] }; } }];
      if (x.n === 1) return [
        { k: 'again', t: '편지를 남기고 또 오겠다 한다', s: '한 달 뒤에 다시 이어진다', ai: 100, go: function () { on(2); return { t: '언 붓을 입김으로 녹여 몇 줄을 적었다. 다리목에서 나귀를 탄 노인을 만났으나, 그 역시 공명이 아니었다.', e: ['다음 달에 다시 찾아갈 수 있다'], more: 1 }; } },
        { k: 'no', t: '두 번이면 족하다 — 그만둔다', s: '공명은 융중에 남는다', ai: 0, go: function () { return { t: '눈길에 난 발자국은 금세 덮였다.', e: [] }; } }];
      return [
        { k: 'wait', t: '깰 때까지 섬돌 아래에서 기다린다', s: '공명의 마음이 움직인다', ai: 100, go: function () { got(100); return { t: '공명이 눈을 떴다. 그는 지도를 펴고 천하를 셋으로 나누어 짚었다. “북은 조조에게 천시를, 남은 손권에게 지리를 양보하고, 장군은 인화를 얻으십시오.”', e: ['제갈량이 따라나섰다 — 충성 100', '군사로 삼았다'] }; } },
        { k: 'wake', t: '장비를 시켜 깨운다', s: '반은 되고 반은 그르친다', ai: 0, go: function () { if (hP(50)) { got(72); return { t: '공명이 옷깃을 여미며 나왔다. 얼굴에는 웃음이 없었다. 그래도 그는 따라나섰다.', e: ['제갈량이 따라나섰다 — 충성 72'] }; } var o = hO('제갈량'); o.y = G.year + 1; o.st = 'hidden'; return { t: '집은 비어 있었다. 뒷문이 열려 있고 거문고 줄이 아직 떨고 있었다.', e: ['공명이 종적을 감추었다'] }; } }]; } },

  /* 장판파 */
  { id: 'changban', n: '장판파', h: '長坂坡', pic: 'changban', y: [207, 210],
    who: function () { var u = hLord('유비'), c = hLord('조조'); return u >= 0 && c >= 0 && facCities(u).length <= 2 && hNear(u, c) && !pactOn(u, c) && dipPower(c) >= dipPower(u) * 2.5 && hIn('장비', u) && hO('장비').unit === null ? { f: u, c: c } : null; },
    text: function () { return '조조의 기병이 하루 밤낮에 삼백 리를 달려온다. 유비를 따르는 백성이 십만, 수레가 수천이다. 하루에 십 리를 가지 못한다. 버리고 가야 한다고 모두가 말한다.'; },
    say: function () { return ['장비', '나는 연인 장익덕이다! 누가 나와 겨루겠느냐!']; },
    opts: function (x) { return [
      { k: 'people', t: '백성과 함께 간다', s: '병력 −25% · 치안 100 · 무장들의 충성 +8 · 조조 말고 모든 세력의 우호 +12', ai: 60, go: function () { var L = facCities(x.f), d = 0; L.forEach(function (b) { d += hMul(b, 0.75); b.order = 100; }); hLoyF(x.f, 8); G.factions.forEach(function (F) { if (F.alive && F.id !== x.f && F.id !== x.c) relAdd(F.id, x.f, 12); }); return { t: '“큰일은 사람을 근본으로 삼는다. 나를 따르는 이를 어찌 버리랴.” 조운은 갑옷 속에 아이를 품고 홀로 적진을 뚫었다.', e: ['병력 −' + nf(d) + ' · 치안 100', '무장들의 충성 +8 · 다른 세력의 우호 +12'] }; } },
      { k: 'bridge', t: '장비를 다리에 세워 시간을 번다', s: '조조가 180일 동안 쳐들어오지 못한다', ai: 40, go: function () { hPact(x.f, x.c, 'truce', 18); hFront(x.c, x.f).forEach(function (b) { b.morale = Math.max(20, b.morale - 15); }); return { t: '장비가 홀로 다리에 서서 눈을 부릅떴다. 버드나무 뒤로 먼지가 자욱했다. 고함 한 번에 조조의 말이 뒷걸음쳤다.', e: ['조조와 180일 동안 싸움이 없다', '조조의 전선 기력 −15'] }; } }]; } },

  /* 적벽 */
  { id: 'chibi', n: '적벽의 두 갈래', h: '赤壁', pic: 'jingzhou', y: [207, 212],
    who: function () {
      var c = hLord('조조', '조비'), s = hLord('손권', '손책'); if (c < 0 || s < 0 || pactOn(c, s) || !hNear(c, s) || dipPower(c) < dipPower(s) * 1.4) return null;
      var J = ['양양', '강릉', '강하', '장사'].filter(function (n) { return hOwn(n, c); }); return J.length ? { f: s, c: c, s: s } : null; },
    text: function (x) { return facName(x.c) + '의 편지가 왔다. “이제 수군 팔십만을 거느리고 장군과 더불어 오에서 사냥하고자 하오.” 장소를 비롯한 문관들은 항복을 권하고, 주유와 노숙은 싸우자 한다.'; },
    say: function (x) { return [hIn('주유', x.s) ? '주유' : (hIn('노숙', x.s) ? '노숙' : off(G.factions[x.s].lord).n), '저들은 북쪽 사람이라 물을 모르고, 겨울이라 말먹이도 없습니다. 지금이 사로잡을 때입니다.']; },
    opts: function (x) { return [
      { k: 'fight', t: '책상을 베어 뜻을 보인다 — 싸운다', s: '유비와 동맹 360일 · 이어서 불의 계책을 정한다', ai: 92, go: function () { var u = hLord('유비'), e = []; if (u >= 0 && u !== x.s && hPact(x.s, u, 'ally', DIP_K.allyTurns)) { hRel(x.s, u, 75); e.push('유비와 동맹 — ' + dipDays(DIP_K.allyTurns)); } histOf().st.chibi = { t: G.turn, c: x.c, s: x.s }; hMorF(x.s, 10); e.push('모든 부대 · 거점의 기력 +10'); return { t: '칼이 책상 모서리를 잘랐다. “다시 항복을 말하는 자는 이 책상과 같을 것이다.”', e: e }; } },
      { k: 'wait', t: '장강에 기대어 지킨다', s: '맞닿은 도시들의 기력 100 · 내구 가득', ai: 8, go: function () { var L = hFront(x.s, x.c); L.forEach(function (b) { b.morale = 100; b.dur = b.maxDur; }); return { t: '봉화대마다 불씨를 살리고 물길마다 쇠사슬을 걸었다. 강 건너의 북소리는 밤마다 이어졌다.', e: [hBs(L) + '의 기력 100 · 내구 가득'] }; } }]; } },
  { id: 'huogong', n: '적벽의 불', h: '火攻', pic: 'chibi', y: [207, 213], chain: 1,
    who: function () { var q = histOf().st.chibi; if (!q || G.turn - q.t < 3 || !dipFac(q.c) || !dipFac(q.s) || pactOn(q.c, q.s) || !hFront(q.c, q.s).length) return null; return { f: hMe(q.c) ? q.c : q.s, c: q.c, s: q.s }; },
    text: function (x) { return x.f === x.c ? '물에 익숙지 않은 군사들이 배 위에서 토한다. 방통이라는 선비가 말한다. “큰 배와 작은 배를 쇠고리로 묶고 널판을 깔면 평지와 같습니다.” 정욱은 불을 걱정한다. 겨울이라 동남풍은 불지 않는다.' : '조조의 배가 쇠사슬로 묶여 있다. 늙은 황개가 스스로 매를 맞겠다고 나섰다. 거짓 항복하는 배에 마른 갈대와 기름을 싣고, 동남풍을 기다린다.'; },
    say: function (x) { return x.f === x.c ? [hIn('정욱', x.c) ? '정욱' : off(G.factions[x.c].lord).n, '저들이 불로 치면 피할 길이 없습니다.'] : [hIn('황개', x.s) ? '황개' : off(G.factions[x.s].lord).n, '이 한 몸 부서져 강동이 산다면 무엇을 아끼겠습니까.']; },
    opts: function (x) {
      var u = hLord('유비'), p = clamp(50 + (hIn('주유', x.s) ? 15 : 0) + (hIn('황개', x.s) ? 10 : 0) + (u >= 0 && hIn('제갈량', u) && pactOn(u, x.s) ? 12 : 0), 0, 90);
      function burn(k) { var L = hFront(x.c, x.s).concat(['양양', '강릉', '강하', '장사'].map(hBase).filter(function (b) { return b && b.owner === x.c; })).filter(function (b, i, A) { return A.indexOf(b) === i; }).slice(0, 4), d = 0; L.forEach(function (b) { d += hMul(b, k); b.morale = Math.max(15, b.morale - 30); }); facUnits(x.c).forEach(function (q) { if (hFront(x.c, x.s).some(function (b) { return hdist(b.c, b.r, q.c, q.r) <= 12; })) { q.troops = Math.max(300, Math.round(q.troops * k)); q.morale = Math.max(10, q.morale - 25); } }); return [hBs(L) + '의 병력 −' + nf(d) + ' · 기력 −30']; }
      if (x.f === x.c) return [
        { k: 'chain', t: '배를 묶는다', s: '바람이 바뀌지 않으면 강동의 강가가 무너진다 · 불이 붙으면 끝이다', ai: 70, go: function () { if (hP(p)) return { t: '동짓달에 동남풍이 불었다. 항복한다던 배들이 불덩이가 되어 들이쳤다. 강과 하늘이 함께 붉었다.', e: burn(0.5) }; var L = hFront(x.s, x.c), d = 0; L.forEach(function (b) { d += hMul(b, 0.6); b.morale = Math.max(20, b.morale - 20); }); return { t: '바람은 끝내 북에서 불었다. 땅처럼 단단한 배들이 강을 건넜다.', e: [hBs(L) + '의 병력 −' + nf(d) + ' · 기력 −20'] }; } },
        { k: 'loose', t: '배를 묶지 않고 버틴다', s: '돌림병으로 맞닿은 도시들의 병력 −15%', ai: 15, go: function () { return { t: '배는 흔들렸고 군사는 앓았다. 그래도 불길은 오르지 않았다.', e: burn(0.85) }; } },
        { k: 'back', t: '물러나 병을 돌본다', s: '손권과 정전 180일', ai: 15, go: function () { hPact(x.c, x.s, 'truce', DIP_K.truceTurns); return { t: '깃발이 북쪽으로 돌아섰다. 강은 다시 조용해졌다.', e: ['손권과 정전 — ' + dipDays(DIP_K.truceTurns)] }; } }];
      return [
        { k: 'fire', t: '황개의 고육계로 불을 놓는다', s: '되면 조조의 강가 병력이 절반으로 · 그르치면 우리가 잃는다', ai: 85, go: function () { if (hP(p)) return { t: '동남풍이 불었다. 거짓 항복한 배 열 척이 불덩이가 되어 조조의 수채로 들이쳤다. 절벽이 붉게 물들었다.', e: burn(0.5) }; var b = hFront(x.s, x.c)[0] || hHome(x.s), d = hMul(b, 0.8); return { t: '바람이 돌지 않았다. 불붙은 배는 강 가운데에서 제 몸만 태우고 가라앉았다.', e: [b.n + '의 병력 −' + nf(d)] }; } },
        { k: 'wear', t: '강을 사이에 두고 지치게 한다', s: '조조의 강가 병력 −15% · 기력 −30(틀림없다)', ai: 15, go: function () { return { t: '북쪽 군사들은 물갈이로 앓았다. 겨울이 깊어지자 강 건너의 횃불이 하나둘 꺼져 갔다.', e: burn(0.85) }; } }]; } },

  /* 형주를 빌리다 */
  { id: 'jingzhou', n: '형주를 빌리다', h: '借荊州', pic: 'jingzhou', y: [208, 216],
    who: function () {
      var u = hLord('유비'), s = hLord('손권'); if (u < 0 || s < 0 || !pactOn(u, s) || facCities(u).length > 3) return null;
      var B = ['강릉', '강하', '장사', '영릉', '무릉', '계양'].map(hBase).filter(function (b) { return b && b.owner === s && !baseOfficers(b).some(isLord); })[0]; return B && facCities(s).length >= 4 ? { f: hMe(u) ? u : s, u: u, s: s, b: B.id } : null; },
    text: function (x) { var b = G.bases[x.b]; return x.f === x.u ? '발붙일 땅이 좁다. 노숙은 손권에게 유비를 키워 조조의 적을 하나 더 만들라 권했다고 한다. ' + josa(b.n, '을를') + ' 빌려 달라 청할 만하다.' : '유비가 ' + josa(b.n, '을를') + ' 빌려 달라 청해 왔다. 노숙은 빌려 주어 조조의 적을 키우라 하고, 여몽은 범에게 날개를 다는 일이라 한다.'; },
    say: function (x) { return x.f === x.u ? [hIn('제갈량', x.u) ? '제갈량' : '유비', '서천을 얻으면 곧 돌려드리겠다 하십시오.'] : [hIn('노숙', x.s) ? '노숙' : off(G.factions[x.s].lord).n, '빌려 주시지요. 조조가 듣고 붓을 떨어뜨릴 것입니다.']; },
    opts: function (x) {
      var b = G.bases[x.b]; function lend() { hGive(b, x.u); hPact(x.u, x.s, 'ally', DIP_K.allyTurns); G.dip.rel[dipKey(x.u, x.s)] = Math.max(70, relOf(x.u, x.s)); return [josa(b.n, '이가') + ' 유비의 것이 되었다', '동맹이 ' + dipDays(DIP_K.allyTurns) + '로 늘었다']; }
      if (x.f === x.u) return [
        { k: 'ask', t: '빌려 달라 청한다', s: '노숙이 있으면 잘 들어준다', ai: 100, go: function () { if (hP(hIn('노숙', x.s) ? 88 : 65)) return { t: '문서 한 장에 노숙이 보증을 섰다. 언제 돌려준다는 말은 어디에도 없었다.', e: lend() }; relAdd(x.u, x.s, -8); return { t: '손권은 대답하지 않았다. 술자리는 일찍 끝났다.', e: ['손권과의 우호 −8'] }; } },
        { k: 'no', t: '남의 땅은 빌리지 않는다', s: '손권과의 우호 +12', ai: 0, go: function () { relAdd(x.u, x.s, 12); return { t: '유비는 웃으며 잔을 비웠다. 손권이 다시 그의 잔을 채웠다.', e: ['손권과의 우호 +12'] }; } }];
      return [
        { k: 'lend', t: '빌려 준다', s: b.n + '을 유비에게 · 동맹 360일 · 우호가 깊어진다', ai: 70, go: function () { return { t: '노숙이 문서를 들고 강을 건넜다. 멀리 허창에서 붓 한 자루가 떨어졌다.', e: lend() }; } },
        { k: 'no', t: '거절한다', s: '유비와의 우호 −15', ai: 30, go: function () { relAdd(x.u, x.s, -15); return { t: '유비는 아무 말 없이 배에 올랐다.', e: ['유비와의 우호 −15'] }; } }]; } },

  /* 서촉으로 가는 길 */
  { id: 'xishu', n: '서촉으로 가는 길', h: '入蜀', pic: 'xishu', y: [210, 216],
    who: function () { var z = hLord('유장'), u = hLord('유비'); return z >= 0 && u >= 0 && z !== u && !hMe(z) && facCities(z).length >= 2 && facCities(u).length >= 2 && (hIn('법정', z) || hIn('장송', z)) ? { f: u, z: z } : null; },
    text: function () { return '장송이 소매에서 서천의 지도를 꺼내 놓았다. 산과 물, 창고와 군사의 수가 빠짐없이 적혀 있다. 유장은 장로가 두려워 유비를 불러들이려 한다. 한집안의 땅이다.'; },
    say: function (x) { return [hIn('방통', x.f) ? '방통' : (hIn('법정', x.z) ? '법정' : '장송'), '하늘이 주는 것을 받지 않으면 도리어 남의 것이 됩니다.']; },
    opts: function (x) { return [
      { k: 'enter', t: '청을 받아들여 들어간다', s: '유장의 성 하나를 얻고 법정이 따른다 · 유장과 원수가 된다', ai: 60, go: function () {
        var H = hHome(x.f), b = facCities(x.z).filter(function (q) { return !baseOfficers(q).some(isLord); }).sort(function (a, c) { return hdist(H.c, H.r, a.c, a.r) - hdist(H.c, H.r, c.c, c.r); })[0], e = []; if (b && hGive(b, x.f)) e.push(josa(b.n, '을를') + ' 얻었다');
        ['법정', '장송'].forEach(function (n) { if (hIn(n, x.z) && hJoin(n, x.f, 95)) e.push(josa(n, '이가') + ' 따라왔다'); }); hNoPact(x.f, x.z); hRel(x.f, x.z, 5); G.factions[x.f].prey = { f: x.z, until: G.turn + 36 }; e.push('유장과의 우호가 끊어졌다'); return { t: '부성에서 만난 두 유씨는 백 일을 마셨다. 그리고 봄이 오자 군사는 돌아가지 않았다.', e: e }; } },
      { k: 'seize', t: '잔치 자리에서 유장을 잡는다', s: '되면 서천을 한 번에 얻는다 · 그르치면 의를 잃고 사람을 잃는다', ai: 22, go: function () {
        if (hP(hIn('방통', x.f) ? 60 : 42)) { var r = facSurrender(x.z, x.f); G.factions.forEach(function (F) { if (F.alive && F.id !== x.f) relAdd(F.id, x.f, -10); }); return { t: '칼춤이 끝나기 전에 문이 닫혔다. 유장은 눈물을 흘리며 인수를 풀었다. 성도의 백성은 말이 없었다.', e: ['거점 ' + r.bases + '곳 · 무장 ' + r.offs + '명을 얻었다', '다른 세력의 우호 −10'] }; }
        var e = []; hNoPact(x.f, x.z); hRel(x.f, x.z, 0); hLoyF(x.f, -4); if (hIn('방통', x.f) && hO('방통').unit === null && hP(60)) { hDie('방통'); e.push('방통이 낙봉파에서 화살에 쓰러졌다'); } return { t: '장임이 자리를 박차고 일어섰다. 돌아오는 길의 좁은 고개 이름을, 아무도 미리 묻지 않았다.', e: e.concat(['유장과 원수가 되었다', '무장들의 충성 −4']) }; } },
      { k: 'no', t: '한집안의 땅을 빼앗을 수 없다', s: '유장과 정전 360일 · 우호 +25', ai: 18, go: function () { hPact(x.f, x.z, 'truce', 36); hRel(x.f, x.z, Math.min(100, relOf(x.f, x.z) + 25)); return { t: '지도는 다시 말려 소매로 들어갔다. 장송은 오래도록 고개를 들지 않았다.', e: ['유장과 정전 — 360일 · 우호 +25'] }; } }]; } },

  /* 번성의 물 → 흰옷 입은 배 */
  { id: 'fancheng', n: '번성의 물', h: '水淹七軍', pic: 'fancheng', y: [217, 221],
    who: function () { var o = hO('관우'), u = hLord('유비'); if (!o || u < 0 || !hIn('관우', u) || o.unit !== null || o.st !== 'active') return null; var b = G.bases[o.loc], c = hLord('조조', '조비'); if (c < 0 || pactOn(u, c)) return null; var T = ADJ[b.id].map(function (e) { return G.bases[e.to]; }).filter(function (q) { return q.owner === c && q.kind === 'city'; })[0]; return T ? { f: u, c: c, b: b.id, t: T.id } : null; },
    text: function (x) { return '열흘째 비가 그치지 않는다. 한수가 둑 끝까지 찼다. 우금의 일곱 군이 낮은 땅에 진을 쳤다. 관우가 높은 언덕에 올라 물길을 본다. 다만 등 뒤에는 강동이 있다.'; },
    say: function () { return ['관우', '물고기가 그물에 들었으니 어찌 오래 버티겠느냐.']; },
    opts: function (x) { var T = G.bases[x.t], B = G.bases[x.b]; function go(k, g) { var d = hMul(T, k), e = [T.n + '의 병력 −' + nf(d)]; T.dur = Math.round(T.dur * (k < 0.7 ? 0.5 : 0.8)); T.morale = Math.max(15, T.morale - 25); if (hIn('우금', x.c) && hO('우금').unit === null && k < 0.7) { var w = hO('우금'); w.job = null; captureOfficer(w, x.f, B); e.push('우금을 사로잡았다'); } if (hIn('방덕', x.c) && k < 0.7 && hP(60) && hDie('방덕')) e.push('방덕이 끝내 무릎을 꿇지 않고 죽었다'); histOf().st.flood = { t: G.turn, g: g, u: x.f, b: x.b }; return e; }
      return [
      { k: 'flood', t: '온 군사를 내어 둑을 터뜨린다', s: T.n + '의 병력 절반 · 내구 절반 · ' + B.n + '이 빈다', ai: 70, go: function () { return { t: '밤사이 물이 한 길 넘게 불었다. 일곱 군이 물고기 밥이 되었고, 그 이름이 중원을 흔들었다. 허창에서는 도읍을 옮기자는 말이 나왔다.', e: go(0.5, 0) }; } },
      { k: 'guard', t: '절반은 남겨 강동을 막는다', s: T.n + '의 병력 −25% · 등 뒤가 든든하다', ai: 20, go: function () { B.dur = B.maxDur; B.morale = 100; return { t: '물은 성벽의 절반까지 찼다가 빠졌다. 봉화대에는 밤마다 불씨가 살아 있었다.', e: go(0.75, 1) }; } },
      { k: 'no', t: '움직이지 않는다', s: '아무 일도 일어나지 않는다', ai: 10, go: function () { return { t: '비가 그쳤다. 물은 제 길로 돌아갔다.', e: [] }; } }]; } },
  { id: 'baiyi', n: '흰옷 입은 배', h: '白衣渡江', pic: 'baiyi', y: [217, 222], chain: 1,
    who: function () { var q = histOf().st.flood, s = hLord('손권'); if (!q || q.g || G.turn - q.t < 3 || G.turn - q.t > 15 || s < 0 || !dipFac(q.u) || G.bases[q.b].owner !== q.u || !hAdj(G.bases[q.b], s) || facCities(q.u).length < 2 || baseOfficers(G.bases[q.b]).some(isLord)) return null; return { f: s, u: q.u, b: q.b }; },
    text: function (x) { var b = G.bases[x.b]; return '관우의 군사가 모두 북쪽에 있다. 여몽이 병을 핑계로 물러난 척하고, 배에 흰옷 입은 장사꾼을 태웠다. 갑판 아래에는 정병이 숨어 있다. ' + b.n + '의 봉화대가 눈앞이다.'; },
    say: function (x) { return [hIn('여몽', x.f) ? '여몽' : (hIn('육손', x.f) ? '육손' : off(G.factions[x.f].lord).n), '봉화만 잡으면 형주는 칼에 피를 묻히지 않고 얻습니다.']; },
    opts: function (x) { var b = G.bases[x.b]; return [
      { k: 'go', t: '강을 건너 ' + josa(b.n, '을를') + ' 친다', s: '되면 성과 관우를 얻는다 · 유비와 원수가 된다', ai: 75, go: function () {
        var p = hIn('여몽', x.f) || hIn('육손', x.f) ? 82 : 50, e = []; hNoPact(x.f, x.u); hRel(x.f, x.u, 0); if (!hP(p)) { var a = hFront(x.f, x.u)[0] || hHome(x.f), d = hMul(a, 0.8); return { t: '봉화가 올랐다. 숨긴 군사가 드러났을 때, 강가에는 이미 관평의 깃발이 서 있었다.', e: [a.n + '의 병력 −' + nf(d), '유비와 원수가 되었다'] }; }
        var g = hO('관우'), at = g && g.f === x.u && g.unit === null && g.st === 'active' && g.loc === b.id; if (at) { g.job = null; g.loc = -1; } var tr = b.troops; if (at) g.loc = b.id;
        if (at) captureOfficer(g, x.f, b); hGive(b, x.f); e.push(josa(b.n, '이가') + ' 손권의 것이 되었다(병력 ' + nf(tr) + ')'); if (at) { if (hP(65)) { hDie('관우'); g.exBy = x.f; e.push('관우가 맥성에서 최후를 맞았다'); } else e.push('관우가 사로잡혔다'); }
        e.push('유비와 원수가 되었다'); return { t: '봉화대의 군사는 술에 취한 채 묶였다. 성문은 안에서 열렸다. 북쪽에서 돌아오는 길에 눈이 내렸다.', e: e }; } },
      { k: 'no', t: '맹약을 지킨다', s: '유비와의 우호 +15', ai: 25, go: function () { relAdd(x.f, x.u, 15); return { t: '흰옷은 도로 개켜 상자에 들어갔다. 여몽은 며칠 동안 말이 없었다.', e: ['유비와의 우호 +15'] }; } }]; } },

  /* 이릉 → 칠백 리의 불 */
  { id: 'yiling', n: '원수를 갚으러', h: '伐吳', pic: 'baidi', y: [219, 224],
    who: function () { var u = hLord('유비'), s = hLord('손권'), g = hO('관우'); return u >= 0 && s >= 0 && g && g.st === 'dead' && !pactOn(u, s) && hNear(u, s) ? { f: u, s: s } : null; },
    text: function () { return '유비는 관우가 죽은 뒤로 웃지 않는다. 장비는 술에 취해 울고, 흰 갑옷 삼만 벌을 사흘 안에 지으라 한다. 제갈량과 조운이 말한다. “나라의 도적은 조비이지 손권이 아닙니다.”'; },
    say: function () { return ['유비', '아우의 원수를 갚지 못하면 만 리 강산이 무슨 소용이겠는가.']; },
    opts: function (x) { return [
      { k: 'war', t: '온 나라를 들어 동오를 친다', s: '모든 부대 · 거점의 기력 +20 · 손권과 원수 · 진을 길게 잇게 된다', ai: 75, go: function () { var e = ['모든 부대 · 거점의 기력 +20', '손권과 원수가 되었다']; hMorF(x.f, 20); hNoPact(x.f, x.s); hRel(x.f, x.s, 0); G.factions[x.f].prey = { f: x.s, until: G.turn + 24 }; histOf().st.yiling = { t: G.turn, u: x.f, s: x.s }; if (hIn('장비', x.f) && hO('장비').unit === null && hP(45) && hDie('장비')) e.push('장비가 부하의 손에 목숨을 잃었다'); return { t: '흰 깃발이 강을 따라 동으로 흘렀다. 떠나던 날 밤, 낭중에서 급한 편지가 왔다.', e: e }; } },
      { k: 'heed', t: '제갈량의 말을 듣는다', s: '손권과 정전 360일 · 관우와 가까웠던 이들의 마음이 식는다', ai: 25, go: function () { hPact(x.f, x.s, 'truce', 36); hRel(x.f, x.s, 45); var L = ['장비', '관흥', '장포', '관평', '주창'].filter(function (n) { return hIn(n, x.f); }); L.forEach(function (n) { var o = hO(n); o.loy = Math.max(40, o.loy - 20); }); return { t: '유비는 흰 갑옷을 거두게 했다. 그날 밤 장비의 막사에는 불이 꺼지지 않았다.', e: ['손권과 정전 — 360일'].concat(L.length ? [L.join(' · ') + '의 충성 −20'] : []) }; } }]; } },
  { id: 'huoshao', n: '칠백 리의 불', h: '火燒連營', pic: 'yiling', y: [219, 226], chain: 1,
    who: function () { var q = histOf().st.yiling; if (!q || G.turn - q.t < 6 || G.turn - q.t > 24 || !dipFac(q.u) || !dipFac(q.s) || pactOn(q.u, q.s) || !hFront(q.u, q.s).length) return null; return { f: hMe(q.s) ? q.s : q.u, u: q.u, s: q.s }; },
    text: function (x) { return x.f === x.s ? '촉의 진이 숲을 따라 칠백 리에 걸쳐 있다. 늙은 장수들은 서생 육손을 겁쟁이라 비웃는다. 육손은 여섯 달째 나가 싸우지 않았다. 한여름, 바람이 바싹 말랐다.' : '한여름의 더위에 군사들이 지쳤다. 진을 숲 그늘로 옮겨 길게 이으면 물을 얻기 쉽다. 마량이 진의 그림을 제갈량에게 보내자고 한다.'; },
    say: function (x) { return x.f === x.s ? [hIn('육손', x.s) ? '육손' : off(G.factions[x.s].lord).n, '저들은 이제 지쳤다. 띠풀 한 단씩을 들라!'] : [hIn('마량', x.u) ? '마량' : off(G.factions[x.u].lord).n, '적이 움직이지 않는 것이 도리어 두렵습니다.']; },
    opts: function (x) {
      function burn(k) { var L = hFront(x.u, x.s).slice(0, 3), d = 0; L.forEach(function (b) { d += hMul(b, k); b.morale = Math.max(15, b.morale - 30); }); facUnits(x.u).forEach(function (q) { if (L.some(function (b) { return hdist(b.c, b.r, q.c, q.r) <= 14; })) { q.troops = Math.max(300, Math.round(q.troops * k)); q.morale = Math.max(10, q.morale - 25); } }); return [hBs(L) + '의 병력 −' + nf(d) + ' · 기력 −30']; }
      if (x.f === x.s) return [
        { k: 'fire', t: '때가 왔다 — 불을 놓는다', s: '되면 촉의 전선이 무너진다 · 그르치면 군사를 잃는다', ai: 80, go: function () { if (hP(hIn('육손', x.s) ? 80 : 55)) return { t: '마흔 개의 진이 차례로 탔다. 강이 막힐 만큼 갑옷이 떠내려갔다.', e: burn(0.55) }; var b = hFront(x.s, x.u)[0] || hHome(x.s), d = hMul(b, 0.8); return { t: '밤이슬에 젖은 띠풀은 연기만 피웠다. 북소리가 먼저 울렸다.', e: [b.n + '의 병력 −' + nf(d)] }; } },
        { k: 'wait', t: '더 기다린다', s: '우리 전선의 내구 · 기력을 채운다', ai: 20, go: function () { var L = hFront(x.s, x.u); L.forEach(function (b) { b.dur = b.maxDur; b.morale = 100; }); return { t: '장수들은 이를 갈았고, 육손은 바둑을 두었다.', e: [hBs(L) + '의 내구 · 기력이 가득 찼다'] }; } }];
      return [
        { k: 'wood', t: '숲 그늘로 진을 잇는다', s: '기력 +15 · 불이 두렵다', ai: 75, go: function () { hMorF(x.u, 15); if (hP(hIn('육손', x.s) ? 78 : 45)) return { t: '한밤에 사방에서 불이 올랐다. 숲이 통째로 타는 소리에 말도 사람도 길을 잃었다.', e: burn(0.55) }; return { t: '그늘은 서늘했고 바람은 잠잤다. 동오의 진은 여전히 조용했다.', e: ['모든 부대 · 거점의 기력 +15'] }; } },
        { k: 'back', t: '물러나 진을 고쳐 세운다', s: '맞닿은 도시들의 병력 −10% · 불길은 피한다', ai: 25, go: function () { var L = hFront(x.u, x.s), d = 0; L.forEach(function (b) { d += hMul(b, 0.9); }); return { t: '진은 강가의 트인 땅으로 옮겨 갔다. 며칠 뒤 비어 있는 숲이 혼자 탔다.', e: [hBs(L) + '의 병력 −' + nf(d)] }; } }]; } },

  /* 백제성의 부탁 */
  { id: 'baidi', n: '백제성의 부탁', h: '託孤', pic: 'baidi', y: [221, 225],
    who: function () { var f = hLord('유선'), u = hO('유비'); return f >= 0 && u && u.st === 'dead' && hIn('제갈량', f) ? { f: f } : null; },
    text: function () { return '유비가 제갈량의 손을 잡았다. “그대의 재주는 조비의 열 배이니 반드시 나라를 편안히 할 것이오. 내 아들이 도울 만하면 돕고, 그렇지 못하면 그대가 스스로 취하시오.”'; },
    say: function () { return ['제갈량', '신이 어찌 온 힘을 다하지 않겠습니까. 죽음으로 이어 가겠습니다.']; },
    opts: function (x) { return [
      { k: 'trust', t: '승상에게 모든 일을 맡긴다', s: '제갈량이 군사가 된다 · 무장들의 충성 +8 · 기력 +10', ai: 90, go: function () { var o = hO('제갈량'); o.loy = 100; if (advOk(o, x.f)) setAdvisor(x.f, o.id); hLoyF(x.f, 8); hMorF(x.f, 10); return { t: '어린 임금이 승상에게 절했다. 그날부터 스무 대 넘는 매는 승상이 몸소 살폈다.', e: ['제갈량이 군사를 맡았다', '무장들의 충성 +8 · 기력 +10'] }; } },
      { k: 'self', t: '임금이 몸소 다스린다', s: '유선의 지력 · 정치 · 매력 +8 · 무장들의 충성 −3', ai: 10, go: function () { var L = off(G.factions[x.f].lord); ['int', 'pol', 'cha'].forEach(function (k) { L[k] = Math.min(100, L[k] + 8); }); hLoyF(x.f, -3); return { t: '유선은 아버지가 남긴 글을 벽에 걸었다. 악이 작다 하여 행하지 말고, 선이 작다 하여 그만두지 말라.', e: ['유선의 지력 · 정치 · 매력 +8', '무장들의 충성 −3'] }; } }]; } },

  /* 칠종칠금 */
  { id: 'nanman', n: '일곱 번 놓아주다', h: '七縱七擒', pic: 'nanman', y: [222, 230],
    who: function () { var f = hLord('유선', '유비'); if (f < 0 || !hIn('제갈량', f) || hO('제갈량').unit !== null || !(hOwn('운남', f) || hOwn('건녕', f))) return null; var m = hO('맹획'); return m && m.st !== 'dead' && m.f !== f && !isLord(m) && (m.st === 'hidden' || m.st === 'free') ? { f: f } : null; },
    text: function () { return '남쪽의 여러 고을이 등을 돌렸다. 맹획을 사로잡아 진을 보여 주니 그가 말한다. “허실을 몰라서 졌을 뿐이다. 다시 싸우면 이길 것이다.” 마속이 떠나는 길에 한 말이 떠오른다. 마음을 치는 것이 으뜸이라고.'; },
    say: function () { return ['맹획', '한 번 더 놓아준다면, 그때는 진심으로 따르겠다!']; },
    opts: function (x) { var S = ['운남', '건녕', '영창'].map(hBase).filter(function (b) { return b && b.owner === x.f; }); return [
      { k: 'free', t: '웃으며 줄을 풀어 준다', s: '맹획이 따른다 · 남쪽 도시의 치안 100 · 병력 +5,000 · 금 2,000', ai: 88, go: function () { var b = S[0], g = Math.min(b.gold, 2000), e = []; b.gold -= g; b.troops += 5000; S.forEach(function (q) { q.order = 100; }); if (hJoin('맹획', x.f, 100)) e.push('맹획이 따라왔다 — 충성 100'); if (TRIBE_K.on) { trOf('nan').sub = x.f; trOf('nan').m[x.f] = 100; } if (hFree('축융') && hJoin('축융', x.f, 100)) e.push('축융이 함께 왔다'); return { t: '일곱 번째에 맹획은 떠나지 않았다. “승상은 하늘의 위엄이시니, 남쪽 사람은 다시 배반하지 않겠습니다.”', e: e.concat([hBs(S) + '의 치안 100', b.n + '의 병력 +5,000']) }; } },
      { k: 'kill', t: '목을 베어 본을 보인다', s: '금 5,000 · 남쪽 도시의 치안 −30', ai: 12, go: function () { hDie('맹획'); S.forEach(function (q) { q.order = Math.max(20, q.order - 30); }); S[0].gold += 5000; return { t: '밀림은 조용해졌다. 다만 돌아오는 길에 다리가 두 번 끊겼다.', e: ['맹획이 죽었다', '금 +5,000 · ' + hBs(S) + '의 치안 −30'] }; } }]; } },

  /* 가정 → 울며 마속을 베다 */
  { id: 'jieting', n: '가정의 갈림길', h: '街亭', pic: 'jieting', y: [226, 232],
    who: function () { var f = hLord('유선', '유비'), w = hLord('조예', '조비', '조방', '사마의'); if (f < 0 || w < 0 || pactOn(f, w) || !hIn('제갈량', f) || hO('제갈량').unit !== null || !hOwn('한중', f)) return null; var T = ['천수', '안정', '장안'].map(hBase).filter(function (b) { return b && b.owner === w && !baseOfficers(b).some(isLord); })[0]; return T && facCities(w).length > 2 ? { f: f, w: w, t: T.id } : null; },
    text: function (x) { return '출사표를 올리고 기산으로 나왔다. 천수가 흔들리고 관중이 떨었다. 남은 것은 가정, 다섯 길이 만나는 목 하나다. 누구를 보낼 것인가.'; },
    say: function () { return ['제갈량', '가정은 작으나 매인 것이 크다. 길목에 진을 치고 산에 오르지 말라.']; },
    opts: function (x) {
      var T = G.bases[x.t], H = hBase('한중');
      function win(who) { var e = [], c = hO('강유'); if (hGive(T, x.f)) e.push(josa(T.n, '이가') + ' 우리의 것이 되었다'); if (hIn('강유', x.w) && hJoin('강유', x.f, 100)) e.push('강유가 따라왔다'); hMorF(x.f, 10); return { t: josa(who, '이가') + ' 길목을 끝까지 지켰다. 장합은 돌아섰고, ' + T.n + '의 문이 열렸다.', e: e.concat(['기력 +10']) }; }
      function lose(who) { var d = hMul(H, 0.65); H.morale = Math.max(20, H.morale - 20); if (who === '마속') histOf().st.masu = { t: G.turn, f: x.f }; return { t: who === '마속' ? '마속은 산 위에 진을 쳤다. 병법에 높은 곳에서 치면 대를 쪼개듯 한다 하였다고. 장합이 물길을 끊자 사흘을 버티지 못했다.' : josa(who, '이가') + ' 목을 지켰으나 군사가 모자랐다. 물러나는 길을 거문고 소리가 지켰다.', e: ['한중의 병력 −' + nf(d) + ' · 기력 −20'] }; }
      var L = []; [['마속', 25, 60, '병법에 밝다고 스스로 말한다'], ['왕평', 62, 14, '글은 모르나 진을 잘 지킨다'], ['위연', 55, 12, '용맹하나 남의 아래에 서지 못한다'], ['조운', 58, 8, '늙었으나 물러설 줄 안다']].forEach(function (q) { if (hIn(q[0], x.f) && hO(q[0]).unit === null) L.push({ k: q[0], t: josa(q[0], '을를') + ' 보낸다', s: q[3], ai: q[2], go: function () { return hP(q[1]) ? win(q[0]) : lose(q[0]); } }); });
      L.push({ k: 'no', t: '나서지 않는다', s: '아무 일도 일어나지 않는다', ai: 8, go: function () { return { t: '군사는 한중으로 돌아갔다. 가을이 깊었다.', e: [] }; } }); return L; } },
  { id: 'masu', n: '울며 마속을 베다', h: '泣斬馬謖', pic: 'jieting', y: [226, 233], chain: 1,
    who: function () { var q = histOf().st.masu; return q && dipFac(q.f) && hIn('마속', q.f) && hO('마속').unit === null ? { f: q.f } : null; },
    text: function () { return '마속이 스스로 몸을 묶고 돌아왔다. 유비는 죽기 전에 그의 말이 실제보다 지나치니 크게 쓰지 말라 했다. 장완은 천하가 정해지기 전에 지모 있는 이를 죽이는 것이 아깝다고 한다.'; },
    say: function () { return ['마속', '승상께서 저를 아들처럼 보셨으니, 제 식구를 부탁드릴 뿐입니다.']; },
    opts: function (x) { return [
      { k: 'cut', t: '군법대로 벤다', s: '마속을 잃는다 · 무장들의 충성 +6 · 기력 +10', ai: 85, go: function () { hDie('마속'); hLoyF(x.f, 6); hMorF(x.f, 10); return { t: '승상은 소리 내어 울었다. 군사들도 울었다. 그 뒤로 명을 어기는 이가 없었다.', e: ['마속이 죽었다', '무장들의 충성 +6 · 기력 +10'] }; } },
      { k: 'spare', t: '죄를 씻을 기회를 준다', s: '마속의 충성 100 · 지력 +3 · 무장들의 충성 −4', ai: 15, go: function () { var o = hO('마속'); hLoyF(x.f, -4); o.loy = 100; o.int = Math.min(100, o.int + 3); return { t: '줄이 풀렸다. 마속은 그날부터 책을 덮고 진마다 물길을 먼저 물었다.', e: ['마속의 충성 100 · 지력 +3', '무장들의 충성 −4'] }; } }]; } },

  /* 오장원 */
  { id: 'wuzhang', n: '별이 지다', h: '五丈原', pic: 'wuzhang', y: [227, 240],
    who: function () { var z = hO('제갈량'), f = hLord('유선', '강유', '유비'); if (!z || z.st !== 'dead' || G.year - (z.died || 0) > 1 || f < 0) return null; var w = hLord('조예', '조방', '사마의', '조비', '하후현', '조상'); if (w < 0 || pactOn(f, w) || !hNear(f, w)) return null; return { f: f, w: w }; },
    text: function () { return '승상의 별이 떨어졌다. 군중에는 아직 알리지 않았다. 사마의가 하늘을 보고 군사를 움직이려 한다. 승상은 떠나기 전에 나무로 제 모습을 깎아 두라 일렀다.'; },
    say: function (x) { return [hIn('강유', x.f) ? '강유' : off(G.factions[x.f].lord).n, '깃발을 돌리고 북을 울려라. 수레를 앞으로!']; },
    opts: function (x) { return [
      { k: 'wood', t: '목상을 수레에 앉혀 앞세운다', s: '맞닿은 적 도시의 기력 −30 · 병력 −15%', ai: 80, go: function () { var L = hFront(x.w, x.f), d = 0; L.forEach(function (b) { d += hMul(b, 0.85); b.morale = Math.max(15, b.morale - 30); }); return { t: '깃발이 돌아서고 수레 위에 윤건을 쓴 이가 앉아 있었다. 사마의는 오십 리를 달아나 제 머리가 붙어 있느냐고 물었다.', e: [hBs(L) + '의 병력 −' + nf(d) + ' · 기력 −30'] }; } },
      { k: 'still', t: '죽음을 숨기고 조용히 물러난다', s: '그 세력과 정전 180일 · 무장들의 충성 +5', ai: 20, go: function () { hPact(x.f, x.w, 'truce', 18); hLoyF(x.f, 5); return { t: '깃발을 눕히고 밤에만 움직였다. 비어 있는 진터를 돌아본 사마의가 말했다. 천하의 기재로다.', e: [hN(x.w) + '과 180일 동안 싸움이 없다', '무장들의 충성 +5'] }; } }]; } }
];
function histDef(id) { for (var i = 0; i < HIST.length; i++) if (HIST[i].id === id) return HIST[i]; for (i = 0; i < AFFAIR.length; i++) if (AFFAIR[i].id === id) return AFFAIR[i]; for (i = 0; i < SKYEV.length; i++) if (SKYEV[i].id === id) return SKYEV[i]; for (i = 0; i < TRIBEV.length; i++) if (TRIBEV[i].id === id) return TRIBEV[i]; for (i = 0; i < ISLEV.length; i++) if (ISLEV[i].id === id) return ISLEV[i]; return null; }
/* 고른 것을 행한다 → { t, e, k }. 사건은 끝난 것으로 적는다(more 면 이어진다) */
function histDo(E, x, o) {
  var H = histOf(), r = o.go(x) || { t: '', e: [] };
  if (!r.more && !E.rep) { H.done[E.id] = { t: G.turn, k: o.k }; if (typeof chrEv === 'function') chrEv('hist', E.id, x.f, o.k); }
  reindex();
  if (r.e.length || hMe(x.f)) { var c = dipFac(x.f) ? hHome(x.f) : null; logMsg(E.n + ' — ' + o.t + (r.e.length ? ' · ' + r.e.join(' · ') : ''), c ? c.c : undefined, c ? c.r : undefined, hMe(x.f) ? G.player : x.f, hMe(x.f) ? 2 : 1); }
  checkVictory(); trThen();                                             // v0.51: 이어지는 사건(사로잡은 우두머리)
  return { t: r.t, e: r.e, k: o.k, opt: o.t };
}
function histPick(L) { var s = 0, i; L.forEach(function (o) { s += o.ai; }); var v = rnd() * s; for (i = 0; i < L.length; i++) { v -= L[i].ai; if (v < 0) return L[i]; } return L[0]; }
/* 달이 바뀔 때: 때가 된 사건 하나 */
function histMonth() {
  if (!HIST_K.on || G.histOff || G.over) return; var H = histOf(), i, L = [];
  if (H.ask) histLapse();
  for (i = 0; i < HIST.length; i++) {
    var E = HIST[i]; if (H.done[E.id] || !hYr(E.y[0], E.y[1])) continue; var x = E.who(); if (!x || !dipFac(x.f)) continue;
    if (!E.chain && !(E.keep && H.st[E.id]) && !hP(HIST_K.p)) continue; L.push({ E: E, x: x });
  }
  L.sort(function (a, b) { return (b.E.chain ? 1 : 0) - (a.E.chain ? 1 : 0); });
  for (i = 0; i < L.length; i++) {
    var q = L[i], y = i ? q.E.who() : q.x; if (!y || !dipFac(y.f)) continue;                // 앞의 사건으로 형편이 바뀌었을 수 있다
    if (hMe(y.f)) { if (H.ask || (!q.E.chain && !q.E.keep && G.turn - H.last < HIST_K.gap * 3)) continue; H.ask = { id: q.E.id, x: y, turn: G.turn }; H.last = G.turn; continue; }
    var r = histDo(q.E, y, histPick(q.E.opts(y))), c = dipFac(y.f) ? hHome(y.f) : null; if (!G.aiOnly) ev({ t: 'hist', id: q.E.id, f: y.f, x: y, r: r, c: c ? c.c : 0, r0: c ? c.r : 0 });
  }
}
function histAsk() { var H = G.hist; if (!H || !H.ask) return null; var E = histDef(H.ask.id); return E ? { E: E, x: H.ask.x } : null; }      // 지금 사람에게 묻고 있는 사건
function histAnswer(k) {
  var A = histAsk(); if (!A) return ERR('지나간 일입니다'); var o = A.E.opts(A.x).filter(function (q) { return q.k === k; })[0]; if (!o) return ERR('고를 수 없습니다');
  G.hist.ask = null; var r = histDo(A.E, A.x, o); r.ok = true; return r;
}
function histLapse() { var A = histAsk(); if (!A) { if (G.hist) G.hist.ask = null; return; } var L = A.E.opts(A.x); histAnswer(L[L.length - 1].k); }      // 답하지 않고 넘긴 것: 마지막 것
