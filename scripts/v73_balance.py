"""v73 밸런스 회귀 — 새 세이브로 90분 경기를 n회 시뮬(그리기 생략)하고 골·슈팅·xG를 모은다.
사용: python3 qa_v73_balance.py [n]
"""
import os, sys, time, json, subprocess, statistics

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', os.path.expanduser('~/.cache/ms-playwright'))
os.environ['LD_LIBRARY_PATH'] = '/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8775
N = int(sys.argv[1]) if len(sys.argv) > 1 else 4
Q = '?v=73&b=76'


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    res = []
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            for n in range(N):
                pg.goto('http://127.0.0.1:%d/%s' % (PORT, Q), wait_until='load')
                pg.wait_for_timeout(900)
                pg.evaluate("() => localStorage.clear()")
                pg.reload(wait_until='load')
                pg.wait_for_timeout(1300)
                pg.evaluate("() => { const G=DS.game,S=G.state(); S.tut={done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
                pg.click('#screen-home [data-act="kickoff"]', force=True)
                pg.wait_for_timeout(1800)
                t0 = time.time()
                d = pg.evaluate("() => { DS.Match.qaTurbo(true); const r = DS.Match.qaSim({maxMin:100}); return r; }")
                print('match', n, json.dumps(d, ensure_ascii=False), '%.1fs' % (time.time() - t0), flush=True)
                if d:
                    res.append(d)
            br.close()
    finally:
        srv.terminate()
    g = [r['home'] + r['away'] for r in res]
    sh = [r['shots']['home'] + r['shots']['away'] for r in res]
    print('SUMMARY n=%d goals avg %.2f (min %d max %d) shots %.1f xG %.2f' %
          (len(g), statistics.mean(g), min(g), max(g), statistics.mean(sh),
           statistics.mean([r['xg']['home'] + r['xg']['away'] for r in res])))


main()
