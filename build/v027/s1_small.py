# -*- coding: utf-8 -*-
"""v0.27 (1) 문구와 작은 고침.
  1번 (11-26 08:30) "뒤를 이으면 이 장수를 클릭하면 무조건 나오는데 내 생각엔 후계자를 정할 때, 니가 생각하고 있으면 되고 꼭 밝힐 필요는 없어"
  23번 (11-27 21:13) "미니맵을 보면 빨간색으로 무조건 우리 편처럼 되어있는데 원래 내 색으로 해줘야지. 조조인데 빨간색으로 보여"
  27번 (11-28 01:51 · 01:54) "수송할 때 설명이 너무 길어. … 지도에서 우리 성을.. 어쩌고 하는거" · "27번에 글자가 아예 필요없을 듯"
  54번 (11-30 15:21) "이동이 끝나고 대기 버튼은 별 의미 없는 듯. 그냥 대기 상태가 되고 만일 이동 취소를 누르면 다시 복귀하면 되지 않나?"
  58번 (12-02 00:18) "연전 특기 설명이 무슨 뜻인지 모르겠어 절반은 두 번 공격이라니?"
   python3 build/v027/s1_small.py   (apply.sh 가 v0.26 백업에서 되돌린 뒤 부른다)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

u = F('src/ui_panels.js')

# ---- 1. 후계 예고: 무장 창의 한 줄과 후계 창의 줄에서 '뒤를 이으면 …'을 뺀다. 충성의 셈(heirForecast · succeed)은 그대로.
u.rep("""  return '<p class="note heir">' + (F.heir === o.id ? '<b>정해 둔 후계</b> — ' : (heirNext(G.player) === o ? '지금 차례의 후계 — ' : '뒤를 이으면 — ')) + heirLine(heirForecast(G.player, o), L) + '</p>';""",
      """  return F.heir === o.id ? '<p class="note heir"><b>정해 둔 후계</b></p>' : (heirNext(G.player) === o ? '<p class="note heir">지금 차례의 후계</p>' : '');      // v0.27: 뒤를 이으면 어떻게 되는지는 밝히지 않는다(셈은 그대로 한다)""")
u.rep("noapt: true, ds: heirLine(fc, L, who), rt: ageOf(o)", "noapt: true, ds: who ? '<b>' + who + '</b>' : '', rt: ageOf(o)")
i = u.s.index('function heirLine(fc, L, who) {'); j = u.s.index('\nfunction ', i)
assert 0 < j - i < 900, j - i
u.s = u.s[:i] + u.s[j + 1:]
assert 'heirLine' not in u.s

# ---- 27. 수송: 갈 곳을 고르는 창의 안내문을 없앤다
u.rep("""      h += '<p class="note">지도에서 <b>우리 성 · 우리 부대</b>를 누르거나 아래에서 고르세요 — 나오자마자 그곳으로 갑니다. 머물지 · 돌아올지는 <b>수송을 마쳤을 때</b> 묻습니다.</p><div class="rows">' + DP.rows() + '</div></div>';""",
      """      h += '<div class="rows">' + DP.rows() + '</div></div>';      // v0.27: 안내문을 없앴다(지도의 이름표와 아래 목록이면 된다)""")

# ---- 54. 이동을 마친 부대에는 [대기]가 없다 — 그대로 두면 대기이고, [이동 취소]로 돌아간다
u.rep("""            '<button class="act" type="button" data-a="wait"><b>대기</b></button>' +""",
      """            (x.ox >= 0 ? '' : '<button class="act" type="button" data-a="wait"><b>대기</b></button>') +      // v0.27: 움직인 뒤에는 누를 것이 없다""")
u.save()

# ---- 23. 작은 지도: 내 거점도 세력의 색으로 — 붉은 테두리 대신 조금 크게, 흰 띠와 짙은 테두리로 가린다
g = F('src/ui3d.js')
g.rep("""    var b = G.bases[i], p = hexCenter(b.c, b.r), s = b.kind === 'gate' ? 3 : 5, bow = ownerShown(b);
    x.fillStyle = bow >= 0 ? G.factions[bow].color : '#a8a295'; x.fillRect(p[0] * sx - s / 2, p[1] * sz - s / 2, s, s);
    x.strokeStyle = bow === G.player ? SEAL : 'rgba(27,26,24,0.8)'; x.lineWidth = bow === G.player ? 1.6 : 1; x.strokeRect(p[0] * sx - s / 2, p[1] * sz - s / 2, s, s);""",
      """    var b = G.bases[i], p = hexCenter(b.c, b.r), bow = ownerShown(b), mine = bow === G.player, s = (b.kind === 'gate' ? 3 : 5) + (mine ? 1.5 : 0);
    if (mine) { x.strokeStyle = 'rgba(255,255,255,0.9)'; x.lineWidth = 3.2; x.strokeRect(p[0] * sx - s / 2, p[1] * sz - s / 2, s, s); }      // v0.27: 내 것은 세력의 색 그대로, 조금 크게 · 흰 띠
    x.fillStyle = bow >= 0 ? G.factions[bow].color : '#a8a295'; x.fillRect(p[0] * sx - s / 2, p[1] * sz - s / 2, s, s);
    x.strokeStyle = mine ? '#1b1a18' : 'rgba(27,26,24,0.8)'; x.lineWidth = mine ? 1.3 : 1; x.strokeRect(p[0] * sx - s / 2, p[1] * sz - s / 2, s, s);""")
g.save()

# ---- 58. 특기의 짧은 풀이: 줄이느라 뜻이 흐려진 것
d = F('src/data.js')
d.rep("'연전': '절반은 두 번 공격'", "'연전': '50%로 한 번 더 공격'")
d.rep("'급습': '절반은 반격 없음'", "'급습': '50%로 반격을 안 받음'")
d.rep("'비장': '통제 무시 · 약한 적에 치명'", "'비장': 'ZOC 무시 · 약한 적에 치명'")
d.rep("'반계': '실패한 계략 되돌림'", "'반계': '내게 실패한 계략을 되돌림'")
d.rep("'연환': '계략이 옆 적에도'", "'연환': '성공한 계략이 옆 적에도'")
d.rep("'심모': '계략 +10일 · 화계 +50%'", "'심모': '계략 +10일 · 화계 +50%'")
d.rep("'연전': '통상 공격 후 50% 확률로 한 번 더 공격한다.'", "'연전': '통상 공격 후 50% 확률로 한 번 더 공격한다(두 번째는 0.8배).'")
d.rep("var GAME_VERSION = 'v0.26'", "var GAME_VERSION = 'v0.27'")
d.save()
print('s1_small ok')
