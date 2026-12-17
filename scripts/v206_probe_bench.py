#!/usr/bin/env python3
"""v206 벤치 카드 실측 — 사진/체력바/숫자/이름/포지션의 실제 rect 와 겹침 px.

  python3 scripts/v206_probe_bench.py
"""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('PORT', '9806'))
OUT = os.environ.get('OUT', '/workspace/downloads/v206-probe')
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

PROBE = r"""() => {
  const cards = [...document.querySelectorAll('#screen-squad .sq-bench .pcard')].filter(c => c.querySelector('.ph img'));
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return {x:+r.x.toFixed(1),y:+r.y.toFixed(1),w:+r.width.toFixed(1),h:+r.height.toFixed(1),b:+r.bottom.toFixed(1),r:+r.right.toFixed(1)}; };
  const ov = (a,b) => { if(!a||!b) return 0; const w = Math.min(a.r,b.r)-Math.max(a.x,b.x), h = Math.min(a.b,b.b)-Math.max(a.y,b.y); return (w>0&&h>0) ? +(w*h).toFixed(1) : 0; };
  return cards.map(c => {
    const ph = R(c.querySelector('.ph')), face = R(c.querySelector('.pc-face')), stam = R(c.querySelector('.pcstam')), bar = R(c.querySelector('.pc-stam')),
          cv = R(c.querySelector('.pc-cv')), pn = R(c.querySelector('.pn')), pm = R(c.querySelector('.pm'));
    const cs = getComputedStyle(c.querySelector('.pcstam'));
    return { name: (c.querySelector('.pn')||{}).textContent, card: R(c), face, ph, stam, bar, cv, pn, pm,
      stamPos: cs.position, stamH: cs.height,
      overlap: 0,
      ovNameBar: +(Math.max(0, Math.min(bar?bar.b:0, pn?pn.b:0) - Math.max(bar?bar.y:0, pn?pn.y:0))).toFixed(1),
      ovNameCv: +(Math.max(0, Math.min(cv?cv.b:0, pn?pn.b:0) - Math.max(cv?cv.y:0, pn?pn.y:0))).toFixed(1),
      ovNamePm: +(Math.max(0, Math.min(pn?pn.b:0, pm?pm.b:0) - Math.max(pn?pn.y:0, pm?pm.y:0))).toFixed(1),
      ovBarCv: 0, ovPhBar: 0, ovPhCv: 0,
      pnText: pn ? {sh:+(c.querySelector('.pn').scrollWidth), cw:+(c.querySelector('.pn').clientWidth)} : null };
  });
}"""


def run(width, height, dpr, tag):
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])
        ctx = br.new_context(viewport={'width': width, 'height': height}, device_scale_factor=dpr,
                             storage_state='/workspace/downloads/v189/state-2r.json', service_workers='block')
        pg = ctx.new_page()
        logs = []
        pg.on('console', lambda m: logs.append(m.type + ':' + m.text[:160]) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: logs.append('pageerror:' + str(e)[:160]))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=206&b=237&noopening=1&lang=ko', wait_until='load')
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { const b=document.querySelector('#title-start'); if (b) b.click(); }")
        pg.wait_for_timeout(1400)
        for sel in ('.iad-skip', '#op-skip'):
            pg.evaluate("(s) => { const b=document.querySelector(s); if (b) b.click(); }", sel)
            pg.wait_for_timeout(250)
        for _ in range(3):
            if not pg.evaluate("() => !!document.querySelector('#m-sec .st-btn')"):
                break
            pg.evaluate("() => { const b=document.querySelector('#m-sec .st-btn'); if (b) b.click(); }")
            pg.wait_for_timeout(500)
        pg.evaluate("() => { ['#title','#screen-title','#opening','#op'].forEach(s => document.querySelectorAll(s).forEach(e => e.style.setProperty('display','none','important'))); const md=document.querySelector('#modal.on'); if (md) md.classList.remove('on'); }")
        pg.evaluate("() => { const t=document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (t) t.click(); }")
        pg.wait_for_timeout(800)
        pg.evaluate("""() => { const S=DS.game.state(); (S.bench||[]).forEach((id,i)=>{const p=S.squad.find(q=>q.id===id); if(p) p.cond=[92,71,54,38,25,88,64][i%7];}); DS.game.renderAll(); }""")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { const t=document.querySelector('[data-act=\"tab\"][data-tab=\"squad\"]'); if (t) t.click(); }")
        pg.wait_for_timeout(600)
        data = pg.evaluate(PROBE)
        r = pg.evaluate("() => { const e=document.querySelector('#screen-squad .sq-bench'); const r=e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height}; }")
        pg.screenshot(path=f'{OUT}/{tag}-bench.png', clip={'x': max(0, r['x'] - 4), 'y': max(0, r['y'] - 4), 'width': min(r['w'] + 8, width - max(0, r['x'] - 4)), 'height': r['h'] + 8})
        pg.screenshot(path=f'{OUT}/{tag}-squad.png')
        with open(f'{OUT}/{tag}-bench.json', 'w') as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
        print(f'=== {tag} {width}x{height} dpr{dpr} ===')
        print(json.dumps(data[:2], ensure_ascii=False))
        print('console:', logs[:6])
        br.close()


run(int(os.environ.get('W', '844')), int(os.environ.get('H', '390')), float(os.environ.get('DPR', '3')), os.environ.get('TAG', 'ko-844'))
