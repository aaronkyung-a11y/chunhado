/* 천하의 기록 (v0.48, 101 a) — 달마다 적어 둔 땅의 주인(G.chr — 0.44 부터 적는다)을 지도 위에 돌려 보고, 있었던 일을 해마다 펼쳐 본다. 한 장의 그림으로 남길 수 있다.
   · 지도: 작은 바탕 그림(MAP3D.mini) 위에, 칸마다 가장 가까운 거점의 주인 빛깔을 곱해 물들인다(바다 · 변경은 뺀다). 두 세력의 경계에는 먹선.
   · G.chr = { t0 적기 시작한 턴 · y · m 그때의 해와 달 · own [달마다 거점의 주인, 바뀌지 않았으면 0] · fac { 번호: [이름, 빛깔] } · ev [[턴, 갈래, …]] }. 규칙은 이것을 읽지 않는다. */
var CHR_K = { ms: 170, w: 110, wash: 0.62 }, CHRV = null, CHR_NEAR = null;
function chronNear() {                                           // 칸 넷(2 × 2)마다 가장 가까운 도시 · 관문
  if (CHR_NEAR) return CHR_NEAR; var w = CHR_K.w, h = Math.ceil(H / 2), a = new Uint8Array(w * h), i, x, y; a.fill(255);
  for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
    var c = Math.min(W - 1, x * 2 + 1), r = Math.min(H - 1, y * 2), t = TCH[r * W + c]; if (t === 115 || t === 120 || (typeof ISLE !== 'undefined' && ISLE[r * W + c])) continue;      // v0.53: 이주는 누구의 땅도 아니다
   
    var bd = 1e9, bi = 255; for (i = 0; i < G.bases.length; i++) { var b = G.bases[i], dx = (b.c - c), dy = (b.r - r) * 0.87, d = Math.sqrt(dx * dx + dy * dy) + (b.kind === 'gate' ? 7 : 0); if (d < bd) { bd = d; bi = i; } }
    if (bd < 34) a[y * w + x] = bi;
  }
  return (CHR_NEAR = { a: a, w: w, h: h });
}
function chronFrames() {                                         // 달마다의 주인(글자 하나 = 거점 하나)
  var R = chrOf(), out = [], cur = '', i; for (i = 0; i < R.own.length; i++) { if (R.own[i]) cur = R.own[i]; out.push(cur); }
  var n = Math.max(0, (G.year * 12 + G.month) - (R.y * 12 + R.m)); while (out.length > n + 1) out.shift(); while (out.length < n + 1) out.push(cur);      // 첫 달에 두 번 적힌 판(0.44 ~ 0.47)은 앞의 것을 버린다 — 자리 k = 적기 시작한 달부터 k 달 뒤
  out[n] = chrOwn(); return out;
}
function chronYM(k) { var R = chrOf(), m = R.m - 1 + k; return [R.y + Math.floor(m / 12), (m % 12) + 1]; }
function chronAt(turn) { var R = chrOf(), n = (G.year * 12 + G.month - 1) - (R.y * 12 + R.m - 1), x = (G.month - 1) * 3 + G.xun - (G.turn - turn), mm = Math.floor(x / 3) - (G.month - 1); return clamp(n + mm, 0, Math.max(0, n)); }      // 그 턴이 몇째 달인가
function chronFac(id) { var F = G.factions[id], q = chrOf().fac[id]; return { n: q ? q[0] : (F ? F.name : '?'), c: F ? F.color : (q ? q[1] : '#888888') }; }
function chronPaint(cv, own, big) {
  var N = chronNear(), w = N.w, h = N.h, x = cv.getContext('2d'), S = document.createElement('canvas'), i, j, k; S.width = w; S.height = h; var sx = S.getContext('2d'), im = sx.createImageData(w, h), D = im.data, col = {};
  function rgb(o) { if (col[o]) return col[o]; var v = parseInt(chronFac(o).c.slice(1), 16); return (col[o] = [(v >> 16) & 255, (v >> 8) & 255, v & 255]); }
  function ow(q) { if (q < 0 || q >= w * h) return -9; var b = N.a[q]; if (b === 255) return -9; var ch = own.charCodeAt(b); return !ch || ch === 46 ? -1 : ch - 48; }
  for (j = 0; j < h; j++) for (i = 0; i < w; i++) {
    k = j * w + i; var o = ow(k); if (o < 0) continue; var c = rgb(o), e = false, a = ow(k + 1), b2 = ow(k + w), a2 = ow(k - 1), b3 = ow(k - w); if ((a !== o && a !== -9) || (b2 !== o && b2 !== -9) || (a2 !== o && a2 !== -9) || (b3 !== o && b3 !== -9)) e = true;
    D[k * 4] = e ? c[0] * 0.55 : c[0]; D[k * 4 + 1] = e ? c[1] * 0.55 : c[1]; D[k * 4 + 2] = e ? c[2] * 0.55 : c[2]; D[k * 4 + 3] = e ? 235 : 255 * CHR_K.wash;
  }
  sx.putImageData(im, 0, 0);
  x.clearRect(0, 0, cv.width, cv.height); if (CHRV && CHRV.img) x.drawImage(CHRV.img, 0, 0, cv.width, cv.height); else { x.fillStyle = '#f1ecdf'; x.fillRect(0, 0, cv.width, cv.height); }
  for (i = 0; i < 2; i++) { var S2 = document.createElement('canvas'); S2.width = S.width * 2; S2.height = S.height * 2; var s2 = S2.getContext('2d'); s2.imageSmoothingEnabled = true; s2.imageSmoothingQuality = 'high'; s2.drawImage(S, 0, 0, S2.width, S2.height); s2.globalAlpha = 0.5; s2.drawImage(S, 1.5, 1.5, S2.width, S2.height); s2.drawImage(S, -1.5, -1.5, S2.width, S2.height); S = S2; }      // 두 번에 나누어 키우며 번지게 한다(모난 칸이 보이지 않게)
  x.save(); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; x.globalCompositeOperation = 'multiply'; x.drawImage(S, 0, 0, cv.width, cv.height); x.restore();
  var sX = cv.width / MAP3D.WX, sY = cv.height / MAP3D.WZ, cap = {}, i2;
  for (i = 0; i < G.bases.length; i++) { var B = G.bases[i], p = hexCenter(B.c, B.r), ch = own.charCodeAt(i), f = !ch || ch === 46 ? -1 : ch - 48, r = (B.kind === 'gate' ? 1.9 : 2.7) * (big ? 1.15 : 1) * sX; x.beginPath(); if (B.kind === 'gate') x.rect(p[0] * sX - r, p[1] * sY - r, r * 2, r * 2); else x.arc(p[0] * sX, p[1] * sY, r, 0, 6.3); x.fillStyle = f < 0 ? '#d9d2c0' : chronFac(f).c; x.fill(); x.lineWidth = 0.8 * sX; x.strokeStyle = '#1b1a18'; x.stroke(); if (f >= 0 && B.kind !== 'gate') (cap[f] = cap[f] || []).push(p); }
  x.textAlign = 'center'; x.lineJoin = 'round';
  for (i2 in cap) { var L = cap[i2]; if (L.length < 2 && +i2 !== G.player) continue; var mx = 0, my = 0; L.forEach(function (q) { mx += q[0]; my += q[1]; }); mx /= L.length; my /= L.length; var bq = L.slice().sort(function (u, v) { return (Math.abs(u[0] - mx) + Math.abs(u[1] - my)) - (Math.abs(v[0] - mx) + Math.abs(v[1] - my)); })[0], fs = Math.round((9 + Math.min(9, L.length * 0.55)) * sX); x.font = '900 ' + fs + 'px "Noto Serif KR", serif'; x.lineWidth = fs * 0.26; x.strokeStyle = '#f7f1e2'; x.strokeText(chronFac(+i2).n, bq[0] * sX, bq[1] * sY - 5 * sY); x.fillStyle = '#1b1a18'; x.fillText(chronFac(+i2).n, bq[0] * sX, bq[1] * sY - 5 * sY); }
}
/* 있었던 일 한 줄. 나와 얽혔거나 큰일이면 k = 2 */
function chronLine(e) {
  var me = G.player, N = function (f) { return f >= 0 ? chronFac(f).n : ''; }, b;
  if (e[1] === 'fall') { b = G.bases[e[2]]; if (!b || b.kind === 'gate') return null; if (e[4] < 0) return { f: e[3], t: josa(N(e[3]), '이가') + ' 빈 성 ' + josa(b.n, '을를') + ' 차지', k: e[3] === me ? 1 : 0 }; return { f: e[3], t: josa(N(e[3]), '이가') + ' ' + N(e[4]) + '의 ' + josa(b.n, '을를') + ' 함락', k: e[3] === me || e[4] === me ? 2 : 0 }; }
  if (e[1] === 'dead') return { f: e[3] >= 0 ? e[3] : e[2], t: '<b>' + (e[4] || N(e[2])) + ' 세력 멸망</b>' + (e[3] >= 0 ? ' — ' + N(e[3]) : ''), k: 2 };
  if (e[1] === 'yield') return { f: e[3], t: '<b>' + josa(e[4] || N(e[2]), '이가') + ' ' + N(e[3]) + '에게 항복</b>', k: 2 };
  if (e[1] === 'lord') return { f: e[2], t: josa(e[3], '이가') + ' 세상을 떠나 ' + josa(e[4], '이가') + ' 뒤를 이음', k: 2 };
  if (e[1] === 'cap') { b = G.bases[e[2]]; return b ? { f: e[3], t: '<b>' + josa(N(e[3]), '이가') + ' ' + b.n + '에 도읍을 정함</b>', k: 2 } : null; }      // v0.50
  if (e[1] === 'tribe') { var TD = trDef(e[2]); return TD ? { f: e[3], t: '<b>' + josa(TD.n, '이가') + ' ' + josa(N(e[3]), '을를') + ' 따름</b>', k: 2 } : null; }      // v0.51
  if (e[1] === 'isle') return { f: e[2], t: '<b>' + josa(N(e[2]), '이가') + ' 이주에 닿음</b>', k: 2 };      // v0.53
  if (e[1] === 'coal') return { f: e[3], t: '<b>반(反) ' + N(e[2]) + ' 연합</b> — ' + N(e[3]) + ' 등 ' + e[4] + '세력', k: 2 };
  if (e[1] === 'hist') { var E = histDef(e[2]); return E ? { f: e[3], t: '<b>' + E.n + '</b> — ' + N(e[3]), k: 2 } : null; }
  return null;
}
function chronYears() {                                          // 해 → 그해의 일(큰일만. 작은 함락은 수로 센다)
  var by = {}, ys = []; chrOf().ev.forEach(function (e) { var L = chronLine(e); if (!L) return; var m = chronAt(e[0]), ym = chronYM(m), y = ym[0]; if (!by[y]) { by[y] = { y: y, L: [], n: 0 }; ys.push(y); } if (L.k) by[y].L.push({ m: m, mo: ym[1], f: L.f, t: L.t }); else by[y].n++; });
  return ys.sort(function (a, b) { return b - a; }).map(function (y) { return by[y]; });
}
function showChron(back) {
  dlCapAsk();
  var F = chronFrames(), st = CHRV = { i: F.length - 1, F: F, t: 0, img: CHRV && CHRV.img || null, back: back }, D;
  function cap() { var ym = chronYM(st.i), own = F[st.i], cnt = {}, i; for (i = 0; i < G.bases.length; i++) if (G.bases[i].kind === 'city') { var c = own.charCodeAt(i); if (c && c !== 46) cnt[c - 48] = (cnt[c - 48] || 0) + 1; } var L = Object.keys(cnt).map(function (k) { return [+k, cnt[k]]; }).sort(function (a, b) { return b[1] - a[1]; }); return [ym, L]; }
  function legend(L) { return L.slice(0, 6).map(function (q) { var f = chronFac(q[0]); return '<span' + (q[0] === G.player ? ' class="me"' : '') + '><i style="background:' + f.c + '"></i>' + f.n + ' <b>' + q[1] + '</b></span>'; }).join('') + (L.length > 6 ? '<span class="more">그 밖 ' + (L.length - 6) + '세력</span>' : ''); }
  function draw() { var cv = document.querySelector('#modal .chr-cv'); if (!cv) { stop(); return; } var q = cap(); chronPaint(cv, F[st.i]); var d = document.querySelector('#modal .chr-d'), l = document.querySelector('#modal .chr-l'), s = document.querySelector('#modal .chr-s'); d.innerHTML = '<b>' + q[0][0] + '</b>년 ' + q[0][1] + '월'; l.innerHTML = legend(q[1]); if (+s.value !== st.i) s.value = st.i; }
  function stop() { if (st.t) { clearInterval(st.t); st.t = 0; } var b = document.querySelector('#modal .chr-p'); if (b) { b.textContent = '▶'; b.setAttribute('aria-label', '돌려 보기'); } }
  function play() { if (st.t) { stop(); return; } if (st.i >= F.length - 1) st.i = 0; draw(); st.t = setInterval(function () { if (CHRV !== st || !document.querySelector('#modal .chr-cv')) { clearInterval(st.t); st.t = 0; return; } if (st.i >= F.length - 1) { stop(); return; } st.i++; draw(); }, Math.max(60, Math.min(CHR_K.ms, 14000 / F.length))); var b = document.querySelector('#modal .chr-p'); if (b) { b.textContent = '❚❚'; b.setAttribute('aria-label', '멈춤'); } }
  D = { render: function () {
    if (st.ok) setTimeout(function () { if (CHRV === st) ready(); }, 0);      // 다른 창에서 돌아왔을 때도 다시 그린다
    var ys = chronYears(), h = dlgHead('천하의 기록') + '<div class="dlg-b chr"><div class="chr-m"><canvas class="chr-cv" width="660" height="' + Math.round(660 * MAP3D.WZ / MAP3D.WX) + '"></canvas><div class="chr-d"></div></div>' +
      '<div class="chr-c"><button class="btn chr-p" type="button" data-a="play" aria-label="돌려 보기">▶</button><input class="chr-s" type="range" min="0" max="' + (F.length - 1) + '" value="' + st.i + '" aria-label="때"' + (F.length < 2 ? ' disabled' : '') + '></div><div class="chr-l"></div>' +
      (F.length < 4 ? '<p class="note">달마다 땅의 주인을 적습니다 — 몇 달 뒤에 다시 보면 빛깔이 번져 갑니다.</p>' : '');
    ys.forEach(function (Y) { h += '<div class="sec">' + Y.y + '년' + (Y.n ? ' <small>그 밖의 함락 ' + Y.n + '번</small>' : '') + '</div><div class="chr-e">' + Y.L.slice().reverse().map(function (e) { return '<button type="button" data-a="at" data-v="' + e.m + '"><em>' + e.mo + '월</em><i style="background:' + chronFac(e.f).c + '"></i><span>' + e.t + '</span></button>'; }).join('') + '</div>'; });
    return h + '</div><div class="dlg-f"><div class="pv">' + chronYM(0)[0] + '년 ' + chronYM(0)[1] + '월부터 적음</div><button class="btn" type="button" data-a="pic">그림으로 남기기</button></div>'; },
    on: { play: function () { sfx('ui'); play(); }, at: function (el) { stop(); st.i = clamp(+el.getAttribute('data-v'), 0, F.length - 1); draw(); var m = document.querySelector('#modal .dlg-b'); if (m) m.scrollTo({ top: 0, behavior: 'smooth' }); }, pic: function () { stop(); chronCard(st); } },
    onClose: function () { stop(); if (st.back) st.back(); } };
  showDialog(D);
  function ready() { st.ok = 1; if (!document.querySelector('#modal .chr-cv')) return; draw(); var s = document.querySelector('#modal .chr-s'); if (s) s.oninput = function () { stop(); st.i = +s.value; draw(); }; }
  if (st.img) ready(); else { var im = new Image(); im.onload = function () { st.img = im; if (CHRV === st) ready(); }; im.onerror = ready; im.src = MAP3D.mini; }
}
/* 한 장의 그림(1080 × 1500): 지도 · 군주의 얼굴 · 해와 도시 수 · 겪은 일 */
function chronCard(st) {
  var L = off(G.factions[G.player].lord) || null, cv = document.createElement('canvas'), x, WW = 1080, HH = 1500, mw = 1000, mh = Math.round(mw * MAP3D.WZ / MAP3D.WX), por = new Image(), my = 210;
  mh = Math.min(mh, 1000); mw = Math.round(mh * MAP3D.WX / MAP3D.WZ); cv.width = WW; cv.height = HH; x = cv.getContext('2d');
  function txt(s, X, Y, f, c, al) { x.font = f; x.fillStyle = c || '#1b1a18'; x.textAlign = al || 'left'; x.fillText(s, X, Y); }
  function go(ok) {
    x.fillStyle = '#f4efe3'; x.fillRect(0, 0, WW, HH); x.strokeStyle = '#1b1a18'; x.lineWidth = 3; x.strokeRect(24, 24, WW - 48, HH - 48);
    var m = document.createElement('canvas'); m.width = mw; m.height = mh; chronPaint(m, st.F[st.F.length - 1], true); x.drawImage(m, (WW - mw) / 2, my); x.lineWidth = 2; x.strokeRect((WW - mw) / 2, my, mw, mh);
    var S = '"Noto Serif KR", serif', B = 'Pretendard, "Noto Sans KR", sans-serif', name = G.factions[G.player].name, n = facCities(G.player).length, tot = cityCount(), y0 = chronYM(0)[0];
    txt('天下圖', 64, 132, '900 76px ' + S); txt(G.over === 'win' ? '천하통일' : (G.over ? '한 시대의 끝' : name + '의 천하'), 64, 184, '700 34px ' + S, '#b5332a'); txt(G.year + '년 ' + G.month + '월', WW - 64, 128, '900 60px ' + S, '#1b1a18', 'right'); txt('도시 ' + n + ' / ' + tot, WW - 64, 182, '700 32px ' + B, '#4a463e', 'right');
    var py = my + mh + 34, ps = HH - py - 70; if (ok) { x.save(); x.beginPath(); x.rect(64, py, ps, ps); x.clip(); x.drawImage(por, 64, py, ps, ps); x.restore(); } x.strokeStyle = G.factions[G.player].color; x.lineWidth = 6; x.strokeRect(64, py, ps, ps);
    var tx = 64 + ps + 30; txt(L ? L.n : name, tx, py + 40, '900 40px ' + S); var E = chrOf().ev.map(function (e) { var q = chronLine(e); return q && q.k === 2 ? [e, q] : null; }).filter(function (q) { return q; }).slice(-4);
    E.forEach(function (q, i) { var ym = chronYM(chronAt(q[0][0])), t = ym[0] + '년 ' + ym[1] + '월  ' + q[1].t.replace(/<[^>]*>/g, ''); x.font = '500 25px ' + B; while (x.measureText(t).width > WW - tx - 60 && t.length > 8) t = t.slice(0, -2) + '…'; txt(t, tx, py + 84 + i * 36, '500 25px ' + B, '#2a2824'); });
    txt('삼국지 천하도', WW - 64, HH - 46, '700 24px ' + S, '#8a8375', 'right');
    cv.toBlob(function (b) { if (b) chronSave(b, '천하도_' + name + '_' + G.year + '년.png'); else toast('그림을 만들지 못했습니다'); }, 'image/png');
  }
  por.onload = function () { go(true); }; por.onerror = function () { go(false); }; if (L && POR_URL[L.por]) por.src = POR_URL[L.por]; else go(false);
}
function chronSave(blob, name) {                                 // 보여 주고, 보내거나 내려받는다
  var url = URL.createObjectURL(blob), f = null, inC = inClaude(); try { f = new File([blob], name, { type: 'image/png' }); } catch (e) { /* */ } var can = !inC && canShareFile(f);
  showDialog({ render: function () { return dlgHead('천하의 그림') + '<div class="dlg-b"><img class="chr-img" alt="천하의 그림" src="' + url + '"><p class="note">' + (inC ? '그림을 길게 눌러 저장할 수도 있습니다.' : '길게 눌러 저장하거나 아래 단추로 보냅니다.') + '</p></div><div class="dlg-f"><div class="pv"></div>' + (can ? '<button class="btn" type="button" data-a="shr">보내기</button>' : '') + (!inC || DLCAP ? '<button class="btn pri" type="button" data-a="dwn">저장</button>' : '') + '</div>'; },
    on: { shr: function () { try { navigator.share({ files: [f], title: '삼국지 천하도' }).catch(function () { /* 그만둠 */ }); } catch (e) { toast('공유 창을 열지 못했습니다'); } },
      dwn: function () { if (inC) { try { DLCAP.save({ filename: name, data: blob }).then(function () { toast('그림을 내보냈습니다'); }, function () { /* 그만둠 */ }); } catch (e) { toast('내보내지 못했습니다 — 그림을 길게 눌러 저장하세요', 2600); } return; } var a = document.createElement('a'); a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.parentNode.removeChild(a); toast('그림을 저장했습니다'); } },
    onClose: function () { setTimeout(function () { URL.revokeObjectURL(url); }, 4000); } }, true);
}
