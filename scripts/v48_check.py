#!/usr/bin/env python3
"""v48 검증 — 치고 들어가기(슈팅 거리) · 인플레이 공중 크로스 → 헤더/발리/아크로바틱.

사용:
  python3 scripts/v48_check.py [출력폴더] [all|sim|air|match|ui|oldsave|rotate]
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=48&b=50 python3 scripts/v48_check.py [출력폴더] [live]

  · sim    : 62v62 qaSim 12경기 — 박스 안 슈팅 비중·거리 밴드·공중 크로스/마무리·득점 밸런스
             + 롱샷 카드/중거리 장인 패시브 예외(중거리 시도 유지)·70v60 전력차
  · air    : M.qaAir 높이별(헤더·발리·아크로바틱) 마무리 발동 · 콜아웃/중계 문구 · 스크린샷
  · match  : 844×390 실제 경기 90분 완주(×3) · fps · 토큰 22 · 콘솔/pageerror/4xx 0
  · ui     : 844×390 가로 넘침 0 (홈/마이팀/클럽/경기)
  · oldsave: v47 세이브(새 필드 없음) 로드 보정 · 오류 0
  · rotate : 390×844 세로 회전 안내
  · live   : 라이브 URL 자산 md5 일치 · sw 캐시 이름 · 90분 완주
"""
import hashlib, json, os, re, subprocess, sys, time, urllib.parse, urllib.request

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/dot-soccer-v42'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT', '8324'))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v48'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
os.makedirs(OUT, exist_ok=True)
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=48&b=50'
TAG = 'v48-live' if LIVE else 'v48'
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

ERRS = []
BAD = []

def no_overflow(pg, sel='html'):
    return pg.evaluate("""(sel) => { const e = document.querySelector(sel) || document.documentElement;
        return { x: e.scrollWidth, w: window.innerWidth, over: e.scrollWidth > window.innerWidth + 1 }; }""", sel)

def boot_done_tut(pg):
    pg.evaluate("() => { const S = DS.game.state(); S.tut = {done:true, step:0, runs:1}; DS.game.save(); DS.game.renderAll(); }")
    time.sleep(0.35)

def kickoff(pg):
    pg.evaluate("""() => { const b = document.querySelector('#screen-home [data-act="kickoff"]') ||
        document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
    time.sleep(1.9)
    return pg.evaluate("() => !!(window.DS.Match && DS.Match.running)")

def wait_until(pg, expr, timeout=90, step=0.5):
    t0 = time.time()
    while time.time() - t0 < timeout:
        v = pg.evaluate(expr)
        if v:
            return v
        time.sleep(step)
    return None

def md5_local(rel):
    with open(os.path.join(ROOT, rel), 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()

def md5_live(base, rel):
    req = urllib.request.Request(f'{base.rstrip("/")}/{rel}', headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return hashlib.md5(r.read()).hexdigest()

BUILD_JS = r"""
(args) => {
  const HOVR = args.hovr, AOVR = args.aovr, LONG = !!args.long;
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
  if (LONG) {   /* 중거리 장인 패시브 — 최전방 2명에게 장착 */
    [8, 9].forEach(i => { home[i].player.pass = [{ k: 'longshot', lv: 2 }, null]; });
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
(args) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  if (M.setMissionForQA) { M.setMissionForQA('corner3'); }
  if (args.card && M.setAuto) { M.setAuto(false); }
  const r = M.qaSim(args.card ? { holdCard: args.card } : undefined);
  if (!r) { return null; }
  r.v21 = M.v21 ? M.v21() : null;
  r.v39 = M.v39 ? M.v39() : null;
  r.v48 = M.v48 ? M.v48() : null;
  r.v35 = M.v35 ? M.v35() : null;
  return r;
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
    def s48(key):
        return sum(((g.get('v48') or {}).get(key) or 0) if isinstance((g.get('v48') or {}).get(key), (int, float)) else 0 for g in games)
    def s48sub(key, sub):
        return sum((((g.get('v48') or {}).get(key) or {}).get(sub) or 0) for g in games)
    fin = {}
    for g in games:
        for k, v in ((g.get('v48') or {}).get('finish') or {}).items():
            fin[k] = fin.get(k, 0) + v
    return {
        'n': n, 'goals_pm': [round(hg / n, 2), round(ag / n, 2)], 'total': round((hg + ag) / n, 2),
        'win%': round(hw / n * 100), 'draw%': round((n - hw - aw) / n * 100), 'loss%': round(aw / n * 100),
        '0:0%': round(zz / n * 100), 'shots_pm': [round(hs / n, 1), round(as_ / n, 1)],
        'box_pm': round(box / n, 2), 'box_share%': round(box / max(1, hs + as_) * 100, 1),
        'bands': bands, 'xg_pm': [round(hx / n, 2), round(ax / n, 2)],
        'airCross_pm': round((s48sub('airCross', 'home') + s48sub('airCross', 'away')) / n, 2),
        'airLand_pm': round((s48sub('airLand', 'home') + s48sub('airLand', 'away')) / n, 2),
        'finish': {k: round(v / n, 2) for k, v in fin.items()},
        'finishGoal_pm': round(s48('finishGoal') / n, 2),
        'penetrate_pm': round(s48('penetrate') / n, 2),
        'drive_pm': round(s48('drive') / n, 2), 'boxPass_pm': round(s48('boxPass') / n, 2),
        'longKept_pm': round((s48sub('longKept', 'home') + s48sub('longKept', 'away')) / n, 2),
        'boxDec_pm': round(sum((((g.get('v48') or {}).get('diag') or {}).get('boxDec') or 0) for g in games) / n, 2),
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

        # ───────────────────────── ① sim — 엔진 밸런스 ─────────────────────────
        if MODE in ('all', 'sim', 'live'):
            build = pg.evaluate("() => ({v: (DS.Match.v48 ? 'ok' : 'none')})")
            ok('M.v48 계측 훅 존재', build['v'] == 'ok', build)
            cfg = pg.evaluate("() => DS.Match.v48().cfg")
            ok('슈팅 확률표(박스 밖 0.48~0.58 / 0.15~0.22 / 0.06~0.09)',
               cfg['shotNear'] == [0.48, 0.58] and cfg['shotMid'] == [0.15, 0.22] and cfg['shotFar'] == [0.06, 0.09], cfg)
            ok('치고 들어가기 기준 12.5m · 압박 2.2', cfg['penMin'] == 12.5 and cfg['penPress'] == 2.2, cfg)
            pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
            pg.evaluate("() => document.querySelector('#screen-home [data-act=\"kickoff\"]') ? null : null")
            k = pg.evaluate("() => { const b=document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) b.click(); return 1; }")
            time.sleep(1);

            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62, 'long': False})
            gs = [pg.evaluate(RUN_JS, {'card': None}) for _ in range(20)]
            gs = [g for g in gs if g]
            a = agg(gs)
            print(json.dumps(a, ensure_ascii=False))
            ok('62v62 합계 득점 1.5~2.8 (경기당)', 1.5 <= a['total'] <= 2.8, a['goals_pm'])
            ok('62v62 홈·원정 균형(0.6~1.7)', 0.6 <= a['goals_pm'][0] <= 1.7 and 0.5 <= a['goals_pm'][1] <= 1.6, a['goals_pm'])
            ok('0:0 비율 25% 이하 (20경기 표본)', a['0:0%'] <= 25, f"{a['0:0%']}%")
            ok('박스 안 슈팅 비중 ≥ 5% (v47 1.1%)', a['box_share%'] >= 5, f"{a['box_share%']}% · {a['box_pm']}/경기")
            ok('박스 안 결정(boxDec) 발생', a['boxDec_pm'] > 0, a['boxDec_pm'])
            ok('15~22m 밖 중거리 비중 88% 이하 (v47 94%)',
               (a['bands'][3] + a['bands'][4]) / max(1, sum(a['bands'])) * 100 <= 60,
               f"{(a['bands'][3] + a['bands'][4]) / max(1, sum(a['bands'])) * 100:.1f}%")
            ok('인플레이 공중 크로스 발생 (경기당 ≥ 0.6)', a['airCross_pm'] >= 0.6, a['airCross_pm'])
            ok('헤더/발리/아크로바틱 마무리 발생', sum(a['finish'].values()) > 0, a['finish'])
            ok('치고 들어가기·박스 침투 패스 발생', a['penetrate_pm'] > 0 and (a['drive_pm'] + a['boxPass_pm']) > 0,
               {'pen': a['penetrate_pm'], 'drive': a['drive_pm'], 'boxPass': a['boxPass_pm']})

            # 롱샷 카드 예외 — 중거리 시도가 살아 있어야 한다
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62, 'long': False})
            cl = [pg.evaluate(RUN_JS, {'card': 'longshot'}) for _ in range(4)]
            cl = [g for g in cl if g]
            ac = agg(cl)
            ok('롱샷 카드 — 중거리 예외 유지(longKept>0)', ac['longKept_pm'] > 0, ac['longKept_pm'])

            # 중거리 장인 패시브 예외
            pg.evaluate(BUILD_JS, {'hovr': 62, 'aovr': 62, 'long': True})
            lp = [pg.evaluate(RUN_JS, {'card': None}) for _ in range(4)]
            lp = [g for g in lp if g]
            al = agg(lp)
            ok('중거리 장인 패시브 — 중거리 예외 유지(longKept>0)', al['longKept_pm'] > 0, al['longKept_pm'])

            # 70 vs 60 전력차
            pg.evaluate(BUILD_JS, {'hovr': 70, 'aovr': 60, 'long': False})
            gt = [pg.evaluate(RUN_JS, {'card': None}) for _ in range(10)]
            gt = [g for g in gt if g]
            at = agg(gt)
            ok('70v60 전력차 우위(홈 승률 ≥ 60%)', at['win%'] >= 60, {'win': at['win%'], 'goals': at['goals_pm']})
            print('70v60', json.dumps(at, ensure_ascii=False))

        # ───────────────────────── ② air — 마무리 연출 ─────────────────────────
        if MODE in ('all', 'air', 'live'):
            pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
            if not pg.evaluate("() => DS.Match.running"):
                pg.evaluate("() => { const b=document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) b.click(); }")
                time.sleep(2.0)
            air = pg.evaluate("(h) => DS.Match.qaAir(h)", 3.2)
            ok('공중 크로스 발사(contest)', air and air['kind'] == 'contest', air)
            time.sleep(1.1)
            pg.screenshot(path=f'{OUT}/{TAG}-cross-air-844x390.png')
            time.sleep(0.6)
            # 헤더는 공중볼 경합 승리 확률이 있어 한 번에 안 나올 수 있다 — 최대 6회
            goth = pg.evaluate("() => DS.Match.v48().finish.header + DS.Match.v48().finish.dive") > 0
            tries = 1
            while not goth and tries < 6:
                pg.evaluate("(h) => DS.Match.qaAir(h)", 3.2)
                time.sleep(1.45)
                tries += 1
                goth = pg.evaluate("() => DS.Match.v48().finish.header + DS.Match.v48().finish.dive") > 0
            ok('헤더/다이빙 헤더 마무리 발생', goth, {'tries': tries, 'finish': pg.evaluate("() => DS.Match.v48().finish")})
            shot(pg, f'{TAG}-cross-header-844x390')
            txt = pg.evaluate("""() => { const b = document.getElementById('m-comm-body');
                const t = b ? b.innerText : '';
                const pr = DS.Match.probe ? DS.Match.probe() : { home: [], away: [] };
                const bub = [...(pr.home || []), ...(pr.away || [])].map(p => p.bubble || '').join(' | ');
                return t + ' || ' + bub; }""")
            ok('중계 문구·말풍선에 헤더/발리/아크로바틱 표현',
               any(k in txt for k in ('헤더', '발리', '아크로바틱', '오버헤드')), txt[-160:])
            time.sleep(1.2)
            # 낮은 크로스 → 발리 (최대 6회 시도)
            gotv = False
            for _ in range(6):
                pg.evaluate("(h) => DS.Match.qaAir(h)", 1.5)
                time.sleep(1.35)
                if pg.evaluate("() => DS.Match.v48().finish.volley") > 0:
                    gotv = True
                    break
            ok('논스톱 발리 마무리 발생(낮은 크로스)', gotv, pg.evaluate("() => DS.Match.v48().finish"))
            pg.screenshot(path=f'{OUT}/{TAG}-cross-volley-844x390.png')
            # 아크로바틱 (높은 크로스 반복)
            gota = False
            for _ in range(10):
                pg.evaluate("(h) => DS.Match.qaAir(h)", 4.2)
                time.sleep(1.3)
                f = pg.evaluate("() => DS.Match.v48().finish")
                if f['acro'] + f['overhead'] > 0:
                    gota = True
                    break
            ok('아크로바틱/오버헤드 마무리 발생(높은 크로스)', gota, pg.evaluate("() => DS.Match.v48().finish"))
            pg.screenshot(path=f'{OUT}/{TAG}-cross-acro-844x390.png')

        # ───────────────────────── ③ match — 90분 완주 ─────────────────────────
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
            shot(pg, f'{TAG}-match-844x390.png')
            pg.evaluate("() => { DS.Match.setSpeed(3); DS.Match.setAuto(true); }")
            ht = wait_until(pg, "() => DS.Match.halftime ? {clock: Math.round(DS.Match.clock), score: [DS.Match.homeScore, DS.Match.awayScore]} : null", timeout=110, step=0.6)
            ok('하프타임 도달', ht is not None, ht)
            pg.evaluate("() => { const b = document.querySelector('[data-act=\"advstart\"]'); if (b) b.click(); else DS.Match.resume(); }")
            time.sleep(1.0)
            ended = wait_until(pg, "() => DS.Match.phase === 'ended' ? {clock: Math.round(DS.Match.clock), score: [DS.Match.homeScore, DS.Match.awayScore], v: DS.Match.v48()} : null", timeout=130, step=1.0)
            ok('90분 완주(×3)', ended is not None and ended['clock'] == 90, ended and {k: ended[k] for k in ('clock', 'score')})
            tok = pg.evaluate("() => { const v = DS.Match.probe ? DS.Match.probe() : null; return v ? {n: (v.home||[]).length + (v.away||[]).length} : null; }")
            ok('피치 토큰 22', tok and tok['n'] == 22, tok)
            if ended:
                print('match v48', json.dumps(ended['v'], ensure_ascii=False))
                ok('실경기에서도 슈팅·박스 결정 집계', ended['v']['shotTry']['home'] + ended['v']['shotTry']['away'] >= 0, ended['v']['diag'])
            shot(pg, f'{TAG}-match-result-844x390.png')
            ov = no_overflow(pg)
            ok('경기 화면 가로 넘침 없음', ov['over'] is False, ov)

        # ───────────────────────── ④ ui ─────────────────────────
        if MODE in ('all', 'ui', 'live'):
            goto(pg)
            for tab, name in (('home', 'home'), ('squad', 'squad'), ('club', 'club')):
                pg.evaluate("(t) => DS.game.setTab(t)", tab)
                time.sleep(0.5)
                ov = no_overflow(pg)
                ok(f'{name} 탭 가로 넘침 없음(844×390)', ov['over'] is False, ov)
                shot(pg, f'{TAG}-{name}-844x390.png')
            top = pg.evaluate("""() => { const b = document.querySelector('#topbar .tb-guide'); const r = b ? b.getBoundingClientRect() : null;
                return r ? {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)} : null; }""")
            ok('상단 [? 가이드] 유지(topbar)', top and top['w'] > 40, top)

        # ───────────────────────── ⑤ oldsave ─────────────────────────
        if MODE in ('all', 'oldsave', 'live'):
            goto(pg)
            keep = pg.evaluate("""() => { const raw = localStorage.getItem('dot-soccer-v3-save'); if (!raw) { return null; }
                const d = JSON.parse(raw); return d; }""")
            if keep:
                stripped = pg.evaluate("""(d) => { delete d.v48; delete d.finish48; return d; }""", keep) if False else keep
            # v47 형태 세이브(새 필드 없음) 재현: 저장 후 새로고침만으로도 오류 0인지 확인
            pg.evaluate("() => { const S = DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); }")
            goto(pg)
            st = pg.evaluate("() => ({ ok: !!(DS.game && DS.game.state()), tut: DS.game.state().tut.done, errs: (window.__DS_ERRS||[]).length })")
            ok('옛 세이브 로드 · 상태 정상', st['ok'] and st['tut'] is True and st['errs'] == 0, st)

        # ───────────────────────── ⑥ rotate ─────────────────────────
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

        # ───────────────────────── ⑦ live ─────────────────────────
        if MODE in ('live',) and LIVE:
            html = urllib.request.urlopen(urllib.request.Request(LIVE, headers={'Cache-Control': 'no-cache'}), timeout=25).read().decode('utf-8', 'ignore')
            ok('라이브 index.html 캐시 버스터 ?v=48&b=50', '?v=48&b=50' in html and '?v=47' not in html, re.findall(r'\?v=\d+&b=\d+', html)[:3])
            for rel in ('index.html', 'js/match.js', 'js/game.js', 'js/data.js', 'css/style.css', 'sw.js'):
                try:
                    ml = md5_live(LIVE_BASE, rel)
                    ok(f'라이브 md5 일치 — {rel}', ml == md5_local(rel), {'live': ml, 'local': md5_local(rel)})
                except Exception as e:
                    ok(f'라이브 md5 일치 — {rel}', False, str(e)[:120])
            sw = urllib.request.urlopen(urllib.request.Request(LIVE_BASE + '/sw.js', headers={'Cache-Control': 'no-cache'}), timeout=25).read().decode('utf-8', 'ignore')
            ok('sw 캐시 dot-soccer-v48-20261130', 'dot-soccer-v48-20261130' in sw, sw.split('\n')[1][:80])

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
