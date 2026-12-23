#!/usr/bin/env python3
"""v0.51(102 b) 이민족 — 그림의 문구.  python3 tools/tribe51_prompt.py → art/tribe51/prompts.json   (화풍은 역사의 갈림길과 같다. 사람은 작게 · 뒷모습으로)"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = 'East Asian ink-brush painting, late Han dynasty of China (around AD 200). '
TAIL = (' Bold dry-brush strokes, layered gray ink wash, ink splatter, generous empty white paper around the scene and fading edges. Black ink and gray wash only, plus exactly one accent color (%s) on %s; everything else is black, gray and white. '
        'Any people are small and seen from behind or far away, faces not visible. Banners and scrolls are blank. No writing, no letters, no seals, no signature, no border, no frame.')
S = [
 ('tr_nan',   '1:1', 'parrot green', 'the feather plumes on the poles', 'A stockade village of stilt houses deep in a southern jungle, giant ferns and vines, a war elephant standing in mist by a river.'),
 ('tr_qiang', '1:1', 'brick red', 'the wool blankets on the horses', 'A highland camp of black felt tents on a windy western plateau, a row of iron-plated war wagons chained together, shaggy horses, snowy ridges behind.'),
 ('tr_huan',  '1:1', 'ochre yellow', 'one tall horsetail standard', 'A steppe camp of round felt yurts on a wide northern grassland, a herd of horses running past, riders with bows small in the distance, huge sky.'),
 ('tr_yue',   '1:1', 'moss green', 'the bamboo grove', 'A hidden mountain hamlet of thatched huts on steep terraces in the misty hills of the south-east, a rope bridge over a gorge, bamboo groves.'),
 ('tr_raid',  '3:2', 'burnt orange', 'the burning haystacks', 'A border raid at dawn: a swarm of tribal horsemen with bows pours down from the hills across harvested fields toward a walled border town, haystacks burning, a beacon tower smoking.'),
 ('tr_war',   '3:2', 'vermilion red', 'one banner of the marching army', 'Two forces face each other across a misty mountain valley: a disciplined column of soldiers with spears in the foreground seen from behind, and a loose crowd of tribal warriors on the opposite slope.'),
 ('tr_king',  '3:2', 'rope red', 'the rope around the captive', 'Before a commander\'s tent, a stout tribal chieftain in furs and feathers kneels bound with rope, seen from behind, two guards with spears beside him, an empty folding seat under a canopy in front.'),
]
os.makedirs(os.path.join(ROOT, 'art', 'tribe51'), exist_ok=True)
json.dump({'requests': [{'index': i, 'params': {'model': 'auto', 'use_case': 'illustration', 'aspect_ratio': r, 'prompt': HEAD + s + TAIL % (c, w)}} for i, (k, r, c, w, s) in enumerate(S)], 'keys': [q[0] for q in S]}, open(os.path.join(ROOT, 'art', 'tribe51', 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(S))
