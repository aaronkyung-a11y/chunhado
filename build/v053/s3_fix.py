# -*- coding: utf-8 -*-
"""v0.53 규칙의 막음: 올리는 공사가 걸린 시설은 합병하지 않는다(합병은 0.36 부터 화면에 없고 시험 tests/fuzz.js 만 부른다 — 둘이 겹치면 레벨 4 가 되어 수입이 NaN 이 되었다)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
c = F('src/core.js')
c.rep("if (!f || !f.done || f.lv >= 3 || !facHasLv(f.t)) return out;", "if (!f || !f.done || f.up || f.lv >= 3 || !facHasLv(f.t)) return out;")
c.rep("if (g && g.done && g.t === f.t && g.lv <= f.lv) out.push(q.i); } }", "if (g && g.done && !g.up && g.t === f.t && g.lv <= f.lv) out.push(q.i); } }")
c.rep("freeBuilders(fc, false); delete fc.up; fc.lv++;", "freeBuilders(fc, false); delete fc.up; fc.lv = Math.min(3, fc.lv + 1);")
c.save(); print('v053 s3 ok')
