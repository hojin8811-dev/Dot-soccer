#!/usr/bin/env python3
"""v150 스모크 — 로드 → 콘솔 오류 0 → 첫 클릭 뒤 MP3 BGM 레이어 상태 확인.

  python3 scripts/v150_smoke.py
"""
import os, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9501'))
VER = os.environ.get('VER', '150&b=174')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

ERRS, REQS = [], []

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage',
                                  '--autoplay-policy=no-user-gesture-required'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:300]))
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('response', lambda r: REQS.append((r.status, r.url.split('/')[-1])) if 'bgm' in r.url else None)
    pg.goto('http://127.0.0.1:%d/index.html?v=%s' % (PORT, VER), wait_until='load')
    pg.wait_for_timeout(2500)
    print('title click')
    pg.evaluate("() => { const b = document.getElementById('title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(2000)
    print('BGM:', json.dumps(pg.evaluate("() => (DS.Bgm && DS.Bgm.v150) ? DS.Bgm.v150() : 'no v150'"), ensure_ascii=False)[:600])
    print('SND:', json.dumps(pg.evaluate("() => (DS.Match && DS.Match.snd150) ? DS.Match.snd150() : 'no snd150'"), ensure_ascii=False)[:400])
    pg.evaluate("() => { try { DS.Match.sfx('ui'); DS.Match.sfx('kick', 1, 'shot'); DS.Match.sfx('pass'); DS.Match.sfx('whistle'); DS.Match.sfx('post'); DS.Match.sfx('glove'); } catch (e) { window.__e = '' + e; } }")
    pg.wait_for_timeout(600)
    print('SND after sfx:', json.dumps(pg.evaluate("() => DS.Match.snd150()"), ensure_ascii=False)[:400])
    print('evalErr:', pg.evaluate("() => window.__e || ''"))
    print('bgm responses:', REQS[:6])
    print('ERRORS:', ERRS[:6])
    br.close()
