# v233 verification: FA cup R32 opponent for Div2 club is Div2-tier (<=66), bracket intact
import os,functools,http.server,socketserver,threading,importlib.util
from playwright.sync_api import sync_playwright
REPO=os.path.expanduser('~/workspace/projects/Dot-soccer');PORT=9792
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
    pg.wait_for_timeout(2000);pg.evaluate(V97.CLEAN);pg.wait_for_timeout(500)
    out=pg.evaluate("""()=>{
      const S=DS.game.state(); const ties=S.cup.rounds[0];
      const mine=ties.find(t=>t.h==='me'||t.a==='me');
      const opp=mine.h==='me'?mine.a:mine.h;
      const all=[...DS.teamsOf(1),...DS.teamsOf(2)];
      const team=all.find(t=>t.id===opp);
      const ids=ties.flatMap(t=>[t.h,t.a]);
      return {div:S.division,ties:ties.length,opp:opp,oppPow:team?team.strength:null,
              uniq:new Set(ids).size,hasMe:ids.includes('me')};}""")
    print(out)
    assert out['div']==2 and out['ties']==16 and out['uniq']==32 and out['hasMe']
    assert out['oppPow'] is not None and out['oppPow']<=66,out
    print('pageerrors',len(errs),errs[:3]); assert not errs
    br.close()
print('v233_check PASS')
