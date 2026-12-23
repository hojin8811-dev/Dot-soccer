#!/usr/bin/env python3
"""v245 — 세이브 백업/복구(감사 B1) 검증.
A 백업 회전 B 손상+백업 복구 C 손상+백업 없음(보존+알림) D 구세이브 호환 E 정상 세이브 무변경.
"""
import os, json, functools, http.server, socketserver, threading
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
PORT=int(os.environ.get('DS_PORT','9845')); BASE='http://127.0.0.1:%d/'%PORT
KEY='dot-soccer-v3-save'
class HX(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def main():
    socketserver.TCPServer.allow_reuse_address=True
    srv=socketserver.ThreadingTCPServer(('127.0.0.1',PORT),functools.partial(HX,directory=REPO))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    errs=[]; res={}
    with sync_playwright() as pw:
        br=pw.chromium.launch(executable_path='/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
        def page(seed=None):
            ctx=br.new_context(viewport={'width':844,'height':390})
            pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
            if seed is not None:
                pg.add_init_script("try{var s=%s;for(var k in s)localStorage.setItem(k,s[k]);}catch(e){}"%json.dumps(seed))
            pg.goto(BASE+'?lang=ko&notitle=1&noopening=1',wait_until='load')
            pg.wait_for_timeout(2200)
            return ctx,pg
        # 템플릿 세이브 확보
        ctx,pg=page()
        tpl=pg.evaluate("localStorage.getItem('%s')"%KEY)
        assert tpl, 'fresh boot save missing'
        # A 백업 회전: money 바꾸고 저장하면 bak에 직전본
        a=pg.evaluate("""()=>{var S=DS.game.state();var before=S.money;S.money=12345;DS.game.save();
          var bak=localStorage.getItem('%s.bak');var main=JSON.parse(localStorage.getItem('%s'));
          return {before:before,main:main.money,bak:bak?JSON.parse(bak).money:null,bakLen:bak?bak.length:0,mainLen:localStorage.getItem('%s').length};}"""%(KEY,KEY,KEY))
        res['A']=a; ctx.close()
        # B 손상 + 백업 복구
        bak=json.loads(tpl); bak['money']=7777
        ctx,pg=page({KEY:'{"v":3,"squad": 깨짐',KEY+'.bak':json.dumps(bak)})
        b=pg.evaluate("""()=>({money:DS.game.state().money,
          corrupt:localStorage.getItem('%s.corrupt'),
          mainMoney:JSON.parse(localStorage.getItem('%s')).money})"""%(KEY,KEY))
        res['B']=b; ctx.close()
        # C 손상 + 백업 없음
        ctx,pg=page({KEY:'not-json!!'})
        pg.wait_for_timeout(900)
        c=pg.evaluate("""()=>({corrupt:localStorage.getItem('%s.corrupt'),
          mainOk:!!JSON.parse(localStorage.getItem('%s')).squad,
          toast:(document.body.innerText||'').indexOf('손상')>=0})"""%(KEY,KEY))
        res['C']=c; ctx.close()
        # D 구세이브 호환: 신규 필드 제거
        old=json.loads(tpl); old['money']=5555; old.setdefault('totals',{})['matches']=5
        for k in list(old.keys()):
            if k in ('fac2','usedCoupons','drinks','autoRotate','mgrPromo','mgrReady','coach','bankruptStreak','bankruptPending'):
                del old[k]
        ctx,pg=page({KEY:json.dumps(old)})
        d=pg.evaluate("()=>({money:DS.game.state().money,squad:DS.game.state().squad.length,corrupt:localStorage.getItem('%s.corrupt')})"%KEY)
        res['D']=d; ctx.close()
        # E 정상 세이브 무변경
        good=json.loads(tpl); good['money']=9999
        ctx,pg=page({KEY:json.dumps(good)})
        e=pg.evaluate("()=>({money:DS.game.state().money,corrupt:localStorage.getItem('%s.corrupt')})"%KEY)
        res['E']=e; ctx.close()
        br.close()
    print(json.dumps(res,ensure_ascii=False,indent=1))
    ok=(res['A']['main']==12345 and res['A']['bak']==res['A']['before']
        and res['B']['money']==7777 and res['B']['mainMoney']==7777 and '깨짐' in (res['B']['corrupt'] or '')
        and res['C']['corrupt']=='not-json!!' and res['C']['mainOk'] and res['C']['toast']
        and res['D']['money']==5555 and res['D']['squad']>0 and not res['D']['corrupt']
        and res['E']['money']==9999 and not res['E']['corrupt'] and not errs)
    print('pageerrors',errs)
    print('v245 PASS' if ok else 'v245 FAIL')
    raise SystemExit(0 if ok else 1)
if __name__=='__main__': main()
