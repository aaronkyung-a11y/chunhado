#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v0.31 기술 연구로 바뀌는 병종의 병사 그림 — 0.29 의 병사 그림(2 × 2 네 자세, art/raw29/u_*.png)을 참조 그림으로 주고, 같은 틀 · 같은 그림체로 장비만 바꿔 그리게 하는 문구.
   왜: (11-28 08:44) "기술 연구를 통해서 강노, 연노, 기갑병 등 업그레이드 된 병사를 운용할 수 있다면 좋겠어. 생긴 것도 좀 다르게"
   usage:  tools/sol31_prompt.py keys | text <key> | reqs <refs.tsv> <out.json>      (refs.tsv: 참조 그림의 열쇠(u_bow …) <탭> Higgsfield 에 올린 참조 그림의 번호)"""
import sys, json
HEAD = ('Image 1 = a 2 x 2 sprite sheet of %s from the Three Kingdoms era of ancient China, drawn for a strategy game map. '
        'Draw a NEW sprite sheet of the UPGRADED version: %s ')
KEEP = ('Keep everything else exactly as in Image 1: the same 2 x 2 layout with the same four drawings in the same quadrants (%s), the same scale and body proportions, '
        'the same three-quarter view from slightly above, every figure facing toward the lower right, and exactly the same drawing style - clean black ink line art with light gray ink wash on white paper; '
        'the only color is the small red plume or tassel. Each drawing is centered in its own quadrant with wide empty white space around it; the drawings never touch or overlap each other or the image edges, '
        'and every weapon stays fully inside its own quadrant. Plain pure white background. No ground line, no cast shadow, no dust, no motion lines, no text, no numbers, no frame, no grid lines, no extra people or objects.')
FOOT = 'top left: standing guard; top right: marching, left leg forward; bottom left: marching, right leg forward; bottom right: %s'
P = {
 'u_bow1': ('u_bow', HEAD % ('ONE single crossbowman',
            'a HEAVY-CROSSBOW soldier. He carries a much larger and heavier crossbow with a thick composite prod and an iron foot stirrup at its front end, and a quiver of thick bolts on his hip. '
            'He wears a lamellar cuirass with shoulder guards and an iron helmet with the small red plume.') + KEEP % (FOOT % 'kneeling on one knee and aiming the heavy crossbow level toward the lower right')),
 'u_bow2': ('u_bow', HEAD % ('ONE single crossbowman',
            'a REPEATING-CROSSBOW soldier (Zhuge nu). He carries a compact repeating crossbow: a short crossbow with a tall rectangular wooden magazine box mounted on top of the stock and a lever handle. '
            'Two spare wooden magazine boxes hang from his belt. He wears a light lamellar vest over his robe and a cloth cap with the small red tassel.') + KEEP % (FOOT % 'standing with one foot forward, working the lever and shooting the repeating crossbow from the hip toward the lower right')),
 'u_cav1': ('u_cav', HEAD % ('ONE single mounted lancer (one rider on one black horse)',
            'an ARMORED CATAPHRACT. The horse wears full lamellar barding that covers its neck, chest and body down to the knees, and an iron chanfron on its head. '
            'The rider wears heavy lamellar armor with a neck guard and an iron helmet with the small red plume, and carries the long lance.') + KEEP % (
            'top left: the horse standing still, lance upright; top right: galloping, legs gathered under the body, lance upright; bottom left: galloping, legs stretched out front and back, lance upright; bottom right: charging at full gallop with the lance lowered toward the lower right')),
 'u_spear1': ('u_spear', HEAD % ('ONE single spearman with a tall plank shield',
              'a PIKEMAN. Instead of the spear he carries a very long pike, about twice his own height, with a long narrow iron head; the tall plank shield is replaced by a small round shield strapped on his back. '
              'He wears a lamellar cuirass and an iron helmet with the small red tassel. In the standing and marching drawings the pike is held upright and its tip stays inside the quadrant.') + KEEP % (FOOT % 'lunging forward on a bent front leg, thrusting the long pike level toward the lower right with both hands')),
 'u_halberd1': ('u_halberd', HEAD % ('ONE single halberdier',
                'a GREAT-SHIELD halberdier. He carries a very large rectangular iron-rimmed tower shield with a round boss, as tall as from his shoulder to his shin, on his left arm, and a halberd (ji) in his right hand. '
                'He wears lamellar armor and an iron helmet with the small red plume.') + KEEP % (FOOT % 'crouching behind the great shield planted in front of him and striking over its top edge with the halberd toward the lower right')),
 'u_ram1': ('u_ram', HEAD % ('a roofed battering ram (top left) and ONE single crew soldier in three poses',
            'in the top left quadrant, instead of the battering ram, draw a TRACTION TREBUCHET (pili che) alone with nobody around it: a wheeled timber base with a tall A-frame, a long throwing arm on a pivot, '
            'a sling holding a round stone at the long end of the arm and a bundle of pull ropes hanging from the short end; the arm points up and toward the lower right. '
            'The three crew soldier drawings stay as they are in Image 1.') + KEEP % (
            'top left: the trebuchet alone; top right: the crew soldier pushing, left leg forward; bottom left: the same soldier pushing, right leg forward; bottom right: the same soldier standing guard with a short sword') +
            ' The soldier is drawn at the same scale as the machine, as in Image 1 (he is much smaller than the machine).'),
}
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'keys'
    if cmd == 'keys': print(' '.join(P))
    elif cmd == 'text': print(P[sys.argv[2]][1])
    elif cmd == 'reqs':
        refs = dict(l.rstrip('\n').split('\t')[:2] for l in open(sys.argv[2], encoding='utf-8') if l.strip())
        out = [dict(key=k, prompt=P[k][1], ref=refs[P[k][0]]) for k in P]
        json.dump(out, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(len(out), 'requests')
