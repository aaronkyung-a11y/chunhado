# -*- coding: utf-8 -*-
"""v0.37 영상 고치기(받아 둔 3 ~ 6) — 네 편에서 어색하다고 한 장면만 짧게 다시 만들어 갈아 끼운다(tools/vid37_make.py). 문구의 틀은 tools/vid33_prompt.py 그대로.
   python3 tools/vid37_prompt.py        art/vid37/prompts.json 을 쓴다({ key: { 열쇠: 문구 }, vid: { 열쇠: 문구 } } — id 나 주소는 넣지 않는다)
   3 삼고초려(207) 셋째 장면: 갈대 골짜기가 터지는 장면(터진 조각이 세모꼴) → 초려를 나서는 장면
   4 반동탁(190) 끝 장면: 여포의 손과 창이 맞지 않는다 → 연합군을 바라보는 뒷모습(창은 어깨에 세워 쥔다)
   5 이릉(221) 둘째 장면: 불화살의 불이 꼬리에 달렸다 · 박힌 글자 '放箭' → 화살촉에 불 · 글자 없음(첫 장면 = 원본의 그 자리 그림)
   6 오장원(234) 첫 장면: 손이 둘로 나온다 → 두 손을 소매 안에 / 넷째 장면: 수레의 움직임이 이상하다 → 등불이 꺼지고 군사가 물러나는 장면(수레 없음). 별이 떨어지는 장면은 그대로 둔다."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vid33_prompt import style, keep, snd, motion, FIRE, NIGHT, NOGLYPH, RED, BLUE, STAR
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HANDS = " Anatomy is correct at every moment: each person has exactly two arms and two hands."

KEY = dict(
  era_207_s3=("A snowy mountain path below a thatched cottage among snow-laden pines and bamboo: a tall young scholar with a tall cap rides a gray ink horse at a walk, a plain traveling cloak over his pale robe trimmed with indigo blue, a white crane-feather fan held against his chest. " + keep('him') +
              "Beside and just ahead of him ride three men in straw cloaks and wide straw hats, drawn only in black ink, seen from behind. The path winds down toward wide misty valleys and distant ink mountains; the small cottage and its brushwood gate are left behind on the hill above. Snow is bare paper; shadows are faint indigo wash. " + style(BLUE)),
  era_190_s5=("Rear three-quarter view from behind: the mightiest warrior of the age sits his black ink warhorse on a low rise with his back to the viewer, looking out over a wide plain where the countless plain ink banners of a great coalition army stand in ranks under drifting black smoke. "
              "His crescent-bladed halberd stands upright at his right side with its butt resting on his stirrup and its blade high above his head; the straight shaft is held in his closed right fist at hip height. His left hand holds the reins. Long pheasant plumes and vermilion sashes stream sideways in the wind. " + keep('the warrior') +
              "The halberd shaft is one straight unbroken line that passes through his closed fist." + NOGLYPH + ' ' + style(RED)),
  era_234_s1=("Inside a dim command tent at night: an aged, gaunt statesman with a tall cap sits upright behind a ring of seven small oil lamps whose flames are pale ice blue; his face is lit from below and he gazes up toward the open tent flap. "
              "Both of his hands are tucked deep inside the wide sleeves of his robe, the two sleeves joined together on his lap, so that no hand and no finger is visible anywhere in the picture. A white crane-feather fan lies on the mat beside the lamps. " + keep('him, but older and thinner') +
              "Through the open tent flap, a black ink night sky with a few pale ice-blue stars above a sleeping army camp. Everything else is black ink and bare paper. " + style(STAR)),
  era_234_s4=("Close view inside a dim command tent at night, with no people in the picture: seven small bronze oil lamps stand in a ring on a low wooden table, their small flames pale ice blue and leaning in a draft, thin gray smoke rising from one of them. A white crane-feather fan lies beside the lamps. "
              "Behind them hang dark folds of tent cloth in ink wash; through the open flap a black ink night sky with a single pale ice-blue star. No hands, no figures. Everything else is black ink and bare paper. " + style(STAR)),
)
VID = dict(
  era_207_s3=motion(BLUE, 7) + "one continuous shot: the young scholar rides down the snowy mountain path with the three riders in straw cloaks, the feather fan held against his chest, his cloak and robe stirring in the wind; he glances back once at the cottage; the camera slowly rises behind them to reveal the long road winding down into misty valleys, and a white crane takes wing from the pines. Snow keeps falling."
             + HANDS + snd('wind in the pines, horses walking in snow, a crane calling once', False),
  era_190_s5=motion(RED, 6) + "one continuous shot seen from behind the warrior: he sits his horse on the rise facing the coalition's banners, plumes and vermilion sashes streaming; the black horse stamps and tosses its head; he keeps the upright halberd gripped in his right fist the whole time and does not change his grip, the shaft staying one straight line; the camera pushes in slowly past his shoulder toward the waiting army; black smoke drifts across the sky."
             + HANDS + FIRE + NOGLYPH + snd('wind, a horse snorting and stamping, distant war drums, a low roar of a great army', False),
  era_221_s2=motion(RED, 9) + "two shots. Shot 1 (0-4s): the archers in the dark forest draw and loose a volley of fire arrows into the night sky. Every arrow is a thin straight black ink line with a small ragged vermilion flame burning only at its front tip, around the arrowhead; the shaft and the tail feathers behind are plain dark ink - no flame, no smoke jet and no glowing trail at the tail, nothing like a rocket. The arrows arc high and fall. "
             "Shot 2 (4-9s): high view of the long line of army camps on the forested riverbank; the falling arrows strike the tents, small fires catch and spread from tent to tent, camp after camp, in a chain of vermilion fire racing along the river."
             + FIRE + NIGHT + NOGLYPH + snd('bowstrings, whistling arrows, tents catching fire, spreading fire, distant shouts', False),
  era_234_s1=motion(STAR, 9) + "one continuous shot: autumn wind shakes the tent cloth; the seven pale blue lamp flames flicker and lean; the frail statesman sits still behind them with both hands hidden inside his joined sleeves the whole time - no hand and no finger ever appears - and slowly lifts his gaunt face to look out at the stars through the open tent flap; the camera pushes in very slowly on his face."
             + NIGHT + snd('autumn wind, tent cloth flapping, small flames flickering, a low distant horn', False),
  era_234_s4=motion(STAR, 12) + "two shots, with no people in close view and no hands anywhere. Shot 1 (0-6s): close on the ring of seven lamps; a gust of wind passes through the tent; the central flame gutters and goes out, then the others go out one by one, thin gray smoke rising; the white feather fan lies still beside them. "
             "Shot 2 (6-12s): gray dawn mist over a wide plain; a long column of soldiers drawn in pale ink withdraws in silence along a ridge road, plain ink banners lowered, growing smaller; far away on the opposite bank a few enemy riders halt and do not follow; one plain white banner stirs in the wind; hold."
             + NIGHT + NOGLYPH + snd('a gust of wind, small flames going out, then silence, slow marching feet far away, a low distant horn', False),
)
# 영상에 주는 그림: start = 첫 장면(첫 장면 그림 key_<열쇠>.png, 221 은 원본의 7.958초 그림) · refs = 인물 참조(art/ref33)
PLAN = dict(era_207_s3=dict(secs=7, refs=['zhugeliang']), era_190_s5=dict(secs=6, refs=['lubu']), era_221_s2=dict(secs=9, refs=[]), era_234_s1=dict(secs=9, refs=['zhugeliang']), era_234_s4=dict(secs=12, refs=[]))
KREF = dict(era_207_s3=['zhugeliang'], era_190_s5=['lubu'], era_234_s1=['zhugeliang'], era_234_s4=[])

if __name__ == '__main__':
    out = os.path.join(ROOT, 'art', 'vid37'); os.makedirs(out, exist_ok=True)
    json.dump(dict(key=KEY, vid=VID, plan=PLAN, kref=KREF), open(os.path.join(out, 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k in KEY: print('key', k, len(KEY[k]))
    for k in VID: print('vid', k, PLAN[k]['secs'], '초', len(VID[k]))
