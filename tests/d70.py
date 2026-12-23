# v0.52 — 화면으로 확인: 특기 · 계략의 새 이름   1 무장 창 · 목록 · 특기 고르기   2 싸움터의 계략 단추   3 부대의 특기 도장   4 직접 만든 무장의 옛 특기   (412 · 360 폭)
#   python3 tests/d70.py          찍은 그림은 tests/shots70/
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import browser as B
B.SHOTS = os.path.join(B.ROOT, 'shots70'); os.makedirs(B.SHOTS, exist_ok=True)
N = json.load(open(os.path.join(B.ROOT, '..', 'build', 'v052', 'names.json'), encoding='utf-8')); OLD = [k for k in N['sk'] if k not in ('화공', '지도', '공성', '명성')]
fails = []
def ok(c, m):
    print(('  ok   ' if c else '  FAIL ') + str(m))
    if not c: fails.append(m)
OVER = "() => [].filter.call(document.querySelectorAll('#modal .dlg *, #sheet *'), function (q) { return q.clientWidth && getComputedStyle(q).overflowX !== 'auto' && getComputedStyle(q).textOverflow !== 'ellipsis' && q.scrollWidth > q.clientWidth + 2; }).map(function (q) { return q.className + '|' + q.textContent.slice(0, 30); }).slice(0, 4)"
def close_all(pg): pg.evaluate('() => { for (var i = 0; i < 6 && MODAL; i++) closeDialog(); talkHide(); clearSel(); }'); pg.wait_for_timeout(300)
def run(pg, s):
    pg.evaluate('''() => { UI.video = false; COAL_K.p = 0; HIST_K.p = 0; REL_K.p = 0; SKY_K.on = 0; scenarioUse('207'); newGame(0, 5, '207'); $('title').classList.add('off'); syncScene(); clearSel(); hideSheet(); requestDraw(); }'''); pg.wait_for_timeout(900)
    print('1. 무장 창' + s)
    seen = pg.evaluate('''() => { var out = []; ['관우', '제갈량', '조운', '여몽', '황월영', '순욱', '황충'].forEach(function (n) { var o = offByName(n); if (!o || !o.sk) return; showOfficer(o); out.push([n, o.sk, $('modal').textContent.indexOf('특기 · ' + o.sk) >= 0]); closeDialog(); }); return out; }''')
    print('    ', seen); ok(len(seen) >= 5 and all(x[2] and x[1] not in OLD for x in seen), '무장 창에 새 이름')
    pg.evaluate("() => showOfficer(offByName('제갈량'))"); pg.wait_for_timeout(400); B.shot(pg, '1_off' + s, 150); ok(not pg.evaluate(OVER), '넘치는 글 없음 %s' % pg.evaluate(OVER)); close_all(pg)
    print('2. 계략 단추')
    lab = pg.evaluate("() => PLOYS.map(function (p) { return p.name; })"); ok(lab == ['화공', '현혹', '허보', '불 끄기', '수습', '매복', '이간'], '계략의 이름 %s' % lab)
    st = pg.evaluate('''() => { var h = '<div class="acts" id="t70" style="position:fixed;left:0;right:0;bottom:0;z-index:99;background:#f3eee0;display:grid;grid-template-columns:repeat(4,1fr);gap:4px;padding:8px">' + PLOYS.map(function (p) { return '<button class="cmd" type="button"><b>' + p.name + '</b><small>기력 ' + p.cost + '</small></button>'; }).join('') + '</div>'; document.body.insertAdjacentHTML('beforeend', h); var r = [].map.call(document.querySelectorAll('#t70 b'), function (b) { return [b.textContent, b.getClientRects().length, Math.round(b.getBoundingClientRect().height)]; }); return r; }''')
    B.shot(pg, '2_ploy' + s, 150); pg.evaluate("() => $('t70').remove()"); ok(all(q[2] <= 26 for q in st), '단추 안에서 한 줄에 든다 %s' % st)
    print('3. 부대의 특기 도장')
    ic = pg.evaluate("() => { var os = ['제갈량', '조운', '관우'].map(offByName); return skIcons(os).replace(/<[^>]+>/g, ' ').trim().split(/\\s+/); }"); print('    ', ic); ok(ic and all(q in [v[0] for v in N['sk'].values()] for q in ic if q), '도장도 새 이름')
    print('4. 직접 만든 무장')
    c = pg.evaluate("() => { lsSet('chunhado_custom', JSON.stringify([{ n: '홍길동', ldr: 60, war: 90, int: 60, pol: 50, cha: 60, apt: 'SABBC', sk: '논객', por: CUSTOM_POR[0], on: true }])); var L = customLoad(); lsDel('chunhado_custom'); return L[0] && L[0].sk; }"); ok(c == '언변', '이 기기에 적어 둔 신무장의 옛 특기 → %s' % c)
    t = pg.evaluate("() => { showHelp(); var x = $('modal').textContent; closeDialog(); return x; }"); ok(not any(q in t for q in ('화계', '교란', '위보')), '도움말에 옛 이름이 없다')
def steps(pg):
    run(pg, ''); pg.set_viewport_size({'width': 360, 'height': 740}); pg.wait_for_timeout(400); run(pg, '_360')
B.run(steps)
errs = [e for e in B.errors if 'GPU stall' not in e and 'GL Driver' not in e and 'willReadFrequently' not in e and 'ERR_FILE_NOT_FOUND' not in e and '404' not in e]
print('console errors:', errs[:5]); print('FAILS', len(fails), fails); sys.exit(1 if fails or errs else 0)
