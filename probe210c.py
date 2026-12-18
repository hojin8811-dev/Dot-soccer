#!/usr/bin/env python3
"""v210 탐침 — 자동 로테이션 ON 킥오프: 시트 없이 바로 경기 진입 확인."""
import os, sys, json, functools, http.server, socketserver, threading
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/root/usr/lib/x86_64-linux-gnu:/workspace/.libs/root/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

REPO = '/workspace/ds-v210-work'
PORT = 9923
Q = '?v=210&b=241&lang=ko&noopening=1&notitle=1'

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

CLEAN = r"""() => {
  const m = document.getElementById('m-sec'); if (m) { while (m.firstChild) m.removeChild(m.firstChild); m.className = ''; }
  document.body.classList.remove('sec-open');
  const md = document.getElementById('modal'); if (md) { md.classList.remove('on'); md.innerHTML = ''; }
  document.querySelectorAll('.tut').forEach(e => e.remove());
  localStorage.clear(); DS.game.defaultState();
  const S = DS.game.state(); S.totals.matches = Math.max(3, S.totals.matches || 0);
  S.tut = { done: true, step: 0, runs: 1 }; S.secretary.tut.done = true; S.secretary.found = true;
  S.guide = { done: {}, open: false, hidden: true };
  DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
}"""

def st(pg):
    return pg.evaluate(r"""() => { const S = DS.game.state(); const by={}; S.squad.forEach(p=>by[p.id]=p);
      const m = document.querySelector('#modal.on');
      return { cond: S.condition, autorot: S.autoRotate, round: S.round, inmatch: document.body.classList.contains('in-match'),
        modal: m ? ((m.getAttribute('data-lowxi') ? 'lowxi' : (m.getAttribute('data-act') || m.className || 'modal'))) + '|' + (m.innerText||'').replace(/\s+/g,' ').slice(0,60) : '',
        xi: S.lineup.map(id => { const p = by[id]; return p ? p.name + ':' + p.cond : '?'; }),
        toast: (document.getElementById('toast') || {}).innerText || '' }; }""")

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=1, service_workers='block')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console.' + m.type + ': ' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
    pg.goto(BASE + 'index.html' + Q, wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate(CLEAN)
    pg.wait_for_timeout(300)

    # 선발 45 · 벤치 100 · 자동 로테이션 ON
    pg.evaluate("""() => { const S = DS.game.state(); const by = {}; S.squad.forEach(p => by[p.id] = p);
      S.lineup.forEach(id => { by[id].cond = 45; });
      (S.bench || []).forEach(id => { by[id].cond = 100; });
      S.autoRotate = true; DS.game.save(); DS.game.renderAll(); }""")
    pg.wait_for_timeout(200)
    print('before', json.dumps(st(pg), ensure_ascii=False))
    print('kickbtn', pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); return b ? b.innerText.replace(/\\s+/g,' ').slice(0,60) : null; }"))
    pg.evaluate("() => { const b = document.querySelector('#screen-home [data-act=\"kickoff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(700)
    print('after kickoff(0.7s)', json.dumps(st(pg), ensure_ascii=False))
    pg.wait_for_timeout(1200)
    print('after kickoff(1.9s)', json.dumps(st(pg), ensure_ascii=False))
    pg.screenshot(path='/workspace/ds-v210-work/probe-ar-1.png')
    print('errs', errs[:4])
    ctx.close(); br.close()
