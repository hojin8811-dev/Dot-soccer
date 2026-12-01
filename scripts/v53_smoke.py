#!/usr/bin/env python3
"""v53 빠른 스모크 — 페이지 로드 · 탭 렌더 · 콘솔/페이지 에러 확인."""
import os, subprocess, sys, time

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ['LD_LIBRARY_PATH'] = ('/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu:'
                                 '/workspace/.cache/syslibs/lib/x86_64-linux-gnu:'
                                 + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright

ROOT = os.environ.get('ROOT', '/workspace/ds-v53')
CHROME = '/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome'
PORT = int(os.environ.get('PORT') or (8800 + (os.getpid() % 300)))
URL = f'http://127.0.0.1:{PORT}/index.html?v=53&b=55'

srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        errs, cons, bad = [], [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: cons.append(m.text) if m.type == 'error' else None)
        pg.on('response', lambda r: bad.append((r.status, r.url)) if r.status >= 400 else None)
        pg.goto(URL, wait_until='networkidle')
        time.sleep(0.8)
        pg.evaluate("document.getElementById('rotate') && document.getElementById('rotate').classList.remove('on')")
        print('ERRS0', errs)
        for t in ('home', 'smatch', 'squad', 'club', 'shop'):
            pg.evaluate('(t) => DS.game.setTab(t)', t)
            time.sleep(0.35)
            n = pg.evaluate('(t) => { const e = document.getElementById("screen-" + t); return e ? e.innerHTML.length : -1; }', t)
            print('tab', t, n)
        for sub in ('team', 'youth', 'record'):
            pg.evaluate('(s) => { DS.game.setTab("club"); DS.game.viewClub(s); }', sub)
            time.sleep(0.35)
            info = pg.evaluate("""() => {
                const b = document.getElementById('screen-club');
                return { len: b.innerHTML.length,
                         subs: b.querySelectorAll('.club-sub button').length,
                         tabs: Array.from(b.querySelectorAll('.club-sub button')).map(x => x.textContent.trim()),
                         research: b.querySelectorAll('.rs-row').length,
                         deals: b.querySelectorAll('.deal-card').length,
                         mentor: b.textContent.indexOf('1:1 멘토링') >= 0,
                         fac: b.textContent.indexOf('강화') >= 0 || b.textContent.indexOf('건설') >= 0 };
            }""")
            print('club/' + sub, info)
        # youth maturity badges
        pg.evaluate('() => DS.game.setTab("club")')
        pg.evaluate('() => DS.game.viewClub("youth")')
        time.sleep(0.4)
        print('mat badges', pg.evaluate("""() => Array.from(document.querySelectorAll('#screen-club .yth-mat')).map(x => x.textContent)"""))
        # squad apt warning
        pg.evaluate('() => DS.game.setTab("squad")')
        time.sleep(0.4)
        print('apt card', pg.evaluate("""() => { const c = document.querySelector('#screen-squad .sq-apt'); return c ? c.textContent.slice(0, 180) : null; }"""))
        print('ERS', pg.evaluate('() => window.__DS_ERRS'), errs)
        print('CONSOLE', cons[:5], 'BAD', bad[:5])
        pg.screenshot(path=os.path.join(ROOT, 'preview-smoke-squad.png'))
        br.close()


try:
    main()
finally:
    srv.terminate()
