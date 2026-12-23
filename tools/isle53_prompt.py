#!/usr/bin/env python3
"""v0.53 이주(대만)의 숨은 장면 — 그림의 문구.  python3 tools/isle53_prompt.py → art/isle53/prompts.json   (장면의 화풍은 역사의 갈림길과, 초상은 tools/por45_prompt.py 와 같다)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import por37_prompt as P
from tribe51_prompt import HEAD, TAIL
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = [
 ('is_land', '3:2', 'jade green', 'the forest at the foot of the mountains', 'A large mountainous island rises out of the sea mist: steep forested peaks fill the whole island, waves break on an empty beach, a few islanders in simple bark-cloth stand by the water playing long bamboo flutes, and in the foreground one ancient Chinese ship approaches the beach, seen from behind: a low, wide, flat-bottomed wooden hull with a small roofed cabin, a square bow and stern, a long stern oar, and a single plain mast carrying one rectangular sail of woven bamboo matting stiffened with horizontal battens. No European ship, no galleon, no crow\'s nest, no rope ladders, no flags.'),
 ('is_man', '3:2', 'cinnabar red', 'one small wet ink-stone cloth beside the brush', 'Inside an open mountain-top pavilion on a misty island: huge sheets of paper hang on every wall and spread over the floor, painted with rivers, mountains, winding roads and tiny walled cities; a lone painter in a plain robe kneels on the largest sheet with a long brush in his hand, seen from behind, the sea visible beyond the railing.'),
]
A = "A dramatic East Asian ink-brush illustration of %s. Subject: "
WHO = 'a hermit painter who lives on a remote mountainous island in the sea east of China (around AD 200)'
POR = 'a calm, bright-eyed painter-scholar in his mid forties with a short neat beard, loosely tied hair held by a plain wooden pin and a simple wide-sleeved linen robe with the sleeves tied back, a long-handled map brush raised in his right hand as if he has just thought of the next stroke, a half-unrolled large paper map of painted rivers and mountains (no writing on it) held in his left arm. Expression: curious and amused, the beginning of a smile.'
if __name__ == '__main__':
    R = [{'index': i, 'params': {'model': 'auto', 'use_case': 'illustration', 'aspect_ratio': r, 'prompt': HEAD + s + TAIL % (c, w)}} for i, (k, r, c, w, s) in enumerate(S)]
    R.append({'index': len(S), 'params': {'model': 'gpt_image_2_6', 'aspect_ratio': '3:4', 'resolution': '1k', 'quality': 'high', 'prompt': A % WHO + POR + ' ' + P.VIEW['3qR'] + ' ' + P.CAM['eye'] + ' ' + P.FRAME['half'] + P.B % ('jade green', 'his')}})
    json.dump({'requests': R, 'keys': [q[0] for q in S] + ['aron']}, open(os.path.join(ROOT, 'art', 'isle53', 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(R)); print(json.dumps(R, ensure_ascii=False))
