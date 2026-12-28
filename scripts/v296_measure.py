#!/usr/bin/env python3
"""v296 측정 — 능력치/포메이션·전술/코너 수비 실측 (v295 전후 비교용)."""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9987'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v296m_v97', os.path.join(HERE, 'v97_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def run_matches(pg, specs):
    out = []
    for sp in specs:
        pg.evaluate("""(a) => { (%s)(a.seed); return (%s)(a); }""" % (V97.SEED, V97.BUILD), sp)
        pg.evaluate("""(a) => { window.__res = null;
          const cfg = Object.assign({}, window.__B);
          cfg.seed = a.seed; cfg.deck = a.deck || [];
          cfg.onEnd = r => { window.__res = r; };
          DS.Match.qaLab(1); DS.Match.start(cfg);
          if (a.card) DS.Match.qaCard(a.card);
          DS.Match.skipToEnd(); }""", sp)
        pg.wait_for_timeout(1150)
        r = pg.evaluate("() => ({res: window.__res, lab: DS.Match.labState()})")
        res, lab = r['res'] or {}, r['lab']
        out.append({**sp, 'score': [res.get('homeScore'), res.get('awayScore')],
            'shots': lab.get('shots'), 'onTarget': lab.get('onTarget'),
            'passes': lab.get('passes'), 'passOk': lab.get('passOk'),
            'poss': lab.get('poss'), 'xg': lab.get('xg'), 'corners': lab.get('corners'),
            'intercepts': lab.get('intercepts'), 'tackles': lab.get('tackles'),
            'offsides': lab.get('offsides'), 'mu': lab.get('mu'),
            'cornerStats': lab.get('cornerStats'),
            'ratings': [x.get('rating') for x in (res.get('ratings') or [])],
            'playerStats': lab.get('playerStats')})
    return out

def agg(rows, label):
    def m(f):
        vals = [f(r) for r in rows if f(r) is not None]
        return round(statistics.mean(vals), 2) if vals else None
    def rate(side):
        vals = [100*r['passOk'][side]/r['passes'][side] for r in rows if r['passes'][side]]
        return round(statistics.mean(vals), 1) if vals else None
    print(label, 'n=%d' % len(rows),
          'score', m(lambda r: r['score'][0]), ':', m(lambda r: r['score'][1]),
          'possH', m(lambda r: r['poss']),
          'pass', m(lambda r: r['passes'][0]), ':', m(lambda r: r['passes'][1]),
          'passOk%', rate(0), ':', rate(1),
          'shots', m(lambda r: r['shots'][0]), ':', m(lambda r: r['shots'][1]),
          'onT', m(lambda r: r['onTarget'][0]), ':', m(lambda r: r['onTarget'][1]),
          'xg', m(lambda r: r['xg'][0]), ':', m(lambda r: r['xg'][1]),
          'corners', m(lambda r: r['corners'][0]), ':', m(lambda r: r['corners'][1]),
          'intc', m(lambda r: r['intercepts'][0]), ':', m(lambda r: r['intercepts'][1]),
          'tack', m(lambda r: r['tackles'][0]), ':', m(lambda r: r['tackles'][1]),
          'off', m(lambda r: r['offsides'][0]), ':', m(lambda r: r['offsides'][1]),
          'ratingSD', m(lambda r: statistics.pstdev(r['ratings']) if len(r['ratings'])>2 else None))
    cs = [r['cornerStats'] for r in rows if r.get('cornerStats')]
    if cs:
        for side in (0, 1):
            tot = {k: sum(c[side].get(k, 0) for c in cs) for k in
                   ('n','shots','onTarget','goals','clear','gkClaim','second')}
            print('  corner side', side, tot)
    return rows

def forced_corners(pg, team, n=40):
    # 같은 cfg 재사용, 시드만 바꿔 코너 강제 후 결과(슛/유효/골/점유) 수집
    sp = {'seed': 31000, 'hform': '4-4-2D', 'aform': '4-2-3-1W',
          'hovr': 70, 'aovr': 70, 'htac': 'balanced', 'atac': 'gegenpress'}
    pg.evaluate("""(a) => { (%s)(a.seed); return (%s)(a); }""" % (V97.SEED, V97.BUILD), sp)
    rows = []
    for i in range(n):
        pg.evaluate("""(a) => { window.__res = null;
          const cfg = Object.assign({}, window.__B); cfg.seed = a.seed;
          cfg.onEnd = r => { window.__res = r; };
          DS.Match.qaLab(1); DS.Match.start(cfg); DS.Match.setSpeed(48);
          window.__before = DS.Match.labState();
          DS.Match.qaSetpiece('corner', a.team); }""", {'seed': 31000 + i * 37, 'team': team})
        # 세트피스 종료 + 크로스/슛 해소까지 대기
        for _ in range(60):
            pg.wait_for_timeout(100)
            st = pg.evaluate("() => DS.Match.labState()")
            if not st.get('setpiece') and st['minute'] > 2:
                break
        pg.wait_for_timeout(350)
        r = pg.evaluate("() => ({b: window.__before, a: DS.Match.labState()})")
        b, a = r['b'], r['a']
        rows.append({'team': team,
            'dShots': a['shots'][team] - b['shots'][team],
            'dOn': a['onTarget'][team] - b['onTarget'][team],
            'dGoals': a['score'][team] - b['score'][team],
            'atkBox': (a.get('setpiece') or {}).get('atkBox'),
            'cornerStats': a.get('cornerStats')})
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
    tot = {k: sum(r[k] for r in rows) for k in ('dShots', 'dOn', 'dGoals')}
    print('forced corner team', team, 'n=%d' % n, tot,
          'shotRate', round(tot['dShots']/n, 2), 'onRate', round(tot['dOn']/n, 2),
          'goalRate', round(tot['dGoals']/n, 3))
    return rows

def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'run'
    errs = []
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(2000)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        print('matchup 4-4-2D vs 4-2-3-1W',
              pg.evaluate("() => DS.Match.labMatchup('4-4-2D','4-2-3-1W')"),
              pg.evaluate("() => DS.Match.labMatchup('4-2-3-1W','4-4-2D')"))
        base = {'hform': '4-4-2D', 'aform': '4-2-3-1W', 'htac': 'balanced'}
        seeds = [12000 + i * 61 for i in range(16)]
        groups = {}
        # 능력치: 홈 62/70/78 vs 원정 70 (같은 시드·포메이션·전술)
        for hovr in (62, 70, 78):
            specs = [{**base, 'seed': s, 'hovr': hovr, 'aovr': 70, 'atac': 'gegenpress'}
                     for s in seeds]
            groups['ability%d' % hovr] = agg(run_matches(pg, specs), 'ability homeOVR%d' % hovr)
        # 전술: 원정 게겐 vs 균형 (동등)
        for atac in ('balanced', 'gegenpress'):
            specs = [{**base, 'seed': s, 'hovr': 70, 'aovr': 70, 'atac': atac}
                     for s in seeds]
            groups['atac_' + atac] = agg(run_matches(pg, specs), 'awayStyle ' + atac)
        # 카드: 킥오프 직후 보급 짧은 패스 (지속 16시뮬초라 효과는 초반만 — 방향 확인)
        for card in (None, 'bpass', 'bguard'):
            specs = [{**base, 'seed': s, 'hovr': 70, 'aovr': 70,
                      'atac': 'gegenpress', 'deck': ['bpress', 'bguard', 'bpass'],
                      'card': card} for s in seeds[:8]]
            groups['card_' + str(card)] = agg(run_matches(pg, specs), 'card ' + str(card))
        groups['cornerAway'] = forced_corners(pg, 1, 40)
        groups['cornerHome'] = forced_corners(pg, 0, 40)
        print('errs', errs)
        with open(os.path.join(os.path.dirname(REPO), 'dot-soccer-v296-measure-%s.json' % tag), 'w') as fh:
            json.dump({'groups': groups, 'errs': errs}, fh, ensure_ascii=False, indent=1, default=str)
        br.close()

if __name__ == '__main__':
    main()
