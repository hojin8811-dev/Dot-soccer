#!/usr/bin/env python3
"""v244 — 크로스 조준 앵커·낙하 이동 + PK 대형 분산 검증.
동등 OVR70·4-4-2·균형, 같은 시드 40경기. DS_TUNE='{"cross244":0,"pk244":0}' 이면 롤백 A/B.
DS_SHOT=before|after 면 PK(원정)·크로스 캡처를 workspace/projects 에 남긴다.
"""
import os, sys, json, functools, http.server, socketserver, threading, importlib.util
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
PORT=int(os.environ.get('DS_PORT','9844')); N=int(os.environ.get('DS_N','40'))
TUNE=json.loads(os.environ.get('DS_TUNE','{}')); SHOT=os.environ.get('DS_SHOT','')
BASE='http://127.0.0.1:%d/'%PORT
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
V97=load('v244_v97',os.path.join(HERE,'v97_check.py')); V234=load('v244_v234',os.path.join(HERE,'v234_check.py'))
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def main():
    socketserver.TCPServer.allow_reuse_address=True
    srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(HX,directory=REPO))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    errs=[]; rows=[]; pk=None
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
        sc={'hform':'4-4-2','htac':'balanced','aform':'4-4-2','atac':'balanced','hovr':70,'aovr':70,'ment':'balanced'}
        # PK 대형 강제 확인 (+캡처)
        pg.evaluate("(a) => { ("+V97.SEED+")(a.seed); return ("+V234.BUILD+")(a); }",dict(sc,seed=4242))
        pg.evaluate("() => { DS.Match.start(Object.assign({}, window.__B)); DS.Match.setSpeed(1); }")
        pg.wait_for_timeout(2200)
        pg.evaluate("() => DS.Match.debugSetpiece('pk','away')")
        pg.wait_for_timeout(2550)
        if SHOT: pg.screenshot(path=os.path.join(REPO,'..','dot-soccer-v244-pk-%s.png'%SHOT))
        pk=pg.evaluate("() => { const t=DS.Match.v216().t; return {n:t.pk244n,xRange:t.pk244xRange,minD:t.pk244minD}; }")
        pg.evaluate("() => { if (DS.Match.running) DS.Match.stop(); }")
        if TUNE: pg.evaluate("(t)=>DS.Match.qaV216(true,t)",TUNE)
        for i in range(N):
            seed=9100+i*41
            pg.evaluate("(a) => { ("+V97.SEED+")(a.seed); return ("+V234.BUILD+")(a); }",dict(sc,seed=seed))
            r=pg.evaluate(V234.SIM,{'seed':seed})
            ex=pg.evaluate("""() => { const t=DS.Match.v216().t;
              return {c:{n:t.c244n,air:t.c244air,gnd:t.c244gnd,aimTgt:t.c244aimTgt,aimNear:t.c244aimNear,
                empty:t.c244empty,tgtProg:t.c244tgtProg,airWin:t.c244airWin,airDef:t.c244airDef,airGk:t.c244airGk,
                farWin:t.c244farWin,gndOk:t.c244gndOk,gndFail:t.c244gndFail},
                pkN:t.pk244n,pkXR:t.pk244xRange,pkMinD:t.pk244minD,log:t.c244log||[]}; }""")
            if r: rows.append(dict(r,**ex))
        br.close()
    n=len(rows)
    def avg(f): return sum(f(r) for r in rows)/n
    def tot(k): return sum(r['c'][k] for r in rows)
    cn=tot('n') or 1
    print('tune',TUNE,'n',n,'pageerr',len(errs),errs[:2])
    print('득점 %.2f 실점 %.2f xG %.2f xGA %.2f 슛 %.1f 피슛 %.1f'%(avg(lambda r:r['home']),avg(lambda r:r['away']),avg(lambda r:r['xg']['home']),avg(lambda r:r['xg']['away']),avg(lambda r:r['shots']['home']),avg(lambda r:r['shots']['away'])))
    print('크로스/경기 %.2f (공중 %.2f 땅볼 %.2f) 조준-타깃 %.2f 조준-최근접동료 %.2f 빈공간조준 %.1f%% 타깃진행도 %.3f'%(
        cn/n,tot('air')/n,tot('gnd')/n,tot('aimTgt')/cn,tot('aimNear')/cn,tot('empty')/cn*100,tot('tgtProg')/cn))
    airRes=tot('airWin')+tot('airDef')+tot('airGk') or 1
    print('공중크로스 해소/경기 %.2f 공격승 %.1f%% 수비승 %.1f%% GK %.1f%% 먼거리헤더승 %d 땅볼성공 %d/%d (%.1f%%)'%(
        airRes/n,tot('airWin')/airRes*100,tot('airDef')/airRes*100,tot('airGk')/airRes*100,tot('farWin'),
        tot('gndOk'),tot('gndOk')+tot('gndFail'),tot('gndOk')/max(1,tot('gndOk')+tot('gndFail'))*100))
    alllog=[x for r in rows for x in r['log']]
    alllog.sort(key=lambda x:-((x[3]-x[5])**2+(x[4]-x[6])**2))
    print('crosslog worst', alllog[:15])
    print('PK강제',pk,'경기중PK/경기 %.3f x폭 %.1f 최소간격 %.2f'%(avg(lambda r:r['pkN']),
        sum(r['pkXR'] for r in rows)/max(1,sum(r['pkN'] for r in rows)),
        sum(r['pkMinD'] for r in rows)/max(1,sum(r['pkN'] for r in rows))))
    if os.environ.get('DS_MODE','check')=='check' and not TUNE:
        assert not errs
        assert tot('aimTgt')/cn < 11.0, tot('aimTgt')/cn
        assert tot('empty')/cn < 0.15
        assert tot('farWin') <= 1
        assert pk and pk['xRange'] > 60 and pk['minD'] > 4
        assert 2.8 < avg(lambda r:r['home']+r['away']) < 4.2
        print('v244_check PASS')
    return 0
if __name__=='__main__': sys.exit(main())
