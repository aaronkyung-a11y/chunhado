#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.45 교주의 여섯 사람(사섭 · 사일 · 사유 · 사무 · 사휘 · 오거)의 초상 — 문구. 글의 틀 · 자세의 말은 tools/por37_prompt.py 를 그대로 쓴다.
   usage: por45_prompt.py text <key> | reqs <out.json>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import por37_prompt as P
A = "A dramatic East Asian ink-brush illustration of %s. Subject: "
ROWS = [
 ('shixie', 'Shi Xie, Grand Administrator of Jiaozhi in the far south at the end of the Han dynasty of China (around AD 200)', '3qL', 'eye', 'knee', 'forest green', 'a dignified, benevolent scholar-governor in his sixties with a long white beard and calm kind eyes, a tall Han official hat and a wide-sleeved ceremonial robe, seated on a low couch, an unrolled bamboo-slip book (blank slips) on his knees held by his left hand, his right hand stroking his beard; large tropical palm leaves behind him. Expression: serene and wise.'),
 ('shiyil', 'Shi Yi, a governor of the far southern coast of Han China (around AD 200), younger brother of Shi Xie', '3qR', 'eye', 'half', 'ochre yellow', 'a shrewd, sociable official of about fifty with a neat gray-streaked beard and a round face, a Han official cap and a dark robe, one hand lifted in the middle of explaining something, the other holding a small string of pearls. Expression: an easy, persuasive smile.'),
 ('shiwei', 'Shi Wei, a governor of the far southern frontier of Han China (around AD 200)', 'sideL', 'eye', 'bust', 'rust orange', 'a thin, sun-darkened frontier governor of about fifty with a sparse beard and high cheekbones, a plain cap and a light travelling cloak fastened at the shoulder, looking off into the distance. Expression: patient and wary.'),
 ('shiwu', 'Shi Wu, a governor of the southern sea coast of Han China (around AD 200)', 'front', 'low', 'half', 'deep blue', 'a broad-shouldered governor of about forty-five with a full black beard, light lamellar armor under an official robe, both hands resting on a sheathed sword held upright in front of him, sea wind lifting his sleeves. Expression: stern and dependable.'),
 ('shihui', 'Shi Hui, the proud young heir of the ruling house of Jiaozhi in the far south of China (around AD 225)', 'back', 'eye', 'knee', 'crimson red', 'a haughty nobleman of about thirty with a thin mustache, an embroidered robe under a breastplate, a jewelled sword at his waist with his hand closing on the hilt, a small ivory-tusk ornament hanging from his belt. Expression: defiant and restless.'),
 ('wuju', 'Wu Ju, a hot-headed governor of Cangwu in southern China (around AD 205)', '3qL', 'low', 'half', 'purple', 'a burly, impulsive warrior-governor in his late thirties with bristling sideburns and a short thick beard, scale armor and no helmet, his topknot tied with a rough cord, one fist clenched before his chest, the other hand gripping a heavy saber resting on his shoulder. Expression: a loud, reckless challenge.')]
BY = {r[0]: r for r in ROWS}
def text(k): _, who, view, cam, frame, acc, scene = BY[k]; return A % who + scene + ' ' + P.VIEW[view] + ' ' + P.CAM[cam] + ' ' + P.FRAME[frame] + P.B % (acc, 'his')
def req(i, k): return {"index": i, "params": {"model": "gpt_image_2_6", "aspect_ratio": "3:4", "resolution": "1k", "quality": "high", "prompt": text(k)}}
if __name__ == '__main__':
    if sys.argv[1] == 'text': print(text(sys.argv[2]))
    else: s = json.dumps({"requests": [req(31 + i, r[0]) for i, r in enumerate(ROWS)]}, ensure_ascii=False); open(sys.argv[2], 'w', encoding='utf-8').write(s) if sys.argv[2] != '-' else print(s)
