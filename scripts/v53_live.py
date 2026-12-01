#!/usr/bin/env python3
"""v53 라이브 실플레이 — 라이브에서 90분 완주·클럽 탭 클릭·자리 적성 경고·유소년 완숙 캡처."""
import os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v53')
OUT = f'{ROOT}/preview/v53'
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
URL = os.environ.get('URL', 'https://hojin8811-dev.github.io/Dot-soccer/?v=53&b=55')

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until='networkidle')
    time.sleep(1.0)
    pg.evaluate("() => localStorage.clear()")
    pg.goto(URL, wait_until='networkidle')
    time.sleep(1.0)
    pg.evaluate("() => { const S = DS.game.state(); S.tut = { done: true }; DS.game.save(); }")
    # 클럽 탭을 실제로 눌러 이동
    pg.evaluate("() => { const t = Array.from(document.querySelectorAll('#tabbar button')).find(b => b.getAttribute('data-tab') === 'club'); if (t) { t.click(); } }")
    time.sleep(0.6)
    pg.evaluate("() => { const b = Array.from(document.querySelectorAll('#screen-club .club-sub button')).find(x => x.textContent.indexOf('유소년') >= 0); if (b) { b.click(); } }")
    time.sleep(0.6)
    pg.screenshot(path=f'{OUT}/v53-live-club-youth.png')
    pg.evaluate("() => { const b = Array.from(document.querySelectorAll('#screen-club .club-sub button')).find(x => x.textContent.indexOf('구단') >= 0); if (b) { b.click(); } }")
    time.sleep(0.6)
    pg.screenshot(path=f'{OUT}/v53-live-club-team.png')
    # 자리 밖 배치 → 경고
    pg.evaluate("""() => {
      const S = DS.game.state();
      const ids = S.lineup.slice();
      S.lineup = [ids[0]].concat(ids.slice(6)).concat(ids.slice(1, 6));
      DS.game.save();
      DS.game.setTab('squad');
    }""")
    time.sleep(0.7)
    pg.screenshot(path=f'{OUT}/v53-live-squad-apt.png')
    # 라이브 90분 완주
    pg.evaluate("""() => {
      DS.game.setTab('squad');
      const b = document.querySelector('#screen-squad [data-act="autolineup"]');
      if (b) { b.click(); }
      const S = DS.game.state(); S.condition = 100; S.morale = 80; S.tut = { done: true }; DS.game.save();
      DS.game.setTab('home');
    }""")
    time.sleep(0.5)
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) { b.click(); } }")
    t0 = time.time()
    while time.time() - t0 < 25:
        if pg.evaluate('() => !!(DS.Match && DS.Match.running)'):
            break
        time.sleep(0.3)
    time.sleep(1.2)
    r = pg.evaluate('() => DS.Match.qaSim({ maxMin: 110 })')
    print('LIVE MATCH', r)
    print('LIVE ERRS', errs, pg.evaluate('() => window.__DS_ERRS || []'))
    pg.screenshot(path=f'{OUT}/v53-live-match.png')
    br.close()
