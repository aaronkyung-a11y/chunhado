# -*- coding: utf-8 -*-
"""v0.28.1 의 고침 스크립트가 함께 쓰는 도우미: 파일을 읽고, '꼭 n번 나오는 글'만 바꾸고, 쓴다."""
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def rd(p): return io.open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, s): io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='\n').write(s)


def rep(s, a, b, n=1):
    assert s.count(a) == n, ('바꿀 글이 %d번 나온다(바란 것 %d): %s' % (s.count(a), n, a[:90]))
    return s.replace(a, b)


class F(object):
    def __init__(self, p): self.p = p; self.s = rd(p)
    def rep(self, a, b, n=1): self.s = rep(self.s, a, b, n); return self
    def has(self, a): return a in self.s
    def save(self): wr(self.p, self.s)
