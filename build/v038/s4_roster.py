# -*- coding: utf-8 -*-
"""v0.38 명부: 가족의 나이가 말이 안 되던 일곱 사람.
   (12-09 17:51) "서모의 나이가 말이 안된다. 서서의 어머니가 서서보다 어리다."  — 207년 판에서 서모 24세(184년생 · 추정), 서서는 175년생.
   까닭: 태어난 해를 알 길이 없는 사람은 명부를 만드는 도구가 '등장하는 해 − 16쯤'으로 채웠다(tools/hist23.py 의 머리말). 서모는 201년에 등장하므로 184년생이 되었다 —
         아들보다 먼저 태어나야 한다는 것을 보지 않았다. 열전과 fa(아버지)에서 부모 · 자식 · 형제를 모두 읽어 다시 맞춰 보니 어긋난 사람이 일곱이었다.
   고친 것(모두 '추정'인 해):
     부모가 자식보다 어리거나 겨우 몇 살 위 —  서모 184 → 150(서서 175) · 노씨 169 → 140(장로 160) · 교현 174 → 150(대교 180 · 소교 182)
        세 사람은 태어난 해를 당긴 만큼 세상을 떠나는 해도 당겼다(서모 244 → 210 · 노씨 235 → 216 · 교현 238 → 214) — 그대로 두면 아흔을 넘긴다.
        그래서 219년 뒤의 네 판(219 · 221 · 227 · 234)에서는 세 사람이 이미 세상을 떠난 사람이다.
        노씨는 227년 판의 소패 · 234년 판의 홍농을 혼자 맡고 있었다 — 그 자리는 하후무(진류에서) · 조범(진양에서)이 맡는다.
     형제의 위아래가 뒤집힘 —  신의 183 → 185(신탐 184 의 동생) · 하후덕 190 → 180(하후상 182 의 형) · 미부인 164 → 168(미축 165 의 누이동생) · 오씨 163 → 168(오의 165 의 누이동생)
   명부(src/roster.js)는 도구가 만든 파일이지만, 여기서는 그 파일을 바로 고친다(도구를 다시 돌리면 다른 사람들의 자리까지 바뀐다). 다시 생기지 않게 시험(tests/v38.js 의 J)이 모든 가족을 본다."""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

r = F('src/roster.js')
s = r.s
i0 = s.index('var ROSTER=['); i1 = s.index('var RCITY=')
names = re.findall(r'\{"n":"([^"]+)"', s[i0:i1])
assert len(names) == 508, len(names)

def fix(name, **kv):
    global s
    m = re.findall(r'\{"n":"%s",[^{}]*\}' % name, s[i0:i1]); assert len(m) == 1, (name, len(m))
    old = m[0]; new = old
    for k, (a, b) in kv.items():
        t = '"%s":%d' % (k, a); assert new.count(t) == 1, (name, k, a); new = new.replace(t, '"%s":%d' % (k, b))
    assert s.count(old) == 1; s = s.replace(old, new)

fix('서모', by=(184, 150), hd=(244, 210), dy=(244, 210))
fix('노씨', by=(169, 140), hd=(235, 216), dy=(235, 216))
fix('교현', by=(174, 150), hd=(238, 214), dy=(238, 214))
fix('신의', by=(183, 185))
fix('하후덕', by=(190, 180), dy=(250, 240))      # 전사한 사람의 수명 = max(역사의 해 + 15, 태어난 해 + 60) — 태어난 해가 바뀌어 다시 셈했다(tests/v23.js 가 본다)
fix('미부인', by=(164, 168), dy=(224, 228))
fix('오씨', by=(163, 168))

# 219년 뒤의 네 판: 세 사람은 세상을 떠난 사람([-1, 도시, 3])
ids = re.findall(r'\{"id":"(\d+)"', s[s.index('var SCENS=['):s.index('var SCEN_CACHE')])
assert ids == ['184', '190', '194', '200', '207', '219', '221', '227', '234'], ids
pls = [m for m in re.finditer(r'^"pl":(\[\[.*\]\])\}(?:,|\];)$', s, re.M)]
assert len(pls) == 9, len(pls)
out = s; n = 0
for k in (5, 6, 7, 8):
    seg = pls[k].group(1); arr = json.loads(seg); assert len(arr) == 508 and json.dumps(arr, ensure_ascii=False, separators=(',', ':')) == seg
    for name in ('서모', '노씨', '교현'):
        i = names.index(name); p = arr[i]; assert p[2:3] != [3], (name, ids[k], p)
        home = {'서모': 38, '노씨': 28, '교현': 16}[name]
        arr[i] = [-1, home, 3]; n += 1
    new = json.dumps(arr, ensure_ascii=False, separators=(',', ':')); assert out.count(seg) == 1; out = out.replace(seg, new)
assert n == 12
# 노씨는 227년 판의 소패 · 234년 판의 홍농에 혼자 있었다(빈 성을 채우던 사람) — 그 자리를 같은 세력의 가까운 성에서 한 사람씩 옮겨 채운다
rc = json.loads(re.search(r'^var RCITY=(\[.*\]);$', out, re.M).group(1))
pls2 = [m for m in re.finditer(r'^"pl":(\[\[.*\]\])\}(?:,|\];)$', out, re.M)]; assert len(pls2) == 9
for k, who, frm, to in ((8, '조범', '진양', '홍농'), (7, '하후무', '진류', '소패')):      # 뒤의 판부터(앞의 자리가 밀리지 않게)
    seg = pls2[k].group(1); arr = json.loads(seg); i = names.index(who)
    assert arr[i] == [0, rc.index(frm)], (who, arr[i]); assert not any(p[:2] == [0, rc.index(to)] and len(p) == 2 for p in arr), to
    arr[i] = [0, rc.index(to)]
    new = json.dumps(arr, ensure_ascii=False, separators=(',', ':')); assert out.count(seg) == 1; out = out.replace(seg, new)
r.s = out; r.save()
print('s4 ok')

# --- 옛 저장: 판에 적혀 있는 태어난 해 · 수명의 해도 맞춘다(처음 열 때 한 번)
c = F('src/core.js')
c.rep("""function lifeInit(o, so) {""",
"""/* v0.38: 가족의 나이가 말이 안 되던 일곱 사람 — 옛 저장에 적힌 값을 명부의 새 값으로 [옛 태어난 해, 새 해, 옛 수명의 해, 새 해].
   수명의 해는 새 해가 아직 오지 않았을 때만 당긴다(이미 지난 해로 당기면 열자마자 세상을 떠난다 — 그런 판에서는 그대로 둔다) */
var ROSTER_FIX38 = { '서모': [184, 150, 244, 210], '노씨': [169, 140, 235, 216], '교현': [174, 150, 238, 214], '신의': [183, 185], '하후덕': [190, 180, 250, 240], '미부인': [164, 168, 224, 228], '오씨': [163, 168] };
function rosterFix38() {
  var out = [];
  G.officers.forEach(function (o) { var x = ROSTER_FIX38[o.n]; if (!x || o.kid || o.cust || o.by !== x[0]) return; o.by = x[1]; if (x[3] && o.dy === x[2] && x[3] > G.year) o.dy = x[3]; out.push(o.n + ' ' + x[1] + '년생'); });
  return out;
}
function lifeInit(o, so) {""")
c.rep("""  for (i = 0; i < G.factions.length; i++) rankAuto(i); G.rk36 = 1;    // v0.36(50): 관직 — 처음의 공적대로 자리를 채운다""",
      """  for (i = 0; i < G.factions.length; i++) rankAuto(i); G.rk36 = 1;    // v0.36(50): 관직 — 처음의 공적대로 자리를 채운다
  G.r38 = 1;                                                            // v0.38: 명부의 나이는 이미 새 값이다""")
c.rep("""  var hadItems = !!G.items; itemsInit();                                 // v0.31: 보물과 명마""",
      """  if (!G.r38) {                                                      // v0.38: 명부에서 고친 일곱 사람의 나이를 이 판에도 맞춘다
    G.r38 = 1; var r38 = rosterFix38(), r38b = facCities(G.player)[0] || facBases(G.player)[0];
    if (r38.length) logMsg('명부의 나이를 바로잡았습니다(v0.38) — ' + r38.join(' · '), r38b ? r38b.c : undefined, r38b ? r38b.r : undefined, G.player, 1);
  }
  var hadItems = !!G.items; itemsInit();                                 // v0.31: 보물과 명마""")
c.save()
print('s4b ok')
