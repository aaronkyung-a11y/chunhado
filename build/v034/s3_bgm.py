# -*- coding: utf-8 -*-
"""v0.34 음악 —
   (20) "댕댕댕댕" = 곡을 받지 못했을 때 코드로 내는 대신 음악(전투). 깃허브 앱이 공성 곡을 미리 받아 두지 않아, 성을 칠 때 곡을 못 받으면 이 소리가 났다.
        ① 앱이 16곡을 모두 미리 받아 둔다(pwa/sw.js) ② 못 받은 곡은 영영 버리지 않고 40초 뒤에 다시 받아 본다
        ③ 공성 · 일기토의 곡을 못 틀면 대신 음악보다 먼저 받아 둔 전투곡을 튼다 ④ 대신 음악(전투)의 낮은 현 되풀이를 걷어 낸다
   (22) 싸움이 이어지는 동안에는 처음 튼 싸움곡을 그대로 둔다(성 한 번 · 부대 한 번 칠 때마다 곡이 바뀌었다)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

g = F('src/ui3d.js')
g.rep("var BGM = { el: null, name: '', want: '', vol: 0.5, dead: {}, tok: 0, mode: '', idx: {}, file: '', duck: 1, dk: 0 };",
      """var BGM = { el: null, name: '', want: '', vol: 0.5, dead: {}, fails: {}, tok: 0, mode: '', idx: {}, file: '', duck: 1, dk: 0, fell: '', probe: null, rt: 0 };
/* v0.34(20): 받지 못한 곡 — dead[곡] = 못 받은 때(ms) · fails[곡] = 잇달아 못 받은 횟수. BGM_RETRY 가 지나면 다시 받아 본다(전에는 그 판 내내 버렸다).
   거듭 못 받으면 틈을 두 배씩 늘린다(40초 → 80초 … 가장 길게 약 11분) — 곡 파일이 아예 없는 판(파일 하나로 여는 판)에서 쉬지 않고 묻지 않게.
   BGM_FALL: 그 장면의 곡을 하나도 못 틀 때 먼저 대신 트는 장면의 곡(그것도 없으면 코드로 내는 대신 음악) */
var BGM_RETRY = 40000, BGM_FALL = { siege: 'battle', duel: 'battle', tense: 'field' };
function bgmGap(f) { return BGM_RETRY * Math.min(16, Math.pow(2, Math.max(0, (BGM.fails[f] || 1) - 1))); }
function bgmDead(f) { var t = BGM.dead[f]; return !!t && Date.now() - t < bgmGap(f); }
function bgmFail(f) { BGM.dead[f] = Date.now(); BGM.fails[f] = (BGM.fails[f] || 0) + 1; }
function bgmLive(name) { return (BGM_TRACKS[name] || [name]).filter(function (f) { return !bgmDead(f); }); }
/* 대신 음악으로 버티는 동안: 틈이 지나면 곡을 소리 없이 받아 보고, 받아지면 그 곡으로 바꾼다(받아 보는 동안 대신 음악은 끊지 않는다) */
function bgmProbe(name) {
  if (BGM.probe || typeof Audio === 'undefined') return;
  var fs = bgmLive(name); if (!fs.length) return;
  var f = fs[0], p = new Audio(), tok = BGM.tok, to = 0;
  var done = function (ok) {
    if (BGM.probe !== p) return;
    BGM.probe = null; clearTimeout(to); p.oncanplay = null; p.onerror = null;
    try { p.removeAttribute('src'); p.load(); } catch (e) { /* */ }
    if (tok !== BGM.tok || BGM.name !== name || BGM.mode !== 'syn') return;
    if (ok) { BGM.fails[f] = 0; BGM.name = ''; playBgm(name); } else { bgmFail(f); bgmRetryLater(name, tok); }
  };
  BGM.probe = p; p.preload = 'auto'; p.muted = true;
  p.oncanplay = function () { done(true); }; p.onerror = function () { done(false); };
  to = setTimeout(function () { done(false); }, 12000);
  p.src = 'bgm/' + f + '.mp3';
}
function bgmRetryLater(name, tok) {
  clearTimeout(BGM.rt);
  var f0 = (BGM_TRACKS[name] || [name])[0];
  BGM.rt = setTimeout(function () { if (tok === BGM.tok && BGM.name === name && BGM.mode === 'syn' && UI.music) bgmProbe(name); }, bgmGap(f0) + 800);
}""")
g.rep("  if (BGM.name === name) return;\n  var a0 = BGM.el, was = BGM.mode === 'file' && a0 && !a0.paused;",
      "  if (BGM.name === name) { if (BGM.mode === 'syn' && BGM.fell === name) bgmProbe(name); return; }      // v0.34(20): 대신 음악으로 버티던 중이면 곡을 다시 받아 본다\n  var a0 = BGM.el, was = BGM.mode === 'file' && a0 && !a0.paused;")
g.rep("""  var list = (BGM_TRACKS[name] || [name]).filter(function (f) { return !BGM.dead[f]; });
  if (!list.length) { synStart(SYN_STYLE[name] ? name : (name === 'duel' || name === 'siege' ? 'battle' : 'field')); return; }      // v0.33: 일기토 · 공성의 곡이 없으면 만든 전투 음악
  var i = (BGM.idx[name] || 0) % list.length, file = list[i], a = bgmEl();
  BGM.idx[name] = i + 1; BGM.file = file;
  var next = function () { if (tok === BGM.tok && !BGM.dead[file]) { BGM.dead[file] = 1; bgmTrack(name, once, fadeIn, tok); } };""",
      """  var list = bgmLive(name), src = name;
  if (!list.length && BGM_FALL[name]) { src = BGM_FALL[name]; list = bgmLive(src); }      // v0.34(20): 공성 · 일기토의 곡을 못 틀면 받아 둔 전투곡부터
  BGM.fell = '';
  if (!list.length) {                                       // 틀 곡이 하나도 없다 → 코드로 내는 대신 음악. 틈이 지나면 다시 받아 본다
    BGM.fell = name; synStart(SYN_STYLE[name] ? name : (name === 'duel' || name === 'siege' ? 'battle' : 'field')); bgmRetryLater(name, tok); return;
  }
  var i = (BGM.idx[src] || 0) % list.length, file = list[i], a = bgmEl();
  BGM.idx[src] = i + 1; BGM.file = file;
  var next = function () { if (tok === BGM.tok && !bgmDead(file)) { bgmFail(file); bgmTrack(name, once, fadeIn, tok); } };""")
g.rep("if (e && e.name === 'NotAllowedError') { BGM.name = ''; BGM.idx[name] = i; }", "if (e && e.name === 'NotAllowedError') { BGM.name = ''; BGM.idx[src] = i; }")
g.rep("if (tok === BGM.tok) { BGM.mode = 'file'; if (fadeIn)", "if (tok === BGM.tok) { BGM.mode = 'file'; BGM.fails[file] = 0; if (fadeIn)")
g.rep("function stopBgm(keep) {\n  BGM.tok++; BGM.name = ''; BGM.mode = '';", "function stopBgm(keep) {\n  BGM.tok++; BGM.name = ''; BGM.mode = ''; BGM.fell = ''; clearTimeout(BGM.rt);")
# 대신 음악(전투): 걸음마다 울리던 낮은 현을 걷어 낸다 — 북이 박자를 잡고, 낮은 현은 마디의 첫머리와 가운데에만
g.rep("    pluck(t, noteHz(st, (s % 4 === 2 ? -3 : -5)) / 2, 0.20, -0.2);                                   // 낮은 현의 되풀이",
      "    if (s % 8 === 0) pluck(t, noteHz(st, -5) / 2, 0.20, -0.2); else if (s % 8 === 4) pluck(t, noteHz(st, -3) / 2, 0.15, -0.2);      // v0.34(20): 낮은 현은 마디의 첫머리와 가운데에만(걸음마다 '댕댕댕댕' 울리던 것)")
g.save()

u = F('src/ui_panels.js')
u.rep("function battleBgm(siege) { UI.battleTurn = G.turn; UI.battleKind = siege ? 'siege' : 'battle'; playBgm(UI.battleKind); }",
      """function battleBgm(siege) {
  var on = (BGM.want === 'battle' || BGM.want === 'siege') ? BGM.want : '';      // v0.34(22): 싸움곡이 이미 흐르고 있으면 그 곡을 그대로 둔다(성 한 번 · 부대 한 번 칠 때마다 곡이 바뀌었다)
  UI.battleTurn = G.turn; UI.battleKind = on || (siege ? 'siege' : 'battle'); playBgm(UI.battleKind);
}""")
u.rep("    UI.battleTurn = G.turn; playBgm('battle'); UI.rc = null; UI.atk = null; UI.target = null; requestDraw();", "    battleBgm(false); UI.rc = null; UI.atk = null; UI.target = null; requestDraw();", 2)
u.rep("        UI.battleTurn = G.turn; playBgm('battle');", "        battleBgm(false);", 2)
u.rep("    if (UI.battleTurn !== G.turn) { UI.battleTurn = G.turn; playBgm('battle'); }", "    if (UI.battleTurn !== G.turn) battleBgm(false);")
u.rep("    if (mineD && UI.battleTurn !== G.turn) { UI.battleTurn = G.turn; playBgm('battle'); }", "    if (mineD && UI.battleTurn !== G.turn) battleBgm(false);")
u.rep("      if (UI.battleTurn !== G.turn || (sg && UI.battleKind !== 'siege')) battleBgm(sg);", "      if (UI.battleTurn !== G.turn) battleBgm(sg);      // v0.34(22): 같은 열흘 안에서는 곡을 바꾸지 않는다")
u.save()

# ---- 서비스 워커: 16곡을 모두 미리 받아 둔다(이미 받은 곡은 건너뛴다 — 전에 받던 여덟 곡이 앞) ----
w = F('pwa/sw.js')
w.rep("var BGM_FILES = ['title', 'field1', 'field2', 'tense', 'battle1', 'battle2', 'victory', 'defeat'].map(",
      "var BGM_FILES = ['title', 'field1', 'field2', 'tense', 'battle1', 'battle2', 'victory', 'defeat', 'siege', 'duel', 'battle3', 'battle4', 'tense2', 'field3', 'field4', 'field5'].map(")
w.rep("   · v0.33: 새 음악(field3 ~ 5 · tense2 · battle3 · 4 · duel · siege)과 긴 영상(era_* · end_* · intro)은 미리 받지 않고, 처음 틀 때 받아 둔다(keepWhole).",
      "   · v0.33: 긴 영상(era_* · end_* · intro)은 미리 받지 않고, 처음 틀 때 받아 둔다(keepWhole).\n   · v0.34: 음악은 16곡을 모두 미리 받아 둔다(0.33 에서는 새 여덟 곡을 처음 틀 때 받았다 — 인터넷이 없을 때 성을 치면 공성 곡 대신 코드로 낸 음악이 났다).")
w.save()
print('s3 ok')
