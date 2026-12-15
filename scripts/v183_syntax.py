#!/usr/bin/env python3
"""v183 js 문법·부팅 빠른 점검 (헤드리스 크로미움)."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9793'))


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    for f in ['js/match.js', 'js/game.js']:
        msg = pg.evaluate("(src)=>{try{new Function(src); return '';}catch(e){return String(e.message);}}",
                          open(os.path.join(REPO, f), encoding='utf-8').read())
        print(f, 'syntax:', msg or 'OK')
    pg.goto(BASE + 'index.html', wait_until='load')
    pg.wait_for_timeout(2500)
    print('hooks', pg.evaluate("()=>({v183: typeof DS.Match.v183, qa: typeof DS.Match.qaV183, ver: (DS.VER||{}).label})"))
    print('console errors', errs[:5])
    br.close()
