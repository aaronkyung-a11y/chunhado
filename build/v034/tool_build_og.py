# -*- coding: utf-8 -*-
"""v0.34 (29) 링크 미리보기: tools/build.py 의 깃허브 판 head 에 og · twitter · canonical · JSON-LD 를, 아티팩트 판에는 미리보기 그림(artifact-thumbnail)을 넣는다.
   한 번만 고친다(이미 고쳐져 있으면 아무것도 하지 않는다).  python3 build/v034/tool_build_og.py"""
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'tools', 'build.py'); s = io.open(p, encoding='utf-8').read()
if 'ART_HEAD' in s:
    print('build.py: 이미 고쳐져 있다'); raise SystemExit(0)
URL = 'https://aaronkyung-a11y.github.io/chunhado/'
DESC = '거점을 다스리고 군단을 움직여 천하를 통일하는 삼국지 전략 게임. 설치 없이 바로 열립니다.'
TITLE = '삼국지 천하도 — 모바일 삼국지 전략 게임'
LD = ('{"@context":"https://schema.org","@type":"VideoGame","name":"삼국지 천하도","alternateName":"三國志 天下圖","url":"' + URL + '","image":"' + URL + 'icons/og.png",'
      '"description":"거점을 다스리고 군단을 움직여 천하를 통일하는 모바일 삼국지 전략 게임","genre":["Strategy","Turn-based strategy"],"gamePlatform":["Web browser","Android","iOS"],'
      '"applicationCategory":"Game","operatingSystem":"Any","inLanguage":"ko","offers":{"@type":"Offer","price":"0","priceCurrency":"KRW"}}')
head = '\n'.join([
    '<meta name="description" content="' + DESC + '">',
    '<link rel="canonical" href="' + URL + '">',
    '<meta property="og:type" content="website">',
    '<meta property="og:site_name" content="삼국지 천하도">',
    '<meta property="og:locale" content="ko_KR">',
    '<meta property="og:title" content="' + TITLE + '">',
    '<meta property="og:description" content="' + DESC + '">',
    '<meta property="og:url" content="' + URL + '">',
    '<meta property="og:image" content="' + URL + 'icons/og.png">',
    '<meta property="og:image:type" content="image/png">',
    '<meta property="og:image:width" content="1200">',
    '<meta property="og:image:height" content="630">',
    '<meta property="og:image:alt" content="삼국지 천하도 — 청룡언월도를 짚고 선 관우와 제목">',
    '<meta name="twitter:card" content="summary_large_image">',
    '<meta name="twitter:title" content="' + TITLE + '">',
    '<meta name="twitter:description" content="' + DESC + '">',
    '<meta name="twitter:image" content="' + URL + 'icons/og.png">',
    '<script type="application/ld+json">' + LD + '</script>'])
a = '<meta name="description" content="삼국지 11 PK식 시스템의 모바일 삼국지 전략 게임">"""'
assert s.count(a) == 1
s = s.replace(a, head + '"""\n'
              '# v0.34(29): 링크 미리보기 — 깃허브 판에는 위의 og · twitter · canonical · JSON-LD(그림은 tools/make_og.py 가 만든 pwa/icons/og.png),\n'
              '#            아티팩트 판에는 미리보기 그림 하나(thumb.png — 페이지의 첫 8KB 안에 있어야 한다)\n'
              "ART_HEAD = '<link rel=\"artifact-thumbnail\" href=\"thumb.png\">'")
a2 = "html = html.replace('<!--__PWA_HEAD__-->', PWA_HEAD if pwa else '').replace('<!--__PWA_JS__-->', PWA_JS if pwa else '')"
assert s.count(a2) == 1
s = s.replace(a2, "html = html.replace('<!--__PWA_HEAD__-->', PWA_HEAD if pwa else (ART_HEAD if split else '')).replace('<!--__PWA_JS__-->', PWA_JS if pwa else '')")
a3 = "        copy_video(os.path.join(root, 'dist', 'artifact')); copy_tiles(os.path.join(root, 'dist', 'artifact', 'data'))"
assert s.count(a3) == 1
s = s.replace(a3, a3 + "\n        shutil.copy(os.path.join(root, 'pwa', 'icons', 'thumb.png'), os.path.join(root, 'dist', 'artifact', 'thumb.png'))      # v0.34(29)\n"
              "        assert 0 <= html.find('artifact-thumbnail') < 8000")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('build.py: 고침')
