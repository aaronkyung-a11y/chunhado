#!/usr/bin/env python3
"""src/*.js, style.css, index.html + 지형 텍스처 → 단일 HTML.
  build.py            → dist/index.html  : three.js를 CDN에서 불러오는 단일 파일(v0.16까지는 이것을 아티팩트에 올렸다. 지금은 버전별 스냅샷 versions/ 에 쓴다)
  build.py --split    → dist/artifact/   : 아티팩트에 올리는 판(v0.17~). index.html(three.js는 CDN) + data/scenes.json(무장의 큰 그림) — 아티팩트의 페이지 하나는 16MiB 까지라서 떼어 냈다
  build.py --embed    → dist/offline.html: three.js까지 넣은 완전 단일 파일(오프라인·시험용)
  build.py --pwa      → dist/pwa/        : 앱으로 설치할 수 있는 판(GitHub Pages용). index.html(three.js 포함) + manifest·sw.js·아이콘·음악
                                           v0.55: 초상 · 장면 · 지도 그림 · 음성은 화면에 넣지 않고 res/<지문>.webp · jpg · mp3 로 따로 둔다(쓸 때 받는다). res/list-<지문>.json = 그 목록
  음악(bgm/*.mp3)은 어느 판이든 HTML 옆의 bgm/ 폴더에서 읽는다. 없으면 코드로 만든 음악이 대신 나온다.
  영상(video/*.mp4 · *.webm — v0.19)도 HTML 옆의 video/ 폴더에서 읽는다. --pwa 와 --split 은 그 폴더를 같이 놓는다. 없으면 영상 없이 돈다."""
import os, sys, re, base64, shutil
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = os.path.join(root, 'src')
pwa = '--pwa' in sys.argv
split = '--split' in sys.argv          # v0.17: 아티팩트에 올리는 판 — 큰 그림(SCENES)을 data/scenes.json 으로 떼어 낸다(페이지 하나는 16MiB 까지)
embed = '--embed' in sys.argv or pwa
def rd(n): return open(os.path.join(src, n), encoding='utf-8').read()
THREE_CDN = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/0.149.0/three.min.js'
terrain = "var TERRAIN_B64='" + base64.b64encode(open(os.path.join(root, 'build', 'terrain.jpg'), 'rb').read()).decode('ascii') + "';\n"
if split:                              # v0.45: 바탕 그림(2MB)도 떼어 낸다 — 남쪽이 늘어 페이지 하나의 한도(16MiB)를 넘는다. 이름에 내용의 지문이 있어 옛 스냅샷과 같이 쓴다
    import hashlib as _hl
    TERRAIN_F = 'data/terrain-%s.jpg' % _hl.sha256(open(os.path.join(root, 'build', 'terrain.jpg'), 'rb').read()).hexdigest()[:8]
    terrain = "var TERRAIN_B64='', TERRAIN_URL='" + TERRAIN_F + "';\n"
RES = {}                               # v0.55 앱판: res/ 에 둘 파일 {이름: 내용}
def res_put(b, ext):
    import hashlib as _h
    n = _h.sha256(b).hexdigest()[:10] + '.' + ext; assert RES.get(n, b) == b; RES[n] = b; return n
if pwa: terrain = "var TERRAIN_B64='', TERRAIN_URL='res/" + res_put(open(os.path.join(root, 'build', 'terrain.jpg'), 'rb').read(), 'jpg') + "';\n"
CODE = ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'histart.js', 'hist.js', 'rel.js', 'grand.js', 'tribes.js', 'isle.js', 'ai.js', 'ui3d.js', 'fx.js', 'voice.js', 'duelart.js', 'duelfx.js', 'duel.js', 'cine.js', 'war.js', 'ui_panels.js', 'guide.js', 'chron.js', 'tally.js']      # v0.19: bios.js(열전) · cine.js(영상) · v0.46 war · 0.47 guide · 0.48 chron · 0.49 rel · 0.50 grand · 0.51 tribes
CODE = [c for c in CODE if os.path.exists(os.path.join(src, c))]
assets = rd('assets.js')
# v0.24: 그림 묶음(src/assets_<pack>.js = var PACK_<pack>={"por":{흉상},"scn":{장면}}; — tools/make_pack24.py). 한 파일짜리 판(오프라인 · PWA)에는 그대로 넣고,
#   아티팩트 판(--split)에는 data/por-<pack>-<지문>.json · data/scn-<pack>-<지문>.json 으로 떼어 페이지가 뜬 뒤에 받아 온다(받기 전에는 그 초상 자리가 빈 종이다).
#   파일 이름에 내용의 지문이 들어 있어, 그림이 바뀌지 않으면 옛 스냅샷(versions/)도 같은 파일을 쓴다.
import json, hashlib
PACKS = [n for n in ('pool', 'p253', 'n37') if os.path.exists(os.path.join(src, 'assets_%s.js' % n))]
pack_parts = []; pack_files = []; pack_urls = {'por': [], 'scn': []}
for _p in PACKS:
    _t = rd('assets_%s.js' % _p)
    if split:
        _m = re.match(r'^var PACK_%s=(\{.*\});\s*$' % _p, _t, re.S); _o = json.loads(_m.group(1))
        for _k in ('por', 'scn'):
            _j = '{\n' + ',\n'.join(json.dumps(k) + ':' + json.dumps(_o[_k][k]) for k in sorted(_o[_k])) + '\n}\n'
            _n = 'data/%s-%s-%s.json' % (_k, _p, hashlib.sha256(_j.encode('utf-8')).hexdigest()[:8])
            pack_files.append((_n, _j)); pack_urls[_k].append(_n)
    else:
        pack_parts.append(('assets_%s.js' % _p, _t + '(function(P){var k;for(k in P.por)PORTRAITS[k]=P.por[k];for(k in P.scn)SCENES[k]=P.scn[k];})(PACK_%s);PACK_%s=null;' % (_p, _p)))
# v0.18: 제목 그림(TITLE_IMG)은 CSS 로 옮긴다 — 큰 스크립트를 다 읽기 전, 첫 화면부터 그려지게(앱을 열자마자 보이는 그림이다)
_mt = re.search(r'^var TITLE_IMG="([^"]+)";$', assets, re.M)
TITLE_CSS = ('\n/* 제목 그림(tools/build.py 가 src/assets.js 의 TITLE_IMG 를 옮겨 넣는다) */\n#title { background-image: url(' + _mt.group(1) + '); }\n') if _mt else ''
if _mt: assets = assets[:_mt.start()] + 'var TITLE_IMG="";' + assets[_mt.end():]
scenes_json = None
if split:
    import re, json
    m = re.search(r'^var SCENES=(\{.*\});$', assets, re.M)
    obj = json.loads(m.group(1))
    scenes_json = '{\n' + ',\n'.join(json.dumps(k) + ':' + json.dumps(obj[k]) for k in sorted(obj)) + '\n}\n'
    # 큰 그림은 페이지가 뜬 뒤에 받아 온다. 받기 전(이나 받지 못했을 때)에는 작은 초상이 그 자리에 나온다(sceneTag · duPor 가 본래 그렇게 한다)
    LOADER = '''var SCENES={}; var SCN_PRI={};
/* v0.37: 큰 그림은 오는 차례와 상관없이 뒤의 것이 이긴다(바탕 scenes.json 0 < 그림 묶음 1, 2, 3 …) — 묶음이 바탕의 그림을 덮을 때(다시 그린 저수) 늦게 온 바탕이 되덮지 않게 */
function scnPut(o, pri) { for (var k in o) if (!(SCN_PRI[k] > pri)) { SCENES[k] = o[k]; SCN_PRI[k] = pri; } }
(function () {
  function go(n) {
    fetch('data/scenes.json').then(function (r) { if (!r.ok) throw new Error('scenes ' + r.status); return r.json(); }).then(function (o) {
      scnPut(o, 0); window.SCENES_READY = true;                  // v0.24: 바꿔치지 않고 더한다(그림 묶음의 장면이 먼저 와 있을 수 있다)
      if (typeof SCENE_URL !== 'undefined') SCENE_URL = {};                    // 받기 전에 '없음'으로 적어 둔 것을 지운다
      try { if (typeof MODAL !== 'undefined' && MODAL && typeof refreshDialog === 'function') refreshDialog(); } catch (e) { /* */ }
    }).catch(function () { if (n < 3) setTimeout(function () { go(n + 1); }, 2500 * (n + 1)); else window.SCENES_READY = false; });
  }
  go(0);
})();'''
    if PACKS:                                                                # v0.24: 그림 묶음을 받아 온다
        LOADER += '''
window.PACKS_WANT = %d; window.PACKS_READY = 0;
(function () {
  function get(url, done, n) { n = n || 0; fetch(url).then(function (r) { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); }).then(done).catch(function () { if (n < 3) setTimeout(function () { get(url, done, n + 1); }, 2500 * (n + 1)); else window.PACKS_FAIL = (window.PACKS_FAIL || 0) + 1; }); }
  function redraw() { try { if (typeof G !== 'undefined' && G && typeof refreshHud === 'function') { refreshHud(); if (typeof refreshSheet === 'function') refreshSheet(); } if (typeof MODAL !== 'undefined' && MODAL && typeof refreshDialog === 'function') refreshDialog(); } catch (e) { /* */ } }
  var PORP = {};                                       // v0.37: 초상도 뒤 묶음의 것이 이긴다(오는 차례와 상관없이)
  %s.forEach(function (u, i) { get(u, function (o) { for (var k in o) { if (PORP[k] > i) continue; PORP[k] = i; PORTRAITS[k] = o[k]; if (window.POR_BUILT) { POR_URL[k] = URL.createObjectURL(b64blob(o[k], 'image/webp')); delete POR_IMG[k]; } } window.PACKS_READY++; redraw(); }); });
  %s.forEach(function (u, i) { get(u, function (o) { scnPut(o, i + 1); if (typeof SCENE_URL !== 'undefined') SCENE_URL = {}; window.PACKS_READY++; redraw(); }); });
})();''' % (len(pack_files), json.dumps(pack_urls['por']), json.dumps(pack_urls['scn']))
    assets = assets[:m.start()] + LOADER + assets[m.end():]
# v0.27(49): 그림 자료의 큰 문장(var PORTRAITS={…}; · var SCENES={…}; · 그림 묶음)을 1.2MB 안팎의 문장 여럿으로 나눈다 — 불러오는 막대가 그 사이사이에서 움직인다(아래 ld_split).
#   내용은 같다: 첫 토막은 'var X={…};', 나머지는 '/*ld*/(function(o){for(var k in o)X[k]=o[k];})({…});' 로 더한다
def obj_chunks(target, obj, decl=False, size=1200000):
    groups = []; cur = []; n = 0
    for k in obj:
        item = json.dumps(k) + ':' + json.dumps(obj[k]); cur.append(item); n += len(item)
        if n >= size: groups.append(cur); cur = []; n = 0
    if cur or not groups: groups.append(cur)
    out = []
    for i, g in enumerate(groups):
        body = '{' + ','.join(g) + '}'
        out.append(('var %s=%s;' % (target, body)) if (i == 0 and decl) else ('/*ld*/(function(o){for(var k in o)%s[k]=o[k];})(%s);' % (target, body)))
    return '\n'.join(out)
if pwa:                                # v0.55: 그림은 res/ 로. 뒤의 묶음이 앞의 것을 덮는다(한 파일짜리 판과 같은 차례)
    _pic = {'PORTRAITS': {}, 'SCENES': {}}
    for _nm in ('PORTRAITS', 'SCENES'):
        _mm = re.search(r'^var %s=(\{.*\});$' % _nm, assets, re.M); _pic[_nm].update(json.loads(_mm.group(1)))
        assets = assets[:_mm.start()] + 'var ' + _nm + '={};' + assets[_mm.end():]
    for _p in PACKS:
        _o = json.loads(re.match(r'^var PACK_%s=(\{.*\});\s*$' % _p, rd('assets_%s.js' % _p), re.S).group(1)); _pic['PORTRAITS'].update(_o['por']); _pic['SCENES'].update(_o['scn'])
    for _nm, _v in (('PORTRAITS', 'PIC_POR'), ('SCENES', 'PIC_SCN')):
        assets += '\nvar ' + _v + '=' + json.dumps({k: res_put(base64.b64decode(b), 'webp')[:-5] for k, b in _pic[_nm].items()}, separators=(',', ':')) + ';'
for _nm in (() if pwa else ('PORTRAITS',) if split else ('PORTRAITS', 'SCENES')):
    _mm = re.search(r'^var %s=(\{.*\});$' % _nm, assets, re.M); assert _mm, _nm
    assets = assets[:_mm.start()] + obj_chunks(_nm, json.loads(_mm.group(1)), True) + assets[_mm.end():]
if pwa: pack_parts = []
elif not split:
    pack_parts = []
    for _p in PACKS:
        _m = re.match(r'^var PACK_%s=(\{.*\});\s*$' % _p, rd('assets_%s.js' % _p), re.S); _o = json.loads(_m.group(1))
        pack_parts.append(('assets_%s.js' % _p, obj_chunks('PORTRAITS', _o['por']) + '\n' + obj_chunks('SCENES', _o['scn'])))
def res_uri(t):                        # v0.55: 글 속의 data:image/webp → 'res/…' (지도의 성 · 시설 · 병사 그림)
    return re.sub(r'data:image/webp;base64,([A-Za-z0-9+/=]+)', lambda m: 'res/' + res_put(base64.b64decode(m.group(1)), 'webp'), t) if pwa else t
def res_voice(t):                      # v0.55: 음성 한 마디마다 파일 하나. 새 음성(voice/voice41.json)도 여기서 함께
    if not pwa: return t
    D = json.loads(re.search(r'^var VOICE_DATA = (\{.*\});$', t, re.M).group(1)); T = json.loads(re.search(r'^var VOICE_TEXT = (\{.*\});$', t, re.M).group(1))
    _o = json.load(open(os.path.join(root, 'voice', 'voice41.json'), encoding='utf-8')); D.update(_o['D']); T.update(_o['T'])
    return 'var VOICE_FILES = 1;\nvar VOICE_DATA = ' + json.dumps({k: 'res/' + res_put(base64.b64decode(b), 'mp3') for k, b in D.items()}, ensure_ascii=False, separators=(',', ':')) + ';\nvar VOICE_TEXT = ' + json.dumps(T, ensure_ascii=False, separators=(',', ':')) + ';\n'
# v0.56: 화면에 나오는 글을 L_[번호] 로 바꾸고(한국어 · 일본어 표), 맨 앞에 표와 src/lang.js 를 둔다. src/*.js 는 한국어 그대로다(규칙 시험은 그것을 그대로 돌린다)
sys.path.insert(0, os.path.join(root, 'tools'))
import langpack
LP = langpack.Lang(); _code = [(n, LP.apply(n, rd(n))) for n in CODE]
CODE_PARTS = [('i18n', LP.tables()), ('lang.js', rd('lang.js'))] + _code
if LP.miss: print('!! 번역이 없는 글', len(LP.miss), LP.miss[:5])
CODE.insert(0, 'lang.js')
parts = [('assets.js', assets)] + pack_parts + [('terrain', terrain), ('sprites.js', res_uri(rd('sprites.js')))] + ([('soldiers.js', res_uri(rd('soldiers.js')))] if os.path.exists(os.path.join(root, 'src', 'soldiers.js')) else []) + [('map3d.js', rd('map3d.js')), ('sfxdata.js', rd('sfxdata.js')), ('voicedata.js', res_voice(rd('voicedata.js')))] + CODE_PARTS
js = '\n'.join('/* ==== file: ' + n + ' ==== */\n' + t for n, t in parts)
# v0.27(49) 불러오는 막대: 그림 · 소리 자료(코드 앞의 토막들)는 저마다 <script> 하나로 나누고, 그 사이에 <script>LD(받은 %)</script> 를 끼운다 —
#   페이지가 내려받아지는 대로 브라우저가 차례로 돌리므로 받은 만큼 막대가 찬다. 코드 파일들(CODE)은 전처럼 한 덩어리다(서로의 함수를 미리 쓰는 곳이 있다).
#   % 는 그 자리까지의 바이트를 페이지 전체 바이트로 나눈 값(아래에서 다 만든 뒤 채운다). 자리 표시는 길이가 같은 숫자로 바뀐다
N_DATA = len(parts) - len(CODE_PARTS)
LD_MARK = '__LD%02d__'
def ld_split(parts_):                                   # 1.5MB 가 넘는 자료 토막은 맨 앞에서 시작하는 'var …=' 줄과 '/*ld*/' 줄마다 다시 나눈다(막대가 더 자주 움직이게)
    out = []
    for n, t in parts_:
        if len(t) < 1500000: out.append((n, t)); continue
        ps = re.split(r'\n(?=var [A-Za-z_0-9]+ ?=|/\*ld\*/)', t)
        for j, q in enumerate(ps): out.append((n if j == 0 else n + ' #' + str(j + 1), q))
    return out
def ld_join(parts_):
    global N_DATA
    data = ld_split(parts_[:N_DATA]); parts_ = data + parts_[N_DATA:]; N_DATA = len(data)
    out = []
    for i, (n, t) in enumerate(parts_[:N_DATA]): out.append('/* ==== file: ' + n + ' ==== */\n' + t + '\n</script>\n<script>LD(' + (LD_MARK % i) + ');</script>\n<script>')
    out.append('\n'.join('/* ==== file: ' + n + ' ==== */\n' + t for n, t in parts_[N_DATA:]))
    return '\n'.join(out)
def ld_fill(html_):
    total = len(html_.encode('utf-8'))
    for i in range(N_DATA):
        m = LD_MARK % i; assert html_.count(m) == 1, m
        pos = len(html_[:html_.index(m)].encode('utf-8'))
        html_ = html_.replace(m, ('%6.2f' % (94.0 * pos / total)).rjust(len(m)))
    return html_
# v0.26: 가까이 당겼을 때의 바탕 그림(4배 조각 — tools/map4.py 가 art/map4/tiles 에 만든다). 아티팩트 판은 data/t4-<지문>/, 앱(PWA)은 tiles/t4-<지문>/ 에 두고
#   가까이 당긴 자리의 조각만 받아 온다(src/ui3d.js 의 hiTick). 한 파일짜리 판(오프라인 · dist/index.html)에는 없다 — 본래 그림 그대로다.
HITILE = None
_td = os.path.join(root, 'art', 'map53'); _tj = os.path.join(_td, 'tiles.json')      # v0.53: 새 땅(여덟 칸 × 열한 줄, tools/map45_tiles.py)
if (split or pwa) and os.path.exists(_tj):
    _tm = json.load(open(_tj)); HITILE = ('data' if split else 'tiles') + '/t4-' + _tm['hash'] + '/'
    _hi = 'window.HITILE = ' + json.dumps({'base': HITILE, 'nx': _tm['nx'], 'ny': _tm['ny'], 'w': _tm['w'], 'h': _tm['h'], 'm': _tm['m'], 'W': _tm['W'], 'H': _tm['H'], 'th': _tm['th']}) + ';\n'
    js = _hi + js; parts[0] = (parts[0][0], _hi + parts[0][1])
def copy_tiles(parent):
    if not HITILE: return
    for _d in (os.listdir(parent) if os.path.isdir(parent) else []):
        if _d.startswith('t4-') and _d != 't4-' + _tm['hash']: shutil.rmtree(os.path.join(parent, _d))
    dst = os.path.join(parent, 't4-' + _tm['hash']); os.makedirs(dst, exist_ok=True)
    for n in sorted(os.listdir(os.path.join(_td, 'tiles'))):
        if n.endswith('.webp'): shutil.copy(os.path.join(_td, 'tiles', n), os.path.join(dst, n))
assert '</script' not in js.lower()
if embed:
    three = open(os.path.join(root, 'vendor', 'package', 'build', 'three.min.js'), encoding='utf-8').read()
    assert '</script' not in three.lower()
    tag = '<script>\n' + three + '\n</script>'
else:
    tag = '<script src="' + THREE_CDN + '"></script>'
# 앱(PWA)판에만 들어가는 것: manifest·아이콘 연결, 서비스 워커 등록, '앱으로 설치' 단추
PWA_HEAD = """<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="48x48" href="icons/favicon-48.png">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="apple-mobile-web-app-title" content="천하도">
<meta name="description" content="거점을 다스리고 군단을 움직여 천하를 통일하는 삼국지 전략 게임. 설치 없이 바로 열립니다.">
<link rel="canonical" href="https://aaronkyung-a11y.github.io/chunhado/">
<link rel="alternate" hreflang="ja" href="https://aaronkyung-a11y.github.io/chunhado/ja/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="삼국지 천하도">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="삼국지 천하도 — 모바일 삼국지 전략 게임">
<meta property="og:description" content="거점을 다스리고 군단을 움직여 천하를 통일하는 삼국지 전략 게임. 설치 없이 바로 열립니다.">
<meta property="og:url" content="https://aaronkyung-a11y.github.io/chunhado/">
<meta property="og:image" content="https://aaronkyung-a11y.github.io/chunhado/icons/og.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="삼국지 천하도 — 청룡언월도를 짚고 선 관우와 제목">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="삼국지 천하도 — 모바일 삼국지 전략 게임">
<meta name="twitter:description" content="거점을 다스리고 군단을 움직여 천하를 통일하는 삼국지 전략 게임. 설치 없이 바로 열립니다.">
<meta name="twitter:image" content="https://aaronkyung-a11y.github.io/chunhado/icons/og.png">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"VideoGame","name":"삼국지 천하도","alternateName":"三國志 天下圖","url":"https://aaronkyung-a11y.github.io/chunhado/","image":"https://aaronkyung-a11y.github.io/chunhado/icons/og.png","description":"거점을 다스리고 군단을 움직여 천하를 통일하는 모바일 삼국지 전략 게임","genre":["Strategy","Turn-based strategy"],"gamePlatform":["Web browser","Android","iOS"],"applicationCategory":"Game","operatingSystem":"Any","inLanguage":"ko","offers":{"@type":"Offer","price":"0","priceCurrency":"KRW"}}</script>"""
# v0.34(29): 링크 미리보기 — 깃허브 판에는 위의 og · twitter · canonical · JSON-LD(그림은 tools/make_og.py 가 만든 pwa/icons/og.png),
#            아티팩트 판에는 미리보기 그림 하나(thumb.png — 페이지의 첫 8KB 안에 있어야 한다)
ART_HEAD = '<link rel="artifact-thumbnail" href="thumb.png">'
# v0.40.1: 아티팩트 판의 찾기용 풀이(<title> 바로 뒤 — 아티팩트를 찾을 때 이 글로 찾는다). 페이지에 보이는 것만 적는다
ART_SEARCH = '<meta name="claude:search" content="삼국지 천하도는 모바일 턴제 전략 게임이다. 세력을 골라 거점을 다스리고 군대를 출진시켜 도시를 모두 차지하면 천하통일이다. 수묵화풍 3D 지도와 무장 초상, 시대별 영상과 음악이 나오고, 열면 5001 games 로고가 먼저 나온다. 삼국지 게임 · 역사 시뮬레이션 · 땅따먹기 전략 게임.">'
PWA_JS = """<script>
/* 앱(PWA): 서비스 워커를 등록한다(https 또는 내 컴퓨터에서만). v0.27: '앱으로 설치' 단추는 게임 코드(src/ui_panels.js 의 installGo)가 다룬다 — 어느 판에서나 첫 화면에 나온다 */
(function () {
  // 앱으로 열렸을 때(전체 화면·독립 창)만: 휴대폰의 '뒤로'가 앱을 바로 끄지 않고 ×처럼 한 단계씩 물러나게 한다
  var inApp = false;
  try { inApp = matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches || navigator.standalone === true; } catch (e) { /* */ }
  window.INAPP = inApp;
  if (inApp && window.history && history.pushState) {
    var hold = function () { try { history.pushState({ app: 1 }, ''); } catch (e) { /* */ } };
    hold();
    window.addEventListener('popstate', function () {
      var went = false;
      try { went = typeof appBack === 'function' && appBack(); } catch (e) { /* */ }
      if (went) { hold(); return; }
      try { toast('뒤로를 한 번 더 누르면 나갑니다', 2200); } catch (e) { /* */ }
      setTimeout(hold, 2500);                               // 그 사이에 한 번 더 누르면 앱이 닫히고, 안 누르면 다시 받는다
    });
  }
  if (!('serviceWorker' in navigator)) return;
  if (location.protocol !== 'https:' && location.hostname !== 'localhost' && location.hostname !== '127.0.0.1') return;
  // v0.55: 앱으로 설치해 열었을 때만 그림 · 음성 · 영상 · 음악을 모두 미리 받아 둔다(데이터 절약 · 이동 통신이면 받지 않는다). 브라우저에서는 쓸 때마다 받아 간직한다
  var c = navigator.connection || {}, sent = 0;
  function warm(all) {
    var w = navigator.serviceWorker.controller, t = all && !c.saveData && c.type !== 'cellular' ? 'warm' : 'lite', seen = []; if (!w || sent === t) return;
    if (!window.R3 || !R3.ready) { setTimeout(function () { warm(all); }, 2000); return; }
    try { seen = performance.getEntriesByType('resource').map(function (e) { return e.name; }).filter(function (u) { return /\\/res\\/[0-9a-f]+\\.(webp|jpg|mp3)$/.test(u); }); } catch (e) { /* */ }      // 서비스 워커가 맡기 전에 이 화면이 받은 그림 — 다시 받지 않게 알려 준다
    sent = t; try { w.postMessage({ t: t, list: '__RESLIST__', seen: seen }); } catch (e) { /* */ }
  }
  navigator.serviceWorker.addEventListener('controllerchange', function () { sent = 0; setTimeout(function () { warm(inApp); }, 3000); });
  window.addEventListener('appinstalled', function () { warm(true); });
  if (c.addEventListener) c.addEventListener('change', function () { warm(inApp); });      // 이동 통신 → 와이파이
  window.addEventListener('load', function () {
    try { navigator.serviceWorker.register('sw.js').then(function () { return navigator.serviceWorker.ready; }).then(function () { setTimeout(function () { warm(inApp); }, 6000); }).catch(function () { /* 등록이 안 되어도 게임은 된다 */ }); } catch (e) { /* */ }      // 화면이 뜬 뒤에
  });
})();
</script>"""
_page = json.dumps(LP.page, ensure_ascii=False, separators=(',', ':'))
assert rd('index.html').count('/*__LPAGE__*/{}') == 1
html = ld_fill(rd('index.html').replace('/*__LPAGE__*/{}', _page).replace('/*__CSS__*/', rd('style.css') + TITLE_CSS).replace('<!--__THREE__-->', tag).replace('/*__JS__*/', ld_join(parts)))
assert '<!--__PWA_HEAD__-->' in html and '<!--__PWA_JS__-->' in html
RES_LIST = None
if pwa:
    _l = json.dumps(sorted(RES), separators=(',', ':')); import hashlib as _hh; RES_LIST = 'res/list-' + _hh.sha256(_l.encode()).hexdigest()[:10] + '.json'
    assert PWA_JS.count('__RESLIST__') == 1; PWA_JS = PWA_JS.replace('__RESLIST__', RES_LIST)
html = html.replace('<!--__PWA_HEAD__-->', PWA_HEAD if pwa else (ART_HEAD if split else '')).replace('<!--__PWA_JS__-->', PWA_JS if pwa else '')
if split:
    assert html.count('<title>삼국지 천하도</title>\n') == 1
    html = html.replace('<title>삼국지 천하도</title>\n', '<title>삼국지 천하도</title>\n' + ART_SEARCH + '\n')
os.makedirs(os.path.join(root, 'dist'), exist_ok=True)
def copy_video(d):                                               # v0.19: 영상 파일을 판 옆에 놓는다
    v = os.path.join(root, 'video')
    if not os.path.isdir(v): return
    os.makedirs(os.path.join(d, 'video'), exist_ok=True)
    for n in sorted(os.listdir(v)):
        if n.endswith('.mp4') or n.endswith('.webm'): shutil.copy(os.path.join(v, n), os.path.join(d, 'video', n))
def copy_duel(d):                                                # v0.42(92): 일기토 · 설전의 움직이는 그림(겨루는 두 사람의 것만 그때 받는다) · v0.44(100): 역사의 갈림길 그림
    for w in ('duel', 'hist'):
        v = os.path.join(root, w); o = os.path.join(d, w)
        if not os.path.isdir(v): continue
        if os.path.isdir(o): shutil.rmtree(o)
        os.makedirs(o)
        for n in sorted(os.listdir(v)):
            if n.endswith('.webp'): shutil.copy(os.path.join(v, n), os.path.join(o, n))
def copy_voice(d):                                               # v0.41(88): 새 음성 묶음(판이 열린 뒤에 받는다)도 판 옆에
    v = os.path.join(root, 'voice')
    if not os.path.isdir(v): return
    os.makedirs(os.path.join(d, 'voice'), exist_ok=True)
    for n in sorted(os.listdir(v)):
        if n.endswith('.json'): shutil.copy(os.path.join(v, n), os.path.join(d, 'voice', n))
if pwa:
    d = os.path.join(root, 'dist', 'pwa')
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(os.path.join(d, 'icons')); os.makedirs(os.path.join(d, 'bgm'))
    out = os.path.join(d, 'index.html')
    for n in ('manifest.webmanifest', 'manifest.ja.webmanifest', 'sw.js'): shutil.copy(os.path.join(root, 'pwa', n), os.path.join(d, n))
    os.makedirs(os.path.join(d, 'ja')); shutil.copy(os.path.join(root, 'pwa', 'ja', 'index.html'), os.path.join(d, 'ja', 'index.html'))      # v0.56 일본어로 보내는 주소
    for n in sorted(os.listdir(os.path.join(root, 'pwa', 'icons'))): shutil.copy(os.path.join(root, 'pwa', 'icons', n), os.path.join(d, 'icons', n))
    for n in sorted(os.listdir(os.path.join(root, 'bgm'))):
        if n.endswith('.mp3'): shutil.copy(os.path.join(root, 'bgm', n), os.path.join(d, 'bgm', n))
    copy_video(d); copy_duel(d); copy_tiles(os.path.join(d, 'tiles'))
    os.makedirs(os.path.join(d, 'res')); open(os.path.join(d, RES_LIST), 'w').write(_l)      # v0.55
    for n in RES: open(os.path.join(d, 'res', n), 'wb').write(RES[n])
    print('res', len(RES), 'files', sum(map(len, RES.values())), 'bytes')
    open(os.path.join(d, '.nojekyll'), 'w').close()                      # GitHub Pages: 파일을 그대로 내보내게
else:
    out = os.path.join(root, 'dist', 'offline.html' if embed else 'index.html')
    if split:
        assert not embed
        os.makedirs(os.path.join(root, 'dist', 'artifact', 'data'), exist_ok=True)
        out = os.path.join(root, 'dist', 'artifact', 'index.html')
        open(os.path.join(root, 'dist', 'artifact', 'data', 'scenes.json'), 'w', encoding='utf-8').write(scenes_json)
        for _f in os.listdir(os.path.join(root, 'dist', 'artifact', 'data')):          # v0.24: 그림 묶음(옛 지문의 파일은 치운다)
            if _f.startswith('por-') or _f.startswith('scn-') or _f.startswith('terrain-'): os.remove(os.path.join(root, 'dist', 'artifact', 'data', _f))
        for _n, _j in pack_files: open(os.path.join(root, 'dist', 'artifact', _n), 'w', encoding='utf-8').write(_j)
        shutil.copy(os.path.join(root, 'build', 'terrain.jpg'), os.path.join(root, 'dist', 'artifact', TERRAIN_F))
        copy_video(os.path.join(root, 'dist', 'artifact')); copy_voice(os.path.join(root, 'dist', 'artifact')); copy_duel(os.path.join(root, 'dist', 'artifact')); copy_tiles(os.path.join(root, 'dist', 'artifact', 'data'))
        shutil.copy(os.path.join(root, 'pwa', 'icons', 'thumb.png'), os.path.join(root, 'dist', 'artifact', 'thumb.png'))      # v0.34(29)
        assert 0 <= html.find('artifact-thumbnail') < 8000
        assert len(html.encode('utf-8')) < 16 * 1024 * 1024, '아티팩트의 페이지는 16MiB 까지'
if not pwa and not split: copy_duel(os.path.join(root, 'dist'))
open(out, 'w', encoding='utf-8').write(html)
open(os.path.join(root, 'dist', 'code.js'), 'w', encoding='utf-8').write('\n'.join(t for n, t in CODE_PARTS))   # 문법 검사용
print('built', out, os.path.getsize(out), 'bytes')
