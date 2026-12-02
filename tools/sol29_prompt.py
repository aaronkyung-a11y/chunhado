#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.29 병사 한 명씩 — 병과마다 병사 한 명의 그림 네 자세를 그리게 하는 문구.
   왜: (11-27 08:30) "수송대나 부대가 움직일 때 좀 더 자연스럽게 움직일 수는 없을까 지금은 그냥 멈춘 상태로 미끄러지듯이 이동하는데"
       (11-28 01:51) "화살 모양이 너무 작위적이고 커. 진짜 저 크기의 병사들이 화살을 쏘는 것처럼 표현하면 좋겠어. / 병사들이 공격할 때 대형을 갖추는 모습같은게 있으면 좋겠어."
       (11-28 08:44) "부대 숫자에 따라서 표시되는 병사 수가 다르면 좋겠어." · (11-30 21:22) "군대 규모에 따라서 병사 숫자가 달라서 규모를 느낄 수 있게 하자"
   0.28 까지의 부대 그림은 아홉 명쯤이 한 덩어리로 그려진 그림 한 장이다(art/spr_raw3/u_*.png). 그것을 참조 그림으로 주고, 그 무리의 병사 한 명을 같은 그림체로 네 자세(2 × 2) 그리게 한다.
   칸의 뜻:  왼쪽 위 = 서 있기 · 오른쪽 위 = 걷기 A · 왼쪽 아래 = 걷기 B · 오른쪽 아래 = 공격.   충차 · 수송대는 왼쪽 위가 수레(사람 없이)이고 오른쪽 아래가 서 있는 사람이다.
   usage:  tools/sol29_prompt.py keys | text <key> | reqs <refs.tsv> <out.json>      (refs.tsv: key <탭> Higgsfield 에 가져온 참조 그림의 번호)"""
import sys, json
HEAD = ('Image 1 = a squad of ancient Chinese (Three Kingdoms era) %s drawn for a strategy game map. '
        'Draw a sprite sheet of %s taken from this squad: the same armor, headgear, weapon and equipment, the same body proportions, '
        'and exactly the same drawing style as Image 1 - clean black ink line art with light gray ink wash on white paper; the only color is the small red plume or tassel. ')
GRID = ('Layout: a 2 x 2 grid of four separate drawings, each one centered in its own quadrant with wide empty white space around it. '
        'The drawings never touch or overlap each other or the image edges, and every weapon stays fully inside its own quadrant. All four are drawn at the same scale, full figure from top to feet. '
        'Camera: the same three-quarter view from slightly above as Image 1. In all four drawings the figure faces toward the lower right, like the squad in Image 1. ')
TAIL = 'Plain pure white background. No ground line, no cast shadow, no dust, no motion lines, no text, no numbers, no frame, no grid lines, no extra people or objects.'
def foot(what, one, stand, a, b, atk):
    return (HEAD % (what, one) + GRID +
            'Top left: %s. Top right: %s. Bottom left: %s. Bottom right: %s. ' % (stand, a, b, atk) + TAIL)
P = {
 'u_sword': foot('sword-and-shield infantry', 'ONE single swordsman',
                 'standing guard, feet together, sword lowered at his side, round shield on his arm',
                 'marching, left leg forward',
                 'marching, right leg forward (the opposite step of the top right drawing)',
                 'attacking: lunging forward on a bent front leg and slashing with the sword, shield held in front'),
 'u_spear': foot('spearmen with tall plank shields', 'ONE single spearman',
                 'standing guard, feet together, the long spear held upright, the tall shield resting on the ground beside him',
                 'marching with the spear upright and the shield on his arm, left leg forward',
                 'marching with the spear upright and the shield on his arm, right leg forward (the opposite step of the top right drawing)',
                 'attacking: lunging forward on a bent front leg, thrusting the spear level toward the lower right, shield in front'),
 'u_halberd': foot('halberdiers in dark robes', 'ONE single halberdier',
                   'standing guard, feet together, the halberd held upright',
                   'marching with the halberd upright against his shoulder, left leg forward',
                   'marching with the halberd upright against his shoulder, right leg forward (the opposite step of the top right drawing)',
                   'attacking: a wide two-handed downward stroke of the halberd toward the lower right, front leg bent'),
 'u_bow': foot('crossbowmen', 'ONE single crossbowman',
               'standing guard, feet together, the crossbow held across his chest',
               'marching with the crossbow carried in both hands, left leg forward',
               'marching with the crossbow carried in both hands, right leg forward (the opposite step of the top right drawing)',
               'shooting: kneeling on one knee and aiming the crossbow level toward the lower right'),
 'u_cav': foot('mounted lancers', 'ONE single mounted lancer (one armored rider on one black horse)',
               'the horse standing still on four legs, the rider holding the lance upright',
               'galloping, the horse\'s legs gathered under its body, lance held upright',
               'galloping, the horse\'s legs stretched out front and back, lance held upright',
               'charging at full gallop with the lance lowered and pointed forward toward the lower right'),
 'u_ram': (HEAD % ('siege engineers pushing a roofed battering ram', 'the battering ram and ONE single crew soldier') + GRID +
           'Top left: the roofed battering ram alone, with nobody around it - the wheeled timber frame with the hide roof and the hanging iron-capped log - pointing toward the lower right. '
           'Top right: one crew soldier leaning forward and pushing with both hands, left leg forward (the ram itself is not drawn). '
           'Bottom left: the same soldier pushing, right leg forward (the opposite step of the top right drawing). '
           'Bottom right: the same soldier standing guard, feet together, a short sword in his hand. '
           'The soldier is drawn at the same scale as the ram, as in Image 1 (he is much smaller than the ram). ' + TAIL),
 'u_trans': (HEAD % ('supply train: ox carts and porters', 'ONE ox cart and ONE single porter') + GRID +
             'Top left: one ox pulling one two-wheeled cart with a roped, covered load, alone with nobody around it, heading toward the lower right. '
             'Top right: one porter in a conical straw hat carrying two baskets on a shoulder pole, walking, left leg forward. '
             'Bottom left: the same porter walking, right leg forward (the opposite step of the top right drawing). '
             'Bottom right: the same porter standing still, feet together, the baskets hanging from the pole. '
             'The porter is drawn at the same scale as the ox cart, as in Image 1 (he is smaller than the ox). ' + TAIL),
}
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'keys': print(' '.join(P))
    elif cmd == 'text': print(P[sys.argv[2]])
    elif cmd == 'reqs':
        refs = dict(l.rstrip('\n').split('\t')[:2] for l in open(sys.argv[2], encoding='utf-8') if l.strip() and not l.startswith('#'))
        reqs = [{'index': i, 'params': {'model': 'gpt_image_2_6', 'aspect_ratio': '1:1', 'resolution': '1k', 'quality': 'high',
                                        'medias': [{'role': 'image_references', 'value': refs[k]}], 'prompt': P[k]}} for i, k in enumerate(P)]
        json.dump({'requests': reqs}, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(len(reqs), 'requests →', sys.argv[3])
