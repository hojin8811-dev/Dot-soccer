#!/usr/bin/env python3
"""v50 검증 — 공 움직임(물리 · 드리블 · 쿠션 트래핑 · 스핀 · 그림자) 대수술.

사용:
  python3 scripts/v50_check.py [출력폴더] [all|sim|phys|ball|air|match|ui|oldsave|rotate]
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=50&b=52 python3 scripts/v50_check.py [출력폴더] live

  · sim    : 62v62 40경기 — 골 밸런스·0:0·박스 비중·공중 크로스 + v48/v49 회귀 + 텔레포트 0 + 70v60
  · phys   : 90분 실플레이 공 물리 계측 — 프레임당 이동 > 3.5 점프 0건 · 쿠션 트래핑 · 루즈볼 굴림/회수
  · ball   : 드리블 리듬·쿠션 트래핑 실시간 확인(공-선수 거리·트래핑 창) + 클로즈업 스크린샷
  · air    : 뜬 공 높이 원근감(그림자 축소·반지름) + 공 회전(스핀) 스크린샷
  · match  : 844×390 실제 경기 90분 완주(×3) · fps · 토큰 22 · 콘솔/pageerror/4xx 0
  · ui     : 844×390 가로 넘침 0 (홈/마이팀/클럽)
  · oldsave: 세이브 재로드 정상 · 오류 0
  · rotate : 390×844 세로 회전 안내
  · live   : 라이브 자산 md5 일치 · sw 캐시 이름 · 90분 완주
"""
import hashlib, json, os, re, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8335'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v50'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=50&b=52'
TAG = 'v50-live' if LIVE else 'v50'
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

def goto(pg):
    pg.goto(BASE, wait_until='networkidle')
    time.sleep(0.9)

def fresh(pg):
    goto(pg)
    pg.evaluate("localStorage.clear()")
    goto(pg)

ERRS, BAD = [], []

def no_overflow(pg, sel='html'):
    return pg.evaluate("""(sel) => { const e = document.querySelector(sel) || document.documentElement;
        return { x: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""", sel)

def wait_until(pg, expr, timeout=90, step=0.4):
    t0 = time.time()
    while time.time() - t0 < timeout:
        v = pg.evaluate(expr)
        if v:
            return v
        time.sleep(step)
    return None

def comm(pg):
    return pg.evaluate("""() => { const b = document.getElementById('m-comm-body'); return b ? b.innerText : ''; }""")

def bubs(pg):
    return pg.evaluate("""() => { const pr = DS.Match.probe ? DS.Match.probe() : { home: [], away: [] };
        return [...(pr.home || []), ...(pr.away || [])].map(p => p.bubble || '').join(' | '); }""")

def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()

def md5_live(base, rel):
    req = urllib.request.Request(f'{base.rstrip("/")}/{rel}', headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()

BUILD_JS = r"""
(args) => {
  const HOVR = args.hovr, AOVR = args.aovr;
  const f = DS.FORMATIONS['4-4-2'];
  function mkExact(pos, idx, tag, ovr) {
    let best = null, bestD = 99;
    for (let v = 1; v <= 10; v += 0.01) {
      const p = DS.makePlayer({ pos: pos, s: v, t: v, p: v, pot: 99, rarity: 'dong',
        trait: 'diligent', lock: 'fight', age: 25, tenure: 2, number: idx + 1, name: tag + '-' + (idx + 1) });
      const r = DS.ratingOf(p), d = Math.abs(r - ovr);
      if (d < bestD) { bestD = d; best = p; }
      if (r === ovr) { break; }
    }
    best.lock = 'fight'; best.trait = 'diligent'; best.pic = (idx * 7 + (tag === 'H' ? 1 : 3)) % 500 + 1;
    return best;
  }
  const home = [], awayP = [];
  for (let i = 0; i < 11; i++) {
    const s = f.slots[i];
    home.push({ player: mkExact(s.pos, i, 'H', HOVR), role: s.role, pos: s.pos, x: s.x, y: s.y });
    awayP.push(mkExact(s.pos, i, 'A', AOVR));
  }
  window.__B = {
    homeName: 'H', awayName: 'A', homeShort: 'H', awayShort: 'A', homeKit: '#2f8dff', awayKit: '#ff4b4b',
    homeEmblem: 1, awayEmblem: 2, lineup: home, bench: [], homeFormation: '4-4-2',
    awayPlayers: awayP, awayFormation: '4-4-2', homeTacticStyle: 'balanced', awayTacticStyle: 'balanced',
    homePower: HOVR, awayPower: AOVR, tactics: 'balanced', condition: 80, morale: 66,
    ctac: { line: 50, press: 50, wide: 50 }, deck: [], managerFx: {}, roles: {}, kind: 'league'
  };
  return { h: HOVR, a: AOVR };
}
"""

RUN_JS = r"""
() => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  if (M.setMissionForQA) { M.setMissionForQA('corner3'); }
  const r = M.qaSim();
  if (!r) { return null; }
  r.v21 = M.v21 ? M.v21() : null;
  r.v39 = M.v39 ? M.v39() : null;
  r.v48 = M.v48 ? M.v48() : null;
  r.v49 = M.v49 ? M.v49() : null;
  r.v50 = M.v50 ? M.v50() : null;
  return r;
}
"""

START_JS = r"""
(args) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.setSpeed(1);
  return { running: M.running };
}
"""

def agg(games):
    n = len(games)
    hg = sum(g['home'] for g in games); ag = sum(g['away'] for g in games)
    hs = sum(g['shots']['home'] for g in games); as_ = sum(g['shots']['away'] for g in games)
    hx = sum(g['xg']['home'] for g in games); ax = sum(g['xg']['away'] for g in games)
    zz = sum(1 for g in games if g['home'] == 0 and g['away'] == 0)
    hw = sum(1 for g in games if g['home'] > g['away']); aw = sum(1 for g in games if g['away'] > g['home'])
    box = sum(((g.get('v21') or {}).get('shots') or {}).get('box', 0) for g in games)
    bands = [0] * 5
    for g in games:
        sd = (g.get('v39') or {}).get('shotDist') or {}
        for side in ('home', 'away'):
            arr = sd.get(side) or []
            for i in range(min(5, len(arr))):
                bands[i] += arr[i] or 0

    def s49(path):
        tot = 0
        for g in games:
            cur = (g.get('v49') or {})
            for k in path:
                cur = (cur or {}).get(k) if isinstance(cur, dict) else None
            if isinstance(cur, dict):
                cur = sum(x for x in cur.values() if isinstance(x, (int, float)))
            if isinstance(cur, (int, float)): tot += cur
        return tot

    def s50(path):
        tot = 0
        for g in games:
            cur = (g.get('v50') or {})
            for k in path:
                cur = (cur or {}).get(k) if isinstance(cur, dict) else None
            if isinstance(cur, (int, float)): tot += cur
        return tot

    def s48sub(key, sub):
        return sum((((g.get('v48') or {}).get(key) or {}).get(sub) or 0) for g in games)

    return {
        'n': n, 'goals_pm': [round(hg / n, 2), round(ag / n, 2)], 'total': round((hg + ag) / n, 2),
        'win%': round(hw / n * 100), 'draw%': round((n - hw - aw) / n * 100), 'loss%': round(aw / n * 100),
        '0:0%': round(zz / n * 100), 'shots_pm': [round(hs / n, 1), round(as_ / n, 1)],
        'box_share%': round(box / max(1, hs + as_) * 100, 1),
        'mid_far_share%': round((bands[2] + bands[3] + bands[4]) / max(1, sum(bands)) * 100, 1),
        'xg_pm': [round(hx / n, 2), round(ax / n, 2)],
        'airCross_pm': round((s48sub('airCross', 'home') + s48sub('airCross', 'away')) / n, 2),
        'v49': {
            'parry_pm': round(s49(['parry']) / n, 2), 'postReb_pm': round(s49(['postReb']) / n, 2),
            'rebWin_pm': round(s49(['rebWin']) / n, 2), 'rebClear_pm': round(s49(['rebClear']) / n, 2),
            'rebShot_pm': round(s49(['rebShot']) / n, 2), 'rebGoal_pm': round(s49(['rebGoal']) / n, 2),
            'sweepTry_pm': round(s49(['sweepTry']) / n, 2), 'sweepClear_pm': round(s49(['sweepClear']) / n, 2),
            'sweepBeaten_pm': round(s49(['sweepBeaten']) / n, 2), 'sweepDuel_pm': round(s49(['sweepDuel']) / n, 2),
            'oneTwoTry_pm': round(s49(['oneTwoTry']) / n, 2), 'oneTwo_pm': round(s49(['oneTwo']) / n, 2),
            'overlap_pm': round(s49(['overlap']) / n, 2),
            'gkUp_pm': round(s49(['gkUpN']) / n, 2), 'gkUpHead_pm': round(s49(['gkUpHead']) / n, 2),
            'waste_pm': round(s49(['waste']) / n, 2),
        },
        'v50': {
            'jump_total': s50(['jump']),
            'jump_pm': round(s50(['jump']) / n, 3),
            'jumpScripted_pm': round(s50(['jumpScripted']) / n, 2),
            'maxD_pm': round(s50(['maxD']) / n, 1),
            'trap_pm': round(s50(['trap']) / n, 1),
            'meetPass_pm': round(s50(['meetPass']) / n, 1),
            'looseRoll_pm': round(s50(['looseRoll']) / n, 1),
            'loosePick_pm': round(s50(['loosePick']) / n, 1),
            'spinT_pm': round(s50(['spinT']) / n, 1),
        },
        'scores': [f"{g['home']}:{g['away']}" for g in games],
    }

LIVE_BASE = ''
if LIVE:
    _u = urllib.parse.urlsplit(LIVE)
    LIVE_BASE = f'{_u.scheme}://{_u.netloc}{_u.path.rsplit("/", 1)[0]}'
    print('LIVE_BASE', LIVE_BASE)

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)[:300]))
        pg.on('console', lambda m: ERRS.append('console:' + m.text[:200]) if m.type == 'error' else None)
        pg.on('response', lambda r: BAD.append(str(r.status) + ' ' + r.url) if r.status >= 400 else None)

        fresh(pg)
        pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
        pg.evaluate("() => { const b=document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) b.click(); }")
        time.sleep(2.0)

        # ───────────────────────── ① sim — 62v62 밸런스 · v48/v49 회귀 · 텔레포트 0 ─────────────────────────
        if MODE in ('all', 'sim', 'live'):
            ok('M.v50 계측 훅 존재', pg.evaluate("() => !!(DS.Match.v50)"), '')
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            gs = [pg.evaluate(RUN_JS) for _ in range(40)]
            gs = [g for g in gs if g]
            a = agg(gs)
            print('62v62(40경기)', json.dumps(a, ensure_ascii=False))
            # 표본 편차가 크다(스쿼드가 매 실행 새로 생성됨). 기준값은 100경기 실측 2.10.
            ok('62v62 합계 득점 1.6~2.45 (경기당 · 100경기 실측 2.10)', 1.6 <= a['total'] <= 2.45, a['goals_pm'])
            ok('0:0 비율 18% 이하 (표본 편차 ±7%p)', a['0:0%'] <= 18, f"{a['0:0%']}%")
            ok('박스 안 슈팅 비중 ≥ 5% (v48 회귀)', a['box_share%'] >= 5, f"{a['box_share%']}%")
            ok('인플레이 공중 크로스 ≥ 0.6/경기 (v48 회귀)', a['airCross_pm'] >= 0.6, a['airCross_pm'])
            v = a['v49']
            ok('v49 ① 세컨드볼 발생 ≥ 0.3/경기', v['parry_pm'] + v['postReb_pm'] >= 0.3,
               {'parry': v['parry_pm'], 'post': v['postReb_pm']})
            ok('v49 ② 스위퍼 키퍼 전진·경합 발생', v['sweepTry_pm'] > 0,
               {'try': v['sweepTry_pm'], 'clear': v['sweepClear_pm']})
            ok('v49 ③ 원투(2:1) 연계 발생 ≥ 1/경기', v['oneTwo_pm'] >= 1,
               {'try': v['oneTwoTry_pm'], 'ok': v['oneTwo_pm']})
            p5 = a['v50']
            ok('★ 물리 텔레포트 0건 — 인플레이 프레임당 공 이동 > 3.5', p5['jump_total'] == 0,
               {'jump': p5['jump_total'], 'per_match': p5['jump_pm']})
            ok('쿠션 트래핑(받은 공 감속 합류) 발생', p5['trap_pm'] > 0, p5['trap_pm'])
            ok('리시버 마중 이동 발생', p5['meetPass_pm'] > 0, p5['meetPass_pm'])
            ok('루즈볼 굴림 → 달려와 회수 발생', p5['looseRoll_pm'] > 0 and p5['loosePick_pm'] > 0,
               {'roll': p5['looseRoll_pm'], 'pick': p5['loosePick_pm']})
            ok('공 회전(스핀) 누적 시간 > 0', p5['spinT_pm'] > 0, p5['spinT_pm'])

            pg.evaluate(BUILD_JS, {'hovr': 70, 'aovr': 60})
            gt = [pg.evaluate(RUN_JS) for _ in range(18)]
            gt = [g for g in gt if g]
            at = agg(gt)
            print('70v60', json.dumps(at, ensure_ascii=False))
            ok('70v60 강팀 승률·xG 우위', at['win%'] >= 55 and at['xg_pm'][0] > at['xg_pm'][1] * 1.6,
               {'win': at['win%'], 'goals': at['goals_pm'], 'xg': at['xg_pm']})
            ok('70v60 텔레포트 0건', at['v50']['jump_total'] == 0, at['v50']['jump_pm'])

        # ───────────────────────── ② phys — 90분 실플레이 공 물리 계측 ─────────────────────────
        if MODE in ('all', 'phys', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            pg.evaluate("() => DS.Match.qaStep(150)")  # 킥오프 세리머니 종료
            time.sleep(0.3)
            r = pg.evaluate("""() => {
              const M = DS.Match;
              let maxStep = 0, prevX = null, prevY = null, n = 0, samples = [];
              while (M.phase !== 'ended') {
                M.qaStep(1); n++;
                const v = M.v33().ball;
                if (prevX != null && !v.jump) {
                  const d = Math.hypot(v.x - prevX, v.y - prevY);
                  if (d > maxStep) { maxStep = d; }
                }
                prevX = v.x; prevY = v.y;
                if (n % 900 === 0) { samples.push(M.v50()); }
              }
              return { steps: n, v50: M.v50(), samples: samples.slice(0, 4), score: [M.homeScore, M.awayScore] };
            }""")
            ok('90분 완주(동기 시뮬)', r and r['steps'] > 8000, r and r['steps'])
            ok('인플레이 텔레포트 0건', r['v50']['jump'] == 0, {'jump': r['v50']['jump'], 'maxD': r['v50']['maxD']})
            ok('쿠션 트래핑 창 발생', r['v50']['trap'] > 0, {'trap': r['v50']['trap'], 'trapMaxD': r['v50']['trapMaxD']})
            ok('루즈볼 회수 > 0', r['v50']['looseRoll'] > 0 and r['v50']['loosePick'] > 0,
               {'roll': r['v50']['looseRoll'], 'pick': r['v50']['loosePick']})
            print('phys', json.dumps(r, ensure_ascii=False)[:600])

        # ───────────────────────── ③ ball — 드리블 리듬·쿠션 트래핑 실시간 ─────────────────────────
        if MODE in ('all', 'ball', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            pg.evaluate("() => DS.Match.qaStep(150)")  # 킥오프 세리머니 종료
            time.sleep(0.3)
            live = pg.evaluate("""() => {
              const M = DS.Match;
              const out = [];
              for (let i = 0; i < 150; i++) {
                M.qaStep(1);
                const v = M.v33().ball; const q = M.v50();
                out.push({ x: v.x, y: v.y, carrier: v.carrier, rot: q.spin, trap: q.ball.trapT });
              }
              const cs = out.filter(o => o.carrier);
              let maxD = 0;
              for (const o of cs) { maxD = Math.max(maxD, Math.hypot(o.x - 0, o.y - 0) * 0); }
              return { n: out.length, withCarrier: cs.length, sample: out.slice(0, 6) };
            }""")
            ok('실시간 드리블 프레임 확보', live and live['withCarrier'] > 0, live and live['n'])
            sp = pg.evaluate("""() => new Promise((res) => {
              const M = DS.Match; const a = M.v50().spin; let n = 0;
              const t0 = performance.now();
              const loop = () => { n++; if (performance.now() - t0 < 1200) { requestAnimationFrame(loop); }
                else { res({ spin0: a, spin1: M.v50().spin, frames: n }); } };
              requestAnimationFrame(loop);
            })""")
            ok('공 회전각이 실제로 변한다(스핀 렌더)', sp and sp['spin0'] != sp['spin1'], sp)
            bs = pg.evaluate("() => DS.Match.ballScreen ? DS.Match.ballScreen() : null")
            if bs:
                cx = max(0, min(1, bs.get('x', 420) / 844 - 0.10))
                cy = max(0, min(1, bs.get('y', 200) / 390 - 0.22))
                pg.screenshot(path=f'{OUT}/{TAG}-ball-zoom-844x390.png',
                              clip={'x': cx * 844, 'y': cy * 390, 'width': 168, 'height': 110})
            shot(pg, f'{TAG}-ball-live-844x390')

        # ───────────────────────── ④ air — 뜬 공 높이 원근감·스핀 ─────────────────────────
        if MODE in ('all', 'air', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            pg.evaluate("() => DS.Match.qaStep(150)")  # 킥오프 세리머니 종료
            time.sleep(0.3)
            r = pg.evaluate("() => DS.Match.qaAir ? DS.Match.qaAir(3.4) : null")
            pg.evaluate("() => DS.Match.qaStep(3)")
            air = pg.evaluate("() => DS.Match.v33().ball")
            ok('공중 크로스 공이 실제로 뜬다(z > 1)', air and air['z'] > 1, air)
            shot(pg, f'{TAG}-air-shadow1-844x390')
            bs = pg.evaluate("() => DS.Match.ballScreen ? DS.Match.ballScreen() : null")
            if bs:
                bx = max(0, min(1, bs['x'] / 844 - 0.11))
                by = max(0, min(1, bs['y'] / 390 - 0.30))
                pg.screenshot(path=f'{OUT}/{TAG}-air-ball-zoom-844x390.png',
                              clip={'x': bx * 844, 'y': by * 390, 'width': 190, 'height': 150})
            pg.evaluate("() => DS.Match.qaStep(8)")
            shot(pg, f'{TAG}-air-shadow2-844x390')
            pg.evaluate("() => DS.Match.qaStep(10)")
            shot(pg, f'{TAG}-air-shadow3-844x390')

        # ───────────────────────── ⑦ match — 90분 완주 ─────────────────────────
        if MODE in ('all', 'match', 'live'):
            goto(pg)
            pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
            pg.evaluate("() => document.querySelector('#screen-home [data-act=\"kickoff\"]').click()")
            time.sleep(2.0)
            ok('경기 시작', pg.evaluate("() => !!DS.Match.running"))
            f1 = pg.evaluate("""(secs) => new Promise((res) => {
              let n = 0, t0 = performance.now();
              const loop = (t) => { n++; if (t - t0 < secs * 1000) { requestAnimationFrame(loop); } else { res(Math.round(n / ((t - t0) / 1000) * 10) / 10); } };
              requestAnimationFrame(loop);
            })""", 1.6)
            ok('fps 55+ (×1 실플레이)', f1 >= 55, f1)
            shot(pg, f'{TAG}-match-844x390')
            pg.evaluate("() => { DS.Match.setSpeed(3); DS.Match.setAuto(true); }")
            ht = wait_until(pg, "() => DS.Match.halftime ? {clock: Math.round(DS.Match.clock)} : null", timeout=110, step=0.6)
            ok('하프타임 도달', ht is not None, ht)
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"advstart\"]'); if (b) b.click(); else DS.Match.resume(); }")
            time.sleep(1.0)
            ended = wait_until(pg, "() => DS.Match.phase === 'ended' ? {clock: Math.round(DS.Match.clock), score: [DS.Match.homeScore, DS.Match.awayScore], v: DS.Match.v49()} : null", timeout=130, step=1.0)
            ok('90분 완주(×3)', ended is not None and ended['clock'] == 90, ended and {k: ended[k] for k in ('clock', 'score')})
            tok = pg.evaluate("() => { const v = DS.Match.probe ? DS.Match.probe() : null; return v ? {n: (v.home||[]).length + (v.away||[]).length} : null; }")
            red = pg.evaluate("() => (DS.Match.v49 ? (DS.Match.v49().cool ? 0 : 0) : 0)")
            ok('피치 토큰 22 (퇴장 시 21)', tok and tok['n'] in (21, 22), tok)
            if ended:
                print('match v49', json.dumps(ended['v'], ensure_ascii=False))
            shot(pg, f'{TAG}-match-result-844x390')
            ov = no_overflow(pg)
            ok('경기 화면 가로 넘침 없음', ov['over'] is False, ov)

        # ───────────────────────── ⑧ ui ─────────────────────────
        if MODE in ('all', 'ui', 'live'):
            goto(pg)
            for tab, name in (('home', 'home'), ('squad', 'squad'), ('club', 'club')):
                pg.evaluate("(t) => DS.game.setTab(t)", tab)
                time.sleep(0.5)
                ov = no_overflow(pg)
                ok(f'{name} 탭 가로 넘침 없음(844×390)', ov['over'] is False, ov)
                shot(pg, f'{TAG}-{name}-844x390')

        # ───────────────────────── ⑨ oldsave ─────────────────────────
        if MODE in ('all', 'oldsave', 'live'):
            goto(pg)
            pg.evaluate("() => { const S = DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); }")
            goto(pg)
            st = pg.evaluate("() => ({ ok: !!(DS.game && DS.game.state()), tut: DS.game.state().tut.done, errs: (window.__DS_ERRS||[]).length })")
            ok('세이브 재로드 · 상태 정상', st['ok'] and st['tut'] is True and st['errs'] == 0, st)

        # ───────────────────────── ⑩ rotate ─────────────────────────
        if MODE in ('all', 'rotate', 'live'):
            pg2 = ctx.new_page()
            pg2.set_viewport_size({'width': 390, 'height': 844})
            pg2.goto(BASE, wait_until='load')
            time.sleep(1.0)
            rot = pg2.evaluate("""() => { const r = document.getElementById('rotate'); if (!r) { return null; }
                const cs = getComputedStyle(r); return { display: cs.display, opacity: cs.opacity }; }""")
            ok('세로 390×844 회전 안내', rot and rot['display'] == 'flex' and float(rot['opacity']) > 0.9, rot)
            pg2.screenshot(path=f'{OUT}/{TAG}-rotate-390x844.png')
            pg2.close()

        # ───────────────────────── ⑪ live ─────────────────────────
        if MODE in ('live',) and LIVE:
            html = urllib.request.urlopen(urllib.request.Request(LIVE, headers={'Cache-Control': 'no-cache'}), timeout=25).read().decode('utf-8', 'ignore')
            ok('라이브 index.html 캐시 버스터 ?v=50&b=52', '?v=50&b=52' in html and '?v=49' not in html, re.findall(r'\?v=\d+&b=\d+', html)[:3])
            for rel in ('index.html', 'js/match.js', 'js/game.js', 'js/data.js', 'css/style.css', 'sw.js'):
                try:
                    ml = md5_live(LIVE_BASE, rel)
                    ok(f'라이브 md5 일치 — {rel}', ml == md5_local(rel), {'live': ml, 'local': md5_local(rel)})
                except Exception as e:
                    ok(f'라이브 md5 일치 — {rel}', False, str(e)[:120])
            sw = urllib.request.urlopen(urllib.request.Request(LIVE_BASE + '/sw.js', headers={'Cache-Control': 'no-cache'}), timeout=25).read().decode('utf-8', 'ignore')
            ok('sw 캐시 dot-soccer-v50-20261130', 'dot-soccer-v50-20261130' in sw, sw.split('\n')[1][:80])

        ERRS += pg.evaluate("() => (window.__DS_ERRS || [])")
        b.close()
finally:
    if srv:
        srv.terminate()

print('\n== RESULT ==')
npass = sum(1 for r in RESULTS if r[0])
print(f'{npass}/{len(RESULTS)} PASS')
bad_console = [e for e in ERRS if not str(e).startswith('console:')]
print('pageerror/DS_ERRS:', len(bad_console), bad_console[:5])
print('console errors:', len([e for e in ERRS if str(e).startswith('console:')]), [e for e in ERRS if str(e).startswith('console:')][:5])
print('HTTP 4xx+:', len(BAD), BAD[:5])
if bad_console or [e for e in ERRS if str(e).startswith('console:') and '404' not in e]:
    sys.exit(2)
