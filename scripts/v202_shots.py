#!/usr/bin/env python3
"""v202 경기 화면 연속 프레임 — 수비 블록·공격 대형이 눈으로 어떻게 보이는지 확인용."""
import os, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9811'))
OUT = os.environ.get('OUT', '/workspace/downloads/v202-live')
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    pg = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block').new_page()
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%d/index.html?v=202&b=233&noopening=1&lang=ko' % PORT, wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(250)
    for _ in range(3):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(450)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const md = document.querySelector('#modal.on'); if (md) md.classList.remove('on'); }""")
    pg.wait_for_timeout(400)
    pg.screenshot(path=OUT + '/v202-S0-lobby.png')
    pg.evaluate("() => DS.game.act('kickoff')")
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff2\"]') || document.querySelector('#modal.on .btn.primary'); if (b) b.click(); }")
    pg.wait_for_timeout(2500)
    # 첫 공식전 가이드·시트 닫기
    for _ in range(4):
        pg.evaluate("""() => { document.querySelectorAll('#modal .btn, #m-overlay .btn, #modal .x, #m-overlay .x').forEach(function (b) {
            const t = (b.innerText || '').replace(/\\s/g, '');
            if (/건너뛰기|닫기|다음|확인/.test(t)) { b.click(); } }); }""")
        pg.wait_for_timeout(400)
    for i in range(5):
        pg.wait_for_timeout(4000)
        pg.screenshot(path=OUT + '/v202-S%d-pitch.png' % (i + 1))
        st = pg.evaluate("""() => { const M = DS.Match; return { min: Math.round(M.clock || 0), score: (M.homeScore || 0) + ':' + (M.awayScore || 0), running: !!M.running }; }""")
        print('frame', i + 1, st, flush=True)
    br.close()
print('errs', errs[:3])
