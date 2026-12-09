#!/usr/bin/env python3
"""v140 스모크 — 로컬 서빙 후 844×390으로 로드, 콘솔 오류·핵심 값 확인."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9140'))
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(http.server.SimpleHTTPRequestHandler, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

ERRS = []
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={'width': 844, 'height': 390})
    pg.on('console', lambda m: ERRS.append('console[%s] %s' % (m.type, m.text[:300])) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:400]))
    pg.goto('http://127.0.0.1:%d/?v=140&b=154&notitle=1&noopening=1' % PORT)
    pg.wait_for_timeout(1500)
    print(pg.evaluate("""() => {
      var out = {};
      try {
        out.title = document.title.slice(0, 60);
        out.features = DS.FEATURES;
        out.potRange = DS.POT_RANGE;
        out.youth = DS.YOUTH_POT_TIERS.map(function(t){return t.key+':'+t.min;});
        out.hasGame = !!(window.DS && DS.game);
        if (DS.game && DS.game.state) { var s = DS.game.state(); out.season = s.season; out.div = s.division; }
        out.aiPow = DS.game && DS.game.teamPower ? DS.game.teamPower() : null;
        out.errs = (window.__DS_ERRS || []).length;
      } catch(e) { out.ex = String(e); }
      return out;
    }"""))
    pg.screenshot(path='/workspace/browser/v140/smoke-home-844x390.png')
    b.close()
print('ERRS', json.dumps(ERRS, ensure_ascii=False, indent=1)[:3000])
