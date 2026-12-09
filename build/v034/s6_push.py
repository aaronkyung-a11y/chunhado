# -*- coding: utf-8 -*-
"""v0.34 (32) 밀어내는 전법(격퇴 · 축출 · 유린)을 맞은 부대가 '원래 칸으로 잠깐 돌아왔다가' 밀려나던 것.
   까닭: 맞아서 떨리는 길(fxHurt — 0.33초)이 부대를 제자리(원래 칸)에 붙들어 두는데, 밀려나는 길(0.26초)이 먼저 끝나면 남은 0.05초와 그 끝에서 원래 칸으로 되돌려 놓았다.
   → 자리를 옮기는 대상은 붉게 물들이기만 하고 자리는 건드리지 않는다."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

x = F('src/fx.js')
x.rep("""function fxHurt(tracks, a, o, home, amp) {
  if (!o) return;
  tracks.push({ a: a, b: a + 330,
    step: function (u) {
      var k = 1 - u, dx = Math.sin(u * 20) * k * (amp || 0.13);
      o.g.position.set(home[0] + dx, home[1], home[2]);
      if (o.sp) o.sp.material.color.setRGB(1, 1 - 0.55 * k, 1 - 0.62 * k);
    },
    off: function () { o.g.position.set(home[0], home[1], home[2]); if (o.sp) o.sp.material.color.setRGB(1, 1, 1); } });
}""",
      """function fxHurt(tracks, a, o, home, amp, still) {      // still(v0.34): 자리는 건드리지 않고 물들이기만 — 밀려나거나 끌려가는 대상(자리는 그 길이 옮긴다)
  if (!o) return;
  tracks.push({ a: a, b: a + 330,
    step: function (u) {
      var k = 1 - u, dx = Math.sin(u * 20) * k * (amp || 0.13);
      if (!still) o.g.position.set(home[0] + dx, home[1], home[2]);
      if (o.sp) o.sp.material.color.setRGB(1, 1 - 0.55 * k, 1 - 0.62 * k);
    },
    off: function () { if (!still) o.g.position.set(home[0], home[1], home[2]); if (o.sp) o.sp.material.color.setRGB(1, 1, 1); } });
}""")
x.rep("    if (TO) fxHurt(tracks, hit + 20, TO, TH, big || crit ? 0.2 : (B && !T ? 0.09 : 0.13));",
      "    if (TO) fxHurt(tracks, hit + 20, TO, TH, big || crit ? 0.2 : (B && !T ? 0.09 : 0.13), !!(T && res.tAlive && (pt1[0] !== pt[0] || pt1[2] !== pt[2])));      // v0.34(32): 밀려나는 부대는 제자리로 되돌리지 않는다")
x.save()
print('s6 ok')
