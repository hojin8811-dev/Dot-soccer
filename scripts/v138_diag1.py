#!/usr/bin/env python3
import os, sys, json, subprocess, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.libs-chromium'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v138_probe_fk import BUILD, CLEAN, REPO, PORT, BASE, Q, boot, start_match

with sync_playwright() as p:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page()
        boot(pg)
        start_match(pg)
        print(pg.evaluate("() => { const M = DS.Match; const d = M.diag(); return {d, w: M.v33().ball}; }"))
        print(pg.evaluate("""() => {
          const M = DS.Match;
          const v = M.qaFoulNow({ side: 'home', dist: 40 });
          const d0 = M.diag();
          const seq = [];
          for (let i = 0; i < 8; i++) { M.qaStep(1); const d = M.diag(); seq.push([d.phase, d.setpiece, d.ballX, d.ballY, d.kind, d.carrier]); }
          return { v: v, d0: d0, seq: seq };
        }"""))
        br.close()
    finally:
        srv.terminate()
