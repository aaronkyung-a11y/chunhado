# -*- coding: utf-8 -*-
"""v0.32 (7) 221년 이릉대전: 명부는 apply.sh 가 tools/roster23.py 로 다시 만들었다(tools/hist23.py 의 SCEN 에 221 을 더하고 titles 를 붙였다).
   여기서는 ① 다시 만든 명부가 0.31 의 것과 '무장 508명 · 앞선 여덟 시대'에서 글자 하나 다르지 않은지(시대의 작위 tt 만 빼고) 확인하고
   ② 시대의 작위(tt)를 규칙에 잇는다: 세력이 그 시대에 이미 가진 작위(황제 · 왕)는 도시 수로 매기는 작위보다 낮아지지 않는다."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT

CHECK = r'''
const fs = require('fs'), vm = require('vm');
function load(p) { const c = {}; vm.createContext(c); vm.runInContext(fs.readFileSync(p, 'utf8') + ';this.__S=SCENS;this.__R=ROSTER;', c); return c; }
const a = load(process.argv[1]), b = load(process.argv[2]);
const strip = x => JSON.stringify(Object.assign({}, x, { factions: x.factions.map(f => { const g = Object.assign({}, f); delete g.tt; return g; }) }));
let bad = [];
if (JSON.stringify(a.__R) !== JSON.stringify(b.__R)) bad.push('ROSTER');
for (const s of a.__S) { const t = b.__S.find(x => x.id === s.id); if (!t || strip(s) !== strip(t)) bad.push(s.id); }
const ids = b.__S.map(s => s.id).join(' ');
if (ids !== '184 190 194 200 207 219 221 227 234') bad.push('ids ' + ids);
const n = b.__S.find(x => x.id === '221');
if (!n || n.factions.map(f => f.n + (f.tt || '')).join(' ') !== '조비황제 유비황제 손권왕 공손공') bad.push('221 factions');
console.log(bad.length ? 'BAD ' + bad.join(' | ') : 'ok ' + b.__R.length + ' ' + b.__S.length);
'''
out = subprocess.check_output(['node', '-e', CHECK, os.path.join(ROOT, 'build', 'roster.v031.js'), os.path.join(ROOT, 'src', 'roster.js')]).decode().strip()
assert out == 'ok 508 9', out

c = F('src/core.js')
c.rep("""function titleOf(f) { var n = facCities(f).length; for (var i = 0; i < TITLES.length; i++) if (n >= TITLES[i][0]) return TITLES[i][1]; return TITLES[TITLES.length - 1][1]; }""",
      """function titleOf(f) {                                                 // v0.32: 시대가 준 작위(F.tt — 221년의 조비 · 유비는 황제, 손권은 왕)보다 낮아지지 않는다
  var n = facCities(f).length, F = G.factions[f], k = TITLES.length - 1, i;
  for (i = 0; i < TITLES.length; i++) if (n >= TITLES[i][0]) { k = i; break; }
  if (F && F.tt) for (i = 0; i < k; i++) if (TITLES[i][1] === F.tt) { k = i; break; }
  return TITLES[k][1];
}""")
c.rep("""    G.factions.push({ id: i, name: sf.n, color: sf.color, lord: -1, ap: 80, alive: true, adv: -1, n0: sf.n, house: sf.house || sf.n, past: (sf.anc || []).slice(), heir: -1 });      // v0.23: n0 처음 이름 · house 집안 · past 앞선 군주들 · heir 정해 둔 후계""",
      """    G.factions.push({ id: i, name: sf.n, color: sf.color, lord: -1, ap: 80, alive: true, adv: -1, n0: sf.n, house: sf.house || sf.n, past: (sf.anc || []).slice(), heir: -1 });      // v0.23: n0 처음 이름 · house 집안 · past 앞선 군주들 · heir 정해 둔 후계
    if (sf.tt) G.factions[i].tt = sf.tt;                                  // v0.32: 시대가 준 작위(없으면 두지 않는다)""")
c.save()
print('s1_scen ok', out)
