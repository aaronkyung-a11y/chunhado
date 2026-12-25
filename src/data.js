/* ===== 천하도 — 정적 데이터 ===== */
var GAME_VERSION = 'v0.55.1';
var SAVE_KEY = 'chunhado_save_v2';
var FEEDBACK_URL = 'https://docs.google.com/forms/d/e/1FAIpQLScDCwaLuZ5m6TpVGFi9_PgMuohOMRTOMQyjCqONB5TcSc8UpA/viewform';      // v0.34(28): 의견 보내기(구글 설문 — 이름 · 메일을 묻지 않는다)
var SHARE_URL = 'https://aaronkyung-a11y.github.io/chunhado/';      // 공유(v0.11)로 보내는 주소 — 누구나 열 수 있는 곳
/* SHARE_URL 의 QR(33×33, 줄마다 16진수 · 왼쪽이 높은 자리). 주소를 바꾸면 다시 만들어야 한다(segno 로 만들고 OpenCV 로 읽어 확인) */
var SHARE_QR = ['1fdd8aa7f', '104419d41', '17476ce5d', '17489065d', '1752c425d', '105194141', '1fd55557f', 'd60d00', 'fe189731', '14199266d', '1162454d6', '23bf0a5f', '19d4e47ba', '91f38263', '144c618fe', '991dbfec', 'c5a2e5b9', '16282b66d', '463f9976', '69cc5bbd', '1dc96a5bb', '121beea4d', '13f1ddc06', '1389dfe8f', '10c4667f1', '1b8ab15', '1fda59b54', '1058c7f1e', '1754005f9', '175eb7391', '175044564', '1055d98dc', '1fc6c05ea'];
var SAVE_SLOTS = 6;                      // 직접 저장하는 칸 수(v0.10.1). 자동 저장은 SAVE_KEY 그대로, 직전 판은 SAVE_KEY + '_prev', 칸은 SAVE_KEY + '_s1' …

var UNIT_TYPES = {
  sword:   { name: '검병', g: '검', cls: 'foot',  mp: 12, atk: 0.80, def: 0.85, range: 1, weapon: null,      siege: 0.9, vsBase: 0.9 },
  spear:   { name: '창병', g: '창', cls: 'foot',  mp: 12, atk: 1.00, def: 1.00, range: 1, weapon: 'spear',   siege: 1.0, vsBase: 1.0 },
  halberd: { name: '극병', g: '극', cls: 'foot',  mp: 12, atk: 0.95, def: 1.10, range: 1, weapon: 'halberd', siege: 1.0, vsBase: 1.0 },
  bow:     { name: '노병', g: '노', cls: 'foot',  mp: 12, atk: 0.95, def: 0.80, range: 2, weapon: 'bow',     siege: 0.5, vsBase: 0.9 },
  cav:     { name: '기병', g: '기', cls: 'horse', mp: 16, atk: 1.10, def: 0.90, range: 1, weapon: 'horse',   siege: 0.6, vsBase: 0.7 },
  ram:     { name: '충차', g: '차', cls: 'siege', mp: 10, atk: 0.40, def: 0.95, range: 1, weapon: 'ram',     siege: 8.0, vsBase: 0.3 },      // v0.18: 이동력 9 → 10 · 공성 4 → 8(성의 내구를 두 배로 깎는다)
  trans:   { name: '수송대', g: '수', cls: 'trans', mp: 18, atk: 0.30, def: 0.50, range: 1, weapon: null,    siege: 0.2, vsBase: 0.2 }
};
var COMBAT_TYPES = ['sword', 'spear', 'halberd', 'bow', 'cav', 'ram'];
/* ---------- 수군(v0.45 — 95) ----------
   coast 바다는 뭍에서 이만큼의 칸까지 · step 물에서 물로 한 칸 · in/inRoad 배에 오르기(나루) · out/outRoad 내리기 · heavy 누선 · 기병 · 충차는 물에서 한 칸에 이만큼 더
   portR 물이 이 안이면 나루가 있는 도시 · portMin 그 물이 이만큼은 이어져야(못은 아니다) · toLand 배에서 뭍의 적을 · tower 누선이 뭍의 적을 · fromLand 뭍에서 물 위의 적을(맞붙어) · trans 수송대의 배
   fire 물 위의 불에 입는 피해의 곱 · spread 곁의 배로 옮겨 붙을 확률(%) · fireP 배에 지르는 화공의 성공률 덧셈 · aiRoute AI 가 큰 배를 태우는 물길의 길이(칸) */
var NAVY_K = { coast: 6, step: 1, 'in': 5, inRoad: 2, out: 2, outRoad: 1, heavy: 1, portR: 2, portMin: 30, toLand: 0.75, tower: 0.95, fromLand: 0.8, trans: 0.5, fire: 1.5, spread: 35, fireP: 10, aiRoute: 5, aiFar: 30, counter: 1.15 };
var SHIPS = {
  s1: { name: '주가', han: '走舸', atk: 0.80, def: 0.80, range: 1, siege: 0.4, vsBase: 0.6, beats: 's2', desc: '작고 빠른 배. 어느 부대나 물에 들면 저절로 탄다' },
  s2: { name: '몽충', han: '蒙衝', atk: 1.02, def: 1.00, range: 1, siege: 0.6, vsBase: 0.7, beats: 's3', desc: '소가죽을 씌운 빠른 싸움배. 들이받아 누선의 배허리를 뚫는다' },
  s3: { name: '누선', han: '樓船', atk: 1.12, def: 1.22, range: 2, siege: 1.2, vsBase: 1.0, beats: 's1', desc: '삼층 누각의 큰 배. 느리지만 두 칸 밖까지 쏘고 성도 친다' }
};
/* 수군 적성: 여기 없는 이름은 C. 자료가 있는 사람(강동 · 형주의 수군)은 이름으로, 나머지는 어디서 살았는가로 매겼다 — 강가의 사람 B · 북쪽 뭍의 사람 D */
var NAVY_APT = {}; [['S', '감녕 주유'], ['A', '관우 손소 손책 정보 황개 한당 여범 태사자 하제 동습 채모 장윤 문빙 황조 능조 주태 장흠 진무 여몽 서성 반장 육손 능통 주환 주연 정봉 전종 손환 손견 여대 육항 유찬'], ['B', '장료 유비 장비 진도 조운 주치 손정 오경 손분 유요 장영 번능 우미 설례 허소 시의 엄백호 엄여 허공 추타 전동 왕랑 우번 주흔 유표 괴량 괴월 왕위 이적 한숭 부손 왕찬 채중 채화 이엄 곽준 소비 진취 황충 유반 한현 오의 장소 장굉 화흠 좌자 사마휘 우길 고옹 만총 노숙 대교 제갈근 감택 위연 형도영 김선 손권 관평 사마의 서서 방통 유파 제갈량 마량 유봉 마속 서곤 오국태 채부인 교현 손익 소교 원씨 보즐 반준 뇌서 최주평 번씨 서씨 보연사 서모 손상향 오찬 부동 한기 손교 설종 왕쌍 손노반 조무 유기 유종 낙통 주거 장온 제갈각 손등 손준 손침 육개 주이 손휴 손호 사섭 사일 사무 사휘 오거'], ['D', '조조 하후돈 하후연 조인 조홍 악진 이전 전위 순욱 정욱 우금 모개 사환 조순 여포 고순 진궁 송헌 위속 후성 성렴 초선 장막 학맹 조성 원소 전풍 저수 심배 봉기 곽도 순심 신평 진림 허유 안량 문추 장합 고람 국의 순우경 원담 장의거 한맹 여광 여상 고간 마연 장개 원희 견초 신비 공손찬 전예 엄강 공손속 단경 전해 관정 추단 공손도 공손강 유의 공손공 공손모 장양 동소 설홍 휴고 등룡 이각 곽사 장제 번조 가후 장수 이몽 왕방 양봉 한섬 서황 이별 호봉 이감 호진 동승 단외 종요 호거아 마등 마초 방덕 마철 마휴 한수 성공영 염행 양추 후선 성의 정은 장연 황보숭 주준 전주 선우보 관녕 병원 왕렬 장세평 답돈 순유 곽가 가규 미형 한호 진군 여령기 조범 유도 원상 조비 조창 학소 곽회 양수 여건 필심 변씨 엄씨 최염 유씨 추정 추씨 마운록 마완 채염 조아 당희 복황후 조휴 장기 두기 두습 조엄 양부 왕릉 견씨 노육 곽여왕 조진 온회 고유 조앙 저곡 유정 왕이 사마부 하후상 서막 유방 장춘화 윤봉 손자 포훈 가비능 장기영 신헌영 조식 왕창 하후패 하후덕 왕숙 철리길 월길 하후무 조절 진태 호준 관구검 동탁 장각 장보 장량 장만성 파재 정원지 등무 하진 노식 왕윤 정원 한복 유우 유대 공주 교모 포신 왕광 장초 화웅 이유 서영 우보 동민 이숙 채옹 반봉 경무 조예 사마랑 주령 양습 조상 하후현 사마사 사마소 종회 석포 가충 양호 두예 손례 공손연']].forEach(function (x) { x[1].split(' ').forEach(function (n) { NAVY_APT[n] = x[0]; }); });
var APT_IDX = { spear: 0, halberd: 1, bow: 2, cav: 3, ram: 4 };
var APT_MUL = { D: 0.72, C: 0.85, B: 0.95, A: 1.05, S: 1.15 };      // v0.45: D 는 수군 적성에만 있다
var APT_RANK = { D: -1, C: 0, B: 1, A: 2, S: 3 };
var WEAPON_NAMES = { spear: '창', halberd: '극', bow: '노', horse: '군마', ram: '충차', s2: '몽충', s3: '누선' };

/* 병과 상성: COMPAT[공격][방어] */
var COMPAT = {
  spear:   { cav: 1.2, halberd: 0.85 },
  halberd: { spear: 1.2, cav: 0.85 },
  cav:     { halberd: 1.2, spear: 0.85 }
};
var VS_TYPE = { bow: 1.1, sword: 1.1, trans: 1.5, ram: 1.1 };      // v0.35(31): 충차 1.3 → 1.1(성에서 나온 부대에 한두 번에 무너졌다)   // 근접으로 맞을 때 약한 병과

/* 이동 비용 [foot, horse, siege] */
var MOVE_COST = { p: [3, 3, 4], f: [5, 7, 8], h: [5, 6, 8], d: [4, 4, 5] };
var ROAD_COST = [2, 2, 2];      // 길의 칸값: 보병 · 기병 · 수레. v0.18: 수레(충차)도 길에서는 2(전에는 3 — 이웃 거점까지 보병의 두 배 가까이 걸렸다)
/* 성역: 성 둘레 이만큼의 칸. v0.8부터 이동을 막지 않는다 — 이름(○○ 성역)과 고리 표시, 긴장한 음악의 기준으로만 쓴다 */
var ZONE_R = 2;
var TERRAIN_NAME = { p: '평지', f: '숲', h: '구릉', d: '황무지', w: '강', m: '산', s: '바다', x: '변경' };
var TERRAIN_DESC = {
  p: '이동이 쉽다. 기병이 평지의 적을 치면 +10%, 기병 전법은 10% 더 세고 잘 통한다(+5).', f: '이동이 느리다(기병은 더 느리다). 받는 피해 -15%(화살은 -15% 더). 기병은 -15%, 기병 전법은 덜 통한다(-10).', h: '이동이 느리다(기병은 더 느리다). 받는 피해 -15%. 기병은 -15%.',
  d: '조금 느리다.', w: '배를 타고 다닌다. 배에 오르고 내리는 데 이동력이 들지만, 타고 나면 큰길의 두 배로 빠르다. 물 위에서는 병과가 아니라 배와 수군 적성으로 싸운다.', m: '지나갈 수 없다.', s: '배로 다닌다. 바다는 뭍에서 여섯 칸 안까지만 나갈 수 있다.', x: '지나갈 수 없다.'
};
/* 지형이 싸움에 미치는 값(v0.15)
   ELEV_K: 높이 한 단(지도 높이 0.1) 차이에 피해 ±step, max 단까지
   TERR_K: cover 숲 · 구릉의 적 / forestShot 숲 속의 적을 쏠 때 더 / riverDef 강 위의 적 / riverAtk 강 위에서 칠 때 / cavPlain 기병이 평지에서 평지의 적을 / cavRough 기병이 숲 · 구릉에서, 또는 숲 · 구릉의 적을 */
var ELEV_K = { step: 0.06, max: 3 };
var TERR_K = { cover: 0.85, forestShot: 0.85, riverDef: 1.2, riverAtk: 0.7, cavPlain: 1.10, cavRough: 0.85,
  cavTacPlain: 1.10, cavTacOpen: 5, cavTacForest: -10 };      // v0.30 기병 전법: 평지에서 평지의 적에게 피해 ×cavTacPlain · 성공률 +cavTacOpen / 내가 숲이거나 적이 숲이면 성공률 cavTacForest(쓸 수는 있다) / 강 위에서, 강 위의 적에게는 못 쓴다(noRiver)

/* v0.30 관직: 공적 RANK_STEP 마다 한 품계, 품계마다 지휘 한도 +RANK_CAP(0.29 까지의 '공적 400마다 +500, 6000까지'와 같은 값). 군주는 관직이 아니라 작위(TITLES — [도시 수 이상, 이름], 표시뿐) */
var RANKS = ['무관', '사마', '도위', '교위', '중랑장', '비장군', '편장군', '아문장군', '정로장군', '진군장군', '전장군', '거기장군', '대장군'];
/* v0.41(80) "문관은 공적 올라기가 어려워보이는데": 싸움은 칠 때마다 공적이 오르는데, 내정은 일을 맡는 순간 한 번뿐이었다(공사 · 연구에 묶여 있는 동안은 0).
   job 공사 · 연구에 묶여 있는 턴마다 · gov 태수(자동으로 다스리는 사람도) · adv 군사 · corps 군단장 — 달마다 · civ 문관이 내정 · 외교 · 탐색으로 얻는 공적의 배수 */
var MERIT_K = { job: 8, gov: 15, adv: 30, corps: 30, civ: 1.25 };
var RANK_STEP = 400, RANK_CAP = 500;
/* v0.36 관직(50): 두 줄기 — 무관(RANKS) · 문관(RANKS_CIV). RANK_FREE 품계까지는 공적만 차면 저절로 오르고(자리 수 없음), 그 위는 임명한다.
   RANK_SEATS = 품계마다 줄기마다의 자리 수(0 = 제한 없음) · RANK_BONUS = 그 품계의 능력 덤(무관은 통솔 · 무력, 문관은 지력 · 정치 — 능력값에 그대로 더하고 뺀다, 보물과 같다)
   지휘 한도의 덤(품계 × RANK_CAP)은 무관만 끝까지 받는다(문관은 RANK_FREE 품계의 몫까지). 군주는 관직이 없다(공적만큼의 지휘 한도는 그대로). */
var RANKS_CIV = ['서좌', '주부', '종사', '공조', '별가', '장사', '간의대부', '태사령', '시중', '어사중승', '상서령', '사도', '승상'];
var RANK_FREE = 3;
var RANK_SEATS = [0, 0, 0, 0, 6, 4, 4, 3, 3, 2, 2, 1, 1];
var RANK_BONUS = [0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 5];
var RANK_STAT = { m: ['ldr', 'war'], c: ['int', 'pol'] };
/* v0.36 보수(15): 달마다 무장 한 사람에게 base + per × 품계(군주는 받지 않는다). 그 무장이 있는 도시의 금에서 나가고(관문 · 출진 · 이동 중이면 가장 가까운 내 도시),
   모자라면 품계가 높은 사람부터 주고 못 받은 사람은 충성 −loy */
var PAY_K = { base: 8, per: 4, loy: 2 };
/* v0.36 포로(39): 달마다 한 사람에 keep 의 금(가둔 성에서). 달아날 확률(%/달) = 가둔 달수 × per(hi 까지), 그 성이 유지비를 대지 못한 달에는 broke */
var CAPTIVE_K = { keep: 10, per: 0.5, hi: 4, broke: 25 };
/* v0.36 징병 한도(2): 성의 크기마다의 기본 × 병영 단계의 곱. 이 위로는 징병하지 못한다(부대가 들어와 넘는 것은 된다) */
var TROOP_CAP = { S: 50000, M: 70000, L: 100000 }, TROOP_CAP_LV = [0, 1, 1.25, 1.5], TROOP_CAP_MORE = 0.2;      // TROOP_CAP_MORE(v0.39 — 58): 다 지은 병영이 하나 더 있을 때마다 한도에 더하는 몫   // v0.39(57): "전체적으로 좀 작은 것 같은데" — 0.36 ~ 0.38 은 30,000 · 40,000 · 50,000
/* v0.36 시설 올리기(16): 옆의 시설을 삼키지 않고 금과 시일로(짓기와 같은 셈).
   v0.38(53) 훨씬 어렵게 — 시설의 갈래마다 [0, Lv1→2, Lv2→3]: cost 금 · build 공사량 · pol 맡는 무장 가운데 가장 높은 정치가 이만큼은 되어야 한다(def = 그 밖의 시설).
   aiKeep: AI 는 값을 치르고도 이만큼의 금이 남을 때만 올린다.   (0.36 ~ 0.37: 모든 시설 금 400 · 800 / 공사량 500 · 800 / 조건 없음)
   v0.39(61) "지나치게 어렵다. 이전으로 돌려라" → 0.37 의 값 그대로. 갈래마다 값을 줄 수 있는 틀은 둔다.
   UP_K38 = 0.38 의 값(옛 저장에서 그 값으로 올리던 시설을 알아보고, 더 낸 금을 돌려주는 데만 쓴다) */
var UP_K = { cost:  { def: [0, 400, 800], market: [0, 400, 800], farm: [0, 400, 800] },
             build: { def: [0, 500, 800], market: [0, 500, 800], farm: [0, 500, 800] },
             pol:   { def: [0, 0, 0],     market: [0, 0, 0],     farm: [0, 0, 0] }, aiKeep: 300 };
var UP_K38 = { cost:  { def: [0, 1500, 4000], market: [0, 3000, 8000], farm: [0, 3000, 8000] },
               build: { def: [0, 1000, 2000], market: [0, 2000, 4000], farm: [0, 2000, 4000] } };
var TITLES = [[20, '황제'], [12, '왕'], [7, '공'], [4, '주목'], [2, '자사'], [0, '태수']];
/* v0.39(59) 임명의 한계: 조정이 있는 동안(COURT_END 년 전이고 황제를 칭한 세력이 없을 때) 군주의 작위가 임명할 수 있는 품계의 위를 정한다(무관 · 문관 같은 품계).
   조정이 없으면 누구나 끝까지 임명한다. 이미 앉은 사람은 내리지 않는다 */
var RANK_BY_TITLE = { '태수': 4, '자사': 6, '주목': 8, '공': 10, '왕': 12, '황제': 12 };
var COURT_END = 220;
/* v0.30 태수: 능력이 70 을 넘는 만큼 × k(lo ~ hi) — 정치 → 금 · 병량 수입, 통솔 → 성의 방어. 매력이 chaOrder 이상이면 징병으로 깎이는 치안이 orderCut 만큼 덜하다 */
var GOV_K = { k: 0.004, lo: 0, hi: 0.12, chaOrder: 80, orderCut: 3 };      // lo 0: 깎이지는 않는다(능력이 70 아래인 태수는 덤이 없을 뿐)
/* v0.30 군단장: 지력이 intFrom 을 넘는 만큼 ÷ intDiv 를 군단의 행동력에(매력 ÷ 5 에 더해) · 통솔이 ldrFrom 을 넘는 만큼 ÷ ldrDiv(morMax 까지)를 군단이 내는 부대의 기력에 */
var CORPS_LEAD = { intFrom: 60, intDiv: 5, ldrFrom: 70, ldrDiv: 5, morMax: 6 };
/* v0.30 난이도: 플레이어가 있는 판의 AI 세력에게만 건다. inc = 금 · 병량 수입의 곱 · draft = 징병 수의 곱 · need = 남의 거점을 치러 나설 때 바라는 병력의 곱(작을수록 일찍 나선다 — 대상이 플레이어든 아니든 같다)
   recruit · ploy = 내(플레이어) 등용 · 계략의 성공률에 더하는 값(%p). 전투 피해의 셈은 난이도와 상관없다. G.diff 가 없으면(옛 저장) 보통 */
var DIFF = {
  easy:   { name: '쉬움',   inc: 0.85, draft: 0.85, need: 1.15, recruit: 5, ploy: 5 },
  normal: { name: '보통',   inc: 1,    draft: 1,    need: 1,    recruit: 0, ploy: 0 },
  hard:   { name: '어려움', inc: 1.2,  draft: 1.2,  need: 0.9,  recruit: 0, ploy: 0 }
};
var DIFF_ORDER = ['easy', 'normal', 'hard'];
/* v0.43(99) 강한 경쟁자 — AI 세력에게만
   ratio 병력이 이 배는 되는 이웃만 먹잇감으로 삼는다 · preyTurns 한 번 정하면 이만큼은 그 상대에 매달린다(그 사이 병력의 비가 drop 아래로 떨어지면 그만둔다)
   score 먹잇감의 성에 주는 과녁 점수 · need 먹잇감을 칠 때 바라는 병력의 곱
   reach 힘을 모을 수 있는 도시: 내 땅으로 이어진 길이 이 칸 수 안 · ap 여러 부대를 한꺼번에 낼 행동력(모자라면 내정을 줄이고 모은다)
   apFree · apCity · apMax 큰 세력의 행동력: 도시가 apFree 개를 넘으면 한 개마다 +apCity(위 160 → apMax) — 사람은 군단마다 행동력이 따로 있는데 AI 는 한 주머니뿐이라, 클수록 내정에 다 쓰고 나설 힘이 없었다
   rest 남의 거점을 빼앗은 뒤 이만큼은 새 싸움을 벌이지 않는다(숨 고르기 — 이미 가고 있는 부대는 그대로) · ripe 판이 열리고 이만큼 지나야 need 가 다 듣는다(처음에는 early 배)
   lone 성이 하나뿐인 세력이 싸우러 나설 때 남기는 몫 ·
   me 사람을 먹잇감으로 삼는 것은 판이 열리고 이만큼 지난 뒤부터(난이도마다) — 그때까지는 0.42 처럼 한 성씩 따로 온다
   lean 후방의 병력을 보낼 때 먹잇감과 맞닿은 성을 이 칸 수만큼 가깝게 친다
   yield* 항복: 달마다 · 도시 yieldCities 개 아래 · 병력이 yieldRatio 배 넘는 이웃에게 · yieldP % */
var RIVAL_K = { ratio: 1.1, drop: 0.85, preyTurns: 12, score: 25, need: 0.8, reach: 42, ap: 50, apFree: 6, apCity: 8, apMax: 230, yieldCities: 1, yieldRatio: 4, yieldP: 10, lean: 15, rest: 5, ripe: 72, early: 1.2, war: 12, meek: 0.75, meekMax: 7, meekTop: 9, lone: 0.35, me: { easy: 144, normal: 72, hard: 0 } };
/* 군주의 야심: 클수록 비등한 상대에게도 덤비고, 빼앗은 뒤 덜 쉰다. meek 아래면 먼저 싸움을 걸지 않는다(빈 성은 차지하고, war 턴 안에 저를 친 세력에게는 갚는다), 빈 성은 도시 meekMax 개까지, 갚는 싸움도 meekTop 개까지만 한다. 표에 없으면 AMB_DEF */
var AMB_DEF = 0.85, AMB = { '사섭': 0.4, '조조': 1.3, '손책': 1.3, '원소': 1.25, '손견': 1.2, '여포': 1.2, '사마의': 1.2, '유비': 1.15, '마초': 1.15, '동탁': 1.1, '공손찬': 1.1, '장각': 1.1, '조비': 1.1, '원술': 1, '조예': 1, '유선': 1, '손권': 1, '공손연': 1,
  '원담': 0.9, '원상': 0.9, '이각': 0.9, '곽사': 0.9, '공손도': 0.9, '장수': 0.9, '마등': 0.8, '공손강': 0.8, '유언': 0.75, '하진': 0.7, '정원': 0.7, '엄백호': 0.7, '장로': 0.65, '유표': 0.6, '도겸': 0.6, '유요': 0.6, '장양': 0.6, '유대': 0.6, '유기': 0.6, '공손공': 0.6, '유장': 0.55, '공융': 0.5, '왕랑': 0.5, '한복': 0.5, '유우': 0.5, '공주': 0.5, '유종': 0.4 };
/* 다른 세력의 무장 등용(v0.9). 성공률 = base + (담당 매력−50)×cha + (담당 정치−50)×pol + (내 군주 매력 − 그쪽 군주 매력)×lord − (대상 충성−loy0)×loyK
   + 언변 talker + 대상이 내 군주와 인연이면 bond.  0~max%.  충성이 wall 이상이거나 제 주군과 인연이 있으면 0.
   이 성공률은 '그 달에 응할 확률'이다 — 다른 세력 무장의 마음은 달마다 한 번 정해지고, 한 무장에게는 한 달에 한 번만 권할 수 있다.
   up = 거절한 무장의 충성이 오르는 폭, tighten = 무장이 떠났을 때 그 세력에 남은 무장들의 충성이 오르는 폭(주군의 단속) */
var POACH = { low41: 60, base: 11, cha: 0.5, pol: 0.2, lord: 0.25, loy0: 70, loyK: 2.8, talker: 20, bond: 30, max: 75, wall: 95, up: 3, tighten: 2 };
/* v0.21 재야 · 포로의 등용(0.20 까지: base 35 · cha 0.7 · max 95 · cap 15 · 턴마다 다시 권할 수 있었다). cap = 포로라서 깎이는 값, capLoy = 옛 주군에 대한 충성(60 넘는 만큼)의 몫 */
var RECRUIT = { base: 24, cha: 0.6, pol: 0.2, lord: 0.4, cap: 6, capLoy: 0.8, min: 3, max: 88 };
/* AI 가 다른 세력의 무장에게 권하는 빈도: 턴마다 tryPct% 의 확률로 한 번, 성공률이 min% 이상인 대상에게만.
   spare = 무장이 이 수 이하(군주 포함)인 세력의 무장에게는 권하지 않는다(작은 세력이 등용만으로 말라 죽지 않게) */
/* 등용과 옛 관계(v0.11): 보내는 무장과 대상의 사이(가장 큰 것 하나) — bond 직접 인연 · lord 옛 주군 · kin 같은 주군과 인연으로 묶인 사이 · vassal 옛 신하 · mate 옛 동료.
   home = 대상이 예전에 이 세력을 섬겼다 · fallen = 멸망한 세력 출신 · grudge = 이 세력이 옛 주군을 참수했다(그 주군과 인연이 있었으면 grudgeCap % 이하).
   poach = 다른 세력의 무장에게 권할 때 위의 값에 곱하는 몫 */
var TIES = { bond: 50, lord: 30, kin: 30, vassal: 20, mate: 12, home: 15, fallen: 10, grudge: -20, grudgeCap: 3, poach: 0.6 };
var POACH_AI = { tryPct: 25, min: 12, spare: 4 };
/* 군사의 조언이 맞을 확률(%) = 군사 지력 − (상대가 더 똑똑한 만큼) × k, min~100.
   v0.10.1: 전에는 '군사 지력 + (군사 지력 − 상대 지력) × k' 라 상대보다 똑똑한 만큼이 더해져 웬만한 군사는 90~100% 였다. 이제 지력이 곧 적중률이다 */
/* 군사의 헌책(v0.11): seeK = 어려운 일(d > 지력)을 놓칠 확률 = (d − 지력) × seeK % · noise = 순위에 섞이는 잡음의 폭(× (100 − 지력) ÷ 50)
   detail · some = 말이 자세해지는 지력의 문턱 · keep = 한 번 한 말을 맨 앞에 다시 세우지 않는 턴 수 · urgent = 그래도 되풀이하는 무게 */
var COUNSEL = { seeK: 2.5, noise: 28, detail: 80, some: 65, keep: 2, urgent: 70, poachMin: 20, deep: 90, sharp: 95 };      // deep(v0.41 — 83): 이 지력부터 형세 · 앞일 · 여러 수를 말한다 · sharp: 적의 규모까지 짚는다
//      // poachMin: 이웃 세력의 무장은 성공률이 이만큼은 되어야 먼저 권한다(낮은 확률의 '응할 것'은 거의 헛짚은 것이다)
var ADVISE = { k: 0.5, min: 50 };
/* 군단(v0.10): 방침 넷, 군단 수의 한도, 군단의 행동력(턴마다 base + 도시 × city + 군단장 매력 ÷ 5, max 까지) */
var CORPS_MAX = 6;
var CORPS_DIR = { dev: '내정', arm: '군비', atk: '공격', sup: '지원' };
var CORPS_AP = { base: 30, city: 12, max: 160, cap: 255 };      // v0.29(43): 턴마다 30 + 도시 × 12 + 군단장의 매력 ÷ 5(많아도 160). 0.28 까지 20 + 도시 × 8(많아도 120) — 군비 방침의 군단은 거의 모든 턴을 행동력이 바닥난 채로 끝냈다
var CORPS_ATK = { mul: 2.0, add: 3000, grow: 1500 };      // 공격에 나서는 문턱: (수비 + grow × 가는 턴 수) × mul × (지키는 장수의 몫) + add

/* 초반 보호(v0.8.1): 처음 PEACE_ALL 턴 동안은 어느 AI 세력도 남이 지키는 거점·시설을 먼저 치지 않는다(빈 성 차지·방어·부대끼리의 싸움은 한다).
   플레이어는 시작 병력이 적을수록 더 오래 보호받는다. 플레이어가 먼저 친 세력에게는 보호가 풀린다.
   PEACE_RAMP: 보호가 끝난 뒤 이만큼의 턴에 걸쳐 'AI 가 플레이어를 칠 때 필요한 병력 우위'가 2.0배에서 1.25배로 내려온다 */
var PEACE_ALL = 9;                                     // v0.8.1~0.9: 12
var PEACE_PLAYER = [[10000, 18], [20000, 12]];      // [시작 병력이 이보다 적으면, 보호 턴 수] — 그 밖은 PEACE_ALL. v0.8.1~0.9: 36 / 24 ('좀 긴 것 같다')
var PEACE_RAMP = 24;

/* 수입과 비용 — v0.8: 수입은 약 2배, 비용은 약 2/3 로. 부지가 1.6배로 늘었으므로(6·8·10 → 10·13·16) 올린 몫은 주로 성의 기본 수입에 두었다(시장·농장 한 곳의 수입은 1.2배).
   (v0.7: 성 기본 금 L300 M220 S150 · 시장 150/250/370 · 성 기본 병량 L1500 M1000 S700 · 농장 1500/2500/3600 ·
          징병 300 · 순찰 100 · 생산 300 · 충차 600(장인 300) · 포상 100 · 합병 150×레벨 · 시설 200~400) */
var MARKET_INC = [0, 180, 300, 440];
var FARM_INC = [0, 1800, 3000, 4400];
var LV_MUL = [0, 1.0, 1.3, 1.6];
var BASE_GOLD = { L: 700, M: 520, S: 360 };
var BASE_FOOD = { L: 4000, M: 2900, S: 2000 };
var FOOD_K = { per: 20, save: 40 };      // v0.41: 열흘에 먹는 병량 = 병력 ÷ per(절량이 있으면 ÷ save) — 셈은 core.js 의 foodPer 한 곳에서만 한다
var DEPUTY_K = 0.5;                      // v0.41(82): 부대의 공격 · 방어에서 '부대에서 가장 높은 사람'의 몫(나머지는 주장). 0.40 까지 0.3
var DEPLOY_FOOD = [9, 18, 27, 36];      // 출진할 때 고르는 군량(턴 수): 90 · 180 · 270 · 360일분(v0.11 — 전에는 60~240일분)
var COST = { draft: 200, patrol: 60, produce: 200, ram: 400, ramInv: 200, s2: 400, s3: 800, reward: 60, merge: 100 };   // merge 는 레벨마다
/* 시설 */
var FAC = {
  market:   { name: '시장',   g: '시', color: '#c9972b', cost: 140, build: 300, desc: '매월 금 수입 +' + MARKET_INC[1] + ' (Lv2 ' + MARKET_INC[2] + ', Lv3 ' + MARKET_INC[3] + ')' },
  farm:     { name: '농장',   g: '농', color: '#6a9a3b', cost: 140, build: 300, desc: '분기마다 병량 +' + FARM_INC[1] + ' (Lv2 ' + FARM_INC[2] + ', Lv3 ' + FARM_INC[3] + ')' },
  barracks: { name: '병영',   g: '병', color: '#a04a3a', cost: 200, build: 400, desc: '징병 가능. 레벨이 오르면 징병량 증가' },
  smithy:   { name: '대장간', g: '야', color: '#5d6d7e', cost: 200, build: 400, desc: '창·극·노 생산. 레벨이 오르면 생산량 증가' },
  stable:   { name: '마구간', g: '마', color: '#8e6b3e', cost: 200, build: 400, desc: '군마 생산' },
  workshop: { name: '공방',   g: '공', color: '#6c5b7b', cost: 270, build: 500, desc: '충차 생산 · 물가의 도시에서는 배(몽충 · 누선)도 만든다', noLv: true },      // noLv(v0.18): 레벨이 없는 시설 — 레벨이 효과에 쓰이지 않는다
  mint:     { name: '조폐',   g: '폐', color: '#d4b04a', cost: 200, build: 400, desc: '인접한 시장의 수입 +50%', noLv: true },
  granary:  { name: '곡창',   g: '곡', color: '#9bb04a', cost: 200, build: 400, desc: '인접한 농장의 수입 +50%', noLv: true }
};
var FAC_ORDER = ['market', 'farm', 'barracks', 'smithy', 'stable', 'workshop', 'mint', 'granary'];
var BASES_OLD = 49;                                         // v0.20: 0.19.1 까지의 거점 수(옛 저장은 이만큼만 가지고 있다)
var BASE_GROW = { '홍농': '장안', '창오': '영릉', '남해': '계양', '교지': '계양',
  '부릉': '강주', '장가': '건녕', '울림': '창오', '여릉': '시상', '건안': '회계', '동야': '회계' };                          // 옛 저장에 덧붙일 때의 주인: 이 성을 쥔 세력(없으면 빈 성)
var MAX_DUR = { L: 3000, M: 2400, S: 1800, G: 2200 };
var DUR_HEAL = { wait: 2, pct: 4 };      // v0.21 성의 내구: 맞지 않은 지 wait 턴이 지나면 턴마다 최대 내구의 pct % 씩 돌아온다
var FAC_HP = 800;

/* 행동력 소모 */
var AP = { develop: 20, merge: 20, draft: 20, patrol: 15, train: 15, produce: 20, trade: 10, search: 15, recruit: 15, reward: 5, move: 10, deploy: 10, gift: 10, treaty: 15 };
/* 외교(v0.14)
   rel0 처음 우호도 · gift* 친선(금 giftGold → 우호 + giftBase + 사신의 정치 ÷ giftPol, 한 세력에 턴마다 한 번)
   truce/ally: 기간(턴) · 받아들일 확률의 바탕(우호도에 더하는 값) · 동맹은 우호 allyRel 이상이어야 청할 수 있다
   envoyK 사신의 능력(정전 = 정치, 동맹 = 매력)이 70 을 넘는 만큼 × 이 값 · powK 힘의 비: 우리가 두 배면 +powK(+powHi 까지), 저쪽이 두 배면 −powK(−powLo 까지) · busy 저쪽이 다른 세력과 싸우는 중이면 더하는 값(warTurns 턴 안에 맞았으면)
   okRel 맺으면 오르는 우호 · refuse 거절당하면 내리는 우호 · cool 다시 청할 수 있을 때까지(턴)
   break* 파기: 그 세력과의 우호 · 다른 모든 세력과의 우호 · 그 세력에 다시 청하지 못하는 턴
   hitRel 칠 때마다 · fallRel 거점을 빼앗으면 · drift 달마다 rel0 쪽으로
   talkMin 설전을 걸 수 있는 가장 낮은 확률 · talkHp 상대의 버티는 힘이 100 이 되는 확률(등용의 설전과 같은 꼴)
   ai*: AI 가 플레이어에게 청해 오는 것 — 달마다 aiAsk% 로, 정전은 우호 aiTruceRel 이상이면서 플레이어보다 약하거나(힘이 aiWeak 배 아래) 다른 싸움에 바쁠 때, 동맹은 우호 aiAllyRel 이상일 때 */
var DIP_K = { rel0: 40, giftGold: 1000, giftBase: 8, giftPol: 10,
  truceTurns: 18, allyTurns: 36, truceBase: -15, allyBase: -40, allyRel: 60, envoyK: 0.4, powK: 20, powLo: 25, powHi: 20, busy: 15, warTurns: 6, askHi: 95,
  okRelTruce: 5, okRelAlly: 10, refuse: 3, cool: 6, breakRel: 40, breakOthers: 10, breakCool: 18,
  hitRel: 2, fallRel: 12, drift: 1, talkMin: 10, talkHp: 60,
  aiAsk: 35, aiTruceRel: 45, aiAllyRel: 75, aiWeak: 0.8,
  /* v0.16 출병 요청: aimTurns 동안 · 받아들일 확률의 바탕 aimBase(우호에 더한다) · 사신은 매력 · 힘의 비는 동맹 ÷ 칠 상대 · 이미 그 상대와 싸우는 중이면 aimWar
     받아들이면 동맹과 그 상대의 우호 −aimRel · AI 의 과녁 점수 +aimScore, 필요한 병력 ×aimNeed · 거절당하면 우호 −aimRefuse, aimCool 턴 뒤에 다시 */
  aimTurns: 9, aimBase: -35, aimWar: 15, aimRel: 10, aimScore: 40, aimNeed: 0.85, aimRefuse: 2, aimCool: 6,
  /* v0.16 AI 끼리: 같은 큰 적(병력이 threat 배 이상인 이웃)을 둔 이웃끼리 달마다 aiPact% 로 정전, 정전 중이면 aiPactUp% 로 동맹 */
  threat: 1.4, aiPact: 25, aiPactUp: 20 };
var PACT_NAME = { truce: '정전', ally: '동맹', coal: '연합' };
/* v0.43(99) 연합 — 도시가 cities(난이도마다. AI 끼리는 ai) 개 이상이고 둘째 세력보다 lead 배 많은 세력이 있으면, 달마다 p % 로 그 이웃(과 이웃의 이웃)들이 맹세를 맺는다
   rel 그 세력과 우호가 이 아래인 세력만 · foe 맹주와의 우호가 이 아래면(원수) 함께하지 않는다 · min 적어도 이만큼 모여야 · max 많아야 이만큼(바로 이웃한 세력부터, 힘 × 야심의 차례로 — 첫째가 맹주) · turns 기한 · cool 흩어진 뒤 다시 모일 때까지
   score · need 연합이 노리는 성의 과녁 점수 · 바라는 병력의 곱 · press 한 세력이 나서면 이 턴 안에는 다른 세력도 나서기 쉽다(need × pressNeed)
   exit 그 세력의 도시가 처음의 이 몫 아래로 줄면 할 일을 다 했다고 흩어진다 · terms 연합에 든 세력에게 정전을 청할 때 확률에 더하는 값 */
var COAL_K = { cities: { easy: 14, normal: 11, hard: 9 }, ai: 16, lead: 1.2, rel: 70, foe: 25, min: 2, max: 6, p: 40, turns: 24, cool: 30, score: 40, need: 0.8, press: 3, pressNeed: 0.85, exit: 0.7, terms: -20 };

/* 전법 */
/* v0.18: 이름을 바꿨다(id 는 그대로) — 이름만 보고 효과가 떠오르도록 한자 두 글자로.
   돌출→격퇴 擊退 · 나선첨→난진 亂陣 · 이단첨→탈기 奪氣 / 갈퀴→견인 牽引 · 횡치→횡소 橫掃 · 선풍→일소 一掃
   화시→화전 火箭 · 관시→관통 貫通 · 난사→전우 箭雨 / 돌격→축출 逐出 · 돌파→관진 貫陣 · 돌진→유린 蹂躪
   han = 한자, tag = 단추에 적는 짧은 효과. 견인은 pull(끌어당김)이 새로 붙었다. 아래 주석의 옛 이름은 그때의 기록이다 */
var TACTICS = {
  /* v0.9.1: 피해 배수를 다시 내렸다(v0.8~0.9: 돌출 1.25 나선첨 1.35 이단첨 1.55 / 갈퀴 1.25 횡치 1.15 선풍 1.05 / 화시 1.1 관시 1.3 난사 1.05 / 돌격 1.3 돌파 1.35 돌진 1.6).
     한 부대만 치는 전법 −4~8%. 성공하면 반격을 받지 않는 갈퀴·돌파는 −19~20%(반격을 피하는 값). 여럿을 치는 횡치·선풍은 그대로(한 부대만 보면 가장 약하다).
     v0.8: 피해 배수를 7~14%(평균 9.7%) 내렸다(v0.7: 돌출 1.35 나선첨 1.5 이단첨 1.8 / 갈퀴 1.35 횡치 1.25 선풍 1.15 / 화시 1.2 관시 1.45 난사 1.15 / 돌격 1.45 돌파 1.5 돌진 1.85).
     great = 대성공일 때 덮어쓰는 효과. fx·gfx = 창에 보여 주는 풀이(성공일 때 / 대성공일 때 더해지는 것) */
  spear: [
    { id: 'dolchul', name: '격퇴', han: '擊退', tag: '한 칸 밀어냄', cost: 10, mult: 1.15, push: 1, need: 'C', great: { push: 2 }, fx: '적을 한 칸 밀어낸다. 뒤가 막혀 있으면 피해 +20%', gfx: '두 칸 밀어낸다', desc: '적을 한 칸 밀어낸다. 뒤가 막혀 있으면 추가 피해. 대성공이면 두 칸.' },
    { id: 'naseon',  name: '난진', han: '亂陣', tag: '혼란에 빠뜨림', cost: 15, mult: 1.3, confuse: 0.35, need: 'B', great: { confuse: 1 }, fx: '적의 진을 흩뜨려 혼란에 빠뜨린다(10일)', gfx: '반드시 혼란', desc: '적을 혼란에 빠뜨린다(기본 35%, 상대의 지력·통솔이 높으면 낮아진다). 대성공이면 반드시.' },
    { id: 'idan',    name: '탈기', han: '奪氣', tag: '기력을 깎음', cost: 20, mult: 1.45, moraleDmg: 15, need: 'A', great: { moraleDmg: 30 }, fx: '적 기력 -15', gfx: '적 기력 -30', desc: '큰 피해를 주고 적 기력을 15 깎는다. 대성공이면 30.' }
  ],
  halberd: [
    { id: 'galkwi',   name: '견인', han: '牽引', tag: '끌어당김 · 반격 없음', cost: 10, mult: 1.0, pull: true, noCounter: true, need: 'C', great: { moraleDmg: 15 }, fx: '한 칸 물러서며 적을 내가 섰던 자리로 끌어당긴다. 반격을 받지 않는다', gfx: '적 기력 -15', desc: '갈고리로 걸어 끌어당긴다 — 내가 한 칸 물러서고 적이 내가 섰던 자리로 온다(내 뒤가 막혔거나 불타고 있으면 끌지 못한다). 반격을 받지 않는다. 대성공이면 적 기력 -15.' },
    { id: 'hoengchi', name: '횡소', han: '橫掃', tag: '양옆의 적도 벰', cost: 15, mult: 1.15, arc: true, need: 'B', great: { side: 1 }, fx: '양옆의 적에게도 피해 80%', gfx: '양옆의 적에게도 피해 100%', desc: '정면의 적과 그 양옆의 적까지 벤다(양옆 80%). 대성공이면 양옆도 100%.' },
    { id: 'seonpung', name: '일소', han: '一掃', tag: '둘레의 적 모두', cost: 20, mult: 1.05, all: true, need: 'A', great: { moraleDmg: 10, moraleAll: 10 }, fx: '주위의 모든 적을 공격한다', gfx: '맞은 적 모두 기력 -10', desc: '주위의 모든 적을 공격한다. 대성공이면 맞은 적 모두 기력 -10.' }
  ],
  bow: [
    { id: 'hwasi',  name: '화전', han: '火箭', tag: '불을 붙임', cost: 10, mult: 1.05, fire: true, need: 'C', great: { fireT: 3, moraleDmg: 10 }, fx: '적이 선 칸에 불(20일)', gfx: '불이 30일 타고 적 기력 -10', desc: '불화살. 적이 선 칸에 불을 붙인다(20일). 대성공이면 30일 타고 적 기력 -10.' },
    { id: 'gwansi', name: '관통', han: '貫通', tag: '뒤의 적도 꿰뚫음', cost: 15, mult: 1.25, pierce: true, need: 'B', great: { side: 1 }, fx: '뒤의 적에게도 피해 80%', gfx: '뒤의 적에게도 피해 100%', desc: '대상과 그 뒤의 적까지 꿰뚫는다(뒤 80%). 대성공이면 뒤도 100%.' },
    { id: 'nansa',  name: '전우', han: '箭雨', tag: '주위의 적도 맞음', cost: 20, mult: 1.0, splash: true, need: 'A', great: { side: 0.8 }, fx: '주위의 적에게도 피해 60%', gfx: '주위의 적에게도 피해 80%', desc: '대상과 그 주위의 적을 함께 공격한다(주위 60%). 대성공이면 주위 80%.' }
  ],
  cav: [
    { id: 'dolgyeok', name: '축출', han: '逐出', tag: '밀어내고 전진', cost: 10, mult: 1.25, push: 1, follow: true, need: 'C', noRiver: true, great: { push: 2 }, fx: '적을 한 칸 밀어내고 그 자리로 전진', gfx: '두 칸 밀어내며 전진', desc: '적을 밀어내고 그 자리로 전진한다. 대성공이면 두 칸.' },
    { id: 'dolpa',    name: '관진', han: '貫陣', tag: '뚫고 지나감 · 반격 없음', cost: 15, mult: 1.1, pass: true, noCounter: true, need: 'B', noRiver: true, great: { moraleDmg: 15 }, fx: '적을 뚫고 반대편으로. 반격을 받지 않는다', gfx: '적 기력 -15', desc: '적을 뚫고 반대편으로 빠져나간다. 반격을 받지 않는다. 대성공이면 적 기력 -15.' },
    { id: 'doljin',   name: '유린', han: '蹂躪', tag: '두 칸 밀고 혼란', cost: 20, mult: 1.5, push: 2, follow: true, confuse: 0.2, need: 'A', noRiver: true, great: { confuse: 0.5 }, fx: '두 칸 밀어내며 전진. 혼란(기본 20%)', gfx: '혼란 확률이 기본 50%로', desc: '적을 두 칸 밀어내며 큰 피해. 혼란(기본 20%, 상대의 지력·통솔이 높으면 낮아진다). 대성공이면 기본 50%.' }
  ],
  /* v0.45 배의 전법: 병과가 무엇이든 배를 탄 동안에는 이 셋을 쓴다(적성도 수군 적성). ship = 이 배들만 */
  ship: [
    { id: 'hwaseon',   name: '화선', han: '火船', tag: '불붙은 배를 보냄', cost: 15, mult: 0.85, fire: true, need: 'C', great: { fireT: 3, moraleDmg: 15 }, fx: '적의 배에 불(20일). 곁에 붙은 배로 옮겨 붙기 쉽다', gfx: '불이 30일 타고 적 기력 -15', desc: '마른 짚과 기름을 실은 배를 적진에 보낸다. 물 위의 불은 곁의 배로 잘 옮겨 붙는다.' },
    { id: 'chunggak',  name: '충각', han: '衝角', tag: '들이받아 밀어냄', cost: 15, mult: 1.3, push: 1, confuse: 0.2, need: 'B', ship: ['s2', 's3'], great: { push: 2, confuse: 0.45 }, fx: '적의 배를 한 칸 밀어내고 흔든다. 뒤가 막혀 있으면 피해 +20%', gfx: '두 칸 밀어내고 더 크게 흔든다', desc: '뱃머리로 적의 옆구리를 들이받는다. 몽충과 누선만 쓸 수 있다.' },
    { id: 'jeophyeon', name: '접현', han: '接舷', tag: '건너가 배를 빼앗음', cost: 20, mult: 1.2, board: 0.25, moraleDmg: 10, need: 'A', great: { board: 0.4, moraleDmg: 20 }, fx: '준 피해의 25%만큼 병사를 얻고 적 기력 -10. 적을 무너뜨리면 그 배를 빼앗는다', gfx: '40%를 얻고 적 기력 -20', desc: '갈고리를 걸고 적의 배로 건너가 싸운다.' }
  ]
};
/* 옛 이름 → id (v0.17 까지의 저장에 남은 지난 열흘의 기록을 다시 보여 줄 때) */
var TACTIC_OLD = { '돌출': 'dolchul', '나선첨': 'naseon', '이단첨': 'idan', '갈퀴': 'galkwi', '횡치': 'hoengchi', '선풍': 'seonpung', '화시': 'hwasi', '관시': 'gwansi', '난사': 'nansa', '돌격': 'dolgyeok', '돌파': 'dolpa', '돌진': 'doljin' };
var TACTIC_BY_ID = {};
(function () { for (var k in TACTICS) TACTICS[k].forEach(function (t) { TACTIC_BY_ID[t.id] = t; }); })();
function tacIdOf(res) { return res && res.kind === 'tactic' ? (res.tacId || TACTIC_OLD[res.tac] || '') : ''; }
var TACTIC_RATE = { D: 47, C: 55, B: 63, A: 71, S: 80 };   // 전법 성공률의 바탕(병과 적성). v0.7: 65/72/80/88 — 그때는 상대를 보지 않았다
/* 전법의 숫자(보통 공격의 피해 = 1, 보통 공격이 받는 반격 = 0.55)
   okCounter: 성공했을 때 받는 반격 · failDmg: 실패했을 때 주는 피해 · failCounter: 실패했을 때 받는 반격 · crit: 대성공 배수(critGod: 명궁·맹진)
   stat: 무장 항의 기울기 — (내 부대 최고 무력×0.6 + 주장 통솔×0.4 − 상대 부대 최고 통솔) × stat, statLo ~ statHi
   v0.12: 실패해도 피해는 보통 공격에 가깝게(failDmg 0.4 → 0.85) — 실패의 값은 기력과 큰 반격으로 치른다.
   v0.9.1~0.11: 0.55 / 0.4 / 0.85 — 성공해도 반격은 보통 공격만큼, 실패는 더 아프게, 무장의 차이는 더 크게.   v0.8~0.9: 0.4 / 0.5 / 0.7 / 1.3(1.43) / 0.6 [−24~+12]   v0.7: 0.25 / 0.6 / 0.4 */
var TACTIC_K = { okCounter: 0.55, failDmg: 0.85, failCounter: 0.85, crit: 1.25, critGod: 1.375, stat: 0.8, statLo: -30, statHi: 15 };

/* 대결(v0.13): 일기토 · 설전의 숫자
   hp 버티는 힘 · rounds 합의 수 · base 한 번의 피해(능력이 같을 때) · pow 능력 비의 지수 · mom 기세 하나의 피해 덧셈 · drawGap 판정에서 비김으로 보는 차(%p)
   read* 기색을 맞게 읽을 확률 = readBase + (내 읽는 능력 − 상대) × readK, readLo~readHi
   싸움터: rate 저절로 벌어질 확률(%) · minWar 그때 두 주장의 무력 하한 · loss/koLoss 진 부대의 병력 손실 · morLose/koMor 기력 손실 · morWin 이긴 쪽 기력 · merit 공적 · koTurns 쓰러졌을 때 혼란(턴)
   신청: ask 드는 기력 · refuse 응하지 않은 부대의 기력 손실 · accBase/accK/accBold 응할 확률 = accBase + (상대 무력 − 내 무력) × accK (+accBold: 맹장)
   설전 등용: talkMin 이 확률(%)부터 걸 수 있다 · talkHp 대상의 버티는 힘 = hp × (1 + (talkHp − 확률) ÷ 100) */
var DUEL_K = { hp: 100, rounds: 5, base: 24, pow: 2.5, mom: 0.12, momMax: 3, drawGap: 6, readBase: 55, readK: 0.5, readLo: 35, readHi: 85,
  rate: 7, minWar: 75, loss: 0.08, koLoss: 0.12, morLose: 25, koMor: 35, morWin: 10, merit: 100, drawMerit: 30, koTurns: 1,
  ask: 10, refuse: 5, accBase: 50, accK: 4, accBold: 20,
  /* v0.16 AI 가 거는 일기토: 주장의 무력이 aiMinWar 이상이고 상대보다 aiLead 넘게 낮지 않으며, 부대의 기력이 ask + aiMorale 이상일 때 aiAsk% 로 */
  aiAsk: 30, aiLead: -3, aiMinWar: 80, aiMorale: 30, talkMin: 10, talkHp: 60 };
/* 수: beats = 이기는 상대 수 · mult = 이겼을 때의 피해 배수 · lose = 졌을 때 맞는 배수(없으면 1) · tie = 같은 수가 만났을 때 [방식, 값]
   방식: both = 서로 값(배수)만큼 친다 · rest = 둘 다 값만큼 회복한다 · clash = 능력으로 겨뤄 이긴 쪽이 값(배수)으로 친다 */
var DUEL_KIND = {
  duel: { name: '일기토', stat: 'war', statName: '무력', read: 'int', unit: '합', order: ['atk', 'def', 'sp'],
    moves: { atk: { name: '맹공', han: '攻', beats: 'sp', mult: 1.0, tie: ['both', 0.6], desc: '필살을 이긴다' },
             def: { name: '방어', han: '守', beats: 'atk', mult: 0.7, tie: ['rest', 6], desc: '맹공을 받아친다' },
             sp:  { name: '필살', han: '必', beats: 'def', mult: 1.6, lose: 1.3, tie: ['clash', 1.2], desc: '방어를 부순다 · 맹공에 약하다' } } },
  talk: { name: '설전', stat: 'int', statName: '지력', read: 'cha', unit: '논', order: ['ri', 'gain', 'tide'],
    moves: { ri:   { name: '도리', han: '理', beats: 'gain', mult: 1.0, tie: ['both', 0.5], desc: '이해를 이긴다' },
             gain: { name: '이해', han: '利', beats: 'tide', mult: 1.0, tie: ['both', 0.5], desc: '시세를 이긴다' },
             tide: { name: '시세', han: '勢', beats: 'ri', mult: 1.0, tie: ['both', 0.5], desc: '도리를 이긴다' } } }
};
/* 계략 */
var PLOYS = [
  { id: 'fire',    name: '화공', cost: 10, desc: '인접한 칸에 불을 지른다. 불 위의 부대는 매 턴 피해를 입는다.' },
  { id: 'confuse', name: '현혹', cost: 15, desc: '적 부대를 혼란시켜 20일 동안 행동하지 못하게 한다.' },
  { id: 'rumor',   name: '허보', cost: 15, desc: '거짓 소식으로 적 부대를 20일 동안 본거지 쪽으로 물러나게 한다.' },
  { id: 'douse',   name: '불 끄기', cost: 10, desc: '자신과 주위 칸의 불을 끈다.' },
  /* v0.30: base · mul 이 있으면 성공률 = base + (내 지력 − 상대 지력) × mul. foe = 적 부대를 고르는 계략(대상 창에 뜬다) */
  { id: 'calm',    name: '수습', cost: 10, desc: '곁(한 칸)에 선 아군 부대들의 혼란 · 허보를 푼다.' },
  { id: 'ambush',  name: '매복', cost: 15, base: 50, mul: 1.5, foe: true, desc: '숲 · 구릉에 숨어 있다가 곁의 적을 기습한다. 통하면 통상 공격의 1.2배를 반격 없이 주고, 적이 혼란에 빠지기도 한다.' },
  { id: 'discord', name: '이간', cost: 20, base: 35, mul: 1.5, foe: true, desc: '적 부대를 속여 곁에 선 제 편을 치게 한다. 맞은 부대와 속은 부대 모두 기력이 떨어진다.' }
];
/* v0.30 새 계략의 숫자: 수습의 성공률 = calmBase + (지력 − 60) × calmInt(20 ~ 95) · 매복의 피해 배수 ambush, 혼란 확률 ambushConf(%, 10일) · 이간으로 제 편을 칠 때의 피해 배수 discord, 두 부대가 잃는 기력 discordMor
   AI: 지력 aiInt 이상인 부대가 aiCalm% · aiAmbush% · aiDiscord% 로 쓴다(성공률이 aiMin% 이상일 때) */
var PLOY_K = { calmBase: 50, calmInt: 1.5, ambush: 1.2, ambushConf: 30, discord: 0.8, discordMor: 8, aiInt: 70, aiCalm: 70, aiAmbush: 60, aiDiscord: 35, aiMin: 50 };
var PLOY_FOE = [0, 1, 2, 5, 6];                                   // 적 부대를 고르는 계략(PLOYS 의 자리)

/* v0.31 보물과 명마. k = 갈래(w 무기 · h 명마 · b 서책 · s 옥새) — 한 사람이 갈래마다 하나씩 가진다.
   war · int · ldr · pol · cha = 가진 사람의 능력에 더하는 값(100 을 넘을 수 있다). 명마는 능력을 올리지 않는다 — 부대가 궤멸하거나 성이 떨어져도 사로잡히지 않는다(달아날 제 거점이 있을 때).
   own = [[해, 이름], …]: 시대의 해 이하인 마지막 줄의 사람이 그 판에 살아 있으면 그가 쥐고 시작한다. 없으면 at 의 도시에 숨어 있다(탐색으로 찾는다). */
var ITEMS = [
  { id: 'w01', n: '방천화극',   k: 'w', war: 4, own: [[0, '여포']], at: '하비' },
  { id: 'w02', n: '청룡언월도', k: 'w', war: 3, own: [[0, '관우']], at: '강릉' },
  { id: 'w03', n: '장팔사모',   k: 'w', war: 3, own: [[0, '장비']], at: '강주' },
  { id: 'w04', n: '자웅일대검', k: 'w', war: 2, own: [[0, '유비']], at: '성도' },
  { id: 'w05', n: '의천검',     k: 'w', war: 3, own: [[0, '조조']], at: '허창' },
  { id: 'w06', n: '청강검',     k: 'w', war: 3, own: [[208, '조운']], at: '양양' },
  { id: 'w07', n: '고정도',     k: 'w', war: 2, own: [[0, '손견'], [192, '손책'], [200, '손권']], at: '오' },
  { id: 'w08', n: '쌍철극',     k: 'w', war: 3, own: [[0, '전위']], at: '완' },
  { id: 'w09', n: '철척사모',   k: 'w', war: 2, own: [[0, '정보']], at: '시상' },
  { id: 'w10', n: '대부',       k: 'w', war: 2, own: [[0, '서황']], at: '홍농' },
  { id: 'w11', n: '삼첨도',     k: 'w', war: 2, own: [[0, '기령']], at: '수춘' },
  { id: 'w12', n: '유성추',     k: 'w', war: 2, own: [[0, '왕쌍']], at: '천수' },
  { id: 'h01', n: '적토',       k: 'h', own: [[0, '여포'], [199, '관우']], at: '무위' },
  { id: 'h02', n: '적로',       k: 'h', own: [[201, '유비']], at: '신야' },
  { id: 'h03', n: '절영',       k: 'h', own: [[0, '조조']], at: '진류' },
  { id: 'h04', n: '대완마',     k: 'h', own: [], at: '안정' },
  { id: 'b01', n: '맹덕신서',   k: 'b', int: 2, own: [[196, '조조']], at: '업' },
  { id: 'b02', n: '손자병법',   k: 'b', ldr: 3, own: [], at: '건업' },
  { id: 'b03', n: '태평요술',   k: 'b', int: 3, own: [[0, '장각']], at: '남피' },
  { id: 'b04', n: '병법이십사편', k: 'b', ldr: 3, own: [[207, '제갈량']], at: '한중' },
  { id: 'b05', n: '춘추좌씨전', k: 'b', int: 2, own: [[0, '관우']], at: '평원' },
  { id: 'b06', n: '둔갑천서',   k: 'b', int: 3, own: [[0, '좌자']], at: '여강' },
  { id: 'b07', n: '육도삼략',   k: 'b', ldr: 2, own: [], at: '북해' },
  { id: 'b08', n: '전국책',     k: 'b', pol: 3, own: [], at: '장안' },
  { id: 's01', n: '옥새',       k: 's', cha: 5, own: [[191, '손견'], [193, '원술'], [199, '조조'], [220, '조비'], [226, '조예']], at: '낙양' }
];
var ITEM_KIND = { w: '무기', h: '명마', b: '서책', s: '옥새' };
var ITEM_STATS = [['war', '무력'], ['int', '지력'], ['ldr', '통솔'], ['pol', '정치'], ['cha', '매력']];
/* find = 숨은 보물이 있는 도시에서 탐색 한 번에 찾을 확률(%, 안목은 두 배 — 숨은 인재를 찾지 못했을 때 굴린다) · give = 하사하면 오르는 충성 · take = 회수하면 내리는 충성(인연이 있으면 내리지 않는다) */
var ITEM_K = { find: 30, give: 12, take: 20 };

/* v0.31 결혼과 의형제: gold · ap = 맺는 데 드는 금(두 사람이 있는 성) · 행동력 · merit = 의형제를 맺을 수 있는 공적(군주는 따지지 않는다) · age = 혼인할 수 있는 나이
   sup = 곁에서 거들 때의 피해(그 부대 통상 공격의 배수) · wedP = 부부에게 한 해에 아이가 태어날 확률(%) · wifeMax = 그때 아내의 나이 · momSk = 어머니의 특기를 물려받을 확률(%p, 아버지의 것 다음)
   aiP = AI 세력이 해가 바뀔 때 한 쌍을 맺어 줄 확률(%) · aiGold = 그때 성에 있어야 하는 금(gold 의 배수) */
var TIE_K = { gold: 1000, ap: 20, merit: 1200, age: 15, sup: 0.25, wedP: 25, wifeMax: 45, momSk: 20, aiP: 30, aiGold: 3, sworn: 3 };      // v0.37(12): sworn = 의형제 한 무리의 사람 수
/* v0.37(14) 신무장: 직접 만든 무장. n = 한 판에 내보낼 수 있는 수 · sum = 다섯 능력의 합의 위 · lo ~ hi = 능력 하나의 범위 · apt = 적성 점수의 합의 위(S 3 · A 2 · B 1 · C 0) · age = 새 판에서의 나이 · life = 수명(세는나이)의 범위
   por = 초상의 열쇠들(그림 묶음 n37 — 남 20 · 여 10). 특기는 CUSTOM_SK 가운데 하나(없어도 된다) */
var CUSTOM_K = { n: 30, sum: 400, lo: 30, hi: 100, apt: 12, by: 170, byLo: 120, byHi: 225, adult: 15, life: [60, 75], lords: 5, mates: 4, mateMax: 84, calm: 36,
  start: [[219, [18000, 3500, 34000, 2500]], [200, [14000, 2500, 24000, 2000]], [0, [10000, 1800, 18000, 1500]]] };
/* v0.55: by 처음 놓이는 생년(194년에 25세) · byLo ~ byHi 고를 수 있는 생년 · adult 이 나이부터 나온다 · apt 적성 점수(수군까지 여섯의 합 — 0.54 까지는 다섯에 10)
   v0.54: lords 한 판에 나오는 신무장 군주의 수 · mates 부하가 이보다 적으면 둘레의 재야가 따라나서 채운다(가장 높은 능력이 mateMax 까지인 사람) · calm 새로 선 세력은 이 턴까지 다른 세력과 서로 성을 치지 않는다(내가 그 군주면 초반 보호가 이만큼)
   start 시대가 [해]부터면 [병력, 금, 병량, 군마]로 시작한다
   세력의 색(먹 · 주황 · 연두 · 하늘 · 보라 · 분홍 · 남색 · 청록 · 자주 · 금) — 고르지 않으면 그 시대의 세력들과 가장 다른 색 */
var CUSTOM_COL = ['#2b2b2b', '#dd7a22', '#8bb43a', '#5bb5d6', '#7a3fa0', '#e08aa6', '#27408b', '#0f8f7d', '#8e1f4f', '#d4a514'];
var CUSTOM_POR = (function () { var a = [], i; for (i = 1; i <= 20; i++) a.push('n37m' + (i < 10 ? '0' : '') + i); for (i = 1; i <= 10; i++) a.push('n37f' + (i < 10 ? '0' : '') + i); return a; })();
var TIE_NAME = { sworn: '의형제', wed: '부부' };

/* v0.31 싸움터의 설전: ask 드는 기력 · refuse 응하지 않은 부대의 기력 손실 · 응할 확률 = accBase + (상대 지력 − 내 지력) × accK(5 ~ 95)
   morLose · koMor 진 부대의 기력 손실(말문이 막혔을 때 koMor) · morWin 이긴 부대의 기력 · conf 진 부대가 혼란에 빠질 확률(%, 말문이 막혔으면 반드시) · confTurns 그 기간(턴) · merit · drawMerit 공적
   AI: 지력이 aiMinInt 이상이고 상대보다 aiLead 넘게 높으며 기력이 ask + aiMorale 이상일 때 aiAsk% 로 건다
   빼가기 막기: hold = 1 이면 켠다(0 이면 0.30 까지처럼 바로 떠난다 — 화면 시험이 끈다) · holdHp = 권하러 온 사람의 버티는 힘이 100 이 되는 등용 확률(높을수록 버틴다) · holdLoy = 붙잡힌 무장의 충성 · holdMerit = 붙잡은 사람의 공적 */
var TALK_K = { ask: 10, refuse: 5, accBase: 50, accK: 3, morLose: 20, koMor: 30, morWin: 5, conf: 30, confTurns: 1, merit: 60, drawMerit: 20,
  aiAsk: 25, aiLead: 5, aiMinInt: 80, aiMorale: 30, hold: 1, holdHp: 50, holdLoy: 10, holdMerit: 60 };
/* v0.31 항복 권고: cities = 이만큼의 도시만 남은 세력에게 · ratio = 우리 병력이 저쪽의 몇 배 이상
   받아들일 확률 = base + (힘의 비 − ratio) × perRatio(powHi 까지) + (사신의 매력 − 70) × envoyK, hi 까지 · talkMin 부터 설전으로 담판 · talkHp(등용 · 담판의 설전과 같은 꼴)
   cool = 거절당한 뒤 다시 권할 때까지(턴) · refuse = 거절당하면 내리는 우호 · loy = 항복한 무장의 충성 · merit = 사신의 공적 */
var YIELD_K = { cities: 1, ratio: 5, base: 10, perRatio: 2, powHi: 20, envoyK: 0.4, hi: 40, talkMin: 10, talkHp: 60, cool: 9, refuse: 15, loy: 70, merit: 300 };

/* v0.31 기술 연구. type = 바뀌는 병종 · lv = 그 병종의 몇째 단계 · need = 먼저 마쳐야 하는 연구 · fac = 시작하는 도시에 있어야 하는 시설 · gold · turns = 드는 금 · 걸리는 턴 · unit = 마친 뒤의 병종 이름 · sol = 병사 그림(soldiers.js 의 열쇠)
   v0.36(8 · 9): 다섯 병종 모두 두 단계. 금은 1단계 6,000 · 2단계 12,000(0.35 까지 2,000 ~ 3,500). flv = 그 시설의 레벨이 이만큼은 되어야 한다(2단계 — 레벨이 없는 공방은 fac2 의 레벨을 본다).
   맡는 무장: 지력이나 정치가 TECH_K.who[단계] 이상 — 끝날 때까지 그 일에 묶인다(공사와 같다). 2단계의 병사 그림은 1단계의 것을 그대로 쓴다. */
var TECHS = [
  { id: 'xbow',    n: '강노',     type: 'bow',     lv: 1, fac: 'smithy',   gold: 6000,  turns: 12, unit: '강노병',   sol: 'bow1',     desc: '노병의 피해 +10%' },
  { id: 'rep',     n: '연노',     type: 'bow',     lv: 2, need: 'xbow',   fac: 'smithy', flv: 2, gold: 12000, turns: 18, unit: '연노병', sol: 'bow2', desc: '노병이 쏜 뒤 35% 확률로 한 번 더 쏜다(0.5배)' },
  { id: 'armor',   n: '기갑',     type: 'cav',     lv: 1, fac: 'stable',   gold: 6000,  turns: 15, unit: '철기병',   sol: 'cav1',     desc: '기병이 받는 피해 -10%' },
  { id: 'charge',  n: '돌기',     type: 'cav',     lv: 2, need: 'armor',  fac: 'stable', flv: 2, gold: 12000, turns: 18, unit: '돌기병', sol: 'cav1', desc: '기병이 주는 피해 +8%' },
  { id: 'pike',    n: '장창',     type: 'spear',   lv: 1, fac: 'smithy',   gold: 6000,  turns: 12, unit: '장창병',   sol: 'spear1',   desc: '창병이 기병에게 주는 피해 +10%, 기병에게 받는 피해 -10%' },
  { id: 'phalanx', n: '창진',     type: 'spear',   lv: 2, need: 'pike',   fac: 'smithy', flv: 2, gold: 12000, turns: 18, unit: '철창병', sol: 'spear1', desc: '창병이 주는 피해 +8%' },
  { id: 'shield',  n: '큰방패',   type: 'halberd', lv: 1, fac: 'smithy',   gold: 6000,  turns: 12, unit: '대순병',   sol: 'halberd1', desc: '극병이 노병에게 받는 피해 -25%' },
  { id: 'heavy',   n: '중갑',     type: 'halberd', lv: 2, need: 'shield', fac: 'smithy', flv: 2, gold: 12000, turns: 18, unit: '중갑병', sol: 'halberd1', desc: '극병이 받는 피해 -8%' },
  { id: 'treb',    n: '벽력거',   type: 'ram',     lv: 1, fac: 'workshop', gold: 6000,  turns: 18, unit: '벽력거',   sol: 'ram1',     desc: '충차가 세 칸 밖에서도 돌을 던진다(반격을 받지 않는다 · 산을 넘긴다). 떨어져서 칠 때 성의 내구 피해는 0.6배' },
  { id: 'treb2',   n: '대벽력거', type: 'ram',     lv: 2, need: 'treb',   fac: 'workshop', fac2: 'smithy', flv: 2, gold: 12000, turns: 24, unit: '대벽력거', sol: 'ram1', desc: '떨어져서 칠 때 성의 내구 피해 0.6배 → 0.9배' }
];
/* 곱과 확률: xbow 노병의 피해 · rep 한 번 더 쏠 확률(%) · repMul 그 피해 · armor 기병이 받는 피해 · pikeAtk · pikeDef 창병 대 기병 · shield 극병이 노병에게 받는 피해 · trebRange 사거리 · trebMul 두 칸 밖에서 칠 때 내구 피해
   AI: aiFrom 턴부터, 그 시설이 있는 도시의 금이 값의 aiGold 배 이상일 때 aiOrder 의 차례로 — 하나를 마치면 aiGap 턴을 쉰 뒤에 다음 것을 시작한다
       (쉬지 않으면 모든 세력이 123턴에 여섯 가지를 다 마친다 — 재 본 값. 쉬면 가장 빠른 세력이 213턴) */
var TECH_K = { xbow: 1.10, rep: 35, repMul: 0.5, armor: 0.90, pikeAtk: 1.10, pikeDef: 0.90, shield: 0.75, trebRange: 3, trebMul: 0.6, trebMul2: 0.9, phalanx: 1.08, heavy: 0.92, charge: 1.08, who: [0, 70, 80],
  aiFrom: 36, aiGold: 1.25, aiGap: 18, aiOrder: ['xbow', 'armor', 'pike', 'shield', 'rep', 'treb', 'charge', 'phalanx', 'heavy', 'treb2'] };      // v0.36: 값이 세 배가 되어 aiGold 2 → 1.25

/* v0.32 계절 · 날씨 · 바람.
   계절 0 봄(3 ~ 5월) · 1 여름(6 ~ 8) · 2 가을(9 ~ 11) · 3 겨울(12 ~ 2).  바람이 '부는 쪽'은 칸의 여섯 이웃과 같은 차례(0 동 · 1 서 · 2 북동 · 3 북서 · 4 남동 · 5 남서), 이름은 불어오는 쪽으로 부른다(동쪽으로 부는 바람 = 서풍).
   on: 켬(브라우저에서는 1, 규칙 시험(node)에서는 0 — 0 이면 0.31 과 똑같이 돈다. 날씨를 켠 시험은 tests/v32.js 와 WX=1 로 도는 sim · fuzz · zonecheck)
   snowMp 겨울의 이동력 곱 · rainP 계절마다 비 올 확률(%) · snowP 겨울에 눈 올 확률 · windP 계절마다 세기 1 · 2 · 3 의 몫(%) · dirSpan · strSpan 바람의 쪽 · 세기가 바뀌는 간격(턴)
   rainFire 비 · 눈일 때 화공 성공률에서 빼는 값 · windFire 바람을 등졌을 때 세기마다 더하는 값(안고 쏘면 뺀다) · rainBurn 비 · 눈일 때 불이 한 턴에 주는 수명
   windSpread 바람(세기 2)이 부는 쪽의 숲으로 번질 확률 · galeSpread · galeForest 강풍이 부는 쪽 칸(숲)으로 번질 확률 */
/* v0.35 —
   RAM_K.baseCounter: 성이 충차 · 벽력거에 되받아치는 피해의 곱(31)
   FIRE_K(44): pass 지나가는 불 칸마다의 병력 피해 · passM 기력 · stop 불 칸에 멈췄을 때 · mp 불 칸의 이동 비용 덤 · keep 이 피해로는 이 병력 아래로 줄지 않는다
   WAR_K(43 군자금): 값 camp · tower · cheer · forage(금) / cheerM 독려의 기력 · forageK 금 1 에 병량 / campDef 진 안에서 받는 피해의 곱 · campMorale 차례마다 기력
        towerHp · campHp 내구 · towerRange 쏘는 거리(안의 적을 모두) · towerDmg 한 부대에 한 번의 피해 · baseGap 성에서 이만큼 떨어져야 · towerGap 제 망루끼리 · build [지력, 턴] 위에서부터 맞는 것(토목은 0) · siteHp 짓는 중의 내구(다 지었을 때의 몫) · towerPath 길 찾기에서 망루 칸의 값(막힌 칸이지만 돌아갈 길이 없으면 그쪽으로 다가가 부순다) */
var RAM_K = { baseCounter: 0.5 };
var FIRE_K = { pass: 100, passM: 1, stop: 200, mp: 2, keep: 100 };
/* v0.38(54) AI 도 진 · 망루를 쓴다 — gold 출진할 때 싣는 군자금 [싣고도 성에 이만큼 남으면, 싣는 금](위에서부터 맞는 것) · campP 지키러 나간 부대가 진을 칠 확률(%) · siteMax 이보다 오래 걸리는 공사는 벌이지 않는다(턴) · cheer 성을 칠 때 기력이 이 아래면 독려한다(v0.41) · haul 물자만 나르는 수송대의 호위 병력 · haulKeep 그때 성에 남길 병력(v0.41)
   towerP 망루를 세울 확률(턴마다) · towerNear 적 부대가 이 칸 안에 있을 때 · tidyCamp 제 부대가 곁에 없는 진을 걷는 턴 · tidyTower 적이 tidyFar 칸 안에 없는 망루를 걷는 턴 */
var AI_WAR = { gold: [[2000, 700], [1000, 300]], campP: 100, siteMax: 1, haul: 600, haulKeep: 1500, cheer: 45, towerP: 60, towerNear: 4, tidyCamp: 3, tidyTower: 12, tidyFar: 8 };
var WAR_K = { camp: 300, tower: 400, cheer: 100, cheerM: 15, forage: 100, forageK: 3, campDef: 0.85, campMorale: 8, campHp: 400, towerHp: 600, towerRange: 2, towerDmg: [140, 220], baseGap: 3, towerGap: 4, build: [[90, 0], [75, 1], [60, 2], [0, 3]], siteHp: 0.4, towerPath: 40 };
/* v0.41(88) 주(州): 도시 → 주. 관문은 가장 가까운 도시의 것을 따른다(zhouAt). 옛 열세 주 가운데 지도에 있는 열둘 + 익주에서 남중을 떼었다 */
var ZHOU = { jiao: '교주', si: '사예', yu: '예주', yan: '연주', ji: '기주', you: '유주', bing: '병주', qing: '청주', xu: '서주', liang: '양주(涼)', yi: '익주', nan: '남중', jing: '형주', yang: '양주(揚)' };
var ZHOU_OF = { '부릉': 'yi', '장가': 'nan', '울림': 'jiao', '여릉': 'yang', '건안': 'yang', '동야': 'yang', '교지': 'jiao', '남해': 'jiao', '창오': 'jiao', '낙양': 'si', '장안': 'si', '홍농': 'si', '허창': 'yu', '여남': 'yu', '진류': 'yan', '복양': 'yan', '업': 'ji', '남피': 'ji', '계': 'you', '북평': 'you', '양평': 'you', '진양': 'bing',
  '북해': 'qing', '평원': 'qing', '하비': 'xu', '소패': 'xu', '안정': 'liang', '천수': 'liang', '무위': 'liang', '한중': 'yi', '자동': 'yi', '강주': 'yi', '영안': 'yi', '성도': 'yi', '건녕': 'nan', '운남': 'nan',
  '상용': 'jing', '완': 'jing', '신야': 'jing', '양양': 'jing', '강릉': 'jing', '강하': 'jing', '장사': 'jing', '무릉': 'jing', '계양': 'jing', '영릉': 'jing', '수춘': 'yang', '여강': 'yang', '건업': 'yang', '오': 'yang', '회계': 'yang', '시상': 'yang' };
var SEASONS = ['봄', '여름', '가을', '겨울'];
var WIND_TO = ['동', '서', '북동', '북서', '남동', '남서'];
var WIND_NAME = ['서풍', '동풍', '남서풍', '남동풍', '북서풍', '북동풍'];
var WIND_OPP = [1, 0, 5, 4, 3, 2];
var WIND_ANG = [0, 180, -60, -120, 60, 120];                       // 화면에서의 각도(동 = 0, 시계 방향이 +)
var WIND_STR = ['바람 없음', '미풍', '바람', '강풍'];
var WX_K = { on: typeof document !== 'undefined' ? 1 : 0, snowMp: 0.85, rainP: [18, 32, 14, 0], snowP: 30, windP: [[50, 35, 15], [60, 30, 10], [50, 35, 15], [45, 37, 18]], calmP: [12, 15, 12, 8],      // calmP(v0.34): 바람이 없는 때의 몫(%) — 미풍의 몫 안에서
  dirSpan: 3, strSpan: 2, rainFire: 20, windFire: 5, rainBurn: 2, windSpread: 40, galeSpread: 60, galeForest: 90 };

/* 인연: 군주와 깊은 사이인 무장(군주 이름 → { 무장 이름: 사이 }). 그 군주를 모시는 동안 충성이 100 에서 내려가지 않는다.
   v0.23: 군주가 바뀌어도 새 군주가 선대와 한집안이면 선대의 인연이 이어진다(혈연 · 인척은 그대로, 의형제 · 심복은 '세신') — core.js 의 bondUnder
   사이: 의형제 · 혈연(부자·형제·친족, 양자 포함) · 부부 · 인척(처가) · 심복(끝까지 따른 사람) */
var BONDS = {
  '조조': { '하후돈': '혈연', '하후연': '혈연', '조인': '혈연', '조홍': '혈연', '조순': '혈연', '조비': '혈연', '조창': '혈연', '전위': '심복', '허저': '심복',
            '변씨': '부부', '조절': '혈연', '조식': '혈연', '조휴': '혈연', '조진': '혈연', '하후상': '혈연', '하후패': '혈연', '하후무': '혈연', '하후덕': '혈연', '조예': '혈연' },      // v0.17 · v0.23(조예)
  '여포': { '초선': '부부', '엄씨': '부부', '여령기': '혈연', '고순': '심복', '진궁': '심복' },
  '유비': { '관우': '의형제', '장비': '의형제', '간옹': '심복', '진도': '심복', '조운': '심복', '미축': '인척', '손건': '심복', '제갈량': '심복', '유봉': '혈연', '관평': '심복', '관흥': '심복', '장포': '심복', '감부인': '부부', '미부인': '부부', '관색': '심복', '관은병': '심복' },
  '원소': { '원담': '혈연', '원희': '혈연', '원상': '혈연', '고간': '혈연', '안량': '심복', '문추': '심복', '심배': '심복', '유씨': '부부' },
  '공손찬': { '공손속': '혈연' },
  '공손도': { '공손강': '혈연', '공손공': '혈연', '공손연': '혈연' },
  '원술': { '원윤': '혈연', '기령': '심복', '풍씨': '부부', '원씨': '혈연' },
  '손책': { '손권': '혈연', '손정': '혈연', '손분': '혈연', '오경': '혈연', '주유': '의형제', '대교': '부부', '정보': '심복', '황개': '심복', '한당': '심복', '주치': '심복',
            '오국태': '혈연', '손상향': '혈연', '손익': '혈연', '손교': '혈연', '손환': '혈연', '손노반': '혈연', '서곤': '인척', '소교': '인척' },      // v0.17
  '엄백호': { '엄여': '혈연' },
  '유표': { '채모': '인척', '유반': '혈연', '황조': '심복', '채부인': '부부' },
  '마등': { '마초': '혈연', '마철': '혈연', '마휴': '혈연', '마대': '혈연', '방덕': '심복', '한수': '의형제', '마운록': '혈연' },
  '장로': { '장위': '혈연', '노씨': '혈연', '장기영': '혈연' },
  '왕랑': { '왕숙': '혈연' },
  '유장': { '황권': '심복', '장임': '심복', '엄안': '심복', '왕루': '심복', '오씨': '인척' },
  /* v0.23: 다른 시대의 군주들. 뒤에 붙인다(앞의 차례가 바뀌면 '같은 주군과의 인연'을 찾는 차례가 달라진다) */
  '손견': { '손책': '혈연', '손권': '혈연', '손익': '혈연', '손상향': '혈연', '손정': '혈연', '손분': '혈연', '오경': '인척', '오국태': '부부', '정보': '심복', '황개': '심복', '한당': '심복', '조무': '심복', '주치': '심복' },
  '손권': { '노숙': '심복', '여몽': '심복', '육손': '인척', '제갈근': '심복', '주태': '심복', '보연사': '부부', '손등': '혈연', '손휴': '혈연' },
  '동탁': { '동민': '혈연', '우보': '인척', '이각': '심복', '곽사': '심복' },
  '장각': { '장보': '혈연', '장량': '혈연' },
  '유언': { '유장': '혈연' },
  '조비': { '조예': '혈연', '견씨': '부부', '곽여왕': '부부', '사마의': '심복', '진군': '심복' },
  '유선': { '장완': '심복', '비의': '심복' },
  '유우': { '선우보': '심복', '전주': '심복' }
};
/* v0.23 수명: warn = 숨을 거두기 몇 달 앞서 병석에 눕는가(그때 알린다) · old = 옛 저장을 열었을 때, 이미 수명이 지난 사람에게 더 주는 해(1 ~ old 년에 걸쳐 차례로 떠난다)
   add · min = 처형 · 전사한 사람의 수명: max(역사의 해 + add, 태어난 해 + min). 명부를 만들 때(tools/roster23.py 의 LIFE_ADD · LIFE_MIN) 이미 셈해 넣었다 — 여기 값은 도움말과 시험(tests/v23.js)이 본다 */
var LIFE = { warn: 3, old: 5, add: 15, min: 60 };
/* v0.23 후계: 군주가 죽으면 뒤를 잇는 차례 = 정해 둔 후계 → 아들(나이순) → 형제(나이순) → 그 밖의 혈연(매력순. 남자 먼저) → 남(매력 × 2 + 통솔 + 정치가 높은 순. 남자 먼저).
   충성: 새 군주와 인연이 있거나(직접 · 선대의 인연이 한집안으로 이어짐) 이어지면 100 그대로.
   선대와 인연이 있었는데 끊긴 사람 — 한집안(혈연 · 의형제 · 부부 · 인척)은 반드시 kin 만큼, 심복은 bondP% 로 bond 만큼 내린다.
   인연이 없던 사람 — base + (선대 매력 − 새 군주 매력) × cha + (공적이 새 군주보다 높으면 merit) − (미리 정해 둔 후계면 named) % (min ~ max) 로 drop 만큼 내린다.
   그렇지 않고 새 군주의 매력이 upAt 넘게 높으면 upP% 로 up 만큼 오른다. 어느 쪽도 아니면 그대로다. */
/* v0.23 아이: p · lord = 한 해에 아이가 태어날 확률(%, 무장 · 군주) · min ~ max = 아버지의 나이(세는나이) · kids = 한 사람의 자식 수(명부의 자식도 센다) · grow = 장성하는 나이
   boy : girl = 태어나는 아이의 성비(v0.24 — 남 105 : 여 100)
   inh = 아버지를 닮는 몫(나머지는 60 으로 끌린다) · vr = 능력의 들쭉날쭉(±) · life = 수명(세) · skP = 아버지의 특기를 물려받을 확률(%) · skR = 그렇지 않을 때 다른 특기를 얻을 확률(%) */
var BIRTH = { boy: 105, girl: 100, p: 1.5, lord: 4.5, min: 20, max: 50, kids: 3, grow: 15, inh: 0.7, vr: 12, life: [55, 75], skP: 35, skR: 15,
  sk: ['창술', '극술', '궁술', '기마', '결사', '강골', '선견', '야장', '언변', '절량', '상재', '안목'], skip: ['올돌골', '가비능', '금환결', '망아장', '동도나', '아회남', '철리길'] };
var SURN2 = ['제갈', '사마', '하후', '공손', '황보', '태사', '순우', '선우', '관구', '영호', '남궁'];      // 두 글자 성
var KID_NAMES = ('충 안 평 흥 녕 익 광 성 현 무 준 원 기 승 찬 연 수 통 정 화 휘 윤 훈 강 담 소 진 범 표 굉 홍 함 림 집 염 빈 건 규 술 융 택 서 임 철 웅 창 봉 운 백 개 경 근 단 랑 렴 륜 목 민 보 상 석 섭 순 식 악 양 엄 영 예 온 완 요 우 위 은 응 일 재 전 종 주 지 직 참 초 총 추 치 침 탐 태 필 하 한 합 항 해 혁 형 호 환 황 회 효 후 흠 희').split(' ');
var GIRL_NAMES = ('연 란 향 영 옥 월 설 선 은 혜 아 숙 련 빙 교 채 예 완 형 희 화 주 정 소 진 하 미 봉 운 유 경 단 리 매 명 서 수 순 실 애 여 용 윤 인 임 자 지 춘 취 홍 효').split(' ');      // v0.24: 딸의 이름(한 글자)
/* v0.24 공용 초상(그림 묶음 pool — tools/por24_prompt.py): 가장 뛰어난 능력에 맞는 모습 다섯 갈래. 열쇠 = g + m(남)/f(여) + 갈래(1 ~ 5) + 번호(01 ~), 예: gm101 · gf512.
   n = 갈래마다의 장수(남 · 여 같다), key = 갈래를 정하는 능력(같으면 앞의 것). 이 판에서 태어난 아이가 쓰고, 덜 쓰인 그림부터 고른다(core.js 의 poolPick) */
var POOL = { n: [14, 14, 12, 10, 10], key: ['war', 'ldr', 'int', 'pol', 'cha'], name: ['무력', '통솔', '지력', '정치', '매력'] };
var HEIR = { kin: [15, 25], bond: [8, 15], bondP: 70, base: 25, cha: 1.5, merit: 20, named: 10, min: 5, max: 85, drop: [4, 12], upAt: 10, upP: 30, up: [3, 6] };

/* 특기 */
/* v0.18 특기의 짧은 풀이 — 목록의 이름 옆에 곁들인다(18자 안). 자세한 풀이는 SKILLS */
var SKILL_TAG = {
  '돌관': 'ZOC 무시 · 약한 적에 치명', '만부': '약한 적 치명 · 전법 +10%', '쌍절': '창·극 전법 대성공', '맹위': '약한 적에 치명',
  '창술': '창병 전법 대성공', '극술': '극병 전법 대성공', '궁술': '노병 전법 대성공', '기마': '기병 전법 대성공', '맹진': '기병 전법 대성공 +10%', '명궁': '노병 전법 대성공 +10%',
  '호통': '적 기력 −10 더', '연격': '50%로 한 번 더 공격', '강골': '통상 피해 −35%', '견수': '전법 피해 −30%', '결사': '병력 적을 때 피해 −50%', '전광': '50%로 반격을 안 받음', '귀순': '준 피해 10% 흡수',
  '경장': '이동력 +3', '험로': '숲·구릉을 평지처럼', '생포': '사로잡기 2배', '파성': '성 내구 피해 +50%',
  '천기': '지력 낮은 적에 계략 필중', '권모': '계략 성공 +20', '원모': '계략 사거리 +1', '혜안': '계략에 안 걸림', '평심': '현혹·허보 안 걸림', '선견': '지력 낮은 적 계략 무효',
  '응수': '내게 실패한 계략을 되돌림', '파급': '성공한 계략이 옆 적에도', '숙려': '계략 +10일 · 화공 +50%', '염제': '화공 필중 · 피해 2배', '열화': '화공 +20 · 피해 +50%',
  '상재': '금 수입 +20%', '농정': '병량 수입 +20%', '모병': '징병 +50%', '야장': '창·극·노 생산 +50%', '마정': '군마 생산 +50%', '장인': '충차 반값', '토목': '건설 2배 빠름', '절량': '병량 소모 절반',
  '덕치': '징병 치안 하락 절반', '기강': '순찰 효과 2배', '안목': '인재 탐색 2배', '언변': '등용 성공 +20', '경륜': '행동력 회복 +10', '치세': '행동력 회복 +15'
};
var SKILLS = {
  '돌관': 'ZOC를 무시한다. 무력이 낮은 적에게 통상 공격은 크리티컬, 전법은 성공하면 반드시 대성공(성공률 +5).',
  '만부': '무력이 낮은 적에게 통상 공격은 크리티컬, 전법은 성공하면 반드시 대성공이고 피해 +10%(성공률 +5).',
  '쌍절': '창병·극병 전법이 성공하면 반드시 대성공(성공률 +5).',
  '맹위': '무력이 낮은 적에게 통상 공격은 크리티컬, 전법은 성공하면 반드시 대성공(성공률 +5).',
  '창술': '창병 전법이 성공하면 반드시 대성공(성공률 +5).', '극술': '극병 전법이 성공하면 반드시 대성공(성공률 +5).', '궁술': '노병 전법이 성공하면 반드시 대성공(성공률 +5).', '기마': '기병 전법이 성공하면 반드시 대성공(성공률 +5).',
  '맹진': '기병 전법이 성공하면 반드시 대성공이고 피해 +10%(성공률 +5).', '명궁': '노병 전법이 성공하면 반드시 대성공이고 피해 +10%(성공률 +5).',
  '호통': '공격할 때 적 기력을 10 더 깎는다.',
  '연격': '통상 공격 후 50% 확률로 한 번 더 공격한다(두 번째는 0.8배).',
  '강골': '통상 공격으로 받는 피해 -35%.',
  '견수': '전법으로 받는 피해 -30%.',
  '결사': '병력이 30% 이하일 때 받는 피해 -50%.',
  '전광': '통상 공격 시 50% 확률로 반격을 받지 않는다.',
  '귀순': '적에게 준 피해의 10%를 아군 병력으로 흡수한다.',
  '경장': '부대 이동력 +3.',
  '험로': '숲·구릉을 평지처럼 지난다.',
  '생포': '적 무장을 사로잡을 확률 2배.',
  '파성': '거점 내구에 주는 피해 +50%.',
  '천기': '지력이 낮은 적에게 계략이 반드시 성공한다.',
  '권모': '계략 성공률 +20%.',
  '원모': '계략 사거리 +1.',
  '혜안': '적의 계략에 걸리지 않는다.',
  '평심': '현혹·허보에 걸리지 않는다.',
  '선견': '지력이 낮은 적의 계략에 걸리지 않는다.',
  '응수': '자신에게 실패한 계략을 건 쪽에 되돌린다.',
  '파급': '계략이 성공하면 인접한 적 한 부대에도 걸린다.',
  '숙려': '계략 효과가 10일 더 이어지고 화공 피해 +50%.',
  '염제': '화공이 반드시 성공하고 피해 2배. 불 피해를 받지 않는다.',
  '열화': '화공 성공률 +20%, 피해 +50%.',
  '상재': '있는 도시의 금 수입 +20%.',
  '농정': '있는 도시의 병량 수입 +20%.',
  '모병': '징병량 +50%.',
  '야장': '창·극·노 생산량 +50%.',
  '마정': '군마 생산량 +50%.',
  '장인': '충차 생산 비용 절반.',
  '토목': '시설 건설 속도 2배.',
  '절량': '부대의 병량 소모 절반.',
  '덕치': '징병으로 인한 치안 하락 절반.',
  '기강': '순찰 효과 2배.',
  '안목': '탐색으로 인재를 찾을 확률 2배.',
  '언변': '등용 성공률 +20%.',
  '경륜': '세력의 행동력 회복 +10.',
  '치세': '세력의 행동력 회복 +15.'
};

/* 194년 군웅할거 — 세력별 초기 형편 [본거지 병력, 금, 병량, 군마] */
var START = {
  '조조': [16000, 2000, 20000, 3000], '여포': [14000, 1200, 10000, 5000], '유비': [7000, 800, 9000, 800], '도겸': [12000, 3000, 25000, 1000],
  '원소': [20000, 3000, 30000, 3000], '공손찬': [16000, 1800, 18000, 6000], '공손도': [9000, 1500, 15000, 2500], '장양': [7000, 1000, 10000, 1500],
  '공융': [7000, 1800, 14000, 500], '원술': [18000, 3500, 24000, 2000], '손책': [9000, 1200, 12000, 1500], '유요': [11000, 1800, 18000, 800],
  '엄백호': [8000, 1000, 12000, 300], '왕랑': [7000, 1500, 15000, 300], '유표': [15000, 3500, 30000, 1500], '이각': [20000, 2000, 16000, 5000],
  '마등': [12000, 1200, 12000, 8000], '장로': [11000, 1800, 30000, 1000], '유장': [14000, 3000, 35000, 1000]
};
/* v0.33(44) 끝(천하통일)의 글 — 집안(처음 일으킨 사람: facHouse)마다. vid = 그 집안의 끝 영상(없으면 공통 영상 win).
   글은 군주가 바뀌어 있어도(조조 → 조비 · 유비 → 유선 · 손견 → 손책 → 손권) 어색하지 않게 집안의 일로 쓴다. */
var ENDINGS = {
  '조조': { vid: 'end_cao', t: '치세의 능신이요 난세의 간웅이라 불린 사람의 집안이 끝내 천하를 거두었습니다. 높은 대에 올라 잔을 드니, 강과 산이 모두 한 깃발 아래에 있습니다. 재주만 있으면 출신을 묻지 않던 그 뜻대로, 새 나라의 조정은 인재로 가득합니다.' },
  '유비': { vid: 'end_liu', t: '도원에서 맺은 뜻이 마침내 이루어졌습니다. 돗자리를 짜던 이의 집안이 한(漢)의 깃발을 다시 세웠고, 백성은 창을 내려놓고 쟁기를 잡습니다. 어짊으로 얻은 천하입니다.' },
  '손견': { vid: 'end_sun', t: '강동의 범이라 불린 손씨가 장강을 건너 천하를 품었습니다. 대를 이어 닦은 터 위에 선 나라 — 강을 메웠던 싸움배는 이제 물길을 지키고, 남쪽의 쌀이 온 나라를 먹입니다.' },
  '원소': { vid: 'end_yuan', t: '사세삼공의 이름난 집안 원씨가 하북의 대군으로 천하를 눌렀습니다. 가문의 이름이 곧 나라의 이름이 되었습니다. 뒤를 누가 이을지 — 남은 걱정은 그것 하나입니다.' },
  '동탁': { vid: 'end_dong', t: '서량의 철기가 천하를 짓밟았습니다. 누구도 고개를 들지 못하는 세상, 옥좌의 웃음소리만 궁궐에 울립니다. 사람들은 이날을 두려움으로 기억할 것입니다.' },
  '여포': { vid: 'end_lu', t: '천하에 맞설 자 없던 창이 끝내 천하를 얻었습니다. 방천화극 아래 모두가 무릎을 꿇었으나, 넓은 궁에 앉은 사람은 벌써 싸움터의 바람을 그리워합니다.' },
  '원술': { t: '스스로 황제를 일컬어 비웃음을 사던 사람의 집안이 정말로 천하의 주인이 되었습니다. 옥새는 제자리를 찾았다고, 그들은 말합니다. 이제 꿀물이 마를 날은 없을 것입니다.' },
  '공손찬': { t: '흰 말을 탄 장수가 북쪽 끝에서 내려와 천하를 가로질렀습니다. 백마 떼가 지나간 자리마다 그의 깃발이 섰고, 역경의 높은 누각은 이제 온 나라를 내려다봅니다.' },
  '유표': { t: '글 읽는 이들의 땅 형주에서 천하의 주인이 나왔습니다. 싸움을 피해 모여든 선비들이 나라의 기둥이 되었습니다. 지키기만 한다던 집안이 마침내 다 가졌습니다.' },
  '마등': { t: '서량의 기병이 관중을 넘어 동쪽 바다에 닿았습니다. 복파장군의 후예라던 집안이 갈라진 땅을 다시 하나로 묶었습니다. 초원의 바람이 낙양의 깃발을 흔듭니다.' },
  '유언': { t: '천자의 기운이 서려 있다던 익주에서 정말로 천하의 주인이 나왔습니다. 험한 잔도 너머에 틀어박혀 있던 집안이 산을 내려와 모든 땅을 거두었습니다.' },
  '장로': { t: '쌀 다섯 말의 도(道)가 천하에 퍼졌습니다. 길목마다 의사(義舍)가 서고, 나그네는 값을 치르지 않고 밥을 먹습니다. 칼보다 믿음으로 다스리는 나라입니다.' },
  '장각': { t: '「푸른 하늘은 이미 죽었으니 누런 하늘이 서리라」 — 그 말대로 되었습니다. 누런 두건이 온 천하를 덮고, 태평도의 세상이 열렸습니다.' },
  '공손도': { t: '요동의 끝에서 일어난 집안이 바다와 들을 건너 천하를 거두었습니다. 변방의 왕이라 불리던 이름이 이제 온 나라의 이름입니다.' }
};
var ENDING_COMMON = '{n}의 깃발 아래 긴 난세가 끝났습니다. 싸움터였던 들에 다시 씨를 뿌리고, 끊겼던 길에 장사꾼이 오갑니다.';
var FACTION_DESC = {
  '조조': '난세의 간웅. 인재는 최고지만 여포에게 연주를 빼앗겨 진류 하나뿐.', '여포': '천하무쌍. 복양을 차지했지만 물자가 부족하다.',
  '유비': '소패의 작은 세력. 관우·장비가 곁에 있다. 고난도.', '도겸': '풍요로운 서주의 주인. 사방이 강적.',
  '원소': '하북의 패자. 세 도시와 두터운 인재.', '공손찬': '백마장군. 강한 기병과 조운.', '공손도': '요동의 외딴 왕. 멀지만 안전하다.',
  '장양': '병주 진양의 소세력. 고난도.', '공융': '북해의 명사. 문관 위주라 고난도.', '원술': '명문의 야심가. 부유하지만 사방이 적.',
  '손책': '소패왕. 여강에서 강동 제패를 노린다.', '유요': '건업의 양주자사. 태사자가 있다.', '엄백호': '오의 도적 우두머리. 고난도.',
  '왕랑': '회계태수. 외진 곳에서 버틴다. 고난도.', '유표': '형주의 주인. 네 도시와 풍부한 물자.', '이각': '장안과 홍농을 차지한 서량군. 병력은 많고 민심은 없다.',
  '마등': '서량의 기병 군단. 마초·방덕.', '장로': '한중의 오두미도. 험한 지형이 방패.', '유장': '익주의 주인. 풍요롭고 안전하지만 인재가 평범.'
};
/* v0.52: 특기의 이름을 새로 지었다 — 옛 저장과 직접 만든 무장에 적힌 옛 이름을 바꾸는 짝 */
var SK_OLD = {'비장': '돌관', '신장': '만부', '투신': '쌍절', '용장': '맹위', '창장': '창술', '극장': '극술', '궁장': '궁술', '기장': '기마', '기신': '맹진', '궁신': '명궁', '위풍': '호통', '연전': '연격', '금강': '강골', '철벽': '견수', '불굴': '결사', '급습': '전광', '공심': '귀순', '강행': '경장', '답파': '험로', '포박': '생포', '공성': '파성', '신산': '천기', '허실': '권모', '귀모': '원모', '통찰': '혜안', '명경': '평심', '간파': '선견', '반계': '응수', '연환': '파급', '심모': '숙려', '화신': '염제', '화공': '열화', '부호': '상재', '미도': '농정', '명성': '모병', '능리': '야장', '번식': '마정', '발명': '장인', '축성': '토목', '둔전': '절량', '인덕': '덕치', '위압': '기강', '안력': '안목', '논객': '언변', '지도': '경륜', '왕좌': '치세'};
function skNow(k) { return SK_OLD.hasOwnProperty(k) ? SK_OLD[k] : (k || ''); }
