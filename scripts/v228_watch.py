#!/usr/bin/env python3
"""v217 실경기 관전 5경기 — 실제 렌더 루프로 90분 완주(844x390), 거리·루트·패스 수집."""
import os, json, functools, http.server, socketserver, threading, importlib.util
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
PORT=int(os.environ.get('DS_PORT','9748')); OUT='/tmp/v228-watch'; os.makedirs(OUT,exist_ok=True)
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
SIMMOD=load('v215sim','scripts/v215_sim.py') if False else None
# BUILD/V97은 v214_sim에서 가져오되 서버 중복 기동을 피하려 텍스트로 추출
src=open(os.path.join(HERE,'v228_sim.py')).read()
BUILD=src.split('BUILD = r"""')[1].split('"""')[0]
V97=load('v97w',os.path.join(HERE,'v97_check.py'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def handle_error(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(H,directory=REPO))
threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]; results=[]
scens=[('4-4-2','4-3-3','balanced'),('4-3-3','4-4-2','attacking'),('4-2-3-1','3-5-2','balanced'),
       ('3-5-2','4-2-3-1','defensive'),('4-4-2','4-3-3','allout')]
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome', args=['--no-sandbox','--disable-dev-shm-usage'])
    pg=br.new_page(viewport={'width':844,'height':390})
    pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
    pg.goto('http://127.0.0.1:%d/index.html?v=228&b=259&lang=ko&notitle=1&noopening=1'%PORT,wait_until='load')
    pg.wait_for_timeout(2000); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
    pg.evaluate("()=>{try{DS.game.act('kickoff')}catch(e){}}"); pg.wait_for_timeout(1800)
    pg.evaluate("()=>{if(DS.Match.running)DS.Match.stop();}")
    for i,(hf,af,ment) in enumerate(scens):
        pg.evaluate("(a)=>{("+V97.SEED+")(a.seed); return ("+BUILD+")(a);}",
            {'seed':9100+i*137,'hform':hf,'htac':'balanced','aform':af,'atac':'balanced','hovr':62,'aovr':62,'ment':ment})
        pg.evaluate("""()=>{window.__B.lineup.forEach(s=>{s.player.cond=65;});window.__B.awayPlayers.forEach(q=>{q.cond=65;});}""")
        pg.evaluate("""()=>{const M=DS.Match; if(M.setMuted)M.setMuted(true); if(M.running)M.stop();
          M.start(Object.assign({},window.__B)); document.body.classList.add('in-match');}""")
        pg.wait_for_timeout(600)
        pg.evaluate("""()=>{const e=document.querySelector('#m-speeds [data-v="2"]');if(e)e.click();
          const a=document.querySelector('#m-auto');if(a&&!a.classList.contains('on'))a.click();}""")
        shot=False; done=False; htStam=None; endStam=None; halfRec=None; layerMax=0; layerOverlap=0; layerSamples=0
        for tick in range(600):
            pg.wait_for_timeout(300)
            st=pg.evaluate("""()=>{const M=DS.Match;
              const ov=document.getElementById('m-overlay');
              if(ov&&ov.classList.contains('on')&&ov.querySelector('.tut')){const s=ov.querySelector('[data-act="tutskip"]');if(s)s.click();}
              if(M.paused&&!M.halftime){M.paused=false;}
              const ps=(M.v130Stam?M.v130Stam().players:[]);
              const stam=ps.length?ps.reduce((a,q)=>a+(q.stam||0),0)/ps.length:null;
              const stamMin=ps.length?Math.min.apply(null,ps.map(q=>q.stam||0)):null;
              const below50=ps.filter(q=>(q.stam||0)<=50).length;
              const layers=[document.getElementById('m-banner'),document.getElementById('m-sit'),document.getElementById('m-cutin'),document.getElementById('m-wcut'),document.getElementById('m-tip47'),document.getElementById('toast')].filter(e=>e&&e.classList.contains('on')).length+(((document.getElementById('m-comm-body')||{}).children||[]).length?1:0)+((M.matchupState&&M.matchupState().fx.t>0)?1:0);
              return {phase:M.phase,clock:M.clock,halftime:!!M.halftime,minute:(M.minute?M.minute():null),clockLabel:(document.getElementById('m-clock')||{}).textContent,score:M.homeScore+':'+M.awayScore,stam:stam,stamMin:stamMin,below50:below50,layers:layers,sitOn:!!(document.getElementById('m-sit')&&document.getElementById('m-sit').classList.contains('on')),bannerOn:!!(document.getElementById('m-banner')&&document.getElementById('m-banner').classList.contains('on'))}}""")
            layerSamples+=1; layerMax=max(layerMax,st.get('layers') or 0)
            if (st.get('layers') or 0)>1: layerOverlap+=1
            if st.get('halftime') and halfRec is None:
                pg.wait_for_timeout(1500)
                st2=pg.evaluate("""()=>{const M=DS.Match;return {clock:M.clock,minute:(M.minute?M.minute():null),clockLabel:(document.getElementById('m-clock')||{}).textContent,halftime:!!M.halftime}}""")
                halfRec={'before':st,'afterWait':st2}
                pg.evaluate("()=>{DS.Match.resume();}")
            if not shot and st['clock']>20:
                pg.screenshot(path=os.path.join(OUT,'watch%d.png'%(i+1))); shot=True
            if htStam is None and st['clock']>=45: htStam=st
            endStam=st
            if st['phase']=='ended': done=True; break
        ev=pg.evaluate("""()=>{const M=DS.Match;const v2=M.v202();const v11=M.v211();const v5=M.v195();
          return {score:M.homeScore+':'+M.awayScore,shotD:v2.shotD,goalD:v2.goalD,entBox:v2.entBox,
          cross:v5.cross,cut:v5.cut,comm:(M.v216?{drop:M.v216().t.commDrop,sitSkip:M.v216().t.sitSkip,clearSit:M.v216().t.bannerClearSit,bubbleSkip:M.v216().t.bubbleSkip,comm224Drop:M.v216().t.comm224Drop,finalGate224:M.v216().t.finalGate224,label225:M.v216().t.label225,comm225Drop:M.v216().t.comm225Drop,comm225Clear:M.v216().t.comm225Clear,sitKill225:M.v216().t.sitKill225,routeGate225:M.v216().t.routeGate225,chance226:M.v216().t.chance226,sterile226:M.v216().t.sterile226,route226:M.v216().t.route226,label226:M.v216().t.label226,comm226Clear:M.v216().t.comm226Clear,label227:M.v216().t.label227,route227:M.v216().t.route227,chance227:M.v216().t.chance227,shotMin227:M.v216().t.shotMin227,route228:M.v216().t.route228,side228:M.v216().t.side228,routeSide228:M.v216().t.routeSide228,vis224:(M.v216().t.visN224?Math.round(M.v216().t.vis224/M.v216().t.visN224*10)/10:null),touch224:(M.v216().t.visN224?Math.round(M.v216().t.touch224/M.v216().t.visN224*1000)/1000:null)}:null),tackles:(M.qaSim?null:null),cand:(M.v216?M.v216().t.cand:null),follow:v11.followShots,corners:v11.corners,pick:(M.v216?M.v216().t.pick:null)}}""")
        ev.update({'halfRec':halfRec,'htStam':htStam,'endStam':endStam,'match':i+1,'form':hf+' vs '+af,'ment':ment,'done':done,'layerMax':layerMax,'layerOverlapSamples':layerOverlap,'layerSamples':layerSamples})
        results.append(ev); print(json.dumps(ev,ensure_ascii=False),flush=True)
        pg.evaluate("()=>{if(DS.Match.running)DS.Match.stop();}")
    br.close()
print('PAGEERRORS',len(errs),errs[:3])
json.dump(results,open(os.path.join(OUT,'results.json'),'w'),ensure_ascii=False,indent=1)
