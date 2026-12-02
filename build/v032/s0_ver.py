# -*- coding: utf-8 -*-
"""v0.32: 판 번호."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js')
d.rep("""var GAME_VERSION = 'v0.31';""", """var GAME_VERSION = 'v0.32';""")
d.save()
print('s0_ver ok')
