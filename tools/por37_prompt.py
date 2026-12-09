#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.37 신무장(내가 만드는 무장)의 초상 서른 장 — 문구.
   왜: (12-03 14:35) "신무장을 만들 수 있게 하자" → (14:42) "지금 태어나는 아이들 초상화는 어떻게 하고 있지?" → (내가 낸 안에 대한 답) "b" — 신무장의 초상은 새로 그린 서른 장쯤에서 고른다
   지킬 것(README 의 v0.25 · 0.26 칸): 자세 · 시점 · 크기를 사람마다 다르게(11-25 "초상화 포즈가 너무 비슷하네") · 살은 흰 종이에 옅은 먹(0.28) · 손가락 다섯 · 포인트색 하나 · 글자 없음.
   남 스무 장(n37m01 ~ 20) · 여 열 장(n37f01 ~ 10). 특정한 역사 인물이 아니다.
   usage: por37_prompt.py keys | text <key> | reqs <out.json> [key…] | table"""
import sys, os, json
A = "A dramatic East Asian ink-brush illustration of a %s of the Three Kingdoms era of China (around AD 200) — an invented character, not a known historical figure. Subject: "
B = (" Follow the pose and camera description exactly; do not fall back to a centered, front-facing hero pose. "
     "Thick black brushwork, gray wash, dry-brush, ink splatter. Black ink and gray wash only, plus one accent color (%s) on cloth. The skin is bare white paper with light gray ink shading; the whole picture is black, gray and white apart from the one accent color. "
     "Every hand has exactly five fingers, clearly drawn; arms join the body naturally at the shoulders. "
     "Vertical picture; %s whole head and face clearly visible and not cut off by the picture edge; the figure fades into dry brush at the bottom. "
     "The entire background is bright, empty, pure white paper, exactly like a traditional ink portrait on white paper. No text, seal or border.")
VIEW = {'3qL': "Three-quarter view: the body angled toward the left edge of the picture, face turned partly toward the viewer.",
        '3qR': "Three-quarter view: the body angled toward the right edge of the picture, face turned partly toward the viewer.",
        'sideL': "Side view: facing the left edge of the picture, seen almost in profile (the far eye just visible).",
        'sideR': "Side view: facing the right edge of the picture, seen almost in profile (the far eye just visible).",
        'back': "Over-the-shoulder view: turned away from the viewer and glancing back over the shoulder, so that the face is clearly visible.",
        'front': "Frontal view, squarely facing the viewer."}
CAM = {'eye': "Camera at eye level.", 'low': "Camera low, looking up.", 'high': "Camera high above, looking down; the face tilted up toward the viewer."}
FRAME = {'bust': "Close-up: head and shoulders only; the face large, about one third of the picture height.",
         'half': "Half-length figure, from the waist up, large in the frame.",
         'knee': "Three-quarter-length figure, from the knees up, filling the picture height.",
         'full': "Full-length figure from head to feet, filling the picture height, with blank white paper at the sides; the head about one sixth of the picture height."}
ACC = ['crimson red', 'teal blue', 'forest green', 'purple', 'rust orange', 'deep blue', 'ochre yellow']
#        key       성  방향      시점    크기     누구 · 무엇을 하고 있나
ROWS = [
    ('n37m01', 'm', '3qL',   'low',  'knee', 'a towering spearman general in his forties with a full black beard, in lamellar armor, standing firm with his long spear planted upright beside him, one hand on the shaft, the other fist on his hip. Expression: steady and proud.'),
    ('n37m02', 'm', 'sideR', 'eye',  'half', 'a clean-shaven young cavalry scout in his early twenties, light leather armor, a bow slung across his back, one hand raised to shade his eyes as he looks into the distance. Expression: alert and eager.'),
    ('n37m03', 'm', 'front', 'eye',  'bust', 'a scarred veteran of about fifty with a short gray beard and a deep scar across one cheek, an old dented helmet under his arm, laughing broadly with his head thrown slightly back.'),
    ('n37m04', 'm', 'back',  'eye',  'knee', 'a lean swordsman of about thirty with a thin mustache, a long travelling cloak over light armor, his right hand resting on the hilt of the sword at his waist. Expression: a cold, measuring stare.'),
    ('n37m05', 'm', '3qR',   'low',  'half', 'a burly, broad-faced axeman in his thirties with thick eyebrows and a short beard, a heavy long-hafted axe resting on his right shoulder and held by his right hand, his left fist clenched at his side. Expression: a wide, fearless grin.'),
    ('n37m06', 'm', 'sideL', 'eye',  'full', 'a mounted lancer in scale armor on a galloping horse, leaning forward in the saddle, his lance levelled in his right hand and the reins in his left; about thirty-five, square-jawed and stubbled. Expression: fierce concentration.'),
    ('n37m07', 'm', '3qL',   'eye',  'knee', 'a hollow-cheeked, narrow-eyed archer of about forty, kneeling on one knee and drawing a recurve bow at full draw: the left hand grips the bow, the right hand draws the string back to his cheek, an arrow on the string. Expression: calm and intent.'),
    ('n37m08', 'm', '3qR',   'high', 'half', 'a weather-beaten river-fleet officer in his thirties, a headband tied over wind-blown hair, standing at the prow of a boat with one foot on the rail and one hand gripping a rope. Expression: a confident squint into the wind.'),
    ('n37m09', 'm', 'front', 'low',  'half', 'a stern palace guard captain of about forty-five with a long thin beard, in heavy armor and a helmet with a plume, both hands resting one over the other on the pommel of a long sword set point-down before him.'),
    ('n37m10', 'm', 'sideR', 'eye',  'bust', 'a wild frontier horseman in his late twenties with long sideburns and loose hair, a thick fur collar on his coat and a bone-handled knife at his belt, glancing sideways. Expression: a sly half-smile.'),
    ('n37m11', 'm', '3qL',   'high', 'half', 'a calm strategist of about thirty-five in a plain scholar\'s robe and cloth cap, seated on a mat and holding a map scroll open with both hands, looking up from it. Expression: thoughtful, faintly amused.'),
    ('n37m12', 'm', 'sideL', 'eye',  'half', 'an elderly minister in his sixties with a long white beard and deep wrinkles, in a formal court robe and tall official hat, holding a narrow ceremonial tablet upright before his chest with both hands. Expression: grave dignity.'),
    ('n37m13', 'm', '3qR',   'eye',  'bust', 'a sharp-eyed young clerk of about twenty-five, clean-shaven, with a writing brush tucked behind one ear, holding a bundle of blank bamboo tally slips in one hand. Expression: quick and shrewd.'),
    ('n37m14', 'm', 'back',  'eye',  'full', 'a wandering scholar of about forty with a wispy beard, a wide bamboo hat hanging on his back and a cloth bundle of books over one shoulder, walking away along a path with a staff in his hand. Expression: serene.'),
    ('n37m15', 'm', '3qL',   'eye',  'knee', 'a courteous envoy in his thirties with a neat short beard, in a travelling robe, bowing slightly from the waist and offering a rolled, sealed letter held flat on both open palms. Expression: polite, unreadable.'),
    ('n37m16', 'm', 'sideR', 'high', 'half', 'a hermit of about fifty with a long loose beard and unbound hair, seated cross-legged and playing a seven-string zither that lies across his knees, both hands on the strings, eyes half closed.'),
    ('n37m17', 'm', '3qR',   'low',  'knee', 'a handsome nobleman of about twenty, smooth-faced, wearing a breastplate over an embroidered robe, a jewelled sword at his waist, one hand raised to adjust the cord of his hair ornament. Expression: bright self-confidence.'),
    ('n37m18', 'm', 'front', 'eye',  'half', 'a round-faced, stocky quartermaster of about thirty-five with a thin mustache, a ring of keys at his belt, hugging a bundle of blank bamboo-slip ledgers to his chest with one arm and scratching his temple with the other hand. Expression: harried but good-natured.'),
    ('n37m19', 'm', '3qL',   'eye',  'bust', 'a stern magistrate of about forty-five with heavy eyebrows and a trimmed black beard, in a dark official robe and cap, chin slightly lowered, looking straight out from under his brows. Expression: severe.'),
    ('n37m20', 'm', 'sideL', 'low',  'knee', 'a former bandit chief turned officer, about thirty-five, shaggy-haired with a rough headband and stubble, a broad saber stuck through his sash, arms crossed over his chest. Expression: a crooked, challenging grin.'),
    ('n37f01', 'f', '3qR',   'eye',  'knee', 'a woman general of about thirty in light lamellar armor, her hair tied high in a topknot with a ribbon, holding a spear upright in her right hand, her left hand resting on her sword belt. Expression: composed and commanding.'),
    ('n37f02', 'f', 'sideL', 'eye',  'full', 'a young woman horse-archer in her early twenties on a galloping horse, twisted in the saddle to draw her bow toward the left: the left hand grips the bow, the right hand draws the string to her cheek. Expression: fierce joy.'),
    ('n37f03', 'f', 'front', 'low',  'half', 'a swordswoman in her late twenties with a braid over one shoulder, in a fitted fighting jacket with arm guards, holding two short swords crossed low in front of her. Expression: a cool, level gaze.'),
    ('n37f04', 'f', '3qL',   'eye',  'bust', 'a warrior woman of the southern hill tribes in her twenties, feathers and bone pins in her hair, a fur mantle on her shoulders, a string of beads at her neck. Expression: bold and laughing.'),
    ('n37f05', 'f', 'back',  'eye',  'knee', 'a veteran woman commander of about fifty with streaks of gray in her bound hair, a heavy cloak over armor, a short command baton held in one hand. Expression: hard-eyed and unhurried.'),
    ('n37f06', 'f', '3qR',   'high', 'half', 'a composed woman strategist in her thirties in a layered robe, hair pinned up simply, seated at a low desk with a blank scroll unrolled before her, one finger resting on it, looking up. Expression: calm and calculating.'),
    ('n37f07', 'f', 'sideR', 'eye',  'half', 'a noble lady official of about forty with elaborate hairpins and a tall coiffure, in a wide-sleeved court robe, holding a round silk fan before her chest. Expression: a faint, knowing smile.'),
    ('n37f08', 'f', '3qL',   'eye',  'half', 'a young woman scholar of about twenty with ink on her fingertips, sleeves tied back with a cord, writing with a brush held upright in her right hand on a blank sheet, her left hand holding the sleeve. Expression: absorbed.'),
    ('n37f09', 'f', 'front', 'eye',  'knee', 'a healer woman in her thirties in plain working clothes with a headscarf, a wicker basket of herbs on her arm, holding up a sprig of a medicinal plant to look at it. Expression: gentle and attentive.'),
    ('n37f10', 'f', 'sideL', 'high', 'bust', 'a woman musician and go-between of about twenty-five with long loose hair and a single flower pin, a bamboo flute held just below her lips in both hands, eyes lowered. Expression: quiet melancholy.'),
]
BY = {r[0]: r for r in ROWS}
def acc(k): return ACC[[r[0] for r in ROWS].index(k) % len(ACC)]
def text(k):
    _, sex, view, cam, frame, scene = BY[k]
    return (A % ('man' if sex == 'm' else 'woman')) + scene + ' ' + VIEW[view] + ' ' + CAM[cam] + ' ' + FRAME[frame] + B % (acc(k), 'his' if sex == 'm' else 'her')
def req(i, k): return {"index": i, "params": {"model": "gpt_image_2_6", "aspect_ratio": "3:4", "resolution": "1k", "quality": "high", "prompt": text(k)}}
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'keys'
    if cmd == 'keys': print(' '.join(r[0] for r in ROWS))
    elif cmd == 'text': print(text(sys.argv[2]))
    elif cmd == 'table':
        for r in ROWS: print('\t'.join([r[0], r[1], r[2], r[3], r[4], acc(r[0])]))
    elif cmd == 'reqs':
        ks = sys.argv[3:] or [r[0] for r in ROWS]
        json.dump({"requests": [req(i, k) for i, k in enumerate(ks)]}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(ks), 'requests ->', sys.argv[2])
