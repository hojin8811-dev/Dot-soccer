import os, sys, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.libs-chromium'
from playwright.sync_api import sync_playwright
from v138_probe_fk import REPO, PORT, BASE, boot
with sync_playwright() as p:
    srv = subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--bind','127.0.0.1'],cwd=REPO,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        br = p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx = br.new_context(service_workers='block', viewport={'width':844,'height':390}, device_scale_factor=2)
        pg = ctx.new_page(); boot(pg)
        print(pg.evaluate("""() => { const S = DS.game.state(); S.round = 1; S.transfer = null; DS.game.save(); DS.game.setTab('shop');
            const t = S.transfer;
            t.negLog = { id: t.listings[0].id, ok: false, need: 17100, got: 17100, left: 0, round: S.round };
            DS.game.save(); DS.game.setTab('shop'); DS.Hub.open('shop','nego');
            const el = document.querySelector('#modal .nego-last');
            if (el) el.scrollIntoView({ block: 'center' });
            const cs = el ? getComputedStyle(el) : null;
            return { color: cs && cs.color, bg: cs && cs.backgroundColor, font: cs && cs.fontSize, txt: el && el.textContent }; }"""))
        pg.wait_for_timeout(300)
        el = pg.query_selector('#modal .nego-last')
        el.screenshot(path='preview/v138/zoom-nego-last.png')
        print('shot ok')
        br.close()
    finally:
        srv.terminate()
