# -*- coding: utf-8 -*-
"""v0.31 병사 그림: 0.29 의 그림(본래 병종 — 그대로)에 기술 연구로 바뀌는 병종의 그림을 덧붙인 것(build/v031/soldiers.js — tools/sol31_make.py 가 만든다)을 src/ 에 놓는다.
   bow1 강노병 · bow2 연노병 · cav1 철기병 · spear1 장창병 · halberd1 대순병 · ram1 + ram1_v 벽력거.   화면은 solBuild(ui3d.js)가 TECHS 의 sol 열쇠로 고른다(s7_ui_tech.py)."""
import os, shutil, io, json
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = os.path.join(R, 'build', 'v031', 'soldiers.js'); dst = os.path.join(R, 'src', 'soldiers.js')
s = io.open(src, encoding='utf-8').read()
d = json.loads(s[len('var SOLDIERS='):].rstrip().rstrip(';'))
need = ['sword', 'spear', 'halberd', 'bow', 'cav', 'ram', 'ram_v', 'trans', 'trans_v', 'bow1', 'bow2', 'cav1', 'spear1', 'halberd1', 'ram1', 'ram1_v']
assert sorted(d) == sorted(need), sorted(d)
old = json.loads(io.open(dst, encoding='utf-8').read()[len('var SOLDIERS='):].rstrip().rstrip(';'))
for k in old: assert d[k] == old[k], '본래 병종의 그림이 달라졌다: ' + k      # 0.29 의 아홉 가지는 글자 하나 다르지 않아야 한다
shutil.copyfile(src, dst)
print('s8_sol ok', len(d), os.path.getsize(dst))
