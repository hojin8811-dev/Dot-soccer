#!/usr/bin/env python3
"""v144 i18n — 영어 화면에서 30일 감독 패스·스킵권 라벨 확인."""
import os, functools, http.server, socketserver, threading
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9491
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
Q = '?v=144&b=167&notitle=1&noopening=1'
OUT = '/workspace/work/v144/shots'
import sys
sys.path.insert(0, os.path.join(REPO, 'scripts'))
from v144_check import clk, closeall, clear, founding, shot

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='en-US')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    clear(pg, BASE + 'index.html' + Q + '&lang=en&admin=1')
    founding(pg)
    clk(pg, '[data-act="iap"][data-tab="pass"]', 900)
    if not pg.evaluate("() => DS.IAP.isOpen()"):
        clk(pg, '[data-act="iap"]', 900)
    clk(pg, '.iap-tab[data-tab="pass"]', 800)
    pg.evaluate("() => { const c = document.querySelector('[data-pid=\"pass_30d\"]'); if (c) c.scrollIntoView({block:'center'}); }")
    pg.wait_for_timeout(400)
    shot(pg, 'v144-shop-pass-en-844x390')
    print('EN card:', pg.evaluate("() => { const c = document.querySelector('[data-pid=\"pass_30d\"]'); return c ? c.textContent.slice(0,200) : ''; }"))
    clk(pg, '[data-iap="close"]', 500)
    pg.evaluate("() => DS.game.skip.sheet(null)")
    pg.wait_for_timeout(600)
    shot(pg, 'v144-skip-sheet-en-844x390')
    print('EN skip:', pg.evaluate("() => (document.getElementById('modal').textContent||'').slice(0,220)"))
    print('ERRS', errs)
    br.close()
