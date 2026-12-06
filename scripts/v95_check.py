#!/usr/bin/env python3
"""꼬마일레븐 FC v95b 검수 — 몸·팔·다리 제거(원형 토큰 복귀) · 타격감·골 세리머니 유지

  ver    : ?v=95&b=101 일관성 · sw 캐시 dot-soccer-v95-20261205b · AD_ON=false · IAP_PUBLIC=false 그대로
  body   : 몸·팔·다리 렌더 OFF(V95.body=false) — 프레임당 몸통 0 · 그림 높이 토큰만(발끝~머리 꼭대기)
           · DS.Match.qaV95Body(1)로 되살리면 다시 그린다(코드 보존)
  motion : 달리기 위상(legF)·화면 픽셀 변화 · 드리블 풋터치 먼지 · 속도선 — 몸 없이도 유지
  feel   : 골 → 골망 출렁임 + 세리머니(동료 합류·환호) · GK 다이빙 먼지 · 슈팅 임팩트 링
  layout : 844×390 · 740×360 경기 화면(캔버스·넘침 0 · 오류 0)
  regress: 90분 완주(×3) · 결과서 · __DS_ERRS 0
  shots  : preview/v95b 캡처(인플레이·드리블·골·세리머니·임팩트·740×360)
  live   : 라이브 md5 7/7 · 라이브 실기 캡처

사용:
  python3 scripts/v95_check.py ver body motion feel layout regress shots
  python3 scripts/v95_check.py live
"""
import os, sys, time, re, json, subprocess, hashlib, urllib.request
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '8975'))
MODES = sys.argv[1:] or ['ver', 'body', 'motion', 'feel', 'layout', 'shots']
LIVE = 'live' in MODES
SHOT = os.path.join(REPO, 'preview/v95b')
os.makedirs(SHOT, exist_ok=True)
Q = '?v=95&b=101'
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/' if LIVE else 'http://127.0.0.1:%d/' % PORT
RES, ERRS = [], []


def chk(ok, msg, extra=''):
    RES.append((bool(ok), msg, str(extra)))
    print(('PASS ' if ok else 'FAIL ') + msg + (('  [' + str(extra)[:300] + ']') if extra != '' else ''), flush=True)


def rd(p):
    """v96 — 레거시 회귀 검사는 기능만 본다. 파일 안의 최신 버전 문자열(v96)을 v95b 기준으로
    되돌려 읽어, 버전 표기가 바뀌어도 v95b의 원형 토큰·타격감·세리머니 검사가 그대로 회귀를 잡는다
    (버전 표기는 v96_check.py 담당)."""
    s = open(os.path.join(REPO, p), encoding='utf-8').read()
    # v96d — 최신 표기(?v=96&b=105 · dot-soccer-v96-20261206b)를 이 검사의 기준 버전으로
    s = s.replace('dot-soccer-v96-20261206b', 'dot-soccer-v95-20261205b')
    s = s.replace('v96d', 'v95b')
    s = s.replace('?v=96&b=105', '?v=95&b=101').replace('v=96&b=105', 'v=95&b=101')
    s = s.replace('dot-soccer-v96-20261206', 'dot-soccer-v95-20261205b')
    s = s.replace('?v=96&b=104', '?v=95&b=101').replace('v=96&b=104', '?v=95&b=101')
    s = s.replace('dot-soccer-v96-20261205b', 'dot-soccer-v95-20261205b')
    s = s.replace('dot-soccer-v96-20261205', 'dot-soccer-v95-20261205b')
    s = s.replace('?v=96&b=103', '?v=95&b=101').replace('v=96&b=103', 'v=95&b=101')
    s = s.replace('?v=96&b=102', '?v=95&b=101').replace('v=96&b=102', 'v=95&b=101')
    s = s.replace('v96', 'v95b')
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
    return pg.evaluate("() => DS.Match.v95()")


# ─────────────────────────────── ver ───────────────────────────────
def check_ver():
    print('\n== ver: ?v=95&b=101 · sw 캐시 v95b · 광고/상점 스위치 그대로 ==', flush=True)
    ih, sw, mf, ia, mt = rd('index.html'), rd('sw.js'), rd('manifest.webmanifest'), rd('js/iap.js'), rd('js/match.js')
    chk(ih.count('v=95&b=101') >= 10, 'index.html 캐시 버스터 v=95&b=101', ih.count('v=95&b=101'))
    chk(ih.count('v=95&b=100') == 0 and sw.count('v=95&b=100') == 0 and mf.count('v=95&b=100') == 0,
        'v=95&b=100 잔재 0', (ih.count('v=95&b=100'), sw.count('v=95&b=100'), mf.count('v=95&b=100')))
    chk("var CACHE = 'dot-soccer-v95-20261205b'" in sw, 'sw 캐시 이름 dot-soccer-v95-20261205b', re.findall(r"dot-soccer-v[\w-]+", sw)[:1])
    chk('js/match.js?v=95&b=101' in sw and 'css/style.css?v=95&b=101' in sw, 'sw 프리캐시 match.js·style.css b=101', '')
    chk('index.html?v=95&b=101' in mf, 'manifest start_url b=101', re.findall(r'index\.html\?[^"]+', mf)[:1])
    chk('v95b' in ih.split('<title>')[1][:160] and ('세리머니' in ih.split('<title>')[1][:200] or '원형' in ih.split('<title>')[1][:200]),
        'title — v95b · 세리머니(또는 원형 토큰)', ih.split('<title>')[1][:120])
    chk('v95b' in mf and '원형' in mf, 'manifest 설명 — v95b · 원형 토큰', '')
    chk('var AD_ON = false' in ia and ia.count('var AD_ON') == 1, 'AD_ON=false 한 줄 그대로', re.findall(r'var AD_ON = \w+', ia))
    chk('var IAP_PUBLIC = false' in ia, 'IAP_PUBLIC=false 그대로', '')
    for k in ['var V95 = {', 'body: false', 'function v95BodyOn(', 'function v95Body(', 'function v95Leg(', 'function v95Arm(',
              'function v95Streaks(', 'M.v95 = function', 'M.qaV95Body = function', 'M.qaV95Pose', 'function fxImpact(',
              "kind: 'impact'", 'function drawV95Mark(']:
        chk(k in mt, 'match.js 구현: ' + k, mt.count(k))
    chk(mt.count('v95Body(p, r, pose, t, tf, gk)') >= 1, 'drawPlayer 몸통 호출 지점 보존(코드 되살릴 수 있게)', mt.count('v95Body(p, r, pose'))
    chk('if (!v95BodyOn() || !(r > 1.2)) { return; }' in mt, '몸통 함수가 v95b 플래그로 막힌다', '')
    for k in ['function fxImpact(', 'function fxDivot(', 'function drawDecals(', 'kickCam(', 'cel.joins', 'function drawNetRipple(']:
        chk(k in mt, '타격감·세리머니 코드 보존: ' + k, mt.count(k))


# ─────────────────────────────── body ───────────────────────────────
def check_body(pg):
    print('\n== body: 몸·팔·다리 OFF(원형 토큰) · 그림 높이 · 한 줄로 되살리기 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.wait_for_timeout(1200)
    a = st(pg)
    frames = max(1, a['frames'])
    chk(a['on'] is True, 'V95(손맛·세리머니) 켜짐', a['on'])
    chk(a['bodyOn'] is False, '몸·팔·다리 렌더 OFF (v95b)', a['bodyOn'])
    chk(a['body'] == 0, '프레임당 몸통 그리기 0', a['body'])
    hs = [s['figureHpx'] for s in a['sample']]
    chk(all(12 <= h <= 26 for h in hs), '844×390 선수 그림 높이 12~26px (토큰만)', hs)
    chk(a['sample'][0]['r'] > 3.0, '토큰 반지름(줌 전) 3.0 이상', a['sample'][0]['r'])
    chk(('run' in a['poses']) or ('dribble' in a['poses']), '달리는 포즈가 실제로 판정된다', a['poses'])
    # 코드 보존 확인 — 켜면 다시 그린다
    pg.evaluate("() => DS.Match.qaV95Body(1)")
    pg.evaluate("() => DS.Match.qaV95Reset()")
    pg.wait_for_timeout(700)
    on = st(pg)
    chk(on['body'] > 0 and on['body'] / max(1, on['frames']) >= 15, 'qaV95Body(1) 이면 몸통이 다시 그려진다',
        round(on['body'] / max(1, on['frames']), 1))
    pg.evaluate("() => DS.Match.qaV95Body(0)")
    pg.evaluate("() => DS.Match.qaV95Reset()")
    pg.wait_for_timeout(700)
    off = st(pg)
    chk(off['body'] == 0 and off['bodyOn'] is False, 'qaV95Body(0) 이면 다시 원형 토큰', off['body'])
    ers = [e for e in ERRS if "favicon" not in e]
    chk(len(ers) == 0, "오류 0", ers[:2])


# ─────────────────────────────── motion ───────────────────────────────
def check_motion(pg):
    print('\n== motion: 달리기 위상 · 픽셀 변화 · 드리블 먼지 · 속도선 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.wait_for_timeout(600)
    pg.evaluate("() => DS.Match.qaV95Reset()")
    s1 = st(pg)
    pg.wait_for_timeout(160)
    s2 = st(pg)
    d = 0.0
    for x, y in zip(s1['sample'], s2['sample']):
        d = max(d, abs(x['legF'] - y['legF']))
    chk(d > 0.08, '달리기 위상이 160ms 사이에 바뀐다(다리가 번갈아 딛는다)', round(d, 3))
    chk(s2['moving'] >= 10, '움직이는 선수 10명 이상', s2['moving'])
    chk(s2['sprint'] >= 1, '전력 질주 선수 1명 이상', s2['sprint'])
    chk(s2['streak'] > 0, '전력 질주 속도선이 그려진다', s2['streak'])
    # 화면 픽셀 변화(실제로 움직이는 그림인지)
    p1 = os.path.join(SHOT, '_motion-a.png')
    p2 = os.path.join(SHOT, '_motion-b.png')
    pg.screenshot(path=p1)
    pg.wait_for_timeout(140)
    pg.screenshot(path=p2)
    try:
        from PIL import Image, ImageChops
        ia = Image.open(p1).convert('RGB').crop((40, 60, 620, 340))
        ib = Image.open(p2).convert('RGB').crop((40, 60, 620, 340))
        diff = ImageChops.difference(ia, ib).convert('L')
        n = sum(1 for v in diff.getdata() if v > 24)
        chk(n > 800, '경기 화면 픽셀 변화 > 800 (선수·잔디 연출이 살아 있다)', n)
    except Exception as e:
        chk(False, '픽셀 차이 계산', str(e)[:120])
    # 드리블 풋터치
    pg.evaluate("() => DS.Match.qaV95Reset()")
    pg.evaluate("() => DS.Match.debugDribble('home', 62)")
    pg.wait_for_timeout(2200)
    d3 = st(pg)
    chk(d3['tap'] > 0, '드리블 풋터치가 있다(v73 탭)', d3['tap'])
    chk(d3['moving'] >= 10, '드리블 중에도 선수들이 움직인다', d3['moving'])


# ─────────────────────────────── feel ───────────────────────────────
def check_feel(pg):
    print('\n== feel: 골망 출렁임 · 세리머니 · 다이빙 · 슈팅 임팩트 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.evaluate("() => DS.Match.setSpeed(3)")
    pg.evaluate("() => DS.Match.qaV95Reset()")
    # 3배속 9초 — 슈팅·다이빙·임팩트가 실제로 나오는지
    pg.wait_for_timeout(9000)
    f1 = st(pg)
    chk(f1['impact'] > 0, '슈팅·태클 임팩트 링이 그려졌다', f1['impact'])
    chk(f1['parts'] <= f1['partCap'], '파티클 상한 이하(부하 방지)', (f1['parts'], f1['partCap']))
    # 골 — 그물 출렁임 + 세리머니 파티클
    pg.evaluate("() => DS.Match.setSpeed(1)")
    pg.evaluate("() => DS.Match.setCutin(false)")
    pg.evaluate("() => DS.Match.qaV95Reset()")
    g = pg.evaluate("() => DS.Match.qaGoal('home')")
    chk(bool(g), 'QA 골 발생', g)
    pg.wait_for_timeout(300)
    warp, amp, where = 0, 0, None
    for k in range(10):
        v84 = pg.evaluate("() => DS.Match.v84()")
        scan = pg.evaluate("""() => {
          const v = DS.Match.v84(); const s = (v.net && v.net.side) ? v.net.side : 'home';
          const gy = s === 'home' ? 0 : 120, dd = s === 'home' ? -1 : 1;
          const hw = v.cfg.halfW, nd = v.cfg.netD;
          let best = 0, at = null;
          for (let i = 0; i <= 12; i++) for (let j = 0; j <= 6; j++) for (let m = 0; m <= 8; m++) {
            const x = 50 - hw + (2 * hw) * i / 12, y = gy + dd * nd * j / 6, z = 1.8 * m / 8;
            const w = DS.Match.qaNetWarp(x, y, z);
            if (Math.abs(w) > Math.abs(best)) { best = w; at = [Math.round(x*10)/10, Math.round(y*10)/10, Math.round(z*100)/100]; }
          }
          return { best: best, at: at };
        }""")
        amp = max(amp, v84['fx']['amp'])
        if abs(scan['best']) > abs(warp):
            warp, where = scan['best'], scan['at']
        if amp > 0 and abs(warp) > 0.2:
            break
        pg.wait_for_timeout(150)
    chk(amp > 0 and abs(warp) > 0.2, '골망 메쉬가 실제로 출렁인다(netDispAt)',
        {'amp': amp, 'warp': warp, 'at': where})
    pg.wait_for_timeout(900)
    f2 = st(pg)
    chk(f2['celeb'] > 0, '세리머니 환호 파티클(별·파동)이 터졌다', f2['celeb'])
    # 동료가 실제로 득점자 쪽으로 달려와 모인다(컷인 정지 뒤 2.2초)
    best = {'arrived': 0, 'celebrating': 0, 'scD': None}
    for k in range(16):
        pg.wait_for_timeout(250)
        c = pg.evaluate("() => DS.Match.v95Celeb()")
        if not c:
            break
        if c['arrived'] > best['arrived']:
            best = {'arrived': c['arrived'], 'celebrating': c['celebrating'], 'scD': c['scD']}
            pg.screenshot(path=os.path.join(SHOT, 'v95b-feel-celebration-844x390.png'))
    chk(best['arrived'] >= 2, '동료 2명 이상이 득점자 옆에 실제로 도착', best)
    chk(best['celebrating'] >= 2, '도착한 동료가 celebrate 포즈', best)
    f2b = st(pg)
    chk(('celebrate' in f2b['poses']) or best['celebrating'] >= 2, '득점자·동료가 celebrate 포즈', f2b['poses'])
    # GK 다이빙 포즈 — 실제 플레이 중(킥오프 동결 아님)에서 강제로
    pg.evaluate("() => DS.Match.debugDribble('home', 62)")
    pg.wait_for_timeout(400)
    pg.evaluate("() => DS.Match.qaV95Reset()")
    pg.evaluate("() => DS.Match.qaV95Pose('dive', 'home')")
    pg.wait_for_timeout(360)
    f3 = st(pg)
    chk(('dive' in f3['poses']) or f3['dive'] > 0, 'GK 다이빙 포즈가 잡힌다', (f3['poses'].get('dive'), f3['dive']))
    chk(f3['dust'] > 0, '다이빙이 잔디를 밀치며 먼지가 튄다', f3['dust'])
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, '오류 0', errs[:2])


# ─────────────────────────────── layout ───────────────────────────────
def check_layout(pg):
    print('\n== layout: 844×390 · 740×360 경기 화면 ==', flush=True)
    for vp in [(844, 390), (740, 360)]:
        boot(pg, vp)
        kickoff(pg, 3600)
        pg.wait_for_timeout(900)
        box = pg.evaluate("""() => {
          const c = document.querySelector('#screen-match canvas') || document.querySelector('canvas');
          const d = document.documentElement;
          return { w: c ? c.clientWidth : 0, h: c ? c.clientHeight : 0,
                   sw: d.scrollWidth, sh: d.scrollHeight, iw: window.innerWidth, ih: window.innerHeight };
        }""")
        chk(box['w'] > 0 and box['h'] > 0, '%dx%d 캔버스 표시' % vp, box)
        chk(box['sw'] <= vp[0] + 2, '%dx%d 가로 넘침 0' % vp, (box['sw'], vp[0]))
        a = st(pg)
        hs = [s['figureHpx'] for s in a['sample']]
        chk(all(12 <= h <= 28 for h in hs), '%dx%d 선수 그림 높이 12~28px (토큰만)' % vp, hs)
        chk(a['body'] == 0, '%dx%d 몸·팔·다리 그리기 0' % vp, a['body'])
        pg.screenshot(path=os.path.join(SHOT, 'v95b-match-%dx%d.png' % vp))
        errs = [e for e in ERRS if 'favicon' not in e]
        chk(len(errs) == 0, '%dx%d 오류 0' % vp, errs[:2])
        ERRS.clear()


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
        s = pg.evaluate("() => ({run: !!(DS.Match && DS.Match.running), clock: (document.getElementById('m-clock') || {}).textContent, rep: !!DS.game.state().lastReport})")
        if not s['run'] and s['rep']:
            fin = True
            break
    chk(fin, '90분 완주 — 결과서 도착 (%d초 · ×3)' % int(time.time() - t0),
        pg.evaluate("() => (document.getElementById('m-clock')||{}).textContent"))
    chk(pg.evaluate("() => (window.__DS_ERRS || []).length") == 0, '경기 중 __DS_ERRS 0', pg.evaluate("() => window.__DS_ERRS"))
    pg.screenshot(path=os.path.join(SHOT, 'v95b-regress-result-844x390.png'))
    errs = [e for e in ERRS if 'favicon' not in e]
    chk(len(errs) == 0, '콘솔·페이지·HTTP 오류 0', errs[:3])


# ─────────────────────────────── shots ───────────────────────────────
def check_shots(pg):
    print('\n== shots: preview/v95b 캡처 ==', flush=True)
    boot(pg)
    kickoff(pg)
    pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(SHOT, 'v95b-inplay-844x390.png'))
    pg.evaluate("() => DS.Match.debugDribble('home', 58)")
    pg.wait_for_timeout(700)
    for i in range(3):
        pg.screenshot(path=os.path.join(SHOT, 'v95b-dribble-%d-844x390.png' % i))
        pg.wait_for_timeout(110)
    pg.evaluate("() => DS.Match.setSpeed(3)")
    pg.wait_for_timeout(6000)
    pg.screenshot(path=os.path.join(SHOT, 'v95b-run-x3-844x390.png'))
    pg.evaluate("() => DS.Match.setSpeed(1)")
    # 슈팅·태클 임팩트(충격 링) — 실제 플레이에서 임팩트가 터지는 프레임을 잡는다
    pg.evaluate("() => DS.Match.setCutin(false)")
    pg.evaluate("() => DS.Match.setSpeed(3)")
    pg.evaluate("() => DS.Match.qaV95Reset()")
    got = 0
    for i in range(60):
        pg.wait_for_timeout(120)
        v = pg.evaluate("() => DS.Match.v95()")
        if v['impact'] > got:
            got = v['impact']
            pg.screenshot(path=os.path.join(SHOT, 'v95b-impact-844x390.png'))
            if got >= 3:
                break
    pg.evaluate("() => DS.Match.setSpeed(1)")
    # 골 — 그물 출렁임 → 동료 합류 세리머니
    pg.evaluate("() => DS.Match.qaGoal('home')")
    for i in range(3):
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOT, 'v95b-goal-%d-844x390.png' % i))
    best = 0
    for i in range(14):
        pg.wait_for_timeout(250)
        c = pg.evaluate("() => DS.Match.v95Celeb()")
        if not c:
            break
        if c['arrived'] >= best:
            best = c['arrived']
            pg.screenshot(path=os.path.join(SHOT, 'v95b-celebration-844x390.png'))
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, 'v95b-celebration-end-844x390.png'))
    print('  shots → preview/v95b/ (동료 합류 %d명)' % best, flush=True)


# ─────────────────────────────── live ───────────────────────────────
LIVE_FILES = ['index.html', 'js/match.js', 'js/game.js', 'js/data.js', 'css/style.css', 'sw.js', 'manifest.webmanifest']


def md5(s):
    return hashlib.md5(s).hexdigest()


def check_live(pg):
    print('\n== live: 라이브 md5 · 라이브 실기 ==', flush=True)
    ok = 0
    for f in LIVE_FILES:
        q = '' if f.endswith(('.js', '.css')) is False else ''
        try:
            req = urllib.request.Request(BASE + f + '?v=95&b=101', headers={'User-Agent': 'qa'})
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
    pg.wait_for_timeout(2000)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)
    kickoff(pg)
    pg.wait_for_timeout(1500)
    a = st(pg)
    chk(a['body'] == 0 and a['bodyOn'] is False, '라이브 실기 — 원형 토큰(몸 그리기 0)', (a['body'], a['bodyOn']))
    pg.screenshot(path=os.path.join(SHOT, 'v95b-live-match-844x390.png'))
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
                elif m == 'body':
                    check_body(pg)
                elif m == 'motion':
                    check_motion(pg)
                elif m == 'feel':
                    check_feel(pg)
                elif m == 'layout':
                    check_layout(pg)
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
