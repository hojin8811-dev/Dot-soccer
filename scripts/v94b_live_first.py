#!/usr/bin/env python3
"""라이브 첫 실행(새 세이브) — 창단식 → 첫 브리핑 1/9 캡처 + 로비 컨디션 줄"""
import os
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu'
from playwright.sync_api import sync_playwright

BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=94&b=98'
OUT = '/workspace/ds-v94b/preview/v94b'

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto(BASE + Q, wait_until='load')
    pg.wait_for_timeout(2600)
    pg.screenshot(path=os.path.join(OUT, 'v94b-live-first-title-844x390.png'))
    pg.click('#title-start')
    pg.wait_for_timeout(1600)
    pg.screenshot(path=os.path.join(OUT, 'v94b-live-first-opening-844x390.png'))
    # 오프닝 건너뛰기 → 창단식
    pg.evaluate("() => { const s = document.getElementById('op-skip'); if (s) s.click(); }")
    pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(OUT, 'v94b-live-first-found-844x390.png'))
    st = pg.evaluate("""() => ({ sec: !!document.querySelector('#m-sec.on'), title: (document.querySelector('#m-sec .st-title')||{}).textContent,
        step: (document.querySelector('#m-sec .st-step em')||{}).textContent })""")
    print('after skip opening:', st)
    # 창단 완료(기본값) → 첫 브리핑
    pg.evaluate("() => { const d = document.querySelector('[data-act=fddone]'); if (d) d.click(); }")
    pg.wait_for_timeout(1800)
    st2 = pg.evaluate("""() => ({ title: (document.querySelector('#m-sec .st-title')||{}).textContent,
        step: (document.querySelector('#m-sec .st-step em')||{}).textContent,
        foot: (document.querySelector('#m-sec .st-foot')||{}).textContent })""")
    print('first brief:', st2)
    pg.screenshot(path=os.path.join(OUT, 'v94b-live-first-brief-844x390.png'))
    print('pageerrors:', errs)
    b.close()
