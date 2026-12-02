import json, os, subprocess, sys, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH',''))
from playwright.sync_api import sync_playwright
ROOT = os.environ.get('ROOT','/workspace/ds-v71')
PORT = int(os.environ.get('PORT','8921'))
B,BB = os.environ.get('BUILD','71'), os.environ.get('BUST','74')
CHROME='/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
src = open(os.path.join(ROOT,'scripts','v70_check.py')).read()
BUILD_JS = src.split('BUILD_JS = r"""')[1].split('"""')[0]
SEED_JS  = src.split('SEED_JS = r"""')[1].split('"""')[0]
RUN_JS   = src.split('RUN_JS = r"""')[1].split('"""')[0]
N = int(sys.argv[1]) if len(sys.argv)>1 else 12
BASE = int(sys.argv[2]) if len(sys.argv)>2 else 7100
srv = subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--bind','127.0.0.1'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME)
        ctx = br.new_context(viewport={'width':844,'height':390}, device_scale_factor=1)
        pg = ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append('pageerror:'+str(e)))
        pg.on('console', lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v={B}&b={BB}', wait_until='networkidle')
        time.sleep(1.0)
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
          const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }""")
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(1500)
        pg.evaluate(BUILD_JS, {'hform':'4-4-2','htac':'balanced','aform':'4-4-2','atac':'balanced','hovr':62,'aovr':62})
        rows=[]
        t0=time.time()
        for i in range(N):
            pg.evaluate(SEED_JS, BASE+i)
            r = pg.evaluate(RUN_JS, {'mode':'base','side':'home','min':25,'on':1})
            rows.append(r)
            v = pg.evaluate("() => DS.Match.v71()")
            print(i, r['home'], r['away'], 'atkBox', v['atkBox'], 'rush', v['box']['boxRush'], 'block', v['box']['boxBlock'], 'gkOutMax', v['box']['gkOutMax'])
        g = sum(r['home']+r['away'] for r in rows)/len(rows)
        z = sum(1 for r in rows if r['home']==0 and r['away']==0)
        sh = sum(r['shots']['home']+r['shots']['away'] for r in rows)/len(rows)
        xg = sum(r['xg']['home']+r['xg']['away'] for r in rows)/len(rows)
        print(json.dumps({'games':len(rows),'goals':round(g,2),'zeros':z,'shots':round(sh,1),'xg':round(xg,2)}, ensure_ascii=False))
        print('errs', errs[:4])
        br.close()
finally:
    srv.terminate()
