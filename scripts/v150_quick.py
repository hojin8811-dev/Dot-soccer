#!/usr/bin/env python3
"""v150 빠른 확인 — 전역 버튼음(실제 마우스 클릭) · 경기→로비 BGM 복귀."""
import os, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9503'))
VER = '150&b=174'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
ERRS = []

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:160]) if m.type == 'error' else None)
    pg.goto('http://127.0.0.1:%d/index.html?v=%s' % (PORT, VER), wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate("() => localStorage.clear()")
    pg.goto('http://127.0.0.1:%d/index.html?v=%s' % (PORT, VER), wait_until='load')
    pg.wait_for_timeout(2500)
    # 실제 마우스로 타이틀 [게임 시작] 클릭 (진짜 사용자 입력)
    box = pg.evaluate("""() => { const b = document.getElementById('title-start'); if (!b) return null;
      const r = b.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width }; }""")
    if box and box['w'] > 10:
        pg.mouse.click(box['x'], box['y'])
    pg.wait_for_timeout(2000)
    u0 = pg.evaluate("() => DS.Match.snd150().counted.ui")
    # 실제 마우스로 소리 칩 클릭
    bx = pg.evaluate("""() => { const b = document.querySelector('button[data-act="snd"]'); if (!b) return null;
      const r = b.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }""")
    print('sound chip box:', bx)
    if bx:
        pg.mouse.click(bx['x'], bx['y'])
        pg.wait_for_timeout(500)
        pg.mouse.click(bx['x'], bx['y'])
        pg.wait_for_timeout(600)
    u1 = pg.evaluate("() => DS.Match.snd150().counted.ui")
    print('ui count before/after real clicks:', u0, u1)
    print('bgm:', json.dumps(pg.evaluate("() => DS.Bgm.v150()"), ensure_ascii=False)[:300])
    print('ERRORS:', ERRS[:4])
    br.close()
