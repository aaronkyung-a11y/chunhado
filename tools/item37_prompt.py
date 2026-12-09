#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.37 보물 스물다섯 가지의 그림 — 문구.
   왜: (12-05 19:35) "보물도 그림이 있으면 좋겠다. 어울리는 그림체로.."
   그림체: 초상과 같다 — 먹과 잿빛 담채 + 포인트색 하나, 흰 종이 바탕. 사람 · 손 · 글자는 넣지 않는다(책은 글씨 없는 죽간 · 두루마리로).
   usage: item37_prompt.py keys | text <id> | reqs <out.json> [id…]"""
import sys, os, json
HEAD = 'A single object, illustrated as a dramatic East Asian ink-brush painting of the Three Kingdoms era of China (around AD 200): '
TAIL = (' Thick black brushwork, gray wash, dry-brush texture and a little ink splatter. Black ink and gray wash only, plus one accent color (%s) on %s; everything else is black, gray and white. '
        'The object fills most of the square picture, is centered, complete, and not cut off by the picture edge. '
        'The background is plain bright white paper everywhere. No people, no hands. No text, no letters, no written characters anywhere, no seal stamp, no border.')
#        id     이름            포인트색          어디에                       물건
ROWS = [
    ('w01', '방천화극',     'crimson red',   'the silk tassel',           'a great ji halberd lying diagonally — a long polearm with a straight spear point and one crescent-moon side blade joined to the shaft by two short bars, a silk tassel tied just below the head.'),
    ('w02', '청룡언월도',   'forest green',  'the tassel and the dragon engraving', 'a heavy crescent-blade glaive (guandao) lying diagonally — a long pole with one broad, curved, single-edged blade whose back has a small hook, a coiling dragon engraved along the blade, and a tassel at the neck.'),
    ('w03', '장팔사모',     'rust orange',   'the tassel',                'a very long serpent spear lying diagonally — its long blade waves from side to side like a crawling snake and ends in a small forked tip; a tassel hangs below the blade.'),
    ('w04', '자웅일대검',   'teal blue',     'the two pommel tassels',    'a matching pair of straight double-edged swords (jian), unsheathed and crossed over each other like an X, each with a tassel on its pommel.'),
    ('w05', '의천검',       'purple',        'the lacquered scabbard',    'one splendid straight double-edged sword (jian) with an ornate guard, drawn halfway out of its lacquered scabbard, lying diagonally.'),
    ('w06', '청강검',       'deep blue',     'the cord wound on the grip', 'one slender, razor-sharp straight double-edged sword (jian), unsheathed, lying diagonally next to its plain scabbard.'),
    ('w07', '고정도',       'crimson red',   'the cloth tied to the ring pommel', 'one ancient single-edged straight saber with a large ring pommel (a Han ring-pommel dao), its blade broad and heavy, lying diagonally.'),
    ('w08', '쌍철극',       'rust orange',   'the cords on the two grips', 'a pair of short, heavy, one-handed iron halberds crossed like an X — each has a short thick shaft, a spear point and one crescent side blade.'),
    ('w09', '철척사모',     'forest green',  'the tassel',                'a long, heavy spear with a thick iron spine running down the middle of its broad leaf-shaped blade, lying diagonally, a tassel below the blade.'),
    ('w10', '대부',         'crimson red',   'the ribbon on the haft',    'a great long-hafted battle axe lying diagonally — a broad crescent axe blade on a long wooden haft, a ribbon tied below the head.'),
    ('w11', '삼첨도',       'purple',        'the tassel',                'a three-pointed blade polearm lying diagonally — a long pole topped with a broad double-edged blade that ends in three sharp points, the middle point longest; a tassel at the neck.'),
    ('w12', '유성추',       'rust orange',   'the cord wrapped around the grip',      'an antique museum piece — a round, faceted iron weight about the size of a melon, attached to a long iron chain that lies in loose coils on the ground, with a short wooden grip wrapped in cord at the other end of the chain.'),      # 처음 문구(a heavy spiked iron ball …)는 안전 검사에 걸렸다
    ('h01', '적토',         'deep rust red', "the horse's whole coat",    'a magnificent, powerful war horse rearing up on its hind legs, with no rider — mane and tail flying, nostrils flared, a plain saddle and bridle.'),
    ('h02', '적로',         'teal blue',     'the saddle cloth',          'a strong war horse with no rider leaping over a mountain stream — it has a white blaze running down its face from the forehead to the mouth, and a plain saddle.'),
    ('h03', '절영',         'deep blue',     'the saddle cloth',          'a lean black horse with no rider at a flat-out gallop, seen from the side, all four hooves off the ground, long streaks of dry brush behind it showing its speed; a plain saddle.'),
    ('h04', '대완마',       'ochre yellow',  'the saddle cloth',          'a tall, elegant horse of the western regions with no rider, standing proudly in profile — a long arched neck, slender legs, a small head, a plain saddle.'),
    ('b01', '맹덕신서',     'purple',        'the cords',                 'a military treatise as bamboo-slip scrolls — three rolled bundles of bamboo slips tied with cord, stacked, the top one partly unrolled; every slip is blank.'),
    ('b02', '손자병법',     'crimson red',   'the cord',                  'an ancient bamboo-slip scroll, half unrolled on a low wooden desk and held by a cord; every slip is blank bare bamboo.'),
    ('b03', '태평요술',     'ochre yellow',  'the paper talisman strips', 'three old thread-bound volumes stacked crookedly, with blank paper talisman strips fluttering around them and thin incense smoke curling up; all the paper is blank.'),
    ('b04', '병법이십사편', 'teal blue',     'the silk ties of the scrolls', 'an open wooden chest holding many rolled silk scrolls, its lid leaning ajar, and a white feather fan resting against it.'),
    ('b05', '춘추좌씨전',   'forest green',  'the cloth book wrapper',    'a thick thread-bound book lying open on a low desk beside a small lit oil lamp; the open pages are blank.'),
    ('b06', '둔갑천서',     'deep blue',     'the scroll rollers',        'a mysterious scroll floating in the air, half unrolled, with swirling mist and clouds around it; the scroll is blank.'),
    ('b07', '육도삼략',     'rust orange',   'the cords',                 'two bundles of rolled bamboo-slip scrolls tied with cord, lying side by side, with a small jade ring pendant placed on top; the slips are blank.'),
    ('b08', '전국책',       'purple',        'the edge of the silk scroll', 'a long silk scroll unrolled across a low desk, with a writing brush laid on a brush rest and an inkstone beside it; the scroll is blank.'),
    ('s01', '옥새',         'jade green',    'the jade of the seal',      'an imperial seal carved from one block of jade — a square base with a knob of coiled dragons on top, one corner of the base mended with a plain metal patch — resting on a folded cloth.'),
]
BY = {r[0]: r for r in ROWS}
def text(k):
    _, _, acc, where, obj = BY[k]
    return HEAD + obj + TAIL % (acc, where)
def req(i, k): return {"index": i, "params": {"model": "gpt_image_2_6", "aspect_ratio": "1:1", "resolution": "1k", "quality": "high", "prompt": text(k)}}
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'keys'
    if cmd == 'keys': print(' '.join(r[0] for r in ROWS))
    elif cmd == 'text': print(text(sys.argv[2]))
    elif cmd == 'reqs':
        ks = sys.argv[3:] or [r[0] for r in ROWS]
        json.dump({"requests": [req(i, k) for i, k in enumerate(ks)]}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(ks), 'requests ->', sys.argv[2])
