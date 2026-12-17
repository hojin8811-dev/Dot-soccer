import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9896
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    for lang in ('en', 'ja'):
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        pg.goto(BASE + 'index.html?v=207&b=238&noopening=1&lang=' + lang, wait_until='load'); pg.wait_for_timeout(1400)
        pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }"); pg.wait_for_timeout(1500)
        for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
            pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel); pg.wait_for_timeout(280)
        for _ in range(5):
            if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"): break
            pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
        pg.evaluate("() => DS.game.v207.coupon('GOLDFIRE1')"); pg.wait_for_timeout(400)
        pg.evaluate("() => { const S = DS.game.state(); S.season = S.season + 1; DS.game.renderAll(); }"); pg.wait_for_timeout(700)
        print(lang, pg.evaluate("() => { const t = document.getElementById('toast'); return t ? t.innerText : ''; }"))
        print(lang, json.dumps(pg.evaluate("() => DS.game.v207.fire()"), ensure_ascii=False)[:200])
        ctx.close()
    br.close()
