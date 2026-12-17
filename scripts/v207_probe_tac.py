import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9894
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
    out = pg.evaluate("""() => { const S = DS.game.state();
      const mgr = S.manager;
      const owns = Object.keys(DS.FORMATIONS).filter(f => DS.mgrOwnsFormation(mgr, f));
      const opp = DS.game.v207.tac().rec;
      return { formation: S.formation, mgr: (mgr && (mgr.name || mgr.id)) || null, owns: owns, tac: opp }; }""")
    print(json.dumps(out, ensure_ascii=False))
    pg.evaluate("""() => { const S = DS.game.state(); S.ctac = {line:25,press:25,wide:25}; S.touch = S.touch||{}; S.touch.mentality='defensive';
      DS.game.renderAll(); }""")
    pg.wait_for_timeout(200)
    r = pg.evaluate("""() => { const b = document.querySelector('[data-act="v195tac"]'); if(!b) return {noChip:1};
      b.click(); return {}; }""")
    pg.wait_for_timeout(600)
    print(json.dumps(pg.evaluate("() => DS.game.v207.tac()"), ensure_ascii=False))
    print('formation after:', pg.evaluate("() => DS.game.state().formation"))
    br.close()
