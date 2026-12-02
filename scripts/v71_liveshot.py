import os, subprocess, sys, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH',''))
from playwright.sync_api import sync_playwright
OUT='/workspace/ds-v71/preview/v71-live'; os.makedirs(OUT, exist_ok=True)
CHROME='/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
HIDE = """() => { try { DS.game.closeModal(); } catch (e) {}
  ['m-overlay','m-cutin','m-wcut','m-banner','m-tip'].forEach(function (id) {
    const e = document.getElementById(id); if (e) { e.style.display = 'none'; } }); }"""
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME)
    ctx = br.new_context(viewport={'width':844,'height':390}, device_scale_factor=2, has_touch=True)
    pg = ctx.new_page(); errs=[]
    pg.on('pageerror', lambda e: errs.append('pageerror:'+str(e)))
    pg.goto('https://hojin8811-dev.github.io/Dot-soccer/?v=71&b=74', wait_until='networkidle'); time.sleep(1.5)
    pg.screenshot(path=f'{OUT}/v71-live-home-844x390.png')
    pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState();
      const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; DS.game.save(); DS.game.renderAll(); }""")
    pg.click('#screen-home [data-act="kickoff"]'); pg.wait_for_timeout(2000)
    pg.evaluate(HIDE)
    pg.evaluate("() => DS.Match.qaSim({ maxMin: 22 })")
    time.sleep(0.4)
    pg.evaluate(HIDE)
    pg.evaluate("() => DS.Match.qaPause(true)")
    time.sleep(0.5)
    pg.screenshot(path=f'{OUT}/v71-live-match-844x390.png')
    print('view', pg.evaluate("() => DS.Match.viewState()")['zoom'])
    pg.evaluate("() => DS.Match.debugBubble('↔ 사이드 전환!')")
    time.sleep(0.4)
    pg.screenshot(path=f'{OUT}/v71-live-bubble-844x390.png')
    print('errs', errs[:3])
    br.close()
