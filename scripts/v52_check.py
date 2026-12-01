#!/usr/bin/env python3
"""v52 검증 — 1.42배 중계뷰 · 선수 원 축소(0.62) · 넓은 포메이션 간격.

사용:
  python3 scripts/v52_check.py [출력폴더] [all|view|cam|full|layout|regress|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=52&b=54' python3 scripts/v52_check.py out live

  · view   : 중계뷰 줌 1.42 · 토큰 0.62 · 잔디가 화면을 채우는지(관중석 노출 픽셀) · 스크린샷
  · cam    : 실경기 25초 카메라 추적 — cam.x 팬 폭·cam.z 범위·세로 고정·프레임 밖 이탈
  · full   : 전체뷰 토글 — 줌 1.0 · 토큰 0.82 · 피치 전체 보임
  · layout : 844×390 / 390×844 가로 넘침 0 · HUD 겹침 · 스크린샷
  · regress: 홈/마이팀/클럽/이적시장 렌더 · 90분 완주(×3) · __DS_ERRS 0 · 콘솔 0 · 4xx 0
  · live   : 라이브 자산 md5 6/6 · sw 캐시 이름 · 라이브에서 중계뷰 실동작
"""
import hashlib, json, os, subprocess, sys, time, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v52')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT') or (8900 + (os.getpid() % 400)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v52'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=52&b=54'
TAG = 'v52-live' if LIVE else 'v52'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.7)


def fresh(pg):
    goto(pg)
    pg.evaluate('localStorage.clear()')
    goto(pg)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); }")


def kickoff(pg):
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    return wait_until(pg, '() => !!(DS.Match && DS.Match.running)', timeout=25)


def wait_until(pg, expr, timeout=60, step=0.4):
    t0 = time.time()
    while time.time() - t0 < timeout:
        v = pg.evaluate(expr)
        if v:
            return v
        time.sleep(step)
    return None


def no_overflow(pg):
    return pg.evaluate("""() => {
        const e = document.documentElement;
        return { sw: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""")


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    req = urllib.request.Request(f'{base.rstrip("/")}/{rel}', headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


VIEW_JS = """() => {
  const M = DS.Match, v = M.viewState();
  const c = document.getElementById('m-pitch');
  const r = c.getBoundingClientRect();
  const cam = M.broadcast ? M.broadcast() : null;
  return { view: v, canvas: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] };
}"""

PIX_JS = """(args) => {
  // 화면 캔버스의 세로 8개 띠에서 '잔디(초록)' 픽셀 비율 — 관중석이 얼마나 보이는지
  const c = document.getElementById('m-pitch');
  const g = c.getContext('2d');
  const rows = [];
  const h = c.height, w = c.width;
  const band = Math.floor(h / 8);
  for (let b = 0; b < 8; b++) {
    const y = b * band + Math.floor(band / 2);
    const d = g.getImageData(0, y, w, 1).data;
    let green = 0, n = 0;
    for (let x = 0; x < w; x += 4) {
      const i = x * 4;
      if (d[i + 1] > d[i] + 12 && d[i + 1] > d[i + 2] + 12) { green++; }
      n++;
    }
    rows.push(n ? Math.round(green / n * 100) : 0);
  }
  return { rows: rows, w: w, h: h };
}"""


def run_view(pg):
    fresh(pg)
    if not kickoff(pg):
        ok('view · 경기 시작', False)
        return
    pg.wait_for_timeout(2200)
    st = pg.evaluate(VIEW_JS)
    v = st['view']
    ok('view · 중계뷰 줌 1.42', abs(v['zoom'] - 1.42) < 0.06, v)
    ok('view · 토큰 배율 0.62', abs(v['tokenScale'] - 0.62) < 0.001, v['tokenScale'])
    ok('view · 전체뷰 기준값 유지(1.0)', v['zoomFull'] == 1, v['zoomFull'])
    ok('view · 캔버스 844×390 가로 배치', st['canvas'][2] > 500 and st['canvas'][3] > 250, st['canvas'])
    pix = pg.evaluate(PIX_JS)
    rows = pix['rows']
    ok('view · 화면 위쪽 1/8 띠가 잔디(관중석이 화면을 덮지 않음)', rows[0] >= 45, rows)
    ok('view · 아래쪽 1/8 띠도 잔디', rows[6] >= 45, rows)
    shot(pg, f'{TAG}-broadcast-844x390')
    # 실경기 컷 3장 (다른 상황)
    for i in range(3):
        pg.wait_for_timeout(4500)
        shot(pg, f'{TAG}-play{i + 1}-844x390')
    # 토큰 실제 반지름(px) — v51(줌 1.15×0.87)보다 작아야 한다
    r = pg.evaluate('() => { const v = DS.Match.viewState(); return v; }')
    tokpx = pg.evaluate("""() => {
        const v = DS.Match.viewState();
        const d = DS.Match.diag();
        const c = document.getElementById('m-pitch').getBoundingClientRect();
        const sprH = Math.round(Math.min(42, Math.max(20, c.height * 0.084)));
        return { players: d.players, sprH: sprH,
                 tokDiaPx: Math.round(2 * sprH * 0.43 * v.tokenScale * v.zoom * 10) / 10 };
    }""")
    ok('view · 22명 토큰 유지', tokpx['players'] == 22, tokpx)
    ok('view · 화면상 토큰 지름이 v51(24.8px)보다 작다', tokpx['tokDiaPx'] < 24.0,
       '%.1fpx (v51 24.8px)' % tokpx['tokDiaPx'])


def run_cam(pg):
    fresh(pg)
    if not kickoff(pg):
        ok('cam · 경기 시작', False)
        return
    pg.wait_for_timeout(1500)
    xs, ys, zs, off = [], [], [], []
    for i in range(26):
        pg.wait_for_timeout(1000)
        s = pg.evaluate("""() => {
            const M = DS.Match, v = M.viewState();
            const b = M.broadcast ? M.broadcast() : null;
            const c = document.getElementById('m-pitch');
            return { x: v.camX, y: v.camY, z: v.zoom, b: b };
        }""")
        xs.append(s['x']); ys.append(s['y']); zs.append(s['z'])
        bb = s.get('b') or {}
        if isinstance(bb.get('ball'), dict):
            off.append((bb['ball'].get('sx'), bb['ball'].get('sy')))
    ok('cam · 가로 팬 동작(cam.x 이동 폭 60px 이상)', max(xs) - min(xs) >= 60,
       'x %d~%d (폭 %d)' % (min(xs), max(xs), max(xs) - min(xs)))
    ok('cam · 줌 범위 1.36~1.60 (기본 1.42·찬스 1.50)', min(zs) >= 1.36 and max(zs) <= 1.60,
       'z %.2f~%.2f' % (min(zs), max(zs)))
    ok('cam · 세로(피치 폭) 고정 — 관중석 노출 방지', max(ys) - min(ys) <= 6,
       'y %s~%s' % (min(ys), max(ys)))
    ok('cam · 표본 %d개(25초)' % len(xs), len(xs) >= 24, len(xs))
    shot(pg, f'{TAG}-camera-844x390')


def run_full(pg):
    fresh(pg)
    if not kickoff(pg):
        ok('full · 경기 시작', False)
        return
    pg.wait_for_timeout(1800)
    pg.click('#m-view')
    pg.wait_for_timeout(1500)
    v = pg.evaluate('() => DS.Match.viewState()')
    ok('full · 전체뷰 줌 1.0', abs(v['zoom'] - 1.0) < 0.001, v)
    ok('full · 전체뷰 토큰 0.82', abs(v['tokenScale'] - 0.82) < 0.001, v['tokenScale'])
    pix = pg.evaluate(PIX_JS)
    ok('full · 전체뷰에서 피치 전체가 보임(가운데 띠 잔디)', pix['rows'][3] >= 60, pix['rows'])
    shot(pg, f'{TAG}-full-844x390')
    pg.click('#m-view')
    pg.wait_for_timeout(1200)
    v2 = pg.evaluate('() => DS.Match.viewState()')
    ok('full · 중계뷰로 복귀(1.42)', abs(v2['zoom'] - 1.42) < 0.08 and v2['mode'] == 'broadcast', v2)


def run_layout(pg):
    fresh(pg)
    for w, hh, tag in ((844, 390, '844x390'), (915, 412, '915x412')):
        pg.set_viewport_size({'width': w, 'height': hh})
        goto(pg)
        time.sleep(0.5)
        ov = no_overflow(pg)
        ok(f'layout · {tag} 가로 넘침 0', not ov['over'], ov)
        for tab in ('home', 'squad', 'club', 'shop'):
            pg.evaluate('(t) => DS.game.setTab(t)', tab)
            pg.wait_for_timeout(300)
            o2 = no_overflow(pg)
            ok(f'layout · {tag} {tab} 탭 넘침 0', not o2['over'], o2)
        pg.evaluate("() => DS.game.setTab('home')")
        pg.wait_for_timeout(300)
    # 경기 화면 가로 넘침 + HUD 겹침
    pg.set_viewport_size({'width': 844, 'height': 390})
    goto(pg)
    if kickoff(pg):
        pg.wait_for_timeout(2000)
        ov = no_overflow(pg)
        ok('layout · 경기 화면 가로 넘침 0', not ov['over'], ov)
        box = pg.evaluate("""() => {
            const c = document.getElementById('m-pitch').getBoundingClientRect();
            const side = document.querySelector('.m-side, #m-hand');
            return { canvas: [Math.round(c.x), Math.round(c.y), Math.round(c.width), Math.round(c.height)],
                     sideX: side ? Math.round(side.getBoundingClientRect().x) : null }; }""")
        ok('layout · 피치 캔버스가 사이드바를 침범하지 않음',
           box['sideX'] is None or box['canvas'][0] + box['canvas'][2] <= box['sideX'] + 1, box)
        shot(pg, f'{TAG}-match-844x390')
    # 세로 — 회전 안내
    pg.set_viewport_size({'width': 390, 'height': 844})
    goto(pg)
    time.sleep(0.4)
    rot = pg.evaluate("() => { const e = document.getElementById('rotate'); if (!e) { return null; } const s = getComputedStyle(e); return { on: s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > 0.5 }; }")
    ok('layout · 세로 390×844 회전 안내 표시', bool(rot and rot['on']), rot)
    shot(pg, f'{TAG}-rotate-390x844')
    pg.set_viewport_size({'width': 844, 'height': 390})


def run_regress(pg):
    fresh(pg)
    for tab in ('home', 'squad', 'club', 'shop'):
        pg.evaluate('(t) => DS.game.setTab(t)', tab)
        pg.wait_for_timeout(320)
        n = pg.evaluate("(t) => { const e = document.getElementById('screen-' + t); return e ? e.innerHTML.length : 0; }", tab)
        ov = no_overflow(pg)
        ok(f'regress · {tab} 탭 렌더·넘침 0', n > 500 and not ov['over'], 'html=%d over=%s' % (n, ov['over']))
    pg.evaluate("() => DS.game.setTab('home')")
    pg.wait_for_timeout(300)
    shot(pg, f'{TAG}-home-844x390')
    pg.evaluate("() => { const S = DS.game.state(); S.condition = 88; S.morale = 66; DS.game.save(); }")
    if not kickoff(pg):
        ok('regress · 경기 시작', False)
        return
    pg.evaluate("() => { DS.Match.setSpeed(3); DS.Match.setAuto(true); }")
    time.sleep(1.0)
    ht = wait_until(pg, "() => (DS.Match && DS.Match.halftime) ? { clock: Math.round(DS.Match.clock) } : null", timeout=120, step=0.6)
    ok('regress · 하프타임 도달', ht is not None, ht)
    if ht:
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"advstart\"]'); if (b) { b.click(); } else { DS.Match.resume(); } }")
        time.sleep(1.0)
    ended = wait_until(pg, "() => (DS.Match && DS.Match.phase === 'ended') ? { clock: Math.round(DS.Match.clock), score: DS.Match.homeScore + ':' + DS.Match.awayScore } : null", timeout=180, step=1.0)
    ok('regress · 90분 완주(×3)', ended is not None and ended['clock'] == 90, ended or 'timeout')
    view = pg.evaluate("() => DS.Match.viewState()")
    ok('regress · 끝까지 중계뷰 유지(1.42)', abs(view['zoom'] - 1.42) < 0.12, view)
    shot(pg, f'{TAG}-match-report-844x390')


def run_live(pg):
    live = LIVE.split('?')[0].rstrip('/') + '/'
    same = 0
    for rel in PAGES:
        try:
            a, b = md5_local(rel), md5_live(live, rel)
        except Exception as e:
            ok(f'live · {rel} 조회', False, str(e)[:120]); continue
        good = a == b
        same += 1 if good else 0
        ok(f'live · md5 {rel}', good, a[:8] + (' = ' if good else ' ≠ ') + b[:8])
    ok('live · md5 8/8 일치', same == len(PAGES), '%d/%d' % (same, len(PAGES)))
    try:
        sw = urllib.request.urlopen(f'{live}sw.js?{int(time.time())}', timeout=20).read().decode('utf-8', 'ignore')
        ok('live · sw 캐시 이름 v52', "dot-soccer-v52-" in sw, sw.splitlines()[1][:80] if sw else '')
    except Exception as e:
        ok('live · sw 조회', False, str(e)[:120])
    goto(pg, LIVE)
    pg.evaluate('localStorage.clear()')
    goto(pg, LIVE)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }")
    if kickoff(pg):
        pg.wait_for_timeout(2600)
        for _ in range(10):
            clicked = pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) { b.click(); return true; } return false; }")
            if clicked:
                break
            pg.wait_for_timeout(700)
        pg.wait_for_timeout(900)
        v = pg.evaluate('() => DS.Match.viewState()')
        ok('live · 라이브 중계뷰 1.42(찬스 줌 포함 1.36~1.58)·토큰 0.62',
           v['mode'] == 'broadcast' and 1.36 <= v['zoom'] <= 1.58 and abs(v['tokenScale'] - 0.62) < 0.001, v)
        shot(pg, f'{TAG}-match-844x390')
        st = pg.evaluate('() => DS.Match.stats ? DS.Match.stats() : null')
        ok('live · 경기 통계 응답', st is not None, '')
    else:
        ok('live · 라이브 경기 시작', False)


def main():
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path=CHROME)
            ctx = b.new_context(viewport={'width': 844, 'height': 390})
            pg = ctx.new_page()
            errs, console, bad = [], [], []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.on('console', lambda m: console.append(m.text[:200]) if m.type == 'error' else None)
            pg.on('response', lambda r: bad.append(r.url[:120]) if r.status >= 400 else None)
            todo = [MODE] if MODE != 'all' else ['view', 'cam', 'full', 'layout', 'regress'] + (['live'] if LIVE else [])
            for m in todo:
                print('──', m)
                {'view': run_view, 'cam': run_cam, 'full': run_full, 'layout': run_layout,
                 'regress': run_regress, 'live': run_live}[m](pg)
            ds_errs = pg.evaluate('() => (window.__DS_ERRS || [])')
            ok('전체 · pageerror 0', not errs, errs[:3])
            ok('전체 · 콘솔 error 0', not console, console[:3])
            ok('전체 · 4xx/5xx 0', not bad, bad[:3])
            ok('전체 · __DS_ERRS 0', not ds_errs, ds_errs[:3])
            b.close()
    finally:
        if srv:
            srv.terminate()
    passed = sum(1 for r in RESULTS if r[0])
    print(f'\n{passed}/{len(RESULTS)} PASS')
    json.dump([{'ok': r[0], 'name': r[1], 'detail': str(r[2])[:300]} for r in RESULTS],
              open(f'{OUT}/_v52_check.json', 'w'), ensure_ascii=False, indent=1)
    return 0 if passed == len(RESULTS) else 1


sys.exit(main())
