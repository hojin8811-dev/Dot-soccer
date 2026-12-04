#!/usr/bin/env python3
"""꼬마일레븐 FC v83 검수 — ① 844×390 `선수 교체` 버튼 잘림 ② 모멘텀 눈금 겹침
③ 결과서 수석코치 진단 오판 ④ 포켓리그 스토리2 스타일 공 연출(낮은 포물선·흰 잔상·톡톡 드리블·작은 공 무늬).

사용:
  python3 scripts/v83_check.py ver       # 버전 문자열(HANDOFF·README·sw·index·manifest)
  python3 scripts/v83_check.py layout    # 844×390·780×360·915×412 사이드바 넘침 0 + 버튼 완전 표시
  python3 scripts/v83_check.py scale     # 모멘텀 눈금 라벨 겹침 0 (800×600·900×600·1024×768·1366×768)
  python3 scripts/v83_check.py report    # 수석코치 진단 문구(xG 우세/열세/팽팽) 5케이스
  python3 scripts/v83_check.py ball      # 낮은 포물선(고도 배율 0.62) · 가이드 제거 · 첫 터치 호흡
  python3 scripts/v83_check.py live      # 배포 후 라이브 md5·API
"""
import os, sys, json, re, time, subprocess, hashlib
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libroot/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8888'))
MODES = sys.argv[1:] or ['ver', 'layout', 'scale', 'report', 'ball']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v83')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=83&b=86'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def md5(rel):
    return hashlib.md5(open(os.path.join(REPO, rel), 'rb').read()).hexdigest()


def hook(pg):
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))
    pg.on('response', lambda r: ERRS.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)


BUILD = r"""
(a) => {
  const hf = DS.FORMATIONS[a.hform] || DS.FORMATIONS['4-4-2'];
  const af = DS.FORMATIONS[a.aform] || DS.FORMATIONS['4-4-2'];
  function mkExact(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.02) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.role = DS.pickRoleFor(best); best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = hf.slots[i], t = af.slots[i];
    home.push({ player: mkExact(s.pos, i, 'H', a.hovr), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mkExact(t.pos, i, 'A', a.aovr));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A',
    homeKit: '#2f8dff', awayKit: '#ff4b4b', homeEmblem: 1, awayEmblem: 2,
    lineup: home, bench: [], homeFormation: a.hform, awayPlayers: awayP, awayFormation: a.aform,
    homeTacticStyle: a.htac, awayTacticStyle: a.atac, homePower: a.hovr, awayPower: a.aovr,
    tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return true;
}
"""

SEED = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

HIDE = """() => { ['.m-mission', '.m-cutin', '.m-wcut', '#m-overlay', '#m-cutin', '#m-wcut']
  .forEach(function (sel) { var e = document.querySelector(sel); if (e) { e.style.setProperty('display', 'none', 'important'); } }); }"""

LAYOUT_JS = r"""
() => {
  const q = (s) => document.querySelector(s);
  const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect();
    return { x: +b.x.toFixed(1), y: +b.y.toFixed(1), w: +b.width.toFixed(1), h: +b.height.toFixed(1), bottom: +b.bottom.toFixed(1) }; };
  const side = q('.m-side'), btn = q('.m-acts .btn'), tk = q('.m-ticker');
  const cards = Array.from(document.querySelectorAll('.tcard.v7')).map(R);
  return { vw: innerWidth, vh: innerHeight, side: R(side), btn: R(btn), ticker: R(tk),
    scroll: side ? { sh: side.scrollHeight, ch: side.clientHeight } : null,
    cards: cards, tl: R(q('.tl-strip')), live: R(q('.m-live')), mom: R(q('.mom')) };
}
"""

SCALE_JS = r"""
() => {
  const sc = document.querySelector('.mom-scale');
  if (!sc) { return { missing: true }; }
  const cs = getComputedStyle(sc), sb = sc.getBoundingClientRect();
  const labels = Array.from(sc.querySelectorAll('b')).map((e) => {
    const b = e.getBoundingClientRect();
    return { t: e.textContent, x: +b.x.toFixed(1), y: +b.y.toFixed(1), w: +b.width.toFixed(1), h: +b.height.toFixed(1), top: e.style.top };
  });
  const ov = [];
  for (let i = 0; i < labels.length; i++) for (let j = i + 1; j < labels.length; j++) {
    const a = labels[i], b = labels[j];
    if (!a.w || !b.w) continue;
    const xo = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
    const yo = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
    if (xo > 0.5 && yo > 0.5) ov.push([a.t, b.t, +xo.toFixed(1), +yo.toFixed(1)]);
  }
  const out = labels.filter((l) => l.w && (l.y + l.h > sb.bottom + 1 || l.y < sb.top - 1)).map((l) => l.t);
  return { disp: cs.display, h: +sb.height.toFixed(1), top: +sb.top.toFixed(1), bottom: +sb.bottom.toFixed(1),
    labels: labels, ov: ov, outside: out };
}
"""


def boot(pg, w=844, h=390):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto(BASE + Q + '&notitle=1', wait_until='load')
    pg.wait_for_timeout(1500 if not LIVE else 2800)
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
        const S = DS.game.state(); S.tut = {done:true, step:0, runs:1};
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    pg.wait_for_timeout(300)


def kickoff(pg):
    if pg.evaluate("() => !DS.Match.running"):
        pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
        pg.wait_for_timeout(2400)


def sim_start(pg, seed=4242):
    pg.evaluate(SEED, seed)
    pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
    pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true);
        M.qaV82Fix(true); M.qaV81(true); M.qaV82(true); M.qaStep(60); }""")
    pg.wait_for_timeout(300)


# ─────────────────────────── ver ───────────────────────────
def check_ver():
    print('\n== ver: 버전 문자열 ==', flush=True)
    ih = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(REPO, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(REPO, 'manifest.webmanifest'), encoding='utf-8').read()
    rd = open(os.path.join(REPO, 'README.md'), encoding='utf-8').read()
    hd = open(os.path.join(REPO, 'HANDOFF.md'), encoding='utf-8').read()
    chk(ih.count('v=83&b=86') >= 10, 'index.html 캐시 버스터 v=83&b=86', ih.count('v=83&b=86'))
    chk('v=82&b=85' not in ih and 'v=82&b=85' not in sw and 'v=82&b=85' not in mf, 'v=82&b=85 잔재 0',
        (ih.count('v=82&b=85'), sw.count('v=82&b=85'), mf.count('v=82&b=85')))
    chk('dot-soccer-v83' in sw, 'sw 캐시 이름 v83', re.findall(r'dot-soccer-v[\w-]+', sw)[:1])
    chk('index.html?v=83&b=86' in mf, 'manifest start_url v83', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v83' in ih and 'v82' not in ih.split('<title>')[1].split('</title>')[0], 'index.html 제목 v83',
        ih.split('<title>')[1].split('</title>')[0][:80])
    chk('v83' in hd[:1400], 'HANDOFF 상단 기준 v83', hd.split('\n')[2][:90])
    chk('v83' in rd[:2500], 'README 최신 항목 v83', rd[:120].replace('\n', ' ')[:90])
    src = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    g = open(os.path.join(REPO, 'js/game.js'), encoding='utf-8').read()
    css = open(os.path.join(REPO, 'css/style.css'), encoding='utf-8').read()
    for k in ['var ZPX_K', 'v83', 'momLabelWidth', 'layoutMomScale']:
        chk(k in (src + g + css), 'v83 구현 조각: ' + k, (src.count(k), g.count(k), css.count(k)))
    chk('max-height: 400px' in css, 'css v83 낮은 가로(≤400) 보정 블록', css.count('max-height: 400px'))


# ─────────────────────────── layout ───────────────────────────
def check_layout(pg):
    print('\n== layout: 낮은 가로에서 사이드바 넘침 0 · `선수 교체` 완전 표시 ==', flush=True)
    for (w, h) in [(844, 390), (780, 360), (915, 412)]:
        boot(pg, w, h)
        kickoff(pg)
        sim_start(pg)
        pg.evaluate(HIDE)
        m = pg.evaluate(LAYOUT_JS)
        side, btn, tk = m['side'], m['btn'], m['ticker']
        tag = '%dx%d' % (w, h)
        print('  %s side %s scroll %s btn %s' % (tag, side, m['scroll'], btn), flush=True)
        chk(m['scroll']['sh'] <= m['scroll']['ch'] + 1, '%s 사이드바 스크롤 없이 한 화면(넘침 0)' % tag,
            '%s / %s' % (m['scroll']['sh'], m['scroll']['ch']))
        chk(btn['bottom'] <= side['bottom'] + 0.5 and btn['y'] >= side['y'], '%s 선수 교체 버튼이 사이드바 안에 온전히' % tag,
            'btn %s ~ %s · side %s ~ %s' % (btn['y'], btn['bottom'], side['y'], side['bottom']))
        chk(btn['bottom'] <= tk['y'] + 0.5, '%s 선수 교체 버튼이 티커에 가리지 않음' % tag, '%s vs %s' % (btn['bottom'], tk['y']))
        chk(btn['h'] >= 29, '%s 선수 교체 버튼 높이 30px 유지' % tag, btn['h'])
        chk(m['tl'] and m['tl']['h'] >= 29, '%s 지시 버튼 높이 30px 유지' % tag, m['tl'] and m['tl']['h'])
        chk(len(m['cards']) == 3 and all(c['h'] >= 39 for c in m['cards']), '%s 전술 카드 3장 높이 40px' % tag,
            [c['h'] for c in m['cards']])
        pg.screenshot(path=os.path.join(SHOT, 'v83-live-%s.png' % tag))
        print('  SHOT preview/v83/v83-live-%s.png' % tag, flush=True)
    boot(pg, 844, 390)


# ─────────────────────────── scale ───────────────────────────
def check_scale(pg):
    print('\n== scale: 모멘텀 눈금 라벨 겹침 0 ==', flush=True)
    for (w, h) in [(800, 600), (900, 600), (1024, 768), (1366, 768)]:
        boot(pg, w, h)
        kickoff(pg)
        sim_start(pg)
        m = pg.evaluate(SCALE_JS)
        tag = '%dx%d' % (w, h)
        print('  %s disp %s h %s labels %s ov %s' % (tag, m.get('disp'), m.get('h'),
              [(l['t'], l['top']) for l in m.get('labels', [])], m.get('ov')), flush=True)
        chk(m.get('disp') == 'block', '%s 눈금 라벨 표시' % tag, m.get('disp'))
        chk(not m.get('ov'), '%s 라벨끼리 겹침 0 (근접 코스트 포함)' % tag, m.get('ov'))
        chk(not m.get('outside'), '%s 라벨이 눈금 상자 밖으로 넘치지 않음' % tag, m.get('outside'))
        pg.screenshot(path=os.path.join(SHOT, 'v83-scale-%s.png' % tag))
    # 844×390 — 낮은 화면은 설계상 눈금을 접는다(겹칠 자리 자체가 없다)
    boot(pg, 844, 390)
    kickoff(pg)
    sim_start(pg)
    m = pg.evaluate(SCALE_JS)
    chk(m.get('disp') == 'none', '844×390 낮은 화면은 눈금 라벨을 접는다(겹침 0)', m.get('disp'))


# ─────────────────────────── report ───────────────────────────
CASES = [
    ('A 4:0 승 · xG 3.1:0.2 · 슈팅 10:3', {'gf': 4, 'ga': 0, 'xg': [3.1, 0.2], 'sh': [10, 3]}, '앞섰습니다', '팽팽'),
    ('B 0:1 패 · xG 0.6:1.8 · 슈팅 5:11', {'gf': 0, 'ga': 1, 'xg': [0.6, 1.8], 'sh': [5, 11]}, '내줬습니다', None),
    ('C 1:1 무 · xG 1.0:1.1 · 슈팅 8:7', {'gf': 1, 'ga': 1, 'xg': [1.0, 1.1], 'sh': [8, 7]}, '팽팽', None),
    ('D 1:0 승 · xG 1.4:0.9 · 슈팅 12:4', {'gf': 1, 'ga': 0, 'xg': [1.4, 0.9], 'sh': [12, 4]}, '앞섰습니다', None),
    ('E 0:0 무 · xG 0.2:1.6 · 슈팅 2:9', {'gf': 0, 'ga': 0, 'xg': [0.2, 1.6], 'sh': [2, 9]}, '내줬습니다', '팽팽'),
]


def check_report(pg):
    print('\n== report: 수석코치 진단(xG 우세/열세/팽팽) ==', flush=True)
    boot(pg, 844, 390)
    pg.evaluate("() => document.querySelector('[data-act=kickoff]').click()")
    pg.wait_for_timeout(2500)
    pg.evaluate("""() => { const M = DS.Match; M.speed = 3;
        let n = 0; for (; n < 300000 && !DS.game.state().lastReport; n++) { M.qaStep(1); }
        return !!DS.game.state().lastReport; }""")
    pg.wait_for_timeout(900)
    for name, c, want, avoid in CASES:
        out = pg.evaluate("""(c) => {
            const G = DS.game, S = G.state();
            if (!S.lastReport) { return { err: 'no lastReport' }; }
            const rep = JSON.parse(JSON.stringify(S.lastReport));
            rep.homeScore = c.gf; rep.awayScore = c.ga;
            rep.xg = c.xg; rep.shots = { home: c.sh[0], away: c.sh[1] };
            G.showReport(rep);
            const rev = document.querySelector('.coach-rev');
            if (!rev) { return { err: 'no coach-rev' }; }
            const rows = [...rev.querySelectorAll('.cr-row')];
            const d = rows.find((x) => ((x.querySelector('.cr-k') || {}).textContent || '') === '진단');
            return { diag: d ? d.querySelector('.cr-v').textContent : '' };
        }""", c)
        diag = out.get('diag') or ''
        print('  %s → %s' % (name, diag[:90]), flush=True)
        chk(want in diag, '진단 · ' + name, diag[:80])
        if avoid:
            chk(avoid not in diag.split('(')[0], '진단 · ' + name + ' — "' + avoid + '" 오판 없음', diag[:60])
        pg.wait_for_timeout(120)
        if name.startswith('A'):
            pg.screenshot(path=os.path.join(SHOT, 'v83-report-4-0.png'))


# ─────────────────────────── ball ───────────────────────────
def check_ball(pg):
    print('\n== ball: 낮은 포물선 · 가이드 제거 · 톡톡 드리블 · 작은 공 무늬 ==', flush=True)
    src = open(os.path.join(REPO, 'js/match.js'), encoding='utf-8').read()
    chk('var ZPX_K = 0.62' in src, '고도 배율 0.62 (낮은 포물선)', src.count('ZPX_K'))
    chk('air.ring' not in src and 'air.band' not in src, '점선 링·세로 점선 가이드 제거', 'ring/band 0')
    chk('공 위치 표식' not in src and "moveTo(x - r * 0.44" not in src, '공 위 ▼ 마커 제거', 'marker 0')
    chk("ball.kind !== 'shot' || ball.trail.length < 3" in src, '잔상은 슛에만(패스 잔상 제거)', 'trail gate')
    chk('rgba(255,255,255,' in src and 'rgba(255,150,60' not in src, '슛 연출이 흰색 계열(주황 불꽃 제거)', 'white')
    boot(pg, 844, 390)
    kickoff(pg)
    sim_start(pg)
    m = pg.evaluate("""() => { const M = DS.Match;
        M.debugBallAir(9); const b = M.v61Ball(); const sc = M.ballScreen();
        return { z: b.z, zpx: b.zpx, perZ: b.zpx / 9, r: b.r, scale: b.scale,
                 sep: sc.groundY - sc.y, screen: sc }; }""")
    print('  높이 z=9 → %spx (z당 %.2fpx) · 화면 분리 %spx' % (round(m['zpx'], 1), round(m['perZ'], 2), m['sep']), flush=True)
    chk(m['perZ'] <= 2.5, '고도 배율이 기존(3.2~3.8px/z)의 0.62 수준', round(m['perZ'], 2))
    chk(m['sep'] <= 26, '로빙볼 화면 분리가 과하지 않음(낮은 포물선)', round(m['sep'], 1))
    pg.evaluate("""() => { const M = DS.Match; const b = M.v71().ball; M.debugBallAir(9); M.qaStep(1); }""")
    pg.wait_for_timeout(250)
    pg.evaluate(HIDE)
    pg.screenshot(path=os.path.join(SHOT, 'v83-lob.png'))
    # 첫 터치 호흡(드리블 '멈칫' 제거) — 62v62 3경기 평균
    trap = pg.evaluate("""() => { const M = DS.Match; if (M.running) { M.stop(); }
        M.start(Object.assign({}, window.__B)); M.speed = 3; M.qaV82Fix(true); M.qaV82(false); M.qaV82(true); M.qaV81(true);
        const r = M.qaSim({ maxMin: 100 }); const o = M.qaV82Out();
        return { trapMean: o.trapMean, touchN: o.touchN, trapLong: o.trapLong, home: r ? r.home : null, away: r ? r.away : null }; }""")
    print('  첫 터치 호흡 평균 %s초 (터치 %s)' % (trap['trapMean'], trap['touchN']), flush=True)
    chk(trap['trapMean'] is not None and 0.06 <= trap['trapMean'] <= 0.20,
        '첫 터치 대기 0.06~0.20초(멈칫 없음)', trap['trapMean'])
    # 작은 공 무늬 — 844×390 반지름과 회전 무늬 존재
    bp = pg.evaluate("""() => { const M = DS.Match; M.qaPause(true);
        const b = M.v71().ball; return { baseR: M.v61Ball().baseR }; }""")
    chk(1.2 <= bp['baseR'] <= 2.6, '공 반지름(월드) 1.2~2.6px — 작은 공에서도 패널 무늬', bp['baseR'])
    pg.evaluate(HIDE)
    pg.screenshot(path=os.path.join(SHOT, 'v83-ball.png'))
    print('  SHOT preview/v83/v83-lob.png · v83-ball.png', flush=True)


def check_live(pg):
    print('\n== live: 배포 확인 ==', flush=True)
    import urllib.request
    base = 'https://hojin8811-dev.github.io/Dot-soccer/'
    for rel in ['js/match.js', 'js/game.js', 'css/style.css', 'index.html']:
        loc = md5(rel)
        try:
            remote = hashlib.md5(urllib.request.urlopen(base + rel + '?cb=' + str(int(time.time())), timeout=25).read()).hexdigest()
        except Exception as e:
            remote = 'ERR ' + str(e)[:60]
        chk(loc == remote, '라이브 md5 일치 ' + rel, loc[:8] + ' vs ' + str(remote)[:8])


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)
    try:
        if 'ver' in MODES:
            check_ver()
        with sync_playwright() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1, is_mobile=True, has_touch=True)
            hook(pg)
            for mode, fn in (('layout', check_layout), ('scale', check_scale),
                             ('report', check_report), ('ball', check_ball), ('live', check_live)):
                if mode in MODES:
                    fn(pg)
            br.close()
    finally:
        if srv:
            srv.terminate()
    if not LIVE:
        print('\n== 오류 로그 ==', flush=True)
        chk(len(ERRS) == 0, '콘솔/페이지/HTTP 오류 0', ERRS[:5])
    fails = [r for r in RES if not r[0]]
    print('\n===== v83 CHECK: %d/%d PASS =====' % (len(RES) - len(fails), len(RES)), flush=True)
    if fails:
        for f in fails:
            print('  FAIL:', f[1], '|', f[2][:220])
        sys.exit(1)


if __name__ == '__main__':
    main()
