/* 삼국지 천하도 — 서비스 워커: 한 번 연 뒤에는 인터넷이 없어도 열린다.
   · 화면(index.html): 저장해 둔 것을 바로 연다. 인터넷이 되면 먼저 서버의 것이 바뀌었는지만 짧게 묻고(HEAD, 2.5초까지),
     바뀌었으면 새 화면을 받아 저장한 뒤 그것을 연다. 그래서 새 판을 올리면 다음에 열 때 바로 바뀐다.
   · 아이콘·manifest: 저장해 둔 것을 쓴다. 바꾸면 SHELL 의 번호를 올린다(v0.18: 아이콘의 낙관이 天下圖 로 바뀌어 2).
   · 음악(bgm/*.mp3): 화면이 뜬 뒤에 차례로 받아 둔다(페이지가 'warm' 을 보낸다). 받아 둔 곡은 구간 요청(Range)에도 잘라서 답한다.
     곡을 바꾸면 BGM 의 번호를 올린다.
   · 영상(video/*.mp4 — v0.19): 음악과 같이 받아 두고 구간 요청에도 답한다(영상이 먼저, 그다음 음악). 영상을 바꾸면 VID 의 번호를 올린다.
   · v0.33: 긴 영상(era_* · end_* · intro)은 미리 받지 않고, 처음 틀 때 받아 둔다(keepWhole).
   · v0.34: 음악은 16곡을 모두 미리 받아 둔다(0.33 에서는 새 여덟 곡을 처음 틀 때 받았다 — 인터넷이 없을 때 성을 치면 공성 곡 대신 코드로 낸 음악이 났다).
   · v0.36: 이름은 그대로 두고 내용을 바꾼 곡 · 영상은 STALE 에 적는다 — 받아 둔 옛것을 한 번만 지우고 새것을 받는다(dropStale).
   · v0.40.1: 여는 순간의 로고 영상도 미리 받아 둔다(맨 먼저). 처음 틀 때에도 받아 둔다(keepWhole).
   · v0.40.2: 로고 영상의 파일이 video/aaronk.mp4 로 바뀌었다(화면을 통째로 덮는 세로 영상). 받아 둔 0.40.1 의 video/logo.mp4 는 지운다(STALE 의 logo402).
   · v0.55.1: 로고가 5001 games 의 그림으로 바뀌어(화면 안에 들어 있다) 로고 영상은 받지 않는다. 받아 둔 video/aaronk.mp4 는 지운다(STALE 의 logo551).
   · 글꼴(Google Fonts): 받은 것을 저장해 두고 쓴다. */
/* v0.52(12-23): manifest 의 앱 이름표(id)를 '/chunhado/' 로 바꿨다('./' 는 주소의 맨 위를 뜻해 같은 주소의 다른 앱과 겹친다). 이 파일이 바뀌면 설치 단계가
   아이콘 · manifest 를 새로 받아 덮어쓰므로 SHELL 의 번호는 그대로 둔다(올리면 __fresh 표시가 사라져 STALE 의 곡 · 영상을 다시 받는다).
   화면(index.html, 48MB)은 이미 받아 둔 것이 있으면 설치 단계에서 다시 받지 않는다 — 바뀌었는지는 열 때마다 page() 가 묻는다 */
/* v0.55(12-25): 그림 · 음성이 화면(index.html)에서 나와 res/<지문>.webp · jpg · mp3 로 따로 있다. 쓸 때 받아 RES 에 간직한다(이름에 지문이 있어 바뀌면 새로 받는다).
   · 페이지가 { t: 'warm' | 'lite', list: 'res/list-<지문>.json' } 을 보낸다. warm(앱으로 설치해 열었고 데이터 절약 · 이동 통신이 아닐 때) = 그림 · 음성 · 영상 · 음악을 모두 미리 받는다. lite(브라우저) = 미리 받지 않는다.
   · 둘 다 목록이 바뀌었으면 쓰지 않게 된 옛 그림을 치운다(resTidy). 옛 페이지의 'warm'(글자)은 받지 않는다 — 다음에 열 때 새 화면으로 바뀐다 */
var RES = 'chunhado-res-1';
/* v0.42: 일기토 · 설전의 움직이는 그림(duel/*.webp)은 미리 받지 않고 처음 쓸 때 받아 둔다. 이름에 내용의 지문이 있어 바뀌면 새로 받는다 */
var DUEL = 'chunhado-duel-1';
var HISTC = 'chunhado-hist-1';      // v0.44(100): 역사의 갈림길 그림(hist/*.webp) — 같은 방식
var SHELL = 'chunhado-shell-2', BGM = 'chunhado-bgm-1', FONT = 'chunhado-font-1', VID = 'chunhado-video-1', TILE = 'chunhado-tile-1';      // TILE(v0.26): 가까이 당겼을 때의 바탕 그림 조각
var HOME = new URL('./', self.registration.scope).href;
var SHELL_FILES = [HOME, 'manifest.webmanifest', 'manifest.ja.webmanifest', 'icons/icon-192.png', 'icons/favicon-48.png'];      // v0.55: 큰 아이콘 셋(0.9MB)은 미리 받지 않는다(쓰이면 shellFile 이 간직한다)
var BGM_FILES = ['title', 'field1', 'field2', 'tense', 'battle1', 'battle2', 'victory', 'defeat', 'siege', 'duel', 'battle3', 'battle4', 'tense2', 'field3', 'field4', 'field5',
  'z_si', 'z_yu', 'z_yan', 'z_ji', 'z_you', 'z_bing', 'z_qing', 'z_xu', 'z_liang', 'z_yi', 'z_nan', 'z_jing', 'z_yang'].map(function (n) { return new URL('bgm/' + n + '.mp3', self.registration.scope).href; });      // v0.41(88): 주마다의 곡 13 (음성은 v0.55 부터 res/ 에)
var VIDEO_FILES = ['title', 'opening', 'win', 'lose', 'war_wall', 'war_gate', 'war_lost', 'war_rout', 'war_foot', 'war_cav', 'war_bow', 'war_ship', 'war_fire'].map(function (n) { return new URL('video/' + n + '.mp4', self.registration.scope).href; });
/* v0.36: 이름은 그대로인데 내용을 바꾼 곡 · 영상 [표시의 이름, 묶음, 파일들] — 받아 둔 옛것을 지운다. 한 번만(SHELL 에 __fresh/<이름> 을 남긴다).
   묶음의 번호(BGM · VID)를 올리면 다른 곡 · 영상까지 다 다시 받게 되어, 바뀐 파일만 지운다. bgm35 = 0.35 에서 바꾼 일기토 곡(그때 빠뜨렸다) */
var STALE = [['bgm35', BGM, ['bgm/duel.mp3']],
             ['vid37', VID, ['video/era_190.mp4', 'video/era_207.mp4', 'video/era_221.mp4', 'video/era_234.mp4']],      // vid37 = 0.37 에서 장면을 고친 시대 영상 네 편
             ['logo402', VID, ['video/logo.mp4']],      // logo402 = 0.40.1 의 로고 영상(0.40.2 부터 video/aaronk.mp4 를 쓴다 — 쓰지 않는 파일을 치운다)
             ['logo551', VID, ['video/aaronk.mp4']]];      // logo551 = 0.55 까지의 로고 영상(0.55.1 부터 로고는 화면 안의 그림이다)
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

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(SHELL).then(function (c) { return c.match(HOME).then(function (hit) { return c.addAll(hit ? SHELL_FILES.slice(1) : SHELL_FILES); }); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k.indexOf('chunhado-') === 0 && k !== SHELL && k !== BGM && k !== FONT && k !== VID && k !== TILE && k !== DUEL && k !== HISTC && k !== RES; }).map(function (k) { return caches.delete(k); }));
  }).then(dropStale).then(resMove).then(function () { return self.clients.claim(); }));
});
self.addEventListener('message', function (e) {
  var d = e.data; if (!d || !d.t) return;
  var job = dropStale().then(function () { return d.list ? resTidy(d.list) : null; });      // v0.36: 바뀐 곡의 옛것을 먼저 지운다
  if (d.seen && d.seen.length) job = job.then(function () { return resGet(d.seen, 'force-cache'); });
  if (d.t === 'warm') job = job.then(function () { return d.list ? resWarm(d.list) : null; }).then(function () { return warm(VID, VIDEO_FILES); }).then(function () { return warm(BGM, BGM_FILES); });
  e.waitUntil(job);
});
/* v0.55 res/ — 그림 · 음성 파일 */
function resUrl(n) { return new URL('res/' + n, self.registration.scope).href; }
function resList(list) { return fetch(new URL(list, self.registration.scope).href).then(function (r) { if (!r.ok) throw new Error('list ' + r.status); return r.json(); }); }      // ['<지문>.webp', …]
function resTidy(list) {                                         // 목록에 없는 옛 파일을 지운다 — 목록이 바뀐 뒤 한 번만
  var mark = new URL('__' + list, self.registration.scope).href;
  return caches.open(SHELL).then(function (sh) {
    return sh.match(mark).then(function (hit) {
      if (hit) return;
      return resList(list).then(function (L) {
        var ok = {}; L.forEach(function (n) { ok[resUrl(n)] = 1; });
        return caches.open(RES).then(function (c) { return c.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return !ok[k.url]; }).map(function (k) { return c.delete(k); })); }); });
      }).then(function () { return sh.keys(); }).then(function (ks) { return Promise.all(ks.filter(function (k) { return k.url.indexOf('/__res/') > 0; }).map(function (k) { return sh.delete(k); })); })
        .then(function () { return sh.put(mark, new Response('1', { headers: { 'Content-Type': 'text/plain' } })); });
    });
  }).catch(function () { /* 다음에 */ });
}
function resWarm(list) { return resList(list).then(function (L) { return resGet(L.map(resUrl)); }).catch(function () { /* */ }); }      // 모두 미리 받는다. 끊기면 다음에 열 때 이어서
function resGet(us, how) {                                       // 없는 것만, 한 번에 여섯씩. how = 'force-cache' 이면 브라우저가 이미 받은 것을 그대로 옮긴다
    return caches.open(RES).then(function (c) {
      return c.keys().then(function (ks) {
        var have = {}, todo; ks.forEach(function (k) { have[k.url] = 1; }); todo = us.filter(function (u) { return !have[u] && u.indexOf(self.registration.scope + 'res/') === 0; });
        function one() { var u = todo.shift(); if (!u) return Promise.resolve(); return fetch(u, how ? { cache: how } : {}).then(function (r) { if (r && r.status === 200) return c.put(u, r); }).catch(function () { /* */ }).then(one); }
        return Promise.all([one(), one(), one(), one(), one(), one()]);
      });
    }).catch(function () { /* */ });
}
function resMove() {                                             // 0.54 의 서비스 워커가 화면 묶음(SHELL)에 넣어 둔 res/ 파일을 제자리로
  return Promise.all([caches.open(SHELL), caches.open(RES)]).then(function (cs) {
    return cs[0].keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return /\/res\/[0-9a-f]+\.(webp|jpg|mp3)$/.test(k.url); }).map(function (k) { return cs[0].match(k).then(function (r) { return cs[1].put(k, r); }).then(function () { return cs[0].delete(k); }); })); });
  }).catch(function () { /* */ });
}

/* 음악을 미리 받아 둔다. 이미 있는 곡은 건너뛰고, 한 곡씩 차례로. 실패해도 괜찮다 — 틀 때 인터넷에서 받는다 */
function warm(name, files) {
  return caches.open(name).then(function (c) {
    return files.reduce(function (p, u) {
      return p.then(function () {
        return c.match(u).then(function (hit) {
          if (hit) return;
          return fetch(u).then(function (r) { if (r && r.status === 200) return c.put(u, r); });
        });
      }).catch(function () { /* */ });
    }, Promise.resolve());
  });
}
function tag(r) { return r ? (r.headers.get('etag') || r.headers.get('last-modified') || '').replace(/^W\//, '') : ''; }
function within(p, ms) { return new Promise(function (ok, no) { var t = setTimeout(function () { no(new Error('timeout')); }, ms); p.then(function (v) { clearTimeout(t); ok(v); }, function (x) { clearTimeout(t); no(x); }); }); }
function fetchPage(c) {
  return fetch(HOME, { cache: 'no-store' }).then(function (r) {
    if (r && r.ok) return c.put(HOME, r.clone()).then(function () { return r; }, function () { return r; });
    return r;
  });
}
function page() {
  return caches.open(SHELL).then(function (c) {
    return c.match(HOME).then(function (hit) {
      if (!hit) return fetchPage(c);
      return within(fetch(HOME, { method: 'HEAD', cache: 'no-store' }), 2500).then(function (h) {
        if (h && h.ok && tag(h) && tag(h) !== tag(hit)) return fetchPage(c).then(function (r) { return r && r.ok ? r : hit; }, function () { return hit; });
        return hit;
      }, function () { return hit; });                       // 인터넷이 없거나 느리다 → 저장해 둔 화면
    });
  });
}
/* v0.33: 미리 받아 두지 않은 곡 · 영상을 처음 틀 때 받아 둔다. 브라우저는 보통 'bytes=0-' 로 묻고 서버는 파일 전체를 206 으로 준다 —
   그 답이 파일 전체일 때만(200 이거나, 206 이면서 0번부터 끝까지) 복사해 둔다. 중간에 끊기면 저장하지 않는다(다음에 다시) */
function keepWhole(e, c, url, r, type) {
  try {
    if (!r || !(r.status === 200 || r.status === 206)) return;
    if (r.status === 206) { var m = /^bytes 0-(\d+)\/(\d+)$/.exec(r.headers.get('content-range') || ''); if (!m || +m[1] + 1 !== +m[2]) return; }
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
      if (!hit) return fetch(req).then(function (r) { keepWhole(e, c, url, r, type); return r; });      // 아직 받아 두지 못한 곡 · 영상 — 통째로 온 답이면 받아 둔다(v0.33)
      var range = req.headers.get('range');
      if (!range) return hit;
      return hit.arrayBuffer().then(function (buf) {
        var m = /bytes=(\d*)-(\d*)/.exec(range), n = buf.byteLength, a, b;
        if (!m || (m[1] === '' && m[2] === '')) return new Response(buf, { status: 200, headers: { 'Content-Type': type, 'Content-Length': String(n) } });
        if (m[1] === '') { a = Math.max(0, n - (+m[2])); b = n - 1; } else { a = +m[1]; b = m[2] === '' ? n - 1 : Math.min(+m[2], n - 1); }
        if (a > b || a >= n) return new Response(null, { status: 416, headers: { 'Content-Range': 'bytes */' + n } });
        return new Response(buf.slice(a, b + 1), { status: 206, statusText: 'Partial Content',
          headers: { 'Content-Type': type, 'Content-Range': 'bytes ' + a + '-' + b + '/' + n, 'Content-Length': String(b - a + 1), 'Accept-Ranges': 'bytes' } });
      });
    });
  });
}
function shellFile(req) {
  return caches.open(SHELL).then(function (c) {
    return c.match(req, { ignoreSearch: true }).then(function (hit) {
      return hit || fetch(req).then(function (r) { if (r && r.ok && r.status === 200) c.put(req, r.clone()); return r; });
    });
  });
}
function font(e, req, keep) {
  return caches.open(FONT).then(function (c) {
    return c.match(req).then(function (hit) {
      if (hit && keep) return hit;                           // 글꼴 파일은 바뀌지 않는다
      var net = fetch(req).then(function (r) { if (r && r.ok) c.put(req, r.clone()); return r; });
      if (hit) { e.waitUntil(net.then(function () { /* */ }, function () { /* */ })); return hit; }   // 글꼴 목록(css)은 저장한 것을 쓰고 뒤에서 새로 받는다
      return net;
    });
  });
}
var tileSet = '';
function tileTidy(c, url) {                                  // v0.45: 지도가 바뀌면 옛 조각(다른 지문의 폴더)은 다시 쓰이지 않는다 — 한 번만 치운다
  var m = /\/tiles\/(t4-[0-9a-f]+)\//.exec(url); if (!m || tileSet === m[1]) return; tileSet = m[1];
  c.keys().then(function (ks) { ks.forEach(function (k) { if (k.url.indexOf('/tiles/' + tileSet + '/') < 0) c.delete(k); }); });
}
function tile(req) {                                         // 조각: 저장해 둔 것이 있으면 그것, 없으면 받아서 저장
  return caches.open(TILE).then(function (c) {
    return c.match(req).then(function (hit) {
      if (hit) return hit;
      return fetch(req).then(function (r) { if (r && r.ok) { c.put(req, r.clone()); tileTidy(c, req.url); } return r; });
    });
  });
}
self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin === self.location.origin) {
    if (url.href.indexOf(self.registration.scope) !== 0) return;
    if (req.mode === 'navigate') {                          // 게임 화면만 맡는다. 다른 문서(옛 판 등)는 그대로 인터넷에서
      if (url.href.split('?')[0].split('#')[0] === HOME || url.pathname === new URL('index.html', self.registration.scope).pathname) e.respondWith(page());
      return;
    }
    if (/\/tiles\/t4-[0-9a-f]+\/[0-9]+_[0-9]+\.webp$/.test(url.pathname)) { e.respondWith(tile(req)); return; }
    if (/\/res\/[0-9a-f]+\.(webp|jpg|mp3)$/.test(url.pathname)) { e.respondWith(caches.open(RES).then(function (c) { return c.match(req.url).then(function (hit) { return hit || fetch(req).then(function (r) { if (r && r.status === 200) c.put(req.url, r.clone()); return r; }); }); })); return; }      // v0.55
    if (/\/res\/list-[0-9a-f]+\.json$/.test(url.pathname)) return;
    if (/\/duel\/[^/]+\.webp$/.test(url.pathname)) { e.respondWith(caches.open(DUEL).then(function (c) { return c.match(req.url).then(function (hit) { return hit || fetch(req).then(function (r) { if (r && r.status === 200) c.put(req.url, r.clone()); return r; }); }); })); return; }
    if (/\/hist\/[^/]+\.webp$/.test(url.pathname)) { e.respondWith(caches.open(HISTC).then(function (c) { return c.match(req.url).then(function (hit) { return hit || fetch(req).then(function (r) { if (r && r.status === 200) c.put(req.url, r.clone()); return r; }); }); })); return; }
    if (/\/voice\/[^/]+\.json$/.test(url.pathname)) { e.respondWith(caches.open(BGM).then(function (c) { return c.match(req.url).then(function (hit) { return hit || fetch(req).then(function (r) { if (r && r.status === 200) c.put(req.url, r.clone()); return r; }); }); })); return; }      // v0.41(88)
    if (/\/bgm\/[^/]+\.mp3$/.test(url.pathname)) { e.respondWith(media(req, BGM, 'audio/mpeg', e)); return; }
    if (/\/video\/[^/]+\.(mp4|webm)$/.test(url.pathname)) { e.respondWith(media(req, VID, /\.webm$/.test(url.pathname) ? 'video/webm' : 'video/mp4', e)); return; }
    e.respondWith(shellFile(req));
    return;
  }
  if (url.hostname === 'fonts.gstatic.com') e.respondWith(font(e, req, true));
  else if (url.hostname === 'fonts.googleapis.com') e.respondWith(font(e, req, false));
});
