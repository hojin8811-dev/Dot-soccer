#!/usr/bin/env python3
"""v52 중계뷰 스크린샷 — 1.42배 확대 · 토큰 0.62 · 넓은 대형을 눈으로 확인.

사용:
  python3 scripts/v52_shot.py [출력폴더]
  URL=https://hojin8811-dev.github.io/Dot-soccer/?v=52&b=54 python3 scripts/v52_shot.py out live
"""
import os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v52')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT') or (8600 + (os.getpid() % 300)))
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/preview/v52'
LIVE = os.environ.get('URL')
BASE = LIVE or f'http://127.0.0.1:{PORT}/index.html?v=52&b=54'
TAG = 'v52-live' if LIVE else 'v52'
os.makedirs(OUT, exist_ok=True)

srv = None
if not LIVE:
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME)
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(BASE, wait_until='networkidle')
        pg.evaluate('localStorage.clear()')
        pg.goto(BASE, wait_until='networkidle')
        time.sleep(0.8)
        pg.evaluate("() => { const S=DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); }")
        pg.click('#screen-home [data-act="kickoff"]')
        pg.wait_for_timeout(2600)
        pg.screenshot(path=f'{OUT}/{TAG}-kickoff-844x390.png')
        st = pg.evaluate("() => DS.Match.viewState ? DS.Match.viewState() : null")
        print('viewState', st)
        # 실경기: x1 로 8초씩 4컷 + 카메라 추적 표본
        samples = []
        for i in range(6):
            pg.wait_for_timeout(4200)
            samples.append(pg.evaluate("() => { const M=DS.Match; const v=M.viewState(); return {z:v.zoom,cx:v.camX,cy:v.camY,min:M.diag?M.diag().minute:null}; }"))
            pg.screenshot(path=f'{OUT}/{TAG}-play{i + 1}-844x390.png')
        print('cam samples', samples)
        # 전체뷰 토글
        pg.click('#m-view')
        pg.wait_for_timeout(1200)
        pg.screenshot(path=f'{OUT}/{TAG}-full-844x390.png')
        print('full', pg.evaluate("() => DS.Match.viewState()"))
        pg.click('#m-view')
        pg.wait_for_timeout(900)
        # 세로 화면(회전 안내) — 레이아웃 회귀
        print('errs', errs, pg.evaluate('() => (window.__DS_ERRS || [])'))
        b.close()
finally:
    if srv:
        srv.terminate()
