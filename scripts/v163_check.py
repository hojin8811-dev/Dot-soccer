import os, functools, http.server, socketserver, threading, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9571
OUT = '/workspace/ds-v163-work/shots'
os.makedirs(OUT, exist_ok=True)
ERRS = []


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/index.html?v=163&b=191' % PORT

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: ERRS.append('console.error: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('response', lambda r: ERRS.append('HTTP %d: %s' % (r.status, r.url)) if r.status >= 400 else None)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(900)
    pg.evaluate("""(b)=>{localStorage.clear(); const o=JSON.parse(b); Object.keys(o).forEach(k=>localStorage.setItem(k,o[k]));}""",
                open('/workspace/ds-v151/v151d-save.json', encoding='utf-8').read())
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(3000)
    pg.evaluate("()=>{const b=document.getElementById('title-start'); if(b)b.click();}")
    pg.wait_for_timeout(1800)
    pg.screenshot(path=OUT+'/v163-01-home.png')
    for _ in range(6):
        st = pg.evaluate("""()=>['modal','m-sec'].filter(id=>{const e=document.getElementById(id); return e&&String(e.className).indexOf('on')>=0;})""")
        if not st:
            break
        pg.evaluate("()=>{const b=document.querySelector('[data-act=\\\"secclose\\\"],#modal [data-act=\\\"closemodal\\\"]'); if(b)b.click();}")
        pg.wait_for_timeout(600)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\\\"tab\\\"][data-tab=\\\"squad\\\"]'); if(b)b.click();}")
    pg.wait_for_timeout(2400)
    pg.screenshot(path=OUT+'/v163-02-squad.png')
    info = pg.evaluate("""()=>{
      const out=[];
      document.querySelectorAll('img').forEach(im=>{ if(im.src.indexOf('portraits')>=0 && im.getBoundingClientRect().width>0)
        out.push({src:im.src.split('/portraits/')[1], w:Math.round(im.getBoundingClientRect().width), nat:im.naturalWidth+'x'+im.naturalHeight, ok:im.complete&&im.naturalWidth>0}); });
      return out;}""")
    print('portrait imgs:', len(info))
    print(json.dumps(info, ensure_ascii=False)[:1500])
    # player detail (tap first head)
    pg.evaluate("""()=>{const im=[...document.querySelectorAll('img')].find(i=>i.src.indexOf('/portraits/head/')>=0); if(im) im.click();}""")
    pg.wait_for_timeout(1500)
    pg.screenshot(path=OUT+'/v163-03-pinfo.png')
    # transfer market (different pool incl. new portraits by id band)
    pg.evaluate("()=>{const b=document.querySelector('[data-act=\\\"closemodal\\\"],[data-act=\\\"close\\\"],#modal [data-act=\\\"closemodal\\\"]'); if(b)b.click();}")
    pg.wait_for_timeout(700)
    for tab in ('transfer', 'club'):
        pg.evaluate("(t)=>{const b=document.querySelector('[data-act=\\\"tab\\\"][data-tab=\\\"'+t+'\\\"]'); if(b)b.click();}", tab)
        pg.wait_for_timeout(2200)
        pg.screenshot(path=OUT+'/v163-04-%s.png' % tab)
    imgs2 = pg.evaluate("""()=>{const o=[];document.querySelectorAll('img').forEach(im=>{const r=im.getBoundingClientRect(); if(im.src.indexOf('portraits')>=0&&r.width>0) o.push(im.src.split('/portraits/')[1]);});return o;}""")
    print('portraits now:', json.dumps(imgs2, ensure_ascii=False)[:800])
    print('ERRS', json.dumps(ERRS[:15], ensure_ascii=False))
    print('ver', pg.evaluate("document.querySelector('script[src*=\"data.js\"]')?.getAttribute('src')"))
    print('cache', pg.evaluate("async()=>{const ks=await caches.keys(); return ks;}"))
    # portrait orientation 390x844
    pg2 = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg2.on('pageerror', lambda e: ERRS.append('pageerror2: ' + str(e)[:200]))
    pg2.on('response', lambda r: ERRS.append('HTTP2 %d: %s' % (r.status, r.url)) if r.status >= 400 else None)
    pg2.goto(URL, wait_until='load')
    pg2.wait_for_timeout(2500)
    pg2.screenshot(path=OUT+'/v163-05-portrait.png')
    print('ERRS2', json.dumps(ERRS[-6:], ensure_ascii=False))
    b.close()
srv.shutdown()
