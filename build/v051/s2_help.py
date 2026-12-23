# -*- coding: utf-8 -*-
"""v0.51: 도움말을 짧게 다시 쓴다(12-23 10:14 "도움말이 너무 많은데 축약해") — 토막 58 → 17, 글 2만 8천 자 → 3천 자. 글은 help.js 에 있다"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, ROOT
HERE = os.path.dirname(os.path.abspath(__file__))
u = F('src/ui_panels.js'); i = u.s.index("var HELP_HTML = "); j = u.s.index("\n/* 도움말은 제목만 보이게 접어 둔다", i)
u.s = u.s[:i] + open(os.path.join(HERE, 'help.js'), encoding='utf-8').read().rstrip() + u.s[j:]; u.save()
print('v051 s2 ok')
