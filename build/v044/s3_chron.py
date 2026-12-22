# -*- coding: utf-8 -*-
"""v0.44(101a) 천하의 기록 — 적어 두기만 한다(보는 화면은 뒤 판에서). (12-23 00:22) "a,c,d 하자"
   G.chr = { y0 처음 달의 번호, own [달마다 거점 주인의 글자열], fac { 세력 번호: [이름, 빛깔] }, ev [[턴, 갈래, …]] }
   own: 거점 하나에 글자 하나(빈 곳 '.', 세력 번호 + 48 의 글자) — 앞달과 같으면 0 으로 적는다. 10년에 6KB 안팎"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
c = F('src/core.js')
c.rep("function rivalMonth() {\n", """/* ---------- 천하의 기록(v0.44 — 101a) ---------- */
function chrOwn() { return G.bases.map(function (b) { return b.owner < 0 ? '.' : String.fromCharCode(48 + b.owner); }).join(''); }
function chrOf() { if (!G.chr) G.chr = { t0: G.turn, y: G.year, m: G.month, own: [chrOwn()], last: '', fac: {}, ev: [] }; if (!G.chr.last) G.chr.last = chrOwn(); return G.chr; }
function chrEv(k) { if (G.over && k !== 'end') return; var R = chrOf(), a = [G.turn].concat([].slice.call(arguments)); R.ev.push(a); if (R.ev.length > 900) R.ev.splice(0, R.ev.length - 900); }      // 갈래: fall 함락 · dead 멸망 · yield 항복 · lord 군주가 바뀜 · coal 연합 · hist 갈림길 · emp 황제
function chrMonth() { var R = chrOf(), s = chrOwn(); G.factions.forEach(function (F) { if (F.alive) R.fac[F.id] = [F.name, F.color]; }); R.own.push(s === R.last ? 0 : s); R.last = s; }
function rivalMonth() {
""")
c.rep("    payMonth(); meritMonth(); captiveMonth();\n", "    payMonth(); meritMonth(); captiveMonth(); chrMonth();\n")
c.rep("  ev({ t: 'coal', on: 1, vs: vs, lead: C.lead, mem: mem.slice(), turns: COAL_K.turns });\n", "  ev({ t: 'coal', on: 1, vs: vs, lead: C.lead, mem: mem.slice(), turns: COAL_K.turns }); chrEv('coal', vs, C.lead, mem.length);\n")
c.rep("  ev({ t: 'fallen', f: f, by: byF === undefined ? -1 : byF,", "  chrEv('dead', f, byF === undefined ? -1 : byF, G.factions[f].name);\n  ev({ t: 'fallen', f: f, by: byF === undefined ? -1 : byF,")
c.rep("  ev({ t: 'fallen', f: t, by: f, b: -1, free: 0, cap: 0, capBy: 0, yield: 1,", "  chrEv('yield', t, f, G.factions[t].name);\n  ev({ t: 'fallen', f: t, by: f, b: -1, free: 0, cap: 0, capBy: 0, yield: 1,")
c.rep("  F.lord = h.id; F.name = h.n; F.heir = -1;\n", "  chrEv('lord', f, old.n, h.n, word);\n  F.lord = h.id; F.name = h.n; F.heir = -1;\n")
c.rep("  ev({ t: 'fall', b: b.id, by: u.f, old: old, lost: lost.length });\n", "  if (b.kind === 'city' && old >= 0) chrEv('fall', b.id, u.f, old);\n  ev({ t: 'fall', b: b.id, by: u.f, old: old, lost: lost.length });\n")
c.save()
h = F('src/hist.js')
h.rep("  if (!r.more) H.done[E.id] = { t: G.turn, k: o.k };\n", "  if (!r.more) { H.done[E.id] = { t: G.turn, k: o.k }; if (typeof chrEv === 'function') chrEv('hist', E.id, x.f, o.k); }\n")
h.save()
print('s3 ok')
