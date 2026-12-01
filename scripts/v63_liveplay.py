#!/usr/bin/env python3
"""v63 라이브 실경기 확인 — 실제 루프에서 사선 뷰·미니맵·카메라 추적이 계속 도는지."""
import os, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/pw-browsers')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

URL = os.environ.get('URL', 'https://hojin8811-dev.github.io/Dot-soccer/?v=63&b=65')
REPO = os.environ.get('REPO', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.environ.get('OUT', os.path.join(REPO, 'preview/v63'))
SECS = float(os.environ.get('SECS', '45'))
os.makedirs(OUT, exist_ok=True)
ERRS = []

with sync_playwright() as pw:
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: ERRS.append('pageerror:' + str(e)))
    pg.on('console', lambda m: ERRS.append('console:' + m.text) if (m.type == 'error' and '404' not in m.text) else None)
    pg.goto(URL, wait_until='networkidle')
    time.sleep(1.0)
    pg.evaluate("""() => { try { localStorage.clear(); } catch (e) {}
        DS.game.closeModal(); if (DS.Match.running) DS.Match.stop();
        DS.game.defaultState(); const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
        DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
    time.sleep(0.3)
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) b.click(); }")
    time.sleep(2.0)
    print('  isoState —', pg.evaluate("() => DS.Match.isoState()"))
    pg.evaluate("() => DS.Match.setSpeed(3)")
    t0 = time.time()
    n = 0
    while time.time() - t0 < SECS:
        n += 1
        pg.evaluate("""() => { document.getElementById('m-cutin').className = '';
            document.getElementById('m-wcut').className = ''; }""")
        v = pg.evaluate("() => DS.Match.v63()")
        print(f'  {n:02d} clock {round(pg.evaluate("() => DS.Match.clock"), 1):>5}  cam {v["cam"]}  mm {v["minimapFrames"]}/{v["frames"]}')
        if n % 3 == 0:
            pg.screenshot(path=f'{OUT}/v63-live-play-{n // 3}-844x390.png')
        time.sleep(4.0)
        if not pg.evaluate("() => DS.Match.running"):
            break
    fin = pg.evaluate("() => ({ v: DS.Match.v63(), score: [DS.Match.homeScore, DS.Match.awayScore], clock: DS.Match.clock })")
    print('  live final —', {k: fin['v'][k] for k in ('on', 'view', 'frames', 'minimapFrames', 'cam')})
    print('  score', fin['score'], 'clock', round(fin['clock'], 1))
    pg.screenshot(path=f'{OUT}/v63-live-play-844x390.png')
    print('  errors', ERRS[:4], pg.evaluate("() => window.__DS_ERRS"))
    br.close()
