#!/usr/bin/env python3
"""v256 — 패스 비행 곡선 + PK 스팟 정합 + 경고 후 조심 검증.
강제 PK 양쪽 스팟 깊이 + 동등 OVR70 40경기(기존 하네스) 지표."""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9856')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v256_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v256_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []; rows = []; forced = {}
    sc = {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-4-2', 'atac': 'balanced',
          'hovr': 70, 'aovr': 70, 'ment': 'balanced'}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
                                args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + '?lang=ko&notitle=1&noopening=1', wait_until='load')
        pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        for side in ['home', 'away']:
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
            pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(1); }")
            pg.wait_for_timeout(2200)
            pg.evaluate("s => DS.Match.debugSetpiece('pk', s)", side)
            pg.wait_for_timeout(2800)
            q = pg.evaluate("() => DS.Match.qaPosAll()")
            gy = 0 if side == 'home' else 154
            forced[side] = {'ballDepth': round(abs(q['ball']['y'] - gy), 1), 'ballX': q['ball']['x']}
            pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v256-pk-%s.png' % side))
            pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        for i in range(N):
            seed = 9100 + i * 41
            pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
            r = pg.evaluate(V234.SIM, {'seed': seed})
            t = pg.evaluate("() => DS.Match.v256()")
            t255 = pg.evaluate("() => DS.Match.v255()")
            if r: rows.append(dict(r, t=t, t255=t255))
        br.close()
    n = len(rows)
    pn = sum(r['t']['passN'] for r in rows)
    print('forced', json.dumps(forced, ensure_ascii=False))
    print('n', n, 'pageerr', len(errs), errs[:2])
    print('득점 %.2f 실점 %.2f 슛 %.1f/%.1f 패스/경기 %.1f 평균속도 %.1f 평균비행 %.2fs 뻥볼 %.1f PK %.3f' % (
        sum(r['home'] for r in rows) / n, sum(r['away'] for r in rows) / n,
        sum(r['shots']['home'] for r in rows) / n, sum(r['shots']['away'] for r in rows) / n,
        pn / n, sum(r['t']['passSpd'] for r in rows) / max(pn, 1),
        sum(r['t']['passDur'] for r in rows) / max(pn, 1),
        sum(r['t255']['punt']['n'] for r in rows) / n,
        sum(r['t255']['pk'] for r in rows) / n))
    assert not errs
    for side in ['home', 'away']:
        assert 15.5 <= forced[side]['ballDepth'] <= 17.0, (side, forced[side])
        assert forced[side]['ballX'] == 50, (side, forced[side])
    assert pn / n > 80
    assert sum(r['t']['passSpd'] for r in rows) / max(pn, 1) < 55
    print('v256_check PASS')
    return 0
if __name__ == '__main__':
    sys.exit(main())
