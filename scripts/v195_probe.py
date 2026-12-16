#!/usr/bin/env python3
"""v195 단일 경기 진단 — decide() 가 어디서 끝나는지(밴드·행동·패스 방향) 본다.

  DS_N=2 python3 scripts/v195_probe.py
"""
import os, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9698'))
N = int(os.environ.get('DS_N', '2'))
ON = (os.environ.get('DS_OFF', '') != '1')
TUNE = json.loads(os.environ.get('DS_TUNE')) if os.environ.get('DS_TUNE') else None
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = '?v=195&b=226&notitle=1&noopening=1'

spec = importlib.util.spec_from_file_location('v195_v97', os.path.join(HERE, 'v97_check.py'))
V97 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V97)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

BUILD = open(os.path.join(HERE, 'v195_sim.py'), encoding='utf-8').read().split('BUILD = r"""')[1].split('"""')[0]
SIM = r"""
(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B));
  M.qaV195(!!a.on, a.tune || null);
  const steps = { total: 0 };
  const r = M.qaSim({ maxMin: 100 });
  return { r: r, v: M.v195(), v39: M.v39(), v48: M.v48(), v66: M.v66(), v183: M.v183(),
           v194: M.v194(), st: M.stats() };
}
"""

errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + BOOT, wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate(V97.CLEAN)
    pg.wait_for_timeout(250)
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
    pg.wait_for_timeout(1800)
    pg.evaluate("() => { if (DS.Match.running) { DS.Match.stop(); } }")
    for i in range(N):
        seed = 8100 + i * 41
        pg.evaluate(V97.SEED, seed)
        pg.evaluate(BUILD, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced',
                            'hovr': 62, 'aovr': 62, 'ment': 'balanced'})
        out = pg.evaluate(SIM, {'on': ON, 'tune': TUNE})
        v39 = out['v39']
        if not out.get('r'):
            print('DBG', json.dumps(out, ensure_ascii=False)[:800]); continue
        print('seed', seed, 'score', out['r'].get('home'), out['r'].get('away'),
              'shots', out['r'].get('shots'), flush=True)
        print('  zone', json.dumps(v39.get('zone'), ensure_ascii=False), flush=True)
        print('  act', json.dumps(v39.get('act'), ensure_ascii=False), flush=True)
        print('  shotDist', json.dumps(v39.get('shotDist'), ensure_ascii=False), flush=True)
        print('  backPass', v39.get('backPassTry'), v39.get('backPassOk'), 'passDir', json.dumps(v39.get('passDir'), ensure_ascii=False), flush=True)
        print('  v48', json.dumps({k: v39 and out['v48'].get(k) for k in ('penetrateTry', 'penetrate', 'drive', 'boxPass', 'diag', 'shotTry', 'finishShot', 'airCross')}, ensure_ascii=False), flush=True)
        print('  v66', json.dumps({k: out['v66'].get(k) for k in ('zoneDec', 'cut', 'cross', 'cutin', 'crossTry', 'crossFail', 'cutTry', 'cutFail')}, ensure_ascii=False), flush=True)
        print('  v194', json.dumps({k: out['v194'].get(k) for k in ('decFinal', 'decBox', 'decMid', 'decOwn', 'boost', 'pen', 'push')}, ensure_ascii=False), flush=True)
        print('  v195', json.dumps({k: (out.get('v195') or {}).get(k) for k in ('shots', 'boxShot', 'cross', 'cut', 'late', 'foot', 'drought', 'dec', 'gate')}, ensure_ascii=False), flush=True)
        print('  stats', json.dumps({k: out['st'].get(k) for k in ('passes', 'passesHome', 'passesAway', 'interceptions', 'tackles', 'saves', 'shots')}, ensure_ascii=False), flush=True)
    print('errors', errs[:5])
    br.close()
