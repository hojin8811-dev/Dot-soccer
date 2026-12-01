#!/usr/bin/env python3
"""v53 회귀 — v52 트리와 같은 조건에서 90분 시뮬 골·슈팅·점유를 비교한다.

사용:
  ROOT=/workspace/ds-v52 BUILD='v=52&b=54' python3 scripts/v53_regress.py 8
  ROOT=/workspace/ds-v53 BUILD='v=53&b=55' python3 scripts/v53_regress.py 8
"""
import os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v53')
BUILD = os.environ.get('BUILD', 'v=53&b=55')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT') or (8600 + (os.getpid() % 300)))
URL = f'http://127.0.0.1:{PORT}/index.html?{BUILD}'
N = int(sys.argv[1]) if len(sys.argv) > 1 else 8


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    rows = []
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
            pg = br.new_page(viewport={'width': 844, 'height': 390})
            for i in range(N):
                pg.goto(URL, wait_until='networkidle')
                time.sleep(0.5)
                pg.evaluate("""() => {
                  const S = DS.game.state();
                  S.tut = { done: true };
                  S.condition = 100; S.morale = 80;
                  DS.game.save();
                  DS.game.setTab('home');
                }""")
                time.sleep(0.3)
                pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
                t0 = time.time()
                while time.time() - t0 < 20:
                    if pg.evaluate('() => !!(DS.Match && DS.Match.running)'):
                        break
                    time.sleep(0.3)
                pg.wait_for_timeout(900)
                r = pg.evaluate('() => DS.Match.qaSim({ maxMin: 110 })')
                if r:
                    r['errs'] = pg.evaluate('() => (window.__DS_ERRS || []).length')
                    rows.append(r)
                    print(i + 1, 'goals %d:%d shots %d:%d xg %.2f:%.2f poss %.1f gap %.1f' % (
                        r['home'], r['away'], r['shots']['home'], r['shots']['away'],
                        r['xg']['home'], r['xg']['away'], r['poss'], r['gap']))
            br.close()
    finally:
        srv.terminate()
    if rows:
        n = len(rows)
        g = sum(r['home'] + r['away'] for r in rows) / n
        sh = sum(r['shots']['home'] + r['shots']['away'] for r in rows) / n
        zero = sum(1 for r in rows if r['home'] == 0 and r['away'] == 0) / n * 100
        print('AVG goals %.2f · shots %.1f · 0:0 %.0f%% · matches %d' % (g, sh, zero, n))


main()
