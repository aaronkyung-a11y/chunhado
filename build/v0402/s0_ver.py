# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
d = F('src/data.js'); d.rep("var GAME_VERSION = 'v0.40.1';", "var GAME_VERSION = 'v0.40.2';"); d.save()
print('s0 ok')
