#!/usr/bin/env python3
"""v138 계측 — 90분 3판: 골 대비 도움 비율 · 팀당 가로채기."""
import os, sys, json, subprocess, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
LIBS = '/workspace/.libs-chromium'
os.environ['LD_LIBRARY_PATH'] = LIBS + (':' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v138_probe_fk import REPO, PORT, BASE, Q, boot, start_match

SOAK = r"""
() => {
  const M = DS.Match;
  const q = M.qaSim({ maxMin: 100 });
  const s = M.v138Stats();
  return { score: [q.home, q.away], passes: s.passes, ints: { h: s.home.int, a: s.away.int },
    tackles: { h: s.home.tk, a: s.away.tk }, goalN: s.goalN, assistN: s.assistN,
    goals: s.goals.slice(0, 8) };
}
"""

with sync_playwright() as p:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        br = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
        pg = br.new_page()
        tot_g = tot_a = tot_ih = tot_ia = 0
        for i in range(3):
            boot(pg)
            start_match(pg)
            r = pg.evaluate(SOAK)
            tot_g += r['goalN']; tot_a += r['assistN']; tot_ih += r['ints']['h']; tot_ia += r['ints']['a']
            print('=== match', i, json.dumps(r, ensure_ascii=False)[:900], flush=True)
        print('\nTOTAL goals %d assists %d (%.1f%%)  ints home %d away %d (avg %.1f/%.1f)'
              % (tot_g, tot_a, (100.0 * tot_a / tot_g if tot_g else 0), tot_ih, tot_ia, tot_ih / 3.0, tot_ia / 3.0), flush=True)
        br.close()
    finally:
        srv.terminate()
