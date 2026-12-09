import os, sys, subprocess, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.libs-chromium'
from playwright.sync_api import sync_playwright
from v138_probe_fk import REPO, PORT, BASE, boot
N = int(os.environ.get('N', '4'))
with sync_playwright() as p:
    srv = subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--bind','127.0.0.1'],cwd=REPO,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    time.sleep(1)
    G=A=0
    try:
        br = p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx = br.new_context(service_workers='block', viewport={'width':844,'height':390})
        pg = ctx.new_page(); boot(pg)
        for i in range(N):
            boot(pg)
            pg.evaluate("() => DS.game.qa.startForm('4-4-2','league')")
            pg.wait_for_timeout(1200)
            r = pg.evaluate("""() => { const M = DS.Match; M.qaSim({maxMin:100});
                const v = M.v138(), s = M.v138Stats();
                return { goals: s.goalN, assists: s.assistN, why: v.whyNo, gl: s.goals }; }""")
            G += r['goals']; A += r['assists']
            print(json.dumps(r, ensure_ascii=False)[:420], flush=True)
        print('RATIO %d/%d = %.0f%%' % (A, G, 100.0*A/max(1,G)), flush=True)
        br.close()
    finally:
        srv.terminate()
