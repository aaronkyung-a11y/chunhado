# -*- coding: utf-8 -*-
"""v0.37 서비스 워커: 고친 시대 영상 네 편(190 · 207 · 221 · 234)은 이름이 그대로다 — 받아 둔 옛것을 한 번만 지운다(v0.36 의 dropStale 에 한 줄)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

w = F('pwa/sw.js')
w.rep("""var STALE = [['bgm35', BGM, ['bgm/duel.mp3']]];""",
      """var STALE = [['bgm35', BGM, ['bgm/duel.mp3']],
             ['vid37', VID, ['video/era_190.mp4', 'video/era_207.mp4', 'video/era_221.mp4', 'video/era_234.mp4']]];      // vid37 = 0.37 에서 장면을 고친 시대 영상 네 편""")
w.save()
print('s4 ok')
