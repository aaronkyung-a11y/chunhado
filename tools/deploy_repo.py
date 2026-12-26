#!/usr/bin/env python3
"""GitHub 저장소에 올릴 폴더를 채운다(커밋·푸시는 따로): python3 tools/deploy_repo.py <저장소 폴더>
   맨 위 = 게임(dist/pwa 그대로: index.html, manifest.webmanifest, sw.js, icons/, res/(v0.55 — 그림 · 음성), bgm/, video/, .nojekyll) → GitHub Pages(main / 루트)가 이것을 내보낸다.
   그 밖 = 소스(src, pwa, tools, tests, build 의 필요한 것, vendor 의 three.js, 그림·소리 기록).
   올리지 않는 것: 그림·소리 원본(art/raw*, audio7/raw — 크고, 작업 번호로 다시 받을 수 있음), 내려받은 주소가 적힌 로컬 기록(*_jobs.tsv 등),
   옛 판 스냅샷(versions/ — 아티팩트에 있음), 시험 화면 그림, 판별 백업(build/*.v0x.*).
   먼저 python3 tools/build.py --pwa 로 dist/pwa 를 만들어 둔다."""
import os, sys, shutil, glob
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
dst = os.path.abspath(sys.argv[1])
assert os.path.isdir(os.path.join(dst, '.git')), dst + ' 는 git 저장소가 아님'
BAD = ('X-Amz-', 'Signature=', 'AWSAccessKeyId', 'Bearer ', 'cloudfront.net', 'api_key', 'secret', 'ghp_', 'github_pat_')
GENERATED = ('src/assets.js', 'src/sprites.js', 'src/map3d.js', 'src/sfxdata.js', 'build/sfxdata.v011.js', 'build/sfxdata.v012.js', 'build/sfxdata.v017.js', 'build/sfxdata.v018.js', 'build/sfxdata.v025.js', 'versions/chunhado-v0.18.scenes.json', 'versions/chunhado-v0.19.scenes.json', 'versions/chunhado-v0.28.scenes.json', 'src/voicedata.js', 'voice/voice41.json', 'src/assets_pool.js', 'src/assets_p253.js', 'src/assets_n37.js', 'src/soldiers.js', 'build/v029/soldiers.js', 'build/v031/soldiers.js', 'index.html')      # base64 가 든 큰 파일: 글자 검사에서 뺀다(사람이 쓴 글이 아님)
files = []                                            # (원본 경로, 저장소 안 경로)
def add(src_rel, dst_rel=None):
    p = os.path.join(ROOT, src_rel); assert os.path.isfile(p), src_rel
    files.append((p, dst_rel or src_rel))
def add_glob(pat, keep=lambda rel: True):
    for p in sorted(glob.glob(os.path.join(ROOT, pat))):
        rel = os.path.relpath(p, ROOT)
        if os.path.isfile(p) and keep(rel): files.append((p, rel))
# 1) 게임
pwa = os.path.join(ROOT, 'dist', 'pwa'); assert os.path.isfile(os.path.join(pwa, 'index.html')), '먼저 tools/build.py --pwa'
for d, _, fs in os.walk(pwa):
    for f in sorted(fs): files.append((os.path.join(d, f), os.path.relpath(os.path.join(d, f), pwa)))
# 2) 소스
for f in ('README.md', 'CHANGELOG.md'): add(f)
add_glob('src/*')
add_glob('pwa/*'); add_glob('pwa/icons/*'); add_glob('pwa/ja/*'); add_glob('i18n/*.tsv'); add_glob('build/v056/*')      # v0.56 일본어
add_glob('tools/*.py'); add_glob('tools/*.sh')
add_glob('tests/*.js'); add_glob('tests/*.py'); add_glob('tests/*.sh')
for f in ('build/terrain.jpg', 'build/patch_v04_ui3d.py', 'build/patch_v04_panels.py'): add(f)
# art/ref33 = 0.33 영상의 참조 그림(게임 초상 — art/fix28 을 JPEG 로) · art/vid33 · art/bgm33 의 prompts.json = 영상 · 음악의 문구(tools/vid33_prompt.py · bgm33_prompt.py 가 쓴 것 — 주소 · id 없음)
add_glob('build/v07/*.py'); add_glob('build/v071/*.py'); add_glob('build/v081/*.py'); add_glob('build/v09/*.py'); add_glob('build/v091/*.py'); add_glob('build/v092/*.py'); add_glob('build/v093/*.py'); add('build/v093/apply.sh'); add_glob('build/v010/*.py'); add('build/v010/apply.sh'); add_glob('build/v0101/*.py'); add('build/v0101/apply.sh'); add_glob('build/v011/*.py'); add('build/v011/apply.sh'); add_glob('build/v012/*.py'); add('build/v012/apply.sh'); add_glob('build/v0121/*.py'); add('build/v0121/apply.sh'); add('build/sfxdata.v012.js'); add('build/sfxdata.v011.js'); add('dev/v012_voice_plan.md'); add_glob('build/v013/*.py'); add('build/v013/apply.sh'); add_glob('build/v014/*.py'); add('build/v014/apply.sh'); add_glob('build/v015/*.py'); add('build/v015/apply.sh'); add_glob('build/v016/*.py'); add('build/v016/apply.sh'); add_glob('build/v017/*.py'); add('build/v017/apply.sh'); add_glob('build/v018/*.py'); add('build/v018/apply.sh'); add_glob('build/v0181/*.py'); add('build/v0181/apply.sh'); add_glob('build/v019/*.py'); add('build/v019/apply.sh'); add_glob('build/v0191/*.py'); add('build/v0191/apply.sh'); add_glob('build/v020/*.py'); add('build/v020/apply.sh'); add('build/v020/terrain.sh'); add_glob('build/v021/*.py'); add('build/v021/apply.sh'); add('build/v021/terrain.sh'); add('build/v021/measure_recruit.js'); add('build/v021/gates.log'); add_glob('build/v022/*.py'); add('build/v022/apply.sh'); add('build/v022/terrain.sh'); add('build/v022/gates.log'); add('build/v022/units.log'); add_glob('build/v0221/*.py'); add('build/v0221/apply.sh'); add('build/v0221/audio.log'); add('build/v0221/por.log'); add_glob('build/v023/*.py'); add('build/v023/apply.sh'); add('build/v023/roster.log'); add_glob('build/v024/*.py'); add('build/v024/apply.sh'); add('build/v024/roster.log'); add('art/por24_out/crops.tsv'); add_glob('build/v025/*.py'); add('build/v025/apply.sh'); add('build/v025/roster.log'); add('build/v025/audio.log'); add('art/por25_out/crops.tsv'); add('audio25/jobs.tsv'); add('build/sfxdata.v025.js'); add_glob('build/v026/*.py'); add('build/v026/apply.sh'); add('build/v026/pack.log'); add('build/sw.v025.js'); add_glob('build/v027/*.py'); add('build/v027/apply.sh'); add_glob('build/v028/*.py'); add('build/v028/apply.sh'); add('build/v028/por/make.sh'); add_glob('art/ref28/*.jpg'); add_glob('build/v0281/*.py'); add('build/v0281/apply.sh'); add_glob('art/ref29/*.jpg'); add_glob('build/v029/*.py'); add('build/v029/apply.sh'); add('build/v029/soldiers.js'); add('build/v029/sol_block.js'); add_glob('build/v030/*.py'); add('build/v030/apply.sh'); add_glob('art/ref31/*.png'); add_glob('build/v031/*.py'); add('build/v031/apply.sh'); add('build/v031/soldiers.js'); add('build/v031/measure.js'); add('build/v031/measure.log'); add_glob('build/v032/*.py'); add('build/v032/apply.sh'); add('build/v032/roster.log'); add('build/v032/measure.js'); add('build/v032/measure.log'); add('build/v032/cloud.webp'); add_glob('art/ref33/*.jpg'); add('art/vid33/prompts.json'); add('art/bgm33/prompts.json'); add_glob('build/v033/*.py'); add('build/v033/apply.sh'); add('build/v033/video.log'); add('build/v033/bgm.log'); add('build/v033/hue_raw.log'); add('build/v033/hue_final.log'); add_glob('build/v034/*.py'); add('build/v034/apply.sh'); add_glob('build/v035/*.py'); add('build/v035/apply.sh'); add_glob('build/v036/*.py'); add('build/v036/apply.sh'); add_glob('build/v037/*.py'); add('build/v037/apply.sh'); add('build/v037/video.log'); add('art/vid37/prompts.json'); add_glob('build/v038/*.py'); add('build/v038/apply.sh'); add_glob('build/v039/*.py'); add('build/v039/apply.sh'); add_glob('build/v040/*.py'); add('build/v040/apply.sh'); add_glob('build/v0401/*.py'); add('build/v0401/apply.sh'); add('build/v0401/video.log'); add_glob('build/v0402/*.py'); add('build/v0402/apply.sh'); add_glob('build/v046/*.py'); add_glob('build/v046/*.js'); add('build/v046/apply.sh'); add('art/battle46/prompts.json'); add_glob('build/v047/*.py'); add_glob('build/v047/*.js'); add('build/v047/apply.sh'); add_glob('build/v048/*.py'); add_glob('build/v048/*.js'); add('build/v048/apply.sh'); add_glob('build/v049/*.py'); add_glob('build/v049/*.js'); add('build/v049/apply.sh'); add('art/affair49/prompts.json'); add_glob('build/v050/*.py'); add_glob('build/v050/*.js'); add('build/v050/apply.sh'); add('art/grand50/prompts.json'); add_glob('build/v051/*.py'); add_glob('build/v051/*.js'); add('build/v051/apply.sh'); add_glob('build/v052/*.py'); add('build/v052/names.json'); add('build/v052/apply.sh'); add_glob('build/v053/*.py'); add('build/v053/isle.js'); add('build/v053/histart.js'); add('build/v053/apply.sh'); add('art/isle53/prompts.json'); add('art/isle53/faces.tsv'); add_glob('build/v054/*.py'); add('build/v054/apply.sh'); add_glob('build/v055/*.py'); add('build/v055/apply.sh'); add_glob('build/v0551/*.py'); add('build/v0551/apply.sh'); add('art/logo551/logo5001.webp'); add('art/logo551/logo5001_src.png'); add('voice/voice41.json'); add('art/tribe51/prompts.json'); add_glob('build/v045/*.py'); add('build/v045/apply.sh'); add_glob('build/v045/*.json'); add('art/navy45/prompts.json'); add('art/navy45/faces.tsv'); add_glob('build/v044/*.py'); add('build/v044/apply.sh'); add('build/v044/hist.js'); add('build/v044/histart.js'); add('art/hist44/prompts.json'); add_glob('build/v043/*.py'); add('build/v043/apply.sh'); add_glob('build/v042/*.py'); add('build/v042/apply.sh'); add('build/v042/duel.js'); add('build/v042/duelfx.js'); add('build/v042/duelart.js'); add('build/v042/duel42.css'); add('art/duel42/clips.py'); add('art/duel42/clips.json'); add_glob('build/v041/*.py'); add('build/v041/apply.sh'); add('build/v041/bgm.log'); add('voice41/lines.py'); add('voice41/align.json'); add('art/bgm41/prompts.json'); add('build/v0402/video.log'); add('art/logo401/prompts.json'); add('art/logo401/aaronk_logo.svg'); add('art/logo401/frame_start.png'); add('art/logo401/frame_end.png'); add('art/logo401/aaronk_logo_master.mp4'); add('build/v035/audio.log'); add_glob('art/sfx35/*.mp3'); add_glob('art/raw35/*.mp3'); add('versions/chunhado-v0.28.scenes.json'); add('art/por26_out/crops.tsv'); add('art/map4/jobs.tsv'); add('art/map4/tiles.json'); add('versions/chunhado-v0.19.scenes.json'); add('versions/chunhado-v0.18.scenes.json'); add('build/roster.v0221.js'); add('build/sfxdata.v017.js'); add('build/sfxdata.v018.js'); add('voice13/lines.py'); add('voice13/jobs.tsv'); add('voice13/qa.py'); add('voice13/voiceqa.py'); add_glob('voice13/raw/*.mp3')
# 옛 판의 보관(v0.13~): 아티팩트 한 판에 담을 수 있는 크기(256MiB)가 차서, 오래된 스냅샷과 소스 묶음은 여기에 둔다
ARCHIVE = ['0.1', '0.2', '0.3', '0.4', '0.5', '0.6', '0.7', '0.8', '0.8.1', '0.9', '0.9.1', '0.9.2', '0.9.3', '0.10', '0.10.1', '0.11', '0.12', '0.12.1', '0.13', '0.14', '0.15', '0.16', '0.17', '0.18', '0.18.1', '0.19', '0.19.1', '0.20', '0.21', '0.22', '0.22.1', '0.23', '0.24', '0.25', '0.26', '0.27', '0.28', '0.28.1', '0.29', '0.30', '0.31', '0.32', '0.33', '0.34', '0.35', '0.36', '0.37', '0.38', '0.39', '0.40', '0.40.1', '0.40.2', '0.41', '0.42', '0.43', '0.44', '0.45', '0.46', '0.47', '0.48', '0.49', '0.50', '0.51', '0.52', '0.53', '0.54', '0.55']      # v0.41: 0.38 · 0.39 를 옮겼다(주마다의 음악 23MB · 새 음성 6MB 의 자리) — 아티팩트에는 0.40 · 0.40.2 · 0.41
#      # v0.42: 0.40 을 옮겼다(일기토 · 설전의 그림 9.4MB 의 자리) — 아티팩트에는 0.40.2 · 0.41 · 0.42
#      # v0.44: 0.41 을 옮겼다 — 아티팩트에는 0.42 · 0.43 · 0.44
#      # v0.56: 0.55 를 옮겼다 — 아티팩트에는 0.55.1 · 0.56
#      # v0.55.1: 0.54 를 옮겼다 — 아티팩트에는 0.55 · 0.55.1
#      # v0.55: 0.53 을 옮겼다 — 아티팩트에는 0.54 · 0.55
#      # v0.54: 0.52 를 옮겼다 — 아티팩트에는 0.53 · 0.54
#      # v0.53: 0.51 을 옮겼다 — 아티팩트에는 0.52 · 0.53
#      # v0.52: 0.50 을 옮겼다 — 아티팩트에는 0.51 · 0.52
#      # v0.51: 0.44 ~ 0.49 를 옮겼다 — 아티팩트에는 0.50 · 0.51
#      # v0.45: 0.42 · 0.43 을 옮겼다(아티팩트 한 판의 한도 256MiB) — 아티팩트에는 0.44 · 0.45
#      # v0.43: 0.40.2 를 옮겼다 — 아티팩트에는 0.41 · 0.42 · 0.43
#      # v0.40.2: 0.40.1 을 먼저 옮겼다(아티팩트에 0.40.2 까지 두면 256MiB 에 닿는다 — 0.38 ~ 0.40 은 아직 아티팩트에)
# (0.37 까지의 보관 기록) v0.33: 0.27 ~ 0.30 을 아티팩트에서 저장소로(영상 · 음악의 자리)      # v0.15: 0.7 ~ 0.9.3 도 옮겼다 · v0.19: 0.10 ~ 0.12.1 도 · v0.28: 0.20 ~ 0.23 도(아티팩트 한 판은 256MiB 까지)
# v0.44(12-23 01:02 "옮겨도돼"): 저장소가 GitHub Pages 의 안내 한도(1GB)를 넘어, 옛 스냅샷 · 소스 묶음 · 그 스냅샷이 쓰는 그림 묶음은 'archive' 가지에 둔다(main 에는 없다). 넣는 것은 tools/archive_repo.py
MAIN_KEEPS = False
for _v in (ARCHIVE if MAIN_KEEPS else []): add('versions/chunhado-v%s.html' % _v); add('dev/sources-v%s.txt' % _v)      # v0.12: 소리를 다시 만드는 바탕(tools/make_audio_v012.py) · 중국어 음성 계획
# v0.30: 0.24 ~ 0.26 의 스냅샷이 받아 쓰는 그림 묶음(아티팩트에서 옮겨 왔다 — build/assets_<묶음>.v0NN.js 에서 다시 만든 것이 지문까지 같다). 스냅샷은 ../data/ 에서 찾는다
OLDPACKS = ('por-pool-ec512603', 'scn-pool-aa3608b3', 'por-p253-8deee6a2', 'scn-p253-669ec3a4', 'por-p253-f4c10069', 'scn-p253-32ef6cf5',
            'por-p253-712d267f', 'por-pool-ad268fab', 'scn-p253-b9987673', 'scn-pool-c7db4148',
            'por-n37-42ffc69d', 'scn-n37-1c320216',      # v0.41: 0.38 의 스냅샷이 쓰는 묶음
            'por-n37-50e0d123', 'scn-n37-e638c4a7')      # v0.40.2: 0.40.1 의 스냅샷이 쓰는 묶음(0.39 에서 다시 만든 n37 — 지금 판도 쓴다)      # v0.33: 0.28 ~ 0.30 의 스냅샷이 쓰는 묶음(지금 판도 쓴다)
for _n in (OLDPACKS if MAIN_KEEPS else ()): add('build/oldpacks/%s.json' % _n, 'data/%s.json' % _n)
add('vendor/package/build/three.min.js')
def clean(rel):                                       # 그림 기록 가운데 내려받은 주소가 적힌 것(로컬 전용)은 빼고 올린다
    s = open(os.path.join(ROOT, rel), encoding='utf-8').read()
    ok = not any(b in s for b in BAD)
    if not ok: skipped.append(rel)
    return ok
skipped = []
add_glob('art/*.tsv', clean); add_glob('art/*.txt', clean); add_glob('art/*.md', clean)
add('audio7/jobs.tsv'); add('art/por8_out/crops.tsv'); add('art/por93_out/crops.tsv'); add('art/por17_out/crops.tsv'); add('art/por18_out/crops.tsv'); add('art/por19_out/crops.tsv'); add('art/title18/title.jpg')
if not MAIN_KEEPS: files = [f for f in files if not f[1].startswith('versions/')]      # v0.44: versions/ 는 통째로 archive 가지에 있다(장면 그림의 표 scenes.json 도)
NEXT = os.environ.get('NEXT', '').split()                     # 아직 내지 않은 판의 파일(이름에 이 글이 든 것)은 뺀다:  NEXT='v45 45. battle46' …
files = [f for f in files if not any(n in f[1] for n in NEXT)]
# 3) 글자 검사: 주소·열쇠 같은 것이 섞여 있으면 멈춘다
bad = []
for p, rel in files:
    if rel in GENERATED or rel.startswith('data/por-') or rel.startswith('data/scn-') or rel.split('.')[-1] in ('png', 'jpg', 'mp3', 'mp4', 'webm', 'webp', 'webmanifest') or rel == '.nojekyll': continue
    try: s = open(p, encoding='utf-8').read()
    except UnicodeDecodeError: bad.append((rel, '글이 아닌 파일')); continue
    if rel.startswith('versions/'): s = ''.join(l for l in s.split('\n') if len(l) < 4000)      # 스냅샷: base64 가 든 긴 줄은 빼고 본다
    if rel.startswith('dev/sources-v'):                                                           # 소스 묶음: 그 안에 든 pack_sources.py(검사할 낱말의 표가 적혀 있다)는 빼고 본다
        parts = s.split('\n=====8<===== '); s = '\n'.join(q for q in parts if not q.startswith('tools/pack_sources.py'))
    for b in BAD:
        if b in s and rel not in ('tools/pack_sources.py', 'tools/deploy_repo.py'): bad.append((rel, b))
if bad:
    for b in bad: print('올릴 수 없음:', b)
    raise SystemExit(1)
# 4) 저장소 폴더를 비우고(.git 은 그대로) 다시 채운다
for n in os.listdir(dst):
    if n == '.git': continue
    p = os.path.join(dst, n)
    shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
tot = 0
for p, rel in files:
    q = os.path.join(dst, rel); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copyfile(p, q); tot += os.path.getsize(q)
big = sorted(((os.path.getsize(p), rel) for p, rel in files), reverse=True)[:6]
print('%d개 파일, %d바이트 → %s' % (len(files), tot, dst))
print('뺀 기록(주소가 적힌 로컬 전용):', ' '.join(skipped))
for sz, rel in big: print('  %10d  %s' % (sz, rel))
