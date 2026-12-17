"""v205 — 한국어 화면 무변경 확인: v204 사본과 v205의 마이팀 커스텀 전술 카드 innerText 비교.

  python3 scripts/v205_ko_same.py v204 /workspace/ds-v204-work ?v=204&b=235
  python3 scripts/v205_ko_same.py v205 /workspace/ds-v205-work ?v=205&b=236
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

TAG, REPO, Q = sys.argv[1], sys.argv[2], sys.argv[3]
PORT = int(os.environ.get('DS_PORT', '9895'))
OUT = '/workspace/downloads/v205-probe'
os.makedirs(OUT, exist_ok=True)
STATE = '/workspace/downloads/v189/state-2r.json'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, storage_state=STATE, service_workers='block')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
    pg.goto(BASE + 'index.html' + Q + '&lang=ko&unlock=1', wait_until='load')
    pg.wait_for_timeout(900)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1400)
    for sel in ('.iad-skip', '#op-skip'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(320)
    for _ in range(6):
        st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; }
          const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
          e.classList.remove('on'); return 'n'; }""")
        pg.wait_for_timeout(200)
        if not st:
            break
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#op-card','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); } }""")
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(750)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"sqpane\"][data-k=\"tac\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(650)
    # 카드 전체가 보이게 패널을 끝까지 스크롤
    pg.evaluate("() => { const p = document.querySelector('.sq-pane-body'); if (p) p.scrollTop = p.scrollHeight; }")
    pg.wait_for_timeout(400)
    txt = pg.evaluate("() => { const c = document.querySelector('#screen-squad .sq-ctac'); return c ? c.innerText : null; }")
    box = pg.evaluate("""() => { const c = document.querySelector('#screen-squad .sq-ctac'); if (!c) return null;
        const r = c.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height) }; }""")
    attrs = pg.evaluate("""() => Array.from(document.querySelectorAll('#screen-squad .sq-ctac [title],[aria-label]'))
        .map(e => (e.getAttribute('title') || '') + '|' + (e.getAttribute('aria-label') || ''))""")
    json.dump({'text': txt, 'box': box, 'attrs': attrs, 'errs': errs},
              open(os.path.join(OUT, 'ko-%s.json' % TAG), 'w'), ensure_ascii=False, indent=1)
    el = pg.query_selector('#screen-squad .sq-ctac')
    if el:
        el.screenshot(path=os.path.join(OUT, 'ko-card-%s.png' % TAG))
    print(TAG, box, 'lines', len((txt or '').split('\n')), 'attrs', len(attrs), 'errs', errs[:2])
    br.close()
