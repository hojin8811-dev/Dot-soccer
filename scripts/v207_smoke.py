#!/usr/bin/env python3
"""v207 스모크 — 부팅 · DS.VER · 콘솔 0 · 404 0 · 기본 폭죽 · 쿠폰 시트."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9890'))
Q = '?v=207&b=238&noopening=1&lang=ko'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


def main():
    errs, herr = [], []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        pg.on('console', lambda m: (errs.append('console.' + m.type + ': ' + m.text[:300]) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
        pg.on('response', lambda r: (herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
        pg.goto(BASE + 'index.html' + Q, wait_until='load')
        pg.wait_for_timeout(1500)
        pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(1600)
        for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
            pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
            pg.wait_for_timeout(300)
        for _ in range(5):
            if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
                break
            pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
            pg.wait_for_timeout(600)
        pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
            document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
          document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
        pg.wait_for_timeout(300)
        ver = pg.evaluate("() => DS.VER")
        fire = pg.evaluate("() => DS.game.v207.fire()")
        coupons = pg.evaluate("() => DS.game.v207.coupons()")
        print('VER', json.dumps(ver, ensure_ascii=False))
        print('FIRE', json.dumps(fire, ensure_ascii=False))
        print('COUPONS', json.dumps(coupons, ensure_ascii=False))
        print('SHEET', pg.evaluate("() => DS.game.v207.couponSheet()"))
        print('ERRS', json.dumps(errs[:6], ensure_ascii=False))
        print('HERR', json.dumps(herr[:6], ensure_ascii=False))
        pg.screenshot(path='/workspace/downloads/v207-live/smoke-lobby.png')
        ctx.close()
        br.close()


main()
