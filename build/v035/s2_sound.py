# -*- coding: utf-8 -*-
"""v0.35 소리 — (42) 화살이 맞는 소리 · (37) 벽력거의 소리: art/sfx35/ 의 다섯 소리(tools/make_audio_v035.py 가 만든 mp3)를 src/sfxdata.js 에 싣고, 소리표를 바꾼다.
   (40) 일기토 곡은 bgm/duel.mp3 을 바꾼다(build/v035/apply.sh 가 art/sfx35/duel.mp3 을 옮긴다 — 예전 곡은 bgm_old/duel.v033.mp3)."""
import sys, os, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F, REAL

NAMES = ('arrowhit2', 'arrowland2', 'stonehit', 'stonewall', 'trebfire')
x = F('src/sfxdata.js')
assert x.s.rstrip().endswith('"\n};') and 'arrowhit2' not in x.s
add = ''.join(',\n  %s: "%s"' % (n, base64.b64encode(open(os.path.join(REAL, 'art', 'sfx35', n + '.mp3'), 'rb').read()).decode()) for n in NAMES)
i = x.s.rstrip().rfind('"\n};')
x.s = x.s[:i] + '"' + add + '\n};\n'
x.rep("/* 효과음: ", "/* v0.35: 화살이 맞는 소리 arrowhit2 · arrowland2, 벽력거 stonehit · stonewall · trebfire(Higgsfield mirelo_text_to_audio → tools/make_audio_v035.py) 를 더했다.\n   효과음: ")
x.save()

g = F('src/ui3d.js')
g.rep("  arrowhit: { s: [['thock', 0.75, 0.1]], gap: 70, syn: 'hit' },                                   // 화살 한 차례가 박힌다(v0.12 — 전에는 thud)",
      "  arrowhit: { s: [['arrowhit2', 0.8, 0.06]], gap: 90, syn: 'hit' },                              // 화살 여러 대가 방패 · 갑옷 · 땅에 박힌다 + 짧은 신음(v0.35 — 0.12 ~ 0.34: 나무를 두드리는 thock)")
g.rep("  arrowbig: { s: [['arrowland', 0.95, 0.05]], gap: 120, syn: 'big' },                            // 쏘는 전법 · 크게 맞음: 후두둑",
      "  arrowbig: { s: [['arrowland2', 0.9, 0.05]], gap: 140, syn: 'big' },                            // 쏘는 전법 · 크게 맞음: 살 무리가 쏟아져 박힌다(v0.35)")
g.rep("  arrowgreat: { s: [['arrowland', 1.0, 0.04], ['thock', 0.6, 0.04, 0.12], ['gong', 0.3, 0, 0.1]], gap: 200, syn: 'big' },",
      "  arrowgreat: { s: [['arrowland2', 1.0, 0.04], ['arrowhit2', 0.5, 0.04, 0.18], ['gong', 0.3, 0, 0.1]], gap: 200, syn: 'big' },")
g.rep("  arrowfail: { s: [['thock', 0.4, 0.14], ['thock', 0.3, 0.14, 0.11]], gap: 120, syn: 'fail' },      // 빗나간 살 몇 대",
      "  arrowfail: { s: [['thock', 0.32, 0.14], ['thock', 0.24, 0.14, 0.11]], gap: 120, syn: 'fail' },      // 빗나간 살 몇 대(땅에 박히는 소리 — 작게)\n"
      "  trebfire: { s: [['trebfire', 1.0, 0.05]], gap: 200, syn: 'step' },                              // v0.35(37): 벽력거를 쏜다\n"
      "  stonehit: { s: [['stonehit', 1.0, 0.04]], gap: 200, syn: 'big' },                               // 큰 돌이 부대 곁에 떨어진다\n"
      "  stonewall: { s: [['stonewall', 0.95, 0.04]], gap: 200, syn: 'big' },                            // 큰 돌이 성벽 · 망루에 맞는다")
g.save()
print('s2 ok')
