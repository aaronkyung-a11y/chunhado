# -*- coding: utf-8 -*-
"""v0.52: 특기 마흔여섯과 계략 여섯의 이름을 새로 지었다(12-23 12:20 "2a"). 하는 일은 그대로다. 옛 저장 · 직접 만든 무장은 열 때 새 이름으로 바꾼다(SK_OLD).
   이름의 짝은 names.json. 따옴표 안에 홀로 선 특기 이름은 모두 바꾸고, 글 속에 섞인 것은 하나씩 적어 바꾼다."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
N = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'names.json'), encoding='utf-8'))
SK = {k: v[0] for k, v in N['sk'].items()}; PL = N['pl']
fs = {b: F('src/%s.js' % b) for b in ('ai', 'core', 'data', 'fx', 'ui3d', 'ui_panels', 'roster')}
d, c, u, a, fx, u3 = fs['data'], fs['core'], fs['ui_panels'], fs['ai'], fs['fx'], fs['ui3d']
# 1) 글 속에 섞인 특기 이름
c.rep('축성이면 바로.', '토목이면 바로.').rep('둔전은 주장 · 부장 누구에게', '절량은 주장 · 부장 누구에게').rep('답파마다 따로', '험로마다 따로')
c.rep('(비장·용장·신장 + 상대보다 무력이 높다)이면 전법도. 신장은', '(돌관·맹위·만부 + 상대보다 무력이 높다)이면 전법도. 만부는')
c.rep('(창장·기장…, 무력이 낮은 적을 치는 비장·용장·신장)', '(창술·기마…, 무력이 낮은 적을 치는 돌관·맹위·만부)').rep('· 금강·철벽', '· 강골·견수')
a.rep('둔전이면 절반만', '절량이면 절반만')
d.rep('+ 논객 talker', '+ 언변 talker').rep('충차 600(발명 300)', '충차 600(장인 300)').rep('per(둔전이 있으면', 'per(절량이 있으면').rep('(critGod: 궁신·기신)', '(critGod: 명궁·맹진)').rep('%, 안력은 두 배', '%, 안목은 두 배').rep('(축성은 0)', '(토목은 0)')
fx.rep('// 연전', '// 연격')
u.rep("'화신 — 불에 다치지 않음", "'염제 — 불에 다치지 않음").rep('비장·용장·신장은 무력이', '돌관·맹위·만부는 무력이').rep('창장·극장·궁장·기장 같은', '창술·극술·궁술·기마 같은')
u.rep("' · 연환!'", "' · 파급!'").rep(' — 반계에 당했습니다!', ' — 응수에 당했습니다!').rep("'반계!'", "'응수!'").rep("' · 연전 -'", "' · 연격 -'").rep("'연전 -'", "'연격 -'")
u.rep('−10(인덕 −5)', '−10(덕치 −5)').rep('(위압은 두 배)', '(기강은 두 배)').rep('가운데 둔전이 있으면', '가운데 절량이 있으면')
# 2) 따옴표 안에 홀로 선 특기 이름(판단하는 곳 · 표 · 명부). ui_panels 의 cell('공성', …)은 부대 줄의 칸 이름이라 그대로 둔다
u.rep("cell('공성',", "cell('\u0001',")
pat = re.compile("(['\"])(" + '|'.join(SK) + r")\1")
cnt = 0
for b in ('ai', 'core', 'data', 'ui_panels', 'roster'):
    f = fs[b]; f.s, n = pat.subn(lambda m: m.group(1) + SK[m.group(2)] + m.group(1), f.s); cnt += n
u.rep("cell('\u0001',", "cell('공성',")
# 3) 계략의 이름(특기 '화공'을 먼저 바꾼 뒤에)
for f in (a, c, d, fx, u3, u):
    for k, v in PL.items():
        if k == '소화': f.s = f.s.replace("'소화'", "'불 끄기'").replace('<b>소화</b>', '<b>불 끄기</b>').replace('(소화 — 기력 10)', '(불 끄기 — 기력 10)')
        else: f.s = f.s.replace(k, v)
for x, y in (('화공가', '화공이'), ('화공를', '화공을'), ('화공는', '화공은'), ('화공로', '화공으로')):
    for f in (a, c, d, fx, u3, u): f.s = f.s.replace(x, y)
# 4) 옛 저장: 열 때 새 이름으로
d.s = d.s.rstrip('\n') + "\n/* v0.52: 특기의 이름을 새로 지었다 — 옛 저장과 직접 만든 무장에 적힌 옛 이름을 바꾸는 짝 */\nvar SK_OLD = " + json.dumps(SK, ensure_ascii=False).replace('"', "'") + ";\nfunction skNow(k) { return SK_OLD.hasOwnProperty(k) ? SK_OLD[k] : (k || ''); }\n"
c.rep("  g.officers.forEach(function (o) { if ((o.n === '하후돈'", "  g.officers.forEach(function (o) { if (o.sk) o.sk = skNow(o.sk); });        // v0.52: 특기의 새 이름\n  g.officers.forEach(function (o) { if ((o.n === '하후돈'")
c.rep("o.sk = (x.sk && customSkills().indexOf(x.sk) >= 0) ? x.sk : '';", "var sk2 = skNow(x.sk); o.sk = (sk2 && customSkills().indexOf(sk2) >= 0) ? sk2 : '';")
d.rep("var GAME_VERSION = 'v0.51'", "var GAME_VERSION = 'v0.52'")
for f in fs.values(): f.save()
left = [(b, m.group(0)) for b, f in fs.items() for m in pat.finditer(f.s.split('var SK_OLD')[0]) if m.group(2) != '화공']      # '화공'은 이제 계략의 이름이다
assert left == [('ui_panels', "'공성'")], left
print('v052 s1 ok', cnt)
st = F('src/style.css'); st.rep('위보 황토', '허보 황토'); st.save()
