# -*- coding: utf-8 -*-
"""v0.28.1: README 고치기(한 번만 돈다) — python3 build/v0281/readme.py"""
import io, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(R, 'README.md'); s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rep("**현재 v0.28**(그림과 지형 묶음: ", "**현재 v0.28.1**(0.28 의 '옛 부하는 사로잡으면 곧바로 복귀'를 뺐다 — 적의 등용에 응해 넘어간 무장은 적의 무장이고, 사로잡으면 보통의 포로다. `build/v0281/` / 0.28: 그림과 지형 묶음 — ")
rep(" · 세력 멸망 화면 · 적에게 넘어간 옛 부하는 사로잡으면 곧바로 복귀 — `build/v028/`", " · 세력 멸망 화면 — `build/v028/`")
a0 = s.index("- **옛 부하의 복귀**(`src/core.js`):"); a1 = s.index("\n", a0) + 1
s = s[:a0] + "- **포로**(`src/core.js`): `captureOfficer(o, byF, holdBase)` 는 늘 포로로 만든다(돌려주는 값 `'cap'`). 0.28 은 포로로 잡혀 적의 등용에 응해 넘어간 사람을 다시 사로잡으면 곧바로 돌아오게 했으나(`comesBack` · `o.exF` · `o.exTo` · 사건 `back`) **0.28.1 에서 뺐다** — 넘어간 사람은 그 세력의 무장이다. 등용에 응하지 않은 포로는 그 성을 되찾으면 구출되고(`captureBase`), 풀려나면 가까운 제 거점으로 돌아간다(`releaseCaptive`). 0.28 저장에 남은 표시는 `deserialize` 가 지운다.\n" + s[a1:]
rep("가 `backTalk` · `fallenSoon` 으로 띄우고, 재생 중의 사건은 `presentEvent` 의 `'fallen'` · `'back'` 갈래가 띄운다.", "가 `fallenSoon` 으로 띄우고, 재생 중의 사건은 `presentEvent` 의 `'fallen'` 갈래가 띄운다.")
rep(" · `SAY.back`(돌아온 옛 부하). 등용에 응했을 때", ". 등용에 응했을 때")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('README ok', len(s))
