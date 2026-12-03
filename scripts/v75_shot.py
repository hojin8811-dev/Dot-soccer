"""v75 박스 수비 스크린샷 — 수정 ON/OFF 비교 컷."""
import os, sys, json, time, subprocess
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', '')
from playwright.sync_api import sync_playwright
REPO = '/workspace/ds-v74'; PORT = 8820
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
Q = '?v=' + os.environ.get('Q', '75&b=78')
SHOT = os.path.join(REPO, 'preview', 'v75')
src = open(os.path.join(REPO, 'scripts', 'v74_check.py'), encoding='utf-8').read()
BUILD_JS = src.split('BUILD_JS = r"""')[1].split('"""')[0]
SEED_JS = src.split('SEED_JS = r"""')[1].split('"""')[0]

SCENE = r"""(a) => {
  const M = DS.Match;
  if (M.running) { M.stop(); }
  M.start(Object.assign({}, window.__B)); M.speed = 1; M.qaPause(true);
  M.qaV75Fix(a.fix); M.qaV75(true); M.setCutin(false);
  for (let f = 0; f < a.frames; f++) { M.qaHoldBall('away', a.x, a.y); M.qaStep(1); }
  if (a.view) { M.setView(a.view); }
  for (let f = 0; f < 8; f++) { M.qaHoldBall('away', a.x, a.y); M.qaStep(1); }
  const v = M.v75();
  const p = M.v63().pts.ownMouth;
  return { gk: v.home.gk, df: v.home.df, mouth: p, c: M.qaV75Out(), phase: v.phase, cutin: M.cutinState() };
}"""

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=REPO,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html{Q}', wait_until='load'); pg.wait_for_timeout(1500)
        pg.evaluate("() => localStorage.clear()"); pg.reload(wait_until='load'); pg.wait_for_timeout(1600)
        pg.evaluate("() => { const G=DS.game,S=G.state(); S.tut={done:true,step:0,runs:1}; G.save(); G.renderAll(); G.closeModal(); }")
        pg.click('#screen-home [data-act="kickoff"]', force=True); pg.wait_for_timeout(1800)
        pg.evaluate(SEED_JS, 4242)
        pg.evaluate(BUILD_JS, {'hform': '4-4-2', 'htac': 'balanced', 'aform': '4-3-3', 'atac': 'balanced', 'hovr': 62, 'aovr': 62})
        for tag, fix in (('on', True), ('off', False)):
            r = pg.evaluate(SCENE, {'fix': fix, 'frames': 620, 'x': 62, 'y': 105, 'view': os.environ.get('VIEW', '')})
            pg.wait_for_timeout(900)
            name = 'v75-def-in-front-of-gk' if tag == 'on' else 'v75-def-compare-v74'
            if os.environ.get('VIEW'):
                name += '-full'
            pg.screenshot(path=os.path.join(SHOT, name + '.png'))
            mx, my = r['mouth']['x'], r['mouth']['y']
            gw = 340 if not os.environ.get('VIEW') else 260
            gh = 250 if not os.environ.get('VIEW') else 190
            pg.screenshot(path=os.path.join(SHOT, name + '-close.png'),
                          clip={'x': max(0, mx - gw // 2), 'y': max(0, my - gh // 2), 'width': gw, 'height': gh})
            print(tag, 'gk', json.dumps(r['gk'], ensure_ascii=False))
            print('   df', json.dumps([[p['pos'], p['depth'], p['tdepth']] for p in r['df']], ensure_ascii=False),
                  'behind', r['c']['behind'], '/', r['c']['pairs'])
        print('errs', errs[:3])
        br.close()
finally:
    srv.terminate()
