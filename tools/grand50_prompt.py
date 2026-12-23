#!/usr/bin/env python3
"""v0.50(102 a) 큰 공사 · 하늘의 일 — 그림의 문구.  python3 tools/grand50_prompt.py → art/grand50/prompts.json   (화풍은 역사의 갈림길과 같다)"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = 'East Asian ink-brush painting, late Han dynasty of China (around AD 200). '
TAIL = (' Bold dry-brush strokes, layered gray ink wash, ink splatter, generous empty white paper around the scene and fading edges. Black ink and gray wash only, plus exactly one accent color (%s) on %s; everything else is black, gray and white. '
        'Any people are tiny and far away, faces not visible. Banners, signs and scrolls are blank. No writing, no letters, no seals, no signature, no border, no frame.')
S = [
 ('gp_canal',   '1:1', 'river blue', 'the water of the canal', 'A straight new irrigation canal with a stone sluice gate cuts through terraced fields toward a walled town, tiny laborers with baskets of earth on the banks.'),
 ('gp_market',  '1:1', 'lantern red', 'a few hanging paper lanterns', 'A wide busy market street inside a city gate: rows of awnings, carts and camels, tiny crowds, a tall market tower at the end.'),
 ('gp_store',   '1:1', 'grain gold', 'the grain spilling from one sack', 'A long row of huge raised granaries with thick tiled roofs and round grain silos, ox carts loaded with sacks waiting at the ramp.'),
 ('gp_wall',    '1:1', 'vermilion red', 'one banner on the gate tower', 'A massive double city wall with a high gate tower, corner towers and a deep moat, bamboo scaffolding on one side, seen from below.'),
 ('gp_school',  '1:1', 'pine green', 'the pine trees in the courtyard', 'A quiet academy courtyard: a large hall with open doors on a stone terrace, rows of tiny students seated on mats, tall old pine trees.'),
 ('gp_capital', '1:1', 'imperial gold', 'the roof ridges of the main palace', 'A grand imperial capital seen from high above: a vast symmetrical palace hall on tiered terraces, a broad avenue, twin gate towers, endless roofs fading in mist.'),
 ('sky_dry',    '3:2', 'dull orange', 'the sun', 'A severe drought: cracked dry fields like a tortoise shell stretch to the horizon under a huge pale sun, a withered tree, a broken water wheel over an empty ditch, one tiny farmer standing with a hoe.'),
 ('sky_loc',    '3:2', 'ochre yellow', 'the last standing ears of millet', 'A dark cloud of locusts pours over a millet field below distant mountains, the stalks stripped bare, tiny farmers waving cloths and beating gongs.'),
 ('sky_flood',  '3:2', 'muddy river blue', 'the flood water', 'A great river bursts its banks in heavy rain: brown swell surrounds the foot of a city wall and drowned rooftops and trees, tiny people carrying sandbags along a dike.'),
 ('sky_pla',    '3:2', 'pale herbal green', 'the smoke rising from one medicine pot', 'A silent army camp at dusk during a plague: closed tents, a deserted well, a covered cart, one large medicine pot smoking over a small fire.'),
 ('sky_good',   '3:2', 'harvest gold', 'the ripe grain', 'A bumper harvest: broad fields of ripe heavy grain waving in the wind before a walled town, tiny farmers with sheaves, ox carts piled high, birds in a clear sky.'),
]
os.makedirs(os.path.join(ROOT, 'art', 'grand50'), exist_ok=True)
json.dump({'requests': [{'index': i, 'params': {'model': 'auto', 'use_case': 'illustration', 'aspect_ratio': r, 'prompt': HEAD + s + TAIL % (c, w)}} for i, (k, r, c, w, s) in enumerate(S)], 'keys': [q[0] for q in S]}, open(os.path.join(ROOT, 'art', 'grand50', 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(S))
