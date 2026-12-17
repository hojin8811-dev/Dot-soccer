#!/usr/bin/env python3
"""v204 첫 공식전 가이드(1/4) 터치 진행 프로브 — 844×390 실클릭.
   · 새 게임 → 창단 완료 → [킥오프] → 가이드 1/4 대기
   · [다음]/[건너뛰기] 위에 다른 요소(.sec-scrim 등)가 덮여 있는지 elementFromPoint 로 확인
   · 실제 마우스 클릭으로 1/4 → 2/4 → … → 경기 재개까지
  python3 scripts/v204_probe_guide.py
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9862'))
OUT = os.environ.get('OUT', '/workspace/downloads/v204-probe')
VER = os.environ.get('QVER', '204')
B = os.environ.get('QB', '235')
Q = '?v=%s&b=%s&noopening=1&lang=ko' % (VER, B)
os.makedirs(OUT, exist_ok=True)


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
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1500)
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


HIT = """(sel) => {
  const el = document.querySelector(sel);
  if (!el) { return { found: false }; }
  const r = el.getBoundingClientRect();
  const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
  const stack = document.elementsFromPoint(cx, cy).slice(0, 6).map(e => ({
    tag: e.tagName, cls: (e.className || '').toString().slice(0, 40),
    act: e.getAttribute && e.getAttribute('data-act'), z: getComputedStyle(e).zIndex,
    pe: getComputedStyle(e).pointerEvents }));
  const top = document.elementFromPoint(cx, cy);
  const reach = !!(top && (top === el || el.contains(top)));
  return { found: true, rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) },
           text: (el.innerText || '').trim().slice(0, 20), reach: reach,
           topTag: top ? top.tagName : null, topCls: top ? (top.className || '').toString().slice(0, 44) : null,
           topAct: top && top.getAttribute ? top.getAttribute('data-act') : null, stack: stack };
}"""


def click_center(pg, sel):
    b = pg.query_selector(sel)
    if not b:
        return False
    box = b.bounding_box()
    if not box:
        return False
    pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
    return True


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        wire(pg)
        boot(pg)
        # 창단식이 떠 있으면 [창단 완료]
        if not pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"):
            pg.mouse.click(564, 341)
            pg.wait_for_timeout(1800)
        print('lobby kickoff btn:', pg.evaluate("() => !!document.querySelector('[data-act=\"kickoff\"]')"))
        pg.screenshot(path=os.path.join(OUT, 'guide-0-lobby.png'))
        click_center(pg, '[data-act="kickoff"]')
        # 가이드가 뜰 때까지
        shown = False
        for _ in range(20):
            pg.wait_for_timeout(500)
            if pg.evaluate("() => !!document.querySelector('.tut-card')"):
                shown = True
                break
        print('guide shown:', shown)
        pg.screenshot(path=os.path.join(OUT, 'guide-1-step1.png'))
        info = pg.evaluate("""() => {
          const ov = document.getElementById('m-overlay'), sec = document.getElementById('m-sec');
          const cs = (e) => e ? { cls: (e.className||'').toString(), z: getComputedStyle(e).zIndex,
                                  disp: getComputedStyle(e).display, ins: getComputedStyle(e).pointerEvents } : null;
          const card = document.querySelector('.tut-card'), hole = document.querySelector('.tut-hole');
          const r = card ? card.getBoundingClientRect() : null;
          return { overlay: cs(ov), sec: cs(sec), scrim: cs(document.querySelector('#m-sec .sec-scrim')),
                   tut: cs(document.querySelector('.tut')), card: r ? {x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)} : null,
                   hole: hole ? (() => { const q = hole.getBoundingClientRect(); return {x:Math.round(q.x),y:Math.round(q.y),w:Math.round(q.width),h:Math.round(q.height)}; })() : null,
                   paused: !!(DS.Match && DS.Match.paused), running: !!(DS.Match && DS.Match.running), step: (DS.game.state().tut||{}).step };
        }""")
        print('overlay/stack:', json.dumps(info, ensure_ascii=False))
        print('next hit:', json.dumps(pg.evaluate(HIT, '.tut-card [data-act="tutnext"]'), ensure_ascii=False))
        print('skip hit:', json.dumps(pg.evaluate(HIT, '.tut-card [data-act="tutskip"]'), ensure_ascii=False))
        # 실제 클릭으로 1/4 → 2/4
        ok = click_center(pg, '.tut-card [data-act="tutnext"]')
        pg.wait_for_timeout(600)
        step = pg.evaluate("() => (DS.game.state().tut || {}).step")
        print('after click next:', ok, 'step =', step)
        pg.screenshot(path=os.path.join(OUT, 'guide-2-step2.png'))
        # 이전 → 다음 → 다음 → 시작
        for sel in ('.tut-card [data-act="tutprev"]', '.tut-card [data-act="tutnext"]',
                    '.tut-card [data-act="tutnext"]', '.tut-card [data-act="tutnext"]'):
            click_center(pg, sel)
            pg.wait_for_timeout(500)
            print('  click', sel, 'step', pg.evaluate("() => (DS.game.state().tut || {}).step"),
                  'card', pg.evaluate("() => !!document.querySelector('.tut-card')"))
        pg.screenshot(path=os.path.join(OUT, 'guide-3-step4.png'))
        click_center(pg, '.tut-card [data-act="tutnext"]')   # 마지막 = [시작]
        pg.wait_for_timeout(1200)
        st = pg.evaluate("""() => ({ done: !!(DS.game.state().tut||{}).done, card: !!document.querySelector('.tut-card'),
             running: !!(DS.Match && DS.Match.running), paused: !!(DS.Match && DS.Match.paused), clock: (DS.Match||{}).clock })""")
        print('after finish:', json.dumps(st, ensure_ascii=False))
        pg.screenshot(path=os.path.join(OUT, 'guide-4-resumed.png'))
        print('ERRS', ERRS[:4], 'HERR', HERR[:4])
        ctx.close()
        br.close()


if __name__ == '__main__':
    main()
