"""v72 드리블 거리 분포 측정 — 같은 캐리가 이어지는 구간만 모아 중앙/백분위.
사용: python3 qa_v72_measure.py [tag]
"""
import os, sys, time, json, subprocess, statistics

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', os.path.expanduser('~/.cache/ms-playwright'))
os.environ['LD_LIBRARY_PATH'] = '/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8773
TAG = sys.argv[1] if len(sys.argv) > 1 else 'after'
Q = '?v=72&b=75'


def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
                           cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
            ctx = br.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            pg.goto('http://127.0.0.1:%d/%s' % (PORT, Q), wait_until='load')
            pg.wait_for_timeout(1000)
            pg.evaluate("() => localStorage.clear()")
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1400)
            pg.evaluate("() => { const G=DS.game,S=G.state(); S.tut={done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
            pg.click('#screen-home [data-act="kickoff"]', force=True)
            pg.wait_for_timeout(2400)
            series = []
            prev = None
            t0 = time.time()
            while time.time() - t0 < 45:
                pg.wait_for_timeout(200)
                d = pg.evaluate("() => { const v = DS.Match.v71(); return {off: v.carrierOffset, min: v.min}; }")
                has = bool(d.get('off'))
                if has and prev:
                    series.append(d['off'])
                prev = has
            ws = sorted(x['world'] for x in series)
            ps = sorted(x['px'] for x in series)
            def q(a, f):
                return round(a[min(len(a) - 1, int(len(a) * f))], 2)
            print(TAG, 'n=%d' % len(ws),
                  'world med %.2f p25 %.2f p75 %.2f p90 %.2f max %.2f' % (statistics.median(ws), q(ws, .25), q(ws, .75), q(ws, .9), ws[-1]),
                  '| px med %.1f p90 %.1f max %.1f' % (statistics.median(ps), q(ps, .9), ps[-1]))
            br.close()
    finally:
        srv.terminate()


main()
