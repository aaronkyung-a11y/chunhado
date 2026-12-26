# -*- coding: utf-8 -*-
"""v0.56 시험하다 찾은 것: 화면 밖(카메라 뒤)의 시설을 고르면 그 자리를 비추는 그림이 오류를 냈다 — 자리를 셈할 수 있을 때만 비춘다."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
F('src/ui3d.js').rep("    if (sq0) { selF = v.facs[i];", "    if (sq0 && isFinite(sq0[0] + sq0[1] + pxPerUnit(sq0[2]))) { selF = v.facs[i];").save()
