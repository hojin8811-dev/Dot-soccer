import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9897
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
    pg = ctx.new_page()
    pg.goto(BASE + 'index.html?v=207&b=238&noopening=1&lang=ko', wait_until='load'); pg.wait_for_timeout(1400)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }"); pg.wait_for_timeout(1500)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel); pg.wait_for_timeout(280)
    for _ in range(5):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"): break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    # 옛 세이브 흉내 — 무료로 'gold' 를 들고 있던 상태
    old = pg.evaluate("""() => { const S = DS.game.state();
      const v = DS.V107.ensure(S); v.fire.owned = ['gold']; v.fire.on = 'gold';
      const key = Object.keys(localStorage).filter(k => k.indexOf('dot-soccer') >= 0);
      return { keys: key }; }""")
    print('KEYS', old)
    pg.evaluate("""() => { const S = DS.game.state(); if (DS.game.save) { DS.game.save(); } }""")
    pg.wait_for_timeout(400)
    pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }"); pg.wait_for_timeout(1600)
    print('AFTER RELOAD', json.dumps(pg.evaluate("() => DS.game.v207.fire()"), ensure_ascii=False))
    # 경기 엔진 스킨 목록에 basic 이 있는가
    print('SKINS', pg.evaluate("() => ({ match: (DS.Match.qaV105 ? DS.Match.qaV105().skins : null) })"))
    br.close()
