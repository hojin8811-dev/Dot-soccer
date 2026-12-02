"""크로스·로프트패스 궤적 계측 — 종류별 최고 높이·도착 높이·상승/하강 및 체공 비율.
사용: python3 scripts/v73_pass2.py [tag]
"""
import os, sys, time, math, json, subprocess, statistics
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', os.path.expanduser('~/.cache/ms-playwright'))
os.environ['LD_LIBRARY_PATH'] = '/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8784
TAG = sys.argv[1] if len(sys.argv) > 1 else 'v73'
SECS = int(sys.argv[2]) if len(sys.argv) > 2 else 34
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=REPO,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: print('PAGEERR', e))
    pg.goto('http://127.0.0.1:%d/?v=73&b=76' % PORT, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
    pg.evaluate("() => { const G = DS.game, S = G.state(); S.tut={done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
    pg.click('#screen-home [data-act="kickoff"]', force=True)
    pg.wait_for_timeout(2200)
    pg.evaluate("() => DS.Match.qaTrace(true)")
    pg.wait_for_timeout(SECS * 1000)
    fr = pg.evaluate("() => DS.Match.qaTraceOut()")
    br.close()
srv.terminate()

flights, cur, last = [], [], None
for f in fr:
    if f['kind'] in ('pass', 'contest', 'shot'):
        if last is not None and f['t'] - last > 0.12:
            if len(cur) > 3:
                flights.append(cur)
            cur = []
        cur.append(f); last = f['t']
    else:
        if len(cur) > 3:
            flights.append(cur)
        cur = []; last = None
if len(cur) > 3:
    flights.append(cur)

groups = {}
for fl in flights:
    zs = [f['z'] for f in fl]
    kind = fl[0]['kind']
    ck = fl[0].get('ck') or kind
    d = math.hypot(fl[-1]['x'] - fl[0]['x'], fl[-1]['y'] - fl[0]['y'])
    dur = fl[-1]['t'] - fl[0]['t']
    air = sum(1 for z in zs if z > 0.15) / 60.0
    imax = zs.index(max(zs))
    key = ('cross' if ck == 'cross' else ('contest' if kind == 'contest' else ('loft' if max(zs) > 0.5 else 'ground')))
    groups.setdefault(key, []).append({'dur': dur, 'dist': d, 'peak': max(zs), 'endZ': zs[-1],
                                       'apexAt': imax / max(1, len(zs) - 1), 'air': air,
                                       'endSpeed': math.hypot(fl[-1]['vx'], fl[-1]['vy'])})

print('flights %d' % len(flights))
for k, rows in groups.items():
    pk = [r['peak'] for r in rows]
    print('[%s] n=%d peak med %.2f max %.2f | endZ med %.2f | apexAt med %.2f | dur med %.2fs | dist med %.1f | endSpeed med %.1f'
          % (k, len(rows), statistics.median(pk), max(pk),
             statistics.median([r['endZ'] for r in rows]),
             statistics.median([r['apexAt'] for r in rows]),
             statistics.median([r['dur'] for r in rows]),
             statistics.median([r['dist'] for r in rows]),
             statistics.median([r['endSpeed'] for r in rows])))
with open(os.path.join(REPO, 'preview/v73/%s_flights.json' % TAG), 'w') as fp:
    json.dump(groups, fp)
