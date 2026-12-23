#!/usr/bin/env python3
"""v243 — 패스 비중 -20%·쉬운 패스 성공·태클/몸싸움 탈취 검증.
동등 OVR70·4-4-2·균형, 같은 시드 40경기. DS_TUNE='{"pass243":0}' 이면 롤백 A/B.
기준(v242, 같은 40시드): 패스시도 181.2 성공률 69.1% 실패 53.1 태클 9.57 득실 2.05/1.43
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
from collections import Counter
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
PORT=int(os.environ.get('DS_PORT','9823')); N=int(os.environ.get('DS_N','40'))
TUNE=json.loads(os.environ.get('DS_TUNE','{}'))
BASE='http://127.0.0.1:%d/'%PORT
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97=load('v243_v97',os.path.join(HERE,'v97_check.py')); V234=load('v243_v234',os.path.join(HERE,'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def main():
    socketserver.TCPServer.allow_reuse_address=True
    srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(HX,directory=REPO))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    errs=[]; rows=[]
    with sync_playwright() as pw:
        br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
        pg=br.new_page(viewport={'width':844,'height':390})
        pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
        pg.goto(BASE+'?lang=ko&notitle=1&noopening=1',wait_until='load')
        pg.wait_for_timeout(1800); pg.evaluate(V97.CLEAN); pg.wait_for_timeout(300)
        pg.evaluate("() => { try { DS.game.act('kickoff'); } catch(e){} }")
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); if (DS.Match.qaSetFxSeed) DS.Match.qaSetFxSeed(777); }")
        if TUNE: pg.evaluate("(t)=>DS.Match.qaV216(true,t)",TUNE)
        for i in range(N):
            seed=9100+i*41
            sc={'hform':'4-4-2','htac':'balanced','aform':'4-4-2','atac':'balanced','hovr':70,'aovr':70,'ment':'balanced'}
            pg.evaluate("(a) => { ("+V97.SEED+")(a.seed); return ("+V234.BUILD+")(a); }",dict(sc,seed=seed))
            r=pg.evaluate(V234.SIM,{'seed':seed})
            ex=pg.evaluate("""() => { const v=DS.Match.v130(); const t=DS.Match.v216().t;
              return {v130t:v.t, pickH:t.pick.home, pickA:t.pick.away, dec:t.dec, t243:{easyN:t.easyN,easyOk:t.easyOk,hardN:t.hardN,hardOk:t.hardOk,duel243:t.duel243},
                      pasAvg: v.players.filter(p=>p.side==='home'&&p.pos!=='GK').reduce((s,p)=>s+p.sub.pas,0)/10}; }""")
            if r: rows.append(dict(r,**ex))
        br.close()
    n=len(rows)
    def avg(f): return sum(f(r) for r in rows)/n
    pk=Counter()
    for r in rows:
        for k,v in r['pickH'].items(): pk[k]+=v
        for k,v in r['pickA'].items(): pk[k]+=v
    tot=sum(pk.values()) or 1
    pt=avg(lambda r:r['v130t']['passTry']['home']+r['v130t']['passTry']['away'])
    po=avg(lambda r:r['v130t']['passOk']['home']+r['v130t']['passOk']['away'])
    pf=avg(lambda r:r['v130t']['passFail']['home']+r['v130t']['passFail']['away'])
    print('tune',TUNE,'n',n,'pageerr',len(errs))
    print('득점 %.2f 실점 %.2f xG %.2f xGA %.2f 슛 %.1f 피슛 %.1f 점유 %.1f'%(avg(lambda r:r['home']),avg(lambda r:r['away']),avg(lambda r:r['xg']['home']),avg(lambda r:r['xg']['away']),avg(lambda r:r['shots']['home']),avg(lambda r:r['shots']['away']),avg(lambda r:r['poss'])))
    print('패스시도(양팀) %.1f 성공 %.1f 실패 %.1f 성공률 %.1f%% stats패스 %.1f shortN %.1f laneNear %.1f pasAvg %.1f'%(
        pt,po,pf,po/max(1,po+pf)*100,avg(lambda r:r['passes']['home']+r['passes']['away']),
        avg(lambda r:r['v130t'].get('shortN',0)),avg(lambda r:r['v130t'].get('laneNear',0)),avg(lambda r:r['pasAvg'])))
    print('태클성공(stats 양팀) %.2f tackleTry %.1f tackleWin %.1f intc %.1f'%(
        avg(lambda r:r['tackles']['home']+r['tackles']['away']),
        avg(lambda r:r['v130t']['tackleTry']['home']+r['v130t']['tackleTry']['away']),
        avg(lambda r:r['v130t']['tackleWin']['home']+r['v130t']['tackleWin']['away']),
        avg(lambda r:r['v130t']['intc']['home']+r['v130t']['intc']['away'])))
    print('쉬운패스 %.1f 성공률 %.1f%% 어려운패스 %.1f 성공률 %.1f%% 몸싸움프레임 %.0f gN %.1f gOk %.1f bN %.1f bOk %.1f'%(
        avg(lambda r:r['t243']['easyN']), avg(lambda r:r['t243']['easyOk'])/max(1,avg(lambda r:r['t243']['easyN']))*100,
        avg(lambda r:r['t243']['hardN']), avg(lambda r:r['t243']['hardOk'])/max(1,avg(lambda r:r['t243']['hardN']))*100,
        avg(lambda r:r['t243']['duel243']),
        avg(lambda r:r['v130t'].get('gN',0)),avg(lambda r:r['v130t'].get('gOk',0)),
        avg(lambda r:r['v130t'].get('bN',0)),avg(lambda r:r['v130t'].get('bOk',0))))
    print('루트비중',{k:round(v/tot*100,1) for k,v in pk.most_common()},'결정/경기 %.0f'%(tot/n))
    if os.environ.get('DS_MODE','check')=='check' and not TUNE:
        assert not errs
        assert pt < 160, pt            # 패스 시도 -20% 방향 (181 -> 145 안팎)
        assert pf < 50, pf             # 패스 실패 절대량 감소
        assert avg(lambda r:r['tackles']['home']+r['tackles']['away']) > 12
        assert avg(lambda r:r['t243']['easyOk'])/max(1,avg(lambda r:r['t243']['easyN'])) > 0.90
        assert 2.8 < avg(lambda r:r['home']+r['away']) < 4.2
        print('v243_check PASS')
    return 0
if __name__=='__main__': sys.exit(main())

