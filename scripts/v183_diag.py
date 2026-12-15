#!/usr/bin/env python3
"""v183 진단 — 한 경기를 30초 청크로 돌리며 레스트/추월/박스 상태를 들여다본다(하네스 전용)."""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9695'))
BASE = 'http://127.0.0.1:%d/' % PORT
BOOT = '?v=183&b=214&notitle=1&noopening=1'
HF = os.environ.get('DS_HF', '4-4-2')
AF = os.environ.get('DS_AF', '4-3-3')
ON = os.environ.get('DS_ON', '1') == '1'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V97 = _load('v183d_v97', os.path.join(HERE, 'v97_check.py'))
BUILD = _load('v183d_sim', os.path.join(HERE, 'v183_sim.py')) if False else None

BUILD_SRC = open(os.path.join(HERE, 'v183_sim.py'), encoding='utf-8').read()
_a = BUILD_SRC.index('BUILD = r')
_b = BUILD_SRC.index('SIM = r')
BUILD = BUILD_SRC[_a:_b].split('=', 1)[1].strip()
BUILD = eval(BUILD)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + BOOT, wait_until='load')
    pg.wait_for_timeout(1600)
    pg.evaluate(V97.CLEAN)
    pg.evaluate(V97.SEED, 8141)
    pg.evaluate(BUILD, {'hform': HF, 'htac': 'balanced', 'aform': AF, 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
    pg.evaluate("() => { try { DS.game.act('kickoff'); } catch (e) {} }")
    pg.wait_for_timeout(2200)
    pg.evaluate("()=>{ const M=DS.Match; if(M.running) M.stop(); }")
    pg.wait_for_timeout(300)
    st = pg.evaluate("(on)=>{ const M=DS.Match; M.start(Object.assign({},window.__B)); M.qaV183(on); return {running:!!M.running, phase:M.phase}; }", ON)
    print('start', st)
    n = 0
    for i in range(30):
        r = pg.evaluate("()=>{ const M=DS.Match; const r=M.qaSim({maxMin:3}); return r? {phase:r.phase, clock:r.clock, h:r.home, a:r.away}: null; }")
        if not r:
            break
        n += 1
        if r['phase'] == 'ended':
            break
    v = pg.evaluate("()=>DS.Match.v183()")
    print('formation', HF, 'vs', AF, 'on', ON, 'chunks', n)
    print(json.dumps({k: v[k] for k in ('frames', 'rest', 'ov', 'box', 'meet', 'hold', 'lag', 'shot', 'gk', 'say', 'stam')}, ensure_ascii=False, indent=1))
    print('dbg snapshots', len(v.get('dbg') or []))
    print('trace', len(v.get('trace') or []))
    for t in (v.get('trace') or [])[:30]:
        print('  T', json.dumps(t, ensure_ascii=False))
    for s in (v.get('dbg') or [])[:6]:
        print(' ', json.dumps(s, ensure_ascii=False))
    print('errs', errs[:3])
    br.close()
