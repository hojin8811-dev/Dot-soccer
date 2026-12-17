#!/usr/bin/env python3
"""v204 로비 가림 재현 프로브 — 컨디션<55 경고 배너 + 은퇴/편지 이벤트 줄이 동시에 뜰 때
   `현재 N위 · 이기면 최대 N위`(.lb-rankchg) 줄이 다른 요소에 덮이는지 844×390 실측.

  python3 scripts/v204_probe_lobby.py [ko|en|ja]
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9861'))
OUT = os.environ.get('OUT', '/workspace/downloads/v204-probe')
VER = os.environ.get('QVER', '204')
B = os.environ.get('QB', '235')
LANG = sys.argv[1] if len(sys.argv) > 1 else 'ko'
Q = '?v=%s&b=%s&noopening=1&lang=%s' % (VER, B, LANG)
STATE = '/workspace/downloads/v189/state-2r.json'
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
    pg.wait_for_timeout(900)
    pg.evaluate("() => { const b = document.querySelector('#title-start'); if (b) b.click(); }")
    pg.wait_for_timeout(1400)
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


MEASURE = """() => {
  const rect = (e) => { const r = e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height, bottom:r.bottom, right:r.right}; };
  const info = (e) => {
    const r = rect(e);
    return { cls: (e.className||'').toString(), txt: (e.innerText||'').replace(/\\n/g,'|').slice(0,60),
             x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.w), h: Math.round(r.h),
             bottom: Math.round(r.bottom),
             cutW: e.scrollWidth > e.clientWidth + 1, cutH: e.scrollHeight > e.clientHeight + 1,
             sw: e.scrollWidth, cw: e.clientWidth, sh: e.scrollHeight, ch: e.clientHeight,
             z: getComputedStyle(e).zIndex, pos: getComputedStyle(e).position };
  };
  const out = {};
  const hero = document.querySelector('#screen-home .lb-hero');
  out.hero = hero ? info(hero) : null;
  const copy = document.querySelector('#screen-home .lb-hero-copy');
  if (copy) { out.copy = info(copy); out.copyKids = Array.from(copy.children).map(info); }
  const cta = document.querySelector('#screen-home .lb-cta');
  if (cta) { out.cta = info(cta); out.ctaKids = Array.from(cta.children).map(info); }
  const rk = document.querySelector('#screen-home .lb-rankchg');
  if (rk) {
    out.rank = info(rk);
    const rr = rk.getBoundingClientRect();
    /* 화면 위 다른 모든 요소와의 교집합 — rank 줄을 실제로 덮는 것만 */
    const cover = [];
    document.querySelectorAll('#screen-home *').forEach(e => {
      if (e === rk || rk.contains(e) || e.contains(rk)) return;
      const r = e.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) return;
      const ox = Math.min(rr.right, r.right) - Math.max(rr.left, r.left);
      const oy = Math.min(rr.bottom, r.bottom) - Math.max(rr.top, r.top);
      if (ox > 0.5 && oy > 0.5) {
        const st = getComputedStyle(e);
        if (st.visibility === 'hidden' || st.display === 'none' || parseFloat(st.opacity) === 0) return;
        cover.push({ cls: (e.className||'').toString(), txt: (e.innerText||'').replace(/\\n/g,'|').slice(0,40),
                     ox: Math.round(ox), oy: Math.round(oy), pos: st.position, z: st.zIndex,
                     bg: st.backgroundColor });
      }
    });
    out.cover = cover;
  }
  return out;
}"""


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2,
                             storage_state=STATE if os.path.exists(STATE) else None,
                             service_workers='block')
        pg = ctx.new_page()
        wire(pg)
        boot(pg)
        print('ver', pg.evaluate("() => JSON.stringify(DS.VER)"))

        pg.evaluate("(v) => { window.__PROBE_LOW = v; }", int(os.environ.get('LOWCOND', '50')))
        pg.evaluate("(v) => { window.__PROBE_NOEV = v; }", os.environ.get('NOEV') == '1')
        st = pg.evaluate("""() => {
          const S = DS.game.state();
          S.round = 9; S.restRound = -1; S.seasonOver = false;
          if (S.cup) { S.cup.out = true; }
          S.division = 2;
          const LOW = window.__PROBE_LOW || 50;
          S.squad.forEach(p => { p.cond = LOW; });
          S.lineup.forEach(id => { const p = S.squad.find(q => q.id === id); if (p) { p.cond = LOW; } });
          S.table.forEach((r, i) => { r.p = 10; r.pts = (r.id === 'me') ? 22 : (i === 0 ? 25 : 12 + (i % 9)); });
          /* 은퇴 요청 줄 — 36세 이상 1명 */
          const v = S.squad[0];
          v.age = 36; v.retireDone = false;
          S.retireAsk = { season: S.season, ids: [v.id] };
          /* 편지 이벤트 줄 */
          if (!S.v78) { S.v78 = {}; }
          if (!S.v78.story) { S.v78.story = {}; }
          S.v78.story.pending = { id: 'probe', title: 'probe', body: 'probe' };
          if (window.__PROBE_NOEV) { S.retireAsk = null; S.v78.story.pending = null; }
          return { cond: S.condition, ret: S.retireAsk, story: !!S.v78.story.pending };
        }""")
        print('state', json.dumps(st, ensure_ascii=False))
        pg.evaluate("() => { DS.game.renderAll(); }")
        pg.wait_for_timeout(900)
        m = pg.evaluate(MEASURE)
        print(json.dumps(m, ensure_ascii=False, indent=1))
        pg.screenshot(path=os.path.join(OUT, 'lobby-%s.png' % LANG))
        el = pg.query_selector('#screen-home .lb-hero')
        if el:
            el.screenshot(path=os.path.join(OUT, 'hero-%s.png' % LANG))
        print('ERRS', ERRS[:5], 'HERR', HERR[:5])
        ctx.close()
        br.close()


if __name__ == '__main__':
    main()
