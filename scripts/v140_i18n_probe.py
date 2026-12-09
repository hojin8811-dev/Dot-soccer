#!/usr/bin/env python3
"""v140 — 화면을 7개 언어로 열어 번역이 빠진 한국어 문장(IA.misses)을 모은다."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9141'))
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(http.server.SimpleHTTPRequestHandler, directory=REPO))
srv.RequestHandlerClass.log_message = lambda *a, **k: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']
OUT = {}


def js(pg, code, arg=None):
    return pg.evaluate(code, arg)


def click_sel(pg, sel):
    return pg.evaluate("""(s) => { var e = document.querySelector(s); if (e) { e.click(); return true; } return false; }""", sel)


def walk(pg):
    # 비서 보고·안내 창을 모두 닫는다
    for _ in range(3):
        click_sel(pg, '[data-act="secclose"], [data-act="secdone"], #m-sec [data-act="closemodal"]')
        pg.wait_for_timeout(160)
    click_sel(pg, '[data-act="guidesheet"]')
    click_sel(pg, '[data-act="guidebook"]')
    pg.wait_for_timeout(300)
    for k in ['grow', 'trait', 'tactic', 'club', 'tour', 'youth']:
        click_sel(pg, '[data-act="gbtab"][data-t="%s"]' % k)
        pg.wait_for_timeout(160)
    click_sel(pg, '[data-act="closemodal"]')
    pg.wait_for_timeout(200)
    click_sel(pg, '[data-act="tab"][data-tab="club"]')
    pg.wait_for_timeout(320)
    for key in ['tactics', 'training', 'medical', 'youth', 'office', 'hof']:
        if click_sel(pg, '[data-hub="club:%s"]' % key):
            pg.wait_for_timeout(340)
            click_sel(pg, '#modal [data-act="closemodal"]')
            pg.wait_for_timeout(180)
    for tab in ['squad', 'shop', 'smatch', 'home']:
        click_sel(pg, '[data-act="tab"][data-tab="%s"]' % tab)
        pg.wait_for_timeout(280)


with sync_playwright() as pw:
    b = pw.chromium.launch()
    for lang in LANGS:
        pg = b.new_page(viewport={'width': 844, 'height': 390}, locale='en-US')
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto('http://127.0.0.1:%d/?v=140&b=154&notitle=1&noopening=1&lang=%s' % (PORT, lang))
        pg.wait_for_timeout(1000)
        pg.evaluate("() => { try { DS.I18N.misses = {}; } catch (e) {} }")
        walk(pg)
        ms = pg.evaluate("() => Object.keys(DS.I18N.misses || {})")
        OUT[lang] = sorted(ms)
        print(lang, len(ms), 'errs', errs[:2])
        pg.close()
    b.close()

json.dump(OUT, open(os.path.join(REPO, 'browser', 'v140_misses.json'), 'w'), ensure_ascii=False, indent=1)
allk = set()
for l in OUT:
    allk |= set(OUT[l])
print('unique misses', len(allk))
for k in sorted(allk):
    print(repr(k))
