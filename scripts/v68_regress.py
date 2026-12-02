#!/usr/bin/env python3
"""v68 회귀 — 로비에서 킥오프 → 90분 완주 → 결과서(엔진 무변경 확인)."""
import os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/ds-v67'
PORT = int(os.environ.get('PORT', '8731'))
OUT = os.path.join(ROOT, 'preview/v68')
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
errs = []
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
        pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=68&b=71', wait_until='networkidle')
        time.sleep(0.9)
        pg.evaluate("""() => { localStorage.clear(); DS.game.defaultState(); const S = DS.game.state();
            S.tut = { done: true, step: 0, runs: 1 }; S.condition = 95; DS.game.save(); DS.game.renderAll(); }""")
        time.sleep(0.6)
        pg.evaluate("() => document.querySelector('.lb-kickbtn[data-act=\"kickoff\"]').click()")
        time.sleep(2.5)
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 50 })")
        time.sleep(0.4)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"advstart\"]'); if (b) b.click(); }")
        time.sleep(0.5)
        time.sleep(1.2)
        pg.evaluate("() => DS.Match.qaSim({ maxMin: 95 })")
        time.sleep(1.5)
        r = pg.evaluate("""() => ({ running: !!(DS.Match && DS.Match.running), sheet: !!document.querySelector('#modal.on'),
            score: (document.getElementById('m-gf') || {}).textContent || '',
            errs: (window.__DS_ERRS || []).length,
            report: !!document.querySelector('.rmap, .report, [data-rmap]') })""")
        print('result', r)
        pg.screenshot(path=f'{OUT}/v68-match-report-844x390.png')
        pg.evaluate("() => DS.game.closeModal()")
        time.sleep(0.5)
        pg.evaluate("() => { try { DS.Match.stop(); } catch (e) {} DS.game.setTab('home'); }")
        time.sleep(0.8)
        pg.screenshot(path=f'{OUT}/v68-lobby-after-match-844x390.png')
        ctx.close()
        br.close()
finally:
    srv.terminate()
print('errs', errs[:5])
