#!/usr/bin/env python3
"""v141e — 새 문구 7개 언어 확인: 창단 첫 감독 모달 제목 · 오픈 선물 자동 지급 토스트.
   python3 scripts/v141e_i18n.py
"""
import os, functools, http.server, socketserver, threading, sys

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9399'))
VER = os.environ.get('VER', '141&b=161')
LIVE = os.environ.get('DS_LIVE', '') == '1'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/' % PORT

K1 = '선물은 자동으로 지급되었습니다 · {name} 님이 1군에 합류했습니다'
K2 = '구단주님, 우리 팀을 이끌 초대 감독을 골라 주세요'
F1, F2, F3 = '구단주님, 우리 팀을 이끌', '초대 감독', '을 골라 주세요'

bad = 0
with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1' % VER)
    pg.wait_for_timeout(2600)
    for lang in ('en', 'ja', 'zh-TW', 'vi', 'es', 'pt', 'ko'):
        pg.evaluate("(l) => DS.I18N.setLang(l)", lang)
        pg.wait_for_timeout(150)
        r = pg.evaluate("""(a) => { const I = DS.I18N, d = I.DICT[I.lang] || {};
          const has = k => Object.prototype.hasOwnProperty.call(d, k);
          return { toast: I.t(a.k1, { name: 'Kim' }), title: I.t(a.k2),
            frag: [I.t(a.f1), I.t(a.f2), I.t(a.f3)],
            own: [has(a.k1), has(a.k2), has(a.f1), has(a.f2), has(a.f3)] }; }""",
                        {'k1': K1, 'k2': K2, 'f1': F1, 'f2': F2, 'f3': F3})
        left = sum(1 for ch in r['toast'] if '\uac00' <= ch <= '\ud7a3')
        hangul = sum(1 for ch in r['title'] if '\uac00' <= ch <= '\ud7a3')
        good = (lang == 'ko') or (all(r['own']) and left == 0 and hangul == 0 and 'Kim' in r['toast'])
        bad += 0 if good else 1
        print(('PASS ' if good else 'FAIL ') + '%-6s %s' % (lang, r['toast']))
        print('        title: %s' % r['title'])
        print('        frag : %s' % ' | '.join(r['frag']))
    print('ERRS', errs[:3])
    br.close()
print('\n== i18n %s ==' % ('PASS' if bad == 0 else 'FAIL %d건' % bad))
sys.exit(0 if bad == 0 else 1)
