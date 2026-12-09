#!/usr/bin/env python3
"""v140b 대표 스크린샷 — 유소년 코칭 500 · 코칭 뒤 상단바 금화 차감(844×390)."""
import os, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9156'))
OUT = os.environ.get('DS_OUT', '/workspace/downloads/v140b')
os.makedirs(OUT, exist_ok=True)


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=REPO)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), h)
    srv.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()


def hide_stage(pg):
    pg.evaluate("""() => {
      var o = document.getElementById('m-sec'); if (o) { o.className = ''; o.innerHTML = ''; o.style.display = 'none'; }
      document.body.classList.remove('sec-open');
    }""")


def gold(pg):
    return pg.evaluate("() => { var e = document.querySelector('.tb-chip.gold'); return e ? e.innerText.replace(/\\n/g, ' ').trim() : ''; }")


with sync_playwright() as pw:
    serve()
    b = pw.chromium.launch()
    pg = b.new_page(viewport={'width': 844, 'height': 390}, locale='ko-KR')
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto('http://127.0.0.1:%d/?v=140&b=155&notitle=1&noopening=1' % PORT)
    pg.wait_for_timeout(1400)
    pg.evaluate("""() => {
      var S = DS.game.state(); S.money = 5000;
      var x = DS.game.secretary.state(); if (x.tut) x.tut.done = true;
      x.found = true; x.mgrPick = true; x.draft = true;
      if (S.totals && !(S.totals.matches > 0)) S.totals.matches = 1;
      DS.game.qa.youthSeed(3); DS.game.save(); DS.game.renderAll();
    }""")
    pg.wait_for_timeout(1000)
    # 상단바 금화 5,000 — 클럽 허브 화면
    pg.evaluate("() => { var e = document.querySelector('[data-act=\"tab\"][data-tab=\"club\"]'); if (e) e.click(); }")
    pg.wait_for_timeout(600)
    hide_stage(pg)
    pg.wait_for_timeout(250)
    print('gold before =', gold(pg))
    pg.screenshot(path=os.path.join(OUT, 'v140b-3-gold-before-844x390.png'))
    # 유소년 아카데미 — 코칭 · 500
    pg.evaluate("() => { var e = document.querySelector('[data-hub=\"club:youth\"]'); if (e) e.click(); }")
    pg.wait_for_timeout(700)
    hide_stage(pg)
    pg.evaluate("""() => { var b = document.querySelector('#modal .sheet-body'); if (b) { b.scrollTop = b.scrollHeight * 0.45; } }""")
    pg.wait_for_timeout(400)
    hide_stage(pg)
    btn = pg.evaluate("() => { var e = document.querySelector('[data-act=\"youthcoach\"]'); if (!e) return null; e.scrollIntoView({ block: 'center' }); return { t: e.innerText, d: e.disabled }; }")
    pg.wait_for_timeout(400)
    hide_stage(pg)
    pg.wait_for_timeout(150)
    print('button =', btn)
    pg.screenshot(path=os.path.join(OUT, 'v140b-2-youth-coach-500-844x390.png'))
    # 코칭 2회 → 금화 5,000 → 4,000
    for _ in range(2):
        pg.evaluate("() => { var e = document.querySelector('[data-act=\"youthcoach\"]'); if (e) e.click(); }")
        pg.wait_for_timeout(700)
        hide_stage(pg)
    m = pg.evaluate("() => DS.game.state().money")
    print('money after 2 =', m, '| top =', gold(pg))
    pg.evaluate("() => { try { DS.game.closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(500)
    hide_stage(pg)
    pg.wait_for_timeout(300)
    print('gold after =', gold(pg))
    pg.screenshot(path=os.path.join(OUT, 'v140b-4-gold-after-844x390.png'))
    print('errs =', errs[:3])
    b.close()
