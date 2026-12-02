# -*- coding: utf-8 -*-
"""v0.33 서비스 워커: 새 음악 여덟 곡과 긴 영상 열여섯 편은 미리 받지 않는다(합쳐 66MB — 휴대폰 데이터). 처음 틀 때 받아 두고, 다음부터는 인터넷 없이도 튼다.
   미리 받아 두는 것(BGM_FILES · VIDEO_FILES)은 전과 같다 — 제목 · 평시 1 · 2 · 긴장 · 전투 1 · 2 · 승리 · 패배, 제목 · 오프닝 · 승리 · 패배 영상."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
w = F('pwa/sw.js')
w.rep("""   · 글꼴(Google Fonts): 받은 것을 저장해 두고 쓴다. */""",
"""   · v0.33: 새 음악(field3 ~ 5 · tense2 · battle3 · 4 · duel · siege)과 긴 영상(era_* · end_* · intro)은 미리 받지 않고, 처음 틀 때 받아 둔다(keepWhole).
   · 글꼴(Google Fonts): 받은 것을 저장해 두고 쓴다. */""")
w.rep("""function media(req, name, type) {
  var url = req.url.split('?')[0];
  return caches.open(name).then(function (c) {
    return c.match(url).then(function (hit) {
      if (!hit) return fetch(req);                           // 아직 받아 두지 못한 곡""",
"""/* v0.33: 미리 받아 두지 않은 곡 · 영상을 처음 틀 때 받아 둔다. 브라우저는 보통 'bytes=0-' 로 묻고 서버는 파일 전체를 206 으로 준다 —
   그 답이 파일 전체일 때만(200 이거나, 206 이면서 0번부터 끝까지) 복사해 둔다. 중간에 끊기면 저장하지 않는다(다음에 다시) */
function keepWhole(e, c, url, r, type) {
  try {
    if (!r || !(r.status === 200 || r.status === 206)) return;
    if (r.status === 206) { var m = /^bytes 0-(\\d+)\\/(\\d+)$/.exec(r.headers.get('content-range') || ''); if (!m || +m[1] + 1 !== +m[2]) return; }
    var n = +(r.headers.get('content-length') || 0), job = r.clone().arrayBuffer().then(function (buf) {
      if (!buf.byteLength || (n && buf.byteLength !== n)) return;
      return c.put(url, new Response(buf, { status: 200, headers: { 'Content-Type': type, 'Content-Length': String(buf.byteLength) } }));
    }).catch(function () { /* */ });
    if (e && e.waitUntil) e.waitUntil(job);
  } catch (x) { /* */ }
}
function media(req, name, type, e) {
  var url = req.url.split('?')[0];
  return caches.open(name).then(function (c) {
    return c.match(url).then(function (hit) {
      if (!hit) return fetch(req).then(function (r) { keepWhole(e, c, url, r, type); return r; });      // 아직 받아 두지 못한 곡 · 영상 — 통째로 온 답이면 받아 둔다(v0.33)""")
w.rep("""e.respondWith(media(req, BGM, 'audio/mpeg')); return; }""", """e.respondWith(media(req, BGM, 'audio/mpeg', e)); return; }""")
w.rep("""e.respondWith(media(req, VID, /\\.webm$/.test(url.pathname) ? 'video/webm' : 'video/mp4')); return; }""", """e.respondWith(media(req, VID, /\\.webm$/.test(url.pathname) ? 'video/webm' : 'video/mp4', e)); return; }""")
w.save()
print('s4_sw ok')
