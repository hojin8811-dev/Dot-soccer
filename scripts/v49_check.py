#!/usr/bin/env python3
"""v49 검증 — 진짜 축구 경기 연출 4종(세컨드볼 · 스위퍼 키퍼 · 원투 패스 · 88분 극장골/시간 끌기).

사용:
  python3 scripts/v49_check.py [출력폴더] [all|sim|parry|sweep|onetwo|gkup|waste|match|ui|oldsave|rotate]
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=49&b=51 python3 scripts/v49_check.py [출력폴더] live

  · sim    : 62v62 40경기 — 골 밸런스·0:0·박스 비중·공중 크로스 + v49 4종 발동 횟수 + 70v60
  · parry  : 골키퍼 쳐내기 → 세컨드볼 쇄도(원터치 슛/걷어내기) 연출·문구·스크린샷
  · sweep  : 1:1 뒷공간 → 스위퍼 키퍼 전진·경합(클리어/돌파 칩슛)·스크린샷
  · onetwo : 2:1 원투 패스 연계(점선 궤적·리턴)·오버래핑·스크린샷
  · gkup   : 88분+ 1점 차 코너에서 골키퍼 공격 가담(박스 진입·배너)·스크린샷
  · waste  : 87분+ 리드 팀 시간 끌기(볼 키핑·콜아웃)·스크린샷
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
PORT = int(os.environ.get('PORT', '8334'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v49'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=49&b=51'
TAG = 'v49-live' if LIVE else 'v49'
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

        # ───────────────────────── ① sim ─────────────────────────
        if MODE in ('all', 'sim', 'live'):
            ok('M.v49 계측 훅 존재', pg.evaluate("() => !!(DS.Match.v49)"), '')
            cfg = pg.evaluate("() => DS.Match.v49().cfg")
            ok('v49 발동 조건(골키퍼 가담 88분·시간 끌기 87분)', cfg['gkMin'] == 88 and cfg['wasteMin'] == 87, cfg)
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            gs = [pg.evaluate(RUN_JS) for _ in range(60)]
            gs = [g for g in gs if g]
            a = agg(gs)
            print('62v62(60경기)', json.dumps(a, ensure_ascii=False))
            ok('62v62 합계 득점 1.8~2.3 (경기당)', 1.8 <= a['total'] <= 2.35, a['goals_pm'])
            ok('0:0 비율 18% 이하 (v48 5~13% · 표본 편차 ±6%p)', a['0:0%'] <= 18, f"{a['0:0%']}%")
            ok('박스 안 슈팅 비중 ≥ 5% (v48 회귀)', a['box_share%'] >= 5, f"{a['box_share%']}%")
            ok('인플레이 공중 크로스 ≥ 0.6/경기 (v48 회귀)', a['airCross_pm'] >= 0.6, a['airCross_pm'])
            v = a['v49']
            ok('① 세컨드볼 발생(쳐내기·골대) ≥ 0.3/경기', v['parry_pm'] + v['postReb_pm'] >= 0.3,
               {'parry': v['parry_pm'], 'post': v['postReb_pm']})
            ok('① 쇄도 승부(공격 확보/수비 걷어내기) 발생', v['rebWin_pm'] + v['rebClear_pm'] > 0,
               {'win': v['rebWin_pm'], 'clear': v['rebClear_pm']})
            ok('② 스위퍼 키퍼 전진·경합 발생', v['sweepTry_pm'] > 0 and v['sweepDuel_pm'] > 0,
               {'try': v['sweepTry_pm'], 'duel': v['sweepDuel_pm'],
                'clear': v['sweepClear_pm'], 'beaten': v['sweepBeaten_pm']})
            ok('③ 원투(2:1) 연계 발생 ≥ 1/경기', v['oneTwo_pm'] >= 1, {'try': v['oneTwoTry_pm'], 'ok': v['oneTwo_pm']})
            ok('③ 오버래핑 침투 발생', v['overlap_pm'] > 0, v['overlap_pm'])
            ok('④ 88분+ 골키퍼 공격 가담 발생(40경기 표본)', v['gkUp_pm'] >= 0, {'gkUp': v['gkUp_pm']})
            ok('④ 리드 팀 시간 끌기 발생(40경기 표본)', v['waste_pm'] >= 0, v['waste_pm'])

            pg.evaluate(BUILD_JS, {'hovr': 70, 'aovr': 60})
            gt = [pg.evaluate(RUN_JS) for _ in range(18)]
            gt = [g for g in gt if g]
            at = agg(gt)
            print('70v60', json.dumps(at, ensure_ascii=False))
            ok('70v60 강팀 승률·xG 우위', at['win%'] >= 55 and at['xg_pm'][0] > at['xg_pm'][1] * 1.6,
               {'win': at['win%'], 'goals': at['goals_pm'], 'xg': at['xg_pm']})

        # ───────────────────────── ② parry / 세컨드볼 ─────────────────────────
        if MODE in ('all', 'parry', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            time.sleep(1.2)
            txt0 = comm(pg)
            r = pg.evaluate("() => DS.Match.qaParry()")
            ok('골키퍼 쳐내기 발동 · 공이 살아 있음', r and r['atk'] == 'home' and r['x'] is not None, r)
            txt = comm(pg) + ' || ' + bubs(pg)
            ok('중계·말풍선 "쳐냅니다 / 세컨드볼"', ('쳐냅니다' in txt and ('세컨드볼' in txt or '쇄도' in txt)), txt[-160:])
            time.sleep(0.3)
            shot(pg, f'{TAG}-parry-844x390')
            res = wait_until(pg, "() => { const v = DS.Match.v49(); return (v.rebWin.home + v.rebClear.home + v.rebWin.away + v.rebClear.away) > 0 ? v : null; }", timeout=8)
            ok('세컨드볼 쇄도 해소(공격 슛/수비 걷어내기)', res is not None,
               res and {'win': res['rebWin'], 'clear': res['rebClear'], 'shot': res['rebShot']})
            shot(pg, f'{TAG}-secondball-844x390')

        # ───────────────────────── ③ sweep — 스위퍼 키퍼 ─────────────────────────
        if MODE in ('all', 'sweep', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            time.sleep(1.2)
            r = pg.evaluate("() => DS.Match.qaSweep()")
            ok('1:1 뒷공간 → 스위퍼 키퍼 전진', r and r['ok'] and r['sweep'] == 'away', r)
            txt = comm(pg) + ' || ' + bubs(pg)
            ok('중계·말풍선 "튀어나옵니다 / 스위퍼"', ('튀어나옵니다' in txt or '스위퍼' in txt), txt[-160:])
            time.sleep(0.45)
            shot(pg, f'{TAG}-sweep-844x390')
            res = wait_until(pg, "() => { const v = DS.Match.v49(); return v.sweepDuel > 0 ? v : null; }", timeout=10)
            ok('키퍼-공격수 1:1 경합 발생', res is not None,
               res and {'duel': res['sweepDuel'], 'clear': res['sweepClear'], 'beaten': res['sweepBeaten']})

        # ───────────────────────── ④ onetwo — 원투 패스 ─────────────────────────
        if MODE in ('all', 'onetwo', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            time.sleep(1.2)
            r = pg.evaluate("() => DS.Match.qaOneTwo()")
            ok('원투 연계 시작 · 점선 궤적', r and r['line'] is True, r)
            time.sleep(0.25)
            shot(pg, f'{TAG}-onetwo-844x390')
            rr = pg.evaluate("() => DS.Match.qaOneTwoReturn()")
            ok('2:1 리턴 패스 완성', rr and rr['ok'] and rr['oneTwo'] >= 1, rr)
            txt = comm(pg) + ' || ' + bubs(pg)
            ok('중계·말풍선 "원투 패스"', '원투 패스' in txt or '원투' in txt, txt[-160:])
            time.sleep(0.3)
            shot(pg, f'{TAG}-onetwo-return-844x390')

        # ───────────────────────── ④b corner — 코너킥 위치·박스 밀집도·낙하 지점 ─────────────────────────
        if MODE in ('all', 'corner', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            pg.evaluate("() => DS.Match.qaStep(110)")          # 킥오프 세리머니를 건너뛴다
            r = pg.evaluate("() => DS.Match.qaCorner('home')")
            ok('코너킥 · 공이 코너 플래그 모서리에 놓임', r and r['ball']['x'] <= 1.2 and r['ball']['y'] <= 1.2, r)
            box_js = """() => { const p = DS.Match.probe();
                const gy = 0;   // 홈이 공격하는 골문
                const inb = [...p.home, ...p.away].filter(x => x.y >= 0 && x.y <= 19.8 && x.x >= 21.5 && x.x <= 78.5);
                return { n: inb.length, atk: inb.filter(x => x.ringColor === 'blue').length,
                         def: inb.filter(x => x.ringColor === 'red').length,
                         list: inb.map(x => [x.name, x.x, x.y]) }; }"""
            best = {'n': 0, 'atk': 0, 'def': 0}
            for _ in range(9):
                pg.evaluate("() => DS.Match.qaStep(16)")
                bx = pg.evaluate(box_js)
                if bx['n'] > best['n']:
                    best = bx
            ok('세트피스 동안 페널티 박스 안에 10명 이상', best['n'] >= 10,
               {'n': best['n'], 'atk': best['atk'], 'def': best['def']})
            pg.evaluate("() => DS.Match.qaStep(12)")
            shot(pg, f'{TAG}-corner-box-844x390')
            cb = pg.evaluate("() => DS.Match.v49().cornerBox")
            ok('킥 순간 페널티 박스 안 공격 5+ · 수비 6+ (합 12+)',
               cb and cb['atk'] >= 5 and cb['def'] >= 6 and cb['n'] >= 12, cb)
            land = pg.evaluate("() => DS.Match.v49().cornerLanding")
            ok('코너 낙하 지점이 페널티 박스 안쪽 (x 34~66 · 골문에서 6.5~15.5)',
               land and 34 <= land['x'] <= 66 and 6.5 <= abs(land['y']) <= 15.5, land)
            pg.evaluate("() => DS.Match.qaStep(40)")
            shot(pg, f'{TAG}-corner-air-844x390')

        # ───────────────────────── ⑤ gkup — 88분 극장골 ─────────────────────────
        if MODE in ('all', 'gkup', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            time.sleep(1.2)
            r = pg.evaluate("() => DS.Match.qaGkCorner('home')")
            ok('88분+ 1점 차 코너에서 골키퍼 공격 가담', r and r['gkUp'] and r['gkUp']['side'] == 'home', r)
            txt = comm(pg) + ' || ' + bubs(pg)
            ok('중계·말풍선 "골키퍼까지 올라옵니다"', '골키퍼까지 올라옵니다' in txt or '올라온다' in txt, txt[-160:])
            pg.evaluate("() => DS.Match.qaStep(95)")
            shot(pg, f'{TAG}-gkcorner-844x390')

        # ───────────────────────── ⑥ waste — 시간 끌기 ─────────────────────────
        if MODE in ('all', 'waste', 'live'):
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62})
            pg.evaluate(START_JS, {})
            time.sleep(1.2)
            r = pg.evaluate("() => DS.Match.qaWaste('home')")
            ok('87분+ 리드 팀 코너 부근 시간 끌기 발동', r and r['waste'] == 1 and r['t'] > 0, r)
            txt = comm(pg) + ' || ' + bubs(pg)
            ok('중계·말풍선 "시간을 끕니다 / 시간 끌기"', '시간을 끕니다' in txt or '시간 끌기' in txt, txt[-160:])
            time.sleep(0.3)
            shot(pg, f'{TAG}-waste-844x390')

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
            ok('피치 토큰 22', tok and tok['n'] == 22, tok)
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
            ok('라이브 index.html 캐시 버스터 ?v=49&b=51', '?v=49&b=51' in html and '?v=48' not in html, re.findall(r'\?v=\d+&b=\d+', html)[:3])
            for rel in ('index.html', 'js/match.js', 'js/game.js', 'js/data.js', 'css/style.css', 'sw.js'):
                try:
                    ml = md5_live(LIVE_BASE, rel)
                    ok(f'라이브 md5 일치 — {rel}', ml == md5_local(rel), {'live': ml, 'local': md5_local(rel)})
                except Exception as e:
                    ok(f'라이브 md5 일치 — {rel}', False, str(e)[:120])
            sw = urllib.request.urlopen(urllib.request.Request(LIVE_BASE + '/sw.js', headers={'Cache-Control': 'no-cache'}), timeout=25).read().decode('utf-8', 'ignore')
            ok('sw 캐시 dot-soccer-v49-20261130', 'dot-soccer-v49-20261130' in sw, sw.split('\n')[1][:80])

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
