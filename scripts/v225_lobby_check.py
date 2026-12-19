#!/usr/bin/env python3
"""v225 대기실 겹침 검증 — 844x390 기본 상태에서 잠금 배지·스카우트 헤더·히어로/CTA 기하를 잰다."""
import os, functools, http.server, socketserver, threading, importlib.util, json
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PORT = int(os.environ.get('DS_PORT', '9755'))
OUT = os.environ.get('OUT', '/tmp/v225-lobby.png')
spec = importlib.util.spec_from_file_location('v97', os.path.join(HERE, 'v97_check.py'))
V97 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V97)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def handle_error(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

errs = []
with sync_playwright() as pw:
    br = pw.chromium.launch(
        executable_path='/home/hatch/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome',
        args=['--no-sandbox', '--disable-dev-shm-usage'])
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('http://127.0.0.1:%d/index.html?v=225&b=256&lang=ko&notitle=1&noopening=1' % PORT,
            wait_until='load')
    pg.wait_for_timeout(1800)
    pg.evaluate(V97.CLEAN)
    pg.wait_for_timeout(900)
    data = pg.evaluate("""() => {
      const rect = (e) => {
        if (!e) return null;
        const r = e.getBoundingClientRect();
        return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom,
                text:(e.innerText||'').trim().slice(0,80)};
      };
      const overlap = (a,b) => {
        if (!a || !b) return 0;
        const x = Math.max(0, Math.min(a.right,b.right)-Math.max(a.x,b.x));
        const y = Math.max(0, Math.min(a.bottom,b.bottom)-Math.max(a.y,b.y));
        return Math.round(x*y);
      };
      const lock = document.querySelector('#screen-home .v201c-mini .lb-mlock');
      const deck = lock ? lock.closest('button') : document.querySelector('#screen-home .v201c-mini [data-act="deck"]');
      const auto = document.querySelector('#screen-home .v201c-ar .lb-autorot');
      const fig = document.querySelector('#screen-home .lb-hero-fig');
      const cta = document.querySelector('#screen-home .v201cta');
      const head = document.querySelector('#screen-home .lbp-scout .lbp-head');
      const ttl = head && head.querySelector('.lbp-ttl');
      const opp = head && head.querySelector('.lbp-opp');
      const form = head && head.querySelector('.lbp-form');
      const R = {lock:rect(lock), deck:rect(deck), auto:rect(auto), fig:rect(fig), cta:rect(cta),
                 head:rect(head), ttl:rect(ttl), opp:rect(opp), form:rect(form)};
      return {
        rects: R,
        lockInsideDeck: !!(R.lock && R.deck && R.lock.x >= R.deck.x-1 && R.lock.right <= R.deck.right+1 &&
                           R.lock.y >= R.deck.y-1 && R.lock.bottom <= R.deck.bottom+1),
        lockAutoOverlap: overlap(R.lock, R.auto),
        figCtaOverlap: overlap(R.fig, R.cta),
        scoutOverlaps: {
          ttlOpp: overlap(R.ttl, R.opp),
          ttlForm: overlap(R.ttl, R.form),
          oppForm: overlap(R.opp, R.form)
        },
        viewport: [innerWidth, innerHeight],
        homeVisible: !!(document.getElementById('screen-home') &&
                        document.getElementById('screen-home').offsetParent !== null)
      };
    }""")
    pg.screenshot(path=OUT)
    br.close()

print(json.dumps({'data': data, 'pageerrors': errs, 'screenshot': OUT}, ensure_ascii=False, indent=1))
ok = (data['homeVisible'] and data['lockAutoOverlap'] == 0 and data['figCtaOverlap'] == 0 and
      all(v == 0 for v in data['scoutOverlaps'].values()) and not errs)
print('LOBBY225', 'PASS' if ok else 'FAIL')
raise SystemExit(0 if ok else 1)
