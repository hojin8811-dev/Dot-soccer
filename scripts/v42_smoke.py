#!/usr/bin/env python3
"""v42 smoke — 로드·클럽 서브탭·신규 API·오류 0 확인"""
import os, subprocess, sys, time, json
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (':' + os.environ.get('LD_LIBRARY_PATH',''))
from playwright.sync_api import sync_playwright

ROOT='/workspace/dot-soccer-v42'
CHROME='/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT=int(os.environ.get('PORT','8261'))
URL=os.environ.get('URL') or f'http://127.0.0.1:{PORT}/index.html?v=42&b=44'
srv=None
if not os.environ.get('URL'):
    srv=subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--bind','127.0.0.1'],cwd=ROOT,
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    time.sleep(1.2)
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
        ctx=b.new_context(viewport={'width':844,'height':390},device_scale_factor=2)
        pg=ctx.new_page()
        errs=[]; badges=[]
        pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.on('console',lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
        pg.goto(URL, wait_until='networkidle')
        time.sleep(1.0)
        print('TITLE', pg.title())
        info=pg.evaluate("""() => {
          const g = window.DS && DS.game;
          return {
            dsErrs: (window.__DS_ERRS||[]).slice(0,5),
            hasGame: !!g,
            v42: !!(g && g.v42),
            rep: g && g.rep ? g.rep() : null,
            facs: g && g.facilityInfo ? g.facilityInfo().map(f=>f.key+':'+f.lv+'/'+f.max) : null,
            cont: g && g.cont ? {init:g.cont().init, q:g.cont().q, r:g.cont().r} : null,
            tower: g && g.tower ? g.tower() : null,
            items: g && g.v42 ? g.v42().items : null,
            passCount: (window.DS.PASSIVES||[]).length,
            towerLen: (window.DS.TOWER||[]).length,
            formLv: g && g.formLv ? g.formLv() : null
          };
        }""")
        print(json.dumps(info,ensure_ascii=False,indent=1))
        # 클럽 탭
        pg.evaluate("DS.game.setTab('club')")
        time.sleep(0.4)
        sub=pg.evaluate("""() => ({subs: document.querySelectorAll('#screen-club .club-sub button').length,
            cards: document.querySelectorAll('#screen-club .card').length,
            mainScroll: document.getElementById('main').scrollHeight,
            viewH: document.getElementById('main').clientHeight})""")
        print('CLUB', sub)
        pg.screenshot(path='/workspace/dot-soccer-v42/preview/v42/_smoke-club-team.png')
        for k in ['house','youth','record']:
            pg.evaluate(f"DS.game.viewClub('{k}')")
            time.sleep(0.35)
            st=pg.evaluate("""() => ({cards: document.querySelectorAll('#screen-club .card').length,
                h: document.getElementById('screen-club').scrollHeight,
                assets: document.querySelectorAll('#screen-club canvas[data-fac]').length})""")
            print('SUB',k,st)
            pg.screenshot(path=f'/workspace/dot-soccer-v42/preview/v42/_smoke-club-{k}.png')
        print('ERRORS', errs[:10])
        print('DS_ERRS', pg.evaluate("window.__DS_ERRS"))
        b.close()
finally:
    if srv: srv.terminate()
