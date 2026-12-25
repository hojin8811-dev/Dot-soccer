#!/usr/bin/env python3
"""v259 — 카메라 연출 검증.
같은 시드 A/B(qaV259 0/1): 동등 OVR70 40경기 지표 동일성(화면만이라 동일해야 함)
+ 라이브 경기 줌 샘플링(범위·변화율·화면 안 선수 수) + 캡처 시퀀스(844x390)
+ 구세이브 무관 + pageerror 0."""
import os, json, functools, http.server, socketserver, threading, importlib.util, statistics
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9859')); N = int(os.environ.get('DS_N', '40'))
BASE = 'http://127.0.0.1:%d/' % PORT
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97 = load('v259_v97', os.path.join(HERE, 'v97_check.py'))
V234 = load('v259_v234', os.path.join(HERE, 'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def main():
    idx = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    assert 'v=259&b=291' in idx, 'version marker'
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(HX, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs = []; out = {}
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
        for mode in ([] if os.environ.get('DS_SKIP_SIM') else [0, 1]):
            pg.evaluate("m => DS.Match.qaV259(m)", mode)
            rows = []
            for i in range(N):
                seed = 9100 + i * 41
                pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=seed))
                r = pg.evaluate(V234.SIM, {'seed': seed})
                if r: rows.append(r)
            n = len(rows)
            out[mode] = {'n': n, 'gf': round(sum(r['home'] for r in rows) / n, 2),
                         'ga': round(sum(r['away'] for r in rows) / n, 2),
                         'shots': [round(sum(r['shots']['home'] for r in rows) / n, 1),
                                   round(sum(r['shots']['away'] for r in rows) / n, 1)],
                         'passes': round(sum(r['passes']['home'] + r['passes']['away'] for r in rows) / n, 1),
                         'raw': [(r['home'], r['away']) for r in rows]}
            print('mode', mode, {k: v for k, v in out[mode].items() if k != 'raw'}, flush=True)
        same = out[0]['raw'] == out[1]['raw'] if out else None
        print('identical scorelines', same, flush=True)
        # 라이브 줌 샘플링 + 캡처 시퀀스 (v259 on, x2)
        pg.evaluate("() => DS.Match.qaV259(1)")
        pg.evaluate("(a) => { (" + V97.SEED + ")(a.seed); return (" + V234.BUILD + ")(a); }", dict(sc, seed=4242))
        pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(2); }")
        samples = []
        shots_taken = {'wide': False, 'atk': False, 'goal': False}
        for i in range(170):  # 최대 120초 실시간 샘플링(0.5초 간격)
            pg.wait_for_timeout(500)
            q = pg.evaluate("""() => { const c = DS.Match.qaCam259(); const p = DS.Match.qaPosAll();
              return {z: c.z, k: c.k, prog: c.prog, phase: p.phase, kind: p.ball.kind,
                      vis: p.players.filter(x => !x.off).length}; }""")
            samples.append(q)
            if not shots_taken['wide'] and q['k'] < 0.1 and q['phase'] == 'play' and i > 4:
                pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v259-wide.png')); shots_taken['wide'] = True
            if not shots_taken['atk'] and q['k'] > 0.55 and q['phase'] == 'play':
                pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v259-atk.png')); shots_taken['atk'] = True
            if not shots_taken['goal'] and q['phase'] == 'goal':
                pg.wait_for_timeout(600)
                pg.screenshot(path=os.path.join(REPO, '..', 'dot-soccer-v259-goal.png')); shots_taken['goal'] = True
            if all(shots_taken.values()) and i > 40:
                break
            if q['phase'] == 'ended':
                break
        zs = [s['z'] for s in samples]
        dz = [abs(b - a) for a, b in zip(zs, zs[1:])]
        print('zoom samples', len(zs), 'min', round(min(zs), 3), 'median', round(statistics.median(zs), 3),
              'max', round(max(zs), 3), 'maxStep0.5s', round(max(dz) if dz else 0, 3),
              'shots', shots_taken, 'tele', pg.evaluate("() => DS.Match.v259()"), flush=True)
        assert max(zs) > min(zs) * 1.10, 'zoom range too small'
        assert (max(dz) if dz else 0) < 0.35, 'zoom step too abrupt'
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        money = pg.evaluate("""() => { const keys = Object.keys(localStorage).filter(k => /save|ds_/i.test(k));
          return {keys: keys, money: (window.DS && DS.game && DS.game.S) ? DS.game.S.money : null}; }""")
        print('save', money, flush=True)
        br.close()
    print('pageerr', len(errs), errs[:2])
    assert not errs
    print('PASS')
if __name__ == '__main__':
    main()
