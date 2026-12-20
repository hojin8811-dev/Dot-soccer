# v231 verification: gold pack rates, label231 params, cutin size
import os,functools,http.server,socketserver,threading,importlib.util
from playwright.sync_api import sync_playwright
REPO=os.path.expanduser('~/workspace/projects/Dot-soccer');PORT=9785
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
V97=load('v97p',os.path.join(REPO,'scripts/v97_check.py'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def handle_error(self,*a):pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(H,directory=REPO))
threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
    pg=br.new_page(viewport={'width':844,'height':390})
    pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html?lang=ko&notitle=1&noopening=1',wait_until='load')
    pg.wait_for_timeout(2000);pg.evaluate(V97.CLEAN);pg.wait_for_timeout(300)
    shop=pg.evaluate("""()=>{
      const ok=DS.IAP&&DS.IAP.open?DS.IAP.open():false;
      const body=document.getElementById('iap-body');
      const txt=body?body.innerText:'';
      const rates=[...txt.matchAll(/1원당\\s*([0-9.]+)/g)].map(m=>parseFloat(m[1]));
      return {ok:ok,rates:rates,has15000:txt.includes('15,000'),has27500:txt.includes('27,500'),
              has17500:txt.includes('17,500'),has35000:txt.includes('35,000'),has55000:txt.includes('55,000')};
    }""")
    print('shop',shop)
    assert shop['rates']==[4.17,4.54,5.0,5.56], shop
    assert shop['has15000'] and shop['has27500'] and shop['has55000'] and not shop['has17500']
    cfg=pg.evaluate("()=>{const c=DS.Match.v216().cfg;return {label231:c.label231,chance226:c.chance226,cutK227:c.cutK227,cutGateDist:c.cutGateDist,wDribble:c.wDribble};}")
    print('cfg',cfg)
    assert cfg=={'label231':1,'chance226':1.5,'cutK227':1.7,'cutGateDist':40,'wDribble':0.52}
    print('pageerrors',len(errs),errs[:3])
    assert not errs
    br.close()
print('v231_check PASS')
