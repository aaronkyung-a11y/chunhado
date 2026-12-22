# -*- coding: utf-8 -*-
"""v0.41 주(州)마다의 평시 음악 13곡의 문구 — elevenlabs_music_v2_5 · 150초 · 연주곡(force_instrumental).
   python3 tools/bgm41_prompt.py        art/bgm41/prompts.json 을 쓴다({ 열쇠: 문구 })
   주군이 머무는 곳의 주에 따라 고른다(ui3d.js ZHOU_OF · bgmForState). 나는 들을 수 없다 — 길이 · 소리 크기 · 끊김만 잰다."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
END = " Instrumental only, no vocals, no spoken words. Keep one steady mood from start to finish so it can loop as game background music; soft natural ending."
M = [
  ('z_si', '사예 — 옛 도읍', "Stately ancient Chinese imperial court music for the map screen of a historical strategy game: bronze bianzhong bells, stone chimes, guqin and slow xiao flute over low strings, about 62 BPM, pentatonic major, solemn, spacious and a little melancholy, like the halls of an old capital whose glory is fading."),
  ('z_yu', '예주 — 중원의 들', "Warm ancient Chinese heartland theme: guzheng melody with erhu answering, pipa arpeggios, light frame drum, about 78 BPM, pentatonic major, broad and settled, like golden wheat fields on the central plain with a walled town in the distance."),
  ('z_yan', '연주 — 일어서는 뜻', "Resolute traditional Chinese theme with quiet ambition: pipa ostinato, low zhonghu line, dizi melody that climbs step by step, soft tanggu drum pulse, about 84 BPM, pentatonic minor turning to major, like a young warlord building his first army."),
  ('z_ji', '기주 — 넓은 하북', "Grand traditional Chinese theme of a rich northern province: full guzheng and yangqin with warm low strings, dignified suona far away, steady big drum on slow beats, about 74 BPM, pentatonic major, proud and wide like a great plain north of the Yellow River."),
  ('z_you', '유주 — 북쪽 끝의 바람', "Cold northern frontier music: morin khuur horse-head fiddle lead, low throat-like string drone without any voice, sparse hand drum, wind-like flute overtones, about 66 BPM, pentatonic minor, lonely, vast and proud, like snow blowing over the northern border and distant horsemen."),
  ('z_bing', '병주 — 산과 관문', "Rugged mountain frontier theme on Chinese traditional instruments: zhonghu and sanxian with rough plucks, slow frame drum, distant horn, about 72 BPM, pentatonic minor, stern and weathered, like fortresses along bare ridges where cavalry is raised."),
  ('z_qing', '청주 — 바닷가의 아침', "Bright coastal theme on Chinese traditional instruments: dizi bamboo flute lead over rippling guzheng like waves, light bells, soft hand drum, about 88 BPM, pentatonic major, fresh and open, like morning on the eastern sea with fishing boats and salt wind."),
  ('z_xu', '서주 — 강과 다리의 고을', "Gentle yet uneasy traditional Chinese theme: erhu lead with tender long notes, pipa and soft guzheng, sparse woodblock, about 70 BPM, pentatonic mix of major and minor, like a prosperous town of rivers and bridges that everyone wants to take."),
  ('z_liang', '양주(涼) — 서쪽의 먼 길', "Silk Road frontier theme: plucked barbat-like pipa with exotic ornaments, bili reed pipe, hand drum and small camel bells, about 90 BPM, minor pentatonic with a western Asian color, free and dusty, like riders crossing the desert corridor of the far west."),
  ('z_yi', '익주 — 안개 낀 촉의 산', "Misty mountain theme of ancient Sichuan: guqin with xiao flute, dripping-water plucks of guzheng, soft bronze gong, about 64 BPM, pentatonic major with wistful turns, deep green and hidden, like a land of terraces and cloud behind steep plank roads."),
  ('z_nan', '남중 — 밀림의 북소리', "Southern jungle theme in an ancient Yunnan style: hulusi gourd flute lead, bamboo xylophone patterns, bronze drums and shakers in a light dance rhythm, about 98 BPM, pentatonic major, humid, playful and mysterious, like villages deep in tropical forest."),
  ('z_jing', '형주 — 큰 강이 만나는 곳', "Elegant traditional Chinese theme of scholars and rivers: guzheng in flowing patterns, dizi and erhu in duet, light yangqin, about 76 BPM, pentatonic major, refined and flowing, like boats at dusk on a wide river beside a city of learning."),
  ('z_yang', '양주(揚) — 강남의 물길', "Jiangnan water-country theme in silk-and-bamboo ensemble style: dizi, pipa, sanxian and small percussion with quick graceful ornaments, about 94 BPM, pentatonic major, bright, supple and spirited, like warships and willow banks on the lower Yangtze."),
]
if __name__ == '__main__':
    out = os.path.join(ROOT, 'art', 'bgm41'); os.makedirs(out, exist_ok=True)
    json.dump({k: t + END for k, ko, t in M}, open(os.path.join(out, 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, ko, t in M: print(k, '|', ko, '|', len(t + END))
