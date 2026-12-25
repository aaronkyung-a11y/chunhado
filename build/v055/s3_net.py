# -*- coding: utf-8 -*-
"""v0.55 받는 양 줄이기 — 앱판(--pwa)에서는 그림 · 음성을 따로 된 파일(res/<지문>.webp · jpg · mp3)로 두고, 보일 때 · 말할 때 받는다(ui3d · voice · war · ui_panels · sw).
   요청(12-25 07:25): "그리고 받는 양을 줄이는 것까지 실행"
   · PIC_POR · PIC_SCN(초상 · 장면의 지문) · TERRAIN_URL · SPRITES/SOLDIERS 의 u · VOICE_DATA 의 값은 tools/build.py 가 넣는다. 한 파일짜리 판(오프라인)과 아티팩트 판은 전과 같다
   · 서비스 워커: 받은 것은 그대로 간직하고, 미리 다 받아 두는 일은 앱으로 설치해 열었을 때만"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
g = F('src/ui3d.js')
g.rep("  window.POR_BUILT = true;", "  if (typeof PIC_POR !== 'undefined') for (k in PIC_POR) POR_URL[k] = 'res/' + PIC_POR[k] + '.webp';      // v0.55 앱판: 초상은 따로 된 파일 — 보일 때 받는다\n  window.POR_BUILT = true;")
g.rep("  function img(src, done) { var im = new Image(); R3.loading++; im.onload = function () { done(im); R3.loading--; if (!R3.loading) { R3.ready = true; requestDraw(); } }; im.onerror = function () { R3.loading--; }; im.src = src; }", """  function img(src, done, n) {                                           // v0.55: 따로 된 파일이면 못 받았을 때 다시 받는다(0.7 · 1.4 · 2.8 … 5초 뒤에)
    var im = new Image(); if (!n) R3.loading++;
    im.onload = function () { done(im); R3.loading--; if (!R3.loading) { R3.ready = true; requestDraw(); } };
    im.onerror = function () { if (/^res\\//.test(src)) setTimeout(function () { img(src, done, (n || 0) + 1); }, Math.min(5000, 700 * Math.pow(2, n || 0))); else R3.loading--; };
    im.src = src;
  }""")
g.rep("    if (typeof TERRAIN_URL !== 'string') { img(URL.createObjectURL(b64blob(TERRAIN_B64, 'image/jpeg')), done); return; }", "    if (typeof TERRAIN_URL !== 'string') { img(URL.createObjectURL(b64blob(TERRAIN_B64, 'image/jpeg')), done); return; }\n    if (/^res\\//.test(TERRAIN_URL)) { img(TERRAIN_URL, done); return; }      // v0.55 앱판")
g.rep("  var os = G.officers, i = 0, g0 = G;", "  var os = G.officers, i = 0, g0 = G;\n  if (typeof PIC_POR !== 'undefined' && !window.INAPP) os = os.filter(function (o) { return (o.f >= 0 && o.f === G.player) || isLord(o) || o.unit !== null; });      // v0.55: 브라우저에서 열었으면 우리 무장 · 군주 · 나와 있는 부대만(나머지는 보일 때)")
g.rep("SCENE_URL[key] = (typeof SCENES !== 'undefined' && SCENES[key]) ? URL", "SCENE_URL[key] = typeof PIC_SCN !== 'undefined' ? (PIC_SCN[key] ? 'res/' + PIC_SCN[key] + '.webp' : '') : (typeof SCENES !== 'undefined' && SCENES[key]) ? URL")
g.rep("    im.src = POR_URL[key];\n  }\n  return im && im.ok", "    im.onerror = function () { setTimeout(function () { if (POR_IMG[key] === im) { delete POR_IMG[key]; if (R3) { for (var id in R3.units) R3.units[id].sig = ''; } requestDraw(); } }, 4000); };      // v0.55: 못 받았으면 조금 뒤에 다시\n    im.src = POR_URL[key];\n  }\n  return im && im.ok")
g.save()

v = F('src/voice.js')
v.rep("  if (VOICE_MORE.st || typeof fetch", "  if (VOICE_MORE.st || typeof VOICE_FILES !== 'undefined' || typeof fetch")
v.rep("var VOICE_MORE = {", "/* v0.55 앱판: 한마디가 저마다 파일 하나다(VOICE_DATA 의 값 = 'res/<지문>.mp3', VOICE_FILES = 1) — 그 말을 할 때 받는다. 여기서는 voice41.json 을 받지 않는다 */\nvar VOICE_MORE = {")
v.rep("""  try {
    var bin = atob(d), u8 = new Uint8Array(bin.length), i;
    for (i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    var ok =""", """  function dec(ab) {
    var pr = AC.decodeAudioData(ab, ok, bad);
    if (pr && pr.catch) pr.catch(bad);
  }
  var ok, bad;
  try {
    ok =""")
v.rep("""    }, bad = function () { /* 이 말은 건너뛴다 */ };
    var pr = AC.decodeAudioData(u8.buffer, ok, bad);
    if (pr && pr.catch) pr.catch(bad);
  } catch (e) { /* */ }""", """    }; bad = function () { /* 이 말은 건너뛴다 */ };
    if (d.slice(0, 4) === 'res/') { fetch(d).then(function (r) { if (!r.ok) throw new Error('voice ' + r.status); return r.arrayBuffer(); }).then(dec).catch(bad); return; }      // v0.55
    var bin = atob(d), u8 = new Uint8Array(bin.length), i;
    for (i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    dec(u8.buffer);
  } catch (e) { /* */ }""")
v.rep("      if (tok !== VOICE.tok || VOICE.cur !== slot || !voiceOn()) return;           // 그 사이에 다른 말이 차지했다", "      if (tok !== VOICE.tok || VOICE.cur !== slot || !voiceOn()) return;           // 그 사이에 다른 말이 차지했다\n      if (performance.now() - now > delay + 1800) { VOICE.cur = null; return; }      // v0.55: 받느라 늦은 말은 하지 않는다(다음에는 받아 둔 것으로)")
v.save()

w = F('src/war.js')
w.rep("""/* 싸움이 벌어지면 아홉 편을 차례로 받아 둔다(한 판에 한 번 · 데이터 절약이 켜져 있으면 받지 않는다) */
function warPre() {
  if (WARF.pre || UI.warf === false || !videoOk() || !/^http/.test(location.protocol)) return;
  var c = navigator.connection; if (c && c.saveData) return;
  WARF.pre = true; var i = 0;
  (function nx() { if (i >= WARF_ALL.length) return; var u = 'video/war_' + WARF_ALL[i++] + '.mp4'; fetch(u).then(function (r) { return r.ok ? r.blob() : null; }).then(function () { setTimeout(nx, 300); }).catch(function () { /* 다음에 */ }); })();
}""", """/* 싸움이 벌어지면 그 싸움에 쓰일 만한 장면을 받아 둔다(데이터 절약이 켜져 있으면 받지 않는다).
   v0.55: 0.54 까지는 첫 싸움에서 아홉 편(7MB)을 다 받았다 — 이제 그 싸움의 것만: 내가 성을 치면 성벽(충차면 성문) · 내가 부대를 치면 그 병과 · 내 성이 맞으면 함락 · 내 부대가 맞으면 패주 */
function warNeed(res, f, tf) {
  var u = res && res.aid !== undefined ? UMAP[res.aid] : null, base = !!(res && res.tbase >= 0), wetU = !!(u && typeof afloat === 'function' && afloat(u)), arm = u ? warArm(u.type, wetU) : 'foot';
  if (f === G.player) return base ? [u && u.type === 'ram' ? 'gate' : 'wall', arm] : [arm];
  return tf === G.player ? [base ? 'lost' : 'rout'] : [];
}
function warPre(res, f, tf) {
  if (UI.warf === false || !videoOk() || !/^http/.test(location.protocol)) return;
  var c = navigator.connection; if (c && c.saveData) return;
  warGet(warNeed(res, f, tf));
}
function warGet(ks) {
  ks.forEach(function (k) { if (WARF.got[k] || WARF_ALL.indexOf(k) < 0) return; WARF.got[k] = 1; WARF.q.push(k); });
  if (WARF.pre || !WARF.q.length) return; WARF.pre = true;
  (function nx() { var k = WARF.q.shift(); if (!k) { WARF.pre = false; return; } fetch('video/war_' + k + '.mp4').then(function (r) { return r.ok ? r.blob() : null; }).then(function () { nx(); }).catch(function () { delete WARF.got[k]; WARF.pre = false; }); })();
}""")
w.rep("pre: false, on: false };", "pre: false, on: false, got: {}, q: [] };")
w.rep("url = o ? POR_URL[o.por] : '', called = false;", "url = o ? POR_URL[o.por] : '', called = false, seen = false;")
w.rep("function fin(sk) { if (called) return; called = true; WARF.on = false; if (done) done(!sk); }", "function fin(sk) { if (called) return; called = true; WARF.on = false; if (!seen && /^http/.test(location.protocol)) { delete WARF.got[W.k]; warGet([W.k]); } if (done) done(!sk); }      // v0.55: 제때 못 받아 건너뛴 장면은 다음을 위해 받아 둔다")
w.rep("played: function () { WARF.n++;", "played: function () { seen = true; WARF.n++;")
w.save()

u = F('src/ui_panels.js')
u.rep("battleBgm(!!(res && res.tbase >= 0) || !!(t && t.b)); warPre();", "battleBgm(!!(res && res.tbase >= 0) || !!(t && t.b)); warPre(res, G.player, -1);")
u.rep("      warPre(); if (UI.battleTurn !== G.turn) battleBgm(sg);", "      warPre(e.res, e.f, e.tf); if (UI.battleTurn !== G.turn) battleBgm(sg);")
u.rep("    if ((R3 && R3.ready) || performance.now() - t0 > 8000) {", "    if ((R3 && R3.ready) || typeof PIC_POR !== 'undefined' || performance.now() - t0 > 8000) {      /* v0.55 앱판: 지도 그림은 첫 화면 뒤에서 마저 받는다(판에 들어갈 때까지 안 왔으면 구름이 기다린다 — cloudWipe) */")
u.rep("    var n = 0, ms = opt.big ? WIPE_K.holdMs : Math.round(WIPE_K.holdMs * 0.35);", "    var n = 0, ms = opt.big ? WIPE_K.holdMs : Math.round(WIPE_K.holdMs * 0.35), w0 = performance.now();")
u.rep("      if (WIPE !== W) return;\n      if (++n > 2) {", """      if (WIPE !== W) return;
      if (n >= 2 && opt.covered && R3 && !R3.ready && performance.now() - w0 < 20000) {      // v0.55: 지도 그림이 아직 안 왔다 — 올 때까지(길어도 20초) 덮어 둔다
        if (!W.wt && performance.now() - w0 > 500) { W.wt = 1; el.querySelector('.wp-t').insertAdjacentHTML('beforeend', '<small class="wp-w">지도를 펴는 중입니다</small>'); }
        W.t = setTimeout(step, 120); return;
      }
      if (++n > 2) {""")
u.rep("누르면 인터넷이 없어도 할 수 있습니다.</p>'", "누르면 인터넷이 없어도 할 수 있습니다. 그림과 음악은 앱을 처음 열 때 와이파이에서 모두 받아 둡니다.</p>'")
u.save()

s = F('src/style.css')
s.rep("#wipe.wp-cap .wp-t { opacity: 1; }", "#wipe.wp-cap .wp-t { opacity: 1; } #wipe .wp-t .wp-w { margin-top: 18px; color: var(--seal); }")
s.save()

# ---------- 서비스 워커 ----------
p = F('pwa/sw.js')
p.rep("""/* v0.42: 일기토""", """/* v0.55(12-25): 그림 · 음성이 화면(index.html)에서 나와 res/<지문>.webp · jpg · mp3 로 따로 있다. 쓸 때 받아 RES 에 간직한다(이름에 지문이 있어 바뀌면 새로 받는다).
   · 페이지가 { t: 'warm' | 'lite', list: 'res/list-<지문>.json' } 을 보낸다. warm(앱으로 설치해 열었고 데이터 절약 · 이동 통신이 아닐 때) = 그림 · 음성 · 영상 · 음악을 모두 미리 받는다. lite(브라우저) = 미리 받지 않는다.
   · 둘 다 목록이 바뀌었으면 쓰지 않게 된 옛 그림을 치운다(resTidy). 옛 페이지의 'warm'(글자)은 받지 않는다 — 다음에 열 때 새 화면으로 바뀐다 */
var RES = 'chunhado-res-1';
/* v0.42: 일기토""")
p.rep("var SHELL_FILES = [HOME, 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png', 'icons/apple-touch-icon.png', 'icons/favicon-48.png'];", "var SHELL_FILES = [HOME, 'manifest.webmanifest', 'icons/icon-192.png', 'icons/favicon-48.png'];      // v0.55: 큰 아이콘 셋(0.9MB)은 미리 받지 않는다(쓰이면 shellFile 이 간직한다)")
p.rep(".concat([new URL('voice/voice41.json', self.registration.scope).href]);      // v0.41(88): 주마다의 곡 13 · 새 음성 묶음", ";      // v0.41(88): 주마다의 곡 13 (음성은 v0.55 부터 res/ 에)")
p.rep("var VIDEO_FILES = ['aaronk', 'title', 'opening', 'win', 'lose'].map(", "var VIDEO_FILES = ['aaronk', 'title', 'opening', 'win', 'lose', 'war_wall', 'war_gate', 'war_lost', 'war_rout', 'war_foot', 'war_cav', 'war_bow', 'war_ship', 'war_fire'].map(")
p.rep("k !== DUEL && k !== HISTC; })", "k !== DUEL && k !== HISTC && k !== RES; })")
p.rep("}).then(dropStale).then(function () { return self.clients.claim(); }));", "}).then(dropStale).then(resMove).then(function () { return self.clients.claim(); }));")
p.rep("""  if (e.data === 'warm') e.waitUntil(dropStale().then(function () { return warm(VID, VIDEO_FILES); }).then(function () { return warm(BGM, BGM_FILES); }));      // v0.36: 바뀐 곡의 옛것을 먼저 지운다
});""", """  var d = e.data; if (!d || !d.t) return;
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
    return cs[0].keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return /\\/res\\/[0-9a-f]+\\.(webp|jpg|mp3)$/.test(k.url); }).map(function (k) { return cs[0].match(k).then(function (r) { return cs[1].put(k, r); }).then(function () { return cs[0].delete(k); }); })); });
  }).catch(function () { /* */ });
}""")
p.rep("    if (/\\/duel\\/[^/]+\\.webp$/.test(url.pathname))", "    if (/\\/res\\/[0-9a-f]+\\.(webp|jpg|mp3)$/.test(url.pathname)) { e.respondWith(caches.open(RES).then(function (c) { return c.match(req.url).then(function (hit) { return hit || fetch(req).then(function (r) { if (r && r.status === 200) c.put(req.url, r.clone()); return r; }); }); })); return; }      // v0.55\n    if (/\\/res\\/list-[0-9a-f]+\\.json$/.test(url.pathname)) return;\n    if (/\\/duel\\/[^/]+\\.webp$/.test(url.pathname))")
p.save()
print('v055 s3 ok')
