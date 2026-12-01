#!/usr/bin/env python3
import os, subprocess, sys, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.libs-chromium:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright
ROOT = '/workspace/ds61'
PORT = 9966
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, is_mobile=True, has_touch=True).new_page()
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=62&b=64', wait_until='networkidle')
        time.sleep(0.8)
        pg.evaluate("""() => { localStorage.clear(); DS.game.closeModal(); if (DS.Match.running) DS.Match.stop();
            DS.game.defaultState(); const S = DS.game.state(); S.tut={done:true,step:0,runs:1}; DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
        time.sleep(0.3)
        pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) b.click(); }")
        time.sleep(1.9)
        pg.evaluate("() => { DS.Match.setCutin(false); DS.Match.qaPause(true); }")
        goals = 0
        sav = 0
        for k in range(12):
            b = pg.evaluate("() => [DS.Match.homeScore, DS.Match.awayScore]")
            pg.evaluate("() => DS.Match.debugSetpiece('pk', 'home')")
            for i in range(420):
                pg.evaluate("() => DS.Match.qaStep(1)")
            a = pg.evaluate("() => [DS.Match.homeScore, DS.Match.awayScore]")
            if a[0] > b[0]:
                goals += 1
            else:
                sav += 1
            for i in range(200):
                pg.evaluate("() => DS.Match.qaStep(1)")
        print('PK 결과 — 득점', goals, '· 무득점(선방/실패)', sav)
        br.close()
finally:
    srv.terminate()
