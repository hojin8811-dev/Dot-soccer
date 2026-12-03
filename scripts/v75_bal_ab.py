"""v75 밸런스 A/B — 같은 시드로 수정 ON/OFF 골·슛·xG 비교."""
import os, sys, json, time, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright
REPO = '/workspace/ds-v74'; PORT = 8821
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
Q = '?v=' + os.environ.get('Q', '75&b=78')
src = open(os.path.join(REPO, 'scripts', 'v74_check.py'), encoding='utf-8').read()
BUILD_JS = src.split('BUILD_JS = r"""')[1].split('"""')[0]
SEED_JS = src.split('SEED_JS = r"""')[1].split('"""')[0]
N = int(os.environ.get('N', '12'))

RUN = r"""(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B)); M.speed = 3;
  M.qaV75Fix(a.fix);
  if (a.touch) { for (const k in a.touch) { M.setTouch(k, a.touch[k]); } }
  const r = M.qaSim({ maxMin: 100 });
  return { h: r.home, a: r.away, shots: r.shots, xg: r.xg };
}"""

CASES = [
    ('v74앵커 4100 5-3-2 역습 vs 4-3-3', '5-3-2', '4-3-3', 62, 67,
     {'mentality': 'balanced', 'pressing': 'low', 'line': 'deep', 'focus': 'balance'}),
    ('62v62 4-4-2', '4-4-2', '4-4-2', 62, 62, None),
    ('5-3-2 역습 vs 4-3-3', '5-3-2', '4-3-3', 62, 67,
     {'mentality': 'balanced', 'pressing': 'low', 'line': 'deep', 'focus': 'balance'}),
]

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=REPO,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html{Q}', wait_until='load'); pg.wait_for_timeout(1400)
        pg.evaluate("() => localStorage.clear()"); pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
        pg.evaluate("() => { const G=DS.game,S=G.state(); S.tut={done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
        pg.click('#screen-home [data-act="kickoff"]', force=True); pg.wait_for_timeout(1500)
        for name, hf, af, ho, ao, touch in CASES:
            for fix in (False, True):
                goals = w = d = l = 0
                sh = xg = xga = 0.0
                for i in range(N):
                    pg.evaluate(SEED_JS, (4100 if '4100' in name else 3100) + i * 13)
                    pg.evaluate(BUILD_JS, {'hform': hf, 'htac': 'balanced', 'aform': af, 'atac': 'balanced',
                                           'hovr': ho, 'aovr': ao})
                    r = pg.evaluate(RUN, {'fix': fix, 'touch': touch})
                    goals += r['h'] + r['a']
                    sh += r['shots']['home']
                    xg += r['xg']['home']; xga += r['xg']['away']
                    if r['h'] > r['a']:
                        w += 1
                    elif r['h'] == r['a']:
                        d += 1
                    else:
                        l += 1
                print('%s fix=%s  n=%d  골 %.2f  홈슛 %.1f  xG %.2f-%.2f  %d승%d무%d패 (%.0f%%)'
                      % (name, 'ON ' if fix else 'OFF', N, goals / N, sh / N, xg / N, xga / N, w, d, l, w / N * 100), flush=True)
        print('errs', errs[:3])
        br.close()
finally:
    srv.terminate()
