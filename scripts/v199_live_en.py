#!/usr/bin/env python3
"""v199 보강 — en 라이브 실경기: 콜아웃 잘림 0 · 칩 `Orders ›` · 드로어 토스트 번역."""
import os, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9861
OUT = '/workspace/downloads/v199-live'
LIVE = 'https://hojin8811-dev.github.io/Dot-soccer/'
Q = '?v=199&b=230&noopening=1'
STATE_2R = '/workspace/downloads/v189/state-2r.json'
os.makedirs(OUT, exist_ok=True)
P, F = [], []


def ck(ok, name, d=''):
    (P if ok else F).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + (' — ' + str(d) if d else ''), flush=True)


def clean(s):
    return str(s).encode('utf-8', 'replace').decode('utf-8') if isinstance(s, str) else s


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
ERRS, HERR = [], []

with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox', '--mute-audio'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                         storage_state=STATE_2R, service_workers='block')
    pg = ctx.new_page()
    pg.on('console', lambda m: (ERRS.append(m.text[:140]) if m.type == 'error' else None))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))
    pg.goto(LIVE + Q + '&lang=en&unlock=1', wait_until='load')
    pg.wait_for_timeout(1600)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      const sec = document.querySelector('#m-sec'); if (sec) { sec.classList.remove('on'); }
      document.body.classList.remove('sec-open');
      const md = document.querySelector('#modal.on'); if (md) { md.classList.remove('on'); } }""")
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"tab\"][data-tab=\"match\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(800)
    for _ in range(14):
        if pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            break
        pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('[data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
    for _ in range(10):
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const b = document.querySelector('[data-act=\"tutskip\"]'); if (b) b.click(); }")
        pg.evaluate("() => { const e = document.querySelector('#modal.on'); if (e) { const c = e.querySelector('[data-act=\"closemodal\"]'); if (c) c.click(); else e.classList.remove('on'); } }")
    print('in-match', pg.evaluate("() => document.body.classList.contains('in-match')"), flush=True)
    pg.evaluate("() => { try { DS.Match.setSpeed(4); } catch (e) {} }")
    got = None
    for _ in range(220):
        pg.wait_for_timeout(150)
        r = pg.evaluate("""() => { const e = document.getElementById('m-matchup'); if (!e || !e.classList.contains('on')) { return null; }
          const s = e.querySelector('span'), g = e.querySelector('.mu-go'); if (!s || !g) { return null; }
          const t = s.innerText || ''; if (t.length < 18) { return null; }
          return { t: t, clipW: s.scrollWidth - s.clientWidth, clipH: s.scrollHeight - s.clientHeight,
            go: g.innerText, w: Math.round(e.getBoundingClientRect().width), h: Math.round(e.getBoundingClientRect().height) }; }""")
        if r:
            got = r
            pg.screenshot(path=os.path.join(OUT, 'v199-live-en-callout.png'))
            break
    ck(bool(got) and got['clipW'] <= 0 and got['clipH'] <= 0, 'EN 콜아웃 잘림 0', clean(json.dumps(got, ensure_ascii=False)))
    ck(bool(got) and 'Orders' in clean(got['go']), 'EN 칩 라벨 Orders ›', clean(got['go'] if got else ''))
    if got:
        pg.evaluate("() => { const e = document.querySelector('#m-matchup .mu-go'); if (e) e.click(); }")
        pg.wait_for_timeout(450)
        st = pg.evaluate("() => ({ toast: DS.game.v199.toast(), touch: DS.game.v199.touch() })")
        pg.screenshot(path=os.path.join(OUT, 'v199-live-en-drawer.png'))
        ck(bool(st['touch']) and st['touch']['on'], 'EN 칩 탭 → drawer', clean(json.dumps(st['touch'], ensure_ascii=False)))
        t = clean(st['toast']['text'] if st['toast'] else '')
        ck('Orders apply' in t, 'EN 오터치 토스트 번역', t)
        pg.evaluate("""() => { const b = document.querySelector('#m-touch button[data-act="touch"][data-k="pressing"]'); if (b) b.click(); }""")
        pg.wait_for_timeout(350)
        t2 = pg.evaluate("() => DS.game.v199.toast()")
        ck('Order applied' in clean(t2['text'] if t2 else ''), 'EN 적용 토스트 번역', clean(t2['text'] if t2 else ''))
    ck(not ERRS and not HERR, 'EN 콘솔 0 · 404 0', '; '.join((ERRS + HERR)[:3]) or '0')
    ctx.close()
    br.close()
srv.shutdown()
print('\n===== EN %d PASS / %d FAIL =====' % (len(P), len(F)), flush=True)
