#!/usr/bin/env python3
"""v141d 전술판 화면 크기별(844×390 · 740×360 · 915×412) 겹침·잘림 측정."""
import os, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 9357
VER = '141&b=160'
OUT = '/workspace/downloads/v141d'
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()

MEASURE = """() => { const p = document.getElementById('pitch-squad');
  const pr = p.getBoundingClientRect();
  const r = el => { const b = el.getBoundingClientRect(); return { x: b.left - pr.left, y: b.top - pr.top, w: b.width, h: b.height }; };
  const toks = [...p.querySelectorAll('.tok')].map(t => ({ box: r(t), ring: r(t.querySelector('.ring')), nm: r(t.querySelector('.nm')) }));
  function ov(a, b) { const x = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
    const y = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y); return (x > 0 && y > 0) ? 1 : 0; }
  let n = 0;
  for (let i = 0; i < toks.length; i++) for (let j = i + 1; j < toks.length; j++) {
    if (ov(toks[i].ring, toks[j].ring) || ov(toks[i].nm, toks[j].ring) || ov(toks[j].nm, toks[i].ring)) n++; }
  const out = toks.filter(t => t.box.x < -1 || t.box.y < -1 || t.box.x + t.box.w > pr.width + 1 || t.box.y + t.box.h > pr.height + 1).length;
  return { w: Math.round(pr.width), h: Math.round(pr.height), overlaps: n, out }; }"""

BOOT = """() => { localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95;
  DS.game.admin.set(true); DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const sec = document.getElementById('m-sec'); if (sec) { sec.classList.remove('on'); sec.innerHTML = ''; }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  document.body.classList.remove('sec-open');
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.mgrFormationOf = function (m, f) { return f; }; DS.mgrOwnsFormation = function () { return true; };
  return true; }"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for vw, vh in ((844, 390), (740, 360), (915, 412)):
        pg = br.new_page(viewport={'width': vw, 'height': vh})
        pg.goto('http://127.0.0.1:%d/index.html?v=%s&notitle=1&noopening=1' % (PORT, VER))
        pg.wait_for_timeout(2200)
        pg.evaluate(BOOT)
        for f in ('4-4-2W', '3-5-2W'):
            pg.evaluate("""(f) => { const S = DS.game.state(); S.formation = f; DS.game.save();
              DS.game.setTab('home'); DS.game.setTab('squad'); }""", f)
            pg.wait_for_timeout(700)
            m = pg.evaluate(MEASURE)
            print('%dx%d %s board %dx%d overlaps %d out %d' % (vw, vh, f, m['w'], m['h'], m['overlaps'], m['out']))
            pg.screenshot(path=os.path.join(OUT, 'squad-%s-%dx%d.png' % (f, vw, vh)))
        pg.close()
    br.close()
