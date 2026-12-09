# -*- coding: utf-8 -*-
"""v0.36 서비스 워커: 이름은 그대로인데 내용을 바꾼 곡 · 영상 — 받아 둔 옛것을 한 번만 지운다(dropStale).
   0.35 에서 일기토 곡(bgm/duel.mp3)을 바꾸면서 이것을 빠뜨렸다 — 0.34 까지 열어 본 폰(받아 둔 곡을 먼저 쓴다)에서는 옛 곡이 그대로 났다.
   묶음의 번호(BGM)를 올리면 열여섯 곡을 다 다시 받게 되므로, 바뀐 파일만 지우고 SHELL 에 표시(__fresh/<이름>)를 남겨 한 번만 한다."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F

w = F('pwa/sw.js')
w.rep("""   · 글꼴(Google Fonts): 받은 것을 저장해 두고 쓴다. */""",
"""   · v0.36: 이름은 그대로 두고 내용을 바꾼 곡 · 영상은 STALE 에 적는다 — 받아 둔 옛것을 한 번만 지우고 새것을 받는다(dropStale).
   · 글꼴(Google Fonts): 받은 것을 저장해 두고 쓴다. */""")
w.rep("""var VIDEO_FILES = ['title', 'opening', 'win', 'lose'].map(function (n) { return new URL('video/' + n + '.mp4', self.registration.scope).href; });
""",
"""var VIDEO_FILES = ['title', 'opening', 'win', 'lose'].map(function (n) { return new URL('video/' + n + '.mp4', self.registration.scope).href; });
/* v0.36: 이름은 그대로인데 내용을 바꾼 곡 · 영상 [표시의 이름, 묶음, 파일들] — 받아 둔 옛것을 지운다. 한 번만(SHELL 에 __fresh/<이름> 을 남긴다).
   묶음의 번호(BGM · VID)를 올리면 다른 곡 · 영상까지 다 다시 받게 되어, 바뀐 파일만 지운다. bgm35 = 0.35 에서 바꾼 일기토 곡(그때 빠뜨렸다) */
var STALE = [['bgm35', BGM, ['bgm/duel.mp3']]];
function dropStale() {
  return caches.open(SHELL).then(function (sh) {
    return STALE.reduce(function (p, s) {
      return p.then(function () {
        var mark = new URL('__fresh/' + s[0], self.registration.scope).href;
        return sh.match(mark).then(function (hit) {
          if (hit) return;
          return caches.open(s[1]).then(function (c) {
            return Promise.all(s[2].map(function (f) { return c.delete(new URL(f, self.registration.scope).href); }));
          }).then(function () { return sh.put(mark, new Response('1', { headers: { 'Content-Type': 'text/plain' } })); });
        });
      });
    }, Promise.resolve());
  }).catch(function () { /* */ });
}
""")
w.rep("""  }).then(function () { return self.clients.claim(); }));""",
      """  }).then(dropStale).then(function () { return self.clients.claim(); }));""")
w.rep("""  if (e.data === 'warm') e.waitUntil(warm(VID, VIDEO_FILES).then(function () { return warm(BGM, BGM_FILES); }));""",
      """  if (e.data === 'warm') e.waitUntil(dropStale().then(function () { return warm(VID, VIDEO_FILES); }).then(function () { return warm(BGM, BGM_FILES); }));      // v0.36: 바뀐 곡의 옛것을 먼저 지운다""")
w.save()
print('s4 ok')
