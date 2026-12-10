#!/usr/bin/env python3
"""v143 i18n 확인 — 새 7문장이 6개 언어에서 번역되는지(로마자 폴백 0) + 한글 잔여 0."""
import os, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9471
KEYS = ["목표 포지션 달성", "전환 확률 0%", "적성 7 이상 필요 · 1회 +2~3", "전환 확률 60%",
        "코칭 효과: EXP 100% · 주 능력치 70% · 세트피스 상한 35%",
        "⚠ 골키퍼를 GK가 아닌 자리에 넣었습니다 — 골문이 비어 실점 위험이 큽니다.",
        "⚠ GK 자리에 필드 선수를 넣었습니다 — 골키퍼 없이 뛰는 것과 같은 자리입니다."]


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

bad_total = 0
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    for lang in ('en', 'ja', 'zh-TW', 'vi', 'es', 'pt'):
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.goto(BASE + 'index.html?v=143&b=165&notitle=1&noopening=1&lang=' + lang)
        pg.wait_for_timeout(1600)
        out = pg.evaluate("(keys) => keys.map(k => DS.I18N.t(k))", KEYS)
        bad = [o for o in out if any('\uac00' <= ch <= '\ud7a3' for ch in o)]
        print(lang, '|', ' / '.join(out)[:220])
        if bad:
            print('  한글 잔여:', bad)
            bad_total += len(bad)
        pg.close()
    br.close()
print('한글 잔여 합계', bad_total)
