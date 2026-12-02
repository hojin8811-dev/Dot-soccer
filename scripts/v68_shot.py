#!/usr/bin/env python3
"""v68 — 로비 업그레이드 빠른 확인 캡처(844×390 · 844×360 · 915×412)."""
import os, subprocess, sys, time
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                      '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = '/workspace/ds-v67'
PORT = int(os.environ.get('PORT', '8722'))
OUT = os.path.join(ROOT, 'preview/v68')
os.makedirs(OUT, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
errs = []
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, has_touch=True)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
        pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        pg.on('response', lambda r: errs.append('http%d %s' % (r.status, r.url)) if r.status >= 400 else None)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=68&b=71', wait_until='networkidle')
        time.sleep(0.9)
        pg.evaluate("""() => { localStorage.clear(); DS.game.closeModal(); DS.game.defaultState();
           const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 }; S.condition = 92; S.morale = 70;
           DS.game.save(); DS.game.renderAll(); DS.game.closeModal(); }""")
        time.sleep(0.8)
        pg.screenshot(path=f'{OUT}/v68-lobby-844x390.png')
        print('m', pg.evaluate("""() => { const m = document.getElementById('main'), s = document.getElementById('screen-home');
            const L = document.querySelector('.lobby'), H = document.querySelector('.lb-hero'), T = document.querySelector('.lb-tiles');
            const hero = H.getBoundingClientRect(), mR = m.getBoundingClientRect();
            return { sw: document.documentElement.scrollWidth, iw: innerWidth,
                     ms: m.scrollHeight, mh: m.clientHeight, lobbyH: Math.round(L.getBoundingClientRect().height),
                     hero: [Math.round(hero.width), Math.round(hero.height)],
                     mainBox: [Math.round(mR.width), Math.round(mR.height)],
                     tiles: T.children.length, secH: s.scrollHeight }; }"""))
        # 가이드 모달
        pg.evaluate("""() => { const b = document.querySelector('.tb-guide'); if (b) b.click(); }""")
        time.sleep(0.6)
        pg.screenshot(path=f'{OUT}/v68-guide-modal-844x390.png')
        pg.evaluate("() => DS.game.closeModal()")
        time.sleep(0.3)
        # 탭 이동 점검
        for tab in ('smatch', 'squad', 'club', 'shop'):
            pg.evaluate("(t) => { const b = document.querySelector('.tabbar button[data-tab=\"' + t + '\"]'); if (b) b.click(); }".replace('\" + t + \"', "' + tab + '"), tab)
            time.sleep(0.6)
            print(tab, pg.evaluate("""() => { const m = document.getElementById('main');
                return { sw: document.documentElement.scrollWidth, iw: innerWidth, ms: m.scrollHeight }; }"""))
            pg.screenshot(path=f'{OUT}/v68-tab-{tab}-844x390.png')
        ctx.close()
        br.close()
finally:
    srv.terminate()
print('errs', errs[:8])
