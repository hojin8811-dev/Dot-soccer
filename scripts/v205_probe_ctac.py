#!/usr/bin/env python3
"""v205 탐침 — 마이팀 커스텀 전술 카드(.sq-ctac) 6개 언어 문구·잘림 실측.

  LANGS=en,ja,zh-TW,vi,es,pt python3 scripts/v205_probe_ctac.py
"""
import os, sys, json, re, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9871'))
OUT = os.environ.get('OUT', '/workspace/downloads/v205-probe')
os.makedirs(OUT, exist_ok=True)
STATE = '/workspace/downloads/v189/state-2r.json'
Q = os.environ.get('Q', '?v=205&b=236')
HANGUL = re.compile('[\uac00-\ud7a3]')
LANGS = (os.environ.get('LANGS') or 'ko,en,ja,zh-TW,vi,es,pt').split(',')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

DUMP = """() => {
  const card = document.querySelector('#screen-squad .sq-ctac');
  if (!card) { return null; }
  const leaf = Array.from(card.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText || '').trim());
  const texts = leaf.map(e => (e.innerText || '').trim());
  const cut = [];
  leaf.forEach(e => {
    const cs = getComputedStyle(e);
    if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0 && cs.overflow !== 'visible') {
      cut.push({ t: (e.innerText || '').trim().slice(0, 30), sw: e.scrollWidth, cw: e.clientWidth, cls: String(e.className) });
    }
  });
  const rows = Array.from(card.querySelectorAll('.ctac-row')).map(r => {
    const lb = r.querySelector('.ctac-lb'), sv = r.querySelector('.ctac-lb b');
    return { name: lb ? lb.children[0].innerText.trim() : null, val: sv ? sv.innerText.trim() : null,
             lob_w: lb ? Math.round(lb.getBoundingClientRect().width) : null,
             sw: lb ? lb.scrollWidth : null, cw: lb ? lb.clientWidth : null };
  });
  const pres = Array.from(card.querySelectorAll('.ctac-pre-btn')).map(b => ({ t: b.innerText.trim(), sw: b.scrollWidth, cw: b.clientWidth }));
  const slots = Array.from(card.querySelectorAll('.ctac-slot')).map(s => ({ html: s.innerHTML.slice(0, 400), t: s.innerText.replace(/NL/g, ' | ') }));
  const attrs = [];
  card.querySelectorAll('[title],[aria-label]').forEach(e => { ['title', 'aria-label'].forEach(a => { const v = e.getAttribute(a); if (v) attrs.push(a + ': ' + v); }); });
  const r = card.getBoundingClientRect();
  const cardH = Math.round(r.height), right = card.querySelector('.sq-right');
  const head = card.querySelector('.card-head');
  return { texts, cut, rows, pres, slots, attrs: attrs.slice(0, 24),
           card: { w: Math.round(r.width), h: cardH, sw: card.scrollWidth, cw: card.clientWidth },
           head: head ? head.innerText.replace(/NL/g, ' | ') : null,
           rightScroll: right ? { sh: right.scrollHeight, ch: right.clientHeight } : null };
}"""

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
    for lang in LANGS:
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE, service_workers='block')
        pg = ctx.new_page()
        errs, herr = [], []
        pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:160]))
        pg.on('response', lambda r: herr.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None)
        pg.goto(BASE + 'index.html' + Q + '&lang=' + lang + '&unlock=1', wait_until='load')
        pg.wait_for_timeout(900)
        pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(1400)
        for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
            pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
            pg.wait_for_timeout(350)
        for _ in range(6):
            st = pg.evaluate("""() => { const e = document.querySelector('#modal.on'); if (!e) { return ''; }
              const c = e.querySelector('[data-act="closemodal"], .st-next, .sheet-x'); if (c) { c.click(); return 'x'; }
              e.classList.remove('on'); return 'n'; }""")
            pg.wait_for_timeout(220)
            if not st:
                break
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]') || document.querySelector('[data-tab=\"squad\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(900)
        pg.evaluate("""() => { ['#opening','#op','.op-wrap','#op-card','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
            document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
          const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); sec.style.setProperty('display','none','important'); } }""")
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"sqpane\"][data-k=\"tac\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
        d = pg.evaluate(DUMP)
        if not d:
            # 커스텀 전술 카드는 스크롤 안에 있을 수 있다 — 카드 자리로 스크롤
            pg.evaluate("() => { const c = document.querySelector('#screen-squad .sq-ctac'); if (c) c.scrollIntoView({block: 'center'}); }")
            pg.wait_for_timeout(400)
            d = pg.evaluate(DUMP)
        print('\n=== %s ===' % lang, flush=True)
        if not d:
            print('  sq-ctac 없음', flush=True)
        else:
            print(json.dumps(d, ensure_ascii=False, indent=1)[:6000], flush=True)
        pg.screenshot(path=OUT + '/ctac-%s.png' % lang.replace('/', ''))
        el = pg.query_selector('#screen-squad .sq-ctac')
        if el:
            try:
                el.screenshot(path=OUT + '/ctac-card-%s.png' % lang.replace('/', ''))
            except Exception:
                pass
        if errs or herr:
            print(' errs', (errs + herr)[:3], flush=True)
        ctx.close()
    br.close()
