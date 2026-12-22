#!/usr/bin/env python3
"""v0.44(100) 역사의 갈림길 — 장면 그림의 문구.  python3 tools/hist44_prompt.py  → art/hist44/prompts.json
   화풍: 수묵 + 점 하나의 빛깔 + 여백. 사람은 작게, 뒷모습이나 먼 모습으로(게임의 초상과 얼굴이 어긋나지 않게)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = 'East Asian ink-brush painting, late Han dynasty of China (around AD 200). '
TAIL = (' Bold dry-brush strokes, layered gray ink wash, ink splatter, generous empty white paper around the scene and fading edges. Black ink and gray wash only, plus exactly one accent color (%s) on %s; everything else is black, gray and white. '
        'Any people are small and seen from behind or far away, faces not visible. Banners and scrolls are blank. No writing, no letters, no seals, no signature, no border, no frame.')
S = [
 ('coal',     'vermilion red', 'the blank war banners', 'Night before dawn on an open plain: eight lords in armor stand in a ring around a tall earthen altar with a bronze cauldron, swearing an oath, each with a tall war banner behind him, torch smoke drifting.'),
 ('luoyang',  'burnt orange', 'the flames and embers', 'A great palace city burns on the horizon at dusk; a long line of townspeople, ox carts and soldiers trudges away along a winter road toward distant mountains.'),
 ('lianhuan', 'crimson red', 'the long silk sleeves of the dancer', 'Moonlit garden pavilion: the silhouette of a dancing woman with long sleeves behind a thin gauze curtain, and in the foreground, in shadow, a tall warrior seen from behind gripping a halberd.'),
 ('xuzhou',   'vermilion red', 'the silk cord of the small wooden box', 'A dim old lord\'s bedchamber: a frail old man propped on a low bed holds out a small wooden seal box with both hands to a visitor who kneels with bowed head, seen from behind.'),
 ('xiandi',   'golden yellow', 'the worn canopy of the carriage', 'A small shabby imperial carriage with a torn canopy halted on a muddy ruined road among broken walls and withered grass; a line of armored riders has dismounted and kneels before it.'),
 ('qianli',   'deep green', 'the long robe of the rider', 'A lone rider in a long flowing robe, seen from behind, carrying a crescent-bladed polearm, escorts a single covered carriage toward a closed mountain pass gate at the end of a winding winter road.'),
 ('wuchao',   'burnt orange', 'the flames', 'Night raid on a grain depot: rows of thatched granaries and wooden palisades burst into fire, small dark riders gallop past throwing torches, thick smoke swallowing the moon.'),
 ('sangu',    'plum-blossom red', 'the blossoms on one plum tree by the gate', 'A thatched cottage among bamboo in quiet falling snow; three visitors in straw cloaks, seen from behind, stand waiting before the closed brushwood gate, their horses tethered beside a small bridge.'),
 ('chibi',    'burnt orange', 'the fire and its reflection on the water', 'Night on a vast river below dark cliffs: a fleet of tall war junks chained side by side burns from bow to stern in a strong wind, a few small fire boats drifting among them, sparks streaming across the sky.'),
 ('jingzhou', 'vermilion red', 'a single silk cord tying a rolled map', 'A riverside pavilion on a clear day: two envoys seen from behind sit across a low tea table with a rolled map between them, wide river and distant walled city beyond.'),
 ('xishu',    'vermilion red', 'one small pennant at the head of the column', 'A narrow wooden plank road clings to immense sheer cliffs above misty gorges; a tiny column of soldiers and pack horses winds along it toward distant peaks.'),
 ('fancheng', 'vermilion red', 'one small flag on the largest boat', 'A walled city stands drowned in flood water up to its battlements under heavy rain; soldiers crowd the wall tops while a line of war boats closes in across the brown swell.'),
 ('baiyi',    'warm lantern red', 'one paper lantern on the leading boat', 'A foggy night river: a file of plain merchant boats rowed by men in white hemp clothes slips toward a dark beacon tower on the bank; under the deck boards the edges of hidden spears.'),
 ('yiling',   'burnt orange', 'the line of fires', 'A long chain of army camps stretched through a wooded river gorge in midsummer catches fire one after another, seen from a high ridge at night, tiny soldiers fleeing.'),
 ('baidi',    'candle-flame orange', 'the flame of one candle', 'Dawn in a small riverside palace on a high rock: an old emperor lies on a sickbed behind a half-drawn curtain; a tall minister in a plain robe holding a feather fan kneels before him, seen from behind; wide river mist outside the window.'),
 ('nanman',   'parrot red', 'the feather plume of the chieftain', 'A southern jungle clearing with giant ferns and a war elephant in the mist: soldiers untie the ropes of a stout barbarian chieftain standing with folded arms before a commander\'s tent, all seen from behind.'),
 ('jieting',  'vermilion red', 'one flag on the hilltop', 'A bare steep hill with a small army camp on its top, completely surrounded at the foot by a dense dark ring of enemy troops and dust; a dry stream bed below.'),
 ('wuzhang',  'pale gold', 'a falling star', 'Cold autumn night over a plain of tents: a gaunt figure with a feather fan sits in a small wheeled chair, seen from behind, looking at the sky where a single star falls.'),
 ('changban', 'vermilion red', 'the tassel of the long spear', 'A lone burly horseman with a long serpent spear holds a wooden bridge over a river, seen from behind; across the water a huge army halts in its own dust, and behind the willows a few horses drag branches to raise dust.'),
 ('huangjin', 'ochre yellow', 'the cloth head wraps', 'A vast crowd of peasants with cloth head wraps and farm tools kneels on a misty plain before a tall wooden altar, on which a gaunt old Taoist healer leans on a staff, seen from behind and far away, incense smoke drifting over a sea of heads.'),
 ('palace',   'vermilion red', 'the lacquered doors of the gate', 'Night at the towering gate of an imperial palace: one general in a heavy court robe, seen from behind, climbs the wide stone stairs alone toward a half-open gate with darkness inside; shadows of hidden men along the walls, far torches and drifting smoke.'),
]
out = [{'k': k, 'prompt': HEAD + s + TAIL % (c, w)} for k, c, w, s in S]
json.dump(out, open(os.path.join(ROOT, 'art', 'hist44', 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), max(len(o['prompt']) for o in out))
