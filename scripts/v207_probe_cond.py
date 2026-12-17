import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9893
Q = '?v=207&b=238&noopening=1&lang=ko'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state='/workspace/downloads/v189/state-2r.json', service_workers='block')
    pg = ctx.new_page()
    pg.goto(BASE + 'index.html' + Q, wait_until='load'); pg.wait_for_timeout(1400)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }"); pg.wait_for_timeout(1500)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel); pg.wait_for_timeout(280)
    for _ in range(5):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"): break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const S = DS.game.state(); S.lineup.forEach((id,i)=>{const p=S.squad.find(q=>q.id===id); if(p) p.cond = 20+i*2;}); DS.game.renderAll(); }")
    pg.wait_for_timeout(400)
    txt = pg.evaluate("() => (document.querySelector('#screen-home')||{}).innerText || ''")
    print('HOME TXT:', txt[:1200].replace('\n',' | '))
    print('COND:', pg.evaluate("() => DS.game.state().condition"))
    print('COND ELEMS:', pg.evaluate("""() => [...document.querySelectorAll('#screen-home *')].filter(e => (e.textContent||'').match(/컨디션/) && e.children.length === 0).slice(0,10).map(e => (e.className||'') + ':' + e.textContent.slice(0,40))"""))
    br.close()
