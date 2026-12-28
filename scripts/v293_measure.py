#!/usr/bin/env python3
"""v293 측정 — 동등 전력 표본 붕괴 점검 (대량 득실/롱볼/쏠림/미션 빈도)."""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util, statistics
sys.path.insert(0, os.path.expanduser('~/.local/lib/python3.12/site-packages'))
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9983'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v293_v97', os.path.join(HERE, 'v97_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def run_matches(pg, specs):
    out = []
    for sp in specs:
        pg.evaluate("""(a) => { (%s)(a.seed); return (%s)(a); }""" % (V97.SEED, V97.BUILD), sp)
        pg.evaluate("""() => { window.__res = null;
          const cfg = Object.assign({}, window.__B);
          cfg.seed = %d; cfg.onEnd = r => { window.__res = r; };
          DS.Match.qaLab(1); DS.Match.start(cfg); DS.Match.skipToEnd(); }""" % sp['seed'])
        pg.wait_for_timeout(1150)
        r = pg.evaluate("""() => ({res: window.__res, lab: DS.Match.labState()})""")
        res, lab = r['res'] or {}, r['lab']
        out.append({
            'h': sp['hform'], 'a': sp['aform'], 'hovr': sp['hovr'], 'aovr': sp['aovr'],
            'score': [res.get('homeScore'), res.get('awayScore')],
            'shots': lab.get('shots'), 'onTarget': lab.get('onTarget'),
            'passes': lab.get('passes'), 'poss': lab.get('poss'),
            'xg': lab.get('xg'), 'corners': lab.get('corners'),
            'sp': lab.get('spCount'), 'mission': lab.get('mission'),
            'sentOff': lab.get('sentOff'), 'cautions': len(lab.get('cautions') or []),
        })
    return out

def agg(rows, label):
    def m(f):
        vals = [f(r) for r in rows if f(r) is not None]
        return round(statistics.mean(vals), 2) if vals else None
    goals = [sum(r['score']) for r in rows]
    print(label, 'n=%d' % len(rows),
          '득실합', m(lambda r: sum(r['score'])),
          '홈득점', m(lambda r: r['score'][0]), '원정득점', m(lambda r: r['score'][1]),
          '슛', m(lambda r: sum(r['shots'])), '유효', m(lambda r: sum(r['onTarget'])),
          '패스', m(lambda r: sum(r['passes'])), '점유홈', m(lambda r: r['poss']),
          'xG합', m(lambda r: sum(r['xg'])), '코너', m(lambda r: sum(r['corners'])),
          '6골+', sum(1 for g in goals if g >= 6), '0골', sum(1 for g in goals if g == 0),
          '3골차+', sum(1 for r in rows if abs(r['score'][0] - r['score'][1]) >= 3),
          '경고', m(lambda r: r['cautions']), '퇴장경기', sum(1 for r in rows if r['sentOff']))
    return rows

def main():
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
        pg.goto(BASE + '?v=293&b=325&lang=ko&notitle=1&noopening=1', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2000)
        pg.evaluate(V97.CLEAN); pg.wait_for_timeout(400)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(2000)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        fams = pg.evaluate("() => DS.ALL_FORMATION_KEYS")
        # 동등: 14가족 x 2시드 (원정 4-4-2) + 미러 4-4-2 vs 가족 1시드 = 42
        specs = []
        for i, f in enumerate(fams):
            for j in range(2):
                specs.append({'seed': 1000 + i * 37 + j * 101, 'hform': f, 'aform': '4-4-2',
                              'hovr': 70, 'aovr': 70, 'htac': 'balanced', 'atac': 'balanced'})
        for i, f in enumerate(fams):
            specs.append({'seed': 5000 + i * 53, 'hform': '4-4-2', 'aform': f,
                          'hovr': 70, 'aovr': 70, 'htac': 'balanced', 'atac': 'balanced'})
        rows = agg(run_matches(pg, specs), '동등OVR70')
        # 전력차 +5 / -5
        specs2 = [{'seed': 9000 + i * 71, 'hform': '4-3-3', 'aform': '4-4-2',
                   'hovr': 75, 'aovr': 70, 'htac': 'balanced', 'atac': 'balanced'} for i in range(8)]
        specs2 += [{'seed': 9500 + i * 71, 'hform': '4-3-3', 'aform': '4-4-2',
                    'hovr': 65, 'aovr': 70, 'htac': 'balanced', 'atac': 'balanced'} for i in range(8)]
        rows2 = agg(run_matches(pg, specs2), '전력차')
        print('errs', errs)
        with open(os.path.join(os.path.dirname(REPO), 'dot-soccer-v293-measure.json'), 'w') as fh:
            json.dump({'even': rows, 'diff': rows2, 'errs': errs}, fh, ensure_ascii=False, indent=1)
        br.close()

if __name__ == '__main__':
    main()
