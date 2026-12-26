# -*- coding: utf-8 -*-
"""v0.56 다른 언어(일본어)를 판에 넣는다 — tools/build.py 가 쓴다.
   src/*.js 의 한글 글은 그대로 두고, 만들 때 화면에 나오는 글('…' 하나하나)을 L_[번호] 로 바꾼다. L_ 은 고른 언어의 표다(한국어면 본래의 글 그대로).
   이름처럼 값으로도 쓰이는 글은 한국어로 남긴다 — 판(저장)이 언어와 상관없이 같도록. 그것은 화면에 나갈 때 src/lang.js 가 옮긴다.
   i18n/ja.tsv(글) · ja_names.tsv(이름) · ja_bios.tsv(이름 → 열전) · ja_voice.tsv(음성의 뜻) · ja_page.tsv(index.html 의 글) · ja_ctx.tsv(자리에 따라 다른 뜻)
     한 줄에 하나: 한국어 ⇥ 일본어.  줄바꿈은 \\n.  '=' 만 있으면 옮기지 않는다(조사 쌍 · 옛 이름의 열쇠).
   python3 tools/langpack.py check  → 번역이 빠진 글 · 태그나 자리표시가 어긋난 번역 · 한글이 남은 번역"""
import os, re, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i18n
ROOT = i18n.ROOT; H = i18n.H
SKIP = {'roster.js', 'mapdata.js', 'histart.js', 'voicedata.js'}      # 통째로 값인 자료(명부 · 지도) · 음성의 뜻은 화면에서 옮긴다
NOTVAL = {'다른 연구(', '먼저 ', ' 연구해야 합니다', '가 끝나야 합니다', '도시가 ', '우리 거점과 길로 이어진 세력이어야 합니다', ' 청할 수 있습니다', '는 되어야 합니다', '돌아갑니다'}      # 글을 자르고 바꾸는 데 쓰인 토막: 양쪽을 함께 바꾸면 된다
VAL = set()      # 표에서 꺼내 판에 적히는 글(시험 tests/v56.js 가 찾아낸다)
unesc = lambda s: re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t'}.get(m.group(1), m.group(1)), s)
def rows(n):
    for ln in open(os.path.join(ROOT, 'i18n', n), encoding='utf-8'):
        ln = ln.rstrip('\n')
        if ln and not ln.startswith('# '): yield ln.split('\t')
KEEP = re.compile(r'var (?:SURN2|KID_NAMES|GIRL_NAMES) = \[[^\]]*▯')      # 아이의 이름을 짓는 표: 판에 적힌다
class Lang(object):
    def __init__(self):
        self.ja = {unesc(a): unesc(b) for a, b in rows('ja.tsv')}
        self.names = dict(rows('ja_names.tsv')); self.bios = {a: unesc(b) for a, b in rows('ja_bios.tsv')}
        self.voice = {unesc(a): unesc(b) for a, b in rows('ja_voice.tsv')}; self.page = {unesc(a): unesc(b) for a, b in rows('ja_page.tsv')}
        self.ctx = [(a, f, re.compile(r) if r else None, t.replace('·', ' ')) for a, f, r, t in ((x + [''] * 4)[:4] for x in rows('ja_ctx.tsv'))]
        self.src = i18n.scan()
        B = json.loads(re.search(r'^var BIOS ?= ?(\{.*?\});', open(os.path.join(ROOT, 'src', 'bios.js'), encoding='utf-8').read(), re.S | re.M).group(1)) if False else {}
        self.vals = ({s for f, a, b, s, k, t in self.src if k} | set(self.names) | VAL) - NOTVAL
        self.idx = {}; self.ko = []; self.out = []; self.miss = []
    def tr(self, f, s, t, a, b):
        """이 자리의 번역. None = 바꾸지 않는다"""
        p = re.sub(r'\s+', ' ', t[max(0, a - 120):a]) + '▯' + re.sub(r'\s+', ' ', t[b:b + 80])
        if KEEP.search(p): return None
        for k, ff, r, x in self.ctx:
            if k == s and ff == f and (r is None or r.search(p)): return x
        if s in self.vals: return None
        if f == 'bios.js' and s in self.biotx: return self.bios[self.biotx[s]]
        j = self.ja.get(s)
        if j is None: self.miss.append((f, t.count('\n', 0, a) + 1, s)); return None
        return None if j == '=' else j
    def num(self, k, j):
        if (k, j) not in self.idx: self.idx[(k, j)] = len(self.ko); self.ko.append(k); self.out.append(j)
        return self.idx[(k, j)]
    def apply(self, f, t):
        if f not in i18n.FILES or f in SKIP: return t
        o, p = [], 0
        if f == 'bios.js': self.biotx = bio_texts(t)
        for a, b in i18n.tokens(t):
            q = t[a:b]
            if not H.search(q): continue
            s = i18n.dec(q); fx = (f, s)
            if i18n.idctx(t, a, b) and s not in NOTVAL: continue
            j = self.tr(f, s, t, a, b)
            if j is None: continue
            o.append(t[p:a]); o.append('L_[%d]' % self.num(s, j)); p = b
        o.append(t[p:]); return ''.join(o)
    def tables(self):
        """앞에 붙는 표. L_KO/L_JA = 글, L_V = 값으로 남은 글(이름 …), L_X = 음성의 뜻 · 첫 화면의 글"""
        js = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</script', '<\\/script').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
        V = {k: self.names.get(k) or self.ja.get(k) for k in sorted(self.vals)}
        self.noval = [k for k, v in V.items() if not v]
        V = {k: v for k, v in V.items() if v and v != '='}
        X = {s: self.ja[s] for f, a, b, s, k, t in self.src if f in SKIP and s in self.ja and s not in self.vals and self.ja[s] != '='}      # 명부 · 지도의 글(시나리오의 이름과 풀이)
        self.miss += [(f, t.count('\n', 0, a) + 1, s) for f, a, b, s, k, t in self.src if f in SKIP and f != 'voicedata.js' and s not in self.ja and s not in self.vals]
        X.update(self.page); X.update({k: v for k, v in self.voice.items() if k not in self.page})
        return ('var L_KO = ' + js(self.ko) + ';\nvar L_JA = ' + js(self.out) + ';\nvar L_V = ' + js(V) + ';\nvar L_X = ' + js(X) + ';\nvar L_ = LANG === \'ja\' ? L_JA : L_KO;\n')
def bio_texts(t):
    m = {}
    for x in re.finditer(r"""(['"])([가-힣]+)\1\s*:\s*(['"])((?:\\.|(?!\3).)*)\3""", t):
        s = i18n.dec(x.group(3) + x.group(4) + x.group(3))
        if len(s) > 15: m[s] = x.group(2)
    return m
def check(L):
    bad = []
    for k, j in list(L.ja.items()) + list(L.page.items()) + list(L.voice.items()) + [(a + ' 열전', b) for a, b in L.bios.items()] + list(L.names.items()):
        if j == '=': continue
        if H.search(j): bad.append(('한글', k, j)); continue
        at = lambda s: sorted(re.sub(r'(aria-label|title|placeholder|content|alt)="[^"]*"?', r'\1', x) for x in re.findall(r'<(?=[/a-zA-Z!"])[^<>]*>?', s))
        if at(k) != at(j) and not re.fullmatch(r'\s*<small>.*</small>', k): bad.append(('태그', k, j))
        elif sorted(re.findall(r'\{(?!을|이라|으로|이|은)[a-z0-9]+\}', k)) != sorted(re.findall(r'\{[a-z0-9]+\}', j)): bad.append(('자리', k, j))
        elif k.count('"') != j.count('"'): bad.append(('따옴표', k, j))
    return bad
if __name__ == '__main__' and sys.argv[1:2] == ['emit']:      # 시험용: 글이 바뀐 코드를 폴더에 쓴다(_lang.js = 표)
    L = Lang(); d = sys.argv[2]; os.makedirs(d, exist_ok=True)
    for f in i18n.FILES + ['lang.js']: open(os.path.join(d, f), 'w', encoding='utf-8').write(L.apply(f, open(os.path.join(ROOT, 'src', f), encoding='utf-8').read()))
    open(os.path.join(d, '_lang.js'), 'w', encoding='utf-8').write(L.tables()); print('emit', d, len(L.ko)); sys.exit(0)
if __name__ == '__main__':
    L = Lang()
    for f in i18n.FILES: L.apply(f, open(os.path.join(ROOT, 'src', f), encoding='utf-8').read())
    L.tables(); bad = check(L)
    print('글', len(L.ko), '· 값', len(L.vals), '· 빠진 글', len(L.miss), '· 옮길 말이 없는 값', len(L.noval), '· 어긋난 번역', len(bad))
    for x in L.miss[:40]: print('  빠짐', x)
    for x in L.noval[:60]: print('  값', x, end='')
    for x in bad[:40]: print('  ', x)
    sys.exit(1 if L.miss or L.noval or bad else 0)
