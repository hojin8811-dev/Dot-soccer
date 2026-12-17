#!/usr/bin/env python3
"""i18n 사전 커버리지 확인 — 브라우저에서 실제 DS.I18N.DICT 를 읽는다.
  python3 scripts/v204_i18n_audit.py "지시" "표준" ...
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9863'))
VER = os.environ.get('QVER', '204')
B = os.environ.get('QB', '235')
LANGS = ['en', 'ja', 'zh-TW', 'vi', 'es', 'pt']


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


def main():
    keys = sys.argv[1:]
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])
        pg = br.new_page(viewport={'width': 844, 'height': 390})
        pg.goto(BASE + 'index.html?v=%s&b=%s&lang=en&noopening=1' % (VER, B), wait_until='load')
        pg.wait_for_timeout(1500)
        out = pg.evaluate("""(keys) => {
          const I = DS.I18N, R = {};
          keys.forEach(k => {
            const row = {};
            ['en','ja','zh-TW','vi','es','pt'].forEach(lg => {
              const d = (I.DICT && I.DICT[lg]) || {};
              row[lg] = Object.prototype.hasOwnProperty.call(d, k) ? d[k] : null;
            });
            R[k] = row;
          });
          return { dicts: Object.keys(I.DICT || {}), res: R, T: typeof I.T };
        }""", keys)
        missing = [k for k, v in out['res'].items() if any(v[lg] is None for lg in LANGS)]
        for k, v in out['res'].items():
            print(('OK   ' if k not in missing else 'MISS ') + k + '  ->  ' + json.dumps(v, ensure_ascii=False))
        print('langs in dict:', out['dicts'])
        print('missing count:', len(missing), '/', len(keys))
        br.close()


if __name__ == '__main__':
    main()
