# -*- coding: utf-8 -*-
"""v0.45(103) 교주: 교지 · 남해 · 창오와 사섭 세력, 여섯 사람. (12-23 00:32) "교지는 왜 없지?"
   옛 저장: 거점은 뒤에 붙고(baseGrow), 그 시대에 사섭의 세력이 있으면 세력도 맨 뒤에 붙는다. 사람은 이름으로 찾아 없는 것만 더한다(아이 · 신무장이 뒤에 붙은 저장에서도 되게)"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
P = [
 dict(n='사섭', ldr=66, war=38, int=82, pol=91, cha=90, apt='CCCCC', sk='부호', por='shixie', by=137, hd=226, dy=226, dm=8),
 dict(n='사일', ldr=57, war=44, int=70, pol=77, cha=71, apt='CCCCC', sk='', por='shiyil', by=149, hd=227, dy=227, dm=3, k=0, e=1),
 dict(n='사유', ldr=57, war=53, int=61, pol=67, cha=60, apt='BCCCC', sk='', por='shiwei', by=153, hd=223, dy=223, dm=5, e=3),
 dict(n='사무', ldr=61, war=61, int=57, pol=63, cha=62, apt='BBCCC', sk='', por='shiwu', by=156, hd=214, dy=214, dm=9, e=3),
 dict(n='사휘', ldr=57, war=65, int=49, pol=41, cha=43, apt='BCCBC', sk='', por='shihui', by=186, hd=226, dy=246, dm=10, k=1, e=1, fa='사섭'),
 dict(n='오거', ldr=66, war=76, int=36, pol=37, cha=47, apt='BBCBC', sk='', por='wuju', by=168, hd=211, dy=228, dm=4, k=1, e=1)]
JZ, NH, CW = 43, 44, 45
c = F('src/roster.js')
c.rep('"por":"sunhao","by":242,"hd":284,"dy":284,"dm":1}];', '"por":"sunhao","by":242,"hd":284,"dy":284,"dm":1},\n' + ',\n'.join(json.dumps(p, ensure_ascii=False, separators=(',', ':')) for p in P) + '];')
c.rep('"상용","완","영안"];', '"상용","완","영안","교지","남해","창오"];')
ORD = re.findall(r'(?m)^\{"n":"([^"]+)"', c.s[:c.s.index('var RCITY=')] if c.s.index('var RCITY=') > c.s.index('"n":"사섭"') else c.s); assert ORD[-1] == '오거' and len(ORD) == 514, len(ORD)
L = c.s.split('\n'); i0 = [i for i, l in enumerate(L) if l.startswith('var SCENS=[')][0]
FA = dict(n='사섭', color='#d8778a', cities=['교지', '남해', '창오'], house='사섭', desc='교지태수. 아우들과 남쪽 바닷가를 다스린다. 진주와 향료로 살림이 넉넉하고 전란을 피해 온 선비가 많다. 멀어서 안전하지만 나아갈 길도 멀다.', start=[8000, 3500, 28000, 400], mul=0.6, anc=[])
def pl(sid, FI, fi):                                                   # fi(이름) = 그 시대의 세력 번호
    j = lambda c_, y, h=None: [-1, c_, 1, y] + ([h] if h else [])
    if sid == '184': return [j(JZ, 187), j(JZ, 187), j(JZ, 190), j(NH, 190), j(JZ, 204, '사섭'), j(fi_c('장사'), 195, '유표')]
    if sid in ('190', '194'): return [[FI, JZ], [FI, JZ], [FI, CW], [FI, NH], j(JZ, 204, '사섭'), j(fi_c('장사'), 196, '유표')]
    if sid == '200': return [[FI, JZ], [FI, JZ], [FI, CW], [FI, NH], j(JZ, 204, '사섭'), [fi('유표'), fi_c('양양')]]
    if sid == '207': return [[FI, JZ], [FI, NH], [FI, JZ], [FI, NH], [FI, JZ], [fi('유표'), CW]]
    s = fi('손권')
    if sid in ('219', '221'): return [[s, JZ], [s, CW], [s, JZ], [-1, JZ, 3], [s, JZ], [-1, CW, 3]]
    return [[-1, JZ, 3], [-1, NH, 3], [-1, JZ, 3], [-1, JZ, 3], [-1, JZ, 3], [-1, CW, 3]]
# 손권의 땅이 된 뒤 세 성을 맡는 사람(빈 성이 없게): 보즐은 교주자사(210 ~ 220년), 우번은 교주로 쫓겨나 남해에서 가르쳤다(221년 무렵 ~), 설종은 교지태수를 지냈다, 육개는 뒤에 담이태수가 되었다. 나머지는 사람이 많은 성에서
MOVE = {'219': {'보즐': '남해'}, '221': {'우번': '남해'}, '227': {'설종': '교지', '우번': '남해', '전동': '창오'}, '234': {'추타': '교지', '육개': '남해', '오찬': '창오'}}
RC = json.loads(re.search(r'var RCITY=(\[.*?\]);', c.s).group(1))
def fi_c(n): return RC.index(n)
n = 0
for i in range(i0 + 1, len(L)):
    m = re.match(r'^\{"id":"(\d+)"', L[i])
    if not m: continue
    sid = m.group(1); fl, gl, pll = L[i + 1], L[i + 2], L[i + 3]; assert fl.startswith('"factions":') and pll.startswith('"pl":[['), sid
    fs = json.loads(fl[len('"factions":'):].rstrip(',')); fi = lambda name, fs=fs: [k for k, f in enumerate(fs) if f['n'] == name][0]
    FI = len(fs)
    if sid in ('190', '194', '200', '207'):
        f = dict(FA); f['cities'] = ['교지', '남해'] if sid == '207' else list(FA['cities']); fs.append(f)
        if sid == '207': fs[fi('유표')]['cities'].append('창오')
    elif sid in ('219', '221', '227', '234'): fs[fi('손권')]['cities'] += ['교지', '남해', '창오']
    L[i + 1] = '"factions":' + json.dumps(fs, ensure_ascii=False, separators=(',', ':')) + ','
    end = ']},' if pll.endswith(']},') else ']}];'; assert pll.endswith(end), sid
    if sid in MOVE:
        P_ = json.loads(pll[len('"pl":'):-len(end)] + ']')
        for nm, cn in MOVE[sid].items(): q = P_[ORD.index(nm)]; assert q[0] == fi('손권'), (sid, nm, q); q[1] = fi_c(cn)
        pll = '"pl":' + json.dumps(P_, ensure_ascii=False, separators=(',', ':'))[:-1] + end
    L[i + 3] = pll[:-len(end)] + ',' + ','.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in pl(sid, FI, fi)) + end; n += 1
assert n == 9, n
c.s = '\n'.join(L); c.save()
b = F('src/bios.js')
b.rep("'맹획': '", "'사섭': '교지태수로 마흔 해 가까이 남쪽을 평안히 다스렸다. 너그럽고 배움이 깊어 전란을 피해 온 선비 수백 명이 그에게 기댔다. 뒤에 손권을 섬겨 해마다 진주와 상아를 보냈다.',\n'사일': '사섭의 아우. 합포태수를 지냈고 손권에게 귀한 말과 물건을 보내 두터이 대접받았다. 사휘의 일로 벼슬을 잃었다.',\n'사유': '사섭의 아우. 구진태수로 남쪽 끝을 맡았다.',\n'사무': '사섭의 아우. 남해태수를 지냈고 형보다 먼저 세상을 떠났다.',\n'사휘': '사섭의 아들. 아버지가 죽자 스스로 교지태수라 일컫고 손권의 사람을 막았으나, 여대의 말을 믿고 나왔다가 형제가 함께 죽었다.',\n'오거': '유표가 창오태수로 보낸 장수. 날래고 사나우나 생각이 짧았다. 유비와 벗이었다. 보즐을 따르지 않다가 베였다.',\n'맹획': '")
b.save()
d = F('src/data.js')
d.rep("var BASE_GROW = { '홍농': '장안' };", "var BASE_GROW = { '홍농': '장안', '창오': '영릉', '남해': '계양', '교지': '계양' };")
d.rep("AMB = { '조조': 1.3,", "AMB = { '사섭': 0.4, '조조': 1.3,")
d.save()
k = F('src/core.js')
k.rep("""  for (i = n0; i < SCENARIO.officers.length; i++) {
    var so = SCENARIO.officers[i], loc = baseByName(so.c), b = g.bases[loc];
    var o = { id: i, n: so.n,""", """  for (i = n0; i < SCENARIO.officers.length; i++) { growOfficer(g, SCENARIO.officers[i]); n++; }
  return n;
}
/* 명부의 한 사람을 저장본의 맨 뒤에 더한다(v0.45: 번호는 지금의 사람 수 — 아이나 신무장이 뒤에 있어도 된다) */
function growOfficer(g, so) {
    var loc = baseByName(so.c), b = g.bases[loc];
    var o = { id: g.officers.length, n: so.n,""")
k.rep("""    g.officers.push(o); n++;
  }
  return n;
}
""", """    g.officers.push(o);
    return o;
}
/* v0.45(103): 교주. 그 시대에 사섭의 세력이 있는데(명부의 맨 뒤) 저장본에는 없으면 붙인다. 이미 그가 떠난 해(226)가 지났으면 망한 세력으로 */
var SOUTH_P = ['사섭', '사일', '사유', '사무', '사휘', '오거'];
function southFac(g) {
  var L = SCENARIO.factions, n = L.length, sf = L[n - 1], i; if (sf.n !== '사섭' || g.factions.length !== n - 1) return 0;
  for (i = 0; i < n - 1; i++) if ((g.factions[i].n0 || g.factions[i].name) !== L[i].n) return 0;
  g.factions.push({ id: n - 1, name: sf.n, color: sf.color, lord: -1, ap: 80, alive: g.year < 226, adv: -1, n0: sf.n, house: sf.house || sf.n, past: [], heir: -1, south: 1 });
  return 1;
}
function southPeople(g) {                                                 // 사람: 이름이 없는 것만
  var have = {}, n = 0; g.officers.forEach(function (o) { have[o.n] = 1; });
  SCENARIO.officers.forEach(function (so) { if (SOUTH_P.indexOf(so.n) < 0 || have[so.n]) return; var o = growOfficer(g, so); if (o.st !== 'dead' && so.dy <= g.year) { o.st = 'dead'; o.f = -1; } n++; });
  g.factions.forEach(function (F) {
    if (!F.south) return; delete F.south;
    var L = g.officers.filter(function (o) { return o.n === '사섭'; })[0]; if (L && L.f === F.id) { F.lord = L.id; L.merit = 2000; } else F.alive = false;
    if (!F.alive) { g.bases.forEach(function (b) { if (b.owner === F.id) { b.owner = -1; b.troops = 0; } }); g.officers.forEach(function (o) { if (o.f === F.id) { o.f = -1; if (o.st === 'active') o.st = 'free'; } }); }
  });
  return n;
}
""")
k.rep("own = (nb && nb.owner >= 0 && g.factions[nb.owner] && g.factions[nb.owner].alive !== false) ? nb.owner : -1, has = own >= 0 && mb.k === 'city';", "own = (nb && nb.owner >= 0 && g.factions[nb.owner] && g.factions[nb.owner].alive !== false) ? nb.owner : -1, sF = g.factions[g.factions.length - 1], has;\n    if (sF.south && sF.alive && SCENARIO.factions[sF.id].cities.indexOf(mb.n) >= 0) own = sF.id;      // v0.45: 사섭의 땅\n    has = own >= 0 && mb.k === 'city';")
k.rep("  var grownB = baseGrow(g);", "  southFac(g);                                                           // v0.45: 교주의 세력(거점보다 먼저)\n  var grownB = baseGrow(g);")
k.rep("  var grown = rosterGrow(g);", "  var grown = rosterGrow(g); grown += southPeople(g);")
k.rep("logMsg('지도에 새 성이 더해졌습니다(v0.20) — '", "logMsg('지도에 새 성이 더해졌습니다' + (gnb.n === '홍농' ? '(v0.20)' : '(v0.45)') + ' — '")
k.rep("logMsg('무장이 늘었습니다 — 천하에 '", "if (galive) logMsg('무장이 늘었습니다 — 천하에 '")
k.save()
u = F('src/ui_panels.js')
u.rep("nf !== scenarioPeek(g.scen).factions.length || no < 1) return false;", "!shapeFac(nf, scenarioPeek(g.scen).factions) || no < 1) return false;")
u.rep("function saveShapeOk(g) {\n", "function shapeFac(nf, L) { return nf === L.length || (nf === L.length - 1 && L[L.length - 1].n === '사섭'); }      // v0.45: 옛 저장에는 교주의 세력이 없다 — 열 때 덧붙인다\nfunction saveShapeOk(g) {\n")
u.save()
print('s3 ok')
z = F('src/data.js')
z.rep("var ZHOU = { ", "var ZHOU = { jiao: '교주', ")
z.rep("var ZHOU_OF = { ", "var ZHOU_OF = { '교지': 'jiao', '남해': 'jiao', '창오': 'jiao', ")
z.save()
z = F('src/ui_panels.js')
z.rep("function fieldBgm() { var z = lordZhou(G.player), k", "function fieldBgm() { var z = lordZhou(G.player); if (z === 'jiao') z = 'nan';      /* v0.45: 교주는 남중의 곡을 함께 쓴다 */ var k")
z.save()
