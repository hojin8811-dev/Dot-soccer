#!/usr/bin/env python3
"""v177 ⑫ 승부차기 [자동 슛]·[자동 막기] 진단/검증 — PK 무대를 열고 버튼만 눌러 결과서까지 가는지.

  python3 scripts/v177_pk_probe.py
"""
import os, sys, json, functools, http.server, socketserver, threading, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9635'))
BASE = 'http://127.0.0.1:%d/' % PORT
OUT = os.environ.get('OUT', '/workspace/downloads/v177')
os.makedirs(OUT, exist_ok=True)
ERRS = []


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()


def p(*a):
    print(*a, flush=True)


def hook(pg):
    pg.on('pageerror', lambda e: ERRS.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: ERRS.append('console: ' + m.text[:150]) if m.type == 'error' and 'Failed to load' not in m.text else None)


def R(pg, sel):
    return pg.evaluate("(s) => { const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,b:r.bottom}; }", sel)


def tap(pg, sel, dy=12):
    r = R(pg, sel)
    if not r or r['w'] < 3:
        return False
    pg.mouse.click(r['x'] + r['w'] / 2, min(388, max(1, r['y'] + min(dy, r['h'] / 2))))
    return True


def tab(pg, name):
    return pg.evaluate("(t) => { const b=document.querySelector('#tabbar [data-tab=\\\"'+t+'\\\"]'); if(!b) return false; b.click(); return true; }", name)


def up(pg, sel):
    return pg.evaluate("(s) => !!document.querySelector(s)", sel)


def splash(pg):
    return pg.evaluate("() => { const t=document.querySelector('.title-splash'); return !!(t && !t.classList.contains('ts-gone') && getComputedStyle(t).display!=='none' && t.getBoundingClientRect().height>40); }")


def dismiss(pg, w=844, h=390, rounds=12):
    for _ in range(rounds):
        if up(pg, '#m-sec.on'):
            sel = '#m-sec [data-act="sectskip"]' if up(pg, '#m-sec [data-act="sectskip"]') else '#m-sec [data-act="secclose"]'
            if up(pg, sel):
                tap(pg, sel, 14)
            else:
                pg.mouse.click(w - 24, h - 15)
            pg.wait_for_timeout(600); continue
        if up(pg, '#opening.on'):
            tap(pg, '#op-skip', 14); pg.wait_for_timeout(600); continue
        if splash(pg):
            pg.mouse.click(w // 2, int(h * 0.45)); pg.wait_for_timeout(900); continue
        if up(pg, '#modal.on'):
            if up(pg, '#modal [data-act="closemodal"]'):
                tap(pg, '#modal [data-act="closemodal"]', 14)
            pg.wait_for_timeout(500); continue
        break


def pk(pg):
    return pg.evaluate("() => (window.DS && DS.Match && DS.Match.pkState) ? DS.Match.pkState() : null")


def report(pg):
    return pg.evaluate("() => { const m=document.getElementById('modal'); return !!(m && m.getAttribute('data-report')==='1'); }")


def founded(pg):
    pg.goto(BASE + 'index.html?admin=1', wait_until='load'); pg.wait_for_timeout(2200)
    if not tap(pg, '#title-start', 14):
        pg.mouse.click(422, 175)
    pg.wait_for_timeout(1400)
    tap(pg, '[data-act="fdcountry"][data-c="KR"]', 14); pg.wait_for_timeout(900)
    tap(pg, '[data-act="fddone"]', 14); pg.wait_for_timeout(1100)
    if up(pg, '[data-act="fdmgrlater"]'):
        tap(pg, '[data-act="fdmgrlater"]', 14)
    pg.wait_for_timeout(1200)
    for _ in range(6):
        nxt = pg.evaluate("() => { const e=document.querySelector('[data-act=\\\"fddflip\\\"]:not(.on)'); return !!e; }")
        if not nxt:
            break
        tap(pg, '[data-act="fddflip"]:not(.on)', 20); pg.wait_for_timeout(240)
    tap(pg, '[data-act="fddraftdone"]', 14); pg.wait_for_timeout(700)
    if up(pg, '[data-act="fddcommit"]'):
        tap(pg, '[data-act="fddcommit"]', 14); pg.wait_for_timeout(1500)
    dismiss(pg)
    pg.wait_for_timeout(1200)
    dismiss(pg)


def main():
    with sync_playwright() as p2:
        b = p2.chromium.launch()
        ctx = b.new_context(viewport={'width': 844, 'height': 390}, locale='ko-KR')
        pg = ctx.new_page(); hook(pg)
        founded(pg)
        p('tab:', tab(pg, 'home')); pg.wait_for_timeout(900)
        p('adminskip:', up(pg, '[data-act="adminskip"]'))
        got = False
        for r in range(14):
            if not up(pg, '[data-act="adminskip"]'):
                tab(pg, 'home'); pg.wait_for_timeout(900)
                if not up(pg, '[data-act="adminskip"]'):
                    p('skip 없음 r=%d' % r); break
            tap(pg, '[data-act="adminskip"]', 10)
            for _ in range(24):
                pg.wait_for_timeout(1000)
                st = pk(pg)
                if st and st.get('on'):
                    got = True; break
                if report(pg):
                    break
            if got:
                break
            if report(pg):
                tap(pg, '#modal [data-act="closemodal"]', 14); pg.wait_for_timeout(700)
                tab(pg, 'home'); pg.wait_for_timeout(600)
        p('PK 도달:', got)
        if not got:
            b.close(); return
        p('state0', json.dumps(pk(pg), ensure_ascii=False)[:240])
        pg.screenshot(path=OUT + '/v177-pk-00.png')
        t0 = time.time()
        shots = keeps = 0
        while time.time() - t0 < 95:
            st = pk(pg)
            if not st or not st.get('on'):
                break
            ph = st.get('phase')
            if ph == 'aim':
                if tap(pg, '.m-pk .pk-auto', 10):
                    shots += 1
            elif ph == 'keep':
                if tap(pg, '.m-pk [data-pk="kauto"]', 10):
                    keeps += 1
            pg.wait_for_timeout(700)
            if report(pg):
                break
        p('auto-shot %d · auto-keep %d · %.0fs' % (shots, keeps, time.time() - t0))
        for _ in range(15):
            if report(pg):
                break
            pg.wait_for_timeout(1000)
        p('결과서:', report(pg))
        p('state-end', json.dumps(pk(pg), ensure_ascii=False)[:200])
        p('ERRS', ERRS[:3])
        pg.screenshot(path=OUT + '/v177-pk-end.png')
        b.close()


if __name__ == '__main__':
    main()
