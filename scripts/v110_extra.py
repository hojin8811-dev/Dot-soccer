#!/usr/bin/env python3
"""v110 — 추가 캡처: 이적시장 카드 여러 장 · 유소년 · 칩 확대(가독성).
   python3 scripts/v110_extra.py
"""
import os, threading, functools, http.server, socketserver

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ['LD_LIBRARY_PATH'] = '/workspace/work/.syslibs/root/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu' + (
    ':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get('CHROME', '/workspace/work/bin/chrome.sh')
PORT = int(os.environ.get('PORT', '8998'))
BASE = 'http://127.0.0.1:%d' % PORT
SHOT_DIR = os.path.join(ROOT, 'browser', 'v110')
os.makedirs(SHOT_DIR, exist_ok=True)

SETUP = """()=>{var S=DS.game.state();S.tut={done:true,step:0,runs:1};S.secretary.hide=99;
  S.secretary.tut={done:true,step:0,runs:1};S.squad.forEach(p=>p.cond=100);S.condition=100;S.money=900000;
  DS.game.save();DS.game.renderAll();}"""


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR', device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(BASE + '/index.html?notitle=1&noopening=1&lang=ko', wait_until='domcontentloaded')
    pg.wait_for_timeout(2500)
    try:
        pg.evaluate("()=>{try{DS.game.secretary.found.open();DS.game.secretary.found.skip();}catch(e){}}")
    except Exception:
        pass
    pg.wait_for_timeout(800)
    for sel in ["#m-sec [data-act='sectskip']", "#m-sec .sectskip"]:
        try:
            pg.eval_on_selector(sel, "e=>e.click()")
            break
        except Exception:
            pass
    pg.wait_for_timeout(400)
    pg.evaluate(SETUP)
    pg.wait_for_timeout(400)

    # ① 이적시장 — 카드 4장 이상 한 화면
    pg.evaluate("()=>DS.game.setTab('shop')")
    pg.wait_for_timeout(800)
    n = pg.evaluate("()=>{var l=document.querySelector('.mkt-list')||document.querySelector('.mkt');return l?l.scrollHeight:0;}")
    # 목록을 조금 내려 카드 2행을 한 화면에
    pg.evaluate("""()=>{var l=document.querySelector('.mkt-list')||document.querySelector('.mkt .list')||document.querySelector('.mkt');
      var box=l; while(box && box!==document.body && box.scrollHeight<=box.clientHeight+4){box=box.parentElement;}
      if(box){box.scrollTop=150;} }""")
    pg.wait_for_timeout(500)
    pg.evaluate("()=>{var t=document.getElementById('toast'); if(t){t.className='';t.innerHTML='';}}")
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SHOT_DIR, 'v110-15-market-4cards-844x390.png'))
    print('[shot] market', pg.evaluate("()=>document.querySelectorAll('.lockchip').length"))

    # ② 유소년 아카데미
    pg.evaluate("()=>DS.game.setTab('club')")
    pg.wait_for_timeout(600)
    try:
        pg.evaluate("()=>DS.game.qa.clubsub('youth')")
    except Exception:
        try:
            pg.click("[data-act='clubsub'][data-k='youth']")
        except Exception:
            pass
    pg.wait_for_timeout(800)
    pg.screenshot(path=os.path.join(SHOT_DIR, 'v110-16-youth-lockchip-844x390.png'))
    print('[shot] youth', pg.evaluate("()=>document.querySelectorAll('.lockchip').length"))

    # ③ 성향 칩 확대 — 국가대표 선발 시트의 성향 필터 줄
    pg.evaluate("()=>{var S=DS.game.state(); S.division=1; S.season=5; DS.V109.titleWon(S,5); DS.V109.offer(S,5); DS.game.save(); DS.game.setTab('smatch');}")
    pg.wait_for_timeout(800)
    try:
        pg.evaluate("()=>DS.game.qa.v109nat.accept()")
        pg.wait_for_timeout(900)
        try:
            pg.eval_on_selector("#m-sec [data-act='sectskip']", "e=>e.click()")
        except Exception:
            pass
        pg.evaluate("()=>DS.game.qa.v109nat.open()")
        pg.wait_for_timeout(900)
        box = pg.eval_on_selector('.natsel-row', "e=>{var r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height];}")
        pg.evaluate("()=>{var e=document.querySelector('.nat-sheet'); if(e) e.scrollTop=0;}")
        # 칩 7종이 다 보이는 행 영역을 확대 캡처
        pg.screenshot(path=os.path.join(SHOT_DIR, 'v110-17-nat-chips-zoom.png'),
                      clip={'x': 100, 'y': 225, 'width': 660, 'height': 70})
        print('[shot] nat zoom')
    except Exception as e:
        print('nat fail', e)

    b.close()
print('pageerror:', errs[:3])
