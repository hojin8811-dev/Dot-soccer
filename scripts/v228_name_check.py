#!/usr/bin/env python3
"""v228 ③ 상대 동명 차단 검증 — 전 구단×포메이션 이름표 중복 0, on/off 대조."""
import os, functools, http.server, socketserver, threading, importlib.util
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
PORT=int(os.environ.get('DS_PORT','9758'))
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
V97=load('v97n',os.path.join(HERE,'v97_check.py'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def handle_error(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(H,directory=REPO))
threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
    pg=br.new_page(viewport={'width':844,'height':390})
    pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
    pg.goto('http://127.0.0.1:%d/index.html?v=228&b=259&lang=ko&notitle=1&noopening=1'%PORT,wait_until='load')
    pg.wait_for_timeout(2000); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
    out=pg.evaluate("""()=>{
      const forms=['4-4-2','4-3-3D','3-5-2W','5-3-2D','4-2-3-1W'];
      function scan(on){
        DS.game.qaV228(on);
        let squads=0,dupSquads=0,dupNames=0,examples=[];
        for(const t of DS.TEAMS){ for(const f of forms){
          const names=DS.game.qaV228().awayNames(t,f);
          squads++;
          const seen={},dups=[];
          for(const n of names){ if(seen[n])dups.push(n); seen[n]=1; }
          if(dups.length){dupSquads++;dupNames+=dups.length; if(examples.length<3)examples.push(t.id+'/'+f+':'+dups.join(','));}
        }}
        return {squads,dupSquads,dupNames,examples};
      }
      const off=scan(false), on=scan(true);
      // 결정성: 같은 팀/포메이션 두 번 = 같은 이름표
      const a=DS.game.qaV228().awayNames(DS.TEAMS[0],'4-4-2');
      const b=DS.game.qaV228().awayNames(DS.TEAMS[0],'4-4-2');
      return {off,on,deterministic:JSON.stringify(a)===JSON.stringify(b),fixed:DS.game.qaV228().name228.fixed};
    }""")
    print(out)
    print('PAGEERRORS',len(errs),errs[:3])
    br.close()
