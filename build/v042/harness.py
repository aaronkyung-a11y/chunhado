# -*- coding: utf-8 -*-
"""대결 화면만 따로 띄우는 시험 판(게임 전체를 열지 않는다): python3 build/v042/harness.py <나갈 폴더>   → index.html + duel/ + por/
   주소의 뒤: ?k=duel|talk&a=<이름>&d=<이름>&h=a|d|0(지켜보기)&s=<씨앗>"""
import sys, os, re, shutil, base64
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); O = sys.argv[1]; os.makedirs(O + '/por', exist_ok=True)
rd = lambda p: open(os.path.join(R, p), encoding='utf-8').read()
core = rd('src/core.js'); data = rd('src/data.js'); css = rd('src/style.css'); m = '\n/* ===== v0.42(92)'; css = (css[:css.index(m)] if m in css else css) + rd('build/v042/duel42.css')
a = core.index('var DUEL_DEFER'); b = core.index('function duelBattleOk'); rules = core[a:b]
a = data.index('var DUEL_K = {'); b = data.index('/* 계략 */'); kd = data[a:b]
people = {'관우': ('guanyu', 97, 75, 62, 95, 'm', '#2e7d4f'), '장비': ('zhangfei', 98, 30, 22, 45, 'm', '#2e7d4f'), '조운': ('zhaoyun', 96, 76, 65, 81, 'm', '#2e7d4f'), '여포': ('lubu', 100, 26, 13, 40, 'm', '#7a4aa0'), '하후돈': ('xiahoudun', 90, 58, 62, 81, 'm', '#2f5da8'), '손상향': ('sunshangxiang', 84, 66, 60, 80, 'f', '#b3261e'), '제갈량': ('zhugeliang', 38, 100, 95, 92, 'm', '#2e7d4f'), '조조': ('caocao', 72, 92, 95, 96, 'l', '#2f5da8')}
A = rd('src/assets.js'); sc = A.index('var SCENES')
for n, p in people.items():
    q = re.compile(r'"%s":"([A-Za-z0-9+/=]+)"' % p[0]).search(A, sc); open(O + '/por/%s.webp' % p[0], 'wb').write(base64.b64decode(q.group(1)))
js = "function $(i){return document.getElementById(i)}var UI={},G={player:0,factions:[],officers:[],over:false};var P=" + repr([[n] + list(p) for n, p in people.items()]) + """;
P.forEach(function(p,i){G.officers.push({id:i,n:p[0],por:p[1],war:p[2],int:p[3],pol:p[4],cha:p[5],ldr:80,f:i,sex:p[6]});G.factions.push({name:p[0],color:p[7]});});
function off(i){return G.officers[i]}function isLord(o){return o.sex==='l'}function voiceKind0(o){return o.sex==='f'?'lady':'gen'}
var SND=[];function sfx(k){SND.push([Math.round(performance.now()),k])}function sfxMove(){}function playBgm(){}function bgmForState(){return 'field'}function voiceSay(o,k,q){if(q&&q.cap)setTimeout(function(){q.cap('덤벼라!')},q.delay)}function josa(n){return n+'이(가)'}function fmt(n){return n}
var POR_URL={};function sceneUrl(k){return 'por/'+k+'.webp'}function clamp(v,a,b){return Math.max(a,Math.min(b,v))}var _s=1;function rnd(){_s=(_s*16807)%2147483647;return _s/2147483647}
"""
go = """
var Q=new URLSearchParams(location.search);_s=+(Q.get('s')||7);function who(n){return G.officers.filter(function(o){return o.n===n})[0]}
function go(){var h=Q.get('h')||'a',S=duelNew(Q.get('k')||'duel',who(Q.get('a')||'관우'),who(Q.get('d')||'여포'),{hpD:+(Q.get('hp')||0)||undefined});duelOpen(S,h==='0'?null:h,{sub:'시험',onEnd:function(){return '<p>결과</p>'}},function(){});}
go();"""
html = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + css + '#app{position:fixed;inset:0;overflow:hidden}</style><div id="app"></div><script>' + js + kd + rules + rd('build/v042/duelart.js') + rd('build/v042/duelfx.js') + rd('build/v042/duel.js') + go + '</script>'
open(O + '/index.html', 'w', encoding='utf-8').write(html)
if os.path.isdir(O + '/duel'): shutil.rmtree(O + '/duel')
shutil.copytree(os.path.join(R, 'duel'), O + '/duel'); print('harness', len(html))
