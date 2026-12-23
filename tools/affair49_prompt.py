#!/usr/bin/env python3
"""v0.49(101 c) 무장 사이의 일 — 배경 그림의 문구.  python3 tools/affair49_prompt.py → art/affair49/prompts.json
   사람은 그리지 않는다(게임의 초상 둘을 그 위에 얹는다). 화풍은 역사의 갈림길과 같다."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = 'East Asian ink-brush painting, late Han dynasty of China (around AD 200). '
TAIL = (' Bold dry-brush strokes, layered gray ink wash, ink splatter, generous empty white paper around the scene and fading edges; the lower third stays pale and nearly empty. Black ink and gray wash only, plus exactly one accent color (%s) on %s; everything else is black, gray and white. '
        'No people anywhere. Banners, scrolls and papers are blank. No writing, no letters, no seals, no signature, no border, no frame.')
S = [
 ('af_rec',   'plum-blossom red', 'a few blossoms on one branch', 'A lonely thatched cottage behind a brushwood fence at the end of a mountain path in morning mist, its gate slightly open, bamboo leaning over the roof.'),
 ('af_feud',  'vermilion red', 'the tassels of two swords', 'Inside a dim army tent: a low table with two wine cups, one tipped over and spilled, and two sheathed swords lying across each other between them, cold light from the tent flap.'),
 ('af_let',   'candle-flame orange', 'the flame of one small oil lamp', 'Night at a low writing table by an open round window: an unfolded blank letter, a brush resting on an inkstone, a small oil lamp, and beyond the window a wide river with one distant boat.'),
 ('af_wine',  'ember orange', 'the camp fire', 'Night in a barracks yard: large round wine jars and scattered cups around a low camp fire, spears stacked against a rack, the moon over the palisade.'),
 ('af_teach', 'candle-flame orange', 'the flame of one lamp', 'A quiet study before dawn: tall shelves of rolled bamboo slips, a low table with an open blank bamboo scroll, two empty seat cushions facing each other, one lamp burning.'),
]
os.makedirs(os.path.join(ROOT, 'art', 'affair49'), exist_ok=True)
json.dump({'requests': [{'index': i, 'params': {'model': 'auto', 'use_case': 'illustration', 'aspect_ratio': '3:2', 'prompt': HEAD + s + TAIL % (c, w)}} for i, (k, c, w, s) in enumerate(S)], 'keys': [q[0] for q in S]}, open(os.path.join(ROOT, 'art', 'affair49', 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(S))
