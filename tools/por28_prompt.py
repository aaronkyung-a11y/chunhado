#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.28 다시 그리는 초상 8장의 문구.
   왜: (11-26 20:36) "감녕 그림이 이상하다. 팔 위치도 이상해" · (11-27 08:26) "장훈 손 그림이.약간 이상하다" · (11-28 01:51) "봉기 초상화도 어깨가 좀 이상해. 관평도 팔이 떨어져나온거 같아."
       (11-28 08:44) "공손찬의 사진에서 말이 너무 작아" · (11-28 10:53) "마휴 초상화도 손이 잘못되었다." + 손 · 팔 검수에서 나온 공용 초상 둘(gf310 · gm409 — 손가락 수).
   하는 법: 지금 그림(색을 고친 것 — art/ref28/<key>.jpg)을 참조로 주고(얼굴 · 나이 · 수염 · 머리 · 복식 · 포인트색을 그대로), 흠이 있던 곳을 문구로 못박아 다시 그린다.
            (12-02 00:55 — 영상을 두고 한 말이지만 초상에도 같다) "각 캐릭터는 원래 캐릭터 일러스트의 캐릭터를 그대로 보존할 수 있도록 할 것"
   색: 먹과 잿빛 담채 + 포인트색 하나. 살은 흰 종이에 옅은 먹 음영(살빛 없음) — 0.28 의 색 보정과 같은 기준을 문구에도 적는다.
   usage: por28_prompt.py keys | text <key> | reqs <out.json> [key…]      (참조 그림의 번호는 art/por28_refs.tsv)"""
import sys, os, json
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
HEAD = ('Image 1 = this character. Keep his face, age, facial hair, hairstyle, headgear, costume and his single accent color exactly as in Image 1, '
        'and keep the same ink-brush painting style. Redraw him with correct, natural anatomy: ')
HEAD_F = HEAD.replace('Keep his face, age, facial hair, hairstyle', 'Keep her face, age, hairstyle').replace('his single accent', 'her single accent').replace('Redraw him', 'Redraw her')
TAIL = (' A dramatic East Asian ink-brush illustration of the Three Kingdoms era of China (around AD 200). Thick black brushwork, gray wash, dry-brush, ink splatter. '
        'Black ink and gray wash only, plus one accent color (%s) on cloth. The skin is bare white paper with light gray ink shading; the whole picture is black, gray and white apart from the one accent color. '
        'Every hand has exactly five fingers, clearly drawn. Arms join the body naturally at the shoulders, with elbows and wrists in the right places. '
        'Vertical picture; the whole head and face clearly visible and not cut off by the picture edge; the figure fades into dry brush at the bottom. '
        'The background is plain bright white paper everywhere. No text, seal or border.')
#          key          포인트색          성별   장면(흠이 있던 곳을 못박는다)
ROWS = [
    ('ganning',    'crimson red',   'm', 'Gan Ning, the bell-wearing river raider turned general, stands in a wide, low fighting stance before a night raid, seen from the front at a three-quarter angle. '
                                       'His right hand grips a saber that rests on his right shoulder; his left hand is planted on his left hip. Both arms are fully visible from shoulder to hand, bent naturally at the elbows, '
                                       'and both legs are clearly separated and planted on the ground. A string of small bells hangs at his waist and a feather is tucked in his hair. He grins recklessly, head turned slightly over his left shoulder.'),
    ('ganning_b',  'crimson red',   'm', 'Gan Ning, the bell-wearing river raider turned general, strides forward out of the picture toward the viewer, full of swagger. '
                                       'His right arm swings a saber down at his side, the blade pointing to the ground; his left arm is raised with the fist at chest height, holding a string of small bells that also hangs to his waist. '
                                       'Both arms are fully visible from shoulder to hand with clear elbows, his two legs are clearly separated in mid-stride, and his body proportions are natural. A feather is tucked in his hair. He grins recklessly.'),
    ('fengji',     'crimson red',   'm', 'Feng Ji, a scheming adviser, half hides his mouth behind one raised wide sleeve as he whispers, his eyes sliding to the side. '
                                       'His shoulders are level, of natural width, and both clearly sit under the robe at the same height; the raised arm bends naturally at the elbow so that the sleeve hangs down from the forearm; '
                                       'the other arm rests relaxed in front of his waist. Head, neck and shoulders are in natural proportion. Expression: a scheming smirk.'),
    ('guanping',   'forest green',  'm', 'Young Guan Ping stands on guard, body half turned. His left hand is raised to his brow to shade his eyes; his right arm hangs naturally at his side, the right hand holding a saber low with the blade pointing down. '
                                       'Both arms are clearly connected to the shoulders and are the same size and length, in proportion with his body; the right forearm and hand are not enlarged and do not float away from the body. Expression: earnest and vigilant.'),
    ('gongsunzan', 'teal blue',     'm', 'Gongsun Zan, lord of the white-horse cavalry, rides a large, powerful white war horse, seen in profile, spear raised in his right hand, cloak flying. '
                                       'The horse is correctly proportioned to the rider and much bigger than him: its head is as long as his torso, its neck is long and thick, its chest is broad, and his leg reaches only to the horse\'s belly. '
                                       'The horse\'s head, neck, chest and forelegs fill the lower two thirds of the picture, drawn in pale ink outline and wash; his left hand holds the reins. Expression: fierce pride.'),
    ('zhangxun',   'purple',        'm', 'Zhang Xun, a youthful grand general of about twenty-five with long sideburns, in ornate armor, mounted on a rearing horse, seen from the side facing right, camera slightly above. '
                                       'His right hand is raised and firmly grips a short command baton: the four fingers wrap around the baton and the thumb closes over them. His left hand holds the reins in a closed fist. '
                                       'Both hands are the right size for his arms and are carefully and clearly drawn.'),
    ('maxiu',      'rust orange',   'm', 'Ma Xiu, a young frontier cavalryman, stands and draws a recurve bow at full draw, aiming to the right, seen at a three-quarter angle. '
                                       'His left arm is stretched straight toward the target and his left hand grips the bow at its middle. The bowstring runs in two straight lines from the two tips of the bow back to the fingers of his right hand, which is drawn back to his cheek; '
                                       'the fingers of the right hand hook the string and hold the nock of the arrow, and the arrow shaft rests on his left hand. The string, the arrow and both hands are clearly visible and connected.'),
    ('gf310',      'violet purple', 'f', 'A keen young woman strategist in her mid twenties, with sharp phoenix eyes and side-swept hair with a flower pin, in a robe with a veil pushed back, releases a carrier pigeon from her two raised hands; the bird has just left her open palms. '
                                       'Her two hands are slender and natural, each with one thumb and four fingers. Expression: calm and calculating.'),
    ('gm409',      'deep blue',     'm', 'An upright young civil official in his late twenties, lean, with hollow cheeks and narrow eyes, in an official\'s robe and hat, reads a petition held at arm\'s length with a slight frown. '
                                       'He holds the sheet of paper with both hands at its two side edges: each thumb lies on the front of the paper and the four fingers of each hand are behind it. Expression: shrewd and attentive.'),
]
BY = {r[0]: r for r in ROWS}
def text(k):
    _, acc, sex, scene = BY[k]
    return (HEAD_F if sex == 'f' else HEAD) + scene + TAIL % acc
def refs():
    d = {}
    for ln in list(open(os.path.join(ROOT, 'art/por28_refs.tsv'), encoding='utf-8'))[1:]:
        q = ln.rstrip('\n').split('\t')
        if len(q) >= 2: d[q[0]] = q[1]
    return d
def req(i, k):
    return {"index": i, "params": {"model": "gpt_image_2_6", "aspect_ratio": "3:4", "resolution": "1k", "quality": "high", "medias": [{"role": "image_references", "value": refs()[k.split('_')[0]]}], "prompt": text(k)}}
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'keys'
    if cmd == 'keys': print(' '.join(r[0] for r in ROWS))
    elif cmd == 'text': print(text(sys.argv[2]))
    elif cmd == 'reqs':
        ks = sys.argv[3:] or [r[0] for r in ROWS]
        json.dump({"requests": [req(i, k) for i, k in enumerate(ks)]}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(ks), 'requests')
