# -*- coding: utf-8 -*-
"""v0.33 영상 15편(시대 오프닝 8 · 엔딩 6 · 첫 오프닝 1)의 문구 — 첫 장면 그림(gpt_image_2_6)과 영상(Seedance 2.5 omni_reference).
   python3 tools/vid33_prompt.py        art/vid33/prompts.json 을 쓴다({ key: { 열쇠: 문구 }, vid: { 열쇠: 문구 } } — id 나 주소는 넣지 않는다)
   법(사용자 12-02 00:55): 먹 바탕 + 포인트색 하나만 · 인물은 게임 초상 그대로. 참조 그림(art/ref33)은 그 인물의 포인트색이 그 편의 포인트색과
   같을 때만 넣고, 색이 다른 인물은 참조 없이 먹으로만 그리게 한다 · 글자 · 자막 · 낙관 금지. 영상의 첫 장면은 첫 장면 그림과 같아야 한다.
   관도(200)편은 0.27 에서 만든 것을 그대로 쓴다. 참조 그림과 첫 장면 그림의 id 는 art/vid33_refs.tsv · art/vid33_keys.tsv(이 컴퓨터에만 둔다)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RED, YELLOW, BLUE, GREEN, PURPLE, STAR = 'vermilion red', 'ochre yellow', 'indigo blue', 'jade green', 'royal purple', 'pale ice blue'
def style(accent):
    return ("Traditional East Asian ink-wash painting (sumi-e) on off-white rice paper: bold black brush strokes, dry-brush texture, ink splatter and wash, large areas of empty paper. "
            "Strictly monochrome black, gray and paper white plus ONE accent color only: %s. No other hue anywhere in the picture - no orange, no gold, no brown, no skin pink; "
            "fire, light, banners and cloth are either plain ink or that single accent color. Vertical 9:16 composition. No text, no letters, no calligraphy, no seal stamp, no watermark, no frame." % accent)
def keep(who, plural=False):
    return ("Keep %s exactly as in the reference image%s - the same face, hair and beard, headgear, armor and costume design, painted in the same brush style. " % (who, 's' if plural else ''))
def snd(what, cmd=True):
    return " Sound: %s;%s no narration, no singing, no music with lyrics, no subtitles." % (what, ' short shouted battle commands in Mandarin Chinese;' if cmd else '')
FIRE = " Fire is flat vermilion brushwork with ragged ink edges, without glow, bloom or bright cores."
NIGHT = " Night is shown as gray and black ink wash on the light rice paper; never a pure black screen."
def motion(accent, secs=30):
    return ("Animated ink-wash painting in motion on off-white rice paper: brush strokes bleed, splatter and flow, dry-brush texture, large empty paper areas. Strictly monochrome black, gray and paper white plus ONE accent color only: %s. "
            "No other hue anywhere at any moment - no orange, no gold, no brown; fire and light are drawn in ink or in that single accent color. Keep every character exactly as in the first frame and the reference images (face, beard, headgear, armor, costume). "
            "No text, no letters, no captions, no logo, no watermark. Vertical 9:16. Smooth cinematic camera, %d seconds, " % (accent, secs))
NOGLYPH = " Every banner, flag, map and scroll is blank: no Chinese characters, no letters, no symbols, no emblems, no seals anywhere at any moment." 

V = [
  # ───────── 시대 오프닝 ─────────
  dict(k='era_184', ko='184 황건의 난', accent=YELLOW, refs=['zhangjue'],
       key="Low-angle view of the Yellow Turban leader standing on a rocky outcrop, both arms raised, a ringed staff held high, his ochre-yellow headband and sash streaming in the wind. " + keep('him') +
           "Below and behind him an endless host of peasant rebels with ochre-yellow turbans, spears and farm tools fills the plain to the horizon under a pale empty sky; distant ink mountains.",
       vid="four shots. Shot 1 (0-8s): the Yellow Turban leader on the rock raises his ringed staff, wind whips his yellow headband; the camera rises over his shoulder to reveal the roaring host, yellow turbans like a field of wheat. "
           "Shot 2 (8-16s): the host surges down across the plain, dust rising as gray ink wash. Shot 3 (16-24s): from the opposite side a wedge of imperial heavy cavalry in dark ink armor charges, lances lowered; the two tides collide. "
           "Shot 4 (24-30s): high aerial view, two ink tides crashing, yellow specks scattering; hold on a torn yellow banner in the wind." + snd('wind, a roaring crowd, hooves, war drums')),
  dict(k='era_190', ko='190 반동탁 연합', accent=RED, refs=['lubu', 'dongzhuo'], kref=['lubu'],
       key="The mightiest warrior of the age rides out alone from the gate of a great mountain pass on a black ink warhorse, crescent-bladed halberd leveled, long pheasant plumes and vermilion sashes flying. " + keep('the warrior') +
           "Behind him the towers of the pass; far on the horizon a capital city burns, its flames drawn in vermilion red ink under black ink smoke.",
       vid="four shots. Shot 1 (0-7s): the plumed warrior rides out of the pass gate alone, halberd spinning, plumes and red sashes streaming. Shot 2 (7-15s): three riders drawn only as black ink silhouettes charge him at once - "
           "one with a long glaive, one with a serpent spear, one with twin swords - weapons clash, ink splashes like sparks, he holds all three. Shot 3 (15-22s): the fat tyrant in a fur-trimmed vermilion robe and beaded crown, exactly as in his reference image, stands on a palace terrace with a goblet, laughing, "
           "while the capital burns behind him in vermilion flames. Shot 4 (22-30s): wide view, the coalition's ink banners on the plain facing the pass under smoke; the warrior rears his horse." + FIRE + snd('hooves, clashing steel, a horse neighing, roaring fire, war drums')),
  dict(k='era_194', ko='194 군웅할거', accent=RED, refs=['caocao', 'lubu'], kref=['caocao'],
       key="Night inside a burning walled city: a commander with a vermilion red cape gallops on a black ink horse down a street between blazing wooden gate towers, bent low over the horse's neck with both hands on the reins and looking back over his shoulder; he holds no cup and no weapon. " + keep('the commander') +
           "All flames are drawn in vermilion red ink, smoke in black ink. Deep in the smoke behind him, small cavalry silhouettes led by a rider with long pheasant plumes and a crescent halberd, far away.",
       vid="four shots. Shot 1 (0-8s): the red-caped commander gallops through the burning street, embers swirling, a flaming beam crashes behind him. Shot 2 (8-16s): the plumed warrior with the crescent halberd, exactly as in his reference image, bursts out of the smoke on horseback at the head of his cavalry. "
           "Shot 3 (16-23s): the two forces clash in the gate square; the commander ducks under the halberd and breaks out through the collapsing gate. Shot 4 (23-30s): gray dawn outside the walls - he turns his horse and looks back at the burning city, grim, his cape the only color; ink banners gather around him." + FIRE + NIGHT
           + snd('roaring fire, galloping hooves, collapsing timber, clashing steel')),
  dict(k='era_207', ko='207 삼고초려', accent=BLUE, refs=['zhugeliang'],
       key="A thatched cottage among snow-laden pines and bamboo on a hill. In the open doorway stands a tall young scholar with a tall cap, a white crane-feather fan in his hand, his pale robe trimmed with indigo blue. " + keep('him') +
           "Outside in the falling snow, at the brushwood gate, three small riders in straw cloaks wait patiently, drawn only in black ink. Snow is bare paper; shadows are faint indigo wash.",
       vid="four shots. Shot 1 (0-8s): falling snow; at the brushwood gate three riders in straw cloaks, drawn in black ink, wait; the scholar in the doorway lowers his feather fan and steps aside to let them in. "
           "Shot 2 (8-17s): inside, the scholar unrolls a great map on the floor; rivers appear as flowing indigo brush lines; he sweeps the fan and the land divides into three realms as ink spreads. "
           "Shot 3 (17-24s): a narrow valley of tall dry reeds, enemy cavalry in black ink ride in; on the ridge the scholar lowers his fan and the valley erupts in swirling black ink smoke and white paper sparks, with no colored flame. "
           "Shot 4 (24-30s): he stands on the hill, fan at his chest, robe fluttering, calm, as the snow turns to mist." + snd('howling wind, crunching snow, paper unrolling, distant hooves, a rush of flame', False)),
  dict(k='era_219', ko='219 한중 쟁탈', accent=GREEN, refs=['huangzhong', 'guanyu'], kref=['huangzhong'],
       key="An old general with a long white beard, jade-green cloth under dark ink armor, sits his rearing horse on a mountain summit and raises a broad saber, a great bow on his back. " + keep('him') +
           "Behind him soldiers with ink banners begin to charge downhill; below, an enemy camp in a misty valley. Towering ink mountains, mist as bare paper.",
       vid="four shots. Shot 1 (0-9s): drums; the white-bearded old general raises his saber on the summit and charges straight downhill with his men into the enemy camp. Shot 2 (9-14s): one decisive slash in a camera whip - an enemy banner pole is cut and falls. "
           "Shot 3 (14-24s): ink wash transition to a river in heavy rain: a tall general with a very long black beard, a jade-green robe over armor and a crescent-bladed glaive, exactly as in his reference image, stands on a high bank as the swollen river bursts its dike and floods the enemy camp below in sweeping ink waves. "
           "Shot 4 (24-30s): he stands at the prow of a boat, glaive lowered, over the drowned plain; his green robe is the only color." + snd('war drums, a downhill charge, a blade stroke, pouring rain, a roaring flood')),
  dict(k='era_221', ko='221 이릉대전', accent=RED, refs=['luxun'],
       key="Night on a wooded ridge: a young commander in light armor with vermilion trim raises a short baton as a signal. " + keep('him') +
           "Far below along a forested riverbank stretches an endless line of army camps; the first fires, drawn in vermilion red ink, are beginning to spread from tent to tent. Black ink forest, pale paper river.",
       vid="four shots. Shot 1 (0-8s): hot night wind in the trees; the young commander on the ridge watches the long line of camps along the river and brings his baton down. Shot 2 (8-17s): archers loose fire arrows as vermilion streaks; camp after camp ignites in a chain of fire racing along the riverbank through the forest. "
           "Shot 3 (17-24s): soldiers in black ink flee through burning woods; a white-robed elder lord, drawn only in ink, is hurried away on horseback by his guards. Shot 4 (24-30s): high aerial view, the whole riverbank a ribbon of vermilion fire in the black night; the young commander turns away, cloak in the wind."
           + snd('night insects, wind, bowstrings and whistling arrows, spreading fire, panicked horses')),
  dict(k='era_227', ko='227 출사표', accent=BLUE, refs=['zhugeliang'],
       key="A vast dim throne hall: an older statesman with a tall cap kneels on one knee in three-quarter view, his face visible, and offers a long memorial scroll with both hands; a white crane-feather fan lies beside him; his pale robe is trimmed with indigo blue. " + keep('him') +
           "Far behind, at the top of the steps, a young emperor on the throne drawn only in pale ink. Tall ink pillars, drifting incense smoke as gray wash, bare paper light from a high window.",
       vid="four shots. Shot 1 (0-8s): in the dim hall the statesman offers the long memorial scroll with both hands and bows deeply; its brush lines glow faintly indigo. Shot 2 (8-18s): his army marches along plank roads hanging on sheer cliffs above a roaring gorge, clouds drifting below. "
           "Shot 3 (18-25s): he sits in a small four-wheeled chariot on a high pass, feather fan in hand, and points north as soldiers stream past. Shot 4 (25-30s): beyond the last ridge a wide northern plain opens; wind lifts the ink banners."
           + snd('a brush on paper, marching feet on wooden planks, a river far below, mountain wind, a deep drum', False)),
  dict(k='era_234', ko='234 오장원', accent=STAR, refs=['zhugeliang'],
       key="Inside a dim command tent at night: an aged, gaunt statesman with a tall cap sits before a ring of seven small oil lamps whose flames are pale ice blue, a white crane-feather fan in his hand, his face lit from below. " + keep('him, but older and thinner') +
           "Through the open tent flap, a black ink night sky with a few pale ice-blue stars above a sleeping army camp. Everything else is black ink and bare paper.",
       vid="four shots. Shot 1 (0-9s): autumn wind shakes the tent; the frail statesman tends the ring of seven small lamps with pale blue flames, shielding the central one with his hand. Shot 2 (9-16s): across a dark river a general in black robes, drawn only in ink, watches the sky from horseback. "
           "Shot 3 (16-24s): a great star streaks down across the night sky in pale ice blue and falls behind the camp; the central lamp gutters out; the feather fan slips from his hand. "
           "Shot 4 (24-30s): dawn mist; the army withdraws in silence, a lone four-wheeled chariot with a seated figure at the rear; the enemy riders halt and do not follow." + NIGHT + snd('autumn wind, a flickering flame, a low distant horn, slow marching feet, silence at the end', False)),
  # ───────── 엔딩 ─────────
  dict(k='end_cao', ko='엔딩 조조', accent=RED, refs=['caocao'],
       key="Dawn on a high stone terrace above a great river: a warlord in dark ink armor with a long vermilion red cape stands at the balustrade, raising a wine cup to the sky. " + keep('him') +
           "Far below, an immense host with ink banners and a walled city stretch to the horizon; a pale moon and a few crows in the empty paper sky.",
       vid="four shots. Shot 1 (0-8s): on the high terrace the red-caped warlord raises his wine cup to the sky, wind pulling at his cape, the camera slowly circling him. Shot 2 (8-16s): the view opens over an immense host and a great city, ink banners to the horizon; ministers behind him bow. "
           "Shot 3 (16-24s): he pours the wine on the stones as an offering and laughs. Shot 4 (24-30s): he sits alone on the terrace seat, sword across his knees; crows fly south across a pale moon; the picture fades into bare paper."
           + snd('wind on a high terrace, a distant cheering host, wine poured on stone, crows, a deep bell', False)),
  dict(k='end_liu', ko='엔딩 유비', accent=GREEN, refs=['liubei', 'guanyu'],
       key="A blossoming peach orchard: three men stand around a low altar table and raise their cups together - a gentle lord in a jade-green robe (the first reference image), a tall general with a very long black beard in jade green (the second reference image), and a burly bristle-bearded warrior drawn only in black ink. " + keep('the lord and the long-bearded general', True) +
           "White paper petals drift on the wind; the blossoms are bare paper and pale gray ink, no pink.",
       vid="four shots. Shot 1 (0-8s): in the blossoming orchard the three men raise their cups together and drink; white petals fall. "
           "Shot 2 (8-17s): years later the lord in the green robe walks up palace steps lined with kneeling ministers, his two sworn brothers behind him. Shot 3 (17-24s): at the top he turns; the square fills with farmers and children, not only soldiers; he bows to them. "
           "Shot 4 (24-30s): the three stand together looking over a peaceful land of fields and rivers as petals drift across the paper." + snd('spring wind, cups touching, a cheering crowd, children laughing, a soft bell', False)),
  dict(k='end_sun', ko='엔딩 손씨', accent=RED, refs=['sunquan'],
       key="Seen from behind: the lord of the southland stands at the prow of a great warship, hand on his sword, a long vermilion red cape snapping in the river wind - his face is not shown. Use the reference only for his armor, headgear and cape. "
           "Ahead, hundreds of warships with vermilion pennants emerge from the morning mist on a vast river; the ink clouds above suggest the shape of a crouching tiger.",
       vid="four shots. Shot 1 (0-9s): seen from behind, the lord stands at the prow, red cape snapping, as hundreds of warships with vermilion pennants emerge from the river mist around him. Shot 2 (9-17s): sailors beat great drums; rows of oars strike the water; the fleet surges north. "
           "Shot 3 (17-24s): the fleet arrives beneath the walls of a great northern city and its gates swing open. Shot 4 (24-30s): he steps ashore, still seen from behind, and plants his sword in the ground, river and fleet beyond him; in the ink clouds the shape of a tiger. His face is never shown."
           + snd('river wind, creaking ships, oars, great war drums, a gate opening')),
  dict(k='end_yuan', ko='엔딩 원소', accent=PURPLE, refs=['yuanshao'],
       key="A proud nobleman in ornate dark ink armor with a royal purple mantle rides slowly along the front of an endless army under a great canopy. " + keep('him') +
           "Ranks of infantry and cavalry with a forest of spears and ink banners fill the northern plain to the horizon; generals salute as he passes.",
       vid="four shots. Shot 1 (0-8s): the nobleman in the purple mantle rides slowly along the front of his army under a great canopy; generals salute as he passes. Shot 2 (8-16s): wide view, endless ranks on the northern plain, a forest of spears swaying. "
           "Shot 3 (16-24s): he climbs an altar terrace, receives a carved seal drawn in ink, and raises it; the host roars. Shot 4 (24-30s): his banners rise over the walls of the capital as the clouds part." + snd('a vast army, armor and spears, hooves at a walk, a roaring cheer, great drums')),
  dict(k='end_dong', ko='엔딩 동탁', accent=RED, refs=['dongzhuo'],
       key="A dark throne hall lit by vermilion red lanterns: the fat tyrant in a fur-trimmed vermilion robe and beaded crown sits heavily on the dragon throne with a goblet in his hand, grinning. " + keep('him') +
           "Armored guards in black ink line the hall; ministers press their foreheads to the floor. Deep ink shadows, the lanterns and his robe the only color.",
       vid="four shots. Shot 1 (0-8s): the tyrant sits heavily on the dragon throne, goblet in hand, and slowly lifts his eyes, grinning; ministers press their foreheads to the floor; red lanterns sway. "
           "Shot 2 (8-16s): outside, iron cavalry parade through empty capital streets while people hide behind shutters. Shot 3 (16-24s): back in the hall he throws his head back and laughs; the guards strike their spear butts on the floor. "
           "Shot 4 (24-30s): close on his hand crushing the goblet, wine spilling vermilion; fade to black ink." + snd('armored footsteps, iron hooves on stone, a low laugh in a great hall, spear butts striking the floor, silence', False)),
  dict(k='end_lu', ko='엔딩 여포', accent=RED, refs=['lubu'],
       key="On a hilltop the mightiest warrior rears his black ink warhorse and thrusts his crescent-bladed halberd toward the sky, long pheasant plumes and vermilion sashes streaming. " + keep('him') +
           "Below him a sea of soldiers in black ink kneel and lay down their weapons; storm clouds in ink, bare paper light breaking through.",
       vid="four shots. Shot 1 (0-8s): on the hilltop the plumed warrior rears his horse and thrusts the halberd skyward; lightning drawn in ink splits the clouds. Shot 2 (8-16s): he gallops down through a sea of soldiers who drop their weapons and kneel as he passes. "
           "Shot 3 (16-24s): he rides alone through the great open gate of a capital, plumes streaming. Shot 4 (24-30s): he sits in armor on a plain throne in a vast empty hall, halberd across his knees, a fierce grin; wind stirs his plumes."
           + snd('thunder, a war cry, galloping hooves, weapons dropped on the ground, wind in an empty hall')),
  # ───────── 첫 오프닝 ─────────
  dict(k='intro', ko='첫 오프닝', accent=RED, refs=[],
       key="A huge vermilion red sun sets behind the black ink roofs and gate towers of an ancient Chinese imperial capital; crows wheel in the empty paper sky; "
           "a long torn banner hangs from a pole in the foreground. No people in close view.",
       vid="four shots, no faces in close-up. Shot 1 (0-7s): the huge red sun sinks behind the palace roofs of the ancient capital; crows wheel; the torn banner stirs. Shot 2 (7-14s): a dark palace corridor; an imperial jade seal drawn in ink rests on a table as an armored hand reaches for it and the candles blow out. "
           "Shot 3 (14-22s): a great brush-drawn map of mountains and rivers; small red fires ignite across the provinces, ink banners rise, riders gallop out in four directions. "
           "Shot 4 (22-30s): dawn; three great warlord silhouettes in black ink stand on three hills facing each other across two rivers, cloaks in the wind; hold." + FIRE + snd('crows, wind through an empty palace, a candle blown out, distant war drums, galloping riders', False)),
]
KEYS = [v['k'] for v in V]

# ───────── 고쳐 찍기(12-02): 15편을 본 뒤 — 글자 비슷한 무늬가 크게 나온 세 장면만 짧게 다시 만들어 갈아 끼운다 ─────────
#   intro 의 셋째 장면(지도에 고을 이름 같은 글자 · 깃발의 글자) · 219 의 둘째 장면(잘려 떨어지는 깃발의 큰 글자) · 227 의 첫 장면(두루마리에 빛나는 글자 — 내 문구 'brush lines glow' 탓)
FIX = dict(
  intro_s3_key=("A great hand-painted map of ancient China seen from above at a slight angle, filling the frame: ink-wash mountain ranges, winding rivers and open plains on off-white rice paper, province borders as thin ink lines. "
                "The map is completely blank of writing: no labels, no Chinese characters, no letters, no symbols, no seals. No flags, no fire and no people yet. "
                "Traditional East Asian ink-wash painting (sumi-e): bold black brush strokes, dry-brush texture, gray wash, large areas of empty paper. Strictly monochrome black, gray and paper white - no color at all in this picture. Vertical 9:16 composition. No text, no watermark, no frame."),
  intro_s3=motion(RED, 8) + "one continuous shot: the camera slowly descends over the painted map; small vermilion fires ignite one after another across the provinces; plain vermilion pennants rise on the hilltops; tiny ink riders gallop out along the roads in four directions."
           + FIRE + NOGLYPH + snd('fires igniting one after another, distant war drums, galloping riders', False),
  era_219_s2=motion(GREEN, 6) + "one continuous shot: the white-bearded old general gallops straight on with his pale horse and swings his broad saber in one decisive slash, the camera whip-panning with the blade; a tall enemy banner pole is cut in two and its plain dark ink banner falls to the ground as his riders sweep past into the camp; ink mist rises and covers the frame."
           + NOGLYPH + snd('hooves, one blade stroke, wood cracking, a shout'),
  era_227_s1=motion(BLUE, 8) + "one continuous shot: in the dim hall the statesman offers the long memorial scroll with both hands and bows deeply, holding the bow; the paper of the scroll is plain and unlit, with no visible writing and no glow; incense smoke drifts between the pillars; far behind, the young emperor on the throne leans forward. The camera pushes in slowly."
           + NOGLYPH + snd('a quiet great hall, cloth rustling, one slow deep drum', False),
)

if __name__ == '__main__':
    out = os.path.join(ROOT, 'art', 'vid33'); os.makedirs(out, exist_ok=True)
    P = dict(key={v['k']: v['key'] + ' ' + style(v['accent']) for v in V}, vid={v['k']: motion(v['accent']) + v['vid'] for v in V}, fix=FIX)
    json.dump(P, open(os.path.join(out, 'prompts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k in FIX: print('fix', k, len(FIX[k]))
    for i, v in enumerate(V): print(i, v['k'], v['ko'], '|', v['accent'], '| 그림 참조', ','.join(v.get('kref', v['refs'])) or '-', '| 영상 참조', ','.join(v['refs']) or '-', '|', len(P['key'][v['k']]), len(P['vid'][v['k']]))
