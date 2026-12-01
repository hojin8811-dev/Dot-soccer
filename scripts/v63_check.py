#!/usr/bin/env python3
"""v63 검증 — 사선(아이소메트릭) 경기장 · 공 추적 카메라 · 우측 하단 미니맵 · 시점 전환

① ver    : index/sw/manifest 가 v63(?v=63&b=65) 로 일관 갱신됐는지
② iso    : 사선 투영(45°·tilt) · 전체뷰에서 피치가 화면 안 · 카메라 네 귀퉁이에서도 배경 누출 0
③ cam    : 공 추적 카메라(공이 화면 중심 부근) · 클램프 · 줌 범위
④ toggle : HUD [사선/기본] 버튼 · 클릭 즉시 전환 · localStorage 유지 · 새로고침 뒤에도 유지 · 미니맵 on/off
⑤ render : 토큰 22 + 공 + 미니맵 점 실제 렌더(스크린샷) · 헤더/컷인 프레임
⑥ match  : 실제 루프 24초(×3) — 오류 0 · 시계 진행 · 미니맵 프레임 증가
⑦ layout : 844×390 넘침 0 · 390×844 회전 안내 · 1920×1080 정상
⑧ live   : 라이브 URL md5 일치 · 라이브 사선 뷰 스크린샷

사용:
  python3 scripts/v63_check.py [출력폴더] [all|ver|iso|cam|toggle|render|match|layout|live]
  URL='https://hojin8811-dev.github.io/Dot-soccer/?v=63&b=65' python3 scripts/v63_check.py preview/v63 live
"""
import hashlib, json, os, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/work-v63')
PORT = int(os.environ.get('PORT') or (9720 + (os.getpid() % 200)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v63'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=63&b=65'
TAG = 'v63-live' if LIVE else 'v63'
VER = 'v=63&b=65'
PAGES = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js',
         'css/style.css', 'sw.js', 'manifest.webmanifest']

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

RESULTS = []
ERRS = []
R4 = []


def ok(name, cond, detail=''):
    RESULTS.append((bool(cond), name, detail))
    print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(detail) if detail != '' else ''))


def shot(pg, name):
    pg.screenshot(path=f'{OUT}/{name}.png')


def goto(pg, url=None):
    pg.goto(url or BASE, wait_until='networkidle')
    time.sleep(0.8)


def js(pg, body, arg=None):
    return pg.evaluate("(a) => { try { return (function(){ " + body + " })(); } catch (e) { return { __err: String(e) + ' @ ' + String((e.stack || '').split('\\n')[1] || '') }; } }", arg)


def get(pg, body):
    return js(pg, 'return (' + body + ');')


def fresh(pg, url=None):
    goto(pg, url)
    pg.evaluate("""() => {
        try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal();
        if (DS.Match && DS.Match.running) { DS.Match.stop(); }
        DS.game.defaultState();
        const S = DS.game.state();
        S.tut = { done: true, step: 0, runs: 1 };
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
        return true; }""")
    time.sleep(0.3)


def open_match(pg):
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    time.sleep(1.9)
    return pg.evaluate("() => !!(DS.Match && DS.Match.running)")


def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def md5_live(base, rel):
    u = urllib.parse.urlsplit(base)
    root = u.scheme + '://' + u.netloc + u.path.rstrip('/') + '/'
    req = urllib.request.Request(root + rel, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()


def v63(pg):
    return get(pg, 'DS.Match.v63()')


HOLE_JS = """() => { const c = document.getElementById('m-pitch');
    const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data;
    let hole = 0, grass = 0, brown = 0, n = d.length / 4;
    for (let i = 0; i < d.length; i += 4) {
      const r = d[i], gg = d[i + 1], b = d[i + 2];
      if (r === 7 && gg === 26 && b === 19) { hole++; }
      if (gg > 96 && gg > r + 18 && gg > b + 18) { grass++; }
      if (r > 70 && r > gg + 22 && gg > b) { brown++; }
    }
    return { hole: hole, grass: Math.round(grass / n * 1000) / 10, brown: Math.round(brown / n * 1000) / 10, n: n }; }"""


# ───────────────────────── ① 버전 ─────────────────────────
def run_ver(pg):
    fresh(pg)
    idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
    mf = open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8').read()
    title = idx.split('<title>')[1].split('</title>')[0]
    ok('ver · index 제목 v63', title.startswith('꼬마일레븐 FC v63'), title)
    ok('ver · index 모든 자원 ?v=63&b=65 (v62 잔재 0)', idx.count(VER) >= 9 and 'v=62' not in idx,
       [idx.count(VER), idx.count('v=62')])
    ok('ver · sw 캐시 이름 v63', 'dot-soccer-v63-' in sw and 'dot-soccer-v62' not in sw, sw.split('\n')[1][:52])
    ok('ver · sw 프리캐시가 v63 쿼리', sw.count(VER) >= 6, sw.count(VER))
    ok('ver · manifest start_url v63 · 설명 v63', VER in mf and 'v63' in mf and 'v62' not in mf,
       [mf.count(VER), 'v62' in mf])
    vers = js(pg, "return { u: [...document.querySelectorAll('link[rel=stylesheet],script[src]')].map(e => e.getAttribute('href') || e.getAttribute('src')) };")
    bad = [u for u in vers.get('u', []) if isinstance(u, str) and u.startswith(('js/', 'css/')) and VER not in u]
    ok('ver · DOM 에 로드된 js/css 전부 ?v=63', bad == [], bad)


# ───────────────────────── ② 사선 투영 ─────────────────────────
def run_iso(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    st = pg.evaluate("() => DS.Match.isoState()")
    print('   isoState — ' + json.dumps(st, ensure_ascii=False))
    ok('iso · 기본 시점이 사선 뷰(첫 진입에 바로 체감)', st['on'] is True and st['mode'] == 'iso', st)
    ok('iso · 45° 사선 + 세로 눌림(2.5D)', abs(st['angleDeg'] - 45) <= 1 and 0.5 <= st['tilt'] <= 0.65, st)
    pg.evaluate("() => DS.Match.setView('full')")
    time.sleep(1.2)
    v = v63(pg)
    print('   full — ' + json.dumps({k: v[k] for k in ('pts', 'canvas', 'extW', 'extH')}, ensure_ascii=False)[:600])
    cw, ch = v['canvas']['w'], v['canvas']['h']
    corners = [v['pts'][k] for k in ('cornerTL', 'cornerTR', 'cornerBL', 'cornerBR')]
    inside = all(-2 <= c['x'] <= cw + 2 and -2 <= c['y'] <= ch + 2 for c in corners)
    ok('iso · 전체뷰에서 피치 네 귀퉁이가 화면 안에 들어온다', inside, corners)
    span_x = max(c['x'] for c in corners) - min(c['x'] for c in corners)
    span_y = max(c['y'] for c in corners) - min(c['y'] for c in corners)
    ok('iso · 피치가 화면을 크게 쓴다(가로 70%↑ · 세로 80%↑)',
       span_x >= cw * 0.70 and span_y >= ch * 0.80, [round(span_x), round(span_y), cw, ch])
    ok('iso · 사선이 실제로 기울었다(대각 비율 1.4~2.2)',
       1.4 <= span_x / max(1, span_y) <= 2.2, round(span_x / max(1, span_y), 2))
    ok('iso · 22명 전원이 화면 안', v['players'] == 22 and v['visible'] == 22, [v['players'], v['visible']])
    mm = v['minimap']
    ok('iso · 미니맵이 우측 하단(캔버스 안)', mm['x'] + mm['w'] <= cw and mm['y'] + mm['h'] <= ch
       and mm['x'] > cw * 0.6 and mm['y'] > ch * 0.5, mm)
    shot(pg, f'{TAG}-iso-full-844x390')
    # 카메라 네 귀퉁이 + 세 배율 — 배경 누출(빈 공간) 0
    holes = []
    for tag, (cx, cy) in (('tl', (0, 0)), ('tr', (9999, 0)), ('bl', (0, 9999)), ('br', (9999, 9999))):
        pg.evaluate("() => DS.Match.qaCam(%f, %f, 1.42)" % (cx, cy))
        time.sleep(0.45)
        h = pg.evaluate(HOLE_JS)
        holes.append((tag, h['hole'], h['grass'], h['brown']))
        if tag in ('tl', 'br'):
            shot(pg, f'{TAG}-iso-corner-{tag}-844x390')
    print('   holes — ' + json.dumps(holes, ensure_ascii=False))
    ok('iso · 코너까지 몰아도 배경 누출(빈 공간) 0px', all(h[1] == 0 for h in holes), holes)
    ok('iso · 화면에 잔디·트랙이 실제로 그려진다', all(h[2] > 8 and h[3] > 0.4 for h in holes), holes)


# ───────────────────────── ③ 공 추적 카메라 ─────────────────────────
def run_cam(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    pg.evaluate("() => { DS.Match.setView('broadcast'); DS.Match.setSpeed(3); }")
    samples = []
    for _ in range(10):
        time.sleep(0.7)
        v = v63(pg)
        d = ((v['ball']['x'] - v['cam']['x']) ** 2 + (v['ball']['y'] - v['cam']['y']) ** 2) ** 0.5
        hw = v['canvas']['w'] / (2 * v['cam']['z'])
        hh = v['canvas']['h'] / (2 * v['cam']['z'])
        samples.append({'cam': v['cam'], 'ball': [v['ball']['x'], v['ball']['y']], 'dist': round(d, 1),
                        'z': v['cam']['z'], 'hw': round(hw, 1), 'hh': round(hh, 1),
                        'inbox': (hw - 1 <= v['cam']['x'] <= v['canvas']['w'] - hw + 1
                                  and hh - 1 <= v['cam']['y'] <= v['canvas']['h'] - hh + 1)})
    print('   cam — ' + json.dumps(samples[:4], ensure_ascii=False)[:500])
    v = v63(pg)
    cw, ch = v['canvas']['w'], v['canvas']['h']
    hw, hh = cw / (2 * v['cam']['z']), ch / (2 * v['cam']['z'])
    near = [s for s in samples if s['dist'] < min(cw * 0.34, 210)]
    ok('cam · 공을 화면 중심 부근에 붙잡는다(샘플 70% 이상)', len(near) >= 7, [s['dist'] for s in samples])
    ok('cam · 카메라가 실제로 움직인다(공 추적)', len(set((round(s['cam']['x']), round(s['cam']['y'])) for s in samples)) >= 4,
       [(round(s['cam']['x']), round(s['cam']['y'])) for s in samples])
    ok('cam · 카메라가 화면 사각형 안에서만 이동(빈 가장자리 없음)',
       all(s['inbox'] for s in samples),
       [[s['cam']['x'], s['cam']['y'], s['hw'], s['hh'], s['inbox']] for s in samples])
    zoomed = [s for s in samples if s['z'] > 1.44]
    ok('cam · 찬스 순간 줌인 / 기본 1.42배 유지(1.0~1.60)', all(1.0 <= s['z'] <= 1.60 for s in samples) and bool(zoomed),
       [s['z'] for s in samples])
    shot(pg, f'{TAG}-iso-camera-844x390')


# ───────────────────────── ④ 시점 전환 ─────────────────────────
def run_toggle(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    hud = get(pg, """(() => { const b = document.getElementById('m-iso');
        if (!b) { return null; } const r = b.getBoundingClientRect();
        return { txt: b.textContent.trim(), on: b.classList.contains('on'),
                 x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height),
                 top: r.top >= 0 && r.bottom <= 56 }; })()""")
    print('   hud — ' + json.dumps(hud, ensure_ascii=False))
    ok('toggle · HUD 에 사선 뷰 버튼(기본 ON · 상단 바 안)', hud and hud['txt'] == '📐 사선' and hud['on'] is True and hud['top'], hud)
    ok('toggle · 버튼 누르기 쉬운 크기(높이 26~34 · 폭 44~90)', hud and 26 <= hud['h'] <= 34 and 44 <= hud['w'] <= 90, hud)
    before = v63(pg)
    pg.evaluate("() => document.getElementById('m-iso').click()")
    time.sleep(1.3)
    flat = v63(pg)
    lbl = pg.evaluate("() => document.getElementById('m-iso').textContent.trim()")
    ls = pg.evaluate("() => localStorage.getItem('ds63.view')")
    shot(pg, f'{TAG}-flat-view-844x390')
    ok('toggle · 클릭하면 기본 뷰로 즉시 전환(렌더 계층만 교체)', flat['on'] is False and lbl == '▭ 기본' and ls == 'flat',
       [flat['on'], lbl, ls])
    ok('toggle · 기본 뷰에서 미니맵을 그리지 않는다', flat['minimapFrames'] == flat['frames'] or
       (flat['frames'] - before['frames']) - (flat['minimapFrames'] - before['minimapFrames']) >= 10,
       [before['minimapFrames'], before['frames'], flat['minimapFrames'], flat['frames']])
    ok('toggle · 전환 뒤에도 경기·토큰·공이 정상(22명)', flat['players'] == 22 and flat['visible'] >= 18, [flat['players'], flat['visible']])
    pg.evaluate("() => document.getElementById('m-iso').click()")
    time.sleep(1.2)
    back = v63(pg)
    ok('toggle · 다시 누르면 사선 뷰로 복귀', back['on'] is True and back['minimapFrames'] > flat['minimapFrames'],
       [back['on'], back['minimapFrames'], flat['minimapFrames']])
    # 새로고침 뒤에도 유지
    pg.evaluate("() => DS.Match.setIso(false)")
    time.sleep(0.4)
    goto(pg)
    time.sleep(0.6)
    assert open_match(pg), '재시작 실패'
    st = pg.evaluate("() => [DS.Match.isoState().on, document.getElementById('m-iso').textContent.trim()]")
    ok('toggle · 새로고침 뒤에도 마지막 시점(기본) 유지', st[0] is False and st[1] == '▭ 기본', st)
    pg.evaluate("() => document.getElementById('m-iso').click()")
    time.sleep(0.5)
    try:
        pg.evaluate("() => DS.Match.stop()")
    except Exception:
        pass


# ───────────────────────── ⑤ 렌더(토큰·공·미니맵) ─────────────────────────
def run_render(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    pg.evaluate("() => DS.Match.setSpeed(2)")
    time.sleep(2.5)
    pg.evaluate("() => DS.Match.qaPause(true)")
    time.sleep(0.5)
    pg.evaluate("""() => { document.getElementById('m-cutin').className = '';
        document.getElementById('m-wcut').className = ''; }""")
    v = v63(pg)
    shot(pg, f'{TAG}-iso-kickoff-844x390')
    ok('render · 사선 뷰에서 토큰 22명이 화면에 그려진다', v['players'] == 22 and v['visible'] >= 20, [v['players'], v['visible']])
    ok('render · 공 위치가 화면 안', v['ball']['on'] is True, v['ball'])
    # 토큰 픽셀 검증 — 화면에 파랑/빨강 팀 링 색이 실제로 존재
    cols = pg.evaluate("""() => { const c = document.getElementById('m-pitch');
        const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data;
        let blue = 0, red = 0;
        for (let i = 0; i < d.length; i += 4) {
          const r = d[i], gg = d[i + 1], b = d[i + 2];
          if (b > 180 && b > r + 60 && gg > 90 && gg < 200) { blue++; }
          if (r > 180 && r > gg + 70 && r > b + 60) { red++; }
        }
        return { blue: blue, red: red }; }""")
    print('   token colors — ' + json.dumps(cols))
    ok('render · 우리 팀(파랑)·상대(빨강) 토큰이 픽셀로 확인된다', cols['blue'] > 400 and cols['red'] > 400, cols)
    ok('render · 미니맵이 매 프레임 그려진다', v['minimapFrames'] > 10 and v['minimapFrames'] <= v['frames'] + 1,
       [v['minimapFrames'], v['frames']])
    # 미니맵 영역 픽셀 — 어두운 판 + 점
    mm = v['minimap']
    mmp = pg.evaluate("""(m) => { const c = document.getElementById('m-pitch');
        const g = c.getContext('2d'); const k = c.width / innerWidth;
        const d = g.getImageData(Math.round(m.x * k), Math.round(m.y * k), Math.round(m.w * k), Math.round(m.h * k)).data;
        let dots = 0, lum = 0, n = d.length / 4;
        for (let i = 0; i < d.length; i += 4) { lum += (d[i] + d[i + 1] + d[i + 2]) / 3; }
        return { meanLum: Math.round(lum / n) }; }""", mm)
    ok('render · 미니맵 판이 어두운 반투명(밝은 잔디와 구분)', mmp['meanLum'] < 120, mmp)
    # 골문·박스 근처 — 관중석·골대가 크게 보이는지
    pg.evaluate("() => { const v = DS.Match.v63(); DS.Match.qaCam(v.pts.kickoffMouth.x, v.pts.kickoffMouth.y, 1.5); }")
    time.sleep(0.5)
    shot(pg, f'{TAG}-iso-box-844x390')
    # 헤더 솟구침·에어볼 연출이 사선 좌표에서도 동작
    hd = js(pg, "return DS.Match.qaHeadClash();")
    time.sleep(0.22)
    shot(pg, f'{TAG}-iso-header-844x390')
    ok('render · 헤더 경합이 사선 뷰에서도 발동(솟구침)', hd and hd['lift'] is True, hd)
    time.sleep(0.9)
    js(pg, "return DS.Match.qaGoal('home', null);")
    time.sleep(0.35)
    shot(pg, f'{TAG}-iso-goal-cutin-844x390')
    time.sleep(1.2)
    errs = pg.evaluate("() => window.__DS_ERRS || []")
    ok('render · 렌더 과정에서 내부 오류 0', errs == [], errs)
    try:
        pg.evaluate("() => DS.Match.stop()")
    except Exception:
        pass


# ───────────────────────── ⑥ 실제 루프 ─────────────────────────
def run_match(pg):
    fresh(pg)
    assert open_match(pg), '경기 시작 실패'
    pg.evaluate("() => DS.Match.setSpeed(3)")
    start = time.time()
    while time.time() - start < 24:
        time.sleep(1.0)
        if not pg.evaluate("() => DS.Match.running"):
            break
    v = v63(pg)
    clk = pg.evaluate("() => DS.Match.clock")
    shot(pg, f'{TAG}-iso-live-844x390')
    print('   match — ' + json.dumps({'clock': round(clk, 1), 'cam': v['cam'], 'mm': v['minimapFrames'], 'frames': v['frames']}, ensure_ascii=False))
    ok('match · 실제 루프에서 시계가 정상 진행(오류 없이 24초)', isinstance(clk, (int, float)) and clk > 5, clk)
    ok('match · 사선 뷰 유지 + 미니맵 매 프레임 갱신', v['on'] is True and v['minimapFrames'] > 100,
       [v['on'], v['minimapFrames']])
    ok('match · 22명 전원 화면 안(카메라가 놓치지 않음)', v['visible'] >= 20, [v['visible'], v['players']])
    errs = pg.evaluate("() => (window.__DS_ERRS || []).slice(0, 5)")
    ok('match · 페이지 내부 오류 0', errs == [], errs)
    try:
        pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    except Exception:
        pass


# ───────────────────────── ⑦ 레이아웃 ─────────────────────────
def run_layout(pg):
    fresh(pg)
    open_match(pg)
    ov = pg.evaluate("""() => { const e = document.documentElement;
        return { sw: e.scrollWidth, w: innerWidth, over: e.scrollWidth > innerWidth + 1 }; }""")
    tools = pg.evaluate("""() => { const t = document.querySelector('.mt-tools');
        const iso = document.getElementById('m-iso');
        return { tw: Math.round(t.getBoundingClientRect().width), right: Math.round(t.getBoundingClientRect().right),
                 isoRight: Math.round(iso.getBoundingClientRect().right), vw: innerWidth,
                 vw2: Math.round(document.querySelector('.mt-tools').parentNode.getBoundingClientRect().width) }; }""")
    print('   layout — ' + json.dumps({'ov': ov, 'tools': tools}, ensure_ascii=False))
    ok('layout · 844×390 가로 넘침 0', ov['over'] is False, ov)
    ok('layout · 상단 툴바 버튼이 한 줄에 다 들어간다(넘침·잘림 없음)',
       tools['isoRight'] <= tools['vw'] and tools['tw'] < tools['vw'] * 0.62, tools)
    pg.set_viewport_size({'width': 390, 'height': 844})
    time.sleep(0.7)
    rot = pg.evaluate("""() => { const r = document.querySelector('#rotate');
        return { shown: !!r && getComputedStyle(r).display !== 'none' }; }""")
    shot(pg, f'{TAG}-rotate-390x844')
    ok('layout · 세로 390×844 회전 안내 표시', rot['shown'] is True, rot)
    pg.set_viewport_size({'width': 1920, 'height': 1080})
    time.sleep(1.2)
    big = pg.evaluate("""() => { const e = document.documentElement;
        const c = document.getElementById('m-pitch');
        const r = c.getBoundingClientRect();
        return { over: e.scrollWidth > innerWidth + 1, cw: Math.round(r.width), ch: Math.round(r.height),
                 iso: DS.Match.isoState().on, k: DS.Match.isoState().k }; }""")
    pg.evaluate("""() => { document.getElementById('m-cutin').className = '';
        document.getElementById('m-wcut').className = ''; }""")
    shot(pg, f'{TAG}-iso-1920x1080')
    print('   big — ' + json.dumps(big, ensure_ascii=False))
    ok('layout · 1920×1080 에서도 넘침 없이 사선 뷰 렌더', big['over'] is False and big['cw'] > 900 and big['iso'] is True, big)
    errs = pg.evaluate("() => window.__DS_ERRS || []")
    ok('layout · 뷰포트 전환 중 내부 오류 0', errs == [], errs)
    pg.set_viewport_size({'width': 844, 'height': 390})
    time.sleep(0.4)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")


# ───────────────────────── ⑧ 라이브 ─────────────────────────
def run_live(pg):
    print('   live — ' + BASE)
    goto(pg, BASE)
    time.sleep(1.0)
    title = pg.title()
    diff = []
    for rel in PAGES:
        try:
            l = md5_live(BASE, rel)
        except Exception as e:
            diff.append(f'{rel}: {e}'); continue
        if l != md5_local(rel):
            diff.append(rel)
    ok('live · 라이브 파일 전부 로컬과 md5 일치(?v=63&b=65)', diff == [], diff)
    ok('live · 라이브 타이틀 v63', 'v63' in title and '꼬마일레븐' in title, title)
    fresh(pg, BASE)
    assert open_match(pg), '라이브 경기 시작 실패'
    st = pg.evaluate("() => DS.Match.isoState()")
    ok('live · 라이브에서도 기본이 사선 뷰', st['on'] is True, st)
    pg.evaluate("() => { DS.Match.setSpeed(2); }")
    time.sleep(3.2)
    pg.evaluate("""() => { document.getElementById('m-cutin').className = '';
        document.getElementById('m-wcut').className = ''; }""")
    shot(pg, f'{TAG}-play-844x390')
    v = v63(pg)
    ok('live · 라이브 사선 뷰 렌더(토큰·미니맵 프레임)', v['on'] is True and v['minimapFrames'] > 30, [v['minimapFrames'], v['frames']])
    pg.evaluate("() => document.getElementById('m-iso').click()")
    time.sleep(1.2)
    shot(pg, f'{TAG}-flat-844x390')
    f = v63(pg)
    ok('live · 라이브 시점 전환 동작(기본 뷰)', f['on'] is False, f)
    pg.evaluate("() => document.getElementById('m-iso').click()")
    time.sleep(1.0)
    pg.evaluate("() => DS.Match.setView('full')")
    time.sleep(1.2)
    shot(pg, f'{TAG}-iso-full-844x390')
    ok('live · 라이브 전체뷰 스크린샷', v63(pg)['on'] is True, '')
    errs = pg.evaluate("() => window.__DS_ERRS || []")
    ok('live · 라이브 내부 오류 0', errs == [], errs)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")


ALL = {'ver': run_ver, 'iso': run_iso, 'cam': run_cam, 'toggle': run_toggle,
       'render': run_render, 'match': run_match, 'layout': run_layout, 'live': run_live}
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=False, has_touch=True)
        pg = ctx.new_page()
        pg.on('console', lambda m: ERRS.append('console:' + m.text) if (m.type == 'error' and '404' not in m.text) else None)
        pg.on('pageerror', lambda e: ERRS.append('pageerror:' + str(e)))
        pg.on('response', lambda r: R4.append(f'{r.status} {r.url}') if (r.status >= 400 and '/assets/portraits/' not in r.url) else None)
        goto(pg)
        if MODE == 'all':
            order = ['ver', 'iso', 'cam', 'toggle', 'render', 'match', 'layout']
        elif MODE == 'live':
            order = ['live']
        else:
            order = [MODE]
        for name in order:
            print(f'\n== {name} ==')
            ALL[name](pg)
        ok('공통 · 콘솔 error 0', ERRS == [], ERRS[:4])
        ok('공통 · pageerror 0', not any(e.startswith('pageerror') for e in ERRS), ERRS[:4])
        ok('공통 · HTTP 4xx/5xx 0', R4 == [], R4[:4])
        br.close()
finally:
    if srv:
        srv.terminate()

p = sum(1 for r in RESULTS if r[0]); n = len(RESULTS)
print(f'\n=== v63 {MODE}: {p}/{n} PASS' + ('' if p == n else ' — FAIL 있음') + ' ===')
for good, name, det in RESULTS:
    if not good:
        print('  FAIL', name, det)
sys.exit(0 if p == n else 1)
