# -*- coding: utf-8 -*-
"""v0.34: 판 번호."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
F('src/data.js').rep("var GAME_VERSION = 'v0.33';", "var GAME_VERSION = 'v0.34';").save()
print('s0 ok')
