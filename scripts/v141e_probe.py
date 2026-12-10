#!/usr/bin/env python3
"""v141e 탐침 — 기본(평면) 뷰 투영·사진 피치 좌표 정합 계측.
   캔버스 W,H · imgCover · scr() 주요 좌표 · 사진 속 목표 픽셀(원본 960×540)을 화면 px 로 환산.
   python3 scripts/v141e_probe.py
"""
import os, sys, functools, http.server, socketserver, threading, json

os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.cache/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get('DS_PORT', '9351'))
VER = os.environ.get('VER', '141&b=160')
LIVE = os.environ.get('DS_LIVE', '') == '1'
VIEW = os.environ.get('VIEW', 'broadcast')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


BASE = 'https://hojin8811-dev.github.io/Dot-soccer/'
if not LIVE:
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(H, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    BASE = 'http://127.0.0.1:%d/' % PORT

BOOT = """() => { localStorage.clear();
  DS.game.defaultState();
  const S = DS.game.state(); S.tut = { done: true, step: 0, runs: 1 };
  S.secretary.tut.done = true; S.secretary.found = true; S.secretary.mgrPick = true; S.secretary.draft = true;
  S.guide = { done: {}, open: false, hidden: true, tips: true };
  S.totals.matches = 9; S.money = 250000; S.condition = 95; S.fans = 6400;
  S.events = { pending: null, log: [] }; S.retireAsk = []; S.openLegend = { got: 1, seen: 1 };
  DS.game.admin.set(true); DS.game.save(); DS.game.renderAll(); DS.game.closeModal();
  const sec = document.getElementById('m-sec'); if (sec) { sec.classList.remove('on'); sec.innerHTML = ''; }
  const ts = document.getElementById('title-splash'); if (ts) { ts.style.display = 'none'; }
  document.body.classList.remove('sec-open');
  if (DS.I18N && DS.I18N.setLang) { DS.I18N.setLang('ko'); }
  DS.mgrFormationOf = function (m, f) { return f; }; DS.mgrOwnsFormation = function () { return true; };
  return true; }"""

MEASURE = """() => {
  const M = DS.Match;
  const out = { view: M.v141d ? M.v141d() : null };
  const pts = {};
  const add = (k, wx, wy) => { pts[k] = M.qaScr(wx, wy); };
  add('goalL_mouth', 50, 154); add('goalR_mouth', 50, 0);
  add('gkL', 50, 2.0); add('gkR', 50, 152.0);
  add('spot', 50, 77); add('topL', 0, 154); add('topR', 0, 0);
  add('botL', 100, 154); add('botR', 100, 0);
  add('boxL_far', 20.35, 154); add('boxL_near', 79.65, 154);
  add('boxR_far', 20.35, 0); add('boxR_near', 79.65, 0);
  add('midL', 0, 77); add('midR', 100, 77);
  out.pts = pts;
  const pl = DS.Match.playersDebug ? DS.Match.playersDebug() : null;
  out.players = pl;
  return out;
}"""

with sync_playwright() as pw:
    br = pw.chromium.launch()
    pg = br.new_page(viewport={'width': 844, 'height': 390})
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.goto(BASE + 'index.html?v=%s&notitle=1&noopening=1' % VER)
    pg.wait_for_timeout(2500)
    pg.evaluate(BOOT)
    pg.wait_for_timeout(400)
    pg.evaluate("""() => { const S = DS.game.state(); S.formation = '4-4-2W'; DS.game.save();
      DS.game.setTab('home'); const b = document.querySelector('[data-act="kickoff"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(2200)
    pg.evaluate("() => { DS.Match.setIso(false); DS.Match.setView('%s'); }" % VIEW)
    pg.wait_for_timeout(900)
    print(json.dumps(pg.evaluate(MEASURE), ensure_ascii=False, indent=1)[:6000])
    print('ERRS', errs[:5])
    br.close()
