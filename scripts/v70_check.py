#!/usr/bin/env python3
"""v70 검증 — 초대형 피치 중계뷰 · 공 중심 2축 카메라 트래킹 · 회귀 · 레이아웃 · 라이브.

  ROOT=/workspace/ds-v70 python3 scripts/v70_check.py preview/v70 all
  ROOT=/workspace/ds-v70 python3 scripts/v70_check.py preview/v70 [ver|view|cam|wire|iso|balance|regress|ui|live]
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=70&b=73 python3 scripts/v70_check.py preview/v70-live live

각 모드는 PASS/FAIL 을 출력하고 마지막에 합계를 낸다.
"""
import hashlib, json, os, re, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v70')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', str(8500 + (os.getpid() % 300))))
B, BB = '70', '73'
LOCAL = f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}'
URL = os.environ.get('URL') or LOCAL
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
OUT = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else 'preview/v70')
os.makedirs(OUT, exist_ok=True)

RES = []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, extra))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  ' + str(extra)) if extra else ''))


def md5local(path):
    return hashlib.md5(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()


BUILD_JS = r"""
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

SEED_JS = r"""
(seed) => { let a = seed | 0;
  Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return true; }
"""

RUN_JS = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  if (M.qaV69) { M.qaV69(a.on); }
  if (a.mode === 'red' && M.qaRed) { M.qaRed(a.side, a.min); }
  const r = M.qaSim();
  if (!r) { return null; }
  r.v69 = M.v69 ? M.v69() : null;
  r.v67 = M.v67 ? M.v67() : null;
  r.v66 = M.v66 ? M.v66() : null;
  return r;
}
"""


START_JS = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.speed = 3;
  if (M.qaV69) { M.qaV69(1); }
  return { running: M.running, view: M.viewState() };
}
"""


def start_srv():
    return subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def enter_match(pg):
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
      const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
      DS.game.save(); DS.game.renderAll(); try { DS.Match.setCutin(false); } catch (e) {}
      try { DS.game.closeModal(); } catch (e) {}
      if (DS.game.setTab) { DS.game.setTab('home'); } }""")
    pg.wait_for_timeout(500)
    pg.click('#screen-home [data-act="kickoff"]')
    pg.wait_for_timeout(1700)


def start_match(pg, seed, hform='4-4-2', htac='balanced', hovr=62, aovr=62,
                aform='4-4-2', atac='balanced'):
    pg.evaluate(BUILD_JS, {'hform': hform, 'htac': htac, 'aform': aform, 'atac': atac, 'hovr': hovr, 'aovr': aovr})
    pg.evaluate(SEED_JS, seed)
    return pg.evaluate(START_JS, {})


def run_match(pg, seed, hform='4-4-2', htac='balanced', hovr=62, aovr=62,
              aform='4-4-2', atac='balanced', mode='base', on=1, side='home', rm=25):
    pg.evaluate(BUILD_JS, {'hform': hform, 'htac': htac, 'aform': aform, 'atac': atac, 'hovr': hovr, 'aovr': aovr})
    pg.evaluate(SEED_JS, seed)
    return pg.evaluate(RUN_JS, {'mode': mode, 'side': side, 'min': rm, 'on': on})


# ─────────────────────────  geometry (화면 잔디 점유율)  ─────────────────────────
def poly_area(p):
    if len(p) < 3:
        return 0.0
    a = 0.0
    for i in range(len(p)):
        x1, y1 = p[i]
        x2, y2 = p[(i + 1) % len(p)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0


def clip_rect(poly, x0, y0, x1, y1):
    def clip_edge(pts, inside, inter):
        out = []
        n = len(pts)
        for i in range(n):
            cur, prev = pts[i], pts[i - 1]
            ci, pi = inside(cur), inside(prev)
            if ci:
                if not pi:
                    out.append(inter(prev, cur))
                out.append(cur)
            elif pi:
                out.append(inter(prev, cur))
        return out

    def ix(xv):
        def f(p, q):
            t = (xv - p[0]) / (q[0] - p[0]) if q[0] != p[0] else 0
            return (xv, p[1] + (q[1] - p[1]) * t)
        return f

    def iy(yv):
        def f(p, q):
            t = (yv - p[1]) / (q[1] - p[1]) if q[1] != p[1] else 0
            return (p[0] + (q[0] - p[0]) * t, yv)
        return f

    p = poly
    p = clip_edge(p, lambda q: q[0] >= x0, ix(x0))
    if not p:
        return []
    p = clip_edge(p, lambda q: q[0] <= x1, ix(x1))
    if not p:
        return []
    p = clip_edge(p, lambda q: q[1] >= y0, iy(y0))
    if not p:
        return []
    p = clip_edge(p, lambda q: q[1] <= y1, iy(y1))
    return p


def coverage(info):
    pts = info['pts']
    quad = [(pts['cornerTL']['x'], pts['cornerTL']['y']), (pts['cornerTR']['x'], pts['cornerTR']['y']),
            (pts['cornerBR']['x'], pts['cornerBR']['y']), (pts['cornerBL']['x'], pts['cornerBL']['y'])]
    z = info['cam']['z']
    W, H = info['canvas']['w'], info['canvas']['h']
    x0, y0 = info['cam']['x'] - W / (2 * z), info['cam']['y'] - H / (2 * z)
    inter = clip_rect(quad, x0, y0, x0 + W / z, y0 + H / z)
    return poly_area(inter) / ((W / z) * (H / z))


def ball_visible(info):
    z = info['cam']['z']
    W, H = info['canvas']['w'], info['canvas']['h']
    bx, by = info['ball']['x'], info['ball']['y']
    return abs(bx - info['cam']['x']) <= W / (2 * z) and abs(by - info['cam']['y']) <= H / (2 * z)


# ─────────────────────────  static  ─────────────────────────
def check_ver():
    idx = open(os.path.join(ROOT, 'index.html')).read()
    man = open(os.path.join(ROOT, 'manifest.webmanifest')).read()
    sw = open(os.path.join(ROOT, 'sw.js')).read()
    css = open(os.path.join(ROOT, 'css/style.css')).read()
    ho = open(os.path.join(ROOT, 'HANDOFF.md')).read()
    rd = open(os.path.join(ROOT, 'README.md')).read()
    chk(idx.count('?v=70&b=73') >= 9, 'ver: index.html ?v=70&b=73 (9곳 이상)', idx.count('?v=70&b=73'))
    chk('꼬마일레븐 FC v70' in idx, 'ver: index.html 타이틀 v70')
    chk('?v=70' in man and 'v70' in man, 'ver: manifest v70')
    chk("dot-soccer-v70-20261202" in sw, 'ver: sw 캐시 v70')
    chk('v70' in css[:400], 'ver: css 헤더 v70')
    chk('v70' in ho[:3000], 'ver: HANDOFF 기준 v70')
    chk('v70' in rd[:3000], 'ver: README v70')
    chk('?v=69&b=72' not in idx, 'ver: index v69 잔재 0')


# ─────────────────────────  v70 ① 카메라·토큰 상수  ─────────────────────────
def check_view(pg):
    v = pg.evaluate("() => ({ view: DS.Match.viewState(), iso: DS.Match.isoState() })")
    view, iso = v['view'], v['iso']
    chk(abs(view['zoomBase'] - 2.60) < 0.001, 'view: 중계뷰 기본 줌 2.60', view['zoomBase'])
    chk(2.70 <= view['zoomChance'] <= 2.95, 'view: 찬스 줌 2.70~2.95', view['zoomChance'])
    chk(2.45 <= view['zoom'] <= 2.80, 'view: 현재 줌이 초대형 범위', view['zoom'])
    chk(abs(view['tokenScale'] - 0.30) < 0.001, 'view: 토큰 배율 0.30', view['tokenScale'])
    chk(view['zoomFull'] == 1.0, 'view: 전체뷰 줌 1.0', view['zoomFull'])
    chk(view['layerPL'] >= 2.0, 'view: 정적 레이어 고해상(PL ≥ 2.0)', view['layerPL'])
    chk(view['ballR'] <= 2.2, 'view: 공 반지름 축소', view['ballR'])
    chk(abs(view['panK'] - 1.12) < 0.001, 'view: 카메라 패닝 클램프 1.12(마름모)', view['panK'])
    chk(iso['on'] is True, 'view: 기본 진입 = 사선 뷰')
    chk(view['viewW'] < 260 and view['viewH'] < 140, 'view: 한 화면에 피치 1/3~1/2만', f"{view['viewW']:.0f}x{view['viewH']:.0f}")
    # 토큰 화면 지름 = tokenScale × SPR_H 기반 → 화면 px
    dia = pg.evaluate("() => { const v = DS.Match.viewState(); return 2 * 12.04 * v.tokenScale * v.zoom; }")
    chk(16 <= dia <= 22, 'view: 화면상 선수 지름 16~22px', round(dia, 1))
    # 화면 두께 유지용 배율
    chk(0.55 <= view['uiK'] <= 0.70, 'view: UI 배율(uiK) 0.55~0.70', view['uiK'])
    # CSS/JS 에 토큰·줌 상수가 실제로 반영
    m = open(os.path.join(ROOT, 'js/match.js')).read()
    chk('var CAM_Z0 = 2.60' in m, 'view: match.js CAM_Z0 2.60')
    chk('TOKEN_SCALE_BROADCAST = 0.30' in m, 'view: match.js TOKEN_SCALE 0.30')


# ─────────────────────────  v70 ② 공 중심 2축 트래킹  ─────────────────────────
def check_cam(pg):
    st = start_match(pg, 9101)
    chk(st['running'] is True, 'cam: 경기 시작', st['running'])
    xs, ys, cov, vis, frames = [], [], [], [], 0
    for i in range(90):
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 1.0 })")
        info = pg.evaluate("() => { const i = DS.Match.v63(); i.ball3 = DS.Match.qaInfo().ball; i.view = DS.Match.viewState(); i.phase = DS.Match.qaInfo().phase; i.min = DS.Match.qaInfo().min; return i; }")
        if not info or info.get('cam') is None:
            continue
        xs.append(info['cam']['x']); ys.append(info['cam']['y'])
        cov.append(coverage(info)); vis.append(ball_visible(info))
        frames += 1
        if info.get('phase') == 'ended':
            break
    chk(frames >= 60, 'cam: 표본 ≥ 60프레임', frames)
    chk(len(xs) > 0, 'cam: 캠 상태 수집')
    spanx, spany = max(xs) - min(xs), max(ys) - min(ys)
    chk(spanx >= 25, 'cam: 좌우(x) 패닝이 실제로 움직인다', f'{spanx:.1f}px')
    chk(spany >= 20, 'cam: 상하(y) 패닝이 실제로 움직인다', f'{spany:.1f}px')
    chk(all(vis), 'cam: 공이 항상 화면 안(90프레임)', f'{sum(vis)}/{len(vis)}')
    avg = sum(cov) / len(cov)
    mn = min(cov)
    chk(avg >= 0.72, 'cam: 화면 잔디 점유율 평균 ≥ 72%', f'{avg*100:.1f}%')
    chk(mn >= 0.42, 'cam: 최저 순간에도 잔디 ≥ 42%', f'{mn*100:.1f}%')
    # 클램프 — 카메라가 다이아몬드 밖으로 나가지 않는다
    iso = pg.evaluate("() => DS.Match.isoState()")
    info = pg.evaluate("() => DS.Match.v63()")
    cx, cy = info['canvas']['w'] / 2, info['canvas']['h'] / 2
    z = info['cam']['z']
    ax = max(6, (info['extW'] * iso['k'] / 2 - info['canvas']['w'] / (2 * z)) * 1.12)
    ay = max(6, (info['extH'] * iso['k'] / 2 - info['canvas']['h'] / (2 * z)) * 1.12)
    t = abs(info['cam']['x'] - cx) / ax + abs(info['cam']['y'] - cy) / ay
    chk(t <= 1.30, 'cam: 마름모 클램프(피치 안 + 공 가시 보정)', f'{t:.2f}')
    pg.evaluate("() => DS.Match.qaBallTo(50, 60)")
    info = pg.evaluate("() => DS.Match.v63()")
    t2 = abs(info['cam']['x'] - cx) / ax + abs(info['cam']['y'] - cy) / ay
    chk(t2 <= 1.02, 'cam: 공이 중앙일 때 카메라도 피치 안', f'{t2:.2f}')
    # 공을 코너로 강제 이동시켜도 화면 안 + 잔디 점유율 유지
    for (wx, wy, tag) in ((3, 3, '코너TL'), (97, 117, '코너BR'), (50, 1, '골문앞'), (2, 60, '좌터치')):
        res = pg.evaluate("""(p) => { const M = DS.Match;
            if (!M.qaBallTo) { return null; }
            M.qaBallTo(p[0], p[1]); M.qaCam(null, null, null);
            const i = M.v63(); return { cam: i.cam, ball: i.ball }; }""", [wx, wy])
        if not res:
            continue
        info = pg.evaluate("() => DS.Match.v63()")
        chk(ball_visible(info), f'cam: 공을 {tag}로 몰아도 화면 안', info['ball'])
        chk(coverage(info) >= 0.38, f'cam: {tag}에서도 잔디 ≥ 38%', f'{coverage(info)*100:.0f}%')


# ─────────────────────────  v70 ③ 전체 뷰 토글  ─────────────────────────
def check_wire(pg):
    start_match(pg, 9201)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 6 })")
    before = pg.evaluate("() => DS.Match.viewState()")
    pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
    time.sleep(0.9)
    full = pg.evaluate("() => DS.Match.viewState()")
    info = pg.evaluate("() => DS.Match.v63()")
    chk(before['mode'] == 'broadcast' and full['mode'] == 'full', 'wire: [전체] 버튼 → 전체뷰', full['mode'])
    chk(abs(full['zoom'] - 1.0) < 0.01, 'wire: 전체뷰 줌 1.0', full['zoom'])
    chk(abs(full['tokenScale'] - 0.66) < 0.001, 'wire: 전체뷰 토큰 0.66', full['tokenScale'])
    chk(info['span']['x'] > 380 and info['span']['y'] > 300, 'wire: 전체뷰에 22명·피치 전체가 보인다',
        info['span'])
    chk(0.25 <= coverage(info) <= 0.45, 'wire: 전체뷰 잔디 점유율(피치+관중석)', f'{coverage(info)*100:.0f}%')
    pg.screenshot(path=f'{OUT}/v70-nav-full.png')
    pg.evaluate("() => { const b = document.getElementById('m-view'); if (b) { b.click(); } }")
    time.sleep(0.9)
    back = pg.evaluate("() => DS.Match.viewState()")
    chk(back['mode'] == 'broadcast' and 2.45 <= back['zoom'] <= 2.95, 'wire: [중계] 복귀 줌 2.45~2.95', back['zoom'])
    chk(back['tokenScale'] < 0.35, 'wire: 복귀 시 토큰 0.30', back['tokenScale'])


# ─────────────────────────  v70 ④ 사선 ↔ 기본 (초대형 피치 양쪽)  ─────────────────────────
def check_iso(pg):
    start_match(pg, 9301)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 8 })")
    pg.evaluate("() => { const b = document.getElementById('m-iso'); if (b) { b.click(); } }")
    time.sleep(1.0)
    flat = pg.evaluate("() => ({ iso: DS.Match.isoState(), view: DS.Match.viewState() })")
    info = pg.evaluate("() => DS.Match.v63()")
    chk(flat['iso']['on'] is False, 'iso: [기본] 뷰 전환', flat['iso']['mode'])
    chk(flat['view']['zoom'] >= 2.4, 'iso: 기본 뷰도 초대형 줌 유지', flat['view']['zoom'])
    chk(coverage(info) >= 0.75, 'iso: 기본 뷰 잔디 점유율 ≥ 75%', f'{coverage(info)*100:.0f}%')
    chk(ball_visible(info), 'iso: 기본 뷰에서도 공이 화면 안', info['ball'])
    pg.screenshot(path=f'{OUT}/v70-nav-flat.png')
    xs = []
    for i in range(12):
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 1 })")
        info = pg.evaluate("() => DS.Match.v63()")
        if info and info.get('cam'):
            xs.append((info['cam']['x'], info['cam']['y']))
    chk(len(xs) > 4 and (max(a for a, b2 in xs) - min(a for a, b2 in xs)) > 20,
        'iso: 기본 뷰에서도 좌우 패닝', f"{max(a for a,b2 in xs) - min(a for a,b2 in xs):.0f}px")
    pg.evaluate("() => { const b = document.getElementById('m-iso'); if (b) { b.click(); } }")
    time.sleep(0.9)
    back = pg.evaluate("() => DS.Match.isoState()")
    chk(back['on'] is True, 'iso: 사선 뷰 복귀')


# ─────────────────────────  밸런스 · 회귀  ─────────────────────────
def check_balance(pg):
    sets = []
    for base in (7100, 7700, 8300):
        gs = [run_match(pg, base + i, mode='base', on=1) for i in range(12)]
        sets.append(gs)
        g1 = sum(g['home'] + g['away'] for g in gs) / len(gs)
        z1 = sum(1 for g in gs if g['home'] == 0 and g['away'] == 0)
        print(f'   set {base}: {g1:.2f}골 · 0:0 {z1}/12')
    gs = [g for s2 in sets for g in s2]
    goals = sum(g['home'] + g['away'] for g in gs) / len(gs)
    zz = sum(1 for g in gs if g['home'] == 0 and g['away'] == 0) / len(gs) * 100
    shots = sum(g['shots']['home'] + g['shots']['away'] for g in gs) / len(gs)
    xg = sum(g['xg']['home'] + g['xg']['away'] for g in gs) / len(gs)
    chk(1.7 <= goals <= 2.4, 'balance: 62v62 36경기 평균 골(v69 2.08 대역)', f'{goals:.2f}')
    chk(zz <= 25, 'balance: 0:0 비율', f'{zz:.0f}%')
    chk(7 <= shots <= 16, 'balance: 슈팅 합계', f'{shots:.1f}')
    chk(1.2 <= xg <= 3.0, 'balance: xG 합계', f'{xg:.2f}')


def check_regress(pg):
    g = run_match(pg, 8101, mode='base', on=1)
    v67 = g['v67']
    chk(v67['blkMax']['home'] <= 50.6 and v67['blkMax']['away'] <= 50.6, 'regress: v67 블록 깊이 상한(≤50.5)',
        v67['blkMax'])
    chk((v67['lineYP90']['home'] or 0) <= 50.6 and (v67['lineYP90']['away'] or 0) <= 50.6,
        'regress: v67 수비라인 p90 상한', v67['lineYP90'])
    chk(v67['nearPairPct'] is not None and v67['nearPairPct'] <= 0.6, 'regress: v67 붙은 쌍 0.6% 이하',
        v67['nearPairPct'])
    chk(v67['sepK'] >= 2.0, 'regress: SEP_K 유지', v67['sepK'])
    chk(g['v66']['crossShot'] == 0, 'regress: v66 크로스 존 발 슛 0', g['v66']['crossShot'])
    chk(g['clock'] >= 89, 'regress: 90분 완주', f"{g['clock']}분")
    chk(g['steps'] > 5000, 'regress: 시뮬 스텝', g['steps'])
    # v69 10v11 한 경기 — 퇴장 엔진이 살아 있는지
    r = run_match(pg, 5301, mode='red', on=1)
    chk(r['v69']['red']['home'], 'regress: v69 퇴장 이벤트 기록', bool(r['v69']['red']['home']))
    chk(r['v69']['poss']['home'] + r['v69']['poss']['away'] > 0, 'regress: v69 점유 계측', r['v69']['poss'])


# ─────────────────────────  UI / layout  ─────────────────────────
def check_ui(pg):
    def overflow():
        return pg.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    for (w, h, tag) in ((844, 390, '844x390'), (844, 360, '844x360'), (915, 412, '915x412')):
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_timeout(500)
        pg.evaluate("() => DS.game.setTab('home')")
        pg.wait_for_timeout(350)
        chk(overflow() <= 0, f'ui: 로비 가로 넘침 0 ({tag})', overflow())
        pg.screenshot(path=f'{OUT}/v70-home-{tag}.png')
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.wait_for_timeout(400)
    chk(pg.evaluate("() => { const r = document.getElementById('rotate'); return r ? getComputedStyle(r).display !== 'none' : false; }"),
        'ui: 세로 회전 안내')
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(400)
    enter_match(pg)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 12 })")
    chk(overflow() <= 0, 'ui: 경기 화면 가로 넘침 0', overflow())
    for (w, h, tag) in ((844, 390, '844x390'), (915, 412, '915x412')):
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_timeout(600)
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 0.6 })")
        chk(overflow() <= 0, f'ui: 경기 화면 넘침 0 ({tag})', overflow())
        hide = """() => { try { DS.game.closeModal(); } catch (e) {}
          ['m-overlay','m-cutin','m-wcut','m-banner','m-tip'].forEach(function (id) {
            const e = document.getElementById(id); if (e) { e.style.display = 'none'; } });
          DS.Match.qaPause(true); }"""
        pg.evaluate(hide)
        time.sleep(0.5)
        pg.screenshot(path=f'{OUT}/v70-match-{tag}.png')
        chk(True, f'ui: 스크린샷 v70-match-{tag}')
        pg.evaluate("() => DS.Match.qaPause(false)")
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.wait_for_timeout(400)


def check_live(pg):
    files = ['index.html', 'js/data.js', 'js/pvp.js', 'js/match.js', 'js/bgm.js', 'js/game.js', 'css/style.css', 'sw.js']
    import urllib.request
    ok = 0
    for f in files:
        r = urllib.request.urlopen('https://hojin8811-dev.github.io/Dot-soccer/' + f +
                                   '?cb=' + str(int(time.time())), timeout=30).read()
        same = hashlib.md5(r).hexdigest() == md5local(f)
        ok += 1 if same else 0
        if not same:
            print('   md5 mismatch', f)
    chk(ok == len(files), 'live: 자산 md5 일치', f'{ok}/{len(files)}')
    chk('v70' in pg.title(), 'live: 타이틀 v70', pg.title())
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
      const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }""")
    pg.click('#screen-home [data-act="kickoff"]')
    pg.wait_for_timeout(1800)
    v = pg.evaluate("() => DS.Match.viewState()")
    chk(abs(v['zoomBase'] - 2.60) < 0.001 and abs(v['tokenScale'] - 0.30) < 0.001, 'live: 라이브 줌 2.60 · 토큰 0.30', v)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 100 })")
    res = pg.evaluate("""() => { const M = DS.Match; return { min: M.qaInfo().min, score: [M.homeScore, M.awayScore],
        phase: M.phase, v69: M.v69 ? { active: M.v69().active } : null }; }""")
    chk(res['phase'] == 'ended' or res['min'] >= 89, 'live: 90분 완주', res)
    errs = pg.evaluate("() => (window.__DS_ERRS || [])")
    chk(len(errs) == 0, 'live: 콘솔 에러 0', errs[:3])
    pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {}
      ['m-overlay','m-cutin','m-wcut','m-banner','m-tip'].forEach(function (id) {
        const e = document.getElementById(id); if (e) { e.style.display = 'none'; } });
      DS.Match.qaPause(true); }""")
    time.sleep(0.6)
    pg.screenshot(path=f'{OUT}/v70-live-match-844x390.png')
    pg.evaluate("() => DS.Match.qaPause(false)")


def main():
    if MODE == 'ver':
        check_ver()
        n = len(RES)
        ok = sum(1 for r in RES if r[0])
        print(f'\n== {ok}/{n} PASS ==')
        if ok < n:
            sys.exit(1)
        return
    if MODE == 'all':
        check_ver()
    srv = None
    if MODE not in ('ver',):
        srv = start_srv()
        time.sleep(1.2)
    errs = []
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME)
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
            pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
            pg.goto(URL, wait_until='networkidle')
            time.sleep(1.0)
            if MODE == 'live':
                check_live(pg)
            else:
                enter_match(pg)
            if MODE in ('all', 'view'):
                check_view(pg)
            if MODE in ('all', 'cam'):
                check_cam(pg)
            if MODE in ('all', 'wire'):
                check_wire(pg)
            if MODE in ('all', 'iso'):
                check_iso(pg)
            if MODE in ('all', 'balance'):
                check_balance(pg)
            if MODE in ('all', 'regress'):
                check_regress(pg)
            if MODE in ('all', 'ui'):
                pg.evaluate("() => { const M = DS.Match; if (M.running) { M.stop(); } }")
                pg.wait_for_timeout(400)
                check_ui(pg)
            if MODE in ('all', 'view', 'cam', 'wire', 'iso', 'regress', 'ui'):
                chk(len(errs) == 0, 'common: pageerror/console 0', errs[:3])
            br.close()
    finally:
        if srv:
            srv.terminate()
    n = len(RES)
    ok = sum(1 for r in RES if r[0])
    print(f'\n== {ok}/{n} PASS ==')
    fails = [r for r in RES if not r[0]]
    if fails:
        for r in fails:
            print('  FAIL', r[1], r[2])
        sys.exit(1)


main()
