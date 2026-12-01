#!/usr/bin/env python3
"""v62 라이브 실경기 확인 — 실제 루프에서 완급·헤더 경합·웹툰 컷인이 뜨는지."""
import os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

URL = os.environ.get('URL', 'https://hojin8811-dev.github.io/Dot-soccer/?v=62&b=64')
OUT = os.environ.get('OUT', '/workspace/ds61/preview/v62')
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
    pg.evaluate("() => DS.Match.setSpeed(3)")
    got = set()
    t0 = time.time()
    while time.time() - t0 < SECS:
        st = pg.evaluate("() => DS.Match.v62()")
        if st.get('visible'):
            k = (st.get('wcutLast') or {}).get('kind', 'x')
            if k not in got:
                got.add(k)
                time.sleep(0.15)
                pg.screenshot(path=f'{OUT}/v62-live-cutin-{k}-844x390.png')
                print('  live card —', k, st.get('wcutLast'))
        time.sleep(0.2)
    fin = pg.evaluate("() => ({ v: DS.Match.v62(), score: [DS.Match.homeScore, DS.Match.awayScore], clock: DS.Match.clock })")
    print('  live final —', {k: fin['v'][k] for k in ['slow', 'slowTag', 'head', 'wcut', 'wcutTag', 'skip', 'on']})
    print('  score', fin['score'], 'clock', round(fin['clock'], 1))
    pg.screenshot(path=f'{OUT}/v62-live-play-844x390.png')
    print('  errors', ERRS[:4])
    br.close()
