#!/usr/bin/env python3
"""v195 스크린샷 — 로비 스카우트 원클릭(적용 전/후, ko·en·ja) + 스카우트 카드 확대 + 경기 장면."""
import os, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9805'))
OUT = os.environ.get('OUT', '/workspace/downloads/v195-live')
os.makedirs(OUT, exist_ok=True)
Q = '?v=195&b=226'
STATE = '/workspace/downloads/v189/state-2r.json'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


def quiet(pg):
    for _ in range(4):
        st = pg.evaluate("""() => {
          const s = document.querySelector('#m-sec.on');
          if (s) { const c = s.querySelector('[data-act="secclose"]'); if (c) { c.click(); return 1; } s.classList.remove('on'); return 1; }
          const m = document.querySelector('#modal.on');
          if (m) { const c = m.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 1; } m.classList.remove('on'); return 1; }
          const o = document.querySelector('#m-overlay.on');
          if (o && !document.body.classList.contains('in-match')) { o.classList.remove('on'); return 1; }
          return 0; }""")
        if not st:
            return
        pg.wait_for_timeout(200)


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    for lang in ['ko', 'en', 'ja']:
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE, service_workers='block')
        pg = ctx.new_page()
        pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + '&unlock=1', wait_until='load')
        pg.wait_for_timeout(600)
        try:
            pg.click('#title-start', timeout=1800)
        except Exception:
            pass
        pg.wait_for_timeout(1600)
        quiet(pg)
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'lobby-%s-before.png' % lang))
        el = pg.query_selector('#screen-home .lbp-scout')
        if el:
            el.screenshot(path=os.path.join(OUT, 'scout-%s-before.png' % lang))
        pg.evaluate("() => { const c = document.querySelector('#screen-home .lbp-tac'); if (c) { c.click(); } }")
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(OUT, 'lobby-%s-applied.png' % lang))
        el = pg.query_selector('#screen-home .lbp-scout')
        if el:
            el.screenshot(path=os.path.join(OUT, 'scout-%s-applied.png' % lang))
        print(lang, 'chip:', pg.evaluate("() => { const c=document.querySelector('#screen-home .lbp-tac'); return c? c.innerText : 'none'; }"),
              '| toast:', pg.evaluate("() => { const t=document.querySelector('#toast.on')||document.querySelector('#toast'); return t? t.innerText : ''; }"), flush=True)
        ctx.close()
    br.close()
