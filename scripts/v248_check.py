#!/usr/bin/env python3
"""v248 H1/H2 — CSS 번들 + SW precache 축소, 콜드 로드 요청 수 측정."""
import os, functools, http.server, socketserver, threading, time
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
PORT=int(os.environ.get('DS_PORT','9848')); BASE='http://127.0.0.1:%d/'%PORT
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def main():
    socketserver.TCPServer.allow_reuse_address=True
    srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(HX,directory=REPO))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    errs=[]; reqs=[]
    with sync_playwright() as pw:
        br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=br.new_context(viewport={'width':844,'height':390}); pg=ctx.new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
        pg.on('request',lambda r:reqs.append(r.url))
        t0=time.time(); pg.goto(BASE+'?lang=ko&notitle=1&noopening=1',wait_until='load')
        load_s=time.time()-t0; n_load=len(reqs)
        pg.wait_for_timeout(3500)
        css=[u for u in reqs if '.css' in u]
        style=pg.evaluate("""() => { var b=getComputedStyle(document.body);
          return {bg:b.backgroundColor, font:b.fontFamily.slice(0,40),
                  sheets:document.styleSheets.length,
                  save:!!localStorage.getItem('dot-soccer-v3-save')}; }""")
        caches=pg.evaluate("""async () => { var ks=await caches.keys(), out={};
          for (var k of ks) { var c=await caches.open(k); out[k]=(await c.keys()).length; } return out; }""")
        pg.screenshot(path=os.path.expanduser('~/workspace/projects/dot-soccer-v248-load.png'))
        print('load_s',round(load_s,2),'req_at_load',n_load,'req_total',len(reqs),'css_req',len(css))
        print('style',style); print('caches',caches); print('pageerrors',errs)
        assert len(css)==1 and 'bundle.css' in css[0]
        assert n_load<=90, n_load
        assert style['save'] and not errs
        print('PASS v248')
if __name__=='__main__': main()
