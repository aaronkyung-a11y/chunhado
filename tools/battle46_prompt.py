#!/usr/bin/env python3
"""v0.46(99) 전투의 장면 — 큰 싸움과 함락 때 나오는 짧은 영상(4초, 세로 9:16)의 문구: 첫 장면 그림(key)과 영상(vid).  python3 tools/battle46_prompt.py → art/battle46/prompts.json
   법: 먹 바탕 + 점 하나의 빛깔(주홍) + 여백. 사람은 투구 쓴 병사뿐 — 얼굴이 드러나는 장수는 넣지 않는다(게임의 초상과 어긋나지 않게).
   이긴 쪽의 깃발과 망토만 주홍이다 — 게임에서는 그 빛깔을 세력의 색으로 돌려 쓴다(먹은 무채색이라 빛깔을 돌려도 그대로다). 불이 나오는 장면은 돌리지 않는다."""
import json, os
from vid33_prompt import style, motion, FIRE, NOGLYPH, RED, snd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROWD = " Late Han dynasty China, around AD 200. All people are anonymous armored soldiers in helmets, seen from behind, from the side or far away; no face is recognizable. The army with vermilion red blank banners and short vermilion capes is on the winning side; the other army is drawn only in black and gray ink."
S = [
 ('gate', '충차가 성문을 부순다',
  "Low-angle view before a colossal fortress gate under a tower: a heavy roofed battering ram on wheels, pushed by dozens of armored soldiers, smashes through the splintering wooden gate, planks and dust flying; soldiers with vermilion capes and blank vermilion pennants crowd the lower part of the picture.",
  "one shot. The battering ram surges forward, strikes, and the great gate bursts apart, splinters and dust exploding toward the camera; the vermilion-caped soldiers roar and rush through the broken gate; the camera pushes in after them.", 'a deep wooden boom, splintering timber, a roaring charge, war drums', 0),
 ('wall', '성벽 위에 깃발을 꽂는다',
  "View along the top of a high fortress wall at dawn: armored soldiers with short vermilion capes climb over the battlements from siege ladders, and one soldier seen from behind raises a tall blank vermilion banner against an empty pale sky; far below, a sea of ink spears.",
  "one shot. Soldiers swarm over the battlements, the standard bearer seen from behind swings the tall vermilion banner upright and it snaps open in the wind; the camera rises and circles to reveal the army cheering far below.", 'wind, a flapping banner, a huge cheer, war horns', 0),
 ('lost', '내 성이 무너진다',
  "A burning fortress tower at night seen from outside the wall: the tiled roof sags and breaks, flames in vermilion red ink climb the timbers under heavy black ink smoke, a torn banner in black ink falls from the wall; tiny defenders in ink flee along the battlements.",
  "one shot. The burning tower groans, its roof caves in and slides down the wall in a burst of sparks and smoke, the torn black banner falls toward the camera; hold on smoke filling the empty paper.", 'roaring fire, collapsing timber, distant screams, a slow deep drum', 1),
 ('cav', '기병이 꿰뚫는다',
  "Dynamic three-quarter view of a wedge of heavy cavalry at full gallop, lances lowered, blank vermilion pennants and capes streaming, crashing into a broken line of ink-black infantry; ink splatter flies from the hooves, dust as gray wash.",
  "one shot. The cavalry wedge thunders from the depth toward the camera, lances lowered, and smashes through the infantry line; men and shields are thrown aside, ink splashes across the paper; horses leap past the camera.", 'thundering hooves, a horse neighing, clashing steel, shouting', 0),
 ('foot', '창의 벽이 밀어붙인다',
  "Two dense infantry lines collide: on the near side a wall of shields and long spears with vermilion tassels and capes pushes forward, seen from slightly behind and above; on the far side the ink-black enemy line buckles and breaks.",
  "one shot. The spear wall steps forward in unison, spears thrust again, the enemy line buckles, breaks and turns to run; the vermilion-tasseled wall surges over the fallen shields; the camera cranes up over the breaking line.", 'marching steps, spears striking shields, shouted commands, war drums', 0),
 ('bow', '화살이 하늘을 덮는다',
  "Behind a long rank of archers with vermilion sashes, seen from behind, bows raised: hundreds of arrows with vermilion fletching rise into an enormous empty pale sky and arc down toward a distant ink army on the plain.",
  "one shot. The rank looses together; the camera follows the cloud of arrows up into the empty sky, tips over with them and dives down toward the distant ink army as the arrows rain onto raised shields.", 'hundreds of bowstrings, a rushing hiss of arrows, thuds on shields', 0),
 ('fire', '불이 진영을 삼킨다',
  "A sprawling army camp of tents and palisades at night swallowed by a wall of fire in vermilion red ink, wind driving the flames from left to right, black ink smoke; small ink silhouettes of soldiers and horses run before the fire.",
  "one shot. A gust of wind drives the wall of vermilion fire across the tents, palisades crash down, soldiers and horses flee toward the camera as silhouettes; sparks and smoke fill the paper.", 'roaring fire, wind, panicked horses, shouting', 1),
 ('ship', '누선이 들이받는다',
  "On a wide misty river a towering three-deck warship with blank vermilion banners rams the side of an ink-black warship, planks breaking, spray flying; smaller assault boats around them; the river drawn as pale gray wash with long brush lines.",
  "one shot. The tower ship plows through the waves and rams the black ship amidships; its hull cracks, it heels over and men leap into the water; spray bursts toward the camera, the vermilion banners whip in the wind.", 'crashing water, cracking hulls, shouting, war drums', 0),
 ('rout', '군사가 무너진다',
  "Aftermath of a lost battle at dusk: a wide empty plain with broken spears, fallen shields and one torn banner on a leaning pole, the only accent a vermilion rag of cloth on it; a riderless horse stands with lowered head; tiny soldiers limp away toward distant ink mountains; crows.",
  "one shot. Wind moves the torn vermilion cloth on the leaning pole; the riderless horse lifts its head and walks slowly away; crows rise; the last small soldiers fade into the mist; the camera slowly pulls back.", 'lonely wind, crows, a slow deep drum far away', 1),
]
def main():
    P = dict(key={}, vid={}, ko={}, fixed=[k for k, *_x, f in S if f])
    for k, ko, key, vid, sd, f in S:
        fire = FIRE if k in ('lost', 'fire') else ''
        P['ko'][k] = ko; P['key'][k] = key + CROWD + fire + NOGLYPH + ' ' + style(RED)
        P['vid'][k] = motion(RED, 4) + vid + fire + CROWD + NOGLYPH + snd(sd, False)
    d = os.path.join(ROOT, 'art', 'battle46'); os.makedirs(d, exist_ok=True)
    json.dump(P, open(os.path.join(d, 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(S), '장면')
if __name__ == '__main__': main()
