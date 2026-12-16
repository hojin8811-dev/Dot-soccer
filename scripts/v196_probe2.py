#!/usr/bin/env python3
"""v196 탐침 2 — 새 게임 경로(국가 시트 · 창단 뽑기 5줄) 증상 측정.

  python3 scripts/v196_probe2.py          # ko
  python3 scripts/v196_probe2.py en
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9812'))
OUT = os.environ.get('OUT', '/workspace/downloads/v196-probe')
Q = '?v=195&b=226'
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT


def safe(o):
    return json.dumps(o, ensure_ascii=True)


def run(lang):
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--disable-dev-shm-usage'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, service_workers='block')
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        pg.goto(BASE + 'index.html' + Q + '&lang=' + lang, wait_until='load')
        pg.wait_for_timeout(700)
        pg.screenshot(path=os.path.join(OUT, 'P2-00-title-%s.png' % lang))
        pg.evaluate("() => { const b=document.querySelector('#title-start'); if(b) b.click(); }")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(OUT, 'P2-01-country-%s.png' % lang))
        st = pg.evaluate("""() => {
          const sec = document.querySelector('#m-sec.on');
          const grid = document.querySelector('#m-sec .fdc-grid');
          return { sec: !!sec, grid: !!grid,
            cards: document.querySelectorAll('#m-sec .fdc-card').length,
            scrimAct: (document.querySelector('#m-sec .sec-scrim') || {}).getAttribute ? document.querySelector('#m-sec .sec-scrim').getAttribute('data-act') : null,
            country: (DS.game.state() || {}).country, round: (DS.game.state() || {}).round,
            txt: (sec ? sec.innerText : '').slice(0, 120) }; }""")
        print('[%s] 국가 시트' % lang, safe(st)[:400])
        # 바깥(backdrop) 실제 클릭 — 시트가 닫히고 기본 국가로 넘어가는지
        box = pg.evaluate("""() => { const s = document.querySelector('#m-sec .sec-scrim');
          if (!s) return null; const r = s.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; }""")
        if box:
            pg.mouse.click(12, 200)
            pg.wait_for_timeout(900)
            after = pg.evaluate("""() => { const S = DS.game.state() || {};
              return { sec: !!document.querySelector('#m-sec.on'), stage: document.querySelector('#m-sec .sec-stage') ? document.querySelector('#m-sec .sec-stage').className : '',
                country: S.country, x: (S.extras || null), txt: (document.querySelector('#m-sec') || {}).innerText ? String(document.querySelector('#m-sec').innerText).slice(0, 90) : '' }; }""")
            print('[%s] backdrop 클릭 후' % lang, safe(after)[:400])
            pg.screenshot(path=os.path.join(OUT, 'P2-02-after-backdrop-%s.png' % lang))
        # 시트가 닫혔으면 다시 열어 국가 선택 → 창단식 → 감독 → 드래프트
        if not pg.evaluate("() => !!document.querySelector('#m-sec.on')"):
            print('[%s] 시트 닫힘 — 새로고침 후 다시' % lang)
            pg.reload(wait_until='load')
            pg.wait_for_timeout(1200)
            pg.evaluate("() => { const b=document.querySelector('#title-start'); if(b) b.click(); }")
            pg.wait_for_timeout(1200)
        pg.evaluate("() => { const b=document.querySelector('#m-sec .fdc-card[data-c=\"KR\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(OUT, 'P2-03-clubname-%s.png' % lang))
        print('[%s] 창단 1/3 stage' % lang, pg.evaluate("() => (document.querySelector('#m-sec .sec-stage')||{}).className"))
        pg.evaluate("() => { const b=document.querySelector('[data-act=\"fddone\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(OUT, 'P2-04-mgr-%s.png' % lang))
        mgr = pg.evaluate("() => document.querySelectorAll('#m-sec .fdm-card, #m-sec [data-act=\"fdmpick\"]').length")
        print('[%s] 감독 후보' % lang, mgr)
        pg.evaluate("() => { const b=document.querySelectorAll('#m-sec [data-act=\"fdmpick\"]'); if (b.length) b[0].click(); }")
        pg.wait_for_timeout(1400)
        pg.screenshot(path=os.path.join(OUT, 'P2-05-draft-%s.png' % lang))
        print('[%s] 드래프트 stage' % lang, pg.evaluate("() => (document.querySelector('#m-sec .sec-stage')||{}).className, document.querySelectorAll('#m-sec .fdd-card').length"))
        # 다섯 장 뒤집기
        for i in range(5):
            pg.evaluate("""(i) => { const b = document.querySelector('#m-sec .fdd-card[data-i="'+i+'"]'); if (b) b.click(); }""", i)
            pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, 'P2-06-draft-open-%s.png' % lang))
        pg.evaluate("() => { const b=document.querySelector('[data-act=\"fddraftdone\"]'); if (b) b.click(); }")
        pg.wait_for_timeout(1000)
        pg.screenshot(path=os.path.join(OUT, 'P2-07-confirm-%s.png' % lang))
        conf = pg.evaluate("""() => {
          const list = document.querySelector('#m-sec .fdd-swap-list');
          const rows = document.querySelectorAll('#m-sec .fdd-swaprow');
          const foot = document.querySelector('#m-sec .st-foot');
          if (!list) { return null; }
          const lr = list.getBoundingClientRect();
          const last = rows[rows.length - 1] ? rows[rows.length - 1].getBoundingClientRect() : null;
          const fr = foot ? foot.getBoundingClientRect() : null;
          const panel = document.querySelector('#m-sec .sec-panel');
          return { nRows: rows.length, listH: Math.round(lr.height), listSh: list.scrollHeight,
            lastBottom: last ? Math.round(last.bottom) : -1, footTop: fr ? Math.round(fr.top) : -1,
            overlap: (last && fr) ? Math.round(last.bottom - fr.top) : -1,
            panelBottom: panel ? Math.round(panel.getBoundingClientRect().bottom) : -1,
            listOverflowY: getComputedStyle(list).overflowY, panelOverflowY: panel ? getComputedStyle(panel).overflowY : '',
            rowsTxt: Array.prototype.map.call(rows, r => (r.innerText || '').replace(/\\n/g, ' ').slice(0, 34)) }; }""")
        print('[%s] 5줄 확인 화면' % lang, safe(conf)[:700], flush=True)
        print('[%s] 콘솔' % lang, errs[:3])
        ctx.close()
        br.close()


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'ko')
