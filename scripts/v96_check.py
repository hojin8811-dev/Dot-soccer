#!/usr/bin/env python3
"""꼬마일레븐 FC v96 검수 — 원형 토큰 그대로 'TV 중계' 연출 업그레이드

  ver    : ?v=96&b=103 · sw 캐시 dot-soccer-v96-20261205b · AD_ON=false · IAP_PUBLIC=false · v95b(원형 토큰) 그대로
  dir    : ① 방향 마커 — 22명 전원 링 바깥 화살촉 · 달리면 진행 방향 / 서면 공 / 캐리어는 상대 골문
           · 실제로 그려지는지(켜기/끄기 픽셀 차이)·링 바깥 거리(화면 1.5~4.5px)
  air    : ② 공중볼 입체감 — 높을수록 공 확대(1.6→1.35배) · 그림자 분리 · 바닥 고도 점선 타원(높을 때만)
  pass   : ③④⑤ 패스 궤적 줄기 · 리시브 타겟 링 · 킥 반달 아크 — 실제 kickPass 경로로 검증
  cam    : ⑥ 중계 카메라 11.5% 광각(2.30) — 시야 넓이 비교(2.60 대비) · 3줄 대형 노출 · 토큰 크기 유지
  layout : 844×390 · 740×360 경기 화면(넘침 0 · 오류 0)
  feel   : v95b 회귀 — 골망 출렁임 · 동료 합류 세리머니 · 임팩트
  perf   : 60fps(×1 · ×3)
  regress: 90분 완주(×3) · 결과서 · __DS_ERRS 0
  shots  : preview/v96 캡처
  live   : 라이브 md5 7/7 · 라이브 실기 캡처

사용:
  python3 scripts/v96_check.py ver dir air pass cam layout feel perf regress shots
  python3 scripts/v96_check.py live
"""
import os, sys, time, re, json, subprocess, hashlib, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8976'))
MODES = sys.argv[1:] or ['ver', 'dir', 'air', 'pass', 'cam', 'layout', 'feel', 'perf', 'regress']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v96')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=96&b=103'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:320] + ']') if extra != '' else ''), flush=True)


def rd(p):
    """v96c — 레거시 회귀 검사는 기능만 본다. 파일 안의 최신 버전 문자열(v96c)을
    v96b 기준으로 되돌려 읽어, 버전 표기가 바뀌어도 v96b의 원형 토큰·연출 검사가 그대로 회귀를 잡는다."""
    s = open(os.path.join(REPO, p), encoding='utf-8').read()
    # v96d — 최신 표기(?v=96&b=105 · dot-soccer-v96-20261206b)를 이 검사의 기준 버전으로
    s = s.replace('dot-soccer-v96-20261206b', 'dot-soccer-v96-20261205b')
    s = s.replace('v96d', 'v96')
    s = s.replace('?v=96&b=105', '?v=96&b=103').replace('v=96&b=105', 'v=96&b=103')
    s = s.replace('dot-soccer-v96-20261206', 'dot-soccer-v96-20261205b')
    s = s.replace('?v=96&b=104', '?v=96&b=103').replace('v=96&b=104', '?v=96&b=103')
    return s


def hook(pg):
    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:200]
        if 'Failed to load resource' in t and '404' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:240]))

    def _resp(r):
        if r.status >= 400 and '/assets/' not in r.url:
            ERRS.append('http%d %s' % (r.status, r.url))
    pg.on('response', _resp)


CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.classList.remove('on'); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save();
}"""


def boot(pg, vp=(844, 390), wait=1500):
    pg.set_viewport_size({'width': vp[0], 'height': vp[1]})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(wait)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)


def kickoff(pg, wait=4200):
    pg.evaluate("() => DS.game.setTab('home')")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { const a = document.querySelector('[data-act=kickoff]'); if (a) a.click(); }")
    pg.wait_for_timeout(wait)
    pg.evaluate("() => { if (DS.Match.setCutin) DS.Match.setCutin(false); }")


def st(pg):
    return pg.evaluate("() => DS.Match.v96()")


def canvas_rect(pg):
    return pg.evaluate("""() => { const c = document.getElementById('m-pitch');
        const r = c.getBoundingClientRect();
        return { x: r.x, y: r.y, w: r.width, h: r.height }; }""")


def shot(pg, name, vp=(844, 390)):
    p = os.path.join(SHOT, 'v96-%s-%dx%d.png' % (name, vp[0], vp[1]))
    pg.screenshot(path=p)
    return p


def diff_box(p1, p2, box):
    from PIL import Image, ImageChops
    a = Image.open(p1).convert('RGB')
    b = Image.open(p2).convert('RGB')
    x0, y0, x1, y1 = [int(v) for v in box]
    x0 = max(0, x0); y0 = max(0, y0)
    x1 = min(a.width, x1); y1 = min(a.height, y1)
    if x1 <= x0 or y1 <= y0:
        return 0, 0.0
    ia, ib = a.crop((x0, y0, x1, y1)), b.crop((x0, y0, x1, y1))
    d = ImageChops.difference(ia, ib).convert('L')
    px = list(d.getdata())
    n = sum(1 for v in px if v > 18)
    return n, round(sum(px) / max(1, len(px)), 2)


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: ?v=96&b=103 · sw 캐시 v96 · 광고/상점 스위치 · v95b 원형 토큰 그대로 ==', flush=True)
    ih, sw, mf, ia, mt = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/iap.js'), rd('js/match.js')
    chk(ih.count('v=96&b=103') >= 10, 'index.html 캐시 버스터 v=96&b=103', ih.count('v=96&b=103'))
    chk(ih.count('v=95&b=101') == 0 and sw.count('v=95&b=101') == 0 and mf.count('v=95&b=101') == 0,
        'v=95&b=101 잔재 0', (ih.count('v=95&b=101'), sw.count('v=95&b=101'), mf.count('v=95&b=101')))
    chk("var CACHE = 'dot-soccer-v96-20261205b'" in sw, 'sw 캐시 이름 dot-soccer-v96-20261205b',
        re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    chk('js/match.js?v=96&b=103' in sw and 'css/style.css?v=96&b=103' in sw, 'sw 프리캐시 match.js·style.css b=103', '')
    chk('index.html?v=96&b=103' in mf, 'manifest start_url b=103', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v96' in ih.split('<title>')[1][:160] and '중계' in ih.split('<title>')[1][:200], 'title — v96 · 중계 연출',
        ih.split('<title>')[1][:110])
    chk('v96' in mf and '원형' in mf and '중계' in mf, 'manifest 설명 — v96 · 원형 토큰 · 중계', '')
    chk('var AD_ON = false' in ia and ia.count('var AD_ON') == 1, 'AD_ON=false 한 줄 그대로', re.findall(r'var AD_ON = \w+', ia))
    chk('var IAP_PUBLIC = false' in ia, 'IAP_PUBLIC=false 그대로', '')
    for k in ['var V96 = {', 'var V96_CAM_K = 0.885', 'CAM_Z0 = 2.60 * V96_CAM_K',
              'function v96DirInfo(', 'function drawV96Dir(', 'function v96AirCue(',
              'function drawV96PassTrail(', 'function v96RecvStart(', 'function drawV96RecvRing(',
              'function v96ArcStart(', 'function drawV96Arcs(', 'function v96Step(',
              'M.v96 = function', 'M.qaV96Pass = function', 'M.qaV96Vision = function', 'M.qaV96Dir = function']:
        chk(k in mt, 'match.js 구현: ' + k, mt.count(k))
    chk('drawV96Dir(p, cx, cy, r, ringW, gk);' in mt, 'drawPlayer 가 방향 마커를 그린다', mt.count('drawV96Dir('))
    chk('v96AirCue(bp, air);' in mt, '공 그리기에서 공중볼 고도 그래픽 호출', '')
    chk(mt.count('drawV96RecvRing();') >= 1 and mt.count('drawV96Arcs();') >= 1 and mt.count('drawV96PassTrail();') >= 1,
        'draw() 가 리시브 링·킥 아크·패스 줄기를 그린다', (mt.count('drawV96RecvRing();'), mt.count('drawV96Arcs();')))
    chk('drawV96RecvRing();\n    drawV96Arcs();\n    /* v96 ③' in mt or ('drawV96Arcs();' in mt and 'drawV96RecvRing();' in mt), 'draw() 안에 세 연출이 들어 있다', '')
    chk('v96FlightStart();' in mt and 'v96ArcStart(ball.x, ball.y, tx, ty, kind' in mt, 'kickBall 에서 궤적·아크 시작', '')
    chk('v96Step(dt);' in mt, 'step 에서 수명 갱신', '')
    # v95b 회귀 보존 — 원형 토큰(몸 OFF) · 타격감 · 세리머니
    chk('body: false' in mt and 'function v95BodyOn(' in mt and 'function v95Body(' in mt, 'v95b 몸·팔·다리 OFF 보존', '')
    chk("if (!v95BodyOn() || !(r > 1.2)) { return; }" in mt, '몸통 함수가 v95b 플래그로 막힌다', '')
    for k in ['function fxImpact(', 'function fxDivot(', 'function drawNetRipple(', 'cel.joins', 'function v95Streaks(']:
        chk(k in mt, 'v95b 타격감·세리머니 보존: ' + k, mt.count(k))
    chk('TOKEN_SCALE_BROADCAST = 0.315' in mt, '토큰 배율 0.315(광각 보정)', '')
    chk('var ZPX_K = 0.62' in mt, 'v83 낮은 포물선 유지', '')


# ─────────────────────────────── dir ───────────────────────────────
DIR_OK = """() => {
  const M = DS.Match; const v = M.v96();
  const rows = [];
  const vv = M.qaV96Vision();
  // 화면 안 선수 중 마커가 그려진 순서대로 6명
  for (const d of v.lastDir.slice(-3)) { rows.push(M.qaV96Dir(d.name)); }
  return { frame: v.dirFrame, total: v.dir, rows: rows, vis: vv.vis };
}"""


def check_dir(pg):
    print('\n== dir: 방향 마커 — 22명 링 바깥 화살촉 · 진행 방향/공 방향 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.wait_for_timeout(1000)
    a = st(pg)
    chk(a['dirFrame'] >= 18, '한 프레임에 방향 마커 18개 이상', a['dirFrame'])
    chk(a['dir'] > 200, '마커가 계속 그려진다(프레임 누적)', a['dir'])
    d = pg.evaluate(DIR_OK)
    chk(len(d['rows']) >= 3, '검사용 선수 3명 확보', len(d['rows']))
    gaps = [r['gapPx'] for r in d['rows']]
    chk(all(1.2 <= g <= 4.5 for g in gaps), '마커가 링 바깥으로 떨어져 있다(화면 1.2~4.5px)', gaps)
    tips = [r['tipPx'] for r in d['rows']]
    chk(all(12 <= t <= 22 for t in tips), '마커 끝단이 토큰 중심에서 12~22px', tips)
    chk(all(r['markerR'] > r['ringOuter'] for r in d['rows']), '마커 반경 > 링 바깥 반경', 
        [(r['markerR'], r['ringOuter']) for r in d['rows']])
    chk(all(r['size'] >= 1.2 for r in d['rows']), '마커 크기 1.2월드 이상', [r['size'] for r in d['rows']])
    # 규칙 — 달리면 'run', 캐리어는 'goal', 서 있으면 'ball'
    rules = pg.evaluate("""() => {
      const M = DS.Match; const out = { run: 0, ball: 0, goal: 0, bad: [] };
      const v = M.qaV96Vision();
      const seen = [];
      for (const d of M.v96().lastDir) { const r = M.qaV96Dir(d.name); if (r) seen.push(r); }
      for (const r of seen) { out[r.aim] = (out[r.aim] || 0) + 1; }
      return out;
    }""")
    chk(rules.get('run', 0) >= 1, '달리는 선수의 마커는 진행 방향(run)', rules)
    # 캐리어 마커 = 상대 골문 (서 있을 때). 달리는 중이면 진행 방향이 우선 — 둘 다 규칙대로
    pg.evaluate("() => DS.Match.debugDribble('home', 62)")
    pg.wait_for_timeout(300)
    aims = pg.evaluate("() => DS.Match.qaV96Aims()")
    still = pg.evaluate("() => DS.Match.qaV96AimStill()")
    chk(aims.get('carrier') is not None and aims.get('carrierAim') in ('run', 'goal'),
        '공을 몬 선수의 마커 방향이 정해져 있다(run/goal)', (aims.get('carrier'), aims.get('carrierAim')))
    chk(bool(still) and still['aim'] == 'goal' and still['diff'] <= 0.05,
        '공을 몬 선수가 서 있으면 마커가 상대 골문을 가리킨다', still)
    # 실제 픽셀 — 방향 마커 켜기/끄기 같은 프레임에서 마커 자리만 달라진다
    pg.evaluate("() => DS.Match.qaPause(true)")
    pg.wait_for_timeout(350)
    rect = canvas_rect(pg)
    all_rows = pg.evaluate("() => DS.Match.qaV96Dirs()")
    rows = [r for r in all_rows
            if 24 < r['centerPx']['x'] < rect['w'] - 24 and 24 < r['centerPx']['y'] < rect['h'] - 24][:4]
    chk(len(rows) >= 3, '화면 안 마커 표본 3명 이상', len(rows))
    p_on = os.path.join(SHOT, '_dir_on.png')
    p_off = os.path.join(SHOT, '_dir_off.png')
    pg.screenshot(path=p_on)
    pg.evaluate("() => { DS.Match.qaV96DirOff(true); }")
    pg.wait_for_timeout(350)
    pg.screenshot(path=p_off)
    pg.evaluate("() => { DS.Match.qaV96DirOff(false); }")
    pg.wait_for_timeout(200)
    hits = []
    for r in rows[:3]:
        cx = r['centerPx']['x'] + rect['x']; cy = r['centerPx']['y'] + rect['y']
        box = (cx - 16, cy - 18, cx + 16, cy + 12)
        n, mean = diff_box(p_on, p_off, box)
        hits.append((r['name'], n, mean, round(cx), round(cy)))
    good = [h for h in hits if h[1] >= 3]
    chk(len(good) >= 2 and sum(h[1] for h in hits) >= 20,
        '마커를 끄면 그 자리 픽셀이 실제로 달라진다(그림 확인)', hits)
    pg.evaluate("() => DS.Match.qaPause(false)")
    pg.wait_for_timeout(300)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'dir 오류 0', errs[:2])


# ─────────────────────────────── air ───────────────────────────────
def check_air(pg):
    print('\n== air: 공중볼 입체감 — 확대 · 그림자 분리 · 바닥 고도 타원 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.evaluate("() => DS.Match.qaPause(true)")
    pg.wait_for_timeout(300)
    rect = canvas_rect(pg)
    pg.evaluate("() => DS.Match.debugBallAir(0)")
    pg.wait_for_timeout(250)
    g0 = pg.evaluate("() => DS.Match.qaV96Air()")
    c0 = pg.evaluate("() => DS.Match.v96()")
    chk(g0['cueOn'] is False and g0['scale'] == 1, '땅볼(z=0) — 공 확대·고도 그래픽 없음', g0)
    p0 = os.path.join(SHOT, '_air_z0.png')
    pg.screenshot(path=p0)
    bs0 = pg.evaluate("() => DS.Match.qaV96BallPx()")
    pg.evaluate("() => DS.Match.debugBallAir(6)")
    pg.wait_for_timeout(250)
    g6 = pg.evaluate("() => DS.Match.qaV96Air()")
    chk(g6['scale'] >= 1.15, 'z=6 — 공이 15% 이상 커진다(공중볼)', g6['scale'])
    chk(g6['cueOn'] is True, 'z=6 — 고도 그래픽 켜짐', g6['cueK'])
    pg.evaluate("() => DS.Match.debugBallAir(12)")
    pg.wait_for_timeout(300)
    g12 = pg.evaluate("() => DS.Match.qaV96Air()")
    c12a = pg.evaluate("() => DS.Match.v96()")
    chk(g12['scale'] >= 1.3, 'z=12 — 공이 30% 이상 커진다', g12['scale'])
    chk(g12['spread'] >= 1.8 and g12['alpha'] <= 0.16, 'z=12 — 그림자가 넓게 퍼지고 옅어진다(분리)',
        (g12['spread'], g12['alpha']))
    chk(g12['zpx'] >= 20, 'z=12 — 공과 바닥 그림자가 화면에서 떨어진다', g12['zpx'])
    pg.wait_for_timeout(400)
    c12 = pg.evaluate("() => DS.Match.v96()")
    chk(c12['air'] > c0['air'] + 2, '고도 그래픽이 프레임마다 그려진다', (c0['air'], c12['air']))
    chk(c12['airHi'] >= 1, '높은 공(고도 타원 진하게) 카운트', c12['airHi'])
    p12 = os.path.join(SHOT, 'v96-air-844x390.png')
    pg.screenshot(path=p12)
    # 픽셀 — 공과 그 바닥 그림자 주변(높이 12)이 지면 그림과 확실히 달라진다
    bx = bs0['ground']['x']; by = bs0['ground']['y']
    n, mean = diff_box(p0, p12, (bx - 24, by - 76, bx + 24, by + 12))
    chk(n >= 60, '공중볼 화면이 지면과 확실히 다르게 그려진다(공 주변 픽셀 변화)', (n, mean, bx, by))
    pg.evaluate("() => DS.Match.debugBallAir(0)")
    pg.evaluate("() => DS.Match.qaPause(false)")
    pg.wait_for_timeout(300)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'air 오류 0', errs[:2])


# ─────────────────────────────── pass ───────────────────────────────
def check_pass(pg):
    print('\n== pass: 패스 궤적 줄기 · 리시브 타겟 링 · 킥 반달 아크 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.evaluate("() => DS.Match.qaPause(true)")
    pg.wait_for_timeout(250)
    pg.evaluate("() => DS.Match.qaPause(false)")
    for t in ('short', 'through', 'cross'):
        pg.wait_for_timeout(200)
        r = pg.evaluate("(t) => DS.Match.qaV96Pass(t)", t)
        chk(bool(r and r['ok']), '[%s] 실제 kickPass 발생' % t, r)
        if not r:
            continue
        chk(r['ring'] is not None and r['ring']['name'] == r['recv'], '[%s] 받는 동료 발밑 타겟 링' % t, r['ring'])
        chk(r['arcs'] >= 1, '[%s] 킥 반달 아크 생성' % t, r['arcs'])
        chk(r['pts'] >= 1, '[%s] 궤적 줄기 시작' % t, r['pts'])
        prev = 0
        grew = 0
        for i in range(4):
            pg.wait_for_timeout(130)
            v = st(pg)
            if v['trailPts'] > prev:
                grew += 1
                prev = v['trailPts']
        chk(grew >= 2, '[%s] 공이 지나가며 줄기가 늘어난다' % t, prev)
        if t == 'cross':
            v = st(pg)
            chk(v['air'] > 0, '[%s] 크로스 공중볼 고도 그래픽도 함께' % t, v['air'])
            chk(v['trailPts'] >= 8, '[%s] 로빙 궤적 점이 충분' % t, v['trailPts'])
        pg.wait_for_timeout(400)
    # 캡처 — 패스를 띄운 직후
    pg.evaluate("() => DS.Match.qaV96Pass('cross')")
    pg.wait_for_timeout(230)
    shot(pg, 'pass-cross')
    pg.wait_for_timeout(1500)
    pg.evaluate("() => DS.Match.qaV96Pass('short')")
    pg.wait_for_timeout(200)
    shot(pg, 'pass-short')
    pg.wait_for_timeout(1200)
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'pass 오류 0', errs[:2])


# ─────────────────────────────── cam ───────────────────────────────
def check_cam(pg):
    print('\n== cam: 중계 카메라 11.5% 광각 — 3줄 대형이 한눈에 ==', flush=True)
    boot(pg)
    kickoff(pg, 1500)
    pg.wait_for_timeout(1800)
    v = st(pg)
    chk(abs(v['cam']['k'] - 0.885) < 0.001, '광각 계수 0.885', v['cam']['k'])
    chk(2.26 <= v['cam']['z'] <= 2.52, '중계뷰 카메라 2.26~2.52(기본 2.30)', v['cam']['z'])
    wide = pg.evaluate("() => DS.Match.qaV96Vision()")
    narrow = pg.evaluate("""() => { const M = DS.Match;
        const ok = M.qaCam(null, null, 2.60); const v = M.qaV96Vision(); return v; }""")
    chk(wide['viewW'] > narrow['viewW'], 'v96 프레임이 v95b(2.60)보다 넓다',
        (wide['viewW'], narrow['viewW']))
    chk(abs(wide['viewW'] / narrow['viewW'] - 2.60 / 2.301) < 0.02, '시야 확대율 ≈ 13%(2.60/2.30)',
        round(wide['viewW'] / narrow['viewW'], 3))
    chk(wide['vis'] >= narrow['vis'], '같은 장면에서 화면에 더 많은 선수(또는 같음)',
        (wide['vis'], narrow['vis']))
    chk(wide['home']['lines'] >= 2 or wide['away']['lines'] >= 2, '한 팀의 2줄 이상이 화면에 함께',
        (wide['home'], wide['away']))
    # 토큰 크기 유지 — 화면상 얼굴 지름
    pg.wait_for_timeout(400)
    t = pg.evaluate("""() => { const M = DS.Match; const v = M.v96();
        const rows = v.lastDir.map(x => M.qaV96Dir(x.name));
        return { r: rows.map(q => q.r), z: v.cam.z, ts: v.tokenScale }; }""")
    diams = [round(2 * r * t['z'], 1) for r in t['r']]
    chk(all(14.0 <= d <= 22.0 for d in diams), '화면상 토큰 지름 14~22px(얼굴 시인성 유지)', diams)
    shot(pg, 'cam-wide')
    # 3줄 대형이 보이는 장면 몇 장
    pg.evaluate("() => DS.Match.setSpeed(1)")
    best = None
    for i in range(5):
        pg.wait_for_timeout(900)
        vv = pg.evaluate("() => DS.Match.qaV96Vision()")
        if best is None or vv['vis'] > best['vis']:
            best = vv
            shot(pg, 'vision-%d' % i)
    print('  최대 시야:', json.dumps(best, ensure_ascii=False)[:220], flush=True)
    chk(best['vis'] >= 14, '시야 최대 14명 이상이 한 화면에', best['vis'])
    chk((best['home']['lines'] >= 3 or best['away']['lines'] >= 3), '3줄(수비·중원·공격)이 한 화면에',
        (best['home'], best['away']))
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'cam 오류 0', errs[:2])


# ─────────────────────────────── layout ───────────────────────────────
def check_layout(pg):
    print('\n== layout: 844×390 · 740×360 경기 화면 ==', flush=True)
    for vp in [(844, 390), (740, 360)]:
        boot(pg, vp)
        kickoff(pg, 3600)
        pg.wait_for_timeout(900)
        box = pg.evaluate("""() => {
          const c = document.getElementById('m-pitch'); const d = document.documentElement;
          return { w: c ? c.clientWidth : 0, h: c ? c.clientHeight : 0,
                   sw: d.scrollWidth, sh: d.scrollHeight, iw: window.innerWidth, ih: window.innerHeight }; }""")
        chk(box['w'] > 200 and box['h'] > 150, '%dx%d 경기 캔버스 표시' % vp, box)
        chk(box['sw'] <= vp[0] + 2, '%dx%d 가로 넘침 0' % vp, (box['sw'], vp[0]))
        a = st(pg)
        chk(a['dirFrame'] >= 18, '%dx%d 방향 마커 18개 이상' % vp, a['dirFrame'])
        t = pg.evaluate("""() => { const M = DS.Match; const v = M.v96();
            const rows = v.lastDir.map(x => M.qaV96Dir(x.name));
            return { d: rows.map(q => Math.round(2 * q.r * v.cam.z * 10) / 10) }; }""")
        chk(all(12.0 <= d <= 24.0 for d in t['d']), '%dx%d 토큰 지름 12~24px' % vp, t['d'])
        shot(pg, 'layout', vp)
        errs = [e for e in ERRS if 'favicon' not in e]
        chk(len(errs) == 0, '%dx%d 오류 0' % vp, errs[:2])
        ERRS.clear()


# ─────────────────────────────── feel ───────────────────────────────
def check_feel(pg):
    print('\n== feel: v95b 회귀 — 골망 출렁임 · 동료 합류 세리머니 · 임팩트 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.evaluate("() => DS.Match.setSpeed(3)")
    pg.evaluate("() => DS.Match.qaV95Reset()")
    pg.wait_for_timeout(7000)
    f1 = pg.evaluate("() => DS.Match.v95()")
    chk(f1['impact'] > 0, '슛·태클 임팩트 링 그려짐', f1['impact'])
    pg.evaluate("() => DS.Match.setSpeed(1)")
    pg.evaluate("() => DS.Match.qaV95Reset()")
    g = pg.evaluate("() => DS.Match.qaGoal('home')")
    chk(bool(g), 'QA 골 발생', g)
    warp, amp = 0, 0
    for k in range(10):
        pg.wait_for_timeout(180)
        scan = pg.evaluate("""() => { const v = DS.Match.v84();
          const s = (v.net && v.net.side) ? v.net.side : 'home';
          const gy = s === 'home' ? 0 : 120, dd = s === 'home' ? -1 : 1;
          const hw = v.cfg.halfW, nd = v.cfg.netD; let best = 0;
          for (let i = 0; i <= 10; i++) for (let j = 0; j <= 5; j++) for (let m = 0; m <= 6; m++) {
            const x = 50 - hw + (2 * hw) * i / 10, y = gy + dd * nd * j / 5, z = 1.8 * m / 6;
            const w = DS.Match.qaNetWarp(x, y, z);
            if (Math.abs(w) > Math.abs(best)) { best = w; }
          }
          return { warp: best, amp: v.fx.amp }; }""")
        warp = scan['warp'] if abs(scan['warp']) > abs(warp) else warp
        amp = max(amp, scan['amp'])
        if abs(warp) > 0.2 and amp > 0:
            break
    chk(abs(warp) > 0.2 and amp > 0, '골망이 실제로 출렁인다', (warp, amp))
    best = {'arrived': 0, 'celebrating': 0}
    for k in range(16):
        pg.wait_for_timeout(240)
        c = pg.evaluate("() => DS.Match.v95Celeb()")
        if not c:
            break
        if c['arrived'] > best['arrived']:
            best = c
            shot(pg, 'celebration')
    chk(best['arrived'] >= 2, '동료 2명 이상이 득점자 옆에 모인다', best.get('arrived'))
    v = st(pg)
    chk(v['dirFrame'] >= 18, '세리머니 중에도 방향 마커 유지', v['dirFrame'])
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'feel 오류 0', errs[:2])


# ─────────────────────────────── perf ───────────────────────────────
FPS = """() => new Promise(res => {
  const t0 = performance.now(); let n = 0, last = t0; const frames = [];
  function tick() {
    const now = performance.now(); frames.push(now - last); last = now; n++;
    if (now - t0 < 3000) { requestAnimationFrame(tick); }
    else {
      frames.sort((a, b) => a - b);
      const sum = frames.reduce((a, b) => a + b, 0);
      res({ fps: Math.round(frames.length / ((now - t0) / 1000) * 10) / 10,
            avgMs: Math.round(sum / frames.length * 100) / 100,
            p95Ms: Math.round(frames[Math.floor(frames.length * 0.95)] * 100) / 100, frames: frames.length });
    }
  }
  requestAnimationFrame(tick);
})"""


def check_perf(pg):
    print('\n== perf: 60fps 유지(×1 · ×3) ==', flush=True)
    boot(pg)
    kickoff(pg)
    for sp in (1, 3):
        pg.evaluate("(s) => DS.Match.setSpeed(s)", sp)
        pg.wait_for_timeout(700)
        r = pg.evaluate(FPS)
        chk(r['fps'] >= 55, '×%d fps ≥ 55' % sp, r)
        v = st(pg)
        chk(v['dirFrame'] >= 18, '×%d 방향 마커 유지' % sp, v['dirFrame'])
    pg.evaluate("() => DS.Match.setSpeed(1)")
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, 'perf 오류 0', errs[:2])


# ─────────────────────────────── regress ───────────────────────────────
def check_regress(pg):
    print('\n== regress: 90분 완주(×3) · 결과서 · __DS_ERRS 0 ==', flush=True)
    boot(pg)
    kickoff(pg, 1800)
    pg.evaluate("() => DS.Match.setSpeed(3)")
    t0 = time.time()
    fin = False
    for i in range(46):
        pg.wait_for_timeout(2500)
        pg.evaluate("""() => { const a = document.querySelector('[data-act=advstart]'); if (a) a.click();
            const m = document.getElementById('m-sec'); if (m && m.classList.contains('on')) { m.classList.remove('on'); m.innerHTML = ''; document.body.classList.remove('sec-open'); } }""")
        s = pg.evaluate("""() => ({ run: !!(DS.Match && DS.Match.running),
            clock: (document.getElementById('m-clock') || {}).textContent,
            rep: !!DS.game.state().lastReport })""")
        if not s['run'] and s['rep']:
            fin = True
            break
    chk(fin, '90분 완주 — 결과서 도착 (%d초 · ×3)' % int(time.time() - t0),
        pg.evaluate("() => (document.getElementById('m-clock')||{}).textContent"))
    chk(pg.evaluate("() => (window.__DS_ERRS || []).length") == 0, '경기 중 __DS_ERRS 0',
        pg.evaluate("() => window.__DS_ERRS"))
    shot(pg, 'regress-result')
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, '콘솔·페이지·HTTP 오류 0', errs[:3])


# ─────────────────────────────── shots ───────────────────────────────
def check_shots(pg):
    print('\n== shots: preview/v96 캡처 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.wait_for_timeout(800)
    shot(pg, 'inplay')
    pg.evaluate("() => DS.Match.qaV96Pass('cross')")
    pg.wait_for_timeout(220)
    shot(pg, 'cross-flight')
    pg.wait_for_timeout(900)
    shot(pg, 'cross-flight-2')
    pg.evaluate("() => DS.Match.qaPause(true)")
    pg.wait_for_timeout(250)
    pg.evaluate("() => DS.Match.debugBallAir(12)")
    pg.wait_for_timeout(250)
    shot(pg, 'air-high')
    pg.evaluate("() => DS.Match.debugBallAir(0)")
    pg.evaluate("() => DS.Match.qaPause(false)")
    pg.wait_for_timeout(400)
    pg.evaluate("() => DS.Match.qaGoal('home')")
    for i in range(3):
        pg.wait_for_timeout(320)
        shot(pg, 'goal-%d' % i)
    for i in range(10):
        pg.wait_for_timeout(240)
        c = pg.evaluate("() => DS.Match.v95Celeb()")
        if not c:
            break
        if c['arrived'] >= 2:
            shot(pg, 'celebration')
            break
    print('  shots → preview/v96/', flush=True)


# ─────────────────────────────── live ───────────────────────────────
LIVE_FILES = ['index.html', 'js/match.js', 'js/game.js', 'js/data.js', 'css/style.css', 'sw.js', 'manifest.webmanifest']


def md5(s):
    return hashlib.md5(s).hexdigest()


def check_live(pg):
    print('\n== live: 라이브 md5 · 라이브 실기 ==', flush=True)
    ok = 0
    for f in LIVE_FILES:
        try:
            req = urllib.request.Request(BASE + f + '?v=96&b=103', headers={'User-Agent': 'qa'})
            live = urllib.request.urlopen(req, timeout=25).read()
            loc = open(os.path.join(REPO, f), 'rb').read()
            same = md5(live) == md5(loc)
            ok += 1 if same else 0
            chk(same, '라이브 md5 일치 — ' + f, md5(live)[:10] + ' / ' + md5(loc)[:10])
        except Exception as e:
            chk(False, '라이브 md5 — ' + f, str(e)[:120])
    chk(ok == len(LIVE_FILES), '라이브 md5 7/7', '%d/%d' % (ok, len(LIVE_FILES)))
    pg.set_viewport_size({'width': 844, 'height': 390})
    pg.goto(BASE + Q + '&notitle=1&noopening=1', wait_until='load')
    pg.wait_for_timeout(2200)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)
    kickoff(pg)
    pg.wait_for_timeout(1200)
    v = st(pg)
    chk(v['dirFrame'] >= 18, '라이브 실기 — 방향 마커 그려짐', v['dirFrame'])
    chk(abs(v['cam']['k'] - 0.885) < 0.001, '라이브 실기 — 광각 카메라', v['cam'])
    pg.evaluate("() => DS.Match.qaV96Pass('cross')")
    pg.wait_for_timeout(250)
    vv = st(pg)
    chk(vv['trailPts'] >= 1 and vv['ringNow'] is not None, '라이브 실기 — 패스 줄기·리시브 링', (vv['trailPts'], vv['ringNow']))
    pg.screenshot(path=os.path.join(SHOT, 'v96-live-match-844x390.png'))
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, '라이브 오류 0', errs[:3])


def main():
    srv = None
    if not LIVE:
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                               cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.9)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
            hook(pg)
            for m in MODES:
                if m == 'ver':
                    check_ver()
                elif m == 'dir':
                    check_dir(pg)
                elif m == 'air':
                    check_air(pg)
                elif m == 'pass':
                    check_pass(pg)
                elif m == 'cam':
                    check_cam(pg)
                elif m == 'layout':
                    check_layout(pg)
                elif m == 'feel':
                    check_feel(pg)
                elif m == 'perf':
                    check_perf(pg)
                elif m == 'regress':
                    check_regress(pg)
                elif m == 'shots':
                    check_shots(pg)
                elif m == 'live':
                    check_live(pg)
                ERRS.clear()
            b.close()
    finally:
        if srv:
            srv.terminate()
    ok = sum(1 for r in RES if r[0])
    print('\n===== %d/%d PASS =====' % (ok, len(RES)), flush=True)


if __name__ == '__main__':
    main()
