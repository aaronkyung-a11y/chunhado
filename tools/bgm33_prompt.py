# -*- coding: utf-8 -*-
"""v0.33 음악 8곡의 문구 — elevenlabs_music_v2_5 · 150초 · 연주곡(force_instrumental).
   python3 tools/bgm33_prompt.py        art/bgm33/prompts.json 을 쓴다({ 열쇠: 문구 })
   평시 +3(field3 ~ 5) · 긴장 +1(tense2) · 전투 +2(battle3 · 4) · 일기토 1(duel) · 공성 1(siege). 나는 들을 수 없다 — 길이 · 소리 크기 · 끊김만 잰다."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
END = " Instrumental only, no vocals, no spoken words. Keep one steady mood from start to finish so it can loop as game background music; soft natural ending."
M = [
  ('field3', '평시 3 — 아침의 도성',
   "Calm traditional Chinese court music for the map screen of a historical strategy game. Guzheng melody with dizi bamboo flute and soft pipa plucks, a gentle frame drum, slow tempo around 70 BPM, pentatonic major, spacious, dignified and serene, like morning light over an ancient capital."),
  ('field4', '평시 4 — 등불 아래의 지도',
   "Meditative ancient Chinese chamber music: guqin and xiao vertical flute in dialogue over low sustained strings, very slow around 60 BPM, pentatonic minor, sparse and airy with long breaths between phrases, a distant temple bell now and then, like a strategist studying a map by lamplight. No drums."),
  ('field5', '평시 5 — 봄 들판의 행군',
   "Hopeful traveling theme on Chinese traditional instruments: erhu lead melody, yangqin hammered-dulcimer arpeggios, pipa, light hand drum and woodblock, moderate tempo around 92 BPM, pentatonic major, warm and forward-moving, like an army marching through spring fields."),
  ('tense2', '긴장 2 — 해 질 녘의 척후',
   "Suspense cue on Chinese traditional instruments: slow low dagu drum pulses, erhu tremolo, bowed zhonghu drone, sparse sharp pipa notes, a distant gong, around 80 BPM, dark pentatonic minor, uneasy and watchful, like enemy scouts approaching at dusk; the tension holds without ever breaking into a full battle."),
  ('battle3', '전투 3 — 기병의 돌격',
   "Fast battle music with Chinese war drums: thundering dagu and tanggu drums, rapid pipa strumming, suona horn calls, quick erhu runs and cymbal crashes, around 140 BPM, fierce and heroic pentatonic minor, like a cavalry charge across an open plain; high energy throughout."),
  ('battle4', '전투 4 — 두 대군의 싸움',
   "Epic battle music blending Chinese traditional instruments with a low string orchestra: driving big drums in a galloping 6/8 rhythm, yangqin ostinato, a dizi flute war theme, brass swells and gongs, around 126 BPM, grand and desperate, like two great armies locked in combat."),
  ('duel', '일기토 — 두 장수의 맞대결',
   "Intense one-on-one duel music: a fierce solo pipa with sharp plucks and rolling tremolo, answered by a single big drum and woodblock strikes, short accelerating phrases with sudden stops, around 150 BPM, tense and razor-sharp, like two mounted generals crossing blades while both armies watch."),
  ('siege', '공성 — 성벽을 치는 대군',
   "Heavy siege music: slow pounding war drums like battering rams, deep horns, low sustained strings, a grinding erhu and zhonghu ostinato, gongs and metal strikes, around 100 BPM, relentless and massive, like an army storming the walls of a great city."),
]
if __name__ == '__main__':
    out = os.path.join(ROOT, 'art', 'bgm33'); os.makedirs(out, exist_ok=True)
    P = {k: t + END for k, ko, t in M}
    json.dump(P, open(os.path.join(out, 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, ko, t in M: print(k, '|', ko, '|', len(P[k]))
