#!/usr/bin/env python3
"""v141d 탐침 — 평면(기본) 뷰 캔버스·투영 좌표·골대 이미지 정합 측정."""
import os, functools, http.server, socketserver, threading

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9307'))
VER = os.environ.get('VER', '141&b=160')
OUT = os.environ.get('OUT', '/workspace/downloads/v141d')
os.makedirs(OUT, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % PORT

BOOT = """() => { localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95;
  S.events = { pending: null, log: [] }; S.retireAsk = []; S.openLegend = { got: 1, seen: 1 };
  DS.game.admin.set(true); DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const sec = document.getElementById('m-sec'); if (sec) { sec.classList.remove('on'); sec.innerHTML = ''; }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  document.body.classList.remove('sec-open');
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.game.setTab('home');
  const b = document.querySelector('[data-act="kickoff"]'); if (b) b.click();
  return true; }"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1' % VER)
    pg.wait_for_timeout(2200)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(2000)
    print('iso0', pg.evaluate("() => DS.Match.isoState()"))
    pg.evaluate("() => DS.Match.setIso(false)")
    pg.wait_for_timeout(900)
    print('iso1', pg.evaluate("() => DS.Match.isoState()"))
    print('canvas', pg.evaluate("""() => { const c = document.getElementById('m-pitch');
      return { cw: c.width, ch: c.height, rect: c.getBoundingClientRect().toJSON() }; }"""))
    print('geom', pg.evaluate("""() => { const out = {};
      out.pitch = (function(){ const im = new Image(); return null; })();
      out.scr = [[0,0],[0,154],[100,0],[100,154],[50,0],[50,154],[50,77],[0,77],[100,77]].map(function(a){
        try { const p = DS.Match.qaScr ? DS.Match.qaScr(a[0],a[1]) : null; return [a[0],a[1], p && Math.round(p.x*10)/10, p && Math.round(p.y*10)/10]; }
        catch(e) { return 'err'; } });
      out.qa = typeof DS.Match.v141d;
      return out; }"""))
    pg.screenshot(path=os.path.join(OUT, 'probe-flat.png'))
    pg.evaluate("() => { try { DS.Match.setView && DS.Match.setView('full'); } catch(e) {} }")
    pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(OUT, 'probe-flat-full.png'))
    print('view', pg.evaluate("() => DS.Match.viewState ? DS.Match.viewState() : null"))
    print('errs', errs[:3])
    br.close()
