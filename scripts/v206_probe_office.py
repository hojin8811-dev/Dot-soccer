#!/usr/bin/env python3
"""구단 사무국 DOM 탐색용 프로브 — 클럽 허브가 왜 비었는지 확인."""
import os, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9891


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state='/workspace/downloads/v189/state-2r.json', service_workers='block')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=206&b=237&noopening=1&lang=ko', wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    for sel in ('.iad-skip', '#op-skip'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(300)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important'))); document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const t = document.querySelector('[data-act=\"tab\"][data-tab=\"club\"]'); if (t) { t.click(); } }")
    pg.wait_for_timeout(1200)
    print('hub on:', pg.evaluate("() => { try { return DS.Hub && DS.Hub.on && DS.Hub.on('club'); } catch (e) { return 'err ' + e; } }"))
    print('clubScreen len:', pg.evaluate("() => { try { return String(DS.Hub.clubScreen()).length; } catch (e) { return 'ERR ' + e; } }"))
    print('hub keys:', pg.evaluate("() => Object.keys(DS.Hub || {})"))
    print('screen-club in doc:', pg.evaluate("() => !!document.getElementById('screen-club')"))
    print('screen-club html len:', pg.evaluate("() => { const e = document.getElementById('screen-club'); return e ? e.innerHTML.length : -1; }"))
    print('screen-club style:', pg.evaluate("() => { const e = document.getElementById('screen-club'); return e ? getComputedStyle(e).display : ''; }"))
    print('active screens:', pg.evaluate("() => [...document.querySelectorAll('.screen')].filter(e => e.classList.contains('on')).map(e => e.id)"))
    print('hubs:', pg.evaluate("() => [...document.querySelectorAll('[data-hub]')].map(e => e.getAttribute('data-hub'))"))
    print('zone body:', pg.evaluate("() => { try { return String(DS.Zone.body('club', 'office')).length; } catch (e) { return 'ERR ' + e; } }"))
    print('errs:', errs[:3])
    pg.screenshot(path='/workspace/tmp_office_debug.png')
    br.close()
