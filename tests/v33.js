// v0.33 — 10 음악 여덟 곡 · 11 시대의 영상 · 44 집안마다 다른 끝 · 46 첫 오프닝(자료와 파일).   node tests/v33.js
//   A 끝의 글과 영상: 여섯 집안의 영상 · 열네 집안의 글 · 그 밖은 함께 쓰는 글 · 아홉 시대의 모든 세력이 제 끝을 찾는다
//   B 영상 파일: 아홉 시대 · 여섯 집안 · 첫 오프닝 — 540 × 960 · H.264 · 소리 줄 · 24 ~ 31초 · 4.5MB 아래, 예전 네 편은 그대로
//   C 음악 파일: 곡 목록(BGM_TRACKS)의 모든 곡이 있다 · 새 여덟 곡의 길이와 크기 · 일기토 · 공성의 자리
//   D 서비스 워커: 처음 틀 때 받아 두는 법(keepWhole) — 파일 전체로 온 답만 받아 둔다
//   E 영상 틀의 글: 긴 영상의 이름 · 소리 · 대신 틀 영상
const fs = require('fs'), vm = require('vm'), path = require('path'), cp = require('child_process');
const base = path.join(__dirname, '..'), root = process.env.SRC || path.join(base, 'src');
function mk() {
  const ctx = { console, Math, JSON, Date, Object, Array, String, Number, isNaN, parseInt, parseFloat, Int32Array, Uint8Array, Float32Array, Uint32Array, Int16Array };
  vm.createContext(ctx);
  for (const f of ['mapdata.js', 'roster.js', 'data.js', 'bios.js', 'core.js', 'ai.js']) vm.runInContext(fs.readFileSync(path.join(root, f), 'utf8'), ctx, { filename: f });
  return ctx;
}
function run(ctx, code) { return JSON.parse(vm.runInContext('JSON.stringify((function () {' + code + '})())', ctx)); }
let pass = 0, fail = 0;
function ok(c, msg) { if (c) pass++; else { fail++; console.log('  ✗ ' + msg); } }
function probe(f) {
  const r = cp.spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration,size:stream=codec_name,codec_type,width,height,sample_rate', '-of', 'json', f], { encoding: 'utf8' });
  try { const j = JSON.parse(r.stdout), v = j.streams.find(s => s.codec_type === 'video'), a = j.streams.find(s => s.codec_type === 'audio'); return { dur: +j.format.duration, size: +j.format.size, v, a }; } catch (e) { return null; }
}
const VID = path.join(base, 'video'), BGMD = path.join(base, 'bgm');
const HOUSE_VID = { '조조': 'end_cao', '유비': 'end_liu', '손견': 'end_sun', '원소': 'end_yuan', '동탁': 'end_dong', '여포': 'end_lu' };

console.log('A 끝의 글과 영상');
{
  const a = run(mk(), `
    var out = { keys: Object.keys(ENDINGS), vids: {}, bad: [], common: ENDING_COMMON, scen: {}, houses: {} };
    out.keys.forEach(function (k) { var E = ENDINGS[k]; if (E.vid) out.vids[k] = E.vid; if (!E.t || E.t.length < 40 || E.t.length > 240 || /[{}]/.test(E.t) || !/[.다]$/.test(E.t)) out.bad.push(k); });
    scenarioList().forEach(function (S) {
      newGame(0, 7, S.id);
      out.scen[S.id] = G.factions.map(function (F, i) { var h = facHouse(i); out.houses[h] = 1; return [F.name, h, ENDINGS[h] ? (ENDINGS[h].vid || 'text') : 'common']; });
    });
    out.lens = out.keys.map(function (k) { return ENDINGS[k].t.length; });
    return out;`);
  ok(a.keys.length === 14 && Object.keys(a.vids).length === 6 && Object.keys(HOUSE_VID).every(k => a.vids[k] === HOUSE_VID[k]), `끝의 글은 열네 집안, 영상은 여섯 집안(${Object.keys(a.vids).map(k => k + ' ' + a.vids[k]).join(' · ')})`);
  ok(a.bad.length === 0, `글은 40 ~ 240자, 마침표로 끝나고 빈칸 표시가 없다(${Math.min(...a.lens)} ~ ${Math.max(...a.lens)}자)` + (a.bad.length ? ' — ' + a.bad.join(',') : ''));
  ok(a.keys.every(k => a.houses[k]), '글이 있는 집안은 모두 어느 시대엔가 세력으로 나온다' + ' — 없는 것: ' + a.keys.filter(k => !a.houses[k]).join(','));
  ok(/\{n\}/.test(a.common) && a.common.replace('{n}', '도겸').indexOf('도겸의 깃발') === 0, '그 밖의 집안은 함께 쓰는 글(이름을 끼워 넣는다)');
  const f = (id, name) => (a.scen[id].find(x => x[0] === name) || [])[2];
  ok(f('194', '조조') === 'end_cao' && f('221', '조비') === 'end_cao' && f('234', '조예') === 'end_cao', '조조 · 조비 · 조예 → 조조 집안의 끝');
  ok(f('194', '유비') === 'end_liu' && f('227', '유선') === 'end_liu' && f('190', '손견') === 'end_sun' && f('194', '손책') === 'end_sun' && f('221', '손권') === 'end_sun', '유비 · 유선 → 유비 집안 / 손견 · 손책 · 손권 → 손씨');
  ok(f('190', '동탁') === 'end_dong' && f('194', '이각') === 'end_dong' && f('194', '여포') === 'end_lu' && f('194', '원소') === 'end_yuan', '동탁 · 이각 → 동탁 / 여포 / 원소');
  const all = [].concat(...Object.keys(a.scen).map(id => a.scen[id])), n = { vid: 0, text: 0, common: 0 };
  all.forEach(x => { n[x[2] === 'text' ? 'text' : (x[2] === 'common' ? 'common' : 'vid')]++; });
  ok(all.length > 60 && n.vid > 20 && n.text > 10 && n.common > 5, `아홉 시대의 세력 ${all.length}곳: 전용 영상 ${n.vid} · 전용 글 ${n.text} · 함께 쓰는 글 ${n.common}`);
  console.log('   함께 쓰는 글을 받는 군주: ' + [...new Set(all.filter(x => x[2] === 'common').map(x => x[0]))].join(' · '));
}

console.log('B 영상 파일');
{
  const years = run(mk(), 'return scenarioList().map(function (s) { return s.year; });');
  const names = years.map(y => 'era_' + y).concat(Object.values(HOUSE_VID), ['intro']);
  const ps = {}; names.forEach(n => { const f = path.join(VID, n + '.mp4'); ps[n] = fs.existsSync(f) ? probe(f) : null; });
  ok(years.length === 9 && names.length === 16 && names.every(n => ps[n]), `긴 영상 열여섯 편이 있다(시대 ${years.join(' · ')} · 집안 여섯 · 첫 오프닝)` + ' — 없는 것: ' + names.filter(n => !ps[n]).join(','));
  const good = n => ps[n] && ps[n].v && ps[n].v.codec_name === 'h264' && ps[n].v.width === 540 && ps[n].v.height === 960 && ps[n].a && ps[n].a.codec_name === 'aac';
  ok(names.every(good), 'H.264 · 540 × 960 · 소리 줄(AAC)' + ' — 아닌 것: ' + names.filter(n => !good(n)).join(','));
  const durs = names.map(n => ps[n] ? ps[n].dur : 0), sizes = names.map(n => ps[n] ? ps[n].size : 0), tot = sizes.reduce((a, b) => a + b, 0);
  ok(durs.every(d => d >= 24 && d <= 31), `길이 ${Math.min(...durs).toFixed(1)} ~ ${Math.max(...durs).toFixed(1)}초`);
  ok(sizes.every(s => s > 600000 && s < 4500000) && tot < 60e6, `크기 ${(Math.min(...sizes) / 1e6).toFixed(2)} ~ ${(Math.max(...sizes) / 1e6).toFixed(2)}MB · 모두 ${(tot / 1e6).toFixed(1)}MB`);
  ok(names.every(n => !fs.existsSync(path.join(VID, n + '.webm'))), '긴 영상은 mp4 만 둔다(webm 없음 — 못 트는 브라우저는 예전 영상)');
  const old = ['title', 'opening', 'win', 'lose'];
  ok(old.every(n => fs.existsSync(path.join(VID, n + '.mp4')) && fs.existsSync(path.join(VID, n + '.webm'))) && fs.readdirSync(VID).filter(n => !/^war_/.test(n)).length === 16 + 8 + 1 && fs.readdirSync(VID).filter(n => /^war_.*mp4$/.test(n)).length === 9, `예전 네 편(mp4 · webm)은 그대로 — video/ 에 모두 ${fs.readdirSync(VID).length}개`);
  const head = names.map(n => { const b = Buffer.alloc(4096), fd = fs.openSync(path.join(VID, n + '.mp4'), 'r'); fs.readSync(fd, b, 0, 4096, 0); fs.closeSync(fd); return b.indexOf('moov') >= 0 && (b.indexOf('mdat') < 0 || b.indexOf('moov') < b.indexOf('mdat')); });
  ok(head.every(x => x), '받으면서 바로 튼다(faststart — moov 가 앞에 있다)');
}

console.log('C 음악 파일');
{
  const src = fs.readFileSync(path.join(root, 'ui3d.js'), 'utf8'), m = /var BGM_TRACKS = (\{[\s\S]*?\});/.exec(src);
  const T = m ? vm.runInNewContext('(' + m[1] + ')') : {}, all = [].concat(...Object.keys(T).map(k => T[k]));
  ok(m && T.field.length === 5 && T.tense.length === 2 && T.battle.length === 4 && T.duel.join() === 'duel' && T.siege.join() === 'siege' && T.title.join() === 'title' && T.victory.join() === 'victory' && T.defeat.join() === 'defeat',
    `곡 목록: 평시 ${T.field} / 긴장 ${T.tense} / 전투 ${T.battle} / 일기토 ${T.duel} / 공성 ${T.siege}`);
  const zs = [...new Set((src.match(/^var BGM_Z = \{[\s\S]*?\};/m) || [''])[0].match(/(\w+): \[/g).map(x => 'z_' + x.split(':')[0]))];      // v0.41: 주마다의 곡
  ok(all.length === 16 && new Set(all).size === 16 && zs.length === 13 && all.concat(zs).every(n => fs.existsSync(path.join(BGMD, n + '.mp3'))) && fs.readdirSync(BGMD).filter(f => /\.mp3$/.test(f)).length === 29, '목록의 열여섯 곡 + 주마다의 열세 곡이 모두 bgm/ 에 있고 남는 파일이 없다');
  const neu = ['field3', 'field4', 'field5', 'tense2', 'battle3', 'battle4', 'duel', 'siege'], ps = neu.map(n => probe(path.join(BGMD, n + '.mp3')));
  ok(ps.every(p => p && p.a && p.a.codec_name === 'mp3' && p.dur > 120 && p.dur < 152 && p.size > 1.5e6 && p.size < 2.2e6), `새 여덟 곡: mp3 · ${Math.min(...ps.map(p => p.dur)).toFixed(0)} ~ ${Math.max(...ps.map(p => p.dur)).toFixed(0)}초 · ${(Math.min(...ps.map(p => p.size)) / 1e6).toFixed(2)} ~ ${(Math.max(...ps.map(p => p.size)) / 1e6).toFixed(2)}MB`);
  const ui = fs.readFileSync(path.join(root, 'ui_panels.js'), 'utf8'), du = fs.readFileSync(path.join(root, 'duel.js'), 'utf8');
  ok(/playBgm\('duel'\)/.test(du) && /playBgm\(bgmForState\(\)\)/.test(du) && /function battleBgm\(siege\)/.test(ui) && /return UI\.battleKind === 'siege' \? 'siege' : 'battle'/.test(ui), '일기토 화면이 뜨면 일기토 곡 · 닫히면 그때의 장면으로 / 성을 치는 싸움은 공성곡');
  ok(/duel' \|\| name === 'siege' \? 'battle' : 'field'/.test(src) && /function bgmDuck\(k, ms\)/.test(src) && /a\.volume = clamp\(base \* BGM\.duck, 0, 1\)/.test(src), '곡 파일이 없으면 만든 전투 음악 · 영상의 소리에 자리를 내주는 줄임(바탕 크기 × 줄임)');
}

console.log('D 서비스 워커 — 처음 틀 때 받아 두기');
{
  const sw = fs.readFileSync(path.join(base, 'pwa', 'sw.js'), 'utf8'), m = /function keepWhole\(e, c, url, r, type\) \{[\s\S]*?\n\}/.exec(sw);
  ok(!!m && /media\(req, BGM, 'audio\/mpeg', e\)/.test(sw) && /'video\/mp4', e\)/.test(sw), '음악 · 영상의 답을 keepWhole 에 넘긴다');
  ok(/var BGM_FILES = \['title', 'field1', 'field2', 'tense', 'battle1', 'battle2', 'victory', 'defeat', /.test(sw) && /var VIDEO_FILES = \['aaronk', 'title', 'opening', 'win', 'lose', 'war_wall'/.test(sw), '미리 받아 두는 영상은 전과 같다(옛 네 편 — 긴 영상은 처음 틀 때) · 음악은 옛 여덟 곡이 앞(v0.34 부터 16곡을 모두 미리 받는다 — tests/v34.js)');
  const run1 = (status, cr, len, bodyLen) => new Promise(res => {
    const puts = [], jobs = [];
    class Resp { constructor(buf, init) { this.buf = buf; this.status = init.status; this.h = init.headers || {}; } }
    const r = { status, headers: { get: k => (k === 'content-range' ? cr : (k === 'content-length' ? (len === null ? null : String(len)) : null)) }, clone() { return { arrayBuffer: () => Promise.resolve(new ArrayBuffer(bodyLen)) }; } };
    const c = { put(u, resp) { puts.push([u, resp.status, resp.buf.byteLength, resp.h['Content-Type']]); return Promise.resolve(); } };
    vm.runInNewContext(m[0] + '; keepWhole(e, c, url, r, type);', { e: { waitUntil: p => jobs.push(p) }, c, url: 'https://x/video/era_184.mp4', r, type: 'video/mp4', Response: Resp, Promise, ArrayBuffer });
    Promise.all(jobs).then(() => res(puts));
  });
  Promise.all([run1(200, null, 1000, 1000), run1(206, 'bytes 0-999/1000', 1000, 1000), run1(206, 'bytes 0-499/1000', 500, 500), run1(206, 'bytes 500-999/1000', 500, 500), run1(404, null, 0, 0), run1(206, 'bytes 0-999/1000', 1000, 400), run1(200, null, null, 1000)]).then(rs => {
    ok(rs[0].length === 1 && rs[0][0][1] === 200 && rs[0][0][2] === 1000 && rs[0][0][3] === 'video/mp4', '200 으로 통째로 온 답 → 받아 둔다');
    ok(rs[1].length === 1 && rs[1][0][1] === 200, "206 이지만 0번부터 끝까지(bytes 0-999/1000) → 통째로 받아 둔다(다음부터는 구간 요청에도 잘라서 답한다)");
    ok(rs[2].length === 0 && rs[3].length === 0, '앞쪽만 · 뒤쪽만 온 답 → 받아 두지 않는다');
    ok(rs[4].length === 0 && rs[5].length === 0, '없는 파일(404) · 받다가 끊긴 답(길이가 모자람) → 받아 두지 않는다');
    ok(rs[6].length === 1, '길이가 적혀 있지 않은 200 → 받은 만큼 받아 둔다');
    partE();
  });
}

function partE() {
  console.log('E 영상 틀의 글');
  const c = fs.readFileSync(path.join(root, 'cine.js'), 'utf8'), ui = fs.readFileSync(path.join(root, 'ui_panels.js'), 'utf8');
  const m = /function cineLong\(name\) \{[^\n]*\}/.exec(c), L = m ? vm.runInNewContext(m[0] + '; cineLong') : () => false;
  ok(['era_184', 'era_221', 'end_cao', 'end_sun', 'intro'].every(L) && !['opening', 'win', 'lose', 'title', 'era_', 'intro2', 'end_'].some(L), '긴 영상의 이름: era_<해> · end_<집안> · intro(예전 네 편은 아니다)');
  ok(/cinePlay\('era_' \+ S\.year, \{ cap: S\.han, sub: S\.year \+ '년 — ' \+ S\.sub, sound: true, alt: 'opening' \}/.test(ui), "새 판: 그 시대의 영상(소리) — 못 틀면 예전 오프닝");
  ok(/cinePlay\(ek \|\| \(win \? 'win' : 'lose'\), \{ cap: win \? '天下統一' : '敗亡', hold: true, sound: !!ek, alt: ek \? 'win' : '' \}/.test(ui), '끝: 그 집안의 영상(소리) — 못 틀면 예전 승리 영상, 진 판은 전과 같다');
  ok(/if \(introDue\(\)\) introPlay\(showFactionSelect\); else showFactionSelect\(\);/.test(ui) && /played: function \(\) \{ INTRO_SEEN = true; lsSet\(INTRO_KEY, '1'\); \}/.test(ui) && /data-a="intro"/.test(ui), '첫 오프닝: [새 게임]을 처음 누를 때 · 돌기 시작해야 봤다고 적는다 · 도움말에 다시 보기');
  ok(/e\.name === 'NotAllowedError'\) \{ v\.muted = true;/.test(c) && /snd = !!\(opt\.sound && UI\.sound\)/.test(c), '소리는 효과음이 켜져 있을 때만 · 소리 있는 재생이 막히면 소리 없이 다시 튼다');
  console.log(`\nv33: ${pass} pass, ${fail} fail`);
  process.exit(fail ? 1 : 0);
}
