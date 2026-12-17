#!/usr/bin/env python3
"""터치라인 지시 드로어 — 비한국어(기본 en)에서 한글이 남는지 844×390 실측.
  python3 scripts/v204_probe_drawer.py [en ja zh-TW vi es pt]
"""
import os, sys, json, re, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9864'))
OUT = os.environ.get('OUT', '/workspace/downloads/v204-probe')
VER = os.environ.get('QVER', '204')
B = os.environ.get('QB', '235')
LANG = sys.argv[1] if len(sys.argv) > 1 else 'en'
Q = '?v=%s&b=%s&noopening=1&lang=%s' % (VER, B, LANG)
os.makedirs(OUT, exist_ok=True)
HANGUL = re.compile('[\uac00-\ud7a3]')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT
ERRS, HERR = [], []


def wire(pg):
    pg.on('console', lambda m: (ERRS.append('console.' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None))
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('response', lambda r: (HERR.append('%d %s' % (r.status, r.url)) if r.status >= 400 and 'favicon' not in r.url else None))


def boot(pg):
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1300)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1600)
    for sel in ('.iad-skip', '#op-skip', '#op-skip2'):
        pg.evaluate("(s) => { const b = document.querySelector(s); if (b) b.click(); }", sel)
        pg.wait_for_timeout(300)
    for _ in range(4):
        if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
            break
        pg.evaluate("() => { const b = document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
        pg.wait_for_timeout(700)
    pg.evaluate("""() => { ['#opening','#op','.op-wrap','#iad','.iad-wrap','#title','#screen-title'].forEach(s => {
        document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important')); });
      document.querySelectorAll('#modal.on').forEach(m => m.classList.remove('on')); }""")
    pg.wait_for_timeout(250)


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        wire(pg)
        boot(pg)
        # 새 게임이면 창단 완료
        if not pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            pg.mouse.click(564, 341)
            pg.wait_for_timeout(1600)
        b = pg.query_selector('[data-act="kickoff"]')
        if b:
            box = b.bounding_box()
            pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
        for _ in range(16):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => !!(DS.Match && DS.Match.running)"):
                break
        # 첫 공식전 가이드가 뜨면 [건너뛰기] (뜨는 시점이 킥오프 +1.3초라 기다렸다 누른다)
        for _ in range(20):
            pg.wait_for_timeout(400)
            g = pg.query_selector('.tut-card [data-act="tutskip"]')
            if g:
                box = g.bounding_box()
                if box:
                    pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
                pg.wait_for_timeout(800)
                if not pg.evaluate("() => !!document.querySelector('.tut-card')"):
                    break
        pg.evaluate("() => { const t = document.querySelector('.tut-card'); if (t) { t.remove(); } }")
        pg.wait_for_timeout(300)
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'match-%s.png' % LANG))
        try:
            bb = pg.evaluate("() => { const e = document.getElementById('m-tl-strip'); if (!e) { return null; } const r = e.getBoundingClientRect(); return {x: Math.max(0, r.x - 6), y: Math.max(0, r.y - 8), width: Math.min(844 - r.x, r.width + 12), height: r.height + 16}; }")
            print('stripbox', bb)
            if bb:
                pg.screenshot(path=os.path.join(OUT, 'stripbox-%s.png' % LANG), clip=bb)
        except Exception as e:
            print('strip shot fail', e)
        pg.evaluate("() => { if (DS.Match.running) { DS.Match.pause(); } }")
        pg.wait_for_timeout(500)
        # 지시 드로어 열기
        if not pg.evaluate("() => { const d = document.getElementById('m-touch'); return !!(d && d.classList.contains('on')); }"):
            pg.evaluate("() => { try { DS.game.act('touchdrawer'); } catch (e) {} }")
        pg.wait_for_timeout(900)
        info = pg.evaluate("""() => {
          const d = document.getElementById('m-touch');
          const strip = document.getElementById('m-tl-strip');
          const mgr = document.getElementById('m-tk-style');
          const pick = (root) => root ? Array.from(root.querySelectorAll('*')).filter(e => e.children.length === 0 && (e.innerText||'').trim())
              .map(e => (e.innerText||'').trim()) : [];
          const cut = [];
          document.querySelectorAll('#m-touch .mt-opts button, #m-touch .mt-lbl, #m-touch .mt-head b, #m-touch .mt-foot, #m-tl-chips .tl-vals, #m-tl-chips .tl-num, #m-tl-strip .tl-lbl, #m-tl-strip .tl-go, #m-tl-strip, #m-tl-chips').forEach(e => {
            if (e.scrollWidth > e.clientWidth + 1) { cut.push({ cls: (e.className||'').toString() || e.tagName, txt: (e.innerText||'').trim(),
              sw: e.scrollWidth, cw: e.clientWidth, w: Math.round(e.getBoundingClientRect().width) }); }
          });
          const st = strip ? strip.getBoundingClientRect() : null;
          return { open: d ? d.className : null, drawer: pick(d), strip: strip ? strip.innerText.split(String.fromCharCode(10)).join('|') : null,
                   mgr: mgr ? mgr.innerText : null, clk: (DS.Match||{}).clock,
                   stripW: st ? Math.round(st.width) : null, cut: cut }; }""")
        print(json.dumps(info, ensure_ascii=False, indent=1))
        bad = [x for x in info['drawer'] if HANGUL.search(x)]
        print('HANGUL in drawer:', bad)
        print('HANGUL in strip:', HANGUL.findall(info['strip'] or ''), info['strip'])
        print('CUT:', json.dumps(info['cut'], ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'drawer-%s.png' % LANG))
        el = pg.query_selector('#m-touch')
        if el:
            el.screenshot(path=os.path.join(OUT, 'drawer-only-%s.png' % LANG))
        print('ERRS', ERRS[:3], 'HERR', HERR[:3])
        ctx.close()
        br.close()


if __name__ == '__main__':
    main()
