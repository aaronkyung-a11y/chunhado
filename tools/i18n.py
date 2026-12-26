# -*- coding: utf-8 -*-
"""v0.56 다른 언어 판 — 소스의 한글 글을 찾아 번역표와 잇는다.
   src/*.js 는 한국어 그대로 둔다. 만들 때(tools/build.py) 화면에 나오는 글('…' 안의 한글)을 L_[번호] 로 바꾸고, 번호마다의 글을 한국어 · 일본어 두 표로 넣는다.
   · 이름처럼 '값'으로 쓰이는 글(열쇠 · 비교 · 이름 찾기)은 바꾸지 않는다. 그것은 화면에 나갈 때 src/lang.js 가 옮긴다
   python3 tools/i18n.py extract   → i18n/_all.json (글마다: 번호 · 글 · 파일 · 앞뒤 · 값으로 쓰이는가)
   python3 tools/i18n.py check     → 번역이 빠진 글 · 태그가 어긋난 번역"""
import re, os, sys, json, glob, hashlib
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FILES = ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'hist.js', 'rel.js', 'grand.js', 'tribes.js', 'isle.js', 'ai.js', 'fx.js', 'ui3d.js', 'duel.js', 'duelfx.js', 'duelart.js', 'cine.js', 'war.js', 'chron.js', 'guide.js', 'ui_panels.js', 'voice.js', 'voicedata.js']
H = re.compile('[가-힣ㄱ-ㅎㅏ-ㅣ]')
def tokens(t):
    """JS 를 훑어 문자열의 (시작, 끝) 과 앞 · 뒤의 뜻있는 글자를 낸다(주석 · 정규식은 건너뛴다)"""
    i, n, prev, word, out = 0, len(t), '', '', []
    KW = {'return', 'typeof', 'case', 'in', 'of', 'delete', 'void', 'throw', 'new', 'else', 'do'}
    while i < n:
        c = t[i]
        if c == '/' and t[i + 1:i + 2] == '/': j = t.find('\n', i); i = n if j < 0 else j; continue
        if c == '/' and t[i + 1:i + 2] == '*': i = t.index('*/', i) + 2; continue
        if c in '\'"`':
            j = i + 1
            while t[j] != c: j += 2 if t[j] == '\\' else 1
            out.append((i, j + 1)); i = j + 1; prev, word = 's', ''; continue
        if c == '/' and (prev in '(,=:[!&|?{};+-*%<>~^' or prev == '' or word in KW):
            j, cl = i + 1, False
            while t[j] != '/' or cl:
                if t[j] == '\\': j += 1
                elif t[j] == '[': cl = True
                elif t[j] == ']': cl = False
                j += 1
            i = j + 1; prev, word = 'r', ''; continue
        if c.isalnum() or c in '_$': word = (word + c) if prev == 'w' else c; prev = 'w'; i += 1; continue
        if not c.isspace(): prev, word = c, ''
        elif prev == 'w': prev = 'w '
        if prev == 'w ': prev = 'w'; i += 1; continue
        i += 1
    return out
def dec(q):
    s = q[1:-1]
    return re.sub(r'\\(u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|.)', lambda m: chr(int(m.group(1)[1:], 16)) if m.group(1)[0] in 'ux' and len(m.group(1)) > 1 else {'n': '\n', 't': '\t', 'r': '\r', 'b': '\b'}.get(m.group(1), m.group(1)), s, flags=re.S)
IDFN = re.compile(r'(?:offByName|facByName|cityByName|baseByName|indexOf|lastIndexOf|hasSk|hasSkill|sk|has|byName|cityId|cityOf|facOf|itemByName|strHash|omenRoll|getElementById|querySelector|querySelectorAll|closest|replace|split|test|match|charAt|bid|B_|city|getItem|setItem)\(\s*$')
def idctx(t, a, b):
    """이 문자열이 값으로 쓰이는 자리인가: 열쇠 · 비교 · case · X['…'] · 이름을 찾는 함수의 인자"""
    pre, post = t[max(0, a - 60):a].rstrip(), t[b:b + 12].lstrip()
    if post.startswith(':') and re.search(r'[{,]\s*(?:/\*[^*]*\*/\s*)?$', pre): return 'key'
    if re.search(r'(?:===|!==|==|!=)$', pre) or re.match(r'(?:===|!==|==|!=)', post): return 'cmp'
    if re.search(r'\bcase$', pre): return 'case'
    if pre.endswith('[') and post.startswith(']') and re.search(r'[\w\])]\[$', pre): return 'idx'
    if IDFN.search(pre): return 'fn'
    return ''
def scan():
    out = []
    for f in FILES:
        t = open(os.path.join(ROOT, 'src', f), encoding='utf-8').read()
        for a, b in tokens(t):
            q = t[a:b]
            if H.search(q): out.append((f, a, b, dec(q), idctx(t, a, b), t))
    return out
if __name__ == '__main__' and sys.argv[1:2] == ['extract']:
    A, byt = scan(), {}
    for f, a, b, s, k, t in A:
        e = byt.setdefault(s, {'t': s, 'f': [], 'id': [], 'c': []})
        if f not in e['f']: e['f'].append(f)
        if k and k not in e['id']: e['id'].append(k)
        if len(e['c']) < 4: e['c'].append((f, t.count('\n', 0, a) + 1, t[max(0, a - 70):a].replace('\n', ' '), t[b:b + 50].replace('\n', ' ')))
    L = list(byt.values()); json.dump(L, open(os.path.join(ROOT, 'i18n', '_all.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(A), '곳', len(L), '글', sum(len(H.findall(e['t'])) for e in L), '자 · 값으로 쓰이는 글', sum(1 for e in L if e['id']))
