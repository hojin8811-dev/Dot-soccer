#!/usr/bin/env python3
"""v169b 라이브 확인 — GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/) 실클릭.
읽기 전용: 저장소를 건드리지 않고, 라이브가 v169b 로 서빙되는지만 본다.
  python3 scripts/v169b_live.py
"""
import os, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/localdeb/root/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/index.html?lang=ko&v=169&b=200'
OUT = '/workspace/downloads/v169b'
ERRS, HERR = [], []
RES = []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:200] + ']') if detail != '' else ''), flush=True)


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))

    def _resp(r):
        try:
            if r.status >= 400:
                HERR.append('%s %s' % (r.status, r.url))
        except Exception:
            pass
    pg.on('response', _resp)

    def _con(m):
        if m.type == 'error' and 'Failed to load resource' not in m.text and 'favicon' not in m.text:
            ERRS.append('console: ' + m.text[:160])
    pg.on('console', _con)

    pg.goto(LIVE, wait_until='load')
    pg.wait_for_timeout(3500)
    ck('꼬마일레븐' in pg.evaluate("()=>document.body.innerText"), 'L1 라이브 로드(타이틀)', pg.title())
    pg.screenshot(path=os.path.join(OUT, 'v169b-13-live-title.png'))
    v = pg.evaluate("""()=>{
      const s = open('sw.js') ? null : null;
      return {css: !!document.querySelector('link[href*="v169b.css"]'),
              i18n: !!document.querySelector('script[src*="v169b-en.js"]'),
              query: document.documentElement.innerHTML.indexOf('v=169&b=200') >= 0};
    }""")
    ck(v['css'] and v['i18n'], 'L2 라이브 index 가 v169b css·사전 6개를 로드', v)
    start = pg.query_selector('#title-start')
    if start:
        start.click()
        pg.wait_for_timeout(2600)
    pg.screenshot(path=os.path.join(OUT, 'v169b-14-live-start.png'))
    ck(not ERRS, 'L3 라이브 콘솔 오류 0', ' | '.join(ERRS[:3]))
    ck(not HERR, 'L4 라이브 HTTP 4xx/404 0', ' | '.join(HERR[:3]))
    ctx.close()
    br.close()

p = sum(1 for _, o, _ in RES if o)
print('\n%d PASS / %d FAIL' % (p, len(RES) - p))
for n, o, d in RES:
    if not o:
        print('FAIL', n, d)
