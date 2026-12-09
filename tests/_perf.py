# 틀 한 장을 그리는 데 걸리는 시간을 잰다(판을 견줄 때): PAGE=<판> python3 tests/_perf.py
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
def steps(pg):
    B.start(pg, 0); pg.wait_for_timeout(1500)
    for z in (1.0, 2.1):
        r = pg.evaluate('''async (z) => { cam.z = z; clampCam(); requestDraw(); var ts = [], t0 = performance.now();
          await new Promise(function (res) { var n = 0; function f() { ts.push(performance.now()); UI.dirty = true; requestDraw(); if (++n < 40) requestAnimationFrame(f); else res(); } requestAnimationFrame(f); });
          var d = []; for (var i = 1; i < ts.length; i++) d.push(ts[i] - ts[i - 1]); d.sort(function (a, b) { return a - b; });
          return { z: z, med: Math.round(d[d.length >> 1]), p90: Math.round(d[Math.floor(d.length * 0.9)]), total: Math.round(ts[ts.length - 1] - t0), units: G.units.length, ver: GAME_VERSION }; }''', z)
        print(json.dumps(r))
B.run(steps, 393, 852, 2)
