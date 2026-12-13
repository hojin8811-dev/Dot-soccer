#!/usr/bin/env python3
"""v170 라이브 검수 — 실제 GitHub Pages 에서 타이틀 배너 · 로비 · 콘솔 오류 0."""
import os, json, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
OUT = '/workspace/downloads/v170'
os.makedirs(OUT, exist_ok=True)
ERRS, HERR = [], []

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:160]) if m.type == 'error' else None)
    pg.on('response', lambda r: HERR.append('%s %s' % (r.status, r.url)) if r.status >= 400 else None)
    pg.goto(LIVE + 'index.html?v=170&b=201', wait_until='load')
    pg.wait_for_timeout(4000)
    more = pg.evaluate("""()=>{const e=document.getElementById('title-more'); if(!e) return null;
        const r=e.getBoundingClientRect();
        return {txt:e.innerText.replace(/\\s+/g,' '), links:[...e.querySelectorAll('a')].map(a=>[a.getAttribute('href'),a.getAttribute('target'),a.getAttribute('rel')]),
                y:Math.round(r.y), h:Math.round(r.height)};}""")
    st = pg.evaluate("()=>{const e=document.getElementById('title-start'); const r=e.getBoundingClientRect(); return [Math.round(r.y),Math.round(r.height)];}")
    print('LIVE title-more', json.dumps(more, ensure_ascii=False))
    print('LIVE title-start', st)
    pg.screenshot(path=OUT + '/v170-19-live-title.png')
    if pg.query_selector('#title-start'):
        pg.click('#title-start')
        pg.wait_for_timeout(2500)
    pg.screenshot(path=OUT + '/v170-20-live-lobby.png')
    print('LIVE lobby', pg.evaluate("()=>document.body.innerText.replace(/\\s+/g,' ').slice(0,120)"))
    print('LIVE cache', pg.evaluate("()=>navigator.serviceWorker.controller?navigator.serviceWorker.controller.scriptURL:''"))
    print('ERRS', ERRS[:6])
    print('HERR', [x for x in HERR if 'favicon' not in x][:6])
    ctx.close()
    b.close()
