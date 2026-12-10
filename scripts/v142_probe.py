#!/usr/bin/env python3
"""v142 개발용 눈검사 — 창단 → 상단 바 배지 → [우편함]·[공지] 탭 캡처."""
import os, sys, json, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9371'))
OUT = os.environ.get('OUT', '/workspace/downloads/v142probe')
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/index.html?v=142&b=162&notitle=1&noopening=1&lang=ko' % PORT


def founding(pg):
    pg.wait_for_timeout(900)
    pg.evaluate("""() => { const b = document.querySelector('[data-act="fdcountry"]'); if (b) { b.click(); } }""")
    pg.wait_for_timeout(600)
    pg.evaluate("""() => { const i = document.getElementById('fdw-name');
      if (i && !String(i.value || '').trim()) { i.value = '꼬마일레븐'; } }""")
    pg.evaluate("""() => { const b = document.querySelector('[data-act="fddone"]'); if (b) { b.click(); } }""")
    pg.wait_for_timeout(700)
    pg.evaluate("""() => { const b = document.querySelector('[data-act="fdmpick"]'); if (b) { b.click(); } }""")
    pg.wait_for_timeout(700)
    pg.evaluate("""() => { const bs = [].slice.call(document.querySelectorAll('[data-act="fddflip"]')); bs.forEach(function (b) { b.click(); }); }""")
    pg.wait_for_timeout(500)
    pg.evaluate("""() => { const b = document.querySelector('[data-act="fddraftdone"]'); if (b) { b.click(); } }""")
    pg.wait_for_timeout(700)
    pg.evaluate("""() => { const b = document.querySelector('[data-act="fdbrief"]'); if (b) { b.click(); } }""")
    pg.wait_for_timeout(600)
    for _ in range(14):
        r = pg.evaluate("""() => { const b = document.querySelector('#m-sec [data-act="sectnext"]'); if (!b) { return false; } b.click(); return true; }""")
        if not r:
            break
        pg.wait_for_timeout(480)


def main():
    errs = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for w, h in [(844, 390), (740, 360)]:
            errs.clear()
            ctx = br.new_context(viewport={'width': w, 'height': h})
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
            pg.on('console', lambda m: errs.append('console: ' + m.text[:160]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
            pg.goto(BASE)
            pg.wait_for_timeout(900)
            pg.evaluate("""async () => { try { localStorage.clear();
              const rs = await navigator.serviceWorker.getRegistrations(); for (const r of rs) { await r.unregister(); }
              const ks = await caches.keys(); for (const k of ks) { await caches.delete(k); } } catch (e) {} }""")
            pg.goto(BASE)
            pg.wait_for_timeout(1800)
            founding(pg)
            pg.wait_for_timeout(1200)
            # 오픈 선물 팝업이 떠 있으면 닫는다(닫으면 자동 지급) — 배지/우편함 눈검사용
            pg.evaluate("""() => { try { DS.game.closeModal(); } catch (e) {} }""")
            pg.wait_for_timeout(600)
            info = pg.evaluate("""() => { const t = document.getElementById('topbar'), c = t.querySelector('.tb-chips');
              const chip = t.querySelector('.tb-mail');
              const kids = [].slice.call(c.children).map(function (e) { return { cls: e.className, w: Math.round(e.getBoundingClientRect().width) }; });
              const r = chip ? chip.getBoundingClientRect() : null;
              const bar = t.getBoundingClientRect();
              return { barW: Math.round(bar.width), scrollW: t.scrollWidth, clubW: Math.round(t.querySelector('.tb-club').getBoundingClientRect().width),
                chips: kids, chip: r ? { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) } : null,
                badge: chip && chip.querySelector('.tb-gb') ? { txt: chip.querySelector('.tb-gb').textContent, hidden: chip.querySelector('.tb-gb').className.indexOf('hide') >= 0 } : null,
                mail: DS.Mail ? DS.Mail.badge() : 'no DS.Mail',
                mails: DS.Mail ? DS.Mail.mails().map(function (d) { return { id: d.id, claim: d.claim, done: d.done, read: d.read }; }) : null }; }""")
            print(w, h, json.dumps(info, ensure_ascii=False))
            pg.screenshot(path=os.path.join(OUT, 'v142-probe-%dx%d-topbar.png' % (w, h)))
            # 우편함 탭
            pg.evaluate("""() => { const b = document.querySelector('[data-act="mailbox"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(OUT, 'v142-probe-%dx%d-mail.png' % (w, h)))
            # 공지 탭
            pg.evaluate("""() => { const b = document.querySelector('[data-act="mbtab"][data-t="notice"]'); if (b) { b.click(); } }""")
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(OUT, 'v142-probe-%dx%d-notice.png' % (w, h)))
            box = pg.evaluate("""() => { const s = document.querySelector('#modal .sheet'), b = s ? s.querySelector('.sheet-body') : null;
              return s ? { sw: Math.round(s.getBoundingClientRect().width), sh: Math.round(s.getBoundingClientRect().height),
                bw: Math.round(b.getBoundingClientRect().width), bh: Math.round(b.getBoundingClientRect().height),
                scrollH: b.scrollHeight, overX: Math.round(b.scrollWidth - b.clientWidth) } : null; }""")
            print('sheet', w, h, json.dumps(box, ensure_ascii=False))
            print('errs', errs[:4])
            ctx.close()
        br.close()


main()
