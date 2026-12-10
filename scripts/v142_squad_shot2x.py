import os, functools, http.server, socketserver, threading
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH','/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT=9393
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),functools.partial(H,directory=REPO))
threading.Thread(target=srv.serve_forever,daemon=True).start()
BOOT=open(os.path.join(REPO,'scripts','v141e_check.py'),encoding='utf-8').read().split('BOOT = """')[1].split('"""')[0]
OUT='/workspace/downloads/v142'
with sync_playwright() as pw:
    br=pw.chromium.launch()
    for form in ['4-2-2-2W','4-4-2W','3-5-2W']:
        pg=br.new_page(viewport={'width':844,'height':390},device_scale_factor=2)
        pg.goto('http://127.0.0.1:%d/index.html?v=142&b=162&notitle=1&noopening=1&lang=ko'%PORT)
        pg.wait_for_timeout(2500); pg.evaluate(BOOT); pg.wait_for_timeout(400)
        pg.evaluate("""(f)=>{const S=DS.game.state();S.formation=f;DS.game.save();DS.game.setTab('home');DS.game.setTab('squad');}""",form)
        pg.wait_for_timeout(900)
        box=pg.evaluate("()=>{const r=document.getElementById('pitch-squad').getBoundingClientRect();return {x:r.left,y:r.top,width:r.width,height:r.height};}")
        pg.screenshot(path=os.path.join(OUT,'squad-%s-844x390-board2x.png'%form),clip=box)
        pg.screenshot(path=os.path.join(OUT,'squad-%s-844x390-full2x.png'%form))
        pg.close()
    br.close()
print('ok')
