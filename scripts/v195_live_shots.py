#!/usr/bin/env python3
"""v195 라이브 스크린샷 — 창단식 통과 후 로비(ko·en) 스카우트 [전술 적용] 전/후 + 경기 장면."""
import os, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
OUT = os.environ.get('OUT', '/workspace/downloads/v195-live')
os.makedirs(OUT, exist_ok=True)
BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=195&b=226'

def quiet(pg):
    for _ in range(6):
        st = pg.evaluate("""() => {
          const s = document.querySelector('#m-sec.on');
          if (s) { const c = s.querySelector('[data-act="secclose"]'); if (c) { c.click(); return 1; } s.classList.remove('on'); return 1; }
          const m = document.querySelector('#modal.on');
          if (m) { const c = m.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 1; } m.classList.remove('on'); return 1; }
          return 0; }""")
        if not st:
            return
        pg.wait_for_timeout(220)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    for lang in ['ko', 'en']:
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        ctx.route('**://www.googletagmanager.com/**', lambda r: r.abort())
        pg = ctx.new_page()
        pg.goto(BASE + Q + '&lang=' + lang, wait_until='domcontentloaded', timeout=60000)
        pg.wait_for_timeout(1200)
        try:
            pg.click('#title-start', timeout=3000)
        except Exception:
            pass
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"fdcountry\"][data-c=\"KR\"]'); if (b) { b.click(); } }")
        pg.wait_for_timeout(1600)
        quiet(pg)
        pg.wait_for_timeout(600)
        quiet(pg)
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'live-lobby-%s.png' % lang))
        el = pg.query_selector('#screen-home .lbp-scout')
        if el:
            el.screenshot(path=os.path.join(OUT, 'live-scout-%s-before.png' % lang))
        pg.evaluate("() => { const c = document.querySelector('#screen-home .lbp-tac'); if (c) { c.click(); } }")
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(OUT, 'live-lobby-%s-applied.png' % lang))
        el = pg.query_selector('#screen-home .lbp-scout')
        if el:
            el.screenshot(path=os.path.join(OUT, 'live-scout-%s-applied.png' % lang))
        print(lang, 'chip', pg.evaluate("() => { const c=document.querySelector('#screen-home .lbp-tac'); return c? c.innerText : 'none'; }"),
              'toast', pg.evaluate("() => { const t=document.querySelector('#toast.on')||document.querySelector('#toast'); return t? t.innerText : ''; }"), flush=True)
        ctx.close()
    br.close()
