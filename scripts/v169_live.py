#!/usr/bin/env python3
"""v169 라이브 확인 — GitHub Pages(https://hojin8811-dev.github.io/Dot-soccer/) 실클릭.
읽기 전용: 저장소를 건드리지 않고, 라이브가 v169 로 서빙되는지만 본다.
  python3 scripts/v169_live.py
"""
import os, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/pwbrowsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=169&b=199'
OUT = os.environ.get('OUT', '/workspace/downloads/v169_check')
os.makedirs(OUT, exist_ok=True)
RES, ERRS, HERR = [], [], []


def ck(ok, name, detail=''):
    RES.append((name, bool(ok), str(detail)))
    print(('PASS ' if ok else 'FAIL ') + name + (('  [' + str(detail)[:240] + ']') if detail != '' else ''), flush=True)


with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('response', lambda r: HERR.append('%s %s' % (r.status, r.url)) if r.status >= 400 else None)

    def _con(m):
        if m.type != 'error':
            return
        t = m.text[:160]
        if 'Failed to load resource' in t or 'favicon' in t:
            return
        ERRS.append('console: ' + t)
    pg.on('console', _con)

    pg.goto(LIVE + Q, wait_until='load')
    pg.wait_for_timeout(3500)
    ck(bool(pg.query_selector('#title-start')), 'L1 라이브 타이틀 로드', '')
    pg.screenshot(path=os.path.join(OUT, 'v169-16-live-title.png'))
    ver = pg.evaluate("()=>DS.IAP.rewardDefs().gold")
    ck(ver.get('amount') == 500, 'L2 라이브 코드 — 금화 광고 500', ver)
    ck(pg.evaluate("()=>DS.Match.qaV156().clearPress") == 8.2, 'L3 라이브 코드 — clearPress 8.2',
       pg.evaluate("()=>DS.Match.qaV156().clearPress"))
    ck(pg.evaluate("()=>!!DS.Match.qaFoulAt"), 'L4 라이브 코드 — PK 판정 훅(v169)', '')
    html = pg.evaluate("async()=>{const r=await fetch('/Dot-soccer/index.html',{cache:'no-store'}); return await r.text();}")
    ck(html.count('v=169&b=199') >= 229 and 'v=168&b=198' not in html, 'L5 라이브 index.html — ?v=169&b=199 229곳 · 옛 b=198 0',
       {'n169': html.count('v=169&b=199'), 'n168': html.count('v=168&b=198'), 'len': len(html)})
    # 새 게임 첫 화면까지 실제 클릭
    pg.click('#title-start')
    pg.wait_for_timeout(2200)
    body = pg.evaluate("()=>document.body.innerText.replace(/\\s+/g,' ')")
    ck(('국기' in body) or ('국가' in body) or bool(pg.query_selector('[data-act="fdcountry"]')), 'L6 [게임 시작] → 국가 선택 단계', body[:90])
    pg.screenshot(path=os.path.join(OUT, 'v169-17-live-newgame.png'))
    ck('NaN' not in body and 'undefined%' not in body, 'L7 라이브 화면 NaN 0', '')
    ck(not ERRS, 'L8 라이브 콘솔 오류 0', ' | '.join(ERRS[:3]))
    bad = [h for h in HERR if 'favicon' not in h]
    ck(not bad, 'L9 라이브 HTTP 4xx/404 0', ' | '.join(bad[:3]))
    br.close()

print('')
bad = [r for r in RES if not r[1]]
print('=' * 60)
print('%d PASS / %d FAIL' % (len(RES) - len(bad), len(bad)))
for r in bad:
    print('  FAIL: %s [%s]' % (r[0], r[2][:200]))
