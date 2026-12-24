#!/usr/bin/env python3
"""v247 B3 — 브리지 없을 때 테스트 광고 보상 차단 검증."""
import os, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
PORT=int(os.environ.get('DS_PORT','9847')); BASE='http://127.0.0.1:%d/'%PORT
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def main():
    socketserver.TCPServer.allow_reuse_address=True
    srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(HX,directory=REPO))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    errs=[]
    with sync_playwright() as pw:
        br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=br.new_context(viewport={'width':844,'height':390}); pg=ctx.new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
        pg.goto(BASE+'?lang=ko&notitle=1&noopening=1',wait_until='load'); pg.wait_for_timeout(2200)
        r=pg.evaluate("""() => { var out={}, S=DS.game.state(); out.money0=S.money;
          out.bridge=DS.IAP.adBridge(); out.test=DS.IAP.adTestAllowed();
          out.gold=DS.IAP.rewardShow('gold',function(x){out.goldCb=x;});
          out.cond=DS.IAP.rewardShow('cond',function(x){out.condCb=x;});
          out.scout=DS.IAP.rewardShow('scout',function(x){out.scoutCb=x;});
          out.skip=DS.IAP.rewardShow('skip',function(x){out.skipCb=x;});
          out.watch=DS.IAP.adWatch('t','s','x',function(x){out.watchCb=x;});
          out.money1=S.money; out.state=DS.IAP.rewardState();
          out.modal=document.getElementById('m-iap-rw').className;
          // 브리지 있는 척: 대기 중 1회만 지급, 두 번째 콜백 무시
          window.AndroidAds={showRewarded:function(k){out.shown=k;}};
          out.withBridge=DS.IAP.rewardShow('gold',function(x){out.bridgeCb=x;});
          window.__DS_REWARD_CB(true); out.money2=S.money;
          window.__DS_REWARD_CB(true); out.money3=S.money;
          delete window.AndroidAds;
          return out; }""")
        print(r); print('pageerrors',errs)
        assert r['bridge'] is False and r['test'] is False
        for k in ('gold','cond','scout','skip','watch'):
            assert r[k]['ok'] is False and r[k]['error']=='no_bridge', (k,r[k])
        assert r['money0']==r['money1'] and r['state']['gold']==0
        assert 'on' not in r['modal'].split()
        assert r['withBridge']['bridge']=='android' and r['money2']==r['money1']+500 and r['money3']==r['money2']
        assert not errs
        print('PASS v247')
if __name__=='__main__': main()
