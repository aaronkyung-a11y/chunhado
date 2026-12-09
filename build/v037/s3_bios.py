# -*- coding: utf-8 -*-
"""v0.37(51) 이 판에서 태어난 아이의 열전: '이 판에서 태어났다(사서에 없는 가상의 인물)' 대신, 그 아이의 능력으로 지은 두세 문장.
   같은 아이는 늘 같은 글이다(이름으로 고른다). '가상' 표시는 무장 카드의 열전 제목 옆 작은 딱지로 옮겼다(s2_ui.py). 직접 만든 무장(14)의 열전도 여기서."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

b = F('src/bios.js')
b.rep("""function kidBio(o) { return (o.mom ? josa(o.dad, '과와') + ' ' + o.mom : o.dad) + '의 ' + (o.sex === 'f' ? '딸' : '아들') + '. ' + o.by + '년에 이 판에서 태어났다(사서에 없는 가상의 인물).'; }      // v0.23: 이 판에서 태어난 아이
function bioOf(o) { return (o && BIOS[o.n]) || (o && o.kid ? kidBio(o) : ''); }""",
"""/* v0.37(51) 아이의 열전: ① 태어난 해 · 곳 · 부모 ② 가장 뛰어난 능력의 이야기 ③ 적성 S · 특기가 있으면 한 구절 ④ 가장 모자란 능력이 45 아래면 흠 한 구절(절반쯤).
   말투는 갈래마다 셋 — 이름으로 골라 같은 아이는 늘 같은 글이다 */
var KID_BIO = {
  war: ['어려서부터 무예가 출중하여 또래 가운데 맞설 아이가 없었다.', '글보다 창을 먼저 잡았고, 열 살 무렵에는 어른 병사와 겨루어도 밀리지 않았다.', '말타기와 활쏘기를 놀이 삼아 자랐으며 힘이 장사라는 말을 들었다.'],
  ldr: ['아이들을 모아 진을 치고 놀기를 좋아했는데, 그 앞에서는 누구도 줄을 흩뜨리지 못했다.', '병서를 끼고 자랐으며 어려서부터 사람을 부리는 데 밝았다.', '사냥을 나가면 몰이꾼을 나누어 세우는 솜씨가 어른들을 놀라게 했다.'],
  int: ['어려서부터 글재주가 뛰어나 한 번 읽은 글은 잊지 않았다.', '어른들의 바둑판 곁에서 훈수를 두다 꾸중을 듣곤 했으나 그 수가 틀린 적은 드물었다.', '꾀가 많아 어른들도 말로는 당해 내지 못했다.'],
  pol: ['어려서부터 셈이 밝아 곳간의 드나듦을 어른보다 먼저 알았다.', '마을의 다툼을 곧잘 풀어 주어 어린 나이에도 어른 대접을 받았다.', '글씨가 반듯하고 일의 앞뒤를 가릴 줄 알아 문서 일을 일찍 거들었다.'],
  cha: ['사람을 끄는 데가 있어 가는 곳마다 벗이 따랐다.', '웃는 낯으로 사람을 대하여 성 안에 모르는 이가 없었다.', '말씨가 부드럽고 도량이 넓어 아랫사람들이 먼저 따랐다.']
};
var KID_FLAW = { war: '다만 몸이 약해 칼을 드는 일은 서툴렀다.', ldr: '다만 남을 부리는 데는 서툴렀다.', int: '다만 글 읽기는 질색이었다.', pol: '다만 셈에는 어두웠다.', cha: '다만 말수가 적고 낯을 가렸다.' };
var KID_APT = ['창을 쥔 군사를 다루는 솜씨', '극을 쥔 군사를 다루는 솜씨', '활과 쇠뇌를 다루는 솜씨', '말을 다루는 솜씨', '공성 병기를 다루는 솜씨'];
function kidBio(o) {
  var h = strHash('bio|' + o.n) >>> 0, ks = ['war', 'ldr', 'int', 'pol', 'cha'], top = 0, low = 0, i;
  for (i = 1; i < 5; i++) { if (o[ks[i]] > o[ks[top]]) top = i; if (o[ks[i]] < o[ks[low]]) low = i; }
  var place = (o.bp !== undefined && G && G.bases[o.bp]) ? G.bases[o.bp].n + '에서 ' : '', par = o.mom ? josa(o.dad, '과와') + ' ' + o.mom : o.dad;
  var s = o.by + '년 ' + place + par + '의 ' + (o.sex === 'f' ? '딸' : '아들') + '로 태어났다. ' + KID_BIO[ks[top]][h % 3];
  var si = (o.apt || '').indexOf('S');
  if (si >= 0) s += ' 특히 ' + KID_APT[si] + '는 타고났다.';
  else if (o.sk) s += ' 일찍부터 ' + o.sk + '의 재주가 있다는 말이 돌았다.';
  if (o[ks[low]] < 45 && low !== top && ((h >>> 5) & 1)) s += ' ' + KID_FLAW[ks[low]];
  return s;
}
function custBio(o) {                                                 // v0.37(14): 직접 만든 무장
  var ks = ['war', 'ldr', 'int', 'pol', 'cha'], top = 0, i; for (i = 1; i < 5; i++) if (o[ks[i]] > o[ks[top]]) top = i;
  return o.by + '년생. 사서에는 이름이 전하지 않으나 ' + ['무예로', '용병술로', '지모로', '다스리는 솜씨로', '덕망으로'][top] + ' 이름을 떨쳤다.';
}
function bioOf(o) { return (o && BIOS[o.n]) || (o && o.kid ? kidBio(o) : (o && o.cust ? custBio(o) : '')); }""")
b.save()
print('s3 ok')
