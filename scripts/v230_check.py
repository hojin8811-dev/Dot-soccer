# v230 verification: deadlock console silence, autoMode persistence, result foot, iap recovery, youth cap, data-act
import os,functools,http.server,socketserver,threading,importlib.util
from playwright.sync_api import sync_playwright
REPO=os.path.expanduser('~/workspace/projects/Dot-soccer');PORT=9772
src=open(os.path.join(REPO,'scripts/v228_sim.py')).read()
BUILD=src.split('BUILD = r"""')[1].split('"""')[0]
SIM=src.split('SIM = r"""')[1].split('"""')[0]
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
V97=load('v97p',os.path.join(REPO,'scripts/v97_check.py'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def handle_error(self,*a):pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(H,directory=REPO))
threading.Thread(target=srv.serve_forever,daemon=True).start()
warns=[];errs=[]
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
    pg=br.new_page(viewport={'width':844,'height':390})
    pg.on('console',lambda m: warns.append(m.text) if '데드락' in m.text else None)
    pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=230&b=261&lang=ko&notitle=1&noopening=1',wait_until='load')
    pg.wait_for_timeout(2000);pg.evaluate(V97.CLEAN);pg.wait_for_timeout(300)
    print('data-act hub tiles',pg.evaluate("()=>document.querySelectorAll('[data-act^=\"hub:\"]').length"))
    pg.evaluate("()=>{try{DS.game.act('kickoff')}catch(e){}}");pg.wait_for_timeout(1500)
    print('autoMode after setAuto late',pg.evaluate("()=>{DS.Match.setAuto(true);return DS.Match.isAuto()}"))
    pg.evaluate("()=>{if(DS.Match.running)DS.Match.stop();}")
    total=0;scores=[]
    for i in range(24):
        seed=9100+i*41
        pg.evaluate("(a)=>{("+V97.SEED+")(a.seed);return ("+BUILD+")(a);}",
            {'seed':seed,'hform':'4-4-2','htac':'balanced','aform':'4-3-3','atac':'balanced','hovr':62,'aovr':62,'ment':'balanced'})
        pg.evaluate("()=>{if(DS.Match.qaV99Reset)DS.Match.qaV99Reset();}")
        out=pg.evaluate(SIM,{'v197':True,'v200':True,'v202':True,'v203':True,'v209':True,'v211':True,'v216':True,'tune216':None,'seed':seed})
        v99=pg.evaluate("()=>DS.Match.v99().stuck")
        total+=v99['fired'];scores.append((out['r'].get('home'),out['r'].get('away')))
    blow=sum(1 for h,a in scores if abs(h-a)>=4 or h+a>=8)
    print('deadlock fired',total,'console warns',len(warns),'scores',scores)
    print('blowout( margin>=4 or total>=8 )',blow,'/24  per38rounds',round(blow/24*38,1))
    print('pageerrors',len(errs),errs[:3])
    br.close()
